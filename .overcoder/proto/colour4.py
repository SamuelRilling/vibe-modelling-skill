# /// script
# dependencies = ["pywin32", "pillow"]
# ///
import sys, math, time, os
sys.path.insert(0, "sc")
from make_gif import *
from pathlib import Path
sw=solidworks(); method(sw,"GetDocuments")
model=[d for d in sw.GetDocuments() if method(d,"GetType").GetType()==2][-1]
none=win32com.client.VARIANT(pythoncom.VT_EMPTY,None)
comps={c.Name2:c for c in method(model,"GetComponents").GetComponents(True)}
def rd(c):
    g=c.MaterialPropertyValues
    return g and [round(x,2) for x in g]
bad=0
for n,c in sorted(comps.items()):
    method(c,"RemoveMaterialProperty2"); c.RemoveMaterialProperty2(1,none); r0=rd(c)
    v=[.1,.3,.8,1,1,.5,.4,.6 if int(n[4:6])%2 else 0,0]
    c.MaterialPropertyValues=doubles(v); g1=rd(c)
    c.MaterialPropertyValues=doubles(v); g2=rd(c)
    first=math.dist(g1,v)<.02; second=math.dist(g2,v)<.02; bad+=not second
    if not first or not second: print(n,"after removal",r0,"first",first,"second",second)
print("still bad after two writes:",bad)
sw.ActivateDoc3(method(model,"GetTitle").GetTitle(),False,0,out_int())
v=model.ActiveView; method(model,"ViewZoomtofit2","ShowNamedView2"); model.ShowNamedView2("",7); model.ViewZoomtofit2()
grab(model,Path(".").resolve()).save("colours.png")
