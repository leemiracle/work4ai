<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · extra page Web and TypeScript Language Servers · fetched 2026-11-19 -->

# Web and TypeScript Language Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solidlsp/language_servers/angular_language_server.py](src/solidlsp/language_servers/angular_language_server.py)
- [src/solidlsp/language_servers/astro_language_server.py](src/solidlsp/language_servers/astro_language_server.py)
- [src/solidlsp/language_servers/svelte_language_server.py](src/solidlsp/language_servers/svelte_language_server.py)
- [src/solidlsp/language_servers/typescript_language_server.py](src/solidlsp/language_servers/typescript_language_server.py)
- [src/solidlsp/language_servers/vts_language_server.py](src/solidlsp/language_servers/vts_language_server.py)
- [src/solidlsp/language_servers/vue_language_server.py](src/solidlsp/language_servers/vue_language_server.py)
- [test/resources/repos/angular/cross_package_lib/external-greeter.ts](test/resources/repos/angular/cross_package_lib/external-greeter.ts)
- [test/resources/repos/angular/cross_package_lib/tsconfig.json](test/resources/repos/angular/cross_package_lib/tsconfig.json)
- [test/resources/repos/angular/test_repo/src/app/inline_template_sample.ts](test/resources/repos/angular/test_repo/src/app/inline_template_sample.ts)
- [test/resources/repos/angular/test_repo/src/app/jsx_component.tsx](test/resources/repos/angular/test_repo/src/app/jsx_component.tsx)
- [test/resources/repos/svelte/test_repo/.gitignore](test/resources/repos/svelte/test_repo/.gitignore)
- [test/resources/repos/svelte/test_repo/src/lib/jsx_component.tsx](test/resources/repos/svelte/test_repo/src/lib/jsx_component.tsx)
- [test/resources/repos/vue/test_repo/src/jsx_component.tsx](test/resources/repos/vue/test_repo/src/jsx_component.tsx)
- [test/solidlsp/angular/test_angular_basic.py](test/solidlsp/angular/test_angular_basic.py)
- [test/solidlsp/angular/test_angular_companion_startup.py](test/solidlsp/angular/test_angular_companion_startup.py)
- [test/solidlsp/angular/test_angular_cross_package.py](test/solidlsp/angular/test_angular_cross_package.py)
- [test/solidlsp/angular/test_angular_diagnostics.py](test/solidlsp/angular/test_angular_diagnostics.py)
- [test/solidlsp/angular/test_angular_error_cases.py](test/solidlsp/angular/test_angular_error_cases.py)
- [test/solidlsp/angular/test_angular_seed_file.py](test/solidlsp/angular/test_angular_seed_file.py)
- [test/solidlsp/svelte/conftest.py](test/solidlsp/svelte/conftest.py)
- [test/solidlsp/svelte/test_svelte_basic.py](test/solidlsp/svelte/test_svelte_basic.py)
- [test/solidlsp/svelte/test_svelte_references.py](test/solidlsp/svelte/test_svelte_references.py)
- [test/solidlsp/test_jsx_language_ids.py](test/solidlsp/test_jsx_language_ids.py)
- [test/solidlsp/test_typescript_timeout_policy.py](test/solidlsp/test_typescript_timeout_policy.py)
- [test/solidlsp/test_vue_file_discovery.py](test/solidlsp/test_vue_file_discovery.py)
- [test/solidlsp/typescript/test_typescript_automatic_type_acquisition.py](test/solidlsp/typescript/test_typescript_automatic_type_acquisition.py)
- [test/solidlsp/typescript/test_typescript_ignored_dirs.py](test/solidlsp/typescript/test_typescript_ignored_dirs.py)
- [test/solidlsp/typescript/test_typescript_tsserver_pinning.py](test/solidlsp/typescript/test_typescript_tsserver_pinning.py)
- [test/solidlsp/vue/test_vue_basic.py](test/solidlsp/vue/test_vue_basic.py)

</details>



This page covers the implementation details, architecture, and configuration of the web and TypeScript language server integrations in `solidlsp`. This includes the core TypeScript servers (`typescript-language-server` and `vtsls`) and their specialized companion architectures for superset frameworks: **Vue**, **Svelte**, **Astro**, and **Angular**.

---

## 1. Core TypeScript Language Servers

