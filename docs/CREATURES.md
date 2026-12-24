# Creatures: how to build them, and who they are

PS2-era look, but the best PS2 game you ever saw: chunky readable silhouettes, hand-painted textures, real character.
Every individual is a PERSON (or a very specific animal), never "ghoul no. 4". Same family = same species, but different build, face, posture, damage, clothes, props, way of moving.
They will be fought in a Dark Messiah-style melee: limbs come off, so every model has cuts, stumps and gore. The kit does nearly all of that for you.

## Files
- `tools/creatures/kit.py` skeleton, sculpting, texture bake, cutting. `anim.py` poses, clips, export, sheets. `build.py` runner. Do NOT edit these three; report a bug or a missing thing in your final message, work round it in your own file.
- You own ONE file `tools/creatures/<family>.py` (plus the ids you export). It ends with `ALL=[func, func, ...]`; the function name = the creature id. A family should share a parametric base function, but each individual gets its own function (or its own row in a table) with real differences: at least a different silhouette, face, palette, one unique prop/scar/garment, own style numbers for the clips and one own signature clip.
- Worked example, read it first: `tools/creatures/trogs.py` (`old_gregg`). Small one: end of this file.
- `python3 tools/creatures/build.py <family> <id> [-s] [-x] [-f clip]`  (-s sheet /tmp/crt/<id>.jpg, -x export assets/creatures/<id>.json, -f film strip /tmp/crt/<id>_clip.jpg). A build takes 10-30 s (sculpts are cached; paint-only changes are fast). Machine has 2 cores shared by everybody: one build at a time per agent.

