<!-- source: DeepWiki mcp.deepwiki.com · repo rarecoil/unwebpack-sourcemap · page 3 Example Vulnerable Application (example-react-ts-app) · fetched 2026-11-16 -->

# Example Vulnerable Application (example-react-ts-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-react-ts-app/README.md](example-react-ts-app/README.md)
- [example-react-ts-app/package-lock.json](example-react-ts-app/package-lock.json)
- [example-react-ts-app/package.json](example-react-ts-app/package.json)

</details>



The `example-react-ts-app` is a bundled React and TypeScript demonstration project included in the repository to serve as a live target for the `unwebpack-sourcemap` tool. It functions as a proof-of-concept for source map leakage, showing how modern build pipelines can unintentionally expose original source code, directory structures, and comments to the public web.

The application is based on a standard starter kit featuring Webpack 4, TypeScript 3, and Babel 7 [example-react-ts-app/package.json:4-13](). It provides a realistic environment where developers might mistakenly deploy production builds with `devtool` settings that generate and link `.map` files.

### High-Level Architecture

The application is structured into three main areas: the build configuration, the React source code, and a testing suite.

| Component | Role | Key Files |
| --- | --- | --- |
| **Build System** | Orchestrates transpilation and bundling via Webpack. | `configs/webpack/`, `express.js` |
| **Source Code** | The actual React+TS logic that becomes the "leaked" target. | `src/components/`, `src/index.tsx` |
| **Testing** | Jest infrastructure to ensure app stability. | `configs/jest.json`, `src/__tests__/` |

### Code-to-System Mapping

The following diagram illustrates how the various components of the example application interact to create a "vulnerable" state that the Python tool can then exploit.

**Vulnerability Lifecycle Diagram**

```mermaid
graph TD
    subgraph "Development Space"
        A["src/index.tsx"] -- "imports" --> B["src/components/App.tsx"]
        B -- "styles" --> C["src/assets/scss/App.scss"]
    end

    subgraph "Build Space (Webpack)"
        D["configs/webpack/prod.js"] -- "uses" --> E["configs/webpack/common.js"]
        F["package.json"] -- "yarn run start-prod" --> D
    end

    subgraph "Exposed Web Space"
        G["dist/main.js"]
        H["dist/main.js.map"]
        I["express.js"] -- "serves" --> G
        I -- "serves" --> H
    end

    A & B & C --> D
    D --> G
    D --> H
    H -. "contains" .-> A
    H -. "contains" .-> B
```
**Sources:** [example-react-ts-app/package.json:25-33](), [example-react-ts-app/README.md:28-34]()

### Sub-System Overviews

#### Build System and Configuration
The application uses a modular Webpack configuration. The production build is specifically configured to emit source maps, which is the core "vulnerability" being demonstrated. When running the `start-prod` script, an Express server is spawned to serve the contents of the `dist/` directory, making the maps accessible over HTTP.

For details, see [Build System and Configuration](#3.1).

#### Application Source Code
The source code consists of a React component tree written in TypeScript (`.tsx`). It includes assets like SASS stylesheets and SVGs. When the `unwebpack-sourcemap` tool is run against this application, it recreates the exact directory structure found in `src/`, including the original TypeScript files before they were transpiled to JavaScript.

For details, see [Application Source Code](#3.2).

#### Testing Infrastructure
The project includes a full testing setup using Jest. While the tests themselves are typically not part of the production bundle, the configuration (e.g., `jest.preprocessor.js`) shows how TypeScript is handled in the project's ecosystem.

For details, see [Testing Infrastructure](#3.3).

### Execution Flow

The following diagram maps the npm scripts defined in `package.json` to the resulting system state.

**Command Flow to Vulnerability**

```mermaid
graph LR
    subgraph "User Commands"
        CMD["yarn run start-prod"]
    end

    subgraph "package.json scripts"
        BUILD["build"]
        CLEAN["clean-dist"]
        EXPRESS["node express.js"]
    end

    subgraph "Resulting State"
        PORT3000["localhost:3000"]
        MAPS["Source Maps Active"]
    end

    CMD --> BUILD
    BUILD --> CLEAN
    BUILD --> EXPRESS
    EXPRESS --> PORT3000
    PORT3000 --- MAPS
```
**Sources:** [example-react-ts-app/package.json:25-33](), [example-react-ts-app/README.md:37-47]()

### Summary of Scripts
The application provides several `yarn` (or `npm`) commands to manage its lifecycle:
* `start-dev`: Serves the app with Hot Module Replacement (HMR) at `http://localhost:8080` [example-react-ts-app/README.md:21-26]().
* `start-prod`: Builds the production assets and serves them at `http://localhost:3000`. This is the primary target for testing the extraction tool [example-react-ts-app/README.md:28-34]().
* `test`: Executes the Jest test suite [example-react-ts-app/package.json:32]().
* `lint`: Runs `tslint` to check code quality [example-react-ts-app/package.json:28]().

**Sources:** [example-react-ts-app/package.json:1-68](), [example-react-ts-app/README.md:1-53]()

---

