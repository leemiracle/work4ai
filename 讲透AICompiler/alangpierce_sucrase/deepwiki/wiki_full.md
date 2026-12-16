# Page: Overview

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

# Page: Installation & Usage

# Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json)
- [src/Options-gen-types.ts](src/Options-gen-types.ts)
- [src/Options.ts](src/Options.ts)
- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)
- [src/register.ts](src/register.ts)
- [src/util/formatTokens.ts](src/util/formatTokens.ts)
- [test/index-test.ts](test/index-test.ts)

</details>



This page documents how to install Sucrase and the different ways to use it in your projects. Sucrase is designed to be a fast alternative to Babel for transforming modern JavaScript syntax, focusing specifically on TypeScript, Flow, and JSX transformations.

For information about Sucrase's architecture and transformation pipeline, see [Architecture](#2) and [Core Transformation Pipeline](#2.1).

## Installation

Sucrase can be installed via npm or yarn:

```bash
# Using npm
npm install --save-dev sucrase

# Using yarn
yarn add --dev sucrase
```

For TypeScript projects using ts-node:

```bash
# Using npm
npm install --save-dev sucrase ts-node typescript

# Using yarn
yarn add --dev sucrase ts-node typescript
```

Sucrase is intended to be a development dependency since it's used during the build process rather than at runtime.

Sources: [README.md:13-15](), [README.md:18-22]()

## Usage Methods

Sucrase offers several ways to use its transformation capabilities. The diagram below illustrates the main usage methods and how they connect to Sucrase's core functionality:

### Usage Methods Overview

```mermaid
flowchart TD
    SourceCode["Source Code"] --> |"via CLI"| SucraseCLI["sucrase CLI"]
    SourceCode --> |"via require hook"| SucraseRegister["sucrase/register"]
    SourceCode --> |"via API"| TransformFunction["transform() function"]
    SourceCode --> |"via build tools"| BuildTools["Build Tool Integrations"]
    
    SucraseCLI --> |"calls"| TransformFunction
    SucraseRegister --> |"calls"| TransformFunction
    BuildTools --> |"calls"| TransformFunction
    
    TransformFunction --> |"creates"| RootTransformer["RootTransformer"]
    
    RootTransformer --> |"configured via"| OptionsInterface["Options interface"]
    OptionsInterface --> TransformsArray["transforms array"]
    
    RootTransformer --> TransformedCode["Transformed JavaScript"]
```

Sources: [src/index.ts:35-70](), [src/cli.ts:19-120](), [src/register.ts:12-35]()

### Command Line Interface

Sucrase provides a CLI for compiling source files to JavaScript:

```bash
sucrase ./srcDir -d ./outDir --transforms typescript,imports
```

Key CLI options:

| Option | Description |
|--------|-------------|
| `-d, --out-dir <dir>` | Output directory for compiled files |
| `-p, --project <dir>` | Compile a TypeScript project using tsconfig.json |
| `--out-extension <ext>` | File extension for output files (default: "js") |
| `-t, --transforms <list>` | Comma-separated list of transforms to run |
| `--disable-es-transforms` | Opt out of ES syntax transforms |
| `--jsx-runtime <string>` | Transformation mode for JSX (classic, automatic, preserve) |
| `--preserve-dynamic-import` | Don't transpile dynamic import() to require() |

Example: Compile a TypeScript project:

```bash
sucrase -p ./myproject --out-dir ./dist
```

Sources: [src/cli.ts:20-61](), [src/cli.ts:93-113](), [README.md:199-203]()

### Node.js Require Hook

The require hook enables automatic transformation of files when they're imported with `require()`, eliminating the need for a separate build step during development.

Three ways to use the require hook:

#### 1. In your entry file:

```javascript
// Add at the top of your entry file
require("sucrase/register");
// Now you can require TypeScript, JSX, etc.
const myModule = require("./myModule.ts");
```

#### 2. With Node's `-r` flag:

```bash
node -r sucrase/register main.ts
```

#### 3. Using the sucrase-node binary:

```bash
sucrase-node main.ts
```

Configuration options can be passed via the `SUCRASE_OPTIONS` environment variable:

```bash
SUCRASE_OPTIONS='{"transforms":["typescript","imports"]}' node -r sucrase/register main.ts
```

The require hook registers transformers for different file extensions and applies them when files are required.

Sources: [src/register.ts:12-88](), [README.md:187-195]()

### Programmatic API

For more advanced use cases, you can use Sucrase's JavaScript API directly:

```javascript
import {transform} from "sucrase";

const code = `
// TypeScript code
interface User {
  name: string;
  age: number;
}

function greet(user: User): string {
  return `Hello ${user.name}!`;
}
`;

const result = transform(code, {
  transforms: ["typescript"]
});

console.log(result.code);
// Output: function greet(user) { return `Hello ${user.name}!`; }
```

The `transform` function accepts source code and an options object, returning an object with the transformed code and optionally a source map.

Sources: [src/index.ts:35-70](), [README.md:209-212]()

### Build Tool Integrations

Sucrase integrates with popular build tools:

| Tool | Integration Package |
|------|---------------------|
| Webpack | @sucrase/webpack-loader |
| Gulp | @sucrase/gulp-plugin |
| Jest | @sucrase/jest-plugin |
| Rollup | @rollup/plugins/sucrase |
| ts-node | sucrase/ts-node-plugin |

Example with ts-node:

```bash
ts-node --transpiler sucrase/ts-node-plugin main.ts
```

Sources: [README.md:173-185]()

## Configuration Options

Sucrase's behavior is customized through options passed to the transform function. The diagram below shows the available options:

```mermaid
flowchart TD
    Options["Options Object"] --> Transforms["transforms: Array<Transform>"]
    Options --> ESTransforms["disableESTransforms: boolean"]
    Options --> JSXOptions["JSX Options"]
    Options --> ModuleOptions["Module Options"]
    Options --> OtherOptions["Other Options"]
    
    Transforms --> JSX["jsx"]
    Transforms --> TypeScript["typescript"]
    Transforms --> Flow["flow"]
    Transforms --> Imports["imports"]
    Transforms --> ReactHotLoader["react-hot-loader"]
    Transforms --> Jest["jest"]
    
    JSXOptions --> JSXRuntime["jsxRuntime: classic|automatic|preserve"]
    JSXOptions --> JSXProduction["production: boolean"]
    JSXOptions --> JSXImportSource["jsxImportSource: string"]
    JSXOptions --> JSXPragma["jsxPragma: string"]
    
    ModuleOptions --> PreserveDynamicImport["preserveDynamicImport: boolean"]
    ModuleOptions --> LegacyTSModuleInterop["enableLegacyTypeScriptModuleInterop: boolean"]
    ModuleOptions --> LegacyBabel5ModuleInterop["enableLegacyBabel5ModuleInterop: boolean"]
```

Sources: [src/Options.ts:7-97](), [src/Options-gen-types.ts:7-42]()

### Transform Options

The most important option is the `transforms` array, which specifies which transformations to apply:

| Transform | Description |
|-----------|-------------|
| `jsx` | Transforms JSX syntax to JavaScript function calls |
| `typescript` | Removes TypeScript types and transforms TypeScript-specific features |
| `flow` | Removes Flow type annotations |
| `imports` | Transforms ES module imports/exports to CommonJS |
| `react-hot-loader` | Applies React Hot Loader transformations |
| `jest` | Hoists Jest method calls |

Sources: [src/Options.ts:7](), [README.md:66-94]()

### JSX Options

When using the `jsx` transform, additional options are available:

| Option | Description | Default |
|--------|-------------|---------|
| `jsxRuntime` | JSX transform mode (classic, automatic, preserve) | "classic" |
| `production` | Generate production code without debugging info | false |
| `jsxImportSource` | Package for auto-imports | "react" |
| `jsxPragma` | Element creation function | "React.createElement" |
| `jsxFragmentPragma` | Fragment component | "React.Fragment" |

Sources: [src/Options.ts:36-57](), [README.md:138-150]()

### Module Interoperability Options

Options that control module interoperability behavior:

| Option | Description |
|--------|-------------|
| `preserveDynamicImport` | Don't transform dynamic `import()` to `require()` |
| `injectCreateRequireForImportRequire` | Use `createRequire` for TS `import = require` in ESM |
| `enableLegacyTypeScriptModuleInterop` | Use TypeScript's default CommonJS interop behavior |
| `enableLegacyBabel5ModuleInterop` | Use Babel 5 CommonJS interop behavior |

Sources: [src/Options.ts:68-87](), [README.md:152-167]()

### Other Options

Additional configuration options:

| Option | Description |
|--------|-------------|
| `disableESTransforms` | Don't transform newer ES features like optional chaining |
| `keepUnusedImports` | Don't remove unused imports from the code |
| `sourceMapOptions` | Configuration for source map generation |
| `filePath` | File path for error messages and source maps |

Sources: [src/Options.ts:26-96](), [README.md:112-118]()

## Transformation Process

The diagram below illustrates how your code flows through Sucrase's transformation pipeline:

```mermaid
sequenceDiagram
    participant User
    participant API as "transform() function"
    participant Parser as "Parser"
    participant TokenProcessor as "TokenProcessor"
    participant RootTransformer as "RootTransformer"
    participant Transformers as "Specialized Transformers"
    
    User->>API: transform(code, options)
    API->>Parser: parse(code)
    Parser-->>API: tokens
    
    API->>TokenProcessor: new TokenProcessor(tokens)
    API->>RootTransformer: new RootTransformer(context, options)
    
    RootTransformer->>Transformers: process tokens (JSX, TypeScript, etc.)
    Transformers-->>RootTransformer: transformed tokens
    
    RootTransformer-->>API: transformed code
    API-->>User: return {code, sourceMap}
```

Sources: [src/index.ts:35-70](), [src/index.ts:90-133]()

## Examples

### TypeScript Transformation

```javascript
import {transform} from "sucrase";

const code = `
interface User {
  name: string;
  age: number;
}

