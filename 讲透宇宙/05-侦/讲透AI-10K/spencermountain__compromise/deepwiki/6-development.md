<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 6 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/speech/README.md](plugins/speech/README.md)
- [plugins/speech/scratch.js](plugins/speech/scratch.js)
- [plugins/speech/src/api.js](plugins/speech/src/api.js)
- [plugins/speech/src/compute/syllables/index.js](plugins/speech/src/compute/syllables/index.js)
- [plugins/speech/src/plugin.js](plugins/speech/src/plugin.js)
- [plugins/speech/tests/soundsLike.test.js](plugins/speech/tests/soundsLike.test.js)
- [plugins/speech/tests/syllables.test.js](plugins/speech/tests/syllables.test.js)
- [plugins/wikipedia/README.md](plugins/wikipedia/README.md)
- [plugins/wikipedia/src/plugin.js](plugins/wikipedia/src/plugin.js)
- [scripts/pack.js](scripts/pack.js)
- [src/_version.js](src/_version.js)

</details>



This page provides a comprehensive guide for developers who want to build, test, or extend the compromise natural language processing library. It covers the development workflow, project structure, build processes, testing procedures, and plugin creation.

## Setting Up the Development Environment

To get started developing with compromise, you'll need to set up your local environment.

### Prerequisites

- Node.js (version 12.0.0 or higher)
- npm (comes with Node.js)
- Git

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/spencermountain/compromise.git
   cd compromise
   ```

2. Install dependencies:
   ```bash
   npm ci
   ```

3. Install plugin dependencies (optional):
   ```bash
   npm run plugins:ci
   ```

4. Build the project:
   ```bash
   npm run build
   ```

Sources: [package.json:28-35](), [.github/workflows/build-and-test.yml:28-41]()

## Project Structure

Compromise is organized into several progressive modules that increase in functionality and complexity. Understanding this structure is essential for development.

```mermaid
graph TD
    subgraph "Core Packages"
        one["compromise/one<br>(Tokenization)"]
        two["compromise/two<br>(POS Tagging)"]
        three["compromise/three<br>(Full Library)"]
        
        one --> two
        two --> three
    end
    
    subgraph "Build Outputs"
        esm["ESM Modules<br>(.mjs files)"]
        cjs["CommonJS<br>(.cjs files)"]
        umd["UMD/Browser<br>(compromise.js)"]
    end
    
    subgraph "Source Organization"
        src["src/"]
        srcOne["src/one.js"]
        srcTwo["src/two.js"]
        srcThree["src/three.js"]
        
        src --> srcOne
        src --> srcTwo
        src --> srcThree
    end
    
    subgraph "Plugin System"
        plugins["plugins/"]
        datesPlugin["compromise-dates"]
        numbersPlugin["compromise-numbers"]
        speechPlugin["compromise-speech"]
        
        plugins --> datesPlugin
        plugins --> numbersPlugin
        plugins --> speechPlugin
    end
    
    three --> esm & cjs & umd
    srcThree --> three
    srcTwo --> two
    srcOne --> one
```

The library is structured into three progressive modules:

- **compromise/one**: Basic tokenization functionality
- **compromise/two**: Parts-of-speech tagging functionality
- **compromise/three**: Full NLP capabilities (the default)

This modular approach allows users to import only what they need, but as a developer, you'll typically work with the full library.

Sources: [package.json:6-74](), [builds/one/compromise-one.mjs](), [builds/two/compromise-two.mjs](), [builds/three/compromise-three.mjs]()

## Building Compromise

The build system creates various distribution formats from the source code.

### Build Process

```mermaid
flowchart LR
    subgraph "Source"
        src["src/*.js"]
    end
    
    subgraph "Build Tools"
        rollup["Rollup"]
        terser["Terser"]
        plugins["Rollup Plugins"]
    end
    
    subgraph "Outputs"
        esm["ESM (.mjs)"]
        cjs["CommonJS (.cjs)"]
        umd["UMD (compromise.js)"]
    end
    
    src --> rollup
    rollup --> |"Node.js formats"| esm & cjs
    rollup --> |"Browser format"| terser
    terser --> umd
    plugins --> rollup
```

### Build Commands

- **Full Build**: Creates all outputs
  ```bash
  npm run build
  ```

- **Watch Mode**: Rebuilds on file changes
  ```bash
  npm run watch
  ```

- **Plugin Builds**: Builds all plugins
  ```bash
  npm run plugins:build
  ```

- **Data Packing**: Compresses lexicon and model data
  ```bash
  npm run pack
  ```

The build process involves compressing lexicons and models to minimize file size, making them suitable for browser use.

Sources: [package.json:84-104](), [scripts/pack.js:1-80]()

## Testing

Compromise has an extensive test suite to ensure reliability across its components.

### Running Tests

```mermaid
flowchart TD
    all["npm run test<br>(All Tests)"]
    
    subgraph "Component Tests"
        one["npm run test:one<br>(Tokenization)"]
        two["npm run test:two<br>(POS Tagging)"]
        three["npm run test:three<br>(Full Library)"]
    end
    
    subgraph "Special Tests"
        smoke["npm run test:smoke<br>(Basic Functionality)"]
        plugins["npm run test:plugins<br>(Plugin Tests)"]
        perf["npm run perf<br>(Performance)"]
    end
    
    all --> one & two & three
    all --> smoke & plugins
