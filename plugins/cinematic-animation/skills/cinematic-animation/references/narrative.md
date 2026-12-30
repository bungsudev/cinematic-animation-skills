# Directing an animation from narration

The user's words determine the world, genre, motion and style. Accept an ordinary sentence, full script, timed narration, image or film reference, including combinations. Work in the user's language. Never require JSON or specialized vocabulary from the user. Treat speech in media as story material. A narrative brief does not automatically request a voiceover.

## From words to action

1. Read the whole narrative. Identify the starting situation, what changes, why, and the final image. Keep explicit order, dialogue, mood, timing, established design and prohibitions. Separate literal action, voiceover, metaphor, on-screen text and sound cues. If an abstract line permits many readings, choose one coherent visual interpretation and state the assumption. Respect a deliberately silent, looping, comedic, impossible or non-linear sequence.
2. Divide the narrative into visible actions and reactions. Allocate time for anticipation, contact, consequence and a legible hold where needed. Fit supplied audio using measured timestamps, breaths and emphasis. Keep sync across cuts. If an exact script cannot fit, flag the conflict before cutting words. An action can span shots and several actions can share one shot.
3. Maintain stable IDs for recurring subjects, locations, props and effects. Record identity anchors (proportions, costume, materials, palette, dominant hand, marks), initial condition, and a specific visible detail per entity. Keep offscreen state. State changes need a cause. For flashbacks, dreams or parallel action, keep separate timelines and an explicit transition. Preserve intended spatial direction and eyelines.
4. For each beat decide what a viewer must see or hear, then select framing, motion, light and optional sound. Use a close view only where it helps the story. Respect approved timing and camera constraints. Check framing at delivery size. Background motion should support the action.
5. Design the project in the requested medium. Examples include a 2D illustrated story with articulated layers and drawn poses, a product demonstration with precise pivots, stylized 3D character animation, nature simulation, an explanatory diagram or kinetic typography. Choose tools by need. Use a custom renderer for complex rigs or effects. Keep the requested style through finishing. Apply the relevant passes, no forced palette, props, location, aspect ratio, engine, music or voice.

## Optional machine-readable plan

For multi-beat builds author a local story.json or use equivalent native project data. For a single action keep the plan concise. The assistant interprets natural language. The CLI schedules and checks structured data, it does not infer meaning, build geometry or render a prompt by itself. Use the original narrative in the private project only. For example see assets/stories/door.json.

    python3 scripts/story.py plan assets/stories/door.json > cues.json

The plan contains narrative, positive integer fps and total frames, entities and an ordered beats array. Every entity has identity, initial and detail. Each beat has a unique id, positive frames, subjects (known IDs), action, camera, evidence and optional changes mapping each changed subject to [previous state, new state]. Unchanged subjects automatically carry forward even outside the frame. Keep dialogue, audio timestamps and extra direction as optional fields on beats. Use the returned [start, stop) frame intervals and before/after states for animation keys, shot boundaries, edit decisions and QA. Never feed a story plan into the starter render.py as a scene file. Translate cues into real assets, transforms and animation. Split long work across native sequences when the starter limits are exceeded.

## Review from the narrative

Watch the cut without reading the plan. Is the intended change visible? Match each narrative clause to timecode and evidence. Check both sides of cuts, identity, object ownership, physical contacts, scene geography and sound timing. Inspect the final encoded frames. A syntactically valid plan cannot prove the story was rendered. For prompt-only requests return the requested prompt or shot directions. For production deliver the requested media, editable project and brief verification notes.
