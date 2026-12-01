"""Command-line entry point: agent run | resume | approve | reject | status | logs | eval | validate-config."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from agent.execution.application.ports import ModelError
from agent.integration.application.settings import ConfigError
from agent.interfaces.cli import evals as eval_harness
from agent.interfaces.cli.composition import App, build, find_config, validate
from agent.interfaces.cli.observability import records
from agent.shared.kernel import DomainError
from agent.workflow.application.run_ticket import TicketReport

OK, FAILED, USAGE, WAITING = 0, 1, 2, 3


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    config = find_config(args.config)
    try:
        return int(args.handler(args, config))
    except ConfigError as error:
        print("Konfigurasi atau spesifikasi bermasalah:", file=sys.stderr)
        for problem in error.problems:
            print(f"  - {problem}", file=sys.stderr)
        return USAGE
    except DomainError as error:
        print(f"Ditolak: {error}", file=sys.stderr)
        return USAGE
    except ModelError as error:  # raised while wiring the provider, before any run exists
        print(f"Model tidak bisa dipakai: {error}", file=sys.stderr)
        return USAGE


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent", description="Runtime agentic workflow tiket desain UI/UX.")
    parser.add_argument("--config", help="path agent.toml (default: $AGENT_CONFIG, ./agent.toml, atau milik repo spec)")
    parser.add_argument("--workspace", default=".", help="repo prototipe tempat agen bekerja (default: folder ini)")
    parser.add_argument("--provider", help="timpa model.provider, mis. 'fake' untuk mencoba alur tanpa model")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate-config", help="muat spesifikasi dan agent.toml, laporkan semua masalah")
    p.set_defaults(handler=_validate)

    p = sub.add_parser("run", help="jalankan satu tiket (atau beberapa sebagai satu batch) melalui sebuah skill flow")
    p.add_argument("tickets", nargs="+", metavar="KODE")
    p.add_argument("--flow", default="develop-tiket")
    p.add_argument("--epic", help="id batch; wajib jelas bila tiket lebih dari satu (default: batch-<KODE pertama>)")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run", dest="dry_run", action="store_true", default=True, help="tidak menulis apa pun (default)"
    )
    mode.add_argument(
        "--execute", dest="dry_run", action="store_false", help="sungguh menulis berkas, perintah, dan tiket"
    )
    p.set_defaults(handler=_run)

    p = sub.add_parser("resume", help="lanjutkan run: setelah Gate diputuskan, atau setelah terputus")
    p.add_argument("run_id")
    p.set_defaults(handler=_resume)

    for name, text in (("approve", "setujui"), ("reject", "tolak")):
        p = sub.add_parser(name, help=f"{text} Gate yang sedang menunggu di sebuah run")
        p.add_argument("run_id")
        p.add_argument("--by", required=True, help="nama manusia yang memutuskan")
        p.add_argument("--note", default="", help="catatan atau jawaban; diteruskan ke peran")
        p.add_argument("--gate", help="id Gate, untuk memastikan yang diputuskan memang yang dimaksud")
        p.set_defaults(handler=_decide, approve=name == "approve")

    p = sub.add_parser("status", help="keadaan tiap tiket: flow, langkah, Gate yang menunggu")
    p.set_defaults(handler=_status)

    p = sub.add_parser("logs", help="satu baris JSON per langkah, lalu ringkasan run (dari log event)")
    p.add_argument("run_id", nargs="?", help="tanpa id: daftar semua run")
    p.set_defaults(handler=_logs)

    p = sub.add_parser("eval", help="jalankan eval per peran dengan model tiruan")
    p.add_argument("--role", action="append", help="hanya peran ini (boleh diulang)")
    p.set_defaults(handler=_eval)
    return parser


def _app(args: argparse.Namespace, config: Path) -> App:
    return build(config, Path(args.workspace), provider=args.provider)


def _validate(args: argparse.Namespace, config: Path) -> int:
    settings, catalog, problems = validate(config, args.provider)
    if problems or settings is None or catalog is None:
        raise ConfigError(problems)
    shared = sum(1 for s in catalog.skills.values() if s.shared)
    print(f"Konfigurasi sah: {config}")
    print(f"  peran: {len(catalog.roles)} · skill: {len(catalog.skills) - shared} + {shared} langkah bersama")
    for name, flow in sorted(catalog.flows.items()):
        gates = sum(len(step.gates) for step in flow.steps)
        print(f"  flow {name}: {len(flow.steps)} langkah, {gates} gate")
    print(f"  model: {settings.model.provider} / {settings.model.model or '-'}")
    return OK


def _run(args: argparse.Namespace, config: Path) -> int:
    app = _app(args, config)
    mode = "dry-run (tidak menulis apa pun; pakai --execute untuk sungguh menulis)" if args.dry_run else "EXECUTE"
    print(f"Mode: {mode}")
    if len(args.tickets) == 1 and not args.epic:
        reports = [app.run_ticket.execute(args.tickets[0], args.flow, dry_run=args.dry_run)]
    else:
        epic = args.epic or f"batch-{args.tickets[0]}"
        reports = app.run_epic.execute(epic, args.tickets, args.flow, dry_run=args.dry_run).tickets
    return _report(app, reports)


def _resume(args: argparse.Namespace, config: Path) -> int:
    app = _app(args, config)
    return _report(app, [app.resume_run.execute(args.run_id)])


def _decide(args: argparse.Namespace, config: Path) -> int:
    app = _app(args, config)
    use_case = app.approve_gate if args.approve else app.reject_gate
    gate = use_case.execute(args.run_id, by=args.by, note=args.note, gate_id=args.gate)
    print(f"Gate {gate.id} ({gate.kind}) {gate.status.value} oleh {args.by}.")
    print(f"Lanjutkan dengan: agent resume {args.run_id}")
    return OK


def _status(args: argparse.Namespace, config: Path) -> int:
    app = _app(args, config)
    ids = app.epics.list_ids()
    if not ids:
        print("Belum ada tiket yang dijalankan di workspace ini.")
        return OK
    for epic_id in ids:
        epic = app.epics.get(epic_id)
        if epic is None:
            continue
        print(f"Epic {epic.id}")
        for t in epic.tickets:
            state = t.flow_state.value if t.flow_state else "-"
            print(f"  {t.id}  {t.status.value:<16} flow {t.flow or '-'}: {state}, {len(t.handoffs)} langkah selesai")
            if t.current_run and t.pending_gates:
                gate = app.execution.outcome(t.current_run).pending_gate
                if gate is not None:
                    print(f"    menunggu Gate {gate.kind}: {gate.reason}")
                    print(
                        f"    agent approve {t.current_run} --by <nama>   |   agent reject {t.current_run} --by <nama>"
                    )
            elif t.current_run:
                print(f"    run terputus: agent resume {t.current_run}")
            if t.failure:
                print(f"    gagal: {t.failure}")
    return OK


def _logs(args: argparse.Namespace, config: Path) -> int:
    app = _app(args, config)
    if not args.run_id:
        for run_id in app.execution.run_ids():
            print(run_id)
        return OK
    pricing = (app.settings.model.input_per_mtok, app.settings.model.output_per_mtok)
    for record in records(app.execution.events(args.run_id), pricing):
        print(json.dumps(record, ensure_ascii=False))
    return OK


def _eval(args: argparse.Namespace, config: Path) -> int:
    results = eval_harness.run_evals(config, args.role)
    for r in results:
        print(
            f"{'lulus' if r.passed else 'GAGAL'}  {r.role:<22} {r.scenario}" + (f"  — {r.detail}" if r.detail else "")
        )
    failed = [r for r in results if not r.passed]
    print(f"\neval: {len(results) - len(failed)}/{len(results)} lulus (model tiruan; menguji yang dipaksakan harness)")
    return FAILED if failed else OK


def _report(app: App, reports: Sequence[TicketReport]) -> int:
    pricing = (app.settings.model.input_per_mtok, app.settings.model.output_per_mtok)
    code = OK
    for report in reports:
        print(
            f"\nTiket {report.ticket_id} · flow {report.flow} · "
            f"{report.position}/{report.total_steps} langkah · {report.state}"
        )
        tokens = spent = 0.0
        for step in report.steps:
            summary = records(app.execution.events(step.run_id), pricing)[-1]
            tokens += summary["input_tokens"] + summary["output_tokens"]
            spent += summary["cost_usd"] or 0.0
            print(f"  {step.outcome:<14} {step.skill:<22} {step.role:<22} {step.run_id}")
        estimate = f", perkiraan biaya ${spent:.4f}" if pricing[0] is not None else ""
        print(f"  ringkasan: {len(report.steps)} run, {int(tokens)} token{estimate}")
        if report.waiting:
            code = max(code, WAITING)
            print(f"  MENUNGGU Gate {report.gate_kind}: {report.gate_reason}")
            print(
                f"    agent approve {report.gate_run} --by <nama> [--note ...]   lalu   agent resume {report.gate_run}"
            )
        elif report.state == "failed":
            code = FAILED
            print(f"  GAGAL: {report.failure}")
        elif report.state != "completed":
            code = max(code, WAITING)
            last = report.steps[-1].run_id if report.steps else "<run>"
            print(f"  terputus: agent resume {last}")
    return code


if __name__ == "__main__":
    sys.exit(main())
