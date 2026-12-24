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

## Kit 3 (24 Dec, after the client's verdict: "plastic action figure", "limbs not attached", "texture and shape is still not there")
The target is the best models of the PlayStation 2 years: one body in one skin, a strong silhouette, everything matte, and light and dark PAINTED into the one colour texture. `troglodytes.py: old_gregg` is the proof. Read it before you go on.
**What the kit now does for you**
- `human(...)`: girth changes in `prop` blend over the joints, so arms grow out of the shoulder. Folds, muscles and body mass are found on the mesh at three sizes (`k.form[:,0..2]`, `k.cav`) and painted: dark in the creases, light on the ridges.
- `_paint`: soft top light, warm (not grey) shadow in the hollows, lit edges, and a small painted highlight only where gloss > .22. So: skin .10 to .30, cloth .05 to .12, metal .4 to .5, slime, eyes and teeth .5 and more. Gloss everywhere = plastic. There is almost no real shine left in the game shader.
- `heads.py`: a beast head is NOT a separate part any more. `human(..., warp=lizard(L=,W=,jaw=,brow=,snout=,dewlap=))` or `warp=sheep(...)` pulls the human head mesh into the new skull. Lids, lips and jaw keep working and the neck has no seam. After `human()`: `w.at(x,y,z)` gives points on the head, `w.eye(1)`, `w.er*w.k` the eyeball, `fangs(c,w,...)` teeth along the lips, `w.horn(s)`, `w.ear(s)`. Change a head with `form=lambda a,d: smin(d, ...)` (head units) and `land={...}` (landmarks). For another animal write a new maker next to these two: landmarks first, then the form.
- `reptile_skin(...)` returns (paint, bump): every scale with its own tone. Use it as the pattern for other hides: tone per hair lock, per wart, per patch.
- `python3 tools/creatures/build.py <file> <id> -c` = grey clay in 2 seconds. Get the SHAPE right there first (face from four sides, figure from four sides), then paint. Builds now queue by themselves, two at a time.
**See it in the real viewer**: `/home/claude/scratch/gal/two.sh id1,id2` (after export) writes `/tmp/two_<id>.jpg`: two angles and the face, in the game's own light and picture. This is what the client sees. He approved old_gregg in this view: that is the bar. Check every creature there before you report it, several ids in one call.
**Time and size** (8 GB, 2 cores, one deadline): builds queue inside `c.build()`. Use `tex=1536` for man-size and bigger, `tex=1024` for gnomes, skeletons, beetles and other small ones; 2048 only for the ogre, the stump and the lizard king. Never run a build only to look at a shape: that is what `-c` is for. `note` is text the client reads: no technical words in it.
**Rules**
1. No part of flesh may look stuck on. Heads, necks, hands, tails, breasts of birds: grown from the body mesh (morphs, `prop`, `disp`, `warp`), or, when it must be a separate part, sunk at least 3 cm into it, painted with the same paint function, with the join hidden by hair, cloth or a fold. A tail or a hump is a `part` with a wide root.
2. Silhouette: black out the figure. Can you tell who it is? If two of your creatures share an outline, change one: height, stoop, belly, arm length, headgear, load on the back.
3. Colour: three or more hues in every skin (cool on top and in the light, warm where blood is near: nose, knuckles, knees, ears, folds; dirt low down). Never one hue with noise on it. Clothes: a dark, a middle and a light tone, dirty hems, worn edges, stitches, patches, straps, buckles. Use the photos (`photo(p,n,'cloth_tweed',.3)` and so on).
4. The book's description decides what it is. Then invent what the book leaves open.
5. Look at the face at full size before you say done. Would it hold up next to a Resident Evil 4 villager or a Gothic 3 orc? If not, you are not done.
6. **Anatomy check, for every creature, before paint.** The client caught a lizard with human arms. That must not happen again. Ask of each animal part: what real animal is this from, and where are ITS joints? Then check in clay from the side, the front, the back and the top:
   - which way does each knee, elbow, heel and wrist bend, and is it at the right height? (goat: the "backward knee" is the heel, the real knee is up at the belly. Dog: elbow at the bottom of the chest, wrist low, heel high. Bird: the visible joint is the heel. Beetle: six legs from the THORAX, none from the abdomen; coxa, femur, tibia, tarsus. Spider: eight legs from the front body. Crab: legs from the sides of the shell.)
   - do muscles sit between the joints, and are the joints narrow? No balls, no sausages, no tubes of one thickness.
   - left and right limbs, front and hind limbs: different jobs, different shapes.
   - skeletons: rib count and shape, pelvis, two bones in forearm and shin, shoulder blades, a spine that connects skull and pelvis.
   - people: shoulders, elbow and knee height, hand size (chin to hairline), neck between the shoulders, eyes in the middle of the head. Old, fat, thin and short bodies have different proportions, not only a different scale.
   - does the weight stand over the feet? Do hands really hold what they hold? Do clothes hang, or are they painted skin?
   - does it still look right in walk, attack and death? Bent limbs must not collapse.
   When the book asks for something unnatural, make it on purpose and make it readable.

