<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · extra page Meshy Skill and Local Asset Pipelines · fetched 2026-11-16 -->

# Meshy Skill and Local Asset Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/skills/meshy-3d/references/blender-animation-handoff.md](meshy/skills/meshy-3d/references/blender-animation-handoff.md)
- [meshy/skills/meshy-3d/references/blender.md](meshy/skills/meshy-3d/references/blender.md)
- [meshy/skills/meshy-3d/references/cinematic-preflight.md](meshy/skills/meshy-3d/references/cinematic-preflight.md)
- [meshy/skills/meshy-3d/references/messaging.md](meshy/skills/meshy-3d/references/messaging.md)
- [meshy/skills/meshy-3d/references/preview-video.md](meshy/skills/meshy-3d/references/preview-video.md)
- [meshy/skills/meshy-3d/references/workflows.md](meshy/skills/meshy-3d/references/workflows.md)
- [meshy/skills/meshy-3d/scripts/blender_handoff.py](meshy/skills/meshy-3d/scripts/blender_handoff.py)
- [meshy/skills/meshy-3d/scripts/glb_stats.py](meshy/skills/meshy-3d/scripts/glb_stats.py)
- [meshy/skills/meshy-3d/scripts/render_preview.mjs](meshy/skills/meshy-3d/scripts/render_preview.mjs)
- [meshy/tests/test_blender_handoff.py](meshy/tests/test_blender_handoff.py)
- [meshy/tests/test_contract.py](meshy/tests/test_contract.py)
- [meshy/tests/test_render_preview.py](meshy/tests/test_render_preview.py)
- [meshy/tests/test_scripts.py](meshy/tests/test_scripts.py)

</details>



## Purpose and Scope
This page covers the technical implementation, workflow rules, cost gating mechanisms, and local utility scripts for the `meshy-3d` skill package inside the Meshy plugin (`meshy/skills/meshy-3d/`) [meshy/tests/test_contract.py:42](). While Meshy's backend API provides raw asset generation, local pipelines bridge platform delivery limitations (such as rendering 3D models into MP4 previews for messaging applications), automate geometry optimization via headless Blender execution, and perform lightweight binary glTF inspection without external dependencies.

---

## 1. Skill Workflow Rules and Cost Gating

The `meshy-3d` skill encodes operational guidelines adapted from the official server instructions (`meshy/skills/meshy-3d/references/workflows.md`) [meshy/skills/meshy-3d/references/workflows.md:1-2]. Because Hermes handles MCP server trust gates locally, the skill strictly governs credit expenditure, task failure retries, and format selection prior to execution.

### Rule Enforcement and Cost Mapping
Before executing any state-changing or credit-consuming tool (such as `meshy_text_to_3d`, `meshy_image_to_3d`, or `meshy_text_to_3d_refine`), the agent must confirm the model selection and associated credit cost with the user [meshy/skills/meshy-3d/references/workflows.md:8-10]. 

| Operation / Tool | Credit Cost | Notes |
| :--- | :--- | :--- |
| `meshy_text_to_3d` (Preview) | 5 to 20 credits | Varies by AI model variant (`meshy-7.1`, `meshy-6-lite`, etc.) [meshy/skills/meshy-3d/references/workflows.md:11-13] |
| `meshy_text_to_3d_refine` / `meshy_retexture` | 10 to 15 credits | Surcharge applies for 8K texture resolution [meshy/skills/meshy-3d/references/workflows.md:15] |
| `meshy_remesh` / `meshy_rig` / `meshy_uv_unwrap` | 5 credits | Fixed per processing action [meshy/skills/meshy-3d/references/workflows.md:16] |
| `meshy_animate` | 3 credits per action | Generates motion sequences [meshy/skills/meshy-3d/references/workflows.md:17] |

*Sources: [meshy/skills/meshy-3d/references/workflows.md:1-32](), [meshy/tests/test_contract.py:38-56]()*

### Workflow Routing & Code Entity Mapping
The following diagram connects user intents (Natural Language Space) to the execution rules and tool functions in the codebase (Code Entity Space).

