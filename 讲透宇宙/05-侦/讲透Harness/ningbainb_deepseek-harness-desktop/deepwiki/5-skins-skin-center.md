<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 5 Skins & Skin Center · fetched 2026-11-13 -->

# Skins & Skin Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gallery/manifest.js](gallery/manifest.js)
- [packages/dsh-skins/package.json](packages/dsh-skins/package.json)
- [packages/dsh-web-ui-all/package.json](packages/dsh-web-ui-all/package.json)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/generated/skins.ts](packages/skins/skin-center/src/client/generated/skins.ts)
- [packages/skins/skin-center/src/client/try-on.ts](packages/skins/skin-center/src/client/try-on.ts)
- [packages/skins/skin-center/src/routes.ts](packages/skins/skin-center/src/routes.ts)
- [packages/skins/skin-center/src/skin-switch.ts](packages/skins/skin-center/src/skin-switch.ts)
- [packages/skins/skin-center/tests/routes.spec.ts](packages/skins/skin-center/tests/routes.spec.ts)
- [packages/skins/skin-center/tests/skin-switch.spec.ts](packages/skins/skin-center/tests/skin-switch.spec.ts)
- [packages/skins/skin-center/tests/try-on.spec.ts](packages/skins/skin-center/tests/try-on.spec.ts)
- [scripts/dsh-skin](scripts/dsh-skin)
- [scripts/dsh-skin.test.mjs](scripts/dsh-skin.test.mjs)

</details>



This section provides a high-level overview of the **Skin System** in DeepSeek Harness Desktop, covering the concepts of **skin packages**, **skin bundles**, and the **Skin Center** interface that enables users to browse, preview, try on, and apply skins easily. The Skin Center manifests as an embedded plugin in the web UI settings and coordinates with the host-side skin switching mechanism to deliver a seamless theming experience.

---

## 5.1 Introduction to the Skin System

The skin system is designed to customize the **look and feel** of the DeepSeek Harness Desktop (DSH) web UI through modular and interchangeable **skin packages**. Each skin package is a standalone Cordis plugin, carrying its own visual assets, styles, and runtime code organized under `packages/skins/<skin-id>/`.

- Skin packages declare metadata and wiring info in a `skin.json` file.
- Packages ship their own prebuilt bundles (`lib/client.js`) which contain the skin's client-side implementation.
- Skin assets include CSS modules, images, and theming variables scoped by custom body attributes.
- Skins are mutually exclusive — only one skin can be active at a time, controlled by the skin center logic.

DSH also supports **skin bundles**, which aggregate multiple skins or related assets into unified packages for easier installation and management (for example, the `@linxin666/dsh-skins` bundle bundles the skin center plugin together with all known skins).

User selection, preview, try-on, and application of skins are handled via the **Skin Center** user interface panel, integrated as a plugin card in the settings page under the "Web UI plugins" group.  

Sources:  
- `packages/skins/skin-center/lib/client.js:1-100`  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.2 Skin Packages & Bundles

### Skin Packages

Each skin package resides in its own directory inside the monorepo at `packages/skins/<skin-id>/`. Key characteristics of skin packages:

- **Metadata:** Defined in `skin.json`, including:
  - `id` — unique skin ID, used internally and in URLs.
  - `package` — npm package name housing the plugin.
  - `wiring` — Cordis wiring info (`id`, whether it is bundle-wired).
  - Display info: Chinese & English names, tagline, accent color, description, and tags.

- **Client bundle:** Pre-built JS bundle at `lib/client.js`, loaded on demand to enable skin try-on in the browser without embedding large assets upfront.

- **Scoping:** Each skin scope styles via a unique body attribute (e.g. `data-dsh-xp` for Windows XP Luna skin).

- **Mutual exclusion:** The system ensures only one skin is active by manipulating patch files (Cordis patch YAML) and profile symlinks.

### Skin Bundles

