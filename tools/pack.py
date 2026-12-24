"""bundle many small files into a few JSON packs: pack.py <site dir>"""
import sys,os,json,base64
S=os.path.join(sys.argv[1],'assets'); files=[]
for d in ('tex','audio'): files+=[f'{d}/{f}' for f in sorted(os.listdir(f'{S}/{d}'))]
idx={};packs=[];buf=bytearray()
def flush():
    global buf
    if not buf: return
    n=f'pack/{len(packs)}.json'; os.makedirs(f'{S}/pack',exist_ok=True); json.dump({'b64':base64.b64encode(bytes(buf)).decode()},open(f'{S}/{n}','w')); packs.append(n); buf=bytearray()
last=None
for f in files:
    d=f.split('/')[0]
    if len(buf)>5_500_000 or (last and d!=last): flush()
    last=d; b=open(f'{S}/{f}','rb').read(); idx[f]=[len(packs),len(buf),len(b)]; buf+=b; os.remove(f'{S}/{f}')
flush(); json.dump(dict(packs=packs,files=idx),open(f'{S}/pack.json','w'),separators=(',',':'))
for d in('tex','audio'): os.rmdir(f'{S}/{d}')
print(len(files),'files ->',len(packs),'packs')