```mermaid
graph TD
    UserIntent[""User Requests 3D Asset or Render""] --> SkillMatch[""meshy-3d SKILL.md Workflow Rules""]
    SkillMatch --> CheckCost[""Rule 1: Cost Gating & Confirmation""]
    CheckCost --> ToolCall{""Select MCP Tool Handler""}
    ToolCall -->|"Text Generation"| Text3D[""meshy_text_to_3d() [workflows.md:13]""]
    ToolCall -->|"Refinement"| Refine[""meshy_text_to_3d_refine() [workflows.md:15]""]
    ToolCall -->|"Rigging/Animation"| Rig[""meshy_rig() / meshy_animate() [workflows.md:16]""]
    
    Text3D --> ErrorHandling[""Rule 2: Check meshy_list_tasks() on 5xx/Timeout""]
    Refine --> ErrorHandling
    Rig --> ErrorHandling
    
    ErrorHandling --> LocalPipeline{""Post-Download Pipeline""}
    LocalPipeline -->|"Messaging App Preview"| PreviewScript[""render_preview.mjs [render_preview.mjs:1]""]
    LocalPipeline -->|"Game Engine Optimization"| BlenderScript[""blender_handoff.py [blender_handoff.py:3]""]
    LocalPipeline -->|"Topology Inspection"| StatsScript[""glb_stats.py [glb_stats.py:4]""]
```

*Sources: [meshy/skills/meshy-3d/references/workflows.md:1-50](), [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-12](), [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-7](), [meshy/skills/meshy-3d/scripts/glb_stats.py:1-5]()`

---

## 2. Local Video Preview Pipeline (`render_preview.mjs`)

Because messaging platforms (Discord, Telegram, Slack) cannot render native 3D assets, `render_preview.mjs` generates an MP4 turntable or animation preview locally using headless Chromium, three.js, and ffmpeg [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-11] [meshy/skills/meshy-3d/references/preview-video.md:1-8].

### Implementation and Execution Flow
The script runs deterministically, stepping frames via software WebGL (SwiftShader) without requiring a physical GPU [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-5].

1. **Argument Parsing (`parseArgs`)**: Validates input `.glb` paths, video size constraints (`a.size`), framerate (`a.fps`), and duration settings [meshy/skills/meshy-3d/scripts/render_preview.mjs:31-58].
2. **Tool and Dependency Discovery**:
   - Locates Hermes tool stores via `toolStores()` scanning `HERMES_RUNTIME_DIR` or `<HERMES_HOME>/tools` [meshy/skills/meshy-3d/scripts/render_preview.mjs:60-73].
   - Resolves binary dependencies (`ffmpeg` via `findFfmpeg()`, Chromium/Chrome via `findChrome()`) [meshy/skills/meshy-3d/scripts/render_preview.mjs:90-116].
   - Dynamically acquires or loads `three@0.180.0` from local `node_modules` or a cached npm tarball under `<HERMES_HOME>/cache/meshy-preview/` [meshy/skills/meshy-3d/scripts/render_preview.mjs:118-128].

```mermaid
graph TD
    Start[""node render_preview.mjs model.glb""] --> Parse[""parseArgs() [render_preview.mjs:31]""]
    Parse --> CheckEnv[""toolStores() & hermesHome() [render_preview.mjs:60]""]
    CheckEnv --> FindDeps[""Locate Dependencies""]
    FindDeps --> Chrome[""findChrome() [render_preview.mjs:97]""]
    FindDeps --> Ffmpeg[""findFfmpeg() [render_preview.mjs:90]""]
    FindDeps --> ThreeJS[""findThree() [render_preview.mjs:120]""]
    
    Chrome --> HeadlessRun[""Spawn Headless Chromium (SwiftShader)""]
    ThreeJS --> HeadlessRun
    HeadlessRun --> StepFrames[""Deterministic Frame Stepping (t = i/fps)""]
    StepFrames --> Encode[""FFmpeg H.264 MP4 Encoding""]
    Encode --> Output[""Emit JSON Result Line [render_preview.mjs:27]""]
