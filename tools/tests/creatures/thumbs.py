import cv2,json,os,numpy as np,math
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../assets/creatures/'); J=json.load(open(D+'index.json')); S=144; L=[m for m in J['creatures'] if os.path.exists(f'/tmp/thumbs/{m["id"]}.png')]; n=12; r=math.ceil(len(L)/n); im=np.zeros((r*S,n*S,3),np.uint8)
for i,m in enumerate(L): im[i//n*S:i//n*S+S,i%n*S:i%n*S+S]=cv2.resize(cv2.imread(f'/tmp/thumbs/{m["id"]}.png'),(S,S),interpolation=cv2.INTER_AREA); m['t']=i
J['thumbs']=dict(cols=n,rows=r); json.dump(J,open(D+'index.json','w'),indent=0); cv2.imwrite(D+'thumbs.webp',im,[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite('/tmp/thumbs.jpg',im); print(len(L),im.shape)
