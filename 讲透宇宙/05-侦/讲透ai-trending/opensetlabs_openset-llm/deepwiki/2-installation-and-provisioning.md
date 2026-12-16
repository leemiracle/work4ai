<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 2 Installation and Provisioning · fetched 2026-12-07 -->

# Installation and Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [tests/test_install_download_validation.py](tests/test_install_download_validation.py)
- [tests/test_install_range_fallback.py](tests/test_install_range_fallback.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the `openset-llm` installation and provisioning pipeline. The provisioning stack handles target machine hardware analysis, inference engine acquisition (via local compilation or prebuilt binary fetch), model weight downloads from Hugging Face, validation, and multi-token prediction (MTP) head grafting. 

For granular technical details, refer to the child pages covering the installer lifecycle, caching mechanisms, and grafting scripts.

***

### Overview of the Install Pipeline

```mermaid
graph TD
    sub0["Natural Language Space"] --> Code0["Code Entity Space"]
    sub0_1["CLI Installer Entry"] --> Code0_1["install.sh"]
    sub0_2["Hardware Assessment"] --> Code0_2["cpu_path() in install.sh"]
    sub0_3["Engine Fingerprint"] --> Code0_3["engine_id() in install.sh"]
    sub0_4["Range-Resume Download"] --> Code0_4["test_install_range_fallback.py"]
    sub0_5["GGUF Validation"] --> Code0_5["test_install_download_validation.py"]
    sub0_6["MTP Grafting"] --> Code0_6["scripts/graft_mtp.py"]

    sub1["CLI Execution"] -->|"--portable / --prebuilt"| A["install.sh:30"]
    A --> B["cpu_path() install.sh:59"]
    B --> C["engine_id() install.sh:49"]
    C --> D["Download & Verify test_install_download_validation.py:53"]
    D --> E["Grafting scripts/graft_mtp.py"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```
Sources: [install.sh:1-117](), [tests/test_install_range_fallback.py:1-75](), [tests/test_install_download_validation.py:1-79]()

***

## 2.1. install.sh Lifecycle

The setup routine is driven by `install.sh`, which acts as the primary orchestrator for environment preparation [install.sh:1-2](). It parses command-line flags such as `--portable`, `--prebuilt`, `--bin-url`, `--no-mtp`, `--check`, and `--model-only` [install.sh:30-43](). 

Before any downloads occur, the installer assesses host constraints: it inspects CPU instruction sets via `cpu_path()` to select optimal SIMD kernel paths (such as AVX-512 VNNI or AVX2) [install.sh:59-83](), verifies available system RAM against a minimum threshold (`MIN_RAM_KB=7600000`) [install.sh:24,91-100](), and confirms disk space under `OPENSET_LLM_HOME` (`$HOME/.openset-llm` by default) [install.sh:18,102-106]().

For details, see [install.sh Lifecycle](#2.1).

Sources: [install.sh:1-117]()

***

## 2.2. Atomic Updates, Downloads and Caching

To guarantee robust provisioning across fragile networks, the download pipeline features resilient HTTP range-resume fallbacks [tests/test_install_range_fallback.py:46-72]() and strict validation checks to confirm that downloaded payloads conform to the GGUF specification before committing them to disk [tests/test_install_download_validation.py:53-76](). 

Files are staged safely via temporary scratch spaces and partial file descriptors (`.part`) to prevent partial or corrupted weight files from breaking subsequent runs. Cached recipes, engine binaries, and base weights are organized cleanly inside the `OPENSET_LLM_HOME` directory tree.

For details, see [Atomic Updates, Downloads and Caching](#2.2).

Sources: [tests/test_install_range_fallback.py:1-75](), [tests/test_install_download_validation.py:1-79]()

***

## 2.3. MTP Grafting Pipeline

```mermaid
graph TD
    sub0["Natural Language Space"] --> Code0["Code Entity Space"]
    sub0_1["Sidecar Extraction"] --> Code0_1["scripts/graft_mtp.py"]
    sub0_2["Metadata Rewrite"] --> Code0_2["scripts/graft_mtp.py"]
    sub0_3["Atomic Output"] --> Code0_3["scripts/graft_mtp.py"]

    sub1["Base Model GGUF"] -->|"--base"| P["scripts/graft_mtp.py"]
    sub2["MTP Sidecar GGUF"] -->|"--mtp"| P
    P -->|"Extract & Rewrite"| Q["Atomic Output GGUF"]

    style P fill:#none,stroke:#333,stroke-width:2px
    style Q fill:#none,stroke:#333,stroke-width:2px
```
Sources: [install.sh:22-23]()

The multi-token prediction (MTP) capability relies on fusing a base ternary model with a companion sidecar architecture. The grafting pipeline managed under `scripts/graft_mtp.py` handles sidecar weight extraction, metadata tensor namespace adjustments, and atomic writing of the combined artifact. 

This process runs automatically during installation unless disabled via the `--no-mtp` flag [install.sh:10,36](), saving download bandwidth at the cost of speculative decoding speedups.

For details, see [MTP Grafting Pipeline](#2.3).

Sources: [install.sh:10-36]()

---

