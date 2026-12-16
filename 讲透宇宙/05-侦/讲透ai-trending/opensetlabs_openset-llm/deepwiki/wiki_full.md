# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [NOTICE](NOTICE)
- [README.md](README.md)

</details>



`openset-llm` is a high-performance, CPU-only inference engine designed to run a 27-billion parameter ternary language model (PrismML's `Ternary-Bonsai-2-27B`) within 8 GB of system memory, without requiring a GPU or specialized accelerator [README.md:1-72](). Built as a collection of hand-written SIMD kernels, speculative decoding layers, and runtime patches on top of a pinned `llama.cpp` fork, it serves an OpenAI-compatible API that integrates transparently with existing LLM clients and agent loops [README.md:68-71]().

Sources: [README.md:1-72](), [NOTICE:1-51]()

## Repository Layout and Component Map

The repository is organized into directories handling build provisioning, engine patch series, custom SIMD kernels, runtime wrappers, and benchmark suites. The following diagram bridges natural language concepts to the underlying code entities in the codebase.

```mermaid
graph TD
  UserSpace["Natural Language Space"] --> CoreSystem["Code Entity Space"]

  subgraph Code Entity Space
    Install["Installation & Provisioning\n(install.sh, get.sh, scripts/graft_mtp.py)"]
    Engine["Engine Patches & Kernels\n(patches/, kernels/ *.inc)"]
    Runtime["Runtime Launchers\n(start, serve)"]
    Benchmarks["Benchmark Harness\n(bench/)"]
    Testing["Test Suite\n(tests/)"]
  end

  CoreSystem --> Install
  CoreSystem --> Engine
  CoreSystem --> Runtime
  CoreSystem --> Benchmarks
  CoreSystem --> Testing
```
Sources: [README.md:1-112](), [CHANGELOG.md:1-141]()

## Child Pages

For detailed instructions on setup, installation flags, and project governance, refer to the following child pages:

- **Getting Started** — One-command install via `get.sh`, `install.sh` flags, hardware checks, `./start` and `./serve` first-run behavior, and smoke testing.
- **Release History and Project Governance** — `CHANGELOG.md` highlights per version, security policy, contribution guidelines, code of conduct, and issue/PR templates.

Sources: [README.md:1-112](), [CHANGELOG.md:1-141]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [get.sh](get.sh)
- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [start](start)
- [tests/test_get_script.py](tests/test_get_script.py)
- [tests/test_start_options.py](tests/test_start_options.py)

</details>



## Purpose and Scope

This document details the onboarding, automated installation, environment verification, first-run orchestration, and smoke testing pipeline for `openset-llm`. It covers the zero-compile installation script (`get.sh`), the hardware and system dependency checks executed by `install.sh`, launcher wrapper execution via `start`, server hand-off via `serve`, and validation using `scripts/smoke-test.sh`.

Sources: [README.md:73-111](), [get.sh:1-18](), [start:1-7](), [scripts/smoke-test.sh:1-6]()

---

## 1. Automated Installation via `get.sh`

The primary onboarding path for `openset-llm` uses a single command piped into `bash`. This script skips local source compilation by downloading a pre-built binary release asset matching the target host environment.

The installation workflow proceeds through several validation gates:
1. **OS Check**: Verifies that the host operating system is Linux (or running inside WSL2) via `uname -s` [get.sh:29]().
2. **Architecture Check**: Ensures the hardware architecture is `x86_64` or `amd64` [get.sh:30]().
3. **Tooling Verification**: Checks for required core utilities (`curl`, `tar`, `python3`) [get.sh:31]().
4. **GLIBC Verification**: Extracts the system glibc version via `getconf GNU_LIBC_VERSION` and ensures it is version `2.35` or newer (e.g., Ubuntu 22.04+, Debian 12+) [get.sh:32-36]().
5. **Release Resolution**: Queries GitHub releases for the latest version tag or respects the `OPENSET_LLM_VERSION` environment variable [get.sh:38-43]().
6. **Staged Extraction & Installation**: Downloads the release source tarball into a temporary staging directory (`mktemp -d`), verifies the presence of `--prebuilt` support, and executes `install.sh --prebuilt` [get.sh:47-60]().
7. **Command Proxy Creation**: Installs an executable wrapper script at `OPENSET_LLM_BIN_DIR` (defaulting to `$HOME/.local/bin/openset-llm`) which routes subcommands (`start`, `serve`, `check`, `version`, `update`) to the underlying application directory (`OPENSET_LLM_APP`, defaulting to `$HOME/.local/share/openset-llm`) [get.sh:22-23,69-86]().

```mermaid
graph TD
    User["User Natural Language Input"] -->|"curl get.sh | bash"| GetSh["get.sh (get.sh:20)"]
    GetSh -->|"uname & getconf"| EnvCheck["Environment Gate"]
    EnvCheck -->|"Linux x86-64 & glibc >= 2.35"| Fetch["Fetch Release Tarball (get.sh:50)"]
    Fetch -->|"Extract to mktemp"| Staging["Staging Directory (get.sh:47)"]
    Staging -->|"Invoke"| InstallSh["install.sh --prebuilt (get.sh:58)"]
    InstallSh -->|"Atomically Move"| AppDir["Application Home (get.sh:65)"]
    AppDir -->|"Write Proxy"| BinCmd["openset-llm Command (get.sh:69)"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1.1: Data flow from installation invocation to command proxy deployment.*

Sources: [README.md:83-88](), [get.sh:1-96](), [tests/test_get_script.py:13-93]()

---

## 2. Environment Provisioning and Checks (`install.sh --check`)

Before downloading models or booting inference runtimes, users can evaluate their system's compatibility using the check flag. 

```sh
./install.sh --check
```

This diagnostic routine assesses:
- CPU instruction set capabilities (detecting AVX-512 vs AVX2 256-bit fallback pathways).
- Available physical and virtual RAM (validating the 8 GB budget requirement).
- Disk space availability for storing the quantized model (`model.gguf`, ~7.3 GB download, ~5.95 GB runtime footprint).

Sources: [README.md:98-102](), [get.sh:76]()

---

## 3. First Run and Launcher Execution (`start` and `serve`)

The `./start` script handles first-time initialization and acts as a convenience wrapper around the underlying `serve` engine [start:1-4](). 

### Flag Parsing and Readiness Polling
The `start` launcher scans arguments for specific orchestration flags:
- `--host <addr>`: Binds the HTTP server to a specific network interface (default: `127.0.0.1`) [start:10,13]().
- `--port <port>`: Binds to a specific port (default: `8080`) [start:10,14]().
- `--no-webui`: Runs in API-only mode, bypassing browser automation and readiness probing [start:15]().

If the engine binary (`bin/llama-server`) or model weights (`models/model.gguf`) are missing from `OPENSET_LLM_HOME` (defaulting to `$HOME/.openset-llm`), `start` automatically invokes `install.sh` without requiring manual intervention [start:9,19-22]().

### Background Probing and Browser Hand-Off
When web UI mode is enabled (`WEBUI=1`), a detached background subshell polls the `/health` endpoint every second for up to 600 seconds [start:10,34-41](). Once a healthy HTTP response is received, it prints a readiness message and invokes an environment-appropriate browser utility (`xdg-open` on Linux desktop, `wslview` or `explorer.exe` under WSL2) [start:27-33,38]().

```mermaid
graph TD
    UserStart["User Invocation: ./start (start:5)"] --> ParseArgs["Parse CLI Flags: --host/--port/--no-webui (start:11)"]
    ParseArgs --> CheckFiles{"Binary & Model Exist? (start:19)"}
    CheckFiles -->|No| RunInstall["Invoke install.sh (start:21)"]
    CheckFiles -->|Yes| SpawnPoll["Spawn Background Poller (start:35)"]
    RunInstall --> SpawnPoll
    SpawnPoll --> ProbeHealth["Curl /health Endpoint (start:38)"]
    ProbeHealth -->|"HTTP 200 OK"| OpenBrowser["Open Browser / Print URL (start:38)"]
    SpawnPoll --> ExecServe["exec bash ./serve (start:44)"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1.2: Lifecycle control flow from `./start` execution to `serve` hand-off.*

Sources: [start:1-44](), [tests/test_start_options.py:12-51]()

---

## 4. Verification and Smoke Testing (`scripts/smoke-test.sh`)

To verify that an active `openset-llm` deployment is functioning correctly, the test harness provides `scripts/smoke-test.sh`. This script executes a sequence of three sequential health and inference validations against a target base URL (defaulting to `http://127.0.0.1:8080`) [scripts/smoke-test.sh:1-8]().

1. **Health Check**: Sends an `GET` request to `/health` to ensure the server process is responsive [scripts/smoke-test.sh:14-16]().
2. **Model Catalog Verification**: Queries `/v1/models` to verify that model loading completed successfully and the OpenAI-compatible API layer is exposing model metadata (`"data"`) [scripts/smoke-test.sh:18-20]().
3. **Completion Test**: Dispatches a short chat completion payload to `/v1/chat/completions` with `max_tokens: 16`, measuring round-trip latency and validating JSON response structure (`"choices"`) [scripts/smoke-test.sh:22-35]().

```mermaid
graph TD
    SmokeScript["scripts/smoke-test.sh (smoke-test.sh:1)"] --> Step1["1/3 GET /health (smoke-test.sh:14)"]
    Step1 --> Step2["2/3 GET /v1/models (smoke-test.sh:18)"]
    Step2 --> Step3["3/3 POST /v1/chat/completions (smoke-test.sh:22)"]
    Step3 --> Validate["Assert 'choices' & Measure Latency (smoke-test.sh:29-34)"]
    Validate --> Success["All Smoke Checks Passed"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1.3: Smoke test execution sequence verifying server endpoints.*

Sources: [scripts/smoke-test.sh:1-35]()

---

# Page: Release History and Project Governance

# Release History and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



This page details the release history, version changes, security model, contribution guidelines, and project governance of `openset-llm`. It provides a technical overview of how versions evolve, how security boundaries are maintained, and how developers interact with the codebase through issues, pull requests, and testing frameworks.

---

## 1. Release History and CHANGELOG Highlights

The project tracks notable updates, bug fixes, and feature additions in `CHANGELOG.md`. Releases follow a semantic-like versioning scheme highlighting CPU-only ternary inference optimizations, model grafting improvements, and installer robustification.

### Version Milestones (v0.2.0 to v0.3.4)

* **v0.3.4 (2026-11-27)**: Introduced one-command installation via `get.sh` and container images published to `ghcr.io/opensetlabs/openset-llm` on every release [CHANGELOG.md:20-25](). Added safeguard mechanisms rejecting non-model downloads (e.g., proxy sign-in or error pages) [CHANGELOG.md:9-10]().
* **v0.3.3 (2026-11-27)**: Enabled compiler-free installations via prebuilt portable engines (`openset-llm-linux-x86_64.tar.gz`) verified against release checksums (`SHA256SUMS`) [CHANGELOG.md:40-42]().
* **v0.3.2 (2026-11-27)**: Improved model grafting reliability by writing new files beside targets and using atomic renames [CHANGELOG.md:58-59](). Enhanced long-context benchmark (`bench/ctxrun.py`) process-group isolation [CHANGELOG.md:62-63]().
* **v0.3.1 (2026-11-27)**: Addressed 20 community bug fixes, including attention fast-path workspace cleanup [CHANGELOG.md:81-82](), disk prefix state invalidation upon model replacement [CHANGELOG.md:84-85](), and strict 32-bit validation for `--ctx`, `--multi`, `--threads`, `--port`, and `--spec-depth` arguments in `./serve` [CHANGELOG.md:91-92]().
* **v0.3.0 (2026-11-27)**: Added 256-bit kernels for ternary weights targeting CPUs without AVX-512 (AVX2 and AVX-VNNI), increasing non-AVX-512 decoding and prompt-reading performance [CHANGELOG.md:110-115]().
* **v0.2.0 (2026-11-26)**: Integrated multi-stream persistent prefix loading (`--multi N`), diagnostic scripts (`bench/quick.sh`), and standard unit test coverage for the installation and runtime stack [CHANGELOG.md:133-139]().

```mermaid
graph TD
    subgraph "Release Artifacts & Scripts"
        GetSh["get.sh"] --> InstallSh["install.sh"]
        InstallSh --> Prebuilt["openset-llm-linux-x86_64.tar.gz"]
        Docker["Dockerfile"] --> ContainerImg["ghcr.io/opensetlabs/openset-llm"]
        GraftPy["scripts/graft_mtp.py"] --> AtomicRename["Atomic Output Rename"]
        SmokeSh["scripts/smoke-test.sh"] --> HealthCheck["Server Health Endpoints"]
    end

    subgraph "Version Milestones"
        V020["v0.2.0: Multi-stream Prefix State"]
        V030["v0.3.0: 256-bit Kernels for AVX2"]
        V031["v0.3.1: Core Bug Fixes & Input Validation"]
        V032["v0.3.2: Atomic Grafting & Process Isolation"]
        V033["v0.3.3: Prebuilt Binary Distribution"]
        V034["v0.3.4: One-Command curl Installer"]
    end

    V020 --> V030
    V030 --> V031
    V031 --> V032
    V032 --> V033
    V033 --> V034

    Sources: [CHANGELOG.md:1-141]()
```

Sources: [CHANGELOG.md:1-141]()

---

## 2. Security Policy and Threat Model

The security posture of `openset-llm` is defined in `SECURITY.md`. It addresses deployment boundaries, remote code execution risks during installation, and prompt state persistence on disk.

### Threat Mitigation and Exposure Guidelines

* **Authentication and Network Exposure**: `./serve` binds to `127.0.0.1` by default. When overriding with `--host 0.0.0.0`, no native authentication or rate-limiting layers are enforced; administrators must place an authenticated reverse proxy in front [SECURITY.md:11-14]().
* **Supply Chain Verification**: The `install.sh --prebuilt` script downloads engines from GitHub releases and validates them against `SHA256SUMS` to detect transit corruption [SECURITY.md:17-18](). One-command installers (`get.sh`) fetch release sources and execute `install.sh --prebuilt` [SECURITY.md:19-20]().
* **Prompt State Isolation**: Prefix states generated from prompts are stored persistently under `~/.openset-llm/state` to optimize speculative execution and multi-stream decoding. These can be cleared by deleting the directory or running `./serve --no-resume` [SECURITY.md:21-22]().

```mermaid
graph TD
    subgraph "Client Request Space"
        Client["External Client"] -->|HTTP / SSE| ReverseProxy["Reverse Proxy / Auth Layer"]
    end

    subgraph "Runtime Environment"
        ReverseProxy -->|127.0.0.1 Port| ServeBin["./serve / llama-server"]
        ServeBin --> DiskState["~/.openset-llm/state"]
    end

    subgraph "Supply Chain Verification"
        GetScript["get.sh"] --> InstallScript["install.sh --prebuilt"]
        InstallScript --> ReleaseTarball["SHA256SUMS Verification"]
    end

    Sources: [SECURITY.md:1-23]()
```

Sources: [SECURITY.md:1-23]()

---

## 3. Project Governance and Contribution Workflow

Project contributions are managed via GitHub issues, pull requests, and standard verification loops specified in `CONTRIBUTING.md`.

### Contribution Priorities and Development Lifecycle

1. **Machine Measurements**: Contributions prioritizing performance must supply CPU specs, output from `./install.sh --check`, startup serving logs, and reproduction benchmarks [CONTRIBUTING.md:5-7]().
2. **Patching Infrastructure**: Modifications to the underlying `llama.cpp` fork must be managed via files in `patches/` and `kernels/` applied through `patches/apply.sh`, avoiding direct edits in raw checkouts [CONTRIBUTING.md:14-15]().
3. **Test Suite Execution**: Before submitting pull requests, developers must execute unit tests requiring no model weights:
   ```sh
   python3 -m pip install gguf numpy
   python3 -m unittest discover -s tests -p 'test_*.py'
   (cd bench && python3 -m unittest discover -s . -p 'test_*.py')
   ```
   *CI automatically executes these verification suites on every push.* [CONTRIBUTING.md:17-23]()

```mermaid
graph TD
    subgraph "Contribution Input Space"
        Issue["Bug Report / Feature Request"] --> PatchDev["Patches in patches/ & kernels/"]
    end

    subgraph "Build & Verification Pipeline"
        PatchDev --> ApplyScript["patches/apply.sh"]
        ApplyScript --> InstallCheck["./install.sh --check"]
        InstallCheck --> UnitTests["python3 -m unittest discover"]
        UnitTests --> SmokeTest["scripts/smoke-test.sh"]
    end

    subgraph "Upstream Integration"
        SmokeTest --> PR["Pull Request Review"]
    end

    Sources: [CONTRIBUTING.md:1-36]()
```

Sources: [CONTRIBUTING.md:1-36]()

---

## 4. Issue Templates and Code of Conduct

The repository enforces structured reporting and professional codes of conduct to streamline triage and maintain collaboration standards.

### Bug Report Schema and Conduct Guidelines

* **Bug Report Templates**: Located at `.github/ISSUE_TEMPLATE/bug_report.md`, reports require explicit descriptions of actual vs. expected behavior, exact reproduction commands, and host parameters:
  * CPU model (`grep -m1 'model name' /proc/cpuinfo`) [.github/ISSUE_TEMPLATE/bug_report.md:18]()
  * RAM allocation, VM or container environment status [.github/ISSUE_TEMPLATE/bug_report.md:19]()
  * OS / distribution [.github/ISSUE_TEMPLATE/bug_report.md:20]()
  * Output of `./install.sh --check` [.github/ISSUE_TEMPLATE/bug_report.md:21]()
  * Startup banner line printed by `./serve` [.github/ISSUE_TEMPLATE/bug_report.md:22]()
* **Code of Conduct**: The project adheres to the [Contributor Covenant, version 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct()), mandating mutual respect, good-faith assumptions, and professional discourse across all communication channels [CODE_OF_CONDUCT.md:1-7]().

```mermaid
graph TD
    subgraph "Governance & Issue Tracking"
        UserFeedback["User Encounter"] --> BugTemplate[".github/ISSUE_TEMPLATE/bug_report.md"]
        BugTemplate --> MachineSpecs["Gather CPU, RAM, & ./install.sh --check"]
        MachineSpecs --> Triage["Maintainer Review"]
    end

    subgraph "Community Standards"
        Triage --> Conduct["CODE_OF_CONDUCT.md (Contributor Covenant v2.1)"]
    end

    Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-22](), [CODE_OF_CONDUCT.md:1-10]()
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-22](), [CODE_OF_CONDUCT.md:1-10]()

---

# Page: Installation and Provisioning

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

# Page: install.sh Lifecycle

# install.sh Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [tests/test_cpu_paths.py](tests/test_cpu_paths.py)
- [tests/test_install_download_validation.py](tests/test_install_download_validation.py)
- [tests/test_install_range_fallback.py](tests/test_install_range_fallback.py)

</details>



## Purpose and Scope

This page documents the technical implementation and execution lifecycle of `install.sh`, the primary provisioning and setup script for the `openset-llm` codebase. The script handles argument parsing, environment initialization under `OPENSET_LLM_HOME`, system preflight evaluations (CPU instruction set profiling, cgroup-aware RAM constraints, and disk allocation), engine acquisition (via local compilation or prebuilt release tarballs), model weights downloading with range-resume fallback, and GGUF binary validation.

---

## 1. Command-Line Interface and Flags

The script processes command-line flags sequentially via a `while` loop, modifying global configuration state variables [install.sh:27-43](). 

The supported flags include:
- `--portable`: Configures the build to produce a single binary set compatible across all x86-64 CPUs by dynamically selecting kernels at runtime [install.sh:5-6](), [install.sh:32]().
- `--prebuilt`: Fetches the prebuilt engine binary matching the latest release instead of compiling locally [install.sh:7-8](), [install.sh:33]().
- `--engine-id`: Computes and prints the engine source identifier hash, then exits [install.sh:34]().
- `--bin-url URL`: Specifies an explicit URL for downloading a prebuilt tarball package [install.sh:9](), [install.sh:35]().
- `--no-mtp`: Skips downloading the speculative-decoding Multi-Token Prediction (MTP) sidecar model file [install.sh:10](), [install.sh:36]().
- `--check`: Executes hardware and environment validation checks, prints the resolved CPU path, and exits [install.sh:11](), [install.sh:37]().
- `--model-only`: Bypasses engine compilation/fetching, keeping existing binaries in `$OPENSET_LLM_HOME/bin` and only fetching or verifying model weights [install.sh:12](), [install.sh:38]().

Sources: `install.sh:5-43`

---

## 2. OPENSET_LLM_HOME Layout and Environment

