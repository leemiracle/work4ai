<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 4 Build and Release Process · fetched 2026-11-19 -->

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [ci/build/build-release.sh](ci/build/build-release.sh)
- [ci/build/build-vscode.sh](ci/build/build-vscode.sh)
- [ci/build/npm-postinstall.sh](ci/build/npm-postinstall.sh)
- [patches/series](patches/series)

</details>



This document describes the multi-stage build and release pipeline for code-server, covering the transformation from source code to distributable artifacts. The process compiles TypeScript, builds VS Code with patches, bundles dependencies, creates standalone releases with a bundled Node.js runtime, generates platform-specific packages, and prepares artifacts for distribution via npm, Docker, and GitHub Releases.

For information about the underlying VS Code build process and patch application, see [VS Code Build and Patching](#4.2). For details on CI/CD automation, see [CI/CD Workflows](#4.4). For distribution and publishing, see [Publishing and Distribution](#7).

## Overview

The build pipeline follows a sequential multi-stage architecture where each stage produces artifacts consumed by the next. The process is orchestrated through npm scripts defined in [package.json:11-36]() and implemented as bash scripts in the `ci/build/` directory.

### Build Pipeline Stages

```mermaid
graph TB
    subgraph Source["Source Inputs"]
        TS["TypeScript Source<br/>(src/)"]
        VSCodeSub["VS Code Submodule<br/>(lib/vscode)"]
        Patches["Quilt Patches<br/>(patches/*.diff)"]
    end
    
    subgraph BuildStage["Build Stage"]
        CompileTS["npm run build<br/>→ build-code-server.sh<br/>Output: out/"]
        BuildVSCode["npm run build:vscode<br/>→ build-vscode.sh<br/>Output: lib/vscode-reh-web-*"]
    end
    
    subgraph ReleaseStage["Release Stage"]
        BundleRelease["npm run release<br/>→ build-release.sh<br/>Output: release/"]
        CreateShrinkwrap["create_shrinkwraps()<br/>npm-shrinkwrap.json"]
    end
    
    subgraph PackageStage["Package Stage"]
        CreateArchives["npm run package<br/>→ build-packages.sh<br/>tar.gz archives"]
        CreateSysPkg["release_nfpm()<br/>deb/rpm packages"]
    end
    
    subgraph Artifacts["Distribution Artifacts"]
        NPMPkg["NPM Package<br/>(release/)"]
        StandalonePkg["Standalone Archives<br/>(release-packages/)"]
        SystemPkg["System Packages<br/>(.deb, .rpm)"]
    end
    
    TS --> CompileTS
    Patches --> BuildVSCode
    VSCodeSub --> BuildVSCode
    
    CompileTS --> BundleRelease
    BuildVSCode --> BundleRelease
    BundleRelease --> CreateShrinkwrap
    
    BundleRelease --> CreateArchives
    CreateArchives --> CreateSysPkg
    
    BundleRelease --> NPMPkg
    CreateArchives --> StandalonePkg
    CreateSysPkg --> SystemPkg
```

**Sources:** [package.json:11-36](), [ci/build/build-release.sh:1-176](), [.github/workflows/release.yaml:91-106]()

### Build Script Mapping

The build process is controlled by npm scripts that delegate to shell scripts in the `ci/build/` directory:

| npm Script | Shell Script | Purpose | Output Directory |
|------------|--------------|---------|------------------|
| `build` | `build-code-server.sh` | Compile TypeScript to JavaScript | `out/` |
| `build:vscode` | `build-vscode.sh` | Build VS Code with patches applied | `lib/vscode-reh-web-*` |
| `release` | `build-release.sh` | Bundle code-server and VS Code into NPM package | `release/` |
| `package` | `build-packages.sh` | Create platform-specific packages | `release-packages/` |

**Sources:** [package.json:11-26](), [.github/workflows/release.yaml:102-106]()

## Release Bundling Process

The core release bundling is performed by `build-release.sh`, which creates a generic NPM package structure in the `./release` directory. This package serves as the foundation for both NPM distribution and platform-specific packages.

### Release Directory Structure

```mermaid
graph TB
    subgraph ReleaseDir["release/ Directory"]
        OutDir["out/<br/>(compiled code-server)"]
        SrcBrowser["src/browser/<br/>(media, pages, HTML/CSS)"]
        LibVSCode["lib/vscode/<br/>(VS Code server)"]
        PackageJSON["package.json<br/>(merged, with commit hash)"]
        ShrinkwrapJSON["npm-shrinkwrap.json<br/>(dependency lock)"]
        PostinstallSh["postinstall.sh<br/>(npm-postinstall.sh)"]
        DocsFiles["README.md, LICENSE,<br/>ThirdPartyNotices.txt"]
    end
    
    subgraph BuildRelease["build-release.sh Functions"]
        BundleCS["bundle_code_server()"]
        BundleVS["bundle_vscode()"]
        CreateSW["create_shrinkwraps()"]
    end
    
    BundleCS --> OutDir
    BundleCS --> SrcBrowser
    BundleCS --> PackageJSON
    BundleCS --> PostinstallSh
    
    BundleVS --> LibVSCode
    
    CreateSW --> ShrinkwrapJSON
```

**Sources:** [ci/build/build-release.sh:19-54]()

### bundle_code_server Function

The `bundle_code_server()` function at [ci/build/build-release.sh:56-98]() performs these operations:

1. **Copy compiled output**: Syncs the `out/` directory containing compiled JavaScript [ci/build/build-release.sh:57-57]().
2. **Copy browser assets**: Copies media files, HTML pages, CSS, and robots.txt from `src/browser/` [ci/build/build-release.sh:60-65]().
3. **Transform package.json**: Merges the original package.json with release-specific modifications using `jq` [ci/build/build-release.sh:68-78]().
   - Removes `scripts`, `jest`, and `devDependencies` sections.
   - Adds current git commit hash to the `commit` field.
   - Adds `postinstall` script pointing to `postinstall.sh`.
4. **Copy postinstall script**: Places `ci/build/npm-postinstall.sh` as `postinstall.sh` [ci/build/build-release.sh:97-97]().
5. **Optionally copy node_modules**: If `KEEP_MODULES=1`, includes dependencies and prunes devDependencies [ci/build/build-release.sh:81-95]().

**Sources:** [ci/build/build-release.sh:56-98]()

### bundle_vscode Function

The `bundle_vscode()` function at [ci/build/build-release.sh:100-141]() bundles the VS Code server:

1. **Copy VS Code build output**: Syncs `lib/vscode-reh-web-$VSCODE_TARGET/` to `release/lib/vscode/`, excluding:
   - `.gitignore` files [ci/build/build-release.sh:110-110]().
   - `/node` directory [ci/build/build-release.sh:113-113]().
   - `node_modules` (unless `KEEP_MODULES=1`) [ci/build/build-release.sh:118-120]().

2. **Merge package.json files**: Combines VS Code remote server `package.json` with the output `package.json` [ci/build/build-release.sh:131-136]().

3. **Copy shrinkwraps**: Includes `npm-shrinkwrap.json` files for VS Code remote and extensions to ensure deterministic dependency versions [ci/build/build-release.sh:137-143]().

**Sources:** [ci/build/build-release.sh:100-143]()

### Shrinkwrap Creation

The `create_shrinkwraps()` function at [ci/build/build-release.sh:145-175]() generates `npm-shrinkwrap.json` files from `package-lock.json` files. This is necessary because `package-lock.json` files are not included when publishing to the NPM registry, but shrinkwrap files are.

```mermaid
graph LR
    subgraph Process["Shrinkwrap Generation"]
        PLRoot["package-lock.json<br/>(root)"]
        PLRemote["lib/vscode/remote/<br/>package-lock.json"]
        PLExt["lib/vscode/extensions/<br/>package-lock.json"]
    end
    
    subgraph Command["npm shrinkwrap"]
        GenRoot["npm shrinkwrap<br/>(in root)"]
        GenRemote["npm shrinkwrap<br/>(in remote/)"]
        GenExt["npm shrinkwrap<br/>(in extensions/)"]
    end
    
    subgraph Output["Shrinkwrap Files"]
        SWRoot["npm-shrinkwrap.json<br/>(root)"]
        SWRemote["npm-shrinkwrap.json<br/>(remote)"]
        SWExt["npm-shrinkwrap.json<br/>(extensions)"]
    end
    
    PLRoot --> GenRoot --> SWRoot
    PLRemote --> GenRemote --> SWRemote
    PLExt --> GenExt --> SWExt
```

The shrinkwrap ensures that the exact dependency versions used during development are also installed by end-users.

**Sources:** [ci/build/build-release.sh:145-175]()

## Postinstall Script

The `npm-postinstall.sh` script at [ci/build/npm-postinstall.sh]() runs during `npm install` and performs critical setup for the installation environment.

| Function | Purpose | Lines |
|----------|---------|-------|
| `os()` | Detect operating system (Linux, Darwin, Windows) | [ci/build/npm-postinstall.sh:6-12]() |
| `symlink()` | Create platform-appropriate symlinks (mklink on Windows, ln -s elsewhere) | [ci/build/npm-postinstall.sh:16-24]() |
| `symlink_bin_script()` | Create platform-specific bin script symlinks for `code-server` and `browser` | [ci/build/npm-postinstall.sh:29-41]() |
| `vscode_install()` | Install VS Code and extension dependencies using detected package manager | [ci/build/npm-postinstall.sh:116-132]() |

The script also validates that the Node.js version is v24 (or override with `FORCE_NODE_VERSION`) [ci/build/npm-postinstall.sh:60-77]().

**Sources:** [ci/build/npm-postinstall.sh:1-134]()

## Platform-Specific Package Creation

Platform-specific packages are created during the release workflow using a combination of npm scripts and specialized tools like `nfpm`.

### Archive and Package Creation

Standalone releases and system packages (deb/rpm) are generated during the CI process:
- **Linux Packages**: Generated using `nfpm` in the `package-linux` job [.github/workflows/release.yaml:26-133]().
- **macOS Packages**: Built in the `package-macos` job [.github/workflows/release.yaml:134-198]().
- **Standalone Archive**: A `package.tar.gz` is created for the generic NPM package [.github/workflows/release.yaml:108-109]().

**Sources:** [.github/workflows/release.yaml:106-133](), [.github/workflows/release.yaml:191-198]()

## Build Output Directories

The build process creates several output directories, which are gitignored:

```mermaid
graph TB
    subgraph Outputs["Build Outputs (.gitignore)"]
        Out["out/<br/>(compiled TypeScript)"]
        VSCodeReh["lib/vscode-reh-web-*/<br/>(built VS Code)"]
        Release["release/<br/>(NPM package bundle)"]
        ReleasePackages["release-packages/<br/>(tar.gz, deb, rpm)"]
        ReleaseGCP["release-gcp/<br/>(GCP storage structure)"]
        ReleaseImages["release-images/<br/>(Docker images)"]
    end
    
    subgraph Ignored["Also Ignored"]
        PC[".pc/<br/>(Quilt patch state)"]
        Cache[".cache, .tsbuildinfo<br/>(build caches)"]
        Coverage["coverage/<br/>(test coverage)"]
        TestResults["test/test-results/<br/>(E2E test artifacts)"]
    end
```

**Sources:** [.gitignore:1-24]()

## Environment Variables and Configuration

The build scripts respect several environment variables that control build behavior:

| Variable | Default | Purpose | Used In |
|----------|---------|---------|---------|
| `MINIFY` | `true` | Whether to minify VS Code | `build-release.sh` [ci/build/build-release.sh:11](), `build-vscode.sh` [ci/build/build-vscode.sh:7]() |
| `KEEP_MODULES` | `0` | Whether to copy node_modules to release | `build-release.sh` [ci/build/build-release.sh:17]() |
| `DEBUG` | unset | Enable verbose rsync output | `build-release.sh` [ci/build/build-release.sh:83]() |
| `VSCODE_ARCH` | auto-detected | Target architecture for VS Code build | `.github/workflows/release.yaml:51]() |
| `FORCE_NODE_VERSION` | unset | Override Node.js version check | `npm-postinstall.sh` [ci/build/npm-postinstall.sh:62]() |

**Sources:** [ci/build/build-release.sh:9-17](), [ci/build/build-vscode.sh:6-8](), [ci/build/npm-postinstall.sh:60-77](), [.github/workflows/release.yaml:43-59]()

---

