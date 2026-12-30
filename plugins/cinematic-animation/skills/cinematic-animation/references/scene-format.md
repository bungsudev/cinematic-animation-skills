# Scene JSON v1

The engine input is a constrained scene specification, not a prompt. The skill converts text or reference observations into this JSON or a custom scene source. See assets/examples/harbor.json.

Root: title, width/height (even 64–3840), fps (1–60), shots (1–60). Total timeline <= 180 sec and 10800 frames. Shot duration is integer frames / fps; use positive duration values that resolve exactly at target FPS. IDs must be unique within their scope and contain only 1–64 ASCII letters, digits, hyphens or underscores (no spaces, decimal points or slashes). Each shot requires id, engine (blender or three), duration, camera, objects and lighting. Coordinates are Z-up meters, orientation XYZ Euler degrees, camera focal length mm (36 mm horizontal sensor). 
- camera: from/to (XYZ start/end), target (XYZ start), targetEnd optional, lens (15–120). Camera and object motion default to linear interpolation across a shot. Use manual native keyframes for sophisticated tracking.
- lighting: world RGB linear [0–1], worldStrength [0–5], sun direction via rotation degrees, sunColor, sunStrength, points list of {position, color, power, radius}; optional fog [0,0.1] and bloom boolean.
- objects: id + shape box/sphere/cylinder/cone/plane, position, size (full XYZ extents, not radius), rotation optional, material, moveTo optional, rotateTo optional.
- material: color (RGB 0–1), roughness, metallic, bump (meters), noiseScale, emission (0–10). Use Noise/Bump in Cycles. Use the optional variation control below for procedural surface detail in Three. No implicit texture download.
- Audio is a separate authorized local file passed with --audio. Render output directories must be new and absolute/relative paths are explicit. 

## Optional realism controls

See `assets/examples/warm-night.json`. Preserve existing inputs by omitting optional keys.

| Property | Range | Effect |
|---|---|---|
| material.variation | 0–1, default 0 | Modulate base color and roughness in object space in Cycles, UV space in Three. On Three, a positive value enables bump when bump is set. UV aspect is approximate on curved or differently oriented faces. |
| lighting.exposure | −5 to 5 stops | Offset the renderer exposure. Match the result visually across engines. |
| lighting.sunAngle | 0–45 degrees | Set Cycles sun angular diameter for softer shadows. |
| lighting.samples | Integer 1–512 | Set Cycles final samples, default 32. Preview caps at 8. |
| lighting.shadowCenter | XYZ | Center the Three directional shadow volume on the subject, default origin. |
| lighting.shadowExtent | 0.1–1000 m | Choose half-width of the Three shadow volume, default 30. Include the complete motion. |
| lighting.points[i].castShadow | Boolean | Default on for Cycles and off for Three. Enable on up to two Three point sources. Use point radius for penumbra in Cycles. |

Three raster shadows have sharper edges than Cycles area shadows. Use native assets when silhouettes, calibrated normal maps or reflections are important. The control for each engine only affects that engine.

## Extra controls in v0.5.0

For Blender only, set camera.ease to true for smooth acceleration and braking. Use camera.via as a quadratic Bézier control point [x,y,z] to bow the path. It is not a waypoint. Each object may add a cycle with amplitude [x,y,z] in meters, integer cycles per shot and optional phase in turns from 0 to 1. Use at least four frames per oscillation. Combine with moveTo for a moving base, or keep a fixed base to loop. Check all other tracks before promising a seamless loop. For optional surface, light, grass, volume and lens controls see look.md.
