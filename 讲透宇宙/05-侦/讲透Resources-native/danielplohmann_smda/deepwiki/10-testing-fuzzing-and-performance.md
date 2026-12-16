<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 10 Testing, Fuzzing, and Performance · fetched 2026-11-16 -->

# Testing, Fuzzing, and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/perf_benchmark.yml](.github/workflows/perf_benchmark.yml)
- [.github/workflows/profile.yml](.github/workflows/profile.yml)

</details>



SMDA maintains a comprehensive quality assurance infrastructure designed to ensure disassembly correctness, prevent regressions in performance, and proactively discover edge-case crashes through fuzzing. The infrastructure is integrated into the CI/CD pipeline, gating pull requests based on both functional correctness and performance stability.

### QA Infrastructure Overview

The QA system bridges the gap between static unit tests and dynamic analysis of real-world malware samples across multiple CI workflows (`ci.yml`, `perf_benchmark.yml`, and `fuzzing.yml`).

High-Level QA Architecture
```mermaid
graph TD
    subgraph "Quality Assurance Infrastructure"
        TEST["pytest"]
        FUZZ["atheris / libFuzzer"]
        PERF["run_perf_check.py"]
    end

    subgraph "CI Workflow Files"
        CI_TEST[".github/workflows/ci.yml"]
        CI_PERF[".github/workflows/perf_benchmark.yml"]
        CI_FUZZ[".github/workflows/fuzzing.yml"]
    end

    TEST --> CI_TEST
    FUZZ --> CI_FUZZ
    PERF --> CI_PERF

    subgraph "Data Sources and Fixtures"
        FIX["EncryptedFixtures"]
        CORP["FuzzCorpus"]
        MALP["MalpediaSamples"]
    end

    FIX --> TEST
    CORP --> FUZZ
    MALP --> PERF
```
Sources: [.github/workflows/ci.yml:1-195](), [.github/workflows/perf_benchmark.yml:1-156](), [.github/workflows/fuzzing.yml:1-185]()

---

### Test Suite

The SMDA test suite is built on `pytest` and organized to handle both lightweight unit tests and heavy integration tests using a real-world fixture corpus. To comply with security policies and avoid hosting plaintext malware, fixtures are stored as XOR-encrypted blobs (`tests/*_xored`). Tests are categorized by markers, such as `slow` for integration tests that process full binary fixtures.

Key integration tests validate the entire disassembly pipeline from buffer loading to CFG recovery across various architecture modules. Correctness is continuously validated via `.github/workflows/ci.yml` across multiple operating systems and Python versions. The `tests/testFuzzRegressions.py` module also plays a crucial role by smoke-testing fuzz target bodies and replaying pinned crash reproducers, ensuring that API changes do not silently break fuzzing capabilities [tests/testFuzzRegressions.py:1-13]().

For details, see [Test Suite](#10.1).

Sources: [.github/workflows/ci.yml:68-172](), [tests/fuzz_regressions/README.md:1-20](), [tests/testFuzzRegressions.py:1-13]()

---

### Fuzzing Infrastructure

SMDA employs an automated fuzzing framework using `atheris` and libFuzzer (`fuzzing.yml`) to identify crashes, hangs, and memory exhaustion issues across loaders and architecture backends. Fuzzing entry points execute target bodies defined in `fuzzing/targets.py` for loaders, formats, disassembler buffers, reports, and synthesis modules [fuzzing/README.md:22-31]().

Seeds are initialized via `fuzzing/generate_seeds.py` from committed test fixtures and magic bytes [fuzzing/generate_seeds.py:1-140](). The `fuzzing/smda.dict` file provides libFuzzer with a dictionary of common binary format elements like magic numbers and section names to guide mutations [fuzzing/smda.dict:1-79](). Crash artifacts are reduced using `fuzzing/minimize.py` and `fuzzing/prune_corpus.py` to keep the corpus manageable and ensure efficient regression testing [fuzzing/minimize.py:1-81](), [fuzzing/prune_corpus.py:1-54](). Found crashes are triaged and moved into regression directories (`tests/fuzz_regressions/`) to serve as permanent regression tests [tests/fuzz_regressions/README.md:1-20]().

For details, see [Fuzzing Infrastructure](#10.2).

Sources: [.github/workflows/fuzzing.yml:1-185](), [fuzzing/generate_seeds.py:1-140](), [fuzzing/targets.py:1-254](), [fuzzing/prune_corpus.py:1-54](), [fuzzing/README.md:1-86](), [fuzzing/smda.dict:1-79](), [tests/fuzz_regressions/README.md:1-20]()

---

### Performance Benchmarking and Profiling

Performance is a core design goal for SMDA, particularly for large-scale batch processing. The project uses a multi-tiered approach to monitor and optimize execution time and memory usage. The CI performance gate (`perf_benchmark.yml`) runs counterbalanced benchmarking scripts (`run_perf_check.py`, `compare_perf.py`) to compare base and pull request code against standard fixtures and the Malpedia corpus [.github/workflows/perf_benchmark.yml:1-156]().

On-demand profiling workflows (`profile.yml`) leverage specialized profiling scripts (`profiling/profile_smda.py`) with `cProfile`, `memray`, and `py-spy` for deep CPU and memory analysis [.github/workflows/profile.yml:1-149](). These workflows are triggered manually or by specific PR labels, generating detailed artifacts like flamegraphs.

For details, see [Performance Benchmarking and Profiling](#10.3).

QA Code Entity Map
```mermaid
graph LR
    subgraph "Code Entity Space"
        PYTEST["pytest"]
        ATHERIS["atheris"]
        MEMRAY["memray"]
        PYSPY["py_spy"]
    end

    subgraph "SMDA Tooling Modules"
        PROF_SMDA["profiling.profile_smda"]
        RUN_PERF_CHECK["scripts.run_perf_check.py"]
        COMPARE_PERF["scripts.compare_perf.py"]
        HARNESS["fuzzing.harness.py"]
    end

    PYTEST --- RUN_PERF_CHECK
    ATHERIS --- HARNESS
    MEMRAY --- PROF_SMDA
    PYSPY --- PROF_SMDA
    RUN_PERF_CHECK --- COMPARE_PERF
```
Sources: [.github/workflows/perf_benchmark.yml:1-156](), [.github/workflows/profile.yml:1-149]()

---

### Sibling-Pair Checks

To maintain consistency across similar components (such as different file loaders or instruction escapers), the CI includes an advisory `sibling_check.py` script. This script warns developers if they modify one member of a defined sibling group without applying similar logic to its counterparts across backend and utility modules [.github/workflows/ci.yml:104-109]().

Sources: [.github/workflows/ci.yml:104-109]()

---

