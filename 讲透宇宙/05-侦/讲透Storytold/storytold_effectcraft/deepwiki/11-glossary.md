<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/effects.md](docs/effects.md)

</details>



This page provides detailed definitions of codebase-specific terms used within EffectCraft. Each term includes an explanation of its role, its implementation or data flow where relevant, and direct references to source code locations for deeper investigation.

---

## Tick

**Definition:**  
`Tick` is EffectCraft's fundamental unit of time. It is a 64-bit integer representing time with extremely high precision—specifically, there are 254,016,000,000 ticks in one second.

**Role:**  
The tick count is chosen as the least common multiple of common video frame and audio sample rates, allowing exact representation of time at common broadcast framerates including NTSC and SMPTE drop-frame timecode. Keyframe times and compositions operate in this tick space.

**Implementation:**  
The `Tick` type originates from the `effectcraft_time` crate and is used extensively within the engine, particularly for keyframe timing and timeline positioning.

```rust
use effectcraft_time::Tick;
```

**Key points:**  
- Tick is the time model base unit used throughout the engine's timing calculations, interpolation, and rendering schedules.
- Layer time, composition time, start time and stretch factor influence resolved keyframe times.

**Sources:**  
[docs/architecture.md:16-18](), [crates/engine/src/lib.rs:55]()

---

## CTI (Current Time Indicator)

**Definition:**  
CTI stands for "Current Time Indicator." It represents the current playback or editing time position within a composition in the user interface.

**Role and Implementation:**  
Inside the engine, the CTI is stored in `EditorState` as a mapping from composition `ItemId` to a `Tick` (time). This centralized tracking allows the UI and commands to know and modify the focus time.

```rust
pub struct EditorState {
    pub times: BTreeMap<ItemId, Tick>,
    // ... other fields ...
}
```

**Sources:**  
[crates/engine/src/lib.rs:174]()

---

## Session

**Definition:**  
The `Session` struct is the primary façade for controlling all state and actions in the EffectCraft engine.

**Role:**  
- It provides a single entry point for all user-visible actions as commands.
- It holds the current project (`Arc<Project>`), undo history, editor state, loaded plugins, expression engine, scripting host, and services.
- All UI frontends (desktop, CLI, MCP server) and agents dispatch commands through `Session::execute`.
- Manages copy-on-write snapshots for undo branching (`History`) and editor selection, opens comps, and scenes.

**Implementation Notes:**  
- Commands are JSON-parameterized functions executed through the session.  
- Sessions hold references to `Services` like file I/O, importers, and exporters.  
- Projects are shared via `Arc`, with copy-on-write for snapshots.

**Sources:**  
[crates/engine/src/lib.rs:1-6](), [docs/architecture.md:5-7]()

---

## CommandSpec

**Definition:**  
`CommandSpec` is the metadata and function signature for commands in EffectCraft.

**Details:**  
- Each command has a stable string ID, a label, menu path, shortcut(s), JSON parameters description, enable/disable predicates, and a run function.
- Commands are stored in a global registry accessible to UI, CLI, MCP, and scripting layers.
- Every user action is implemented as a command (e.g., `layer.newSolid`, `prop.set`, `keys.easyEase`).

**Core struct snippet:**
```rust
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub alt_shortcuts: &'static [&'static str],
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
    pub journal: bool,
}
```

**Sources:**  
[crates/engine/src/commands/mod.rs:100-116](), [crates/engine/src/lib.rs:59]()

---

## Comp (Composition)

**Definition:**  
A `Comp` is a timeline container in the EffectCraft document model representing a composition with layers, timing, and settings.

**Role:**  
- Compositions contain and arrange layers.
- Hold frame rate, dimensions, work area, duration, markers, and other timeline properties.

**Implementation:**  
- Defined in the `effectcraft_project` crate.
- Stored as an `Arc<Comp>` shared within an `Arc<Project>` for copy-on-write efficiency.
- Other items such as Footage and Solids exist alongside compositions.

