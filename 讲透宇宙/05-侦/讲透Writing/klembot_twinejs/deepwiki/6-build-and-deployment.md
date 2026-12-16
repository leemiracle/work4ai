<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 6 Build and Deployment · fetched 2026-11-12 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- package-lock.json
- package.json

</details>



This page provides a high-level overview of the build and deployment processes for Twine, covering both the standalone web application and the desktop application packaged via Electron. Twine's build system compiles TypeScript, bundles code using Vite and `electron-builder`, and automates distribution through GitHub Actions.

For detailed technical specifics regarding Vite, TypeScript web builds, Electron compilation, packaging, notarization, and `vite.config.mts`, see [Build Process](#6.1). For details on the automated CI/CD workflows, Jest, ESLint, Playwright testing, and documentation publishing, see [CI/CD Pipeline](#6.2).

Sources: [package.json:115-135](), [README.md:35-68]()

## Build Process Overview

The build process is orchestrated through scripts defined in `package.json` [package.json:115-135](). It clears previous build outputs, compiles the renderer (web) and main (Electron) processes in parallel or series, bundles artifacts using `electron-builder`, and packages web assets into distribution archives.

**Twine Build Pipeline**

```mermaid
graph TB
    Root["npm run build"] --> Clean["clean: rimraf dist electron-build"]
    Clean --> BuildElectron["build:electron"]
    BuildElectron --> BuildWeb["build:web: tsc && vite build"]
    BuildElectron --> BuildElectronMain["build:electron-main: tsc --project tsconfig.electron.json"]
    BuildWeb --> PostBuildWeb["postbuild:web: cpy & cross-replace zip"]
    BuildWeb --> BuildElectronBundle["build:electron-bundle: electron-builder"]
    BuildElectronMain --> BuildElectronBundle
    BuildElectronBundle --> Artifacts["Distributable Binaries in dist/electron/"]
    PostBuildWeb --> WebArtifacts["Web Archive in dist/"]
```

The process begins by removing legacy output directories (`dist` and `electron-build`) using `rimraf` [package.json:123](). The web application is built via `build:web` [package.json:118]() utilizing TypeScript (`tsc`) and Vite (`vite build`), generating static assets that are subsequently archived or copied into the Electron renderer structure via `postbuild:web` [package.json:119](). Concurrently, the desktop main process is compiled via `build:electron-main` [package.json:121](). Finally, `electron-builder` packages the application bundles based on rules configured in `electron-builder.config.js` [electron-builder.config.js:8-91]().

For detailed information on configuration parameters, Vite plugins, and compilation flags, see [Build Process](#6.1).

Sources: [package.json:115-135](), [electron-builder.config.js:8-91]()

## Deployment Pipeline and CI/CD

Twine uses GitHub Actions to automate continuous integration checks, test suites, documentation publishing, and binary releases. When a version tag is pushed, the release workflow builds platform-specific binaries for macOS, Windows, and Linux, handles macOS notarization via `afterSign` hooks in `electron-builder.config.js` [electron-builder.config.js:9-48](), and drafts a GitHub release.

**Twine Deployment Pipeline**

```mermaid
graph TB
    TagPush["Git Tag Push"] --> GHWorkflow["GitHub Actions Workflow"]
    GHWorkflow --> RunTests["npm test / Playwright / ESLint"]
    RunTests --> RunBuild["npm run build"]
    RunBuild --> Notarization["macOS notarization: afterSign"]
    Notarization --> CreateRelease["Draft GitHub Release"]
    CreateRelease --> Publish["Manual Publication to twinery.org & GitHub"]
```

In addition to release bundling, the CI pipeline enforces code standards and validates functionality through automated workflows encompassing unit tests (`jest`), accessibility tests (`jest-axe`), end-to-end tests (`playwright`), linting (`eslint`), and documentation generation (`mdbook`) [package.json:116-132]().

For detailed information on the specific workflow files, environment variables, and release triggers, see [CI/CD Pipeline](#6.2).

Sources: [package.json:116-132](), [electron-builder.config.js:9-48](), [README.md:46-68]()

---

