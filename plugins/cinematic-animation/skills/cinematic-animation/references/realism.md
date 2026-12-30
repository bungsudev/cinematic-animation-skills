# Realistic rendering and revision

## Preserve the approved edit

For a rendering revision, recover the project, camera paths, cut points, seeds and sound. Work in a new directory. If only the flattened video exists, identify which geometry can actually be rebuilt. Never describe a color grade as physical relighting. Keep camera and timing constant for before/after comparisons.

## Light and contact

- Identify one dominant light, one sky or room fill and the practical lamps that explain the pools of illumination. For a warm night start with amber lamps around linear RGB [1, .48, .19] against a low cooler fill. Retain neutral highlights and dark areas with visible texture. Avoid a global orange cast.
- Check an object resting on the ground, then raised. Its shadow should detach and shift according to light direction. Include receiver and caster at both ends of travel. Ensure nearby light sources do not shine through solid panels.
- Use Cycles for important soft shadows. In WebGL, fit the shadow frustum tightly around the action and reserve point shadows for the strongest nearby lamps. If detail floats, reduce bias. For custom OpenGL use stable world-space shadow maps, filtered depth comparisons and identical deformation functions in the color, depth and reflection passes.
- Keep glow local to bright sources. If the surface becomes white, lower source power and check light distance before reducing global exposure. Render the brightest moment and a dark moment.

## Surface and scale

Start with these approximate linear material settings. Tune against reference and framing.

| Surface | Roughness | Metallic | Bump distance in metres | Variation |
|---|---|---|---|---|
| Exterior paint on steel | 0.36–0.60 | 0–0.1 | 0.0003–0.002 | 0.2–0.45 |
| Exposed brushed steel | 0.22–0.42 | 0.8–1 | 0.0001–0.0006 | 0.15–0.32 |
| Rough concrete | 0.68–0.9 | 0 | 0.002–0.01 | 0.35–0.65 |
| Damp pavement | 0.18–0.44 | 0 | 0.001–0.004 | 0.25–0.55 |

Use modeled edge rounds, panel joints, bolts and supporting detail in close-ups. Anchor patterns to object coordinates or UVs before movement. Break repetition using object-specific offsets and wear near seams, drip paths and corners. Keep markings legible. Avoid dirtying every surface. Filter distant textures and reduce bump strength if the surface sparkles in motion.

For water, use a ray-traced or mirrored camera pass with depth occlusion. Perturb reflection sampling with at least two moving wave scales. Check the reflection follows the light and object motion. For judder or shimmering on cables and rails, render at 1.25 to 1.5 times the target dimensions then downsample once with a high-quality filter.

## Compare and verify

Use the bundled four-frame workshop example for a quick engine check. Inspect an actual rendered frame with the block on the ground and the final raised frame. For a real project extract the same timestamps from each version. Check close-ups at native resolution, at least one moving interval and the frames around every cut. Verify the MP4 and sound after encoding. State any remaining approximations.