The root directory for all installed artifacts, binaries, models, and states is governed by the `OPENSET_LLM_HOME` environment variable, defaulting to `$HOME/.openset-llm` [install.sh:14](), [install.sh:18]().

The directory structure provisioned during execution comprises:
- `$OPENSET_LLM_HOME/bin/`: Houses compiled or fetched server binaries, including `llama-server`.
- `$OPENSET_LLM_HOME/models/`: Stores base model weights (`Ternary-Bonsai-2-27B-PTQ1_0.gguf`) and MTP sidecar files [install.sh:22-23](). Temporary download parts use suffixes like `base.gguf.part` [tests/test_install_range_fallback.py:67]().

Sources: `install.sh:14-18`, `install.sh:102`, `tests/test_install_range_fallback.py:67`

---

## 3. Hardware Detection and Preflight Checks

Before performing any downloads or builds, `install.sh` enforces strict hardware constraints to ensure the 27B ternary model can execute without encountering Out-Of-Memory (OOM) errors or insufficient disk space.

### CPU Profiling (`cpu_path`)
The `cpu_path()` shell function evaluates `/proc/cpuinfo` flags to categorize the host processor into specific execution paths [install.sh:59-83](). The categorization determines whether specialized instruction sets like AVX-512 VNNI and VBMI are available for the optimized inference fast path:
- `fast`: Full AVX-512 VNNI + VBMI fast path [install.sh:65-66]().
- `partial`: AVX-512 VNNI without VBMI [install.sh:67-68]().
- `avx2`: 256-bit AVX2/AVX-512 variants without full VNNI [install.sh:69-75]().
- `fallback`: Software or basic AVX2 fallback kernels [install.sh:76-78]().
- `unsupported`: Non-x86/non-Linux constraints (other than informational ARM messages) [install.sh:80-82]().

### RAM and Disk Verification
- **RAM Check**: Reads total system memory from `/proc/meminfo`, respecting container cgroup limits via `/sys/fs/cgroup/memory.max` if present [install.sh:91-95](). Fails if available RAM falls below `MIN_RAM_KB=7600000` (~7.6 GB), as the resident model footprint requires nearly 8 GB [install.sh:24](), [install.sh:97-100]().
- **Disk Check**: Computes available space via `df` on `$PREFIX/models/` against `MIN_DISK_GB=15` (accounting for base weights, MTP sidecars, and build artifacts) [install.sh:25](), [install.sh:103-106]().

```mermaid
graph TD
    Start[""install.sh""] --> CheckOS["Check OS == Linux" [install.sh:84]]
    CheckOS --> CpuEval["cpu_path() reads /proc/cpuinfo" [install.sh:59]]
    CpuEval --> CpuBranch{"CPU Kind Valid?"}
    CpuBranch -->|Unsupported| DieUnsupported["die() unsupported architecture" [install.sh:88]]
    CpuBranch -->|Supported| RamEval["Evaluate MemTotal & cgroup memory.max" [install.sh:91]]
    RamEval --> RamCheck{"RAM >= 7.6 GB?"}
    RamCheck -->|No| DieRam["die() OOM risk / insufficient RAM" [install.sh:98]]
    RamCheck -->|Yes| DiskEval["Measure free space via df" [install.sh:103]]
    DiskEval --> DiskCheck{"Free Space >= 15 GB?"}
    DiskCheck -->|No| DieDisk["die() insufficient disk space" [install.sh:106]]
    DiskCheck -->|Yes| Proceed["Proceed to Engine & Model Provisioning"]
    
    style Start fill:none,stroke:#000,stroke-width:2px
    style CpuEval fill:none,stroke:#000,stroke-width:1px
    style RamEval fill:none,stroke:#000,stroke-width:1px
    style DiskEval fill:none,stroke:#000,stroke-width:1px
```
Sources: `install.sh:59-106`, `tests/test_cpu_paths.py:23-81`

---

## 4. Dependency Bootstrap and Engine Acquisition

The script determines whether to build from source or retrieve prebuilt binaries based on flags like `--prebuilt` or `--bin-url` [install.sh:115]().

### Engine Identification (`engine_id`)
To track whether source files have changed across runs, `engine_id()` hashes the pinned fork commit SHA (`FORK_SHA`), all patch files under `patches/`, the patch application script `patches/apply.sh`, and custom kernels under `kernels/` [install.sh:19-20](), [install.sh:48-50]():

```bash
engine_id() { echo "$FORK_SHA $(cat "$HERE/patches/apply.sh" "$HERE"/patches/*.patch "$HERE"/kernels/* | cksum | cut -d' ' -f1)"; }
```

Sources: `install.sh:19-56`

---

## 5. Model Download, Range-Resume, and GGUF Validation

Model downloads from Hugging Face employ robust shell utilities with support for range-resume and header validation to prevent corruption from partial or failed HTTP responses (such as 503 gateway errors returning HTML) [tests/test_install_range_fallback.py:46-72](), [tests/test_install_download_validation.py:53-67]().

```mermaid
graph TD
    DownloadStart["Fetch Model Weights via curl" [install.sh]] --> CheckResume{"Existing '.part' file exists?"}
    CheckResume -->|Yes| SendRange["Send 'Range: bytes=X-' header" [tests/test_install_range_fallback.py:71]]
    CheckResume -->|No| FreshDownload["Download from byte 0" [tests/test_install_range_fallback.py:71]]
    SendRange --> ServerResp{"Server HTTP Status?"}
    ServerResp -->|200 OK without range support| RestartFresh["Discard partial and restart full download" [tests/test_install_range_fallback.py:46]]
    ServerResp -->|206 Partial Content| ResumeDownload["Append to '.part' file" [tests/test_install_range_fallback.py:47]]
    RestartFresh --> ValidateGGUF["GGUF Magic & Header Validation" [tests/test_install_download_validation.py:12]]
    ResumeDownload --> ValidateGGUF
    FreshDownload --> ValidateGGUF
    ValidateGGUF --> ValidateCheck{"Starts with 'GGUF' magic?"}
    ValidateCheck -->|No HTML/Error body| FailValidation["die() is not a GGUF model file" [tests/test_install_download_validation.py:57]]
    ValidateCheck -->|Valid GGUF header| PromoteModel["Move '.part' to final model path" [install.sh]]

    style DownloadStart fill:none,stroke:#000,stroke-width:2px
    style SendRange fill:none,stroke:#000,stroke-width:1px
    style ValidateGGUF fill:none,stroke:#000,stroke-width:1px
    style PromoteModel fill:none,stroke:#000,stroke-width:1px
```
Sources: `tests/test_install_range_fallback.py:46-72`, `tests/test_install_download_validation.py:12-67`

---

# Page: Atomic Updates, Downloads and Caching

# Atomic Updates, Downloads and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [tests/test_install_cached_model.py](tests/test_install_cached_model.py)
- [tests/test_install_download_validation.py](tests/test_install_download_validation.py)
- [tests/test_install_native_transaction.py](tests/test_install_native_transaction.py)
- [tests/test_install_prebuilt_transaction.py](tests/test_install_prebuilt_transaction.py)
- [tests/test_install_range_fallback.py](tests/test_install_range_fallback.py)
- [tests/test_install_recipe_cache.py](tests/test_install_recipe_cache.py)

</details>



This page documents section 2.2 of the `openset-llm` provisioning pipeline. The purpose and scope of this subsystem cover robust, non-destructive engine compilation/acquisition, staged binary transaction commits, range-resume downloads for large GGUF artifacts, header validation for downloaded model weights, and build-recipe invalidation caching.

---

## 1. Engine Identification and Build Recipe Caching

The installer avoids redundant compilation passes by hashing the exact build recipe inputs—including the pinned fork commit, application script, patch series, and SIMD kernel implementations—into a unique engine identifier.

The `engine_id()` function computes this fingerprint by combining `FORK_SHA` with a `cksum` over `patches/apply.sh`, all individual `.patch` files, and the contents of the `kernels/` directory `[install.sh:48-50]`. If the source repository, patches, or kernels remain unchanged, CMake detects that outputs are fresh or the build phase is skipped entirely, reusing the compiled binaries located in `$OPENSET_LLM_HOME/bin` `[tests/test_install_recipe_cache.py:74-79]()`.

```mermaid
graph TD
    A["apply.sh"] --> C["engine_id()"]
    B["patches/*.patch"] --> C
    D["kernels/*"] --> C
    E["FORK_SHA"] --> C
    C --> F["Recipe Checksum"]
    F --> G{{"Recipe Changed?"}}
    G -- "No" --> H["Skip Build / Use Cache"]
    G -- "Yes" --> I["Invoke cmake Build"]

    subImageTitle "Engine Recipe Caching Data Flow"
```
Sources: `install.sh:48-50`, `tests/test_install_recipe_cache.py:1-83`

---

## 2. Atomic Binary Updates and Transactions

To prevent partial writes, corrupted executables, or interrupted extractions from breaking an existing working server, `install.sh` executes binary deployments using a transactional staging pattern. 

When deploying prebuilt release tarballs or native build artifacts, binaries are first unpacked or compiled into a temporary staging directory (`$OPENSET_LLM_HOME/.bin.<pid>`). Once verification passes (checking exit codes and binary executability), the active `bin/` directory is atomically replaced via directory renaming (`mv`). If an interruption (such as `SIGTERM` or `SIGINT`) or build failure occurs mid-transaction, the original engine in `bin/` is left completely untouched `[tests/test_install_prebuilt_transaction.py:66-72]`, `[tests/test_install_native_transaction.py:69-74]()`.

```mermaid
graph TD
    A["install.sh"] --> B["Create Staging .bin.*"]
    B --> C["Extract Tarball or Build Binaries"]
    C --> D{"Execution Test Pass?"}
    D -- "No" --> E["Abort & Preserve Working bin/"]
    D -- "Yes" --> F["Atomic rename() over bin/"]
    F --> G["Purge Obsolete Libraries (.so)"]

    subImageTitle "Atomic Binary Update Transaction Flow"
```
Sources: `install.sh:27-56`, `tests/test_install_prebuilt_transaction.py:1-127`, `tests/test_install_native_transaction.py:1-93`

---

## 3. Range-Resume Download Fallback

Model weights (such as `Ternary-Bonsai-2-27B-PTQ1_0.gguf`) span several gigabytes. Downloads are written incrementally to a temporary part file (`models/base.gguf.part`) to support interrupted network sessions.

The download routine invokes `curl` with range resume flags. If a mirror or CDN ignores range requests and returns a full `200 OK` response instead of a partial `206 Content-Range`, the installer detects the mismatch, drops or restarts the transfer cleanly, and completes the fetch without leaving malformed compound files `[tests/test_install_range_fallback.py:46-72]()`.

```mermaid
graph TD
    A["models/base.gguf.part exists?"] --> B{"Yes: Check Size"}
    A --> C{"No: Start Fresh"}
    B --> D["curl -C - Range Request"]
    C --> D
    D --> E{{"HTTP Status Received"}}
    E -- "206 Partial Content" --> F["Resume Appending to part file"]
    E -- "200 OK" --> G["Mirror Ignores Range: Restart Download"]
    F --> H["Rename part to final model.gguf"]
    G --> H

    subImageTitle "Range-Resume Download Fallback Pipeline"
```
Sources: `install.sh:102-107`, `tests/test_install_range_fallback.py:1-76`

---

## 4. GGUF Model Validation

To guard against silent corruption, incomplete downloads, or gateway HTML error pages (e.g., HTTP 503 service unavailable responses stored as model files), `install.sh` performs format verification before publishing any downloaded weights to their final path `[tests/test_install_download_validation.py:53-60]()`.

A downloaded file is inspected to ensure it starts with the valid GGUF magic header bytes (`GGUF`) followed by a valid version specifier. If the validation check fails, the installer aborts with an error message, removing the invalid part file and leaving existing cached models intact `[tests/test_install_download_validation.py:53-77]()`.

```mermaid
graph TD
    A["Download Completed (.part)"] --> B["Inspect File Header Bytes"]
    B --> C{{"Starts with GGUF magic?"}}
    C -- "No" --> D["Reject Payload / Print Error"]
    C -- "Yes" --> E["Publish to models/model.gguf"]
    D --> F["Delete .part File"]

    subImageTitle "GGUF Validation and Publication Flow"
```
Sources: `tests/test_install_download_validation.py:1-80`

---

# Page: MTP Grafting Pipeline

# MTP Grafting Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/graft_mtp.py](scripts/graft_mtp.py)
- [tests/test_graft_alignment.py](tests/test_graft_alignment.py)
- [tests/test_graft_atomic_output.py](tests/test_graft_atomic_output.py)
- [tests/test_graft_byte_order.py](tests/test_graft_byte_order.py)
- [tests/test_graft_metadata_types.py](tests/test_graft_metadata_types.py)
- [tests/test_graft_output_identity.py](tests/test_graft_output_identity.py)
- [tests/test_graft_sidecar_compatibility.py](tests/test_graft_sidecar_compatibility.py)
- [tests/test_install_graft_modules.py](tests/test_install_graft_modules.py)
- [tests/test_install_mtp_git.py](tests/test_install_mtp_git.py)
- [tests/test_install_mtp_marker.py](tests/test_install_mtp_marker.py)

</details>



## Purpose and Scope

The MTP (Next-Token Prediction) Grafting Pipeline (`scripts/graft_mtp.py`) is responsible for injecting a Next-Token Prediction draft head into a ternary base model (such as Bonsai-2-27B derived from Qwen3.8-27B) that shipped without its trained MTP layer [scripts/graft_mtp.py:1-7](). By extracting only the target layer tensors (`blk.<n_layer>.*`) from unsloth's full-precision sidecar GGUF and combining them with the base model's ternary tensors, the pipeline reduces deployment overhead from 1.37 GB to ~266 MB while enabling fast speculative decoding via `llama.cpp` [scripts/graft_mtp.py:3-7]().

Sources: [scripts/graft_mtp.py:1-12]()

---

## 1. Internal Architecture and Execution Flow (`scripts/graft_mtp.py`)

The pipeline script is executed via an isolated Python invocation (`python -I`) to prevent pollution from user site-packages [scripts/graft_mtp.py:11](), `tests/test_install_graft_modules.py:11-13](). The core entry point is `main()` [scripts/graft_mtp.py:20](), which parses arguments using `argparse.ArgumentParser` [scripts/graft_mtp.py:21-26]() and orchestrates validation, metadata rewriting, and atomic file replacement.

### Diagram: Natural Language to Code Entity Mapping (Pipeline Execution)

```mermaid
graph TD
    CLI["CLIInvocation" "--gguf-py base side out"] --> Main["main()" "scripts/graft_mtp.py:20"]
    Main --> Readers["GGUFReader" "scripts/graft_mtp.py:35"]
    Main --> Val["ValidationChecks" "scripts/graft_mtp.py:36-49"]
    Val --> Staging["TemporaryDirectory" "scripts/graft_mtp.py:53"]
    Staging --> Writer["GGUFWriter" "scripts/graft_mtp.py:55"]
    Writer --> Replace["os.replace" "scripts/graft_mtp.py:91"]
    
    sub5["Code Entities"]
    sub5 -.-> CLI
    sub5 -.-> Main
    sub5 -.-> Readers
    sub5 -.-> Val
    sub5 -.-> Staging
    sub5 -.-> Writer
    sub5 -.-> Replace
```
Sources: [scripts/graft_mtp.py:20-94]()

---

## 2. Metadata Rewriting and Tensor Grafting Logic

The pipeline reads the base and sidecar models using `GGUFReader` [scripts/graft_mtp.py:35](). It copies key-value metadata from the base model while performing targeted modifications:
* Skips global bookkeeping keys (`GGUF.version`, `GGUF.tensor_count`, `GGUF.kv_count`, `general.architecture`) [scripts/graft_mtp.py:57-60]().
* Preserves custom alignment via `w.add_custom_alignment()` [scripts/graft_mtp.py:62-64]().
* Increments `{arch}.block_count` by `1` (`n_layer + 1`) [scripts/graft_mtp.py:65-67]().
* Appends the configuration key `{arch}.nextn_predict_layers` set to `1` [scripts/graft_mtp.py:80]().

### Diagram: Natural Language to Code Entity Mapping (Data Transformation)

```mermaid
graph TD
    BaseKV["BaseModelMetadata" "base.fields"] --> MetadataFilter["KeyFilterAndRewrite" "scripts/graft_mtp.py:57-80"]
    SidecarTensors["SidecarTensors" "side.tensors"] --> TensorFilter["GraftFilter" "scripts/graft_mtp.py:47-49"]
    TensorFilter --> TargetTensors["TargetLayerTensors" "blk.{n_layer}.*"]
    
    MetadataFilter --> GGUFWriterInstance["GGUFWriter" "scripts/graft_mtp.py:55"]
    TargetTensors --> GGUFWriterInstance
    BaseTensors["BaseTensors" "base.tensors"] --> GGUFWriterInstance
    
    GGUFWriterInstance --> OutputFile["OutputGGUF" "staged_output"]
```
Sources: [scripts/graft_mtp.py:35-88]()

---

## 3. Safety, Validation, and Atomic Output

To protect existing artifacts from partial writes or corruption, the grafting pipeline enforces strict safety checks prior to writing and utilizes a staged atomic write strategy.

### Validation Checks
* **Identity Check**: Ensures the output file path does not resolve to the same path as either input file (prevents input truncation via symlinks, hardlinks, or direct aliases) [scripts/graft_mtp.py:28-30](), [tests/test_graft_output_identity.py:37-52]().
* **Byte Order**: Verifies `base.endianess == side.endianess` [scripts/graft_mtp.py:36-37]().
* **Architecture**: Verifies `side_arch == arch` (`general.architecture`) [scripts/graft_mtp.py:38-41]().
* **Embedding Length**: Confirms matching dimensions (`{arch}.embedding_length`) if present in both files [scripts/graft_mtp.py:42-45]().
* **Tensor Existence**: Asserts that the sidecar actually contains tensors matching `blk.{n_layer}.*` [scripts/graft_mtp.py:46-49]().

### Atomic Output Publication
Output files are written to a temporary staging directory created within the output's parent folder (`tempfile.TemporaryDirectory(prefix=f".{output.name}.", dir=output.parent)`) [scripts/graft_mtp.py:53-54](). Only after headers, metadata key-values, tensor info, and raw tensor payloads are successfully written and closed (`w.close()`) does the pipeline perform an atomic file replacement via `os.replace(staged_output, output)` [scripts/graft_mtp.py:56-91]().

Sources: [scripts/graft_mtp.py:28-91](), [tests/test_graft_atomic_output.py:45-81]()

---

## 4. Test Suite and Regression Coverage

The MTP grafting pipeline includes a comprehensive test suite covering sidecar compatibility, atomic transactions, byte-order handling, metadata types, alignment preservation, and output identity edge cases.

| Test File | Key Scenarios Covered |
| :--- | :--- |
| `tests/test_graft_sidecar_compatibility.py` | Architecture mismatches, embedding length divergences, correct retention of base metadata and tensors [tests/test_graft_sidecar_compatibility.py:33-59]() |
| `tests/test_graft_atomic_output.py` | Write failures under constrained resources (`RLIMIT_FSIZE`), preservation of existing valid outputs, and cleanup of staging files [tests/test_graft_atomic_output.py:45-81]() |
| `tests/test_graft_byte_order.py` | Little-endian and big-endian consistency checks, rejection of mixed-endian inputs before output destruction [tests/test_graft_byte_order.py:32-58]() |
| `tests/test_graft_metadata_types.py` | Preservation of numeric array types (`UINT32`, `INT8`, `UINT64`, `FLOAT64`, `BOOL`), empty strings, and raw byte strings [tests/test_graft_metadata_types.py:38-76]() |
| `tests/test_graft_alignment.py` | Propagation of custom alignment values (e.g., `64`, `256`) declared in model metadata [tests/test_graft_alignment.py:27-44]() |
| `tests/test_graft_output_identity.py` | Detection and rejection of input paths aliased via symlinks or hardlinks [tests/test_graft_output_identity.py:37-52]() |
| `tests/test_install_mtp_marker.py` | `install.sh` marker cleanup and restoration on failed grafts [tests/test_install_mtp_marker.py:44-81]() |
| `tests/test_install_graft_modules.py` | Automatic `venv` creation when required Python packages reside strictly in user site-packages [tests/test_install_graft_modules.py:55-80]() |
| `tests/test_install_mtp_git.py` | Git binary checks prior to executing MTP fetch logic [tests/test_install_mtp_git.py:44-54]() |

Sources: [tests/test_graft_sidecar_compatibility.py:1-62](), [tests/test_graft_atomic_output.py:1-84](), [tests/test_graft_byte_order.py:1-61](), [tests/test_graft_metadata_types.py:1-79](), [tests/test_graft_alignment.py:1-47](), [tests/test_graft_output_identity.py:1-97](), [tests/test_install_mtp_marker.py:1-85](), [tests/test_install_graft_modules.py:1-83](), [tests/test_install_mtp_git.py:1-58]()

---

# Page: Engine: Patches and Kernels

# Engine: Patches and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/apply.sh](patches/apply.sh)
- [tests/test_patch_failure.py](tests/test_patch_failure.py)

</details>



This page covers how the pinned `llama.cpp` fork is modified to enable CPU-only inference of ternary models within tight memory bounds. The engine modifications consist of a sequenced patch series (`patches/` [patches/apply.sh:1-31]()) and hand-written SIMD kernels (`kernels/` [patches/apply.sh:4-5]()). 

For deeper technical dives, refer to the child pages:
- For individual patches (`0001` through `0010`) and application mechanics, see [Patch Series](#3.1).
- For assembly/SIMD kernel implementations (`ptq1-*`, `x1-q4k.inc`, `attn-fast.inc`, `kvq.h`), see [SIMD Kernels (PTQ1, attention, KV quant)](#3.2).
- For speculative decoding, MTP draft heads, and disk prefix state management, see [Speculative Decoding and Prefix Resume](#3.3).

---

## 1. Engine Architecture and Component Mapping

The engine layer bridges high-level server requests with low-level CPU execution by replacing or augmenting core `llama.cpp` subsystems. The custom components include the PTQ1 fast ternary multiplication paths, fused decode operators, speculative decoding acceleration, and custom quantization schemes for the Key-Value cache.

```mermaid
graph TD
    sub5["High-Level Server"] -->|"Execute Forward"| sub1["ggml_compute_forward_mul_mat"]
    sub1 -->|"Dispatch PTQ1"| sub2["kernels/ptq1-fast.inc"]
    sub2 -->|"AVX-512 / VBMI / AVX2"| sub3["CPU Execution Units"]
    
    sub4["Decode Graph"] -->|"Fuse Norm/GLU/Sign"| sub6["0002-k6-fusion.patch"]
    sub7["Speculative Draft"] -->|"MTP Heads & X1/X2"| sub8["x1-q4k.inc"]
    sub9["Attention & KV Cache"] -->|"Flash Attention Ext"| sub10["kernels/attn-fast.inc"]
    sub9 -->|"KV Quantization"| sub11["kernels/kvq.h"]

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Engine architecture component mapping from high-level forward dispatch to low-level SIMD headers and patch series.*

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

