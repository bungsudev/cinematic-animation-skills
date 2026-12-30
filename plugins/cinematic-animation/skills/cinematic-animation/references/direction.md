# Continuity and staging

## Any recurring subject

1. Identify the approved reference. Read its annotations, front, side, back, emotion and outfit views. Record proportions, silhouette, colors, handedness, distinctive marks, materials and allowed changes. Use the same source mesh, rig, sprite atlas, symbol or drawing guide for repeated subjects. Keep costume, backpack, damage or light states separate. Account for mirrored views. Select an explicit variant for each appearance.
2. Compare matching crops at first appearance, pose extremes, first frame after a cut and return after absence. Check silhouette at delivery size. Verify fixed design features visually even when the reference file is unchanged. If the user asks for a sheet, include labeled views, scale, expressions and optional accessories on a common baseline. Avoid invented unseen features presented as observed.
3. Use `scripts/production.py review story.json --lock assets.lock` for declared IDs, references and shot variety. See [projects](projects.md). This checks metadata and bytes. It cannot recognize a face in a render.

## Shots and environment

- Associate each narrative beat with a question the next image answers. Establish where, show the action, isolate a telling detail, cut to its consequence, hold on the reaction. Skip redundant shots. Use gaze, motion direction, the 180-degree line and visual landmarks through cuts. Change camera distance, focus, subject or point of view when revealing new information. Preserve intentional long takes.
- For a moving camera choose start and end poses, lens or orthographic scale, easing, subject clearance and horizon. A wide view can establish space, an insert can reveal a latch, and a tracked medium view can show the result. Avoid orbiting without a reason. For 2D use layer depth, original poses, pan, reveal or match cut. For diagrams keep labels anchored while attention shifts.
- Give foreground, middle and distant layers distinct purpose. Derive motion from causes. A departing bird releases a branch, passing traffic changes reflections, a vibrating machine displaces a wire. Vary phase and speed with a fixed seed. In quiet shots one shadow or a breath may suffice. Never obscure a face, product, equation or caption.
- If three similar shots recur, inspect an actual contact sheet. Change only the repetitive beats. Preserve action direction, locked audio and emotional pacing. Use a motivated hold for instruction or suspense. On revision compare original and revised thumbnails at matching times.

For custom 2D or 3D code, use scripts/motion.py. Call path(start,end,u,via=control,ease=True) for a curved transition, or cycle(origin,amplitude,index,frames,cycles=1,phase=0) for periodic secondary motion. For native Blender JSON use camera.via, camera.ease and object.cycle as described in scene-format.md.