**Sources:**  
[docs/architecture.md:66-68](), [crates/engine/src/lib.rs:54-57](), [`effectcraft_project::Comp` type](https://github.com/storytold/effectcraft/blob/main/crates/project/src/lib.rs#L100) (hypothetical)

---

## Item

**Definition:**  
An `Item` is a versatile container in a project representing any asset: folder, comp, footage, or solid.

**Role:**  
- Organizes project heirarchy.
- Holds ID, name, label, and contains compositional elements or media.

**Sources:**  
[docs/architecture.md:66](), [crates/engine/src/lib.rs:54-57]()

---

## LayerSource

**Definition:**  
`LayerSource` enum defines the origin/type of content of a layer.

**Variants:**  
- Footage (raster or vector),
- Precomposition (another `Comp`),
- Solid color,
- Text,
- Shape,
- Null,
- Camera,
- Light.

**Role:**  
- Layers reference `LayerSource` to know what content to render.
- Important for rendering pipeline decisions and parameter resolution.

**Sources:**  
[crates/render/src/lib.rs:32]()

---

## Buf

**Definition:**  
`Buf` is a wrapper type around an image buffer used during effect rendering.

**Role:**  
- Holds pixel data (`Image` from effectcraft_raster crate).
- Passed through effects and compositing operations.

**Sources:**  
[crates/render/src/lib.rs:30]()

---

## EffectSpec

**Definition:**  
`EffectSpec` represents the definition and metadata of an effect inside EffectCraft.

**Role:**  
- Every effect has a stable string ID, name, category (matching Effects & Presets panel),
- typed, defaulted parameter metadata with UI hints,
- CPU rendering function,
- and GPU support flag.
- Effect instances on layers are property groups instantiated from these specs.

**Sources:**  
[crates/effects/src/lib.rs:3-7]()

---

## Params

**Definition:**  
`Params` is a container structure holding parameter values evaluated at the current time for effects.

**Role:**  
- Stores parameter values as a hash map of string keys to `Value`s.
- Provides convenience getters for various types (float, vector2, color, bool, enum, string).

**Example usage:**
```rust
pub struct Params {
    pub values: HashMap<String, Value>,
}
```

**Methods:**
- `f(id)` – float value or 0.0
- `v2(id)` – 2D vector or `[0,0]`
- `color(id)` – RGBA color or white
- `b(id)` – boolean or false
- `e(id)` – enum index or 0
- `s(id)` – string or empty

**Sources:**  
[crates/effects/src/lib.rs:155-201]()

---

## EffectHost

**Definition:**  
A trait implemented by the renderer that exposes effect instance with querying capabilities.

**Role:**  
- Effects call this trait to query parameters, layer buffers, audio, mask coverage,
- query other layers and comps,
- request partial renders,
- and fetch either a current tick or a future tick version of a layer.

**Sources:**  
[crates/render/src/lib.rs:84-84]()

---

## LayerCache

**Definition:**  
A cache for storing rendered layers keyed by content hashes.

**Role:**  
- Avoids re-rendering unchanged layers.
- Keeps an LRU cache of rendered image buffers (`Arc<Image>`).
- Managed by `LayerStore` and `PrefetchStore` components.

**Sources:**  
[crates/render/src/lib.rs:28]()

---

## PrefetchStore

**Definition:**  
A cache prefetch mechanism component working alongside `LayerCache`.

**Role:**  
- Anticipates needed frames for smooth playback and scrubbing.
- Manages background fetching and caching of layer frames.

**Sources:**  
[crates/render/src/lib.rs:28]()

---

## Accelerator

**Definition:**  
The GPU acceleration interface trait.

**Role:**  
- Defines a common interface for a GPU-based compositor.
- Implemented by the `Gpu` struct in the `effectcraft-gpu` crate.
- Used by `Renderer` to offload rendering tasks to the GPU.

**Sources:**  
[crates/gpu/src/lib.rs:92]()

---

## Enc/Pool

- **Enc:** Shorthand for `wgpu::CommandEncoder`; handles batching GPU commands.
- **Pool:** Texture allocation pool implemented in `context::Pool` of the GPU crate. It recycles GPU textures to minimize expensive zeroed texture allocations by reusing textures once encoders are done.

**Sources:**  
[crates/gpu/src/context.rs:100-112]()

---

## Collapse Transformations

**Definition:**  
A layer setting controlling how transformations are applied to precomposition layers.

**Role:**  
- When enabled, transformations of a precomposition are collapsed with the outer comp.
- Permits continuous rasterization of vector layers and correct motion blur propagation through nested comps.

**Sources:**  
[crates/render/src/tests_collapse.rs:1-1]()

---

## Continuously Rasterize

**Definition:**  
An attribute predominantly applied to vector layers and precompositions with collapsed transformations.

**Role:**  
- Vectors are rasterized at output resolution instead of baking down early.
- Prevents pixelation on scaling.
- Enables smooth scaling animations of precomps using vector effects.

**Sources:**  
[crates/render/src/tests_collapse.rs:1-1]()

---

## Classic 3D vs Advanced 3D

**Classic 3D:**  
- A plane-based 3D compositor.
- Layers are flat planes positioned and oriented in 3D space.
- Supports depth sorting, shadows, depth of field (DoF), and bokeh effects.
- Runs mostly on the GPU.

**Advanced 3D:**  
- Supports complex 3D models (glTF/OBJ), Physically-Based Rendering (PBR), Image-Based Lighting (IBL), and shadow maps.
- Uses depth buffers and compute kernels for advanced features like supersampling, motion blur, and iris DoF.

**Sources:**  
[crates/gpu/src/lib.rs:9-20](), [crates/render/src/three_d/compose.rs:1-1]()

---

## Mercury

**Definition:**  
Internal codename for EffectCraft’s GPU acceleration system.

**Role:**  
- The `effectcraft-gpu` crate provides Mercury, which accelerates compositing and effect rendering through wgpu compute shaders.

**Sources:**  
[crates/gpu/src/lib.rs:1-2]()

---

## Track Matte

**Definition:**  
A compositing technique where one layer (the matte) controls the alpha/transparency of another layer.

**Role:**  
- Allows creative revealing or masking effects.
- Track matte layers work by using the alpha or luminance channel of the matte layer to mask the target layer.

**Sources:**  
[crates/render/src/lib.rs:6]()

---

## Precompose

**Definition:**  
The process of grouping multiple layers into a nested composition.

**Role:**  
- Organizes complex timelines.
- Enables reuse of animations and effects combined.
- Layers can be precomposed and treated as a single layer in parent comps.

**Sources:**  
[crates/engine/src/commands/project_items.rs:1-1]()

---

## Work Area

**Definition:**  
A user-defined segment of a composition’s timeline.

**Role:**  
- Limits playback, preview, or render/export scope.
- Allows focus on a portion of the timeline.

**Sources:**  
[docs/architecture.md:68]()

---

## ROI (Region of Interest)

**Definition:**  
An interactive rectangular region in the viewer to isolate rendering or analysis.

**Role:**  
- Limits rendering to user-defined areas to optimize preview performance or focus detail.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:201-203]()

