# Audio, captions and review

## Speech first

Use the user's selected recording, including ElevenLabs exports, and the corresponding script. Measure it before rendering. Keep natural breaths and emotional turns. For voiceover use reactions, for visible dialogue animate speech shapes from actual phoneme timing. Never assume lip sync from a subtitle. Choose narration, ambient sound, Foley and silence by story. If composing an effect prompt, respect the target length limit. Keep speech intelligible and check the mix for clipping.

    python3 scripts/media.py timing voice.mp3 --srt voice.srt --fps 24 --out cues.json
    python3 scripts/media.py align story.json cues.json

The timing file contains target frames rounded up to retain the end of speech. SRT is optional. UTF-8 SRT cue numbers are assigned in reading order from one. Reference them as a list of integers in each beat's subtitles field. A cue can span multiple shots. Align requires equal frame rate, sufficient length, temporal overlap and full cue assignment. Pauses need no text. Match each key action to the appropriate spoken word by listening. This tool does not transcribe audio. If needed, use authorized timed transcription or time the supplied script manually. Do not invent measured timings.

## Final assembly

    python3 scripts/media.py finish silent.mp4 new.mp4 --audio voice.mp3 --srt voice.srt --burn
    python3 scripts/media.py check new.mp4 --need-audio --aspect 9:16 --frames 72

FFmpeg and ffprobe are required. Use a fresh filename. An audio argument replaces the track. Supply a pre-mix if preserving other sound. Omit audio to retain existing compatible sound. Audio starts at zero and shorter tracks are padded. Extend the picture for longer speech. Use aligned zero-start constant-rate MP4. With SRT, default to a switchable mov_text track, or use --burn for visible captions with libass and an installed font. Edit the style for native scripts or platform overlays. Review the longest lines and both cuts at phone size. Keep essential subjects and text away from platform controls. Inspect end credits and audio in the actual encoded output.

## Seamless loops and QA

For loops match composition, pose, light, particle seeds and velocities at conceptual time T and 0. Sample [0,T) to avoid a duplicated endpoint, unless the exact final image must match. Test the cut twice at normal speed and in slow motion. Check audio seams separately for clicks and cut-off words.

    python3 scripts/media.py check loop.mp4 --loop --limit 8

Check decodes the entire picture at 64 × 36 and compares first and last mean absolute RGB difference on a 0–255 scale. Adjust threshold only for a justified motion or style. It cannot prove smooth motion or sound. Inspect dark or frozen intervals and timing warnings. A deliberate hold or fade may be valid. Verify full-size details on representative frames. Check returns nonzero on failed constraints.
