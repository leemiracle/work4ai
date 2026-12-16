<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 7 Build, Release, and Distribution · fetched 2026-11-19 -->

# Build, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/frontend-ext.yml](.github/workflows/frontend-ext.yml)
- [.github/workflows/ocr-review.yml](.github/workflows/ocr-review.yml)
- [.github/workflows/pages-ci.yml](.github/workflows/pages-ci.yml)
- [.github/workflows/plugin-contract.yml](.github/workflows/plugin-contract.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/translation-sync.yml](.github/workflows/translation-sync.yml)
- [.github/workflows/vscode-ext.yml](.github/workflows/vscode-ext.yml)
- [Makefile](Makefile)
- [internal/release/asset_naming_test.go](internal/release/asset_naming_test.go)
- [scripts/github-actions/release-contract.test.js](scripts/github-actions/release-contract.test.js)

</details>



Open Code Review (OCR) employs a multi-stage build, test, and distribution pipeline designed to produce statically linked, high-performance binaries across multiple operating systems and architectures. The architecture combines a Go-based core engine with an NPM-based distribution layer and a React-based documentation website.

### System Overview

The build process is orchestrated locally via the `Makefile` [Makefile:1-122]() and automated globally via GitHub Actions workflows [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-200](). The pipeline validates source integrity, enforces strict test coverage thresholds, builds platform-specific binaries with metadata injection, and publishes packages to GitHub Releases and npm.

#### Build and Distribution Flow

The following diagram bridges natural language concepts to concrete code entities across the build and release subsystems:

**Release Pipeline and Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_SRC["Go Source Code"]
        NL_BUILD["Static Compilation"]
        NL_DIST["NPM and GitHub Distribution"]
    end

    subgraph "Code_Entity_Space"
        MAKE["Makefile targets build-all and dist"]
        CI_YML[".github/workflows/ci.yml"]
        REL_YML[".github/workflows/release.yml"]
        CGO_BUILD["CGO_ENABLED=0 go build"]
        LDFLAGS_INJECT["LD_FLAGS (-X main.Version)"]
        BIN_FILE["dist/opencodereview-*"]
        INSTALL_JS["scripts/install.js"]
        OCR_JS["bin/ocr.js"]
    end

    NL_SRC --> MAKE
    NL_SRC --> CI_YML
    NL_BUILD --> REL_YML
    MAKE --> CGO_BUILD
    REL_YML --> LDFLAGS_INJECT
    CGO_BUILD --> BIN_FILE
    LDFLAGS_INJECT --> BIN_FILE
    BIN_FILE --> INSTALL_JS
    INSTALL_JS --> OCR_JS
```
Sources: [.github/workflows/release.yml:1-146](), [Makefile:1-122](), [.github/workflows/ci.yml:25-117](), [internal/release/asset_naming_test.go:1-190](), [bin/ocr.js:1-78]()

---

### Build System and CI Pipeline

OCR's build system is centered around a `Makefile` that defines a range of build, test, and utility targets for local development and CI integration [Makefile:1-122](). Key aspects include cross-compilation with `CGO_ENABLED=0`, linker flag version injection [Makefile:18-23](), and robust CI quality gates [.github/workflows/ci.yml:37-100]() that enforce static analysis, vulnerability scanning via `govulncheck`, and a 90% test coverage threshold.

For a detailed breakdown of Makefile targets, versioning strategies, license checks, and CI pipeline steps, see **[Build System and CI Pipeline](#7.1)**.

Sources: [Makefile:1-122](), [.github/workflows/ci.yml:25-100]()

---

### NPM Distribution and Binary Wrapper

OCR utilizes an NPM-based distribution strategy to offer platform-specific binary packages alongside a Node.js wrapper for transparent CLI proxying. This approach allows easy installation and upgrade using common package managers.

Key components include platform-specific npm optional dependencies [.github/workflows/release.yml:1-200](), the `bin/ocr.js` proxy [bin/ocr.js:1-78](), SHA256 integrity checks in `scripts/install.js`, and update scripts like `scripts/update.js` [scripts/update.js:1-170](). For implementation details on these wrapper scripts, installer logic, and packaging, see **[NPM Distribution and Binary Wrapper](#7.2)**.

Sources: [.github/workflows/release.yml:1-146](), [scripts/update.js:1-170](), [bin/ocr.js:1-78]()

---

### Release Artifacts and Naming Conventions

To maintain consistency across multiple packaging and deployment methods, asset naming standards are strictly enforced:

- Binaries follow the pattern `opencodereview-<GOOS>-<GOARCH>[.exe]`, for example `opencodereview-linux-amd64` or `opencodereview-windows-arm64.exe` [.github/workflows/release.yml:107-118]().
- This naming convention is reflected and tested across GitHub Actions release matrices [.github/workflows/release.yml:105-118](), unit tests in `internal/release/asset_naming_test.go` [internal/release/asset_naming_test.go:1-190](), and configuration entries.

**Artifact-Name to Platform Mapping Table**

| Platform           | GOOS    | GOARCH | Artifact Name                               |
|--------------------|---------|--------|---------------------------------------------|
| Linux AMD64        | linux   | amd64  | `opencodereview-linux-amd64`               |
| Linux ARM64        | linux   | arm64  | `opencodereview-linux-arm64`               |
| macOS Intel        | darwin  | amd64  | `opencodereview-darwin-amd64`              |
| macOS Apple Silicon | darwin  | arm64  | `opencodereview-darwin-arm64`              |
| Windows AMD64      | windows | amd64  | `opencodereview-windows-amd64.exe`         |
| Windows ARM64      | windows | arm64  | `opencodereview-windows-arm64.exe`         |

**Artifact Naming and Validation Mappings**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_PLATFORMS["Supported Platforms Linux macOS Windows"]
        NL_TESTS["Naming and Integrity Tests"]
    end

    subgraph "Code_Entity_Space"
        REL_WFLOW[".github/workflows/release.yml build job matrix"]
        ASSET_TEST["internal/release/asset_naming_test.go"]
        BIN_OUT["opencodereview-<goos>-<goarch>"]
    end

    NL_PLATFORMS --> REL_WFLOW
    REL_WFLOW --> BIN_OUT
    BIN_OUT --> ASSET_TEST
```
Sources: [.github/workflows/release.yml:104-146](), [internal/release/asset_naming_test.go:1-190]()

---

### Documentation Website (`pages/`)

OCR's documentation and marketing site resides in the `pages/` directory as a React application bundled with webpack [.github/workflows/deploy-pages.yml:35-42](). It operates in an isolated Go module (`pages/go.mod`) to segregate Node.js dependencies from the core Go backend. 

Workflows validate static site generation, install script syntax, and deployment to GitHub Pages [.github/workflows/deploy-pages.yml:1-77](). For further details on routing, Markdown rendering, internationalization, and blog content integration, see **[Documentation Website (pages/)](#7.3)**.

Sources: [.github/workflows/deploy-pages.yml:1-77](), [.github/workflows/pages-ci.yml:1-83]()

---

This overview frames the key components and workflows behind OCR's build, release, and distribution systems. For deep dives into each area, please see the dedicated child pages:

- [Build System and CI Pipeline](#7.1)
- [NPM Distribution and Binary Wrapper](#7.2)
- [Documentation Website (pages/)](#7.3)

Sources:  
[Makefile:1-122](), [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-200](), [scripts/update.js:1-170](), [bin/ocr.js:1-78](), [.github/workflows/deploy-pages.yml:1-77](), [.github/workflows/pages-ci.yml:1-83](), [internal/release/asset_naming_test.go:1-190]()

---