The foundation for TypeScript and JavaScript semantic analysis in `solidlsp` is provided by `TypeScriptLanguageServer` and `VtsLanguageServer`. These servers handle initialization, runtime dependency management, tsserver process lifecycle supervision, and definition selection.

### TypeScript Language Server (`typescript-language-server`)
`TypeScriptLanguageServer` manages the installation and execution of `typescript-language-server` and its backing `tsserver` instance. 

* **Version Pinning**: Versions are pinned using `INITIAL_TYPESCRIPT_VERSION` (`5.9.3`), `DEFAULT_TYPESCRIPT_VERSION` (`5.9.3`), `INITIAL_TYPESCRIPT_LANGUAGE_SERVER_VERSION` (`5.1.3`), and `DEFAULT_TYPESCRIPT_LANGUAGE_SERVER_VERSION` (`5.1.3`) [src/solidlsp/language_servers/typescript_language_server.py:40-43]().
* **Definition Filtering**: `prefer_non_node_modules_definition` filters multi-location query results, prioritizing source files over external type declarations (`.d.ts` files inside `node_modules`) [src/solidlsp/language_servers/typescript_language_server.py:61-78]().
* **Crash Detection**: Abnormal exits of `tsserver` are detected via `TypeScriptServerCrashedError`, matching `window/logMessage` notifications containing `[tsserver] Exited` [src/solidlsp/language_servers/typescript_language_server.py:99-112]().

### VTS Language Server (`vtsls`)
`VtsLanguageServer` integrates `vtsls` (`@vtsls/language-server`), which utilizes VS Code's TypeScript extension protocol instead of direct compiler calls [src/solidlsp/language_servers/vts_language_server.py:1-5]().

* **Configuration**: Supported via `ls_specific_settings["typescript_vts"]`, allowing custom `vtsls_version` (default `"0.2.9"`), npm registries, and `initializationOptions` overrides for Yarn PnP setups [src/solidlsp/language_servers/vts_language_server.py:32-51]().
* **Initialization**: Automatically disables automatic type acquisition (`disableAutomaticTypeAcquisition: True`) unless overridden [src/solidlsp/language_servers/vts_language_server.py:125-136]().

```mermaid
graph TD
    UserConfig["Global / Project Config"] -->|ls_specific_settings| TSConfig["TypeScript Server Settings"]
    TSConfig -->|Initialize| BaseTS["TypeScriptLanguageServer"]
    TSConfig -->|Initialize| VtsTS["VtsLanguageServer"]
    BaseTS -->|Node Execution| NodeBin["typescript-language-server & tsserver"]
    VtsTS -->|Node Execution| VtsBin["vtsls --stdio"]
```
*Sources: `src/solidlsp/language_servers/typescript_language_server.py:114-153`, `src/solidlsp/language_servers/vts_language_server.py:32-64`*

---

## 2. Superset Framework Multi-Server Architectures

Frameworks embedding TypeScript/JavaScript within custom file formats require multi-server or plugin-backed architectures. `solidlsp` implements hybrid and multi-server topologies for Vue, Svelte, Astro, and Angular.

### Vue Language Server
`VueLanguageServer` uses `@vue/language-server` (Volar) in a hybrid setup:
* **Companion Server**: `VueTypeScriptServer` runs alongside the Vue server, loading `@vue/typescript-plugin` to make the TypeScript compiler `.vue`-aware [src/solidlsp/language_servers/vue_language_server.py:38-39]().
* **Language ID Mapping**: `.vue` files are explicitly assigned the `"vue"` language ID to trigger Volar's processing [src/solidlsp/language_servers/vue_language_server.py:69-89]().

### Svelte Language Server
`SvelteLanguageServer` coordinates `svelte-language-server` with `SvelteTypeScriptServer`:
* **Plugin Integration**: Loads `typescript-svelte-plugin` to support cross-file references, renames, and definitions between `.ts`/`.js` and `.svelte` files [src/solidlsp/language_servers/svelte_language_server.py:54-62]().

### Astro Language Server
`AstroLanguageServer` pairs `@astrojs/language-server` with `AstroTypeScriptServer`:
* **Plugin Integration**: Injects `@astrojs/ts-plugin` via `initializationOptions.plugins` to bridge `.astro` components with the TypeScript AST graph [src/solidlsp/language_servers/astro_language_server.py:1-9]().

### Angular Language Server (`ngserver`)
Angular projects use a sophisticated **tri-server architecture** to overcome limitations in `ngserver` (which lacks document symbol support for `.html` files) [src/solidlsp/language_servers/angular_language_server.py:1-22]().