## 2. Patch Series Overview

The engine relies on an ordered sequence of ten patches applied to a pinned `llama.cpp` checkout at commit `e3de715` [patches/apply.sh:2](). These patches wire in the ternary GEMM paths, fusion layers, speculative execution controls, and resume logic. 

The patch application process is handled atomically via `patches/apply.sh` [patches/apply.sh:1-31](), which copies necessary kernel headers into `ggml/src/ggml-cpu/` [patches/apply.sh:4-25](), resets modified files, and applies patches in strict numerical sequence [patches/apply.sh:26-31](). If any patch fails to apply, the script aborts immediately and leaves the working tree clean of partial updates, a behavior validated by regression test suites [tests/test_patch_failure.py:12-40]().

```mermaid
graph TD
    start["sh patches/apply.sh <checkout>"] --> copy["Copy kernels/* to ggml/src/ggml-cpu/"]
    copy --> reset["Git checkout target files"]
    reset --> loop["Iterate 0001 to 0010 patches"]
    loop --> apply{"git apply patch"}
    apply -->|Success| next["Next patch"]
    apply -->|Failure| abort["Abort and preserve tree state"]

    style start fill:none,stroke:#000,stroke-width:2px
    style apply fill:none,stroke:#000,stroke-width:2px
    style abort fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Patch application lifecycle and failure handling managed by `patches/apply.sh` [patches/apply.sh:1-31]() and tested in `tests/test_patch_failure.py` [tests/test_patch_failure.py:12-40]().*

For details on individual patches (`0001` through `0010`), failure handling, and idempotent execution, see [Patch Series](#3.1).

Sources: `patches/apply.sh` [patches/apply.sh:1-31](), `tests/test_patch_failure.py` [tests/test_patch_failure.py:1-43]()

---

## 3. Hand-Written SIMD Kernels

To achieve real-time performance on CPU hardware without hardware accelerators, `openset-llm` bypasses standard fallback loops with hand-written SIMD instruction sets. These reside in the `kernels/` directory [patches/apply.sh:4-5]() and are integrated directly into the `ggml` CPU backend [patches/apply.sh:4()].

Key kernel components include:
- **PTQ1 Fast Path (`ptq1-*.inc`)**: Optimized AVX-512, VBMI, AVX2, and panelized implementations for ternary matrix multiplication [patches/apply.sh:4-5,24-25]().
- **Speculation Acceleration (`x1-q4k.inc`)**: Specialized quantization and dot-product routines for multi-token prediction draft heads [patches/apply.sh:8,25]().
- **Attention and KV Quantization (`attn-fast.inc`, `kvq.h`)**: Custom flash attention extensions and 5-bit, 6-bit, and 8-bit Key-Value cache representations (`kv5`, `kv6`, `q8_K`) to minimize memory footprints [patches/apply.sh:14-17,25]().

For details on register allocation, instruction dispatch, and verification tests, see [SIMD Kernels (PTQ1, attention, KV quant)](#3.2).

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

## 4. Speculative Decoding and Prefix State Resume

The engine supports speculative execution strategies via Multi-Token Prediction (MTP) draft heads, adaptive depth bounds, and persistent disk-based prefix states stored under `~/.openset-llm/state` [patches/apply.sh:10,18-20](). These mechanisms allow the inference server to resume context states across restarts without re-evaluating historical prompts, and support multi-stream execution (`serve --multi`) with trailer-sealed state files to protect against incomplete disk writes [patches/apply.sh:18-20]().

For details on speculative depth bounds, model-identity invalidation, and multi-stream resume mechanics, see [Speculative Decoding and Prefix Resume](#3.3).

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

# Page: Patch Series

# Patch Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/0001-ptq1-fast-path-and-rowsplit.patch](patches/0001-ptq1-fast-path-and-rowsplit.patch)
- [patches/0002-k6-decode-state-fusions.patch](patches/0002-k6-decode-state-fusions.patch)
- [patches/0003-x1-speculation.patch](patches/0003-x1-speculation.patch)
- [patches/0004-x2-multistream.patch](patches/0004-x2-multistream.patch)
- [patches/0006-tool-turn-checkpoints.patch](patches/0006-tool-turn-checkpoints.patch)
- [patches/apply.sh](patches/apply.sh)
- [tests/test_patch_failure.py](tests/test_patch_failure.py)

</details>



## Purpose and Scope
This page details the patch series infrastructure used by `openset-llm` to modify a pinned `llama.cpp` checkout at commit `e3de715`. The engine relies on a sequence of 10 targeted patches (`0001` through `0010`) combined with hand-written SIMD and ternary matrix-multiplication kernels. These modifications introduce high-performance PTQ1 ternary paths, graph fusions (K6, X1, X2), adaptive speculative decoding, tool-turn context checkpoints, prefix state resume on disk, custom attention kernels, low-bit KV types (`kv5`, `kv6`, `q8_K`), and robust multi-resume handling.

Sources: `patches/apply.sh:1-21`()

---

## 1. The Patch Pipeline and `apply.sh` Execution

The patch pipeline is orchestrated by `patches/apply.sh`. The script is idempotent: it resets target files in the target `llama.cpp` directory via `git checkout` before copying fresh header and inline kernel files from the repository's `kernels/` directory into `ggml/src/ggml-cpu/`, and then sequentially applying each patch file (`00*.patch`).

```mermaid
graph TD
    Start["User invokes apply.sh"] --> CheckArgs["Verify checkout path arg provided"]
    CheckArgs --> CopyKernels["Copy kernels/* to ggml/src/ggml-cpu/"]
    CopyKernels --> GitReset["git checkout target files"]
    GitReset --> LoopPatches["For each patch in patches/00*.patch"]
    LoopPatches --> ApplyPatch["git apply patch"]
    ApplyPatch --> SuccessCheck{"Patch applies successfully?"}
    SuccessCheck -- Yes --> NextPatch["Proceed to next patch"]
    SuccessCheck -- No --> Abort["Exit with non-zero status & rollback"]
```
*Figure 1: Execution flow of `patches/apply.sh` showing kernel copying, repository resetting, and sequential patch application.*

Sources: `patches/apply.sh:21-31`()

---

## 2. Detailed Breakdown of Patches (0001–0010)

The patch series is divided into ten logical increments that layer performance optimizations, hardware-specific fusions, and state management enhancements onto `llama.cpp`.

### 0001: PTQ1 Fast Path and Row-Split Optimization
* **File:** `patches/0001-ptq1-fast-path-and-rowsplit.patch`
* **Implementation:** Wires `ptq1f_mul_mat` into `ggml_compute_forward_mul_mat` inside `ggml/src/ggml-cpu/ggml-cpu.c`. It also introduces `GGML_ROWSPLIT` thread-sharing logic for `concat` and `get_rows` operations in `ggml/src/ggml-cpu/ops.cpp` to prevent thread starvation when operating on small batch dimensions or recurrent states.
* **Key Symbols:** `ggml_compute_forward_mul_mat` [patches/0001-ptq1-fast-path-and-rowsplit.patch:11-21](), `ptq1f_mul_mat`, `ggml_rowsplit()` [patches/0001-ptq1-fast-path-and-rowsplit.patch:43-50]().

Sources: `patches/0001-ptq1-fast-path-and-rowsplit.patch:1-110`()

### 0002: K6 Decode-State Fusions
* **File:** `patches/0002-k6-decode-state-fusions.patch`
* **Implementation:** Implements plain-decode recurrent-state fusions governed by the `GGML_K6` environment variable bitmask. It inspects the computational graph during thread execution to fold normalization chains, GLU operations, sign chains, and gated delta net (GDN) updates in-place.
* **Key Symbols:** `ggml_k6_node` [patches/0002-k6-decode-state-fusions.patch:9-30](), `k6_mode()` [patches/0002-k6-decode-state-fusions.patch:43-47](), `k6_row_addr()` [patches/0002-k6-decode-state-fusions.patch:63-71]().

Sources: `patches/0002-k6-decode-state-fusions.patch:1-122`()

### 0003: X1 Speculation-Cycle Fusions
* **File:** `patches/0003-x1-speculation.patch`
* **Implementation:** Introduces AVX-512 VNNI specific speculation-cycle fusions (`ggml_x1_node`) targeting draft-head generation and tensor snapshot forwarding. If non-VNNI or non-AVX-512 hardware is detected, nodes fall through directly to the K6 execution path.
* **Key Symbols:** `ggml_x1_node` [patches/0003-x1-speculation.patch:9-10](), `x1_mode()` [patches/0003-x1-speculation.patch:36-40](), `x1_gdn_rows_chunk()` [patches/0003-x1-speculation.patch:110-115]().

Sources: `patches/0003-x1-speculation.patch:1-115`()

### 0004: X2 Multi-Stream Decode
* **File:** `patches/0004-x2-multistream.patch`
* **Implementation:** Implements multi-stream ternary matrix multiplication (`x2_panel2_nt`), processing multiple activation columns (sequences) across two panels simultaneously per core using AVX-512 instructions (`_mm512_dpbusd_epi32`).
* **Key Symbols:** `x2_panel2_nt()` [patches/0004-x2-multistream.patch:24-62](), `GGML_X2` [patches/apply.sh:9-9]().

Sources: `patches/0004-x2-multistream.patch:1-85`(), `patches/apply.sh:9-9`()

### 0005: Adaptive Speculation Depth
* **File:** `patches/apply.sh` (Patch `0005-*.patch`)
* **Implementation:** Enables adaptive draft depth bound management based on acceptance rates when `LLAMA_SPEC_ADAPT=1` is configured.
* **Key Symbols:** `LLAMA_SPEC_ADAPT` [patches/apply.sh:10-10]().

Sources: `patches/apply.sh:10-10`()

### 0006: Tool-Turn Context Checkpoints
* **File:** `patches/0006-tool-turn-checkpoints.patch`
* **Implementation:** Modifies chat span handling in `common/chat.h` so that tool-execution results (`COMMON_CHAT_ROLE_TOOL`) are treated equivalently to user turns (`COMMON_CHAT_ROLE_USER`), enabling proper context checkpointing and prefix state resumption after tool calls.
* **Key Symbols:** `is_user_start()` [patches/0006-tool-turn-checkpoints.patch:7-13](), `last_user_message_pos()` [patches/0006-tool-turn-checkpoints.patch:16-22]().

Sources: `patches/0006-tool-turn-checkpoints.patch:1-23`()

### 0007: Prefix State Resume
* **File:** `patches/apply.sh` (Patch `0007-*.patch`)
* **Implementation:** Adds disk-backed prefix state caching and restoration routines controlled via `LLAMA_RESUME_DIR`, allowing sessions to resume from saved prompt states without re-evaluating context tokens.
* **Key Symbols:** `LLAMA_RESUME` [patches/apply.sh:12-13]().

Sources: `patches/apply.sh:12-13`()

### 0008: Fast Attention Kernel and Q8_K KV Type
* **File:** `patches/apply.sh` (Patch `0008-*.patch`)
* **Implementation:** Introduces `kernels/attn-fast.inc` for `FLASH_ATTN_EXT` acceleration and adds `q8_K` as an opt-in INT8 KV cache type.
* **Key Symbols:** `GGML_ATTN` [patches/apply.sh:14-15]().

Sources: `patches/apply.sh:14-15`()

### 0009: KV5 and KV6 Compact KV Cache Types
* **File:** `patches/apply.sh` (Patch `0009-*.patch`)
* **Implementation:** Introduces 5-bit (`kv5`) and 6-bit (`kv6`) row-quantized KV cache types defined in `kernels/kvq.h`, read directly by `attn-fast.inc` via CLI flags (`serve --kv6`, `serve --kv5`).
* **Key Symbols:** `kernels/kvq.h` [patches/apply.sh:16-17]().

Sources: `patches/apply.sh:16-17`()

### 0010: Multi-Resume and Sealed State Files
* **File:** `patches/apply.sh` (Patch `0010-*.patch`)
* **Implementation:** Implements prefix-only resume mode (`LLAMA_RESUME_PREFIX_ONLY=1`) for `serve --multi`, bypassing RAM checkpoints by loading state files directly from disk. Additionally, state files are sealed with a trailing signature; truncated files are automatically rewritten rather than crashing the server instance.
* **Key Symbols:** `LLAMA_RESUME_PREFIX_ONLY` [patches/apply.sh:18-20]().

Sources: `patches/apply.sh:18-20`()

---

## 3. Failure Handling, Idempotency, and Testing

To ensure stability across updates, patch application failures are strictly tested. If any patch fails to apply cleanly (e.g., due to an unexpected upstream mismatch), `apply.sh` stops immediately, leaving the working tree unmodified.

```mermaid
graph TD
    TestStart["test_first_failed_patch_stops_the_series"] --> SetupFixture["Initialize temp git repo with dummy files"]
    SetupFixture --> InjectBadPatch["Write invalid patch 0001-invalid.patch"]
    InjectBadPatch --> RunApply["Execute sh patches/apply.sh on engine source"]
    RunApply --> AssertFailure{"Return code != 0?"}
    AssertFailure -- Yes --> AssertRollback["Verify source files unchanged (e.g., common/chat.h)"]
    AssertRollback --> AssertHalt["Verify subsequent patches (0002) not applied"]
    AssertHalt --> TestPass["Test passes successfully"]
```
*Figure 2: Data flow and assertion pipeline for patch failure handling as implemented in `tests/test_patch_failure.py`.*

Sources: `tests/test_patch_failure.py:11-40`()

---

# Page: SIMD Kernels (PTQ1, attention, KV quant)

# SIMD Kernels (PTQ1, attention, KV quant)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/attn-fast.inc](kernels/attn-fast.inc)
- [kernels/kvq.h](kernels/kvq.h)
- [kernels/ptq1-common.h](kernels/ptq1-common.h)
- [kernels/ptq1-drop.h](kernels/ptq1-drop.h)
- [kernels/ptq1-fast.inc](kernels/ptq1-fast.inc)
- [kernels/ptq1-panel.inc](kernels/ptq1-panel.inc)
- [kernels/ptq1-vbmi.inc](kernels/ptq1-vbmi.inc)
- [kernels/x1-q4k.inc](kernels/x1-q4k.inc)
- [patches/0008-attention-kernel.patch](patches/0008-attention-kernel.patch)
- [patches/0009-kvq-types.patch](patches/0009-kvq-types.patch)
- [scripts/verify-dispatch.sh](scripts/verify-dispatch.sh)
- [tests/kernel_avx2.c](tests/kernel_avx2.c)
- [tests/test_attention_concurrent_graphs.py](tests/test_attention_concurrent_graphs.py)
- [tests/test_attention_workspace.py](tests/test_attention_workspace.py)
- [tests/test_kernel_avx2.py](tests/test_kernel_avx2.py)
- [tests/test_kernel_tables.py](tests/test_kernel_tables.py)

</details>



## Purpose and Scope
This page documents the low-level SIMD kernels and quantization headers that enable CPU-only inference of ternary models (e.g., 27B parameters) within strict memory and performance constraints. The implementation covers PrismML PTQ1_0 ternary weight decompression and matrix multiplication (`kernels/ptq1-fast.inc`, `kernels/ptq1-avx2.inc`, `kernels/ptq1-vbmi.inc`), fused flash attention (`kernels/attn-fast.inc`), and low-bit KV cache quantization (`kernels/kvq.h`). It also details dispatch verification scripts and test suites used to guarantee numerical exactness and thread safety across architectures.

---

## 1. PTQ1 Ternary Weight and Activation Kernels (`kernels/ptq1-*.inc`)

The stock GGUF `PTQ1_0` weight format packs ternary weights (-1, 0, 1) in base-3 representations. The optimization pipeline replaces scalar per-token dequantization with CPU-friendly re-layout and vectorised dot products. 

When enabled via `GGML_PTQ1_FAST` (default mode 7), weight tensors are re-laid out on first use so that 64-trit steps align with 64 contiguous activation elements [kernels/ptq1-fast.inc:1-16](). Activations are quantized using Q8_0-identical integer math but stored in a planar layout with per-32 scales pre-expanded to vector registers [kernels/ptq1-fast.inc:127-149]().

Depending on the instruction set available, execution dispatches to:
* **AVX2 Paths (`kernels/ptq1-avx2.inc`)**: Utilizes `vpmaddubsw` dot products for 256-bit registers.
* **AVX-512 VBMI Paths (`kernels/ptq1-vbmi.inc`)**: Uses bit-aligned field extractions via `vpmultishiftqb` and `vpermb`, reducing uop count for trit decoding [kernels/ptq1-vbmi.inc:1-27]().

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space: PTQ1 Pipeline"]
    A["TernaryWeightsRaw"] -->|"ptq1f_unpack_block"| B["ptq1f_repack_rows"]
    B -->|"PackedPanels"| C["ptq1a_panels"]
    D["ActivationTokens"] -->|"ptq1f_quantize_col"| E["PlanarInt8Buffer"]
    E -->|"ptq1a_gemm"| F["OutputMatrix"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: `kernels/ptq1-fast.inc`, `kernels/ptq1-avx2.inc`, `kernels/ptq1-vbmi.inc`, `kernels/ptq1-common.h`*

---

## 2. Fused Attention Kernel (`kernels/attn-fast.inc`)

The fused CPU attention implementation (`kernels/attn-fast.inc`) intercepts `GGML_OP_FLASH_ATTN_EXT` calls to provide online streaming softmax without materialising full attention matrices [kernels/attn-fast.inc:1-10](). 

### Chunking and Canonical Order
Keys are divided into absolute chunks of `ATTNF_CHUNK` (1024 keys), and each chunk is further divided into absolute tiles of `ATTNF_T` (32 keys) [kernels/attn-fast.inc:35-36](). Chunk partials (maximum, sum, unnormalised value sum) are accumulated in ascending order using `attnf_merge()`, ensuring thread-independent bit-identical results [kernels/attn-fast.inc:11-15]().

### Thread Workspace Management
Worker threads acquire isolated thread-local workspaces via `attnf_ws_get()`, preventing race conditions during concurrent graph evaluations [kernels/attn-fast.inc:82-100](). The workspace owner struct (`attnf_ws_owner`) automatically frees aligned allocations upon thread exit [kernels/attn-fast.inc:72-80]().

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space: Attention Pipeline"]
    Q["QueryTensor"] -->|"attnf_q_prepare"| W["attnf_ws"]
    K["KeyCacheRow"] -->|"attnf_range"| W
    W -->|"attnf_merge"| S["OnlineSoftmaxStream"]
    S -->|"Accumulator"| O["OutputTensor"]

    style Q fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style W fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
```
*Sources: `kernels/attn-fast.inc`, `patches/0008-attention-kernel.patch`*