## API (space: metres, y up, creature faces +z, feet on y=0, ITS left is +x)
`from creatures.anim import *` gives everything, plus numpy as np, `A=np.array`, math, holelib meshes (tube, lathe, box, sphere, cyl, quad, spline, Mesh) and the sdf tools: `ell(p,centre,radii) cap(p,a,b,r1,r2) chain(p,pts,radii,k) smin smax(d,-hole,k) U(k,*ds) sym(p) sd_sphere sd_box sd_tri fold step(a,b,x) noise3 fbm nz(p,freq,seed) worley(p)->F1,F2,id  local(p,centre,R,fn)` (only evaluate a detailed head/hand near it: big speed-up).
- `c=Creature(id,name,group,area,hp,gore=kind,tex=1024|512,note=,weapon=,mass=kg,fx=None)`. gore kinds: flesh ghoul bone root stuffing ichor ecto shadow slime stone. fx: `{'kind':'ghost','color':[r,g,b],'a':.6}` or `{'kind':'shadow'}` for see-through ones.
- `c.biped(H=1.75,head=.225,neck=.085,torso=.50,sh=.185,hip=.092,arm=(.29,.25,.17),ankle=.085,hunch=0,neckf=0,armdown=48,elbow=16,stance=4,toeout=10,digi=0,r=1,ra=1,rl=1)` makes hips spine chest neck head, uparm/forearm/hand, thigh/shin/foot (`_l`,`_r`) and limbs `arm_l arm_r leg_l leg_r`. digi=.2 = goat/dog legs. For anything not a biped: `c.bone(name,parent,head,tail,r)` yourself (first one is the root, call it 'hips'; call the head 'head'), `c.limb('leg_fl',upper,lower,end)`, and set `c.H` = height.
- Dangling things: `c.bone('ear_l','head',a,b,.02,spring=(stiffness,damping,gravity),skin=False)` moves by itself in the game. Use it: ears, hats, tails, beards, pouches, chains.
- `c.h(bone) c.t(bone) c.at(bone,.4) c.pt(bone,(x,y,z)) c.loc(p,bone) c.frame(bone)`; `c.face(eye,jaw,mouth)` adds jaw+eyes for your own head; `h,at=human_head(c,scale,sq=(1,1,1),nose=,hook=,brow=,gaunt=,age=,jaw=,mouth=,smile=,sad=,lids=,ear=,w=,fem=,noseoff=)` for human/gnome/ghoul type heads (then `c.eye('l',r=.0185*scale,...)`).
- `b=body(c,w,d,belly,ribs,arm,leg,neck,hump,musc,bust,butt,spine,shoulders,hands={'l':c.hand('l',curl=.3),'r':c.hand('r',curl=.95)},feet=dict(kind='human|claw|hoof|paw|boot',s=1,claw=0))`; join with the head: `sk=lambda p:smin(b(p),h(p),.02)`. Bodies hidden by clothes: sculpt the clothes as the body (add folds) and skip the skin underneath.
- `c.part(name,sdf,lo,hi,res=.009,tris=1500,paint=fn,bones=None,focus=[(centre,radius,importance)],dens=1,bump=fn,flesh=True,p=6,rigid=None)`; `c.mesh(name,Mesh,paint,rigid='hand_r'|bones=[..],dens=1)`. Skirts, robes, cloaks: `p=2.5`, `bones=['hips','thigh_l','thigh_r',...]`, flesh=False. Weapons: `o,axis,fwd=c.grip('r')` gives the handle point/axis for a closed hand; build along it, `rigid='hand_r'`.
- paint(p,n,k)->rgb or (rgb,gloss) or (rgb,gloss,emission). k.ao, k.cav (<0 crevice, >0 edge), k.up. Helpers: `mix(a,b,t) ramp(x,c1,c2,..) c_skin c_wool c_scales c_hair c_cloth c_metal c_leather c_wood c_bone` and bumps `b_wool b_scales b_hair`. Colours are '#rrggbb'. Ambient occlusion and relief shading are added for you, so paint flat colour + dirt + blood + wear + pattern. dens 2-3 for faces if the head is its own part.
- `c.std_cuts(waist=True,hands=False)` for bipeds, else `c.cut(name,bone,t)`: everything below that point of the bone falls off, both ends get raw meat automatically. Give every creature 5-12 cuts, always the head, also tails, wings, horns, claws where it makes sense.
- Clips: `biped_clips(c,**style)` makes idle walk run hit_l hit_r stagger block die_back die_fwd; style: pose={'hips@':(0,-.08,0),'spine':(10,0,0)...}, arm/arm_l/arm_r=(forward,out,bend), breath, sway, twitch, stride, step, lift, limp, waddle, bob, swing, lean, runlean, runstep. Then your own: `clip(c,name,seconds,fn(P,t,u),loop=False,speed=m/s,events={'hit':.5})` with `stand(P,style)` + `seq(P,t,[(time,{bone:(x,y,z), 'hips@':(dx,dy,dz), 'leg_l>':(dx,dy,dz,pitch), 'arm_r>':(dx,dy,dz)},'snap'),...])` or `P.rot P.move P.foot P.ik gait(P,u,{leg:phase},stride,lift)`. Signs: x+ bows a spine/head forward, x- swings a hanging arm/leg forward/up; y+ turns to its left; z+ tilts the top to its right (-x side), so the left arm is raised sideways by z+, the right arm by z-. A clip must include 'leg_l>'/'leg_r>' (0,0,0) keys if feet are to stay planted while the hips move.
- REQUIRED clips: idle, walk (loop, or its own way of moving), atk1, atk2, one or two `sig_*` (what only this one does), hit_l, hit_r, stagger, die_back (or die). Attacks need a readable wind-up (0.35-0.6 s), a fast strike, a recovery, and `events={'hit':t}`. Sizes: props count too.

## Budget per creature
Man-sized 3500-6500 tris, boss 9000, gnome 2500-4000, small animals 800-2000, tex 1024 for man-sized and gnomes (512 for things under 50 cm). Parts you never see cost nothing: leave them out.

## The bar (I will send back what misses it)
1. Recognisable as a black silhouette, and different from its brothers.
2. The face carries it: look at the face tile every time; eyes must be visible, aligned and alive (unless they should be dead).
3. No floating or poking-through pieces in idle, walk or attack; hands really hold things; feet on the ground.
4. The colours are not one tone: skin, second tone, cloth, accent, dirt, wet spots. No flat areas.
5. Story you can read off the model: what happened to this one, what it does all day.
6. The pieces tile shows clean cuts with meat at both ends.
Dark fairy-tale tone: funny AND nasty. Do not copy sentences or pictures from the book into the repo; names and facts are fine, our own invention is wanted.

