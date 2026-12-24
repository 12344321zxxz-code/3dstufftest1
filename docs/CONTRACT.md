# The Hole in the Oak – build contract (read all of it)
First-person walk through a 60-room dungeon in the browser. Three.js + Rapier, no build step, static files only.
Look: **a top-tier late PS2 game** (Silent Hill 3, Shadow of the Colossus, Ico, Haunting Ground, MGS3 interiors) – NOT PS1, NOT voxel, NOT flat-shaded
"low poly art". That means: smooth organic silhouettes, photo-sourced textures at 256-512 px that were pushed by hand in colour and contrast,
baked soft light with strong colour contrast (warm flame against cold moss/blue), bloom, fog, dense clutter, grime. No creatures anywhere: only their traces.
Palette from the book's art: toxic green moss, deep blood red, orange lantern light, cold blue, purple accents, near-black shadows.
The owner's standing complaint is that such things come out "not that good" with "textures that look like shit". Judge your own output by eye, harshly, and iterate.
Never copy the book's text, map or illustrations into the repo. Short signs named in the brief are fine.

## Conventions
Metres, Y up, +x east, +z south. Python tools in `tools/` (numpy only for modelling; `bpy` 5.3 is installed for baking). `from holelib import *` – read `tools/holelib/mesh.py`, it is short.
The machine: 2 CPU cores, 7 GB RAM, NO GPU, shared by ~6 agents. Keep jobs short, single-threaded where you can, never leave processes running.
Reachable hosts: npm, PyPI, github (git clone of public repos works; the GitHub API doesn't). Third-party assets must be CC0/public domain or MIT/BSD code; log each in `docs/CREDITS.md` (append).
Only touch your own files. Don't run git commit/push: the lead does that. Python/Node scratch goes in /home/claude/scratch/<yourname>/.

## assets/materials.json  (owned by the texture agents; everyone refers to materials by NAME)
`"name": {"tex":"file.webp", "tile":2.0, "mode":"opaque|cutout|blend|add", "double":false, "emissive":0, "env":0, "sway":0, "scroll":[0,0], "surface":"stone"}`
- tex in assets/tex/. tile = metres one repeat covers (UV 1.0 = one tile); pictures/decals/cards use tile 1 and fitted UVs.
- cutout = alpha test 0.5, blend = transparent, add = additive glow. double = draw both sides. emissive = self-light multiplier (moss, embers, runes); the texture's own colour glows. Optional "emissiveTex" = mask-coloured glow map.
- env 0..1 = fake PS2 sphere-map shine (metal, wet stone, glazed brick, glass). surface = footstep/impact family: stone, dirt, sand, wood, metal, wet, foliage, cloth, glass, ceramic.
### Tileable (agent TEX-A)
stone_wall stone_floor stone_ceil brick_old brick_black_glazed(iridescent black glaze) brick_closet cobble tile_green(old pool tile, slimy) metal_floor(shiny clean steel plates)
earth_wall root_wall(dense tangled roots in earth, THE burrow look) sand_floor mud_floor soil_black sand_white river_bed cave_wall cave_floor cave_wet
rock_slime algae(thick) moss(green) moss_glow(emissive toxic green) root_bark bark_oak bark_black bark_pale
wood_plank wood_dark wood_rough wood_fancy(carved/varnished) wood_door wood_painted_floral(cream paint, dainty flowers) wood_grey end_grain(tree rings)
iron_rust iron_cast iron_chain steel brass tin copper gold silver platinum bronze(old statue, verdigris) electrum
glass_clear(blend) glass_green(blend) glass_purple(blend) glass_amber(blend) wax_white wax_red ceramic_white ceramic_blue clay_pot enamel_red
bone bone_old skin_fish fish_scale fish_rot flesh_raw(butchered, restrained) horn eggshell leather leather_old fur_wool(sheep fleece) hair_ginger
cloth_sack cloth_red_velvet cloth_tweed cloth_purple_felt cloth_red_felt cloth_green cloth_blue cloth_polka cloth_black_lace cloth_patch(quilt) cloth_linen cloth_mustard rope straw wicker paper_old book_edges
statue_stone(pale weathered) statue_dark sandstone obsidian(black skeleton bone) crystal_blue(env, slight emissive) stalactite ember(emissive) coal bread crumpet mushroom_cap mushroom_stem fruit_black(glossy) leaf_black apple cheese jerky
leaf_litter grass_ground bark_moss water_river(blend, scroll) water_still(blend) waterfall(blend, scroll) foam(blend)
### Unique art, cards, decals, sprites (agent TEX-B), all with clean alpha where cut out
Pictures: rug_circle, rug_runner, rug_small, book_spines(a shelf-wide strip of ~24 varied old spines; also as opaque tile 0.8), book_covers(4x4 atlas), portrait_1..portrait_8 (gnome oil portraits: long noses, pointy red hats; #8 = grinning old woman covered in bluebottle flies), portrait_nook(gnome-like creature), map_forest(4:3 parchment map of a magical forest, original), hanging_forest(embroidered forest scene cloth), jigsaw(half-finished), board_game, playing_cards(4x4 atlas), parchment_1..3, scroll_text, music_sheet, wanted-style gnome notice board items(atlas), wall_band_lettering(tileable strip with faint worn letters under slime), white_league_shield(stag head with ivy in antlers), runes_circle(emissive, violet/cyan), rune_strip(emissive), serpent_panel, mirror_haunted(dim silver mirror with a faint smear of a face), rug_animal
Signs (carved/engraved look): sign_nolly "NOLLY'S KINGDOM", sign_ring "PLEASE RING", sign_auth "AUTHORIZED PERSONNEL ONLY!", sign_levers(numbers 1-6 plates strip), sign_delve (short inscription), chalk_feed "FEED THE FIS", chalk_arrow, sign_jorg(alien serpent script strip)
Decals (floor/wall, blend): decal_blood_old decal_blood_drag decal_water_stain decal_moss decal_crack_1..3 decal_soot decal_guano decal_mud decal_hoofprints decal_bootprints decal_gnome_footprints decal_puddle(env) decal_dust decal_fishguts decal_slime decal_leaves decal_scratches decal_sawdust decal_flour decal_straw decal_wax decal_rust_streak decal_ammonia
Cards (cutout, double): ivy_black(hanging sheet) ivy_black_thorn leaf_black_big fern_black palm_black grass_black frond_black vine_strip roots_hang_1..3(thin dangling root tendrils) roots_flat(wall spread) moss_hang moss_hang_glow(emissive) cobweb_corner cobweb_sheet(blend) algae_hang riverweed grass_tuft fern ivy_green leaf_branch_oak leaf_branch_autumn wildflowers mushrooms_card bush_card tree_far(distant dark conifer/oak silhouettes, 3 kinds in one atlas) net_fishing chain_strip lace_trim feathers fishbones_card
Sprites (add or blend): flame_1..flame_4(candle flame frames) fire_1..fire_4(hearth frames) glow_soft smoke_puff steam_puff dust_mote ember_spark water_drop ripple mist_sheet godray(soft vertical shaft gradient) firefly leaf_fall moon stars sky_dome(dusk forest sky, 2:1, dreamlike blue-green with low gold horizon) foam_puff splash

## assets/audio  (agent AUDIO)
`assets/audio.json`: `{"name":{"files":["a.ogg",...],"loop":bool,"vol":0.8,"ref":2.0}}` (several files = random variants). ref = metres at full volume.

## Binary zone files (written by the lead's exporter, read by the ENGINE)
`assets/zones/<zone>.json` + `<zone>.mesh.json` = {enc,size,blocks,b64}: the buffer with every array stored as row differences in byte planes, deflated, base64 (see wjson in tools/pipeline.py, bin() in js/loader.js). Little-endian, 4-byte aligned. JSON:
```
{"zone":"burrow",
 "lightmap":{"A":"burrow_a.webp","F":"burrow_f.webp","range":4.0} | null,
 "meshes":[{"area":"a8","mat":"cobble","kind":"shell|static","bmin":[..],"bmax":[..],"uvs":[su,sv,ou,ov],"nv":N,"ni":M,"idx32":false,
   "pos":off,"nrm":off,"uv":off,"uv2":off|null,"colA":off|null,"colF":off|null,"idx":off}],
 "col":{"nv":N,"ni":M,"v":off,"i":off},                       # static trimesh collision (float32 xyz, uint32)
 "boxes":[{"c":[x,y,z],"h":[hx,hy,hz],"q":[x,y,z,w],"surface":"wood"}], "cyls":[{"c":[],"r":,"hh":,"q":[]}],
 "props":[{"n":"mug","p":[x,y,z],"q":[x,y,z,w],"s":1.0,"area":"a8"}],   # dynamic, start asleep
 "lights":[{"p":[],"c":[r,g,b],"i":power,"r":reach_m,"g":"A|F","halo":size_m,"name":"candle"}],
 "fx":[{"t":"flame|fire|steam|smoke|drip|dust|embers|mist|fireflies|motes|shaft|falling_leaves|bubbles","p":[],"s":[sx,sy,sz],"c":[r,g,b],"rate":1.0}],
 "sounds":[{"n":"kettle_simmer","p":[],"vol":1.0,"ref":2.0}],
 "triggers":[{"t":"teleport|sign|lever|chime|pushable...", ...}]}
```
pos = uint16x4 normalised (x,y,z,0) in bmin..bmax; nrm = int8x4 normalised; uv = int16x2: u = raw/32767*su+ou; uv2 = uint16x2 normalised (lightmap uv, v=0 at the TOP row of the image);
colA/colF = uint8x4 normalised rgb = sqrt(linear/4). Lightmap texels use the same sqrt(linear/4) encoding (NOT sRGB: upload with NoColorSpace).
**A = steady light, F = flame light**: shader light = A + F*flicker(area,time). Final colour = albedo * (A + F*flicker + dynamic lights) + emissive.
shell meshes use uv2 + lightmaps; static meshes use colA/colF per vertex.
`assets/props.json` + `props.mesh.json`: `{"mug":{"meshes":[same mesh records, no area], "col":{"t":"box|cyl|sphere|hull|ball","h":[..]|"r","hh"|"pts":[...], "c":[offset]}, "mass":0.3, "sound":"ceramic", "break":true|false, "shards":"ceramic_white", "float":false}}`
`assets/probes.mesh.json`+`probes.json`: light probes for moving things: json {"n":N}; float32 pos[N*3], uint8 cubeA[N*6*4], uint8 cubeF[N*6*4] (order +x,-x,+y,-y,+z,-z, sqrt(linear/4)).
`assets/world.json`: {"areas":[{"id","num","name","zone","poly":[[x,z],..],"y","h","mood":{"fog":[r,g,b],"near","far","amb":sound,"reverb":0..1}}], "doors":[{"id","kind","rect":[x0,z0,x1,z1],"axis","y","h","locked"}], "pvs":{"a8":["a8","c78",...]}, "spawn":{"p","yaw"}, "shaft":{...}, "water":[{"id","y","poly","flow":[{"p":[x,z],"d":[dx,dz]}...]}], "bridge":...}