---

## 3. Low-Bit KV Quantization (`kernels/kvq.h`)

To minimize memory bandwidth during decoding, `kernels/kvq.h` implements 4-bit, 5-bit, and 6-bit KV cache row quantization (`GGML_TYPE_KV4`, `GGML_TYPE_KV5`, `GGML_TYPE_KV6`) [kernels/kvq.h:1-8]().

### Lloyd-Max Levels
Values are mapped using precomputed Lloyd-Max quantization tables for unit Gaussian distributions (`KVQ_LV4`, `KVQ_LV5`, `KVQ_LV6`) [kernels/kvq.h:14-17](). Each block consists of an `f32` scaling gain followed by packed bitfields representing 256 token-head values [kernels/kvq.h:2-3]().

* **`quantize_row_kv4`**: Quantizes via 4-bit indices [kernels/kvq.h:51-51]().
* **`quantize_row_kv5`**: Quantizes via 5-bit indices [kernels/kvq.h:52-52]().
* **`quantize_row_kv6`**: Quantizes via 6-bit indices [kernels/kvq.h:53-53]().

*Sources: `kernels/kvq.h`, `patches/0009-kvq-types.patch`*

---

## 4. Dispatch Verification and Kernel Test Suite

Numerical accuracy and CPU feature fallback are continuously validated through automated harnesses and unit tests:

* **`scripts/verify-dispatch.sh`**: Exercises multiple CPU feature variants (AVX-512, VBMI, AVX2, and fallback paths) to verify that token outputs remain bit-exact across configurations [scripts/verify-dispatch.sh:1-83]().
* **`tests/test_attention_concurrent_graphs.py`**: Verifies thread safety and independent workspace isolation during concurrent attention executions [tests/test_attention_concurrent_graphs.py:10-96]().
* **`tests/test_attention_workspace.py`**: Tests workspace lifecycle management to ensure worker exits cleanly release cached allocations [tests/test_attention_workspace.py:10-68]().
* **`tests/test_kernel_avx2.py` / `tests/kernel_avx2.c`**: Compiles AVX2 and VNNI kernels against scalar references to confirm zero-tolerance difference vectors (`max |diff| == 0`) [tests/kernel_avx2.c:1-138](), [tests/test_kernel_avx2.py:1-58]().

*Sources: `scripts/verify-dispatch.sh`, `tests/test_attention_concurrent_graphs.py`, `tests/test_attention_workspace.py`, `tests/kernel_avx2.c`, `tests/test_kernel_avx2.py`, `tests/test_kernel_tables.py`*

---

# Page: Speculative Decoding and Prefix Resume

# Speculative Decoding and Prefix Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/x1-draft-ids.txt](data/x1-draft-ids.txt)
- [patches/0005-adaptive-speculation.patch](patches/0005-adaptive-speculation.patch)
- [patches/0007-resume.patch](patches/0007-resume.patch)
- [patches/0010-multi-resume.patch](patches/0010-multi-resume.patch)
- [tests/test_adaptive_depth_bounds.py](tests/test_adaptive_depth_bounds.py)
- [tests/test_resume_lora.py](tests/test_resume_lora.py)
- [tests/test_resume_model_identity.py](tests/test_resume_model_identity.py)
- [tests/test_resume_publication.py](tests/test_resume_publication.py)

</details>



## Purpose and Scope

This page details the implementation of speculative decoding enhancements and persistent prefix state management within the `openset-llm` inference engine. Specifically, it covers Multi-Token Prediction (MTP) draft head integration, adaptive speculation depth bounds (`patches/0005-adaptive-speculation.patch`), disk-backed prefix caching under `~/.openset-llm/state` (`patches/0007-resume.patch`), LoRA and model-identity cache invalidation (`tests/test_resume_lora.py`, `tests/test_resume_model_identity.py`), and robust multi-stream resume logic using trailer seals (`patches/0010-multi-resume.patch`).

---

## 1. Multi-Token Prediction (MTP) Draft Heads and X1 Speculation

The speculative decoding architecture employs auxiliary draft heads (X1/X2 mechanisms) to generate candidate tokens ahead of the target model (`ctx_tgt`). Candidate token IDs are constrained or guided by predefined draft token lists stored in configuration assets [data/x1-draft-ids.txt:1-686]().

Server context integration hooks interact directly with the C API for draft list validation and fullness state:
- `llama_x1_draft_list_ready()` checks whether the draft list is populated [patches/0007-resume.patch:19]()
- `llama_x1_draft_list_has(int32_t t)` verifies membership of token `t` [patches/0007-resume.patch:20]()
- `llama_x1_draft_set_full(int full)` adjusts the speculation aggressiveness [patches/0007-resume.patch:21]()

Sources: `patches/0007-resume.patch`, `data/x1-draft-ids.txt`

---

## 2. Adaptive Speculation Depth Bounds

To maximize tokens-per-second performance across varying prompt complexities, `openset-llm` implements an adaptive speculation controller within `server_slot` (`patches/0005-adaptive-speculation.patch`). 

### State Tracking and Controller Fields
The controller maintains performance metrics per draft depth (0 through 8) inside each slot:
- `adapt_dmax`: Upper bound on draft depth (`--spec-draft-n-max`) [patches/0005-adaptive-speculation.patch:12]()
- `adapt_d_step`: Depth requested for the step currently in flight (`-1` for none, `0` for plain) [patches/0005-adaptive-speculation.patch:13]()
- `adapt_t_step`: Timestamp via `ggml_time_us()` when the step's draft was dispatched [patches/0005-adaptive-speculation.patch:14]()
- `adapt_ms[9]`: Exponential Moving Average (EMA) of millisecond cost per step by depth [patches/0005-adaptive-speculation.patch:15]()
- `adapt_n[9]`: Frequency counts for observed steps per depth [patches/0005-adaptive-speculation.patch:16]()
- `adapt_hist`: Sliding window history of `(depth drafted, tokens accepted)` pairs [patches/0005-adaptive-speculation.patch:19]()

### Key Functions
- `adapt_reset()`: Clears sliding windows and logs execution diagnostics if `adapt_log()` is enabled [patches/0005-adaptive-speculation.patch:30-40]().
- `adapt_record(int d, int a)`: Computes wall-time delta for the completed step, updates the EMA vector `adapt_ms`, and appends the outcome to `adapt_hist` [patches/0005-adaptive-speculation.patch:43-54]().
- `adapt_choose()`: Evaluates acceptance probability via Beta priors and cost expectations to select the optimal depth for the next generation step [patches/0005-adaptive-speculation.patch:56-91]().

```mermaid
graph TD
    A["Prompt Request"] --> B["server_slot::get_n_draft_max"]
    B --> C["server_slot::adapt_choose"]
    C --> D["Draft Execution"]
    D --> E["server_slot::adapt_record"]
    E --> F["EMA Cost & History Update"]
```
*Figure 1: Adaptive Speculation Data Flow Mapping.*

Sources: `patches/0005-adaptive-speculation.patch`, `tests/test_adaptive_depth_bounds.py`

---

## 3. Disk Prefix State Management in `~/.openset-llm/state`

Prefix caching avoids redundant prefill computations by serializing attention KV caches, recurrent states, and draft states to disk (`patches/0007-resume.patch`).

### Environment Descriptors and Hashing
Prefix files are mapped using 64-bit FNV hashing (`rsm_fnv`) combined with an environment descriptor (`rsm_env_desc`). The key accounts for:
- Model path, file size, modification timestamp, and an FNV hash of the model's first MiB (`head=`) [patches/0007-resume.patch:97-107]()
- Binary execution environment via `/proc/self/exe` size and mtime (`exe=`) [patches/0007-resume.patch:110-114]()
- KV cache quantization configurations (`ctk`, `ctv`, `fa`, `dft`) [patches/0007-resume.patch:116]()
- Relevant `GGML_`, `LLAMA_`, and `X1_` environment variables [patches/0007-resume.patch:119-125]()

### Page Cache Hygiene
Because prefix state files can be large on resource-constrained 8GB hosts, newly written files explicitly purge page cache entries using `rsm_drop_cache()` to prevent evicting hot model weights [patches/0007-resume.patch:135-138]().

```mermaid
graph TD
    A["Prompt Tokens"] --> B["rsm_hash"]
    B --> C["rsm_env_desc"]
    C --> D["rsm_path Prefix File"]
    D --> E["rsm_drop_cache"]
```
*Figure 2: Disk Prefix State Serialization Flow.*

Sources: `patches/0007-resume.patch`

---

## 4. LoRA and Model-Identity Invalidation

To guarantee correctness when adapters or underlying weights change, strict validation rules prevent cross-contamination of cached states (`tests/test_resume_lora.py`, `tests/test_resume_model_identity.py`).

- **LoRA Isolation**: Active LoRA adapters (`slot.lora`) with non-zero scaling factors bypass the base-model disk cache namespace to avoid loading polluted attention states [tests/test_resume_lora.py:82-97]().
- **Model Identity Invalidation**: Modifying weights without updating file size (e.g., in-place header/weight alteration) updates modification timestamps and invalidates the FNV head hash, forcing a cache miss [tests/test_resume_model_identity.py:40-54]().

Sources: `tests/test_resume_lora.py`, `tests/test_resume_model_identity.py`

---

## 5. Multi-Stream Resume and Sealed Files

To support multi-stream setups (`serve --multi`) without maintaining persistent RAM checkpoints, `patches/0010-multi-resume.patch` introduces trailer-sealed disk prefix files.

### Sealing Mechanism
Completed state files are appended with a 16-byte cryptographic-style trailer (`RSM_SEAL` magic bytes followed by the payload length `n`) [patches/0010-multi-resume.patch:25-34]().
- `rsm_sealed(const std::string & path)` verifies that a state file possesses a valid trailing seal before loading it [patches/0010-multi-resume.patch:35-46]().
- Truncated writes (due to disk full events or interrupted copies) fail verification and trigger cleanup (`std::filesystem::remove`), preventing the server from loading corrupted state files [patches/0010-multi-resume.patch:91-93]().

Sources: `patches/0010-multi-resume.patch`, `tests/test_resume_publication.py`

---

# Page: Runtime: serve and start

# Runtime: serve and start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve](serve)
- [start](start)
- [tests/test_serve_decimal.py](tests/test_serve_decimal.py)
- [tests/test_serve_range.py](tests/test_serve_range.py)
- [tests/test_start_options.py](tests/test_start_options.py)

</details>



## Purpose and Scope

The runtime layer of `openset-llm` provides robust wrapper scripts around the underlying `llama-server` engine, facilitating inference execution, parameter safety validation, multi-stream allocation, and seamless web UI initialization. This page offers a high-level overview of the launcher wrappers (`serve` and `start`), their configuration flags, and integer validation pipelines.

