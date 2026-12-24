"""assets/creatures/index.json from the exported creatures (order = roster below; anything else goes to the end of its group)"""
import json,os,glob,re
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); D=R+'/assets/creatures/'; areas={a['num']:a['name'] for a in json.load(open(R+'/assets/world.json'))['areas'] if a.get('num')}
G=[('burrow','The burrow and its guests'),('gnomes','Heretic gnomes'),('trogs','Troglodytes'),('ogre','The ogre and his mutants'),('undead','Drowned and buried'),('skeletons','Black skeletons'),('old_war','The old war'),('beasts','Beasts and vermin'),('roots','Things that grow'),('babies','Evil tree babies')]
NOTE=dict(burrow='Fauns, furniture and wizards of the west side.',gnomes='The twenty who worship the stump.',trogs='They fish. They do not mind what they catch.',ogre='Area 25. Do not wake him.',undead='The river gives them back.',skeletons='Seven guards. They wait for lever 2.',old_war='The White League against the reptile cult.',beasts='What crawls, flies and hops.',roots='The Evil Stump and its relations.',babies='All twenty-four of them.')
order=re.findall(r'`([a-z_0-9]+)`',open(R+'/docs/CREATURES.md').read().split('# The roster')[1]); C=[]
def group(j):
    g,i=j['group'],j['id']
    if i.startswith('skel'): return 'skeletons'
    if i=='ogre' or i.startswith('mutant'): return 'ogre'
    if i.startswith('baby'): return 'babies'
    if i in('stump','face_codger','face_pipsqueak','face_dandy','grab_root','black_ivy','rock_pixie'): return 'roots'
    if i.startswith(('lizardman','lizard_f','warrior','hunter','hound')): return 'old_war'
    if i.startswith('ghoul') or i in('demi_ghoul','jorg','shadow_gardener'): return 'undead'
    return g if g in dict(G) else {'trog':'trogs','gnome':'gnomes','fauns':'burrow','beast':'beasts'}.get(g,'beasts')
old={}; t=None
if os.path.exists(D+'index.json'): o=json.load(open(D+'index.json')); old={m['id']:m.get('t') for m in o['creatures']}; t=o.get('thumbs')
for f in sorted(glob.glob(D+'*.json')):
    b=os.path.basename(f)[:-5]
    if b in('index','sounds'): continue
    s=open(f).read(); j=json.JSONDecoder().decode(s); a=j.get('area') or ''; n=re.findall(r'\d+',a); w=', '.join(areas.get(int(x),'') for x in n if int(x) in areas)
    C.append(dict(id=j['id'],name=j['name'],group=group(j),where=(f'Area {n[0]}, {w}' if w and n else a.capitalize()),hp=j['hp'],weapon=j.get('weapon') or '',note=re.sub(r'\s*\((?:wall relief|tech|hang)[^)]*\)','',j.get('note') or ''),tris=(j['body']['ni']//3),kb=len(s)//1024,cuts=len(j['cuts']),clips=[k['name'] for k in j['clips']],t=old.get(j['id'])))
C.sort(key=lambda m:([g for g,_ in G].index(m['group']),order.index(m['id']) if m['id'] in order else 999,m['id']))
json.dump(dict(first='ramius',groups=[dict(id=g,name=n,note=NOTE[g]) for g,n in G],creatures=C,thumbs=t),open(D+'index.json','w'),indent=0); print(len(C),'creatures',sum(m['kb'] for m in C)//1024,'MB')
