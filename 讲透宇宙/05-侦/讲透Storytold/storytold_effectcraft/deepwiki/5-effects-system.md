<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 5 Effects System · fetched 2026-11-16 -->

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [docs/effects.md](docs/effects.md)

</details>



The Effects System in EffectCraft provides a comprehensive framework for defining, registering, and applying visual and audio effects to project layers. It comprises an effect registry, a flexible and typed parameter model, and a categorization of effects into families matching the Effects & Presets panel. The system is designed for both CPU and GPU execution, ensuring consistent and fully featured rendering replicating the behavior of standard industry tools.

Effect instances are stored as ordinary property groups, allowing parameters to be animated, driven by expressions, and addressed uniformly with other properties in the document model. The system also supports upgrading effect instances from older versions for project compatibility.

This page offers a high-level overview of the core concepts and system organization. For detailed technical information, refer to the child pages:
- [Effect Registry and Parameter Model](#5.1)
- [Effect Catalog by Category](#5.2)
- [Simulation and Particles](#5.3)
- [Color Management and LUTs](#5.4)
- [Plugin Host (WASM Effects)](#5.5)

---

## Effect Registry and Parameter Model

At the core, every effect is an `EffectSpec` struct describing a unique stable identifier (e.g. `ec.blur.gaussian`), display name, category for UI grouping, parameter specifications with default values and UI hints, and the CPU render function implementing its visual processing [crates/effects/src/lib.rs:3-7](). GPU rendering is indicated by a boolean flag in each spec.

Effect instances on layers are stored as `PropGroup`s (property groups) that hold parameters and their animated values. The `Params` struct models the parameters' runtime values as a map keyed by parameter ids, supporting multiple data types such as floats, colors, booleans, enums, vectors, and strings. It provides accessor methods to read typed values conveniently and supports nested parameter groups, flattened by special naming conventions [crates/effects/src/lib.rs:148-201]().

To sustain compatibility with project files authored under older versions of EffectCraft, the system provides an effect instance migration mechanism. This refreshes stored effect parameter groups to align with current `EffectSpec` definitions, including renaming parameters (using a mapping `PARAM_ID_ALIASES`), regrouping parameters into new hierarchical groups, updating display names and UI hints, and remapping popup option labels for reordered enumerations [crates/effects/src/migrate.rs:1-102]().

### Effect Registry and Parameter Model Structure

```mermaid
graph TD
  A["EffectSpec (crates/effects/src/lib.rs)"] -->|Defines| B["id: &str (stable effect id)"]
  A -->|Defines| C["name: &str (display name)"]
  A -->|Defines| D["category: &str (effects & presets category)"]
  A -->|Defines| E["params: Vec<ParamSpec>"]
  A -->|Defines| F["render: RenderFn (CPU function)"]
  A -->|Flags| G["gpu: bool (GPU capable)"]
  A -->|Flags| H["float: bool (32-bit float processing)"]

  E --> I["ParamSpec (parameter specification)"]
  I --> J["id: &'static str"]
  I --> K["name: &'static str"]
  I --> L["default: Value"]
  I --> M["ui: ParamUi (UI presentation hints)"]

  N["Effect Instance (on layer)"] --> O["PropGroup (effectcraft_project)"]
  O --> P["Params (holds current parameter values)"]
  P --> Q["values: HashMap<String, Value>"]

  subgraph "Effect Instance Migration (crates/effects/src/migrate.rs)"
    R["Old saved instance"] --> S["upgrade_instance()"]
    S --> T["PARAM_ID_ALIASES (parameter renames)"]
    S --> U["POPUP_LABEL_ALIASES (popup option label remaps)"]
    S --> V["Refreshed instance matching latest EffectSpec"]
  end
```

Sources: [crates/effects/src/lib.rs:3-7,148-201](), [crates/effects/src/migrate.rs:1-102]()

Behind the scenes, effect specs form a global effect registry from which effect implementations and UI catalogs are generated. The registry is used to build the user-facing effects catalog documentation and govern runtime effect instantiation and rendering.

For comprehensive details of the effect registry, parameters, effect context, instance migration, and GPU support gating, see [Effect Registry and Parameter Model](#5.1).

---

## Effect Catalog by Category

EffectCraft organizes effects into categories mirroring the standard Effects & Presets panel, facilitating users' mental models and smooth interoperability. The main categories include:

- 3D Channel
- Audio
- Blur & Sharpen
- Channel
- Color Correction
- Distort
- Expression Controls
- Generate
- Immersive Video
- Keying
- Matte
- Noise & Grain
- Obsolete
- Paint
- Perspective
- Simulation
- Stylize
- Text
- Time
- Transition
- Utility

This categorization is codified as a static string slice, defining the order effects appear within the UI [crates/effects/src/lib.rs:123-146]().

EffectCraft currently ships over 300 effects with more than 3000 parameters implemented fully by the engine, many with matching GPU-accelerated implementations providing identical results [docs/effects.md:1-11](). The comprehensive effect catalog includes effect IDs, parameter counts, GPU compatibility, 32-bit float support, and implementation status records maintained in `crates/effects/src/catalog.rs` and generated as Markdown documentation [crates/effects/src/catalog.rs:3-136]().

### Effect Categories and Sample Effects

```mermaid
graph TD
  CATEGORIES["Effect Categories (crates/effects/src/lib.rs:123-146)"] --> A3D["3D Channel"]
  CATEGORIES --> AUDIO["Audio"]
  CATEGORIES --> BLUR["Blur & Sharpen"]
  CATEGORIES --> CHANNEL["Channel"]
  CATEGORIES --> COLOR["Color Correction"]
  CATEGORIES --> DISTORT["Distort"]
  CATEGORIES --> EXPR["Expression Controls"]
  CATEGORIES --> GEN["Generate"]
  CATEGORIES --> IMMERSIVE["Immersive Video"]
  CATEGORIES --> KEYING["Keying"]
  CATEGORIES --> MATTE["Matte"]
  CATEGORIES --> NOISE["Noise & Grain"]
  CATEGORIES --> OBSOLETE["Obsolete"]
  CATEGORIES --> PAINT["Paint"]
  CATEGORIES --> PERSPECTIVE["Perspective"]
  CATEGORIES --> SIMULATION["Simulation"]
  CATEGORIES --> STYLIZE["Stylize"]
  CATEGORIES --> TEXT["Text"]
  CATEGORIES --> TIME["Time"]
  CATEGORIES --> TRANSITION["Transition"]
  CATEGORIES --> UTILITY["Utility"]

  A3D --> EC33D1["3D Channel Extract (ec.3d.channelextract)"]
  BLUR --> ECBLUR1["Gaussian Blur (ec.blur.gaussian)"]
  COLOR --> ECCOLOR1["Hue/Saturation (ec.color.huesaturation)"]
  TEXT --> ECTEXT1["Numbers (ec.text.numbers)"]
```

Sources: [crates/effects/src/lib.rs:123-146](), [docs/effects.md:1-11](), [crates/effects/src/catalog.rs:3-136]()

Not all effect parameter settings are runnable on the GPU for every effect, especially when non-default popup options or complex modes are enabled. The function `gpu_supported(id, ctx)` in `crates/effects/src/catalog.rs` determines, at runtime, whether the GPU kernel can handle the current instance parameters or if a CPU fallback is necessary [crates/effects/src/catalog.rs:93-112]().

For an exhaustive enumeration of the effects by category including GPU support, see [Effect Catalog by Category](#5.2).

---

## Simulation and Particles

EffectCraft includes a rich set of simulation effects spanning multiple layers of complexity, implemented predominantly in the `sim`, `sim2`, and `sim3` modules. These include particle systems, physics-driven droplets and bubbles, wave grids, shattering and piece-driven dynamics, and hair simulations [crates/effects/src/sim.rs:1-185, crates/effects/src/sim2.rs:1-175, crates/effects/src/sim3.rs:1-164](). 

Particles and complex simulations are deterministic and cacheable via `SimCache`, enabling scrubbing and independent frame rendering. CPU-side sprite and piece plans provide frame layouts for rendering passes.

GPU-accelerated simulation rendering is done via specialized compute passes in the GPU crate, invoking rasterization and shading kernels with prepared simulation data shared with the CPU implementation [crates/gpu/src/fx_sim.rs:1-152]().

### Simulation Effects and GPU Bridge

```mermaid
graph TD
  EffectsSim["Simulation Effects (crates/effects/src/sim.rs,sources)"] --> SimCache["SimCache (caches simulation states)"]
  EffectsSim --> SpritePlan["SpritePlan (particle sprites)"]
  EffectsSim --> PiecePlan["PiecePlan (textured 3D pieces)"]

  EffectsSim --> GPUFXSim["GPU fx_sim module (crates/gpu/src/fx_sim.rs)"]
  GPUFXSim --> ComputeKernels["Compute/shader kernels (fxm_*)"]

  SpritePlan --> RenderPass["Raster / shading render pass"]
  PiecePlan --> RenderPass

  RenderPass --> Output["Final composited frame"]

  SimCache --> CalcFrames["Arbitrary frame calculation from 0"]

  EffectsSim -.-> CPUFX["CPU effect implementations (EffectsSpec.render)"]
```

Sources: [crates/effects/src/sim.rs:1-185](), [crates/effects/src/sim2.rs:1-175](), [crates/effects/src/sim3.rs:1-164](), [crates/gpu/src/fx_sim.rs:1-152]()

For extensive coverage of simulation effects and particle system details, including deterministic stepping, GPU acceleration, and golden-image tests, see [Simulation and Particles](#5.3).

---

## Color Management and LUTs

Color management in EffectCraft is implemented to deliver high fidelity and accurate color transformations. The effects system integrates OpenColorIO (OCIO) support, allowing users to apply complex color transformations and LUTs (Look-Up Tables) within compositions [crates/effects/src/lib.rs:111-114](). 

The `ocio` and `ocio_config` modules provide necessary infrastructure such as color stabilizer maps, OCIO configuration handling, and GPU color transformation programs.

LUT effects and color management utility effects are implemented both CPU-side (loading and applying LUTs) and GPU-side (optimized kernels), ensuring consistent results regardless of the acceleration path [crates/effects/src/lib.rs:120](), [crates/gpu/src/lib.rs:31-32]().

For detailed workings of color management, LUT loading, and GPU LUT kernels, refer to [Color Management and LUTs](#5.4).

---

## Plugin Host (WASM Effects)

EffectCraft extends its effects system with a plugin host that supports WebAssembly (WASM) for third-party or externally developed effect modules. The `effectcraft-plugin` crate provides a sandboxed `wasmi` runtime for running plugin effects safely [crates/effects/src/plugin.rs](), with an API version 1 defining the contract between host and plugin.

Plugins are registered through `effects/plugin.rs`. Example plugins such as `posterize-bands` demonstrate implementing custom effects externally. This system allows dynamically extending EffectCraft's effects repertoire without recompilation [crates/effects/src/plugin.rs](), [docs/plugins.md].

For more information on plugin development, sandbox security, and examples, see [Plugin Host (WASM Effects)](#5.5).

---

This completes the high-level overview of the Effects System. Each aspect is elaborated in dedicated child pages with source-level documentation and technical insights.

# Summary Diagram: Effects System Structure with Code References

```mermaid
graph TD
  Registry["Effect Registry (EffectSpec) crates/effects/src/lib.rs"]
  ParamsModel["Parameter Model (Params, ParamSpec) crates/effects/src/lib.rs"]
  InstanceMigration["Instance Migration crates/effects/src/migrate.rs"]
  Catalog["Effect Catalog crates/effects/src/catalog.rs + docs/effects.md"]

  Simulation["Simulations & Particles (sim, sim2, sim3) crates/effects/src/sim*.rs"]
  GPUFXSim["GPU FX & Sim Kernel Bridge crates/gpu/src/fx_sim.rs"]
  ColorManagement["Color Management & LUTs crates/effects/src/ocio.rs, utility.rs"]
  PluginHost["Plugin Host WASM effects crates/effects/src/plugin.rs"]

  Registry --> ParamsModel
  ParamsModel --> InstanceMigration
  Registry --> Catalog
  Simulation --> GPUFXSim
  Registry --> Simulation
  Registry --> ColorManagement
  Registry --> PluginHost
```

Sources: All above referenced files.

---

For the detailed technical specifics and source code, please see the linked child pages.

---