---

## Essential Graphics / .ectemplate

**Essential Graphics:**  
- A feature enabling motion graphics template creation.
- Customizable parameters exposed for reuse and sharing.

**.ectemplate:**  
- The file format for saving Essential Graphics templates.

**Sources:**  
[crates/engine/src/templates.rs:1-1]()

---

## ScriptUI

**Definition:**  
A custom UI scripting system that enables dialogs, palettes, and dockable panels to be created with JavaScript.

**Role:**  
- ScriptUI windows can dispatch edits to the engine commands.
- Provides an After Effects compatible scripting model for user interfaces.

**Sources:**  
[crates/engine/src/scriptui.rs:1-1](), [docs/architecture.md:43-44]()

---

## MCP (Multi-Client Protocol)

**Definition:**  
An automation server protocol to enable external agents to drive EffectCraft.

**Role:**  
- Provides a JSON-RPC tool catalog.
- Allows command execution and state querying remotely.
- Supports headless operation or bridging to running UI frontends.

**Sources:**  
[docs/agents.md:9-11]()

---

## Control Protocol

**Definition:**  
A JSON-lines communication channel for controlling a running EffectCraft instance.

**Role:**  
- Allows external applications to send commands and receive live UI updates.
- Used for automated control and observation of EffectCraft behavior.

