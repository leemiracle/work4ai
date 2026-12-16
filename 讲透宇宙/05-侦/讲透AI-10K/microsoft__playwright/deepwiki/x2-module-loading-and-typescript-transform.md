<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · extra page Module Loading and TypeScript Transform · fetched 2026-11-19 -->

# Module Loading and TypeScript Transform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-typescript-js.md](docs/src/test-typescript-js.md)
- [packages/playwright/src/runner/watchMode.ts](packages/playwright/src/runner/watchMode.ts)
- [packages/playwright/src/transform/babelBundle.ts](packages/playwright/src/transform/babelBundle.ts)
- [packages/playwright/src/transform/esmLoader.ts](packages/playwright/src/transform/esmLoader.ts)
- [packages/playwright/src/transform/esmLoaderSync.ts](packages/playwright/src/transform/esmLoaderSync.ts)
- [packages/playwright/src/transform/transform.ts](packages/playwright/src/transform/transform.ts)
- [packages/playwright/src/transform/tsconfig-loader.ts](packages/playwright/src/transform/tsconfig-loader.ts)
- [tests/config/commonFixtures.ts](tests/config/commonFixtures.ts)
- [tests/playwright-test/babel.spec.ts](tests/playwright-test/babel.spec.ts)
- [tests/playwright-test/esm.spec.ts](tests/playwright-test/esm.spec.ts)
- [tests/playwright-test/exit-code.spec.ts](tests/playwright-test/exit-code.spec.ts)
- [tests/playwright-test/global-setup.spec.ts](tests/playwright-test/global-setup.spec.ts)
- [tests/playwright-test/loader.spec.ts](tests/playwright-test/loader.spec.ts)
- [tests/playwright-test/playwright-test-fixtures.ts](tests/playwright-test/playwright-test-fixtures.ts)
- [tests/playwright-test/resolver.spec.ts](tests/playwright-test/resolver.spec.ts)
- [tests/playwright-test/watch.spec.ts](tests/playwright-test/watch.spec.ts)

</details>



This section documents the module loading pipeline in Playwright Test, focusing on how test files and configuration files written in TypeScript and JavaScript are compiled and loaded at runtime. It covers the key components and their interactions: configuration loader, Babel-based source transformation, compilation cache, ES Module loader hooks, TypeScript configuration (tsconfig) path resolution, and the runtime compilation system for test and config files.

---

## Overview

Playwright supports running tests and configuration files written in TypeScript and modern JavaScript by employing a custom loader and transformation pipeline. This pipeline compiles source files on the fly using Babel, enabling features such as:

- TypeScript syntax removal without typechecking
- JSX transformation respecting `tsconfig.json` options
- Source map support for better stack traces
- Compilation caching to improve performance on repeated runs
- Path aliasing based on `tsconfig.json` `baseUrl` and `paths`
- Custom ESM loader hooks to seamlessly integrate with Node.js module resolution

At runtime, Playwright dynamically loads the relevant TypeScript configuration per source file, applies path mappings, and transforms files accordingly. The system supports both CommonJS and ES modules, as well as importing JSON modules with import assertions.

---

## Key Components and Their Roles

| Component                  | Responsibilities                                                                                       | Main File(s)                     |
|----------------------------|----------------------------------------------------------------------------------------------------|---------------------------------|
| **Config Loader**           | Loads and validates Playwright configuration files, merges project configs, applies schema checks | `src/common/configLoader.ts`    |
| **Babel-based Transform**   | Uses Babel to transform TS/JS sources: strips types, transforms JSX, applies plugins, emits source maps | `src/transform/babelBundle.ts` |
| **Compilation Cache**       | Caches compiled JS and source maps both in-memory and on disk for reuse                              | `src/transform/compilationCache.ts` |
| **ES Module Loader Hooks**  | Custom Node.js ESM loader hooks for resolve and load to apply transformation during module loading   | `src/transform/esmLoader.ts`   |
| **Tsconfig Loader & Resolver** | Loads `tsconfig.json` and handles path alias resolution, baseUrl, and config inheritance         | `src/transform/tsconfig-loader.ts` |
| **Utilities**               | Helpers for matching files for transform, resolving import specifiers with respect to `tsconfig`    | `src/transform/transform.ts` and related utils |