```mermaid
graph TD
    Client["SolidLSP Client Request"] -->|Routing Table| Router["AngularLanguageServer"]
    Router -->|".ts files / References"| AngTS["AngularTypeScriptServer"]
    Router -->|".html definitions / hovers"| NgServer["ngserver (Parent Process)"]
    Router -->|".html documentSymbol"| HtmlServer["VsCodeHtmlLanguageServer"]
```
*Sources: `src/solidlsp/language_servers/angular_language_server.py:1-53`*

---

## 3. Cross-Cutting Concerns

### JSX Language IDs
To prevent language servers from truncating symbol parsing at multi-line JSX blocks, `solidlsp` enforces correct language IDs for React and JSX-compatible superset files [test/solidlsp/test_jsx_language_ids.py:1]().
* `.tsx` files map to `"typescriptreact"` [src/solidlsp/language_servers/typescript_language_server.py:79-80]()
* `.jsx` files map to `"javascriptreact"` [src/solidlsp/language_servers/typescript_language_server.py:81-82]()

### Timeout Policy and Indexing
Timeout policies govern how servers handle cold starts and lengthy project indexing phases:
* **Base TypeScript Policy**: Permissive by default. Indexing and readiness timeouts log warnings and proceed rather than failing hard [test/solidlsp/test_typescript_timeout_policy.py:39-75]().
* **Strict Companion Policy**: Svelte and Angular companion servers enforce strict timeouts (`_handle_server_ready_timeout` and `_handle_project_indexing_timeout`), raising `TimeoutError` when indexing fails to complete within threshold windows (`120.0`s for indexing, `30.0`s for readiness) [src/solidlsp/language_servers/svelte_language_server.py:158-166](), [test/solidlsp/test_typescript_timeout_policy.py:76-105]().
* **Indexing Grace Period**: `_wait_for_indexing_start_or_completion` handles startup jitter by waiting for `INDEXING_START_GRACE` (default `5.0`s) for `tsserver` to emit initial progress tokens [src/solidlsp/language_servers/typescript_language_server.py:143-151](), [test/solidlsp/test_typescript_timeout_policy.py:106-152]().

```mermaid
sequenceDiagram
    participant Server as TypeScriptLanguageServer
    participant LSP as tsserver Process
    Server->>LSP: Initialize & Open Files
    Server->>Server: Wait for INDEXING_START_GRACE (5.0s)
    alt Progress Token Emitted
        LSP-->>Server: $/progress (begin/report)
        Server->>Server: Wait for indexing complete event
    else No Progress Emitted
        Server->>Server: Assume small project / no indexing required
    end
    alt Timeout Exceeded
        Server->>Server: Execute Timeout Policy (Log vs Raise Error)
    end
```
*Sources: `src/solidlsp/language_servers/typescript_language_server.py:143-151`, `test/solidlsp/test_typescript_timeout_policy.py:106-152`*

### File Discovery and Ignore Integration
Framework companion servers discover source files (`.vue`, `.svelte`, `.astro`) across the workspace while respecting user-defined ignore specifications and `.gitignore` patterns without prematurely launching language server child processes [test/solidlsp/test_vue_file_discovery.py:1-3]().

| Framework | File Pattern | Primary Language Server | Companion TypeScript Server |
| :--- | :--- | :--- | :--- |
| **TypeScript** | `*.ts`, `*.tsx`, `*.js`, `*.jsx` | `TypeScriptLanguageServer` | N/A |
| **Vue** | `*.vue` | `VueLanguageServer` (Volar) | `VueTypeScriptServer` |
| **Svelte** | `*.svelte` | `SvelteLanguageServer` | `SvelteTypeScriptServer` |
| **Astro** | `*.astro` | `AstroLanguageServer` | `AstroTypeScriptServer` |
| **Angular** | `*.ts`, `*.html` | `AngularLanguageServer` (`ngserver`) | `AngularTypeScriptServer` + `VsCodeHtmlLanguageServer` |

*Sources: `src/solidlsp/language_servers/typescript_language_server.py:1-40`, `src/solidlsp/language_servers/vue_language_server.py:38-169`, `src/solidlsp/language_servers/svelte_language_server.py:54-184`, `src/solidlsp/language_servers/astro_language_server.py:63-193`, `src/solidlsp/language_servers/angular_language_server.py:101-114`*

---

