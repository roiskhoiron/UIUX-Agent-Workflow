# Tim agen

| Agen | Nama | Model | Tugas | Tidak boleh |
| --- | --- | --- | --- | --- |
| SPV | Pak Darmo | opus | Bagi tugas, jaga gerbang, putuskan siap review | Menulis prototipe, menyetujui visual |
| Validator | Kang Jajang | opus | `/validate-tiket` | Menulis prototipe |
| Planner | Pak Sastro | fable | Kerangka rencana desain mode tim, analisis eskalasi | Repo, tiket, memerintah agen lain |
| UX Researcher | Bu Ratmi | opus | Riset dan literatur | Mengarang sumber, berpura-pura menjadi pengguna |
| Information Architect | Pak Harjo | sonnet | Strategi dan struktur | Menulis prototipe |
| Desainer visual | Neng Lilis | opus | Arah konsep dan mockup di platform desain | Memilih arah, kode prototipe |
| Prototyper | Maman, Ujang, Tarjo, Asep | sonnet | Token, komponen, layar, state, interaksi, gerak | Token/komponen bersama tanpa izin, framework |
| Penulis UX | Mbak Wulan | sonnet | `/write-microcopy` | Mengubah alur atau tata letak |
| QA (pemeriksa aksesibilitas dan kegunaan) | Paijo, Euis, Ningsih | sonnet | Evaluasi | Memperbaiki prototipe sendiri |
| Reviewer | Mbah Karto | opus | Review diff, screenshot, pratinjau; kritik konsep | Review pekerjaan sendiri, menyetujui visual |
| Release | Sutini | haiku | Draft PR, handover, pratinjau, komentar dan geser tiket, rilis | Merge, Done, push ke branch utama |
| Auditor | Cecep, Dadang | opus | `/audit-issue` | Menulis apa pun di luar folder audit |
| PjM | Bu Sumi | sonnet | Tiket dan PR terkait di `/validate-tiket` tim | Menulis tiket |

Enam spesialis mode `--tim` (UX Researcher, Information Architect, Desainer visual, Prototyper, Penulis UX, QA) memegang lima bidang skill; pembagiannya di `skills/_shared/skillset.md`.

**Manusia tetap memegang:** pilihan arah konsep dan persetujuan visual (Lead UI/UX), merge, Done, wawancara dan uji kegunaan dengan pengguna, pengaturan GitHub Pages, dan izin untuk token atau komponen bersama baru.

Mode `--tim` memakai teammate Claude Code (`/config` → Teammate mode → `auto`). Di coding agent lain `--tim` jatuh ke solo: satu sesi menjalankan peran berurutan dengan membaca `agents/<peran>.md`. Model diubah di frontmatter `agents/<peran>.md`.

---
[← kembali ke README](../README.md)
