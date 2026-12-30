# Animation 0.5.0

The local suite passed 61 tests, including 22 new tests of asset changes, identity transitions, shot repetition, environment notes, archive revisions, malformed subtitles, timing, camera paths, visual options, loop comparison and media streams. Run `python3 -m unittest discover -s tests -v`. The FFmpeg integration case skips when its tools are absent.

Blender 4.3.2 rendered the dusk example at 672 × 448 using 42 samples and the linked motion preview at 320 × 180. A separate two-frame render verified log capture. The miniature example is a diagnostic clip. Transparent shadow rays approximate shallow water and the steam uses a moving noise field. Noise may remain in reflections and volume.

The product story passed a three-cue alignment check. Synthetic test media exercised embedded and burned subtitles at 360 × 640. A short educational loop was planned independently. The seam metric assesses endpoint similarity, not perceptual smoothness, facial identity or audio continuity. Reference hashes identify changed files, not visual resemblance.

The release targets ChatGPT, Claude, Claude Code and GitHub. A local installation check does not establish hosted marketplace acceptance, cloud service availability or successful transfer to a connected Drive. No personal recordings or character sheets are included.

# Narrative animation v0.4.0

On 2026-12-30 all 39 tests passed locally, including 12 new tests of story timing, identity, state continuity, release windows, span checks, missing frames and invalid input. Run `python3 -m unittest discover -s tests -v` from the repository root. The supplied six-second 2D story rendered 144 frames at 960 × 540, 24 fps. Selected frames were reviewed. The illustrated example is silent. A separate fantasy story was tested through the plan stage only.

The private 3D harbor project used the same motion checker on selected marker tracks across 360 frames. Its 34 constraints passed. Such checks cannot detect every mesh collision or artistic issue. The private project is distributed separately. The portable release was tested locally. Claude installation, public GitHub publication and hosted CI have not been tested.

# Natural Color v0.3.0 — verification

Test date: 2026-12-30 (Asia/Jakarta).

- 27 unit/integration tests passed (18 inherited plus 9 Natural Color tests). All five bundled scenes passed validation. Tested neutral colors, red compression, bounded values, exact LUT generator reproducibility, zero-strength identity, source matrix/range handling, HDR rejection and a tagged MP4 round-trip with byte-identical audio packet hash.
- The 15-second harbor v2 video was used for a full local Harbor Night grading check. Matched frames in all three shots were visually inspected. The output had 1080×1920 pixels, 360 frames at 24 fps, duration 15.000 s, BT.709 matrix/transfer/primaries and limited range. The input was an untagged render read using the documented historical BT.601 limited-range assumption. Encoded AAC audio payload hash was identical. The private review media is not bundled.
- The included warm-night example was rendered with Blender in preview mode, 4 frames, 384×216, 8 fps. FFprobe confirmed Rec.709 matrix/primaries, sRGB transfer and limited range. The Balanced grade accepted this tagged video and retained frame count, size, duration and transfer.
- This release preserves the previously tested Blender/Three/hybrid engine implementations except for explicit output color encoding. Actual marketplace installation on Claude, GitHub publication and cloud CI were not performed in this release.
- The versioned standalone skill, plugin and full repository archives are generated with scripts/package.py and checked for ZIP integrity and required files. Color LUTs are optional and only appropriate for SDR footage matching the intended look.

## Previous release tests

# Rendering tests for 0.2.0

On 2026-12-30 the updated skill passed its metadata check. All 18 unit tests passed, including controls for exposure, procedural material variation and shadowed light limits. Five bundled scenes validated. The four-frame workshop rendered in Blender 4.3.2 and with Three via Remotion in headless Chromium. Both outputs were inspected. The web test used a local loopback adapter for interface enumeration. No live app installation on Claude or external publication was tested.

## Earlier tests

# Test report — v0.1.0

Executed: 2026-12-29

## Passed
- Skill metadata validation with official skill validator.
- 13 Python unit tests: example schemas, invalid dimensions/duration/engine/vector/nonfinite data, duplicate or unsafe IDs, type and unknown-property rejection, consistency of both market manifests with plugin manifest and skill entrypoint.
- Blender 4.3.2 CPU render + FFmpeg/ffprobe: 320×180, 6 FPS, 2 frames, MP4/H.264/yuv420p. Detected Blender build without OpenImageDenoise; fixed conditional enablement and reran successfully.
- Remotion 4.0.340 bundle and React Three Fiber scene using pinned npm dependencies (all installed with lifecycle scripts disabled). Headless Chrome was downloaded through Remotion's browser tool for this test.
- Hybrid preview: Blender shot followed by Three/Remotion shot; 4 frames at 6 FPS, 320×180, H.264/yuv420p. Exact 0.667s timeline. Both render outputs inspected. The environment denied network-interface enumeration; a test-only loopback adapter for the renderer was required. This adapter is not packaged. The normal runtime expects standard local networking and a usable browser.
- Web final-format demo: 640×360, 12 FPS, 24 frames, 2s MP4 (silent by design). Initial review found diagonal shadow artifacts; adjusted shadow-map resolution and bias, rerendered and inspected representative frames. It is a simple miniature-style technical demo, not a photorealistic benchmark.
- Independent forward test: using a new Indonesian prompt for a coffee kiosk in rain (not the bridge or harbor example), generated an original 1080×1920, 24 FPS, 3-second scene with 64 objects and a 72-frame validated timeline. Refined the documentation on valid object IDs. No render requested for that test.
- ZIP archives checked using ZIP CRC validation, and manifest paths checked locally.

## Evidence
- examples/hybrid-smoke.mp4 and hybrid-smoke.qa.json: brief functional proof (before subsequent shadow tuning).
- examples/twilight-harbor-demo.mp4 and twilight-harbor-demo.qa.json: longer web demo after visual QA.
- examples/harbor-web.json: editable scene producing that demo.
- examples/coffee-kiosk/: new validated prompt-derived scene, generator and shot plan.
- Full sample project sources and npm lock are bundled. No tutorial media or copyrighted soundtrack is included.

## Not verified
- Installation/import of the **plugin** ZIP in a signed-in ChatGPT workspace or the Claude Code marketplace, GitHub Actions execution, Docker image build, cloud deployment, or local Mac render. These require the relevant accounts/runtime. A personal ChatGPT skill installation is distinct from plugin import.
- High-resolution photoreal cinematic render, 30–180s full-length projects, complex models, character rigs, exact cross-engine matching, planar reflection shader and audio mixing beyond a separate audio track. Blender preview with few samples can be visibly noisy on builds lacking denoising. The web engine's basic PBR and fog do not replicate Blender's procedural shaders. Extend native engines for production shots.
- The renderer uses CPU Cycles and a software GL web default for portability. Speed varies by scene/GPU/CPU. Test preview and estimate resource costs before high-resolution render.

