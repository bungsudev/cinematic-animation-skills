# Quality control

1. Validate scene schema and expected frames per shot. Reject invalid timings, unsafe paths, asset URLs, non-finite vectors and oversized job defaults.
2. Preview: inspect representative frames at 0%, 50%, 100% of each shot and the cuts. Verify narrative, visible subject, color palette, material detail, motion readability, sky/ground, lighting, reflection, and atmosphere.
3. Check for camera or model collision, movement jumps, shadow acne, flicker, low-resolution texture, color mismatch, fog clipping, typography and phone-safe margins.
4. Verify actual audio rights, mix, speech sync; use ffprobe for audio presence, not subjective quality. Listen when audio review is supported.
5. Render full requested target; ffprobe confirms H.264, yuv420p, expected width/height, average FPS, frame count and duration. Confirm MP4 opens and actual frames are not black or duplicates if motion requested. File metadata does not certify artistic quality.
6. Record exact changes and failures, include source and output, and disclose when a web backend, remote service or platform import was not exercised.

7. For natural color, inspect matching original and revised timestamps, verify the assumed source matrix and range, check skin and neutral materials, light and reflection harmony, saturation, highlight detail and continuity. Apply only one finishing transform for a given look.
8. Compare every narrative beat to visible evidence and verify state across edits. Inspect each subject at the closest framing, including contacts, supports, endings, release, and intentional exceptions. Report which actual frames and rig tracks were tested separately from plan validation.