function greet(user: User): string {
  return \`Hello, \${user.name}! You are \${user.age} years old.\`;
}
`;

const result = transform(code, {
  transforms: ["typescript"]
});

console.log(result.code);
// Output:
// function greet(user) {
//   return `Hello, ${user.name}! You are ${user.age} years old.`;
// }
```

### JSX Transformation

```javascript
import {transform} from "sucrase";

const code = `
function Greeting({name}) {
  return <div>Hello, {name}!</div>;
}
`;

// Classic JSX runtime (React.createElement)
const result1 = transform(code, {
  transforms: ["jsx"]
});
// Output: function Greeting({name}) {
//   return React.createElement("div", null, "Hello, ", name, "!");
// }

// Automatic JSX runtime
const result2 = transform(code, {
  transforms: ["jsx"],
  jsxRuntime: "automatic"
});
// Output: import {jsx as _jsx} from "react/jsx-runtime";
// function Greeting({name}) {
//   return _jsx("div", {children: ["Hello, ", name, "!"]});
// }
```

### ESM to CommonJS Transformation

```javascript
import {transform} from "sucrase";

const code = `
import {readFile} from 'fs/promises';
import defaultExport from './module';

export async function processFile(path) {
  const content = await readFile(path, 'utf8');
  return defaultExport(content);
}
`;

const result = transform(code, {
  transforms: ["imports"]
});
// Output: "use strict";Object.defineProperty(exports, "__esModule", {value: true});
// const promises_1 = require('fs/promises');
// const module_1 = require('./module');
// 
// async function processFile(path) {
//   const content = await promises_1.readFile(path, 'utf8');
//   return module_1.default(content);
// }exports.processFile = processFile;
```

Sources: [README.md:12-16](), [README.md:65-94](), [README.md:209-212]()

## Summary

Sucrase provides multiple ways to transform modern JavaScript syntax to standard JavaScript:

1. Command-line interface for batch compilation
2. Require hook for seamless Node.js integration during development
3. Programmatic API for custom build processes
4. Integration with popular build tools

By choosing the appropriate transforms and options, you can tailor Sucrase's behavior to your specific needs. Remember that Sucrase is designed primarily for development environments where speed is prioritized over complete feature compatibility.

---

# Page: History & Evolution

# History & Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [integrations/gulp-plugin/CHANGELOG.md](integrations/gulp-plugin/CHANGELOG.md)
- [integrations/webpack-loader/CHANGELOG.md](integrations/webpack-loader/CHANGELOG.md)
- [src/Options-gen-types.ts](src/Options-gen-types.ts)
- [src/Options.ts](src/Options.ts)

</details>



This page documents the history and evolution of Sucrase from its early beginnings to its current state, covering major milestones, architectural changes, and key feature additions over time. For details on using Sucrase, see [Installation & Usage](#1.1), and for technical architecture information, see [Architecture](#2).

## Origins and Purpose

Sucrase was created as a faster alternative to Babel for development environments. While Babel aims to support a wide range of transformations for backward compatibility with older browsers, Sucrase took a different approach by specifically targeting modern JavaScript runtimes and focusing on transforming non-standard language extensions like TypeScript, Flow, and JSX.

The project's name is a play on "sucrase," an enzyme that processes sugar - reflecting how the tool processes "syntactic sugar" in JavaScript extensions.

## Project Timeline

```mermaid
timeline
    title Sucrase Release Timeline with Key Features
    
    2018-05-19 : Version 2.2.0
                : JSX fragment syntax
                : Custom JSX pragmas
    
    2018-06-10 : Version 3.0.0
                : transform() returns {code} object
                : Build system using Sucrase itself
    
    2018-06-18 : Version 3.1.0
                : Source map support added
    
    2018-09-30 : Version 3.5.0
                : Class field implementation using initializer methods
    
    2018-11-25 : Version 3.8.0
                : Major performance improvements (10-70%)
    
    2019-01-06 : Version 3.9.0
                : react-hot-loader transform added
    
    2019-03-11 : Version 3.10.0
                : TypeScript export elision implemented
    
    2020-01-01 : Version 3.12.0
                : Optional chaining and nullish coalescing support
    
    2021-04-11 : Version 3.18.0
                : Jest transform added
    
    2022-09-12 : Version 3.26.0
                : JSX automatic runtime (React 17 transform)
    
    2022-10-05 : Version 3.28.0
                : ts-node transpiler plugin introduced
    
    2023-07-14 : Version 3.33.0
                : keepUnusedImports option
                : TypeScript verbatimModuleSyntax support
```

Sources: [CHANGELOG.md:1-576]()

## Architectural Evolution

When first created, Sucrase took a fundamentally different approach to transpilation compared to tools like Babel. Instead of building a complete Abstract Syntax Tree (AST), Sucrase adopted a token-based transformation approach that prioritized speed.

### The Sucrase Approach vs. Traditional Transpilers

```mermaid
flowchart TD
    subgraph "Traditional Compiler Pipeline (e.g. Babel)"
        b_input["Source Code"] --> b_tokenize["1. Tokenize input"]
        b_tokenize --> b_parse["2. Parse to complete AST"]
        b_parse --> b_scope["3. Compute scope information"]
        b_scope --> b_transform["4. Apply transforms (plugins)"]
        b_transform --> b_print["5. Print resulting AST"]
        b_print --> b_output["Transformed Code"]
    end

    subgraph "Sucrase Pipeline"
        s_input["Source Code"] --> s_tokenize["1. Tokenize using trimmed-down Babel parser fork"]
        s_tokenize --> s_scan["2. Scan tokens for imported/exported names"]
        s_scan --> s_transform["3. Direct token transformations"]
        s_transform --> s_output["Transformed Code"]
    end
```

Sources: [README.md:246-280]()

The key innovations in Sucrase's approach include:

1. A **custom tokenizer** based on a trimmed-down fork of Babel's parser that produces token metadata specifically designed for Sucrase's transformations
2. **Direct token manipulation** rather than AST transformations
3. **Focused scope** limited to handling TypeScript/Flow types, JSX, and imports/exports

This architecture has allowed Sucrase to achieve significantly faster transformation speeds, with benchmarks consistently showing performance 10-20x better than Babel.

## Transformation Capabilities Growth

The transformation capabilities of Sucrase have expanded significantly over time:

```mermaid
graph TD
    subgraph "Transform Options in src/Options.ts"
        Options["Transform Type"]
        
        JSX["jsx (2018)"]
        TS["typescript (2018)"]
        Flow["flow (2018)"]
        Imports["imports (2018)"]
        RHL["react-hot-loader (2019)"]
        Jest["jest (2021)"]
        
        Options --- JSX & TS & Flow & Imports
        Options --- RHL & Jest
    end
    
    subgraph "Language Feature Support Evolution"
        ES2018["ES2018+ Features"] --- ClassFields["Class Fields (2018)"]
        ClassFields --- OptChain["Optional Chaining (2020)"]
        OptChain --- Nullish["Nullish Coalescing (2020)"]
        
        TSSupport["TypeScript Support"] --- TSExport["TS Export Elision (2019)"]
        TSExport --- TSTypeOnly["TS Type-Only Imports (2020)"]
        TSTypeOnly --- TS4["TS 4.0 Features (2020)"]
        TS4 --- TS43["TS 4.3 Features (2021)"]
        TS43 --- TS5["TS 5.0 Features (2023)"]
        
        JSXSupport["JSX Support"] --- JSXFrag["JSX Fragments (2018)"]
        JSXFrag --- JSXPragma["Custom JSX Pragmas (2018)"]
        JSXPragma --- JSXAuto["JSX Automatic Runtime (2022)"]
        JSXAuto --- JSXPreserve["Preserve JSX Option (2023)"]
    end
```

Sources: [src/Options.ts:1-102](), [src/Options-gen-types.ts:1-43](), [CHANGELOG.md:1-576]()

## Configuration Options Evolution

The configurability of Sucrase has also grown significantly over time:

```mermaid
graph TD
    subgraph "Core Options Structure"
        Options["Options Interface"]
        
        Transforms["transforms: Array<Transform>"]
        DisableES["disableESTransforms (2021)"]
        SourceMap["sourceMapOptions (2018)"]
        
        Options --- Transforms & DisableES & SourceMap
    end
    
    subgraph "JSX Configuration (Expanded Over Time)"
        JSXOptions["JSX Options"]
        
        Runtime["jsxRuntime (2022)"]
        Pragma["jsxPragma (2018)"]
        FragPragma["jsxFragmentPragma (2018)"]
        ImportSource["jsxImportSource (2022)"]
        Production["production (2018)"]
        
        JSXOptions --- Runtime & Pragma & FragPragma & ImportSource & Production
        
        Runtime --- Classic["'classic' (default)"]
        Runtime --- Automatic["'automatic' (2022)"]
        Runtime --- Preserve["'preserve' (2023)"]
    end
    
    subgraph "Module Options (Expanded 2022-2023)"
        ModuleOptions["Module-Related Options"]
        
        LegacyTS["enableLegacyTypeScriptModuleInterop"]
        LegacyBabel["enableLegacyBabel5ModuleInterop"]
        PreserveDynamic["preserveDynamicImport (2022)"]
        InjectRequire["injectCreateRequireForImportRequire (2022)"]
        KeepUnused["keepUnusedImports (2023)"]
        
        ModuleOptions --- LegacyTS & LegacyBabel
        ModuleOptions --- PreserveDynamic & InjectRequire & KeepUnused
    end
```

Sources: [src/Options.ts:1-102](), [CHANGELOG.md:1-576]()

## Integration Ecosystem Growth

Over time, Sucrase has expanded its integration points with other tools and workflows:

### Integrations Timeline

- **2018**: Initial integrations
  - Command-line interface
  - Node.js require hook
  - Webpack loader
  - Gulp plugin
  
- **2018-2020**: Expanded integrations
  - Source map support
  - `sucrase-node` CLI
  - Jest plugin
  - Rollup plugin
  - Broccoli plugin
  
- **2022-2023**: Advanced integrations
  - ts-node transpiler plugin
  - `SUCRASE_OPTIONS` environment variable
  - TypeScript configuration via tsconfig.json

Sources: [README.md:169-205](), [CHANGELOG.md:77-82](), [CHANGELOG.md:813-816]()

## Performance Focus

A consistent theme throughout Sucrase's evolution has been its emphasis on performance. Benchmarks from the project's README demonstrate this focus:

```
            Time            Speed
Sucrase     0.57 seconds    636975 lines per second
swc         1.19 seconds    304526 lines per second
esbuild     1.45 seconds    248692 lines per second
TypeScript  8.98 seconds    40240 lines per second
Babel       9.18 seconds    39366 lines per second
```

Several releases have specifically targeted performance improvements:

- **Version 3.8.0** (November 2018): 10-70% performance improvements depending on use case
- **Version 3.23.0** (April 2022): Improved source map quality at performance cost (30% slower with source maps)

Sources: [README.md:47-62](), [CHANGELOG.md:36-49](), [CHANGELOG.md:307-311]()

## Key Technical Milestones

Several technical changes stand out as particularly significant in Sucrase's evolution:

1. **Return Type Change (3.0.0, June 2018)**: Changed the `transform` function to return an object with a `code` property, enabling future features like source maps.

2. **Build System Self-Hosting (3.0.0, June 2018)**: Sucrase began using itself for its build process, demonstrating its stability.

3. **Class Field Implementation (3.5.0, September 2018)**: Changed to use initializer methods for class fields.

4. **Optional Chaining & Nullish Coalescing (3.12.0, January 2020)**: Implemented these popular JavaScript features.

5. **ESM Support Improvements (3.21.0, April 2022)**: Restructured package directory layout to better support ECMAScript modules.

6. **ts-node Integration (3.28.0, October 2022)**: Added a ts-node transpiler plugin, better integrating with the TypeScript ecosystem.

7. **Verbatim Module Syntax (3.33.0, July 2023)**: Added support for TypeScript's verbatimModuleSyntax via the keepUnusedImports option.

Sources: [CHANGELOG.md:12-576]()

## Future Direction

Throughout its evolution, Sucrase has maintained its focus on being a fast, focused alternative to Babel for development environments. It continues to add support for new JavaScript and TypeScript features while emphasizing performance and simplicity.

The project has been pragmatic about which features to implement, generally focusing on language extensions (TypeScript, Flow, JSX) that will never be natively supported by JavaScript runtimes, while being more selective about implementing upcoming JavaScript features.

Sources: [README.md:214-242]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/index.ts](src/index.ts)
- [src/parser/plugins/flow.ts](src/parser/plugins/flow.ts)
- [src/parser/tokenizer/index.ts](src/parser/tokenizer/index.ts)
- [src/parser/traverser/expression.ts](src/parser/traverser/expression.ts)
- [src/parser/traverser/lval.ts](src/parser/traverser/lval.ts)
- [src/parser/traverser/statement.ts](src/parser/traverser/statement.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [src/util/formatTokens.ts](src/util/formatTokens.ts)
- [test/flow-test.ts](test/flow-test.ts)
- [test/index-test.ts](test/index-test.ts)
- [test/tokens-test.ts](test/tokens-test.ts)

</details>



This document provides a high-level overview of Sucrase's architecture, explaining its key components and design philosophy. For specific details on how to use Sucrase, see [Installation & Usage](#1.1), and for information about how each transformation works, see [Language Transformations](#3).

Sucrase is designed around a token-based transformation approach, in contrast to traditional compilers that build a complete Abstract Syntax Tree (AST). This design choice prioritizes speed and focuses on a specific set of transformations rather than being a general-purpose JavaScript compiler.

## High-Level Architecture

```mermaid
flowchart TD
    Code["Source Code"] --> Parser["Parser System"]
    Parser --> Tokens["Token Stream"]
    Tokens --> TransformPipeline["Transformation Pipeline"]
    
    TransformPipeline --> RootTransformer["RootTransformer"]
    
    RootTransformer --> |orchestrates| TSTransformer["TypeScript Transformer"]
    RootTransformer --> |orchestrates| FlowTransformer["Flow Transformer"]
    RootTransformer --> |orchestrates| JSXTransformer["JSX Transformer"]
    RootTransformer --> |orchestrates| ImportTransformer["Import/Export Transformer"]
    RootTransformer --> |orchestrates| OCTransformer["Optional Chaining Transformer"]
    
    TSTransformer & FlowTransformer & JSXTransformer & ImportTransformer & OCTransformer --> TransformedCode["Transformed JavaScript"]
    
    HelperManager["Helper Manager"] --> TSTransformer
    HelperManager --> JSXTransformer
    HelperManager --> OCTransformer
    HelperManager --> ImportTransformer
    
    subgraph "External Interfaces"
        CLI["Command Line Interface"] 
        API["JavaScript API"]
        RequireHook["Node.js Require Hook"]
    end
    
    CLI & API & RequireHook --> TransformPipeline
```

Sources: [src/index.ts:30-70](), [src/transformers/RootTransformer.ts:1-60]()

## Token-Based Transformation

Sucrase uses a fundamentally different approach compared to most JavaScript transpilers:

```mermaid
flowchart LR
    subgraph "Traditional Compiler Pipeline"
        Code1["Source Code"] --> Parser1["Parser"] 
        Parser1 --> AST["Full AST"] 
        AST --> Transforms["AST Transformations"]
        Transforms --> CodeGen["Code Generation"]
        CodeGen --> Output1["Output Code"]
    end
    
    subgraph "Sucrase Pipeline"
        Code2["Source Code"] --> TokenGeneration["Tokenization"] 
        TokenGeneration --> TokenStream["Token Stream"] 
        TokenStream --> TokenTransform["Token Transformations"]
        TokenTransform --> Output2["Output Code"]
    end
```

Instead of building a complete Abstract Syntax Tree (AST), Sucrase works directly with a token stream. This approach allows for:

1. **Speed**: Processing tokens is faster than building and traversing a full AST
2. **Focused Transformations**: Each transformer only needs to handle specific token patterns
3. **Simplified Logic**: Without the need to maintain a full AST, the code is more straightforward

Sources: [src/TokenProcessor.ts:1-50](), [src/index.ts:35-70]()

## Core Components

### SucraseContext

The `SucraseContext` serves as the central container for all information needed during transformation:

```mermaid
classDiagram
    class SucraseContext {
        tokenProcessor: TokenProcessor
        scopes: Array~Scope~
        nameManager: NameManager
        importProcessor: CJSImportProcessor | null
        helperManager: HelperManager
    }
    
    SucraseContext --> TokenProcessor
    SucraseContext --> Scope
    SucraseContext --> NameManager
    SucraseContext --> CJSImportProcessor
    SucraseContext --> HelperManager
```

All transformers operate on this shared context, which is created at the beginning of the transformation process.

Sources: [src/index.ts:20-26]()

### TokenProcessor

The `TokenProcessor` is responsible for manipulating the token stream during transformation. It provides methods to:

- Navigate the token stream (`next()`, `prev()`, etc.)
- Match token patterns (`matches1()`, `matches2()`, etc.)
- Modify tokens (`replaceToken()`, `removeToken()`, etc.)
- Track token context and metadata

```typescript
// Core token manipulation methods
replaceToken(newCode: string): void;
removeToken(): void;
copyToken(): void;
```

Sources: [src/TokenProcessor.ts:1-100](), [src/TokenProcessor.ts:184-208]()

### RootTransformer

The `RootTransformer` is the orchestrator of the transformation process. It:

1. Sets up and manages all other transformers
2. Processes each token, delegating to the appropriate transformer
3. Handles class transformations and special cases
4. Combines outputs from all transformers

```mermaid
flowchart TD
    subgraph "RootTransformer"
        Init["Initialize Transformers"] --> Process["Process Tokens"]
        Process --> Combine["Combine Results"]
    end
    
    Process --> |"for each token"| Match["Match Token Type"]
    Match --> |"delegate to"| Transformer["Appropriate Transformer"]
    Match --> |"class declaration?"| ProcessClass["Process Class"]
    
    Transformer --> |"processed"| NextToken["Next Token"]
    ProcessClass --> NextToken
    NextToken --> |"more tokens?"| Match
```

Sources: [src/transformers/RootTransformer.ts:28-173](), [src/transformers/RootTransformer.ts:199-212]()

## Transformation Pipeline

The transformation pipeline is the core of Sucrase's operation. It takes source code as input and produces transformed code as output.

```mermaid
flowchart TD
    InputCode["Input Code"] --> Parse["Parse"]
    Parse --> Tokens["Token Stream"]
    Tokens --> CreateContext["Create SucraseContext"]
    
    CreateContext --> RootTransformer["Create RootTransformer"]
    RootTransformer --> ProcessTokens["Process Each Token"]
    
    ProcessTokens --> |"TypeScript token?"| TSTransformer["TypeScriptTransformer"]
    ProcessTokens --> |"Flow token?"| FlowTransformer["FlowTransformer"]
    ProcessTokens --> |"JSX token?"| JSXTransformer["JSXTransformer"]
    ProcessTokens --> |"Import/Export token?"| ImportTransformer["Import Transformer"]
    ProcessTokens --> |"Optional chaining?"| OCTransformer["OptionalChainingTransformer"]
    
    TSTransformer & FlowTransformer & JSXTransformer & ImportTransformer & OCTransformer --> ProcessedTokens["Processed Tokens"]
    
    ProcessedTokens --> GenerateResult["Generate Result"]
    GenerateResult --> OutputCode["Output Code"]
    
    CreateContext --> HelperManager["Helper Manager"]
    HelperManager --> |"provides runtime helpers"| GenerateResult
```

The pipeline consists of these key steps:

1. **Parsing**: The source code is tokenized into a stream of tokens
2. **Context Creation**: A `SucraseContext` is created with all necessary components
3. **Transformation**: Each token is processed by the appropriate transformer
4. **Result Generation**: The transformed tokens are combined into the final output code

Sources: [src/index.ts:35-70](), [src/transformers/RootTransformer.ts:135-173]()

## Parser System

Sucrase's parser is based on a modified version of Babel's parser, but streamlined to focus on tokenization rather than full AST generation.

```mermaid
flowchart TD
    Code["Source Code"] --> Tokenizer["Tokenizer"]
    Tokenizer --> TokenStream["Token Stream"]
    
    subgraph "Token Information"
        Type["Token Type"]
        Value["Raw Value"]
        Start["Start Position"]
        End["End Position"]
        Metadata["Extra Metadata"]
    end
    
    TokenStream --> Type & Value & Start & End & Metadata
    
    subgraph "Parser Plugins"
        TSPlugin["TypeScript Plugin"]
        FlowPlugin["Flow Plugin"]
        JSXPlugin["JSX Plugin"]
    end
    
    Tokenizer <--> TSPlugin & FlowPlugin & JSXPlugin
```

Key components of the parser:

1. **Tokenizer**: Breaks down code into a stream of tokens
2. **Scope Tracking**: Tracks variable scope to inform transformations
3. **Language Plugins**: Extensions for TypeScript, Flow, and JSX syntax

Sources: [src/parser/tokenizer/index.ts:111-166](), [src/parser/traverser/statement.ts:90-100](), [src/parser/traverser/expression.ts:95-110]()

## Transformers

Sucrase uses a set of specialized transformers, each focused on a specific language feature:

```mermaid
classDiagram
    class Transformer {
        <<abstract>>
        +process(): boolean
        +getPrefixCode(): string
        +getHoistedCode(): string
        +getSuffixCode(): string
    }
    
    Transformer <|-- TypeScriptTransformer
    Transformer <|-- FlowTransformer
    Transformer <|-- JSXTransformer
    Transformer <|-- CJSImportTransformer
    Transformer <|-- ESMImportTransformer
    Transformer <|-- OptionalChainingNullishTransformer
    Transformer <|-- ReactDisplayNameTransformer
    
    class RootTransformer {
        -transformers: Array~Transformer~
        +transform(): RootTransformerResult
        +processToken(): void
        +processClass(): void
    }
    
    RootTransformer o--> Transformer : contains
```

Each transformer implements the `process()` method, which is called for each token. It returns `true` if it processed the token, or `false` if it did not handle the token.

### TypeScript Transformer

Removes TypeScript-specific syntax:
- Type annotations and interfaces
- Type assertions
- Enum declarations
- Access modifiers

### Flow Transformer

Similar to the TypeScript transformer, but handles Flow syntax:
- Flow type annotations
- Type imports/exports
- Flow-specific syntax like opaque types

```typescript
// Sample Flow transformation
// Before: function foo(x: string): number { return x.length; }
// After:  function foo(x) { return x.length; }
```

Sources: [src/transformers/FlowTransformer.ts:1-20](), [test/flow-test.ts:1-25]()

### JSX Transformer

Transforms JSX syntax into function calls:
- Classic React.createElement calls
- Newer jsxRuntime/jsx-dev-runtime format
- Handles fragments, props, and children

### Import/Export Transformer

Transforms ES module syntax to CommonJS:
- import → require()
- export → module.exports/exports
- Dynamic imports
- Import/export type removal

Sources: [src/transformers/RootTransformer.ts:78-116]()

## Helper System

Some transformations require runtime helper functions to be injected into the output code. The `HelperManager` manages these helpers:

```mermaid
flowchart LR
    Transformer["Transformer"] --> |"requests helper"| HelperManager["HelperManager"]
    HelperManager --> |"manages"| HelperNames["Helper Name Registry"]
    HelperNames --> |"deduplicate"| UniqueHelpers["Unique Helper Functions"]
    UniqueHelpers --> |"inject"| OutputCode["Output Code"]
    
    subgraph "Helper Types"
        OptionalChaining["Optional Chaining"]
        NullishCoalescing["Nullish Coalescing"]
        JSXHelpers["JSX Helpers"]
    end
    
    HelperManager --> OptionalChaining & NullishCoalescing & JSXHelpers
```

The helper system:
1. Allows transformers to request helper functions by name
2. Deduplicates helpers to avoid code duplication
3. Injects helper code into the output at the appropriate location

Sources: [src/index.ts:23-26](), [src/transformers/RootTransformer.ts:36-36]()

## Token Processing

Sucrase's transformation is centered around token processing:

```mermaid
flowchart TD
    start["Start Processing"] --> reset["Reset TokenProcessor"]
    reset --> processBalanced["Process Balanced Code"]
    processBalanced --> addPrefixes["Add Transformer Prefixes"]
    addPrefixes --> addHelpers["Add Helper Functions"]
    addHelpers --> addSuffixes["Add Transformer Suffixes"]
    addSuffixes --> finish["Finish Processing"]
    
    subgraph "Process Balanced Code"
        nextToken["Get Next Token"] --> checkClass["Check for Class"]
        checkClass --> |"Is Class"| processClass["Process Class"]
        checkClass --> |"Not Class"| delegateTransformer["Delegate to Transformer"]
        delegateTransformer --> |"Not Processed"| copyToken["Copy Token"]
        processClass & copyToken --> nextToken
    end
```

Key methods in token processing:
- `processToken()`: Processes a single token
- `processClass()`: Handles class declarations and transformations
- `processBalancedCode()`: Processes tokens while maintaining balanced brackets/braces

Sources: [src/transformers/RootTransformer.ts:175-197](), [src/transformers/RootTransformer.ts:199-212]()

## Class Transformation

Class transformations are handled specially to support features like class fields:

```mermaid
flowchart TD
    classDecl["Class Declaration"] --> getInfo["Get Class Info"]
    getInfo --> checkInit["Check Initializers"]
    
    checkInit --> |"Has Initializers"| transformInit["Transform Initializers"]
    transformInit --> processBody["Process Class Body"]
    
    checkInit --> |"No Initializers"| processBody
    
    processBody --> transformFields["Transform Class Fields"]
    transformFields --> addMethods["Add Class Methods"]
    addMethods --> result["Transformed Class"]
```

The class transformation process:
1. Collects information about the class (fields, constructors, etc.)
2. Transforms class fields into initializer methods
3. Adds constructor initialization code if needed
4. Removes TypeScript/Flow-specific syntax

Sources: [src/transformers/RootTransformer.ts:225-263](), [src/transformers/RootTransformer.ts:269-357]()

## Summary

Sucrase's architecture is designed for speed and focused transformations. By working directly with tokens rather than an AST, it achieves significantly faster transformation times than traditional compilers. The modular transformer system allows for clean separation of concerns, with each transformer handling a specific language feature.

This token-based approach, combined with the focused set of supported transformations, is what allows Sucrase to achieve its primary goal: providing fast compilation for modern JavaScript development.

---

# Page: Core Transformation Pipeline

# Core Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/index.ts](src/index.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [src/util/formatTokens.ts](src/util/formatTokens.ts)
- [test/flow-test.ts](test/flow-test.ts)
- [test/index-test.ts](test/index-test.ts)

</details>



The Core Transformation Pipeline is the central mechanism in Sucrase that transforms modern JavaScript syntax (including TypeScript, Flow, and JSX) into standard JavaScript. This document explains how code flows through the transformation process, from initial parsing to final code generation. For information about the parser system that generates tokens, see [Parser System](#2.2).

## Overview

Sucrase's transformation pipeline is designed for speed and focused scope. Unlike Babel, which builds a complete Abstract Syntax Tree (AST), Sucrase works directly with a token stream and applies targeted transformations. This approach significantly reduces processing time while supporting a specific set of transformations.

```mermaid
flowchart TD
    code["Input Code"] --> parse["Parse"]
    parse --> tokens["Token Stream"]
    tokens --> context["Create SucraseContext"]
    
    context --> rootTransformer["RootTransformer"]
    
    rootTransformer --> processTokens["Process Each Token"]
    processTokens -->|"Class?"| processClass["Process Class"]
    processTokens -->|"Other token"| tryTransformers["Try Specialized Transformers"]
    tryTransformers -->|"No match"| copyToken["Copy Token As-Is"]
    
    processTokens --> finish["Finish Processing"]
    finish --> result["Transformed Code"]

    subgraph "Token Processing"
        processClass
        tryTransformers
        copyToken
    end
```

Sources: [src/index.ts:35-70](), [src/transformers/RootTransformer.ts:135-173](), [src/transformers/RootTransformer.ts:199-211]()

## Key Components

The transformation pipeline consists of several key components that work together to transform code:

```mermaid
classDiagram
    class "SucraseContext" {
        +TokenProcessor tokenProcessor
        +Array~Scope~ scopes
        +NameManager nameManager
        +CJSImportProcessor importProcessor
        +HelperManager helperManager
    }
    
    class "TokenProcessor" {
        +process tokens
        +manipulate code
        +track mappings
    }
    
    class "RootTransformer" {
        +Array~Transformer~ transformers
        +transform()
        +processToken()
        +processClass()
    }
    
    class "Transformer" {
        +process()
        +getPrefixCode()
        +getSuffixCode()
        +getHoistedCode()
    }
    
    RootTransformer -- "SucraseContext" : uses
    RootTransformer *-- "Transformer" : manages
    "SucraseContext" *-- "TokenProcessor" : contains
    
    Transformer <|-- "TypeScriptTransformer"
    Transformer <|-- "FlowTransformer"
    Transformer <|-- "JSXTransformer"
    Transformer <|-- "ImportTransformer"
    Transformer <|-- "OptionalChainingTransformer"
```

Sources: [src/index.ts:20-26](), [src/transformers/RootTransformer.ts:28-37]()

### SucraseContext

The `SucraseContext` is created by the `getSucraseContext` function and contains all the necessary components for the transformation:

- `tokenProcessor`: Processes tokens one by one
- `scopes`: Array of scope information from parsing
- `nameManager`: Manages variable names to avoid conflicts
- `importProcessor`: Processes imports/exports (if enabled)
- `helperManager`: Manages helper functions needed for certain transformations

Sources: [src/index.ts:20-26](), [src/index.ts:90-133]()

### TokenProcessor

The `TokenProcessor` is responsible for manipulating tokens and maintaining the state of the transformed code. It provides methods for:

- Inspecting tokens: `matches1()`, `matches2()`, `identifierName()`
- Manipulating tokens: `copyToken()`, `replaceToken()`, `removeToken()`
- Tracking state: `snapshot()`, `restoreToSnapshot()`
- Building output: `appendCode()`, `finish()`

The TokenProcessor maintains two important pieces of state:
- `resultCode`: The transformed code being built
- `resultMappings`: Mappings for source maps

Sources: [src/TokenProcessor.ts:17-357]()

## Transformation Process

### Initialization

The transformation process begins with the `transform` function:

1. The code is parsed into tokens using the parser
2. A `SucraseContext` is created with the tokens
3. A `RootTransformer` is initialized with the context and requested transforms
4. The `transform` method is called on the RootTransformer

```mermaid
sequenceDiagram
    participant Client
    participant transform as "transform()"
    participant getSucraseContext as "getSucraseContext()"
    participant Parser as "Parser"
    participant RT as "RootTransformer"
    
    Client->>transform: transform(code, options)
    transform->>getSucraseContext: getSucraseContext(code, options)
    getSucraseContext->>Parser: parse(code, ...)
    Parser-->>getSucraseContext: tokens, scopes
    getSucraseContext->>getSucraseContext: Create TokenProcessor, etc.
    getSucraseContext-->>transform: sucraseContext
    transform->>RT: new RootTransformer(sucraseContext, ...)
    transform->>RT: transform()
    RT-->>transform: result
    transform-->>Client: transformResult
```

Sources: [src/index.ts:35-70]()

### Root Transformer

The `RootTransformer` is the central orchestrator for the transformation process. It:

1. Initializes specialized transformers based on requested transforms
2. Processes tokens sequentially, delegating to appropriate transformers
3. Handles special cases like class declarations
4. Manages prefix and suffix code

During initialization, the RootTransformer creates instances of specialized transformers:

```javascript
// Simplified from RootTransformer constructor
if (!options.disableESTransforms) {
  this.transformers.push(
    new OptionalChainingNullishTransformer(tokenProcessor, this.nameManager),
  );
  // ...more transformers
}

if (transforms.includes("jsx")) {
  this.transformers.push(
    new JSXTransformer(this, tokenProcessor, importProcessor, this.nameManager, options),
  );
  // ...more JSX transformers
}

// Import transformers
// Flow/TypeScript transformers
// Other transformers
```

Sources: [src/transformers/RootTransformer.ts:38-132]()

### Token Processing

The core of the transformation is the token-by-token processing in the `processToken` method:

```javascript
// Simplified from RootTransformer.processToken
processToken(): void {
  if (this.tokens.matches1(tt._class)) {
    this.processClass();
    return;
  }
  for (const transformer of this.transformers) {
    const wasProcessed = transformer.process();
    if (wasProcessed) {
      return;
    }
  }
  this.tokens.copyToken();
}
```

This method:
1. Checks if the current token is a class declaration
2. If so, processes it with special handling
3. Otherwise, tries each transformer to see if it can process the token
4. If no transformer handles it, copies the token as-is

Sources: [src/transformers/RootTransformer.ts:199-211]()

### Class Processing

Classes receive special handling because they may contain fields that need transformation. The `processClass` method:

1. Gets class information using `getClassInfo`
2. Processes the class header
3. Processes the class body, handling fields and methods
4. Adds initializers for class fields

```mermaid
flowchart TD
    start["processClass()"] --> classInfo["Get ClassInfo"]
    classInfo --> needsComma{"Expression or\nNo Name?"}
    needsComma -->|"Yes"| genName["Generate Temp Name"]
    needsComma -->|"No"| header["Process Class Header"]
    genName --> header
    header --> body["Process Class Body"]
    body --> initializers["Add Static Initializers"]
    initializers --> finish["Done"]
```

Sources: [src/transformers/RootTransformer.ts:225-262]()

## Specialized Transformers

Each specialized transformer handles a specific language feature. All transformers implement a common interface:

```typescript
interface Transformer {
  // Process the current token, return true if handled
  process(): boolean;
  
  // Get code to add at the beginning
  getPrefixCode(): string;
  
  // Get code to add at the end
  getSuffixCode(): string;
  
  // Get code to hoist to the top level
  getHoistedCode(): string;
}
```

The main transformers include:

| Transformer | Purpose |
|-------------|---------|
| TypeScriptTransformer | Removes TypeScript types and transforms TypeScript-specific constructs |
| FlowTransformer | Removes Flow types and transforms Flow-specific features (like enums) |
| JSXTransformer | Transforms JSX syntax to function calls |
| ImportTransformer | Transforms ES module imports/exports |
| OptionalChainingTransformer | Transforms optional chaining and nullish coalescing operators |

Each transformer implements its own `process` method that checks if the current token is relevant to its domain and applies the appropriate transformation.

Sources: [src/transformers/FlowTransformer.ts:7-182](), [src/transformers/RootTransformer.ts:38-132]()

### Example: Flow Transformer

The `FlowTransformer` provides a good example of how transformers work:

```javascript
// Simplified from FlowTransformer.process
process(): boolean {
  if (
    this.rootTransformer.processPossibleArrowParamEnd() ||
    this.rootTransformer.processPossibleAsyncArrowWithTypeParams() ||
    this.rootTransformer.processPossibleTypeRange()
  ) {
    return true;
  }
  if (this.tokens.matches1(tt._enum)) {
    this.processEnum();
    return true;
  }
  // More token matching...
  return false;
}
```

This method:
1. First tries some common type-related transformations
2. Checks if the current token is a Flow enum
3. If so, processes it accordingly
4. Returns true if it handled the token, false otherwise

Sources: [src/transformers/FlowTransformer.ts:16-37]()

## Output Generation

After all tokens are processed, the RootTransformer finalizes the output:

1. Adds a "use strict" directive if needed
2. Adds prefix code from each transformer
3. Adds helper functions
4. Adds generated variables
5. Adds hoisted code from each transformer
6. Adds suffix code from each transformer
7. Finishes the token processing and returns the result

The result includes:
- `code`: The transformed code
- `mappings`: Mappings for source maps

Sources: [src/transformers/RootTransformer.ts:135-173]()

## Performance Considerations

Sucrase's transformation pipeline is designed for speed:

1. It works directly with tokens instead of building a full AST
2. It processes tokens sequentially in a single pass
3. It uses targeted transformations rather than general-purpose ones
4. It maintains minimal state during transformation

This approach allows Sucrase to be significantly faster than alternatives like Babel, especially for TypeScript and Flow code.

Sources: [src/index.ts:35-70](), [src/transformers/RootTransformer.ts:135-173]()

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator/generateReadWordTree.ts](generator/generateReadWordTree.ts)
- [generator/generateTokenTypes.ts](generator/generateTokenTypes.ts)
- [src/parser/plugins/flow.ts](src/parser/plugins/flow.ts)
- [src/parser/tokenizer/index.ts](src/parser/tokenizer/index.ts)
- [src/parser/tokenizer/keywords.ts](src/parser/tokenizer/keywords.ts)
- [src/parser/tokenizer/readWordTree.ts](src/parser/tokenizer/readWordTree.ts)
- [src/parser/tokenizer/types.ts](src/parser/tokenizer/types.ts)
- [src/parser/traverser/expression.ts](src/parser/traverser/expression.ts)
- [src/parser/traverser/lval.ts](src/parser/traverser/lval.ts)
- [src/parser/traverser/statement.ts](src/parser/traverser/statement.ts)
- [test/tokens-test.ts](test/tokens-test.ts)

</details>



The Parser System in Sucrase is responsible for transforming source code into a stream of tokens with metadata. Unlike traditional compilers that build a complete Abstract Syntax Tree (AST), Sucrase uses a specialized tokenization approach to optimize for speed. This page describes the parser's architecture, components, and operation, focusing on its role in the transformation pipeline.

For information about the overall transformation pipeline that uses the parser output, see [Core Transformation Pipeline](#2.1).

## Parser Architecture Overview

Sucrase's parser uses a recursive descent approach combined with specialized token handling. The parser differs from traditional compilers by avoiding full AST construction, instead producing a stream of tokens with rich metadata that's sufficient for Sucrase's targeted transformations.

```mermaid
flowchart TD
    input["Input Code"] --> tokenizer["Tokenizer"]
    tokenizer --> tokens["Token Stream with Metadata"]
    
    tokens --> parsers["Parser Components"]
    
    subgraph parsers ["Parser Components"]
        direction TB
        statementParser["Statement Parser"]
        expressionParser["Expression Parser"]
        lvalParser["LVal Parser"]
    end
    
    subgraph extensions ["Language Extensions"]
        direction TB
        flowPlugin["Flow Plugin"]
        tsPlugin["TypeScript Plugin"]
        jsxPlugin["JSX Plugin"]
    end
    
    parsers <--> extensions
    
    tokens --> |"Consumed by"| transformers["Transformation Pipeline"]
```

Sources: [src/parser/traverser/statement.ts:91-98](), [src/parser/traverser/expression.ts:97-110](), [src/parser/traverser/lval.ts:49-80]()

## Tokenization Process

The tokenization process is the first step in parsing. It converts the source code text into a sequence of tokens, each representing a syntactic element like keywords, identifiers, operators, or punctuation.

### Token Object Structure

Each token contains detailed metadata including:

```mermaid
classDiagram
    class Token {
        +type: TokenType
        +contextualKeyword: ContextualKeyword
        +start: number
        +end: number
        +scopeDepth: number
        +isType: boolean
        +identifierRole: IdentifierRole
        +jsxRole: JSXRole
        +shadowsGlobal: boolean
        +isAsyncOperation: boolean
        +contextId: number
        +rhsEndIndex: number
        +isExpression: boolean
        +numNullishCoalesceStarts: number
        +numNullishCoalesceEnds: number
        +isOptionalChainStart: boolean
        +isOptionalChainEnd: boolean
        +subscriptStartIndex: number
        +nullishStartIndex: number
    }
```

Sources: [src/parser/tokenizer/index.ts:108-166]()

### Tokenization Algorithm

The tokenizer reads characters one by one, identifying token boundaries and types:

1. Skip whitespace and comments
2. Identify token start position
3. Determine token type based on the current character
4. Process the token content until its end
5. Record token metadata and add to token stream
6. Continue until end of input

```mermaid
flowchart TD
    start["Start Tokenization"] --> skipSpace["Skip Whitespace/Comments"]
    skipSpace --> checkEOF{"End of File?"}
    checkEOF -->|"Yes"| finish["Finish: EOF Token"]
    checkEOF -->|"No"| readChar["Read Character"]
    readChar --> identifyToken["Identify Token Type"]
    
    identifyToken --> isIdentifier{"Is Identifier Start?"}
    identifyToken --> isNumber{"Is Number?"}
    identifyToken --> isString{"Is String?"}
    identifyToken --> isPunctuation{"Is Punctuation?"}
    identifyToken --> isOperator{"Is Operator?"}
    
    isIdentifier -->|"Yes"| readWord["Read Word"]
    isNumber -->|"Yes"| readNumber["Read Number"]
    isString -->|"Yes"| readString["Read String"]
    isPunctuation -->|"Yes"| processPunctuation["Process Punctuation"]
    isOperator -->|"Yes"| processOperator["Process Operator"]
    
    readWord --> checkKeyword["Check if Keyword"]
    
    readWord --> finishToken["Finish Token"]
    readNumber --> finishToken
    readString --> finishToken
    processPunctuation --> finishToken
    processOperator --> finishToken
    checkKeyword --> finishToken
    
    finishToken --> skipSpace
```

Sources: [src/parser/tokenizer/index.ts:267-286](), [src/parser/tokenizer/index.ts:288-801]()

## Statement Parsing

The statement parser is responsible for handling different types of statements in the code. It uses a recursive descent approach with specialized functions for each statement type.

### Statement Parsing Process

1. Examine the current token to determine statement type
2. Call the appropriate specialized parser
3. Process tokens until the statement is complete
4. Record any scope information

```mermaid
flowchart TD
    parseStatement["parseStatement()"] -->|"First step"| tryPlugins["Try language plugins"]
    tryPlugins --> checkDecorators{"Has decorators?"}
    checkDecorators -->|"Yes"| parseDecorators["Parse decorators"]
    checkDecorators -->|"No"| parseContent["Parse statement content"]
    parseDecorators --> parseContent
    
    parseContent --> switchOnType{"Switch on token type"}
    
    switchOnType -->|"break/continue"| parseBreakContinue["Parse break/continue"]
    switchOnType -->|"debugger"| parseDebugger["Parse debugger"]
    switchOnType -->|"do"| parseDo["Parse do-while"]
    switchOnType -->|"for"| parseFor["Parse for loop"]
    switchOnType -->|"function"| parseFunction["Parse function"]
    switchOnType -->|"class"| parseClass["Parse class"]
    switchOnType -->|"if"| parseIf["Parse if statement"]
    switchOnType -->|"return"| parseReturn["Parse return"]
    switchOnType -->|"switch"| parseSwitch["Parse switch"]
    switchOnType -->|"throw"| parseThrow["Parse throw"]
    switchOnType -->|"try"| parseTry["Parse try-catch"]
    switchOnType -->|"var/let/const"| parseVar["Parse variable declaration"]
    switchOnType -->|"while"| parseWhile["Parse while loop"]
    switchOnType -->|"{"| parseBlock["Parse block"]
    switchOnType -->|";"| parseEmpty["Parse empty statement"]
    switchOnType -->|"export/import"| parseExportImport["Parse export/import"]
    
    switchOnType -->|"Other"| parseExprOrLabel["Parse expression or label"]
```

Sources: [src/parser/traverser/statement.ts:100-259]()

### Statement Types

Sucrase's parser handles various statement types including:

| Statement Type | Function | Description |
|----------------|----------|-------------|
| Block | `parseBlock` | Parses a block of statements enclosed in `{}` |
| Variable | `parseVarStatement` | Parses variable declarations (var, let, const) |
| Empty | `parseEmptyStatement` | Parses empty statements (just a semicolon) |
| Expression | `parseExpression` | Parses expression statements |
| If | `parseIfStatement` | Parses if/else statements |
| For | `parseForStatement` | Parses for loops (including for-in, for-of) |
| While | `parseWhileStatement` | Parses while loops |
| Do | `parseDoStatement` | Parses do-while loops |
| Switch | `parseSwitchStatement` | Parses switch statements |
| Return | `parseReturnStatement` | Parses return statements |
| Break/Continue | `parseBreakContinueStatement` | Parses break/continue statements |
| Try/Catch | `parseTryStatement` | Parses try/catch/finally blocks |
| Function | `parseFunctionStatement` | Parses function declarations |
| Class | `parseClass` | Parses class declarations |
| Import/Export | `parseImport`/`parseExport` | Parses module import/export statements |

Sources: [src/parser/traverser/statement.ts:338-449](), [src/parser/traverser/statement.ts:533-544](), [src/parser/traverser/statement.ts:568-588](), [src/parser/traverser/statement.ts:649-687](), [src/parser/traverser/statement.ts:718-748](), [src/parser/traverser/statement.ts:964-1103](), [src/parser/traverser/statement.ts:1208-1332]()

## Expression Parsing

Expression parsing is more complex than statement parsing because it needs to handle operator precedence. Sucrase uses an approach similar to the Pratt parsing algorithm.

### Expression Parsing Hierarchy

```mermaid
flowchart TD
    parseExpression["parseExpression()"] --> parseMaybeAssign["parseMaybeAssign()"]
    parseMaybeAssign --> parseMaybeConditional["parseMaybeConditional()"]
    parseMaybeConditional --> parseExprOps["parseExprOps()"]
    parseExprOps --> parseMaybeUnary["parseMaybeUnary()"]
    parseMaybeUnary --> parseExprSubscripts["parseExprSubscripts()"]
    parseExprSubscripts --> parseExprAtom["parseExprAtom()"]
    
    parseExprAtom -->|"Literal"| parseLiteral["parseLiteral()"]
    parseExprAtom -->|"Identifier"| parseIdentifier["parseIdentifier()"]
    parseExprAtom -->|"Function"| parseFunctionExpr["parseFunctionExpression()"]
    parseExprAtom -->|"Object"| parseObj["parseObj()"]
    parseExprAtom -->|"Array"| parseArrayExpr["Parse array expression"]
    parseExprAtom -->|"Parenthesized"| parseParenExpr["parseParenExpression()"]
    parseExprAtom -->|"Template"| parseTemplate["parseTemplate()"]
    parseExprAtom -->|"JSX"| parseJSX["jsxParseElement()"]
    parseExprAtom -->|"Class"| parseClassExpr["Parse class expression"]
    parseExprAtom -->|"New"| parseNew["parseNew()"]
```

Sources: [src/parser/traverser/expression.ts:97-110](), [src/parser/traverser/expression.ts:119-152](), [src/parser/traverser/expression.ts:156-171](), [src/parser/traverser/expression.ts:183-234](), [src/parser/traverser/expression.ts:238-269](), [src/parser/traverser/expression.ts:274-287](), [src/parser/traverser/expression.ts:442-596]()

### Operator Precedence Handling

Sucrase handles operator precedence during expression parsing by using a precedence climbing approach:

1. Parse the left operand
2. Check if the current token is an operator with higher precedence than the current context
3. If so, parse the right operand recursively with the operator's precedence
4. Continue this process until no higher-precedence operators are found

```mermaid
flowchart TD
    parseExprOp["parseExprOp(startTokenIndex, minPrec, noIn)"]
    parseExprOp --> checkPrec{"Operator precedence > minPrec?"}
    checkPrec -->|"No"| return["Return"]
    checkPrec -->|"Yes"| consumeOp["Consume operator token"]
    consumeOp --> parseRightSide["Parse right operand"]
    parseRightSide --> recursiveRight["parseExprOp(rhsStartIndex, rightAssoc ? prec-1 : prec, noIn)"]
    recursiveRight --> recursiveLeft["parseExprOp(startTokenIndex, minPrec, noIn)"]
```

Sources: [src/parser/traverser/expression.ts:198-233]()

## LVal (Binding) Parsing

LVal (Left Value) parsing handles the parsing of destructuring patterns and binding identifiers in variable declarations, function parameters, etc.

```mermaid
flowchart TD
    parseBindingAtom["parseBindingAtom(isBlockScope)"] --> checkType{"Token type?"}
    checkType -->|"name"| parseBindingIdentifier["parseBindingIdentifier(isBlockScope)"]
    checkType -->|"["| parseArrayBinding["Parse array binding pattern"]
    checkType -->|"{"| parseObjBinding["parseObj(true, isBlockScope)"]
    
    parseBindingList["parseBindingList(close, isBlockScope, allowEmpty)"] --> loop["For each binding element"]
    loop --> parseElement{"Element type?"}
    parseElement -->|"Spread"| parseRest["parseRest(isBlockScope)"]
    parseElement -->|"Other"| parseAssignableListItem["parseAssignableListItem()"]
    
    parseAssignableListItem --> parseMaybeDefault["parseMaybeDefault(isBlockScope)"]
    parseMaybeDefault --> checkEq{"Has '='?"}
    checkEq -->|"Yes"| parseDefaultValue["Parse default value"]
```

Sources: [src/parser/traverser/lval.ts:27-30](), [src/parser/traverser/lval.ts:37-47](), [src/parser/traverser/lval.ts:50-79](), [src/parser/traverser/lval.ts:82-121](), [src/parser/traverser/lval.ts:124-138](), [src/parser/traverser/lval.ts:149-159]()

## Language Extensions

Sucrase's parser has a plugin architecture that allows it to handle different language extensions (TypeScript, Flow, JSX) without bloating the core parser.

### Extension Integration

```mermaid
flowchart TD
    statement["Statement Parser"] -->|"Check plugin"| tsEnabled{"isTypeScriptEnabled?"}
    statement -->|"Check plugin"| flowEnabled{"isFlowEnabled?"}
    
    tsEnabled -->|"Yes"| tryTsStatement["tsTryParseStatementContent()"]
    flowEnabled -->|"Yes"| tryFlowStatement["flowTryParseStatement()"]
    
    expression["Expression Parser"] -->|"Check plugin"| tsExpression{"isTypeScriptEnabled?"}
    expression -->|"Check plugin"| flowExpression{"isFlowEnabled?"}
    
    tsExpression -->|"Yes"| tsParseMaybeAssign["tsParseMaybeAssign()"]
    flowExpression -->|"Yes"| flowParseMaybeAssign["flowParseMaybeAssign()"]
    
    tokenizer["Tokenizer"] -->|"Check plugin"| jsxEnabled{"isJSXEnabled?"}
    
    jsxEnabled -->|"Yes"| jsxReadToken["Handle JSX syntax in readToken()"]
```

Sources: [src/parser/traverser/statement.ts:108-117](), [src/parser/traverser/statement.ts:120-124](), [src/parser/traverser/expression.ts:119-126](), [src/parser/plugins/flow.ts:715-816](), [src/parser/traverser/expression.ts:453-457]()

### Flow Type System Support

The Flow plugin extends the parser to handle Flow type annotations including:

- Type annotations on variables, parameters, and return types
- Interface and type alias declarations
- Generic type parameters
- Object types, union and intersection types
- Type imports and exports

Sources: [src/parser/plugins/flow.ts:57-710]()

## Scope Tracking

Sucrase's parser tracks scope information during parsing, which is essential for correct variable handling and transformation.

### Scope Types

The parser distinguishes between different types of scopes:

- Global scope (top-level)
- Function scope
- Block scope (let/const declarations)
- Class scope

### Scope Implementation

```mermaid
flowchart TD
    parseTopLevel["parseTopLevel()"] --> createRootScope["Create root scope"]
    
    parseFunction["parseFunction()"] --> pushScopeDepth["state.scopeDepth++"]
    parseFunction --> createScope["Create function scope"]
    
    parseBlock["parseBlock()"] --> increaseDepth["state.scopeDepth++"]
    parseBlock --> parseBlockBody["parseBlockBody()"]
    parseBlock --> createBlockScope["Create block scope"]
    parseBlock --> decreaseDepth["state.scopeDepth--"]
    
    parseVarDecl["Parse variable declaration"] --> markBinding["Mark binding identifier"]
    markBinding --> checkScopeDepth{"scopeDepth == 0?"}
    checkScopeDepth -->|"Yes"| markTopLevel["Mark as TopLevelDeclaration"]
    checkScopeDepth -->|"No"| checkIsBlockScope{"isBlockScope?"}
    checkIsBlockScope -->|"Yes"| markBlockScoped["Mark as BlockScopedDeclaration"]
    checkIsBlockScope -->|"No"| markFunctionScoped["Mark as FunctionScopedDeclaration"]
```

Sources: [src/parser/traverser/statement.ts:91-98](), [src/parser/traverser/statement.ts:649-687](), [src/parser/traverser/statement.ts:568-582](), [src/parser/traverser/lval.ts:37-47]()

## Token Stream Output

The parser's output is a stream of tokens with rich metadata that the transformation pipeline uses to perform the necessary code transformations.

### Example Token Stream

For the input code:
```javascript
function greet(name: string): string {
  return `Hello, ${name}!`;
}
```

The parser would generate tokens like:

| Token | Type | Start | End | Other Metadata |
|-------|------|-------|-----|---------------|
| function | _function | 0 | 8 | keyword |
| greet | name | 9 | 14 | identifierRole: TopLevelDeclaration |
| ( | parenL | 14 | 15 | |
| name | name | 15 | 19 | identifierRole: FunctionScopedDeclaration |
| : | colon | 19 | 20 | isType: true |
| string | name | 21 | 27 | isType: true |
| ) | parenR | 27 | 28 | |
| : | colon | 28 | 29 | isType: true |
| string | name | 30 | 36 | isType: true |
| { | braceL | 37 | 38 | contextId: 1 |
| return | _return | 41 | 47 | keyword |
| ` | backQuote | 48 | 49 | |
| Hello, | template | 49 | 56 | |
| ${ | dollarBraceL | 56 | 58 | |
| name | name | 58 | 62 | identifierRole: Access |
| } | braceR | 62 | 63 | |
| ! | template | 63 | 64 | |
| ` | backQuote | 64 | 65 | |
| ; | semi | 65 | 66 | |
| } | braceR | 67 | 68 | contextId: 1 |

This token stream contains all the information needed for Sucrase's transformation system to efficiently process the code.

Sources: [src/parser/tokenizer/index.ts:111-166](), [test/tokens-test.ts:11-40]()

## Performance Optimizations

Sucrase's parser is designed for speed, with several optimizations:

1. **No Full AST Construction**: Unlike traditional parsers, Sucrase doesn't build a complete AST, saving memory and processing time.

2. **Tokens with Rich Metadata**: Instead of an AST, tokens carry all the information needed for transformations.

3. **Fast Tokenizer**: The tokenizer is highly optimized, using character code comparisons rather than regular expressions.

4. **Specialized Token Classes**: Different token types have different behaviors, optimized for their specific use cases.

5. **Fast Keyword Recognition**: Uses a generated lookup tree for fast keyword identification.

Sources: [generator/generateReadWordTree.ts:112-159](), [src/parser/tokenizer/index.ts:266-286]()

## Conclusion

Sucrase's Parser System is a highly optimized component that converts source code into a token stream with rich metadata. Unlike traditional compilers that build a complete AST, Sucrase's parser focuses on generating just enough information for its targeted transformations, which contributes to its speed advantage.

The parser's architecture includes a tokenizer, specialized parsers for different language constructs, and plugin support for language extensions like TypeScript, Flow, and JSX. It also tracks scope information, which is crucial for correct variable handling during transformation.

Understanding the Parser System is essential for understanding how Sucrase achieves its performance goals while supporting modern JavaScript features and language extensions.

---

# Page: Helper System

# Helper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HelperManager.ts](src/HelperManager.ts)
- [src/transformers/OptionalChainingNullishTransformer.ts](src/transformers/OptionalChainingNullishTransformer.ts)
- [src/transformers/TypeScriptTransformer.ts](src/transformers/TypeScriptTransformer.ts)
- [src/util/getClassInfo.ts](src/util/getClassInfo.ts)
- [src/util/isAsyncOperation.ts](src/util/isAsyncOperation.ts)
- [src/util/isIdentifier.ts](src/util/isIdentifier.ts)
- [test/prefixes.ts](test/prefixes.ts)
- [test/types-test.ts](test/types-test.ts)

</details>



The Helper System in Sucrase is responsible for managing and injecting utility functions that enable transformed code to work correctly. These helper functions implement modern JavaScript features like optional chaining and nullish coalescing, as well as providing utilities for module transformation and interoperability. The Helper System ensures that these utility functions are only included when needed, keeping the transformed code size minimal.

Sources: [src/HelperManager.ts:3-176]()

## Overview and Architecture

The Helper System is an essential component of Sucrase's transformation pipeline. When transformers like the Optional Chaining Transformer or Import Transformer encounter syntax that requires special handling, they request helper functions from the Helper System. These helpers are then injected into the output code to ensure the transformed code works as expected.

```mermaid
flowchart TD
    subgraph "Transformation Process"
        InputCode["Input Code"] --> TokenProcessor
        TokenProcessor --> RootTransformer

        RootTransformer --> JSXTransformer
        RootTransformer --> ImportTransformer
        RootTransformer --> OptionalChainingTransformer
        RootTransformer --> TypeScriptTransformer
        RootTransformer --> FlowTransformer
        
        JSXTransformer & ImportTransformer & OptionalChainingTransformer --> HelperManager
    end

    subgraph "Helper System"
        HelperManager["HelperManager Class"] --> HelperDefinitions["Helper Function Definitions"]
        HelperManager --> NameManager["Name Manager"]
        HelperManager --> CodeGeneration["Helper Code Generation"]
    end

    JSXTransformer -- "getHelperName()" --> HelperManager
    ImportTransformer -- "getHelperName()" --> HelperManager
    OptionalChainingTransformer -- "getHelperName()" --> HelperManager
    
    CodeGeneration --> OutputCode["Final Output Code"]
```

Sources: [src/HelperManager.ts:130-176](), [src/transformers/OptionalChainingNullishTransformer.ts:1-155]()

## HelperManager Class

The `HelperManager` class is the central component of the Helper System. It maintains a collection of helper functions and provides methods to access them. The class is responsible for:

1. Tracking which helpers are needed in the transformed code
2. Generating unique names for helpers to avoid conflicts
3. Emitting the code for all required helpers

```mermaid
classDiagram
    class HelperManager {
        -helperNames: Object
        -createRequireName: string|null
        -nameManager: NameManager
        +constructor(nameManager: NameManager)
        +getHelperName(baseName: string): string
        +emitHelpers(): string
    }
    
    class NameManager {
        +claimFreeName(name: string): string
    }
    
    HelperManager --> NameManager: uses
```

When a transformer needs a helper function, it calls the `getHelperName()` method, which returns a unique name for the requested helper. If the helper hasn't been requested before, it registers the helper as needed and claims a free variable name for it using the `NameManager`.

Sources: [src/HelperManager.ts:130-143]()

## Helper Function Definitions

The Helper System contains a collection of predefined helper functions in the `HELPERS` object. These helpers are stored as template strings and are categorized into several groups:

### Module System Helpers
- `require` - Creates a require function for ESM code
- `interopRequireWildcard` - Handles wildcard imports (`import * as x from 'y'`)
- `interopRequireDefault` - Handles default imports (`import x from 'y'`)
- `createNamedExportFrom` - Handles named exports from modules
- `createStarExport` - Implements star exports (`export * from 'y'`)

### JavaScript Language Feature Helpers
- `nullishCoalesce` - Implements the nullish coalescing operator (`??`)
- `asyncNullishCoalesce` - Async version of nullish coalescing
- `optionalChain` - Implements optional chaining operator (`.?`)
- `asyncOptionalChain` - Async version of optional chaining
- `optionalChainDelete` - Handles delete operations with optional chaining
- `asyncOptionalChainDelete` - Async version of delete with optional chaining

```mermaid
flowchart TD
    HELPERS["HELPERS Object"] --> ModuleHelpers["Module System Helpers"]
    HELPERS --> LanguageHelpers["Language Feature Helpers"]
    
    ModuleHelpers --> require["require Helper"]
    ModuleHelpers --> interopRequireDefault["interopRequireDefault Helper"]
    ModuleHelpers --> interopRequireWildcard["interopRequireWildcard Helper"]
    ModuleHelpers --> createNamedExportFrom["createNamedExportFrom Helper"]
    ModuleHelpers --> createStarExport["createStarExport Helper"]
    
    LanguageHelpers --> nullishCoalesce["nullishCoalesce Helper"]
    LanguageHelpers --> asyncNullishCoalesce["asyncNullishCoalesce Helper"]
    LanguageHelpers --> optionalChain["optionalChain Helper"]
    LanguageHelpers --> asyncOptionalChain["asyncOptionalChain Helper"]
    LanguageHelpers --> optionalChainDelete["optionalChainDelete Helper"]
    LanguageHelpers --> asyncOptionalChainDelete["asyncOptionalChainDelete Helper"]
    
    optionalChainDelete --> optionalChain
    asyncOptionalChainDelete --> asyncOptionalChain
```

Sources: [src/HelperManager.ts:3-128](), [test/prefixes.ts:1-47]()

## Helper Usage in Transformers

Several transformers in Sucrase utilize the Helper System to implement modern JavaScript features. Here's how they interact:

### Optional Chaining and Nullish Coalescing

The `OptionalChainingNullishTransformer` transforms optional chaining (`?.`) and nullish coalescing (`??`) operators into equivalent JavaScript that works in environments that don't support these features. It requests helper functions from the `HelperManager` to do this.

For example, code like `obj?.prop` gets transformed into something like:
```javascript
_optionalChain([obj, 'optionalAccess', _x => _x.prop])
```

Where `_optionalChain` is a helper function injected by the Helper System.

```mermaid
sequenceDiagram
    participant Transformer as OptionalChainingNullishTransformer
    participant TokenProcessor
    participant Helper as HelperManager
    
    Transformer->>TokenProcessor: process token with "?."
    Transformer->>Helper: getHelperName("optionalChain")
    Helper-->>Transformer: "_optionalChain"
    Transformer->>TokenProcessor: replace token with helper call
    
    Note over Transformer,Helper: Later during code generation
    
    Helper->>Helper: emitHelpers()
    Helper-->>TokenProcessor: Insert helper function definitions
```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:1-155](), [src/util/isAsyncOperation.ts:1-38]()

### Import/Export Transformations

The Import/Export Transformer uses helpers to implement module interoperability between ES Modules and CommonJS. For example, when transforming `import defaultExport from 'module'` to CommonJS, it uses the `interopRequireDefault` helper.

## Helper Generation Process

The process of adding helpers to the output code involves these steps:

1. Transformers request helper functions by calling `helperManager.getHelperName(helperName)`
2. The Helper Manager records which helpers are needed
3. After all transformations are complete, `helperManager.emitHelpers()` is called to generate code for all required helpers
4. The generated helper code is prepended to the output

### Helper Dependency Resolution

Some helpers depend on other helpers. For example, `optionalChainDelete` depends on `optionalChain`. The `emitHelpers()` method handles these dependencies automatically:

```javascript
if (this.helperNames.optionalChainDelete) {
  this.getHelperName("optionalChain");
}
if (this.helperNames.asyncOptionalChainDelete) {
  this.getHelperName("asyncOptionalChain");
}
```

This ensures that all required dependencies are included in the output.

Sources: [src/HelperManager.ts:145-175]()

## Example: Optional Chaining Transformation

Let's look at how the Helper System enables the transformation of optional chaining. When the `OptionalChainingNullishTransformer` encounters code like `obj?.prop`:

1. It determines if the operation contains any `await` statements using `isAsyncOperation`
2. Based on this, it requests either `optionalChain` or `asyncOptionalChain` from the Helper Manager
3. It transforms the code into a function call using the helper
4. The Helper Manager includes the appropriate helper function in the output

The transformation preserves the semantics of optional chaining, including short-circuiting when encountering null/undefined values.

For comparison, here's a table showing how different optional chaining expressions are transformed:

| Original Code | Transformed Code (using helpers) |
|--------------|----------------------------------|
| `obj?.prop` | `_optionalChain([obj, 'optionalAccess', _x => _x.prop])` |
| `obj?.[key]` | `_optionalChain([obj, 'optionalAccess', _x => _x[key]])` |
| `func?.()` | `_optionalChain([func, 'optionalCall', _x => _x()])` |
| `obj?.prop?.method?.()` | Complex nested chain of `_optionalChain` calls |

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:15-92](), [test/prefixes.ts:26-43]()

## Helper System Test Support

The test suite contains predefined versions of the helper functions in `test/prefixes.ts`. These are used to verify that transformations generate the correct output. For example:

```javascript
export const OPTIONAL_CHAIN_PREFIX = ` function _optionalChain(ops) { 
let lastAccessLHS = undefined; let value = ops[0]; let i = 1; 
while (i < ops.length) { 
const op = ops[i]; const fn = ops[i + 1]; i += 2; 
if ((op === 'optionalAccess' || op === 'optionalCall') && value == null) { return undefined; } 
if (op === 'access' || op === 'optionalAccess') { lastAccessLHS = value; value = fn(value); } 
else if (op === 'call' || op === 'optionalCall') { 
value = fn((...args) => value.call(lastAccessLHS, ...args)); lastAccessLHS = undefined; 
} } return value; }`;
```

This testing approach ensures that the helper functions behave as expected and that transformations correctly use these helpers.

Sources: [test/prefixes.ts:26-43](), [test/types-test.ts:1-534]()

---

# Page: Language Transformations

# Language Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CJSImportProcessor.ts](src/CJSImportProcessor.ts)
- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/parser/plugins/jsx/index.ts](src/parser/plugins/jsx/index.ts)
- [src/parser/plugins/typescript.ts](src/parser/plugins/typescript.ts)
- [src/transformers/CJSImportTransformer.ts](src/transformers/CJSImportTransformer.ts)
- [src/transformers/ESMImportTransformer.ts](src/transformers/ESMImportTransformer.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/JSXTransformer.ts](src/transformers/JSXTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [test/flow-test.ts](test/flow-test.ts)
- [test/imports-test.ts](test/imports-test.ts)
- [test/jsx-test.ts](test/jsx-test.ts)
- [test/sucrase-test.ts](test/sucrase-test.ts)
- [test/typescript-test.ts](test/typescript-test.ts)
- [test/util.ts](test/util.ts)

</details>



## Purpose and Scope

This page documents the language transformations available in Sucrase, which convert modern JavaScript syntax and language extensions into standard JavaScript that can run in various environments. These transformations focus on removing type annotations (TypeScript, Flow), converting JSX, and handling module imports/exports as needed.

Sucrase is designed to be fast and focused on specific transformations rather than being a full-featured transpiler. For information about the overall architecture and transformation pipeline, see [Architecture](#2) and [Core Transformation Pipeline](#2.1).

## Transformation Overview

Sucrase provides several language transformations that can be selectively enabled based on your project needs:

```mermaid
flowchart TD
    src["Source Code"] --> token["Token Stream"]
    token --> trans["RootTransformer"]
    
    trans --> ts["TypeScriptTransformer"]
    trans --> flow["FlowTransformer"]
    trans --> jsx["JSXTransformer"]
    trans --> imp["Import/Export Transformer"]
    trans --> opt["OptionalChainingTransformer"]
    trans --> react["ReactDisplayNameTransformer"]
    
    ts & flow & jsx & imp & opt & react --> out["Transformed JavaScript"]
```

Each transformer is specialized to handle a specific language feature or syntax, and they're applied as needed based on the enabled transformations.

Sources: [src/transformers/RootTransformer.ts:28-133]()

## TypeScript Transformation

The TypeScript transformer removes TypeScript-specific syntax to produce standard JavaScript code that can run in any JavaScript environment.

```mermaid
flowchart TD
    input["TypeScript Code"] --> types["Remove Type Annotations"]
    types --> interfaces["Remove Interfaces/Type Aliases"]
    interfaces --> modifiers["Remove Access Modifiers"]
    modifiers --> enums["Transform Enums to Objects"]
    enums --> fields["Process Class Fields"]
    fields --> output["JavaScript Code"]
```

### Type Annotations Removal

The TypeScript transformer removes:

- Type annotations (`x: number`)
- Type assertions (`as string`, `<number>x`)
- Non-null assertions (`x!`)
- Interfaces and type aliases
- Type parameters in generics (`<T>`)
- Type-only imports

Example transformations:

| TypeScript | JavaScript |
|------------|------------|
| `function foo(x: number): string { ... }` | `function foo(x) { ... }` |
| `const x = value as string;` | `const x = value;` |
| `interface User { id: number; }` | *removed entirely* |

Sources: [test/typescript-test.ts:44-67](), [test/typescript-test.ts:309-331]()

### Access Modifiers

TypeScript access modifiers such as `public`, `private`, and `protected` are removed from class properties and methods:

```typescript
class Person {
  private name: string;
  public getGreeting(): string {
    return `Hello, ${this.name}!`;
  }
}
```

Becomes:

```javascript
class Person {
  
  getGreeting() {
    return `Hello, ${this.name}!`;
  }
}
```

Sources: [test/typescript-test.ts:70-89](), [test/typescript-test.ts:991-1006]()

### Class Field Transformations

TypeScript class fields are transformed into code that works in environments that don't support class fields natively:

```typescript
class Counter {
  count = 0;
  increment() {
    this.count++;
  }
}
```

Becomes:

```javascript
class Counter {
  constructor() { Counter.prototype.__init.call(this); }
  __init() {this.count = 0}
  increment() {
    this.count++;
  }
}
```

Static fields are also transformed appropriately:

```typescript
class Config {
  static version = "1.0.0";
}
```

Becomes:

```javascript
class Config {
  static __initStatic() {this.version = "1.0.0"}
} Config.__initStatic();
```

Sources: [test/typescript-test.ts:91-109](), [test/typescript-test.ts:327-340](), [src/transformers/RootTransformer.ts:225-264]()

### Enum Transformation

TypeScript enums are transformed into JavaScript objects with bidirectional mappings:

```typescript
enum Direction {
  Up,
  Down,
  Left,
  Right
}
```

Becomes:

```javascript
var Direction; (function (Direction) {
  const Up = 0; Direction[Direction["Up"] = Up] = "Up";
  const Down = Up + 1; Direction[Direction["Down"] = Down] = "Down";
  const Left = Down + 1; Direction[Direction["Left"] = Left] = "Left";
  const Right = Left + 1; Direction[Direction["Right"] = Right] = "Right";
})(Direction || (Direction = {}));
```

String enums are also supported with a slightly different output format:

```typescript
enum LogLevel {
  Error = "ERROR",
  Warn = "WARN",
  Info = "INFO"
}
```

Becomes:

```javascript
var LogLevel; (function (LogLevel) {
  const Error = "ERROR"; LogLevel["Error"] = Error;
  const Warn = "WARN"; LogLevel["Warn"] = Warn;
  const Info = "INFO"; LogLevel["Info"] = Info;
})(LogLevel || (LogLevel = {}));
```

Sources: [test/typescript-test.ts:537-553](), [test/typescript-test.ts:557-571](), [test/typescript-test.ts:828-843]()

### Type-Only Import Removal

Imports that are only used for types are removed to avoid runtime errors:

```typescript
import type {User} from './types';
import {getData} from './api';

function getUser(): User {
  return getData();
}
```

Becomes:

```javascript
import {getData} from './api';

function getUser() {
  return getData();
}
```

Imports with both type and value usage are preserved but with the type imports removed:

```typescript
import {type User, getData} from './api';

function getUser(): User {
  return getData();
}
```

Becomes:

```javascript
import {getData} from './api';

function getUser() {
  return getData();
}
```

Sources: [test/typescript-test.ts:429-462](), [test/typescript-test.ts:896-906]()

## Flow Transformation

The Flow transformer removes Flow type annotations and transforms Flow-specific syntax:

```mermaid
flowchart TD
    input["Flow Code"] --> types["Remove Flow Type Annotations"]
    types --> imports["Remove Type Imports"]
    imports --> enums["Transform Flow Enums"]
    enums --> output["JavaScript Code"]
```

### Flow Type Removal

The Flow transformer removes:
- Flow type annotations (`x: number`)
- Type imports (`import type`, `import {type X}`)
- Flow-specific syntax like exact object types (`{| x: number |}`)
- Internal slots (`[[slot]]`)

Example:

```javascript
type User = {|
  id: number,
  name: string
|};

function getUserName(user: User): string {
  return user.name;
}
```

Becomes:

```javascript
function getUserName(user) {
  return user.name;
}
```

Sources: [test/flow-test.ts:130-141](), [test/flow-test.ts:384-393](), [test/flow-test.ts:425-439]()

### Flow Enum Transformation

Flow enums are transformed to use the "flow-enums-runtime" library:

```javascript
enum Colors {
  Red,
  Green,
  Blue
}
```

Becomes:

```javascript
const Colors = require("flow-enums-runtime").Mirrored([
  "Red",
  "Green",
  "Blue"
]);
```

Symbol enums are also supported:

```javascript
enum Colors of symbol {
  Red,
  Green,
  Blue
}
```

Becomes:

```javascript
const Colors = require("flow-enums-runtime")({
  Red: Symbol("Red"),
  Green: Symbol("Green"),
  Blue: Symbol("Blue")
});
```

Sources: [test/flow-test.ts:577-608](), [test/flow-test.ts:610-625](), [src/transformers/FlowTransformer.ts:86-157]()

### Flow Type Directives

`@flow` directives are removed from comments:

```javascript
/* @flow */
function foo() {}
```

Becomes:

```javascript
/*  */
function foo() {}
```

Sources: [test/flow-test.ts:314-332]()

## JSX Transformation

The JSX transformer converts JSX syntax to function calls, supporting both "classic" and "automatic" JSX runtimes:

```mermaid
flowchart TD
    input["JSX Code"] --> runtime["Detect JSX Runtime"]
    runtime -- "classic runtime" --> classic["React.createElement"]
    runtime -- "automatic runtime" --> auto["jsx/jsxs Functions"]
    
    classic --> dev1["Add Development Props (if in dev mode)"]
    auto --> dev2["Add Development Properties (if in dev mode)"]
    
    dev1 & dev2 --> output["JavaScript Code"]
```

### Classic JSX Runtime

In the classic runtime, JSX is transformed to `React.createElement` calls:

```jsx
<div className="greeting">Hello, {name}!</div>
```

Becomes:

```javascript
React.createElement('div', { className: "greeting" }, "Hello, ", name, "!");
```

In development mode, additional debugging information is added:

```javascript
React.createElement('div', { 
  className: "greeting",
  __self: this, 
  __source: {fileName: _jsxFileName, lineNumber: 2}
}, "Hello, ", name, "!");
```

Sources: [test/jsx-test.ts:64-90](), [src/transformers/JSXTransformer.ts:184-232]()

### Automatic JSX Runtime

In the automatic runtime (introduced in React 17), JSX is transformed to calls to `jsx` and `jsxs` functions:

```jsx
<div className="greeting">Hello, {name}!</div>
```

Becomes:

```javascript
import {jsxs as _jsxs} from 'react/jsx-runtime';
_jsxs('div', { 
  className: "greeting", 
  children: ["Hello, ", name, "!"] 
});
```

In development mode, the code uses `jsxDEV` with additional debugging information:

```javascript
import {jsxDEV as _jsxDEV} from 'react/jsx-dev-runtime';
_jsxDEV('div', { 
  className: "greeting", 
  children: ["Hello, ", name, "!"] 
}, void 0, true, {
  fileName: _jsxFileName, 
  lineNumber: 2
}, this);
```

Sources: [test/jsx-test.ts:93-143](), [src/transformers/JSXTransformer.ts:124-173]()

### JSX Fragment Support

JSX fragments (`<>...</>`) are transformed appropriately:

```jsx
<>
  <div>First item</div>
  <div>Second item</div>
</>
```

Classic runtime:
```javascript
React.createElement(React.Fragment, null, 
  React.createElement('div', null, "First item"), 
  React.createElement('div', null, "Second item")
);
```

Automatic runtime:
```javascript
import {jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment} from 'react/jsx-runtime';
_jsxs(_Fragment, {
  children: [
    _jsx('div', { children: "First item" }),
    _jsx('div', { children: "Second item" })
  ]
});
```

Sources: [test/jsx-test.ts:147-190](), [src/transformers/JSXTransformer.ts:532-596]()

## Imports/Exports Transformation

The Imports/Exports transformer converts ES modules syntax to CommonJS when targeting CommonJS environments. Sucrase provides two transformers for this:

- `CJSImportTransformer`: Transforms ES modules to CommonJS
- `ESMImportTransformer`: Preserves ES modules but handles type imports

```mermaid
flowchart TD
    input["ES Module Code"] --> target["Target Format"]
    
    target -- "CommonJS" --> cjs["CJSImportTransformer"]
    target -- "ESM" --> esm["ESMImportTransformer"]
    
    cjs --> parse["Parse Imports/Exports"]
    parse --> process["Transform to require/exports"]
    process --> helpers["Inject Helper Functions"]
    helpers --> output1["CommonJS Code"]
    
    esm --> prune["Prune Type-Only Imports"]
    prune --> output2["ESM Code without Types"]
```

### CommonJS Transform

When targeting CommonJS, ES module syntax is transformed to use CommonJS:

```javascript
import defaultExport from 'module';
import {namedExport} from 'module';
export const value = 42;
export default function() { return value; }
```

Becomes:

```javascript
"use strict";
Object.defineProperty(exports, "__esModule", {value: true});
var _module = require('module'); 
var _module2 = _interopRequireDefault(_module);

const value = 42; exports.value = value;
exports.default = function() { return value; }

function _interopRequireDefault(obj) {
  return obj && obj.__esModule ? obj : { default: obj };
}
```

Sources: [test/imports-test.ts:12-21](), [test/imports-test.ts:75-102](), [test/imports-test.ts:275-295](), [src/transformers/CJSImportTransformer.ts:65-80]()

### ESM Type Import Pruning

When preserving ES modules, the `ESMImportTransformer` removes type-only imports:

```javascript
import type {User} from './types';
import {getData, type UserRole} from './api';
```

Becomes:

```javascript
import {getData} from './api';
```

Sources: [test/imports-test.ts:1360-1374](), [src/transformers/ESMImportTransformer.ts:155-185]()

### Dynamic Import Handling

Dynamic imports (`import()`) can be preserved or transformed based on configuration:

With `preserveDynamicImport: false`:
```javascript
async function loadModule() {
  const module = await import('./module');
}
```

Becomes:
```javascript
async function loadModule() {
  const module = await Promise.resolve().then(() => _interopRequireWildcard(require('./module')));
}
```

Sources: [test/imports-test.ts:1126-1136](), [test/imports-test.ts:1156-1174](), [src/transformers/CJSImportTransformer.ts:124-145]()

## Optional Chaining & Nullish Coalescing Transformation

The `OptionalChainingNullishTransformer` converts optional chaining (`?.`) and nullish coalescing (`??`) operators to equivalent code that works in environments that don't support these features.

```mermaid
flowchart TD
    input["Code with ?. and ??"] --> processor["TokenProcessor"]
    processor --> detect["Detect Operators"]
    detect --> transform["Transform to Helper Functions"]
    transform --> inject["Inject Helper Code"]
    inject --> output["Compatible JavaScript"]
```

### Optional Chaining Transformation

Optional chaining is transformed using helper functions:

```javascript
const value = obj?.prop?.method?.();
```

Becomes:
```javascript
const _optionalChain = (ops) => { /* implementation */ };
const value = _optionalChain([obj, 'optionalAccess', _ => _.prop, 
  'optionalAccess', _ => _.method, 'optionalCall', _ => _()]);
```

Sources: [test/sucrase-test.ts:917-935](), [src/TokenProcessor.ts:268-284]()

### Nullish Coalescing Transformation

Nullish coalescing is also transformed with helper functions:

```javascript
const value = a ?? b;
```

Becomes:
```javascript
const _nullishCoalesce = (a, b) => a != null ? a : b();
const value = _nullishCoalesce(a, () => ( b));
```

The helpers ensure correct behavior even with falsy values that aren't `null` or `undefined`:

```javascript
[undefined ?? 7, null ?? 7, 0 ?? 7, false ?? 7, '' ?? 7]
```

Correctly evaluates to:
```javascript
[7, 7, 0, false, ""]
```

Sources: [test/sucrase-test.ts:936-950](), [src/TokenProcessor.ts:268-278]()

## Enabling Transformations

Transformations can be enabled by specifying them in the `transforms` array when using Sucrase:

```javascript
const {transform} = require('sucrase');

const result = transform(code, {
  transforms: ['typescript', 'jsx', 'imports'],
  // Additional options can be specified
});
```

Available transformations:
- `typescript`: Remove TypeScript syntax
- `flow`: Remove Flow syntax
- `jsx`: Transform JSX to function calls
- `imports`: Transform ES modules to CommonJS
- `react-hot-loader`: Add React Hot Loader support

Additional options can control specific behavior, such as:
- `jsxRuntime`: "classic" or "automatic" (React 17+)
- `production`: Whether to include development-only code
- `jsxImportSource`: Import source for automatic JSX runtime
- `preserveDynamicImport`: Whether to keep import() expressions intact

Sources: [src/transformers/RootTransformer.ts:38-133](), [test/jsx-test.ts:21-46]()

---

# Page: TypeScript Transformation

# TypeScript Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/plugins/typescript.ts](src/parser/plugins/typescript.ts)
- [src/transformers/TypeScriptTransformer.ts](src/transformers/TypeScriptTransformer.ts)
- [src/util/getClassInfo.ts](src/util/getClassInfo.ts)
- [src/util/isIdentifier.ts](src/util/isIdentifier.ts)
- [test/sucrase-test.ts](test/sucrase-test.ts)
- [test/types-test.ts](test/types-test.ts)
- [test/typescript-test.ts](test/typescript-test.ts)

</details>



This page documents how Sucrase transforms TypeScript code into standard JavaScript. The TypeScript transformer removes type annotations, transforms TypeScript-specific features like enums and access modifiers, and processes special syntax like non-null assertions and parameter properties.

For information about Flow type transformation, which handles similar type system syntax, see [Flow Transformation](#3.2).

## Purpose and Scope

The TypeScript transformation in Sucrase is focused on quick transformation rather than complete compatibility:

1. Removing TypeScript type annotations and type assertions
2. Removing type-only declarations (interfaces, type aliases, etc.)
3. Transforming TypeScript-specific features (enums, parameter properties)
4. Processing class fields with initializers
5. Removing TypeScript modifiers (public, private, readonly, etc.)

Unlike TypeScript's compiler (tsc), Sucrase does not perform type checking or emit declaration files (.d.ts), enabling significantly faster compilation times.

## TypeScript Transformation Process

### High-Level Overview

The TypeScript transformation is handled by the `TypeScriptTransformer` class, which operates on a token stream produced by the parser.

```mermaid
flowchart TD
    SourceCode["TypeScript Source Code"] --> Parser["Parser with TypeScript Plugin"]
    Parser --> TokenStream["Token Stream with Type Information"]
    
    TokenStream --> RootTransformer["RootTransformer"]
    RootTransformer --> |"orchestrates"| TSTransformer["TypeScriptTransformer"]
    
    TSTransformer --> |"removes"| RemoveTypes["Remove Type Annotations"]
    TSTransformer --> |"transforms"| TransformEnums["Transform Enums to JS Objects"]
    TSTransformer --> |"removes"| RemoveModifiers["Remove Access Modifiers"]
    TSTransformer --> |"removes"| RemoveInterfaces["Remove Interfaces/Type Aliases"]
    
    RootTransformer --> |"delegates class handling"| GetClassInfo["getClassInfo Utility"]
    GetClassInfo --> |"extracts"| ClassFields["Process Class Fields"]
    
    RemoveTypes & TransformEnums & RemoveModifiers & RemoveInterfaces & ClassFields --> JSCode["JavaScript Code"]
```

Sources: 
- [src/transformers/TypeScriptTransformer.ts:8-15]()
- [src/parser/plugins/typescript.ts:1-56]()

### TypeScriptTransformer Implementation

The core of the transformation is implemented in the `TypeScriptTransformer` class, which extends the base `Transformer` class. The main entry point is the `process()` method:

```mermaid
flowchart TD
    Start["TypeScriptTransformer.process()"] --> CheckTypeOperations["Check for type-related operations"]
    CheckTypeOperations -->|"Handled"| ReturnTrue1["Return true"]
    CheckTypeOperations -->|"Not handled"| CheckModifier{"Check if token is a modifier"}
    
    CheckModifier -->|"Public/Private/Protected/Abstract/Readonly/Override/NonNull"| RemoveToken["Remove token"]
    RemoveToken --> ReturnTrue2["Return true"]
    
    CheckModifier -->|"Not a modifier"| CheckEnum{"Check if token is enum"}
    CheckEnum -->|"Enum declaration"| ProcessEnum["Process enum"]
    ProcessEnum --> ReturnTrue3["Return true"]
    
    CheckEnum -->|"Not enum"| ReturnFalse["Return false (not handled)"]
```

Sources:
- [src/transformers/TypeScriptTransformer.ts:17-48]()

## Type Annotations Removal

Type annotations in TypeScript are identified and removed during transformation. This includes parameter types, return types, variable types, and more complex type expressions.

### Examples of Type Removal

| TypeScript | JavaScript |
|------------|------------|
| `function foo(x: number): string { ... }` | `function foo(x) { ... }` |
| `const x: Array<number> = [];` | `const x = [];` |
| `let user: {name: string, age: number};` | `let user;` |
| `type ID = string \| number;` | *(removed completely)* |
| `interface User { id: number; }` | *(removed completely)* |

Sources:
- [test/typescript-test.ts:44-55]()
- [test/typescript-test.ts:631-646]()
- [test/types-test.ts:32-67]()

## TypeScript-Specific Features

### Enum Transformation

Enums are a TypeScript feature that doesn't exist in JavaScript. Sucrase transforms enum declarations into equivalent JavaScript objects using IIFEs (Immediately Invoked Function Expressions).

```mermaid
flowchart TD
    ProcessEnum["processEnum()"] --> RemoveTokens["Remove enum/const tokens"]
    RemoveTokens --> GetName["Get enum name"]
    GetName --> CreateIIFE["Create IIFE wrapper"]
    CreateIIFE --> ProcessBody["Process enum body"]
    ProcessBody --> MemberType{"Member type?"}
    
    MemberType -->|"String literal"| StringMember["String literal member"]
    MemberType -->|"Explicit value"| ExplicitMember["Explicit value member"]
    MemberType -->|"Implicit value"| ImplicitMember["Implicit value member"]
    
    StringMember --> SingleDirection["Single direction mapping"]
    ExplicitMember & ImplicitMember --> BidirectionalMapping["Bidirectional mapping"]
    
    SingleDirection & BidirectionalMapping --> MoreMembers{"More members?"}
    MoreMembers -->|"Yes"| ProcessBody
    MoreMembers -->|"No"| Finish["Finish IIFE and export if needed"]
```

Sources:
- [src/transformers/TypeScriptTransformer.ts:51-71]()
- [src/transformers/TypeScriptTransformer.ts:80-116]()

#### Numeric Enum Example

```typescript
enum Direction {
  Up,
  Down,
  Left,
  Right
}
```

Transforms to:

```javascript
var Direction;
(function (Direction) {
  const Up = 0; Direction[Direction["Up"] = Up] = "Up";
  const Down = Up + 1; Direction[Direction["Down"] = Down] = "Down";
  const Left = Down + 1; Direction[Direction["Left"] = Left] = "Left";
  const Right = Left + 1; Direction[Direction["Right"] = Right] = "Right";
})(Direction || (Direction = {}));
```

#### String Enum Example

```typescript
enum Direction {
  Up = "UP",
  Down = "DOWN"
}
```

Transforms to:

```javascript
var Direction;
(function (Direction) {
  const Up = "UP"; Direction["Up"] = Up;
  const Down = "DOWN"; Direction["Down"] = Down;
})(Direction || (Direction = {}));
```

Sources:
- [test/typescript-test.ts:537-571]()
- [src/transformers/TypeScriptTransformer.ts:173-193]()

### Class Field Transformation

TypeScript class fields with initializers are transformed using helper methods. The transformation process uses the `getClassInfo()` utility to extract information about class fields.

```mermaid
flowchart TD
    GetClassInfo["getClassInfo()"] --> ProcessHeader["Process class header"]
    ProcessHeader --> FindFields["Find class fields"]
    FindFields --> ClassifyFields["Classify fields (instance/static)"]
    ClassifyFields --> GenerateInitializers["Generate initializer methods"]
    GenerateInitializers --> Constructor{"Has constructor?"}
    
    Constructor -->|"Yes"| ModifyConstructor["Add initializer calls to constructor"]
    Constructor -->|"No"| CreateConstructor["Generate constructor with initializer calls"]
    
    ModifyConstructor & CreateConstructor --> StaticFields{"Has static fields?"}
    StaticFields -->|"Yes"| StaticInitializers["Add static initializer calls"]
    StaticFields -->|"No"| Done["Done"]
    StaticInitializers --> Done
```

Sources:
- [src/util/getClassInfo.ts:48-195]()
- [test/typescript-test.ts:91-130]()

#### Instance Fields Example

```typescript
class Person {
  name: string = "Unknown";
  age: number = 0;
}
```

Transforms to:

```javascript
class Person {constructor() { Person.prototype.__init.call(this);Person.prototype.__init2.call(this); }
  __init() {this.name = "Unknown"}
  __init2() {this.age = 0}
}
```

#### Static Fields Example

```typescript
class Config {
  static apiUrl: string = "https://api.example.com";
}
```

Transforms to:

```javascript
class Config {
  static __initStatic() {this.apiUrl = "https://api.example.com"}
}
Config.__initStatic();
```

Sources:
- [test/sucrase-test.ts:327-371]()
- [src/util/getClassInfo.ts:82-163]()

### Parameter Properties

TypeScript allows defining class properties directly in constructor parameters using access modifiers. These are transformed into regular parameters with property assignments:

```typescript
class Person {
  constructor(private name: string, public age: number) {}
}
```

Transforms to:

```javascript
class Person {
  constructor(name, age) {
    this.name = name;
    this.age = age;
  }
}
```

Sources:
- [src/util/getClassInfo.ts:246-308]()
- [test/typescript-test.ts:297-312]()

## Access Modifiers and Special Operators

### Access Modifiers

TypeScript access modifiers (`public`, `private`, `protected`) and other modifiers (`readonly`, `abstract`, `override`) are removed during transformation.

```typescript
class Example {
  private x: number;
  public static readonly y: string = "hello";
  protected abstract doSomething(): void;
}
```

These are detected and removed in the `process` method of `TypeScriptTransformer`.

Sources:
- [src/transformers/TypeScriptTransformer.ts:25-36]()
- [test/typescript-test.ts:70-89]()

### Non-null Assertion Operator

The non-null assertion operator (`!`) is removed:

```typescript
function process(value?: string) {
  const length = value!.length;
}
```

Transforms to:

```javascript
function process(value) {
  const length = value.length;
}
```

Source:
- [test/typescript-test.ts:314-331]()

### Type Assertions

Type assertions using the `as` keyword or angle bracket syntax are removed:

```typescript
const value1 = expr as number;
const value2 = <number>expr;
```

Both transform to:

```javascript
const value1 = expr;
const value2 = expr;
```

Sources:
- [test/typescript-test.ts:44-55]()
- [test/typescript-test.ts:1010-1020]()

## Edge Cases and Special Considerations

### JSX vs. Type Parameters

Care is taken to distinguish between TypeScript type parameters and JSX syntax:

```typescript
// TypeScript type parameters (not JSX)
const f = <T>(t: T): number => 3;

// JSX (not type parameters)
const element = <Foo>Hello</Foo>;
```

Source:
- [test/typescript-test.ts:449-459]()

### Definite Assignment Assertions

The definite assignment assertion operator (`!:`) is handled properly:

```typescript
class A {
  foo!: number;
}
```

Transforms to:

```javascript
class A {
  
}
```

Or with `disableESTransforms` option:

```javascript
class A {
  foo;
}
```

Sources:
- [test/typescript-test.ts:1126-1145]()
- [test/typescript-test.ts:1146-1161]()

### Namespace and Module Declarations

`declare module` and `declare global` statements are removed:

```typescript
declare module "builtin-modules" {
  let result: string[];
  export = result;
}
```

Is completely removed from the output.

Source:
- [test/typescript-test.ts:674-688]()

## Key Implementation Files

The TypeScript transformation is primarily implemented in these files:

- `src/transformers/TypeScriptTransformer.ts`: The main transformer class
- `src/parser/plugins/typescript.ts`: TypeScript-specific parsing logic
- `src/util/getClassInfo.ts`: Helper for handling class fields
- `src/util/isIdentifier.ts`: Utility for checking valid identifiers (used in enum transformation)

Sources:
- [src/transformers/TypeScriptTransformer.ts:8-279]()
- [src/parser/plugins/typescript.ts:57-885]()
- [src/util/getClassInfo.ts:48-352]()
- [src/util/isIdentifier.ts:68-81]()

---

# Page: Flow Transformation

# Flow Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [test/flow-test.ts](test/flow-test.ts)

</details>



This document explains how Sucrase processes and transforms Flow type annotations from JavaScript code. Flow is a static type checker for JavaScript created by Facebook. The Flow transformation removes Flow type annotations and converts Flow-specific syntax to standard JavaScript. For information about TypeScript transformations, see [TypeScript Transformation](#3.1).

## Overview

The Flow transformation in Sucrase has two main responsibilities:

1. **Remove type annotations**: Strip out Flow type annotations, interfaces, and other type-only constructs to produce valid JavaScript
2. **Transform Flow-specific syntax**: Convert Flow-specific features like enums to runtime equivalents

```mermaid
flowchart TD
    input["Flow-Typed JavaScript"] --> FlowTransformer
    
    subgraph "Flow Transformation"
        FlowTransformer --> typeRemoval["Type Annotations Removal"]
        FlowTransformer --> enumTransformation["Enum Transformation"]
        FlowTransformer --> importExportHandling["Type Import/Export Handling"]
    end
    
    typeRemoval & enumTransformation & importExportHandling --> output["Standard JavaScript"]
```

Sources: [src/transformers/FlowTransformer.ts:1-183](), [src/transformers/RootTransformer.ts:118-121]()

## Architecture and Integration

The Flow transformation is implemented in the `FlowTransformer` class which extends the base `Transformer` interface. It's one of several transformers managed by the `RootTransformer` which orchestrates the overall code transformation process.

```mermaid
flowchart TD
    TokenProcessor["TokenProcessor"] --> RootTransformer
    
    subgraph "RootTransformer"
        processToken["processToken()"] --> checkTransformers["Try each transformer"]
        checkTransformers --> |"Flow syntax found"| flowProcess["FlowTransformer.process()"]
        checkTransformers --> |"No match"| copyToken["Copy token unchanged"]
    end
    
    flowProcess --> |"true"| nextToken["Process next token"]
    flowProcess --> |"false"| tryNextTransformer["Try next transformer"]
    
    subgraph "FlowTransformer"
        process["process()"] --> checkType["Is Flow Type?"]
        process --> checkEnum["Is Flow Enum?"]
        
        checkType --> |"Yes"| removeType["Remove type annotations"]
        checkEnum --> |"Yes"| transformEnum["Transform enum to runtime call"]
    end
```

Sources: [src/transformers/FlowTransformer.ts:7-14](), [src/transformers/RootTransformer.ts:198-211]()

The transformer is instantiated with:
- A reference to the parent `RootTransformer`
- A `TokenProcessor` that manages the token stream
- A flag indicating whether the imports transform is enabled (affects how type imports/exports are handled)

## Transformation Process

The Flow transformer's `process` method identifies and handles Flow-specific syntax patterns:

```mermaid
flowchart TD
    start["process()"] --> arrowCheck["processPossibleArrowParamEnd()?"]
    arrowCheck --> |"Yes"| returnTrue["Return true (token processed)"]
    arrowCheck --> |"No"| asyncCheck["processPossibleAsyncArrowWithTypeParams()?"]
    
    asyncCheck --> |"Yes"| returnTrue
    asyncCheck --> |"No"| typeRangeCheck["processPossibleTypeRange()?"]
    
    typeRangeCheck --> |"Yes"| returnTrue
    typeRangeCheck --> |"No"| enumCheck["matches1(tt._enum)?"]
    
    enumCheck --> |"Yes"| processEnum["processEnum()"]
    processEnum --> returnTrue
    
    enumCheck --> |"No"| namedExportEnum["matches2(tt._export, tt._enum)?"]
    namedExportEnum --> |"Yes"| processNamedExportEnum["processNamedExportEnum()"]
    processNamedExportEnum --> returnTrue
    
    namedExportEnum --> |"No"| defaultExportEnum["matches3(tt._export, tt._default, tt._enum)?"]
    defaultExportEnum --> |"Yes"| processDefaultExportEnum["processDefaultExportEnum()"]
    processDefaultExportEnum --> returnTrue
    
    defaultExportEnum --> |"No"| returnFalse["Return false (not processed)"]
```

Sources: [src/transformers/FlowTransformer.ts:16-37]()

### Type Annotation Removal

Flow type annotations are identified by tokens marked with `isType` flag. The RootTransformer provides three helper methods that the FlowTransformer uses for type removal:

1. `processPossibleArrowParamEnd()`: Handles arrow function return types, which need special handling to avoid syntax errors
2. `processPossibleAsyncArrowWithTypeParams()`: Handles async arrow functions with type parameters
3. `processPossibleTypeRange()`: Handles general removal of type annotations

These methods identify and remove Flow type annotations, preserving the essential JavaScript code.

Sources: [src/transformers/RootTransformer.ts:370-448](), [src/transformers/FlowTransformer.ts:17-20]()

### Comment Processing

Flow uses the `@flow` directive in comments to mark files as Flow-typed. The `TokenProcessor` removes these directives from comments during transformation:

```
/* Hello @flow */ -> /* Hello */
// World @flow -> // World
```

Sources: [src/TokenProcessor.ts:178-181]()

## Flow Enum Transformation

One of the more complex Flow-specific features that Sucrase transforms is Flow enums. Unlike TypeScript enums, Flow enums require runtime support to maintain their behavior.

```mermaid
flowchart TD
    start["processEnum()"] --> replaceEnum["Replace 'enum' with 'const'"]
    replaceEnum --> checkOf["Check for 'of' symbol/string"]
    checkOf --> checkInitializers["Check if elements have initializers"]
    
    checkInitializers --> |"Mirrored enum"| appendMirrored["Append require('flow-enums-runtime').Mirrored(["]
    checkInitializers --> |"Value enum"| appendObject["Append require('flow-enums-runtime')({"]
    
    appendMirrored & appendObject --> processElements["Process each enum element"]
    
    subgraph "Process Elements"
        elementCheck["Check enum type"]
        elementCheck --> |"Symbol enum"| symbolElement["Element: name: Symbol('name')"]
        elementCheck --> |"With initializers"| valueElement["Element: name: value"]
        elementCheck --> |"Mirrored"| stringElement["Element: 'name'"]
    end
    
    processElements --> closeEnum["Close enum declaration"]
```

Sources: [src/transformers/FlowTransformer.ts:127-157](), [src/transformers/FlowTransformer.ts:163-181]()

Flow enums are transformed into three basic patterns:

1. **Mirrored enums** (no initializers):
   ```javascript
   enum E {A, B}
   // Transforms to:
   const E = require("flow-enums-runtime").Mirrored(["A", "B"]);
   ```

2. **Initializer enums** (with values):
   ```javascript
   enum E {A = 1, B = 2}
   // Transforms to:
   const E = require("flow-enums-runtime")({A: 1, B: 2});
   ```

3. **Symbol enums**:
   ```javascript
   enum E of symbol {A, B}
   // Transforms to:
   const E = require("flow-enums-runtime")({A: Symbol("A"), B: Symbol("B")});
   ```

Sources: [src/transformers/FlowTransformer.ts:86-126](), [test/flow-test.ts:577-643]()

## Import and Export Handling

Flow transformations handle type imports and exports by removing them or transforming them appropriately. The behavior depends on whether the code is targeting ECMAScript Modules (ESM) or CommonJS (CJS).

```mermaid
flowchart TD
    subgraph "Type Import Processing"
        importFlow["import type {T} from 'mod'"]
        importFlowESM["ESM Mode"] --> |"remove"| emptyResult["(removed completely)"]
        importFlowCJS["CJS Mode"] --> |"remove"| emptyResultCJS["(removed completely)"]
        
        importTypeNameFlow["import {type T} from 'mod'"]
        importTypeNameFlowESM["ESM Mode"] --> |"prune type import"| normalImport["import {} from 'mod'"]
        importTypeNameFlowCJS["CJS Mode"] --> |"prune type import"| requireCall["require('mod')"]
    end
    
    subgraph "Enum Export Processing"
        enumExport["export enum E {A, B}"]
        enumExportESM["ESM Mode"] --> transformedESM["export const E = require('flow-enums-runtime').Mirrored(['A', 'B'])"]
        enumExportCJS["CJS Mode"] --> transformedCJS["const E = require('flow-enums-runtime').Mirrored(['A', 'B']); exports.E = E;"]
    end
```

Sources: [test/flow-test.ts:24-59](), [test/flow-test.ts:697-761](), [src/transformers/FlowTransformer.ts:39-84]()

Key behavior patterns:

1. `import type` statements are entirely removed
2. Individual imported types from regular imports (using `{type T}`) are pruned
3. When the `keepUnusedImports` option is enabled, empty import statements are preserved
4. Flow enum exports are converted to variable declarations with appropriate export statements

## Supported Flow Syntax Features

The Flow transformer handles a wide range of Flow syntax features:

| Flow Feature | Transformation Behavior |
|--------------|-------------------------|
| Type annotations | Removed entirely |
| Interfaces and type aliases | Removed entirely |
| Generic type parameters | Removed entirely |
| Optional types (`?type`) | Removed entirely |
| Exact object types (`{| |}`) | Removed entirely |
| Class property variance (`+prop`, `-prop`) | Removed, keeping property names |
| Flow enums | Transformed to runtime calls |
| `import type` statements | Removed entirely |
| Type exports (`export type`) | Removed entirely |
| Indexed access types (`Obj["prop"]`) | Removed entirely |
| Function type syntax | Removed entirely |
| Internal slot syntax | Removed entirely |
| `@flow` comment directives | Removed from comments |

Sources: [test/flow-test.ts:130-784]()

## Edge Cases and Special Handling

The Flow transformer includes special handling for several edge cases:

1. **Arrow function types**: Special handling to avoid syntax errors when removing return type annotations
2. **Type parameters in async functions**: Need custom handling to ensure correct parsing
3. **Class fields with Flow types**: Preserve the fields while removing type annotations
4. **Flow enums with exports**: Handle different export styles (named vs default)
5. **Internal slot syntax**: Support for Flow's double bracket notation (`[[slot]]`)

Sources: [test/flow-test.ts:160-190](), [test/flow-test.ts:503-520](), [test/flow-test.ts:335-344]()

## Conclusion

The Flow transformer in Sucrase effectively strips Flow type annotations and transforms Flow-specific syntax to standard JavaScript. It handles a comprehensive set of Flow language features while maintaining the correct runtime behavior for features like enums that need runtime representation.

When combined with other Sucrase transformers (like imports/exports handling), it allows for efficient and fast processing of Flow-typed JavaScript code into standard JavaScript that can run in any JavaScript environment.

---

# Page: JSX Transformation

# JSX Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/plugins/jsx/index.ts](src/parser/plugins/jsx/index.ts)
- [src/transformers/JSXTransformer.ts](src/transformers/JSXTransformer.ts)
- [test/jsx-test.ts](test/jsx-test.ts)
- [test/util.ts](test/util.ts)

</details>



## Purpose and Overview

This document explains how Sucrase transforms JSX syntax into standard JavaScript function calls. JSX is an XML-like syntax extension that lets developers write HTML-like structures in JavaScript. The JSX transformer converts these structures into function calls like `React.createElement()` or the newer `jsx()`/`jsxs()` functions.

Sucrase supports two JSX transformation modes:
1. **Classic Runtime**: Transforms JSX to `React.createElement()` calls
2. **Automatic Runtime**: Transforms JSX to `jsx()`, `jsxs()`, or `jsxDEV()` calls

Sources: [src/transformers/JSXTransformer.ts:13-560]()

## JSX Transformation Architecture

The JSX transformation in Sucrase involves several coordinated components:

```mermaid
flowchart TD
    subgraph "Input Phase"
        JSXCode["JSX Source Code"] --> Parser["JSX Parser Plugin"]
        Parser --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenStream["Token Stream with JSX Metadata"]
    end

    subgraph "Transform Phase"
        TokenStream --> JSXTransformer["JSXTransformer"]
        JSXTransformer --> RuntimeCheck{"jsxRuntime option?"}
        RuntimeCheck -->|"classic"| Classic["transformTagToCreateElement()"]
        RuntimeCheck -->|"automatic"| Automatic["transformTagToJSXFunc()"]
        
        Classic --> JS["JavaScript Output"]
        Automatic --> JS
    end

    subgraph "Configuration"
        Options["Transform Options"] -.-> JSXTransformer
        Options["Transform Options"] -.-> RuntimeCheck
    end
```

Sources: [src/transformers/JSXTransformer.ts:13-43](), [src/parser/plugins/jsx/index.ts:1-368]()

## JSX Parser and Tokenization

Before transformation, JSX code must be tokenized correctly. Sucrase's JSX parser plugin:

1. Tokenizes JSX elements, attributes, and content
2. Tracks metadata like JSX roles (static children, one child, etc.)
3. Handles HTML entity detection
4. Manages JSX fragments

The parser marks tokens with special JSX roles that inform the transformer how to process them:

```mermaid
flowchart LR
    JSXElement["JSX Element"] --> Parser["JSX Parser"]
    Parser --> Tokenizer["Tokenizer"]
    
    Tokenizer --> jsxTagStart["jsxTagStart Token"]
    Tokenizer --> jsxTagEnd["jsxTagEnd Token"]
    Tokenizer --> jsxName["jsxName Token"]
    Tokenizer --> jsxText["jsxText Token"]
    
    jsxTagStart --> JSXRole["JSX Role Annotation"]
    
    JSXRole -->|"NoChildren"| NC["Default State"]
    JSXRole -->|"OneChild"| OC["Element has exactly 1 child"]
    JSXRole -->|"StaticChildren"| SC["Element has multiple static children"]
    JSXRole -->|"KeyAfterPropSpread"| KA["Element has prop spread followed by key"]
```

Sources: [src/parser/plugins/jsx/index.ts:36-73](), [src/parser/plugins/jsx/index.ts:242-309]()

## JSX Transformation Process

### Runtime Mode Comparison

The same JSX code is transformed differently based on the runtime mode:

```mermaid
graph TD
    subgraph "Original JSX"
        Input["<div className='alert'>Hello {name}</div>"]
    end
    
    subgraph "Classic Runtime"
        Classic["React.createElement('div', 
        { className: 'alert' }, 
        'Hello ', name)"]
    end
    
    subgraph "Automatic Runtime"
        Auto["jsx('div', { 
        className: 'alert', 
        children: ['Hello ', name] 
        })"]
    end
    
    Input --> Classic
    Input --> Auto
