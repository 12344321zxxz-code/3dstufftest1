# Lessons for a general 3D engine

25 December 2026. Same text as the Claude doc "Lessons for a general 3D engine".

The engine must let a Claude instance turn an image, a map, a text or an idea into a walkable 3D place. These lessons come from one such project: *The Hole in the Oak*, a 60-room dungeon with about 115 planned creatures, built on 23 and 24 December 2026 and then shelved. Read this before you design the engine, and again before you start a world with it.

## The ten rules

1. **Finish one room and one creature first, and let the client walk it.** We finished and baked 60 rooms before his first walk. Then size, light, clutter and movement all had to change at once.
2. **Check the feel of movement before you add detail.** Sliding and sticking spoil a good-looking place faster than a bad texture.
3. **Ask for the size in terms of use.** “True to the map” gave corridors of 1.5 m. That is correct on paper and useless for combat.
4. **The source sets the amount of things.** If the text says “cavern, damp floor, pillars”, build that and stop.
5. **Dark is the default.** A room gets a lot of light only when the source or the client asks for it.
6. **One body, one skin.** A figure made of parts that overlap looks like a toy, whatever the texture.
7. **Paint light into the colour texture and keep the material matte.** Shine is for wet things and metal.
8. **Copy the anatomy of the real animal, joint by joint.** Look at photographs first.
9. **Judge the picture that the client sees,** in the real viewer with the real light, not a separate preview.
10. **Test like a careless player.** Walk off-centre, stop on slopes, scrape along walls, look at objects from below and behind.

## What the client found, and the check that was missing

All automatic tests passed, and the client still found ten faults in his first walk and first pictures. Each row is a check that the engine must run by itself.

| What he saw | Cause | Why our test missed it | Check for the engine |
| --- | --- | --- | --- |
| “I kind of slide” outside and in the sand room | The speed faded out slowly after the key was released: 16 to 19 cm of coasting on average, up to 65 cm on the sand and 2.5 m outside | The test walked from point to point and never stopped to look | Release the key at 50 points per room. Stop within 5 cm walking, 10 cm running |
| Stuck in doorways | Openings of 0.76 to 0.95 m for a body 0.52 m wide. Only 0.26 to 0.46 m of side play, and two of 35 doorways were blocked at standing height | The test body walked on the exact centre line | Push the body through each doorway in 2 cm side steps. At least 0.8 m of side play |
| Stuck on clutter | 2,358 movable objects in small rooms and 1.5 m corridors (the exact blocking objects were not traced) | Only reachability was tested | Walk each room on random lines. No stop longer than 0.3 s |
| “Not to scale” | The map says 5 feet per square and was built exactly. It felt small because corridors were 1.5 m wide and full | Nobody asked what the rooms are for | Ask for the use (walk, fight, vehicles), then set minimum sizes |
| Too much clutter and whimsy | Our own guide ordered “25 to 80 small things per room” | The guide was the fault | An object budget per room, taken from the source text |
| Too much light | Our guide said “moody but readable”. 546 baked lights, 43 of them in one cave that the book describes as bare | Each room was judged alone, in a bright preview | A light budget per room. Measure how much of the picture is near black |
| Statues and faces look bad | Heads were sculpted from mathematical shapes, with noise for detail | The previews were small | A face check at full size, next to a good game of the target era |
| See through the broken stalactite | The hanging version has no top, because the roof hides it. The same model was laid on the floor | No check for open surfaces | List open edges of each object. Every movable object must be closed |
| Monsters look like plastic toys, limbs not attached | Overlapping parts, even shine, one hue | Judged as grey models in a studio light | See Models and textures |
| A lizard with human arms | The leg was invented, not looked up | No anatomy step | Compare with photographs from the side, front and top before painting |

## From an image, map or idea to a brief

Write a one-page brief before any geometry, show it to the client in plain words, and wait for his yes. Most of the rework in this project came from things that the brief should have fixed.

The brief must hold:

- **Use:** walk, explore, fight, drive, or only look. This sets the sizes.
- **Size:** what the source prints, and what the use needs. If they differ, say so and give a recommendation. Here the map printed 5 feet per square, the client remembered 10, and combat needed 10.
- **Mood reference:** one or two named games or films, and what to take from each. “Whimsical” and “like Amnesia” lead to opposite light. Ask for it on day one.
- **Era and look:** for example “the best PlayStation 2 games”. Name three games and collect pictures of rooms and characters from them.
- **Per room or area:** what the source says is there, what it leaves open, how dark it is, how full it is, one sound.
- **What must not be there:** puzzles, enemies, magic, text to read.
- **Rights:** what may go into a public repository. Text, maps and art from a bought book may not.