For deep technical details, flag reference ranges, and launcher mechanics, refer to the child pages:
- [./serve Flags and Validation](#4.1)
- [./start Launcher and Web UI](#4.2)

```mermaid
graph TD
    User["User Command ./start"] --> StartScript["Launcher Wrapper (start)"]
    StartScript --> CheckInstall{"Binary and Model Exist?"}
    CheckInstall -- "No" --> InstallScript["install.sh"]
    CheckInstall -- "Yes" --> PollHealth["Readiness Polling (/health)"]
    PollHealth --> OpenBrowser["Browser Launch (xdg-open / wslview)"]
    PollHealth --> ExecServe["Process Replacement (exec serve)"]
    ExecServe --> ServeScript["Engine Wrapper (serve)"]
    ServeScript --> LlamaServer["Engine Binary (llama-server)"]
```
Sources: [serve:1-110](), [start:1-44]()

---

## Launcher Architecture and Execution Flow

The runtime utilities are designed for zero-friction deployment on resource-constrained hardware. The `start` script [start:1-44]() acts as an entry point for end users, ensuring that required model files and engine binaries are present [start:19-22]() before handing control over to `serve` [serve:1-212] via process replacement (`exec`) [start:43-44](). 

```mermaid
graph TD
    CLI["CLI Arguments (--ctx, --multi, --threads)"] --> ServeParsing["Option Parsing Loop (serve)"]
    ServeParsing --> NumericSanity["Leading Zero Strip & Decimal Check"]
    NumericSanity --> BoundsCheck{"Exceeds 2147483647?"}
    BoundsCheck -- "Yes" --> ExitError["Exit with Error Code 2"]
    BoundsCheck -- "No" --> Validated["Safe Integer Assignment"]
    Validated --> TestCoverage["Tested by test_serve_range.py & test_serve_decimal.py"]
```
Sources: [serve:28-73](), [tests/test_serve_range.py:11-60](), [tests/test_serve_decimal.py:11-33]()

---

## Sub-Topics and Child Pages

### `./serve Flags and Validation`
The `serve` script handles configuration parsing, flag normalization, memory-budget enforcement, and multi-stream context allocation before invoking `llama-server`. It implements strict input sanitization to prevent octal interpretation errors and integer overflows.

For complete coverage of context bounds, quantization caches (`--kv8`, `--kv6`, `--kv5`), speculative decoding flags, and parsing test suites, see [./serve Flags and Validation](#4.1).

Sources: [serve:1-110](), [tests/test_serve_range.py:11-60](), [tests/test_serve_decimal.py:11-33]()

### `./start Launcher and Web UI`
The `start` script manages the first-run installation bootstrap, background readiness probing against the server's `/health` endpoint, cross-platform web browser launching, and terminal signal handling.

For details on readiness polling intervals, `--host` and `--no-webui` options, build-from-source pathways, and smoke test integration, see [./start Launcher and Web UI](#4.2).

Sources: [start:1-44](), [tests/test_start_options.py:12-54]()

---

# Page: ./serve Flags and Validation

# ./serve Flags and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve](serve)
- [tests/test_serve_decimal.py](tests/test_serve_decimal.py)
- [tests/test_serve_range.py](tests/test_serve_range.py)

</details>



## Purpose and Scope
This page details the implementation, validation logic, and argument handling of the `./serve` launcher script [serve:1-212] and its associated test suite ([tests/test_serve_range.py:11-57](), [tests/test_serve_decimal.py:11-30]()). `./serve` acts as an orchestration and safety wrapper around `llama-server`, configuring execution parameters, thread counts, context window bounds, multi-stream parallel decoding (`--multi`), attention cache quantization (`--kv8`, `--kv6`, `--kv5`), and speculative decoding depth on resource-constrained hardware.

---

## Flag Architecture and Parsing Logic

The `./serve` script accepts a comprehensive set of CLI flags designed to tune inference performance, memory consumption, and API behavior [serve:4-21]. Argument parsing is implemented using a `while` loop that inspects `[ $# -gt 0 ]` and advances through positional arguments [serve:28-52]. 

The core flags parsed by the script include:
*   **Networking & Concurrency:** `--host`, `--port`, `--threads`, `--multi` [serve:31-35]
*   **Context & Reasoning:** `--ctx`, `--think` [serve:33,39]
*   **Speculative Decoding:** `--no-spec`, `--spec`, `--no-x1`, `--spec-adapt`, `--spec-depth` [serve:36-41]
*   **Cache Quantization & Precision:** `--fl128`, `--kv8`, `--kv6`, `--kv5` [serve:42-44]
*   **State & UI:** `--no-resume`, `--no-webui` [serve:45-46]
*   **Raw Passthrough:** `--` to pass arbitrary extra flags directly to `llama-server` [serve:47]

```mermaid
graph TD
    sub5[""CLIInputArgs""] --> parseLoop[""serve:whileLoop""]
    parseLoop --> valCheck[""serve:NumericValidation""]
    valCheck --> multiCheck[""serve:MultiStreamCheck""]
    multiCheck --> argBuild[""serve:BuildLlamaServerArgs""]
    
    sub5 -.-> |"--host / --port"| parseLoop
    sub5 -.-> |"--ctx / --threads"| parseLoop
    sub5 -.-> |"--multi / --spec-depth"| parseLoop
    
    valCheck --> |"Octal Sanitization"| octSanit[""serve:StripLeadingZeros""]
    valCheck --> |"Overflow Check"| ovfCheck[""serve:CheckInt32Bound""]
    
    multiCheck --> |"--multi >= 2"| mMode[""serve:ConfigureX2MultiStream""]
    multiCheck --> |"Single Stream"| sMode[""serve:ConfigureSingleStream""]
```
*Sources: [serve:28-102]()*

---

## Numeric Parsing, Decimal/Octal Safety, and Integer Bounds

Bash arithmetic treats strings with leading zeros (e.g., `0008`) as octal numbers, which can lead to unexpected parsing bugs or invalid option propagation to `llama-server`. Furthermore, inputs must be bounded to prevent 32-bit signed integer overflows in downstream C++ binaries.

To guarantee correct decimal interpretation, `./serve` implements a sanitization pass over numeric arguments (`PORT`, `THREADS`, `CTX`, `MULTI`, `DEPTH`) [serve:61-73]:
1. Strips leading zeros using shell parameter expansion: `numeric_value=${numeric_value#"${numeric_value%%[!0]*}"}` [serve:64].
2. Defaults empty strings back to `0` [serve:65].
3. Validates that the length and value do not exceed the signed 32-bit integer limit (`2147483647`) [serve:68-71].

```mermaid
graph TD
    rawInput[""RawCLIArgString""] --> stripZeros[""serve:ParameterExpansionStrip""]
    stripZeros --> lenCheck[""serve:LengthCheckGT10""]
    lenCheck -->|"Length == 10"| valCompare[""serve:LexicographicalCompare2147483647""]
    lenCheck -->|"Length < 10"| safeInt[""ValidDecimalInteger""]
    valCompare -->|"Exceeds Limit"| errExit[""Exit2Error""]
    valCompare -->|"Within Limit"| safeInt
    
    safeInt --> passArgs[""llama-server""]
```
*Sources: [serve:61-73]()*

### Range and Decimal Test Suites
The validation logic is tested extensively by two standalone test modules:
*   `tests/test_serve_range.py`: Validates that unrepresentable numbers exceeding `2147483648` correctly trigger an error return code (`2`), checks total context overflow when combined with `--multi`, and ensures zero-context preserves engine defaults [tests/test_serve_range.py:28-57].
*   `tests/test_serve_decimal.py`: Verifies zero-padded options like `--ctx 0008`, `--multi 02`, `--threads 0002`, and `--port 08080` correctly resolve via decimal arithmetic [tests/test_serve_decimal.py:12-30].

*Sources: [tests/test_serve_range.py:1-60](), [tests/test_serve_decimal.py:1-33]()*

---

## Multi-Stream (`--multi`) and Memory/Context Calculations

When `--multi N` ($N \ge 2$) is specified, the server runs multiple streams sharing a single pass over model weights (X2 execution mode) [serve:75-92]:
*   **Speculation Disabling:** Speculative decoding is automatically turned off (`SPEC=0`) because X1/MTP combined with X2 remains untested [serve:79-80].
*   **Context Scaling:** `--ctx` defines the per-stream context. The total context passed to `llama-server` via `-c` is calculated as `CTX_TOTAL = CTX * MULTI` [serve:83].
*   **Boundary Enforcement:** `--multi` is capped at a maximum of 8 streams, with warnings issued for values $>6$ due to physical RAM constraints on 8GB hardware hosts [serve:77-78]. Total context times multi (`CTX * MULTI`) cannot exceed `2147483647` [serve:82].
*   **Prefix Resume Mode:** When `RESUME=1` and `--multi` is active, `RESUME_MODE` switches to `prefix`, writing the state at the end of the system prompt to disk once for shared stream loading [serve:91].

*Sources: [serve:75-102]()*

---

## Attention Quantization (`--kv8`, `--kv6`, `--kv5`) and Speculation Controls

To fit larger context windows within strict memory budgets (such as 8GB RAM environments), `./serve` supports experimental attention cache quantization flags [serve:15-18]:
*   `--kv8`: Int8 attention cache (reduces cache memory by ~43%, aiding long prompts) [serve:18].
*   `--kv6` / `--kv5`: 6-bit or 5-bit attention cache (reduces cache to 38% / 32% of default size, allowing speculation up to 12k/16k context or plain decoding up to 32k/64k) [serve:15-17]. Mutual exclusivity between `--kv8`, `--kv6`, and `--kv5` is strictly enforced [serve:44].
*   `--spec-adapt` & `--spec-depth`: Controls adaptive draft depth behavior, setting dynamic speculative bounds (defaulting to 3, or 5 on hardware with $\ge 12$ GB RAM) [serve:20].

*Sources: [serve:15-20](), [serve:43-44]*

---

## Sources
*   `serve` [serve:1-212]
*   `tests/test_serve_range.py` [tests/test_serve_range.py:1-60]
*   `tests/test_serve_decimal.py` [tests/test_serve_decimal.py:1-34]

---

# Page: ./start Launcher and Web UI

# ./start Launcher and Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [start](start)
- [tests/test_start_options.py](tests/test_start_options.py)

</details>



## Purpose and Scope

The `./start` script serves as the primary, zero-friction user entry point for launching the `openset-llm` inference server and its accompanying web interface [start:2-3](). Its responsibilities include detecting missing installation artifacts on first invocation, triggering provisioning, parsing network binding options, executing asynchronous readiness polling via HTTP probes, opening the default system browser upon successful startup, and transferring process ownership directly to `./serve` via shell replacement (`exec`) [start:10-44]().

This page details the implementation of the launcher, its integration with option testing, and its relation to downstream smoke testing utilities.

Sources: [start:1-44]()

---

## Launcher Architecture and Flow (`start`)

The launcher executes an environment initialization and configuration parsing cycle before handing off control. The configuration parses arguments for custom binding hosts, ports, and headless operation modes [start:10-17]().

### Initialization and First-Run Provisioning

Upon execution, `./start` resolves its installation prefix, defaulting to `$HOME/.openset-llm` unless overridden by the `OPENSET_LLM_HOME` environment variable [start:8-9](). It performs a filesystem guard check to ensure that both the compiled binary `bin/llama-server` and the ternary weights `models/model.gguf` exist [start:19](). If either artifact is missing, it triggers an unprompted installation by executing `install.sh` [start:20-21]().

```mermaid
graph TD
    subgraph "Natural Language Space: First-Run Provisioning"
        StartInvok["User Invokes ./start"] --> CheckFiles{"Artifacts Exist?\nbin/llama-server & model.gguf"}
        CheckFiles -- "No" --> RunInstall["Execute install.sh"]
        RunInstall --> Proceed["Proceed to Server Bind"]
        CheckFiles -- "Yes" --> Proceed
    end
    subgraph "Code Entity Space"
        StartScript["start:19"] --> CheckCond["[ -x prefix/bin/llama-server ] && [ -f prefix/models/model.gguf ]"]
        CheckCond -- "False" --> InstallScript["bash install.sh (start:21)"]
        InstallScript --> ServeExec["bash serve (start:44)"]
        CheckCond -- "True" --> ServeExec
    end
    StartInvok --> StartScript
    RunInstall --> InstallScript
    Proceed --> ServeExec
```
Sources: [start:1-44]()

### URL Normalization and Process Handoff

After validating dependencies, the launcher normalizes the target host IP for browser display (e.g., converting wildcard addresses `0.0.0.0` to `127.0.0.1` and `::` to bracketed `[::1]`) [start:23-25](). It spawns a background subshell to poll the server's health endpoint while the main process executes the core server wrapper (`./serve`) using `exec`, replacing the shell process with `llama-server` [start:34-44](). This ensures that signals like `SIGINT` (Ctrl+C) propagate correctly to the underlying server without leaving orphaned processes [start:43]().

Sources: [start:1-44]()

---

## Readiness Polling and Web UI Integration

When web UI mode is enabled (`--webui=1`, the default), the background subshell loops for up to 600 iterations (1-second intervals) checking the `/health` endpoint via `curl` [start:10](), [start:34-41]().

```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant Launcher as "start (Background Poller)"
    participant Server as "serve / llama-server"
    participant Browser as "System Browser (xdg-open/wslview)"

    User->>Launcher: "./start [--host H] [--port P]"
    Launcher->>Server: "exec bash serve"
    loop Health Check (1 to 600s)
        Launcher->>Server: "curl -fsS http://HOST:PORT/health"
        Server-->>Launcher: "200 OK / Error"
    end
    Note over Launcher,Server: Server becomes healthy
    Launcher->>Browser: "open_page (xdg-open / wslview / explorer.exe)"
    Browser-->>User: "Opens Web UI URL"
```
Sources: [start:34-42]()

### Platform-Specific Browser Openers

The `open_page()` function detects the running environment to launch the web interface appropriately [start:27-33]():
1. **Linux Desktop**: Checks for `xdg-open` and an active `DISPLAY` or `WAYLAND_DISPLAY` session [start:28]().
2. **WSL (Windows Subsystem for Linux)**: Invokes `wslview` if present [start:29]().
3. **Native Windows / Git Bash**: Falls back to `explorer.exe` [start:30]().
4. **Headless / Fallback**: Prints a manual instruction to open the URL in a browser [start:32]().

Sources: [start:27-33]()

---

## Configuration Options and Testing

### Command-Line Flags

| Flag | Argument | Default | Description |
| :--- | :--- | :--- | :--- |
| `--host` | `HOST` | `127.0.0.1` | Network interface IP address to bind and probe [start:10](), [start:13]() |
| `--port` | `PORT` | `8080` | TCP port for the inference server [start:10](), [start:14]() |
| `--no-webui` | *none* | `1` (enabled) | Disables background polling, health probing, and automatic browser launch [start:10](), [start:15]() |

Sources: [start:10-17]()

### Option Unit Testing (`tests/test_start_options.py`)

The launcher options are verified via `tests/test_start_options.py`, which mocks environment directories, binaries, and network probes to assert correct behavior under specific flag combinations [start:12-44]().

- `test_explicit_loopback_bind_is_used_for_readiness`: Verifies that custom host parameters (e.g., `--host 127.0.0.2 --port 9000`) are correctly formatted into probe URLs and output messages [start:38-42]().
- `test_ipv6_wildcard_uses_bracketed_loopback`: Asserts that wildcard IPv6 bindings (`::`) translate correctly to bracketed loopback targets (`[::1]`) for `curl` probes [start:43-44]().
- `test_api_only_mode_does_not_open_or_probe_the_chat_page`: Confirms that passing `--no-webui` suppresses all health probing activity and browser automation [start:44]().

Sources: [tests/test_start_options.py:12-52]()

---

## Smoke Test Integration (`scripts/smoke-test.sh`)

Post-launch validation can be performed using `scripts/smoke-test.sh`, which executes a three-phase health and functional check against a running server instance [scripts/smoke-test.sh:1-35]():

1. **Health Probe**: Queries `$BASE_URL/health` to confirm server readiness [scripts/smoke-test.sh:14-16]().
2. **Model Endpoint Verification**: Queries `$BASE_URL/v1/models` and verifies the presence of the model data array [scripts/smoke-test.sh:18-20]().
3. **Chat Completion Smoke Inference**: Submits a short completion payload (`max_tokens: 16`, prompt `"ready"`) to `/v1/chat/completions` and measures round-trip latency [scripts/smoke-test.sh:22-34]().

```bash
# Example smoke test execution against custom port
bash scripts/smoke-test.sh http://127.0.0.1:8080
```
Sources: [scripts/smoke-test.sh:1-35]()

---

# Page: Benchmark Harness

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/measurement.md](.github/ISSUE_TEMPLATE/measurement.md)
- [bench/README.md](bench/README.md)
- [bench/jobs.sh](bench/jobs.sh)
- [bench/test_jobs_failures.py](bench/test_jobs_failures.py)

</details>



## Purpose and Scope

The `bench/` directory contains the complete harness used to generate the comparative performance benchmarks, regression analyses, and task-quality metrics for `openset-llm` [bench/README.md:1-5](). The harness coordinates multi-arm evaluations, server orchestration, prompt injection, long-context evaluation, agent replay sessions, and statistical reporting across heterogenous CPU nodes [bench/README.md:1-12, 46-54](). 

This parent page provides a high-level overview of the benchmark harness components—including measurement runners, grading pipelines, statistical reporting tools, and configuration datasets. For detailed technical specifications, implementation mechanics, and advanced command-line usage, refer to the child pages linked throughout this document.

Sources: [bench/README.md:1-54]()

---

## Benchmark Harness Architecture

The benchmark workflow is orchestrated via shell drivers (`jobs.sh` and `box.sh`) that invoke specialized Python runners and benchmark tools, storing outputs in localized result trees for downstream statistical analysis [bench/jobs.sh:2-22](), [bench/README.md:15-41]().

Title: "Benchmark Execution Pipeline"
```mermaid
graph TD
  box["box.sh setup"] --> jobs["jobs.sh <phase>"]
  jobs -->|lb| lb_bin["llama-bench"]
  jobs -->|short| bench2["bench2.py"]
  jobs -->|ctx| ctxrun["ctxrun.py"]
  jobs -->|replay| rrun["rrun.py"]
  jobs -->|multi| multi["multi.py"]
  jobs -->|quality| eval["evaluate.py"]
  bench2 --> res["~/res/ results tree"]
  ctxrun --> res
  rrun --> res
  multi --> res
  lb_bin --> res
  res --> analyze["analyze.py"]
  analyze --> out["Tables & headline.json"]
```
Sources: [bench/jobs.sh:2-22](), [bench/README.md:15-41]()

---

## 5.1 Runners: bench2, rrun, ctxrun, multi

The measurement runners handle distinct interaction paradigms with the inference server. `bench2.py` manages sequential server benchmarking with prompt block shuffling across multiple arms [bench/README.md:47](). `rrun.py` executes recorded agent replay sessions under multi-turn chat dynamics [bench/README.md:49](). `ctxrun.py` tests long-context prefill and decode behavior against synthetic haystack plans [bench/README.md:48](). Finally, `multi.py` interfaces with server multi-streaming capabilities (`--multi 4`) to measure aggregate throughput and per-stream stability [bench/README.md:50]().

For details on server orchestration, process-group hygiene, sampling threads, Server-Sent Events (SSE) replay, and multi-stream execution, see [Runners: bench2, rrun, ctxrun, multi](#5.1).

Sources: [bench/README.md:47-50]()

---

## 5.2 Grading: evaluate.py

Task-quality gates—such as GSM8K-40 and the 160 HumanEval/MBPP coding problem set—are evaluated using `evaluate.py` [bench/README.md:52]() in conjunction with task configuration datasets [bench/jobs.sh:20](). The grader extracts code fences from model generations, sanitizes Abstract Syntax Trees (AST), strips main guards, and executes generated code within sandboxed environments to calculate `pass` versus `pass_raw` metrics [bench/README.md:52]().

For details on fence extraction, AST sanitization, main-guard stripping, sandboxed execution, and metric computations, see [Grading: evaluate.py](#5.2).

Sources: [bench/jobs.sh:20](), [bench/README.md:52]()

---

## 5.3 Analysis and Reporting

Once measurement phases complete across target boxes, the raw result files are collected and processed by `analyze.py` [bench/README.md:37-41](). This analysis engine computes summary statistics, calculates percentile bootstrap confidence intervals over medians, flags regressions, handles box/arm pooling, and emits structured metrics including `headline.json` [bench/README.md:39-41]().

Title: "Statistical Analysis Flow"
```mermaid
graph TD
  raw_dirs["raw/<box>/ res/ directories"] --> analyze["analyze.py"]
  analyze --> boots["Bootstrap CIs of Medians"]
  analyze --> reg["Regression Detection"]
  boots --> md["Markdown Tables"]
  reg --> md
  analyze --> head["headline.json"]
```
Sources: [bench/README.md:37-41]()

For details on statistical formulas, bootstrap implementation, regression criteria, and reporting outputs, see [Analysis and Reporting](#5.3).

Sources: [bench/README.md:37-41]()

---

## 5.4 Benchmark Configs and Datasets

The harness relies on a robust collection of configuration files and prompt sets to drive evaluations [bench/README.md:46-54](). This includes arm definition files (`arms_*.json`), standardized prompt sets (`prompts24.jsonl`, `prompts_diag.jsonl`), context plans (`plan_*.jsonl`), and environment orchestration scripts (`box.sh`, `jobs.sh`, `quick.sh`) [bench/jobs.sh:1-22](), [bench/README.md:10-12, 46-54]().

For details on arm JSON structures, prompt schemas, plan file syntax, and job provisioning scripts, see [Benchmark Configs and Datasets](#5.4).

Sources: [bench/jobs.sh:1-22](), [bench/README.md:10-12, 46-54]()

---

# Page: Runners: bench2, rrun, ctxrun, multi

# Runners: bench2, rrun, ctxrun, multi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/bench2.py](bench/bench2.py)
- [bench/ctxrun.py](bench/ctxrun.py)
- [bench/multi.py](bench/multi.py)
- [bench/result_rows.py](bench/result_rows.py)
- [bench/rrun.py](bench/rrun.py)
- [bench/test_context_processes.py](bench/test_context_processes.py)
- [bench/test_evaluate_processes.py](bench/test_evaluate_processes.py)
- [bench/test_multi_errors.py](bench/test_multi_errors.py)
- [bench/test_multi_rounds.py](bench/test_multi_rounds.py)
- [bench/test_replay_main_cleanup.py](bench/test_replay_main_cleanup.py)
- [bench/test_replay_processes.py](bench/test_replay_processes.py)
- [bench/test_replay_readiness.py](bench/test_replay_readiness.py)
- [bench/test_replay_stream_completion.py](bench/test_replay_stream_completion.py)
- [bench/test_result_resume.py](bench/test_result_resume.py)
- [bench/test_sampler_cleanup.py](bench/test_sampler_cleanup.py)
- [bench/test_server_processes.py](bench/test_server_processes.py)
- [bench/test_server_restart.py](bench/test_server_restart.py)

</details>



## Purpose and Scope
This page details the benchmark runners and harness orchestrators located in `bench/`: `bench2.py` [bench/bench2.py:1-163](), `rrun.py` [bench/rrun.py:1-188](), `ctxrun.py` [bench/ctxrun.py:1-169](), and `multi.py` [bench/multi.py:1-89](). These tools manage server lifecycles, process-group hygiene, concurrent stream execution, server-sent events (SSE) replay, memory sampling, and resumable data recording for CPU-only inference evaluation of the ternary 27B model.

Sources: `bench/bench2.py` [bench/bench2.py:1-163](), `bench/rrun.py` [bench/rrun.py:1-188](), `bench/ctxrun.py` [bench/ctxrun.py:1-169](), `bench/multi.py` [bench/multi.py:1-89]()

---

## 1. Server Benchmark Orchestration: `bench2.py`
`bench2.py` coordinates paired evaluation of prompt sets across multiple `llama-server` execution arms [bench/bench2.py:1-16](). Because only one 27B model fits within 8 GB of RAM, arms run sequentially rather than concurrently [bench/bench2.py:6-8]().

### Core Functions & Data Flow
*   `free_port()`: Binds a ephemeral socket on `127.0.0.1` to dynamically provision non-conflicting ports for server instances [bench/bench2.py:33-36]().
*   `start(arm, spec, logdir, tag)`: Launches a server using `subprocess.Popen` with `start_new_session=True` [bench/bench2.py:46-53](). It polls the `/health` HTTP endpoint for up to 1200 seconds before considering the server ready [bench/bench2.py:54-67]().
*   `stop(proc)`: Ensures clean termination by targeting the process group via `os.killpg(proc.pid, signal.SIGTERM)` followed by a `SIGKILL` fallback [bench/bench2.py:73-89]().
*   `Sampler`: A background `threading.Thread` class that queries `/proc/[pid]/status` for `RssAnon` peak usage and `/proc/meminfo` for minimum `MemAvailable` during active requests [bench/bench2.py:112-130]().

```mermaid
graph TD
    A["main()"] -->|Load Config| B["arms.json & prompts.jsonl"]
    B -->|Shard / Block Loop| C["start()"]
    C -->|Free Port| D["free_port()"]
    D -->|Popen & New Session| E["llama-server process"]
    E -->|Poll /health| F{Healthy?}
    F -- No --> E
    F -- Yes --> G["Sampler thread"]
    G -->|Request/Response| H["post() / /v1/chat/completions"]
    H -->|Metrics & Output| I["Results JSONL"]
    I -->|stop()| J["os.killpg() cleanup"]
```
Sources: `bench/bench2.py` [bench/bench2.py:1-131](), `bench/test_server_processes.py` [bench/test_server_processes.py:16-99]()

---

## 2. Agent Replay and Streaming: `rrun.py`
`rrun.py` replays multi-turn agent conversations against a live server to measure prefill reuse, client-side Time-to-First-Token (TTFT), and token generation metrics [bench/rrun.py:1-10]().

### Streaming Chat Implementation
*   `stream_chat(body)`: Posts a chat completion request with `stream=True` [bench/rrun.py:71-73](). It parses Server-Sent Events (SSE) line-by-line, filtering for `data: ` prefixes [bench/rrun.py:81-85]().
*   It handles incremental updates to `content`, `reasoning_content`, and accumulated `tool_calls` indexes [bench/rrun.py:94-107]().
*   `ttft` is recorded upon the arrival of the very first content or tool token delta [bench/rrun.py:108-109]().
*   `Peak`: Background thread tracking `VmRSS`, `RssAnon`, and host `MemAvailable` at 200ms intervals [bench/rrun.py:50-61]().

Sources: `bench/rrun.py` [bench/rrun.py:1-114](), `bench/test_replay_stream_completion.py` [bench/test_replay_stream_completion.py:15-60]()

---

## 3. Long-Context Runner: `ctxrun.py`
`ctxrun.py` manages long-context execution jobs, evaluating throughput and memory scaling against large prompts [bench/ctxrun.py:1-15]().

### Key Features
*   **Plan Execution**: Reads a `plan.jsonl` specifying jobs with fields like `round`, `ctx`, `arm`, and `mode` (`fill` or `load`) [bench/ctxrun.py:7-10]().
*   **System Telemetry**: Captures fine-grained resource stats via `snap(pid)`, reading `/proc/[pid]/status`, `/proc/meminfo`, and cgroup limits (`/sys/fs/cgroup/memory.*`) [bench/ctxrun.py:35-68]().
*   **Cache Dropping**: Invokes `drop_caches()` to synchronize and clear page cache (`echo 3 > /proc/sys/vm/drop_caches`) between runs to avoid state contamination [bench/ctxrun.py:118-123]().
*   **Resumability**: Inspects output JSONL files via `read_rows()` to skip completed jobs [bench/ctxrun.py:145-148]().

```mermaid
graph TD
    A["ctxrun.main()"] -->|Read Plan| B["plan.jsonl"]
    B -->|Job Loop| C["wait_gone() & drop_caches()"]
    C -->|Launch Server| D["free_port() & Popen"]
    D -->|Health OK| E["snap(pid) initial state"]
    E -->|Warmup & Haystack Prompt| F["Sampler thread active"]
    F -->|Request /v1/chat/completions| G["Grade & Parse Response"]
    G -->|Record Metrics| H["rows.jsonl"]
    H -->|stop_server()| I["os.killpg(SIGINT/SIGKILL)"]
```
Sources: `bench/ctxrun.py` [bench/ctxrun.py:1-169](), `bench/test_context_processes.py` [bench/test_context_processes.py:26-150]()

---

## 4. Multi-Stream Runner: `multi.py`
`multi.py` measures aggregated throughput under `--multi 4` execution modes [bench/multi.py:1-10]().

### Execution Model
*   **Concurrent Stream Dispatch**: Uses `ThreadPoolExecutor` to issue four distinct prompts simultaneously against a single `--multi 4` server instance [bench/multi.py:53-60]().
*   **Baseline Comparison**: Following multi-stream execution, each of the four prompts is executed independently on the same server to verify output identity (`identical_to_alone`) against single-stream behavior [bench/multi.py:63-66]().
*   **Aggregation**: Computes aggregate throughput (`agg_tok_s`) as the total generated tokens divided by the wall time span from the first request send to the final response [bench/multi.py:60-67]().

Sources: `bench/multi.py` [bench/multi.py:1-89](), `bench/test_multi_errors.py` [bench/test_multi_errors.py:14-60]()

---

## 5. Telemetry & Resource Hygiene Architecture
All runners enforce strict process-group hygiene and background resource tracking to prevent orphan servers and memory leaks during automated testing.

```mermaid
graph TD
    sub5_1["Python Runner Process"] -->|subprocess.Popen(start_new_session=True)| sub5_2["llama-server Process Group"]
    sub5_2 -->|Spawns Children| sub5_3["Model Worker Threads"]
    sub5_1 -->|threading.Thread| sub5_4["Sampler / Peak Thread"]
    sub5_4 -->|Reads /proc/[pid]/status| sub5_5["RssAnon / VmRSS Metrics"]
    sub5_4 -->|Reads /proc/meminfo| sub5_6["MemAvailable Metrics"]
    sub5_1 -->|Signal on Exit| sub5_7["os.killpg(pid, SIGTERM / SIGKILL)"]
    sub5_7 -->|Reaps Leader & Children| sub5_2
```
Sources: `bench/bench2.py` [bench/bench2.py:46-89](), `bench/rrun.py` [bench/rrun.py:50-61](), `bench/ctxrun.py` [bench/ctxrun.py:77-90](), `bench/test_server_processes.py` [bench/test_server_processes.py:32-42]()

---

# Page: Grading: evaluate.py

# Grading: evaluate.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/evaluate.py](bench/evaluate.py)
- [bench/test_evaluate_decorators.py](bench/test_evaluate_decorators.py)
- [bench/test_evaluate_fences.py](bench/test_evaluate_fences.py)
- [bench/test_evaluate_main_guard.py](bench/test_evaluate_main_guard.py)
- [bench/test_evaluate_output.py](bench/test_evaluate_output.py)
- [bench/test_evaluate_processes.py](bench/test_evaluate_processes.py)
- [bench/test_server_processes.py](bench/test_server_processes.py)

</details>



## Purpose and Scope

The `bench/evaluate.py` script serves as the grading engine for code generation benchmarks in `openset-llm`. It processes raw text outputs generated by various benchmark arms (located under `outputs/<arm>/<id>.r0.txt`), extracts Python code blocks, sanitizes the syntax using Abstract Syntax Trees (AST), strips top-level main guards, and executes the resulting programs within a controlled, sandboxed environment [bench/evaluate.py:1-10](). Each reply is evaluated twice: once in a sanitized mode (`pass`) and once raw (`pass_raw`) [bench/evaluate.py:6-8]().

Sources: [bench/evaluate.py:1-10]()

---

## Evaluation Pipeline Architecture

The following diagram illustrates how raw benchmark replies flow through the extraction, sanitization, composition, and execution stages defined in `bench/evaluate.py`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RawText["Raw Model Reply outputs/<arm>/<id>.r0.txt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ExtractFunc["extract(text, entry) [bench/evaluate.py:29]"]
        MainGuardFunc["before_main(code) [bench/evaluate.py:55]"]
        SanitizeFunc["sanitize(code) [bench/evaluate.py:39]"]
        ProgramFunc["program(p, text, clean) [bench/evaluate.py:69]"]
        RunFunc["run(src) [bench/evaluate.py:84]"]
        LimitsFunc["limits() [bench/evaluate.py:79]"]
    end

    RawText --> ExtractFunc
    ExtractFunc --> MainGuardFunc
    MainGuardFunc -->|clean=True| SanitizeFunc
    MainGuardFunc -->|clean=False| ProgramFunc
    SanitizeFunc --> ProgramFunc
    ProgramFunc --> RunFunc
    RunFunc --> LimitsFunc
```

Sources: [bench/evaluate.py:29-84]()

---

## Fence Extraction (`extract`)

The `extract(text: str, entry: str) -> str` function locates and parses markdown code fences from the raw text reply [bench/evaluate.py:29-36](). It relies on a regular expression `FENCE` that matches closing fences at least as long as the opening fence, while ignoring inline backticks or shorter inner fences [bench/evaluate.py:25-27]().

### Extraction Strategy
1. **Block Filtering**: Finds all fenced blocks where the language identifier matches empty string, `python`, `py`, or `python3` (case-insensitive) [bench/evaluate.py:30]().
2. **Entry Point Priority**: If an `entry` function name is specified, it scans the blocks and returns the first block containing a matching function definition (`def <entry>(...`) [bench/evaluate.py:34-35]().
3. **Fallback**: If no block defines the target entry point, it falls back to the first valid python fenced block [bench/evaluate.py:36](). If no fences exist, the entire raw text is returned [bench/evaluate.py:31-32]().

Sources: [bench/evaluate.py:25-36](), [bench/test_evaluate_fences.py:1-63]()

---

## AST Sanitization and Decorator Preservation (`sanitize`)

The `sanitize(code: str) -> str` function cleans truncated or contaminated code replies using Python's `ast` module [bench/evaluate.py:39-53]().

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        SanitizeCall["sanitize(code) [bench/evaluate.py:39]"]
        ParseAst["ast.parse(code) [bench/evaluate.py:43]"]
        PopLines["lines.pop() on SyntaxError [bench/evaluate.py:46]"]
        UnparseNode["ast.unparse(n) [bench/evaluate.py:52]"]
    end

    SanitizeCall --> ParseAst
    ParseAst -->|SyntaxError| PopLines
    PopLines --> ParseAst
    ParseAst -->|Success| UnparseNode
```

### Sanitization Rules
* **Truncation Recovery**: If a syntax error occurs (common in token-capped models), lines are iteratively popped from the end until the remaining code parses successfully [bench/evaluate.py:40-47]().
* **Node Whitelisting**: Only specific structural node types are kept: `ast.Import`, `ast.ImportFrom`, `ast.FunctionDef`, `ast.AsyncFunctionDef`, `ast.ClassDef`, `ast.Assign`, and `ast.AnnAssign` [bench/evaluate.py:49](). This strips out model-generated example assertions, print statements, and dangling expressions.
* **Decorator Semantics**: Function and class definitions are unparsed using `ast.unparse(n)` to preserve decorators and their expressions fully [bench/evaluate.py:50-52]().

Sources: [bench/evaluate.py:39-53](), [bench/test_evaluate_decorators.py:1-53]()

---

## Main-Guard Stripping (`before_main`)

Models frequently output demonstration blocks wrapped in `if __name__ == "__main__":`. The `before_main(code: str) -> str` function strips these execution tails [bench/evaluate.py:55-66]().

* **Token Stream Analysis**: It uses `tokenize.generate_tokens()` to inspect code tokens safely, preventing false positives from `if __name__ == "__main__":` strings embedded inside docstrings or string literals [bench/evaluate.py:56-61]().
* **Column-Zero Check**: Only tokens starting at column zero (`token.start[1] == 0`) are evaluated [bench/evaluate.py:61]().
* **Truncation Handling**: If a token error or indentation error occurs due to an incomplete block, the function falls back gracefully [bench/evaluate.py:64-65]().

Sources: [bench/evaluate.py:55-66](), [bench/test_evaluate_main_guard.py:1-52]()

---

## Sandboxed Execution Environment (`run` & `limits`)

Generated code is executed inside an isolated throwaway environment using `run(src: str)` [bench/evaluate.py:1-5,84-113]().

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        RunMain["run(src) [bench/evaluate.py:84]"]
        TempDir["tempfile.TemporaryDirectory() [bench/evaluate.py:85]"]
        PopenProc["subprocess.Popen(..., preexec_fn=limits) [bench/evaluate.py:90]"]
        LimitsProc["limits() [bench/evaluate.py:79]"]
        TimeoutCheck["proc.communicate(timeout=10) [bench/evaluate.py:94]"]
        KillProcess["os.killpg(proc.pid, SIGKILL) [bench/evaluate.py:97,109]"]
    end

    RunMain --> TempDir
    TempDir --> PopenProc
    PopenProc --> LimitsProc
    PopenProc --> TimeoutCheck
    TimeoutCheck -->|TimeoutExpired| KillProcess
    TimeoutCheck -->|Completed| RunMain
```

### Sandbox Protections
* **Resource Limits (`limits`)**: Constrains the address space (`RLIMIT_AS`) to 2 GB using `resource.setrlimit()` [bench/evaluate.py:79-80]() and creates a new session via `os.setsid()` [bench/evaluate.py:81]().
* **Timeouts**: Enforces a strict 10-second timeout per execution [bench/evaluate.py:4,94]().
* **Process Group Hygiene**: Child processes spawned during evaluation are cleaned up by killing the entire process group (`os.killpg(proc.pid, signal.SIGKILL)`) on timeout or completion [bench/evaluate.py:97,106-112]().
* **Robust Encoding**: Stdout is redirected to `DEVNULL`, and stderr is captured with `errors="replace"` to prevent binary output from crashing the grading batch [bench/evaluate.py:90-91]().

Sources: [bench/evaluate.py:79-113](), [bench/test_evaluate_processes.py:1-53](), [bench/test_evaluate_output.py:1-52]()

---

## Pass vs. Pass-Raw (`pass` vs `pass_raw`)

The grader produces two distinct metrics for every evaluated reply [bench/evaluate.py:6-8,122-125]():

| Metric | Sanitization (`clean`) | Main-Guard Stripping | Entry Prompt Prepended | Includes Model Asserts/Prints |
| :--- | :--- | :--- | :--- | :--- |
| `pass` | Yes (`sanitize()`) | Yes (`before_main()`) | Conditional [bench/evaluate.py:74-75]() | No (stripped by AST filter) |
| `pass_raw` | No (`clean=False`) | Yes (`before_main()`) | Conditional [bench/evaluate.py:74-75]() | Yes (exact generated text) |

In both modes, the prompt's test suite (`p["test"]`) is appended after the generated code to verify correctness [bench/evaluate.py:76]().

Sources: [bench/evaluate.py:6-8,69-76,122-125]()

---

## Execution Harness (`main`)

The command-line interface entry point `main()` iterates over problems and arms [bench/evaluate.py:115-129]() using the following workflow:

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        MainEntry["main() [bench/evaluate.py:115]"]
        LoadProbs["Load problems.jsonl [bench/evaluate.py:116]"]
        IterateArms["Iterate outputs/<arm>/ <bench/evaluate.py:118-119>"]
        ProgramBuild["program(probs[pid], text, clean) [bench/evaluate.py:122-123]"]
        RunEval["run(...) [bench/evaluate.py:122-123]"]
        PrintJson["print(json.dumps(...)) [bench/evaluate.py:124]"]
    end

    MainEntry --> LoadProbs
    LoadProbs --> IterateArms
    IterateArms --> ProgramBuild
    ProgramBuild --> RunEval
    RunEval --> PrintJson
```

Sources: [bench/evaluate.py:115-129]()

---

# Page: Analysis and Reporting

# Analysis and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/analyze.py](bench/analyze.py)
- [bench/lp.py](bench/lp.py)
- [bench/test_context_analysis.py](bench/test_context_analysis.py)
- [bench/test_multi_analysis_classes.py](bench/test_multi_analysis_classes.py)
- [bench/test_replay_analysis_failures.py](bench/test_replay_analysis_failures.py)

</details>



The analysis and reporting module (`bench/analyze.py`) processes raw benchmark output directories (`raw/`), aggregates performance metrics across execution runs, computes robust statistical estimates via percentile bootstrapping, enforces CPU-class pooling boundaries, flags performance regressions, and serializes summary states into structured reporting dictionaries (`OUT`) [bench/analyze.py:1-14].

Sources: [bench/analyze.py:1-14]()

---

## 1. Architecture and Data Ingestion

The analysis pipeline begins by scanning the raw result directory structure (`raw/<box>/{short,lb,ctx,replay,ident24,broad*,ppl}/`) [bench/analyze.py:2]. Helper functions resolve directory hierarchies, read newline-delimited JSON (`JSONL`) files, and inject metadata such as the originating benchmark box (`_box`) into individual record dictionaries [bench/analyze.py:34-60].

```mermaid
graph TD
    sub-Directory["Raw Benchmark Output Space"]
    RawDir["raw/box_name/sub_test/results.jsonl"] --> Ingest["bench/analyze.py:rows() / load()"]
    Ingest --> Parse["json.loads() & _box Injection"]
    Parse --> Group["Grouped Records by Box and Arm"]
    
    classDef default font-family:monospace;
```
*Figure 1: Raw benchmark data ingestion flow bridging directory structures to code entities.*

- `box_of(f)` extracts the relative box identifier from file paths [bench/analyze.py:46-47].
- `rows(path)` globs JSONL files, parses entries, and tags them with `_box` derived from the file path [bench/analyze.py:34-43].
- `load(sub, name)` standardizes loading across specific benchmark sub-directories (e.g., `short`, `ctx`) [bench/analyze.py:50-60].

Sources: [bench/analyze.py:34-60]()

---

## 2. Statistical Methods and Bootstrap Confidence Intervals

To handle non-normal performance distributions and outliers across benchmark prompt suites, `bench/analyze.py` avoids parametric assumptions in favor of the median and non-parametric percentile bootstrap confidence intervals [bench/analyze.py:4-7].

```mermaid
graph TD
    DataVector["Raw Metric Array x"] --> Med["bench/analyze.py:med()"]
    DataVector --> Bootstrap["bench/analyze.py:ci() (n=10000 resamples)"]
    Bootstrap --> Percentiles["Percentile Extraction (2.5%, 97.5%)"]
    Med --> Formatter["bench/analyze.py:fmt()"]
    Percentiles --> Formatter
    Formatter --> TableOutput["Markdown Table Cell Output"]

    classDef default font-family:monospace;
```
*Figure 2: Statistical processing pipeline for performance metrics and confidence intervals.*

### Key Statistical Functions
- `med(x)`: Computes the median using `statistics.median(x)`, returning `NaN` for empty lists [bench/analyze.py:16-18].
- `ci(x, f=med, n=10000)`: Performs $n = 10,000$ resamples with replacement from the paired metric array `x`, sorts the computed statistics, and extracts the 2.5th and 97.5th percentiles to form a 95% confidence interval [bench/analyze.py:20-24].
- `fmt(x, ci_, nd=2, suf="")`: Formats floating-point values and appends bracketed CI bounds when available (e.g., `12.34 [11.90, 12.80]`) [bench/analyze.py:27-31].

Sources: [bench/analyze.py:16-31]()

---

## 3. Box/Arm Pooling and CPU Class Boundaries

Benchmark boxes represent distinct physical hardware targets (e.g., `e1`, `e2`, `e3` as Ice Lake, and `d1` as Zen 4) [bench/analyze.py:4]. To prevent architectural microarchitecture differences from skewing aggregate results, pooling is strictly restricted to homogeneous CPU classes [bench/analyze.py:4-6].

The `CLASS` dictionary maps physical box identifiers to architectural classifications:
```python
CLASS = {"e2": "Ice Lake", "e3": "Ice Lake", "d1": "Zen 4", "e1": "Ice Lake"}
```
[bench/analyze.py:11]

When generating pooled rows (such as in short-context evaluations), ratios are paired per prompt within a box, and rows are pooled across boxes belonging to the *same* CPU class [bench/analyze.py:4-6, 72-76]. Cross-class pooling is strictly prohibited, ensuring that a performance regression on one architecture cannot be masked by pooling with another [bench/test_multi_analysis_classes.py:26-30].

```mermaid
graph TD
    BoxData["Box Results (e2, e3, d1)"] --> ClassCheck{"CLASS Mapping lookup"}
    ClassCheck -- "Ice Lake" --> PoolIceLake["Pool e2 and e3 Records"]
    ClassCheck -- "Zen 4" --> KeepZen4["Keep d1 Separate / Class Aggregate"]
    PoolIceLake --> OutputReport["Aggregated Class Table Row"]
    KeepZen4 --> OutputReport

    classDef default font-family:monospace;
```
*Figure 3: CPU class pooling logic enforcing architectural separation.*

Sources: [bench/analyze.py:4-11, 72-76](), [bench/test_multi_analysis_classes.py:26-30]()

---

## 4. Regression Detection and Flagging

The analysis script tracks performance changes across historical runs via the `flag()` function [bench/analyze.py:138-146]. 

- `REG` global list: Accumulates tuples of format `(metric, where, m, c, len(x))` whenever a performance ratio drops below threshold [bench/analyze.py:135, 144].
- Threshold condition: If the median ratio `m` is less than `0.98` (indicating a potential $>2\%$ regression relative to the comparison baseline), the cell is flagged with `**< 0.98**` and logged to the global regression collection [bench/analyze.py:143-145].

Sources: [bench/analyze.py:135-146]()

---

## 5. Headline Metrics and Output (`OUT`)

In addition to rendering Markdown tables to standard output for documentation integration [bench/analyze.py:2], `bench/analyze.py` populates a structured `OUT` dictionary [bench/analyze.py:13]. 

Sub-analyses (such as `short()`, `multi()`, `ctx()`, and `replay()`) write summaries directly into `OUT` [bench/analyze.py:99-102], enabling downstream consumers and reporting scripts to ingest machine-readable headline metrics (sample counts, medians, confidence intervals, acceptance rates, and byte-identical reply counts) [bench/analyze.py:99-132].

Sources: [bench/analyze.py:2, 13, 99-132]()

---

## 6. Test Suite and Robustness

The analysis module is validated by a dedicated test suite located in `bench/`, ensuring resilience against missing data, process failures, and improper pooling [bench/test_replay_analysis_failures.py:1-60], [bench/test_multi_analysis_classes.py:1-53], [bench/test_context_analysis.py:1-45].

- `ReplayAnalysisFailureTest`: Verifies that failed network requests, connection drops, or empty files in replay runs are handled gracefully without crashing or generating false identity claims [bench/test_replay_analysis_failures.py:31-57].
- `MultiAnalysisClassesTest`: Confirms that distinct CPU classes cannot hide regressions and that incomplete rounds are correctly excluded from aggregate summaries [bench/test_multi_analysis_classes.py:26-49].
- `ContextAnalysisTest`: Validates that load-only fit probes are reported separately from fill measurements and that failed load states do not corrupt throughput summaries [bench/test_context_analysis.py:24-42].

Sources: [bench/test_replay_analysis_failures.py:1-60](), [bench/test_multi_analysis_classes.py:1-52](), [bench/test_context_analysis.py:1-45]()

---

# Page: Benchmark Configs and Datasets

# Benchmark Configs and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/arms_ctx.json](bench/arms_ctx.json)
- [bench/arms_diag.json](bench/arms_diag.json)
- [bench/arms_quality.json](bench/arms_quality.json)
- [bench/arms_replay.json](bench/arms_replay.json)
- [bench/arms_short.json](bench/arms_short.json)
- [bench/box.sh](bench/box.sh)
- [bench/gsm8k.jsonl](bench/gsm8k.jsonl)
- [bench/jobs.sh](bench/jobs.sh)
- [bench/plan_zen.jsonl](bench/plan_zen.jsonl)
- [bench/problems_q160.jsonl](bench/problems_q160.jsonl)
- [bench/prompts24.jsonl](bench/prompts24.jsonl)
- [bench/quick.sh](bench/quick.sh)
- [bench/test_jobs_failures.py](bench/test_jobs_failures.py)
- [bench/test_quick_failures.py](bench/test_quick_failures.py)
- [kernels/ptq1-avx2.inc](kernels/ptq1-avx2.inc)

</details>



This leaf page provides full technical documentation for the benchmark configuration files (`arms_*.json`), structured prompt and problem datasets (`.jsonl`), execution plan files, and orchestration scripts (`box.sh`, `jobs.sh`, `quick.sh`) located in the `bench/` directory. These components form the harness used to evaluate inference speed, accuracy, KV caching, and speculation behavior for `openset-llm`.

---

## 1. Benchmark Arm Configurations (`arms_*.json`)

Benchmark arms define the specific command-line arguments, environment variables, and execution wrappers used to launch server instances during testing. They allow side-by-side comparison of the default optimized engine (`ours`), plain decoding (`ours_ns`), alternative forks (`ik`, `prism`), fallback attention (`ours_a0`), and previous builds (`prev`).

The configurations use template variables such as `@H@` (home/installation root) and `@C@` (context length), which are dynamically interpolated by python runners like `bench2.py` and `ctxrun.py`.

### Key Configuration Files
- **`bench/arms_short.json`**: Defines standard 4,096-context evaluation arms including the release build, non-speculative variants, rival engines (`ik`, `prism`), standard-attention fallbacks (`ours_a0`), and previous builds [bench/arms_short.json:1-44]().
- **`bench/arms_ctx.json`**: Parameterized for variable context lengths, substituting `@C@` into the server invocation flags [bench/arms_ctx.json:1-31]().
- **`bench/arms_replay.json`**: Configures agent-replay benchmarks by clearing the state directory (`rm -rf @H@/.openset-llm/state`) before initializing server processes on fixed ports [bench/arms_replay.json:1-40]().
- **`bench/arms_diag.json`**: Diagnostic configurations targeting specific engine flags such as `--no-x1`, explicit thread counts, or prefix caching behaviors [bench/arms_diag.json:1-28]().
- **`bench/arms_quality.json`**: Defines comparison arms (`new` vs `prev`) for task-quality and reasoning gates [bench/arms_quality.json:1-13]().

```mermaid
graph TD
    subgraph "Arm Definition Files"
        A1["bench/arms_short.json"]
        A2["bench/arms_ctx.json"]
        A3["bench/arms_replay.json"]
    end
    
    subgraph "Runner Ingestion"
        R1["bench2.py"]
        R2["ctxrun.py"]
        R3["rrun.py"]
    end
    
    subgraph "Process Invocation"
        P1["release/serve"]
        P2["ik-bin/llama-server"]
        P3["prism-bin/llama-server"]
    end

    A1 --> R1
    A2 --> R2
    A3 --> R3
    R1 --> P1
    R1 --> P2
    R1 --> P3
    R2 --> P1
    R3 --> P1
```
*Sources: [bench/arms_short.json:1-44](), [bench/arms_ctx.json:1-31](), [bench/arms_replay.json:1-40]()*

---

## 2. Datasets and Prompt Sets (`.jsonl`)

Evaluation relies on JSON Lines (`.jsonl`) files containing structured prompts, chat messages, multi-turn dialogue histories, and expected gold-standard outputs.

### Dataset Structure and Files
- **`bench/prompts24.jsonl`**: A collection of 24 diverse prompts used for short benchmark iterations, quick checks, and throughput measurements.
- **`bench/gsm8k.jsonl`**: Contains grade-school math word problems. Each record includes an identifier (`id`), task category (`gsm8k`), gold-standard answer (`gold`), inclusion flags (`in_specbench`), and chat messages [bench/gsm8k.jsonl:1-16]().
- **`bench/problems_q160.jsonl`**: A dataset of 160 coding and logical reasoning challenges used for task-quality gating.
- **`bench/plan_zen.jsonl`**: Long-context execution plans specifying prompt chunks and evaluation steps for context runners (`ctxrun.py`).

```json
{"id": "gsm8k-00", "task": "gsm8k", "gold": "18", "in_specbench": true, "messages": [{"role": "user", "content": "Dana can run at a rate..."}]}
```
*Sources: [bench/gsm8k.jsonl:1-16]()*, additional files in `bench/` (`plan_zen.jsonl`, `problems_q160.jsonl`, `prompts24.jsonl`).

---

## 3. Job Orchestration and Pipeline (`box.sh`, `jobs.sh`, `quick.sh`)

Job orchestration scripts manage environment provisioning, phase execution, and rapid diagnostic checks.

### Orchestration Components
1. **`bench/box.sh`**: Prepares test boxes (virtual machines or root containers). It runs `./install.sh`, compiles rival engines (`ik` and `prism`), builds previous versions (`prev`) into `~/.prev`, and downloads evaluation datasets like WikiText-2 [bench/box.sh:1-112]().
2. **`bench/jobs.sh`**: Drives the measurement phases on the target box under `setsid nohup`. Each phase writes outputs to `~/res/<phase>/` and creates a `DONE` marker file so completed phases are skipped on re-runs [bench/jobs.sh:1-23](). Supported phases include `lb` (llama-bench), `short`, `ctx`, `replay`, `multi`, `quality`, `kld`, and `ppl` [bench/jobs.sh:31-131]().
3. **`bench/quick.sh`**: A lightweight, 3-minute speed check designed for local developer validation. It starts a background server instance, executes 6 prompts across 128 tokens, measures decode and prompt throughput, and formats a Markdown summary block [bench/quick.sh:1-96]().

```mermaid
sequenceDiagram
    participant User as Developer / CI
    participant Box as bench/box.sh
    participant Jobs as bench/jobs.sh
    participant Quick as bench/quick.sh
    participant Server as serve / llama-server

    User->>Box: setup [rivals] [prev] [ppl]
    Box->>Box: Run ./install.sh & fetch models
    Box->>Server: Compile rival binaries (/opt/ik-bin, /opt/prism-bin)
    
    User->>Quick: ./bench/quick.sh --plain --spec
    Quick->>Server: Launch background instance on port 8191
    Quick->>Server: Query /health & run prompts24.jsonl subset
    Quick-->>User: Print Markdown benchmark block

    User->>Jobs: jobs.sh short 0
    Jobs->>Jobs: Check ~/res/short/DONE marker
    Jobs->>Server: Execute bench2.py with arms_short.json
    Jobs-->>Res: Write results.jsonl & create DONE.short_0
```
*Sources: [bench/box.sh:1-56](), [bench/jobs.sh:1-23](), [bench/quick.sh:1-65]()*, [bench/test_quick_failures.py:1-70](), [bench/test_jobs_failures.py:1-76]()

---

## 4. Test Coverage for Orchestration

Robustness of the orchestration harness is verified by dedicated unit tests that simulate failures in runners, binaries, and server lifecycles:
- **`bench/test_quick_failures.py`**: Validates that `quick.sh` handles server startup failures correctly, prevents false-positive success reports when measurements fail, and properly manages background PIDs across multiple test arms [bench/test_quick_failures.py:1-70]().
- **`bench/test_jobs_failures.py`**: Ensures that failed phases in `jobs.sh` (such as `bench2.py`, `llama-bench`, or `cmake`) do not leave stale completion markers (`DONE.*`), and that successful phases are correctly skipped upon retry [bench/test_jobs_failures.py:1-76]().

```mermaid
graph TD
    subgraph "Test Suite Architecture"
        TC1["bench/test_quick_failures.py"]
        TC2["bench/test_jobs_failures.py"]
    end

    subgraph "Target Scripts"
        QS["bench/quick.sh"]
        JS["bench/jobs.sh"]
    end

    subgraph "Assertion Outcomes"
        AS1["Process cleanup & PID tracking"]
        AS2["Marker exclusion on failure"]
        AS3["Idempotent phase skipping on retry"]
    end

    TC1 --> QS
    TC2 --> JS
    QS --> AS1
    JS --> AS2
    JS --> AS3
```
*Sources: [bench/test_quick_failures.py:1-70](), [bench/test_jobs_failures.py:1-76]()*

---

# Page: CI, Packaging and Deployment

# CI, Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page outlines the continuous integration, release packaging, and containerized deployment infrastructure for `openset-llm`. It describes how the codebase ensures correctness through automated testing, builds portable release bundles for distribution, and provides containerized environments for server deployments [.github/workflows/ci.yml:1-26]().

For detailed technical breakdowns, see the child pages:
- [CI Pipeline and Test Suite](#6.1)
- [Portable Release Packaging](#6.2)
- [Docker and Deployment](#6.3)

---

```mermaid
graph TD
    A["GitHubPushOrPR"] --> B["ci.yml"]
    B --> C["ShellScriptCheck"]
    B --> D["PythonCompile"]
    B --> E["UnitTestsDiscovery"]
    E --> F["tests/"]
    E --> G["bench/"]
    B --> H["READMEValidation"]

    sub-graph "Code Entities"
    C -.-> I["install.sh"]
    C -.-> J["serve"]
    C -.-> K["start"]
    D -.-> L["scripts/graft_mtp.py"]
    end
```
*Figure 1: High-level overview of the CI pipeline mapping workflow steps to validation targets [.github/workflows/ci.yml:1-26]().*

Sources: `.github/workflows/ci.yml:1-27`

---

## 6.1. CI Pipeline and Test Suite

The continuous integration pipeline is defined in `.github/workflows/ci.yml` and triggers on pushes and pull requests to the `main` branch [.github/workflows/ci.yml:1-5](). The workflow executes syntax checks across core shell scripts (such as `install.sh`, `serve`, `start`, and packaging scripts), compiles Python modules like `scripts/graft_mtp.py`, and runs full unit test suites using Python's `unittest` framework across both the `tests/` and `bench/` directories [.github/workflows/ci.yml:11-19](). Additionally, it validates that all relative file links in `README.md` resolve correctly [.github/workflows/ci.yml:20-26]().

For comprehensive documentation on test discovery, dependency bootstrapping, and test writing conventions, see [CI Pipeline and Test Suite](#6.1).

Sources: `.github/workflows/ci.yml:1-27`

---

## 6.2. Portable Release Packaging

To facilitate offline and cross-platform usage, `openset-llm` packages its compiled engines, scripts, and model graft recipes into portable archives. Packaging logic is driven by automation workflows and helper scripts like `scripts/package.sh`, generating checksums (`SHA256SUMS`) and stamping builds with unique `.engine-id` markers. Cross-compilation support (such as for `aarch64` targets) ensures the runtime can be shipped to diverse edge and server hardware.

For detailed instructions on release generation, script execution, and prebuilt verification, see [Portable Release Packaging](#6.2).

Sources: `.github/workflows/ci.yml:12`, `.github/workflows/ci.yml:17`

---

## 6.3. Docker and Deployment

For containerized environments, `openset-llm` provides a production-ready `Dockerfile`, orchestration configs via `docker-compose`, and container initialization scripts such as `docker/entrypoint.sh`. These components manage container startup, runtime flag passing, volume mounting for persistent model caches, and server hardening as documented in `docs/deployment.md`.

For container build workflows, server tuning, and deployment guides, see [Docker and Deployment](#6.3).

Sources: `.github/workflows/ci.yml:12`

---

# Page: CI Pipeline and Test Suite

# CI Pipeline and Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [patches/apply.sh](patches/apply.sh)
- [tests/test_patch_failure.py](tests/test_patch_failure.py)

</details>



## Purpose and Scope

The Continuous Integration (CI) pipeline and test suite for `openset-llm` ensure code quality, functional correctness across shell automation and Python orchestration scripts, and validation of repository documentation links. Built around GitHub Actions, the pipeline executes syntax validation across shell scripts, compiles Python modules, discovers and executes unit tests across both core logic and benchmarking subsystems, and verifies that references in the `README.md` resolve to valid files.

Sources: [.github/workflows/ci.yml:1-26]()

---

## CI Pipeline Architecture (`ci.yml`)

The CI workflow is defined in `.github/workflows/ci.yml` and triggers on every push and pull request targeting the `main` branch [`[.github/workflows/ci.yml:1-5]()`]. It runs on a standardized `ubuntu-24.04` runner environment [`[.github/workflows/ci.yml:6-8]()`] and executes four primary validation phases:

1. **Shell Script Parse Validation**: Iterates through key deployment, orchestration, and benchmark control scripts, checking for syntax errors using `bash -n` [`[.github/workflows/ci.yml:11-12]()`].
2. **Python Compilation**: Compiles the MTP grafting utility and all benchmark Python scripts using `py_compile` to catch syntax and basic import errors early [`[.github/workflows/ci.yml:13-14]()`].
3. **Unit Test Discovery and Execution**: Installs required testing dependencies (`gguf`, `numpy`) and runs Python's `unittest` discovery module across the `tests/` and `bench/` directories [`[.github/workflows/ci.yml:15-19]()`].
4. **Documentation Link Integrity**: Parses the `README.md` file using regular expressions and `grep` to extract relative file paths and asset references, verifying that every cited path exists in the repository [`[.github/workflows/ci.yml:20-26]()`].

```mermaid
graph TD
    Trigger["GitHub Push / PR (.github/workflows/ci.yml:3-5)"] --> Job["checks Job (ubuntu-24.04) (.github/workflows/ci.yml:7-8)"]
    
    Job --> Step1["Shell Scripts Parse (.github/workflows/ci.yml:11-12)"]
    Job --> Step2["Python Compiles (.github/workflows/ci.yml:13-14)"]
    Job --> Step3["Unit Tests (.github/workflows/ci.yml:15-19)"]
    Job --> Step4["README Links (.github/workflows/ci.yml:20-26)"]
    
    Step1 --> ScriptTarget["install.sh, get.sh, serve, start, scripts/package.sh, bench/box.sh"]
    Step2 --> PyTarget["scripts/graft_mtp.py, bench/*.py"]
    Step3 --> TestTarget["tests/ and bench/ test suites"]
    Step4 --> DocTarget["README.md links check"]
```
*Sources: [.github/workflows/ci.yml:1-26]()*

---

## Test Suite Structure and Discovery

The repository organizes its tests into two primary trees:
- `tests/`: Contains system-level integration and fixture tests, such as patch application failure handling.
- `bench/`: Contains benchmark harness validation, execution runner checks, and grading script unit tests.

### Test Discovery Mechanism
Unit tests are discovered automatically via Python's built-in `unittest` module:
```bash
python3 -m unittest discover -s tests -p 'test_*.py'
cd bench && python3 -m unittest discover -s . -p 'test_*.py'
```
*Sources: [.github/workflows/ci.yml:18-19]*

### Example: Patch Failure Testing
An example of test implementation is found in `tests/test_patch_failure.py`, which validates that the patch application script (`patches/apply.sh`) correctly aborts and rolls back when encountering an invalid patch file, preventing partial or corrupted engine source trees [`.github/workflows/ci.yml:1-27`, `tests/test_patch_failure.py:11-40`].

```mermaid
graph TD
    Runner["Python Unittest Runner"] --> Disc1["Discover tests/ (ci.yml:18)"]
    Runner --> Disc2["Discover bench/ (ci.yml:19)"]
    
    Disc1 --> T1["tests/test_patch_failure.py"]
    T1 --> Cl1["ApplyFailure (tests/test_patch_failure.py:11)"]
    Cl1 --> Method1["test_first_failed_patch_stops_the_series (tests/test_patch_failure.py:12)"]
    
    Disc2 --> B1["bench/test_*.py"]
```
*Sources: [.github/workflows/ci.yml:15-19](), [tests/test_patch_failure.py:11-40]()*

---

## Automation and Repository Hygiene

### Dependabot Integration
Dependency updates for GitHub Actions are automated via `.github/dependabot.yml`. Dependabot checks weekly for newer versions of workflow actions, limiting open pull requests to 3 and prefixing automated commits with `ci` [`.github/dependabot.yml:1-10`].

```yaml
version: 2
updates:
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 3
    commit-message:
      prefix: "ci"
```
*Sources: [.github/dependabot.yml:1-9]()*

### Git Attributes (`.gitattributes`)
To prevent cross-platform line-ending discrepancies between Linux, WSL2, and macOS environments, `.gitattributes` forces LF line endings (`eol=lf`) on all shell scripts, Python scripts, patches, workflow definitions, and configuration files, while treating media assets as binary [`.gitattributes:1-19`].

```ini
* text=auto

start text eol=lf
serve text eol=lf
Dockerfile text eol=lf
*.sh text eol=lf
*.py text eol=lf
*.patch text eol=lf
*.yml text eol=lf
*.yaml text eol=lf
*.json text eol=lf
*.jsonl text eol=lf

*.png binary
*.gif binary
*.mp4 binary
```
*Sources: [.gitattributes:1-18]()*

---

## Conventions for Writing Tests

When contributing tests to `openset-llm`, developers must adhere to the following conventions:

1. **Naming & Location**: All test files must match the pattern `test_*.py` and reside within either the `tests/` directory or the `bench/` directory.
2. **Framework Compliance**: Tests must subclass `unittest.TestCase` and utilize standard assertions compatible with Python's built-in `unittest` runner [`.github/workflows/ci.yml:18-19`, `tests/test_patch_failure.py:11()`].
3. **Isolation and Cleanup**: Tests that interact with the filesystem (such as temporary source checkouts or patch applications) must utilize temporary directories (`tempfile.TemporaryDirectory`) to ensure side effects are cleaned up and tests remain hermetic [`.github/workflows/ci.yml:1-27`, `tests/test_patch_failure.py:13-14()`].
4. **Execution Independence**: Individual test methods must not rely on execution order or shared global state.

Sources: [.github/workflows/ci.yml:15-19](), [tests/test_patch_failure.py:11-43]()

---

# Page: Portable Release Packaging

# Portable Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-portable.yml](.github/workflows/package-portable.yml)
- [scripts/cross-aarch64.sh](scripts/cross-aarch64.sh)
- [scripts/package.sh](scripts/package.sh)
- [tests/test_install_prebuilt_release.py](tests/test_install_prebuilt_release.py)

</details>



This wiki page covers section 6.2 of the `openset-llm` documentation, detailing the portable release packaging pipeline, automation via GitHub Actions (`package-portable.yml`), tarball creation scripts (`scripts/package.sh`), engine identification mechanisms (`.engine-id`), cryptographic verification (`SHA256SUMS`), prebuilt installation verification tests, and cross-compilation validation for ARM64 architectures (`scripts/cross-aarch64.sh`).

---

## 1. Portable Build Philosophy and Architecture

The `openset-llm` engine relies on a patched fork of `llama.cpp` compiled with dynamic loading (`GGML_BACKEND_DL=ON`) and all CPU SIMD backends enabled (`GGML_CPU_ALL_VARIANTS=ON`) [.github/workflows/package-portable.yml:42-46](). To ensure maximum binary compatibility across diverse user hosts, the packaging workflow targets an older baseline distribution (`ubuntu-22.04`) [.github/workflows/package-portable.yml:26] so that compiled binaries link against compatible versions of `glibc`, `libgomp`, and system libraries [scripts/package.sh:4-5]().

The portable package specifically excludes model weights [,.github/workflows/package-portable.yml:3,35] and ships only the compiled engine binaries, dynamic libraries (`.so*`), and utility tools (`llama-server`, `llama-bench`, `llama-cli`) [.github/workflows/package-portable.yml:50-54].

---

## 2. GitHub Actions Workflow: `package-portable.yml`

The CI pipeline for building and distributing portable binaries is defined in [/.github/workflows/package-portable.yml](). It triggers automatically upon publishing a GitHub Release, or via manual `workflow_dispatch` with a custom tarball filename input [.github/workflows/package-portable.yml:7-15].

### Workflow Data Flow and Execution Steps

```mermaid
graph TD
    A["GitHub Release Published / manual trigger"] -->|Triggers| B["build-portable-linux job (ubuntu-22.04)"]
    B --> C["Install build-essential, cmake, ninja-build, git"]
    C --> D["Read FORK_SHA & FORK_URL from install.sh"]
    D --> E["Clone llama.cpp fork & apply patches/apply.sh"]
    E --> F["CMake Configuration (GGML_CPU_ALL_VARIANTS=ON, GGML_BACKEND_DL=ON)"]
    F --> G["Compile via Ninja (-j nproc)"]
    G --> H["Copy binaries and shared objects to ~/.openset-llm/bin"]
    H --> I["Execute scripts/package.sh to create tarball"]
    I --> J["Generate SHA256SUMS"]
    J --> K["Upload workflow artifact (openset-llm-portable-linux-x86_64)"]
    K --> L{"Event == release?"}
    L -->|Yes| M["attach-to-release job downloads artifact & runs gh release upload"]
    L -->|No| N["Retain workflow artifact for 14 days"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.-> A
    sub5 -.-> B
    sub5 -.-> I
    sub5 -.-> M
```
Sources: [.github/workflows/package-portable.yml:1-87]()

---

## 3. Packaging Script Internals: `scripts/package.sh`

The packaging script [scripts/package.sh]() bundles the contents of the binary installation directory into a portable tarball structure.

```mermaid
graph TD
    A["bash scripts/package.sh [out.tar.gz]"] --> B["Resolve OPENSET_LLM_HOME or default ~/.openset-llm"]
    B --> C["Validate build existence: check libggml-cpu-*.so"]
    C -- "Missing" --> D["Exit 1: not a portable build"]
    C -- "Found" --> E["Invoke install.sh --engine-id -> write .engine-id"]
    E --> F["Create tar -czf [OUT] transforming bin/ to openset-llm/"]
    F --> G["Print tarball name and disk usage (du -h)"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    subSources -.-> A
    subSources -.-> C
    subSources -.-> E
    subSources -.-> F
```
Sources: [scripts/package.sh:1-13]()

### Key Validation Checks in `scripts/package.sh`
1. **Directory Integrity**: Verifies that CPU dynamic libraries (`libggml-cpu-*.so`) exist in `$PREFIX/bin`, preventing packaging of non-portable or unbuilt installations [scripts/package.sh:8-9]().
2. **Engine Identification**: Executes `install.sh --engine-id` to record the exact source commit and patch state into `$PREFIX/bin/.engine-id` [scripts/package.sh:10-11](). This file is subsequently utilized by `./install.sh --prebuilt` to verify compatibility [scripts/package.sh:10-11]().
3. **Archive Transformation**: Packs the `bin` directory using `tar` with `--transform 's#^bin#openset-llm#'`, ensuring extraction places files correctly under the target directory structure [scripts/package.sh:12]().

---

## 4. Engine Identity and Verification (`.engine-id`)

To prevent installing incompatible prebuilt engine binaries over an existing repository checkout, `openset-llm` couples binaries with an `.engine-id` fingerprint. 

```mermaid
graph LR
    subgraph "Local Checkout"
        A["install.sh (FORK_SHA)"] --> B["install.sh --engine-id"]
    end
    subgraph "Prebuilt Tarball"
        C[".engine-id"] --> D["Extracted to installation"]
    end
    B --> E{"Compare IDs"}
    D --> E
    E -- "Match" --> F["Proceed with prebuilt installation"]
    E -- "Mismatch" --> G["Reject install / Report source divergence"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    subSources -.-> B
    subSources -.-> C
    subSources -.-> E
```
Sources: [scripts/package.sh:10-11](), [tests/test_install_prebuilt_release.py:15-18]()

---

## 5. Prebuilt Install Verification Suite

Prebuilt installation logic and security checks are thoroughly tested via [tests/test_install_prebuilt_release.py](). The test suite runs unit assertions simulating various download, checksum, and engine-id matching scenarios.

```mermaid
graph TD
    A["PrebuiltRelease Test Suite (test_install_prebuilt_release.py)"] --> B["test_matching_release_is_installed"]
    A --> C["test_wrong_checksum_installs_nothing"]
    A --> D["test_tarball_missing_from_checksum_file"]
    A --> E["test_missing_checksum_file"]
    A --> F["test_engine_from_other_sources_installs_nothing"]
    A --> G["test_release_without_prebuilt_engine"]
    A --> H["test_prebuilt_excludes_bin_url_and_portable"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    subSources -.-> A
    subSources -.-> B
    subSources -.-> C
    subSources -.-> F
```
Sources: [tests/test_install_prebuilt_release.py:15-134]()

### Summary of Prebuilt Security and Integrity Rules
* **Checksum Verification**: The installer downloads `SHA256SUMS`, verifies the cryptographic hash of the downloaded tarball against the listed value, and aborts installation immediately on any mismatch [tests/test_install_prebuilt_release.py:16-17]().
* **Engine Source Compatibility**: If `.engine-id` inside the package does not match the local source checkout's expected fork commit, the installer refuses to overwrite the existing binary [tests/test_install_prebuilt_release.py:16-17,112-114]().
* **Mutually Exclusive Flags**: `--prebuilt` cannot be combined with `--bin-url` or `--portable` [tests/test_install_prebuilt_release.py:124-131]().

---

## 6. ARM64 Cross-Compilation Validation (`scripts/cross-aarch64.sh`)

While primary release packaging focuses on `x86_64`, `openset-llm` provides a cross-compilation validation script [scripts/cross-aarch64.sh]() to ensure that patch sets and SIMD kernels do not break ARM64 Linux builds [scripts/cross-aarch64.sh:2-4]().

```mermaid
graph TD
    A["bash scripts/cross-aarch64.sh [workdir]"] --> B["Clone/Checkout upstream llama.cpp fork at pinned SHA"]
    B --> C["Apply patches via patches/apply.sh"]
    C --> D["Loop over target architectures: armv8-a, armv8.2-a+dotprod"]
    D --> E["CMake cross-compile configuration (aarch64-linux-gnu-gcc/g++)"]
    E --> F["Build target: llama-server, llama-bench via Ninja"]
    F --> G{"qemu-aarch64 installed?"}
    G -- "Yes" --> H["Run qemu-aarch64 llama-server --version"]
    G -- "No" --> I["Skip emulation check"]
    H --> J["Report aarch64 build OK"]
    I --> J

    subSources["Sources"]
    style subSources fill:none,stroke:none
    subSources -.-> A
    subSources -.-> B
    subSources -.-> C
    subSources -.-> E
    subSources -.-> G
```
Sources: [scripts/cross-aarch64.sh:1-25]()

---

## Sources

- [.github/workflows/package-portable.yml]()
- [scripts/package.sh]()
- [tests/test_install_prebuilt_release.py]()
- [scripts/cross-aarch64.sh]()

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docker-compose.yml](docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/deployment.md](docs/deployment.md)

</details>



This section details the containerization infrastructure, multi-stage build processes, container entrypoint workflows, local orchestration via Docker Compose, CI image generation pipelines, alternative non-containerized production deployments (`systemd` and `WSL2`), and security hardening guidelines for exposing the server.

---

## 1. Dockerfile Architecture and Multi-Stage Build

The container image is built using a two-stage `Dockerfile` to separate heavy compilation dependencies from the lean runtime image [Dockerfile:1-42](). 

### Stage 1: Build Stage (`build`)
The build stage starts from `ubuntu:24.04` and installs build dependencies (`build-essential`, `cmake`, `ninja-build`, `git`, `ca-certificates`, `python3`) [Dockerfile:10-12](). It clones the pinned `llama.cpp` repository at commit `e3de715222b2667c54a267441159a5729f11155e` [Dockerfile:16-17](), applies the repository's patch series using `patches/apply.sh` [Dockerfile:18](), and executes `cmake` configured for a portable CPU-only build (`-DGGML_CPU_ALL_VARIANTS=ON`, `-DBUILD_SHARED_LIBS=ON`, `-DGGML_BACKEND_DL=ON`) [Dockerfile:19-22](). This guarantees that all x86-64 SIMD variants are compiled, allowing the engine to dynamically pick the optimal kernel for the host CPU at runtime [Dockerfile:1](). The compiled binary `llama-server`, shared libraries (`*.so*`), and `gguf-py` utilities are copied to `/out/bin` and `/out/gguf-py` [Dockerfile:23-25]().

### Stage 2: Runtime Stage
The final runtime image is built on a clean `ubuntu:24.04` base [Dockerfile:27]() and installs minimal runtime dependencies (`ca-certificates`, `curl`, `python3`, `python3-numpy`, `python3-yaml`, `libgomp1`) [Dockerfile:28-29]() required by the launch scripts and engine. It copies the compiled artifacts from the `build` stage into `/opt/openset-llm/bin` [Dockerfile:30-31](), copies application scripts (`install.sh`, `serve`, patches, kernels, scripts, data, and `docker/entrypoint.sh`) into `/opt/openset-llm/app/` [Dockerfile:32-37](), and sets execution permissions [Dockerfile:38](). The environment variable `OPENSET_LLM_HOME` is set to `/opt/openset-llm` [Dockerfile:39](), `/data/models` is declared as a `VOLUME` [Dockerfile:40](), and port `8080` is exposed [Dockerfile:41]().

```mermaid
title "Container Build and Execution Flow"
graph TD
    A["Ubuntu2404BuildStage"] -->|ClonesAndPatches| B["llama.cpp"]
    B -->|CMakeBuildAllVariants| C["PortableBinariesAndSoFiles"]
    C -->|CopyArtifacts| D["Ubuntu2404RuntimeStage"]
    E["docker/entrypoint.sh"] -->|Invokes| F["install.sh --model-only"]
    F -->|DownloadsWeights| G["/data/models/model.gguf"]
    G -->|StartsEngine| H["serve --host 0.0.0.0 --port 8080"]

    classDef default stroke:#000,fill:#fff;
```

Sources: [Dockerfile:1-42]()

---

## 2. Container Entrypoint and Volume Management

When a container starts, execution is routed through `docker/entrypoint.sh` [Dockerfile:42](). This script acts as the bridge between persistent host volumes and ephemeral container layers.

```mermaid
title "Entrypoint Initialization Workflow"
graph TD
    Start["docker/entrypoint.sh"] --> Mkdir["mkdir -p /data/models"]
    Mkdir --> Symlink["ln -sfn /data/models /opt/openset-llm/models"]
    Symlink --> CheckModel{"[ -f /data/models/model.gguf ]"}
    CheckModel -->|No| Download["/opt/openset-llm/app/install.sh --model-only"]
    CheckModel -->|Yes| Launch["exec /opt/openset-llm/app/serve --host 0.0.0.0 --port 8080"]
    Download --> Launch

    classDef default stroke:#000,fill:#fff;
```

### Script Execution Logic
1. Ensures the target model directory exists via `mkdir -p /data/models` [docker/entrypoint.sh:4]().
2. Establishes a symbolic link from `/data/models` to `/opt/openset-llm/models` to maintain directory layout expectations across scripts [docker/entrypoint.sh:5]().
3. Checks for the presence of the model weights file (`/data/models/model.gguf`). If missing, it invokes `install.sh --model-only` to download the ternary model weights from Hugging Face into the mounted volume [docker/entrypoint.sh:6]().
4. Executes the launch wrapper `serve` bound to interface `0.0.0.0` on port `8080`, forwarding any additional container arguments (`"$@"`) [docker/entrypoint.sh:7]().

Sources: [docker/entrypoint.sh:1-7]()

---

## 3. Local Orchestration via Docker Compose

For local deployments, `docker-compose.yml` provides a declarative orchestration spec that guarantees sufficient volume allocation and health checking [docker-compose.yml:1-26]().

```yaml
services:
  openset-llm:
    build:
      context: .
      dockerfile: Dockerfile
    image: openset-llm:local
    ports:
      - "127.0.0.1:8080:8080"
    volumes:
      - openset-llm-models:/data/models
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "curl -fsS http://127.0.0.1:8080/health >/dev/null || exit 1"]
      interval: 15s
      timeout: 5s
      retries: 5
      start_period: 180s
```

- **Port Binding**: Maps port `8080` strictly to `127.0.0.1` on the host to prevent accidental public exposure [docker-compose.yml:13-14]().
- **Volume persistence**: Uses a named volume `openset-llm-models` mapped to `/data/models` to preserve downloaded weights across container restarts [docker-compose.yml:15-16,25-26]().
- **Health Check**: Periodically queries `http://127.0.0.1:8080/health` using `curl` every 15 seconds with a 180-second start period to accommodate model loading time [docker-compose.yml:18-23]().

Sources: [docker-compose.yml:1-26]()

---

## 4. CI/CD Pipeline: GitHub Actions Workflow

Image building and publishing are automated via `.github/workflows/docker-image.yml` [uc: .github/workflows/docker-image.yml:1-43]().

```mermaid
title "Docker Image CI Workflow"
graph TD
    A["GitHubReleasePublished"] -->|Triggers| B["image Job on ubuntu-24.04"]
    B -->|docker build| C["ghcr.io/owner/openset-llm:build"]
    C -->|Smoke Test| D["llama-server --version"]
    D -->|Docker Login GHCR| E["Tag and Push :tag and :latest"]

    classDef default stroke:#000,fill:#fff;
```

### Workflow Steps
1. **Build**: Compiles the Docker image locally as `ghcr.io/<owner>/openset-llm:build` [.github/workflows/docker-image.yml:26-27]().
2. **Smoke Test**: Validates that the engine binary within the image starts and reports its version correctly [.github/workflows/docker-image.yml:29-30]():
   ```sh
   docker run --rm --entrypoint /opt/openset-llm/bin/llama-server -e LD_LIBRARY_PATH=/opt/openset-llm/bin "$IMAGE:build" --version
   ```
3. **Registry Publication**: When a GitHub Release is published (`release: types: [published]`), the workflow authenticates against GitHub Container Registry (`ghcr.io`), tags the image with the release tag and `:latest`, and pushes both tags [.github/workflows/docker-image.yml:7-11,32-42]().

Sources: [.github/workflows/docker-image.yml:1-42]()

---

## 5. Alternative Deployments: WSL2 and Systemd Services

For non-containerized host deployments on Windows (WSL2) and native Linux, documentation is maintained under `docs/deployment.md` [docs/deployment.md:1-65]().

### Windows (WSL2) Memory Allocation
By default, WSL2 allocates 50% of host RAM. Because the 27B ternary model requires at least 8 GB of RAM, machines with 16 GB of host RAM should configure explicit limits in `C:\Users\<YourUser>\.wslconfig` [docs/deployment.md:3-13]():
```ini
[wsl2]
memory=10GB
swap=4GB
```
WSL2 must then be restarted via PowerShell (`wsl --shutdown`) before invoking `./start` [docs/deployment.md:15-19]().

### Linux Systemd User Service
To run `./serve` as a persistent background daemon, a `systemd` user service can be configured at `~/.config/systemd/user/openset-llm.service` [docs/deployment.md:30-50]():
```ini
[Unit]
Description=openset-llm local OpenAI-compatible server
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/openset-llm
ExecStart=/path/to/openset-llm/serve --no-webui --host 127.0.0.1 --port 8080
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```
Enabled and managed via standard user-level `systemctl` commands [docs/deployment.md:52-65]():
```sh
systemctl --user daemon-reload
systemctl --user enable --now openset-llm
curl -fsS http://127.0.0.1:8080/health
```

Sources: [docs/deployment.md:1-65]()

---

## 6. Server Hardening and Security Considerations

When deploying `openset-llm` in staging or production environments, operators must account for several security constraints outlined in `SECURITY.md` [SECURITY.md:1-23]():

- **Authentication**: The server (`./serve` or `llama-server`) **does not include authentication** [SECURITY.md:11](). It listens on `127.0.0.1` by default [SECURITY.md:11](). If bound to `0.0.0.0` or deployed via Docker with published ports, an authenticating reverse proxy must be placed in front of it [SECURITY.md:11-13]().
- **Rate Limiting**: There is no built-in rate limiter; a single abusive client can occupy inference threads [SECURITY.md:14]().
- **Disk State Persistence**: Prefix states generated from prompts are cached on disk under `~/.openset-llm/state` (up to 8 states) [SECURITY.md:21-22](). Operators requiring stateless execution should pass `--no-resume` or periodically purge this directory [SECURITY.md:21-22]().
- **Supply Chain Integrity**: Prebuilt binaries downloaded via `--prebuilt` are verified against the release's `SHA256SUMS` file, protecting against corrupted downloads [SECURITY.md:17-18]().

Sources: [SECURITY.md:1-23]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/analyze.py](bench/analyze.py)
- [bench/test_context_analysis.py](bench/test_context_analysis.py)
- [bench/test_multi_analysis_classes.py](bench/test_multi_analysis_classes.py)
- [bench/test_replay_analysis_failures.py](bench/test_replay_analysis_failures.py)
- [install.sh](install.sh)
- [kernels/attn-fast.inc](kernels/attn-fast.inc)
- [patches/0008-attention-kernel.patch](patches/0008-attention-kernel.patch)
- [scripts/graft_mtp.py](scripts/graft_mtp.py)
- [tests/test_attention_concurrent_graphs.py](tests/test_attention_concurrent_graphs.py)
- [tests/test_attention_workspace.py](tests/test_attention_workspace.py)
- [tests/test_graft_alignment.py](tests/test_graft_alignment.py)
- [tests/test_graft_atomic_output.py](tests/test_graft_atomic_output.py)
- [tests/test_graft_byte_order.py](tests/test_graft_byte_order.py)
- [tests/test_graft_metadata_types.py](tests/test_graft_metadata_types.py)
- [tests/test_graft_output_identity.py](tests/test_graft_output_identity.py)
- [tests/test_graft_sidecar_compatibility.py](tests/test_graft_sidecar_compatibility.py)
- [tests/test_install_download_validation.py](tests/test_install_download_validation.py)
- [tests/test_install_range_fallback.py](tests/test_install_range_fallback.py)

</details>



## Purpose and Scope

This page defines technical terms, runtime abbreviations, benchmark dimensions, and architecture concepts used across the `openset-llm` codebase. Each entry bridges conceptual terminology to its underlying implementation, configuration flags, and file paths.

---

## Architectural and Runtime Terms

### Arm
An isolated engine configuration, build variant, or command-line setting tested within the benchmark suite (e.g., `ours`, `ours_ns`, `ik`, `prism`).
- **Sources**: `bench/analyze.py:67-88` [bench/analyze.py:67-88]()

### Box
A designated physical or virtual test machine node (e.g., `e1`, `e2`, `e3`, `d1`) housing specific hardware characteristics (such as Ice Lake or Zen 4 CPUs) used for comparative benchmark execution.
- **Sources**: `bench/analyze.py:5-12` [bench/analyze.py:5-12]()

### CPU Path
The capability-detection routine that inspects CPU instruction sets via `/proc/cpuinfo` to select between full AVX-512 VNNI + VBMI kernels, partial VNNI paths, or 256-bit AVX2 fallback engines.
- **Sources**: `install.sh:59-83` [install.sh:59-83]()

### Engine-ID
A unique, deterministic build fingerprint hash computed from the pinned llama.cpp fork commit SHA, patch files, and custom SIMD kernel sources.
- **Sources**: `install.sh:48-50` [install.sh:48-50]()

### GGUF (Grand Unified Format)
The file format used to store model weights, tokenizer metadata, and tensor configurations, parsed and written via Python bindings using `GGUFReader` and `GGUFWriter`.
- **Sources**: `scripts/graft_mtp.py:32-35` [scripts/graft_mtp.py:32-35]()

### Grafting
The deterministic structural merging process that extracts the next-token-prediction layer (`blk.64.*`) from an MTP sidecar GGUF and appends it to a base model GGUF while incrementing the tensor block count.
- **Sources**: `scripts/graft_mtp.py:1-93` [scripts/graft_mtp.py:1-93]()

### KV Quant (KV Cache Quantization)
Low-bit representations for Key-Value cache tensors (`GGML_TYPE_Q8_K`, `GGML_TYPE_KV4`, `GGML_TYPE_KV5`, `GGML_TYPE_KV6`) designed to compress memory footprint during attention calculations.
- **Sources**: `kernels/attn-fast.inc:8-45` [kernels/attn-fast.inc:8-45](), `patches/0008-attention-kernel.patch:5-10` [patches/0008-attention-kernel.patch:5-10]()

### MTP Head (Next-Token-Prediction Head)
An auxiliary transformer block trained to predict subsequent tokens, grafted onto base models to enable speculative decoding and speed up token generation.
- **Sources**: `scripts/graft_mtp.py:1-9` [scripts/graft_mtp.py:1-9](), `install.sh:10` [install.sh:10]()

### Pass@1
A correctness metric representing the percentage of programming or reasoning benchmark problems solved successfully on the first candidate generation attempt.
- **Sources**: `README.md:50-52` [README.md:50-52]()

### Prefix State
Persistent prompt evaluation states stored under `~/.openset-llm/state` to allow multi-turn chat sessions and streaming requests to resume without re-evaluating prompt token history.
- **Sources**: `install.sh:18-18` [install.sh:18-18]()

### Shard / Split
Partitioning strategies that divide key-value chunks, query groups, or execution tasks across thread pools and compute nodes during flash-attention and graph execution.
- **Sources**: `kernels/attn-fast.inc:14-19` [kernels/attn-fast.inc:14-19](), `patches/0008-attention-kernel.patch:16-33` [patches/0008-attention-kernel.patch:16-33]()

### Speculative Decoding
An inference optimization strategy where lightweight draft heads propose multi-token sequences that are verified in parallel batches against the ternary base model.
- **Sources**: `install.sh:10` [install.sh:10]()

### Ternary / PTQ1_0
Post-training quantization format where model weights are constrained to ternary values (`-1`, `0`, `1`), represented in model files such as `Ternary-Bonsai-2-27B-PTQ1_0.gguf`.
- **Sources**: `README.md:68-70` [README.md:68-70](), `install.sh:22` [install.sh:22]()

### TTFT & LCP
Metrics evaluating **Time to First Token** (initial latency before streaming begins) and **Long Context Processing** throughput stability over extended sequence lengths.
- **Sources**: `README.md:50-52` [README.md:50-52]()

---

## Conceptual to Code Entity Mappings

The following diagrams illustrate how high-level architectural concepts correspond directly to source code entities, functions, and files within `openset-llm`.

### Diagram 1: System Concepts to Implementation Modules

```mermaid
graph TD
    subgraph "Natural Language Space"
      NC1["Model Grafting Pipeline"]
      NC2["CPU Feature Detection"]
      NC3["Fused Attention Kernel"]
    end

    subgraph "Code Entity Space"
      CE1["scripts/graft_mtp.py:main()"]
      CE2["install.sh:cpu_path()"]
      CE3["kernels/attn-fast.inc:attnf_forward()"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
```
- **Sources**: `install.sh:59-83` [install.sh:59-83](), `scripts/graft_mtp.py:20-97` [scripts/graft_mtp.py:20-97](), `kernels/attn-fast.inc:1-50` [kernels/attn-fast.inc:1-50]()

### Diagram 2: Benchmark and Packaging Concepts to Analysis Modules

```mermaid
graph TD
    subgraph "Natural Language Space"
      BC1["Test Environment Node (Box)"]
      BC2["Engine Variant (Arm)"]
      BC3["Build Fingerprint Hash"]
    end

    subgraph "Code Entity Space"
      CC1["bench/analyze.py:box_of()"]
      CC2["bench/analyze.py:short()"]
      CC3["install.sh:engine_id()"]
    end

    BC1 --> CC1
    BC2 --> CC2
    BC3 --> CC3
```
- **Sources**: `install.sh:48-50` [install.sh:48-50](), `bench/analyze.py:46-47` [bench/analyze.py:46-47](), `bench/analyze.py:63-102` [bench/analyze.py:63-102]()