```

Sources: [src/transformers/JSXTransformer.ts:83-215]()

### Element Type Determination

The transformer differentiates between HTML tags and component references:

```mermaid
flowchart TD
    Element["JSX Element Tag"] --> TypeCheck{"First Character?"}
    TypeCheck -->|"Lowercase (a-z)"| HTMLTag["Transform to string literal: 'div'"]
    TypeCheck -->|"Other"| Component["Keep as identifier: Button"]
    
    HTMLTag --> CreateElementArg["First argument to createElement/jsx"]
    Component --> CreateElementArg
```

Sources: [src/transformers/JSXTransformer.ts:322-349](), [src/transformers/JSXTransformer.ts:568-571]()

### Props Processing

JSX props are transformed into object properties:

| JSX Attribute | Transformed Property |
|---------------|----------------------|
| `name="value"` | `name: "value"` |
| `name={expr}` | `name: expr` |
| `name` | `name: true` |
| `{...spread}` | `...spread` |
| `prop-name="value"` | `'prop-name': "value"` |

The transformer also handles key props specially in the automatic runtime, extracting them as a separate argument.

Sources: [src/transformers/JSXTransformer.ts:355-437]()

### Children Processing

Children are handled differently based on the runtime:

- **Classic runtime**: Children become additional arguments to `createElement`
- **Automatic runtime**: Children are collected in a `children` property or array

The transformer detects static child lists to optimize the automatic runtime transformation.

Sources: [src/transformers/JSXTransformer.ts:471-548]()

### HTML Entity Processing

Sucrase processes HTML entities in JSX text content, converting them to their corresponding characters:

```mermaid
flowchart LR
    JSXText["JSX Text with Entities"] --> EntityDetection["Entity Detection"]
    EntityDetection --> EntityType{"Entity Type?"}
    
    EntityType -->|"Named (&gt;)"| NamedEntity["Look up in XHTMLEntities map"]
    EntityType -->|"Decimal (&#123;)"| DecimalEntity["Parse decimal code point"]
    EntityType -->|"Hex (&#x7B;)"| HexEntity["Parse hex code point"]
    
    NamedEntity & DecimalEntity & HexEntity --> Convert["Convert to character"]
    Convert --> ResultString["Processed string"]
