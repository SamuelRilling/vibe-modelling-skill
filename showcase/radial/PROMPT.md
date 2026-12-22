# The radial-engine prompt, taken apart

> Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads.

Then one word: **send**.

Two sentences. They say what the engine is, how big it is, what you get at the end, how it moves and how it should look. Everything else (bore and stroke, rod lengths, fits, origins, part split, explode order) is left to the skill, which proposes all of it in its first reply for you to check. The evidence is from [`trials/`](trials/), where fresh agents answered variants of this prompt ([ANALYSIS.md](trials/ANALYSIS.md)), and from three final runs of the earlier wording ([VERDICT.md](final/VERDICT.md)). The prompt above, in its final wording, was run end to end and built in SolidWorks: [METHOD.md](METHOD.md).

## Phrase by phrase

| Phrase | Why it is there | Evidence |
|---|---|---|
| **5-cylinder radial engine** | The object and its count. Without them the agent has to guess both | The minimal prompt "Model a radial engine I can animate" ([v4](trials/v4-reply.md)) guessed 5 cylinders but made the engine Ø245, with the cylinders cast into the crankcase |
| **and make a GIF that shows it running, then its exploded view** | Asks for the result, not a capability. The skill then treats the GIF as a deliverable: the first reply proposes what it shows (the turn, the explode order, a colour per part, size and frames), the assembly spec carries it, and the build ends by rendering it. "Exploded view" is the phrase that makes every part that should fly apart its own part | All three final runs proposed a Render row and colours in the first reply, and wrote COLOURS and RENDER into the assembly spec.  The trial prompts said "I can animate and explode", a capability: the agents planned a model that *could* be animated and stopped at the specs. Without "explode", v4 merged the cylinders into the crankcase, so they could never come apart |
| **the crankshaft turns and all five pistons follow** | Names the driver and what follows it. The skill then fixes the ground part and the drive angle, and works out a master rod with link rods so all five pistons really move | Every trial with this clause built real master-and-link-rod kinematics and checked that all five pistons reach top dead centre at the same height |
| **about 200 mm across** | One overall size. The skill derives bore, stroke and every other size from it | V1–V3 each sized the engine backwards from it. They differed only in what "across" was measured over, which the skill now states |
| **Display model** | Switches on the skill's display detail level: visible, non-functional features, edge treatment on every part, and a few more details proposed beyond your list | Without it, detail was dropped as "mostly about looks" ([v4](trials/v4-reply.md)) or "display model only: no pushrods, no plugs" ([v1](trials/v1-reply.md)) |
| **finned cylinders and heads, pushrod tubes, spark plugs and bolt heads** | Concrete visible details, named. Named features are ordinary features to the skill. A style word like "realistic" or "sleek" is not | Every named item was delivered with sizes and positions ([v3](trials/v3-reply.md), [v3b](trials/v3b-reply.md)). With the v0.6 skill, each final run also proposed 5 details nobody named: rocker boxes, prop hub, exhaust stubs, ring grooves ([a2](final/a2-reply.md), [b](final/b-reply.md)) |

**Not in the prompt: "Strict."** In the trials, "Strict" added fits, tolerance classes and per-part origins. A display model doesn't use any of those, and strict alone didn't add one fillet. Since v0.6, display detail is its own switch, so the showcase prompt leaves "Strict" out. (Strict mode is now called refine.)

## Always say
- **What it is, and how many** of anything that repeats.
- **What you want at the end**, as a result: "make a GIF that shows it running, then its exploded view", not "I can animate it".
- **What it does, as verbs**: what turns, what follows, and that it comes apart in the exploded view.
- **One overall size.**
- **"Display model"** plus the visible details you care about, if it's meant to be looked at.

## Leave to the skill
Bore and stroke, rod lengths, kinematics, materials, fits, axes and origins, the split into parts, explode order and distances, build order, and the edge treatment (fillets, chamfers) and the joint pins (wrist and knuckle pins, as separate parts). In the trials every agent chose these well and checked them with numbers. Fixing them in the prompt only makes it longer and risks a conflict the skill then has to fix.

Two replies are the evidence for edges and pins. [showcase-first-reply.md](final/showcase-first-reply.md) answers this prompt, which names neither: it still gives every part an edge treatment (R and C values in the Edges column) and makes the joint pins 4 knuckle-pin and 5 wrist-pin parts. [d-reply.md](final/d-reply.md) also gives every part its edges, and builds the pins into the rods and pistons instead, so the pin split is the skill's call, and a version-dependent one.

## Don't say
- Style words without a feature: "sleek", "realistic look". Name the fin, the bolt, the fillet instead.
- Feature or part counts ("about 20 parts"). The skill sizes the build to the object.
- Build instructions ("extrude", "revolve"). The skill writes the spec in the form the CAD tool can build.

## Good practice
- **Read the first reply before you send.** It is the whole design: every value, every assumption, and the checks behind them. Change a row by saying so ("bore 24, stroke 26"). The skill shows only what changed.
- **"send" is final.** The spec builds exactly what the table showed. Change things before you send, not after.
- **One prompt, one object.** Add more detail later as a change turn: the skill writes a delta spec instead of starting again.