**By type of input**

| Input | Do this first | Risk |
| --- | --- | --- |
| Map | Trace each room as a polygon with a number, name, height and doors. Draw it back over the map and compare | Wrong scale, walls thinner than a door frame |
| Text or PDF | One line per room with only the facts. Mark your own inventions as inventions | Your additions grow bigger than the source |
| Image | List what is visible, the camera position, the light source and the horizon. Ask what is outside the frame | A pretty front with nothing behind it |
| Idea in one line | Three short variants in words, he picks one, then the brief | You build your own taste |

The client’s memory of the source counts too. He knows that the oak stands on a hill, although this copy of the book only calls the place an open glade. Build the hill, and mention the difference in one line.

## World, scale, movement and collision

Build the empty place first, make walking in it feel right, and only then add things. A grey version of the whole map was walkable early, but it was tested for “can he get there” and not for “does it feel good”.

**Default sizes for a place with first-person combat**

| Part | Minimum | What we had |
| --- | --- | --- |
| Corridor | 3 m | 1.5 m |
| Free door opening, frame included | 1.4 m | 0.76 to 0.95 m |
| Ordinary room, shorter side | 6 m | 3 to 4.5 m |
| Ceiling | From the source. Low is good for tension | 1.95 to 3.05 m, 9 m in the big cave |
| Player body | 0.52 m wide, 1.75 m high | The same |

The engine needs one scale number per world. Positions grow with it, and furniture keeps its real size. That was not possible here, because room scripts mix map coordinates with fixed metres. **Rule:** a room script never contains a bare world position. It says “against the north wall, 1 m from the door” or “on the table”, and the engine finds the point.

**Movement that stops when the player stops.** Three small changes in `js/player.js` cut the coasting in a test copy:

1. Brake four times harder when no key is held (damping 45 instead of 13).
2. When a wall or slope deflects the body, reduce the speed. Do not copy the deflected direction into the speed.
3. When the body stands still, stop pushing it into the ground with full force.

| Place | Coasting after walking, before | After |
| --- | --- | --- |
| Sand room, usual / worst | 19 cm / 65 cm | 3 cm / 8 cm |
| Big cave, usual / worst | 16 cm / 29 cm | 3 cm / 4 cm |
| Forest, usual | 19 cm | 4 cm |

The forest still has one spot where the body slides 2.5 m, probably down a steep edge. The changes are in the repository as a patch, not yet in the player code.

**Collision rules**

- Give the floor its own smooth collision surface. The visible floor may be rough, the walking surface may not. Keep it under 30 degrees; our sand dunes reached about 60.
- Small things never stop the player: under 45 cm and 2.5 kg they are pushed aside.
- Decoration on door frames, roots and rubble gets no collision inside the walking line.
- Keep a list of walking lines (door to door, 1.2 m wide) for each room. The placing code refuses to put anything solid on them.
- Every opening in a wall needs geometry behind it. Several cave mouths showed holes above stone arches.

## Light, mood and clutter

Decide the mood per area in the brief, then spend light and objects from a budget. The client’s words: “it’s a dungeon, it should be kind of scary”, with Amnesia as the model, and “if a room is supposed to be with lots of light we can keep it but otherwise not”. He likes the whimsy. It works better when it is rare and comes out of the dark.

**Light**

- Start each room black. Add one source that the player can see, and stop. Add a second only if the room cannot be read with the lantern on.
- In a dark world the lantern is part of the design. Judge every room twice, lantern on and lantern off.
- Between two lit places leave a long dark gap. A far, small light pulls the player on.
- Large rooms with weak lamps give islands of light. This is better than more lamps.
- Glowing moss, crystals and mushrooms are lamps too. Count them in the budget.
- Two baked light layers worked well: steady light and flame light that flickers. Keep that.
- The final picture (low resolution, dither, grain, bloom, dark grade) does half of the work for the PlayStation 2 look. Set it up on day one and judge everything through it.

**Amount of things**

| Room type | Movable objects | Example from the source |
| --- | --- | --- |
| Natural cave, tunnel | 0 to 5 in total | Cavern: damp floor, streaks of guano, pillars. Nothing else |
| Hall, corridor | 3 to 10 | Statues, and one thing on the floor that tells a story |
| Store, kitchen, living room | 15 to 35 | The things the text names, plus what such a room needs |

These numbers are a proposal, not a measurement. For comparison, the fauns’ kitchen had 65 movable objects on 14 m², and the bare cave had 93.

