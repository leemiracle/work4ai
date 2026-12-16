<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 15 Developer Tooling & Scripts · fetched 2026-11-16 -->

# Developer Tooling & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/pr-manager-lite.md](.claude/agents/pr-manager-lite.md)
- [.claude/agents/pr-manager.md](.claude/agents/pr-manager.md)
- [.claude/agents/pr-reviewer.md](.claude/agents/pr-reviewer.md)
- [crates/openhuman-core/src/config/schema/README.md](crates/openhuman-core/src/config/schema/README.md)
- [crates/openhuman-core/src/inference/local/README.md](crates/openhuman-core/src/inference/local/README.md)
- [crates/openhuman-core/src/inference/local/service/ollama_admin/mod.rs](crates/openhuman-core/src/inference/local/service/ollama_admin/mod.rs)
- [crates/openhuman-core/src/platform/update/README.md](crates/openhuman-core/src/platform/update/README.md)
- [crates/openhuman-core/src/security/pii/README.md](crates/openhuman-core/src/security/pii/README.md)
- [crates/openhuman-core/src/util/README.md](crates/openhuman-core/src/util/README.md)
- [docs/harness-comparison-2026-07-22.md](docs/harness-comparison-2026-07-22.md)
- [docs/library-benchmarking.md](docs/library-benchmarking.md)
- [docs/library-minimal-recipe.md](docs/library-minimal-recipe.md)
- [scripts/ci/product-features.sh](scripts/ci/product-features.sh)
- [scripts/ci/product-features.txt](scripts/ci/product-features.txt)
- [scripts/profile/README.md](scripts/profile/README.md)
- [scripts/profile/library-bench.sh](scripts/profile/library-bench.sh)
- [scripts/profile/library-cpu.sh](scripts/profile/library-cpu.sh)
- [scripts/profile/library-fleet.sh](scripts/profile/library-fleet.sh)

</details>



This section provides a high-level overview of the developer tooling and automation scripts housed primarily in the `scripts/` directory of OpenHuman. These tools support an AI-assisted code review and PR management workflow, performance benchmarking and profiling, debug utilities, and release and version management. This parent page introduces the main categories and links to more detailed child pages that cover each area comprehensively.

---

## AI Agent Configs & Code Review Workflow

OpenHuman facilitates an AI-augmented development process through specialized agents and scripts that manage and automate the pull request lifecycle. The key components include:

- **Agent Definitions:** Located in `.claude/agents/` (e.g., `pr-manager.md`, `pr-reviewer.md`), these define specialized AI agents that perform automated or semi-automated PR review tasks, such as triaging comments, applying fixes, running the quality suite, and pushing commits. These agents embody best practices and conventions enforced by the project (see `AGENTS.md` and `CLAUDE.md`).

- **Review & Shortcut Scripts:** The `scripts/shortcuts/review/` directory contains utility scripts like `sync.sh`, `review.sh`, `fix.sh`, `merge.sh`, and `coverage.sh` that interact with the GitHub CLI (`gh`), git, and local LLMs to implement the review workflow steps — syncing branches, generating reviews, applying fixes, and merging PRs while filtering AI co-author trailers.

- **Unified CLI Entrypoint:** `scripts/shortcuts/review/cli.sh` acts as a dispatcher for review-related commands, simplifying invocation and composition of these tools in developer workflows.

This AI-driven system streamlines code reviews, enforces repository standards, and integrates with contributor workflows to reduce manual overhead.

