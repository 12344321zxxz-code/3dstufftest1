"""Intel Open Image Denoise through ctypes for HDR lightmaps"""
import ctypes,glob,os,numpy as np,site,sys
def _lib():
    for d in [*site.getsitepackages(),'/usr/local/lib','/usr/lib/python3/dist-packages']:
        for t in glob.glob(d+'/**/libtbb.so.12*',recursive=True)[:1]: ctypes.CDLL(t,mode=ctypes.RTLD_GLOBAL)
    import importlib.util as u; p=os.path.dirname(u.find_spec('oidn').origin)
    c=sorted(glob.glob(p+'/lib.linux.x64/libOpenImageDenoise_core.so*'))
    for f in c: ctypes.CDLL(f,mode=ctypes.RTLD_GLOBAL)
    L=ctypes.CDLL(sorted(glob.glob(p+'/lib.linux.x64/libOpenImageDenoise.so*'))[0],mode=ctypes.RTLD_GLOBAL); return L
_L=None
def run(img):
    global _L
    if _L is None: _L=_lib()
    L=_L; vp=ctypes.c_void_p; cs=ctypes.c_char_p; sz=ctypes.c_size_t
    L.oidnNewDevice.restype=vp;L.oidnNewDevice.argtypes=[ctypes.c_int];L.oidnCommitDevice.argtypes=[vp];L.oidnNewFilter.restype=vp;L.oidnNewFilter.argtypes=[vp,cs];L.oidnSetSharedFilterImage.argtypes=[vp,cs,vp,ctypes.c_int,sz,sz,sz,sz,sz];L.oidnCommitFilter.argtypes=[vp];L.oidnExecuteFilter.argtypes=[vp];L.oidnGetDeviceError.argtypes=[vp,ctypes.POINTER(cs)];L.oidnGetDeviceError.restype=ctypes.c_int
    d=L.oidnNewDevice(0);L.oidnCommitDevice(d); a=np.ascontiguousarray(img[...,:3],dtype=np.float32); o=np.zeros_like(a); h,w=a.shape[:2]
    f=L.oidnNewFilter(d,b"RTLightmap"); L.oidnSetSharedFilterImage(f,b"color",a.ctypes.data_as(vp),3,w,h,0,0,0);L.oidnSetSharedFilterImage(f,b"output",o.ctypes.data_as(vp),3,w,h,0,0,0);L.oidnCommitFilter(f);L.oidnExecuteFilter(f); m=cs()
    if L.oidnGetDeviceError(d,ctypes.byref(m)): raise RuntimeError(m.value)
    return o
