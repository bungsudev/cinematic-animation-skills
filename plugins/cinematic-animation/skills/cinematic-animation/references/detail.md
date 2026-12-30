# Detail and movement for any subject

Start from narrative evidence. Inventory foreground, middle distance and background by shot. For every visible entity ask what defines its shape, what supports it, what it touches, where its ends go, what drives its movement and which change the viewer should notice. Record one defining visible feature and one likely failure. Inspect backs, undersides and interiors exposed by motion, shadows or reflections. Resolve geometry and contacts before texture and grading.

- Close view: model silhouette, thickness, seams, fastenings, edge relief, contact deformation and functional surfaces. Keep fine detail readable at final resolution. Use clean intentional shapes for graphic work.
- Middle distance: preserve joints, scale, cast shadows and clear paths. Distant repetitions may use simplified geometry, consistent placement and time variation. Check for detached pieces, flicker and popping on level changes.
- Use separate controls for driven and following parts. Sample evaluated positions in the same coordinates and units after parenting, deformation and animation. Constrain only during actual contact. Carry velocity through cuts unless an intentional edit indicates a jump. Include approach, release, reaction and settling where appropriate.

| Subject in the narration | Detail to build and inspect |
|---|---|
| People and animals | Weight transfer, foot or paw contact during stance, knee and elbow direction, finger wrap, gaze, blinks, breath, follow-through of hair, fur, clothing or tail. Respect anatomy and intentional stylization. |
| Handheld props and furniture | Palm to handle, thumb clearance, object ownership and release frame. Locate the hinge at its pivot, allow a latch to clear, check the sweep and contact shadow. |
| Nature, food and soft matter | Leaf joins stem, stem flexes with wind, droplets detach before impact, ripples travel outwards, liquids keep a plausible level, fabric hangs at supported points. |
| Buildings, streets and products | Wall and floor junctions, thickness of openings, grounded feet and wheels, end caps, panel gaps, moving clearances, fasteners and reasonable wear by material. |
| Vehicles and moving machinery | Follow the load or force to its support. Track hub to axle, tire contact, steering and wheel travel, cylinder stroke, hose fittings and slack. For cable drives route both ends to real sockets, guides or drums. Model tangent entry and exit, curved contact, groove radius, tension, bearing mounts and a supported load. Check travel against signed angle times radius and free length plus take-up. Derive the ratio from actual reeving. |
| Fantasy and abstract stories | Define the invented rule, trigger, direction, limits and end state. Follow that rule through changes of scale, portals, particles, light, reflections and shadows. Do not add mundane hardware to a magical action. |
| 2D, text, diagrams and educational work | Line joins, anchors, occlusion order, spacing, baseline, arrows and labels, reading time, correct causal sequence and scale. Keep exact text in editable layers. |

## Optional measured checks

Use scripts/story.py audit for meaningful constraints when positions or scalar tracks can be sampled. It uses the Python standard library. Supply measured frames in order from zero. For a rig, export independent markers on the two objects in world space. For 2D use the same pixel coordinates with z=0. For long shots call audit(samples, frames, rules) with a generator. Compare the actual frame data to the visual evidence. Document units and tolerances justified by scale. Never treat test fixtures as evidence of real contact.

    python3 scripts/story.py audit assets/stories/contact.json

Each rule has unique id, kind, track a and nonnegative tol. Optional start inclusive and stop exclusive default to the entire sequence. contact checks distance from a to b against zero. distance checks a fixed span against target. clearance checks a minimum distance between two markers, not entire meshes. value compares a scalar to target, for example a measured path-length residual, opacity or timing error. For a planted foot compare its sole to a fixed ground marker for the stance interval, then release. For a rolling wheel use signed travel minus radius times unwrapped angle in radians. Do not constrain an intentionally slipping wheel or a hovering character to the ground. The CLI exits 0 for pass, 1 for a broken constraint and 2 for malformed input. Inspect the reported first_failure and adjacent frames. Repair the cause and rerun.

These tests only cover the tracks provided. Review rendered start, contact, maximum displacement, release, cut boundaries and final frames. Check silhouettes against bright and dark areas. Compare reflections and moving shadows to object paths. Report tested scope, approximation and any unreviewed behavior. A visual animation is not engineering validation.
