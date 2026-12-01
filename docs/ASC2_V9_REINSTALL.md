# ASC2 v9 reinstall runbook (Ascendancy troopers)

Source: `gf-art-build/blender/asc2/asc2_gen.py` + `asc2_pipe.py` (copied from the untracked `C:\Users\tnguy\gf-art-build\blender`).
Built GLBs (not in git, ~7 MB each): `C:\Users\tnguy\gf-art-build\blender\out_asc2\Asc2_<Arch>.glb`, textures in `out_asc2\tex`.

v9 changes: no spikes, smaller pauldrons, bigger helm, smooth obsidian plates, wider/deeper torsos (tw/td), flex-suit ball joints at elbow/wrist/knee/ankle, visor lens. R15 15-part contract unchanged.

## Status
NOT installed in Studio. The old asset ids, `asc2_hold.json` and the v270 hold fix in Missions no longer match this geometry.

## Steps (need a Studio claim on the bus)
1. Upload the six GLBs via open_cloud_invoke (asset:write, model/gltf-binary).
2. Rerun `tools/art/hero/asc2_hold.py` for new hold data; regenerate `asc2_*_data.luau`.
3. Run GF_Asc2Installer in Missions Edit DM; reapply the RifleGrip fix (hold both hands center, yaw 180).
4. Never runtime-scale rigs; scale in Blender and re-export.
5. Verify in Play, save, owner publishes.
