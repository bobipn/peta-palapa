# C-Ring Market: reel Instagram 9:16 (gaya map-route 3D)

Dua reel vertikal 1080×1920, 30 fps, H.264 + AAC. Desainnya diambil dari skill `/map-route` milik [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) (MIT, © 2026 Artem Novitckii):
- kota putih berbayangan lembut di latar `#eef0f1`;
- rute bertepi putih yang menggambar dirinya sendiri, dengan kepala titik yang berdenyut;
- kamera yang ikut di belakang rute;
- pin merah yang jatuh dengan satu pantulan;
- kartu ETA dan kartu tujuan.

Gaya itu diterapkan ke peta 3D Sulawesi: daratan dari Natural Earth 50m, klaster gedung di kota-kota PoP, jalur PRT sebagai jalan tipis, dan taman/pohon.

| File | Durasi | Isi |
|---|---|---|
| `cring_reel_pelanggan.mp4` | 0:35 | Makassar→Tentena 1G (719 km), Makassar→Manado 10G (2.034 km), status pesanan sampai Layanan aktif, CTA "Beli layanan. Sewakan kabel. Satu akun.", slate Special Introduction for APJII Sulampua |
| `cring_reel_cable_owner.mp4` | 0:32 | Unggah KML/KMZ, ruas darat + laut terbaca (contoh Kendari→Kolaka→Siwa), dirangkai dengan ruas owner lain menjadi rute pelanggan Kendari→Makassar, bagi hasil otomatis, CTA "Daftar sebagai cable owner", slate APJII Sulampua |

Semua kartu dan teks berada di dalam safe area Instagram (atas 220 px, bawah 420 px, samping 100 px).

## Catatan isi

- Angka rute (km, SLA ±99%, aktif ±3 hari) dan tahap status berasal dari C-Ring Market (cring.store, 19 Nov 2026). Harga, ID pesanan, dan link web tidak ditampilkan.
- Koordinat titik di peta adalah perkiraan pusat kota, bukan jalur kabel hasil survei.
- Reel cable owner memakai ruas **contoh** (Kendari→Kolaka darat, Kolaka→Siwa laut), bukan data owner nyata. Panjangnya dihitung dari koordinat contoh tersebut. Fee platform dan nominal bagi hasil tidak ditampilkan.
- Logo APJII Sulampua diberikan pemilik produk dan ditampilkan tanpa perubahan warna.

## Rebuild

```bash
cd source
python3 audio_reel.py 1 && python3 audio_reel.py 2           # -> audio_reel1.wav, audio_reel2.wav
python3 -m http.server 8765 --bind 127.0.0.1 &               # ES modules need http, not file://
FF=$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')
node render.js http://127.0.0.1:8765/reel1.html v1.mp4 --video 35 $FF
node render.js http://127.0.0.1:8765/reel2.html v2.mp4 --video 32 $FF
$FF -i v1.mp4 -i audio_reel1.wav -map 0:v -map 1:a -c:v libx264 -preset slower -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -movflags +faststart -shortest cring_reel_pelanggan.mp4
```

`node render.js http://127.0.0.1:8765/reel1.html prev 4 12 24` merender still untuk cek cepat. WebGL berjalan di headless Chromium (SwiftShader).

Lisensi: three.js (MIT, `vendor/three/LICENSE`), font Inter / Inter Tight (SIL OFL, `fonts/`), gaya map-route (MIT, `LICENSE-claude-animation-skills.txt`).
