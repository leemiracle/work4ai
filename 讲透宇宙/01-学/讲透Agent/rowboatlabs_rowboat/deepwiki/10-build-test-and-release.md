<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 10 Build, Test and Release · fetched 2026-11-13 -->

# Build, Test and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/x-tests.yml](.github/workflows/x-tests.yml)
- [apps/x/DEV_SANDBOX.md](apps/x/DEV_SANDBOX.md)
- [apps/x/apps/main/bundle.mjs](apps/x/apps/main/bundle.mjs)
- [apps/x/apps/main/forge.config.cjs](apps/x/apps/main/forge.config.cjs)
- [apps/x/apps/main/package.json](apps/x/apps/main/package.json)
- [apps/x/apps/main/src/node-guard.ts](apps/x/apps/main/src/node-guard.ts)
- [apps/x/apps/server/src/config.ts](apps/x/apps/server/src/config.ts)
- [apps/x/package.json](apps/x/package.json)
- [apps/x/packages/core/src/apps/constants.ts](apps/x/packages/core/src/apps/constants.ts)
- [apps/x/packages/shared/package.json](apps/x/packages/shared/package.json)
- [apps/x/pnpm-lock.yaml](apps/x/pnpm-lock.yaml)
- [apps/x/scripts/dev-sandbox.mjs](apps/x/scripts/dev-sandbox.mjs)

</details>



This page provides a high-level overview of the monorepo tooling, bundling strategies, continuous integration (CI) workflows, and distribution mechanisms for the Rowboat application. Detailed information on each topic is available in the linked child pages.

## Monorepo and Bundling

The Rowboat codebase is structured as a pnpm monorepo, which helps manage dependencies and shared packages across different applications like the Electron desktop app (`apps/x`), the Harbor server (`apps/harbor`), and the mobile client (`apps/mobile`). This setup uses pnpm workspaces, where packages like `@x/core` and `@x/shared` are linked into consuming applications [apps/x/pnpm-lock.yaml:63-64, 70-72]().

A key challenge in this monorepo is that Electron Forge's dependency walker cannot follow pnpm's symlinks [apps/x/apps/main/bundle.mjs:4-7](). To address this, the main Electron process is bundled into a single JavaScript file using `esbuild`. This process inlines most dependencies, eliminating the need for a complex `node_modules` structure in the final packaged application [apps/x/apps/main/bundle.mjs:4-10]().

Special handling is required for native Node.js modules such as `node-pty` (for terminal emulation) and `uiohook-napi` (for global keyboard hooks). These modules cannot be inlined by `esbuild` because they rely on platform-specific `.node` binaries. Instead, they are marked as external and their prebuilt binaries (or dynamically compiled ones for Linux) are staged into the final package's `node_modules` directory [apps/x/apps/main/bundle.mjs:31-36, 54-130]().

The build process also stages Agent Client Protocol (ACP) adapters, which are used for Code Mode. These adapters and their dependencies are carefully reconstructed into a shallow `node_modules` tree to avoid issues like Windows' `MAX_PATH` limit, which can occur with deeply nested dependency trees [apps/x/apps/main/forge.config.cjs:37-57]().

