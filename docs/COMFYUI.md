# Galactic Force · ComfyUI asset pipeline

Use **imagetomodel** to turn one reference image or one turnaround sheet into a textured GLB. Each run should describe one asset. A character and a prop that need to move independently should go through separate runs.

The GLB is source art for Blender. Retopology, rigging, collision, LODs, scale and Roblox import happen downstream. The face counts below are reconstruction results, not game budgets.

## Run an asset

1. Open the saved **imagetomodel** workflow in ComfyUI Desktop. If an older tab is open, reopen it from Workflows. Section 02 should show **Source layout** with a **visor** toggle.
2. In section 01, load one image. Use a complete silhouette, a simple contrasting background and enough margin to keep thin parts inside the frame.
3. Choose the layout in section 02. Leave **visor** off for general assets. For a rounded or organic object, try disabling the hard-surface preset in section 06.
4. Click **Run** once. The graph selects the model. Wait for the job to complete, then inspect the result in section 10.
5. Find the numbered file under `output/3d/assets/asset_*.glb` in the configured ComfyUI output directory. Use the filename returned by the job if other jobs are running.

For example, choose **Single image** for a three-quarter vehicle render. For a sheet showing front, side, back and an action pose, use **Auto** if the first three views are clearly separated. The action pose is excluded.

## Input layouts

| Section 02 choice | Expected input | What the pipeline uses |
| --- | --- | --- |
| Auto | One object or a separated horizontal row on a contrasting background | Detects three or four silhouettes and uses the first three. Falls back to a single image when no qualifying row is found. |
| Single image | One photo, render or concept | Uses the whole image. Choose this explicitly for a multipart subject that Auto splits. |
| Pair | Two equal panels, front and back | Splits at the midpoint. No side views are invented. |
| Row, three views | Front, left-facing profile, back | Uses detected panels or equal thirds if no row is detected. |
| Row, four views | Front, left, back, right | Uses detected panels or equal quarters. The true right view contributes to texture projection only. |
| 2 × 2 | Front and left on top, back and right below | Splits into four equal cells in reading order. |
| Manual | Three irregularly placed views | Set the front, profile and back crop boxes on the normalized 1122 × 1402 canvas. Exclude labels, close-ups and other poses. |

Auto detects spacing and contrast. It cannot read captions, determine camera direction or distinguish a fourth action pose from a true right view. If the preview contains several copies of the asset, switch to Manual and check the crop boxes. Keep pose, proportions and camera height consistent across views.

## Architecture

```mermaid
flowchart TD
    Input["01 · Image or sheet"] --> Layout["02 · Select layout and observed views"]
    Layout --> Frame["03 · BiRefNet masks and framing"]
    Frame --> Route{"04 · Observed views"}
    Route -->|One| Single["Pixal3D single-view INT8"]
    Route -->|Two to four| Multi["Pixal3D multiview INT8"]
    Single --> Shape["05 · Structure and shape"]
    Multi --> Shape
    Shape --> Mesh["06 · Remesh and simplify"]
    Mesh --> Bake["07 · UVs, material, normals and AO"]
    Bake -->|Single or projection off| Export["10 · Textured GLB"]
    Bake -->|Sheet with projection on| Project["08 · Project observed views"]
    Project -->|Default| Export
    Project -->|Visor enabled| Detail["09 · Front detail patch"]
    Detail --> Export
```

- **Routing.** The source node reports the number of observed views. Four image slots keep the framing node compatible with every layout. Repeated placeholders are excluded from conditioning and projection. A pair uses front and back. Three- and four-view inputs encode front, left and back to limit memory use.
- **Geometry.** DINOv3 with NAF supplies image features. Pixal3D generates structure and shape latents. The TRELLIS.2 shape VAE decodes the mesh. The tested settings use 1024 shape resolution, 512 remeshing and a one-million-face ceiling. The ceiling does not add geometry to simpler meshes.
- **Materials.** The texture VAE supplies generated appearance. The workflow unwraps UVs, bakes normal and ambient occlusion detail, and packs the material into the GLB. General exports have three embedded 4K images covering base color, normals and packed material channels. Single-image runs infer unseen surfaces.
- **Optional visor.** This preset assumes a centered, full-body armored figure. It protects the head from multiview overlap and applies a small front patch. The red emission mode uses a bottom-right swatch heuristic and checks for red pixels on the head. It can miss dark visors or mistake paint for light. Leave it off for other subjects.

