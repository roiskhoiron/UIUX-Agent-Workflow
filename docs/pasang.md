# Pasang (adapter coding agent, opsional)

> Halaman ini untuk memakai workflow **di dalam coding agent** (Claude Code, Codex, Gemini CLI, Cursor, OpenCode). Runtime agentic milik repo ini (`agent run ...`) tidak membutuhkannya: lihat [Runtime](runtime.md).

1. Prasyarat: `jq`, `python3`, `git`, Node 20+, `gh` atau `glab`, dan minimal satu coding agent (Claude Code, Codex CLI, Gemini CLI, Cursor, atau OpenCode). Untuk mode tim di Claude Code: `/config` → Teammate mode → `auto`.
2. Konektor: platform desain (FigCraft MCP sebagai default; lihat [Alat](alat.md#konektor-dan-alat-luar)); Atlassian hanya bila ada project yang memakai Jira. GitHub Projects butuh scope `project`: `gh auth refresh -s project`.
3. Pasang dan cek:
   ```bash
   git clone https://github.com/roiskhoiron/UIUX-Agent-Workflow ~/UIUX-Agent-Workflow
   bash ~/UIUX-Agent-Workflow/adapters/claude-code/install.sh && bash ~/UIUX-Agent-Workflow/tests/run.sh   # harus "ALL PASS"
   ```
   Tanpa argumen di terminal, installer bertanya **coding agent** mana dan **scope** apa. Ia membuat jangkar `~/.agent-workflow/uiux` (symlink ke repo ini, dirujuk semua skill dan agen), symlink skill, hook guard (file JSON yang diubah di-backup sekali ke `*.bak-uiux-workflow`), dan instruksi agen. Karena symlink, perubahan di repo langsung berlaku; pasang ulang hanya bila ada skill, agen, atau hook baru.
4. Siapkan repo prototipe: [Repo prototipe](repo-prototipe.md#membuat-repo-prototipe).

## Pilih coding agent dan scope

```bash
bash adapters/claude-code/install.sh                                                   # menu interaktif
bash adapters/claude-code/install.sh --agent claude --scope project --project ~/work/<repo-prototipe>
bash adapters/claude-code/install.sh --agent codex,gemini --scope global
bash adapters/claude-code/install.sh --help
```

| Agen | Skill | Hook guard | Instruksi | Catatan |
| --- | --- | --- | --- | --- |
| Claude Code | `~/.claude/skills` + `agents/` | `settings.json` → PreToolUse | `~/.claude/CLAUDE.md` | fitur penuh, termasuk `--tim` |
| Codex CLI | `~/.agents/skills` | `~/.codex/hooks.json` → PreToolUse | `~/.codex/AGENTS.md` | jalankan `/hooks` sekali untuk trust hook |
| Gemini CLI | `~/.gemini/skills` | `~/.gemini/settings.json` → BeforeTool | `~/.gemini/GEMINI.md` | |
| Cursor | `~/.cursor/skills` | `~/.cursor/hooks.json` → preToolUse | global: tempel ke Settings → Rules | |
| OpenCode | `~/.config/opencode/skills` | plugin `plugins/uiux-workflow-guard.js` | `~/.config/opencode/AGENTS.md` | plugin meneruskan tool call ke `guard.sh` |

**Scope project** memakai folder yang sama di dalam project (`.claude/`, `.agents/skills` + `.codex/`, `.gemini/`, `.cursor/`, `.opencode/`). Claude Code memakai `settings.local.json` dan `CLAUDE.local.md`. Semua file buatan installer dicatat di `.git/info/exclude`, jadi tidak ikut ter-commit (kecuali `AGENTS.md` / `GEMINI.md` yang sudah ada di repo: installer menambah blok di bawahnya dan mengingatkanmu).

## Bersama workflow Mobile

Workflow ini sengaja memakai **nama perintah yang sama** dengan workflow Mobile (`validate-tiket`, `develop-tiket`, `rilis-tiket`, `branch-manager`, `audit-issue`) dan beberapa nama agen yang sama (`spv`, `reviewer`, `qa`, …). Dua skill bernama sama tidak bisa hidup di satu folder skill.

| Keadaan | Yang dilakukan installer | Saran |
| --- | --- | --- |
| Belum ada workflow lain | Memasang | Scope apa pun |
| Nama sudah dipakai pihak lain di folder tujuan | **Berhenti tanpa mengubah apa pun** (exit 3) dan menampilkan daftar bentrokan | Pasang per project |
| `--force` | Menimpa | Hanya bila memang ingin mengganti |

Susunan yang disarankan bila keduanya dipakai di satu komputer: **keduanya per project**, Mobile di repo aplikasi dan UI/UX di repo prototipe. Bila Mobile sudah terpasang global, skill global bisa mengalahkan skill project yang bernama sama (tergantung coding agent), jadi pindahkan Mobile ke scope project lebih dulu.

Yang aman dipakai bersama: state di `~/.agent-workflow/` (daftar status tiket dan kunci), dan kedua guard boleh aktif bersamaan (installer mengenali hook miliknya dari path perintahnya, jadi tidak menimpa hook Mobile).

## Beda kemampuan antar agen
- Mode `--tim` (teammate) hanya di Claude Code. Agen lain menjalankan peran berurutan dalam satu sesi; `agents/<peran>.md` dibaca sebagai instruksi, frontmatter `model:` diabaikan.
- Guard membaca format hook Claude Code; nama tool Codex, Gemini CLI, dan Cursor dinormalkan. Pemeriksaan transisi Jira berlaku untuk tool konektor Atlassian yang bernama `mcp__…Atlassian…__transitionJiraIssue`.
- Memory project: Claude Code memakai memory bawaannya; agen lain memakai `~/.agent-workflow/projects/<nama-repo>/MEMORY.md`.

Tidak ikut repo (per komputer): pengaturan project di memory project; `~/.agent-workflow/jira-transitions.json` / `ticket-status.json`; `app-roots.txt` dan `design-roots.txt`.

---
[← kembali ke README](../README.md)
