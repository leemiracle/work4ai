<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 6 Generation Feature & Graph Compilation · fetched 2026-11-19 -->

# Generation Feature & Graph Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)

</details>



This wiki page covers the architecture of how user settings configured in the frontend web workbench are transformed into executable backend invocation graphs. It bridges the gap between reactive UI parameters and the graph execution runtime.

For detailed technical implementations, refer to the following child pages:
- [Graph Builders & Generation Policies](#6.1) — covers `compileGenerateGraph`, family-specific builders, `BackendGraphContract`, slot policies, validation issues, and graph coverage snapshot tests.
- [Canvas Graph Compilation](#6.2) — covers `compileCanvasGraph` for img2img, inpaint, outpaint, control layers, regional guidance, and PiD graph paths.
- [Generation UI & Parameter Controls](#6.3) — covers the generate settings form, components/concepts/advanced sections, aspect ratio picker, upscale widget, and metadata recall.

---

## Big Picture: From UI Settings to Backend Graphs

The generation pipeline translates declarative user configurations (`GenerateSettings`) into a strongly-typed graph of backend invocation nodes (`BackendGraphContract`) via deterministic compilation functions (`compileGenerateGraph`) defined in `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70]().

Title: "Generation Compilation Pipeline"
```mermaid
graph TD
    UI[""User Workbench UI (GenerateSettingsForm.browser.test.tsx)""] -->| "Settings & Models" | Settings[""Settings Normalization (settings.ts)""]
    Settings -->| "Validated State" | Policies[""Generation Policies (baseGenerationPolicies.ts)""]
    Policies -->| "Base Capabilities" | Compiler[""Graph Compiler (compileGenerateGraph in graph.ts)""]
    Compiler -->| "Backend Contract" | Contract[""BackendGraphContract (generateGraphNodeTypes.json)""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-40`, `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:1-30`

---

## 6.1. Graph Builders & Generation Policies

The core generation pipeline relies on strict settings validation, architectural capabilities mapping, and model compatibility checks before constructing graphs. Policies dictate which model variants, schedulers, and component slots are legally combinable.

For detailed information on family-specific graph builders, `BackendGraphContract`, component slot validation, and snapshot testing (`generateGraphNodeTypes.json`), see [Graph Builders & Generation Policies](#6.1).

Title: "Graph Compilation and Policy Architecture"
```mermaid
graph TD
    SettingsInput[""GenerateSettings (settings.ts)""] -->| "sanitizeGenerateSettings()" | Normalized[""Normalized Settings""]
    Normalized -->| "isSupportedGenerateModel()" | PolicyCheck[""baseGenerationPolicies.ts""]
    PolicyCheck -->| "getFamilyGraphBuilder()" | Compiler[""compileGenerateGraph (graph.ts)""]
    Compiler -->| "addNode() / addEdge()" | GraphContract[""BackendGraphContract""]
    GraphContract -->| "Snapshot Validation" | Snapshot[""generateGraphNodeTypes.json""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70`, `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:1-65`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-50`, `invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json:1-10`

---

## 6.2. Canvas Graph Compilation

When operating on the canvas workbench rather than standard text-to-image/image-to-image tabs, graph compilation expands to handle bounding boxes, regional guidance nodes, control layers, and super-resolution decoders (`PiD`).

For detailed breakdowns of `compileCanvasGraph`, inpainting/outpainting latent slicing, control layer stacking, and PiD decode pipelines, see [Canvas Graph Compilation](#6.2).

Title: "Canvas Graph Compilation Flow"
```mermaid
graph TD
    CanvasInput[""Canvas State & Bounding Box (compileCanvasGraph.test.ts)""] -->| "compileCanvasGraph()" | CanvasCompiler[""Canvas Graph Compiler""]
    CanvasCompiler -->| "addControlLayers()" | ControlLayerNode[""Control Layer Nodes""]
    CanvasCompiler -->| "addRegionalGuidance()" | RegionalNode[""Regional Guidance Nodes""]
    CanvasCompiler -->| "addPidDecode()" | PidNode[""PiD Super-Resolution Decode""]
    ControlLayerNode --> FinalCanvasGraph[""BackendGraphContract for Canvas""]
    RegionalNode --> FinalCanvasGraph
    PidNode --> FinalCanvasGraph
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts:1-35`

---

## 6.3. Generation UI & Parameter Controls

The user-facing generation interface is composed of modular React components responsible for capturing prompt text, dimensions, aspect ratios, component selections, LoRA weights, and advanced samplers. It also supports metadata image recall, injecting past generation parameters back into active workbench states.

For detailed descriptions of the settings form, component architecture, aspect ratio selection logic, upscale widgets, and metadata hydration, see [Generation UI & Parameter Controls](#6.3).

Title: "UI Parameter Management and Recall"
```mermaid
graph TD
    UserAction[""User Input / Metadata Drop (GenerateSettingsForm.browser.test.tsx)""] -->| "Dispatch Action" | SettingsStore[""Generation Settings State (settings.ts)""]
    SettingsStore -->| "Normalize Settings" | FormView[""GenerateWidgetView / GenerateSettingsForm""]
    FormView -->| "Parameter Binding" | AspectPicker[""Aspect Ratio & Dimension Fields""]
    FormView -->| "Component Selection" | ComponentSection[""GenerateComponentsSection""]
    FormView -->| "Recall Metadata" | Hydration[""Image Metadata Parser""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx:1-30`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-50`

---

