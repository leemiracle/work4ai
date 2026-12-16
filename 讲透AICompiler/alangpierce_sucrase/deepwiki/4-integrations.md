<!-- source: DeepWiki mcp.deepwiki.com · repo alangpierce/sucrase · page 4 Integrations · fetched 2026-11-17 -->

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

