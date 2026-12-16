<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · extra page Generation Profiles: Quick, Beautify, Image-to-PPTX · fetched 2026-11-19 -->

# Generation Profiles: Quick, Beautify, Image-to-PPTX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/faq.md](docs/faq.md)

</details>



## Purpose and Scope

This page documents the three specialized execution profiles available under the top-level Generate route in PPT Master: **Quick Generate** (`quick-generate.md`), **Beautify PPTX** (`beautify-pptx.md`), and **Image-to-PPTX** (`image-to-pptx.md`). These profiles deviate from the Default Strategist-Image_Generator-Executor pipeline by bypassing interactive stages, applying strict 1:1 re-layout constraints, or performing raster-to-vector slide reconstruction using Codex-supported mechanisms. 

Sources: `AGENTS.md:20-31`(), `docs/faq.md:19-21`()

---

## 1. Quick Generate Profile (`quick-generate.md`)

The Quick Generate profile (`skills/ppt-master/workflows/profiles/quick-generate.md`) provides a streamlined, self-contained generation path for users who explicitly request fast output or want to skip interactive strategy and confirmation steps.

### Execution Characteristics
* **Bypassed Components**: Omits the Default Strategist role, multi-stage human-in-the-loop confirmations, design specifications (`design_spec.md`), and specification locking (`spec_lock.md`). Sources: `AGENTS.md:20`, `AGENTS.md:28`().
* **Execution Flow**: Prepares sources and resources directly without user interaction, hand-authors SVG assets directly into `svg_output/`, passes a lockless final quality checker, and proceeds immediately to export. Sources: `AGENTS.md:28`().
* **Canvas Resolution**: In Quick Generate, the first generated SVG acts as the definitive canvas authority rather than a pre-locked specification file. Sources: `docs/faq.md:45-48`().

```mermaid
graph TD
    Start["UserRequestQuick"] --> Prep["PrepareSourcesAndResources"]
    Prep --> HandAuthor["HandAuthorSvgOutput"]
    HandAuthor --> Check["LocklessFinalChecker"]
    Check --> Export["ExportNativePPTX"]

    sub: "Sources: AGENTS.md:20-28"
```
Sources: `AGENTS.md:20-28`(), `docs/faq.md:45-48`()

---

## 2. Beautify PPTX Profile (`beautify-pptx.md`)

The Beautify PPTX profile (`skills/ppt-master/workflows/profiles/beautify-pptx.md`) executes a strict 1:1 re-layout of an existing presentation deck, enhancing its visual styling without altering structural content.

### Behavioral Boundaries and Rules
* **Strict 1:1 Mapping**: Operates as a pure 1:1 Generate profile rather than an independent top-level routing category. Sources: `AGENTS.md:30`().
* **Runtime Selection**: If explicit Quick intent is provided, it leverages the Quick runtime; otherwise, it executes through the Default runtime infrastructure. Sources: `AGENTS.md:30`().
* **Disabling Conditions**: Any structural modification—such as splitting, merging, dropping, or reordering slides—violates the 1:1 invariant, automatically disables the Beautify profile, and falls back to ordinary Generate execution within the selected runtime. Sources: `AGENTS.md:30`().

```mermaid
graph TD
    BeautifyReq["BeautifyRequest"] --> CheckIntent{"ExplicitQuickIntent?"}
    CheckIntent -->|Yes| QuickRuntime["QuickRuntimeExecution"]
    CheckIntent -->|No| DefaultRuntime["DefaultRuntimeExecution"]
    
    QuickRuntime --> ValidateStructuralChanges{"Split/Merge/Drop/Reorder?"}
    DefaultRuntime --> ValidateStructuralChanges
    
    ValidateStructuralChanges -->|Yes| Fallback["FallbackToOrdinaryGenerate"]
    ValidateStructuralChanges -->|No| Execute1to1["ExecuteStrict1to1Relayout"]

    sub: "Sources: AGENTS.md:30"
```
Sources: `AGENTS.md:30`()

---

## 3. Image-to-PPTX Profile (`image-to-pptx.md`)

The Image-to-PPTX profile (`skills/ppt-master/workflows/profiles/image-to-pptx.md`) reconstructs raster page frames into layered, natively editable vector slides.

### Technical Implementation and Constraints
* **Host Support**: Operates exclusively under Codex-supported execution environments; other AI hosts are unsupported. Sources: `AGENTS.md:31`().
* **Profile Class**: Inherits the Quick-only execution constraint, bypassing interactive Strategist gates. Sources: `AGENTS.md:20`, `AGENTS.md:31`().
* **Page Frame Normalization**: Normalizes input raster page frames where one input frame maps exactly to one generated slide. Sources: `AGENTS.md:31`().
* **Reconstruction Rules**:
  * Restores textual content into native editable text elements.
  * Reconstructs low-resolution graphical elements while strictly preserving visual identity.
  * Derives registered clean-base and scene layers.
  * Padded-bbox-disjoint objects share a generated plate and are extracted as independent crops.
  * **Prohibition**: Never uses a full-slide raster screenshot as a container skin. Sources: `AGENTS.md:31`().
* **Scope Boundary**: Applies strictly when raster inputs represent whole slide pages for structural reconstruction, not when handling ordinary photos or document-embedded illustrations. Sources: `docs/faq.md:19-21`().

```mermaid
graph TD
    RasterInput["RasterSlideFrameInput"] --> Normalize["NormalizePageFrames"]
    Normalize --> TextRestore["RestoreNativeTextElements"]
    Normalize --> GraphicReconstruct["ReconstructLowResGraphics"]
    Normalize --> LayerDerive["DeriveCleanBaseAndSceneLayers"]
    
    TextRestore --> PlateAssembly["PaddedBboxDisjointPlateAssembly"]
    GraphicReconstruct --> PlateAssembly
    LayerDerive --> PlateAssembly
    
    PlateAssembly --> NoScreenshot["ProhibitFullSlideScreenshotSkin"]
    NoScreenshot --> OutputSlide["NativeEditableSlideOutput"]

    sub: "Sources: AGENTS.md:31, docs/faq.md:19-21"
```
Sources: `AGENTS.md:31`(), `docs/faq.md:19-21`()

---

## 4. Architectural Routing and Data Flow

The following diagram bridges the high-level natural language intent for slide generation to the underlying code execution entities (`routing.md` and profile workflows) governing the three profiles.

```mermaid
graph TD
    UserIntent["UserNaturalLanguageIntent"] --> RoutingModule["skills/ppt-master/workflows/routing.md"]
    
    RoutingModule -->|ExplicitQuick| QuickProfile["skills/ppt-master/workflows/profiles/quick-generate.md"]
    RoutingModule -->|BeautifyExisting| BeautifyProfile["skills/ppt-master/workflows/profiles/beautify-pptx.md"]
    RoutingModule -->|RasterFrames| ImageToPptxProfile["skills/ppt-master/workflows/profiles/image-to-pptx.md"]
    
    QuickProfile --> QuickExec["BypassStrategistAndLock"]
    BeautifyProfile --> RelayoutExec["Strict1to1Relayout"]
    ImageToPptxProfile --> CodexExec["CodexRasterReconstruction"]

    QuickExec --> ExportStage["ExportNativePPTX"]
    RelayoutExec --> ExportStage
    CodexExec --> ExportStage

    sub: "Sources: AGENTS.md:20-31, skills/ppt-master/workflows/routing.md"
```
Sources: `AGENTS.md:20-31`()

---

