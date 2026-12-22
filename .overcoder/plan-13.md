Status: approved 2026-12-22 (Q1: interfaces only) · rev 2 ✎ run 2: assembly global variables (a linked equations file does not update parts in SW 2020 via COM), approved by the user

---
## Plan 13 · A clearer, faster GIF, and sizes you can change in SolidWorks
**You'll be able to:** get a GIF whose moving parts stand out at a glance in about half the render time, then change a shared size (bore, stroke, rod length) once in SolidWorks and see every part follow.
**Runs:** 2 worker runs in series (one SolidWorks), then your second proof run · **Needs from you:** Q1 and a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | gif-look-speed | sonnet/medium | ~40 | on go, SolidWorks open |
| 2 | global-variables | opus/high | ~40 | after 1 is merged and Q1 is answered |
| 3 | proof run 2 (you) | Opus main | — | after 2 passes and you clear a push |

#### 1 · gif-look-speed
**Builds:**
- **Colours:** new COLOURS rule in SKILL.md and build-spec.md for a running GIF. Parts that stay put are neutral greys. Parts that move get clearly different, saturated hues, with no two moving parts the same grey or metal tone. A housing goes translucent only where it hides the mechanism, and no more than needed. This replaces "realistic material colours" as the default when the GIF shows motion.
- **View:** the default view looks along the axis the mechanism turns around when its motion lies in one plane (crank, rotor, gear train). Otherwise it stays isometric. Only the existing `front` / `top` / `right` / `isometric` views are used.
- **Render settings:** solidworks.md says they come only from the RENDER line: no wrappers and no patched constants. The proof run's 400 dpi wrapper doubled the capture size.
- **Speed:** make_gif.py renders at least 2× faster.
  - **CHECK FIRST:** time one frame's steps (rebuild, redraw, TIFF capture, trim) on a copy of the proof-run assembly. Never write in `D:\Escritorio\testrun0.9`.
  - Cut what dominates. The likely suspects are a full `ForceRebuild3` per turn frame, where `EditRebuild3` may be enough, and the print capture.

**Done when:**
- The proof-run assembly, copied, re-renders with the same RENDER line at least 2× faster than its measured baseline.
- Two matching frames from before and after show no loss: the overseer looks at both.
- Touched tests pass, then the full suite once.

#### 2 · global-variables
**Builds:** the shared sizes in `params.py` become SolidWorks global variables.
- `build.py` writes them to one equations file next to the parts.
- Each part links to that file.
- The dimensions made from a shared size are driven by an equation on it. Part files say which, by passing the name instead of a number.

**CHECK FIRST:** on SolidWorks 2020, a part linked to an external equations file takes a changed value on rebuild, through COM or `set_equation`.

**Done when:**
- In a copy of the single-cylinder example, changing `bore_d` in the equations file and rebuilding changes the piston and the cylinder bore together.
- `build.py` then reports both parts as changed by hand (KEPT), not as broken.
- The radial build still passes, with the same volumes as before.
- Touched tests pass, then the full suite once.

**Why opus:** a new contract between part files, `params.py` and SolidWorks. A wrong link gives a model that looks right but doesn't follow the change.

**Q1** Which sizes become global variables? *I'd pick only the interfaces named in the design reply (`bore_d`, `crank_r`, `rod_l`, ...): those are the sizes you'd change, and fewer links mean fewer ways to break. Every dimension in every part is the alternative: more to edit, many more equations, a slower rebuild.*

#### 3 · proof run 2 (you)
The radial prompt again, in a new empty folder, with your leaner setup and the plugin updated. It's compared with the proof run (4.72 M tokens, 25 messages) and the lean stock control (34.8 M, 151 messages, a clearer GIF). The GIF has to read at least as clearly as stock's. If you judge it good: `showcase/radial/PROMPT.md`, README and METHOD get the method and stats.

**Defaults:**
- Colour rule → contrast for moving parts only in a GIF that shows motion; a static render keeps realistic colours.
- View → standard views only; no tilted or turning camera.
- Speed gate → 2× on the same frames, measured on the proof-run assembly.
- No push until run 2 passes and you clear one.

**Cut by ponytail:** a camera that turns during the explode, like stock's (the view rule covers most of the gain); a DPI or quality field in RENDER (the wrapper misuse shows it would be used to slow renders down); colour palettes per kind of mechanism; a separate render benchmark (run 1's 2× gate is that measurement); a subagent check of the colour rule (proof run 2 checks it end to end, and a second check would prove the same thing); global variables for every dimension (Q1 default); run 2 in parallel with run 1 (one SolidWorks).

**Go:** clears runs 1 and 2 and their merges into main; run 2 also needs Q1.

ctx 69%
---
