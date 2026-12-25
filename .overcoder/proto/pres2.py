# /// script
# dependencies = ["pywin32", "pillow"]
# ///
import sys
sys.path.insert(0, "sc")
from make_gif import *
sw=solidworks(); method(sw,"GetDocuments")
m=[d for d in sw.GetDocuments() if method(d,"GetType").GetType()==2][-1]
F=Path("fr").resolve()
comps={c.Name2:c for c in method(m,"GetComponents").GetComponents(True)}
maths=method(method(sw,"GetMathUtility").GetMathUtility(),"CreateTransform")
print("SW floor/scene:", m.ActiveView.FrameState)
cols={"crankcase":(.72,.74,.76,.85),"front-cover":(.68,.7,.71,.85),"barrel":(.24,.25,.26,.85),"head":(.76,.77,.79,.85),"master":(.75,.1,.1,0),"piston":(.85,.85,.86,0),"crank-":(.35,.38,.4,0)}
t=time.time()
for n,c in comps.items():
    for k,v in cols.items():
        if k in n and "tube" not in n:
            for _ in (0,1): c.MaterialPropertyValues=doubles([*v[:3],1,1,.5,.4,v[3],0])
print("colour",round(time.time()-t,2))
method(m,"ShowNamedView2","ViewZoomtofit2"); m.ShowNamedView2("",7); m.ViewZoomtofit2(); m.ActiveView.DisplayMode=4
out=[grab(m,F)]
m.EnablePresentation=True
moved=[c for n,c in comps.items() if "tube" not in n and any(k in n for k in("barrel","head","plug"))]
for d in (.03,.06):
    t=time.time()
    for c in moved:
        a=c.Transform2.ArrayData; r=math.hypot(a[9],a[10])
        c.PresentationTransform=maths.CreateTransform(doubles([1,0,0,0,1,0,0,0,1,a[9]/r*d,a[10]/r*d,0,1,0,0,0]))
    t1=time.time(); p=grab(m,F); out.append(p); print(len(moved),"moves",round(t1-t,2),"grab",round(time.time()-t1,2))
m.EnablePresentation=False; out.append(grab(m,F))
s=Image.new("RGB",(1240,680))
for i,x in enumerate(out): s.paste(x.resize((620,340)),((i%2)*620,(i//2)*340))
s.save("pres.png")
