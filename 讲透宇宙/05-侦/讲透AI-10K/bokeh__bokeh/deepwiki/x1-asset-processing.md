<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page Asset Processing · fetched 2026-11-19 -->

# Asset Processing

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
- [bokehjs/src/less/logo.less](bokehjs/src/less/logo.less)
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

This document describes how non-TypeScript assets—LESS stylesheets, GLSL shaders, and Nearley grammars—are compiled and integrated into the BokehJS build system. These assets are processed into JavaScript modules that can be imported by the TypeScript codebase.

For information about TypeScript compilation and module linking, see [Compilation and Linking](#2.1.1). For the overall build system architecture, see [Build System](#2.1).

---

## Asset Types Overview

BokehJS processes three categories of non-TypeScript assets during the build:

| Asset Type | Source Extensions | Output Format | Purpose |
|------------|------------------|---------------|----------|
| Stylesheets | `.less`, `.css` | JavaScript modules with CSS strings | UI styling and class name exports |
| GLSL Shaders | `.vert`, `.frag` | JavaScript modules with shader strings | WebGL rendering programs |
| Grammars | `.ne` | JavaScript modules with parser logic | Expression parsing (Nearley) |

Each asset type undergoes a specific compilation or wrapping process before being integrated into the module graph.

**Sources:**
- [bokehjs/make/tasks/scripts.ts:29-80]()
- [bokehjs/src/compiler/styles.ts:9-91]()

---

## LESS/CSS Compilation Pipeline

### Collection and Compilation

The style compilation process begins with `collect_styles`, which scans the styles directory for `.less` and `.css` files, excluding files that start with underscore (partial/mixin files).

```mermaid
graph TB
    ScanDir["scan(styles_dir, ['.less', '.css'])"]
    Filter["Filter: exclude files starting with '_'"]
    CompileEach["For each style file"]
    LessRender["lesscss.render(style, {filename, compress})"]
    WriteCSS["write(dst, css)"]
    
    ScanDir --> Filter
    Filter --> CompileEach
    CompileEach --> LessRender
    LessRender --> WriteCSS
    
    style CompileEach fill:#f9f9f9
    style LessRender fill:#f9f9f9
```

The `compile_styles` function processes each stylesheet:
1. Reads the source file content
2. Invokes `lesscss.render()` with the filename context
3. Writes the compiled CSS to the output directory
4. Reports compilation errors if any occur

**Sources:**
- [bokehjs/src/compiler/styles.ts:9-37]()

### CSS Module Wrapping

After compilation, CSS files are wrapped into JavaScript and TypeScript modules through `wrap_css_modules`. This process extracts CSS class names and generates importable module exports.

```mermaid
graph LR
    subgraph "Input"
        CSS["Compiled CSS file<br/>build/css/*.css"]
    end
    
    subgraph "Processing"
        Parse["CSS.parse(css_in)"]
        Extract["Extract .bk-* classes"]
        Generate["Generate exports"]
    end
    
    subgraph "Outputs"
        JS["JS module<br/>lib/*.css.js"]
        DTS["Type definitions<br/>lib/*.css.d.ts"]
        DTSInt["Internal types<br/>dts/*.css.d.ts"]
    end
    
    CSS --> Parse
    Parse --> Extract
    Extract --> Generate
    Generate --> JS
    Generate --> DTS
    Generate --> DTSInt
```

The wrapping process:
1. Parses CSS using the `css` package to generate an AST
2. Traverses rule selectors to find class names matching `.bk-*` pattern
3. Generates JavaScript exports for each class (e.g., `export const my_class = "bk-my-class"`)
4. Exports the compressed CSS string as the default export
5. Creates corresponding TypeScript type definition files

**Example output for a CSS file with `.bk-toolbar` and `.bk-button` classes:**

```javascript
// styles/toolbar.css.js
export const toolbar = "bk-toolbar"
export const button = "bk-button"
export default `.bk-toolbar{...}.bk-button{...}`
```

**Sources:**
- [bokehjs/src/compiler/styles.ts:39-91]()
- [bokehjs/make/tasks/scripts.ts:29-36]()

### Build Task Integration

The `styles:compile` task orchestrates the compilation, and `scripts:styles` handles the wrapping:

```mermaid
graph TB
    StylesCompile["Task: styles:compile"]
    CollectStyles["collect_styles(less_dir)"]
    CompileStyles["compile_styles(styles, less_dir, css_dir)"]
    
    ScriptsStyles["Task: scripts:styles"]
    WrapModules["wrap_css_modules(css_dir, js_dir, dts_dir, dts_internal_dir)"]
    
    StylesCompile --> CollectStyles
    CollectStyles --> CompileStyles
    
    ScriptsStyles -.depends on.-> StylesCompile
    ScriptsStyles --> WrapModules
```

**Sources:**
- [bokehjs/make/tasks/styles.ts:5-12]()
- [bokehjs/make/tasks/scripts.ts:29-36]()

---

## GLSL Shader Processing

GLSL shader files (`.vert` for vertex shaders, `.frag` for fragment shaders) are wrapped into JavaScript modules without any compilation. The shaders are used as-is by the WebGL rendering backend.

### Wrapping Process

The `scripts:glsl` task scans for shader files and wraps them:

```mermaid
graph TB
    Scan["scan(lib_base, ['.vert', '.frag'])"]
    ReadShader["read(glsl_path)"]
    GenerateJS["Generate JS module:<br/>export default shader string"]
    GenerateDTS["Generate .d.ts:<br/>declare const shader: string"]
    WriteJS["write(js_path, js_content)"]
    WriteDTS["write(dts_path, dts_content)"]
    
    Scan --> ReadShader
    ReadShader --> GenerateJS
    ReadShader --> GenerateDTS
    GenerateJS --> WriteJS
    GenerateDTS --> WriteDTS
```

**Generated module structure:**

```javascript
// From markers.vert → markers.vert.js
const shader = `
attribute vec2 a_position;
// ... shader code ...
`;
export default shader;
```

The corresponding TypeScript definition:
```typescript
// markers.vert.d.ts
declare const shader: string;
export default shader;
```

This allows TypeScript code to import shaders as strings:
```typescript
import vertex_shader from "./shaders/markers.vert"
import fragment_shader from "./shaders/markers.frag"
```

**Sources:**
- [bokehjs/make/tasks/scripts.ts:59-80]()

---

## Nearley Grammar Compilation

Nearley grammars (`.ne` files) define parsing rules for expression languages. These are compiled using the `nearleyc` command-line tool into JavaScript parser modules.

### Grammar Compilation Flow

```mermaid
graph LR
    subgraph "Input"
        Grammar[".ne grammar file<br/>src/grammar/*.ne"]
    end
    
    subgraph "Compilation"
        Nearleyc["npx nearleyc<br/>External tool"]
        SpawnSync["cp.spawnSync()"]
    end
    
    subgraph "Output"
        Parser["Parser module<br/>lib/*.js"]
    end
    
    Grammar --> SpawnSync
    SpawnSync --> Nearleyc
    Nearleyc --> Parser
```

The `scripts:grammar` task:
1. Scans for `.ne` files in the grammar source directory
2. For each grammar file, creates an output path in the build directory
3. Executes `npx nearleyc` via `child_process.spawnSync`
4. Checks the exit status and reports errors if compilation fails

**Platform handling:** The task explicitly handles Windows platform by using `npx.cmd` instead of `npx`.

**Sources:**
- [bokehjs/make/tasks/scripts.ts:38-57]()

---

## Build Pipeline Integration

All asset processing tasks are dependencies of the main compilation pipeline:

```mermaid
graph TB
    ScriptsCompile["Task: scripts:compile"]
    
    ScriptsStyles["scripts:styles<br/>(CSS wrapping)"]
    ScriptsGLSL["scripts:glsl<br/>(Shader wrapping)"]
    ScriptsGrammar["scripts:grammar<br/>(Grammar compilation)"]
    
    StylesCompile["styles:compile<br/>(LESS → CSS)"]
    
    TSCompile["TypeScript Compilation"]
    
    StylesCompile --> ScriptsStyles
    
    ScriptsStyles --> ScriptsCompile
    ScriptsGLSL --> ScriptsCompile
    ScriptsGrammar --> ScriptsCompile
    
    ScriptsCompile --> TSCompile
    
    TSCompile --> Bundle["scripts:bundle<br/>Module linking"]
```

### Execution Order

1. **LESS/CSS Compilation** (`styles:compile`) runs independently to generate CSS files
2. **Asset Processing Tasks** run in parallel as dependencies of `scripts:compile`:
   - `scripts:styles` wraps compiled CSS into modules
   - `scripts:glsl` wraps GLSL shaders into modules  
   - `scripts:grammar` compiles Nearley grammars
3. **TypeScript Compilation** runs after asset processing, as TypeScript code imports these generated modules
4. **Module Linking** bundles everything together

**Sources:**
- [bokehjs/make/tasks/scripts.ts:82-84]()

---

## File Locations and Naming

### Input Locations

| Asset Type | Source Directory | File Pattern |
|------------|-----------------|--------------|
| LESS/CSS | `bokehjs/src/less/` | `*.less`, `*.css` (excluding `_*.less`) |
| GLSL | `bokehjs/src/lib/**` | `*.vert`, `*.frag` |
| Nearley | `bokehjs/src/grammar/` | `*.ne` |

### Output Locations

| Asset Type | JavaScript Output | Type Definitions |
|------------|------------------|------------------|
| LESS/CSS | `bokehjs/build/js/lib/**/*.css.js` | `bokehjs/build/js/lib/**/*.css.d.ts` |
| GLSL | `bokehjs/build/js/lib/**/*.vert.js`, `*.frag.js` | `bokehjs/build/js/lib/**/*.vert.d.ts`, `*.frag.d.ts` |
| Nearley | `bokehjs/build/js/lib/**/*.js` | N/A (generated by nearleyc) |

**Sources:**
- [bokehjs/make/paths.ts:23-31]()
- [bokehjs/make/tasks/scripts.ts:29-80]()

---

## Extension System Support

The asset processing pipeline is also used when building Bokeh extensions via the compiler's `build` command. The same compilation functions are reused:

```mermaid
graph TB
    ExtBuild["Extension Build<br/>bokeh build"]
    
    CollectExt["collect_styles(styles_dir)"]
    CompileExt["compile_styles()"]
    WrapExt["wrap_css_modules()"]
    
    CompileTS["compile_typescript()"]
    LinkMods["Linker.link()"]
    
    ExtBuild --> CollectExt
    CollectExt --> CompileExt
    CompileExt --> WrapExt
    WrapExt --> CompileTS
    CompileTS --> LinkMods
```

Extensions follow the same directory structure:
- `styles/*.less` → compiled to CSS → wrapped as modules
- GLSL and Nearley assets are handled if present in the extension source

**Sources:**
- [bokehjs/src/compiler/build.ts:343-353]()

---

## Error Handling and Reporting

Each asset processing stage includes error handling:

### LESS Compilation Errors

```typescript
try {
  const {css} = await lesscss.render(style, {filename: path})
  // write output
} catch (error) {
  success = false
  console.log(`${chalk.red("\u2717")} failed to compile ${chalk.magenta(path)}:`)
  console.log(`${error}`)
}
```

Compilation continues even if individual files fail, with all errors reported at the end.

### Grammar Compilation Errors

```typescript
const {status, stdout, stderr} = cp.spawnSync(`${npx} nearleyc ...`)
if (status !== 0) {
  console.error(stdout)
  console.error(stderr)
  throw new BuildError("pack", `failed to run '${npx} nearleyc'`)
}
```

Grammar compilation fails fast—if `nearleyc` exits with non-zero status, the build stops immediately.

**Sources:**
- [bokehjs/src/compiler/styles.ts:24-34]()
- [bokehjs/make/tasks/scripts.ts:42-47]()

---

