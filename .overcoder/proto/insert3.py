# /// script
# dependencies = ["pywin32", "pillow"]
# ///
import sys, time
sys.path.insert(0,"sc2")
from make_gif import *
import mates as M
sw=solidworks(); method(sw,"GetDocuments","CloseAllDocuments"); sw.CloseAllDocuments(True)
from pathlib import Path
spec,err=lint_spec.read_assembly(Path("run3/radial5-engine-v1.assembly.txt").read_text(encoding="utf-8")); print(err)
R=Path("run3").resolve()
t0=time.time()
files={i:str(R/f"radial5-{p}-v{v}.SLDPRT") for i,(p,v) in spec.components.items()}
t=time.time()
for f in dict.fromkeys(files.values()):
    pass
print("open 12 parts",round(time.time()-t,1)); t=time.time()
m=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0,0); print("new",round(time.time()-t,1)); t=time.time()
names=win32com.client.VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_BSTR,list(files.values()))
xf=[]
for i in files:
    r,s=M.pose(*spec.placed.get(i,(0,)*6))
    xf+=[r[a][c] for c in range(3) for a in range(3)]+[v/1000 for v in s]+[1,0,0,0]
cs=win32com.client.VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_BSTR,[""]*len(files))
method(m,"AddComponents3","GetComponents")
r=m.AddComponents3(names,doubles(xf),cs)
print("AddComponents3",round(time.time()-t,1),"returned",len(r) if r else r)
cc=m.GetComponents(True); print(len(cc))
bad=0
for i,c in zip(files,r or ()):
    rot,s=M.pose(*spec.placed.get(i,(0,)*6)); a=c.Transform2.ArrayData
    want=[rot[x][k] for k in range(3) for x in range(3)]+[v/1000 for v in s]
    if math.dist(want,a[:12])>1e-6: bad+=1; print("off",i,c.Name2)
method(cc[0],"IsFixed"); print("poses off",bad,"fixed:",sum(bool(method(c,"IsFixed").IsFixed()) for c in cc), "total",round(time.time()-t0,1))
