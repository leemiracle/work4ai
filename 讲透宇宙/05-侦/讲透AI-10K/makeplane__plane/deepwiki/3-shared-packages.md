<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 3 Shared Packages · fetched 2026-11-19 -->

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/constants/package.json](packages/constants/package.json)
- [packages/editor/package.json](packages/editor/package.json)
- [packages/hooks/package.json](packages/hooks/package.json)
- [packages/i18n/package.json](packages/i18n/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/services/package.json](packages/services/package.json)
- [packages/shared-state/package.json](packages/shared-state/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



This page is an index and overview of all internal `@plane/*` packages that live under `packages/` in the monorepo. These packages contain logic that is shared across two or more of the frontend applications (`apps/web`, `apps/admin`, `apps/space`, `apps/live`). This page covers each package's role, its internal dependencies, its build tooling, and which apps consume it.

For detailed documentation of individual packages, see the child pages:
- Package Overview — For details, see [Package Overview](#3.1)
- Propel Design System — For details, see [Propel Design System](#3.2)
- UI Component Library — For details, see [UI Component Library](#3.3)
- Rich Text Editor — For details, see [Rich Text Editor](#3.4)
- Real-time Collaboration — For details, see [Real-time Collaboration](#3.5)
- Type System and Constants — For details, see [Type System and Constants](#3.6)
- Internationalization — For details, see [Internationalization](#3.7)
- Services and API Clients — For details, see [Services and API Clients](#3.8)
- State Management — For details, see [State Management](#3.9)

---

## Package Inventory

The following packages are maintained under `packages/` and published as internal workspace dependencies using the `workspace:*` specifier.

| Package | npm name | Description | Build tool |
|---|---|---|---|
| `packages/types` | `@plane/types` | Shared TypeScript type definitions | `tsdown` |
| `packages/hooks` | `@plane/hooks` | Reusable React hooks | `tsdown` |
| `packages/constants` | `@plane/constants` | Application-wide constant values | `tsdown` |
| `packages/utils` | `@plane/utils` | General-purpose helper functions | `tsdown` |
| `packages/editor` | `@plane/editor` | Tiptap-based rich text editor | `tsc && tsdown` |
| `packages/i18n` | `@plane/i18n` | Internationalization utilities | `tsdown` |
| `packages/shared-state` | `@plane/shared-state` | MobX observable state shared across apps | `tsdown` |
| `packages/services` | `@plane/services` | Axios-based API client classes | `tsdown` |
| `packages/logger` | `@plane/logger` | Winston-based logging utilities | `tsdown` |
| `packages/typescript-config` | `@plane/typescript-config` | Shared `tsconfig.json` presets | _(config only)_ |

Sources: [packages/types/package.json:2-3](), [packages/hooks/package.json:2-5](), [packages/constants/package.json:2-3](), [packages/utils/package.json:2-5](), [packages/editor/package.json:2-5](), [packages/i18n/package.json:2-5](), [packages/shared-state/package.json:2-5](), [packages/services/package.json:2-3](), [packages/logger/package.json:2-5]()

---

## Internal Dependency Graph

All packages are acyclic. `@plane/types` and `@plane/hooks` are the root nodes — they have no internal dependencies. All other packages build on top of them.

Package dependency graph (internal `@plane/*` packages only):

```mermaid
graph LR
    types["@plane/types"]
    hooks["@plane/hooks"]
    constants["@plane/constants"]
    utils["@plane/utils"]
    editor["@plane/editor"]
    i18n["@plane/i18n"]
    shared_state["@plane/shared-state"]
    logger["@plane/logger"]
    services["@plane/services"]

    constants --> types
    utils --> types
    utils --> constants
    editor --> types
    editor --> hooks
    editor --> constants
    editor --> utils
    i18n --> utils
    shared_state --> types
    shared_state --> constants
    shared_state --> utils
    services --> types
    services --> constants
```

Sources: [packages/editor/package.json:40-46](), [packages/utils/package.json:26-28](), [packages/i18n/package.json:28-34](), [packages/shared-state/package.json:25-28](), [packages/constants/package.json:24-26](), [packages/services/package.json:25-27]()

---

## Build Tooling

Every buildable package uses `tsdown` as its bundler, configured per-package. The `@plane/editor` package runs `tsc` before `tsdown` to perform an explicit type-check pass during builds [packages/editor/package.json:26-27]().

All packages emit ESM modules (`"type": "module"`) into a local `dist/` directory. Consumers import via the `exports` field. The standard shape is:

```json
"exports": {
  ".": "./dist/index.js",
  "./package.json": "./package.json"
}
```

`@plane/editor` additionally exports stylesheet and specialized entry points [packages/editor/package.json:18-25]():

```json
"exports": {
  ".": "./dist/index.js",
  "./lib": "./dist/lib.js",
  "./server": "./dist/server.js",
  "./styles.css": "./dist/styles/index.css"
}
```

The per-package `dev` script runs `tsdown --watch`, which Turborepo runs in parallel across all packages during local development [packages/editor/package.json:28-28](), [packages/utils/package.json:17-17]().

Sources: [packages/editor/package.json:18-28](), [packages/types/package.json:10-16](), [packages/utils/package.json:11-17](), [packages/hooks/package.json:11-17](), [packages/logger/package.json:11-17]()

---

## Shared Configuration Packages

The `@plane/typescript-config` package serves as a configuration carrier and is not compiled, providing TypeScript configuration presets consumed by all other packages and apps as a `devDependency` [packages/typescript-config/package.json:1-12]().

Sources: [packages/typescript-config/package.json:1-12]()

---

## Package Summaries

The sections below give a brief description of each package's role. Detailed documentation is in the linked child pages.

### `@plane/types`
Contains all shared TypeScript interfaces and type aliases used across the entire frontend codebase. Has no runtime code — only type definitions [packages/types/package.json:1-36](). For details, see [Type System and Constants](#3.6).

### `@plane/hooks`
Exports reusable React hooks that do not depend on any other internal package [packages/hooks/package.json:5-27](). Consumed directly across multiple applications.

### `@plane/constants`
Exports constant values (enums, lookup maps, static configuration arrays) that are derived from or typed by `@plane/types` [packages/constants/package.json:24-26](). For details, see [Type System and Constants](#3.6).

### `@plane/utils`
Exports general-purpose helper functions. Notably includes HTML-to-Markdown conversion utilities (using `unified`, `rehype-parse`, `remark-stringify`), color utilities via `chroma-js`, and HTML sanitization via `sanitize-html` [packages/utils/package.json:25-44](). For details, see [Utility Library](#3.10).

### `@plane/editor`
The Tiptap-based rich text editor [packages/editor/package.json:5-12](). Integrates `@hocuspocus/provider` and `yjs` for real-time collaboration [packages/editor/package.json:40-84](). For details, see [Rich Text Editor](#3.4) and [Real-time Collaboration](#3.5).

### `@plane/services`
Axios-based service classes that wrap calls to the Plane API [packages/services/package.json:25-30](). For details, see [Services and API Clients](#3.8).

### `@plane/i18n`
Internationalization utilities. Uses `i18next` and `react-i18next` for message localization and management [packages/i18n/package.json:28-34](). For details, see [Internationalization](#3.7).

### `@plane/shared-state`
MobX-based observable state trees shared across applications [packages/shared-state/package.json:25-34](). For details, see [State Management](#3.9).

### `@plane/logger`
Winston-based structured logger [packages/logger/package.json:2-28](). Uses `express-winston` middleware for server-side logging [packages/logger/package.json:26-26]().

Sources: [packages/types/package.json:1-36](), [packages/hooks/package.json:5-27](), [packages/constants/package.json:24-26](), [packages/utils/package.json:25-44](), [packages/editor/package.json:5-84](), [packages/services/package.json:25-30](), [packages/i18n/package.json:28-34](), [packages/shared-state/package.json:25-34](), [packages/logger/package.json:2-28]()

---

## Package Topology at a Glance

Mapping of packages to their source paths and entry points:

```mermaid
graph TD
    subgraph "packages/"
        types_pkg["@plane/types\npackages/types"]
        hooks_pkg["@plane/hooks\npackages/hooks"]
        constants_pkg["@plane/constants\npackages/constants"]
        utils_pkg["@plane/utils\npackages/utils"]
        editor_pkg["@plane/editor\npackages/editor"]
        i18n_pkg["@plane/i18n\npackages/i18n"]
        shared_state_pkg["@plane/shared-state\npackages/shared-state"]
        logger_pkg["@plane/logger\npackages/logger"]
        services_pkg["@plane/services\npackages/services"]
    end

    constants_pkg --> types_pkg
    utils_pkg --> types_pkg
    editor_pkg --> hooks_pkg
    shared_state_pkg --> utils_pkg
    i18n_pkg --> utils_pkg
    services_pkg --> constants_pkg
```

Sources: [packages/types/package.json](), [packages/constants/package.json](), [packages/utils/package.json](), [packages/editor/package.json](), [packages/services/package.json]()

---

