<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · page 4 Extending the Workbench · fetched 2026-11-16 -->

# Extending the Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/utilities/bracket-to-dot-notation.js](plugins/utilities/bracket-to-dot-notation.js)

</details>



## Purpose and Scope

The purpose of this section is to provide a high-level overview of how developers and reverse engineers can extend `jsdeob-workbench` with custom deobfuscation logic. The workbench supports writing custom scripts on the fly, organizing them into reusable plugins stored in category subdirectories, and configuring them dynamically via recipe cards. 

This is a PARENT page. Detailed technical specifications, code implementation examples, and build configurations are delegated to the following child pages:
- **Writing Plugins** ([Writing Plugins](#4.1)) — Covers the `plugins/<category>/Name.js` convention, Babel visitor patterns, the `bracket-to-dot-notation.js` worked example, and dynamic loading/reloading mechanisms.
- **Config Parameters and Recipe Cards** ([Config Parameters and Recipe Cards](#4.2)) — Details the `CONFIG PARAMETERS` comment format, parsing logic into UI inputs, and how default values and configuration objects flow into running transforms.
- **Build and Packaging** ([Build and Packaging](#4.3)) — Explains the esbuild babel bundle entry points, `pkg` targets and assets, distribution layout, and known stack-size execution limitations.

Sources: [README.md:1-201]()

---

## Overview of Extension Mechanisms

The workbench treats custom transforms as modular Babel AST visitor scripts. Scripts have direct access to a sandbox of global utilities—including `ast`, `traverse`, `t` (Babel types), `config`, `stats`, `parser`, `generate`, and `run` [README.md:58-68](). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Custom Transform"] --> B["Plugin File Structure"]
        B --> C["Recipe Card Configuration"]
        C --> D["Standalone Executable Build"]
    end

    subgraph "Code Entity Space"
        A --> E["plugins/utilities/bracket-to-dot-notation.js"]
        B --> F["plugins/<category>/Name.js"]
        C --> G["config object & stats"]
        D --> H["esbuild and pkg targets"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 1: Bridging natural language extension concepts to underlying code entities.*

Sources: [README.md:58-68](), [README.md:120-137](), [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## 4.1 Writing Plugins

Custom scripts can be tested interactively in the client script editor using `Ctrl+E` and `Ctrl+Enter`, then saved permanently as plugins [README.md:56-92](). Files placed inside category subdirectories automatically populate the sidebar grouped by category [README.md:120-123](). Filenames determine the plugin display name, while folder names define the category namespace [README.md:126-129]().

For detailed instructions on visitor patterns, loading workflows, and the `bracket-to-dot-notation.js` worked example, see [Writing Plugins](#4.1).

Sources: [README.md:56-129](), [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## 4.2 Config Parameters and Recipe Cards

Transforms can expose tunable parameters by referencing properties on the global `config` object (e.g., `config.targetValue`) [README.md:73-76](). The workbench inspects or infers these variables to dynamically generate UI inputs on the recipe card, allowing users to tweak transformation behavior without editing source code [README.md:95-99]().

For detailed documentation on parameter comment formats, parsing rules, and state flow, see [Config Parameters and Recipe Cards](#4.2).

Sources: [README.md:73-76](), [README.md:95-99](), [README.md:167-178]()

---

## 4.3 Build and Packaging

The workbench supports packaging the Node.js backend and client assets into a single standalone binary using `pkg` alongside `esbuild` for bundling the Babel runtime [README.md:196-201](). Developers should note potential stack-size limitations when processing heavily nested obfuscated AST structures in standalone binaries [README.md:196-198]().

For complete build scripts, asset configuration mappings, and stack-size workarounds, see [Build and Packaging](#4.3).

Sources: [README.md:196-201]()

---