For a detailed explanation of the monorepo layout, package build order, `esbuild` configuration, native module handling, ACP adapter staging, and the development sandbox, see [Monorepo and Bundling](#10.1).

Sources: [apps/x/pnpm-lock.yaml:63-64, 70-72](), [apps/x/apps/main/bundle.mjs:4-10, 31-36, 54-130](), [apps/x/apps/main/forge.config.cjs:37-57]()

## Packaging and Distribution

The Rowboat desktop application is packaged and distributed using Electron Forge, which supports creating installers for various operating systems. The `forge.config.cjs` file defines the packaging process, including platform-specific makers and code signing configurations [apps/x/apps/main/forge.config.cjs:1-3]().

Electron Forge uses different "makers" to generate distributable formats:
- **DMG** for macOS (`@electron-forge/maker-dmg`) [apps/x/apps/main/forge.config.cjs:119-121]().
- **Squirrel.Windows** for Windows (`@electron-forge/maker-squirrel`) [apps/x/apps/main/forge.config.cjs:127]().
- **Debian (.deb)** and **RPM (.rpm)** for Linux (`@electron-forge/maker-deb`, `@electron-forge/maker-rpm`) [apps/x/apps/main/forge.config.cjs:116-117, 123-124]().
- **Zip archives** for all platforms (`@electron-forge/maker-zip`) [apps/x/apps/main/forge.config.cjs:129]().

Code signing and notarization are critical steps for secure distribution. macOS builds undergo Apple notarization, and Windows builds leverage Azure Trusted Signing for enhanced security and trust [apps/x/apps/main/forge.config.cjs:15-35](). The entire release process is automated via GitHub Actions, which handles building, signing, and publishing to GitHub releases, enabling the application's auto-updater functionality [.github/workflows/electron-build.yml:1-3]().

For a comprehensive guide on Electron Forge makers, code signing, notarization, Azure Trusted Signing, the GitHub release workflow, and the auto-updater, see [Packaging and Distribution](#10.2).

Sources: [apps/x/apps/main/forge.config.cjs:1-3, 15-35, 116-117, 119-121, 123-124, 127, 129](), [.github/workflows/electron-build.yml:1-3]()

## Testing

The Rowboat project employs a robust testing strategy using Vitest across its monorepo packages. This ensures the reliability and correctness of the application's core logic, shared utilities, and user interface components.

Testing is integrated into the CI pipeline through the `x-tests.yml` GitHub Actions workflow [.github/workflows/x-tests.yml:1-3](). This workflow runs Vitest suites for:
- **`@x/shared`**: Contains common utilities and types [apps/x/package.json:21, 25]().
- **`@x/core`**: Houses the agent execution core and business logic [apps/x/package.json:21, 26]().
- **`apps/renderer`**: Tests the Electron renderer process components [apps/x/package.json:21, 28]().
- **`apps/server`**: Tests the standalone Rowboat server [apps/x/package.json:21, 27]().
- **`apps/harbor`**: Includes conformance tests for the Harbor server, covering its REST/WebSocket/MCP interfaces and merge-fixture behavior [.github/workflows/x-tests.yml:57-60]().

The testing setup also includes snapshot testing and fixture patterns to ensure UI consistency and predictable data handling. Type checking is performed with `tsc --noEmit` to catch type errors early in the development cycle [apps/x/package.json:30-31]().

For an in-depth look at the Vitest suites, snapshot and fixture patterns, Harbor server conformance tests, and the `x-tests` CI workflow, see [Testing](#10.3).

Sources: [apps/x/package.json:21, 25-28, 30-31](), [.github/workflows/x-tests.yml:1-3, 57-60]()

### Build Process Architecture

The build process follows a strict dependency order: shared packages must be compiled before the application layers. The `generateAssets` hook in the Forge configuration manages this sequence [apps/x/apps/main/forge.config.cjs:187-264]().

#### Build Data Flow
```mermaid
graph TD
    subgraph "Source Code Space"
        shared_src["packages/shared"]
        core_src["packages/core"]
        preload_src["apps/preload"]
        renderer_src["apps/renderer"]
        main_src["apps/main"]
        harbor_src["apps/harbor"]
    end
    
    subgraph "Compilation Stage"
        harborDist["apps/harbor/dist"]
        sharedDist["packages/shared/dist"]
        coreDist["packages/core/dist"]
        preloadDist["apps/preload/dist"]
        rendererDist["apps/renderer/dist"]
        mainDist["apps/main/dist"]
    end
    
    subgraph "Bundling Stage"
        bundle_script["bundle.mjs"]
        bundledMain[".package/dist/main.cjs"]
    end
    
    subgraph "Staging Stage"
        packageDir[".package/"]
        stagedPreload[".package/preload/dist"]
        stagedRenderer[".package/renderer/dist"]
        stagedAcpAdapters[".package/node_modules/@agentclientprotocol/*-acp"]
        stagedNativeModules[".package/node_modules/{node-pty,uiohook-napi}"]
    end
    
    subgraph "Packaging Stage"
        forge["Electron Forge"]
        makers["Platform Makers"]
        out["out/"]
    end
    
    harbor_src -->|"pnpm -r build"| harborDist
    shared_src -->|"pnpm run build"| sharedDist
    core_src -->|"pnpm run build"| coreDist
    preload_src -->|"pnpm run build"| preloadDist
    renderer_src -->|"pnpm run dev"| rendererDist
    main_src -->|"tsc"| mainDist
    
    harborDist --> shared_src
    sharedDist --> core_src
    coreDist --> main_src
    coreDist --> preload_src
    coreDist --> renderer_src

    mainDist -->|"node bundle.mjs"| bundle_script
    bundle_script -->|"esbuild.build()"| bundledMain
    
    bundledMain --> packageDir
    preloadDist -->|"fs.cpSync"| stagedPreload
    rendererDist -->|"fs.cpSync"| stagedRenderer
    bundle_script --> stagedNativeModules
    forge --> stagedAcpAdapters

    packageDir -->|"electron-forge package"| forge
    forge --> makers
    makers --> out
```

Sources: [apps/x/apps/main/forge.config.cjs:187-264](), [apps/x/apps/main/bundle.mjs:25-52](), [apps/x/apps/main/package.json:11-13](), [apps/x/package.json:12](), [apps/x/apps/main/forge.config.cjs:37-57](), [apps/x/apps/main/bundle.mjs:54-130]()

### Forge Configuration

The Electron Forge configuration is defined in `forge.config.cjs`. This file must use CommonJS because Forge loads configurations using `require()`, which is incompatible with ESM files when `package.json` specifies `"type": "module"` [apps/x/apps/main/forge.config.cjs:1-3]().

#### Packager Configuration

The `packagerConfig` defines application metadata, security settings, and file inclusion rules [apps/x/apps/main/forge.config.cjs:143-183]().

| Setting | Value / Implementation | Purpose |
|:---|:---|:---|
| `executableName` | `rowboat` | Name of the final binary [apps/x/apps/main/forge.config.cjs:144]() |
| `osxSign` | `options` | Codesigning with `entitlements.plist` [apps/x/apps/main/forge.config.cjs:154-160]() |
| `osxNotarize` | `appleId`, `appleIdPassword`, `teamId` | Automated Apple notarization [apps/x/apps/main/forge.config.cjs:161-165]() |
| `prune` | `false` | Prevents Forge from analyzing `node_modules` symlinks [apps/x/apps/main/forge.config.cjs:169]() |
| `ignore` | `[/src\//, /node_modules\//, ...]` | Excludes source and unbundled deps [apps/x/apps/main/forge.config.cjs:170-176]() |

Sources: [apps/x/apps/main/forge.config.cjs:143-183]()

#### Platform Makers

The configuration defines makers for each target platform, using architecture-specific naming to avoid conflicts in multi-arch builds [apps/x/apps/main/forge.config.cjs:266-324]().

- **macOS**: `@electron-forge/maker-dmg` using `ULFO` format [apps/x/apps/main/forge.config.cjs:268-273]().
- **Windows**: `@electron-forge/maker-squirrel` for Squirrel.Windows installers, including Azure Trusted Signing configuration [apps/x/apps/main/forge.config.cjs:275-286]().
- **Linux**: `@electron-forge/maker-deb` and `@electron-forge/maker-rpm` for Debian and RedHat distributions [apps/x/apps/main/forge.config.cjs:288-319](). The Arch Linux (pacman) package is meant only for local builds and is skipped in CI [apps/x/apps/main/forge.config.cjs:8-12]().
- **Universal**: `@electron-forge/maker-zip` for all platforms [apps/x/apps/main/forge.config.cjs:321-323]().

Sources: [apps/x/apps/main/forge.config.cjs:8-12, 23-35, 266-324]()

### generateAssets Hook

The `generateAssets` hook is the core orchestrator of the Rowboat build pipeline. It ensures that the dependency tree is respected: `harbor` → `shared` → `core` → (`renderer`, `preload`, `main`) [apps/x/package.json:12](), [.github/workflows/x-tests.yml:31-36]().

#### Staging Logic
1. **Clean**: The staging directory `.package/` is deleted and recreated to ensure a fresh build [apps/x/apps/main/forge.config.cjs:194-198]().
2. **Build Packages**: `pnpm run build` is executed sequentially for `apps/harbor`, `packages/shared` and `packages/core` [apps/x/apps/main/forge.config.cjs:204-215](), [.github/workflows/x-tests.yml:31-36]().
3. **Build Apps**: `pnpm run build` is executed for the `renderer` (Vite), `preload` (tsc), and `main` (tsc) [apps/x/apps/main/forge.config.cjs:218-236]().
4. **Bundle**: `node bundle.mjs` is called to create the final bundled main process [apps/x/apps/main/forge.config.cjs:239-243]().
5. **Asset Copying**: The `dist` folders for `preload` and `renderer` are copied into the `.package/` staging directory [apps/x/apps/main/forge.config.cjs:246-257]().
6. **ACP Staging**: The `stageAcpAdapters` function reconstructs a shallow `node_modules` tree for ACP adapters to avoid Windows `MAX_PATH` limits while dereferencing pnpm symlinks [apps/x/apps/main/forge.config.cjs:37-57, 260-263]().

Sources: [apps/x/apps/main/forge.config.cjs:187-264](), [apps/x/package.json:7-13](), [.github/workflows/x-tests.yml:31-36]()

### Main Process Bundling

The bundling strategy is implemented in `bundle.mjs` using `esbuild`. This step is critical because it inlines all dependencies (including workspace packages) into a single file, eliminating the need for `node_modules` in the final package [apps/x/apps/main/bundle.mjs:4-7]().

#### Native Modules and External Dependencies
Native modules like `node-pty` and `uiohook-napi` cannot be inlined by esbuild because their loaders require `.node` binaries relative to their package directories [apps/x/apps/main/bundle.mjs:31-35](). The build system handles this by:
1. Marking them as `external` in the esbuild config [apps/x/apps/main/bundle.mjs:36]().
2. Staging only the current platform's prebuilt binaries into `.package/node_modules` [apps/x/apps/main/bundle.mjs:66-76, 119-122]().
3. Self-healing Linux builds by compiling `node-pty` via `node-gyp` if prebuilds are missing [apps/x/apps/main/bundle.mjs:82-102]().

#### esbuild Configuration
```javascript
await esbuild.build({
  entryPoints: ['./dist/main.js'],
  bundle: true,
  platform: 'node',
  target: 'node20',
  outfile: './.package/dist/main.cjs',
  external: ['electron', 'node-pty', 'uiohook-napi'],
  format: 'cjs',
  banner: { js: cjsBanner },
  define: {
    'import.meta.url': '__import_meta_url',
    'process.env.POSTHOG_KEY': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_KEY ?? ''),
    'process.env.POSTHOG_HOST': JSON.stringify(process.env.VITE_PUBLIC_POSTHOG_HOST ?? 'https://us.i.posthog.com'),
    'process.env.ROWBOAT_APP_VERSION': JSON.stringify(pkg.version ?? ''),
  },
});
```

Sources: [apps/x/apps/main/bundle.mjs:25-52](), [apps/x/apps/main/bundle.mjs:54-130]()

### CI/CD Pipeline

Rowboat uses GitHub Actions for automated builds across all major platforms. The primary workflow for the desktop app is `electron-build.yml` [.github/workflows/electron-build.yml:1-3]().

#### GitHub Actions Workflow Mapping
```mermaid
graph TD
    subgraph "CI Workflow: electron-build.yml"
        job_mac["build-macos"]
        job_linux["build-linux"]
        job_win["build-windows"]
    end

    subgraph "Execution Steps"
        step_version["Extract version & Update package.json"]
        step_cert["Import Code Signing Certificate (macOS)"]
        step_harbor_build["Build apps/harbor (link deps)"]
        step_pnpm_install["pnpm install --frozen-lockfile"]
        step_node_pty_build["Build node-pty native binary (Linux)"]
        step_forge_publish["npx electron-forge publish"]
        step_cleanup["Cleanup keychain (macOS)"]
        step_upload_artifacts["Upload workflow artifacts"]
    end

    job_mac --> step_version
    job_mac --> step_cert
    job_mac --> step_harbor_build
    job_mac --> step_pnpm_install
    step_pnpm_install --> step_forge_publish
    step_forge_publish --> step_cleanup
    step_cleanup --> step_upload_artifacts

    job_linux --> step_version
    job_linux --> step_harbor_build
    job_linux --> step_pnpm_install
    step_pnpm_install --> step_node_pty_build
    step_node_pty_build --> step_forge_publish
    step_forge_publish --> step_upload_artifacts

    job_win --> step_version
    job_win --> step_harbor_build
    job_win --> step_pnpm_install
    step_pnpm_install --> step_forge_publish
    step_forge_publish --> step_upload_artifacts
```

**Workflow Highlights**:
- **Versioning**: The workflow extracts the version from the git tag (e.g., `v0.1.0`) and updates the `version` field in both the root `apps/x/package.json` and `apps/x/apps/main/package.json` [.github/workflows/electron-build.yml:30-54]().
- **Harbor Build**: `apps/harbor` is built first to ensure its linked dependencies are available for `apps/x` [.github/workflows/electron-build.yml:86-88, 166-168, 211-213]().
- **Linux Native Build**: The Linux job explicitly rebuilds `node-pty` to ensure the `pty.node` binary is available for bundling [.github/workflows/electron-build.yml:174-185]().
- **Windows Signing**: Uses Azure Trusted Signing via `AZURE_CODE_SIGNING_DLIB` and `AZURE_METADATA_JSON` env vars [apps/x/apps/main/forge.config.cjs:23-35]().
- **Publishing**: Uses `electron-forge publish` with architecture flags to build and upload release assets directly to GitHub [.github/workflows/electron-build.yml:102-104, 189-191, 244-246]().

Sources: [.github/workflows/electron-build.yml:1-255](), [apps/x/apps/main/forge.config.cjs:15-35]()

---