## Kit 2 (24 Dec, afternoon): READ THIS, it replaces capsule bodies
The client rejected the first wave: "they look like shit", clay bodies and noise textures. New rule: **anything with a human-like body is built on `human(...)`**, a sculpted human base mesh with real anatomy, hands, feet, faces, photo skin and painted joint weights. Example and quality bar: `tools/creatures/troglodytes.py` (`old_gregg`). Do NOT use `c.biped + body() + human_head()` any more, nor c_skin/capsule limbs for people.
- `pt=human(c,H=1.75,gender=1,age=.5,muscle=.55,weight=.5,race=(1,0,0),face={...},hunch=0,neckf=0,armdown=52,elbow=14,stance=3,toeout=8,prop={...},curl=.22,curl_l=,curl_r=1. (fist round a weapon),skin='old_lightskinned_male_diffuse',head=True,hide=None,disp=None,paint=None,bump=None,mouth=0.)` makes the skeleton (same bone names as before, all clip functions work) AND the body part `c.parts[0]`. Use tex=2048.
  - `face={'nose/nose-hump-incr':1.5,'ears/*-ear-shape-pointed':1.2,...}`: any of ~800 morphs; `morphs('nose|chin')` lists them (groups: head forehead eyebrows eyes nose mouth ears chin cheek neck torso breast stomach armslegs hip bodyshapes expression/units/caucasian). Values past 1 give caricature; a gnome nose is `nose-scale-depth-incr:2.2, nose-scale-vert-incr:1.6`. Expressions: 'expression/units/caucasian/...'. age .19 child, .5 young, 1 ancient; weight 1.3 or muscle 1.2 also work.
  - `prop={'head':1.7,'hand':1.3,'finger':(1.6,.8),'thigh':(.62,1.15),'shin':(.62,1.1),...}` = (length, girth): head neck torso uparm forearm hand finger thigh shin foot, or one side with `_l/_r`.
  - `disp(p,n)`->metres pushes the skin in or out (boils, hollow bellies, exposed ribs, wounds as pits). `hide(p)`->mask leaves out skin that clothes cover.
  - `paint(p,n,k)`: `k.skin` is the photo colour of the real skin at that point. Work ON it: `tint(k.skin,'#7d8a6a',.7)`, mix in rot, veins, dirt, blood, scars, tattoos, eyebrows (paint them, the photo has none), stubble. Never replace it by flat colour.
  - skins: young/middleage/old_lightskinned_male_diffuse(2), young/old_darkskinned_male_diffuse, young/middleage/old_lightskinned_female_diffuse, old_darkskinned_female_diffuse (files in /home/claude/scratch/mh/skins).
  - `pt`: eye_l eye_r nose chin mouth crown ear_l ear_r (points), eye_r_ (radius), tips_l/r toes_l/r, `pt['surf'](p)` nearest skin point, `pt['N'](p)`. Eyes: `for s in 'lr': c.eye(s,pt['eye_r_'],pos=pt['eye_'+s],iris=..)`.
  - `head=False` stops at the neck: then sculpt an animal head as its own part (res .004-.0045, 7000-10000 tris, dens 1.6, bump scales/wool) that overlaps the neck, as old_gregg does.
- Clothes: `dress(c,name,region,off=.012,push=,paint=,...)` cuts clothes out of the body itself so they fit and bend; region(p,n,w)-> signed metres (>0 covered), e.g. trousers `lambda p,n,w: np.minimum(waist_y-p[:,1], np.minimum(p[:,1]-.25,(w(['hips','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1))`. Folds are automatic. `group='f_helper-skirt'` = a long skirt for robes, dresses and tunics; layer several (shirt .008, waistcoat .016, coat .026). Hide the skin below with `hide`.
- `claws(c,L=.03,...)` for finger and toe claws; `spikes(points,dirs,length,r)`; `comb()` in troglodytes.py; `c.grip('r')` now gives the true grip of the posed hand.
- Photo materials: `photo(p,n,'leather_old',size_m)` (any file in assets/tex: cloth_linen cloth_sack cloth_tweed cloth_red_felt cloth_green cloth_red_velvet leather leather_old iron_rust iron_cast steel silver gold copper bone_old horn fur_wool bark_oak bark_pale wood_* flesh_raw fish_scale stone_scales stone_wall feathers hair_ginger obsidian moss* mud_floor), `tint(rgb,colour,k)`, `lum(rgb)`. c_cloth c_leather c_metal c_wood c_bone c_skin already use them. Real materials everywhere: no plain noise colours on big areas.
- Sdf parts for animals and heads: finer than before (res .004-.006, 5000-12000 tris) and always with a photo in the paint.
- Budget now: 25000-40000 tris for people (the base body alone is 26700; hide what is covered), up to 15000 for beasts.

