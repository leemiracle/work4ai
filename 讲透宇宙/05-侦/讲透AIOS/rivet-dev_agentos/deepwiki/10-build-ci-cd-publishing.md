<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 10 Build, CI/CD & Publishing · fetched 2026-11-16 -->

# Build, CI/CD & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [docker/build/darwin.Dockerfile](docker/build/darwin.Dockerfile)
- [examples/vercel-eve/package.json](examples/vercel-eve/package.json)
- [package.json](package.json)
- [packages/agentos/src/inspector-tabs/lib/rivet.tsx](packages/agentos/src/inspector-tabs/lib/rivet.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/publish/src/lib/version.test.ts](scripts/publish/src/lib/version.test.ts)
- [scripts/publish/src/lib/version.ts](scripts/publish/src/lib/version.ts)
- [software/curl/native/c/overlay/lib/curl_setup.h](software/curl/native/c/overlay/lib/curl_setup.h)
- [software/curl/native/c/overlay/lib/vtls/vtls.c](software/curl/native/c/overlay/lib/vtls/vtls.c)
- [software/git/agentos-package.json](software/git/agentos-package.json)
- [software/wget/native/c/overlay/src/wasi_ssl.c](software/wget/native/c/overlay/src/wasi_ssl.c)
- [toolchain/Makefile](toolchain/Makefile)
- [toolchain/c/Makefile](toolchain/c/Makefile)
- [toolchain/c/scripts/build-curl-upstream.sh](toolchain/c/scripts/build-curl-upstream.sh)
- [toolchain/c/scripts/build-wget-upstream.sh](toolchain/c/scripts/build-wget-upstream.sh)

</details>



This section provides a high-level overview of the AgentOS build pipeline, the automated quality gates enforced by Continuous Integration (CI), and the orchestrated release process. The codebase utilizes a unified strategy for both Rust and TypeScript components, ensuring that sidecar binaries, WASM commands, and client libraries remain in sync across platforms.

## Build Pipeline & Task Runner

The AgentOS repository uses a combination of `turbo` for TypeScript monorepo orchestration and `make` for toolchain-level WASM compilation. The build process is divided into native sidecar compilation (Rust), userland command compilation (C/Rust to WASM), and package bundling (TypeScript).

The `pnpm-workspace.yaml` defines the monorepo structure, covering `packages/`, `software/`, and `examples/` [[pnpm-workspace.yaml:1-32]](). The build pipeline utilizes `turbo build` to manage dependencies between packages like `@rivet-dev/agentos-core` and the `@agentos-software/*` registry [[package.json:10-11]]().

### Build Entity Relationship

The following diagram illustrates how the build tools interact with the various code entities to produce the final artifacts, specifically bridging the host-side build process to the resulting VM components.

**Build Artifact Flow**
```mermaid
graph TD
    subgraph "Source Space"
        ["pnpm-workspace.yaml"]
        ["Cargo.toml"]
        ["toolchain/Makefile"]
    end

    subgraph "Process Space"
        ["turbo build"] --> ["@rivet-dev/agentos-core"]
        ["cargo build"] --> ["agentos-sidecar"]
        ["make -C toolchain"] --> ["WASM Commands"]
    end

    subgraph "Artifact Space"
        ["packages/core/dist"]
        ["target/release/agentos-sidecar"]
        ["packages/runtime-core/commands/*.wasm"]
    end

    ["turbo build"] --> ["packages/core/dist"]
    ["cargo build"] --> ["target/release/agentos-sidecar"]
    ["make -C toolchain"] --> ["packages/runtime-core/commands/*.wasm"]
```
Sources: [pnpm-workspace.yaml:1-25](), [package.json:10-11](), [toolchain/Makefile:72-74](), [.github/workflows/ci.yml:160-161]()

## CI Pipeline & Boundary Checks

The CI suite, defined in `.github/workflows/ci.yml`, enforces strict boundaries between subsystems. Because AgentOS relies on a "deny-by-default" security model and maintains complex cross-language compatibility, the build process includes several custom validation scripts.

Key CI responsibilities include:
*   **WASM Toolchain Validation**: Building a subset of core commands (coreutils) to verify the WASI toolchain and `wasi-libc` patches [[.github/workflows/ci.yml:104-131]](), [[toolchain/Makefile:77-84]]().
*   **Protocol Compatibility**: Running `check-agentos-client-protocol-compat.mjs` to ensure the Rust sidecar and TypeScript core agree on JSON-RPC schemas [[.github/workflows/ci.yml:71-72]]().
*   **Package Metadata**: Validating Rust package metadata and repository layout consistency [[.github/workflows/ci.yml:69-76]]().
*   **Cross-Platform Builds**: Using Docker-based cross-compilation for `linux-gnu` and `darwin` targets (x64 and arm64) [[.github/workflows/publish.yaml:104-158]](), [[docker/build/darwin.Dockerfile:10-14]]().

For a deep dive into the specific validation logic and linting rules, see **[CI Pipeline & Boundary Checks](#10.1)**.

Sources: [.github/workflows/ci.yml:1-131](), [package.json:16-19](), [toolchain/Makefile:77-85]()

## Release & Publishing

The release process is handled by a unified GitHub Action (`publish.yaml`) that coordinates the versioning of dozens of workspace packages.

*   **Version Management**: The `scripts/publish` package contains logic to rewrite `package.json` versions and resolve `workspace:*` protocols to literal versions during release [[scripts/publish/src/lib/version.ts:152-171]]().
*   **Artifact Mirroring**: Sidecar binaries are built for multiple platforms and uploaded to Cloudflare R2 for distribution [[.github/workflows/publish.yaml:21-23]]().
*   **Software Registry**: Software packages in `software/*` are versioned and published to npm, often requiring their WASM binaries to be pre-staged by the toolchain [[scripts/publish/src/lib/version.ts:128-150]](), [[.github/workflows/publish.yaml:53-80]]().

### Release Coordination

The following diagram maps the release triggers to the code entities responsible for versioning and distribution.

**Release Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language / UI"
        "workflow_dispatch (version)"
        "latest tag (boolean)"
    end

    subgraph "Code Entity Space"
        ["scripts/publish/src/ci/bin.ts"]
        ["scripts/publish/src/lib/version.ts"]
        ["publish.yaml"]
    end

    "workflow_dispatch (version)" --> ["publish.yaml"]
    ["publish.yaml"] -- "context-output" --> ["scripts/publish/src/ci/bin.ts"]
    ["scripts/publish/src/ci/bin.ts"] -- "bump-versions" --> ["scripts/publish/src/lib/version.ts"]
    ["scripts/publish/src/lib/version.ts"] -- "updates" --> ["package.json"]
```
Sources: [.github/workflows/publish.yaml:1-52](), [scripts/publish/src/lib/version.ts:1-18]()

For details on version resolution, R2 artifact mirroring, and the branch strategy, see **[Release & Publishing](#10.2)**.

Sources: [.github/workflows/publish.yaml:1-100](), [scripts/publish/src/lib/version.ts:152-185]()

---

