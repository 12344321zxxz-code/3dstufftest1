# Engine notes
Static files, no build step. Run: any static server in the repo root (`python3 -m http.server`), open `index.html`. Everything missing (zone, texture, prop, sound) is a console warning plus a stand-in, never a stop.

## Debug
Address bar: `?go=<areaId|x,y,z>&yaw=&pitch=&noui=1&lantern=0|1&fly=1&q=480|720|native&test=1&assets=<other data folder>&debug=1`. Where the address bar is not usable: set `window.GAME_PARAMS='go=a8&noui=1'` before main.js loads, or call `GAME.set({go:'a8',yaw:90,pitch:-10,noui:1,lantern:0,fly:1,q:'720'})` at any time.
**Yaw is a compass: 0 = north (-z), 90 = east (+x).** Pitch: up is positive. (Same for `spawn.yaw` and teleport `yaw`.)
```js
await GAME.ready
GAME.teleport('a8', 90, -10)            // or [x,y,z] = feet. No yaw: looks along the longest free line
GAME.renderOnce(1/60)                   // draws one frame, returns stats()
GAME.setPaused(true); GAME.stats(); GAME.state   // area, pos, stance, mode, doors{id:state}, held ...
GAME.input({f:1,run:1}, 2)              // hold keys for 2 s of physics without drawing. Keys: f b l r run jump crouch; once: kick use grab throw lantern; yaw pitch
GAME.walkTo([[x,z],...])                // true if the body really gets there (kicks doors, jumps when stuck). Why not: GAME.lastWalk
```
`?test=1`: nothing runs by itself, only renderOnce / input / walkTo.

## Triggers: `z.trigger(type, **fields)`
`p` = [x,y,z] in metres. `yaw` of an OBJECT = the same degrees as `z.prop(yaw=)`; `yaw` of a teleport target = compass.
| type | fields | what happens |
|---|---|---|
| `teleport` | `p` floor centre, `r`=.75, `to`='a33' and/or `to_p`=[x,y,z], `yaw`, `delay`=.25 | stand on it: whoosh, violet flash, you are there. `to_p` wins over `to` |
| `lever` | `p` = pivot of the handle on the wall, `yaw` (front = into the room), `n`=1..6 | engine draws and moves the handle (0.42 m, prop `lever_handle` if it exists, pivot at its origin). Zone only models the plate. n: 1 floor tilts + boulder, 2 bones rattle everywhere, 3 `statue_stone` in a22 is gold for 60 s, 4 golden light in a29 off/on, 5 colours go mad 10 s, 6 opens door s34 |
| `boulder` | `p` start, `to` end, `r`=1.35, `area` | path for lever 1 (default: across the room of lever 1) |
| `blade` | `p` pivot at the ceiling, `len`=2 (pivot to edge), `axis`='x' or 'z' = the direction it SWINGS along, `period`=2.4, `amp`=58, `phase`=0 | swinging blade, throws you back, harmless. Uses prop `pendulum_blade` if it exists (hung by its top) |
| `bell` | `p`, `r`=.3, `sound`='bell_ding' | E rings it; hanging props within 1 m swing |
| `sign` | `p` centre of the sign, `r`=.45 | E zooms in to read |
| `roots` | `p` floor point under the middle of the curtain, `w`=1.4, `h`=1.95, `yaw` (0 = curtain spans x), `n` strands | engine makes hanging roots that part when you push through and fly aside when kicked |
| `climb` | `p` centre, `h`=[hx,hy,hz] half size, `top`=y of the ledge | hold W against it to climb, S goes down. The oak shaft and pits deeper than 1.1 m below the area floor work without a trigger |
| `boat` | `p` on the water, `yaw` (bow = -z) | rowing boat. Uses prop `rowing_boat` if it exists |

## fx: `z.fx(t, x,y,z, size, color, rate)`
`color` multiplies the sprite. Add `area='a8'` only if the point lies outside its room.
| t | p | size [sx,sy,sz] | rate |
|---|---|---|---|
| `flame` | bottom of the flame (wick) | width, height of the flame: candle .026,.055 | – |
| `fire` | middle of the fire bed | width, height, depth of the fire | embers |
| `smoke` `steam` | where it comes out | sx,sz = mouth, sy = how high it climbs | density |
| `embers` | bottom centre | box they rise in | 1 = 10 pieces |
| `drip` | ceiling point (it finds floor or water itself, splash and sound included) | sx,sz = spread | 1 = every 2 s |
| `dust` `motes` | centre | box | 1 = 20 pieces, motes are brighter |
| `mist` | centre, near the floor | box, use sx,sz >= 3 | density |
| `fireflies` | centre | box | 1 = 12 |
| `shaft` | TOP centre of the light shaft | width, length down, depth | 1 = 2 sheets |
| `falling_leaves` | centre | box | 1 = 9 |
| `bubbles` | surface point | sx,sz | 1 = 8 |

Lights: `halo` = glow size in metres, fades when hidden. Put `chalice` in the light's `name` (or `tag='chalice'` on an fx) for the things lever 4 switches.

## Props (`props.json`, flags in `@prop(...)` or `z.prop(...)`)
- mass < 2.5 kg and smaller than .45 m: walked aside without stopping you. Up to 45 kg: can be picked up, thrown. Everything can be kicked.
- `brk='material'` shatters (its own mesh splits into textured pieces). `breakAt` = speed change in m/s (glass 3.2, ceramic 3.6, bone 5.5, wood 8). `kick=True` = a kick always breaks it.
- `float=True` floats (wood does by itself).
- `z.prop(..., hang=True)`: hangs from the TOP CENTRE of its bounding box and swings. It ignores walls and ceiling, so it may touch its hook. For chains, hanging fish, lanterns, bells, cages.
- `z.prop(..., fixed=True)`: never moves (still lit like a prop).
- Everything starts asleep: place it touching its support, not inside it.

## Doors (`world.json`)
Models: props `door_<kind>`; for kind `wood` first `door_wood_<carve>`, in the gnome zone `door_wood_gnome`. Origin bottom centre, width x, thickness z; scaled to the hole. E opens (locked ones only rattle), F: unlocked slams open, a second kick or a locked/face door tears it off, stone falls over, metal is dented and flies in. A torn-off slab never blocks you.

## Moods: `z.mood(area, fog, near, far, amb, reverb)`
`fog` is LINEAR rgb (0.02 is already visible haze). Optional extra keys in world.json moods: `density` 0..1, `grade`:{`sat`,`con`,`exp`,`bloom`,`vig`,`shadow`:[r,g,b],`high`:[r,g,b]}.
Beds when `amb` is empty: by zone (amb_forest, amb_roots, ...).

## Water
`world.json` water: `{"id","y","poly","speed","flow":[{"p","d"}],"depth","fall_x","fall_drop"}`. The engine draws the surface (0.5 m past the polygon, so banks may slope into it), current, foam, fall. Swept over the fall = you wake up in a47. Small pools: add an entry without `flow`.

## Materials: optional keys
`anchor`:'top'|'bottom'|'none' (which end of a swaying card is fixed; guessed from the name), `relief` (uv step of the lantern emboss, .0045, 0 = off), `tint`:[r,g,b].

## Modules
main (wiring, input, debug) loader materials (the one world shader) post (bloom, grade, PS2 output) lantern (cube shadow) probes physics player props doors triggers boat water fx audio viewmodel map ui.