```

Sources: [src/transformers/JSXTransformer.ts:582-733]()

## Development vs Production Mode

Sucrase generates different code for development and production environments:

| Feature | Development Mode | Production Mode |
|---------|------------------|----------------|
| Source location | Includes `__source` with filename and line number | Omitted |
| Self reference | Includes `__self: this` in props | Omitted |
| Automatic runtime | Uses `jsxDEV` from `/jsx-dev-runtime` | Uses `jsx`/`jsxs` from `/jsx-runtime` |
| Function arguments | Includes extra debugging arguments | Minimal arguments |

Sources: [src/transformers/JSXTransformer.ts:52-81](), [src/transformers/JSXTransformer.ts:124-173]()

## Fragment Handling

JSX fragments (`<></>`) are transformed according to the runtime:

```mermaid
flowchart TD
    Fragment["<><Child /></>"] --> RuntimeCheck{"Runtime Mode?"}
    
    RuntimeCheck -->|"Classic"| ClassicFragment["React.createElement(
        React.Fragment, 
        null, 
        React.createElement(Child)
    )"]
    
    RuntimeCheck -->|"Automatic"| AutoFragment["jsxs(
        Fragment, 
        { children: jsx(Child) }
    )"]
```

Sources: [src/transformers/JSXTransformer.ts:130-147](), [src/transformers/JSXTransformer.ts:259-279]()

## Configuration Options

The JSX transformer supports several configuration options:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `jsxRuntime` | string | "classic" | Runtime mode: "classic", "automatic", or "preserve" |
| `jsxImportSource` | string | "react" | Import source for automatic runtime |
| `jsxPragma` | string | "React.createElement" | Function for classic runtime |
| `jsxFragmentPragma` | string | "React.Fragment" | Fragment component for classic runtime |
| `production` | boolean | false | Whether to use production optimizations |
| `filePath` | string | "" | File path for source maps in development mode |

Sources: [src/transformers/JSXTransformer.ts:31-41]()

## Auto-Import Handling

For the automatic runtime, Sucrase automatically generates imports for the necessary JSX functions:

```mermaid
flowchart TD
    JSXCode["JSX Code"] --> Transform["JSX Transformation"]
    Transform --> ModuleCheck{"Module Type?"}
    
    ModuleCheck -->|"ESM"| ESMImports["Generate ESM imports:
    import {jsx as _jsx} from 'react/jsx-runtime';"]
    
    ModuleCheck -->|"CJS"| CJSImports["Generate CJS requires:
    var _jsxruntime = require('react/jsx-runtime');"]
    
    ESMImports & CJSImports --> TransformedCode["Transformed Code with Imports"]
```

Sources: [src/transformers/JSXTransformer.ts:289-317](), [src/transformers/JSXTransformer.ts:52-81]()

## Performance Considerations

Sucrase's JSX transformation is optimized for speed:
- It operates directly on tokens rather than building a full AST
- It efficiently handles whitespace in JSX text
- It optimizes transforms based on the JSX role information from the parser

Sources: [src/transformers/JSXTransformer.ts:95-113](), [src/transformers/JSXTransformer.ts:582-637]()

---

# Page: Imports/Exports Transformation

# Imports/Exports Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CJSImportProcessor.ts](src/CJSImportProcessor.ts)
- [src/transformers/CJSImportTransformer.ts](src/transformers/CJSImportTransformer.ts)
- [src/transformers/ESMImportTransformer.ts](src/transformers/ESMImportTransformer.ts)
- [src/transformers/ReactDisplayNameTransformer.ts](src/transformers/ReactDisplayNameTransformer.ts)
- [test/imports-test.ts](test/imports-test.ts)
- [test/react-display-name-test.ts](test/react-display-name-test.ts)

</details>



This document explains how Sucrase transforms ES module syntax (import/export statements) into CommonJS module syntax (require/exports). The transformation can either convert all imports/exports to CommonJS format or selectively remove type-only imports while keeping the code in ESM format.

## Overview and Architecture

The imports/exports transformation system is responsible for:
1. Converting import statements to require calls
2. Converting export statements to exports assignments
3. Handling module interoperability between CommonJS and ES modules
4. Removing type-only imports/exports when TypeScript or Flow transforms are enabled

```mermaid
flowchart TD
    subgraph "Import/Export Transformation System"
        CJSImport["CJSImportTransformer
        (Transform to CommonJS)"]
        ESMImport["ESMImportTransformer
        (Keep as ESM, remove types)"]
        Processor["CJSImportProcessor
        (Bookkeeping for imports/exports)"]
        
        Processor --> CJSImport
        Processor -.-> ESMImport
    end
    
    Input["ES Modules Code
    (with imports/exports)"] --> |"TokenProcessor"| Transform
    
    Transform{Transform Type?} --> |"imports transform option"| CJSImport
    Transform --> |"typescript/flow transform only"| ESMImport
    
    CJSImport --> CommonJSOut["CommonJS Output
    (require/exports)"]
    ESMImport --> ESMOut["ES Modules Output
    (with type imports removed)"]
    
    CJSImport --> |"Adds helpers if needed"| Helpers
    
    subgraph "Helper Functions" as Helpers
        InteropDefault["_interopRequireDefault"]
        InteropWildcard["_interopRequireWildcard"]
        CreateStarExport["_createStarExport"]
        CreateNamedExportFrom["_createNamedExportFrom"]
    end
```

Sources: [src/transformers/CJSImportTransformer.ts:24-44](), [src/transformers/ESMImportTransformer.ts:24-48](), [src/CJSImportProcessor.ts:33-48]()

## Transformation Process

The transformation process involves preprocessing the code to identify all imports and exports, then transforming each import/export statement and updating references to imported values throughout the code.

```mermaid
sequenceDiagram
    participant Tokens as TokenProcessor
    participant Processor as CJSImportProcessor
    participant Transformer as CJSImportTransformer
    
    Note over Processor: Preprocessing Phase
    Tokens ->> Processor: preprocessTokens()
    Processor ->> Processor: Find all imports/exports
    Processor ->> Processor: Build dependency graph
    Processor ->> Processor: Calculate identifier replacements
    
    Note over Transformer: Transformation Phase
    loop For each token
        Tokens ->> Transformer: process()
        
        alt import statement
            Transformer ->> Processor: claimImportCode()
            Processor -->> Transformer: Generated require code
            Transformer ->> Tokens: Replace import with require
        else export statement
            Transformer ->> Tokens: Transform to exports.x assignments
        else identifier usage
            Transformer ->> Processor: getIdentifierReplacement()
            Processor -->> Transformer: Replacement code
            Transformer ->> Tokens: Replace identifier
        end
    end
```

Sources: [src/transformers/CJSImportTransformer.ts:65-101](), [src/CJSImportProcessor.ts:50-65]()

## Import Transformations

### Basic Import Statements

Sucrase transforms various import statement formats to their CommonJS equivalents:

| ES Modules | CommonJS Transformation |
|------------|-------------------------|
| `import foo from 'module';` | `var _module = require('module'); var _module2 = _interopRequireDefault(_module);` |
| `import {bar} from 'module';` | `var _module = require('module');` |
| `import * as baz from 'module';` | `var _module = require('module'); var baz = _interopRequireWildcard(_module);` |
| `import 'module';` | `require('module');` |

When using an imported value, the reference is transformed:

```javascript
// Original
import foo from 'module';
foo();

// Transformed
var _module = require('module');
var _module2 = _interopRequireDefault(_module);
_module2.default();
```

Sources: [src/transformers/CJSImportTransformer.ts:115-159](), [test/imports-test.ts:276-291]()

### Handling Function Calls

For imported functions, Sucrase adds `.call(void 0, ...)` to ensure proper `this` binding:

```javascript
// Original
import {bar} from 'module';
bar(1, 2);

// Transformed
var _module = require('module');
_module.bar.call(void 0, 1, 2);
```

Sources: [src/transformers/CJSImportTransformer.ts:245-296](), [test/imports-test.ts:457-470]()

### Dynamic Imports

Dynamic imports (`import()`) are transformed to use `Promise.resolve().then()` with require:

```javascript
// Original
const foo = await import('foo');

// Transformed
const foo = await Promise.resolve().then(() => _interopRequireWildcard(require('foo')));
```

This can be configured to preserve the original dynamic import syntax with the `preserveDynamicImport` option.

Sources: [src/transformers/CJSImportTransformer.ts:125-145](), [test/imports-test.ts:1126-1174]()

## Export Transformations

### Basic Export Statements

Exports are transformed to use the CommonJS `exports` object:

| ES Modules | CommonJS Transformation |
|------------|-------------------------|
| `export default foo;` | `exports.default = foo;` |
| `export const x = 1;` | `const x = 1; exports.x = x;` |
| `export function foo() {}` | `function foo() {} exports.foo = foo;` |
| `export class A {}` | `class A {} exports.A = A;` |
| `export {a, b as c};` | `exports.a = a; exports.c = b;` |

Sources: [src/transformers/CJSImportTransformer.ts:521-813](), [test/imports-test.ts:12-63]()

### Named Exports from Other Modules

Re-exports from other modules use helper functions:

```javascript
// Original
export {a as b} from './module';

// Transformed
var _module = require('./module'); 
_createNamedExportFrom(_module, 'b', 'a');
```

Sources: [src/transformers/CJSImportTransformer.ts:829-901](), [test/imports-test.ts:928-939]()

### Export * Syntax

The `export * from` syntax uses the `_createStarExport` helper:

```javascript
// Original
export * from './module';

// Transformed
var _module = require('./module'); 
_createStarExport(_module);
```

Sources: [src/transformers/CJSImportTransformer.ts:914-926](), [test/imports-test.ts:940-950]()

## Type Handling

### Type-Only Imports

Type-only imports are removed when TypeScript or Flow transforms are enabled:

```javascript
// Original
import type {Foo} from './types';
import {Bar, type Baz} from './module';

// Transformed (all type imports removed)
var _module = require('./module');
```

Sources: [src/transformers/CJSImportTransformer.ts:178-237](), [src/CJSImportProcessor.ts:72-92]()

### Eliding Unused Imports

Imports that are only used as types are detected and can be removed:

```javascript
// Original
import {Type} from './types';
// Type is only used in type annotations, never as a value

// Transformed
// Import is completely removed
```

Sucrase tracks identifier usage to determine what can be safely removed.

Sources: [src/CJSImportProcessor.ts:94-100](), [src/transformers/ESMImportTransformer.ts:296-302]()

## Module Interoperability Helpers

To handle compatibility between ES modules and CommonJS, Sucrase injects helper functions:

### _interopRequireDefault

Used for default imports to handle both ESM and CommonJS modules:

```javascript
function _interopRequireDefault(obj) {
  return obj && obj.__esModule ? obj : { default: obj };
}
```

### _interopRequireWildcard

Used for namespace imports (`import * as`):

```javascript
function _interopRequireWildcard(obj) {
  if (obj && obj.__esModule) {
    return obj;
  } else {
    var newObj = {};
    if (obj != null) {
      for (var key in obj) {
        if (Object.prototype.hasOwnProperty.call(obj, key)) {
          newObj[key] = obj[key];
        }
      }
    }
    newObj.default = obj;
    return newObj;
  }
}
```

Sources: [test/imports-test.ts:254-259](), [src/CJSImportProcessor.ts:126-150]()

## Configuration Options

The imports/exports transformation can be customized with several options:

| Option | Description |
|--------|-------------|
| `enableLegacyTypeScriptModuleInterop` | Uses simpler transformations compatible with TypeScript's default behavior |
| `enableLegacyBabel5ModuleInterop` | Adds `module.exports = exports.default` for default-only exports |
| `preserveDynamicImport` | Keeps `import()` expressions as-is instead of transforming them |
| `keepUnusedImports` | Preserves imports that are only used for types |

Example of the `enableLegacyBabel5ModuleInterop` option effect:

```javascript
// Original
export default 3;

// Transformed with enableLegacyBabel5ModuleInterop: true
exports.default = 3;
module.exports = exports.default;
```

Sources: [src/transformers/CJSImportTransformer.ts:37-43](), [test/imports-test.ts:749-773]()

## Handling Special Cases

### Assignments to Exported Variables

When updating an exported variable, the export binding also needs to be updated:

```javascript
// Original
export let x = 1;
x = 2;

// Transformed
let x = 1; exports.x = x;
exports.x = 2;
```

Sources: [src/transformers/CJSImportTransformer.ts:396-425](), [test/imports-test.ts:980-993]()

### Object Shorthand Syntax

Object shorthand for imported values is expanded:

```javascript
// Original
import foo from 'foo';
const obj = { foo };

// Transformed
var _foo = require('foo'); 
var _foo2 = _interopRequireDefault(_foo);
const obj = { foo: _foo2.default };
```

Sources: [src/transformers/CJSImportTransformer.ts:298-306](), [test/imports-test.ts:610-641]()

### Increment/Decrement Operators

Special handling is needed for pre/post-increment and decrement:

```javascript
// Original
export let x = 1;
console.log(x++);

// Transformed
let x = 1; exports.x = x;
console.log((x = exports.x = x + 1, x - 1));
```

Sources: [src/transformers/CJSImportTransformer.ts:452-518](), [test/imports-test.ts:1386-1400]()

## ESM Import Transformer

When only removing type imports while keeping ES module syntax, the ESMImportTransformer is used instead:

```javascript
// Original
import {value, type Type} from './module';
export type {OtherType} from './types';

// Transformed with ESMImportTransformer
import {value} from './module';
// Type exports are removed
```

This is particularly useful for environments that natively support ES modules but don't handle TypeScript/Flow types.

Sources: [src/transformers/ESMImportTransformer.ts:177-234](), [src/transformers/ESMImportTransformer.ts:346-400]()

## Integration with Other Transformers

The Imports/Exports transformation works closely with other transformers:

```mermaid
flowchart LR
    Import["Imports/Exports Transformer"]
    TypeScript["TypeScript Transformer"]
    Flow["Flow Transformer"]
    JSX["JSX Transformer"]
    
    Import <--> TypeScript
    Import <--> Flow
    Import <--> JSX
    
    subgraph "Information Flow"
        direction TB
        Types["Type Information"] --> Import
        Import --> JSXReferences["JSX Component References"]
        JSXReferences --> JSX
    end
    
    Import --> |"Provides import resolution"| ReactHotLoader["ReactHotLoader\nTransformer"]
    Import --> |"Manages helpers"| HelperManager["HelperManager"]
```

Sources: [src/transformers/CJSImportTransformer.ts:30-43](), [test/imports-test.ts:660-675]()

## Performance Considerations

The imports/exports transformation is designed to be fast and minimally invasive. Instead of building a complete AST like Babel, Sucrase operates on a token stream and applies targeted transformations, making it significantly faster.

The key optimizations include:
- Processing only necessary tokens
- Efficient identifier replacement tracking
- Minimal code generation with smart string operations

---

# Page: Optional Chaining & Nullish Coalescing

# Optional Chaining & Nullish Coalescing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HelperManager.ts](src/HelperManager.ts)
- [src/transformers/OptionalChainingNullishTransformer.ts](src/transformers/OptionalChainingNullishTransformer.ts)
- [src/util/isAsyncOperation.ts](src/util/isAsyncOperation.ts)
- [test/prefixes.ts](test/prefixes.ts)

</details>



## Purpose and Scope

This document explains how Sucrase transforms optional chaining (`?.`) and nullish coalescing (`??`) operators from modern JavaScript/TypeScript into code that works in environments that don't support these features natively. These transformations are handled by a dedicated transformer that works alongside the core transformation pipeline. For information about the core transformation pipeline, see [Core Transformation Pipeline](#2.1).

## Overview

Optional chaining and nullish coalescing are JavaScript features introduced in ES2020 that help with handling potentially null or undefined values. Sucrase transforms these operations into equivalent function calls that implement the same behavior, injecting helper functions as needed.

```mermaid
flowchart TD
    subgraph "Input"
        input1["obj?.prop"]
        input2["a ?? b"]
    end
    
    subgraph "Output"
        output1["_optionalChain([obj, 'optionalAccess', _x => _x.prop])"]
        output2["_nullishCoalesce(a, () => (b))"]
    end
    
    input1 --> Transformer["OptionalChainingNullishTransformer"] --> output1
    input2 --> Transformer --> output2
    
    Transformer --> Helper["HelperManager"]
    Helper --> HelperInjection["Inject helper functions into output"]
```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:1-155](), [src/HelperManager.ts:1-176]()

## Transformation Components

The transformation system for optional chaining and nullish coalescing consists of these key components:

```mermaid
classDiagram
    class OptionalChainingNullishTransformer {
        +tokens: TokenProcessor
        +nameManager: NameManager
        +process()
        -isLastSubscriptInChain()
        -justSkippedSuper()
    }
    
    class HelperManager {
        +helperNames: Object
        +getHelperName()
        +emitHelpers()
    }
    
    class isAsyncOperation {
        +function()
    }
    
    OptionalChainingNullishTransformer --> HelperManager: uses
    OptionalChainingNullishTransformer --> isAsyncOperation: uses to detect async
```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:1-155](), [src/HelperManager.ts:130-176](), [src/util/isAsyncOperation.ts:1-39]()

## Nullish Coalescing Transformation

The nullish coalescing operator (`??`) is transformed into a helper function call that evaluates the left-hand side first and only evaluates the right-hand side if the left-hand side is null or undefined.

### Helper Functions

Sucrase provides two helper functions for nullish coalescing:

1. **Regular helper** - For standard nullish coalescing expressions
   ```javascript
   function _nullishCoalesce(lhs, rhsFn) {
     if (lhs != null) {
       return lhs;
     } else {
       return rhsFn();
     }
   }
   ```

2. **Async helper** - For nullish coalescing expressions containing await operations
   ```javascript
   async function _asyncNullishCoalesce(lhs, rhsFn) {
     if (lhs != null) {
       return lhs;
     } else {
       return await rhsFn();
     }
   }
   ```

Sources: [src/HelperManager.ts:52-69](), [test/prefixes.ts:22-25]()

### Transformation Process

When the transformer encounters a nullish coalescing operator:

1. It detects whether the operation contains any `await` expressions
2. It replaces the `??` token with a comma followed by a function that evaluates the right-hand side
3. The left-hand side becomes the first argument to the helper function

Example transformation:
```javascript
// Original code
const result = value ?? defaultValue;

// Transformed code
const result = _nullishCoalesce(value, () => (defaultValue));
```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:20-29]()

## Optional Chaining Transformation

Optional chaining is more complex to transform because it can appear in various contexts: property access, method calls, and computed property access.

### Helper Functions

Sucrase provides these helper functions for optional chaining:

1. **Regular helper** - For standard optional chains
2. **Async helper** - For optional chains containing await operations
3. **Delete helpers** - Special helpers for handling `delete obj?.prop` operations

The core helper function works by representing the chain as a series of operations:

```javascript
function _optionalChain(ops) {
  let lastAccessLHS = undefined;
  let value = ops[0];
  let i = 1;
  while (i < ops.length) {
    const op = ops[i];
    const fn = ops[i + 1];
    i += 2;
    if ((op === 'optionalAccess' || op === 'optionalCall') && value == null) {
      return undefined;
    }
    if (op === 'access' || op === 'optionalAccess') {
      lastAccessLHS = value;
      value = fn(value);
    } else if (op === 'call' || op === 'optionalCall') {
      value = fn((...args) => value.call(lastAccessLHS, ...args));
      lastAccessLHS = undefined;
    }
  }
  return value;
}
```

Sources: [src/HelperManager.ts:70-127](), [test/prefixes.ts:26-47]()

### Transformation Process

The optional chaining transformation works by:

1. Identifying the start of an optional chain
2. Converting each access or method call in the chain into an operation for the helper function
3. Handling special cases like `delete` operations or `super` calls
4. Using the appropriate helper based on whether the chain contains any `await` expressions

The transformer handles these types of optional chains:

```mermaid
flowchart TD
    subgraph "Optional Chain Types"
        opDot["obj?.prop"] --> AccessTransform["'optionalAccess'"]
        opBracket["obj?.[expr]"] --> AccessTransform
        opCall["obj?.method()"] --> CallTransform["'optionalCall'"]
        opDelete["delete obj?.prop"] --> DeleteTransform["optionalChainDelete helper"]
    end
    
    subgraph "Special Cases"
        superCall["super.method()?.prop"] --> SuperBindThis["Add .bind(this) to preserve context"]
    end
```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:37-89]()

### Example Transformations

1. **Property access**:
   ```javascript
   // Original
   obj?.prop
   
   // Transformed
   _optionalChain([obj, 'optionalAccess', _x => _x.prop])
   ```

2. **Method call**:
   ```javascript
   // Original
   obj?.method()
   
   // Transformed
   _optionalChain([obj, 'optionalCall', _x => _x.method()])
   ```

3. **Computed property**:
   ```javascript
   // Original
   obj?.[expr]
   
   // Transformed
   _optionalChain([obj, 'optionalAccess', _x => _x[expr]])
   ```

4. **Delete operation**:
   ```javascript
   // Original
   delete obj?.prop
   
   // Transformed
   _optionalChainDelete([obj, 'optionalAccess', _x => _x.prop])
   ```

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:60-86]()

## Async Operation Detection

Sucrase must detect whether optional chains or nullish coalescing operations contain `await` expressions to determine which helper to use. This detection is handled by the `isAsyncOperation` utility:

```mermaid
flowchart TD
    start["Start scanning tokens"] --> loop["Scan each token in the operation"]
    loop --> check["Token is 'await' at same scope level?"]
    check -->|"Yes"| useAsync["Use async helper"]
    check -->|"No"| continue["Continue scanning"]
    continue --> endCheck["Reached end of operation?"]
    endCheck -->|"No"| loop
    endCheck -->|"Yes"| useRegular["Use regular helper"]
```

The utility tracks optional chain and nullish coalescing nesting depth to determine the boundaries of the operation. It only considers `await` tokens that are at the same scope level as the operation.

Sources: [src/util/isAsyncOperation.ts:1-39]()

## Integration with Helper System

The Optional Chaining and Nullish Coalescing transformers integrate with Sucrase's helper system to inject the necessary helper functions. For more information about the helper system, see [Helper System](#2.3).

```mermaid
flowchart TD
    OptTransformer["OptionalChainingNullishTransformer"] --> Process["process() method"] 
    Process --> NullishDetect["Detect nullish coalescing"]
    Process --> ChainDetect["Detect optional chain"]
    
    NullishDetect & ChainDetect --> HelperCheck["Check if helper needed"]
    HelperCheck --> RequireHelper["Request helper from HelperManager"]
    
    RequireHelper --> HelperManager["HelperManager"]
    HelperManager --> HelperName["getHelperName()"]
    HelperManager --> EmitHelpers["emitHelpers() adds helpers to output"]
    
    HelperName --> ReplaceToken["Replace tokens with helper call"]
```

The HelperManager is responsible for:
1. Tracking which helpers are needed
2. Generating unique names for helpers to avoid conflicts
3. Emitting the helper code at the appropriate time

Sources: [src/HelperManager.ts:130-176](), [src/transformers/OptionalChainingNullishTransformer.ts:15-18]()

## Technical Implementation Details

### Last Subscript in Chain Detection

For `delete` operations, Sucrase needs to determine if the current token is the last in its chain. This is done by the `isLastSubscriptInChain` method, which walks forward through the tokens tracking the chain depth until it reaches the end of the chain.

### Super Call Handling

When optional chaining is used after a method call on `super`, Sucrase needs to preserve the correct `this` binding. The `justSkippedSuper` method detects this situation by walking backward through the tokens to find if a `super` keyword was involved.

Sources: [src/transformers/OptionalChainingNullishTransformer.ts:92-154]()

## Conclusion

Sucrase's approach to transforming optional chaining and nullish coalescing operators focuses on performance and correctness. By using specialized helper functions and careful token manipulation, it produces output that accurately represents the behavior of these operators while remaining compatible with environments that don't support them natively.

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/yarn.lock](benchmark/yarn.lock)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json)
- [integration-test/yarn.lock](integration-test/yarn.lock)
- [integrations/gulp-plugin/README.md](integrations/gulp-plugin/README.md)
- [integrations/gulp-plugin/src/index.ts](integrations/gulp-plugin/src/index.ts)
- [integrations/gulp-plugin/yarn.lock](integrations/gulp-plugin/yarn.lock)
- [integrations/jest-plugin/CHANGELOG.md](integrations/jest-plugin/CHANGELOG.md)
- [integrations/jest-plugin/README.md](integrations/jest-plugin/README.md)
- [integrations/jest-plugin/package.json](integrations/jest-plugin/package.json)
- [integrations/jest-plugin/src/index.ts](integrations/jest-plugin/src/index.ts)
- [integrations/jest-plugin/yarn.lock](integrations/jest-plugin/yarn.lock)
- [integrations/webpack-loader/src/index.ts](integrations/webpack-loader/src/index.ts)
- [integrations/webpack-loader/yarn.lock](integrations/webpack-loader/yarn.lock)
- [integrations/webpack-object-rest-spread-plugin/yarn.lock](integrations/webpack-object-rest-spread-plugin/yarn.lock)
- [script/release.ts](script/release.ts)
- [script/sleep.ts](script/sleep.ts)
- [src/cli.ts](src/cli.ts)
- [src/register.ts](src/register.ts)

</details>



This page provides an overview of the various ways Sucrase can be integrated into different environments and toolchains. Sucrase offers several integration points to fit different workflows and build systems.

For detailed information about specific integrations, see:
- [Command Line Interface](#4.1) - Documentation for the Sucrase CLI tools
- [Build Tool Integrations](#4.2) - Detailed guides for Webpack, Gulp, and Jest integrations

## Available Integrations

Sucrase provides multiple integration options to support various development workflows:

### Node.js Require Hook

The require hook allows you to use Sucrase directly in Node.js without a separate build step. It intercepts calls to `require()` or `import` for specified file extensions and transforms the code on-the-fly using the `pirates` library.

```javascript
// Register .ts files to be transformed with the typescript transform
require('sucrase/register');

// Now you can directly require TypeScript files
const myModule = require('./myModule.ts');
```

The require hook supports registering transforms for specific file extensions:

- `registerJS()`: Register for `.js` files with Flow and JSX transforms
- `registerJSX()`: Register for `.jsx` files with Flow and JSX transforms
- `registerTS()`: Register for `.ts` files with TypeScript transform
- `registerTSX()`: Register for `.tsx` files with TypeScript and JSX transforms
- `registerAll()`: Register all of the above

Sources: [src/register.ts:12-35](), [src/register.ts:37-88]()

### Command-Line Interface

Sucrase includes a CLI for transforming files or directories. This is useful for one-off transformations or as part of a custom build script.

```bash
# Transform a TypeScript file to JavaScript
sucrase src/file.ts -d dist --transforms typescript,imports

# Transform an entire directory
sucrase src -d dist --transforms typescript,imports,jsx

# Transform a TypeScript project
sucrase --project ./project --out-dir dist
```

The CLI can read TypeScript project configuration from `tsconfig.json` and apply the appropriate transforms. It supports a variety of options including specifying transforms, output directory, and JSX configuration options.

Sources: [src/cli.ts:19-120](), [src/cli.ts:127-317]()

### Build Tool Integrations

Sucrase offers integrations with popular build tools:

#### Webpack Loader

For Webpack-based projects, the `@sucrase/webpack-loader` package transforms files during the build process.

```javascript
module.exports = {
  module: {
    rules: [
      {
        test: /\.tsx?$/,
        use: {
          loader: '@sucrase/webpack-loader',
          options: {
            transforms: ['typescript', 'imports']
          }
        }
      }
    ]
  }
};
```

Sources: [integrations/webpack-loader/src/index.ts:1-11]()

#### Gulp Plugin

For Gulp-based build pipelines, the `@sucrase/gulp-plugin` package provides a transform for Gulp streams.

```javascript
const sucrase = require('@sucrase/gulp-plugin');

gulp.task('build', function() {
  return gulp.src('src/**/*.ts')
    .pipe(sucrase({
      transforms: ['typescript', 'imports']
    }))
    .pipe(gulp.dest('dist'));
});
```

Sources: [integrations/gulp-plugin/src/index.ts:15-48]()

#### Jest Plugin

The `@sucrase/jest-plugin` package enables Jest to run tests written in TypeScript, Flow, or JSX directly.

```javascript
// jest.config.js
module.exports = {
  transform: {
    "\\.(js|jsx|ts|tsx)$": "@sucrase/jest-plugin"
  }
};
```

The Jest plugin automatically detects file types and applies the appropriate transforms based on file extension.

Sources: [integrations/jest-plugin/src/index.ts:7-18](), [integrations/jest-plugin/src/index.ts:24-51]()

## Integration Architecture

All Sucrase integrations follow a similar architecture pattern:

```mermaid
flowchart TD
    SourceCode["Source Code"] --> IntegrationLayer["Integration Layer"]
    IntegrationLayer --> SucraseCore["Sucrase Core"]
    SucraseCore --> TransformedCode["Transformed JavaScript"]
    
    subgraph "Integration Types"
        NodeHook["Node.js Require Hook"]
        CLI["Command Line Interface"]
        WebpackLoader["Webpack Loader"]
        GulpPlugin["Gulp Plugin"]
        JestPlugin["Jest Plugin"]
    end
    
    NodeHook --> IntegrationLayer
    CLI --> IntegrationLayer
    WebpackLoader --> IntegrationLayer
    GulpPlugin --> IntegrationLayer
    JestPlugin --> IntegrationLayer
    
    subgraph "Sucrase Core"
        Parser["Parser"]
        Transforms["Transformers"]
        Generator["Code Generator"]
    end
    
    Parser --> Transforms
    Transforms --> Generator
    
    SucraseCore -.-> Parser
    Generator -.-> TransformedCode
```

Each integration:

1. Intercepts source code (via require hook, build tool, or CLI)
2. Determines the appropriate transforms (based on file extension and configuration)
3. Calls Sucrase's core transformation function
4. Handles the transformed output (returns it, writes to filesystem, or passes to next build step)
5. Optionally generates and attaches source maps

Sources: [src/register.ts](), [src/cli.ts](), [integrations/webpack-loader/src/index.ts](), [integrations/gulp-plugin/src/index.ts](), [integrations/jest-plugin/src/index.ts]()

## Detailed Integration Architecture

At a code level, all Sucrase integrations follow a similar pattern of interacting with Sucrase's core API:

```mermaid
flowchart TD
    subgraph "Integration Code"
        Options["Integration Options"]
        TransformCall["transform(code, options)"]
        ResultCode["{ code, sourceMap } = transform(...)"]
    end
    
    subgraph "Sucrase Core"
        Transform["transform() function"]
        TokenProcessor["TokenProcessor"]
        RootTransformer["RootTransformer"]
        TSTransformer["TypeScriptTransformer"]
        JSXTransformer["JSXTransformer"]
        FlowTransformer["FlowTransformer"]
        ImportTransformer["ImportTransformer"]
    end
    
    Options --> TransformCall
    TransformCall --> Transform
    Transform --> TokenProcessor
    TokenProcessor --> RootTransformer
    RootTransformer --> TSTransformer
    RootTransformer --> JSXTransformer
    RootTransformer --> FlowTransformer
    RootTransformer --> ImportTransformer
    RootTransformer --> ResultCode
```

The integration code:

1. Collects and processes integration-specific configuration
2. Converts it to Sucrase options format
3. Calls the `transform` function from Sucrase's core API
4. Processes the resulting code and optional source map

Internally, Sucrase:

1. Tokenizes the input code using the `TokenProcessor`
2. Creates a `SucraseContext` with the token stream
3. Instantiates a `RootTransformer` with the enabled transforms
4. Processes the tokens through each enabled transformer
5. Generates the final code and source map

This architecture allows each integration to focus on its specific environment details while relying on the same core transformation logic.

Sources: [src/register.ts:24-31](), [src/cli.ts:315-316](), [integrations/webpack-loader/src/index.ts:4-9](), [integrations/gulp-plugin/src/index.ts:34-38](), [integrations/jest-plugin/src/index.ts:31-47]()

## Integration Configuration Flow

The configuration flow for Sucrase integrations typically follows this pattern:

```mermaid
flowchart TD
    IntegrationConfig["Integration-specific Configuration"] --> ParseOptions["Parse Options"]
    ParseOptions --> FileType["Determine File Type"]
    FileType --> DefaultTransforms["Select Default Transforms"]
    DefaultTransforms --> MergeOptions["Merge with User Options"]
    MergeOptions --> CreateOptions["Create Sucrase Options"]
    CreateOptions --> Transform["Call Sucrase Transform"]
    Transform --> HandleOutput["Handle Output"]
    
    subgraph "Example: Jest Plugin"
        JSFile["'.js/.jsx' File"] --> FlowJSXTransforms["Flow + JSX + Jest Transforms"]
        TSFile["'.ts' File"] --> TSTransforms["TypeScript + Jest Transforms"]
        TSXFile["'.tsx' File"] --> TSJSXTransforms["TypeScript + JSX + Jest Transforms"]
    end
    
    FileType -.-> JSFile
    FileType -.-> TSFile
    FileType -.-> TSXFile
```

This diagram shows how integrations determine which transforms to apply based on file type and user configuration. For example, the Jest plugin automatically selects different transforms based on file extensions.

Sources: [integrations/jest-plugin/src/index.ts:7-18](), [src/cli.ts:93-114]()

## Source Map Support

Most Sucrase integrations include support for source maps:

- The require hook generates inline source maps for easier debugging ([src/register.ts:29-31]())
- The Jest plugin generates source maps that are used by Jest for accurate error reporting ([integrations/jest-plugin/src/index.ts:39-47]())
- The Webpack loader preserves source map information for Webpack's source map processing

Source maps are particularly useful in development environments to make debugging transformed code easier.

Sources: [src/register.ts:29-31](), [integrations/jest-plugin/src/index.ts:39-47]()

## Common Configuration Options

All Sucrase integrations share a common set of configuration options inherited from the core Sucrase API:

| Option | Type | Description |
|--------|------|-------------|
| `transforms` | `string[]` | Array of transforms to apply (e.g., `typescript`, `flow`, `jsx`, `imports`) |
| `jsxRuntime` | `string` | JSX transform mode (`classic` or `automatic`) |
| `jsxImportSource` | `string` | Import source for automatic JSX transform |
| `jsxPragma` | `string` | JSX pragma for classic transform (default: `React.createElement`) |
| `jsxFragmentPragma` | `string` | JSX fragment pragma (default: `React.Fragment`) |
| `enableLegacyTypeScriptModuleInterop` | `boolean` | Use TypeScript's legacy module interop strategy |
| `enableLegacyBabel5ModuleInterop` | `boolean` | Use Babel 5's module interop strategy |
| `preserveDynamicImport` | `boolean` | Don't transform dynamic `import()` to `require()` |
| `filePath` | `string` | Path to the file being transformed (for errors and source maps) |

Different integrations may provide additional configuration options specific to their environment. For example, the CLI supports project-specific options like `--out-dir` and `--project`.

Sources: [src/cli.ts:93-114](), [src/register.ts:12-35](), [integrations/jest-plugin/src/index.ts:24-38]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/esm-file.mjs)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js)
- [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json](integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/test.json)
- [src/cli.ts](src/cli.ts)
- [src/register.ts](src/register.ts)

</details>



This document explains Sucrase's command-line interface tools, their usage, and available options. The CLI provides a convenient way to transform modern JavaScript/TypeScript code without setting up build tools. For information about integrating Sucrase with build tools like Webpack, see [Build Tool Integrations](#4.2).

## Overview

Sucrase offers two primary command-line tools:

1. **sucrase** - For transforming files and directories
2. **sucrase-node** - For running Node.js with Sucrase transforms (not covered in this document)

The CLI supports all Sucrase's transformation capabilities, including TypeScript, Flow, JSX, and ES modules.

```mermaid
flowchart TD
    CLI["CLI Entry Point (run function)"]
    Commander["Commander.js Parser"]
    Options["Options Object"]
    ProjectMode["TypeScript Project Mode"]
    DirectoryMode["Directory Mode"]
    Transform["Sucrase Transform"]
    Output["Output Files"]
    
    CLI --> Commander
    Commander --> Options
    Options --> |"If --project specified"| ProjectMode
    Options --> |"If srcDir specified"| DirectoryMode
    ProjectMode --> |"Find files from tsconfig.json"| Transform
    DirectoryMode --> |"Recursively find files"| Transform
    Transform --> Output
```

Sources: [src/cli.ts:19-120]()

## Installation

To use the Sucrase CLI tools, you can install Sucrase globally or as a project dependency:

```
# Global installation
npm install --global sucrase

# Project installation
npm install --save-dev sucrase
```

## Command-Line Options

The Sucrase CLI provides numerous options to control the transformation process:

| Option | Description | Default |
|--------|-------------|---------|
| `-d, --out-dir <out>` | Output directory for transformed files | Required (unless using --project) |
| `-p, --project <dir>` | Compile a TypeScript project using tsconfig.json | Optional |
| `--out-extension <ext>` | File extension for output files | "js" |
| `--exclude-dirs <paths>` | Comma-separated directory names to exclude | None |
| `-q, --quiet` | Don't print transformed file names | False |
| `-t, --transforms <list>` | Comma-separated transforms to run | Required (unless using --project) |
| `--disable-es-transforms` | Opt out of ES syntax transforms | False |

Sources: [src/cli.ts:20-60]()

### JSX Options

| Option | Description | Default |
|--------|-------------|---------|
| `--jsx-runtime <string>` | Transformation mode for JSX | None |
| `--production` | Disable debugging info in JSX output | False |
| `--jsx-import-source <string>` | Import path prefix for automatic JSX | None |
| `--jsx-pragma <string>` | Element creation function | "React.createElement" |
| `--jsx-fragment-pragma <string>` | Fragment component | "React.Fragment" |

Sources: [src/cli.ts:36-49]()

### Module Transformation Options

| Option | Description | Default |
|--------|-------------|---------|
| `--keep-unused-imports` | Don't remove type-only imports/exports | False |
| `--preserve-dynamic-import` | Don't transform dynamic import() to require | False |
| `--inject-create-require-for-import-require` | Use createRequire for TS import=require in ESM | False |
| `--enable-legacy-typescript-module-interop` | Use default TS ESM/CJS interop | False |
| `--enable-legacy-babel5-module-interop` | Use Babel 5 ESM/CJS interop | False |

Sources: [src/cli.ts:50-60]()

## CLI Architecture

The CLI is built around a set of key components that work together to transform code:

```mermaid
classDiagram
    class "CLI Entry Point" {
        +run(): void
    }
    class "CLIOptions" {
        +outDirPath: string
        +srcDirPath: string
        +project: string
        +outExtension: string
        +excludeDirs: string[]
        +quiet: boolean
        +sucraseOptions: Options
    }
    class "FileProcessor" {
        +buildDirectory(options): Promise~void~
        +buildFile(srcPath, outPath, options): Promise~void~
    }
    class "FileFinder" {
        +findFiles(options): Promise~FileInfo[]~
        +runGlob(options): Promise~FileInfo[]~
    }
    class "ProjectConfigReader" {
        +updateOptionsFromProject(options): Promise~void~
    }
    
    "CLI Entry Point" --> "CLIOptions": creates
    "CLI Entry Point" --> "FileProcessor": calls
    "FileProcessor" --> "FileFinder": uses
    "FileProcessor" --> "ProjectConfigReader": uses when needed
    "FileFinder" ..> "FileInfo": returns
```

Sources: [src/cli.ts:19-120](), [src/cli.ts:293-317]()

## Basic Usage

### Transforming a Directory

To transform a directory of JavaScript/TypeScript files:

```
sucrase --out-dir dist --transforms typescript,imports src
```

This command transforms all TypeScript files in the `src` directory, applying the TypeScript and imports transforms, and outputs the transformed files to the `dist` directory.

### Using with TypeScript Projects

To transform a TypeScript project using its tsconfig.json:

```
sucrase --project ./myproject
```

The CLI will read the project configuration from `tsconfig.json`, apply the appropriate transforms, and output files according to the project's `outDir` setting.

Sources: [src/cli.ts:63-92](), [src/cli.ts:253-291]()

## File Processing Workflow

When processing files, the CLI follows this workflow:

```mermaid
flowchart TD
    Input["Input: Command Line Arguments"]
    ValidateArgs["Validate Required Arguments"]
    BuildOptions["Build Options Object"]
    DecideMode{"Project or Directory Mode?"}
    
    ReadProject["Read tsconfig.json"]
    UpdateOptions["Update Options from Project"]
    FindFilesGlob["Find Files using Glob Patterns"]
    
    FindFilesDirect["Find Files Recursively in Directory"]
    
    ProcessFiles["Process Each File"]
    ReadFile["Read Source File"]
    TransformCode["Transform Code with Sucrase"]
    WriteFile["Write Output File"]
    
    Input --> ValidateArgs
    ValidateArgs --> BuildOptions
    BuildOptions --> DecideMode
    
    DecideMode -->|"Project Mode"| ReadProject
    ReadProject --> UpdateOptions
    UpdateOptions --> FindFilesGlob
    
    DecideMode -->|"Directory Mode"| FindFilesDirect
    
    FindFilesGlob --> ProcessFiles
    FindFilesDirect --> ProcessFiles
    
    ProcessFiles --> ReadFile
    ReadFile --> TransformCode
    TransformCode --> WriteFile
```

Sources: [src/cli.ts:293-317](), [src/cli.ts:127-162](), [src/cli.ts:164-251]()

## File Discovery

The CLI uses different strategies for finding files depending on whether it's in directory mode or project mode:

### Directory Mode

In directory mode, the CLI:
1. Recursively scans the source directory
2. Skips `node_modules`, `.git`, and any excluded directories
3. Processes files with extensions matching the selected transforms (e.g., `.ts`/`.tsx` for TypeScript)
4. Creates a corresponding output file structure in the destination directory

Sources: [src/cli.ts:127-162]()

### Project Mode

In project mode, the CLI:
1. Reads the `tsconfig.json` file
2. Processes files specified in the `files` property
3. Processes files matching patterns in the `include` property
4. Creates the appropriate output directory structure based on `outDir` in tsconfig
5. Applies appropriate transforms based on project settings

Sources: [src/cli.ts:164-251](), [src/cli.ts:253-291]()

## Integration with Require Hook

While the CLI is primarily used for ahead-of-time compilation, Sucrase also provides a require hook mechanism for runtime transformation. The CLI and require hook share the same transformation options structure, but the hook is configured programmatically rather than through command-line arguments.

The require hook can be useful during development, while the CLI is better suited for production builds. For more information about the require hook, refer to its implementation in the `register.ts` file.

Sources: [src/register.ts:1-88]()

## Example: Preserving Dynamic Import

When transforming code, Sucrase by default converts dynamic imports to requires, but this behavior can be controlled with the `--preserve-dynamic-import` option:

```
sucrase --out-dir dist --transforms typescript,imports --preserve-dynamic-import src
```

This preserves dynamic `import()` expressions in the output code, which is useful when targeting environments that support dynamic imports natively.

Sources: [src/cli.ts:51-52](), [integration-test/test-cases/register-cases/respects-preserve-dynamic-import-option/main.js:1-8]()

## Error Handling

The CLI provides error handling for common issues:

1. Missing required options
2. Unable to find or parse tsconfig.json
3. File system errors when reading or writing files

When an error occurs, the CLI outputs an informative message and exits with a non-zero status code.

Sources: [src/cli.ts:76-90](), [src/cli.ts:164-175]()

---

# Page: Build Tool Integrations

# Build Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/yarn.lock](benchmark/yarn.lock)
- [integration-test/yarn.lock](integration-test/yarn.lock)
- [integrations/gulp-plugin/README.md](integrations/gulp-plugin/README.md)
- [integrations/gulp-plugin/src/index.ts](integrations/gulp-plugin/src/index.ts)
- [integrations/gulp-plugin/yarn.lock](integrations/gulp-plugin/yarn.lock)
- [integrations/jest-plugin/CHANGELOG.md](integrations/jest-plugin/CHANGELOG.md)
- [integrations/jest-plugin/README.md](integrations/jest-plugin/README.md)
- [integrations/jest-plugin/package.json](integrations/jest-plugin/package.json)
- [integrations/jest-plugin/src/index.ts](integrations/jest-plugin/src/index.ts)
- [integrations/jest-plugin/yarn.lock](integrations/jest-plugin/yarn.lock)
- [integrations/webpack-loader/src/index.ts](integrations/webpack-loader/src/index.ts)
- [integrations/webpack-loader/yarn.lock](integrations/webpack-loader/yarn.lock)
- [integrations/webpack-object-rest-spread-plugin/yarn.lock](integrations/webpack-object-rest-spread-plugin/yarn.lock)
- [script/release.ts](script/release.ts)
- [script/sleep.ts](script/sleep.ts)

</details>



This page documents how to integrate Sucrase with popular build tools, including Jest, Webpack, and Gulp. These integrations allow you to use Sucrase's fast transformations within your existing build pipelines and testing workflows. For information about using Sucrase directly from the command line, see [Command Line Interface](#4.1).

## Integration Overview

Sucrase provides several official build tool integrations, each packaged separately as npm modules. These integrations wrap Sucrase's core transformation functionality and adapt it to work with specific build systems. All integrations follow a similar pattern:

1. They accept code as input (through the build tool's mechanisms)
2. They apply Sucrase transformations to the code
3. They return the transformed code to the build tool for further processing

```mermaid
flowchart LR
    SucraseCore["Sucrase Core Library"]
    
    subgraph "Build Tool Integrations"
        WebpackLoader["@sucrase/webpack-loader"]
        GulpPlugin["@sucrase/gulp-plugin"]
        JestPlugin["@sucrase/jest-plugin"]
    end
    
    subgraph "Configuration Options"
        Transforms["transforms: typescript, flow, jsx, imports, etc."]
        SourceMaps["sourceMapOptions"]
        JSXOptions["jsxRuntime, jsxPragma, etc."]
        OtherOptions["disableESTransforms, etc."]
    end
    
    WebpackLoader & GulpPlugin & JestPlugin --> SucraseCore
    Transforms & SourceMaps & JSXOptions & OtherOptions ---> SucraseCore
```

Sources: [integrations/jest-plugin/src/index.ts:1-54](), [integrations/webpack-loader/src/index.ts:1-12](), [integrations/gulp-plugin/src/index.ts:1-51]()

## Jest Plugin

The Jest plugin allows you to use Sucrase to transform your test files and source code when running Jest tests.

### Installation

```
npm install --save-dev @sucrase/jest-plugin sucrase
```
or
```
yarn add --dev @sucrase/jest-plugin sucrase
```

### Configuration

Configure the Jest plugin in your Jest configuration file (usually `jest.config.js`):

```javascript
module.exports = {
  transform: {
    "\\.(js|jsx|ts|tsx)$": "@sucrase/jest-plugin"
  }
}
```

For more advanced configuration, you can pass options directly to Sucrase:

```javascript
module.exports = {
  transform: {
    "\\.(js|jsx|ts|tsx)$": ["@sucrase/jest-plugin", { jsxRuntime: 'automatic' }]
  }
}
```

### How it Works

The Jest plugin automatically determines which transformations to apply based on the file extension:

```mermaid
flowchart TD
    InputFile["Input File"] --> FileExtension{"File Extension?"}
    
    FileExtension -->|".js, .jsx, .mjs, .cjs"| JSTransform["Apply: flow, jsx, jest transforms"]
    FileExtension -->|".ts"| TSTransform["Apply: typescript, jest transforms"]
    FileExtension -->|".tsx, .mts, .cts"| TSXTransform["Apply: typescript, jsx, jest transforms"]
    
    CheckESM{"Static ESM Support?"}
    JSTransform & TSTransform & TSXTransform --> CheckESM
    
    CheckESM -->|"No"| AddImports["Add imports transform"]
    CheckESM -->|"Yes"| SkipImports["Skip imports transform"]
    
    AddImports & SkipImports --> GenerateSourceMap["Generate Source Map"]
    GenerateSourceMap --> OutputCode["Output Transformed Code"]
```

Sources: [integrations/jest-plugin/src/index.ts:7-18](), [integrations/jest-plugin/src/index.ts:24-54](), [integrations/jest-plugin/README.md:1-33]()

## Webpack Loader

The Webpack loader allows you to use Sucrase to transform your code during the webpack build process.

### Installation

```
npm install --save-dev @sucrase/webpack-loader sucrase
```
or
```
yarn add --dev @sucrase/webpack-loader sucrase
```

### Configuration

Add the Sucrase loader to your webpack configuration:

```javascript
module.exports = {
  module: {
    rules: [
      {
        test: /\.(js|jsx|ts|tsx)$/,
        exclude: /node_modules/,
        use: {
          loader: '@sucrase/webpack-loader',
          options: {
            transforms: ['typescript', 'jsx']
          }
        }
      }
    ]
  }
};
```

### How it Works

The Webpack loader is a simple wrapper around Sucrase's transform function:

```mermaid
flowchart LR
    InputCode["Input Code"] --> WebpackLoader["@sucrase/webpack-loader"]
    WebpackOptions["loader options"] --> WebpackLoader
    FilePath["webpack file path"] --> WebpackLoader
    
    WebpackLoader --> SucraseTransform["Sucrase transform()"]
    SucraseTransform --> OutputCode["Output Transformed Code"]
    
    subgraph "Webpack Build Pipeline"
        InputCode
        WebpackLoader
        OutputCode
    end
```

Sources: [integrations/webpack-loader/src/index.ts:1-12]()

## Gulp Plugin

The Gulp plugin allows you to use Sucrase in Gulp-based build pipelines.

### Installation

```
npm install --save-dev @sucrase/gulp-plugin sucrase
```
or
```
yarn add --dev @sucrase/gulp-plugin sucrase
```

### Configuration

Use the Sucrase Gulp plugin in your gulpfile:

```javascript
const sucrase = require('@sucrase/gulp-plugin');

gulp.task('build', function() {
  return gulp.src('src/**/*.ts')
    .pipe(sucrase({
      transforms: ['typescript', 'imports']
    }))
    .pipe(gulp.dest('dist'));
});
```

### How it Works

The Gulp plugin processes files in Gulp's streaming pipeline:

```mermaid
flowchart TD
    InputFile["Input File"] --> CheckNull{"Is Null File?"}
    
    CheckNull -->|"Yes"| PassThrough["Pass Through Unchanged"]
    CheckNull -->|"No"| CheckStream{"Is Stream?"}
    
    CheckStream -->|"Yes"| ErrorStream["Error: Streaming Not Supported"]
    CheckStream -->|"No"| TransformFile["Transform With Sucrase"]
    
    TransformFile --> ChangeExtension["Change Extension to .js"]
    ChangeExtension --> OutputFile["Output Transformed File"]
    
    subgraph "Error Handling"
        TryCatch["Try-Catch Block"]
        ErrorMessage["Add File Path to Error Message"]
        EmitError["Emit Error Event"]
    end
    
    TransformFile -.-> TryCatch
    TryCatch -.-> ErrorMessage
    ErrorMessage -.-> EmitError
```

Sources: [integrations/gulp-plugin/src/index.ts:15-48](), [integrations/gulp-plugin/README.md:1-25]()

## Common Configuration Options

All Sucrase integrations accept the same configuration options, which are passed to Sucrase's core transformation function. The most important options are:

| Option | Type | Description |
|--------|------|-------------|
| `transforms` | string[] | Array of transforms to apply (typescript, flow, jsx, imports, react-hot-loader, react-display-name) |
| `jsxRuntime` | string | Control the JSX runtime ('classic' or 'automatic') |
| `jsxImportSource` | string | Specify the import source when using automatic JSX runtime |
| `jsxPragma` | string | JSX pragma to use (default is 'React.createElement') |
| `jsxFragmentPragma` | string | JSX fragment pragma to use (default is 'React.Fragment') |
| `preserveDynamicImport` | boolean | Whether to preserve dynamic import() statements |
| `disableESTransforms` | boolean | Whether to disable ES syntax transformations |
| `sourceMapOptions` | object | Options for source map generation |

### Transform Selection

Each integration attempts to select appropriate transforms based on the file extension, but you can always specify the exact transforms you want to apply:

```mermaid
flowchart TD
    FileInput["Source File"] --> ExtensionCheck{"File Extension?"}
    
    ExtensionCheck -->|".js/.jsx"| JSOptions["Default: jsx,flow transforms"]
    ExtensionCheck -->|".ts"| TSOptions["Default: typescript transform"]
    ExtensionCheck -->|".tsx"| TSXOptions["Default: typescript,jsx transforms"]
    
    JSOptions & TSOptions & TSXOptions --> UserOptions{"User Specified Options?"}
    
    UserOptions -->|"Yes"| UseUserOptions["Use User-Specified Transforms"]
    UserOptions -->|"No"| UseDefaults["Use Default Transforms"]
    
    UseUserOptions & UseDefaults --> ApplyTransforms["Apply Transforms"]
    ApplyTransforms --> OutputFile["Transformed JavaScript"]
```

Sources: [integrations/jest-plugin/src/index.ts:7-18](), [integrations/jest-plugin/README.md:19-33]()

## Integration Architecture

The following diagram illustrates how the build tool integrations fit into the overall Sucrase architecture:

```mermaid
flowchart TB
    SourceCode["Source Code"] --> BuildTools["Build Tool Integrations"]
    
    subgraph "Build Tools"
        Jest["Jest"]
        Webpack["Webpack"]
        Gulp["Gulp"]
    end
    
    subgraph "Sucrase Integrations"
        JestPlugin["@sucrase/jest-plugin"]
        WebpackLoader["@sucrase/webpack-loader"]
        GulpPlugin["@sucrase/gulp-plugin"]
    end
    
    Jest --> JestPlugin
    Webpack --> WebpackLoader
    Gulp --> GulpPlugin
    
    BuildTools --> SucraseCore["Sucrase Core"]
    
    JestPlugin & WebpackLoader & GulpPlugin --> SucraseCore
    
    subgraph "Sucrase Transformation Pipeline"
        Parser["Parser System"]
        TokenProcessor["Token Processor"]
        RootTransformer["Root Transformer"]
        Transformers["Specific Transformers (TS, Flow, JSX, etc)"]
    end
    
    SucraseCore --> Parser
    Parser --> TokenProcessor
    TokenProcessor --> RootTransformer
    RootTransformer --> Transformers
    Transformers --> TransformedCode["Transformed JavaScript"]
```

Sources: [integrations/jest-plugin/src/index.ts:1-54](), [integrations/webpack-loader/src/index.ts:1-12](), [integrations/gulp-plugin/src/index.ts:1-51]()

## Implementation Details

Each integration wraps Sucrase's core `transform` function, but handles input and output in ways specific to the build tool. 

### Jest Plugin Implementation

The Jest plugin:
1. Determines appropriate transforms based on file extension
2. Checks Jest's ESM support to decide whether to apply import transforms
3. Applies the transforms and generates source maps
4. Returns both the transformed code and source map

Key implementation details:

- Uses the Jest transform interface which provides a `process` function
- Adds source map support for debugger integration
- Supports ESM mode in Jest automatically

Sources: [integrations/jest-plugin/src/index.ts:24-54](), [integrations/jest-plugin/CHANGELOG.md:1-41]()

### Webpack Loader Implementation

The Webpack loader:
1. Gets the file path from webpack's remaining request chain
2. Extracts options from the webpack loader configuration
3. Calls Sucrase's transform function with the file content and options
4. Returns the transformed code for webpack to continue processing

Sources: [integrations/webpack-loader/src/index.ts:1-12]()

### Gulp Plugin Implementation

The Gulp plugin:
1. Creates a transform stream using through2
2. Handles null files and rejects streams (not supported)
3. Applies Sucrase transformations to file contents
4. Changes file extension to .js
5. Handles errors with improved error messages

Sources: [integrations/gulp-plugin/src/index.ts:15-48]()

## Version Compatibility and Maintenance

The build tool integrations are maintained separately from the core Sucrase package. When upgrading, keep these points in mind:

- The Jest plugin requires Jest ≥ 27 and Sucrase ≥ 3.25.0
- All integrations follow semantic versioning independently
- Recent major versions have moved Sucrase to be a peer dependency, requiring separate installation

For the most current compatibility information, check the respective package.json and CHANGELOG.md files of each integration.

Sources: [integrations/jest-plugin/package.json:1-17](), [integrations/jest-plugin/CHANGELOG.md:1-41](), [script/release.ts:15-22]()

---

# Page: Website & Demo

# Website & Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/.eslintrc.js](website/.eslintrc.js)
- [website/config/webpack.config.dev.js](website/config/webpack.config.dev.js)
- [website/config/webpack.config.prod.js](website/config/webpack.config.prod.js)
- [website/src/App.tsx](website/src/App.tsx)
- [website/src/Constants.ts](website/src/Constants.ts)
- [website/src/Editor.tsx](website/src/Editor.tsx)
- [website/src/EditorWrapper.tsx](website/src/EditorWrapper.tsx)
- [website/src/SucraseOptionsBox.tsx](website/src/SucraseOptionsBox.tsx)
- [website/src/URLHashState.ts](website/src/URLHashState.ts)
- [website/src/WorkerClient.ts](website/src/WorkerClient.ts)
- [website/tsconfig.json](website/tsconfig.json)

</details>



This document describes the Sucrase website and online demo, explaining its architecture, features, and implementation details. The website serves as an interactive playground for trying out Sucrase's transformation capabilities in real-time. For information about CLI tools, see [Command Line Interface](#4.1), and for build tool integrations, see [Build Tool Integrations](#4.2).

## Overview

The Sucrase website provides an interactive demo where users can:

1. Enter TypeScript, Flow, JSX, or modern JavaScript code
2. See the transformed output processed by Sucrase
3. Compare performance and output with Babel and TypeScript
4. Configure transformation options
5. Share code examples via URL

The site demonstrates Sucrase's key value proposition: fast transformation of modern JavaScript extensions with minimal configuration.

Sources: [website/src/App.tsx:97-183](), [website/src/Constants.ts:3-31]()

## Architecture

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        input["Input Editor"]
        options["Options Panel"]
        sucraseOutput["Sucrase Output"]
        babelOutput["Babel Output"]
        tsOutput["TypeScript Output"]
        debugOutput["Debug Views"]
    end
    
    subgraph "Client Logic"
        appState["App State Management"]
        urlState["URL Hash State"]
        workerClient["Worker Client"]
    end
    
    subgraph "Background Processing"
        worker["Web Worker"]
        sucrase["Sucrase Transformer"]
        babel["Babel Transformer"]
        typescript["TypeScript Transformer"]
        profiler["Performance Profiler"]
    end
    
    input --> appState
    options --> appState
    appState --> urlState
    appState --> workerClient
    workerClient <--> worker
    
    worker --> sucrase
    worker --> babel
    worker --> typescript
    worker --> profiler
    
    sucrase --> sucraseOutput
    babel --> babelOutput
    typescript --> tsOutput
    profiler --> sucraseOutput
    profiler --> babelOutput
    profiler --> tsOutput
    
    urlState --> appState
```

The website uses a three-tier architecture:
1. **User Interface**: React-based components for code editing and configuration
2. **Client Logic**: State management and worker communication
3. **Background Processing**: Web worker that handles transformation and profiling

This design ensures the UI remains responsive while potentially expensive code transformations are performed in the background.

Sources: [website/src/App.tsx:21-87](), [website/src/WorkerClient.ts:1-248]()

### Component Architecture

```mermaid
flowchart TD
    subgraph "App Component"
        app["App"]
        editorWrapper["EditorWrapper"]
        optionsBoxes["Options Boxes"]
    end
    
    subgraph "Options Components"
        sucraseOptions["SucraseOptionsBox"]
        compareOptions["CompareOptionsBox"]
        debugOptions["DebugOptionsBox"]
    end
    
    subgraph "Editor Components"
        editor["Editor (Monaco)"]
        fallbackEditor["Fallback Editor"]
    end
    
    subgraph "State Management"
        appState["App State"]
        urlHashState["URL Hash State"]
    end
    
    app --> editorWrapper
    app --> optionsBoxes
    
    optionsBoxes --> sucraseOptions
    optionsBoxes --> compareOptions
    optionsBoxes --> debugOptions
    
    editorWrapper --> editor
    editorWrapper --> fallbackEditor
    
    app <--> appState
    appState <--> urlHashState
```

The React component hierarchy separates the UI into manageable pieces with clear responsibilities. The main `App` component orchestrates the overall layout and state flow, while specialized components handle specific aspects of the interface.

Sources: [website/src/App.tsx:21-185](), [website/src/EditorWrapper.tsx:20-122](), [website/src/SucraseOptionsBox.tsx:112-244]()

## User Interface Features

### Editor Interface

The website provides a multi-editor interface with the following components:

1. **Input Editor**: For entering source code
2. **Sucrase Output**: Shows transformed code processed by Sucrase
3. **Babel Output**: Shows transformed code processed by Babel (optional)
4. **TypeScript Output**: Shows transformed code processed by TypeScript compiler (optional)
5. **Tokens View**: Displays token stream for debugging (optional)
6. **Source Map View**: Displays source map for debugging (optional)

Each editor panel includes a label, transformation time (when applicable), and Monaco-based code editor.

Sources: [website/src/App.tsx:127-176](), [website/src/EditorWrapper.tsx:20-99](), [website/src/Editor.tsx:17-61]()

### Configuration Options

The interface provides several configuration panels:

1. **Sucrase Options**:
   - Transformations (jsx, typescript, flow, imports, etc.)
   - JSX runtime settings
   - Module interop options
   - Other transformation options

2. **Compare Options**:
   - Toggle Babel comparison
   - Toggle TypeScript comparison

3. **Debug Options**:
   - Show token stream
   - Show source map

These options allow users to customize the transformation behavior and see how different tools handle the same code.

Sources: [website/src/SucraseOptionsBox.tsx:112-244](), [website/src/Constants.ts:33-87]()

## State Management

### Application State

The website maintains several state components:

1. **User Code**: The input code to be transformed
2. **Sucrase Options**: Configuration for Sucrase transformations
3. **Compare Options**: Settings for comparison with other tools
4. **Debug Options**: Settings for debug information
5. **Output**: Transformed code and performance results

State updates trigger the transformation pipeline to recalculate outputs.

```mermaid
flowchart TD
    subgraph "App State"
        code["Input Code"]
        sucraseOptions["Sucrase Options"]
        compareOptions["Compare Options"]
        debugOptions["Debug Options"]
    end
    
    subgraph "Derived State"
        sucraseOutput["Sucrase Output"]
        babelOutput["Babel Output"]
        tsOutput["TypeScript Output"]
        tokens["Token Stream"]
        sourceMap["Source Map"]
        timings["Performance Metrics"]
    end
    
    code --> workerClient["Worker Client"]
    sucraseOptions --> workerClient
    compareOptions --> workerClient
    debugOptions --> workerClient
    
    workerClient --> sucraseOutput
    workerClient --> babelOutput
    workerClient --> tsOutput
    workerClient --> tokens
    workerClient --> sourceMap
    workerClient --> timings
```

Sources: [website/src/App.tsx:21-95](), [website/src/WorkerClient.ts:21-45]()

### URL Hash State

The website uses the URL hash to persist and share the current state, including:

1. Code (optionally compressed for larger examples)
2. Selected transformations
3. Configuration options
4. Comparison settings
5. Debug settings

This allows users to share examples by simply copying the URL.

The URL hash state is loaded on page load and updated whenever the state changes:

```mermaid
sequenceDiagram
    participant URL as URL Hash
    participant App as App Component
    participant Worker as Web Worker
    
    URL->>App: Load initial state
    App->>Worker: Send config
    Worker->>App: Return transformed code
    Worker->>App: Return compressed code
    App->>URL: Update hash with compressed code
    
    Note over URL,App: When user changes input
    App->>Worker: Send new config
    Worker->>App: Return new transforms
    Worker->>App: Return new compressed code
    App->>URL: Update hash with new state
```

Sources: [website/src/URLHashState.ts:1-159](), [website/src/App.tsx:76-87]()

## Web Worker Architecture

To ensure the UI remains responsive, all transformation and profiling work happens in a background web worker:

### Worker Communication Flow

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Client as Worker Client
    participant Worker as Web Worker
    
    UI->>Client: updateConfig(code, options)
    Client->>Worker: SET_CONFIG
    Worker-->>Client: RESPONSE
    
    Client->>Worker: RUN_SUCRASE
    Worker-->>Client: RESPONSE (sucraseCode)
    
    Client->>Worker: RUN_BABEL
    Worker-->>Client: RESPONSE (babelCode)
    
    Client->>Worker: PROFILE_SUCRASE
    Worker-->>Client: RESPONSE (timeMs)
    
    Client->>Worker: PROFILE_BABEL
    Worker-->>Client: RESPONSE (timeMs)
    
    Client->>UI: updateState(results)
```

The worker performs several key tasks:

1. **Code Transformation**: Using Sucrase, Babel, and TypeScript
2. **Performance Profiling**: Measuring transformation time
3. **Code Compression**: For URL state persistence
4. **Token Generation**: For debugging
5. **Source Map Generation**: For debugging

This architecture ensures potentially long-running operations don't block the UI thread, keeping the interface responsive even with large files or complex transformations.

Sources: [website/src/WorkerClient.ts:46-248](), [website/src/App.tsx:89-95]()

## Build and Deployment

### Build Configuration

The website uses webpack for bundling with two configurations:

1. **Development**: Optimized for fast rebuilds and debugging
2. **Production**: Optimized for performance and bundle size

Both configurations use the Sucrase webpack loader to transform the website's own TypeScript and JSX code.

Key build features:

| Feature | Development | Production |
|---------|------------|------------|
| Source Maps | Yes (eval) | Optional |
| Minification | No | Yes |
| Hot Reloading | Yes | No |
| Sucrase Options | jsx, typescript, react-hot-loader | jsx, typescript |
| JSX Runtime | automatic | automatic |

The Monaco editor is included as a pre-bundled dependency for code editing capabilities.

Sources: [website/config/webpack.config.dev.js:25-152](), [website/config/webpack.config.prod.js:32-168]()

## Demo Content and Default Values

The website comes with default sample code that demonstrates TypeScript and JSX features:

```typescript
// Default code shows TypeScript generics, arrays, and JSX
import React, { Component } from "react";

type Reducer<T, U> = (u: U, t: T) => U;

function reduce<T, U>(arr: Array<T>, reducer: Reducer<T, U>, base: U): U {
  let acc = base;
  for (const value of arr) {
    acc = reducer(acc, value);
  }
  return acc;
}

class App extends Component {
  render() {
    return <span>Hello, world!</span>;
  }
}
```

Default configuration enables the most common transformations (jsx, typescript, imports) with standard settings to demonstrate Sucrase's primary use cases.

Sources: [website/src/Constants.ts:3-67](), [website/src/Constants.ts:54-67]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [script/build.ts](script/build.ts)
- [script/lint.ts](script/lint.ts)
- [tsconfig.json](tsconfig.json)
- [website/package.json](website/package.json)
- [website/yarn.lock](website/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This guide provides comprehensive instructions for developers who want to contribute to or modify Sucrase. It covers the development environment setup, build process, testing, and benchmarking procedures specific to the Sucrase codebase. For information about using Sucrase in your own projects, see [Installation & Usage](#1.1).

## Setting Up the Development Environment

To begin developing Sucrase, you'll need to set up your environment with the following prerequisites:

1. **Node.js**: Version 16+ recommended (minimum supported version is 14.17+)
2. **Yarn**: Used for dependency management

Start by cloning the repository and installing dependencies:

```bash
git clone https://github.com/alangpierce/sucrase.git
cd sucrase
yarn
```

Sources: [package.json:82-84]()

## Build System

Sucrase uses a self-bootstrapping build system where it compiles itself.

### Building Sucrase

There are two main build modes:

1. **Fast build** (for development): Builds components in parallel and skips type generation
2. **Full build** (for releases): Builds everything sequentially with type generation

```bash
# Fast build for development
yarn fast-build

# Full build for release
yarn build
```

### Build Process Visualization

```mermaid
flowchart TD
    subgraph "Build Process"
        build["yarn build"]
        fastBuild["yarn fast-build"]
        
        build --> removeDist["Remove ./dist"]
        fastBuild --> removeDist
        
        removeDist --> initialBuild["Build with installed Sucrase version"]
        initialBuild --> selfBuild1["First self-build"]
        selfBuild1 --> selfBuild2["Second self-build"]
        selfBuild2 --> validateBuild["Validate builds match"]
        validateBuild --> typeGen["Generate .d.ts files"]
        
        fastBuild -..-> |"Skips"| selfBuild1
        fastBuild -..-> |"Skips"| typeGen
    end
    
    subgraph "Components Built"
        buildSucrase["Build Sucrase Core"]
        buildIntegrations["Build Integrations"]
        buildBenchmark["Build Benchmark"]
        buildWebsite["Build Website"]
    end
    
    build --> buildSucrase
    build --> buildIntegrations
    build --> buildBenchmark
    build --> buildWebsite
    
    fastBuild --> |"Parallel"| buildSucrase
    fastBuild --> |"Parallel"| buildIntegrations
    fastBuild --> |"Parallel"| buildBenchmark
    fastBuild --> |"Parallel"| buildWebsite
```

The full build process performs a multi-stage self-compilation to ensure consistency:

1. First builds Sucrase with the installed version (previous release)
2. Then builds itself with the newly compiled version
3. Builds itself again and compares outputs to ensure they match
4. Generates TypeScript declaration files

Sources: [script/build.ts:14-31](), [script/build.ts:43-68]()

## Project Structure

```mermaid
flowchart TD
    root["Sucrase Repository"] --> src["src/ - Core source code"]
    root --> test["test/ - Unit tests"]
    root --> integrations["integrations/ - Build tool plugins"]
    root --> benchmark["benchmark/ - Performance tests"]
    root --> example-runner["example-runner/ - Tests against real projects"]
    root --> spec-compliance-tests["spec-compliance-tests/ - Compatibility tests"]
    root --> website["website/ - Project website and demo"]
    root --> script["script/ - Build and dev scripts"]
    
    src --> parser["Parser system"]
    src --> transformers["Transformers"]
    src --> tokenProcessor["Token processing"]
    src --> utils["Utility functions"]
    
    integrations --> gulp["gulp-plugin"]
    integrations --> jest["jest-plugin"]
    integrations --> webpack["webpack-loader"]
    integrations --> webpack-plugin["webpack-object-rest-spread-plugin"]
```

The project uses TypeScript throughout, with strict type checking enabled.

Sources: [tsconfig.json:3-13](), [tsconfig.json:15-24]()

## Testing

Sucrase has several types of tests to ensure code quality and compatibility.

### Running Tests

```bash
# Run all tests and linting
yarn test

# Run only the unit tests
yarn test-only

# Run tests with coverage
yarn test-with-coverage
```

### Test Types

| Test Type | Command | Purpose |
|-----------|---------|---------|
| Unit Tests | `yarn test-only` | Test individual components with Mocha |
| Integration Tests | `yarn integration-test` | Test integration with build systems |
| Spec Compliance | `yarn test262` | Test compatibility with ECMAScript spec |
| Babel Tests | `yarn check-babel-tests` | Verify compatibility with Babel |
| Example Projects | `yarn run-examples <project>` | Test against real-world codebases |

The test suite is run automatically on GitHub Actions for all pull requests.

Sources: [package.json:29-35](), [.github/workflows/build.yml:10-62]()

## Linting and Code Style

Sucrase uses ESLint with TypeScript support for code quality and formatting.

```bash
# Run linting
yarn lint

# Fix automatic lint issues
yarn lint-fix
```

The linting configuration enforces consistent code style across the codebase, with special handling for TypeScript-specific rules.

Sources: [script/lint.ts:10-62](), [.eslintrc.js:1-115]()

## Benchmarking

Performance is critical for Sucrase, so there's a comprehensive benchmarking system.

```mermaid
flowchart TD
    subgraph "Benchmarking System"
        benchmark["yarn benchmark"] --> benchmarkProject["Run benchmark on a project"]
        benchmarkCompare["yarn benchmark-compare"] --> compareVersions["Compare with previous version"]
        microBenchmark["yarn microbenchmark"] --> specificFeatures["Test specific features"]
    end
    
    subgraph "CI Integration"
        pr["Pull Request"] --> runBenchmark["Run benchmark"]
        runBenchmark --> comparePerfArtifact["Generate performance comparison"]
        comparePerfArtifact --> reportInPR["Report in PR comment"]
    end
```

### Running Benchmarks

```bash
# Run basic benchmark
yarn benchmark

# Compare with previous version
yarn benchmark-compare

# Run micro-benchmarks for specific features
yarn microbenchmark

# Profile using Node.js inspector
yarn profile
```

The CI pipeline automatically compares performance with the main branch for each pull request.

Sources: [package.json:19-21](), [.github/workflows/build.yml:63-88]()

## Example Runner

Sucrase includes an example runner system to test against real-world projects like React, Babel, and others. This helps ensure compatibility with complex codebases.

```bash
# Run examples for specific projects
yarn run-examples babel react
```

This feature is particularly useful for testing changes that might affect real-world code patterns.

Sources: [package.json:28](), [.github/workflows/build.yml:45-62]()

## Debugging and Profiling

For performance investigation, Sucrase provides profiling tools:

```bash
# Profile Sucrase execution
yarn profile

# Profile on a specific project
yarn profile-project
```

Sources: [package.json:24-25]()

## Release Process

When preparing a release:

1. Make sure all tests pass: `yarn test`
2. Run the full build: `yarn build`
3. Use the release script: `yarn release`

The release script handles version bumping, tagging, and publishing to npm.

Sources: [package.json:27]()

## Continuous Integration

Sucrase uses GitHub Actions for continuous integration, running:

1. Linting and unit tests
2. Integration tests
3. Spec compliance tests
4. Tests on different Node.js versions
5. Example project tests
6. Performance benchmarking

Pull requests are checked against all these tests before merging.

```mermaid
flowchart TD
    pr["Pull Request"] --> mainTests["Lint and Core Tests"]
    pr --> nodeVersions["Test on Different Node.js Versions"]
    pr --> exampleTests["Test Example Projects"]
    pr --> perfBenchmark["Performance Benchmark"]
    
    mainTests --> lint["Linting"]
    mainTests --> unitTests["Unit Tests"]
    mainTests --> integrationTests["Integration Tests"]
    mainTests --> specTests["Spec Compliance Tests"]
    
    perfBenchmark --> comparePerf["Compare Performance"]
    comparePerf --> reportPerf["Report Results"]
```

Sources: [.github/workflows/build.yml:1-89]()

---

# Page: Building & Testing

# Building & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [script/build.ts](script/build.ts)
- [script/lint.ts](script/lint.ts)
- [tsconfig.json](tsconfig.json)
- [website/package.json](website/package.json)
- [website/yarn.lock](website/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This document explains how to build Sucrase from source and run its test suite. It provides detailed instructions for developers who want to contribute to or modify Sucrase. For information about benchmarking and performance optimization, see [Benchmarking & Performance](#5.2), and for details on the example runner system, see [Example Runner](#5.3).

## Prerequisites

Before building or testing Sucrase, you need:

- Node.js (v14 or newer, as specified in [package.json:82-84]())
- Yarn package manager

## Build System Overview

Sucrase uses a custom build system implemented in TypeScript. The build process handles compilation of source files, generating type definitions, and building integration packages.

### Build Process Diagram

```mermaid
flowchart TD
    source["Source Code"] --> build["yarn build"]
    build --> fast_check{"--fast flag?"}
    
    fast_check -->|"Yes"| parallel["Run builds in parallel<br>Skip types & dependencies"]
    fast_check -->|"No"| sequential["Run builds sequentially<br>with full verification"]
    
    parallel --> basic["Basic Compilation"]
    sequential --> deps["Install dependencies"]
    deps --> basic
    basic --> self_build["Self-build process"]
    self_build --> types["Generate TypeScript<br>declaration files"]
    
    sequential --> integrations["Build integrations"]
    parallel --> integrations
    
    sequential --> website["Prepare website"]
    parallel --> website
    
    subgraph "Integrations"
        gulp["Gulp Plugin"]
        jest["Jest Plugin"]
        webpack["Webpack Loader"] 
        webpack_plugin["Webpack Object<br>Rest Spread Plugin"]
    end
    
    integrations --> gulp & jest & webpack & webpack_plugin
```

Sources: [script/build.ts](), [package.json:14-36]()

## Building Sucrase

### Basic Build

To build Sucrase, run:

```bash
yarn build
```

This runs the build script which:
1. Builds the benchmarking tools
2. Compiles the main Sucrase source code
3. Builds all integrations (gulp, jest, webpack)
4. Prepares the website for development

Sources: [script/build.ts:14-31](), [package.json:15]()

### Fast Build

For quicker development iterations:

```bash
yarn fast-build
```

This runs all build steps in parallel and skips type generation and dependency updating.

Sources: [script/build.ts:12](), [script/build.ts:24-26](), [package.json:16]()

### Clean Build

To remove all build artifacts and start fresh:

```bash
yarn clean
```

This removes the `dist`, `dist-self-build`, and `dist-types` directories.

Sources: [package.json:17]()

## Self-Build Process

Sucrase employs a multi-phase compilation process to ensure it can correctly compile itself:

```mermaid
flowchart TD
    source["Source Code<br>/src"] --> check{"Fast Mode?"}
    check -->|"Yes"| sucrase1["Sucrase Compilation<br>(Normal)"]
    check -->|"No"| sucrase1_full["Sucrase Compilation<br>(Previous version)"]
    
    sucrase1_full --> self_build["Self-Build<br>/dist-self-build"]
    self_build --> replace["Replace ./dist<br>with self-build"]
    replace --> second_build["Second Self-Build"]
    second_build --> diff["Compare Builds<br>Must be identical"]
    
    diff --> tsc["TypeScript Compiler<br>(Declaration files)"]
    tsc --> merge["Merge declarations<br>into ./dist/types"]
    
    sucrase1 --> done1["Build Complete"]
    merge --> done2["Build Complete"]
```

This self-verification ensures that Sucrase can reliably compile its own code, preventing potential regressions.

Sources: [script/build.ts:43-68]()

## Building Integrations

The build system also handles compilation of Sucrase's various integrations:

```bash
yarn build
```

For each integration package, the build process:
1. Installs dependencies (if not in fast mode)
2. Links to the local Sucrase package
3. Compiles the TypeScript source files
4. Generates TypeScript declaration files

Sources: [script/build.ts:70-93]()

## Testing

Sucrase has a comprehensive testing system to ensure code quality and compatibility.

### Test Structure Overview

```mermaid
flowchart LR
    test["yarn test"] --> lint["yarn lint"]
    test --> test_only["yarn test-only"]
    
    test_only --> mocha["Mocha Tests<br>./test/**/*.ts"]
    
    subgraph "Test Types"
        unit["Unit Tests"]
        integration["Integration Tests"]
        compliance["Spec Compliance"]
        example["Example Projects"]
    end
    
    mocha --> unit
    
    integration_test["yarn integration-test"] --> integration
    test262["yarn test262"] --> compliance
    babel_test["yarn check-babel-tests"] --> compliance
    run_examples["yarn run-examples"] --> example
    
    coverage["yarn test-with-coverage"] --> cov_report["Coverage Reports"]
```

Sources: [package.json:29-35](), [.github/workflows/build.yml:10-24]()

### Running Unit Tests

To run the core test suite:

```bash
yarn test-only
```

This runs all tests in the `./test` directory using Mocha.

Sources: [package.json:30]()

### Code Coverage

To generate test coverage reports:

```bash
yarn test-with-coverage
```

To report coverage to Codecov:

```bash
yarn report-coverage
```

Sources: [package.json:34-35]()

### Integration Tests

To verify that Sucrase works correctly with various build tools:

```bash
yarn integration-test
```

This runs integration tests for the Gulp, Jest, and Webpack integrations.

Sources: [package.json:31](), [.github/workflows/build.yml:22]()

### Spec Compliance Tests

Sucrase includes tests against the official ECMAScript test suite (Test262):

```bash
yarn test262
```

It also checks compatibility with Babel's test cases:

```bash
yarn check-babel-tests
```

Sources: [package.json:32-33](), [.github/workflows/build.yml:23-24]()

## Linting

Sucrase uses ESLint and TypeScript's type checker for code quality.

```bash
yarn lint
```

This runs:
- TypeScript type checking (`tsc --noEmit`)
- ESLint on all TypeScript files

To automatically fix linting issues:

```bash
yarn lint-fix
```

Sources: [script/lint.ts](), [package.json:22-23](), [.eslintrc.js]()

## Development Workflow

A typical development workflow looks like this:

```mermaid
flowchart TD
    start["Clone Repository"] --> install["yarn install"]
    install --> change["Make Code Changes"]
    change --> fast["yarn fast-build"]
    fast --> test["yarn test-only"]
    test --> success{"Tests Pass?"}
    
    success -->|"No"| change
    success -->|"Yes"| full["yarn build"]
    full --> full_test["yarn test"]
    full_test --> lint_pass{"Linting Passes?"}
    
    lint_pass -->|"No"| fix["yarn lint-fix"]
    fix --> change
    
    lint_pass -->|"Yes"| pr["Create Pull Request"]
    pr --> ci["CI Pipeline Runs"]
    
    subgraph "CI Process"
        build_ci["Build"]
        lint_ci["Lint"]
        test_ci["Tests"]
        integration_ci["Integration Tests"]
        spec_ci["Spec Compliance"]
        examples_ci["Example Projects"]
        perf_ci["Performance"]
    end
    
    ci --> build_ci --> lint_ci --> test_ci --> integration_ci --> spec_ci --> examples_ci --> perf_ci
```

Sources: [.github/workflows/build.yml](), [package.json:14-35]()

## Continuous Integration

Sucrase uses GitHub Actions for continuous integration. The CI process:

1. Runs the build
2. Runs linting checks
3. Runs tests with coverage reporting
4. Runs integration tests
5. Runs spec compliance tests (Test262 and Babel tests)
6. Tests against real-world example projects
7. Runs performance benchmarks compared to the main branch

Sources: [.github/workflows/build.yml:10-88]()

## Table of Available Commands

| Command | Description |
|---------|-------------|
| `yarn build` | Full build of all Sucrase components |
| `yarn fast-build` | Quick build for development |
| `yarn clean` | Remove all build artifacts |
| `yarn lint` | Run linting checks |
| `yarn lint-fix` | Fix linting issues automatically |
| `yarn test` | Run linting and all tests |
| `yarn test-only` | Run just the tests (no linting) |
| `yarn integration-test` | Run integration tests |
| `yarn test262` | Run ECMAScript spec compliance tests |
| `yarn check-babel-tests` | Run Babel compatibility tests |
| `yarn test-with-coverage` | Run tests with code coverage |
| `yarn report-coverage` | Submit coverage reports to Codecov |

Sources: [package.json:14-35]()

---

# Page: Benchmarking & Performance

# Benchmarking & Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/benchmark.ts](benchmark/benchmark.ts)
- [benchmark/package.json](benchmark/package.json)
- [benchmark/profile.ts](benchmark/profile.ts)
- [benchmark/sample/expression.ts](benchmark/sample/expression.ts)

</details>



This page documents Sucrase's benchmarking system that measures and compares the performance of Sucrase against other JavaScript/TypeScript transpilers. The benchmarking tools provide a standardized way to evaluate compilation speed in various scenarios and are critical for ensuring Sucrase maintains its primary value proposition as a high-performance transpiler.

For information about building and testing Sucrase, see [Building & Testing](#5.1).

## Benchmarking Architecture

Sucrase's benchmarking system is designed to provide consistent, repeatable performance measurements across different JavaScript/TypeScript transpilers. The system can handle various codebases and measurement approaches to provide both quick development-time feedback and comprehensive comparisons for documentation.

```mermaid
flowchart TD
    subgraph "Benchmark Runners"
        benchJest["benchmarkJest()"]
        benchJestDiff["benchmarkJestForDiff()"]
        benchJestDev["benchmarkJestForDev()"]
        benchProject["benchmarkProject()"]
        benchSample["benchmarkSample()"]
        benchTest["benchmarkTest()"]
    end

    subgraph "Core Benchmarking Logic"
        benchFiles["benchmarkFiles()"]
        runBenchmark["runBenchmark()"]
        getJestFiles["getJestFiles()"]
    end

    subgraph "Transpilers"
        sucrase["Sucrase"]
        swc["swc"]
        esbuild["esbuild"]
        typescript["TypeScript"]
        babel["Babel"]
    end

    CLI["Command Line Interface"] --> |"benchmark [type]"| main
    main["main()"] --> |"selects benchmark type"| Benchmark

    Benchmark --> benchJest
    Benchmark --> benchJestDiff
    Benchmark --> benchJestDev
    Benchmark --> benchProject
    Benchmark --> benchSample
    Benchmark --> benchTest

    benchJest --> benchFiles
    benchJestDiff --> benchFiles
    benchJestDev --> benchFiles
    benchProject --> benchFiles
    benchSample --> benchFiles
    benchTest --> benchFiles

    benchJest --> getJestFiles
    benchJestDiff --> getJestFiles
    benchJestDev --> getJestFiles

    benchFiles --> runBenchmark
    runBenchmark --> |"measures"| sucrase
    runBenchmark --> |"measures"| swc
    runBenchmark --> |"measures"| esbuild
    runBenchmark --> |"measures"| typescript
    runBenchmark --> |"measures"| babel

    runBenchmark --> |"outputs"| Results["Performance Results"]
```

Sources: [benchmark/benchmark.ts:15-34](), [benchmark/benchmark.ts:84-135](), [benchmark/benchmark.ts:212-351]()

## Benchmark Types

Sucrase offers several benchmark types to test performance in different scenarios:

| Benchmark Type | Command | Description |
|---------------|---------|-------------|
| Jest | `jest` | Benchmarks against the Jest codebase (~360k lines of code) |
| Jest (diff) | `jest-diff` | Jest benchmark with JSON output for comparing changes |
| Jest (dev) | `jest-dev` | Jest benchmark with warm-up, optimized for development testing |
| Project | `project <path>` | Benchmarks against a custom project directory |
| Sample | `sample` | Benchmarks against a representative 1000-line sample file |
| Test | `test` | Runs a small code snippet for output validation |

Each benchmark type is designed for specific use cases:

1. **Jest Benchmark**: The primary benchmark used in Sucrase's README and for performance comparison with other tools. It uses Jest's codebase because it's a real-world, large TypeScript/JavaScript codebase.

2. **Project Benchmark**: Useful for testing performance against any arbitrary codebase, helpful for identifying performance issues in specific code patterns.

3. **Sample Benchmark**: A smaller, more focused benchmark that's useful for rapid iteration during development.

4. **Test Benchmark**: Less about performance and more about ensuring that each tool correctly transforms code as expected.

Sources: [benchmark/benchmark.ts:15-180]()

## Running the Benchmarks

The benchmarking system is run from the command line using the benchmarking script:

```
yarn benchmark [benchmark-type] [options]
```

For example, to run the Jest benchmark:

```
yarn benchmark jest
```

To benchmark a custom project:

```
yarn benchmark project /path/to/project
```

### Benchmark Configuration Options

The benchmark system supports several configuration options that control how benchmarks are run:

| Option | Description |
|--------|-------------|
| `numIterations` | Number of times to compile the entire list of files |
| `warmUp` | When true, runs each benchmark for a few seconds untimed before timing (stabilizes results) |
| `printOutput` | When true, prints the resulting source code for inspection |
| `sucraseOnly` | When true, stops after benchmarking Sucrase (skip other tools) |
| `jsonOutput` | When true, outputs results in JSON format for external tools |

Sources: [benchmark/benchmark.ts:182-205]()

## Profiling Sucrase

In addition to the benchmarking system, Sucrase provides a dedicated profiling tool that works with Chrome DevTools for Node.js. This tool repeatedly runs Sucrase on sample code while profiling, allowing developers to identify performance bottlenecks.

```mermaid
flowchart LR
    Start["Profile Script"] --> LoadSample["Load Sample File"]
    LoadSample --> StartProfiling["Start Chrome DevTools Profiling"]
    StartProfiling --> RunSucrase["Run Sucrase 3000 times"]
    RunSucrase --> EndProfiling["End Profiling"]
    EndProfiling --> Analyze["Analyze Results in Chrome DevTools"]
```

To run the profiler:

```
node benchmark/profile.ts [sample-file]
```

This will profile Sucrase's processing of the specified sample file (or `sample.tsx` by default). Ensure Chrome DevTools for Node is open to capture the profiling data.

Sources: [benchmark/profile.ts:1-24]()

## Benchmarking Considerations

The benchmarking system documentation highlights several important considerations that affect performance measurement and comparison:

### JIT Warm-up Effects

Sucrase, being written in JavaScript, is subject to V8's just-in-time (JIT) compilation optimizations. This means:

- Sucrase runs more slowly at first, then gets significantly faster as V8 applies optimizations
- Measurements can vary by as much as 2x depending on whether warm-up time is included
- Native compiled tools like swc (Rust) and esbuild (Go) don't experience this effect

The benchmark options include a `warmUp` flag to control whether a warm-up period is included.

### Single-threading vs. Multi-threading

The benchmarking system focuses on measuring single-threaded performance for fair comparison:

- Some tools (like esbuild and swc) have built-in parallelism
- Sucrase doesn't, but can be run in parallel using external worker pools
- The benchmark enforces single-threaded execution for all tools to compare core algorithm efficiency

### Tool Configuration Equivalence

Each tool being compared is configured to perform similar transformations:

- TypeScript/Flow type removal
- JSX transpilation
- Import/export transformation to CommonJS
- Minimal other transformations

The `test` benchmark can be used to verify that each tool produces equivalent output.

Sources: [benchmark/benchmark.ts:37-83]()

## Performance Results Interpretation

The benchmark system reports results in two key metrics:

1. **Total time**: How long it took to process all code
2. **Lines per second**: How many lines of code were processed per second

```mermaid
flowchart TD
    Results["Benchmark Results"] --> TimeMetric["Total Time (seconds)"]
    Results --> LinesMetric["Lines Per Second"]
    
    subgraph "Performance Factors"
        JIT["JIT Warm-up"]
        Threading["Threading Model"]
        ConfigDiffs["Tool Configuration Differences"]
        InputSize["Input Codebase Size"]
    end
    
    JIT --> |"affects"| Results
    Threading --> |"affects"| Results
    ConfigDiffs --> |"affects"| Results
    InputSize --> |"affects"| Results
    
    subgraph "Comparison Context"
        READMEBench["README Benchmark (Jest)"]
        DevBench["Development Benchmarks"]
    end
    
    READMEBench --> |"no warm-up,\nlarge codebase"| Results
    DevBench --> |"with warm-up,\nfocused testing"| Results
```

When interpreting performance results, consider:

1. The README benchmark doesn't include warm-up to represent real-world performance in build systems
2. Development benchmarks typically use warm-up for more stable comparisons
3. Results are highly dependent on the test codebase and specific transformations enabled

Sources: [benchmark/benchmark.ts:353-373]()

## Implementation Details

The benchmark system implementation follows these key steps:

1. **File Collection**: Gathers JavaScript/TypeScript files to benchmark, either from Jest, a custom project, or samples
2. **Transpiler Setup**: Configures each transpiler with equivalent settings
3. **Iteration**: Runs each transpiler over the collected files for the specified number of iterations
4. **Timing**: Measures execution time using high-precision timers
5. **Reporting**: Calculates statistics and outputs results in human-readable or JSON format

For the Jest benchmark specifically, the system:
1. Clones the Jest repository at a fixed commit hash
2. Makes minor code modifications for tool compatibility
3. Loads and processes all TypeScript/JavaScript files

Sources: [benchmark/benchmark.ts:84-109](), [benchmark/benchmark.ts:301-351]()

## Conclusion

Sucrase's benchmarking system provides a crucial tool for maintaining the project's performance focus. By offering standardized comparisons against other popular transpilers, it helps ensure that Sucrase continues to deliver on its promise of being an extremely fast TypeScript/JSX/Flow transformer. The system's flexibility allows both for public performance reporting and internal development optimization.

---

# Page: Example Runner

# Example Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-runner/example-configs/babel.patch](example-runner/example-configs/babel.patch)
- [example-runner/example-configs/babel.revision](example-runner/example-configs/babel.revision)
- [example-runner/example-configs/react.patch](example-runner/example-configs/react.patch)
- [example-runner/example-runner.ts](example-runner/example-runner.ts)

</details>



The Example Runner is a testing system designed to verify that Sucrase can successfully transform and run real-world codebases. It automates the process of cloning, patching, and testing third-party projects with Sucrase's transformations, ensuring that Sucrase remains compatible with popular JavaScript and TypeScript repositories.

For information about running standard tests and benchmarks, see [Building & Testing](#5.1) and [Benchmarking & Performance](#5.2).

## Overview

The Example Runner addresses the challenge of maintaining compatibility with real-world codebases. By regularly testing Sucrase against projects like Babel, React, and TSLint, the system helps detect regressions and compatibility issues that might not be caught by standard unit tests.

```mermaid
flowchart TD
    subgraph "Example Runner System"
        ER["example-runner.ts"] --> |"Clones & configures"| Repos["Example Repositories"]
        Repos --> |"Applies patches"| PatchedRepos["Patched Repositories"]
        ER --> |"Links"| SucrasePackages["Sucrase & Integrations"]
        PatchedRepos --> |"References"| SucrasePackages
        PatchedRepos --> |"Runs tests"| TestResults["Test Results"]
    end
```

Sources: [example-runner/example-runner.ts:1-117]()

## Key Components

The Example Runner consists of several key components that work together:

1. **Main Runner Script**: Coordinates the testing process for each example repository
2. **Example Configurations**: Contains revision information and patches for each project
3. **Integration Packages**: Sucrase integrations that need to be linked to the example projects

```mermaid
classDiagram
    class "ExampleRunner" {
        +EXAMPLES: Map
        +INTEGRATIONS: string[]
        +main(): void
        +runProject(project, shouldSave): boolean
    }
    
    class "ExampleConfig" {
        +revision: string
        +patch: string
    }
    
    class "IntegrationPackage" {
        +name: string
        +linkCommand: string
    }
    
    "ExampleRunner" --> "ExampleConfig" : uses
    "ExampleRunner" --> "IntegrationPackage" : links
```

Sources: [example-runner/example-runner.ts:7-22](), [example-runner/example-runner.ts:24-111]()

## Example Projects

The Example Runner tests Sucrase against the following projects:

| Project Name | Repository URL |
|-------------|----------------|
| decaffeinate | https://github.com/decaffeinate/decaffeinate.git |
| decaffeinate-parser | https://github.com/decaffeinate/decaffeinate-parser.git |
| coffee-lex | https://github.com/decaffeinate/coffee-lex.git |
| babel | https://github.com/babel/babel.git |
| react | https://github.com/facebook/react.git |
| tslint | https://github.com/palantir/tslint.git |
| apollo-client | https://github.com/apollographql/apollo-client.git |

Sources: [example-runner/example-runner.ts:7-15]()

## Sucrase Integrations

The Example Runner also tests the following Sucrase integrations:

- `gulp-plugin`: Integration with Gulp build system
- `jest-plugin`: Integration with Jest testing framework
- `webpack-loader`: Integration with Webpack bundler
- `webpack-object-rest-spread-plugin`: Plugin for handling object rest/spread syntax in Webpack

Sources: [example-runner/example-runner.ts:17-22]()

## Workflow Process

The Example Runner follows a specific workflow to test each project:

```mermaid
flowchart TD
    Start["Start Example Runner"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> LinkPackages["Link Sucrase & Integration Packages"]
    LinkPackages --> ProjectLoop["For Each Project"]
    
    ProjectLoop --> CheckExists{"Repository\nExists?"}
    CheckExists -->|No| Clone["Clone Repository"]
    Clone --> CheckConfig
    CheckExists -->|Yes| CheckConfig{"Config Files\nExist?"}
    
    CheckConfig -->|No| GenerateConfig["Generate Revision & Patch"]
    GenerateConfig --> ResetRepo
    CheckConfig -->|Yes| ResetRepo["Reset Repository to Specific Revision"]
    
    ResetRepo --> ApplyPatch["Apply Patch if Exists"]
    ApplyPatch --> InstallDeps["Install Dependencies"]
    InstallDeps --> LinkSucrase["Link Sucrase & Integrations"]
    
    LinkSucrase --> RunTests["Run Project Tests"]
    RunTests --> RecordResult["Record Test Result"]
    
    RecordResult --> NextProject{"More\nProjects?"}
    NextProject -->|Yes| ProjectLoop
    NextProject -->|No| DisplayResults["Display Results"]
```

Sources: [example-runner/example-runner.ts:24-60](), [example-runner/example-runner.ts:62-111]()

## Patch System

A critical component of the Example Runner is its patch system. Each example repository needs specific modifications to use Sucrase instead of other transpilers (like Babel). These modifications are stored as patch files in the `example-configs` directory.

For example, the Babel patch:

1. Replaces Babel with Sucrase in Gulp configurations
2. Modifies package.json for compatibility
3. Updates test configurations
4. Fixes Webpack configuration to use Sucrase loaders

The patch files are applied to the repositories before running tests, allowing Sucrase to replace the original transpiler without permanently modifying the source repositories.

Sources: [example-runner/example-configs/babel.patch:1-291](), [example-runner/example-configs/react.patch:1-73]()

## Repository Management

For each example project, the Example Runner:

1. Clones the repository if it doesn't exist locally
2. Records the current revision (git commit hash) if necessary
3. Creates a patch file if one doesn't exist
4. Resets the repository to the recorded revision before running tests
5. Applies the patch to make the project compatible with Sucrase

This approach ensures reproducibility of tests across different runs and development environments.

```mermaid
flowchart TB
    subgraph "Repository Management"
        Clone["git clone"] --> RevisionTracking["Revision Tracking"]
        RevisionTracking --> Reset["git reset --hard <revision>"]
        Reset --> Clean["git clean -f"]
        Clean --> ApplyPatch["git apply <patch>"]
        ApplyPatch --> InstallDeps["yarn install"]
    end
```

Sources: [example-runner/example-runner.ts:62-98]()

## Usage

To run the Example Runner, use the following command:

```bash
# Run tests for all example projects
./example-runner/example-runner.ts

# Run tests for specific projects
./example-runner/example-runner.ts babel react

# Generate new patches and revisions for projects
./example-runner/example-runner.ts --save babel
```

The `--save` flag instructs the Example Runner to generate new patch and revision files for the specified projects, which is useful when updating the example configurations.

Sources: [example-runner/example-runner.ts:24-39]()

## Implementation Details

The Example Runner is implemented as a TypeScript file that's executed with `sucrase-node` (Sucrase's Node.js runner). It uses several key functions:

### Main Function

The `main` function:
- Parses command line arguments
- Links Sucrase and integration packages
- Runs tests for each project
- Displays the results

### Project Runner

The `runProject` function:
- Takes a project name and a `shouldSave` flag
- Clones the repository if needed
- Manages repository state (revision, clean state)
- Applies project-specific patches
- Installs dependencies and links Sucrase
- Runs the project's tests
- Returns a boolean indicating success or failure

Sources: [example-runner/example-runner.ts:24-60](), [example-runner/example-runner.ts:62-111]()

## Integration with CI

The Example Runner is designed to be integrated with continuous integration systems. When a test fails, the Example Runner:

1. Sets a non-zero exit code
2. Outputs detailed error information
3. Provides a summary of which projects passed and failed

This makes it easy to catch compatibility issues during automated testing.

Sources: [example-runner/example-runner.ts:100-108](), [example-runner/example-runner.ts:113-117]()