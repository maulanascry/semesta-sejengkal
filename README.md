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

## Belajar dari penonton

Tiap malam pukul 23:37 WIB, workflow "belajar dari penonton" membaca jumlah tonton, like dan komentar semua
video, lalu menulis rencana jam tayang dua hari ke depan di `belajar.json`. Hasilnya bisa dibaca di
`LAPORAN_PENONTON.md`.

- Tiap format dapat jam tayang yang paling ramai sejauh ini. Satu dari lima hari, format itu mencoba jam yang
  paling jarang dicoba, supaya channel terus belajar.
- Kalau Mbah Wowo atau Parodi jelas paling ramai, format itu dapat satu video tambahan pada hari itu.
- Topik Mbah Wowo yang ramai lebih sering dipilih, dan judul Parodi yang paling laris dipakai sebagai contoh
  untuk cerita baru.
- Butuh minimal 3 video per format sebelum jamnya diatur. Sebelum itu, jam tayang tetap acak seperti biasa.
- Hari yang sudah direncanakan tidak pernah berubah.
