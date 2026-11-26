---
name: revise-prototype
description: Merevisi prototipe dan mockup sebuah tiket sesuai feedback review, menjaga keduanya tetap sinkron, lalu mengevaluasi ulang bagian yang berubah. Dipakai /rilis-tiket. Use when asked to revise a prototype after design review feedback; kata kunci - revisi prototipe, tindak lanjut feedback desain.
---
**Bidang:** mockup dan prototipe · **Alat:** platform desain dan kode · **Peran (tim):** Prototyper + Desainer visual · **Dipakai di:** `/rilis-tiket` langkah 3c

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Sinkron mockup dan prototipe), `~/.agent-workflow/uiux/skills/_shared/report-format.md`.

## Masukan
Daftar feedback dari `read-feedback` (tiap poin: siapa, di mana, apa), branch dan PR tiket.

## Langkah
1. Ubah tiap poin feedback menjadi tugas bernomor; tulis di `docs/tickets/<KODE>/desain.md` bagian **Revisi putaran <n>**:
   | # | Feedback (sumber) | Layar?state | Perubahan | Kaidah | Status |
   |---|---|---|---|---|---|
   Feedback yang bertentangan dengan AC, kaidah, atau feedback lain → tanya user sebelum mengerjakan; jangan memilih sendiri.
2. **Batas revisi kecil**: teks, jarak, warna dari token yang ada, satu-dua state. Menyentuh token/komponen bersama, alur, atau menambah layar → berhenti: itu bukan revisi kecil (`/rilis-tiket` 3b).
3. Worktree tiket di branch yang sama (sudah dihapus → buat ulang dari `origin/<branch>`); kunci `checkout:<path>`.
4. Ubah **prototipe** (skill sesuai jenis perubahan: `build-screens`, `wire-states`, `write-microcopy`, `design-motion`) **dan mockup** (kunci `design:<berkas>`): keduanya berubah di putaran yang sama.
5. Evaluasi ulang layar yang berubah: `python3 tools/lint-tokens.py prototypes/<KODE>`, `node tools/test-states.cjs <KODE> --datar --out docs/tickets/<KODE>/img`, `sync-mockup` untuk state yang berubah, `check-a11y-live`.
6. Perbarui halaman handover bila perilaku, token, atau teks berubah (`python3 tools/handover.py <KODE>` + bagian tulisannya).
7. Commit `design: <KODE> revisi putaran <n>`, push; pratinjau terbarui sendiri.
8. Lapor: tabel tugas dengan status, alamat pratinjau tiap state yang berubah, dan poin yang **tidak** dikerjakan beserta alasannya.

## Keluaran
Prototipe dan mockup terevisi dan sinkron; `desain.md`, screenshot, dan halaman handover mutakhir.

## Tidak boleh
Mengubah hal yang tidak diminta feedback. Menandai poin "selesai" tanpa alamat state yang membuktikannya.
