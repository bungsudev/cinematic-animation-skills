# Natural Color

Use this workflow by default for realistic scenes, natural color harmony, "warna lebih real" and "perpaduan warna lebih natural". Preserve the user's intentionally stylized palette. Treat Natural Color as a visual workflow. Select a LUT only if it improves the shot.

## Before rendering

- Inspect material references. Set plausible base colors independently of light color. Keep skin, vegetation, paints and neutral metals recognizable. In scene-linear rendering, distinguish sRGB color textures from linear data maps such as normals and roughness. Keep a single intended display transform, such as AgX for Blender. Avoid doubling tone mapping.
- Choose a motivated key, fill and practical light palette. For night exteriors, retain warm local lamps against restrained cooler ambient light. Reflected color should follow actual light and material. Avoid global orange, exaggerated teal shadows and oversaturated primaries. For daylight, keep neutral daylight and plausible environmental bounce. Adjust for the actual environment.
- Establish exposure and white balance across the sequence using neutral reference surfaces and the darkest and brightest representative shots. Preserve light sources, wet highlights and readable shadow texture. Keep changes consistent across moving frames and cuts. Correct geometry, materials and illumination at source when available.

## Optional finishing grade

For display-referred Rec.709 SDR, use one of these local 33³ RGB LUTs. Preserve approved camera, timing and audio. Use a tested modest strength first. A LUT cannot add physical shadows or recover clipped detail.

- **Balanced**: gentle chroma compression and highlight rolloff, preserving neutral grays. Begin around 35–65%.
- **Harbor night**: selective red/orange compression, cooler shadow separation and restrained highlights. Use for warm industrial night exteriors with the matching symptoms. Start around 35–70%. Full strength reproduces the grade selected for the Pelabuhan v3 revision. Avoid applying this look to unrelated daylight scenes, portraits, HDR footage or already graded material.

In an editor with a display-RGB 3D LUT slot, use `assets/luts/balanced.cube` or `assets/luts/harbor-night.cube` at the chosen strength. Do not apply the same LUT twice. For a new scene adjust the LUT or build a custom grade if these looks are inappropriate.

For local MP4 finishing use the script below. Input must be decoded from its original YUV matrix and range. The script checks tags, applies a tetrahedral LUT and encodes a limited-range BT.709-matrix H.264 MP4. It preserves the known SDR transfer tag or assumes BT.709 only when explicitly told untagged material is SDR. It copies compatible audio streams unchanged. It rejects HDR and non-Rec.709 primaries. Convert log, HDR, wide gamut or nonstandard sources with a color-managed pipeline first.

```bash
python3 scripts/natural.py grade input.mp4 output.mp4 --preset balanced --strength 0.5
```

Untagged input needs the matrix and levels derived from its source pipeline, plus confirmation of the SDR working space. The prior Pelabuhan v2 output used FFmpeg's untagged RGB-to-YUV BT.601 matrix and limited range, so its reproducible v3 correction uses

```bash
python3 scripts/natural.py grade Pelabuhan-Tahun-Baru-v2.mp4 Pelabuhan-Tahun-Baru-v3.mp4 --preset harbor-night --strength 1 --matrix bt601 --range limited --assume-sdr
```

Generate a custom-strength LUT without video encoding using

```bash
python3 scripts/natural.py lut night-soft.cube --preset harbor-night --strength 0.55
```

## Verify visually

Inspect the same timestamps before and after, including a dark shot, middle exposure, hot highlights, and both sides of a cut. Look for color clipping, overly gray materials, unnatural skin, shadow crush, isolated neon hues and color shifts in reflections. Inspect temporal stability and avoid auto white-balance flicker. If results worsen, reduce strength, change look or correct the source. Verify duration, FPS, dimensions, color tags, frame count and audio after export. Distinguish a display grade from physical relighting.
