<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 6 Purge Panel — Sidebar UI · fetched 2026-11-19 -->

# Purge Panel — Sidebar UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/native-panel.yml](.github/workflows/native-panel.yml)
- [NATIVE-PANEL.md](NATIVE-PANEL.md)
- [packages/purge-panel/.gitignore](packages/purge-panel/.gitignore)
- [packages/purge-panel/LICENSE](packages/purge-panel/LICENSE)
- [packages/purge-panel/client.js](packages/purge-panel/client.js)
- [packages/purge-panel/cordis.patch.yml](packages/purge-panel/cordis.patch.yml)
- [packages/purge-panel/index.js](packages/purge-panel/index.js)
- [packages/purge-panel/src/components/page.js](packages/purge-panel/src/components/page.js)
- [packages/purge-panel/test/community.cjs](packages/purge-panel/test/community.cjs)

</details>



## Purpose and Scope

The `purge-panel` package (`packages/purge-panel/`) provides a decoupled, native sidebar user interface for the DSH Purge plugin ecosystem [NATIVE-PANEL.md:1-4](). Operating independently from the upstream core plugin in the `native-panel` fork, it manages the user-facing control panel rendered within the DSH sidebar and main workspace view [NATIVE-PANEL.md:1-8](). 

This page provides a high-level architectural overview of the purge-panel package, its build pipeline, and its integration with the DSH host interface. For granular technical details regarding specific UI components, page layouts, API routing, and state management, refer to the child pages:
- For component structures and page layouts, see [Panel Components and Page Layout](#6.1).
- For API communication, request throttling, and state management, see [Panel API Client and State Management](#6.2).

```mermaid
graph TD
  subgraph "Natural Language Space"
    UI["Sidebar UI & Navigation"]
    API["Client API & Routing"]
    Build["Bundle Compilation"]
  end

  subgraph "Code Entity Space"
    PageJS["packages/purge-panel/src/components/page.js"]
    ClientJS["packages/purge-panel/client.js"]
    CordisYml["packages/purge-panel/cordis.patch.yml"]
  end

  UI --> PageJS
  API --> ClientJS
  Build --> CordisYml
```
*Diagram 1: Purge Panel Architecture Mapping.*

Sources: [NATIVE-PANEL.md:1-8](), [packages/purge-panel/client.js:1-50](), [packages/purge-panel/cordis.patch.yml:1-4]()

---

## Architecture and Integration

The purge-panel architecture decouples the visual interface from backend administration logic. The panel bundle is compiled into a standalone script (`client.js`) via local bundling pipelines [packages/purge-panel/client.js:1-5]() and loaded dynamically into the DSH plugin container [NATIVE-PANEL.md:5-10]().

Integration with DSH occurs through registration slots declared in the plugin manifest and extension hooks, mounting entries onto the left sidebar panel list and main application container [packages/purge-panel/test/community.cjs:204-210](). The package maintains isolation using dedicated CSS prefixes (`dshpp-`) and localized dictionaries to prevent style pollution with upstream components [NATIVE-PANEL.md:33-36]().

```mermaid
graph TD
  subgraph "DSH Host Environment"
    Host["DSH Desktop / Web Host"]
    Sidebar["Sidebar Slot: sidebar.panellist"]
    Main["Main Workspace Slot: main"]
  end

  subgraph "dsh-purge-panel Package"
    PluginIndex["packages/purge-panel/index.js"]
    ClientBundle["packages/purge-panel/client.js"]
    PurgePageComp["packages/purge-panel/src/components/page.js"]
  end

  Host --> PluginIndex
  PluginIndex --> ClientBundle
  ClientBundle --> Sidebar
  ClientBundle --> Main
  Main --> PurgePageComp
```
*Diagram 2: Panel Integration Flow with DSH Host.*

Sources: [packages/purge-panel/index.js:1-2](), [packages/purge-panel/client.js:1-5](), [packages/purge-panel/src/components/page.js:196-210](), [packages/purge-panel/test/community.cjs:204-210]()

---

## Panel Components and Page Layout

The visual presentation is centered around the `PurgePage` container component [packages/purge-panel/src/components/page.js:196-200](), which hosts a tabbed navigation interface covering status diagnostics, prompt management, rules, skills, drill environments, and maintenance settings [packages/purge-panel/src/components/page.js:16-23](). It also includes auxiliary indicators such as `StatusStrip`, `LayoutNotice`, and `VersionNotice` to communicate host compatibility and ASAR sealing states [packages/purge-panel/src/components/page.js:42-195]().

For detailed documentation on the component tree, tab sub-views, and layout states, see [Panel Components and Page Layout](#6.1).

Sources: [packages/purge-panel/src/components/page.js:1-202]()

---

## Panel API Client and State Management

Client-side interaction with the backend HTTP REST endpoints and slash commands relies on a dedicated networking abstraction layer (`packages/purge-panel/src/api/client.js`) equipped with `AbortController` timeouts and request throttling [packages/purge-panel/test/community.cjs:132-144](). Application state—including dock visibility, session contexts, and red team mode flags—is coordinated via state modules [NATIVE-PANEL.md:37-40]().

For detailed documentation on API routing, request wrappers, timeout strategies, state controllers, and the native-panel build/CI workflow, see [Panel API Client and State Management](#6.2).

Sources: [packages/purge-panel/test/community.cjs:102-144](), [NATIVE-PANEL.md:9-41]()

---

