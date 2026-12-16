<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 7 Testing, Benchmarking and CI · fetched 2026-11-16 -->

# Testing, Benchmarking and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [BENCHMARK.md](BENCHMARK.md)

</details>



This page provides a high-level overview of AOTopsy's quality assurance infrastructure, encompassing testing, benchmarking, and continuous integration. It outlines the various mechanisms in place to ensure the correctness, accuracy, and reliability of the analysis pipeline. Detailed information on each aspect is provided in the linked child pages.

## 7.1. Test Corpus and Golden Data

AOTopsy relies on a comprehensive test corpus and golden data to validate its parsing, analysis, and decompilation outputs. This includes a collection of `libapp.so` binaries across various Dart versions and architectures, along with their corresponding expected outputs. The system uses these "golden records" to detect regressions and ensure consistent behavior. A "coverage census" tracks which parts of the codebase are exercised by the test data.

For details, see [Test Corpus and Golden Data](#7.1).

## 7.2. Benchmarks, Fuzzing and CI Workflows

To maintain high quality, AOTopsy employs benchmarking, fuzzing, and a robust Continuous Integration (CI) system. Benchmarks, such as the symbol table differential accuracy benchmark, measure the performance and correctness of key components. Fuzzing targets help discover unexpected inputs and edge cases. The CI workflows, implemented using GitHub Actions, automate linting, testing, race condition detection, and coverage checks, ensuring that every code change meets predefined quality gates.

For details, see [Benchmarks, Fuzzing and CI Workflows](#7.2).

### Symbol Table Differential Accuracy Benchmark

A key benchmark for AOTopsy is the "Name-Recovery Accuracy vs Ground Truth" benchmark, which compares AOTopsy's recovered function names against the `.symtab` section of unstripped Dart builds [BENCHMARK.md:1-3](). This benchmark provides a quantitative measure of how accurately AOTopsy can identify and name functions. The overall agreement across a large number of symbols is consistently high, with a defined gate floor to prevent regressions [BENCHMARK.md:7-8]().

#### Symbol Table Differential Benchmark Results

| Dart build | Arch | Agreement | Compared | Agree |
|------------|------|-----------|----------|-------|
| 2.13.0 | arm64 | 81.6% | 6863 | 5598 |
| 2.13.0 | x64 | 81.6% | 6861 | 5596 |
| ... | ... | ... | ... | ... |
| 3.13.0 | arm64 | 92.7% | 8347 | 7741 |
| 3.13.0 | x64 | 92.8% | 8345 | 7740 |

Sources: [BENCHMARK.md:10-55]()

#### Benchmark Methodology

The benchmark operates by comparing virtual addresses to match names from AOTopsy's output with those in the `.symtab` [BENCHMARK.md:59-61](). Crucially, "we don't know" outputs like `stub_`, `sub_`, or `SharedStub` markers are excluded from the accuracy calculation to ensure an "honest denominator" that doesn't reward guessing [BENCHMARK.md:62-64](). The benchmark can be reproduced locally using `make bench` [BENCHMARK.md:65-66]().

Sources: [BENCHMARK.md:57-68]()

### CI Workflow Overview

The CI pipeline is defined in `.github/workflows/ci.yml` [`.github/workflows/ci.yml:1-2]() and is triggered on pushes to `main` and `develop` branches, as well as on pull requests [`.github/workflows/ci.yml:4-7`](). It consists of several jobs:

*   **Lint**: Performs `gofmt` and `staticcheck` on Linux to ensure code formatting and static analysis compliance [`.github/workflows/ci.yml:27-52`]().
*   **Test**: Builds and runs unit tests across Linux, macOS, and Windows platforms [`.github/workflows/ci.yml:54-80`]().
*   **Race + Coverage**: Runs tests with race detection and calculates code coverage on Linux [`.github/workflows/ci.yml:82-125`]().

#### CI Workflow Diagram

```mermaid
graph TD
    A[Push/Pull Request] --> B{GitHub Actions Workflow};
    B -- Trigger --> C[Lint Job];
    C -- "runs-on: ubuntu-latest" --> C1[gofmt];
    C -- "runs-on: ubuntu-latest" --> C2[staticcheck];

    B -- Trigger --> D[Test Job];
    D -- "runs-on: ubuntu-latest" --> D1[Build];
    D -- "runs-on: ubuntu-latest" --> D2[Vet];
    D -- "runs-on: ubuntu-latest" --> D3[Test];
    D -- "runs-on: macos-latest" --> D4[Build];
    D -- "runs-on: macos-latest" --> D5[Vet];
    D -- "runs-on: macos-latest" --> D6[Test];
    D -- "runs-on: windows-latest" --> D7[Build];
    D -- "runs-on: windows-latest" --> D8[Vet];
    D -- "runs-on: windows-latest" --> D9[Test];

    B -- Trigger --> E[Race + Coverage Job];
    E -- "runs-on: ubuntu-latest" --> E1[Test (race + coverage)];
    E -- "runs-on: ubuntu-latest" --> E2[Coverage summary];
    E -- "runs-on: ubuntu-latest" --> E3[Coverage floor check];
    E -- "runs-on: ubuntu-latest" --> E4[Upload coverage artifact];

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style C2 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style E2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
```
Title: "AOTopsy CI Workflow"
Sources: [`.github/workflows/ci.yml:1-125`]()

#### Coverage Floor

The `race-coverage` job includes a coverage floor check [`.github/workflows/ci.yml:108-119`](). This is a critical quality gate, ensuring that code coverage does not drop below a specified threshold (currently `19.0%`) [`.github/workflows/ci.yml:110`](). This floor is set below the project's actual coverage when run without the non-redistributable sample corpus, focusing on the pure-unit test portion [`.github/workflows/ci.yml:99-102`]().

Sources: [`.github/workflows/ci.yml:91-125`]()

## 7.3. Methodology and Demos

This section outlines the analysis methodology employed by AOTopsy, emphasizing "honesty rules" that prevent speculative or guessed outputs. It also provides worked demo walkthroughs to illustrate the end-to-end analysis process and demonstrate how to interpret AOTopsy's outputs.

For details, see [Methodology and Demos](#7.3).

---