- The repository provides bundled skin packages, for example in the `@linxin666/dsh-skins` package.
- Bundles aggregate multiple skins plus the skin center plugin, easing installation and upgrades.
- Bundles ship a `cordis.patch.yml` to wire skins into profiles but defer actual activation to the skin switcher.

### The Skin Registry

- The skin center imports from a generated registry file (`generated/skins.ts`) containing metadata entries for each skin.
- This registry drives the skin list UI and matches boot graph plugins reflected in `window.__DSH_BOOT__` for active skin detection.

---

## 5.3 Skin Center User Interface

The Skin Center is a **Cordis plugin** embedded in the DSH Web UI under the plugin configuration page's "Web UI plugins" card group.

Features include:

- **Browse skins:** Display the default official look plus all skins from the skin registry, with names, descriptions, tags, and accent colors.
- **Preview & Try-On:** Click a "Try on" button to load the selected skin's client bundle dynamically via a same-origin HTTP route (`/api/skin-center/bundle/<id>`). The UI switches to show the skin immediately without reloading the page.
- **Exit try-on:** Reverts the UI to the currently active skin or the official default.
- **Apply skin:** One-click applies the selected skin to the user's DSH web profile by modifying that profile's patch YAML and symlinks through the host-side `dsh-skin use` command API, causing a hot-reload and page refresh.
- **Mutual Exclusion:** Ensures that only one skin's DOM attributes and styles are present at a time, restoring the previous states smoothly on exit try-on or skin changes.
- **Light/Dark Theme Integration:** Skin styles adapt automatically to the user's preference managed by the overall theme service.

The UI is implemented in React components under `src/client/SkinCenter.tsx` with supporting code in `try-on.ts` that manages skin bundle loading, disposal, and visual state capture/restoration.

Sources:  
- `packages/skins/skin-center/lib/client.js:1-130` (TryOnController)  
- `packages/skins/skin-center/src/client/generated/skins.ts` (skin metadata registry)  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.4 Host Side Skin Switching Mechanism (Summary)

The skin switch mechanism is implemented server-side and exposed via HTTP routes under `/api/skin-center/*`.

- The key logic is in `src/skin-switch.ts` which holds the `useSkin(name)` function:
  - Updates the `cordis.patch.yml` for the user's active profile (`~/.dsh/profiles/<profile>/cordis.patch.yml`), managing a fenced "dsh-skin managed" section where only one skin insert row is enabled.
  - Manages symlinks under the profile's `node_modules` to make the active skin package resolvable by the profile runtime.
  - Supports atomic patch file rewrites and verification to avoid corrupt or partial states.
  - Detects and skips skins that are wired at the bundle layer (no insert row needed).
  - Reads the currently active skin from the patch to report status.

- The routes themselves, defined in `src/routes.ts`, serve JSON API endpoints:
  - `/api/skin-center/apply` — POST to switch skins using the in-process `dsh-skin use <name>` logic.
  - `/api/skin-center/current` — GET to query the active skin.
  - `/api/skin-center/bundle/<id>` — serves the prebuilt `lib/client.js` file for the given skin id, for the browser try-on loader to import.

- This host-side logic eliminates the need to spawn the separate `dsh-skin` CLI binary, running the switching internally in a pure ESM module.

- The patch modification triggers the DSH config watcher which hot-reloads the config in seconds, refreshing the web UI automatically.

