# Heavy Siege Cannon (SYNTH-HSC-01) - DeepSeek trial task, 2026-12-13
Reference: `cannon_sheet.jpeg` (1728x2304, owner Gemini sheet). Already uploaded to ComfyUI input as
`Gemini_Generated_Image_sukeu9sukeu9suke.jpeg` (verified via /view, 2,251,101 bytes).
Sheet facts: length 1.65 m, muzzle at the LEFT of the right-side profile, double barrel, drum magazine under the receiver,
red emissive tubes/drum slots, cream ceramic + dark graphite + maroon trim.

Do in order, stop at the first failure and report:
1. Read `../COMFY_MCP_SETUP.md` and `../MULTIVIEW_PIPELINE.md`. Run `server_info`, `system_stats`.
2. Claim the bus (ComfyUI, no Blender). Confirm Blender is closed. Do not start otherwise.
3. Copy `../assault_rifle/rifle_api.json` to `cannon_api.json`. Patch LoadImage node 432 `image` to the uploaded name and the
   `Save3DAdvanced` prefix to `3d/quality/heavysiegecannon`. Crop boxes come from the right side profile (top-left of the sheet,
   about x 110-805, y 330-585 in the 1659-wide preview; multiply by 1.04 for the 1728 original). Check the crop node values yourself.
4. POST to `/prompt`, poll `/history/<id>`. Never use `set_workflow_slot` / `run_workflow` for this.
5. Read the GLB accessor min/max and report the bounds BEFORE anyone else does. Expected: one long axis about 3.5-4x the shortest
   horizontal axis (a prop, not a trooper). State which axis is long and where the muzzle is.
6. Release the bus claim. Stop. Blender cleanup is a separate step, judged by claude with a checker script.
Rules: do not touch other units' files, Blender, or Studio. Do not stop jobs you did not start. No cloud/partner tools.
