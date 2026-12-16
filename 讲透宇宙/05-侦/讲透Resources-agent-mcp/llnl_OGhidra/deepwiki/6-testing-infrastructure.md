<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 6 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/__init__.py](tests/__init__.py)

</details>



The OGhidra testing infrastructure provides a multi-layered approach to verifying the integrity of the agentic loop, the stability of the Ghidra MCP connection, and the quality of LLM-generated analysis. The suite is divided between standard unit tests for core logic and specialized diagnostic utilities for analyzing performance and data quality.

### Overview of Testing Strategy

OGhidra's test suite ensures that the Python application can correctly orchestrate complex reverse engineering tasks. The infrastructure focuses on four primary areas:
1.  **Command Normalization**: Ensuring the `Bridge` correctly parses and executes `EXECUTE: tool_name(params)` patterns [tests/README.md:24-31]().
2.  **State Management**: Validating the `ContextBudget`, `ResultCache`, and session pruning logic.
3.  **Tool Reliability**: Verifying that all 27+ HTTP endpoints in the `GhidraMCPClient` function as expected against a live Ghidra instance [tests/README.md:19-23]().
4.  **Security Analysis**: Testing specialized detection algorithms for malware patterns and security checklists.

The testing environment utilizes synthetic code samples and generic memory addresses to ensure research safety [tests/README.md:5-14]().

### Testing Architecture and Entity Mapping

The following diagram maps the testing components to the core system entities they validate.

**Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Testing Suite"
        TT["test_tool_calls.py"]
        TB["test_bridge.py"]
        TS["test_session_compactor.py"]
        TC["test_coverage_tracker.py"]
    end

    subgraph "Core System (src/)"
        GMC["GhidraMCPClient"]
        BR["Bridge"]
        SMC["SessionCompactor"]
        CVT["CoverageTracker"]
    end

    TT -- "Validates Endpoints" --> GMC
    TB -- "Tests Agentic Loop" --> BR
    TS -- "Tests Memory Pruning" --> SMC
    TC -- "Tests Security Checklist" --> CVT

    style TT stroke-dasharray: 5 5
    style TB stroke-dasharray: 5 5
    style TS stroke-dasharray: 5 5
    style TC stroke-dasharray: 5 5
```
Sources: [tests/README.md:37-38](), [tests/README.md:24-31]()

### Test Execution Flow

The testing infrastructure assumes a live connection to Ghidra, as the suite no longer supports a mock mode for tool execution [tests/README.md:32-33]().

**Tool Validation Flow**
```mermaid
sequenceDiagram
    participant T as test_tool_calls.py
    participant C as CommandParser
    participant G as GhidraMCPClient
    participant H as Ghidra HTTP API

    T->>C: Submit EXECUTE string
    C->>C: Regex Extraction
    C->>G: Invoke Method (e.g., list_strings)
    G->>H: HTTP Request (e.g., /list_strings)
    H-->>G: JSON Response
    G-->>T: Validated Object
```
Sources: [tests/README.md:24-31](), [tests/README.md:17-23]()

---

### [Unit Tests](#6.1)
The unit test suite, located in the `tests/` directory, provides comprehensive coverage of the application's internal logic. This includes testing the `Bridge` class for command normalization and implied action detection, verifying memory access via `test_read_bytes.py`, and ensuring the `ExecutionGatekeeper` correctly triggers safety gates. It also covers session management components like the `LeadTracker` priority queue and the `SessionCompactor` for pruning conversation history.

For details on running the suite and specific test cases, see [Unit Tests](#6.1).

### [Diagnostic and Analysis Utilities](#6.2)
Beyond standard unit tests, OGhidra includes a suite of diagnostic tools for performance tuning and data validation. These utilities allow developers to analyze LLM interaction logs for token usage and timing (`analyze_logs.py`), evaluate embedding model quality through similarity sweeps (`embedding_similarity_sweep.py`), and validate complex reverse engineering tasks like function pointer table detection.

For details on using these diagnostic scripts, see [Diagnostic and Analysis Utilities](#6.2).

---
**Sources:**
- [tests/README.md:1-65]()
- [tests/__init__.py:1-4]()

---