---

## Data Flow and Execution Pipeline

This diagram summarizes the runtime flow from test/config import to module execution with transformation and caching:

```mermaid
sequenceDiagram
  participant RunnerProcess as "Main Runner Process"
  participant WorkerProcess as "Worker Process"
  participant NodeLoader as "Node.js ESM Loader"
  participant FSCache as "Filesystem + Compilation Cache"

  RunnerProcess->>NodeLoader: import `playwright.config.ts` or test file
  NodeLoader->>WorkerProcess: ESM loader hook triggers (`resolve`/`load`)
  WorkerProcess->>NodeLoader: run `resolveHook` to resolve specifier using tsconfig paths
  alt File needs transform
    WorkerProcess->>FSCache: check Compilation Cache for cached output
    alt cache miss
      WorkerProcess->>WorkerProcess: run `transformHook` (Babel + tsconfig)
      WorkerProcess->>FSCache: write compiled output & source map to cache
    end
    WorkerProcess->>NodeLoader: return transformed code and source maps to load
  else No transform needed
    WorkerProcess->>NodeLoader: provide source as-is
  end
  NodeLoader->>RunnerProcess: module loaded and executed
```

### Explanation:

- The main Playwright runner starts loading configuration or test files.
- Node.js ESM loader intercepts imports using `resolve` and `load` hooks overridden by Playwright.
- `resolveHook` applies tsconfig path mappings, resolving aliases to physical files.
- If the file matches transform conditions (TypeScript/JS, not in node_modules excluded), `transformHook` runs Babel-based transform.
- Transformed code and source maps are cached and returned to Node.js loader.
- Source map support is installed to display original sources on stack traces.
- The loaded module executes in Node.js with transformations applied transparently.

Sources:  
`packages/playwright/src/transform/esmLoader.ts:17-97`  
`packages/playwright/src/transform/transform.ts:37-177`  
`packages/playwright/src/transform/compilationCache.ts:1-176`  
`packages/playwright/src/common/configLoader.ts:75-125`  

---

## Config Loader Pipeline

Playwright uses a dedicated **config loader** responsible for:

- Importing and resolving the Playwright configuration file (`playwright.config.ts` or `.js`).
- Validating configuration schema and options, emitting errors for invalid settings.
- Merging multiple configurations and projects via `defineConfig`.
- Setting initial transform configuration, notably specifying external modules not to transform.
- Optionally setting a single TypeScript config to use for all transformations, overriding per-file resolution.

This loader bridges between the user config file and the runtime environment, loading config files with support for TypeScript and ES Modules while applying validation and merges.

Internally, config loading triggers the loader pipeline that runs Babel transforms and respects tsconfig path mapping, ensuring seamless usage of aliases and TS features in the config.

Sources:  
`packages/playwright/src/common/configLoader.ts:89-125`  
`packages/playwright/src/common/configLoader.ts:31-87`  

---

## Babel-based Transform with TypeScript Support

The core transform occurs in `babelBundle.ts`, implementing:

- TypeScript support by stripping types via Babel preset-typescript without full typechecking.
- Removal of `declare` class properties and uninitialized fields when `useDefineForClassFields` is false.
- JSX transform that respects `jsx`, `jsxFactory`, `jsxFragmentFactory`, and `jsxImportSource` options configured in tsconfig.
- Plugins supporting modern JavaScript features such as:
  - Decorators (2023 syntax)
  - Class properties and private methods
  - Optional chaining, nullish coalescing
  - Numeric separators, logical assignment operators
  - Export namespace from
- Source maps are included inline in the transformed output to enable accurate stack traces.
- Transforming CommonJS imports for interop when files are loaded in non-ESM contexts.
- Special handling for TS export assignments (`export =`) rewritten as `module.exports =`.

The transform pipeline is carefully designed to avoid cyclic transformations and to handle legacy and modern JavaScript features uniformly.

In particular, it supports `.ts`, `.tsx`, `.mts`, `.cts` for TypeScript, and `.js`, `.jsx` for JavaScript/JSX files.

Sources:  
`packages/playwright/src/transform/babelBundle.ts:1-175`  

