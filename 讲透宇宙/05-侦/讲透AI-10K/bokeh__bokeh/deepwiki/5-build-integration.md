<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 5 Build Integration · fetched 2026-11-19 -->

# Build Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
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
- [setup.py](setup.py)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



This page explains how Python packaging integrates with the BokehJS build system and how the extension compiler enables third-party developers to create custom Bokeh extensions. For details on the BokehJS build system itself, see [Build System](#2.1). For Python packaging mechanics, see [Python Packaging](#5.1). For extension development workflows, see [Extension System](#5.2).

## Purpose and Scope

Build Integration bridges the Python and JavaScript halves of Bokeh by ensuring that:
1. **Python distributions contain compiled BokehJS artifacts** - JavaScript bundles, type definitions, and the compiler are packaged with Python wheels and sdists
2. **Extensions can be compiled** - Third-party developers can use the `bokeh` CLI to initialize and build custom extensions that integrate with Bokeh's type system and build pipeline

This integration ensures that installing Bokeh via `pip install bokeh` or `conda install bokeh` provides a complete, working system without requiring separate NPM installation or manual JavaScript builds.

---

## Python Packaging Integration

### Overview

The Python packaging system uses setuptools with custom build commands to trigger BokehJS compilation and include the resulting artifacts in distributions.

```mermaid
graph TB
    subgraph "User Actions"
        PipInstall["pip install -e .<br/>pip install .<br/>python -m build"]
        CondaBuild["conda build"]
    end
    
    subgraph "setuptools Entry Points"
        SetupPy["setup.py<br/>cmdclass"]
        Build["Build command<br/>Line 159-163"]
        EditableWheel["EditableWheel command<br/>Line 165-169"]
        Sdist["Sdist command<br/>Line 171-175"]
    end
    
    subgraph "Build Orchestration"
        CheckTags["check_tags()<br/>Line 124-131"]
        BuildOrInstall["build_or_install_bokehjs()<br/>Line 109-122"]
        ActionEnv["BOKEHJS_ACTION env var<br/>build | install"]
    end
    
    subgraph "BokehJS Build"
        BuildJS["build_js()<br/>Line 48-78<br/>node make build"]
        InstallJS["install_js()<br/>Line 80-107"]
        SubProc["subprocess.run<br/>bokehjs/"]
    end
    
    subgraph "File System"
        BUILD_JS["bokehjs/build/js/<br/>bokeh*.js bundles"]
        BUILD_TSLIB["bokehjs/node_modules/<br/>typescript/lib/*.d.ts"]
        PKG_STATIC["src/bokeh/server/static/<br/>js/ and lib/"]
    end
    
    PipInstall --> SetupPy
    CondaBuild --> SetupPy
    
    SetupPy --> Build
    SetupPy --> EditableWheel
    SetupPy --> Sdist
    
    Build --> CheckTags
    EditableWheel --> CheckTags
    Sdist --> CheckTags
    
    CheckTags --> BuildOrInstall
    BuildOrInstall --> ActionEnv
    
    ActionEnv -->|"action=build"| BuildJS
    ActionEnv -->|"action=install"| InstallJS
    
    BuildJS --> SubProc
    SubProc --> BUILD_JS
    BuildJS --> InstallJS
    
    InstallJS --> BUILD_JS
    InstallJS --> BUILD_TSLIB
    InstallJS --> PKG_STATIC
```

**Diagram: Python Packaging Build Flow**

**Sources:**
- [setup.py:1-177]()
- [MANIFEST.in:1-30]()

### Custom Build Commands

The [setup.py:159-177]() file registers three custom setuptools commands that ensure BokehJS is built before packaging:

| Command | Triggered By | Purpose |
|---------|-------------|---------|
| `Build` | `pip install .` | Standard installation |
| `EditableWheel` | `pip install -e .` | Development installation |
| `Sdist` | `python -m build --sdist` | Source distribution |

Each command:
1. Calls `check_tags()` to verify the git repository has full tag history (required for version computation)
2. Calls `build_or_install_bokehjs()` to compile JavaScript
3. Executes the parent setuptools command

### Build Action Environment Variable

The `build_or_install_bokehjs()` function [setup.py:109-122]() checks the `BOKEHJS_ACTION` environment variable to determine behavior:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `"build"` | Runs `node make build` in `bokehjs/` | Normal builds, CI |
| `"install"` | Copies pre-built artifacts from `bokehjs/build/` | Faster iteration when JS unchanged |
| (packaged) | Uses artifacts from `src/bokeh/server/static/` | Installed packages (detected via `PKG-INFO` file) |

**Sources:**
- [setup.py:109-122]()
- [setup.py:48-78]() (build_js function)
- [setup.py:80-107]() (install_js function)

### File Layout

```mermaid
graph TB
    subgraph "Source Tree"
        BokehJSBuild["bokehjs/build/js/<br/>• bokeh.js, bokeh.min.js<br/>• bokeh-*.js bundles<br/>• lib/**/*.d.ts<br/>• compiler.js"]
        BokehJSNodeModules["bokehjs/node_modules/<br/>typescript/lib/<br/>• lib.d.ts<br/>• lib.*.d.ts"]
    end
    
    subgraph "Python Package Tree"
        PkgStatic["src/bokeh/server/static/"]
        PkgJS["src/bokeh/server/static/js/<br/>Copied from build/js/"]
        PkgTSLib["src/bokeh/server/static/lib/<br/>Copied from node_modules/"]
    end
    
    subgraph "Distribution Artifacts"
        Wheel["wheel (.whl)<br/>bokeh-*.whl"]
        Sdist["source dist (.tar.gz)<br/>bokeh-*.tar.gz"]
    end
    
    BokehJSBuild -->|"copytree()"| PkgJS
    BokehJSNodeModules -->|"copy() .d.ts files"| PkgTSLib
    
    PkgJS --> PkgStatic
    PkgTSLib --> PkgStatic
    
    PkgStatic -->|"MANIFEST.in"| Wheel
    PkgStatic -->|"MANIFEST.in"| Sdist
```

**Diagram: File Layout and Copying**

The [setup.py:80-107]() `install_js()` function copies built artifacts into the Python package structure:
- `bokehjs/build/js/` → `src/bokeh/server/static/js/`
- `bokehjs/node_modules/typescript/lib/lib.*.d.ts` → `src/bokeh/server/static/lib/`

**Sources:**
- [setup.py:37-46]() (path constants)
- [setup.py:80-107]() (install_js function)
- [MANIFEST.in:1-30]()

### MANIFEST.in Configuration

The [MANIFEST.in:1-30]() file specifies which files are included in source distributions:

| Pattern | Purpose |
|---------|---------|
| `include src/bokeh/server/static/js/bokeh*.js` | Include all bundles (normal and minified) |
| `exclude src/bokeh/server/static/js/bokeh*.esm.js` | Exclude ESM bundles (not yet released) |
| `include src/bokeh/server/static/js/compiler.js` | Include extension compiler |
| `recursive-include src/bokeh/server/static/js/lib *.d.ts` | Include BokehJS type definitions |
| `recursive-include src/bokeh/server/static/lib *.d.ts` | Include TypeScript library definitions |

**Sources:**
- [MANIFEST.in:1-30]()

---

## Extension System Architecture

### Overview

The extension system allows third-party developers to create custom Bokeh models (glyphs, widgets, layouts) with TypeScript/JavaScript implementations. The `bokeh` CLI provides `init` and `build` commands that use the same compiler infrastructure as the core BokehJS build.

```mermaid
graph TB
    subgraph "Developer Workflow"
        BokehInit["bokeh init<br/>my_extension/"]
        EditCode["Edit TypeScript<br/>index.ts, models/"]
        BokehBuild["bokeh build<br/>my_extension/"]
    end
    
    subgraph "Extension Directory Structure"
        BokehExtJSON["bokeh.ext.json<br/>Extension marker"]
        PackageJSON["package.json<br/>NPM dependencies"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        IndexTS["index.ts<br/>Entry point"]
        DistDir["dist/<br/>Compiled output"]
    end
    
    subgraph "Compiler Entry Point"
        CompilerMain["src/compiler/main.ts<br/>Line 1-85"]
        InitCmd["init() function<br/>build.ts:123-224"]
        BuildCmd["build() function<br/>build.ts:232-451"]
    end
    
    subgraph "Build Pipeline"
        CompileTS["compile_typescript()<br/>compile.ts:20-58"]
        Linker["Linker<br/>linker.ts:249-550"]
        Transforms["AST Transforms<br/>transforms.ts"]
        Bundle["Bundle Assembly<br/>preludes + modules"]
    end
    
    subgraph "Output Artifacts"
        DistJS["dist/index.js<br/>Bundle"]
        DistDTS["dist/**/*.d.ts<br/>Type definitions"]
        DistCSS["dist/**/*.css<br/>Styles"]
    end
    
    BokehInit --> CompilerMain
    CompilerMain --> InitCmd
    
    InitCmd --> BokehExtJSON
    InitCmd --> PackageJSON
    InitCmd --> TSConfig
    InitCmd --> IndexTS
    
    EditCode --> BokehBuild
    BokehBuild --> CompilerMain
    CompilerMain --> BuildCmd
    
    BuildCmd --> CompileTS
    CompileTS --> Transforms
    Transforms --> Linker
    Linker --> Bundle
    
    Bundle --> DistJS
    CompileTS --> DistDTS
    BuildCmd --> DistCSS
```

**Diagram: Extension System Flow**

**Sources:**
- [bokehjs/src/compiler/main.ts:1-85]()
- [bokehjs/src/compiler/build.ts:123-451]()

### Extension Marker: bokeh.ext.json

An extension directory is identified by the presence of [bokehjs/src/compiler/build.ts:141]() `bokeh.ext.json`. This empty JSON file signals to the compiler that the directory should be treated as a Bokeh extension.

The `init` command creates this file automatically [bokehjs/src/compiler/build.ts:151-152]().

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()

### Init Command

The `init` command [bokehjs/src/compiler/build.ts:123-224]() scaffolds a new extension:

```mermaid
graph LR
    subgraph "Interactive Prompts"
        AskPackage["Create package.json?"]
        AskName["Extension name?"]
        AskVersion["Version?"]
        AskDesc["Description?"]
        AskTSConfig["Create tsconfig.json?"]
    end
    
    subgraph "Generated Files"
        GenBokehExt["bokeh.ext.json<br/>{}"]
        GenPackage["package.json<br/>@bokeh/bokehjs dependency"]
        GenTSConfig["tsconfig.json<br/>From tsconfig.ext.json"]
        GenIndex["index.ts<br/>export {}"]
    end
    
    AskPackage -->|Yes| AskName
    AskName --> AskVersion
    AskVersion --> AskDesc
    AskDesc --> GenPackage
    
    AskTSConfig -->|Yes| GenTSConfig
    
    GenBokehExt
    GenIndex
```

**Diagram: init Command Flow**

Key features:
- **Interactive mode** (`--interactive`): Prompts for package.json fields
- **Non-interactive mode**: Creates minimal scaffolding with defaults
- **BokehJS dependency**: Adds `@bokeh/bokehjs` with version matching current Bokeh
- **TypeScript configuration**: Uses embedded [bokehjs/src/compiler/tsconfig.ext.json:1-29]()

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()
- [bokehjs/src/compiler/tsconfig.ext.json:1-29]()

### Build Command

The `build` command [bokehjs/src/compiler/build.ts:232-451]() compiles an extension:

```mermaid
graph TB
    subgraph "Pre-Build Checks"
        CheckExtMarker["Check bokeh.ext.json exists<br/>Line 242-247"]
        LoadMetadata["Load .bokeh metadata<br/>Line 249-260"]
        CheckNPMInstall["Check package.json changed<br/>Line 271-285"]
    end
    
    subgraph "TypeScript Compilation"
        LoadTSConfig["Load tsconfig.json<br/>Or use embedded default"]
        CompileStyles["Compile LESS to CSS<br/>styles/ → dist/css/"]
        WrapCSS["Wrap CSS as JS modules<br/>dist/css/ → dist/lib/"]
        CompileTS["compile_typescript()<br/>*.ts → *.js + *.d.ts"]
        Transforms["Apply transforms:<br/>• insert_class_name<br/>• relativize_modules"]
    end
    
    subgraph "Linking & Bundling"
        CreateLinker["new Linker({<br/>  entries: [dist/lib/index.js]<br/>  bases: [dist/lib, node_modules]<br/>})"]
        LoadCache["Load .bokeh cache"]
        LinkModules["linker.link()<br/>Resolve dependencies"]
        Minify["Terser minification"]
        Assemble["Bundle.assemble()<br/>+ prelude/postlude"]
    end
    
    subgraph "Output"
        WriteBundle["Write dist/index.js"]
        WriteMetadata["Update .bokeh metadata<br/>Store signatures"]
    end
    
    CheckExtMarker --> LoadMetadata
    LoadMetadata --> CheckNPMInstall
    CheckNPMInstall -->|Changed| NPMInstall["npm install"]
    
    NPMInstall --> LoadTSConfig
    CheckNPMInstall -->|Unchanged| LoadTSConfig
    
    LoadTSConfig --> CompileStyles
    CompileStyles --> WrapCSS
    WrapCSS --> CompileTS
    CompileTS --> Transforms
    
    Transforms --> CreateLinker
    CreateLinker --> LoadCache
    LoadCache --> LinkModules
    LinkModules --> Minify
    Minify --> Assemble
    
    Assemble --> WriteBundle
    WriteBundle --> WriteMetadata
```

**Diagram: build Command Detailed Flow**

**Sources:**
- [bokehjs/src/compiler/build.ts:232-451]()
- [bokehjs/src/compiler/compile.ts:20-124]()

### TypeScript Compilation for Extensions

The [bokehjs/src/compiler/compile.ts:20-58]() `compile_typescript()` function handles extension compilation:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `module` | `ts.ModuleKind.CommonJS` | Output CommonJS modules for bundling |
| `target` | `ts.ScriptTarget.ES2020` | Target modern JavaScript |
| `paths` | `{"*": ["bokehjs_dir/js/lib/*"]}` | Resolve `@bokehjs/*` imports |

The function:
1. Creates a patched tsconfig using [bokehjs/src/compiler/tsconfig.ext.json:1-29]()
2. Resolves TypeScript library path (either from extension's node_modules or Bokeh's static files)
3. Creates a custom compiler host that provides inputs as in-memory strings
4. Applies default transformers [bokehjs/src/compiler/compiler.ts:85-116]():
   - `insert_class_name`: Adds static `__name__` property to classes
   - `relativize_modules`: Converts absolute imports to relative paths

**Sources:**
- [bokehjs/src/compiler/compile.ts:20-58]()
- [bokehjs/src/compiler/compiler.ts:55-83]() (compiler_host)
- [bokehjs/src/compiler/compiler.ts:85-116]() (default_transformers)

### Linker Integration

Extensions use the same [bokehjs/src/compiler/linker.ts:249-550]() `Linker` class as core BokehJS:

```typescript
// From build.ts:395-406
const linker = new Linker({
  entries: [join(lib_dir, "index.js")],
  bases: [lib_dir, join(base_dir, "node_modules")],
  cache: join(dist_dir, ".bokeh", "linker.json"),
  target: "ES2020",
  es_modules: false,
  minify: true,
  plugin: true,  // Extensions are plugins
  detect_cycles: true,
})
```

Key differences from core build:
- **`plugin: true`**: Uses sparse module IDs (hashes) instead of dense integers [bokehjs/src/compiler/linker.ts:350-354]()
- **Custom preludes**: Uses `plugin_prelude()` and `plugin_postlude()` [bokehjs/src/compiler/prelude.ts]()
- **External dependencies**: Extensions can depend on external NPM packages

**Sources:**
- [bokehjs/src/compiler/build.ts:395-406]()
- [bokehjs/src/compiler/linker.ts:249-318]() (Linker constructor)
- [bokehjs/src/compiler/linker.ts:328-478]() (link method)

### Caching and Incremental Builds

The [bokehjs/src/compiler/build.ts:249-260]() metadata system tracks file signatures to enable incremental builds:

```typescript
type Metadata = {
  bokeh_version?: string
  signatures: {[key: string]: string | undefined}
}
```

Functions:
- `is_up_to_date()` [bokehjs/src/compiler/build.ts:90-103](): Compares file hash against stored signature
- `needs_install()` [bokehjs/src/compiler/build.ts:105-115](): Determines if `npm install` is required

The linker has its own cache [bokehjs/src/compiler/linker.ts:480-550]() that stores compiled module artifacts, dramatically speeding up rebuilds when only a few files change.

**Sources:**
- [bokehjs/src/compiler/build.ts:85-115]() (metadata functions)
- [bokehjs/src/compiler/linker.ts:480-520]() (load_cache)
- [bokehjs/src/compiler/linker.ts:522-550]() (store_cache)

### Extension Module Resolution

Extensions resolve imports using a multi-base module resolution system [bokehjs/src/compiler/linker.ts:554-709]():

1. **Local base**: `dist/lib/` (compiled extension code)
2. **Node modules base**: `node_modules/` (external dependencies)

The resolution algorithm:
1. Try exact file match
2. Try with `.js` extension
3. Try `index.js` in directory
4. Check package.json `exports` map [bokehjs/src/compiler/linker.ts:563-573]()
5. Check package.json `main` field [bokehjs/src/compiler/linker.ts:575-600]()

**Sources:**
- [bokehjs/src/compiler/linker.ts:554-709]() (module resolution methods)

---

## Integration with Python Side

### Python Loading of Extensions

When a Python script uses a custom extension:

```python
from my_extension import MyCustomModel
```

Bokeh's model loading system:
1. Imports the Python class (which inherits from `bokeh.model.Model`)
2. Registers the model in the document's `_all_models` registry
3. Includes the compiled JavaScript bundle via `<script>` tag when rendering

The JavaScript bundle location is specified in the Python model's `__javascript__` class attribute.

**Sources:**
- [setup.py:1-177]() (packaging integration)

### Version Coordination

The [bokehjs/package.json:1-69]() version field must be synchronized with Python's version. The release process:
1. Updates version in `bokehjs/package.json` [bokehjs/package.json:3]()
2. BokehJS build stamps version into [bokehjs/src/lib/version.ts]() via [bokehjs/make/tasks/scripts.ts:22-27]()
3. Python packaging reads version from [src/bokeh/_version.py]()
4. CI verifies version consistency

**Sources:**
- [bokehjs/package.json:1-69]()
- [bokehjs/make/tasks/scripts.ts:22-27]() (version stamping)

---

## Summary

The build integration system provides:

1. **Seamless Python-JavaScript integration**: Custom setuptools commands ensure JavaScript is always built before packaging
2. **Complete distributions**: MANIFEST.in ensures wheels and sdists contain all necessary JavaScript artifacts
3. **Extension ecosystem**: The `bokeh init` and `bokeh build` commands enable third-party developers to create custom Bokeh components
4. **Incremental compilation**: Caching systems in both the linker and build command minimize rebuild times

This architecture allows Bokeh to maintain a single source of truth in the TypeScript codebase while distributing JavaScript in a Python-friendly way.

---

