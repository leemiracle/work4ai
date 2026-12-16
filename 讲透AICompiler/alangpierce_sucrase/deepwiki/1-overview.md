<!-- source: DeepWiki mcp.deepwiki.com · repo alangpierce/sucrase · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [integrations/gulp-plugin/CHANGELOG.md](integrations/gulp-plugin/CHANGELOG.md)
- [integrations/webpack-loader/CHANGELOG.md](integrations/webpack-loader/CHANGELOG.md)
- [package.json](package.json)
- [src/Options-gen-types.ts](src/Options-gen-types.ts)
- [src/Options.ts](src/Options.ts)
- [website/package.json](website/package.json)
- [website/yarn.lock](website/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



Sucrase is a super-fast alternative to Babel for transforming modern JavaScript code. Unlike Babel, which aims to provide broad compatibility with older browsers by transforming many JavaScript features, Sucrase focuses specifically on compiling non-standard language extensions (JSX, TypeScript, and Flow) to standard JavaScript. By narrowing its scope to these transformations, Sucrase achieves significantly faster performance compared to more general-purpose transpilers.

This page provides a high-level overview of Sucrase's purpose, architecture, and functionality. For specific usage instructions and integration options, see [Installation & Usage](#1.1). For details on Sucrase's evolution, see [History & Evolution](#1.2).

## Purpose and Design Philosophy

Sucrase serves developers who are targeting modern JavaScript environments (recent browsers or Node.js versions) and prioritize build speed during development. It transforms code that browsers or Node.js can't natively run (like TypeScript or JSX) while avoiding the overhead of transforming standard JavaScript features that modern environments already support.

```mermaid
graph TD
    Source["Source Code"] --> Which{"What needs\ntransforming?"}
    Which -->|"JSX Syntax"| JSX["JSX Transform"]
    Which -->|"TypeScript Types"| TS["TypeScript Transform"]
    Which -->|"Flow Types"| Flow["Flow Transform"]
    Which -->|"ESM Imports/Exports"| Imports["Imports Transform"]
    Which -->|"Optional Chaining/etc."| ES["ES Transforms"]
    
    JSX & TS & Flow & Imports & ES --> Result["Standard JavaScript"]
```

Sources: [README.md:26-36](), [README.md:64-109]()

## Performance Comparison

One of Sucrase's key advantages is its performance. According to benchmarks, Sucrase is approximately 20x faster than Babel when transforming JavaScript code:

| Tool | Time (seconds) | Lines per second |
|------|----------------|------------------|
| Sucrase | 0.57 | 636,975 |
| swc | 1.19 | 304,526 |
| esbuild | 1.45 | 248,692 |
| TypeScript | 8.98 | 40,240 |
| Babel | 9.18 | 39,366 |

*Measured on the Jest codebase (approximately 360k lines of code) in July 2022*

Sources: [README.md:47-62]()

## High-Level Architecture

Sucrase achieves its performance through a fundamentally different architecture than tools like Babel. While Babel performs a complete AST (Abstract Syntax Tree) transformation, Sucrase works at a lower level by operating directly on a token stream with minimal metadata.

```mermaid
graph TD
    subgraph "Sucrase Pipeline"
        S_Source["Source Code"] --> S_Tokenize["Tokenize with Custom Parser"]
        S_Tokenize --> S_Token["Token Stream with Metadata"]
        S_Token --> S_Transform["Direct Token Transformation"]
        S_Transform --> S_JS["JavaScript Output"]
    end
    
    subgraph "Babel Pipeline (for comparison)"
        B_Source["Source Code"] --> B_Tokenize["Tokenize"]
        B_Tokenize --> B_Parse["Parse to Full AST"]
        B_Parse --> B_Scope["Compute Scope Information"]
        B_Scope --> B_Transform["Apply Transform Plugins to AST"]
        B_Transform --> B_Generate["Generate Code from AST"]
        B_Generate --> B_JS["JavaScript Output"]
    end
```

Sucrase's process:
1. Tokenize source code using a trimmed-down fork of the Babel parser
2. Scan tokens to compute preliminary information (imports/exports)
3. Perform transformations via precise find-and-replace operations on tokens

Sources: [README.md:257-277]()

## Core Components

The following diagram shows the main components of Sucrase and their relationships:

```mermaid
graph TD
    SourceCode["Source Code"] --> Parser["Parser System"]
    Parser --> Tokens["Token Stream"]
    
    Tokens --> TransformPipeline["Transformation Pipeline"]
    TransformPipeline --> |"manages"| RootTransformer["RootTransformer"]
    
    RootTransformer --> |"orchestrates"| TSTransformer["TypeScriptTransformer"]
    RootTransformer --> |"orchestrates"| FlowTransformer["FlowTransformer"]
    RootTransformer --> |"orchestrates"| JSXTransformer["JSXTransformer"]
    RootTransformer --> |"orchestrates"| ImportTransformer["ImportTransformer"]
    RootTransformer --> |"orchestrates"| OptionalChainingTransformer["OptionalChainingTransformer"]
    RootTransformer --> |"orchestrates"| ReactDisplayNameTransformer["ReactDisplayNameTransformer"]
    
    TSTransformer & FlowTransformer & JSXTransformer & ImportTransformer & OptionalChainingTransformer & ReactDisplayNameTransformer --> TransformedCode["Transformed JavaScript"]
```

Sources: [README.md:26-36](), [src/Options.ts:6-97]()

## Available Transforms

Sucrase supports the following transformations, configured through the `transforms` option:

| Transform | Purpose |
|-----------|---------|
| `jsx` | Transforms JSX syntax to `React.createElement` calls (by default) |
| `typescript` | Removes TypeScript types and handles TypeScript-specific features like enums |
| `flow` | Removes Flow type annotations |
| `imports` | Transforms ES Modules to CommonJS |
| `react-hot-loader` | Enables advanced hot reloading for React components |
| `jest` | Hoists Jest method calls for proper test mocking |

Additionally, Sucrase automatically handles these JavaScript features (unless disabled):
- Optional chaining (`a?.b`)
- Nullish coalescing (`a ?? b`)
- Class fields (`class C { x = 1; }`)
- Numeric separators (`const n = 1_234;`)
- Optional catch binding (`try { doThing(); } catch { }`)

Sources: [README.md:64-118](), [src/Options.ts:6-97]()

## Configuration Options

Sucrase provides numerous configuration options beyond the transform selection:

```mermaid
graph TD
    Options["Sucrase Options"] --> Transforms["transforms: Array of transforms to apply"]
    Options --> JSXOptions["JSX Options"]
    Options --> ModuleOptions["Module System Options"]
    Options --> MiscOptions["Miscellaneous Options"]
    
    JSXOptions --> JSXRuntime["jsxRuntime: classic/automatic/preserve"]
    JSXOptions --> Production["production: true/false"]
    JSXOptions --> JSXImportSource["jsxImportSource: package name"]
    JSXOptions --> JSXPragma["jsxPragma: createElement function"]
    JSXOptions --> JSXFragmentPragma["jsxFragmentPragma: Fragment component"]
    
    ModuleOptions --> KeepUnused["keepUnusedImports: disable import elision"]
    ModuleOptions --> PreserveDynamicImport["preserveDynamicImport: don't transform import()"]
    ModuleOptions --> LegacyTypeScript["enableLegacyTypeScriptModuleInterop"]
    ModuleOptions --> LegacyBabel["enableLegacyBabel5ModuleInterop"]
    
    MiscOptions --> DisableES["disableESTransforms: keep modern JS features"]
    MiscOptions --> InjectRequire["injectCreateRequireForImportRequire"]
    MiscOptions --> SourceMap["sourceMapOptions: enable source maps"]
```

Sources: [src/Options.ts:6-97](), [src/Options-gen-types.ts:16-42]()

## Integration and Use Cases

Sucrase can be integrated into your development workflow in various ways:

```mermaid
flowchart LR
    Sucrase["Sucrase Core Library"]
    
    subgraph "Command-Line Tools"
        CLI["sucrase CLI"]
        Node["sucrase-node"]
    end
    
    subgraph "Runtime Hooks"
        Register["require('sucrase/register')"]
        TSNode["ts-node-plugin"]
    end
    
    subgraph "Build Tool Integrations"
        Webpack["@sucrase/webpack-loader"]
        Gulp["@sucrase/gulp-plugin"]
        Jest["@sucrase/jest-plugin"]
        Rollup["rollup plugin"]
    end
    
    Sucrase --> CLI
    Sucrase --> Node
    Sucrase --> Register
    Sucrase --> TSNode
    Sucrase --> Webpack
    Sucrase --> Gulp
    Sucrase --> Jest
    Sucrase --> Rollup
```

Common use cases include:
- Fast development builds with TypeScript, JSX, or Flow
- Running tests more quickly by avoiding slow transpilation
- Directly executing TypeScript files in Node.js with minimal overhead

Sources: [README.md:169-206](), [package.json:1-88](), [website/package.json:1-85]()

## Limitations

Unlike Babel, Sucrase has intentional limitations that enable its performance:

1. **No error checking** - Sucrase assumes valid input code and doesn't validate it
2. **Not pluginizable** - Transforms are tightly coupled for performance
3. **No old browser support** - No transformation to ES5 for IE compatibility
4. **File isolation** - Each file is processed independently
5. **Limited language feature support** - Focus on established extensions rather than new proposals

These limitations are by design and allow Sucrase to remain fast and focused.

Sources: [README.md:214-242]()

## When to Use Sucrase

Sucrase is particularly well-suited for:
- Development builds where compilation speed is crucial
- Modern JavaScript environments (recent browsers or Node.js)
- Projects using TypeScript, Flow, or JSX that need fast feedback loops

Consider alternatives like Babel or TypeScript's compiler for:
- Production builds where backward compatibility is more important than speed
- Code targeting IE or older browsers
- Environments where advanced transformations and polyfills are required

Sources: [README.md:26-36](), [README.md:214-242]()

---