## Look: which games to think of
Dark Messiah of Might and Magic, Resident Evil 4, Silent Hill 3, Gothic 3, Vampire Bloodlines: realistic proportions pushed into the grotesque, photo-based skin and cloth, muted dirty colours with one or two sick accents, wet highlights, deep shadow. Not cartoon, not clay, not clean. It has to stand in our dungeon (photo stone, moss, roots, candle light) without clashing.

## The book decides
The client's order: "above all use their description in the pdf". The adventure text is /home/claude/scratch/book_plain.txt, the monster book /home/claude/scratch/refs/tome.txt, pictures of a ghoul, troglodyte, ogre and spider in /home/claude/scratch/refs/z-*.png (page 60, 122, 94, 112). Before you design a creature, grep its entry and list its facts in a comment above the function (own words). Every physical fact must be VISIBLE on the model. Where the roster below or older code contradicts the book, the book wins. Invention only fills what the book leaves open. Take mood from the pictures, do not copy them.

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
Format: **id** (area, hp): BOOK facts first, then ours.

## troglodytes.py
All: reptilian humanoids, agile hands, long legs, short tail, spiky combs on head and arms, oily stinking skin that takes the colour of the wall; claws and bite; they eat rotten fish.
- `old_gregg` a16 12hp done (quality bar). - `nancy_fingers` a16 7hp: scrawny albino; ours: endless delicate fingers with stolen rings and thimbles, pink eyes, blue veins. - `tomfool` a16 8hp: constant gurgling giggles; ours: slack grin, tongue, necklace of fish heads, throws them.
- `pink_snivel` 7hp, `pink_dribble` 8, `pink_mope` 8 (wandering): snivelling PINK troglodytes dragging a leather bag full of blood, looking for Old Gregg who murdered their boss: one drags the bag, one wipes a running nose, one carries the boss's comb as a relic.
## ogre.py
- `ogre` a25 32hp Mutagenic Ogre: 9 ft (2.75 m), horned, dressed in animal hides (sheepskin, sackcloth), diseased flesh with weeping pustules, bulging eyes, one larger than the other, keys on a chain round the neck, club, mutating breath, snores like a bull, sings about cracking bones, carves birds. Boss.
- `mutant_boil` 1hp, `mutant_paw` 3, `mutant_eyes` 5, `mutant_snout` 6: degenerate humanoids, stunted and ape-like, 4 ft tall, lolling, babbling, bite. Each wears mutations from the ogre's list: weeping pustules, shrivelled dead hand, dense fur, extra blind eye, rubbery tentacle nose, red and pink blotches, flaking stinking skin.
## undead.py
- Seven ghouls a18 (4,7,8,9,12,12,13hp) `ghoul_bride ghoul_ferryman ghoul_twins_a ghoul_twins_b ghoul_butcher ghoul_monk ghoul_drowned_knight`: grotesque, animalistic undead; sodden river corpses tangled in river weed, OTHERWISE NAKED (weed and shadow cover what must be covered; no explicit anatomy), obvious rended wounds, claws and bite, no sound until they attack; they lie as corpses, then rise; they crawl and sniff for blood. Who they were shows only in body, hair, tan lines, a ring, a tonsure, scars. Drool, torn cheeks, too many teeth.
- `demi_ghoul` a19 5hp: fairly fresh half-devoured corpse, legless, remnants of rended plate mail, crawls. - `ghoul_earth` a29 9hp: entombed in black earth, five arrows in him.
- `jorg` a32 13hp Jorg the Defiler, wight: head smashed, brainless skull cavity exposed, glowing blue evil eyes, rusted chainmail nearly disintegrated, slender pale blue sword with serpents twisting along the blade, necklace of gold and ruby in the form of a snake. Once a champion of the White League. Boss.
- `shadow_gardener` a28 11hp: wavering humanoid form like a living shadow, tends the black plants, watering can on a frayed rope, hates warm blood; pure black, vines and black round fruit growing out of him. fx shadow.
## skeletons.py
Seven black skeletons, 9hp, swords, black bones, inert guards: `skel_pillar` a34 (silver sword, slimy algae), `skel_sand_a/b` a36 (white sand), `skel_dust_a/b` a38 (dust, cobweb veils), `skel_shrine_a/b` a46 (algae, muck).
## gnomes.py
All: 3 ft (0.92 m), long noses, braided beards (men), earthy flesh, straggly ROOTY hair, pointy red felt hats with one thing hidden underneath (coins, gem, ball of red wool, whiskey flask, apple, map, black pear, cinnamon bun, gold nugget, pet mouse); hammer or crossbow; empty sacks and satchels when foraging. Names and traits: Ogbold smelly; Grimm LEADER (chainmail blacker than night, shield studded with giant rat teeth, hammer); Loki old, hunched; Dreblem slovenly; Dorobold cackles; Migmir old, brewer; Fimir butcher; Batabsh fishbones; Beb f sneaky; Moblim f obese; Gribbl f PRIESTESS, Grimm's wife (knife, body decorated with twigs and mud); Heribotte old f grinning; Lob f knives; Sob f mad; Meribolle old f nostalgic; Jandly f traitor; Krob boy burpy; Grobe boy weepy; Horiddle girl evil; Sagglow girl kind. ids are the names in lower case.
Children (krob grobe horiddle sagglow): fully dressed, no cuts, no gore, no fighting: they flee, hide, throw a bun; sig clips only.
## fauns.py
Sheep-headed fauns a8, human-sized, 5 ft (1.52 m), fluffy wool poking out of their clothing, twinkling jet black eyes, bleating speech, welcoming and twee, man-eaters. - `ramius` 13hp master: chunky spiralling horns, well-mannered tweed jacket, short trousers; knife. - `ewely` 8hp docile: nub horns, polka-dot dress, bow on top of the head. - `shorny` 12hp suspicious: nub horns, black lace dress.
- `skull_barb skull_twist skull_rune skull_lamb` a9 (2,4,4,6hp): enchanted sheep skulls, rune-carved script of binding, wicked horns: stout spirals with barbs; fly and butt.
- `chair_wing chair_club` a7 (5,6hp): upholstered chairs, each strikes with two clawed arms.
- `hazrad` wandering 10hp Hazrad the Unholy: blue-robed magic-user, amulet of infravision, dagger, skulking, muttering about being late, collects teeth, husks and shredded hair in glass jars. - `bozurah` a10: phantasm of a white-whiskered, purple-robed wizard, benevolent gestures, breaks up (fx ghost). - `huugal` a25: human skull carved with runes, a cold consciousness that whispers. - `silver_gnome`.
## beasts.py
- `crab_spider` a14 8hp: spindly giant crab spider 5 ft long, takes the colour of the stone, red eyes glinting, drops from above, shrieks about sucking out innards.
- Seven giant fire beetles a39 2.5 ft long, three glowing glands: two above the eyes, one on the abdomen; clicking, slime from the lizard they eat. - Four giant tuataras a46 27hp: iguana-like, 8 ft long, olive scales, ridge of WHITE spikes along the back, hypnotic misty purple eyes, muck. - `bat_a/b/c`, `bat_ornery`, `kezek` (small purple lizard), three frogs, `rat_duchess` a59 fat friendly giant rat on a chain, `worm_scribe`.
## roots.py, jungle.py
- `stump` a60 32hp: rough stump 3 ft across, creepy face like a weeping child, jumble of roots swaying and twitching, laughs evilly to itself, megalomaniac; roots stab, voice charms. Final boss. - `face_codger face_pipsqueak face_dandy` a4: root faces covered in glowing green moss, orange-red eyes in the picture. - `grab_root` a3: a root with a finger-like tip. - `black_ivy` a26 black thorned ivy that lashes. - `rock_pixie` a43 angry.
- 24 evil tree babies a29 4hp: cute, chubby, happy, glowing yellow eyes, vicious needle fangs, climb. Ours: made of bark, moss and leaf, wooden dolls of the tree, never human infants.
## old_war.py
- `lizardman_blue_a.._d` wandering 10hp: aquatic humanoids with reptilian heads and tails, elixir-addled, daubed with blue paint, spears. - `lizard_figment` a38 15hp: GIANT lizard man (2.6 m), hunchbacked and rabid, wounded and bleeding, claws and bite. - `warrior_figment` a38 10hp: human, leather armour, spear, shield with a stag's head with ivy woven into the antlers, wounded and bleeding. - `hunter` a13 10hp: demented shade of the hunter: insane look in his eyes, bow in hand, sword at the belt, horn with the stag's head and ivy; incorporeal. - `hound_gnash` 5hp, `hound_howl` 7hp: his spectral hounds.
