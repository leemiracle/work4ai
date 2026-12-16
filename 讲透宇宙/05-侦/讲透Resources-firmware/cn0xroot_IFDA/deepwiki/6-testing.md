<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 6 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The IFDA test suite provides validation for both the Python-based analysis engine and the Go-based orchestration service. The suite is designed to ensure accuracy in vulnerability detection across multiple CPU architectures and reliability in the service's data persistence and job management layers.

### Test Architecture Overview

The testing environment uses a fixture-driven approach to simulate various firmware scenarios. This includes compiling "seeded" vulnerable binaries on-the-fly to verify that the analysis pipeline can correctly identify security flaws like command injection and buffer overflows.

#### Testing Components
| Component | Primary Files | Focus |
| :--- | :--- | :--- |
| **Python Core** | `tests/test_core.py`, `tests/conftest.py` | RE accuracy, Taint analysis, CVE correlation, Multi-arch support. |
| **Go Service** | `service/reportdb_test.go`, `service/api_test.go` | Persistence, API integrity, Job lifecycle, Triage state. |

### Environment & Opt-in Flags

To maintain high execution speed during development, certain heavy external integrations are disabled by default. The suite uses environment variables to control these behaviors [tests/conftest.py:11-12]().

*   `IFDA_DISABLE_CVE_BIN_TOOL`: Set to `1` by default to avoid shelling out to the heavy `cve-bin-tool` database during every test run [tests/conftest.py:12-13]().
*   `IFDA_CVE_BIN_TOOL_TEST`: Opt-in flag to enable live CVE scanning tests [tests/conftest.py:11-11]().
*   `IFDA_GHIDRA_TEST`: Opt-in flag for tests requiring a functional Ghidra installation.

### Cross-Architecture Verification

IFDA supports multiple architectures (x86_64, MIPS, ARM, AArch64). The test suite verifies this by attempting to locate cross-compilers on the host system to build architecture-specific test fixtures [tests/test_core.py:154-158]().

#### Analysis Validation Flow
The following diagram illustrates how a seeded C source is transformed into a test binary and validated by the core `analyze` function.

**Test Binary Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Vulnerable Code"
        "Security Finding"
    end

    subgraph "Code Entity Space"
        SEED_C["SEED_C (C source)"]
        CC["gcc / cross-compiler"]
        BIN["seeded_binary (ELF)"]
        PIPE["analyze()"]
        REP["AnalysisReport"]
    end

    SEED_C -->|"subprocess.run"| CC
    CC --> BIN
    BIN -->|"ifda.pipeline.analyze"| PIPE
    PIPE --> REP
    REP -->|"assert"| FINDING["Finding (command_injection)"]
```
Sources: [tests/test_core.py:23-49](), [tests/test_core.py:52-66]()

---

### Python Core Tests
The Python tests focus on the `ifda.pipeline` and individual vulnerability modules. They verify that the engine can resolve function calls precisely on non-x86 architectures without falling back to simple import-presence checks [tests/test_core.py:168-171]().

**Key Validations:**
*   **Intra-binary Taint:** Tracking `getenv` sources to `system` sinks within a single ELF [tests/test_core.py:60-66]().
*   **Cross-binary Taint:** Tracking data flow from a CGI binary into a shared library (`.so`) [tests/test_core.py:139-150]().
*   **Mitigation Detection:** Correct identification of NX, Stack Canaries, and PIE [tests/test_core.py:69-76]().

For details, see [Python Core Tests](#6.1).

---

### Go Service Tests
The Go tests ensure that the `ifda-service` correctly manages the analysis lifecycle and persists results in the SQLite `ReportDB`.

**Key Validations:**
*   **ReportDB Ingestion:** Ensuring findings are correctly de-duplicated and aggregated during the `Ingest()` phase.
*   **Triage Persistence:** Verifying that triage decisions (e.g., marking a finding as "False Positive") survive across subsequent scans of the same firmware.
*   **Job Lifecycle:** Testing the transition of jobs through `queued`, `running`, and `completed` states.

**Service Entity Relationship**
```mermaid
graph LR
    subgraph "Code Entity Space"
        API["api_test.go"]
        J["job_test.go"]
        RDB["reportdb_test.go"]
        SQL["SQLite (report.db)"]
        PY["ifda (Python Subprocess)"]
    end

    API -->|"HTTP Request"| J
    J -->|"exec.Command"| PY
    PY -->|"JSON Output"| RDB
    RDB -->|"SQL INSERT"| SQL
```
Sources: [service/api_test.go](), [service/job_test.go](), [service/reportdb_test.go]()

For details, see [Go Service Tests](#6.2).

---