- Group things into small scenes: one chair pushed back, one cup, one knife. Leave the rest of the floor empty.
- Emptiness needs shape. An empty cave needs good rock, big forms, a high roof, echo and dripping.
- Sound carries fear better than objects. Put distant sounds in dark places, and give each area its own echo.

## Models and textures

The third method for living figures was approved; use it from the start, for statues as well.

| Version | Method | Verdict |
| --- | --- | --- |
| 1 | Bodies and heads from mathematical shapes, noise as texture | “They look like shit” (clay) |
| 2 | A human base mesh with real anatomy, photo skin, normal game shine. The animal head was a separate part | “Like a plastic action figure”, “limbs look not attached properly” |
| 3 | The head is pulled out of the same mesh, joints blend, light is painted into the texture, matte material, shown in the dungeon’s own light | “Good! This is good!” |

**Method 3 in order**

1. **Read the description** and write down what is fixed and what is free. The description wins over your idea.
2. **Look at photographs** of the animal or person: side, front, top. Write down where each joint is and which way it bends.
3. **Base mesh:** MakeHuman (free, CC0) for everything with a human-like body. Its 1,280 shape controls give age, weight, muscle and face. Animal heads are made by moving landmarks of the human head.
4. **Grey model first.** It takes 2 seconds against 30 seconds or more for the full texture. Check the face from four sides and the body from four sides.
5. **Silhouette test:** fill the figure black. If you cannot name it, change height, belly, stoop, arms or load.
6. **Paint one colour texture:** darker and warmer in folds, lighter on ridges, soft light from above. Each scale or tuft of hair gets its own tone. Use at least three hues in every skin.
7. **Shine only on wet things and metal.** Even shine is what makes plastic.
8. **Small dark spots under the feet** keep the figure on the floor. This is cheap and very effective.
9. **Look at the face at full size in the real viewer.**

**Other lessons**

- Real photographs in the texture (leather, cloth, bark, skin) beat any generated noise. Keep noise soft: strong speckle turns to sand at low resolution.
- 1024 to 1536 pixels per creature are enough for this look. 2048 costs time and file size.
- If limbs must come off, plan the cuts at the start: closed ends, raw-meat texture, bone. This worked well, and so did dark, stretched blood drops. Round bright drops looked like ketchup.
- Build creatures from one skeleton with the same bone names. Then all movements work on all of them.
- Objects that can be seen from every side must be closed on every side. In our kit 192 of 311 movable objects have open edges. Most are hidden, but nobody had checked.

## Working method

Many agents multiply a method, good or bad. Start them only after the client has approved one finished example.

**Order of work, with three stops for the client**

1. Brief. **Stop: he confirms it.**
2. Grey world, walkable, with correct sizes and the final movement.
3. One room and one creature, completely finished, in the final light. **Stop: he walks it and judges it.**
4. All rooms and creatures, by agents, with the approved example as the bar.
5. Checks, then one full walk by the lead. **Stop: he walks it all.**

**Agents**

- One agent owns one file. Shared tools belong to the lead only.
- Give each agent the approved example, the rules, the object and light budget, and a limit of rounds. Ask for a report of five lines.
- Tell them to save a working state early. The usage limit stopped this project at least four times, and some unsaved work was lost.
- The lead looks at every result in the real viewer. Agents rated their own work too high.
- A rule in the guide is copied by everybody. One bad line (“25 to 80 small things”) filled 60 rooms.
- The client sees work pictures in the chat. Say when a picture shows an unfinished shape.

**Machine:** 2 processor cores, 8 GB of memory, no graphics card.

- Heavy jobs need a queue of two at a time. Seven agents without a queue ran out of memory.
- A fast preview (about 2 seconds per picture) pays for itself quickly. Make it match the real light: ours showed lamps about twice as bright.
- Slow loops go into C. Python was too slow for light baking and texture painting.
- The shell reaches GitHub, npm and PyPI only. Most free texture sites are blocked, so the engine should bring its own library.

**Delivery**

- Static files without a build step worked on GitHub Pages and as a Claude artifact.
- An artifact takes 256 files and 64 MB per upload. Bundle small files.
- Work on a branch, never on `main`. An empty `.nojekyll` file makes GitHub Pages serve the files unchanged.
- Frame rate on a real phone or computer, sound quality and Safari cannot be tested here. Ask the client to check them, and name them as unchecked.

## What to reuse from this repository