## Reproducing the local setup

This guide documents the installed graph. The article alone cannot recreate it. A new workstation also needs the exported `imagetomodel.json`, the local node modules below, their dependencies and the model files. Obtain those from the asset workstation before troubleshooting missing nodes.

| Location relative to ComfyUI | Required files or classes |
| --- | --- |
| `user/default/workflows/` | `imagetomodel.json` |
| `custom_nodes/asset_views.py` | `RXAssetViews`, `RXAssetCondition`, `RXAssetProjection` |
| `custom_nodes/character_studio.py` | `RXCharacterFinish` for optional emission. Keep installed so the graph validates. |
| `custom_nodes/asset3d_ultrashape/` | `Asset3DFrameViews` for framing |
| `models/diffusion_models/` | `pixal3d_int8_convrot.safetensors` and `pixal3d_multiview_int8_convrot.safetensors` |
| `models/clip_vision/` | `dino_v3_L_naf_fp32.safetensors` |
| `models/background_removal/` | `birefnet.safetensors` |
| `models/vae/` | `trellis_2_shape_vae_bf16.safetensors` and `trellis_2_texture_vae_bf16.safetensors` |

Desktop may store models in a shared model directory. Use the active installation’s Python environment with PyTorch, NumPy, SciPy and Pillow. The routing module calls ComfyUI’s native Pixal3D conditioning classes. After an update, restart the idle backend and validate both input paths before replacing a working graph.

## Automation through ComfyUI MCP

1. Run `server_info` to confirm the intended local backend. Check `system_stats` and the live queue before starting a heavy job.
2. Run `validate_workflow` against the saved graph. Resolve missing nodes and models first. Verify the input image exists in the server’s input directory.
3. Submit `run_workflow` with `wait=false` and retain the returned `prompt_id`. Poll `job` with that ID. A polling timeout does not justify another submission.
4. Record the returned GLB path, source image, layout, workflow revision, settings, execution time and QA result. Distinguish cached rebakes from full runs.

## Review before Blender handoff

- Compare front, side, rear and underside against the references. Inspect thin parts, silhouettes, disconnected accessories, seams, mirrored details and unintended glow.
- Check for open and nonmanifold edges, zero-area triangles, invalid UVs and missing embedded textures. Count disconnected pieces and decide which ones belong to the design.
- If small details disappear, lower the section 06 component filter from `0.0001` toward zero. Inspect for debris afterward. If textures double, verify view order and pose, then compare with projection disabled.
- Keep the source GLB and reference together. Record any invented or missing detail for the Blender artist.

### Local regression examples

| Input | Observed result | What it established |
| --- | --- | --- |
| Dropship, single image | 999,984 triangles, one component, three 4K maps | The cleanup pass reduced 80 components to one. The final pass reused cached work. |
| Infiltrator, automatic sheet | 703,924 triangles, one component, three 4K maps | The same graph selected the multiview model with visor mode off. |

Both exports had zero open edges, nonmanifold edges, zero-area triangles and out-of-range UVs in the local checks. These two examples do not establish visual fidelity for every asset category.

### Memory and recovery

The tested Windows machine had a Radeon RX 7700 with 16 GB VRAM and 16 GB system RAM. Available system RAM fell below 100 MiB during full runs. Run one job at a time and close other memory-heavy applications. Free VRAM alone does not establish system memory headroom.

If the backend exits during NAF encoding, check the last log entries and queue before retrying. Confirm that the server is back online and the required nodes loaded. Use the fewest genuine views that describe the asset. A 768-resolution remesh previously failed with an allocation error. Keep 512 as the starting point on this hardware.
