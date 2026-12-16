<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 10 Testing, Benchmarking, and CI · fetched 2026-11-19 -->

# Testing, Benchmarking, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [demo/playbooks/BENCHMARK_VS_ES.md](demo/playbooks/BENCHMARK_VS_ES.md)
- [demo/playbooks/BENCH_BATTLE_PLAN.md](demo/playbooks/BENCH_BATTLE_PLAN.md)
- [demo/playbooks/READ_SCORECARD_2026-07-09.md](demo/playbooks/READ_SCORECARD_2026-07-09.md)
- [demo/playbooks/SCORECARD.md](demo/playbooks/SCORECARD.md)
- [demo/playbooks/bench-matrix.mjs](demo/playbooks/bench-matrix.mjs)
- [demo/playbooks/bench-methodology.test.mjs](demo/playbooks/bench-methodology.test.mjs)
- [demo/playbooks/bench-vs-es.mjs](demo/playbooks/bench-vs-es.mjs)
- [demo/playbooks/bench.mjs](demo/playbooks/bench.mjs)
- [demo/usecases/doc-index/.gitignore](demo/usecases/doc-index/.gitignore)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



This page provides a high-level overview of XERJ's comprehensive testing strategy, including its Elasticsearch-compatible YAML conformance harness, detailed benchmarking methodology, and the continuous integration (CI) pipeline. These systems ensure the correctness, performance, and reliability of the codebase, acting as critical gates for all changes. For detailed information on each area, please refer to the linked child pages.

## ES-YAML Conformance Test Harness

XERJ maintains a strict conformance to the Elasticsearch REST API specification through a dedicated YAML test harness. The `es-yaml-runner` [engine/tests/es-compat-yaml/src/main.rs]() executes official Elasticsearch 8.13 REST-spec YAML test suites against a live XERJ server running on the ES-compat port (`:9200`). This runner parses YAML test files, which include optional `setup` blocks and named test cases with `do` (HTTP action) and assertion steps (`match`, `length`, `is_true`, `is_false`, `gte`, `lte`) [engine/tests/es-compat-yaml/src/main.rs:7-10]().

The conformance tests are a zero-failure gate in the CI pipeline, meaning any regression in compatibility will block merges. While the goal is full compatibility, certain cases are explicitly skipped due to architectural differences or unsupported features. The YAML test categories cover a wide range of Elasticsearch functionalities, including search, aggregations, vectors, bulk operations, indices, scroll, cluster management, security, reindex, CCR, and machine learning [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml](), [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml](), [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml](), [engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml]().

