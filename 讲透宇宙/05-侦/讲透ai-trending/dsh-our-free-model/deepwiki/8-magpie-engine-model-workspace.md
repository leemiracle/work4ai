<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 8 Magpie Engine & Model Workspace · fetched 2026-12-01 -->

# Magpie Engine & Model Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-magpie-engine.mjs](scripts/build-magpie-engine.mjs)
- [scripts/magpie-engine-test.mjs](scripts/magpie-engine-test.mjs)
- [src/engine-parts/win32-x64.000.part](src/engine-parts/win32-x64.000.part)
- [src/engine-parts/win32-x64.001.part](src/engine-parts/win32-x64.001.part)
- [src/engine-parts/win32-x64.002.part](src/engine-parts/win32-x64.002.part)
- [src/engine-parts/win32-x64.003.part](src/engine-parts/win32-x64.003.part)
- [src/engine-parts/win32-x64.004.part](src/engine-parts/win32-x64.004.part)
- [src/engine-parts/win32-x64.005.part](src/engine-parts/win32-x64.005.part)
- [src/engine-parts/win32-x64.006.part](src/engine-parts/win32-x64.006.part)
- [src/magpie-engine.js](src/magpie-engine.js)
- [vendor/magpie/NOTICE.md](vendor/magpie/NOTICE.md)
- [vendor/magpie/bin/magpie-win32-x64.exe](vendor/magpie/bin/magpie-win32-x64.exe)
- [vendor/magpie/engine.json](vendor/magpie/engine.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the embedded Magpie engine integration within `dsh-our-free-model`. The Magpie engine brings a fully-featured upstream AI model workspace, agent runtime, and web UI directly into the host plugin environment, supervised and gated by Node.js service layers. 

Because this is a parent page, it introduces the core concepts and links to detailed child pages for binary construction, splitting, runtime supervision, and policy enforcement.

```
+-------------------------------------------------------+
                "Magpie Engine & Model Workspace"
+-------------------------------------------------------+
                           |
         +-----------------+-----------------+
         |                                   |
         v                                   v
  "8.1 Engine Binary Build & Parts"   "8.2 Engine Runtime & Policy"
  - scripts/build-magpie-engine.mjs   - src/magpie-engine.js
  - vendor/magpie/engine.json         - src/magpie-policy.js
  - src/engine-parts/*.part           - Lifecycle & Gating
```

Sources: [src/magpie-engine.js:1-25](), [vendor/magpie/engine.json:1-35]()

---

## 8.1 Engine Binary Build & Parts

The Magpie engine is compiled from an upstream Go repository (`yetone/magpie`) using custom compilation scripts and guard patches [vendor/magpie/NOTICE.md:1-18](). To accommodate repository size constraints and packaging limits, large binaries are split into deterministic part files under `src/engine-parts/` and registered inside `vendor/magpie/engine.json` [vendor/magpie/engine.json:28-76](). 

For full details on building, splitting, patch application (`scripts/magpie-engine-patches`), and payload reassembly via `engine-payload.js`, see [Engine Binary Build & Parts](#8.1).

Sources: [vendor/magpie/engine.json:1-76](), [scripts/build-magpie-engine.mjs:1-100](), [vendor/magpie/NOTICE.md:1-18]()

---

## 8.2 Engine Runtime & Policy

Once materialized, the engine is managed by a Node.js supervisor (`src/magpie-engine.js`) which handles process spawning, loopback routing, and permission isolation [src/magpie-engine.js:1-25](). Access and mutations to engine configurations are strictly controlled by policy rules defined in `src/magpie-policy.js` to protect internal keys and routing configurations.

For complete coverage of the engine lifecycle, proxy routing, testing suites, and workspace integration, see [Engine Runtime & Policy](#8.2).

Sources: [src/magpie-engine.js:1-45](), [src/magpie-policy.js:1-20]()

---

