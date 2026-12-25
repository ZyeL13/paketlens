# PaketLens — rencana build week 11–17 Jan 2027

Disiapkan 25 Des 2026 dari re-audit `60d9c66` (PASS WITH WARNINGS, fondasi pre-build-week).
Ini rencana, bukan kode aplikasi: CLI/validator/RESULTS/video tetap kerja build week dan
kerja awal yang sudah ada tetap dideklarasikan apa adanya.

## Angka yang menentukan jadwal

- Inferensi run 2 di Colab T4: clean 28,6 detik, tricky 17,5 detik per label.
- Evaluasi penuh 40 label = **±12–19 menit per run**, belum termasuk load model.
  Artinya tiap iterasi prompt/validator yang butuh angka penuh itu mahal: rencanakan
  maksimal 2 run penuh per hari, sisanya subset tetap (mis. 12 label: 4 clean, 4 tricky,
  4 REVIEW_NEEDED) buat iterasi cepat.
- Video demo 2 menit: 3 contoh inferensi live saja sudah 52–86 detik. Jadi demo tidak bisa
  "live semua" di runtime ini — pilih sejak hari pertama: GGUF/llama.cpp terukur jauh lebih
  cepat, atau demo memakai output asli yang direkam + speed-up yang dideklarasikan di layar.
  Jangan putuskan ini di hari terakhir.

## Gerbang hari pertama (11 Jan) — sebelum nulis fitur

1. Revision model sudah ter-pin 25 Des 2026: `f394118eec4441c9a3f3e282402778f550ca8241`
   (lihat SMOKE.md). Kode build week memakai `revision=` SHA ini.
2. Ukur jalur GGUF di device target: load time, inferensi clean + tricky, peak RAM.
   Keputusan runtime diambil dari angka ini, bukan asumsi (W2).
3. Bekukan subset iterasi 12 label + format output JSON validator. Setelah ini, format
   tidak berubah lagi kecuali bug.

Kalau GGUF tidak lebih cepat secara material, kunci rencana demo recorded-output hari itu
juga dan berhenti menghabiskan waktu di optimasi runtime.

## Urutan kerja per poin rubric

Rubric: Task 40 · VisionPsy2 25 · Reproducibility 20 · Difficult 10 · Demo 5.

1. **Validator fail-closed dulu, CLI belakangan** (Task + Difficult).
   Empat kelas kegagalan model yang sudah teramati di SMOKE.md jadi test validator pertama:
   postal_code fragmen RT/RW, weight kg-vs-gram, sender null, label_condition mengaku clean
   di label blur. Tambah cross-check QR/barcode: anchor deterministik sudah terukur
   33/40 (either code), double_label 4/4 decode label sebelah = trigger REVIEW_NEEDED.
   Label blur anchor-nya cuma 1/4 (W3) — di situ keputusan bertumpu ke plausibility
   validator, dan itu harus ditunjukkan jujur, bukan disembunyikan.
2. **Extraction CLI** yang menjalankan model → validator → checklist sortir, dengan output
   yang selalu salah satu dari: diterima, atau REVIEW_NEEDED + alasan. Tidak ada jalur
   "kira-kira benar".
3. **Evaluasi 40 label + baseline OCR di level keputusan** (VisionPsy2 25).
   Skor yang dilaporkan: keputusan sortir benar, termasuk refusal yang benar — bukan
   field exact-match, di mana OCR biasa bisa terlihat menang dan membunuh argumen
   kenapa VisionPsy2 dibutuhkan. Laporkan agregat, bukan per-kurir (W4: distribusi brand 5-12 per brand,
   klaim per-kurir terlalu tipis).
4. **RESULTS.md** (Reproducibility + Difficult): 3 contoh wajib termasuk 1 blur/tidak
   lengkap, masing-masing menunjukkan apa yang model lihat, jawaban model, keputusan
   validator, dan tindak lanjutnya. Pimpin dengan refusal double_label — itu momen
   fail-closed terkuat dan sudah deterministik.
5. **README reproduksi** (20 poin + tie-break kedua): setup dari nol, versi/revision model
   ter-pin, device, perintah persis, waktu yang diharapkan. Uji dengan clone bersih.
6. **Video 2 menit terakhir** (5 poin): refusal di depan, satu clean, satu blur.
   Framing pengguna: seller online kecil / agen drop point yang memotret paket sebelum
   serah terima — bukan "warehouse sorting" yang terdengar B2B di Track Everyday.

## Yang sengaja tidak dikerjakan

- Fitur di luar jalur foto → ekstraksi → validator → checklist. Tiap fitur ekstra
  mencuri waktu dari 65 poin Task+VisionPsy2.
- Klaim akurasi per-kurir, klaim kecepatan runtime yang belum diukur, dan demo yang
  menyembunyikan speed-up.
- Polish video melebihi porsi 5 poinnya.

## Cadangan kalau macet

- Model lambat di semua runtime → demo recorded-output terdeklarasi, evaluasi tetap penuh.
- Akurasi ekstraksi rendah di label tricky → itu bukan kegagalan pitch selama validator
  menolak dengan alasan yang benar; yang membunuh skor adalah jawaban salah yang diterima
  diam-diam. Ukur dan laporkan dua angka terpisah: diterima-benar vs ditolak-benar.
- Waktu habis → potong dari bawah daftar rubric, bukan dari validator. Submission tanpa
  RESULTS.md/video tidak valid; submission dengan demo sederhana tapi validator terbukti
  masih kompetitif.