## Minimal example
```python
from creatures.anim import *
def bob():
    c=Creature('bob','Bob','test','a1',5); c.biped(H=1.7,hunch=12); h,at=human_head(c,1.0,gaunt=.6,nose=1.4)
    b=body(c,ribs=.5,hands={'l':c.hand('l'),'r':c.hand('r',curl=.95)},feet=dict(kind='human')); hd=c.h('head')
    c.part('body',lambda p:smin(b(p),h(p),.02),(-.9,0,-.35),(.9,1.8,.4),.009,3000,lambda p,n,k:(c_skin(p,n,'#a87c62','#6a4434'),.25),focus=[(at((0,-.02,.05)),.12,9)])
    for s in 'lr': c.eye(s,.0185)
    o,ax,f=c.grip('r'); c.mesh('club',tube('x',[o-ax*.1,o+ax*.1,o+ax*.6],[.018,.02,.04],7),lambda p,n,k:c_wood(p,n,'#6a4c2c','#2c1c10',ax),rigid='hand_r')
    c.std_cuts(); st=dict(arm=(10,15,25)); biped_clips(c,**st)
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.4,{'spine':(-8,-30,0),'uparm_r':(-140,0,-20),'forearm_r':(-50,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.55,{'spine':(24,28,0),'uparm_r':(-30,0,15),'leg_l>':(0,0,.2),'leg_r>':(0,0,0)},'snap'),(1.0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)})])
    clip(c,'atk1',1.0,a1,events={'hit':.5}); return c
ALL=[bob]
```

# The roster
hp from the module. Names in quotes are ours. Take the notes as a start and push them further.

## trogs.py : river troglodytes and the ogre's household
Wet, amphibian, hateful. Stench. `old_gregg` exists (a16, 12 hp, one eye, bully, landing hook).
- `nancy_fingers` a16 7hp: scrawny albino, pink-white see-through skin with blue veins, red eyes, absurdly long delicate fingers (long=1.7), stolen rings and thimbles on them, a woman's torn shift; picks at faces.
- `tomfool` a16 8hp: never stops giggling with a gurgle; slack grin too wide, tongue out, a jester's cap stitched from fish skins with fish-spine bells, fish heads on a string round his neck; throws rotten fish.
- `pink_snivel`, `pink_dribble`, `pink_mope` (wandering, hp 7,8,8): pink, snivelling, wet-eyed trogs from another tribe who seek Old Gregg because he murdered their "boss trog": mourning rags, one drags a leather bag full of blood, one carries a carved picture of the boss, one a club made from the boss's own thighbone.
- `ogre` a25 32hp "the Mutagenic Ogre": 2.9 m, horned, weeping pustules, one eye much larger, keys on a chain round the neck, sheepskin and sackcloth, bird he carved from a log on his belt, a tree-trunk club with gnome boots nailed on; breath attack `sig_breath` (inhales until his sacs swell, then blows), `sig_sleep` (snoring on his back), `sig_song`. Boss quality, tris up to 9000.
- `mutant_boil`, `mutant_paw`, `mutant_eyes`, `mutant_snout` a25 (hp 1,3,5,6): stunted ape-like captives 1.2 m, collars with broken chain. Each carries mutations: pustules and a withered hand; dense fur in patches and a doubled-size hand; extra blind eyes; a rubbery tentacle nose and red-pink blotches. Pitiful until freed, then frenzied.

## undead.py
- `ghoul_bride` 4hp, `ghoul_ferryman` 7, `ghoul_twins_a` 8, `ghoul_twins_b` 9, `ghoul_butcher` 12, `ghoul_monk` 12, `ghoul_drowned_knight` 13 (a18): naked or nearly so but for river weed and remains of who they were; rended wounds, bloated or gaunt, grey-green-violet, black nails, too many teeth, milky eyes; each has its own fatal wound. They play dead (`sig_playdead` lying, then `sig_rise`), crawl, sprint. Gore kind ghoul.
- `demi_ghoul` a19 5hp: legless fresh adventurer half way to ghoul, rended plate still on, crawls on his arms trailing guts.
- `ghoul_earth` a29 9hp: buried under the black jungle with 229 gold: roots grown through him, soil in the mouth, five arrows in the back.
- `jorg` a32 13hp "Jorg the Defiler": wight. Skull smashed open and empty, glowing blue eyes, rusted mail falling to nothing, pale blue serpent-engraved sword, gold and ruby snake necklace that is alive around his neck. White League stag emblem still faintly there. Noble and terrible; slow, exact swordsman. Boss quality.
- Seven black skeletons (9hp each), obsidian-black, inert guards till the lever: `skel_pillar` a34 (silver sword, thin, algae on him, stood alone in the pillar), `skel_sand_a`, `skel_sand_b` a36 (half filled with white sand that runs out of the ribs; one has a bull-face shield, one a two-handed cleaver), `skel_dust_a`, `skel_dust_b` a38 (cobwebs like veils, one crowned, one with four arms), `skel_shrine_a`, `skel_shrine_b` a46 (lizard-cult: lizard-skull helm, tail bones; the other squat and wide with sickles). Look at props/_skel.py for bone parts; gore kind bone, blood none.
- `shadow_gardener` a28 11hp: a man of wavering black, broad hat, long watering can and shears of shadow, roots and black fruit growing in him, face only two pale slits; fx shadow, gore shadow. Glides.

