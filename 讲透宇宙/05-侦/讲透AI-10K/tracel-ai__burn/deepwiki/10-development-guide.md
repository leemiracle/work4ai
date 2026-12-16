<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend-ops.instructions.md](.github/instructions/backend-ops.instructions.md)
- [.github/instructions/design.instructions.md](.github/instructions/design.instructions.md)
- [.github/instructions/tests.instructions.md](.github/instructions/tests.instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [contributor-book/src/getting-started/setting-up-the-environment.md](contributor-book/src/getting-started/setting-up-the-environment.md)
- [contributor-book/src/project-architecture/backend.md](contributor-book/src/project-architecture/backend.md)

</details>



This page provides a high-level overview of the tooling, workflows, and conventions used by developers and contributors working on the Burn deep learning framework. It covers the `cargo xtask` build tool [.cargo/config.toml:1-3](), automated CI/CD pipelines, contributor guidelines [CONTRIBUTING.md:1-124](), and the backend test suite [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33]().

- For pipeline specifications, test sharding, and publishing rules, see [CI/CD Workflows](#10.1)
- For the full local task runner reference and context-aware building, see [xtask Build Tool](#10.2)
- For PR checklists, change ownership, and contribution standards, see [Contributing Guide](#10.3)
- For shared test structure, parameterization, and benchmarking integration, see [Backend Test Suite](#10.4)
- For details on performance analysis and reporting, see [Profiling and Instrumentation](#10.5)

---

## Repository Tooling and Automation Overview

Burn employs a custom task runner implemented via `cargo xtask` to streamline local development workflows, code quality audits, and test execution [.cargo/config.toml:1-3](). This approach centralizes common tasks such as formatting checks, typo detection, dependency auditing, linting with Clippy, no-std compilation validations, and backend tests. For convenience, the alias `cargo run-checks` is provided, invoking these validations in a standard manner, with backend selection possible through command arguments [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]().

**Diagram: Development Task Automation Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TaskValidation["PrePRValidation"]
        TaskTest["ShardTesting"]
    end

    subgraph "CodeEntitySpace"
        xtask_alias[".cargo/config.toml::alias.run-checks"]
        validate_cmd["xtask::validate"]
        test_suite["crates/burn-backend-tests"]
    end

    TaskValidation --> xtask_alias
    xtask_alias --> validate_cmd
    TaskTest --> test_suite
```
Sources: [.cargo/config.toml:1-3](), [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]()

---

## 10.1. CI/CD Workflows

The Burn project integrates continuous integration and deployment workflows via GitHub Actions. This system manages multiple platforms, including GPU runners on Google Cloud Platform [.github/workflows/test-gpu.yml:24-28](), and implements test matrix sharding across various backends and environment configurations [.github/workflows/test.yml:122-140](). The workflows incorporate quality gates like sanitizers [.github/workflows/vulnerabilities.yml:45-131](), valgrind [.github/workflows/valgrind.yml:12-22](), cargo-careful [.github/workflows/vulnerabilities.yml:18-44](), cargo-udeps [.github/workflows/dependencies.yml:46-55](), dependency audits [.github/workflows/dependencies.yml:30-34](), and semantic version verification to maintain code quality and compliance. Publishing is coordinated with careful crate ordering based on topological dependency graphs [.github/workflows/publish.yml:16-201]().

For comprehensive implementation details about the workflows, test matrix, auditing, and publishing process, please consult [CI/CD Workflows](#10.1).

Sources: [.github/workflows/test.yml:122-140](), [.github/workflows/publish.yml:16-201](), [.github/workflows/vulnerabilities.yml:18-131](), [.github/workflows/valgrind.yml:12-22](), [.github/workflows/test-gpu.yml:24-28](), [.github/workflows/dependencies.yml:30-55]()

---

## 10.2. xtask Build Tool

Burn leverages the `xtask` build automation tool offering a rich suite of commands to simplify developer workflows. This includes building, testing, code validation, documentation generation, and coverage reporting [contributor-book/src/getting-started/setting-up-the-environment.md:16-33](). It also supports context-sensitive operations, such as targeting std or no-std environments, and lets developers select backend devices dynamically via the `BURN_DEVICE` environment variable. The `cargo run-checks` alias invokes xtask commands for local validation, integrating seamlessly with CI [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]().

**Diagram: Build Tool Execution Space**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LocalChecks["LocalValidation"]
        TaskAlias["XtaskAliasResolution"]
        BookBuilding["DocumentationBuilding"]
    end

    subgraph "CodeEntitySpace"
        cfg_toml[".cargo/config.toml::alias.xtask"]
        xtask_bin["xtask"]
        xtask_books_cmd["xtask::books"]
    end

    LocalChecks --> cfg_toml
    cfg_toml --> xtask_bin
    BookBuilding --> xtask_books_cmd
```
Sources: [.cargo/config.toml:1-3](), [contributor-book/src/getting-started/setting-up-the-environment.md:16-33](), [contributor-book/src/getting-started/setting-up-the-environment.md:57-60]()

For an exhaustive command reference and usage scenarios, see [xtask Build Tool](#10.2).

---

## 10.3. Contributing Guide

Contributions to Burn are governed by explicit quality standards and best practices [CONTRIBUTING.md:98-105](). Contributors must comply with idiomatic Rust guidelines, maintain clear and thorough documentation [CONTRIBUTING.md:106-107](), and assume complete intellectual ownership of their code, including AI-assisted contributions [CONTRIBUTING.md:36-69](). The contributor documentation emphasizes small, focused PRs with comprehensive descriptions and testing [CONTRIBUTING.md:23-28](). Useful resources include the pull request template [.github/pull_request_template.md:1-33](), and editor configuration recommendations [contributor-book/src/getting-started/configuring-your-editor.md:1-36](). Common development pitfalls such as floating-point precision sensitivities are documented in the frequently encountered issues section [contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md:1-19]().

For detailed contribution process, ownership philosophy, and guidelines on adding new operations, refer to [Contributing Guide](#10.3).

Sources: [CONTRIBUTING.md:23-107](), [.github/pull_request_template.md:1-33](), [contributor-book/src/getting-started/configuring-your-editor.md:1-36](), [contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md:1-19]()

---

## 10.4. Backend Test Suite

The backend test suite located in the `burn-backend-tests` crate provides a comprehensive, shared testing infrastructure for validating tensor operations, automatic differentiation, kernel fusion, and quantization functionality across all supported backends. It utilizes parameterized tests to execute consistent validations and capture regressions, such as those involving transactions in tensor operations [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33](). The suite is also integrated with benchmarking tools to assess performance characteristics. The `AGENTS.md` file provides guidance on how to trace public API calls through bridge and dispatch layers to the backend implementation, considering autodiff, IR, fusion, and router paths [AGENTS.md:34-41]().

**Diagram: Backend Test Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TensorOps["TensorOperationsTesting"]
        Regression["TransactionAndOpRegression"]
        BackendTracing["BackendOperationTracing"]
    end

    subgraph "CodeEntitySpace"
        transaction_test["crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs"]
        agents_md["AGENTS.md"]
    end

    TensorOps --> transaction_test
    Regression --> transaction_test
    BackendTracing --> agents_md
```
Sources: [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33](), [AGENTS.md:34-41]()

For additional details on test parameterization, benchmarks, and how to add new operation tests, see [Backend Test Suite](#10.4).

---

## 10.5. Profiling and Instrumentation

Burn provides a dedicated set of crates for profiling and instrumentation: `burn-instrument`, `burn-instrument-macros`, and `burn-instrument-report`. The `#[compute]` attribute allows developers to annotate code sections for performance measurement, enabling the collection of device-time metrics by model component [burn-book/src/changelog.md:9-11](). Observers, component trees, and fusion attribution are used to analyze performance, including peak/roofline analysis. These tools facilitate the generation of performance reports, which can be analyzed without a runtime, and include the measured cost of kernel launches [burn-book/src/changelog.md:11-13](). Enabling Burn's `instrument` feature allows profiling built-in layers without explicit annotations [burn-book/src/changelog.md:13-14]().

For detailed information on using these tools, including the `#[compute]` attribute, observers, and generating performance reports, refer to [Profiling and Instrumentation](#10.5).

Sources: [burn-book/src/changelog.md:9-14]()

---

