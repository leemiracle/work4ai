<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 8 Development and Contribution · fetched 2026-11-28 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [COMPILE_H100_L40.md](COMPILE_H100_L40.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/testing_guide.md](agents/testing_guide.md)
- [agents/worktree_guide.md](agents/worktree_guide.md)

</details>



This page serves as a high-level guide for developers contributing to the `bitsandbytes` library. It covers the core development workflow, quality assurance requirements, and provides links to detailed child pages for specific sub-topics such as compilation, CI/CD, testing, debugging, maintainer tooling, and benchmarking.

For detailed instructions on compiling the library from source for various backends, see [Building from Source](#8.1). For information about GitHub Actions workflows, see [CI/CD Pipeline](#8.2). For running test suites and understanding fixtures, see [Testing Framework](#8.3). For troubleshooting and the diagnostics CLI, see [Diagnostics and Debugging](#8.4). For maintainer workflows and LLM agent instructions, see [Agent Guides and Maintainer Tooling](#8.5). For performance benchmarks and usage examples, see [Benchmarking and Examples](#8.6).

## Development Workflow and Repository Standards

Development on `bitsandbytes` follows strict conventions to maintain code quality and stability. Contributors must use isolated Git worktrees for branch work, run the full pre-commit suite prior to submitting pull requests, and execute targeted tests rather than the entire test suite `[CLAUDE.md:1-43]`, `[agents/worktree_guide.md:1-16]()`.

```mermaid
graph TD
    A["MainCheckout"/.git] -->|"git worktree add"| B["WorktreeDirectory"~/git/bnb-fix-<NUMBER>]
    B --> C["WriteCode"/.py/.cu]
    C --> D["PreCommitSuite"/.pre-commit-config.yaml]
    D --> E["TargetedTests"/tests/]
    E --> F["PullRequest"/.github/workflows/]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
Diagram: Development workflow and quality gates linking developer commands to repository structures.

Sources: [CLAUDE.md:1-34](), [agents/worktree_guide.md:1-25]()

## Building from Source

Compiling `bitsandbytes` from source is required when working on native C++/CUDA/HIP/XPU code or targeting specific GPU architectures (such as NVIDIA H100 or L40). The build system uses CMake via `CMakeLists.txt` and supports configuring compute backends and target capabilities `[COMPILE_H100_L40.md:1-39]`.

For comprehensive instructions covering CPU, CUDA, ROCm, and XPU backends, see [Building from Source](#8.1).

Sources: [COMPILE_H100_L40.md:1-113](), [CMakeLists.txt:1-223]()

## CI/CD Pipeline

The `bitsandbytes` continuous integration pipeline utilizes GitHub Actions to automate building native binaries across multiple platforms and compute backends, running test suites, validating lint rules, and publishing packages `[.github/workflows/python-package.yml:1-412]`.

For details on the workflow jobs, build matrices, and wheel packaging steps, see [CI/CD Pipeline](#8.2).

Sources: [.github/workflows/python-package.yml:1-412]()

## Testing Framework

The test suite contains thousands of parametrized tests covering functional primitives, quantized modules, optimizers, and autograd functions `[agents/testing_guide.md:1-87]`. Tests should be run with optimal parallelization using `pytest-xdist` (`-n 4`) to balance CPU preparation and GPU execution `[agents/testing_guide.md:5-45]`.

For details on test organization, device helpers, fixtures, and known architecture-specific failures (such as Blackwell int8 restrictions), see [Testing Framework](#8.3).

```mermaid
graph TD
    A["PyTestRunner"/pytest] -->|"pytest -n 4"| B["WorkerPool" / xdist]
    B --> C["TestFunctional" / tests/test_functional.py]
    B --> D["TestGemv4Bit" / tests/test_gemv_4bit.py]
    C --> E["DeviceBackend" / BNB_TEST_DEVICE]
    D --> E
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Diagram: Test execution architecture showing pytest-xdist worker distribution across functional and GEMV test modules.

Sources: [agents/testing_guide.md:1-87]()

## Diagnostics and Debugging

Diagnosing runtime environment issues—such as missing CUDA libraries, version mismatches between PyTorch and the CUDA Toolkit, or incorrect dynamic library loading—is supported through the built-in diagnostics module.

For instructions on invoking the diagnostics CLI (`python -m bitsandbytes`) and resolving common setup problems, see [Diagnostics and Debugging](#8.4).

Sources: [bitsandbytes/cuda_setup/main.py]()

## Agent Guides and Maintainer Tooling

The repository includes a dedicated `agents/` directory containing maintainer guidelines, LLM agent instructions, architecture notes, pull request review checklists, dispatch guides, and GitHub issue management scripts `[CLAUDE.md:45-64]`, `[agents/worktree_guide.md:1-42]`.

For detailed documentation on maintainer tooling, dispatch workflows, and review processes, see [Agent Guides and Maintainer Tooling](#8.5).

Sources: [CLAUDE.md:45-64](), [agents/worktree_guide.md:1-41]()

## Benchmarking and Examples

To evaluate inference performance, matrix multiplication speeds, optimizer throughput, and XPU/CPU acceleration, the repository provides scripts under `benchmarking/` and usage demonstrations under `examples/`.

For instructions on running performance benchmarks and sample inference scripts, see [Benchmarking and Examples](#8.6).

Sources: [pyproject.toml:73-77]()

---

