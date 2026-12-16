<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 10 Testing, Build & Documentation Infrastructure · fetched 2026-11-16 -->

# Testing, Build & Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [canlab.spec](canlab.spec)
- [canlab/core/log_parser.py](canlab/core/log_parser.py)
- [canlab/core/openpilot_parser.py](canlab/core/openpilot_parser.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of CanLab's quality gates, test execution environments, packaging configurations, distribution scripts, documentation site generation, and media pipelines. CanLab employs automated testing via `pytest`, continuous integration through GitHub Actions, structured packaging via `pyproject.toml`, and binary compilation workflows via PyInstaller.

For deep technical details, implementations, and comprehensive walkthroughs, refer to the child pages:
- Test Suite & CI: [Test Suite & CI](#10.1)
- Real-Data Acceptance Suites: [Real-Data Acceptance Suites](#10.2)
- Packaging & Distribution: [Packaging & Distribution](#10.3)
- Docs Site & Demo Media Pipeline: [Docs Site & Demo Media Pipeline](#10.4)

Sources: `pyproject.toml:1-69` [], `canlab.spec:1-127` [], `.github/workflows/ci.yml:1-65` []

---

## 10.1 Test Suite & CI

The test infrastructure validates unit logic, component interactions, and headless Qt rendering. Automated testing is configured using `pytest` with specified test paths (`tests`), while continuous integration is driven by GitHub Actions `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-38] (). 

CI jobs execute code linting via `ruff`, byte-compilation checks, and headless GUI test suites using an offscreen Qt platform (`QT_QPA_PLATFORM: offscreen`) [.github/workflows/ci.yml:28-37] (). This ensures that UI components, workers, and bus handlers maintain stability without requiring an active physical display server.

```mermaid
graph TD
    A["GitHubActionsTrigger"] -->|RunsJob| B["ci.yml:test"]
    B -->|InvokesLinter| C["ruff:ruff check"]
    B -->|ExecutesPytest| D["pytest:pytest -q"]
    A -->|RunsJob| E["ci.yml:build"]
    E -->|ExecutesPyInstaller| F["canlab.spec:Analysis"]
    
    subgraph "Code Entity Space"
        C
        D
        F
    end
```
Sources: `pyproject.toml:67-69` [], `.github/workflows/ci.yml:1-38` []

For details, see [Test Suite & CI](#10.1).

---

## 10.2 Real-Data Acceptance Suites

Acceptance testing parses real-world message corpora across multiple standard formats. CanLab's data ingestion layer includes dedicated parsers for SavvyCAN CSV, raw `candump` logs, pcap/pcapng captures, Vector BLF/ASC files, MDF4 recordings via `asammdf`, and openpilot logs via `pycapnp` [canlab/core/log_parser.py:1-15] (), [canlab/core/openpilot_parser.py:1-22] ().

These test suites verify that parsing engines handle complex compressed formats (such as `.bz2` and `.zst` streams) [canlab/core/openpilot_parser.py:69-82] (), filter internal control echoes correctly [canlab/core/openpilot_parser.py:16-18] (), and consistently output canonical DataFrame structures equipped with exact timestamp synchronization and delta calculations [canlab/core/log_parser.py:3-10] ().

```mermaid
graph TD
    A["AcceptanceTestRunner"] -->|ParsesCorpus| B["log_parser.py:parse_savvycan_csv"]
    A -->|ParsesCorpus| C["openpilot_parser.py:parse_rlog"]
    C -->|DecompressesStream| D["openpilot_parser.py:read_bytes"]
    C -->|ExtractsEvents| E["openpilot_parser.py:events"]
    C -->|NormalizesFrames| F["log_parser.py:_finish"]
```
Sources: `canlab/core/log_parser.py:1-179` [], `canlab/core/openpilot_parser.py:1-130` []

For details, see [Real-Data Acceptance Suites](#10.2).

---

## 10.3 Packaging & Distribution

CanLab is packaged as a standard Python distribution defined in `pyproject.toml` [pyproject.toml:1-59] (). It declares core runtime dependencies such as `PyQt6`, `pandas`, `numpy`, and `python-can`, alongside modular optional extras including `ai`, `mdf`, `rest`, `mcp`, `openpilot`, and `adapters` [pyproject.toml:12-43] (). 

Console scripts and entry points map directly to internal application packages (`canlab = canlab.main:main`, `canlab-mcp = canlab.mcp_server:main`, `canlab-cli = canlab.cli:main`) [pyproject.toml:49-52] (), while third-party bus drivers are registered via `can.interface` hooks (`gvret = canlab.core.gvret:_BusEntry`) [pyproject.toml:46-47] (). Standalone platform binaries are compiled using PyInstaller via `canlab.spec`, which explicitly collects data assets, hidden submodules, and native extensions while excluding heavy external bloat [canlab.spec:22-98] ().

```mermaid
graph TD
    A["pyproject.toml:project.scripts"] -->|RegistersEntry| B["canlab.main:main"]
    A -->|RegistersEntry| C["canlab.mcp_server:main"]
    A -->|RegistersEntry| D["canlab.cli:main"]
    E["pyproject.toml:project.entry-points"] -->|MapsInterface| F["canlab.core.gvret:_BusEntry"]
    G["canlab.spec:Analysis"] -->|BundlesModules| H["canlab.spec:hiddenimports"]
```
Sources: `pyproject.toml:1-59` [], `canlab.spec:1-127` []

For details, see [Packaging & Distribution](#10.3).

---

## 10.4 Docs Site & Demo Media Pipeline

The documentation and demo infrastructure manages static site generators and automated media asset creation. Static documentation resides under modular site modules, while demo video generation relies on auxiliary dependencies like `edge-tts` for procedural narration synthesis [pyproject.toml:42] (). 

These pipelines coordinate screen recorders, asset compilation, and media builders to produce presentation reels and shorts for the core workstation interface.

Sources: `pyproject.toml:38-43` []

For details, see [Docs Site & Demo Media Pipeline](#10.4).

---

