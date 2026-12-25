"""Write one thin disc per material name in solidworks.md (bench.py puts it in this folder) and their static stack: a cone,
so that every disc shows its rim and its top."""
import colorsys
import re
from pathlib import Path

HERE, T = Path(__file__).parent, 6.0
listed = (HERE / "solidworks.md").read_text(encoding="utf-8").partition("Material names")[2].split("\n\n")[1]
materials = re.findall(r"`([^`]+)`", listed)
if len(materials) < 10:
    raise SystemExit("no list of material names after 'Material names' in solidworks.md")
discs = [f"disc{n:02d}" for n in range(1, len(materials) + 1)]


def colour(n):
    rgb = colorsys.hsv_to_rgb(n * 0.381966 % 1, (0.85, 0.5)[n % 2], (0.9, 0.6, 0.75)[n % 3])  # golden angle: neighbours differ
    return "#" + "".join(f"{round(255 * v):02x}" for v in rgb)


for n, (disc, material) in enumerate(zip(discs, materials)):
    r = 25 + 4 * (len(discs) - n)
    (HERE / f"stack-{disc}-v1.py").write_text(
        f'add_revolved_profile(profile_mm=[[0, 0], [{r}, 0], [{r}, {T}], [0, {T}]], name="Disc")\n'
        f"set_material(name={material!r})\nexpect(bodies=1)\n", encoding="utf-8")

text = "\n".join([
    f"ASSEMBLY: materials v1 · ground {discs[0]} · units mm · file stack-materials-v1",
    "COMPONENTS:", *(f"  {d} = {d} v1" for d in discs), "MATES:",
    "PLACED:", *(f"  {d} · at (0, {n * T}, 0) mm" for n, d in enumerate(discs) if n), "MOVES: none", "DRIVER: none",
    "COLOURS:", *(f"  {d} = {colour(n)}" for n, d in enumerate(discs)),
    "RENDER: stack-materials-v1.gif · view from (0.5, 1, 1)",
    f"EXPECT: {len(discs)} components · 0 mates · no interference as placed"])
(HERE / "stack-materials-v1.assembly.txt").write_text(text + "\n", encoding="utf-8")
