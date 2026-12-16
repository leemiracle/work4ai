<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 12 Infrastructure & Tooling · fetched 2026-11-12 -->

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintignore
- .eslintrc.json
- .github/CONTRIBUTING.md
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md
- .github/no-response.yml
- .gitignore
- .npmignore
- config/webpack-nospector.config.js
- config/webpack.config.js
- config/webpack.dist.config.js
- scripts/bundle-shaders.js
- scripts/copy-esm-to-examples-watch.js
- scripts/copy-to-examples-watch.js
- scripts/copy-to-examples.js

</details>



This page provides a high-level overview of the infrastructure and tooling used in the Phaser codebase. It covers the build system, TypeScript definition generation, testing setup, and guidelines for contributing to the project. For detailed information on each topic, please refer to the linked child pages.

## Build System & Distribution

Phaser utilizes Webpack to bundle its source code into various distribution formats. This process involves several Webpack configurations tailored for different build targets, including development, production, and specific module types. The build system also handles the bundling of shaders via a dedicated script.

The primary build entry points are `phaser.js`, `phaser-arcade-physics.js`, and `phaser-esm.js` [config/webpack.dist.config.js:15-19](). The output bundles are available in Universal Module Definition (UMD) and ES Module (ESM) formats, with minified versions for production use [config/webpack.dist.config.js:23-29](). Production builds utilize `TerserPlugin` for minification and `DefinePlugin` to set flags like `WEBGL_DEBUG` to `false` [config/webpack.dist.config.js:36-49]().

For development, a watch script automatically copies the built Phaser files to the examples directory, facilitating rapid iteration [config/webpack.config.js:43-51](). Additionally, the `scripts/bundle-shaders.js` utility parses GLSL files from the source directory and converts them into JavaScript modules that can be included in the final bundles [scripts/bundle-shaders.js:3-30]().

For details, see [Build System & Distribution](#12.1).

### Build Pipeline and Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dev["Development Build"]
        Prod["Production Bundles"]
        Shaders["Shader Processing"]
    end

    subgraph "Code Entity Space"
        WPC["config/webpack.config.js"]
        WPD["config/webpack.dist.config.js"]
        SBS["scripts/bundle-shaders.js"]
        CTEW["scripts/copy-to-examples-watch.js"]
        
        UMD["phaser-umd"]
        ESM["phaser-esm"]
    end

    Dev -- "defined in" --> WPC
    Prod -- "defined in" --> WPD
    Shaders -- "handled by" --> SBS
    
    WPC -- "triggers" --> CTEW
    WPD -- "generates" --> UMD
    WPD -- "generates" --> ESM
```
Sources:
- [config/webpack.config.js:13-15]()
- [config/webpack.dist.config.js:9-10]()
- [config/webpack.dist.config.js:69-70]()
- [scripts/bundle-shaders.js:3-4]()

## TypeScript Definitions

Phaser generates its TypeScript definition files (`.d.ts`) from JSDoc comments within the JavaScript source code. This process is handled by a custom tool named `tsgen`. The `tsgen` tool parses the JSDoc output and converts it into `dts-dom` objects, which are then emitted as TypeScript declarations.

The `Parser` class in `tsgen` is responsible for iterating through doclets (JSDoc parsed entities) and creating corresponding TypeScript declarations such as namespaces, classes, interfaces (for mixins), members, functions, and typedefs. This ensures that Phaser's extensive API is accurately represented in the TypeScript type definitions, providing developers with strong typing and autocompletion benefits. The generated definitions are output to `types/phaser.d.ts`.

For details, see [TypeScript Definitions](#12.2).

## Testing

Phaser's testing infrastructure is built around Vitest and a JSDOM environment. This setup allows for efficient unit and integration testing of the codebase. The tests cover various aspects of the engine, from core functionalities to specific game objects and systems.

There are two main patterns for testing: direct `require` of modules for isolated unit tests, and a more comprehensive approach involving a real Phaser `Game` instance via a `helper.js` utility for tests that require a full game environment. The testing setup also includes mocks for browser APIs like Canvas and WebGL to enable headless testing. Adherence to code style conventions is enforced by ESLint, using the configuration defined in `.eslintrc.json` [.eslintrc.json:1-102]().

For details, see [Testing](#12.3).

## Contribution Guidelines

Phaser encourages community contributions, which can range from bug fixes and documentation improvements to new features. The project maintains a clear set of guidelines in `.github/CONTRIBUTING.md` to ensure a smooth process.

Key aspects of contributing include:
*   **Reporting Issues**: Use GitHub Issues for bug reports, providing isolated and reproducible test cases, and live examples [.github/CONTRIBUTING.md:9-19]().
*   **Support Forum**: For general support or questions, the Phaser Support Forum is recommended [.github/CONTRIBUTING.md:21-23]().
*   **Making Changes**: Contributors are expected to check out both the Phaser and Phaser 3 Examples repositories at the same directory level, install dependencies using `npm install`, and use `webpack` to build the project [.github/CONTRIBUTING.md:40-59]().
*   **Code Style**: Adherence to the project's ESLint and EditorConfig settings is mandatory. Phaser uses 4 spaces for tabs and strict equality `===` [.github/CONTRIBUTING.md:75-86](). Pull Requests that primarily change coding style will be closed [.github/CONTRIBUTING.md:61-69]().

### Contribution Workflow and Standards

```mermaid
graph LR
    subgraph "Standards & Rules"
        LINT[".eslintrc.json"]
        STYLE[".editorconfig"]
    end

    subgraph "Process Entities"
        ISSUE[".github/ISSUE_TEMPLATE/bug_report.md"]
        PR[".github/PULL_REQUEST_TEMPLATE.md"]
        CONTRIB[".github/CONTRIBUTING.md"]
    end

    CONTRIB -- "enforces" --> LINT
    CONTRIB -- "references" --> ISSUE
    CONTRIB -- "guides" --> PR
```

For more information, refer to the official [.github/CONTRIBUTING.md]() file.

Sources:
- [.github/CONTRIBUTING.md:9-19]()
- [.github/CONTRIBUTING.md:21-23]()
- [.github/CONTRIBUTING.md:40-59]()
- [.github/CONTRIBUTING.md:75-86]()
- [.eslintrc.json:21-41]()

---