For details, see [ES-YAML Conformance Test Harness](#10.1).

Sources:
- [engine/tests/es-compat-yaml/src/main.rs]()
- [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml]()
- [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml]()
- [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml]()
- [engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml]()

## Benchmarking and Performance Scorecards

XERJ's performance is rigorously evaluated through a full-matrix head-to-head benchmark against Elasticsearch 8.13.4. The `bench-matrix.mjs` script [demo/playbooks/bench-matrix.mjs]() orchestrates this process, generating a `SCORECARD.md` [demo/playbooks/SCORECARD.md]() that details XERJ's performance across various dimensions. The benchmark uses an identical workload and corpus for both engines, running on the same machine in a single-node, security-off configuration [demo/playbooks/SCORECARD.md:3]().

The methodology emphasizes honesty and accuracy:
- **Read Latency Transport**: Latencies are measured using a lean, keep-alive HTTP client (Node core `http` + `http.Agent`) applied identically to both engines, revealing true server round-trip times by avoiding client-side overheads [demo/playbooks/SCORECARD.md:7]().
- **Uncached Execution**: All reads are performed with `request_cache=false` and `XERJ_DISABLE_QUERY_CACHE=1` to ensure every query is executed, not served from a cache [demo/playbooks/SCORECARD.md:9]().
- **Tie Band Definition**: Latency rows within a defined noise band (`|Δ| ≤ max(0.30ms, 20%)`) are scored as `TIE` [demo/playbooks/SCORECARD.md:9]().
- **Mixed Read-Under-Write (Iso-Load)**: A background open-loop writer offers a consistent load (e.g., 40,000 docs/s) to both engines, independent of their processing speed, to accurately assess performance under concurrent read/write conditions [demo/playbooks/SCORECARD.md:11](). A known lock-bound defect under mixed read-under-write is tracked separately and does not gate CI [demo/playbooks/SCORECARD.md:5]().

The `BENCHMARK_VS_ES.md` [demo/playbooks/BENCHMARK_VS_ES.md]() provides a continuous head-to-head comparison. The `harbor-3arm` multi-model benchmark is also used for comprehensive evaluation. The `grep-vs-retrieval-lucene` harness [benchmarks/grep-vs-retrieval-lucene/] measures the token efficiency of XERJ-indexed code retrieval against native `grep` across three arms.

For details, see [Benchmarking and Performance Scorecards](#10.2).

### Benchmark System Overview
```mermaid
graph TD
    A[Benchmark Runner "bench-matrix.mjs"] --> B{Workload Generation};
    B --> C[XERJ Server (:9200)];
    B --> D[Elasticsearch Server (:9201)];
    C -- "HTTP Requests (Node core http.Agent)" --> E[XERJ Performance Metrics];
    D -- "HTTP Requests (Node core http.Agent)" --> F[Elasticsearch Performance Metrics];
    E --> G[Performance Comparison];
    F --> G;
    G -- "Verdict: WIN/LOSE/TIE" --> H[SCORECARD.md];
    G -- "Verdict: WIN/LOSE/TIE" --> I[BENCHMARK_VS_ES.md];
    H -- "CI Gate" --> J[GitHub Actions CI];
    I -- "CI Gate" --> J;

    subgraph "Methodology"
        B -- "Iso-Load Writer" --> C;
        B -- "Iso-Load Writer" --> D;
        C -- "XERJ_DISABLE_QUERY_CACHE=1" --> E;
        D -- "request_cache=false" --> F;
    end
```
Sources:
- [demo/playbooks/SCORECARD.md]()
- [demo/playbooks/BENCHMARK_VS_ES.md]()
- [demo/playbooks/bench-matrix.mjs]()
- [demo/playbooks/bench-methodology.test.mjs]()
- [demo/playbooks/BENCH_BATTLE_PLAN.md]()
- [demo/playbooks/bench.mjs]()

## CI Pipeline and Documentation Integrity

The GitHub Actions CI workflow [.github/workflows/ci.yml]() is central to maintaining code quality and project integrity. It encompasses several critical checks:

- **CLA Gate**: Validates contributor license agreements, including checks for `Co-authored-by` trailers in commit messages [scripts/check_cla_coauthors.py]() and a narrow carve-out for field reports under `user-feedback/16-agent-field-reports/` [scripts/check_cla_coauthors.py:25-37](), [engine/crates/xerj-autoindex/src/feedback.rs:40-41]().
- **Reference-Coding Toolkit Tests**: Ensures the `xerj-code` toolkit's corpus manifests can be rebuilt offline, validating their shareable artifact status [tools/xerj-code/tests/test_xc_corpus.sh]().
- **Rust Build/Test Jobs**: Standard Rust `cargo build` and `cargo test` commands are executed, along with `rustfmt` and `clippy` checks [.github/workflows/ci.yml:127-132](). The `ci-test` profile [engine/Cargo.toml:142-147]() is used for `cargo test` to optimize compilation time while maintaining release-equivalent code semantics.
- **Fuzz Targets**: Critical input parsing paths, such as `query_dsl`, `date_math`, `painless`, and `sql`, are subjected to fuzz testing using `cargo-fuzz` [.github/workflows/ci.yml:171-174]().
- **Dependency Advisory Audit**: `cargo-audit` is used to check for known vulnerabilities in dependencies, failing the build if any are found [.github/workflows/ci.yml:146]().
- **Documentation Integrity Checks**:
    - **`landing-constants-guard.sh`**: Prevents drift in landing page constants by ensuring they agree with the newest release tag [.github/workflows/ci.yml:107]().
    - **`docs_capability_lists` drift-guard**: Scans generated HTML markers and performs phantom query type scanning and source pointer validation to prevent documentation from falling out of sync with code.
    - **`docs_do_not_promise_the_next_release`**: A test to ensure documentation accurately reflects the current release and avoids making promises about future features.

For details, see [CI Pipeline and Documentation Integrity](#10.3).

### CI Workflow Diagram
```mermaid
graph TD
    A[Push/Pull Request] --> B{CLA Gate};
    B -- "Signed/Exempt" --> C[Reference-Coding Toolkit Tests];
    C --> D[Rust Build & Test];
    D --> E[Fuzz Targets];
    D --> F[Dependency Audit];
    D --> G[Documentation Integrity Checks];
    E --> H[All Checks Pass];
    F --> H;
    G --> H;
    H -- "Success" --> I[Merge to Main];
    H -- "Failure" --> J[Block Merge];

    subgraph "CLA Gate Details"
        B -- "Validate .contributors" --> B1["Validate .contributors (jq)"];
        B -- "Co-author CLA Check" --> B2["scripts/test_cla_coauthors.py"];
        B -- "Field Report Carve-out" --> B3["scripts/check_cla_coauthors.py"];
    end

    subgraph "Documentation Integrity"
        G --> G1["Landing Constants Guard (.github/scripts/landing-constants-guard.sh)"];
        G --> G2["docs_capability_lists drift-guard"];
        G --> G3["docs_do_not_promise_the_next_release"];
    end
```
Sources:
- [.github/workflows/ci.yml]()
- [scripts/test_cla_coauthors.py]()
- [scripts/check_cla_coauthors.py]()
- [engine/crates/xerj-autoindex/src/feedback.rs]()
- [.github/workflows/cla-field-report-exempt.yml]()
- [engine/Cargo.toml:142-147]()

---

