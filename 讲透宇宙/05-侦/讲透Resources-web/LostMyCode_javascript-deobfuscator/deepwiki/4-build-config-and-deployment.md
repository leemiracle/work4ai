<!-- source: DeepWiki mcp.deepwiki.com · repo LostMyCode/javascript-deobfuscator · page 4 Build, Config and Deployment · fetched 2026-11-16 -->

# Build, Config and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [vue.config.js](vue.config.js)

</details>



This page provides a high-level overview of the build toolchain, configuration profiles, dependency management, and deployment pipelines utilized by `javascript-deobfuscator`. 

As a parent page, it summarizes the core operational configuration of the project and delegates detailed technical breakdowns to specialized child pages.

Sources: [package.json:1-53](), [vue.config.js:1-12]()

---

## Toolchain & Architecture Overview

The project relies on Vue CLI service scripts defined in [package.json:6-10]() to manage local development serving, production bundling, and code linting. The build pipeline integrates custom Webpack configurations via `vue.config.js` to properly bundle Web Workers using `worker-loader` [vue.config.js:4-11]().

### Diagram: Build and Toolchain Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Development Server"]
        B["Production Bundler"]
        C["Worker Script Bundling"]
    end
    subgraph "Code Entity Space"
        D["vue-cli-service serve"] -->|Executes| E["package.json:7"]
        F["vue-cli-service build"] -->|Executes| G["package.json:8"]
        H["worker-loader"] -->|Matches| I["vue.config.js:7"]
    end
    A --> D
    B --> F
    C --> H

    classDef default stroke:#333,fill:#fff;
```
Sources: [package.json:6-10](), [vue.config.js:4-11]()

---

## 4.1 Build Configuration

For details, see [Build Configuration](#4.1).

The build and linting behaviors are governed by configuration files at the repository root. `vue.config.js` specifies a relative output path (`publicPath: './'`) to support hosting in arbitrary subdirectories and registers a custom Webpack rule targeting files ending in `.worker.js` [vue.config.js:1-12](). Additionally, the project utilizes Babel and ESLint rules defined within [package.json:34-47]() to enforce code quality and syntax transpilation compatibility across target environments specified by the `browserslist` configuration [package.json:48-52]().

Sources: [package.json:34-52](), [vue.config.js:1-12]()

---

## 4.2 Dependencies and Lockfiles

For details, see [Dependencies and Lockfiles](#4.2).

The application bifurcates its dependencies into runtime requirements—such as `vue`, `bootstrap-vue`, and `worker-loader`—and development toolchain packages like `@vue/cli-service`, `sass`, and `eslint` [package.json:11-33](). Dependency tree determinism is preserved via package manager lockfiles, ensuring consistent package versions across local developer environments and remote CI/CD build runners.

Sources: [package.json:11-33]()

---

## 4.3 Deployment, Static Assets and Repo Hygiene

For details, see [Deployment, Static Assets and Repo Hygiene](#4.3).

Production releases and automated distribution are handled via CI workflows (such as GitHub Actions `deploy.yml`), targeting static hosting providers like Firebase Hosting. Static assets—including favicons and OpenGraph images—reside within the public directory, while untracked build artifacts and environment-specific files are excluded from version control via `.gitignore` rules.

### Diagram: Deployment and Distribution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Code Push"]
        B["CI Workflow Run"]
        C["Static Hosting Target"]
    end
    subgraph "Code Entity Space"
        D["git push"] -->|Triggers| E["deploy.yml"]
        E -->|Runs| F["npm run build"]
        F -->|Generates| G["dist/ output"]
        G -->|DeploysTo| H["Firebase Hosting"]
    end
    A --> D
    B --> E
    C --> H

    classDef default stroke:#333,fill:#fff;
```
Sources: [package.json:6-10](), [vue.config.js:1-12]()

---