## gnomes.py : the twenty heretic gnomes (a51-60)
3 ft tall (0.9-1.0 m, children .6), earthy skin, long noses, rooty hair, braided beards, pointy red felt hats (each hat different: height, droop, patches, what sticks out; spring bones). What is under the hat matters: `sig_hat` some of them lift it. Adults 4hp hammer or crossbow; leaders 11hp. All have names: `ogbold` smelly; `grimm` LEADER black mail blacker than night, shield studded with giant rat teeth, hammer; `loki` old, hunched; `dreblem` slovenly; `dorobold` cackles; `migmir` old brewer; `fimir` butcher; `batabsh` fishbones; `beb` (f) sneaky; `moblim` (f) obese; `gribbl` (f) PRIESTESS of the stump, half naked in twigs and mud, knife, charm; `heribotte` (old f) grinning; `lob` (f) knives; `sob` (f) mad; `meribolle` (old f) nostalgic; `jandly` (f) traitor, sack kept ready; `krob` (boy) burpy; `grobe` (boy) weepy; `horiddle` (girl) evil; `sagglow` (girl) kind.
Family likenesses are welcome. Weapons fit the person (ladle, cleaver, fish spear, crossbow, scissors). Children do not fight: they flee, bite, throw things or, like horiddle, hold the candle; they get no gore cuts at all (no `cut` calls) and no attack beyond that.

## burrow.py : the fauns and the uncanny things of the west
- `ramius` a8 13hp: sheep-headed faun, chunky spiral horns, tweed jacket, short trousers, wool out of every cuff, jet-black twinkling eyes, sheep mouth with too-human teeth, blood under the fingernails, tea towel over the arm, carving knife. `sig_tea` pours. Boss-ish quality: he is the face of the game.
- `ewely` a8 8hp: docile, nub horns, polka-dot dress, bow on the head, rolling pin. `shorny` a8 12hp: suspicious, nub horns, black lace dress, veil, long meat needle.
- `skull_barb`, `skull_twist`, `skull_rune`, `skull_lamb` a9 (hp 2,4,4,6): flying enchanted sheep skulls, rune-carved glowing script, stout barbed spiral horns, each other horns/age/damage; chattering jaws. Fly: clips fly instead of walk.
- `chair_wing`, `chair_club` a7 (hp 5,6): upholstered armchairs that come alive: a tall wing-back in worn green velvet and a squat red club chair; arms end in clawed hands, legs become feet, seat splits into a mouth with springs and horsehair. Gore stuffing. They must read as innocent chairs in `idle_chair`.
- `huugal` a25 "Huugal-Barathk": rune-carved human skull with a cold consciousness, floats a little, blue flame.
- `hazrad` wandering 10hp "Hazrad the Unholy": blue-robed thin magic-user, amulet, satchel of clinking jars, dagger, always late, muttering, ink-stained, singed eyebrows. No spells yet: dagger, shoving, throwing jars.
- `bozurah` illusion: white-whiskered, purple-robed wizard, vain, translucent (fx ghost violet), flickering; only gestures: sig_welcome, sig_forbid.
- `silver_gnome`: one foot tall, all silver, peeps round corners and waves.

