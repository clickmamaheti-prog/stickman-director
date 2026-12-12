# Stickman Director

Ubah topik jadi video stickman vertikal yang siap upload, render 100% lokal.
Tanpa kredit model video. Tanpa langganan SaaS. Cukup satu file Python, Pillow, dan FFmpeg.

Dibuat buat konten faceless: YouTube Shorts, TikTok, dan Facebook Reels.

## Cara kerja

- Animasi stickman gaya whiteboard digambar prosedural pakai kode, goresan demi goresan
- Empat adegan bawaan: pemilik tidur, agen di depan laptop, checklist plus jam, grafik batang naik
- Teks tiap adegan dari config JSON kecil, video baru cukup config baru, bukan kode baru
- Voiceover opsional otomatis digabung ke video
- Hasil: MP4 1080x1920, H.264 + AAC, siap upload

## Syarat

- Python 3.10+
- Pillow (`pip install pillow`)
- FFmpeg dan FFprobe
- Font sans tebal (bawaan Noto Sans Bold)

## Mulai cepat

```bash
pip install pillow
python3 stickman/render.py --config examples/agen-kerja.json --audio voiceover.mp3 --out video.mp4
```

Tanpa `--audio` hasilnya video senyap. Narasi sekitar 16 detik pas buat video 20 detik.

## Buat AI agent

File `SKILL.md` di repo ini memandu agent memproduksi video dari awal sampai akhir:
tulis naskah, buat narasi, isi config, render, verifikasi frame, kirim MP4 nya.

## Lisensi

MIT. Pakai, fork, posting tiap hari.
