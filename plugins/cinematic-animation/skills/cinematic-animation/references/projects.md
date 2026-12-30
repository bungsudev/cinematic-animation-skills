# Reusable projects

## Local sources and connected storage

Use approved project references only. For a named Google Drive folder use the connected Drive tools available on the host. Resolve parent and child names in order, check unique IDs, handle pagination and confirm target type. Fetch selected files with the supported download or export action. Keep the source ID and version privately in the working project. Reuse local bytes after verifying the version. Never put tokens, private assets or source IDs in a public distribution.

For a local or mounted synced directory, import only the requested files. Example from the skill root

    python3 scripts/production.py stage assets/stories work clock.json guide.txt clock.srt

Supply a new destination. The command verifies copied files. A local copy alone does not prove remote sync. If no connector or mount can transfer files, retain the package locally, state the specific limitation and request only the missing inputs if needed.

## Reference lock and review

Extend a story plan with optional assets mapping IDs to relative paths within the project. For an entity with variants mapping variant names to asset IDs, set cast on every beat where the subject appears. Map the entity ID to the chosen variant. Give a transition reason when switching variants even after an absence. See assets/stories/clock.json. Store multiple views as distinct assets even when one design sheet is the main reference.

    python3 scripts/production.py lock work/clock.json --lock work/assets.lock
    python3 scripts/production.py review work/clock.json --lock work/assets.lock

Hash the approved files once per revision. Review before render and delivery. Keep the existing lock when testing a revision. Make a new lock only for approved changes. The optional beat fields framing, focus, location and motion describe shot scale, center of interest, setting and supporting movement. Use normalized labels for comparison. Set environment true on the plan to check for missing background direction. A nonempty hold explains intentional repetition. The compact report shows up to eight warnings. Warnings require judgment.

## Versioned handoff

    python3 scripts/production.py release work releases Clock clock.json guide.txt clock.srt assets.lock

Include code, manifest, setup instructions, permitted assets and checks explicitly. List only relative paths. Each release produces a new numbered folder with a verified source ZIP, file hashes and changed paths in manifest.json. Keep large video outputs separately unless a combined package is requested. Track dependencies from asset IDs to shots. Rebuild changed shots plus adjacent transitions. Revalidate the assembled video.

If the user requests Drive delivery, select the confirmed folder, create missing folders only as needed for that request, check for name collisions and upload via the connected file tool. Preserve earlier versions. Verify the returned parent, names, sizes and IDs or hashes. Return private links. Never change sharing without a separate request. On a partial failure retry only missing or failed files after checking the destination. Do not infer a permanent cloud destination from a previous story.
