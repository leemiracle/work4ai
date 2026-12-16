<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 5 Project Configuration · fetched 2026-11-17 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docson/build-schema.json](docs/docson/build-schema.json)

</details>



This document describes the ReScript project configuration system, which is defined in the `rescript.json` file (previously known as `bsconfig.json`). This configuration file controls how the ReScript compiler and build system process your project, including source file locations, output formats, compiler options, and integration with other tools.

For information about the build system architecture that uses this configuration, see [Build System Architecture](#2.2).

## Configuration Overview

The ReScript configuration system uses a JSON schema to define valid configuration options. The schema is defined in [docs/docson/build-schema.json]() and enforces the structure and valid values for all configuration options.

```mermaid
graph TD
    A["rescript.json"] --> B["ReScript Build System"]
    B --> C["rewatch"]
    B --> D["legacy bsb/ninja"]
    C --> E["bsc.exe"]
    D --> E
    E --> F["JavaScript Output"]
    E --> G["TypeScript Definitions"]
    
    A --> H["Configuration Options"]
    H --> I["sources"]
    H --> J["package-specs"]
    H --> K["jsx"]
    H --> L["bs-dependencies"]
    H --> M["warnings"]
    H --> N["bsc-flags"]
    H --> O["ppx-flags"]
```

Sources: [docs/docson/build-schema.json:366-491]()

## Required Configuration Fields

The ReScript configuration requires at minimum two fields:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The name of your project |
| `sources` | string, array, or object | Source file locations |

Example of minimal configuration:

```json
{
  "name": "my-rescript-project",
  "sources": ["src"]
}
```

Sources: [docs/docson/build-schema.json:489-491]()

## Source Configuration

The `sources` field defines where ReScript should look for source files. It can be configured in several ways:

1. A single directory string: `"src"`
2. An array of directories: `["src", "test"]`
3. A complex configuration with subdirectories and file specifications

```mermaid
graph TD
    A["sources Configuration"] --> B["Simple String"]
    A --> C["Array of Strings"]
    A --> D["Complex Object"]
    
    D --> E["dir: Directory path"]
    D --> F["files: File specifications"]
    D --> G["subdirs: Subdirectory handling"]
    D --> H["public: Module visibility"]
    
    F --> I["Explicit file list"]
    F --> J["Regex pattern matching"]
    
    G --> K["Boolean (true = all subdirs)"]
    G --> L["Nested sources configuration"]
```

Sources: [docs/docson/build-schema.json:158-292]()

### Complex Source Configuration Example

For more complex projects, you can specify detailed source configurations:

```json
{
  "sources": [
    {
      "dir": "src",
      "subdirs": true,
      "public": ["ModuleA", "ModuleB"]
    },
    {
      "dir": "test",
      "type": "dev",
      "files": {
        "slow-re": ".*_test\\.res",
        "excludes": ["helper.res"]
      }
    }
  ]
}
```

This configuration:
- Includes all files in `src` and its subdirectories
- Only exposes `ModuleA` and `ModuleB` as public modules
- Includes test files matching the pattern `*_test.res` in the `test` directory
- Excludes `helper.res` from the test files

Sources: [docs/docson/build-schema.json:158-276]()

## Output Configuration

The `package-specs` field controls how ReScript generates JavaScript output files.

### Module Format

ReScript supports multiple JavaScript module formats:

| Format | Description |
|--------|-------------|
| `commonjs` | Default format, compatible with Node.js |
| `esmodule` | ES6 modules with import/export syntax |
| `es6` | Deprecated, use `esmodule` instead |
| `es6-global` | Deprecated, use `esmodule` instead |

Sources: [docs/docson/build-schema.json:4-7]()

### Output Location and File Extensions

You can configure where output files are generated and what extensions they use:

```json
{
  "package-specs": {
    "module": "esmodule",
    "in-source": true,
    "suffix": ".mjs"
  }
}
```

This configuration:
- Generates ES modules
- Places output files alongside source files (`in-source: true`)
- Uses `.mjs` file extension for output files

You can also specify multiple output configurations:

```json
{
  "package-specs": [
    {
      "module": "commonjs",
      "in-source": false
    },
    {
      "module": "esmodule",
      "in-source": true,
      "suffix": ".mjs"
    }
  ]
}
```

Sources: [docs/docson/build-schema.json:12-36](), [docs/docson/build-schema.json:50-62]()

## Dependencies

ReScript projects can depend on other ReScript packages using the `bs-dependencies` field:

```json
{
  "bs-dependencies": [
    "@rescript/core",
    "@rescript/react",
    "rescript-webapi"
  ]
}
```

For development-only dependencies, use `bs-dev-dependencies`:

```json
{
  "bs-dev-dependencies": [
    "@glennsl/bs-jest"
  ]
}
```

Sources: [docs/docson/build-schema.json:394-400]()

## JSX Configuration

ReScript supports JSX syntax for React and other frameworks. Configure JSX processing with the `jsx` field:

```mermaid
graph TD
    A["jsx Configuration"] --> B["version: 4"]
    A --> C["module: React module name"]
    A --> D["preserve: Boolean"]
    
    C --> E["react (default)"]
    C --> F["custom module name"]
    
    D --> G["true: Keep JSX in output"]
    D --> H["false: Transform to function calls"]
```

Example configuration:

```json
{
  "jsx": {
    "version": 4,
    "module": "react"
  }
}
```

For non-React JSX (since v11.1):

```json
{
  "jsx": {
    "version": 4,
    "module": "Preact"
  }
}
```

To preserve JSX in the output (for frameworks that process JSX at runtime):

```json
{
  "jsx": {
    "version": 4,
    "module": "react",
    "preserve": true
  }
}
```

Sources: [docs/docson/build-schema.json:302-320]()

## Compiler Options

### Warning Configuration

Control compiler warnings with the `warnings` field:

```json
{
  "warnings": {
    "number": "+a-4-9-20-41-50-102",
    "error": true
  }
}
```

This configuration:
- Enables all warnings (`+a`)
- Disables specific warnings (`-4-9-20-41-50-102`)
- Treats warnings as errors (`error: true`)

Sources: [docs/docson/build-schema.json:428-449]()

### Compiler Flags

Pass additional flags to the ReScript compiler with the `bsc-flags` field:

```json
{
  "bsc-flags": ["-open Belt", "-w -3-6"]
}
```

Sources: [docs/docson/build-schema.json:321-346]()

## Namespacing

The `namespace` field controls how modules are namespaced to avoid naming conflicts:

```json
{
  "namespace": true
}
```

This uses the package name as a namespace prefix for all modules.

You can also specify a custom namespace:

```json
{
  "namespace": "MyApp"
}
```

Sources: [docs/docson/build-schema.json:38-49]()

## Tool Integration

### PPX Macros

Configure PPX (PreProcessor eXtensions) with the `ppx-flags` field:

```json
{
  "ppx-flags": [
    "rescript-relay/ppx",
    ["my-custom-ppx/ppx", "--flag1", "--flag2"]
  ]
}
```

Sources: [docs/docson/build-schema.json:94-109](), [docs/docson/build-schema.json:452-457]()

### GenType

Configure [GenType](https://github.com/cristianoc/genType) for TypeScript integration:

```json
{
  "gentypeconfig": {
    "path": "gentypeconfig.json"
  }
}
```

Sources: [docs/docson/build-schema.json:293-301](), [docs/docson/build-schema.json:420-423]()

### Reanalyze

Configure the [Reanalyze](https://github.com/rescript-association/reanalyze) static analysis tool:

```json
{
  "reanalyze": {
    "analysis": ["dce", "exception"],
    "suppress": ["src/bindings"],
    "unsuppress": ["src/bindings/ImportantBinding.res"],
    "transitive": false
  }
}
```

This configuration:
- Enables dead code elimination and exception analysis
- Suppresses analysis for the `src/bindings` directory
- Re-enables analysis for a specific file
- Disables transitive dead code reporting

Sources: [docs/docson/build-schema.json:63-93](), [docs/docson/build-schema.json:480-483]()

## Editor Integration

Configure editor features with the `editor` field:

```json
{
  "editor": {
    "autocomplete": {
      "int": ["IntUtils", "IntExt"],
      "string": ["StringUtils"]
    }
  }
}
```

This extends autocompletion for specific types with values from the specified modules.

Sources: [docs/docson/build-schema.json:347-364](), [docs/docson/build-schema.json:484-487]()

## Advanced Configuration

### Uncurried Mode

Enable uncurried function calling convention (introduced in ReScript 10):

```json
{
  "uncurried": true
}
```

Sources: [docs/docson/build-schema.json:416-419]()

### External Standard Library

Use an external standard library instead of the one bundled with ReScript:

```json
{
  "external-stdlib": "@rescript/std"
}
```

Sources: [docs/docson/build-schema.json:466-469]()

### Post-Build Processing

Run commands after successful builds:

```json
{
  "js-post-build": {
    "cmd": "node ./scripts/post-process.js"
  }
}
```

Sources: [docs/docson/build-schema.json:123-130](), [docs/docson/build-schema.json:458-461]()

## Configuration Schema Evolution

The ReScript configuration schema has evolved over time, with notable changes:

1. Renamed from `bsconfig.json` to `rescript.json` (backward compatibility maintained)
2. Added support for uncurried mode in ReScript 10
3. Added support for custom JSX modules in ReScript 11.1
4. Enhanced editor integration features

The schema is defined using JSON Schema Draft-04 and includes detailed descriptions for each option.

Sources: [docs/docson/build-schema.json:1-3]()

---

