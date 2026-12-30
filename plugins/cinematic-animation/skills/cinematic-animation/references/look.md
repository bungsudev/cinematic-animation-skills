# Ten independent Blender controls

Use only effects that suit the story. All parameters are optional. For the Blender starter run `python3 scripts/render.py render assets/examples/dusk.json --out review --preview`. This six-frame mini scene demonstrates controls in meters with Z up. Rebuild the geometry for a new scene. The Three starter supports basic material variation, bump and lights. Use custom shaders or native effects for unsupported controls. Preserve flat or graphic styles.

| Technique | Implementation and visual check |
|---|---|
| 1. Subtle variation per roof tile | Give each object a stable integer material.tintSeed. Add variation 0.15–0.5 and noiseScale 15–50. Ensure individual hues stay related and do not change between frames. |
| 2. Single side softbox | Set lighting.softbox with position, target, size, color and power. Lower sunStrength so the area key dominates. Check soft contact shadows and falloff. |
| 3. Rough stone | Set material.bump in meters, noiseScale according to object scale and roughness near 0.7. Inspect grazing light. |
| 4. Scattered grass | Give a plane scatter with count, height, seed and optional wind 0–1. The mesh varies rotation and height, keeps roots attached and animates tips. Avoid paths with separate planting zones. |
| 5. Varied gloss | Set material.variation around 0.6 and roughness around 0.45. Move a reflection across polished and dull areas. |
| 6. Clear shallow water | Use a closed box with transmission 1, ior 1.333, roughness 0.03–0.08 and minimal bump. Model stones and a bed within or below the water. Refraction uses transmission for camera rays and approximate transparent shadows. |
| 7. Warm practicals | Pair emissive geometry with nearby warm lighting.points. Keep the bulb readable at twilight. |
| 8. Backlit steam | Place a sphere with steam density 0.2–5 above the source. Add a point behind it. The bounded volume uses rising procedural noise, not fluid simulation. |
| 9. Miniature focus | Set camera.fStop and animate target or targetEnd. A smaller number narrows focus. Check that the narrative subject stays sharp. |
| 10. Bloom and split tone | Enable lighting.bloom and optionally lighting.splitTone 0–1 for teal shadows and amber highlights. Start low and check neutrals. Omit split tone when using an equivalent finishing grade. |

Render at final samples to judge water and volume noise. The example is intentionally short for diagnostics. In hand-drawn work translate techniques into palette, edge control and layers only when useful.
