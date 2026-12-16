<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page Compilation and Linking · fetched 2026-11-19 -->

# Compilation and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



## Purpose and Scope

This document details the TypeScript compilation and module linking pipeline that transforms BokehJS source code into distributable JavaScript bundles. It covers the compilation process with custom AST transformations, module resolution across multiple bases, dependency graph construction, cycle detection, bundle assembly with preludes/postludes, and the caching system that enables incremental builds.

For information about LESS/CSS style compilation and GLSL shader processing, see [Asset Processing](#2.1.2). For broader build system orchestration and task management, see [Build System](#2.1).

---

## Compilation Pipeline Overview

The compilation and linking process transforms TypeScript source files through several stages to produce optimized, bundled JavaScript output.

**Pipeline Flow Diagram**

```mermaid
graph TB
    TSSource["TypeScript Source Files<br/>src/lib/**/*.ts"]
    CompileTS["compile_typescript()<br/>compiler.ts:118"]
    
    subgraph "AST Transformations"
        InsertClassName["insert_class_name()<br/>transforms.ts:86"]
        RelativizeModules["relativize_modules()<br/>transforms.ts:19"]
        RemoveUseStrict["remove_use_strict()<br/>transforms.ts:121"]
        FixESModule["fix_esmodule()<br/>transforms.ts"]
        RewriteDeps["rewrite_deps()<br/>transforms.ts:240"]
        WrapFunction["wrap_in_function()<br/>transforms.ts"]
    end
    
    CompiledModules["Compiled JS Modules<br/>build/js/lib/**/*.js"]
    
    Linker["Linker.link()<br/>linker.ts:328"]
    
    subgraph "Module Resolution"
        ResolveRelative["resolve_relative()<br/>linker.ts:612"]
        ResolveAbsolute["resolve_absolute()<br/>linker.ts:645"]
        BuildDepGraph["Build Dependency Graph<br/>linker.ts:362"]
    end
    
    DetectCycles["detect_cycles()<br/>graph.ts"]
    
    subgraph "Bundle Assembly"
        Artifacts["Generate Artifacts<br/>linker.ts:432"]
        Minify["Terser Minification<br/>linker.ts:449"]
        AssembleBundle["Bundle.assemble()<br/>linker.ts:105"]
    end
    
    Output["Output Bundles<br/>bokeh.js, bokeh.min.js<br/>bokeh.esm.js, etc."]
    
    TSSource --> CompileTS
    CompileTS --> InsertClassName
    InsertClassName --> RelativizeModules
    RelativizeModules --> RemoveUseStrict
    RemoveUseStrict --> FixESModule
    FixESModule --> RewriteDeps
    RewriteDeps --> WrapFunction
    WrapFunction --> CompiledModules
    
    CompiledModules --> Linker
    Linker --> ResolveRelative
    Linker --> ResolveAbsolute
    ResolveRelative --> BuildDepGraph
    ResolveAbsolute --> BuildDepGraph
    BuildDepGraph --> DetectCycles
    
    DetectCycles --> Artifacts
    Artifacts --> Minify
    Minify --> AssembleBundle
    AssembleBundle --> Output
```

**Sources:** [bokehjs/src/compiler/compiler.ts:1-203](), [bokehjs/src/compiler/linker.ts:1-906](), [bokehjs/src/compiler/transforms.ts:1-524](), [bokehjs/make/tasks/scripts.ts:102-168]()

---

## TypeScript Compilation

### Compilation Entry Point

The `compile_typescript` function in [bokehjs/src/compiler/compiler.ts:153-203]() serves as the main entry point for TypeScript compilation. It can be invoked in two modes:

1. **Standard compilation** with a `tsconfig.json` path
2. **Dynamic compilation** with an `inputs` callback that generates source files programmatically

```mermaid
graph TB
    Entry["compile_typescript(path, config?)<br/>compiler.ts:153"]
    
    subgraph "Configuration Loading"
        LoadTSConfig["read_tsconfig()<br/>compiler.ts:152"]
        ParseTSConfig["parse_tsconfig()<br/>compiler.ts:136"]
        MergePreconfigure["Merge preconfigure options<br/>compiler.ts:144"]
    end
    
    subgraph "File Discovery"
        StaticFiles["tsconfig.files<br/>Static file list"]
        InputsCallback["config.inputs(files)<br/>Dynamic generation"]
        GeneratedSources["Map<Path, string><br/>Generated sources"]
    end
    
    subgraph "Compilation"
        CompilerHost["compiler_host()<br/>compiler.ts:55"]
        Transformers["default_transformers()<br/>compiler.ts:85"]
        CompileFiles["compile_files()<br/>compiler.ts:118"]
        TSProgram["ts.createIncrementalProgram<br/>TypeScript API"]
    end
    
    Diagnostics["ts.Diagnostic[]<br/>Errors and warnings"]
    Success["Compilation Success"]
    
    Entry --> LoadTSConfig
    LoadTSConfig --> ParseTSConfig
    ParseTSConfig --> MergePreconfigure
    
    MergePreconfigure --> StaticFiles
    MergePreconfigure --> InputsCallback
    InputsCallback --> GeneratedSources
    
    StaticFiles --> CompilerHost
    GeneratedSources --> CompilerHost
    
    CompilerHost --> Transformers
    Transformers --> CompileFiles
    CompileFiles --> TSProgram
    
    TSProgram --> Diagnostics
    TSProgram --> Success
```

**Sources:** [bokehjs/src/compiler/compiler.ts:55-203](), [bokehjs/make/tasks/scripts.ts:82-84]()

### Compiler Host Implementation

The custom `compiler_host` [bokehjs/src/compiler/compiler.ts:55-83]() extends TypeScript's default compiler host to support:

- **In-memory source files**: The `inputs` map provides source code without filesystem access
- **Custom library location**: The `tslib_dir` parameter overrides TypeScript's lib location
- **Version tracking**: Source files include content hashes for incremental compilation

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `fileExists` | Check file availability | Checks `inputs` map first, then delegates to default host |
| `readFile` | Read file content | Returns from `inputs` map or filesystem via default host |
| `getSourceFile` | Parse TypeScript AST | Creates `ts.SourceFile` with content hash as version |
| `getDefaultLibLocation` | Locate TypeScript libs | Returns custom `tslib_dir` if provided |

**Sources:** [bokehjs/src/compiler/compiler.ts:55-83]()

### Compilation Options

Standard TypeScript compiler options are loaded from `tsconfig.json` with these key settings:

```
noImplicitAny: true
strictNullChecks: true
module: "esnext"
target: "ES2020"
declaration: true
sourceMap: true
experimentalDecorators: true
```

**Sources:** [bokehjs/src/compiler/tsconfig.ext.json:1-30]()

---

## AST Transformations

TypeScript's transformer API is used to apply custom transformations during compilation. The `default_transformers` function [bokehjs/src/compiler/compiler.ts:85-116]() registers transformers that run in specific phases:

### Transformation Phases

```mermaid
graph LR
    subgraph "Before Type Checking"
        InsertCN["insert_class_name"]
    end
    
    subgraph "After Type Checking<br/>(before emit)"
        RelMod["relativize_modules"]
    end
    
    subgraph "After Declaration Emit"
        RelModDTS["relativize_modules<br/>(for .d.ts)"]
    end
    
    TSSource["TypeScript AST"] --> InsertCN
    InsertCN --> TypeCheck["Type Checking"]
    TypeCheck --> RelMod
    RelMod --> JSEmit["JavaScript Emit"]
    JSEmit --> RelModDTS
    RelModDTS --> Output["Output .js & .d.ts"]
```

**Sources:** [bokehjs/src/compiler/compiler.ts:85-116]()

### insert_class_name

The `insert_class_name` transformer [bokehjs/src/compiler/transforms.ts:86-119]() adds a static `__name__` property to all named class declarations. This enables runtime introspection of class names even after minification.

**Before transformation:**
```typescript
class MyModel extends HasProps {
  // ...
}
```

**After transformation:**
```typescript
class MyModel extends HasProps {
  static __name__ = "MyModel"
  // ...
}
```

This transformer visits each class declaration node and checks if it already has a `__name__` property. If not, it creates a static property declaration with the class name as a string literal.

**Sources:** [bokehjs/src/compiler/transforms.ts:86-119]()

### relativize_modules

The `relativize_modules` transformer [bokehjs/src/compiler/transforms.ts:19-80]() converts absolute module specifiers to relative paths when the target module exists in the source tree. This enables proper module resolution in the bundled output.

**Transformation logic:**
- Checks all import/export declarations, require calls, and dynamic imports
- For non-relative module paths, tests if a file exists in the base directory
- Converts absolute paths to relative using `relative(dirname(file), module_file)`
- Ensures relative paths start with `./` or `../`

**Example:**
```typescript
// Before: import {Model} from "models/model"
// After:  import {Model} from "./models/model"
```

**Sources:** [bokehjs/src/compiler/transforms.ts:19-80](), [bokehjs/src/compiler/compiler.ts:96-112]()

### Linker-Specific Transformations

When modules are processed by the `Linker`, additional transformations are applied [bokehjs/src/compiler/linker.ts:381-408]():

| Transformer | Purpose | Location |
|-------------|---------|----------|
| `remove_use_strict` | Removes `"use strict"` directives | [transforms.ts:121-137]() |
| `fix_esmodule` | Normalizes ES module flags | [transforms.ts]() |
| `remove_void0` | Replaces `void 0` with `undefined` | [transforms.ts]() |
| `fix_esexports` | Fixes CommonJS export patterns | [transforms.ts]() |
| `fix_regl` | Patches regl library compatibility | [transforms.ts]() |
| `rewrite_deps` | Rewrites module IDs to numeric/hash IDs | [transforms.ts:240-282]() |
| `wrap_in_function` | Wraps module in function scope | [transforms.ts]() |

**Sources:** [bokehjs/src/compiler/linker.ts:381-408](), [bokehjs/src/compiler/transforms.ts:121-524]()

### rewrite_deps Transformer

The `rewrite_deps` transformer [bokehjs/src/compiler/transforms.ts:240-282]() is critical for module bundling. It replaces string-based module specifiers with numeric or hash-based IDs:

**Before:**
```javascript
const module_1 = require("./models/model");
```

**After:**
```javascript
const module_1 = require(42); // or require("abc123def45")
```

This transformer:
1. Identifies all `require()` calls and dynamic `import()` expressions
2. Looks up the module ID from the dependency map
3. Replaces the string literal with a numeric literal (for main bundles) or string literal containing a hash (for plugin bundles)

**Sources:** [bokehjs/src/compiler/transforms.ts:240-282]()

---

## Module Resolution

The `Linker` class [bokehjs/src/compiler/linker.ts:249-906]() implements a sophisticated module resolution system that handles both local and external modules.

### Linker Configuration

```typescript
// From bokehjs/make/tasks/scripts.ts:106-120
const linker = new Linker({
  entries: [bokehjs.main, gl.main, api.main, widgets.main, tables.main, mathjax.main],
  bases: [paths.build_dir.lib, "./node_modules"],
  cache: join(paths.build_dir.js, "bokeh.json"),
  target: "ES2020",
  exports: ["tslib"],
  detect_cycles: true,
  overrides: {
    "mathjax-full/js/components/version.js": "/* custom content */"
  }
})
```

**Sources:** [bokehjs/make/tasks/scripts.ts:106-120](), [bokehjs/src/compiler/linker.ts:269-318]()

### Resolution Bases

The linker resolves modules by searching multiple base directories in order:

```mermaid
graph TB
    ModulePath["Module Path<br/>'@bokehjs/models/model'"]
    
    subgraph "Base Directories"
        Base1["build/js/lib"]
        Base2["node_modules"]
    end
    
    subgraph "Resolution Strategies"
        RelativeResolve["resolve_relative()<br/>linker.ts:612"]
        AbsoluteResolve["resolve_absolute()<br/>linker.ts:645"]
    end
    
    subgraph "File Resolution"
        ExactFile["Exact file match<br/>path"]
        JSFile["Add .js extension<br/>path.js"]
        JSONFile["Add .json extension<br/>path.json"]
        IndexJS["Directory index<br/>path/index.js"]
        PackageMain["package.json main<br/>pkg.main"]
    end
    
    ModuleInfo["ModuleInfo{<br/>file: Path,<br/>base: Path,<br/>type: 'js'|'json',<br/>dependencies: Map<br/>}"]
    
    ModulePath --> RelativeResolve
    ModulePath --> AbsoluteResolve
    
    AbsoluteResolve --> Base1
    AbsoluteResolve --> Base2
    
    Base1 --> ExactFile
    Base2 --> ExactFile
    
    ExactFile --> JSFile
    JSFile --> JSONFile
    JSONFile --> IndexJS
    IndexJS --> PackageMain
    
    PackageMain --> ModuleInfo
```

**Sources:** [bokehjs/src/compiler/linker.ts:612-688]()

### Module Types

The linker recognizes different module types [bokehjs/src/compiler/linker.ts:32]():

| Type | Description | Handling |
|------|-------------|----------|
| `"js"` | JavaScript/TypeScript modules | AST parsed, transformed, bundled |
| `"json"` | JSON data files | Wrapped in CommonJS export |
| `"json5"` | JSON5 data files | Parsed and wrapped |
| `"yaml"` | YAML data files | Parsed and wrapped |
| `"css"` | CSS modules | Stringified and exported |

**Sources:** [bokehjs/src/compiler/linker.ts:32]()

### External Module Handling

The linker tracks external modules that should not be bundled [bokehjs/src/compiler/linker.ts:320-326]():

```typescript
is_external(dep: string): boolean {
  return this.external_modules.has(dep) || 
         this.external_regex.some((re) => re.test(dep))
}
```

External modules are:
- Listed in `externals` option (strings or regexes)
- Node.js built-ins when `builtins: true`
- Marked in the dependency map as requiring external `require()`

**Sources:** [bokehjs/src/compiler/linker.ts:320-326](), [bokehjs/src/compiler/linker.ts:273-291]()

---

## Dependency Graph Construction

### ModuleInfo Structure

Each resolved module is represented by a `ModuleInfo` object [bokehjs/src/compiler/linker.ts:34-52]():

```typescript
type ModuleInfo = {
  file: Path                           // Absolute file path
  base: Path                           // Base directory
  base_path: Path                      // Relative path from base
  canonical?: string                   // Canonical module name
  resolution: "ESM" | "CJS"            // Module format
  id: number | string                  // Numeric or hash ID
  hash: string                         // Content hash
  changed: boolean                     // Changed since cache
  type: "js" | "json" | "json5" | ...  // Module type
  source: string                       // Source code
  ast?: ts.SourceFile                  // Parsed AST
  dependency_paths: Map<string, Path>  // Import specifier → file path
  dependency_map: Map<string, number>  // Import specifier → module ID
  dependencies: Map<string, ModuleInfo> // Import specifier → ModuleInfo
  exported: Exports[]                  // Export declarations
  externals: Set<string>               // External dependencies
  shims: Set<string>                   // Shimmed dependencies
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:34-52]()

### Graph Building Process

```mermaid
graph TB
    Entries["Entry Modules<br/>bokehjs.main, gl.main, etc."]
    
    subgraph "Resolve Phase"
        ResolveEntry["resolve(entries)<br/>linker.ts:689"]
        CollectDeps["collect_deps(ast)<br/>transforms.ts:442"]
        ResolveRecursive["Recursive resolution<br/>linker.ts:728"]
    end
    
    subgraph "Module Processing"
        ParseAST["Parse TypeScript AST<br/>parse_module() linker.ts:871"]
        ExtractImports["Extract import/require<br/>transforms.ts:442-474"]
        ResolveImport["Resolve each import<br/>linker.ts:612-688"]
    end
    
    subgraph "Graph Structure"
        MainModules["Main Module Set<br/>reachable(main) linker.ts:758"]
        PluginModules["Plugin Module Sets<br/>reachable(plugin) per plugin"]
        AllModules["All Modules<br/>main + plugins"]
    end
    
    AssignIDs["Assign Module IDs<br/>linker.ts:350-354"]
    
    Entries --> ResolveEntry
    ResolveEntry --> CollectDeps
    CollectDeps --> ResolveRecursive
    
    ResolveRecursive --> ParseAST
    ParseAST --> ExtractImports
    ExtractImports --> ResolveImport
    ResolveImport --> ResolveRecursive
    
    ResolveRecursive --> MainModules
    ResolveRecursive --> PluginModules
    
    MainModules --> AllModules
    PluginModules --> AllModules
    AllModules --> AssignIDs
```

**Sources:** [bokehjs/src/compiler/linker.ts:328-379](), [bokehjs/src/compiler/linker.ts:689-757](), [bokehjs/src/compiler/transforms.ts:442-474]()

### Dependency Collection

The `collect_deps` function [bokehjs/src/compiler/transforms.ts:442-474]() walks the AST to find all module dependencies:

**Import forms recognized:**
- `import {x} from "module"`
- `export {x} from "module"`
- `require("module")`
- `import("module")` (dynamic)
- `import type {...} from "module"` (ignored)

Each dependency is resolved to a file path, then to a `ModuleInfo` object, building the complete dependency graph.

**Sources:** [bokehjs/src/compiler/transforms.ts:442-474]()

### Reachability Analysis

The `reachable` method [bokehjs/src/compiler/linker.ts:758-790]() performs a depth-first traversal to find all modules transitively reachable from an entry point, optionally excluding modules that match a predicate:

```typescript
protected reachable(module: ModuleInfo, is_excluded?: (module: ModuleInfo) => boolean): ModuleInfo[] {
  const visited = new Set<ModuleInfo>()
  const pending = [module]
  
  while (pending.length > 0) {
    const module = pending.pop()!
    if (visited.has(module) || (is_excluded?.(module) ?? false))
      continue
    visited.add(module)
    pending.push(...module.dependencies.values())
  }
  
  return [...visited]
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:758-790]()

---

## Cycle Detection

### Cycle Detection Algorithm

When `detect_cycles` is enabled [bokehjs/src/compiler/linker.ts:356-378](), the linker checks for circular dependencies using Tarjan's strongly connected components algorithm:

```mermaid
graph TB
    AllModules["All Modules<br/>with IDs assigned"]
    
    subgraph "Filter Internal Modules"
        FilterInternal["Filter modules with<br/>canonical names"]
        BuildGraph["Build adjacency graph<br/>Map<ModuleInfo, ModuleInfo[]>"]
    end
    
    subgraph "Cycle Detection"
        Tarjan["detect_cycles(graph)<br/>graph.ts"]
        SCC["Find Strongly Connected<br/>Components"]
        FilterCycles["Filter cycles > 1 node"]
    end
    
    Report["Report Cycles<br/>with module paths"]
    SetFailure["status = false"]
    
    AllModules --> FilterInternal
    FilterInternal --> BuildGraph
    BuildGraph --> Tarjan
    Tarjan --> SCC
    SCC --> FilterCycles
    FilterCycles --> Report
    Report --> SetFailure
```

Example cycle output:
```
✗ cycle detected:
├─ @bokehjs/models/selections/interaction_policy
├─ @bokehjs/models/tools/edit/edit_tool
├─ @bokehjs/models/tools/edit/poly_edit_tool
└─ @bokehjs/models/selections/interaction_policy
```

**Sources:** [bokehjs/src/compiler/linker.ts:356-378](), [bokehjs/src/compiler/graph.ts]()

---

## Bundle Assembly

### Bundle Structure

The `Bundle` class [bokehjs/src/compiler/linker.ts:98-201]() represents a collection of modules to be assembled into a single JavaScript file:

```typescript
class Bundle {
  constructor(
    readonly entry: ModuleInfo,
    readonly artifacts: ModuleArtifact[],
    readonly builtins: boolean,
    readonly bases: Bundle[] = []
  ) {}
}
```

**Bundle types:**
- **Main bundle**: Contains all BokehJS core modules
- **Plugin bundles**: Contain extension modules, reference main bundle as base

**Sources:** [bokehjs/src/compiler/linker.ts:98-201]()

### Assembly Formats

The `assemble` method [bokehjs/src/compiler/linker.ts:105-171]() produces different output formats:

| Format | Assembly Type | Module Wrapper | Use Case |
|--------|---------------|----------------|----------|
| Main | Dense | `[module0, module1, ...]` | Core library bundle |
| Plugin | Sparse | `{id0: module0, id1: module1}` | Extensions |

**Dense assembly** (main bundle):
```javascript
(function(modules, entry, aliases, externals) {
  // runtime prelude
})(
  [
    function(require, module, exports) { /* module 0 */ },
    function(require, module, exports) { /* module 1 */ },
    // ...
  ],
  0, // entry ID
  {}, // aliases
  {} // externals
)
```

**Sparse assembly** (plugin bundle):
```javascript
(function(modules, entry, aliases, externals) {
  // plugin prelude
})(
  {
    "abc123def45": function(require, module, exports) { /* module */ },
    // ...
  },
  "abc123def45", // entry ID
  {}, // aliases
  {} // externals
)
```

**Sources:** [bokehjs/src/compiler/linker.ts:105-171]()

### Prelude and Postlude

Assembly includes runtime code that implements the module system:

**Prelude** [bokehjs/src/compiler/prelude.ts]():
- Implements `require()` function
- Manages module cache
- Handles module execution
- Resolves aliases and externals

**Postlude** [bokehjs/src/compiler/prelude.ts]():
- Exports entry module
- Sets up global `Bokeh` object
- Registers plugins (for plugin bundles)

Different preludes exist for different output formats:
- `prelude()` - Standard UMD bundle
- `prelude_esm()` - ES module bundle
- `plugin_prelude()` - Plugin bundle

**Sources:** [bokehjs/src/compiler/linker.ts:128-138]()

### Artifact Generation

The artifact generation process [bokehjs/src/compiler/linker.ts:432-458]() transforms each module:

```mermaid
graph TB
    ModuleInfo["ModuleInfo with<br/>dependencies resolved"]
    
    CheckCache["Check cache<br/>module.changed?"]
    
    subgraph "Transform & Print"
        ApplyTransforms["Apply transformers<br/>linker.ts:412"]
        PrintAST["print_es(ast)<br/>transforms.ts:515"]
        RemoveSourceMap["Remove source map comments"]
    end
    
    subgraph "Minification"
        TerserMinify["terser.minify()<br/>linker.ts:449"]
        ECMATarget["ECMA target selection<br/>ES2022/2020/2017/2015"]
    end
    
    ModuleCode["ModuleCode{<br/>source,<br/>map,<br/>min_source,<br/>min_map<br/>}"]
    
    ModuleArtifact["ModuleArtifact{<br/>module: ModuleInfo,<br/>code: ModuleCode<br/>}"]
    
    ModuleInfo --> CheckCache
    
    CheckCache -->|changed| ApplyTransforms
    CheckCache -->|unchanged| CachedCode["Use cached code"]
    
    ApplyTransforms --> PrintAST
    PrintAST --> RemoveSourceMap
    RemoveSourceMap --> TerserMinify
    TerserMinify --> ECMATarget
    ECMATarget --> ModuleCode
    
    CachedCode --> ModuleCode
    
    ModuleCode --> ModuleArtifact
```

**Sources:** [bokehjs/src/compiler/linker.ts:432-458]()

### Minification

Terser is used for minification when enabled [bokehjs/src/compiler/linker.ts:440-450]():

```typescript
const ecma = (() => {
  switch (this.target) {
    case "ES2022": return 2020 // TODO: 2022
    case "ES2020": return 2020
    case "ES2017": return 2017
    case "ES2015": return 5
  }
})()
const minified = await minify(module, source, ecma)
```

Terser configuration:
- Preserves function names (`keep_fnames: true`)
- Optimizes for browser target
- Generates source maps
- Applies target-specific transformations

**Sources:** [bokehjs/src/compiler/linker.ts:440-450]()

---

## Caching System

### Cache Structure

The linker maintains a persistent cache [bokehjs/src/compiler/linker.ts:480-550]() to avoid recompiling unchanged modules:

```typescript
type CacheEntry = {
  module: {
    file: Path
    base_path: Path
    canonical?: string
    id: number | string
    hash: string
    type: ModuleType
    dependency_map: [string, number][]
    dependency_paths: [string, Path][]
    externals: string[]
    shims: string[]
  }
  code: ModuleCode
}

type Cache = {
  version: number
  artifacts: CacheEntry[]
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:480-550]()

### Cache Operations

**Loading cache** [bokehjs/src/compiler/linker.ts:480-520]():
1. Read cache file as JSON
2. Verify cache version matches current version
3. Reconstruct `ModuleInfo` objects
4. Rebuild inter-module references

**Storing cache** [bokehjs/src/compiler/linker.ts:522-550]():
1. Serialize all `ModuleArtifact` objects
2. Convert maps to arrays for JSON serialization
3. Write to cache file

**Cache invalidation:**
- Content hash comparison for each module
- Dependency changes (different module IDs)
- Cache version mismatch

**Sources:** [bokehjs/src/compiler/linker.ts:480-550]()

### Content Hashing

Each module's content is hashed [bokehjs/src/compiler/linker.ts:22]():

```typescript
const cache_version = 4
```

The cache version is incremented when the cache format changes, forcing a full rebuild. Individual modules use content hashing to detect changes:

```typescript
hash: string  // SHA-256 hash of source code
changed: boolean  // True if hash differs from cache
```

**Sources:** [bokehjs/src/compiler/linker.ts:22]()

---

## Output Formats

### Multiple Bundle Variants

The build task generates multiple output formats [bokehjs/make/tasks/scripts.ts:140-163]():

| Variant | Format | Minified | File Pattern |
|---------|--------|----------|--------------|
| CommonJS | UMD | No | `bokeh.js` |
| CommonJS | UMD | Yes | `bokeh.min.js` |
| ES Module | ESM | No | `bokeh.esm.js` |
| ES Module | ESM | Yes | `bokeh.esm.min.js` |

Each package (bokeh, bokeh-gl, bokeh-api, bokeh-widgets, bokeh-tables, bokeh-mathjax) is built in all four variants.

**Sources:** [bokehjs/make/tasks/scripts.ts:140-163]()

### Artifact Writing

The `Artifact` class [bokehjs/src/compiler/linker.ts:203-228]() handles writing bundles to disk:

```typescript
write(path: string): void {
  const dir = dirname(path)
  const name = basename(path, ".js")
  write(path, this.full_source(`${name}.js.map`))
  if (this.sourcemap != null) {
    write(join(dir, `${name}.js.map`), JSON.stringify(this.sourcemap))
  }
}
```

Output includes:
- JavaScript bundle with source map comment
- Separate `.js.map` source map file
- Module alias map in bundle header

**Sources:** [bokehjs/src/compiler/linker.ts:203-228]()

---

## Extension Building

### Extension Compilation

The `build` function in [bokehjs/src/compiler/build.ts:232-426]() orchestrates extension building:

```mermaid
graph TB
    ExtDir["Extension Directory<br/>bokeh.ext.json"]
    
    subgraph "Setup"
        CheckPackage["Check package.json"]
        CheckTSConfig["Check/load tsconfig.json"]
        NPMInstall["npm install if needed<br/>build.ts:276-284"]
    end
    
    subgraph "Style Compilation"
        CollectStyles["Collect .less/.css<br/>from styles/"]
        CompileStyles["compile_styles()<br/>styles.ts:20"]
        WrapCSS["wrap_css_modules()<br/>styles.ts:39"]
    end
    
    subgraph "TypeScript Compilation"
        CompileTS["compile_files()<br/>compiler.ts:118"]
        Transform["Apply transformers<br/>insert_class_name, etc."]
    end
    
    subgraph "Linking"
        CreateLinker["new Linker({<br/>entries: [dist/lib/index.js],<br/>plugin: true<br/>})"]
        LinkModules["linker.link()"]
        AssemblePlugin["Assemble plugin bundle"]
    end
    
    Output["dist/extension.js"]
    
    ExtDir --> CheckPackage
    CheckPackage --> CheckTSConfig
    CheckTSConfig --> NPMInstall
    
    NPMInstall --> CollectStyles
    CollectStyles --> CompileStyles
    CompileStyles --> WrapCSS
    
    WrapCSS --> CompileTS
    CompileTS --> Transform
    
    Transform --> CreateLinker
    CreateLinker --> LinkModules
    LinkModules --> AssemblePlugin
    
    AssemblePlugin --> Output
```

**Key differences for extensions:**
- `plugin: true` in linker config uses hash-based module IDs
- `excluded: (dep) => dep.startsWith("@bokehjs/")` excludes BokehJS core
- Extensions reference the main bundle as a base

**Sources:** [bokehjs/src/compiler/build.ts:232-426]()

### Extension Module Resolution

Extensions can import from BokehJS core [bokehjs/src/compiler/build.ts:311-317]():

```typescript
const preconfigure: ts.CompilerOptions = {
  paths: {
    "@bokehjs/*": [
      join(bokehjs_dir, "js/lib/*"),
    ],
  },
}
```

The TypeScript compiler resolves `@bokehjs/*` imports, but the linker marks them as external, generating `require("@bokehjs/...")` calls that are satisfied by the main bundle at runtime.

**Sources:** [bokehjs/src/compiler/build.ts:311-317]()

---

## Summary

The compilation and linking system transforms TypeScript source code through a multi-stage pipeline:

1. **TypeScript compilation** with custom compiler host and AST transformers
2. **Module resolution** across multiple base directories with fallback strategies
3. **Dependency graph construction** with cycle detection
4. **Bundle assembly** with preludes, postludes, and multiple output formats
5. **Minification** with Terser and source map generation
6. **Caching** based on content hashing for incremental builds

The `Linker` class [bokehjs/src/compiler/linker.ts:249-906]() is the central orchestrator, coordinating all phases and maintaining the module graph. The system supports both main bundles (for the core library) and plugin bundles (for extensions), with different assembly strategies optimized for each use case.

**Sources:** [bokehjs/src/compiler/compiler.ts:1-203](), [bokehjs/src/compiler/linker.ts:1-906](), [bokehjs/src/compiler/transforms.ts:1-524](), [bokehjs/make/tasks/scripts.ts:1-173](), [bokehjs/src/compiler/build.ts:1-426]()

---

