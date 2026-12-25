# Tests

Set-up once: `npm install` in this folder, and a Chromium for Playwright (paths are at the top of `engine/shot.mjs` and `creatures/g.mjs`).

- `node engine/shot.mjs engine/doorways.mjs`: side play of the body in every doorway, and drift while standing.
- `node engine/shot.mjs engine/stopping.mjs`: coasting after the key is released, side drift on slopes.
- `node engine/shot.mjs engine/play.mjs`: walking, jumping, doors, swimming, climbing.
- `node engine/shot.mjs engine/walk.mjs`, `w2` to `w6`, `tour`: reach all rooms.
- `engine/stop-sliding.patch`: tested fix for the coasting. Apply in the repository root with `patch -p0 js/player.js tools/tests/engine/stop-sliding.patch`.
- `creatures/two.sh id1,id2`: a creature in the real viewer, two angles and the face.
- `creatures/chop.mjs`: stab, cut an arm and the head off, look at the blood.
