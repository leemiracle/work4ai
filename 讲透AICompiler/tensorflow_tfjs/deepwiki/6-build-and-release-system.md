<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 6 Build and Release System · fetched 2026-11-17 -->

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cloudbuild-release.yml](cloudbuild-release.yml)
- [cloudbuild-verdaccio.yml](cloudbuild-verdaccio.yml)
- [cloudbuild.yml](cloudbuild.yml)
- [e2e/cloudbuild.yml](e2e/cloudbuild.yml)
- [e2e/scripts/local-registry.sh](e2e/scripts/local-registry.sh)
- [e2e/scripts/release-e2e.sh](e2e/scripts/release-e2e.sh)
- [e2e/scripts/verdaccio.yaml](e2e/scripts/verdaccio.yaml)
- [link-package/build_deps.ts](link-package/build_deps.ts)
- [package.json](package.json)
- [scripts/cloud_funcs/README.md](scripts/cloud_funcs/README.md)
- [scripts/cloudbuild_e2e_expected.yml](scripts/cloudbuild_e2e_expected.yml)
- [scripts/cloudbuild_general_config.yml](scripts/cloudbuild_general_config.yml)
- [scripts/cloudbuild_tfjs_node_expected.yml](scripts/cloudbuild_tfjs_node_expected.yml)
- [scripts/generate_cloudbuild.ts](scripts/generate_cloudbuild.ts)
- [scripts/generate_cloudbuild_for_packages.ts](scripts/generate_cloudbuild_for_packages.ts)
- [scripts/generate_cloudbuild_test.ts](scripts/generate_cloudbuild_test.ts)
- [scripts/make-version.js](scripts/make-version.js)
- [scripts/package_dependencies.json](scripts/package_dependencies.json)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/publish-npm.ts](scripts/publish-npm.ts)
- [scripts/release-tfjs.ts](scripts/release-tfjs.ts)
- [scripts/release-util.ts](scripts/release-util.ts)
- [scripts/release-website.ts](scripts/release-website.ts)
- [scripts/release.ts](scripts/release.ts)
- [scripts/run-build.sh](scripts/run-build.sh)
- [scripts/start_local_debugger_server.js](scripts/start_local_debugger_server.js)
- [tfjs-node-gpu/cloudbuild.yml](tfjs-node-gpu/cloudbuild.yml)
- [tfjs-node/cloudbuild.yml](tfjs-node/cloudbuild.yml)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

The TensorFlow.js Build and Release System manages the compilation, testing, versioning, and distribution of all TensorFlow.js packages in a monorepo architecture. This system coordinates the build and release of over 15 interdependent packages, each with different build requirements, using a hybrid approach that combines Bazel for high-performance packages and traditional npm tooling for others.

