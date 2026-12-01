"""Tool adapters, the workspace guard, and the tool registry, on a real temporary directory."""

import os

import pytest

from agent.execution.application.ports import ToolCall, ToolContext
from agent.execution.infrastructure.tools import ToolRegistry, command_tool, file_tools, validate
from agent.execution.infrastructure.workspace import ToolError, Workspace
from agent.integration.domain.redaction import Redactor
from agent.integration.infrastructure.local_platforms import LocalDocsPlatform, LocalTicketPlatform
from agent.shared.kernel import DomainError, TicketId
from agent.workflow.infrastructure.ticket_tools import ticket_tools

CTX = ToolContext("run-1", "UX-1", "prototyper", dry_run=False)
DRY = ToolContext("run-1", "UX-1", "prototyper", dry_run=True)
STATUSES = ("Todo", "In Progress", "Ready To Review")


@pytest.fixture
def ws(tmp_path):
    root, spec = tmp_path / "ws", tmp_path / "spec"
    (root / "prototypes" / "UX-1").mkdir(parents=True)
    (root / "tickets").mkdir()
    (spec / "skills" / "_shared").mkdir(parents=True)
    (root / "prototypes" / "UX-1" / "masuk.html").write_text("<h1>Masuk</h1>\n<p>kata sandi</p>\n", encoding="utf-8")
    (root / ".env").write_text("KUNCI=sk-sangat-rahasia\n", encoding="utf-8")
    (root / ".agent").mkdir()
    (spec / "skills" / "_shared" / "rules.md").write_text("# Aturan\n", encoding="utf-8")
    (tmp_path / "luar.txt").write_text("di luar", encoding="utf-8")
    (root / "tickets" / "UX-1.md").write_text(
        "---\njudul: Layar masuk\nstatus: Todo\n---\n\nIsi tiket.\n", encoding="utf-8"
    )
    return Workspace(root, spec)


@pytest.fixture
def registry(ws):
    platform = LocalTicketPlatform(ws.root / "tickets")
    tools = [*file_tools(ws), command_tool(ws, timeout_seconds=20), *ticket_tools(platform, STATUSES)]
    return ToolRegistry(tools, output_limit=200, redact=Redactor(("sk-sangat-rahasia",)).redact)


def run(registry, name, context=CTX, **arguments):
    return registry.execute(ToolCall("c1", name, arguments), context)


def test_specs_carry_name_description_and_schema(registry):
    specs = registry.specs(["write_file", "read_file", "tidak-ada"])
    assert [s.name for s in specs] == ["read_file", "write_file"]
    assert specs[1].input_schema["required"] == ["path", "content"] and specs[1].description
    assert registry.names() == [
        "list_dir",
        "read_file",
        "run_command",
        "search_text",
        "ticket_read",
        "ticket_update",
        "write_file",
    ]


def test_read_list_search(registry):
    assert "<h1>Masuk</h1>" in run(registry, "read_file", path="prototypes/UX-1/masuk.html").content
    assert run(registry, "list_dir", path="prototypes").content == "UX-1/"
    assert ".agent" not in run(registry, "list_dir").content
    found = run(registry, "search_text", pattern="kata s[a-z]+", path="prototypes").content
    assert found == "prototypes/UX-1/masuk.html:2: <p>kata sandi</p>"
    assert run(registry, "search_text", pattern="(").is_error
    assert "tidak ada yang cocok" in run(registry, "search_text", pattern="zzz").content


def test_spec_repository_is_readable_through_its_alias(registry):
    assert run(registry, "read_file", path="~/.agent-workflow/uiux/skills/_shared/rules.md").content == "# Aturan\n"
    assert run(registry, "read_file", path="~/.agent-workflow/uiux/../luar.txt").is_error


@pytest.mark.parametrize(
    "path", ["../luar.txt", "prototypes/../../luar.txt", "/etc/passwd", "~/x", ".env", ".agent/x", ".git/config", ""]
)
def test_reads_and_writes_cannot_leave_the_workspace_or_touch_protected_files(registry, ws, path):
    assert run(registry, "read_file", path=path).is_error
    assert run(registry, "write_file", path=path, content="x").is_error
    assert (ws.root.parent / "luar.txt").read_text(encoding="utf-8") == "di luar"


def test_git_and_env_files_of_the_spec_repository_are_not_readable(registry, ws):
    (ws.spec_root / ".git").mkdir()
    (ws.spec_root / ".git" / "config").write_text("token=rahasia", encoding="utf-8")
    (ws.spec_root / ".env").write_text("KUNCI=rahasia", encoding="utf-8")
    for path in (
        "~/.agent-workflow/uiux/.git/config",
        "~/.agent-workflow/uiux/.env",
        "~/.agent-workflow/uiux/skills/../.env",
    ):
        result = run(registry, "read_file", path=path)
        assert result.is_error and "rahasia" not in result.content.replace("berkas rahasia", "")
    assert ".git" not in run(registry, "list_dir", path="~/.agent-workflow/uiux").content


def test_search_result_limit_is_bounded(registry, ws):
    (ws.root / "banyak.txt").write_text("x\n" * 2000, encoding="utf-8")
    assert (
        registry.execute(ToolCall("c", "search_text", {"pattern": "x", "max_results": 0}), CTX).content.count(
            "banyak.txt"
        )
        == 1
    )
    big = ToolRegistry(file_tools(ws), output_limit=10**6)
    assert (
        big.execute(ToolCall("c", "search_text", {"pattern": "x", "max_results": 10**9}), CTX).content.count(
            "banyak.txt"
        )
        == 500
    )


