<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 15 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)

</details>



This guide provides technical contributors with the necessary information to develop, build, and test the **TencentDB Agent Memory** project. The codebase is a monorepo containing the memory kernel, management UI, knowledge services, and proxy layers [CONTRIBUTING.md:16-32]().

## Development Workflow

The project leverages modern Node.js features to minimize development friction. Since Node.js 22.16+ natively supports TypeScript type stripping, the development cycle is significantly faster as the services can load source files directly without a heavy pre-compilation step during local iteration [CONTRIBUTING.md:38-40]().

### Local Development Loop
The recommended way to develop is to run the core infrastructure via Docker and then run the specific module you are modifying locally [CONTRIBUTING.md:44-57]().
1.  **Clone and Setup**: Clone the repository and install dependencies using `npm install` or `pnpm install` within the target module directory [CONTRIBUTING.md:49-57]().
2.  **Infrastructure**: Start the full stack using the global images script: `cd deploy/global-images && ./start-all.sh` [CONTRIBUTING.md:51-53]().
3.  **Module Iteration**: Work in the module source (e.g., `MemoryCore/`). Most modules support a `npm run dev` mode for standalone execution [CONTRIBUTING.md:56-57]().

### Code-to-System Mapping
The following diagram bridges the high-level service concepts to their specific directory implementations within the repository.

**Repository Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Kernel["Memory Kernel & Pipeline"]
        UI["Management Control Panel"]
        Knowledge["Wiki & CodeGraph"]
        Proxy["LLM Request Proxy"]
    end

    subgraph "Code Entity Space"
        Kernel --> Kernel_Dir["MemoryCore/"]
        UI --> UI_Dir["MemoryPanel/"]
        Knowledge --> Knowledge_Dir["MemoryKnowledge/"]
        Proxy --> Proxy_Dir["MemoryProxy/"]
        
        SDK["Client SDKs"] --> SDK_Dir["sdk/memory-core/"]
        Deploy["Deployment Scripts"] --> Deploy_Dir["deploy/"]
    end

    Kernel_Dir --> Core_Logic["MemoryCore/src/core/"]
    Kernel_Dir --> Gateway_Logic["MemoryCore/src/gateway/"]
```
**Sources:** [CONTRIBUTING.md:16-32]()

---

## Project Structure and Build

The repository is organized into distinct services that communicate via REST APIs.

*   **MemoryCore**: Contains the gateway and the 4-layer memory pipeline (L0-L3) [CONTRIBUTING.md:20]().
*   **MemoryHub**: A combined deployment of `MemoryPanel` (UI) and `MemoryKnowledge` (Wiki/CodeGraph) [CONTRIBUTING_CN.md:20]().
*   **Build Pipeline**: The project uses `pnpm` workspaces for dependency management and `tsdown`/`tsc` for bundling production artifacts.
*   **API Generation**: API clients are generated using `kubb.config.ts` to ensure type safety between services.

For details, see [Project Structure and Build](#15.1).

**Sources:** [CONTRIBUTING.md:16-32](), [CONTRIBUTING_CN.md:18-28]()

---

## Testing and CI

Quality assurance is enforced through automated GitHub Actions and specialized architectural guardrails.

*   **Test Suite**: Powered by `vitest`, covering unit tests for core logic and integration tests for adapters [CONTRIBUTING.md:66-70]().
*   **CI Pipeline**: Every Pull Request triggers a validation suite including dependency installation, package integrity checks, and architectural isolation guards.
*   **Isolation Guard**: A specific architectural guardrail prevents PRs from violating boundaries, such as unauthorized file system access in sensitive extraction layers.
*   **Size Guard**: Ensures the core package remains under 2048KB to maintain a lightweight footprint for sidecar deployments.

For details, see [Testing and CI](#15.2).

**Sources:** [CONTRIBUTING.md:66-70](), [CONTRIBUTING_CN.md:65-69]()

---

## Benchmarks and Capacity Probes

Performance is a critical aspect of the TencentDB Agent Memory project. Various benchmarking and capacity probing tools are available to measure and optimize the system's performance. These tools help in identifying bottlenecks, validating optimizations, and understanding the system's limits under different loads.

For details, see [Benchmarks and Capacity Probes](#15.3).

**Sources:** None

---

## Contribution Standards

Contributors must adhere to the following standards to ensure code quality and legal compliance:

### CI and Quality Entity Mapping
```mermaid
graph LR
    subgraph "CI Verification"
        Install["Install Deps"]
        Test["npm test"]
        Lint["Style Check"]
    end

    subgraph "Standards"
        CC["Conventional Commits"]
        DCO["DCO Sign-off"]
        PE8["PEP 8 (Python)"]
    end

    subgraph "Requirements"
        Node["Node.js >= 22"]
        Py["Python >= 3.9"]
    end

    Install --> Node
    Install --> Py
    Test --> CC
    Test --> DCO
```

### Commit and PR Guidelines
*   **DCO Requirement**: All commits must be signed off (`git commit -s`) to comply with the Developer Certificate of Origin [CONTRIBUTING.md:123-135]().
*   **Conventional Commits**: Commit messages must follow the `<type>(<scope>): <subject>` format (e.g., `feat(memory-core): add L1 batch insert`) [CONTRIBUTING.md:76-112]().
*   **Branching**: Cut feature branches off `master` or the current `develop_*` branch and submit PRs against the maintainer's designated target [CONTRIBUTING.md:60-74]().
*   **Self-test**: Contributors should complete the self-test checklist in the PR template, verifying changes locally and ensuring no regressions [.github/PULL_REQUEST_TEMPLATE.md:13-16]().

**Sources:** [CONTRIBUTING.md:60-135](), [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

---