Sources:  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/src/routes.ts:1-170`  
- `scripts/dsh-skin:1-140`  
- `packages/skins/skin-center/lib/index.js:1-151`  

---

## 5.5 Skin Gallery & Preview Site

In addition to the in-app Skin Center, DeepSeek Harness offers:

- A **preview gallery site** showcasing all skins with light/dark mode preview screenshots.
- The gallery manifest JSON (`gallery/manifest.js`) catalogs skins with metadata and references to preview images under each skin's `preview/` directory.
- The gallery supports capture and deploy workflows, automating preview image snapshot generation and static page builds.
- This gallery integrates tightly with skin packages and bundles, enabling rich browsing and discovery for users or contributors considering skins.

Sources:  
- `gallery/manifest.js:1-63`  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.6 Diagrams

```mermaid
flowchart TD
  NL["Natural Language Space: Skin System"]
  NL -->|Contains| SkinPackages["Skin Packages"]
  NL -->|Contains| SkinBundles["Skin Bundles"]
  NL -->|Exposed via| SkinCenter["Skin Center UI"]

  subgraph Code Entities
    SkinJson["skin.json metadata"]
    ClientBundle["lib/client.js bundle"]
    SkinSwitch["src/skin-switch.ts"]
    SkinRoutes["src/routes.ts"]
    TryOnController["TryOnController (lib/client.js)"]
    SkinRegistry["generated/skins.ts"]
    DshSkinCLI["scripts/dsh-skin (CLI)"]
    GalleryManifest["gallery/manifest.js"]
  end

  SkinPackages -->|Defined by| SkinJson
  SkinPackages -->|Runtime code| ClientBundle
  SkinBundles -->|Aggregate| SkinPackages
  SkinCenter -->|Uses| TryOnController
  SkinCenter -->|Loads metadata| SkinRegistry
  SkinCenter -->|Calls API| SkinRoutes
  SkinRoutes -->|Uses| SkinSwitch
  SkinSwitch -->|Port of CLI| DshSkinCLI
  SkinCenter -->|Visual preview catalog| GalleryManifest

  SkinPackages -.->|Installed/linked into| ProfileNodeModules["Profile node_modules symlink"]
  SkinSwitch -->|Updates patch and symlink| ProfileNodeModules
```

_Title: "Skin System Architecture & Code Entity Mapping"_

```mermaid
graph LR
  WebUI["Web UI Browser"]
  SkinCenterUI["@linxin666/dsh-client-ui-skin-center"]
  TryOnEngine["TryOnController (try-on.ts)"]
  SkinBundleRoute["/api/skin-center/bundle/<id>"]
  HostSkinSwitch["skin-switch.ts (useSkin etc)"]
  ProfilePatch["~/.dsh/profiles/*/cordis.patch.yml"]
  NodeModulesLink["Profile node_modules symlink"]

  WebUI -->|Load Skin Center Plugin| SkinCenterUI
  SkinCenterUI -->|Try-on loads bundle script| SkinBundleRoute
  SkinCenterUI -->|Apply calls| HostSkinSwitch
  HostSkinSwitch -->|Modifies| ProfilePatch
  HostSkinSwitch -->|Manages| NodeModulesLink
  ProfilePatch -->|Hot-reloaded by config watcher| WebUI
```

_Title: "Skin Center Try-On & Apply Workflow"_

---

## 5.7 Summary and Next Steps

The skin system in DeepSeek Harness Desktop is architected around isolated, metadata-driven skin packages, aggregated into bundles for ease of installation. The Skin Center plugin delivers a polished UI for browsing, previewing, try-on, and seamless application of skins without restarting the app.

For detailed technical explorations of each area, consult the following child pages:

- [Skin Center Switching Mechanism](#5.1) — Deep dive into the `TryOnController`, API routes, cordis.patch.yml mutation, and the `dsh-skin` CLI port.

- [Skin Packages & Authoring](#5.2) — How individual skins are authored, CSS modules, the apply/retract contract, and developer tooling.

- [Gallery & Preview Site](#5.3) — Skin gallery manifest, preview page generation, and deployment workflows.

---

# References (Sources)

- `packages/skins/skin-center/lib/client.js:1-130`  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/src/routes.ts:1-170`  
- `scripts/dsh-skin:1-140`  
- `packages/skins/skin-center/README.md:1-56`  
- `packages/skins/skin-center/src/client/generated/skins.ts`  
- `gallery/manifest.js:1-63`  
- `packages/skins/skin-center/lib/index.js:1-151`

---