```

### Test Commands

- **All Tests**: `npm run test`
- **Component Tests**:
  - Tokenization: `npm run test:one`
  - POS Tagging: `npm run test:two`
  - Full Library: `npm run test:three`
- **Plugin Tests**: `npm run test:plugins`
- **Smoke Tests**: `npm run test:smoke`
- **Performance Tests**: `npm run perf`

### Code Coverage

To generate code coverage reports:

```bash
npm run coverage
```

This generates a coverage report and can send it to codecov.io if configured.

Sources: [package.json:89-101](), [.github/workflows/build-and-test.yml:43-54](), [.github/workflows/coverage.yml:1-30]()

## Creating Plugins

Plugins extend compromise with additional functionality. The codebase includes several plugins in the `/plugins` directory which serve as examples.

### Plugin Structure

```mermaid
graph TD
    subgraph "Plugin Structure"
        root["plugin-root/"]
        src["src/"]
        plugin["src/plugin.js"]
        api["src/api.js"]
        compute["src/compute/"]
        tests["tests/"]
        
        root --> src
        root --> tests
        src --> plugin
        src --> api
        src --> compute
    end
    
    subgraph "Integration Points"
        plgAPI["api() - Add Methods"]
        plgCompute["compute - Add Transformers"]
        plgModel["model - Add Data"]
        plgTags["tags - Add Tags"]
    end
    
    plugin --> plgAPI & plgCompute & plgModel & plgTags
```

### Basic Plugin Template

A typical plugin needs:

1. A main `plugin.js` file that exports the plugin object
2. API extensions (methods to add to compromise)
3. Optional compute functions
4. Optional data models

### Example Plugin

Here's a simplified example of a plugin structure based on the `speech` plugin:

```
speech-plugin/
├── src/
│   ├── plugin.js         # Main plugin definition
│   ├── api.js            # API methods
│   └── compute/          # Compute functions
│       ├── index.js
│       ├── syllables/    # Syllable counting
│       └── soundsLike/   # Pronunciation
├── tests/
│   ├── syllables.test.js
│   └── soundsLike.test.js
└── package.json
```

### Plugin Registration

Plugins are registered using the `nlp.plugin()` method:

```javascript
// In your application
import nlp from 'compromise'
import myPlugin from './my-plugin'

nlp.plugin(myPlugin)
```

Sources: [plugins/speech/src/plugin.js:1-7](), [plugins/speech/src/api.js:1-33](), [plugins/wikipedia/src/plugin.js:1-19]()

## Data Management

Compromise relies heavily on lexicons and models that need to be efficiently packaged for distribution.

### Data Compression

The library uses efficient data compression techniques to minimize bundle size:

```mermaid
flowchart LR
    subgraph "Input Data"
        lexicon["Lexicon JSON"]
        models["Transformation Models"]
    end
    
    subgraph "Compression Tools"
        efrt["efrt Packer"]
        suffixThumb["suffix-thumb"]
    end
    
    subgraph "Output"
        packedLex["Compressed Lexicon"]
        packedModels["Compressed Models"]
        builtFiles["Built JS Files"]
    end
    
    lexicon --> efrt --> packedLex --> builtFiles
    models --> suffixThumb --> packedModels --> builtFiles
```

The `pack.js` script handles this compression, using:
- `efrt` for efficient lexicon compression
- `suffix-thumb` for language model compression

This significantly reduces file size while maintaining lookup performance.

Sources: [scripts/pack.js:1-80](), [package.json:126-130]()

## Continuous Integration and Deployment

Compromise uses GitHub Actions for CI/CD.

### CI Pipeline

```mermaid
flowchart TD
    pr["Pull Request"]
    
    subgraph "Build & Test Workflow"
        checkout["Checkout Code"]
        install["Install Dependencies"]
        lint["Lint Code"]
        build["Build Project"]
        test["Run Tests"]
    end
    
    pr --> checkout --> install --> lint --> build --> test
```

### Release Process

```mermaid
flowchart TD
    release["GitHub Release"]
    
    subgraph "Release Workflow"
        checkout["Checkout Code"]
        install["Install Dependencies"]
        build["Build Project"]
        test["Run Tests"]
        publish["Publish to npm"]
    end
    
    release --> checkout --> install --> build --> test --> publish
```

When a new GitHub release is created, the workflow:
1. Builds the library
2. Runs tests to ensure quality
3. Publishes to npm with provenance

Sources: [.github/workflows/build-and-test.yml:1-55](), [.github/workflows/release.yml:1-62]()

## Version Management

Compromise follows semantic versioning:

- **Major**: Breaking API changes
- **Minor**: Behavior changes (tagging or grammar)
- **Patch**: Non-controversial bugfixes

The current version is stored in `src/_version.js` and reflected in `package.json`.

Sources: [src/_version.js:1](), [package.json:5](), [changelog.md:1-895]()

---

