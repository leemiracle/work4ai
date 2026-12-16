<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 8 Build, CI and Contributing · fetched 2026-11-19 -->

# Build, CI and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lua/avante/rag_service.lua](lua/avante/rag_service.lua)
- [release-please-config.json](release-please-config.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the build tooling, CI/CD pipelines, automated testing, linting infrastructure, and contribution workflows used in `avante.nvim`. Development relies on a combination of GNU Make targets, Cargo workspaces for Rust native modules, Python environments for the RAG service, and GitHub Actions for continuous integration.

For granular technical documentation, see the respective child pages:
- [Build System and Packaging](#8.1)
- [CI Workflows and Release Process](#8.2)
- [Testing and Linting](#8.3)

Sources: [`Makefile` [Makefile:1-177]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:1-102]()]

---

## 8.1 Build System and Packaging

The build system compiles native Rust FFI libraries (such as tokenizers, templates, repo-map parsers, and HTML-to-Markdown converters) and packages them alongside the Lua runtime. Core entry points include the root `Makefile`, platform-specific build scripts, and Nix configurations.

For complete details on Makefile targets, cross-compilation, Nix flakes, and LuaRocks specifications, see [Build System and Packaging](#8.1).

```mermaid
graph TD
    "Makefile" -->|"make all / targets"| "CargoBuild"
    subgraph Code Entity Space
        "CargoBuild"["cargo build --release -p avante-*"] -->|"Copies library"| "LuaRuntime"["lua/avante_*.so"]
        "NixFlake"["flake.nix / ragService"] -->|"Builds service"| "RagExecutable"["avante-rag-service"]
    end
```

Sources: [`Makefile` [Makefile:30-75]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:7-18]()]

---

## 8.2 CI Workflows and Release Process

Continuous integration workflows on GitHub Actions ensure code quality by executing automated test suites, lint checks, Nix builds, and pre-commit hooks across multiple operating systems. Releases are automated using Release Please, which tracks conventional commits to bump versions across the Lua package, Rust crates, and manifest files.

For details on workflow definitions, action pinning via `ratchet`, and release automation, see [CI Workflows and Release Process](#8.2).

```mermaid
graph TD
    "ConventionalCommits" -->|"Merge to main"| "ReleasePlease"
    subgraph Code Entity Space
        "ReleasePlease"["release-please-config.json"] -->|"Updates version"| "VersionFile"["lua/avante/version.lua"]
        "ReleasePlease" -->|"Updates workspace"| "CargoToml"["Cargo.toml"]
        "GitHubActions" -->|"Triggers workflows"| "CIJobs"["rust.yaml / tests"]
    end
```

Sources: [`CONTRIBUTING.md` [CONTRIBUTING.md:89-102]()], [`release-please-config.json` [release-please-config.json:1-27]()]

---

## 8.3 Testing and Linting

Testing utilizes the `busted`/`nlua` test harness located in the `tests/` directory. Code style, formatting, and type safety are maintained through tools like `luacheck`, `stylua`, `cargo clippy`, `cargo fmt`, and Python typecheck scripts. Developers can run the complete verification suite locally using standard Makefile commands.

For details on test spec organization, linter configurations, and execution commands, see [Testing and Linting](#8.3).

```mermaid
graph TD
    "DeveloperCommand" -->|"make lint"| "LintSuite"
    subgraph Code Entity Space
        "LintSuite"["luacheck & stylua & clippy"] -->|"Validates"| "LuaAndRustFiles"["lua/ and src/"]
        "TestHarness"["make luatest"] -->|"Executes"| "BustedSpecs"["tests/"]
    end
```

Sources: [`Makefile` [Makefile:109-154]()], [`CONTRIBUTING.md` [CONTRIBUTING.md:77-88]()]

---

