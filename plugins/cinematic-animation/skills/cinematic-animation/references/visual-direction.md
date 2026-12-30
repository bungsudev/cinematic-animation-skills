# Ten-pass director checklist

| Pass | Build | Inspect |
|---|---|---|
| Geometry | Reference scale, hierarchy, bevels, silhouette, layered near/mid/far geometry, small purposeful details | No floating props, impossible intersections, giant texture scale |
| Base color | Material-specific colors, natural variation, restrained palette | Readable even without dramatic lighting; no random noise |
| Surface normals | Use normal maps (tangent space, non-color) or procedural bump for microdetail | Correct direction, low strength, no inflated geometry |
| Roughness | Non-color roughness, material-dependent variation; metalness near 0 for dielectric, near 1 for bare metal | Wet asphalt glossier than dry, concrete rough, highlight widths believable |
| Reflection | Trace or environment/planar capture with valid occlusion; physically motivated water ripples | Object/lighting appears correctly in reflection; no fake mirror where physically wrong |
| Light | Motivated key, fill, practicals, sky color, contact shadows; warm 2700K practicals only when requested | Subject clear, clipping minimal, believable pools of light |
| Motion | Animate per frame from seconds, multiple offsets and speeds, avoid repetitive phase | Contact, trajectories, entrances/exits, continuity |
| Atmosphere | Volume/height fog, rain or haze as appropriate, depth separation | Details preserved; weather consistent across cuts |
| Camera | Choose objective (establishing/subject/focus/reveal), lens 24–70mm or FOV equivalent, easing and target tracking | No unintended collision, horizon drift, crop, or jerky acceleration |
| Post | Color management, highlight roll-off, selective glow, optional DOF/motion blur | No blown text or crushing blacks, continuity across engines |

For image reference: identify composition, palette and lighting separately from geometry; don't promise hidden geometry fidelity. For video: note timestamps, cuts, direction of motion, and distinguish reference timing from the planned original story. For narration scripts: estimate timing from actual recorded/generated speech where available; reserve handles between beats. Match user voice and language, do not replace content with generic visuals.

Cinematic realism is not a preset. A primitive box is appropriate for an anonymous distant building, not a close-up hero object. Use higher-res geometry/materials at foreground and reduce off-camera cost. The starter engine has procedural bump/noise, physically based surfaces, warm lights, point lights and basic animation; complex assets and simulation are extension work.