---

## Compilation Cache

Playwright uses a **compilation cache** to speed up repeated transformations and test runs by:

- Caching both JavaScript output and source maps in memory and on disk
- Hashing file contents with SHA-1 and file paths to identify unique cache keys
- Prefixing cached files with hashes to detect incomplete writes
- Supporting cache sharing and incremental builds among multiple worker processes
- Collecting file dependencies during transform for tracking module imports and watch mode
- Installing source map support (`source-map-support`) for runtime mapping errors to original sources
- Writing cache files only from main runner to avoid races; workers read from cache

The cache reduces overhead on initial and repeated runs, and also provides file dependency data for watch mode and test reruns upon file changes.

Sources:  
`packages/playwright/src/transform/compilationCache.ts:1-176`  

---

## ES Module Loader Hooks (Custom ESM Loader)

Playwright implements a custom Node.js ESM loader (used with `--loader`) that overrides two major hooks:

### 1. `resolve` Hook

- Removes Playwright’s internal `.esm.preflight` extension used for dependency tracking.
- Applies path remapping based on loaded tsconfig paths using `resolveHook`.
- Uses Node’s default resolve for fallback.
- Collects loaded file dependencies during resolution for watch mode and compilation cache.

### 2. `load` Hook

- Filters out unsupported file formats, style files, and files that should not be transformed.
- For transformable files:
  - Reads file contents.
  - Applies `transformHook` (Babel transform + tsconfig options).
  - Sends serialized cache information back to main process.
  - Returns transformed source and source maps with appropriate format (`commonjs` or `module`).
- For `.esm.preflight` requests returns empty source (used internally).

### Communication

- Uses `PortTransport` abstraction over `MessagePort` for inter-process communication to coordinate:
  - Configuring transform options (`setSingleTSConfig`, `setTransformConfig`)
  - Adding to and requesting compilation cache
  - Start/stop dependency collection

This integration ensures the test runner transparently compiles and loads all relevant test and config files as ES modules, respecting all transform and resolution logic.

Sources:  
`packages/playwright/src/transform/esmLoader.ts:1-139`  

---

## TypeScript Configuration and Path Resolution

Playwright supports detailed TypeScript configuration awareness by loading and interpreting tsconfig files on demand:

- Uses recursive loading and merging of `tsconfig.json` and `jsconfig.json` using `loadTsConfig`.
- Extracts and validates relevant compiler options:
  - `baseUrl`: base path for module resolution
  - `paths`: alias definitions and wildcards for import remapping
  - `allowJs`: whether JS files should be transformed
  - `jsx`, `jsxFactory`, `jsxFragmentFactory`, `jsxImportSource`
  - `useDefineForClassFields` and `target` to govern class field transforms
- Maintains cache of parsed tsconfig data keyed by folder path for efficiency.
- Supports nested and extended configs for fine-grained control.
- Implements longest prefix matching on import specifier to resolve alias according to TS semantics.
- During `resolveHook` in the loader, uses this information to rewrite import specifiers into resolved file URLs.

Playwright picks up closest tsconfig for each file unless a single tsconfig is specified forcibly via CLI options or via config.

Sources:  
`packages/playwright/src/transform/tsconfig-loader.ts:24-161`  
`packages/playwright/src/transform/transform.ts:73-177`  

---

## Integration: Test Files and Configs Runtime Compilation

At runtime, Playwright compiles and loads test files and config files as follows:

- Test files with extensions `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs` (including ESM and CommonJS) are imported via the Playwright-provided Node.js ESM loader.
- Source is transformed using Babel:
  - TypeScript syntax is stripped.
  - JSX is transpiled respecting tsconfig JSX options.
  - Modern JS features and class fields are handled correctly.
- Transformed code is cached and source maps embedded.
- Imports honor `tsconfig.json` path aliases, enabling convenient module imports.
- Playwright’s configuration files (e.g. `playwright.config.ts`) are loaded similarly, allowing TS and ES Modules usage.
- Source map support and error handling provide precise diagnostics showing original source lines and columns.
- The system supports import assertions and experimental import attributes.
- Unit tests inside the repository verify correctness of syntax error reporting, proper module resolution, and transformation correctness.

