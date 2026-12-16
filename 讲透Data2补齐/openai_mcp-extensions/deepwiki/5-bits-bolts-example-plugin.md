<!-- source: DeepWiki mcp.deepwiki.com · repo openai/mcp-extensions · page 5 Bits & Bolts Example Plugin · fetched 2026-11-22 -->

# Bits & Bolts Example Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bits-and-bolts/README.md](plugins/bits-and-bolts/README.md)
- [plugins/bits-and-bolts/src/app/controller.ts](plugins/bits-and-bolts/src/app/controller.ts)
- [plugins/bits-and-bolts/src/vite-env.d.ts](plugins/bits-and-bolts/src/vite-env.d.ts)

</details>



The **Bits & Bolts** plugin is a comprehensive demonstration plugin within the MCP Extensions ecosystem, designed to showcase the full range of available extension points through an interactive CAD parts library `[plugins/bits-and-bolts/README.md:1-3]`. It enables browsing, importing, inspecting, and selecting reusable CAD components with rich 3D visualization and integrated Codex interaction `[plugins/bits-and-bolts/src/app/controller.ts:39-115]`. Serving both as a practical tool and a kitchen-sink example, it illustrates how various extension mechanisms interoperate in a complex MCP plugin `[plugins/bits-and-bolts/README.md:1-3]`.

---

## Purpose and Scope

Bits & Bolts provides an end-to-end example of a plugin that includes:

- **Manifest and MCP configuration:** Defines plugin metadata, interface properties, onboard skill, and MCP server startup `[plugins/bits-and-bolts/README.md:1-3]`.
- **Server-side implementation:** Implements catalog management, local data stores, and form elicitation flows. For details, see [Plugin MCP Server](#5.1).
- **Client-side UI and 3D viewer:** Incorporates an interactive Three.js-based viewer supporting multiple CAD file formats and user controls `[plugins/bits-and-bolts/src/app/controller.ts:1-170]`. For details, see [Plugin App UI & 3D Viewer](#5.2).
- **Assets and model generation:** Bundles icons, keycap legends SVGs, and mesh model JSON, along with Python scripts to rebuild assets. For details, see [Assets, Keycap Legends & Model Generation](#5.3).
- **Build, development, and testing scripts:** Automates packaging, development live-reload, and test execution with scripts integrating Node.js and pnpm. For details, see [Plugin Build, Dev & Test Scripts](#5.4).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`

---

## Plugin Manifest and Configuration

At the core is the plugin manifest (`plugin.json`), which declares the plugin’s identity, display information, capabilities, and extensions such as onboarding skills. It specifies the main MCP server entry via `.mcp.json`, instructing to run the server node process `[plugins/bits-and-bolts/README.md:1-3]`.

```mermaid
graph LR
  Manifest["plugin.json"] --> MCPConfig[".mcp.json"]
  MCPConfig --> ServerEntry["dist/server.js"]
  Manifest --> SkillsDir["skills/"]
  Manifest --> Assets["assets/"]
```
*Figure 1: Plugin Manifest Configuration Layout*

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Server-Side Components

The server-side implementation in `src/server` manages the part catalog, local file storage, and form elicitation handling `[plugins/bits-and-bolts/README.md:1-3]`. It registers API routes for catalog access and file manipulation, integrates trusted file path handling, and supports resource read/write subscriptions to keep the viewer state synchronized `[plugins/bits-and-bolts/src/app/controller.ts:157-169]`.

For detailed implementation of catalog management, local stores, forms, register fixtures, and tests, see [Plugin MCP Server](#5.1).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:157-169]`

---

## Client-Side App UI and 3D Viewer

The plugin’s interactive UI, implemented in `src/app`, presents the catalog and 3D viewer to users `[plugins/bits-and-bolts/src/app/controller.ts:39-115]`. It integrates with Three.js to render CAD files, manage point annotations, and handle camera states `[plugins/bits-and-bolts/src/app/controller.ts:1-170]`. The controller manages app initialization, viewport rendering, and state synchronization `[plugins/bits-and-bolts/src/app/controller.ts:39-110]`.

For detailed controllers, viewers, Three.js renderers, and file viewer entrypoints, see [Plugin App UI & 3D Viewer](#5.2).

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`, `[plugins/bits-and-bolts/src/vite-env.d.ts:1-19]`

---

## Assets, Keycap Legends & Model Generation

Assets supporting Bits & Bolts include icons, SVG keycap legends, and prebuilt mesh JSON files for CAD models `[plugins/bits-and-bolts/README.md:1-3]`. These assets are paired with Python scripts (`build-models.py`, `model_gltf.py`, `prepare-legends.py`) that allow rebuilding 3D models and legends from source data.

For details on asset structures, model generation scripts, and requirements, see [Assets, Keycap Legends & Model Generation](#5.3).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Build, Development & Testing Scripts

Bits & Bolts includes Node.js automation scripts (`scripts/build.mjs`, `build-app.mjs`, `dev.mjs`, `test.mjs`) to handle compilation, local development preview servers, and testing workflows `[plugins/bits-and-bolts/README.md:1-3]`.

For instructions on building, running development servers, executing tests, and utilizing skills, see [Plugin Build, Dev & Test Scripts](#5.4).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
graph LR
  NL_BrowseParts["Browse CAD parts"] --> ServerCatalog["src/server/catalog.ts"]
  NL_Inspect3D["Inspect 3D Models"] --> ViewerController["plugins/bits-and-bolts/src/app/controller.ts"]
  NL_ImportFiles["Import STEP/STL Files"] --> ServerWasm["plugins/bits-and-bolts/src/app/controller.ts:readWasm"]
  NL_FormElicitation["Form-based Part Picking"] --> ServerForms["src/server/forms.ts"]
  NL_Onboarding["Plugin Onboarding"] --> SkillsOnboarding["skills/onboarding/SKILL.md"]
```
*Figure 2: Natural Language to Code Entity Mapping*

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:39-170]`, `[plugins/bits-and-bolts/README.md:1-3]`

---

## Diagram: Component Interaction Topology

```mermaid
flowchart TB
  PluginManifest["plugin.json"]
  MCPServer["MCP Server (dist/server.js)"]
  ClientApp["Client App & Viewer (src/app/controller.ts)"]
  AssetsDir["Assets & Models (assets/)"]
  
  PluginManifest --> MCPServer
  PluginManifest --> AssetsDir
  MCPServer --> ClientApp
  MCPServer --> AssetsDir
```
*Figure 3: Component Interaction Topology*

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`, `[plugins/bits-and-bolts/README.md:1-3]`

---

## Summary

The Bits & Bolts plugin demonstrates advanced MCP extension capabilities through an interactive CAD component environment `[plugins/bits-and-bolts/README.md:1-3]`. 

For deeper technical details, explore the child pages:
- [Plugin MCP Server](#5.1)
- [Plugin App UI & 3D Viewer](#5.2)
- [Assets, Keycap Legends & Model Generation](#5.3)
- [Plugin Build, Dev & Test Scripts](#5.4)

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`

---

