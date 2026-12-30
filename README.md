# Cinematic Animation Skills

**Pemilik** · [@bungsudev](https://github.com/bungsudev)

**One Agent Skill, two plugin marketplaces, local and cloud rendering.**  
**Satu skill lintas AI untuk animasi 2D dan 3D dari narasi.**

Version **0.5.0** · Portable Agent Skills + Blender / Remotion / Three.js + FFmpeg

## Pembaruan 0.5.0

Gunakan narasi, naskah, gambar, video atau rekaman suara sesuai proyek. Contoh bawaan hanya untuk belajar dan pengujian. Karakter, gaya visual, durasi dan lokasi mengikuti permintaan. Asisten menyusun arahan dan kode, lalu menjalankan alat yang tersedia di komputer atau lingkungan cloud.

| Kebutuhan | Panduan di folder skill |
|---|---|
| Acuan tokoh, variasi sudut, latar dan gerak pendukung | references/direction.md |
| Waktu narasi, subtitle, pemeriksaan video dan loop | references/media.md |
| Aset, Google Drive melalui konektor, versi dan ZIP | references/projects.md |
| Sepuluh pengaturan visual untuk Blender | references/look.md |
| Simulasi kontak dan detail tiap objek | references/detail.md |

Untuk menghemat token, panduan utama dipangkas dari 1.248 menjadi 352 kata. Referensi dibuka sesuai kebutuhan. Skrip menyimpan log tiap bidikan, menyajikan ringkasan pemeriksaan dan membatasi peringatan di layar. Penghematan aktual bergantung pada tugas.

### Uji cepat

Gunakan Python 3.10+ dan direktori keluaran baru. Dua langkah pertama setelah penetapan SKILL cukup memakai pustaka standar. Pemeriksaan film memerlukan FFmpeg dan ffprobe. Render miniatur memerlukan Blender 4.x dengan Cycles.

```bash
SKILL=plugins/cinematic-animation/skills/cinematic-animation
python3 "$SKILL/scripts/production.py" lock "$SKILL/assets/stories/clock.json" --lock out-clock.lock
python3 "$SKILL/scripts/production.py" review "$SKILL/assets/stories/clock.json" --lock out-clock.lock
python3 "$SKILL/scripts/media.py" check examples/Embun.mp4 --frames 144 --aspect 16:9
python3 "$SKILL/scripts/render.py" render "$SKILL/assets/examples/dusk.json" --out out/dusk --preview
```

Lihat `examples/dusk-study.mp4` untuk uji enam frame. Adegan ini menggunakan variasi warna genteng, softbox, permukaan batu, rumpun rumput, perubahan kilap, air dangkal, lampu senja, uap, fokus miniatur dan pewarnaan bayangan serta sorotan. Setiap teknik bisa dipilih secara terpisah.

### Paket rilis

| Tujuan | Nama unduhan versi 0.5.0 | Nama lokal hasil package.py |
|---|---|---|
| GitHub | cinematic-animation-skills-v0.5.0.zip | cinematic-animation-skills.zip |
| ChatGPT | cinematic-animation-plugin-v0.5.0.zip | cinematic-animation-plugin.zip |
| Claude atau impor skill langsung | cinematic-animation-skill-v0.5.0.zip | skill.zip |

Claude Code juga dapat memakai marketplace pada paket GitHub. ZIP berisi kode dan panduan. Model AI, perangkat lunak render, kredensial dan penyimpanan cloud terpisah. Gunakan konektor Google Drive yang tersedia atau folder yang telah tersinkron di komputer. Pastikan tujuan sebelum mengunggah aset. Panduan tidak menetapkan folder pribadi bawaan.

## Animasi dari narasi · v0.4.0

Cukup berikan narasi dalam bahasa sehari-hari. Contoh perintah

> Buat animasi 2D enam detik. Pagi di kolam. Setetes embun membesar di ujung daun, jatuh ke air, lalu riaknya mengayun bunga teratai.

Asisten menerjemahkan narasi menjadi tindakan, durasi, perubahan keadaan, arahan kamera dan kode khusus. Detail mengikuti subjek, mulai dari pijakan, genggaman, cahaya, rambut, roda dan sambungan hingga aturan dunia fantasi. Cerita baru memerlukan gambar atau kode gerak baru. Mengganti teks di berkas contoh saja tidak akan menghasilkan cerita lain.

Lihat `examples/Embun.mp4` untuk contoh hasil. Untuk mencoba secara lokal gunakan Python 3.10+, Pillow 10+, FFmpeg dengan libx264 dan ffprobe. Dua perintah pemeriksaan hanya memerlukan Python.

```bash
SKILL=plugins/cinematic-animation/skills/cinematic-animation
python3 "$SKILL/scripts/story.py" plan "$SKILL/assets/stories/door.json"
python3 "$SKILL/scripts/story.py" audit "$SKILL/assets/stories/contact.json"
python3 "$SKILL/scripts/dew_demo.py" Embun.mp4
```

The narrative and detail guides live in references/narrative.md and references/detail.md inside the skill. The plan tool validates explicitly recorded transitions. The motion checker evaluates supplied samples. Both still require visual review. For custom illustration, see scripts/animate.py and the original dew_demo.py inside the skill.

## Natural Color (v0.3.0)

The default workflow for realistic scenes now includes material-specific color, balanced ambient and practical light, consistent exposure and color-space checks, and matched-frame review. Two optional display-referred SDR LUTs are bundled. Balanced is a gentle general-purpose correction. Harbor Night reproduces the Pelabuhan V3 finishing look for suitable industrial night scenes. Their strength ranges from 0 to 1. The starter render output now carries explicit Rec.709 matrix/primaries and sRGB transfer metadata.

```bash
SKILL=plugins/cinematic-animation/skills/cinematic-animation
python3 "$SKILL/scripts/natural.py" grade input.mp4 natural.mp4 --preset balanced --strength .5
python3 "$SKILL/scripts/natural.py" lut night.cube --preset harbor-night --strength .6
```

For untagged SDR sources use explicit proven matrix, range and --assume-sdr. See the skill's references/natural-color.md. Audio packets are copied when compatible with MP4. Convert HDR, log or non-Rec.709 primaries before applying an SDR LUT. Review the picture at the same timestamps before and after grading.

## Install once, use everywhere

| Distribution | File/entry | Runtime |
|---|---|---|
| GitHub repository | `cinematic-animation-skills.zip` | Source, tests, CI and Docker |
| ChatGPT/Codex plugin | `cinematic-animation-plugin.zip` | Plugin containing the skill; engine access depends on runtime |
| ChatGPT/Claude custom skill | `skill.zip` | Skill instructions and bundled code |
| Claude Code plugin | `.claude-plugin/marketplace.json` | GitHub marketplace, local tools |
| ChatGPT/Codex marketplace | `.agents/plugins/marketplace.json` | Admin workspace GitHub import or supported desktop marketplace |

### 1. GitHub

Clone the project with an account that has access.

```bash
git clone https://github.com/bungsudev/cinematic-animation-skills.git
cd cinematic-animation-skills
```

Keep private media, credentials, personal project files and generated dependencies outside this distribution. The bundled demonstration videos are test fixtures.

### 2. ChatGPT

**Direct skill:** Plugins → Skills → Add → Upload from your computer → select `skill.zip`. Enable and invoke `@cinematic-animation` if available, or mention Cinematic Animation in natural language.

**Plugin ZIP:** Plugins on the web → Add ZIP file (when offered), or eligible workspace admin → Admin Console → Plugins → Add → Upload plugin → select `cinematic-animation-plugin.zip`.

**GitHub updates:** eligible workspace admin → Admin Console → Plugins → Add → Import marketplace. Source = `https://github.com/bungsudev/cinematic-animation-skills`; Path blank; Branch main (or blank to use default branch). Authorize GitHub, review import and set the workspace installation policy. Use Sync now for immediate refresh when available. Imported ZIP copies do not track GitHub; import the marketplace for ongoing sync.

The plugin deliberately has no required MCP endpoint, app credentials or post-install hooks. It works as a skill-only plugin where supported. A browser-only chat might lack a renderer or the ability to install packages; then it can produce an editable project and instructions for the external render worker instead. Public-directory publication, workspace installation and platform scans are governed by account policies; they are not guaranteed by this repo.

### 3. Claude Code

In a Claude Code session, run the following commands.

```text
/plugin marketplace add bungsudev/cinematic-animation-skills
/plugin install cinematic-animation@cinematic-animation-skills
/reload-plugins
/cinematic-animation:cinematic-animation Buat video 3D pelabuhan malam hari berdurasi 15 detik.
```

If GitHub is private, configure authorized Git access first. For local-only development from the repository root:

```bash
claude --plugin-dir ./plugins/cinematic-animation
```

Claude web/desktop custom Skills (where enabled): upload `skill.zip` in its skills settings. This is separate from installing a Claude Code marketplace. Code execution and local render availability vary by product surface.

### 4. Render locally (Mac/Linux)

Requirements: Python 3.10+, Blender 4.x, FFmpeg/ffprobe. For Web/Hybrid: Node.js 22 LTS, npm and Chromium or a Remotion-managed browser. On macOS install Blender from its official site and use Homebrew (if installed) for `ffmpeg`, `node@22` and Python; set BLENDER if not on PATH. Install third-party dependencies only after review.

```bash
SKILL=plugins/cinematic-animation/skills/cinematic-animation
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender # Mac app path only; omit on Linux
python3 "$SKILL/scripts/render.py" doctor
python3 "$SKILL/scripts/render.py" validate "$SKILL/assets/examples/harbor.json"
python3 "$SKILL/scripts/render.py" render "$SKILL/assets/examples/smoke.json" --out renders/blender-smoke --preview

# Web/Hybrid: use a reviewed lockfile and no lifecycle scripts
(cd "$SKILL/assets/web" && npm ci --ignore-scripts --no-audit --no-fund)
# Optional: export CHROMIUM=/path/to/Chrome-or-Chromium
python3 "$SKILL/scripts/render.py" doctor
python3 "$SKILL/scripts/render.py" render "$SKILL/assets/examples/three-smoke.json" --out renders/web-smoke --preview
python3 "$SKILL/scripts/render.py" render "$SKILL/assets/examples/hybrid-smoke.json" --out renders/hybrid-smoke --preview
```

Use a **new output directory** for each run. Inspect frames and `qa.json`. For the full original harbor scene, render `harbor.json` without `--preview`; it is more expensive. Add `--audio /path/to/authorized.wav` for a separate audio track. Render output contains `scene.json`, PNG frames, native Blender .blend where applicable, `video.mp4`, and QA metadata.

### 5. Cloud worker

Docker runs the same CLI without relying on a service-specific video API. Build and verify on a trusted machine:

```bash
docker build -t cinematic-animation:local .
mkdir -p renders
# Mount a directory writable by container UID 1000 (node).
docker run --rm cinematic-animation:local doctor
docker run --rm -v "$PWD/renders:/work" cinematic-animation:local render /app/skill/assets/examples/hybrid-smoke.json --out /work/smoke --preview
```

For a custom project mount its input directory read-only at /input and pass /input/scene.json. Keep work private; do not expose the container as an unauthenticated public render endpoint. This is an offline batch worker, not a hosted MCP service. GitHub Actions includes CI and a manual "Render a trusted repository scene" workflow; it renders committed JSON to a downloadable action artifact. Private assets must remain in an approved private location. Review compute time and runner costs before full renders.

## Usage examples (AI)

- "Gunakan @cinematic-animation. Buat animasi 3D warung Madura sehabis hujan, 30 detik, 9:16, buat source dan MP4."
- "/cinematic-animation:cinematic-animation Buat video edukasi animasi tentang perpindahan panas; 45 detik; pakai elemen 3D dan teks."
- "Analisis gambar referensi saya, buat shot list, bangun scene orisinal dengan warna dan angle yang sesuai, preview dulu lalu render."
- "Review MP4 ini dan benahi roughness, pantulan, kamera, pencahayaan dan pacing."

The AI is responsible for understanding free-form input and authoring the scene/code. The CLI consumes **validated JSON**, not an arbitrary text prompt. It is not a generative video model, character rigging system or a full Blender replacement. It has a starter geometry vocabulary (box, sphere, cone, cylinder, plane) and 3D procedural material/lighting/motion support; extend native scripts for photorealism, GLB, rigs, collisions, custom shaders, planar reflections, title graphics and complex simulations. The Remotion engine intentionally uses simpler materials and fog. Audio is optional, supplied separately; no protected soundtrack is bundled.

## Repository structure

```text
.agents/plugins/marketplace.json      # ChatGPT/Codex GitHub marketplace
.claude-plugin/marketplace.json       # Claude Code marketplace
plugins/cinematic-animation/
  plugin.json                        # Portable OpenAI/Agent Plugins manifest
  .claude-plugin/plugin.json         # Claude Code manifest
  skills/cinematic-animation/
    SKILL.md                         # Shared skill
    agents/openai.yaml               # ChatGPT/Codex skill UI metadata
    references/                      # 10-pass method, scene schema, engine selection, QA
    scripts/render.py                # CLI: doctor, validate, render, ffprobe QA
    scripts/production.py            # Asset checks, shot review, project archives
    scripts/media.py                 # Audio, subtitles and loop inspection
    scripts/motion.py                # Curved paths and secondary motion
    scripts/blender_scene.py          # bpy renderer
    assets/web/                       # React Three Fiber, Remotion renderer, npm lock
    assets/examples/                  # Original and smoke scene JSON
tests/                               # Validation and manifest tests
.github/workflows/                   # CI, package and on-demand cloud render
Dockerfile                           # Reproducible worker recipe
scripts/package.py                   # Generate repo/plugin/skill ZIPs
docs/                                # Platform details and test report
```

## Developer workflow

```bash
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

Update the skill and both plugin manifests' version before release, update marketplace version, run CI, inspect output, then publish a GitHub release and ZIP files if desired. Never commit node_modules, private media or credentials.

Try the included original demo at `examples/twilight-harbor-demo.mp4` and prompt-derived source at `examples/coffee-kiosk/`.

See [docs/TESTING.md](docs/TESTING.md) for actual test results and known limitations, and [docs/INSTALLATION.md](docs/INSTALLATION.md) for source links and setup details.

## Version 0.2.0 • Earlier rendering improvements

For a warm scene with cast shadows and textured surfaces, start with the small workshop example in the skill's assets/examples/warm-night.json. The skill's references/realism.md and references/scene-format.md describe the controls. Choose the Blender engine for soft shadows or switch the example to three for real-time raster materials. Keep shot timing, audio and camera paths when revising a look.

Run the test suite with `python3 -m unittest discover -s tests`.