def test_symlink_pointing_outside_is_caught(registry, ws):
    os.symlink(ws.root.parent, ws.root / "prototypes" / "keluar")
    assert run(registry, "read_file", path="prototypes/keluar/luar.txt").is_error
    assert run(registry, "write_file", path="prototypes/keluar/baru.txt", content="x").is_error
    assert not (ws.root.parent / "baru.txt").exists()


def test_write_file_and_dry_run(registry, ws):
    result = run(registry, "write_file", DRY, path="prototypes/UX-1/baru.css", content="a{}")
    assert (
        "[dry-run]" in result.content
        and "TIDAK dijalankan" in result.content
        and "content=<3 karakter>" in result.content
    )
    assert not (ws.root / "prototypes/UX-1/baru.css").exists()
    assert (
        "tertulis: prototypes/UX-1/baru.css"
        in run(registry, "write_file", path="prototypes/UX-1/baru.css", content="a{}").content
    )
    assert (ws.root / "prototypes/UX-1/baru.css").read_text(encoding="utf-8") == "a{}"


def test_input_is_validated_against_the_schema(registry):
    assert "'path' wajib diisi" in run(registry, "read_file").content
    assert "'extra' tidak dikenal" in run(registry, "read_file", path="a", extra=1).content
    assert "harus bertipe string" in run(registry, "write_file", path="a", content=3).content
    assert "harus salah satu dari" in run(registry, "ticket_update", status="Done").content
    assert run(registry, "tidak-ada").is_error
    assert validate({"type": "integer"}, True) and validate({"type": "object"}, []) == ["masukan harus objek"]


def test_large_output_is_truncated_and_says_so(registry, ws):
    (ws.root / "besar.txt").write_text("x" * 1000, encoding="utf-8")
    result = run(registry, "read_file", path="besar.txt")
    assert result.truncated and result.content.endswith("[terpotong: ditampilkan 200 dari 1000 karakter]")


def test_secrets_are_redacted_from_tool_output(registry, ws):
    (ws.root / "catatan.txt").write_text("kunci: sk-sangat-rahasia", encoding="utf-8")
    assert run(registry, "read_file", path="catatan.txt").content == "kunci: [DISAMARKAN]"


def test_run_command_has_no_shell_and_a_minimal_environment(registry, ws, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-jangan-bocor")
    out = run(registry, "run_command", command='python3 -c "import os; print(sorted(os.environ))"').content
    assert out.startswith("exit 0") and "ANTHROPIC_API_KEY" not in out and "UIUX_WORKFLOW_DIR" in out
    out = run(registry, "run_command", command='python3 -c "import os; print(os.getcwd())"').content
    assert str(ws.root.resolve()) in out
    assert "exit 3" in run(registry, "run_command", command='python3 -c "import sys; sys.exit(3)"').content
    assert "program tidak ditemukan" in run(registry, "run_command", command="tidak-ada-program x").content
    assert "[dry-run]" in run(registry, "run_command", DRY, command="python3 -c \"open('x','w')\"").content
    assert not (ws.root / "x").exists()


def test_run_command_times_out(ws):
    registry = ToolRegistry([command_tool(ws, timeout_seconds=1)])
    assert (
        "batas waktu 1 detik" in run(registry, "run_command", command='python3 -c "import time; time.sleep(5)"').content
    )


def test_ticket_tools_and_the_local_ticket_platform(registry, ws):
    text = run(registry, "ticket_read").content
    assert "Judul: Layar masuk" in text and "Status: Todo" in text and "Isi tiket." in text
    assert run(registry, "ticket_read", ticket_id="UX-9").is_error
    assert "[dry-run]" in run(registry, "ticket_update", DRY, status="In Progress").content
    assert "status: Todo" in (ws.root / "tickets/UX-1.md").read_text(encoding="utf-8")
    out = run(registry, "ticket_update", status="In Progress", comment="Halo Kak,\nsudah aku cek.").content
    assert "komentar ditambahkan" in out and "status menjadi In Progress" in out
    run(registry, "ticket_update", comment="komentar kedua")
    snapshot = LocalTicketPlatform(ws.root / "tickets").read(TicketId("UX-1"))
    assert snapshot.status == "In Progress" and snapshot.body == "Isi tiket."
    assert snapshot.comments == ("Halo Kak, sudah aku cek.", "komentar kedua")
    assert run(registry, "ticket_update").is_error


def test_local_docs_platform_stays_inside_the_ticket_folder(tmp_path):
    docs = LocalDocsPlatform(tmp_path / "docs")
    where = docs.publish(TicketId("UX-1"), "handoff/01-size-design.json", "{}")
    assert where.endswith("docs/UX-1/handoff/01-size-design.json")
    with pytest.raises(DomainError):
        docs.publish(TicketId("UX-1"), "../../luar.txt", "x")


def test_workspace_relative_names(ws):
    assert ws.relative(ws.root / "a" / "b.txt") == "a/b.txt"
    assert ws.relative(ws.spec_root / "skills") == "~/.agent-workflow/uiux/skills"
    with pytest.raises(ToolError):
        ws.resolve_write("a\x00b")


def test_ticket_file_with_a_byte_order_mark_still_has_its_frontmatter(tmp_path):
    (tmp_path / "UX-7.md").write_bytes("\ufeff---\njudul: Dari Windows\nukuran: kecil\n---\n\nIsi.\n".encode())
    snapshot = LocalTicketPlatform(tmp_path).read(TicketId("UX-7"))
    assert snapshot.title == "Dari Windows" and snapshot.size == "kecil" and snapshot.body == "Isi."
