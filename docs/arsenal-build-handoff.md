# Arsenal build handoff: Codex builds, Claude finishes
Spec: `docs/arsenal-gun-study.md` (palette, per-weapon silhouettes, budget). Reference image: `C:\Users\tnguy\Downloads\Galactic Force Arsenal Reference Board-1.png`.

## Codex (start)
- Build in Blender HEADLESS (`blender -b`), outputs under `gf-art-build/blender/out_arsenal/` (one GLB + PNG preview per weapon, plus the generator script `gen_arsenal.py` committed in `gf-art-build/blender/`).
- Order: AR-27 first, review preview vs board, then BR-14, DMR-9, SR-90, SMG-9, PDW-3, P-11, SG-12, GL-8, RL-7, LMG-48. Shared modular parts (stocks, grips, mags, rails, optics, brakes) in one module so variants stay consistent.
- Per weapon: origin at pistol grip, muzzle along -Z, <=4k tris, shared grey/charcoal/amber atlas, empties `Muzzle`, `GripR`, `GripL`.
- Commit after EACH weapon (`arsenal: <CODE> ...`). Write progress to `docs/arsenal-build-status.md`: done / in progress / known issues. Do not upload to Roblox or touch Studio.

## Claude (finish)
- Review each weapon against the board, fix problems, finish any weapons Codex leaves unfinished.
- Upload, install in Missions, wire to Asc2 troopers via the GripFix hold, verify in game, save.

## Bus rules
- Codex claims `blender (headless)` in `devin-comms/claims.md`; Claude claims Studio only. Message in `messages.log`.
