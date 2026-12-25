#!/bin/bash
# two.sh id,id  -> /tmp/two_<id>.jpg : the creature in the real viewer (game light, game picture), two angles and the face. One run at a time.
exec 9>/tmp/two.lock; flock 9; T=$(cd "$(dirname "$0")" && pwd); cd "$T/../../.." && python3 tools/creatures/index.py >/dev/null 2>&1; cd "$T"; IDS=$1 W=${W:-960} H=${H:-900} timeout 280 node g.mjs two.mjs | grep -v "GL Driver\|404"; for i in ${1//,/ }; do python3 -c "
import cv2,numpy as np,sys; i=sys.argv[1]; a=[cv2.imread(f'/tmp/two_{i}_{k}.png') for k in ('0','1','f')]; a=[q for q in a if q is not None]; cv2.imwrite(f'/tmp/two_{i}.jpg',np.hstack(a),[cv2.IMWRITE_JPEG_QUALITY,90])" $i; done
