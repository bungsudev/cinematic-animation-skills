# Engine selection

| Backend | Best for | Runtime | Limitations |
|---|---|---|---|
| Blender | Modeled environments, PBR, procedural textures, realistic reflection, volume, camera work | Blender 4.x headless + FFmpeg | CPU render time; complex rigs/assets require custom bpy code |
| Three/Remotion | Timeline-driven React scenes, simple PBR and animated 3D diagrams | Node/npm + project web dependencies + supported Chrome/Chromium | Starter has UV variation, bump and shadow maps. Extend it for true planar reflection or imported GLB; extend scenes as needed |
| Hybrid | Multiple shots using either backend, common canvas/FPS; FFmpeg concatenates losslessly at frame level from PNG sequence | Both where selected; FFmpeg | No automatic visual parity; align palette, lighting, projection and framing |

Use explicit shot.engine = blender or three. Hybrid timeline renders each shot independently, then assembles PNG sequences at a common frame rate. It is not a single shared 3D scene or realtime render bridge. Blender uses Cycles CPU, with bounce limits for efficiency. Preview uses lower resolution and sample count. For true water reflection Blender traces material reflection; the starter does not implement a raster planar reflector. For full custom Remotion, extend assets/web/src. For full custom Blender extend scripts/blender_scene.py or create a separate .blend/renderer; preserve the accepted contract and QA.

Local macOS: install Blender/FFmpeg/Python and Node if desired; ensure binary paths or set BLENDER=/Applications/Blender.app/Contents/MacOS/Blender. Cloud: run packaged Docker image or CI workflow on a trusted worker. A GitHub repo only distributes source, it does not supply a renderer to a chat session. If chat cannot run local files, transfer the project to a permitted worker; do not expose arbitrary execution endpoints. 

## Custom 2D or procedural stories

Use Python 3.10+, Pillow 10+ for the illustrated demo, FFmpeg with libx264 and ffprobe. From the skill directory run `python3 scripts/dew_demo.py Embun.mp4` in a writable project copy. This draws a silent six-second original scene at 960 × 540. Source timing comes from assets/stories/dew.json. The drawing script implements the actors and their actions. Swapping prose alone does not change artwork or behavior.

For a new story, place animate.py and story.py beside a new project script. Write your own `draw(cue, i, u)` returning packed RGB24 bytes. Use cue["id"] for action, i for global continuity, and u from 0 to 1 over that beat (0 for a one-frame beat). Use `from animate import render` and call `render(story_dict, draw, (width, height), "new.mp4")` with a fresh filename. Supply sRGB display colors. The helper validates timing, pipes frames to FFmpeg, probes the stream and saves to a new file on a filesystem supporting hard links. For audio, mix authorized tracks separately after rendering. Inspect final frames and audio. Do not pass custom stories to render.py, whose schema is for the Blender and Three starter backends.

## Starter execution

Use `python3 scripts/render.py validate scene.json`, then `python3 scripts/render.py render scene.json --out preview --preview`. For final, use a different folder and omit --preview. Supply --audio for authorized audio that fits. Each shot writes render.log. Inspect just the failing tail. Read qa.json only when the concise summary is insufficient. The Blender and Three starters render the validated schema. For native animation write project-specific source and use its own manifest. Use media.py for captions or a separate final mix.