## beasts.py
- `crab_spider` a14 8hp: spindly giant crab spider, 1.6 m span, stone-grey camouflage with chalk pattern, front legs held like a crab, red eyes, mandibles that talk; gore ichor; every leg can come off. Clings (clip `cling`, `drop`).
- `beetle_ember`, `beetle_split`, `beetle_moss`, `beetle_bride`, `beetle_bully`, `beetle_runt`, `beetle_old` a39 (hp 3-8): giant fire beetles ~0.8 m: two glowing glands above the eyes, one on the abdomen (emission), different glow colours of ember/amber/red, shell damage, moss, horns, size; `sig_dance` mating dance; slime on the jaws from the lizard they eat. Gore ichor; shell wings can come off; legs too.
- `tuatara_king`, `tuatara_scar`, `tuatara_gravid`, `tuatara_blind` a46 27hp: iguana-like giant tuataras 2.4 m long, spiny crest, misty purple hypnotic eyes, different colour, crest, injuries (missing tail tip, milk eyes). Heavy quadrupeds; tail comes off.
- `bat_a`, `bat_b`, `bat_c` cave bats (1 hp, tex 512, 600 tris, flapping), `bat_ornery` a43 (fat, furious, torn ear).
- `kezek` tiny purple lizard that burps; `frog_pilgrim`, `frog_bishop`, `frog_fool` of the procession hopping to the river (small dignified differences: a leaf mitre, a reed staff); `rat_duchess` a59 pet giant rat, 2hp, fat, friendly, collar and chain, ribbon; `worm_scribe` a mat of worms that writes letters.

## jungle.py : the tree babies
24 evil tree babies, a29, 4hp each, `baby_01`..`baby_24`, 45 cm: chubby, happy, adorable, glowing yellow eyes, needle fangs, black-leaf hair, bark on the back, twig fingers and toes that grip. 24 individuals from one generator + a hand-written table: name (our own silly names), hair (leaf bob, thorn mohawk, single sprout, fern curls, mushroom cap...), face shape, mouth and fang layout, expression, body (fat, lanky, tiny), skin tone from charcoal to violet-brown, a treasure (one wears the jester's bell, one sucks a gnome finger, one has a teddy made of moss, one wears an acorn cup, two are joined...). tex 512, 1000-1600 tris. Clips shared code but own style numbers: idle (sitting, swinging the legs), climb, run on all fours, leap `atk1`, bite-and-hang `atk2`, giggle, hit, die. Gore root (dark sap). They are monsters shaped like dolls: keep them wooden and leafy (bark skin, twig hands), not human infants.

## roots.py : plants that act
- `stump` a60 32hp "the Evil Stump", FINAL BOSS: rough stump 1 m across, face of a weeping child in bark, jumble of 8-10 long roots that sway, caress, stab and grab, sap tears, gnome offerings, candles, red hats nailed on; mouth deep with amber glow; roots come off one by one (gore root). Clips: idle, atk1 stab, atk2 sweep, atk_grab, sig_laugh, sig_charm (sings), sig_rage, hit, die. See props/statues.evil_stump for the look the room already has. Up to 10000 tris.
- `face_codger`, `face_pipsqueak`, `face_dandy` a4: faces of roots in the wall that talk (old codger, young pipsqueak, dashing youth): wall relief facing +z, back at z=0, moss glow; clips idle, talk, laugh, take (roots swallow a coin), fade.
- `grab_root` a3: a root like an arm with a many-knuckled hand that bursts from the wall and steals things: idle, burst, grab, point, retract. Cut anywhere.
- `black_ivy` a26: thorned black ivy, a wall patch 2.4x2 m of runners with 6 whipping vines: idle, atk1, atk2, hit, die.
- `rock_pixie` a43: palm-size angry pixie of stone, gem eyes (gore stone).
- `hound_moss`: no. (left out)

## reptile_spectral.py : the old war
- `lizardman_blue_a`..`_d` wandering 10hp: elixir-addled lizard men daubed with blue paint in ritual patterns (each its own pattern: handprints, spiral, half-face, script), spears with different heads, dilated eyes, swaying trance walk, one drummer, one carries an incense lizard skull, one very old. digi legs, tails.
- `lizard_figment` a38 15hp: giant hunch-backed rabid lizard man 2.5 m, wounded, foam; faded like an old fresco (fx ghost green-gold low).
- `warrior_figment` a38 10hp: human warrior of the White League, leather armour, spear, shield with a stag's head with ivy in the antlers, bleeding, stubborn (fx ghost pale). A woman or man with a real face.
- `hunter` a13 10hp the Spectral Hunter: demented shade, stag-antler hood, bow, sword, horn, eyes insane; ghost blue-white, gore ecto. Boss-ish quality. sig_horn, atk_bow, atk1 sword.
- `hound_gnash` 5hp, `hound_howl` 7hp: his spectral hounds, one all ribs and teeth, one long-eared and mourning, trailing mist; quadruped run, bite, leap.
