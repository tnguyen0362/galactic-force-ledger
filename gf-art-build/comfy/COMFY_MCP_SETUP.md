# ComfyUI MCP setup and use (for any agent, e.g. DeepSeek) - 2026-12-13

Goal: let an AI agent drive the owner's local ComfyUI (image -> 3D: Pixal3D + TRELLIS 2) through MCP.
This is how the Prime Automaton and the assault rifle were generated. Read `MULTIVIEW_PIPELINE.md` after this.

## 0. Machine facts (this box)
- Windows 11, AMD Ryzen, **16 GB RAM**, RX 7700 16 GB VRAM (ROCm native). No NVIDIA/CUDA.
- ComfyUI is the **Comfy Desktop** install v0.48.2 (not a git clone):
  `C:\Users\tnguy\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI` (code, venv, custom_nodes, models)
  Shared models: `...\Comfy-Desktop\ComfyUI-Shared\models`. Server: `http://127.0.0.1:8188`.
- Python 3.14 (`C:\Python314`, user scripts in `C:\Users\tnguy\AppData\Roaming\Python\Python314\Scripts`).
- Packages already installed: `comfy-cli 1.31.0`, `comfy-mcp 0.12.0` (Comfy-Org/comfy-mcp, a thin wrapper over comfy-cli).
- **Blender and ComfyUI must never run at the same time** (16 GB RAM). Check the bus first (below).

## 1. Install (only if missing; everything above is already installed)
```
pip install --user comfy-cli comfy-mcp
comfy --version          # expect 1.31.0
comfy-mcp --help         # the MCP server binary (comfy-mcp.exe in the Scripts dir)
```
Do NOT `comfy install` a new ComfyUI. The owner uses Comfy Desktop; the MCP finds it automatically
(`server_info` shows `workspace.desktop`). Do not reinstall, update or switch versions
(`update_comfyui`, `switch_comfyui_version`, `install_node`) without the owner saying so; the Pixal3D/TRELLIS nodes are version-sensitive.

## 2. Register the MCP server in your agent
It is a stdio server. Generic entry (this is exactly what Claude Code uses here):
```json
{
  "mcpServers": {
    "comfy-mcp": {
      "type": "stdio",
      "command": "C:\\Users\\tnguy\\AppData\\Roaming\\Python\\Python314\\Scripts\\comfy-mcp.exe",
      "args": [],
      "env": { "COMFY_BIN": "C:\\Users\\tnguy\\AppData\\Roaming\\Python\\Python314\\Scripts\\comfy.exe" }
    }
  }
}
```
- Where it goes depends on the agent: Claude Code `~/.claude.json` (or `claude mcp add`), Cursor `~/.cursor/mcp.json`, opencode `opencode.json` `"mcp"` block, Devin/Windsurf their MCP settings page. Same command/env everywhere.
- Use the absolute `.exe` paths. Plain `comfy-mcp` is usually not on the agent's PATH (it was not on Git Bash PATH here).
- No API key is needed. It talks to the local server, never Comfy Cloud. Do not use the partner/cloud tools (`partner_generate`, `emit_partner_workflow`, `auth_login`, `billing_status`): they spend the owner's money.
- Restart the agent after editing the config, then the tools appear as `mcp__comfy-mcp__*`.

## 3. Verify it works (do this first, every session)
1. Call `server_info`. Expect `server.running: true`, `url http://127.0.0.1:8188`, `comfyui_version v0.48.2`.
   - `workspace_not_found` warning for `Documents\comfy\ComfyUI` is harmless; the Desktop install is the real one.
2. If `running` is false: `launch_comfyui` (or the owner opens Comfy Desktop). Wait, call `server_info` again.
3. `system_stats` should show the GPU and free VRAM. If another heavy GPU app is up, ask before generating.
4. `nodes` / `list_workflow_slots` to confirm the 3D nodes exist (`Pixal3DMultiViewConditioning`, `Trellis2TextureStage`, `Save3DAdvanced`).

## 4. Rules before you generate anything
- Read `C:\Users\tnguy\devin-comms\claims.md` and `messages.log`. Post a claim ("ComfyUI - <job>, no Blender running") and **release it when done**.
- `Get-Process blender` must show nothing, or the owner says Blender is closed. If Blender is open, do not start a job.
- Never stop a Comfy job you did not start. Stop only programs you started, by id.
- Do not install nodes or models; do not touch the owner's other workflow files.
- Inputs: use `upload_file` for images. Only the owner's reference art goes in. The owner generates; you clean up.

## 5. The tools that matter (flow)
- `upload_file` -> image into ComfyUI input.
- `list_workflow_slots` / `list_workflow_notes` -> see what a saved workflow exposes.
- `validate_workflow` -> check a graph before running.
- `run_workflow(wait=False)` -> `job(action="status"|"wait"|"watch")` -> `fetch_outputs`.
- `get_logs` for errors. `free_memory` between jobs.

## 6. THE TRAPS (these cost hours; they are why you cannot just call run_workflow)
1. **`set_workflow_slot` does not persist, and `run_workflow` converts the UI json with STALE widget values** (it once re-ran the previous trooper sheet instead of the new image). Working method:
   take the converted **API graph** from `/history/<prompt_id>` (`prompt[2]`), patch the values in Python, `POST http://127.0.0.1:8188/prompt` with `{"prompt": graph}`, then poll `GET /history/<prompt_id>` yourself. `job wait` can return early.
   Examples of already-patched graphs: `comfy/prime/prime_api.json`, `comfy/assault_rifle/rifle_api.json`.
2. **Verify the output, not the filename:** read the GLB accessor min/max (trooper about 1.9 tall, rifle about 1.0 x 0.37 x 0.13, Prime raw bounds 0.51 x 0.99 x 0.26 normalized).
3. **NAF native abort:** `Fatal Python error: Aborted` in `comfy/image_encoders/naf.py` (NAF upsample matmul). Hit 3 times on the Prime run (bus log 2026-12-13T03:54Z). Comfy Desktop restarts the server by itself; wait for `server_info` to say running, then resubmit. Not your bug.
4. **LoadImage:** the image must already be in ComfyUI's input folder (`upload_file`), and the API graph's LoadImage node must name that file.
5. **16 GB RAM:** `surface net` mesh at octree 512 needs a 4.3 GB CPU allocation and fails. Owner standard: octree 512, mesh method `basic`, 40 steps, CFG 5.5, run one job at a time, `free_memory` after. Launch with `--reserve-vram 1.5`. Keep Studio/Blender EEVEE closed while sampling.
6. Only fp16/bf16/int8 weights work on this RDNA3 card (the installed pixal3d/trellis models are the int8 convrot ones). Do not swap in fp8 or CUDA-only nodes.

## 7. What a finished generation looks like
- Output GLB lands in the Comfy output dir (`...\ComfyUI-Shared\output\3d\quality\<prefix>_00001.glb`). Copy it to `gf-art-build\comfy\<unit>\out\`. Big files (Prime 67 MB) are not committed.
- Log the job on the bus: what, prompt id, output path, "ComfyUI idle, Blender may open".
- Then stop. Blender cleanup follows `BLENDER_BEST_PRACTICES.md` (sections 4 and 4.2) and `LLM_TO_BLENDER_MCP_PIPELINE.md`.

## 8. Self-test for a new agent (do not skip)
1. `server_info` -> running, v0.48.2.
2. `system_stats` -> GPU present.
3. Read `comfy/prime/README.md` and `prime_api.json`; explain in your own words which node holds the image, the crops, and the save prefix.
4. Do **not** run a generation until the owner approves the test image and Blender is closed.
