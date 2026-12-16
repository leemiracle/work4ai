<!-- source: DeepWiki mcp.deepwiki.com · repo elementalsouls/Claude-BugHunter · page 4 The cbh CLI Runner · fetched 2026-12-01 -->

# The cbh CLI Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cbh-cli.md](docs/cbh-cli.md)
- [scripts/cbh.py](scripts/cbh.py)

</details>



The `cbh` CLI is a Python-based, terminal-native deterministic runner for the Claude-BugHunter bundle. While the [Slash Commands Reference](#3) in Claude Code are the primary interface for LLM-driven hunting, `cbh` serves as a non-LLM alternative designed for automation, CI/CD integration, bulk reconnaissance, and reproducible lab verification [docs/cbh-cli.md:1-18](). It bridges the repository's curated skill content into a real-world execution environment without requiring an active LLM session [scripts/cbh.py:1-26]().

### Core Purpose and Design
The CLI is built using the Python standard library to ensure portability, with optional dependencies like `subfinder` for enhanced reconnaissance [scripts/cbh.py:19-26](). It operates on a deterministic execution model, meaning it produces identical outputs and consistent exit codes for the same inputs, making it suitable for scripted security pipelines [docs/cbh-cli.md:7-18]().

### CLI-to-Code Mapping
The following diagram illustrates how the `cbh` CLI subcommands map to specific logic within the `scripts/cbh.py` entry point and interact with the repository's data structures.

**cbh CLI Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI Commands)"
        CMD["cbh CLI"]
        RECON["cbh recon"]
        CLASS["cbh classify"]
        TRIAGE["cbh triage"]
        REPORT["cbh report"]
    end

    subgraph "Code Entity Space (scripts/cbh.py)"
        MAIN["main() Entry Point"]
        R_FUNC["recon_subdomains_via_crtsh()"]
        C_FUNC["classify_url()"]
        T_FUNC["run_triage_gate()"]
        REP_FUNC["generate_report()"]
        
        PATTERN_TABLE["URL_PATTERN_TO_SKILLS"]
        GATE_LOGIC["7-Question Gate Logic"]
    end

    CMD --> MAIN
    RECON --> R_FUNC
    CLASS --> C_FUNC
    TRIAGE --> T_FUNC
    REPORT --> REP_FUNC

    C_FUNC --> PATTERN_TABLE
    T_FUNC --> GATE_LOGIC
```
**Sources:** [scripts/cbh.py:1-40](), [scripts/cbh.py:155-160](), [docs/cbh-cli.md:108-150]()

---

## Operating Modes

The CLI supports two primary HTTP routing modes to accommodate different testing environments [docs/cbh-cli.md:21-28]():

1.  **Curl-only (Default):** Uses Python `urllib` for direct HTTP requests. This is the fastest mode for bulk recon and requires no external tools [docs/cbh-cli.md:48-55]().
2.  **Burp Suite Integration:** By using the `--burp` flag or setting the `CBH_BURP_PROXY` environment variable, all traffic is routed through Burp Suite (typically `127.0.0.1:8080`) [scripts/cbh.py:87-113](). This allows for manual inspection of every request/response in the Burp Proxy history [docs/cbh-cli.md:57-76]().

| Feature | Curl-only | Burp Proxy |
| :--- | :--- | :--- |
| **Dependency** | None (Python 3.9+) | Burp Suite Pro/Community |
| **Speed** | High (Direct) | Moderate (Proxy Overhead) |
| **Audit Trail** | CLI Output Only | Full HTTP History in Burp |
| **Replay** | Manual | One-click to Repeater/Intruder |

**Sources:** [scripts/cbh.py:87-113](), [docs/cbh-cli.md:92-102]()

---

## Subcommand Overview

The `cbh` utility is composed of four primary subcommands that mirror the engagement lifecycle.

### 1. Reconnaissance and Classification
These commands handle the initial discovery and attack surface mapping.
*   **`cbh recon <target>`**: Performs passive subdomain enumeration using `crt.sh` and `subfinder`, resolves DNS via `socket.getaddrinfo`, and probes for live HTTP services [scripts/cbh.py:155-195]().
*   **`cbh classify <url>`**: Uses a high-confidence regex table (`URL_PATTERN_TO_SKILLS`) to map URLs to specific `hunt-*` skills and ranks potential attack candidates from disclosed reports [scripts/cbh.py:10-12]().

For implementation details on the recon pipeline and the regex matching engine, see **[cbh recon & cbh classify](#4.1)**.

### 2. Triage and Reporting
These commands handle the validation of findings and the generation of final deliverables.
*   **`cbh triage <finding.md>`**: Executes the "7-Question Gate" logic to determine if a finding is valid. It returns specific exit codes: `0` (PASS), `1` (DOWNGRADE), or `2` (KILL) [scripts/cbh.py:13-15]().
*   **`cbh report <finding.md>`**: Extracts metadata from a finding file and populates platform-specific templates (HackerOne, Bugcrowd, etc.) for submission [scripts/cbh.py:16-17]().

For details on the deterministic triage gate and report templating, see **[cbh triage & cbh report](#4.2)**.

**Subcommand Data Flow**
```mermaid
graph LR
    subgraph "Input"
        TARGET["Target Domain"]
        URL["Single URL"]
        FINDING["finding.md"]
    end

    subgraph "cbh CLI"
        RECON["recon"]
        CLASSIFY["classify"]
        TRIAGE["triage"]
        REPORT["report"]
    end

    subgraph "Output"
        R_SUMM["RECON_SUMMARY.md"]
        SKILLS["Matched hunt-* Skills"]
        GATE["PASS/KILL Signal"]
        FINAL["Report Draft"]
    end

    TARGET --> RECON --> R_SUMM
    URL --> CLASSIFY --> SKILLS
    FINDING --> TRIAGE --> GATE
    FINDING --> REPORT --> FINAL
```
**Sources:** [scripts/cbh.py:5-18](), [docs/cbh-cli.md:108-155]()

---
**Sources:**
* [scripts/cbh.py:1-150]()
* [docs/cbh-cli.md:1-160]()

---