```

*Sources: [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-128](), [meshy/skills/meshy-3d/references/preview-video.md:1-51]()*

---

## 3. Blender Optimization and Export Handoff (`blender_handoff.py`)

For game testing and production workflows, `blender_handoff.py` interfaces with Blender 4.2+ in background mode to optimize downloaded Meshy assets without altering the original source file [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-18].

### Key Functions and Lifecycle
- **Scene Isolation (`reset_scene`)**: Starts exclusively from Blender's factory-startup empty scene (`bpy.ops.wm.read_factory_settings(use_empty=True)`) to protect user configurations [meshy/skills/meshy-3d/scripts/blender_handoff.py:78-79].
- **Model Import (`import_any`)**: Dispatches format importers for `.glb`, `.gltf`, `.fbx`, or `.blend` files [meshy/skills/meshy-3d/scripts/blender_handoff.py:82-92].
- **Mesh Filtering and Decimation**: 
  - Filters non-exportable display helpers via `display_helpers()` and `mesh_objects()` [meshy/skills/meshy-3d/scripts/blender_handoff.py:94-108].
  - Computes exact triangle counts via `tri_count()` using evaluated dependency graphs (`bpy.context.evaluated_depsgraph_get()`) [meshy/skills/meshy-3d/scripts/blender_handoff.py:118-129].
- **Fresh Process Verification**: Re-opens the saved `.blend` export in a separate subprocess session to verify that polygon counts and image packed buffers successfully persist [meshy/skills/meshy-3d/scripts/blender_handoff.py:12-16, 114-115].

```mermaid
graph TD
    CLI[""blender --background --factory-startup --python blender_handoff.py""] --> Parse[""parse_args() [blender_handoff.py:49]""]
    Parse --> Reset[""reset_scene() [blender_handoff.py:78]""]
    Reset --> Import[""import_any(path) [blender_handoff.py:82]""]
    Import --> Filter[""mesh_objects() & display_helpers() [blender_handoff.py:94]""]
    Filter --> Eval[""tri_count() via depsgraph [blender_handoff.py:118]""]
    Eval --> Decimate[""Proportional Decimation (Collapse) [blender_handoff.py:55]""]
    Decimate --> Export[""Export .blend, .glb, and/or .fbx [blender_handoff.py:56]""]
    Export --> Verify[""Fresh-Process Verification Pass [blender_handoff.py:114]""]
    Verify --> EmitResult[""Print HANDOFF_RESULT JSON Line [blender_handoff.py:39]""]
```

*Sources: [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-150](), [meshy/skills/meshy-3d/references/blender.md:1-122]()*

---

## 4. Lightweight GLB Inspection (`glb_stats.py`)

When full DCC suites like Blender are unavailable or unnecessary, `glb_stats.py` provides a Python stdlib-only parser for binary glTF (`.glb`) files [meshy/skills/meshy-3d/scripts/glb_stats.py:1-11].

### Implementation Details
- **Header Parsing**: Reads the 20-byte binary glTF header, unpacking the chunk length and reading the JSON payload chunk [meshy/skills/meshy-3d/scripts/glb_stats.py:20-26].
- **Primitive Triangle Counting**: Iterates through all mesh primitives, evaluating accessor counts for positions, indices, and primitive draw modes (`mode == 4` for triangles, strips, and fans) [meshy/skills/meshy-3d/scripts/glb_stats.py:29-39].
- **Skeletal Binding Verification**: Traverses active scene node hierarchies to distinguish between unused skin definitions and active skeletal bindings (verifying nodes possessing both `mesh` references, `skin` indices, and primitive attributes `JOINTS_0` / `WEIGHTS_0`) [meshy/skills/meshy-3d/scripts/glb_stats.py:40-61].

```mermaid
graph TD
    ReadGLB[""Open .glb file binary stream""] --> ParseHeader[""Unpack 20-byte glTF Header [glb_stats.py:21]""]
    ParseHeader --> ParseJSON[""Load JSON Chunk & Accessors [glb_stats.py:26]""]
    ParseJSON --> CountPrims[""Iterate Primitives & Mode [glb_stats.py:29]""]
    CountPrims --> CalcTris[""Compute Triangles (indices // 3) [glb_stats.py:37]""]
    ParseJSON --> TraverseNodes[""Traverse Scene Graph Nodes [glb_stats.py:42]""]
    TraverseNodes --> CheckSkin[""Verify JOINTS_0 & WEIGHTS_0 Attributes [glb_stats.py:52]""]
    CalcTris --> OutputJSON[""Print File Stats JSON [glb_stats.py:71]""]
    CheckSkin --> OutputJSON
```

*Sources: [meshy/skills/meshy-3d/scripts/glb_stats.py:1-79](), [meshy/tests/test_scripts.py:40-50]()*

---