**Sources:**  
[docs/agents.md:11]()

---

## FastPreviews

**Definition:**  
Viewer feature optimized for rapid interactive previewing.

**Role:**  
- Uses lower-resolution rendering, frame skipping, or simplified computations.
- Provides fluid scrubbing and interaction while maintaining responsiveness.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:1-6]()

---

## Gesture

**Definition:**  
Enum representing interactive user gestures in the viewer.

**Variants include:**  
- Move layers, scale, rotate, pan view.  
- Create shapes or masks.  
- Vertex selection and drag.  
- Puppet pin operations.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:59-184]()

---

## FeatherPoint

**Definition:**  
A control point defining feathering on a mask edge.

**Role:**  
- Feather creates soft edges that blend mask boundaries.
- Important for smooth transitions and anti-aliasing mask shapes.

**Sources:**  
[docs/parity.md:70]()

---

## PinKind

**Definition:**  
An enum defining puppet pin types.

**Variants include:**  
- Position, Advanced, Bend, etc.

**Role:**  
- Different deformation behaviors for layer mesh manipulation.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:7]()

---

## Layers L0-L6

EffectCraft organizes its crates into layers enforcing dependency rules to maintain clean architecture.

| Layer | Description                                   | Example Crates                                     |
|-------|-----------------------------------------------|-------------------------------------------------|
| L0    | Foundation (time, geom, color, codecs)         | `time`, `geom`, `color`, `vp9enc`, `opusenc`    |
| L1    | Core data structures and algorithms            | `raster`, `keyframe`, `segment`, `psd`, `path`  |
| L2    | Document model and content                      | `project`, `text`, `effects`, `svg`, `pdf`       |
| L3    | Rendering and processing pipelines              | `render`, `media`, `expr`, `export`, `gpu`       |
| L4    | Engine core and scripting                        | `engine`, `script`, `host`                        |
| L5    | User interface and automation                    | `ui-egui`, `automation`                          |
| L6    | Applications and frontends                       | `effectcraft`, `effectcraft-cli`, `effectcraft-web` |

**Diagram:**

```mermaid
graph TD
    subgraph L6["L6: Applications"]
        eff[effectcraft]
        cli[effectcraft-cli]
        web[effectcraft-web]
    end

    subgraph L5["L5: UI & Automation"]
        ui[ui-egui]
        auto[automation]
    end

    subgraph L4["L4: Engine & Scripting"]
        eng[engine]
        scr[script]
        host[host]
    end

    subgraph L3["L3: Rendering & Processing"]
        ren[render]
        med[media]
        expr[expr]
        exp[export]
        gpu[gpu]
        inter[interchange]
        lottie[lottie]
        plug[plugin]
    end

    subgraph L2["L2: Document Model"]
        proj[project]
        text[text]
        effs[effects]
        svg[svg]
        pdf[pdf]
        model[model]
        track[track]
    end

    subgraph L1["L1: Core Data & Algorithms"]
        ras[raster]
        key[keyframe]
        seg[segment]
        psd[psd]
        path[path]
    end

    subgraph L0["L0: Foundation"]
        time[time]
        geom[geom]
        color[color]
        vp9[vp9enc]
        opus[opusenc]
        hevc[hevcenc]
        av1[av1enc]
    end

    eff --> ui
    eff --> eng
    cli --> eng
    web --> eng
    ui --> eng
    auto --> eng
    eng --> scr
    eng --> host
    eng --> ren
    eng --> med
    eng --> expr
    eng --> exp
    eng --> gpu
    eng --> inter
    eng --> lottie
    eng --> plug
    scr --> eng
    host --> eng
    ren --> proj
    ren --> text
    ren --> effs
    ren --> svg
    ren --> pdf
    ren --> model
    ren --> track
    med --> proj
    med --> ras
    expr --> proj
    expr --> key
    exp --> proj
    exp --> ras
    gpu --> proj
    gpu --> ras
    gpu --> effs
    inter --> proj
    lottie --> proj
    plug --> effs
    proj --> ras
    proj --> key
    proj --> time
    proj --> geom
    proj --> color
    text --> path
    effs --> proj
    effs --> text
    effs --> path
    effs --> track
    svg --> ras
    pdf --> svg
    pdf --> text
    model --> geom
    track --> geom
    ras --> time
    ras --> geom
    ras --> color
    key --> time
    key --> geom
    seg --> ras
    psd --> ras
    path --> ras
    path --> key
    time --> geom
    geom --> color
    vp9 --> time
    opus --> time
    hevc --> time
    av1 --> time
```

