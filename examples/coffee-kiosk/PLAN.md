# Kios kopi setelah hujan — 3 detik
- Target 1080 × 1920 (9:16), 24 fps, 72 frame, Blender, tanpa track audio karena tidak diminta.
- Shot tunggal 0–3 s: kamera dari sudut kanan depan bergerak mendekati konter, menonjolkan genangan dan pendar lampu hangat saat senja biru. Set semi-realistis: atap seng dan kanopi, papan kayu, mesin espresso, gelas, bangku, kios tetangga dan tetes air yang turun dari talang.
- Material: aspal basah (roughness .25), genangan .025, dinding kasar, kayu bertekstur, seng metalik. Pencahayaan ambient biru dan lampu praktikal hangat. Kabut sangat tipis, bloom ringan. Gerak tetes air sederhana, tidak simulasi.
- Rencana QA: periksa framing dan refleksi frame 1, 36, 72; bila diminta, render preview terlebih dahulu. Tidak ada gambar/video yang dirender karena permintaan eksplisit.

## Jalankan saat siap
```bash
SKILL="../../plugins/cinematic-animation/skills/cinematic-animation"
python3 "$SKILL/scripts/render.py" doctor
python3 "$SKILL/scripts/render.py" validate ./scene.json
python3 "$SKILL/scripts/render.py" render ./scene.json --out ./preview --preview
python3 "$SKILL/scripts/render.py" render ./scene.json --out ./final
```
