---
name: explore-concepts
description: Menyusun tiga arah konsep untuk tiket desain besar - satu konvensional, satu perbaikan, satu berani - sebagai mockup kasar layar kunci, masing-masing menyebut kaidah yang diikuti dan yang dilanggar. Dipakai /develop-tiket. Use when asked to explore design concepts or directions; kata kunci - arah konsep, eksplorasi konsep, tiga alternatif desain.
---
**Bidang:** mockup dan prototipe · **Alat:** platform desain · **Peran (tim):** Desainer visual · **Dipakai di:** `/develop-tiket` langkah 3 (tiket besar; sedang bila diminta)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md` (→ Inovasi yang bisa dipertanggungjawabkan), `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Platform desain), dan di repo prototipe `docs/design/kaidah/hukum-ux.md`, `docs/design/kaidah/platform.md`.

## Masukan
`rencana.md` (perjalanan pengguna, struktur, alur), `riset.md`, token dan komponen yang ada.

## Langkah
1. Pilih **1–3 layar kunci** (puncak dan akhir perjalanan). Eksplorasi tidak mencakup semua layar.
2. Kunci sesi: `AGENT_LOCK_PID=$PPID "$UIUX_WORKFLOW_DIR/bin/design-lock.sh" acquire design:<berkas> <KODE>-desainer1`. Dipegang pihak lain → tunggu atau tanya.
3. Susun tiga arah di halaman/bagian terpisah berkas desain, diberi nama `<KODE> · Arah A`, `B`, `C`:
   | Arah | Sifat | Syarat |
   |---|---|---|
   | **A, konvensional** | pola yang sudah dikenal pengguna dan pedoman platform | **selalu ada**; pembanding dua lainnya |
   | **B, perbaikan** | pola dikenal + satu atau dua perbaikan beralasan | tiap perbaikan menunjuk temuan riset |
   | **C, berani** | menawar kaidah demi imbalan | kaidah yang dilanggar dan imbalannya ditulis |
   Mockup kasar memakai token dan komponen yang ada; tidak memoles detail visual.
4. Tiga arah harus berbeda di **struktur atau interaksi**, bukan hanya warna atau gaya.
5. Untuk tiap arah, tulis di `konsep.md`: gagasan inti (satu kalimat), tautan mockup, kaidah yang diikuti, **kaidah yang dilanggar + imbalannya**, token/komponen baru yang dibutuhkan, risiko.
6. Lepas kunci sesi. Serahkan ke `critique-concepts`.

## Keluaran
Tiga arah di platform desain + bagian perbandingan di `docs/tickets/<KODE>/konsep.md`.

## Tidak boleh
Memilih arah. Membuat mockup final sebelum Lead UI/UX memilih. Menyebut arah "lebih baik" tanpa kaidah atau bukti.