For detailed conventions, agent descriptions, and workflow usage, see [AI Agent Configs & Code Review Workflow](#15.1).

---

## Benchmarking, Profiling & Debug Scripts

Robust performance measurement and resource tracking are critical for OpenHuman, especially given its ambition to scale agents within limited hardware resources. The benchmark and profiling scripts support:

- **Library Benchmark Scenarios:** Using the `library-profile` and `rss-bench` binaries, scripts under `scripts/profile/` automate runs of standard scenarios (e.g., `agent-turn`, `subagents`, `workflow`, `memory-ingest`, `fleet`) that measure runtime RSS, durations, heap allocations, and CPU usage with tools like Samply and DHAT.

- **Fleet & Instance Sweeps:** Scripts perform both single-process multi-agent sweeps and many-process deployment cost analyses to estimate resource needs for embedding the core in production environments.

- **Regression Gates:** The `library-pool-gate.sh` script enforces efficiency benchmarks by asserting that runtime behavior matches expected resource sharing constraints.

- **Debug Utilities:** Additional tools provide bounded and filtered diagnostic logs and audits of agent context usage, assisting in root cause analysis and behavior tracing.

These scripts collectively ensure predictable performance and support continuous resource budgeting.

For full details on the benchmarking environment, scenario definitions, and debug toolkits, see [Benchmarking, Profiling & Debug Scripts](#15.2).

---

## Release & Version Management Scripts

The repository incorporates scripts that manage the software release lifecycle and version consistency, including:

- **Version Bumping & Sync Verification:** Automated checks ensure alignment of version numbers across Cargo manifests (`Cargo.toml`), `package.json`, and Tauri config files to prevent divergent builds.

- **Sidecar Staging & Release Asset Preparation:** Scripts orchestrate the staging of platform-specific binaries (e.g., macOS, Windows, Linux) alongside signing and notarization steps and generate updater manifests for seamless auto-updates.

- **Package Manager Publishing:** Utilities facilitate publishing to npm and updating Homebrew formulae and other distribution channels.

- **Module Pin & Submodule Monotonic Checks:** Guardrails verify that vendored submodules and module pins are monotonic and consistent, which supports reproducible builds.

- **Linting & Feature Forwarding:** Layout scripts enforce compliance with feature gating policies, ensuring the frontend shell and core Rust crates forward correct feature sets as defined in the product feature manifest.

Collectively, these scripts integrate tightly with CI/CD pipelines, enabling secure, consistent, and traceable releases.

For a deep dive into the release engineering scripts and processes, see [Release & Version Management Scripts](#15.3).

---

## High-Level Visualization of Developer Tooling Integration

```mermaid
graph LR
  NL["Natural Language Space (User Intent)"] -->|Invokes| Agents["AI Agents (.claude/agents)"]
  Agents -->|Control| Scripts["Review Scripts (scripts/shortcuts/review/)"]
  Scripts -->|Git Ops| GitHub["GitHub PR & Issue APIs"]
  Scripts -->|Runs| LocalEnv["Local Environment (git, gh CLI, local LLM)"]

  Scripts -->|Benchmark| Bench["Benchmark & Profiling Scripts (scripts/profile/)"]
  Bench --> Metrics["Performance Metrics & Logs"]

  Scripts -->|Release| Rel["Release & Version Management Scripts (scripts/release/, scripts/ci/)"]
  Rel --> BuildPipeline["Build, Sign, Publish Pipelines"]

  NL ---|Issues PR along with instructions| GitHub

  style Agents stroke-dasharray: 5 5
  style Bench stroke-dasharray: 5 5
  style Rel stroke-dasharray: 5 5
```

This diagram bridges the natural language actions developers take, such as reviewing or managing PRs, to the code entities that automate these workflows: AI agents defined in `.claude/agents/`, review shortcut scripts in `scripts/shortcuts/review/`, benchmarking scripts in `scripts/profile/`, and release management tooling in `scripts/ci/` and allied locations.

---

## Summary

The developer tooling and scripting ecosystem in OpenHuman tightly integrates AI-driven agents with traditional source control and CI/CD workflows. This integration optimizes development velocity, ensures code quality, tracks runtime performance systematically, and automates the release pipeline, providing a comprehensive and coherent developer experience.

For detailed technical documentation on each sub-area, please refer to the corresponding child pages:

- [AI Agent Configs & Code Review Workflow](#15.1)
- [Benchmarking, Profiling & Debug Scripts](#15.2)
- [Release & Version Management Scripts](#15.3)

---

**Sources:**  
[scripts/shortcuts/review/review.sh:1-72](),  
[scripts/shortcuts/review/README.md:1-20](),  
[scripts/shortcuts/review/cli.sh:1-40](),  
[.claude/agents/pr-manager.md:1-100](),  
[.claude/agents/pr-reviewer.md:1-141](),  
[scripts/profile/README.md:1-124](),  
[docs/library-minimal-recipe.md:1-126](),  
[docs/library-benchmarking.md:1-132](),  
[scripts/ci/product-features.txt:1-114]()

---