The browser runtime and the creature kit are worth moving. The room scripts are not: they carry the wrong sizes, the clutter and fixed positions. Everything is in [3dstufftest1](https://github.com/12344321zxxz-code/3dstufftest1), branch `build`.

| Part | Where | Verdict |
| --- | --- | --- |
| Picture pipeline (low resolution, bloom, film grade, dither, grain) | `js/post.js` | Keep |
| World material, lantern shadow, light probes | `js/materials.js`, `js/lantern.js`, `js/probes.js` | Keep |
| Physics, doors that can be kicked, movable objects, water, sound, effects | `js/` | Keep. Widen the doors |
| Player movement | `js/player.js` | Keep, with the sliding fix in `tools/tests/engine/stop-sliding.patch` |
| Creature viewer, cutting limbs off, blood | `js/creatures.js`, `js/gore.js`, `js/gallery.js` | Keep |
| Creature kit, human base with all shapes and skins | `tools/creatures/` | Keep. This is the best part. It now needs nothing from outside the repository |
| Example creature | `old_gregg` in `tools/creatures/troglodytes.py` | Keep as the bar |
| Light baking in C, fast preview | `tools/bake.c`, `tools/rt.py` | Keep. Match the preview to the real light |
| Map to walls and floors | `tools/build_shell.py`, `tools/world_data.py` | Rework: one scale number, minimum door sizes, smooth walking surface |
| Objects (311) | `tools/props/` | Keep after closing the open ones |
| Textures, sounds | `assets/tex/`, `assets/audio/` | Keep, with `docs/CREDITS.md` |
| Statues and carved faces | `tools/props/statues.py` | Replace: build them with the creature kit |
| Room scripts | `tools/zones/` | Do not reuse. Good for ideas only |
| Old guide for room builders | `docs/BUILDERS.md` | Do not copy. It caused the clutter and the bright rooms |
| Tests | `tools/tests/` | Keep and extend with the checks above |

## Shape of the engine

One shared repository holds the engine. Each world is its own small repository that uses a fixed version of it, so an engine change never breaks an old world.

| Part | What it holds |
| --- | --- |
| Runtime (browser) | Loading, the one world material, the picture pipeline, lantern and baked light, physics, the player, doors, movable objects, water, sound, creatures and gore, debug controls |
| World tools (Python) | Map to walls and floors, relative placing, light baking, fast preview, export |
| Kits | Closed objects, statues, the human and animal kit, skeletons and movements |
| Library | Textures and sounds with the licence of each file |
| Looks | Presets: material, light budget, picture settings and three reference games. Start with “dark PlayStation 2” only |
| Checks | Every check from the table of faults, as one command that gives a pass or fail list |
| Guides | A start page for the Claude instance, the brief template, rules for agents, anatomy sheets |
| Example | Three rooms, one door, one slope, one creature. It is also the test world |

The start page must be short: what to read, the order of work, the three stops, the commands. Details go in the other guides.

## Build order

1. **Movement world.** Take the runtime out of this project, put in the sliding fix, build three empty rooms with a slope, sand, stairs and doors. Done when all movement checks pass and Ariel says that it feels right.
2. **Relative placing and one scale number.** Done when the same room script gives a correct room at 1x and 2x.
3. **Checks as one command.** Done when it finds each of the ten faults in the old dungeon by itself.
4. **The dark look.** One finished room with a light budget and few objects. Done when Ariel approves a walk through it.
5. **Kits.** Closed objects, statues made with the human kit, texture library. Done when the open-edge list is empty and a statue face passes at full size.
6. **Creature kit.** Move it over, with one approved creature as the example.
7. **Input to brief.** Templates for map, text, image and idea.
8. **Trial.** A new world of three to five rooms from an input that nobody has seen. Count the rounds until the client says yes, and correct the guides.

**Decisions for Ariel**

- [ ] Is fighting part of the first engine version? It changes sizes, creatures and the player.
- [ ] Public or private repository?
- [ ] Which look comes after “dark PlayStation 2”?

## Unfinished and unverified

The dungeon in the repository is still the version that Ariel walked on 24 December. None of his corrections are built in.

- **Not done:** 10-foot squares, wider doors, less light, less clutter, the oak on a hill, new statues, closing of open objects. The sliding fix exists only as a tested patch.
- **Creatures:** 26 of about 115 are exported. The troglodytes and the ogre are the best examples. Gnomes, most undead, the hunter and the lizard men are missing or half built.
- **Combat:** only a plan exists, [Hole in the Oak: combat plan](https://claude.ai/artifact/3nSL6dCAJn7KgjMqoiHj1g). Nobody has approved it.
- **Never measured:** frame rate on a real device, sound quality, Safari.
- **Sliding numbers** come from simulated key presses in a test browser, not from a person.