This document covers the build infrastructure, release automation, and CI/CD pipelines. For information about specific package dependencies and inter-package relationships, see [Package Management and Dependencies](#6.1). For details about the publishing workflow, see [Release and Publishing Process](#6.2).

## Monorepo Architecture

The TensorFlow.js monorepo contains multiple packages with complex interdependencies managed through a combination of Yarn workspaces and custom dependency resolution systems.

```mermaid
graph TB
    subgraph "Root Repository"
        ROOT["package.json"]
        YARN_LOCK["yarn.lock"]
        TSCONFIG["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        BAZEL["Bazel Build System"]
        LINK_PKG["link-package"]
        SCRIPTS["scripts/"]
    end
    
    subgraph "Core Packages"
        CORE["tfjs-core"]
        CPU["tfjs-backend-cpu"]
        WEBGL["tfjs-backend-webgl"]
        WEBGPU["tfjs-backend-webgpu"]
        WASM["tfjs-backend-wasm"]
    end
    
    subgraph "High-Level Packages"
        LAYERS["tfjs-layers"]
        DATA["tfjs-data"]
        CONVERTER["tfjs-converter"]
        UNION["tfjs"]
    end
    
    subgraph "Platform Packages"
        NODE["tfjs-node"]
        NODE_GPU["tfjs-node-gpu"]
        REACT_NATIVE["tfjs-react-native"]
    end
    
    ROOT --> BAZEL
    ROOT --> LINK_PKG
    ROOT --> SCRIPTS
    
    BAZEL --> CORE
    BAZEL --> CPU
    BAZEL --> WEBGL
    BAZEL --> WEBGPU
    BAZEL --> WASM
    
    LINK_PKG --> LAYERS
    LINK_PKG --> DATA
    LINK_PKG --> CONVERTER
    LINK_PKG --> UNION
    LINK_PKG --> NODE
    LINK_PKG --> NODE_GPU
    LINK_PKG --> REACT_NATIVE
```

Sources: [package.json:1-115](), [tsconfig.json:1-53](), [yarn.lock:1-143]()

The repository uses TypeScript path mapping in the root `tsconfig.json` to enable cross-package imports during development [tsconfig.json:5-51](), while the `link-package` system bridges the gap between Bazel-built packages and traditional npm packages [package.json:85-86]().

## Build System Components

The build system operates as a hybrid architecture combining Bazel for performance-critical packages and traditional npm tooling for higher-level packages.

```mermaid
graph TB
    subgraph "Bazel Packages"
        BAZEL_CORE["tfjs-core"]
        BAZEL_CPU["tfjs-backend-cpu"]
        BAZEL_WEBGL["tfjs-backend-webgl"]
        BAZEL_WEBGPU["tfjs-backend-webgpu"]
        BAZEL_WASM["tfjs-backend-wasm"]
    end
    
    subgraph "Traditional npm Packages"
        NPM_LAYERS["tfjs-layers"]
        NPM_DATA["tfjs-data"]
        NPM_CONVERTER["tfjs-converter"]
        NPM_UNION["tfjs"]
        NPM_NODE["tfjs-node"]
    end
    
    subgraph "Build Tools"
        BAZEL_BIN["bazel build"]
        YARN_BUILD["yarn build"]
        ROLLUP["rollup bundler"]
        TYPESCRIPT["tsc compiler"]
        LINK_BRIDGE["link-package bridge"]
    end
    
    BAZEL_BIN --> BAZEL_CORE
    BAZEL_BIN --> BAZEL_CPU
    BAZEL_BIN --> BAZEL_WEBGL
    BAZEL_BIN --> BAZEL_WEBGPU
    BAZEL_BIN --> BAZEL_WASM
    
    BAZEL_CORE --> LINK_BRIDGE
    BAZEL_CPU --> LINK_BRIDGE
    BAZEL_WEBGL --> LINK_BRIDGE
    BAZEL_WEBGPU --> LINK_BRIDGE
    BAZEL_WASM --> LINK_BRIDGE
    
    LINK_BRIDGE --> NPM_LAYERS
    LINK_BRIDGE --> NPM_DATA
    LINK_BRIDGE --> NPM_CONVERTER
    LINK_BRIDGE --> NPM_UNION
    LINK_BRIDGE --> NPM_NODE
    
    YARN_BUILD --> NPM_LAYERS
    YARN_BUILD --> NPM_DATA
    YARN_BUILD --> NPM_CONVERTER
    YARN_BUILD --> NPM_UNION
    YARN_BUILD --> NPM_NODE
    
    ROLLUP --> YARN_BUILD
    TYPESCRIPT --> YARN_BUILD
```

Sources: [package.json:80-107](), [scripts/publish-npm.ts:32-34](), [scripts/publish-npm.sh:64-66]()

### Link Package System

The `link-package` system resolves the impedance mismatch between Bazel-built packages and traditional npm packages by copying built Bazel outputs to a `node_modules` directory structure. This is invoked via scripts like `yarn build-deps-for` in the `link-package` directory [package.json:85-86]().

## Release Process

The release system implements a multi-phase approach that coordinates version updates across interdependent packages while maintaining consistency.

```mermaid
graph TD
    subgraph "Release Phases"
        PHASE0["Phase 0: Core Package"]
        PHASE1["Phase 1: Backend Packages"]
        PHASE2["Phase 2: High-Level Packages"]
        PHASE3["Phase 3: Union Package"]
        PHASE4["Phase 4: Platform Packages"]
    end
    
    subgraph "Release Scripts"
        RELEASE_UTIL["release-util.ts"]
        RELEASE_MAIN["release.ts"]
        RELEASE_TFJS["release-tfjs.ts"]
        PUBLISH_NPM["publish-npm.ts"]
    end
    
    subgraph "Version Management"
        MAKE_VERSION["make-version.js"]
        UPDATE_DEPS["updateDependency()"]
    end
    
    subgraph "Release Automation"
        CREATE_BRANCH["Create Release Branch"]
        UPDATE_VERSIONS["Update Package Versions"]
        CREATE_PR["Create Pull Request"]
        PUBLISH["Publish to npm"]
    end
    
    PHASE0 --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    RELEASE_UTIL --> RELEASE_MAIN
    RELEASE_UTIL --> RELEASE_TFJS
    RELEASE_UTIL --> PUBLISH_NPM
    
    MAKE_VERSION --> UPDATE_VERSIONS
    UPDATE_DEPS --> UPDATE_VERSIONS
    
    CREATE_BRANCH --> UPDATE_VERSIONS
    UPDATE_VERSIONS --> CREATE_PR
    CREATE_PR --> PUBLISH
```

Sources: [scripts/release-util.ts:57-213](), [scripts/release.ts:44-183](), [scripts/release-tfjs.ts:116-301]()

### Release Phases Configuration

The release process is defined through structured `Phase` objects in `scripts/release-util.ts` [scripts/release-util.ts:30-46]():

| Phase | Packages | Dependencies | Purpose |
|-------|----------|-------------|---------|
| `CORE_PHASE` | `tfjs-core` | none | Foundation package [scripts/release-util.ts:57-62]() |
| `CPU_PHASE` | `tfjs-backend-cpu` | `tfjs-core` | CPU backend [scripts/release-util.ts:64-67]() |
| `WEBGL_PHASE` | `tfjs-backend-webgl` | `tfjs-core`, `tfjs-backend-cpu` | WebGL backend [scripts/release-util.ts:69-72]() |
| `LAYERS_CONVERTER_PHASE` | `tfjs-layers`, `tfjs-converter` | core, cpu, webgl backends | High-level APIs [scripts/release-util.ts:74-77]() |
| `UNION_PHASE` | `tfjs` | all above | Complete bundle [scripts/release-util.ts:84-90]() |
| `NODE_PHASE` | `tfjs-node`, `tfjs-node-gpu` | `tfjs`, `tfjs-core` | Node.js support [scripts/release-util.ts:95-99]() |

### Release Automation

The primary entry points for releases are `scripts/release.ts` for individual phases [scripts/release.ts:92]() and `scripts/release-tfjs.ts` for monorepo-wide releases [scripts/release-tfjs.ts:93](). These scripts automate:
1.  **Branching**: Creating a release branch (e.g., `tfjs_3.0.0`) [scripts/release-tfjs.ts:183]().
2.  **Version Updates**: Updating `package.json` versions and dependency ranges [scripts/release.ts:149-154]().
3.  **Build Validation**: Running `prepareReleaseBuild` to ensure the package compiles [scripts/release.ts:156]().
4.  **PR Creation**: Using `hub` to create a Pull Request for the version bump [scripts/release.ts:170]().

## CI/CD Pipeline

The CI/CD system uses Google Cloud Build, with configurations dynamically generated to handle the monorepo's complexity.

```mermaid
graph TB
    subgraph "Trigger"
        GITHOOK["Git Push / PR"]
    end
    
    subgraph "Cloud Build Entry"
        CB_ROOT["cloudbuild.yml"]
        GEN_CB["generate-cloudbuild-for-packages"]
    end
    
    subgraph "Execution"
        RUN_BUILD["scripts/run-build.sh"]
        GEN_YML["cloudbuild_generated.yml"]
    end
    
    GITHOOK --> CB_ROOT
    CB_ROOT --> GEN_CB
    GEN_CB --> RUN_BUILD
    RUN_BUILD --> GEN_YML
```

Sources: [cloudbuild.yml:1-35](), [package.json:87-89](), [scripts/cloudbuild_tfjs_node_expected.yml:1-243]()

The root `cloudbuild.yml` first installs dependencies and then runs `generate-cloudbuild-for-packages` [cloudbuild.yml:2-14](). This script creates a `cloudbuild_generated.yml` file that defines a parallelized build and test graph based on which packages were modified in the commit [cloudbuild.yml:22-27]().

## Publishing and Distribution

Distribution to NPM is handled by `scripts/publish-npm.ts` [package.json:94]().

### Publishing Workflow

1.  **Validation**: The script checks if the package is publishable and compares local versions against the registry [scripts/publish-npm.ts:151-180]().
2.  **Staging (Verdaccio)**: For dry runs or CI, packages are published to a local Verdaccio registry [scripts/publish-npm.ts:35-36]().
3.  **Building**: Packages are built using `yarn build-npm for-publish` [scripts/publish-npm.ts:173]().
4.  **Special Handling**:
    *   **tfjs-node**: The script triggers `yarn build-and-upload-addon publish` to upload native binaries to Google Cloud Storage [scripts/publish-npm.ts:208-210]().
    *   **Bazel Packages**: Uses a specific `publish-npm` script defined in the package's own `package.json` [scripts/publish-npm.ts:196-205]().

Sources: [scripts/publish-npm.ts:130-220](), [scripts/publish-npm.sh:1-73]()

For more details on specific sub-topics, see:
*   [Package Management and Dependencies](#6.1)
*   [Release and Publishing Process](#6.2)

---

