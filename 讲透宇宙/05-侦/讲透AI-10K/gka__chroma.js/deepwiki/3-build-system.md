<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 3 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/version.js](src/version.js)

</details>



This page documents the build system used by chroma.js, focusing on how the library is compiled, bundled, and distributed. The build system is responsible for transforming the source code in the `src/` directory into optimized JavaScript bundles for different environments. For information about the architectural design of the library itself, see [Architecture](#2).

## Overview

Chroma.js uses Rollup as its primary bundling tool to create different distribution formats of the library. The build system is designed to produce both standard and minified versions of the library, as well as a full version and a lightweight version with fewer features.

```mermaid
flowchart TB
    subgraph "Source Files"
        src["src/ directory"]
        index["index.js/index-light.js"]
    end

    subgraph "Build Configuration"
        package["package.json"]
        rollup["rollup.config.js"]
    end

    subgraph "Build Process"
        bundle["Rollup Bundling"]
        transpile["Transpilation (Buble)"]
        minify["Minification (Terser)"]
        license["License Injection"]
    end

    subgraph "Output Files"
        full["dist/chroma.cjs"]
        fullMin["dist/chroma.min.cjs"]
        light["dist/chroma-light.cjs"]
        lightMin["dist/chroma-light.min.cjs"]
    end

    src --> index
    index --> bundle
    package --> bundle
    rollup --> bundle

    bundle --> transpile
    transpile --> minify
    minify --> license

    license --> full
    license --> fullMin
    license --> light
    license --> lightMin
```

*The build process flow from source files to distribution bundles*

Sources: [package.json:1-91](), [rollup.config.js:1-51]()

## Build Tools and Dependencies

Chroma.js relies on several tools and packages to facilitate its build process:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Rollup | JavaScript module bundler | Defined in rollup.config.js |
| Buble | ES6+ transpiler (lighter alternative to Babel) | Used as Rollup plugin |
| Terser | JavaScript minifier | Applied for production builds |
| rollup-plugin-license | License header injection | Adds license from LICENSE file |
| pnpm | Package manager | Specified in package.json |

Sources: [package.json:64-80](), [rollup.config.js:1-7]()

## Build Configuration

### Rollup Configuration

The build process is primarily defined in `rollup.config.js`, which exports configurations for two bundle targets:

```mermaid
flowchart LR
    subgraph "Entry Points"
        umd["index.umd.js"]
        umdLight["index.umd.light.js"]
    end

    subgraph "Bundle Functions"
        bundle["bundle() function"]
    end

    subgraph "Rollup Plugins"
        buble["@rollup/plugin-buble"]
        terser["@rollup/plugin-terser"]
        license["rollup-plugin-license"]
    end

    subgraph "Output Targets"
        chroma["dist/chroma.cjs"]
        chromaMin["dist/chroma.min.cjs"]
        chromaLight["dist/chroma-light.cjs"]
        chromaLightMin["dist/chroma-light.min.cjs"]
    end

    umd --> bundle
    umdLight --> bundle
    
    bundle --> buble
    bundle --> terser
    bundle --> license
    
    buble --> chroma & chromaMin & chromaLight & chromaLightMin
    terser --> chromaMin & chromaLightMin
    license --> chroma & chromaMin & chromaLight & chromaLightMin
```

The configuration uses environment variables to determine whether to minify the output (controlled by `ROLLUP_WATCH` or `DEV` variables).

Sources: [rollup.config.js:8-51]()

### Package.json Configuration

The `package.json` file includes several build-related configurations:

1. **Type declaration**: Sets the project as an ES module
   ```json
   "type": "module"
   ```

2. **Entry points**: Defines the module entry points for different environments
   ```json
   "exports": {
     ".": {
       "import": "./index.js",
       "require": "./dist/chroma.cjs"
     },
     "./light": {
       "import": "./index-light.js",
       "require": "./dist/chroma-light.cjs"
     },
     // Additional granular exports...
   }
   ```

3. **Main entry**: Specifies the default entry point
   ```json
   "main": "./index.js"
   ```

Sources: [package.json:7-52]()

## Build Process and Scripts

The build process can be initiated through npm scripts defined in `package.json`:

```mermaid
flowchart TD
    subgraph "Build Commands"
        build["npm run build"]
        publish["npm publish"]
        test["npm test"]
        prepublish["prepublishOnly"]
    end

    subgraph "Build Steps"
        rollup["rollup -c"]
        rollupDev["cross-env DEV=1 rollup -c"]
        updateVersion["node .bin/update-version.cjs"]
    end

    subgraph "Output"
        dist["dist/ files"]
    end

    publish --> prepublish
    prepublish --> test
    prepublish --> updateVersion
    prepublish --> build
    
    build --> rollup
    build --> rollupDev
    
    rollup --> dist
    rollupDev --> dist
```

Key scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| build | `rollup -c && cross-env DEV=1 rollup -c` | Builds both production (minified) and development versions |
| prepublishOnly | `npm test -- --run && node .bin/update-version.cjs && npm run build` | Runs before publishing to ensure tests pass, version is updated, and fresh builds are created |
| test | `vitest` | Runs tests using Vitest |
| lint | `prettier --check ... && eslint ...` | Checks code formatting and linting |
| format | `prettier --write ...` | Formats code according to project standards |

Sources: [package.json:53-62]()

## Output Formats and Files

The build process generates four main output files:

1. **dist/chroma.cjs**: The full version of the library in CommonJS format
2. **dist/chroma.min.cjs**: Minified full version
3. **dist/chroma-light.cjs**: Lightweight version with fewer features
4. **dist/chroma-light.min.cjs**: Minified lightweight version

Each output file includes:
- A comprehensive license header
- The full bundled code, properly transpiled for compatibility
- Minification for the `.min.cjs` files
- Version information from `src/version.js`

```mermaid
flowchart LR
    subgraph "Source Variants"
        full["Full chroma.js"]
        light["Light chroma.js"]
    end

    subgraph "Build Variants"
        dev["Development Build"]
        prod["Production Build"]
    end

    subgraph "Output Files"
        chromaCjs["chroma.cjs"]
        chromaMinCjs["chroma.min.cjs"]
        chromaLightCjs["chroma-light.cjs"]
        chromaLightMinCjs["chroma-light.min.cjs"]
    end

    full --> dev --> chromaCjs
    full --> prod --> chromaMinCjs
    light --> dev --> chromaLightCjs
    light --> prod --> chromaLightMinCjs
```

Sources: [dist/chroma.cjs:1-56](), [dist/chroma.min.cjs:1-56](), [dist/chroma-light.cjs:1-56](), [dist/chroma-light.min.cjs:1-56]()

## Versioning and Automatic Updates

The version information is stored in `src/version.js` and gets automatically updated during the build process:

```javascript
// this gets updated automatically
export const version = '3.1.2';
```

This version information is incorporated into the built library (as seen in line 211 of `chroma.cjs`):

```javascript
// this gets updated automatically
var version = '3.1.2';
```

The `.bin/update-version.cjs` script (referenced in the `prepublishOnly` script) is responsible for updating this version number based on the version in `package.json`.

Sources: [src/version.js:1-3](), [dist/chroma.cjs:211](), [package.json:54]()

## Development vs Production Builds

The build system differentiates between development and production builds:

1. **Development builds** are created when the `DEV` environment variable is set to 1 or when in watch mode (`ROLLUP_WATCH`).
   - These builds are not minified
   - They contain more readable code for debugging

2. **Production builds** are created by default when running `npm run build`.
   - These builds are minified with Terser
   - They are optimized for size and performance

The differentiation is controlled by the `minify` variable in `rollup.config.js`:

```javascript
const minify = !process.env.ROLLUP_WATCH && !process.env.DEV;
```

Sources: [rollup.config.js:8](), [rollup.config.js:35-38]()

## Full vs Light Versions

The build system produces two variants of the library:

1. **Full version** (`chroma.cjs`/`chroma.min.cjs`):
   - Contains all features and color spaces
   - Larger bundle size
   - Entry point: `index.umd.js`

2. **Light version** (`chroma-light.cjs`/`chroma-light.min.cjs`):
   - Contains a subset of features
   - Smaller bundle size
   - Entry point: `index.umd.light.js`

The different entry points are defined in the `rollup.config.js` file:

```javascript
export default [
    bundle('index.umd.js', 'chroma'),
    bundle('index.umd.light.js', 'chroma-light')
];
```

Sources: [rollup.config.js:14-17](), [package.json:24-32]()

## Conclusion

The chroma.js build system uses Rollup along with several plugins to create optimized bundles for different use cases. It supports both development and production builds, as well as full and lightweight versions of the library. The system is designed to automatically update version information and include license headers in all output files.

---

