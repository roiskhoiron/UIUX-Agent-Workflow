# Skill set di tiap flow

Empat skill flow tetap, dengan **38 skill khas UI/UX** di lima bidang. Tidak semua skill jalan di setiap tiket: kedalamannya mengikuti ukuran tiket. Tiap skill khas adalah skill tersendiri (`~/.agent-workflow/uiux/skills/<nama>/SKILL.md`): flow membacanya saat sampai di langkah itu, dan user boleh memanggilnya langsung.

Nama bertanda † adalah **langkah bersama** (sama dengan workflow Mobile): bukan skill terpisah, definisinya di tabel paling bawah.

| Skill flow | Skill set, berurutan |
|---|---|
| `/validate-tiket` | `setup-board`†, `setup-docs`†, `setup-design`, `read-ticket`†, `sync-docs`†, `size-design`, `frame-problem`, `review-literature`, `benchmark-patterns`, `read-analytics`, `plan-interview`, `synthesize-research`, `inventory-screens`, `check-design-system`, `find-related`†, `write-report`†, `post-decision`† |
| `/develop-tiket` | `gate-validation`†, `setup-worktree`†, `map-journey`, `structure-ia`, `write-flow`, `explore-concepts`, `critique-concepts`, `build-mockup`, `build-tokens`, `scaffold-prototype`, `build-components`, `build-screens`, `wire-states`, `wire-interactions`, `write-microcopy`, `design-motion`, `sync-mockup`, `test-states`, `check-a11y-live`, `lint-tokens`, `evaluate-heuristics`, `walkthrough-cognitive`, `review-code`†, `write-docs-page`, `deploy-preview`, `open-pr`†, `post-summary`†, `move-ticket`† |
| `/rilis-tiket` dan `/branch-manager --rilis` | `read-feedback`†, `plan-usability-test`, `synthesize-research`, `revise-prototype`, `define-metrics`, `build-tokens`, `publish-docs`, `write-release-notes`† |
| `/audit-issue` | `split-questions`†, `capture-live`, `compare-design`, `evaluate-heuristics`, `check-a11y-live`, `read-analytics`, `write-report`† |

## Kedalaman mengikuti ukuran tiket
`size-design` menentukan ukuran di awal `/validate-tiket`, dan ukuran itu menentukan skill mana yang dilewati.

| Ukuran | Contoh | Skill riset yang jalan | Eksplorasi konsep | Strategi dan struktur | Evaluasi |
|---|---|---|---|---|---|
| **Kecil** | Ubah teks, perbaiki jarak atau warna | Tidak ada | Tidak | Dilewati; `rencana.md` cukup satu paragraf | `sync-mockup`, `test-states`, `lint-tokens`, `check-a11y-live` |
| **Sedang** | Layar baru dengan pola yang sudah ada | `benchmark-patterns` saja | Tidak, kecuali diminta | `write-flow`; `map-journey` dan `structure-ia` bila navigasi berubah | + `evaluate-heuristics` |
| **Besar** | Alur baru, komponen baru, atau perombakan tampilan | Semua | Ya, tiga arah | Semua | + `walkthrough-cognitive` |

Skill yang dilewati ditulis di laporan sebagai "dilewati: ukuran <ukuran>", supaya pembaca tahu itu disengaja. Untuk tiket kecil urutan mockup dan prototipe boleh dibalik (`design.md` → Sinkron mockup).

## Lima bidang (38 skill)
| Bidang | Skill | Peran di mode tim |
|---|---|---|
| Riset dan literatur (8) | `frame-problem`, `review-literature`, `benchmark-patterns`, `read-analytics`, `plan-interview`, `plan-usability-test`, `synthesize-research`, `define-metrics` | UX Researcher |
| Strategi dan struktur (6) | `size-design`, `map-journey`, `structure-ia`, `write-flow`, `inventory-screens`, `check-design-system` | Information Architect |
| Mockup dan prototipe (12) | `setup-design`, `explore-concepts`, `build-mockup` (Desainer visual); `build-tokens`, `scaffold-prototype`, `build-components`, `build-screens`, `wire-states`, `wire-interactions`, `design-motion`, `revise-prototype` (Prototyper); `write-microcopy` (Penulis UX) | Desainer visual, Prototyper, Penulis UX |
| Evaluasi (9) | `critique-concepts`, `sync-mockup`, `test-states`, `lint-tokens`, `check-a11y-live`, `evaluate-heuristics`, `walkthrough-cognitive`, `capture-live`, `compare-design` | QA (pemeriksa aksesibilitas dan kegunaan); `critique-concepts` oleh Reviewer |
| Handoff dan dokumentasi (3) | `write-docs-page`, `deploy-preview`, `publish-docs` | Release |

## Langkah bersama (†)
| Langkah | Isi | Rujukan |
|---|---|---|
| `setup-board` | Checklist Platform tiket + Setup status tiket | `rules.md` → Platform tiket, Setup status tiket |
| `setup-docs` | Platform dokumentasi tercatat di memory project | `rules.md` → Platform dokumentasi |
| `read-ticket` | Baca tiket, komentar, lampiran, tautan; catat AC | adapter di `rules.md` |
| `sync-docs` | Tarik dokumen terbaru: business discovery, API contract, hasil riset, berkas desain; catat ref | flow `/validate-tiket` langkah 1 |
| `find-related` | Tiket terkait/blocking, PR terbuka yang menyentuh layar, token, atau komponen yang sama | flow `/validate-tiket` langkah 4 |
| `write-report` | Tulis laporan sesuai format | `report-format.md` |
| `post-decision` | Komentar tiket berisi keputusan + pindah status | `report-format.md` → Komentar tiket |
| `gate-validation` | Baca laporan validasi terbaru; tidak layak → berhenti | flow `/develop-tiket` langkah 1 |
| `setup-worktree` | Worktree + branch tiket | `rules.md` → Workspace & worktree |
| `review-code` | Review diff prototipe **dan** screenshot tiap state terhadap AC | `agents/reviewer.md` |
| `open-pr` | Draft PR di awal, ditandai siap review di akhir | flow `/develop-tiket` langkah 2 dan 9 |
| `post-summary` | Komentar tiket: tautan tiap state, halaman handover, PR | `report-format.md` → Komentar tiket |
| `move-ticket` | Pindah status ke Ready To Review | adapter di `rules.md` |
| `read-feedback` | Feedback manusia terbaru di tiket dan PR setelah komentar agen terakhir | flow `/rilis-tiket` langkah 1 |
| `write-release-notes` | Catatan rilis token dan komponen | `report-format.md` → Catatan rilis |
| `split-questions` | Pecah keluhan menjadi pertanyaan yang bisa dijawab bukti | flow `/audit-issue` langkah 1 |