Example test cases exercise scenarios such as:

- Handling syntax errors with clear location reporting
- Importing ESM files from TypeScript sources with path mapping
- Validating config object structures at runtime
- Using import attributes with JSON modules
- Supporting mixed CJS/ESM file extensions
- Verifying source map correctness in stack traces

Sources:  
`tests/playwright-test/loader.spec.ts`  
`tests/playwright-test/esm.spec.ts`  

---

## Summary Diagram of Module Loading Pipeline with Code Entities

```mermaid
graph TD
  A["playwright.config.ts / test file import"] --> B[Node.js ESM Loader Hooks]
  B -->|resolve| C["resolveHook(filename, specifier)"]
  C --> D[loadTsConfig + tsconfig paths mapping]
  B -->|load| E["transformHook(code, filename, moduleUrl)"]
  E --> F[Babel-based transform (babelTransform) with TS Plugins]
  F --> G[Compilation Cache: memory + disk cache]
  G --> H["source-map-support installed for stack traces"]
  H --> I["Module executes with mapped source locations"]

  subgraph Config Loader
    J[configLoader.loadConfig()]
    J --> A
    J --> D
    J --> G
  end

  subgraph Compilation Cache
    G --> K[read/write cached JS & source maps]
  end
```

---

## Detailed Function/Class References

| Name                         | Description                                                       | File and Lines                          |
|------------------------------|------------------------------------------------------------------|---------------------------------------|
| `loadConfig()`               | Loads, validates and merges Playwright config, sets initial tsconfig | `src/common/configLoader.ts:102-125` |
| `defineConfig()`             | Merges config objects and projects                              | `src/common/configLoader.ts:31-87`    |
| `transformHook()`            | Runs Babel transform to compile TS/JS with JSX and TS features  | `src/transform/transform.ts:37-177`   |
| `resolveHook(filename, specifier)` | Resolves imports applying tsconfig path mapping and aliases   | `src/transform/transform.ts:139-177`  |
| `babelTransform()`           | Babel transform function with plugins handling TypeScript and JSX | `src/transform/babelBundle.ts:160-179`|
| `esmLoader.resolve()`        | ESM loader hook for module specifier resolution                 | `src/transform/esmLoader.ts:31-48`    |
| `esmLoader.load()`           | ESM loader hook for source loading and transformation            | `src/transform/esmLoader.ts:64-97`    |
| `loadTsConfig()`             | Loads and merges tsconfig.json files recursively                 | `src/transform/tsconfig-loader.ts:64-146` |
| `getFromCompilationCache()`  | Retrieves cached compiled code based on content hash             | `src/transform/compilationCache.ts:127-167` |
| `installSourceMapSupport()`  | Sets up source map support for runtime error stack mapping       | `src/transform/compilationCache.ts:67-87` |

---

## Summary

Playwright implements a robust, runtime module loading and TypeScript transform pipeline that seamlessly supports:

- Config files and test files written in TypeScript and modern JavaScript
- Babel transform pipeline respecting user tsconfig and JSX configuration
- Powerful caching of compiled output for performance acceleration
- Custom Node.js ESM loader hooks to intercept module resolution and loading
- Accurate path alias mapping according to tsconfig `baseUrl` and `paths`
- Integrated source map support for detailed error reporting
- Support for ESM interop, import assertions, and latest language features

This infrastructure allows developers to work naturally with TypeScript and advanced JavaScript features in Playwright tests and configs without external build steps, with performant incremental recompilation and excellent debugging experience.

---

**Sources:**

- `tests/playwright-test/loader.spec.ts`  
- `tests/playwright-test/esm.spec.ts`  
- `packages/playwright/src/common/configLoader.ts` (lines 20-125)  
- `packages/playwright/src/transform/transform.ts` (lines 37-177)  
- `packages/playwright/src/transform/babelBundle.ts` (lines 1-175)  
- `packages/playwright/src/transform/compilationCache.ts` (lines 1-176)  
- `packages/playwright/src/transform/esmLoader.ts` (lines 1-139)  
- `packages/playwright/src/transform/tsconfig-loader.ts` (lines 24-161)

---

