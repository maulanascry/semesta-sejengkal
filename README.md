# Semesta Sejengkal

Shorts serial berbahasa Indonesia tentang dunia kecil seukuran telapak tangan yang hidup sendiri.
Musim pertama: 40 orang tinggal di satu pulau miniatur 2.5D, **Kampung Sawah** (subur, tapi tanpa air) dan
**Kampung Pantai** (gersang, tapi punya mata air). Semua kejadian murni hasil simulasi: siapa yang jadi pemimpin,
siapa yang mencuri, kapan saluran digali, ditutup, dibongkar lagi. Tiap episode = satu bulan di pulau.

Di akhir video penonton memilih kejadian berikutnya di komentar (banjir, kemarau, pendatang, badai, panen raya).
Pilihan terbanyak (dihitung dengan like) beneran dijalankan di episode berikutnya. Satu musim = 6 episode, lalu
dunia dan orangnya diganti baru.

| Berkas | Isi |
| --- | --- |
| `pulau.py` | Episode harian: baca pilihan komentar, jalankan simulasi sebulan, tulis narasi, suara edge-tts, render, upload, posting komentar pilihan |
| `pulau_sim.py` | Simulasi: watak tiap orang, air, beras, ikan, dagang, penjaga mata air, saluran, pemimpin, sakit, meninggal |
| `pulau_art.py` | Gambar pulau isometrik dan tokoh-tokohnya (Pillow) |
| `pulau_render.py` | Kamera, adegan, teks, video 1080x1920 |
| `kokbeda.py`, `audio_fx.py`, `music.py` | Suara narator, musik dan efek suara |
| `journey_render.py`, `world_gfx.py` | Pembantu gambar: font, emoji, teks |
| `yt_auth.py`, `tools/get_youtube_token.py` | Login YouTube |
| `pulau_state.json` | Keadaan pulau dan riwayat episode (dibuat otomatis oleh workflow) |

Coba tanpa internet dan tanpa suara: `python pulau.py --no-upload --silent`

## Menyalakan channel
1. Taruh `client_secret.json` (OAuth client tipe Desktop dari Google Cloud) di folder repo ini.
2. Di Termux jalankan `python tools/get_youtube_token.py`, pilih channel **Semesta Sejengkal** saat login, lalu
   `gh secret set YOUTUBE_TOKEN_JSON_SEMESTA --repo maulanascry/semesta-sejengkal < token.json`.
3. Di tab Actions jalankan **Semesta Sejengkal (episode harian)** dengan `no_upload` dicentang, cek video di artifact.
4. Kalau sudah cocok, jadwal harian (19:15 WIB) jalan sendiri. Sebelum secret diisi, jadwal otomatis dilewati.

Secret opsional: `GEMINI_API_KEY` (memoles narasi). Variabel opsional (Settings > Variables): `SEMESTA_PRIVACY`
(`public`/`unlisted`/`private`, bawaan `public`), `SEMESTA_VOICE` (bawaan `id-ID-ArdiNeural`).

## Jadwal tema harian

Satu video sehari, bergiliran:

**Sejak 31 Desember 2026, Mbah Wowo, Kenapa Ya, Parodi dan Pulau dihentikan sementara** (`BERHENTI` di `jadwal.py`), sampai tiap video bisa
dilihat dulu sebelum tayang. Yang tayang hanya cerita Kok Gitu yang sudah disetujui. Jadwal di bawah berlaku lagi saat dibuka.

| Hari | Format |
|---|---|
| Senin, Rabu, Jumat | Kok Gitu 3D (kalau tidak ada cerita baru yang siap, Parodi 3D) |
| Selasa, Sabtu | Kenapa Ya 3D |
| Kamis | Mbah Wowo |
| Minggu | format yang paling ramai minggu itu (Mbah Wowo sampai datanya cukup) |

Pulau harian dijeda karena rata-rata tontonannya turun dari 971 ke 410. Untuk melanjutkannya, isi `HARIAN` di
`jadwal.py` dengan `"episode"`.

Kok Gitu: ceritanya di `data/kokgitu.json` (yang boleh tayang diberi `"siap": true`), adegannya satu berkas per
cerita di `tigad/kg_*.py`, panggung bersamanya di `tigad/kokgitu3d.py`. Workflow "Kok Gitu 3D tayang" yang
mengunggah; workflow "Kok Gitu 3D" hanya membuat contoh ke branch `contoh-kokgitu`.

Parodi Pulau dibuat 3D di Blender (workflow "Parodi Pulau 3D", `tigad/parodi3d.py`), dengan cerita baru dari
Gemini tiap tayang. Kalau langkah 3D gagal, workflow itu langsung mengunggah versi 2,5D (`tetangga.py`) untuk
slot yang sama, jadi hari Parodi tidak terlewat.

Untuk mengubah hari, edit `TEMA` di `jadwal.py` (0 = Senin). `python jadwal.py --show 7` menampilkan rencana
seminggu.

## Belajar dari penonton

Tiap malam pukul 23:37 WIB, workflow "belajar dari penonton" membaca jumlah tonton, like dan komentar semua
video, lalu menulis rencana jam tayang dua hari ke depan di `belajar.json`. Hasilnya bisa dibaca di
`LAPORAN_PENONTON.md`.

- Tiap format dapat jam tayang yang paling ramai sejauh ini. Satu dari lima hari, format itu mencoba jam yang
  paling jarang dicoba, supaya channel terus belajar.
- Format untuk hari Minggu dipilih dari skor rata-rata Kok Gitu, Kenapa Ya, Mbah Wowo dan Parodi. Video tambahan
  (bonus) dimatikan selama jadwal tema berjalan.
- Topik Mbah Wowo yang ramai lebih sering dipilih, dan judul Parodi yang paling laris dipakai sebagai contoh
  untuk cerita baru.
- Butuh minimal 3 video per format sebelum jamnya diatur. Sebelum itu, jam tayang tetap acak seperti biasa.
- Hari yang sudah direncanakan tidak pernah berubah.