**Sources:**  
[docs/architecture.md:8-48]()

---

## xtask

**Definition:**  
EffectCraft uses a custom Cargo subcommand called `xtask` (`cargo xtask`) to manage build-time and development workflows.

**Role:**  
- Enforces layering rules (`xtask layers`).
- Compiles layers, builds web target (`xtask wasm`).
- Manages assets bundling (`xtask assets`).
- Runs continuous integration checks and linting (`xtask ci`).
- Supports release packaging workflows.

**Sources:**  
[docs/architecture.md:9]()

---

# Bridging Natural Language to Code Entities

### Concept to Code Mapping Diagram: Core Workflow

```mermaid
graph TD
    UI["User Interaction (UI / CLI / MCP)"]
    Session["engine::Session"]
    CmdRegistry["engine::commands::command_specs"]
    CmdHandler["Command Handler (e.g. layer.newSolid)"]
    Project["project::Project (Arc<Project>)"]
    History["engine::history::History (Undo Snapshots)"]
    EditorState["engine::EditorState (CTI, Selection)"]
    Services["engine::Services (File I/O, Importers)"]
    Renderer["render::Renderer"]
    LayerCache["render::cache::LayerCache"]
    FootageSrc["render::FootageSource"]
    Accelerator["gpu::Accelerator (Gpu)"]

    UI --> Session
    Session --> CmdRegistry
    CmdRegistry --> CmdHandler
    CmdHandler --> Project
    Project --> History
    History --> EditorState
    EditorState --> UI
    CmdHandler --> Services
    CmdHandler --> Renderer
    Renderer --> LayerCache
    Renderer --> FootageSrc
    Renderer --> Accelerator
```

Sources:  
[crates/engine/src/lib.rs:1-6](), [crates/engine/src/commands/mod.rs:100-116](), [crates/render/src/lib.rs:28]()  

---

### Concept to Effect System Code Mapping Diagram

```mermaid
graph TD
    EffectsPanel["Effects & Presets Panel"]
    EffectSpec["effects::EffectSpec"]
    Params["effects::Params"]
    EffectInstance["project::PropGroup (Effect Instance)"]
    EffectHost["render::EffectHost Trait"]
    RenderFn["effects::RenderFn (CPU) / gpu Kernels"]
    GPUKernel["gpu::WGSL Kernels (Mercury)"]

    EffectsPanel --> EffectSpec
    EffectSpec --> Params
    EffectSpec --> EffectInstance
    EffectInstance --> EffectHost
    EffectSpec --> RenderFn
    RenderFn --> EffectHost
    GPUKernel -. GPU version of RenderFn .-> EffectSpec
```

Sources:  
[crates/effects/src/lib.rs:3-7](), [crates/render/src/lib.rs:84](), [crates/gpu/src/lib.rs:1-20]()

---

# Summary

This glossary reveals the rigorous architecture and mappings within EffectCraft, bridging user-facing terms to exact Rust crate components and data types. It covers the fundamental data units like `Tick`, the command-driven `Session` core, document and rendering models, effect definitions and execution, GPU acceleration ("Mercury"), and developer tooling such as `xtask` and layering scheme. Together, these terms define the foundational vocabulary for navigating EffectCraft's codebase and architecture.

# End of Glossary