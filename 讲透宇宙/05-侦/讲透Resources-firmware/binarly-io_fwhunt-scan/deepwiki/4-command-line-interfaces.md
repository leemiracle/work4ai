<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 4 Command-Line Interfaces · fetched 2026-11-16 -->

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan_analyzer.py](fwhunt_scan_analyzer.py)
- [fwhunt_scan_docker.py](fwhunt_scan_docker.py)

</details>



## Purpose and Scope

The `fwhunt-scan` package provides two distinct command-line interface (CLI) entrypoints designed to interact with the core library: a native Python CLI (`fwhunt_scan_analyzer.py`) and a host-side Docker orchestration wrapper (`fwhunt_scan_docker.py`). Both interfaces use the `click` framework to expose commands for analyzing individual UEFI/EFI modules, scanning binaries with FwHunt rules, and extracting/scanning full firmware images. 

This page serves as a high-level overview of how these CLI entrypoints map user inputs to library components such as `UefiAnalyzer`, `UefiExtractor`, `UefiRule`, and `UefiScanner`.

For detailed technical breakdowns of each interface, refer to the child pages:
- For native commands (`analyze`, `scan`, `scan-firmware`), rule grouping logic, and extraction workflows, see [fwhunt_scan_analyzer.py](#4.1).
- For host-side Docker container orchestration, volume mapping, and image building, see [fwhunt_scan_docker.py](#4.2).

Sources: [`fwhunt_scan_analyzer.py:1-281`](), [`fwhunt_scan_docker.py:1-191`]()

---

## Direct CLI (`fwhunt_scan_analyzer.py`)

The native CLI tool defined in `fwhunt_scan_analyzer.py` provides direct execution of analysis and scanning pipelines within the local Python environment. It exposes a root `click.group()` named `cli` [fwhunt_scan_analyzer.py:27-29]() that binds three primary actions: `analyze`, `scan`, and `scan_firmware`.

```mermaid
graph TD
  A["User Input CLI"] --> B["cli() [fwhunt_scan_analyzer.py:27]"]
  B --> C["analyze() [fwhunt_scan_analyzer.py:32]"]
  B --> D["scan() [fwhunt_scan_analyzer.py:60]"]
  B --> E["scan_firmware() [fwhunt_scan_analyzer.py:121]"]
  C --> F["UefiAnalyzer [fwhunt_scan_analyzer.py:48]"]
  D --> G["UefiScanner [fwhunt_scan_analyzer.py:92]"]
  E --> H["UefiExtractor [fwhunt_scan_analyzer.py:198]"]
  E --> I["UefiScanner [fwhunt_scan_analyzer.py:160]"]
```
*Figure 1: Mapping of native CLI commands to core library analysis components.*

For details on how individual commands handle argument validation, temporary files, rule targeting, and volume GUID grouping, see [fwhunt_scan_analyzer.py](#4.1).

Sources: [`fwhunt_scan_analyzer.py:27-202`]()

---

## Docker-Orchestrated CLI (`fwhunt_scan_docker.py`)

The Docker wrapper CLI defined in `fwhunt_scan_docker.py` orchestrates execution inside an isolated container environment. It mirrors the native CLI command structure but automatically constructs and executes `docker run` commands [fwhunt_scan_docker.py:46-58] with mounted volumes.

```mermaid
graph TD
  A["Host CLI Invocation"] --> B["cli() [fwhunt_scan_docker.py:21]"]
  B --> C["build() [fwhunt_scan_docker.py:27]"]
  B --> D["analyze() [fwhunt_scan_docker.py:35]"]
  B --> E["scan() [fwhunt_scan_docker.py:67]"]
  B --> F["scan_firmware() [fwhunt_scan_docker.py:120]"]
  D --> G["DockerVolumeMount [fwhunt_scan_docker.py:52]"]
  E --> H["DockerRuleMount [fwhunt_scan_docker.py:91]"]
  F --> I["DockerFirmwareMount [fwhunt_scan_docker.py:153]"]
```
*Figure 2: Host-side volume mounting pipeline for containerized execution.*

For details on container image build configurations, argument translation, and temporary path mappings inside the container, see [fwhunt_scan_docker.py](#4.2).

Sources: [`fwhunt_scan_docker.py:21-188`]()

---

