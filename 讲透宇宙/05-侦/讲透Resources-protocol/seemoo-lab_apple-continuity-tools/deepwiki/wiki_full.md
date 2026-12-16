# Page: Overview — Apple Continuity Reverse Engineering Toolkit

# Overview — Apple Continuity Reverse Engineering Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The Apple Continuity Reverse Engineering Toolkit is a collection of utilities designed to analyze and reverse-engineer Apple's wireless ecosystem protocols and services, including AirDrop, Wi-Fi Password Sharing, Handoff, and Offline Finding [README.md:1-3](). The toolkit assists security researchers in auditing daemon communications, tracking process behaviors, and intercepting sensitive runtime data on macOS.

Sources: [README.md:1-3]()

## Architecture and Runtime Environment

The toolkit employs a dual Python and Node.js runtime environment to handle diverse tasks ranging from log parsing and process automation to dynamic instrumentation via Frida [README.md:7-10](). Environment provisioning is orchestrated via a `Makefile` target pipeline that sets up a Python virtual environment and installs required package dependencies [README.md:9-15]().

```mermaid
graph TD
    User["User"] -->|RunCmd| MakeVenv["Makefile:make venv"]
    MakeVenv --> PyEnv["Python Virtual Environment (venv/)"]
    User -->|RunCmd| MakeInstall["Makefile:make install"]
    MakeInstall --> PyDeps["Python Dependencies (pip)"]
    MakeInstall --> NodeDeps["Node.js Dependencies (npm)"]
    PyEnv --> Runtime["Dual Python/Node Runtime"]
    PyDeps --> Runtime
    NodeDeps --> Runtime

    subgraph "Code Entity Space"
        MakeVenv
        MakeInstall
        PyEnv
        PyDeps
        NodeDeps
    end
```
*Figure 1: Runtime environment setup bridging Makefile targets to Python and Node.js dependencies.*

Sources: [README.md:7-17]()

## Core Toolkit Subsystems

The toolkit comprises three primary analysis tools, each targeting a distinct layer of the macOS operating system and Apple Continuity stack [README.md:41-46](). 

1. **`process_recon`**: Scans macOS unified system logs to identify active processes, subsystems, and categories involved in specific Apple Continuity services [README.md:41-43]().
2. **`keychain_access`**: Monitors target processes for keychain queries by injecting a Frida script (`hook_SecItemCopyMatching.js`) that hooks `SecItemCopyMatching` and extracts queried credentials [README.md:41,44]().
3. **`continuity_messages`**: Intercepts and records inter-device messages processed by the `rapportd` daemon for services like Handoff and Universal Clipboard using an LLDB debugging script (`continuity_messages.sh` with `packet_breakpoints.txt`) [README.md:41,45]().

```mermaid
graph TD
    Toolkit["Apple Continuity Toolkit"] --> PR["process_recon Tool"]
    Toolkit --> KA["keychain_access Tool"]
    Toolkit --> CM["continuity_messages Tool"]

    PR -->|Executes| PRScript["process_recon.py"]
    KA -->|Executes| KAScript["keychain_access.py"]
    KA -->|Injects| JSHook["frida_scripts/hook_SecItemCopyMatching.js"]
    CM -->|Executes| CMScript["continuity_messages.sh"]
    CM -->|Configures| LldbCfg["packet_breakpoints.txt"]

    subgraph "Code Entity Space"
        PRScript
        KAScript
        JSHook
        CMScript
        LldbCfg
    end
```
*Figure 2: Subsystem mapping from toolkit features to concrete script entrypoints and instrumentation files.*

Sources: [README.md:41-46]()

## System Integrity Protection (SIP) Requirements

Because several tools inspect privileged system daemons or use dynamic instrumentation on system processes, users must partially or fully disable macOS System Integrity Protection (SIP) [README.md:19-21](). Disabling SIP requires booting into macOS Recovery Mode (`⌘+R`) and executing configuration commands via the terminal [README.md:22-29](). 

- Full or partial SIP deactivation is required depending on the tool (e.g., debugging features for `continuity_messages`, or broader exemptions for system-level `keychain_access`) [README.md:21-29,41-46]().
- Standard unprivileged execution is sufficient only for log-scanning utilities like `process_recon` [README.md:41-43]().

Sources: [README.md:19-35](), [README.md:41-46]()

## Child Pages

For detailed instructions and internal architecture documentation, consult the following child pages:
- [Getting Started — Environment Setup and Prerequisites](#1.1) — Detailed setup guide covering virtual environment creation (`make venv`), dependency installation (`make install`), Node.js setup, and Recovery Mode SIP configurations (`csrutil`) [README.md:7-35]().
- [Build System and Development Tooling](#1.2) — Covers `Makefile` targets, pip-tools dependency management, and code formatting tools [README.md:7-15]().

Sources: [README.md:7-35]()

---

# Page: Getting Started — Environment Setup and Prerequisites

# Getting Started — Environment Setup and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive setup guide for the Apple Continuity Reverse Engineering Toolkit. The toolkit relies on a dual runtime environment combining Python (for automation, log analysis, and Frida-based instrumentation) and Node.js (for code formatting via Prettier). Furthermore, certain components interact with low-level system daemons and kernel APIs, necessitating specific modifications to macOS System Integrity Protection (SIP). 

This guide covers:
- Creating and configuring the Python virtual environment via `[Makefile:1-35]()`.
- Managing Python dependencies using `pip-tools` and `[requirements.in:]()` / `[requirements.txt:1-40]()`.
- Setting up Node.js dependencies via `[package.json:1-5]()` and `[package-lock.json:1-32]()`.
- Configuring macOS SIP in Recovery Mode for privileged tools like `keychain_access` and `continuity_messages`.

---

## Python Virtual Environment Setup

The toolkit utilizes a Python virtual environment (`venv`) to isolate dependencies from the global Python installation. The build automation is handled entirely through the root `[Makefile:1-35]()`.

### Virtual Environment Creation

To create the virtual environment directory (`venv/`), execute the `venv` target or the default `install` target [[Makefile:1-4]()]:

```bash
make venv
```

Under the hood, the `Makefile` invokes Python 3 to establish the virtual environment [[Makefile:29-30]()]:
```makefile
$(VENV):
	python3 -m venv $@
```

### Activation and Verification

Before running dependency installation or executing tools, the virtual environment must be activated in your shell:

```bash
source venv/bin/activate
```

The `[Makefile:6-12]()` includes a safeguard target `testvenv` that checks whether `VIRTUAL_ENV` is set in the environment:

```makefile
testvenv:
ifeq ($(VIRTual_ENV), )
	@echo "Virtual Python environment is not activated. Install and activate via:"
	@echo "make venv"
	@echo "source $(VENV)/bin/activate"
	@exit 1
endif
```

```
+-------------------------------------------------------+
|                "Natural Language Space"               |
|      "User runs make install or python commands"      |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  "Code Entity Space"                  |
|  [Makefile:6-12]() -> testvenv checks $(VIRTUAL_ENV)  |
|  [Makefile:29-30]() -> $(VENV) target runs python3    |
+-------------------------------------------------------+
```

Sources: `[Makefile:1-35](), [README.md:9-16]()`

---

## Dependency Management and Installation

The toolkit manages dependencies using a dual-ecosystem approach: Python packages for core functionality and instrumentation, and Node.js packages for development tooling.

### Python Requirements Pipeline (`pip-tools`)

Python dependencies are specified at a high level in `[requirements.in:1-4]()`:
- `black` (Code formatting)
- `frida-tools` (Dynamic instrumentation CLI)
- `iso8601` (Timestamp parsing)
- `isort` (Import sorting)

The locked dependency tree is compiled into `[requirements.txt:1-40]()` via `pip-tools` [[Makefile:24-28]()]:
```makefile
requirements.txt: requirements.in
	make testvenv
	$(PYTHON) -m pip install pip-tools
	$(PYTHON) -m piptools compile requirements.in
```

### Full Installation Target

Running the main installation command [[README.md:9-16]()]:
```bash
make install
```
executes the `install` target in `[Makefile:19-23]()`:
1. Validates that the virtual environment is active via `testvenv` [[Makefile:20]()].
2. Installs Python packages listed in `[requirements.txt:1-40]()` using `pip` [[Makefile:21]()].
3. Installs Node.js development dependencies specified in `[package.json:1-5]()` via `npm install` [[Makefile:22]()].

```
+-----------------------------------------------------------------+
|                    "Natural Language Space"                     |
|         "Developer sets up Python and Node dependencies"        |
+--------------------------------+--------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                       "Code Entity Space"                       |
|  [requirements.in:1-4]() ---> [requirements.txt:1-40]()           |
|  [Makefile:19-23]() --------> install target executes pip/npm   |
|  [package.json:1-5]() ------> npm install local devDependencies |
+-----------------------------------------------------------------+
```

Sources: `[Makefile:1-35](), [requirements.in:1-4](), [requirements.txt:1-40](), [package.json:1-5]()`

---

## Node.js and npm Setup

Node.js is integrated solely for code formatting maintenance via Prettier (`[package.json:1-5]()`). The locked versions are defined in `[package-lock.json:1-32]()` which locks `prettier` at version `2.2.1` [[package-lock.json:8-12]()].

To install Node.js dependencies manually without Python steps:
```bash
npm install
```
This ensures formatting rules configured in the toolkit can be enforced via `make autoformat` [[Makefile:14-18]()].

Sources: `[package.json:1-5](), [package-lock.json:1-32](), [Makefile:14-18]()`

---

## macOS System Integrity Protection (SIP) Configuration

Certain tools in the toolkit interact with low-level system daemons, inject into platform binaries, or inspect protected system keychains. Consequently, they require modifying macOS System Integrity Protection (SIP) [[README.md:19-35]()].

### SIP Requirements Summary

| Tool | Subsystem & Target | Required SIP Configuration | Reason |
| :--- | :--- | :--- | :--- |
| `process_recon` | `process_recon.py` | None (`—`) | Reads standard unified system logs via public APIs [[README.md:43]()]. |
| `keychain_access` | `keychain_access.py` & Frida hook | All (for system processes) | Intercepts `SecItemCopyMatching` inside protected system processes via Frida [[README.md:44]()]. |
| `continuity_messages` | `continuity_messages.sh` | `debugging` | Allows LLDB to attach to restricted system daemons like `rapportd` [[README.md:45]()]. |

### Procedure to Modify SIP

1. **Reboot into Recovery Mode**: Restart your Mac and hold down `⌘ + R` until the Apple logo or recovery utility window appears [[README.md:22]()].
2. **Open Terminal**: In Recovery Mode, navigate to **Utilities > Terminal** from the top menu bar [[README.md:22]()].
3. **Execute SIP Modification Command**:
   - To disable specific features (e.g., debugging restrictions):
     ```bash
     csrutil enable --without debugging
     ```
   - To fully disable SIP (required for invasive system process instrumentation):
     ```bash
     csrutil disable
     ```
4. **Reboot**: Restart your Mac normally back into macOS [[README.md:22]()].

### Restoring SIP

To restore default system security settings after analysis is complete, boot back into Recovery Mode (`⌘ + R`), open Terminal, and run [[README.md:31-35]:]

```bash
csrutil enable
```

```
+-------------------------------------------------------------------+
|                     "Natural Language Space"                      |
|       "User configures Recovery Mode to bypass macOS SIP"         |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                       "Code Entity Space"                         |
|  [README.md:22-35]() --------> Recovery Mode boot instructions    |
|  [README.md:41-46]() --------> Tool-specific SIP feature matrix   |
+-------------------------------------------------------------------+
```

Sources: `[README.md:19-46]()`

---

# Page: Build System and Development Tooling

# Build System and Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierrc.json](.prettierrc.json)
- [Makefile](Makefile)

</details>



## Purpose and Scope
This page details the build system, dependency management pipeline, and code formatting tooling used across the Apple Continuity Reverse Engineering Toolkit. The build system is orchestrated via a POSIX-compliant `[Makefile]()` and configuration files such as `[/.prettierrc.json]()`, automating virtual environment checks, Python and Node.js dependency installation, compilation via `pip-tools`, and strict code formatting passes.

---

## Makefile Targets and Execution Workflow
The `[Makefile]()` defines explicit targets to govern environment bootstrapping, dependency resolution, formatting, and cleanup. 

| Target | Prerequisites | Description |
| :--- | :--- | :--- |
| `default` | `install` | Default target invoked when running `make` without arguments `[Makefile:4]()`. |
| `venv` | None | Instantiates a local Python virtual environment directory `[Makefile:29-30]()`. |
| `testvenv` | None | Asserts that `$(VIRTUAL_ENV)` is active; exits with status `1` otherwise `[Makefile:6-12]()`. |
| `install` | `requirements.txt`, `package-lock.json` | Validates the virtual environment, installs Python packages via `pip`, and installs Node modules via `npm` `[Makefile:19-23]()`. |
| `requirements.txt` | `requirements.in` | Validates the virtual environment and compiles `requirements.in` into `requirements.txt` via `pip-tools` `[Makefile:24-28]()`. |
| `autoformat` | `install` | Executes code formatters (`black`, `isort`, `prettier`) across the codebase `[Makefile:14-17]()`. |
| `clean` | None | Recursively removes the local virtual environment directory `[Makefile:32-33]()`. |

```mermaid
graph TD
  target_default["default"] --> target_install["install"]
  target_install --> target_testvenv["testvenv"]
  target_install --> target_reqs["requirements.txt"]
  target_reqs --> target_testvenv
  target_reqs --> target_piptools["piptools compile"]
  target_venv["venv"] --> target_venv_cmd["python3 -m venv venv"]
  target_autoformat["autoformat"] --> target_install
  target_autoformat --> cmd_black["black ."]
  target_autoformat --> cmd_isort["isort **/*.py"]
  target_autoformat --> cmd_prettier["npx prettier --write ."]
  target_clean["clean"] --> cmd_rm["rm -R venv"]
```
*Sources: `[Makefile:1-35]()`*

---

## Dependency Compilation Pipeline (`pip-tools`)
Dependency management separates high-level requirements specification from locked production dependency trees. 
1. **Virtual Environment Verification**: The `requirements.txt` target depends on `testvenv` to ensure operations execute inside an active virtual environment `[Makefile:24-25]().`
2. **Pip-tools Provisioning**: The pipeline installs `pip-tools` dynamically if missing `[Makefile:26]()`.
3. **Compilation**: The target executes `$(PYTHON) -m piptools compile requirements.in` to translate loose constraints from `requirements.in` into pinned, reproducible entries inside `requirements.txt` `[Makefile:27]`.

---

## Code Formatting and Linting Pipeline
To maintain uniform code style across both Python and JavaScript/markup components, the `autoformat` target chains three formatters in a deterministic order:
* **`black`**: Formats all Python files in the root directory via `black .` `[Makefile:15]()`.
* **`isort`**: Sorts Python imports recursively across all subdirectories via `isort **/*.py` `[Makefile:16]()`.
* **`prettier`**: Formats non-Python assets via `npx prettier --write .` `[Makefile:17]()`, governed by the configuration file `[/.prettierrc.json:1]()`.

```mermaid
graph TD
  reqs_in["requirements.in"] -->|"piptools compile"| reqs_txt["requirements.txt"]
  reqs_txt -->|"pip install -r requirements.txt"| py_env["Python Virtual Environment"]
  pkg_lock["package-lock.json"] -->|"npm install"| node_modules["node_modules"]
  py_files["*.py"] -->|"black ."| black_pass["Black Formatting Pass"]
  black_pass -->|"isort **/*.py"| isort_pass["Isort Import Sorting"]
  all_files["Toolkit Source Tree"] -->|"npx prettier --write ."| prettier_pass["Prettier Formatting Pass"]
  prettier_pass --> config_json["config .prettierrc.json"]
```
*Sources: `[Makefile:14-28](), [/.prettierrc.json:1]()`*

---

# Page: Process Reconnaissance Tool (process_recon)

# Process Reconnaissance Tool (process_recon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [process_recon/README.md](process_recon/README.md)
- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



The `process_recon` subsystem provides automated reconnaissance of macOS unified logs by scanning for user-defined keywords. When reverse-engineering undocumented or proprietary Apple Continuity protocols (such as AirDrop, Handoff, or Universal Clipboard), researchers often face a vast ecosystem of system daemons and processes. `process_recon` bridges the gap between natural language feature names and the underlying system binaries, categories, and subsystems handling those features [process_recon/README.md:1-5].

For detailed information on how to run and configure the tool, see [process_recon.py — CLI Interface and Usage](#2.1). For a deep dive into the underlying data pipeline, predicate construction, and log parsing mechanics, see [process_recon.py — Internal Architecture](#2.2).

## Subsystem Role and Architecture Overview

At a high level, `process_recon` acts as a wrapper around the native macOS `log` command-line utility. It constructs case-insensitive search predicates from user-provided keywords, spawns a background stream of unified log entries, parses the incoming JSON stream, and aggregates occurrences across three distinct dimensions: process image paths (`processes`), logging categories (`categories`), and logging subsystems (`subsystems`) [process_recon/process_recon.py:8-26, process_recon/process_recon.py:41-65].

The following diagram bridges the natural language concepts used during reverse engineering to the actual code entities and functions implemented in `process_recon.py`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserKeywords('airdrop','handoff')"]
        NL2["TargetServiceInteraction(Finder,SharingPane)"]
        NL3["DiscoverySummary(Processes,Categories,Subsystems)"]
    end

    subgraph "CodeEntitySpace"
        CE1["construct_predicate(keywords) [process_recon/process_recon.py:28-38]"]
        CE2["gather_logs(keywords,verbose) [process_recon/process_recon.py:41-65]"]
        CE3["process_log_entry(obj,verbose) [process_recon/process_recon.py:13-26]"]
        CE4["GlobalDictionaries(processes,subsystems,categories) [process_recon/process_recon.py:8-10]"]
        CE5["print_summary() [process_recon/process_recon.py:83-93]"]
    end

    NL1 --> CE1
    CE1 --> CE2
    NL2 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
    CE5 --> NL3
```
*Sources: [process_recon/README.md:1-54](), [process_recon/process_recon.py:1-100]()*

## Data Flow and Aggregation Pipeline

To illustrate how raw log streams are transformed into actionable reconnaissance insights, the pipeline manages state via global dictionaries that accumulate frequencies during execution. When the user terminates the capture session via keyboard interrupt, the tool computes a frequency-sorted breakdown of all interacting binaries and subsystems [process_recon/process_recon.py:8-26, process_recon/process_recon.py:55-93].

The following diagram details the data flow between system subprocesses and the internal data structures:

```mermaid
graph LR
    subgraph "SystemSpace"
        OS["macOSUnifiedLoggingSystem"]
    end

    subgraph "CodeEntitySpace"
        CMD["subprocess.Popen(log_command) [process_recon/process_recon.py:53-53]"]
        PIPE["stdout.PIPE [process_recon/process_recon.py:53-53]"]
        JSON["json.load(f) [process_recon/process_recon.py:63-63]"]
        PARSER["process_log_entry() [process_recon/process_recon.py:13-26]"]
        DICT["processes,subsystems,categories [process_recon/process_recon.py:8-10]"]
    end

    OS -->|StreamJSON| CMD
    CMD --> PIPE
    PIPE --> JSON
    JSON --> PARSER
    PARSER --> DICT
```
*Sources: [process_recon/process_recon.py:8-65]()*

## Subsystem Documentation Index

- **CLI Interface and Usage**: See [process_recon.py — CLI Interface and Usage](#2.1) for command-line arguments, execution workflows, and sample discovery output.
- **Internal Architecture**: See [process_recon.py — Internal Architecture](#2.2) for predicate generation rules, subprocess management, and frequency sorting algorithms.

Sources: [process_recon/README.md:1-54](), [process_recon/process_recon.py:1-100]()

---

# Page: process_recon.py — CLI Interface and Usage

# process_recon.py — CLI Interface and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [process_recon/README.md](process_recon/README.md)
- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



## Purpose and Scope

This page documents the command-line interface, execution workflow, and sample outputs for `process_recon.py`, the entry point for the process reconnaissance subsystem within the Apple Continuity Reverse Engineering Toolkit. The tool is designed to scan macOS unified logs in real-time, filtering for user-specified keywords and aggregating the results by process image path, subsystem, and category. This provides researchers with an entry point to discover which system daemons, binaries, and OS subsystems are involved in specific Continuity features (such as AirDrop, Handoff, or Universal Clipboard).

Sources: `process_recon/README.md:1-5`(), `process_recon/process_recon.py:1-10`()

---

## Command-Line Interface

The script uses Python's standard `argparse` library to accept positional keyword arguments and optional configuration flags.

```
usage: process_recon.py [-h] [-v] keywords [keywords ...]

positional arguments:
  keywords       One or more keywords to scan for

optional arguments:
  -h, --help     show this help message and exit
  -v, --verbose  Print individual log entries
```

### Arguments

- `keywords`: One or more case-insensitive strings (`str`) passed as positional arguments (`nargs="+"`) [process_recon/process_recon.py:70-75](). These are used by `construct_predicate()` to build the unified logging predicate [process_recon/process_recon.py:28-38]().
- `-v`, `--verbose`: An action flag (`action="store_true"`) that toggles live printing of individual log entries as they are streamed and processed [process_recon/process_recon.py:76-78](). When active, `process_log_entry()` prints each matching entry in the format `process (subsystem) [category]: message` [process_recon/process_recon.py:24-25]().

Sources: `process_recon/README.md:8-17`(), `process_recon/process_recon.py:67-79`()

---

## Execution Workflow

The operational lifecycle of `process_recon.py` follows a four-step interactive pattern:

```
+-------------------------------------------------------------------------------------------------+
|                                    Execution Workflow                                           |
|                                                                                                 |
|  1. Run Script                                                                                  |
|     [process_recon/process_recon.py:main()] ---> Spawns `log stream` subprocess                 |
|                                                  via [process_recon/process_recon.py:gather_logs()] |
|                                                                                                 |
|  2. Interact with Target Service                                                                |
|     User triggers macOS service (e.g. open Sharing pane, AirDrop file)                            |
|                                                                                                 |
|  3. Stop Execution via Ctrl+C                                                                   |
|     KeyboardInterrupt caught by [process_recon/process_recon.py:gather_logs()]                    |
|                                                                                                 |
|  4. View Frequency Summary                                                                      |
|     [process_recon/process_recon.py:print_summary()] outputs sorted processes, categories,      |
|     and subsystems                                                                              |
+-------------------------------------------------------------------------------------------------+
```

Diagram: Workflow Architecture and Code Mapping
Sources: `process_recon/README.md:21-25`(), `process_recon/process_recon.py:41-94`()

### Workflow Steps

1. **Run**: Execute the script from the terminal, providing one or more keywords (e.g., `python3 process_recon.py airdrop`) [process_recon/README.md:31](). The script compiles the predicate, spawns the macOS `log stream` utility via `subprocess.Popen`, and waits [process_recon/process_recon.py:41-57]().
2. **Interact**: Perform actions on the macOS host that exercise the target subsystem (e.g., opening the sharing preferences or initiating an AirDrop transfer) [process_recon/README.md:21-24]().
3. **Interrupt**: Press `Ctrl+C` (`KeyboardInterrupt`) to terminate the active log stream [process_recon/README.md:33](), [process_recon/process_recon.py:58-59]().
4. **Summary**: The script reads the buffered JSON output from the log stream, parses each entry, and prints a frequency-sorted summary of discovered processes, categories, and subsystems [process_recon/process_recon.py:60-64, 83-94]().

Sources: `process_recon/README.md:21-28`(), `process_recon/process_recon.py:41-94`()

---

## Example Output and Log Anatomy

When targeting the keyword `airdrop` during a Finder sharing interaction, the tool outputs a structured breakdown of system actors.

```
$ python3 process_recon.py airdrop
Scanning logs for ['airdrop']. Press Ctrl+C to stop ...
^C

Discovery summary:
Processes (4):
	/usr/libexec/sharingd (28)
	/System/Library/CoreServices/Finder.app/Contents/MacOS/Finder (24)
	/kernel (3)
	/usr/libexec/runningboardd (2)
Categories (7):
	User Defaults (21)
	strings (15)
	AirDrop (5)
	resources (5)
	Daemon (3)
	Browser (3)
	assertion (2)
Subsystems (4):
	com.apple.defaults (21)
	com.apple.CFBundle (20)
	com.apple.sharing (11)
	com.apple.runningboard (2)
```

### Data Extraction Architecture

```
+---------------------------------------------------------------------------+
|                          Data Extraction Flow                             |
|                                                                           |
|  [macOS Unified Log Subsystem]                                            |
|               |                                                           |
|               v (JSON Stream via subprocess.Popen)                        |
|  [process_recon/process_recon.py:gather_logs()]                           |
|               |                                                           |
|               v (json.load parsing)                                       |
|  [process_recon/process_recon.py:process_log_entry()]                     |
|         |                     |                     |                     |
|         v                     v                     v                     |
|    `processes`          `subsystems`          `categories`                |
|   (Dict: Path -> Count) (Dict: Sub -> Count) (Dict: Cat -> Count)         |
|         |                     |                     |                     |
|         +---------------------+---------------------+                     |
|                               |                                           |
|                               v                                           |
|             [process_recon/process_recon.py:print_summary()]              |
|                               |                                           |
|                               v                                           |
|                  [Frequency-Sorted Output]                                |
+---------------------------------------------------------------------------+
```

Diagram: Data Extraction and Aggregation Pipeline
Sources: `process_recon/process_recon.py:13-26, 41-65, 83-94`()

Each JSON log entry captured by `gather_logs()` is inspected by `process_log_entry(obj, verbose)` [process_recon/process_recon.py:13-26](), which extracts the following keys:
- `obj["processImagePath"]`: Mapped to the global `processes` dictionary to track binary execution frequency [process_recon/process_recon.py:14, 18-19]().
- `obj["subsystem"]`: Mapped to the global `subsystems` dictionary [process_recon/process_recon.py:15, 20-21]().
- `obj["category"]`: Mapped to the global `categories` dictionary [process_recon/process_recon.py:16, 22-23]().
- `obj["eventMessage"]`: Displayed conditionally if `verbose=True` [process_recon/process_recon.py:17, 24-25]().

Sources: `process_recon/README.md:27-54`(), `process_recon/process_recon.py:13-26`()

---

# Page: process_recon.py — Internal Architecture

# process_recon.py — Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



## Purpose and Scope

This page provides a deep dive into the internal data pipeline and architecture of `process_recon/process_recon.py`. It details how user-supplied keywords are compiled into macOS unified logging predicates, how the macOS `log stream` subprocess is managed, how JSON log entries are parsed and aggregated into global tracking dictionaries, and how frequency-sorted summaries are generated upon termination.

Sources: `process_recon/process_recon.py:1-101`()

---

## Data Pipeline Architecture

The following diagram illustrates the complete execution data flow within `process_recon.py`, bridging user-facing operational concepts to internal code entities such as `construct_predicate()`, `gather_logs()`, `process_log_entry()`, and `print_summary()`.

```mermaid
graph TD
    CLI["User CLI Input"] -->|args.keywords| Main["main()"]
    Main -->|keywords| CP["construct_predicate()"]
    CP -->|Predicate String| GL["gather_logs()"]
    GL -->|Subprocess Command| macOS["macOS log stream"]
    macOS -->|JSON Stream| Pipe["subprocess.PIPE"]
    Pipe -->|KeyboardInterrupt / EOF| JSONLoad["json.load(f)"]
    JSONLoad -->|Log Object| PLE["process_log_entry()"]
    PLE -->|Updates| Dicts["Global Dictionaries: processes, subsystems, categories"]
    Main -->|Summary Trigger| PS["print_summary()"]
    Dicts -->|Sorted Frequency Map| PS
    PS -->|Stdout Output| Terminal["Terminal Output"]
```
*Figure 1: High-level data flow pipeline mapping execution stages to core functions.*

Sources: `process_recon/process_recon.py:28-97`()

---

## Predicate Construction (`construct_predicate`)

The `construct_predicate()` function [process_recon/process_recon.py:28-38]() translates a list of search keywords into a unified logging predicate compatible with the macOS `log` command line utility.

### Implementation Details

* Iterates through the provided `keywords` collection [process_recon/process_recon.py:32]().
* Utilizes the `CONTAINS[c]` operator to enforce case-insensitive substring matching against the message body (`composedMessage`) [process_recon/process_recon.py:30-33]().
* Chains multiple predicates together using the logical `OR` operator [process_recon/process_recon.py:37]().

```python
def construct_predicate(keywords: str):
    # Valid predicates via `log help predicates`
    CONTAINS = "CONTAINS[c]"  # [c] for case-insensitive matching
    predicates = None
    for keyword in keywords:
        predicate = f"composedMessage {CONTAINS} '{keyword}'"
        if predicates is None:
            predicates = predicate
        else:
            predicates = f"{predicates} OR {predicate}"
    return predicates
```

Sources: `process_recon/process_recon.py:28-38`()

---

## Subprocess Log Stream Execution (`gather_logs`)

The `gather_logs()` function [process_recon/process_recon.py:41-65]() manages the execution lifecycle of the external macOS logging utility.

### Subprocess Invocation Flow

1. **Command Assembly**: Constructs the argument vector targeting `log stream` with JSON output formatting, debug log level, and the predicate string returned by `construct_predicate()` [process_recon/process_recon.py:42-51]().
2. **Process Spawn**: Uses `subprocess.Popen` with `stdout=subprocess.PIPE` to spawn the background streaming process [process_recon/process_recon.py:53]().
3. **Event Interception**: Blocks execution using a `threading.Event().wait()` loop until a `KeyboardInterrupt` (`Ctrl+C`) is caught [process_recon/process_recon.py:55-59]().
4. **Stream Consumption**: Upon interruption, reads and discards the first line (header/garbage) of standard output, then parses the remaining stream using `json.load()` [process_recon/process_recon.py:61-63]().

```mermaid
sequenceDiagram
    participant M as main()
    participant GL as gather_logs()
    participant P as subprocess.Popen
    participant S as macOS log stream

    M->>GL: gather_logs(keywords, verbose)
    GL->>P: subprocess.Popen(log_command)
    P->>S: Spawn `log stream --style json ...`
    Note over GL,S: Streams logs until KeyboardInterrupt
    GL->>GL: Catch KeyboardInterrupt
    GL->>P: Read popen.stdout
    P-->>GL: JSON Log Stream Data
    GL->>GL: json.load(f) iterates objects
```
*Figure 2: Sequence diagram illustrating `gather_logs()` subprocess coordination.*

Sources: `process_recon/process_recon.py:41-65`()

---

## Log Entry Parsing and Aggregation (`process_log_entry`)

Each parsed JSON log object is processed by `process_log_entry()` [process_recon/process_recon.py:13-26](), which updates global frequency tracking state.

### Global Dictionaries
* `processes`: Maps `processImagePath` strings to occurrence counts [process_recon/process_recon.py:8]().
* `subsystems`: Maps `subsystem` identifiers to occurrence counts [process_recon/process_recon.py:9]().
* `categories`: Maps logging `category` names to occurrence counts [process_recon/process_recon.py:10]().

### Parsing Logic
For every log entry dictionary `obj`:
* Extracts `processImagePath`, `subsystem`, `category`, and `eventMessage` [process_recon/process_recon.py:14-17]().
* Increments respective counters in global dictionaries if fields are populated [process_recon/process_recon.py:18-23]().
* Conditionally prints formatted entries if `verbose=True` [process_recon/process_recon.py:24-25]().

Sources: `process_recon/process_recon.py:8-26`()

---

## Summary Generation and Sorting (`print_summary`)

Once log collection terminates, `main()` [process_recon/process_recon.py:67-100]() invokes the nested `print_summary()` helper function [process_recon/process_recon.py:83-89]() to display discovered metrics.

### Sorting Mechanism
* Takes a dictionary (`alist`) and an optional category header (`name`) [process_recon/process_recon.py:83]().
* Sorts the dictionary items in descending order based on frequency values (`key=lambda x: x[1], reverse=True`) [process_recon/process_recon.py:86]().
* Prints each key-value pair indented to standard output [process_recon/process_recon.py:87-88]().
* If all global dictionaries remain empty, a notification prompts the user to keep the script running longer [process_recon/process_recon.py:95-96]().

Sources: `process_recon/process_recon.py:67-100`()

---

# Page: Keychain Access Monitoring Tool (keychain_access)

# Keychain Access Monitoring Tool (keychain_access)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keychain_access/README.md](keychain_access/README.md)
- [keychain_access/keychain_access.py](keychain_access/keychain_access.py)

</details>



The `keychain_access` subsystem is designed to monitor target processes on macOS and export any accessed keychain items to a JSON file [keychain_access/README.md:1-3](). By intercepting queries made to the underlying security APIs, this tool enables reverse engineers to discover cryptographic keys, certificates, and authentication materials employed by both system daemons (such as `rapportd` handling Handoff and Universal Clipboard) and third-party applications [keychain_access/README.md:4-5, 21-23]().

```mermaid
title "Keychain Access Subsystem Architecture"
graph TD
    KeychainAccess["Keychain Access Subsystem"] --> HostScript["keychain_access.py"]
    KeychainAccess --> FridaScript["hook_SecItemCopyMatching.js"]
    KeychainAccess --> TestInfra["tests/test.sh & hackme"]
    
    HostScript -->|calls| FridaAttach["frida.attach"]
    HostScript -->|reads| ScriptFile["frida_scripts/hook_SecItemCopyMatching.js"]
    FridaScript -->|hooks| SecItem["SecItemCopyMatching"]
    TestInfra -->|queries| TargetKeychain["org.owlink.findme"]
```
Sources: [keychain_access/README.md:1-36](), [keychain_access/keychain_access.py:28-43]()

---

## 3.1. keychain_access.py — Host Script and CLI

The Python host script [`keychain_access/keychain_access.py`](../keychain_access/keychain_access.py) manages the Frida instrumentation lifecycle, providing a command-line interface via `argparse` to target processes by name or Process ID (PID) [keychain_access/README.md:10-19](), [keychain_access/keychain_access.py:21-33](). It attaches to the target process, injects the JavaScript hooking script, aggregates incoming query data via the `on_message` callback function, and serializes the captured structures into JSON upon user termination [keychain_access/keychain_access.py:10-48]().

For detailed documentation on the CLI arguments, Frida session management, message handling mechanics, and output serialization, see [keychain_access.py — Host Script and CLI](#3.1).

Sources: [keychain_access/README.md:10-19](), [keychain_access/keychain_access.py:1-53]()

---

## 3.2. Frida Instrumentation Script — hook_SecItemCopyMatching.js

The JavaScript instrumentation component interacts directly with the macOS process memory and the Objective-C runtime to intercept calls to `SecItemCopyMatching` [keychain_access/README.md:4](). It leverages Frida's `Interceptor.attach` capability to inspect arguments on entry and results on exit, parsing complex keychain attribute dictionaries (including `v_Data`, `agrp`, `pdmn`, `acct`, and `svce`), decoding OPACK data via CoreUtils, and mapping accessibility and class constants (`genp`, `inet`, `cert`, `keys`, `idnt`) into readable JSON representations.

For a deep dive into the Frida hooks, `onEnter`/`onLeave` callback logic, OPACK deserialization routines, and attribute mapping tables, see [Frida Instrumentation Script — hook_SecItemCopyMatching.js](#3.2).

Sources: [keychain_access/README.md:4]()

---

## 3.3. Keychain Access Testing Infrastructure

To ensure correctness and prevent regressions, the subsystem includes a dedicated testing suite located in the `tests` directory [keychain_access/README.md:34-36](). This infrastructure consists of an integration script (`tests/test.sh`), test binaries written in Objective-C and Swift (`hackme.m`, `hackme.swift`) that query a specific keychain label (`org.owlink.findme`), a validation helper (`test_keychain_item.py`), and a dedicated `tests/Makefile` [keychain_access/README.md:34-50]().

For details regarding test environment provisioning, binary compilation, automated extraction assertions, and cleanup procedures, see [Keychain Access Testing Infrastructure](#3.3).

Sources: [keychain_access/README.md:34-50]()

---

```mermaid
title "Keychain Access Interception and Data Flow Pipeline"
graph LR
    TargetProcess["Target Process"] -->|invokes| SecItemCopyMatching["SecItemCopyMatching"]
    SecItemCopyMatching -->|intercepted by| InterceptorAttach["Interceptor.attach"]
    InterceptorAttach -->|send message| OnMessage["on_message()"]
    OnMessage -->|appends payload| KeychainItemsList["keychainItems"]
    KeychainItemsList -->|Ctrl+D dump| JsonOutput["keychain_access.json"]
```
Sources: [keychain_access/README.md:3-4](), [keychain_access/keychain_access.py:10-48]()

---

# Page: keychain_access.py — Host Script and CLI

# keychain_access.py — Host Script and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keychain_access/README.md](keychain_access/README.md)
- [keychain_access/keychain_access.py](keychain_access/keychain_access.py)

</details>



## Purpose and Scope

The `keychain_access.py` script serves as the primary Python host controller for the keychain monitoring subsystem [keychain_access/keychain_access.py:1-53](). It interfaces with the Frida dynamic instrumentation framework to attach to target macOS processes [keychain_access/keychain_access.py:28-33](), injects the JavaScript hooking payload (`frida_scripts/hook_SecItemCopyMatching.js`) [keychain_access/keychain_access.py:34-43](), aggregates intercepted keychain queries streamed from the target process [keychain_access/keychain_access.py:13-18](), and serializes the gathered items into a JSON format upon user termination [keychain_access/keychain_access.py:44-50]().

---

## 1. Command-Line Interface and `argparse` Configuration

The script uses Python's built-in `argparse` module to define its command-line interface [keychain_access/keychain_access.py:20-26](). It accepts two parameters: a mandatory positional argument specifying the target process and an optional flag designating the output file destination [keychain_access/keychain_access.py:21-25]().

| Argument / Flag | Type / Default | Description |
| :--- | :--- | :--- |
| `process` | `str` (Positional) | Target process name (e.g., `rapportd`) or numeric Process ID (PID) to hook [keychain_access/keychain_access.py:22](). |
| `-o`, `--output_file` | `str` (Default: `keychain_access.json`) | Destination file path where accumulated keychain items are serialized as JSON upon exit [keychain_access/keychain_access.py:23-25](). |

Sources: [keychain_access/keychain_access.py:20-26]()

---

## 2. Frida Session Attachment and Script Injection

Once command-line arguments are parsed, `main()` determines whether the target is specified by a numeric PID or a string process name [keychain_access/keychain_access.py:28-33](). It branches using `args.process.isdigit()` to invoke the appropriate `frida.attach()` method [keychain_access/keychain_access.py:28-33]().

```
Target Specification (`args.process`)
  ├── Is numeric? (`isdigit()`) ──> `frida.attach(process_id)` [keychain_access/keychain_access.py:28-30]()
  └── Is string name?         ──> `frida.attach(args.process)` [keychain_access/keychain_access.py:31-32]()
```

Following successful session establishment, the script locates and reads the Frida instrumentation payload from `frida_scripts/hook_SecItemCopyMatching.js` relative to its own file directory [keychain_access/keychain_access.py:34-39](). It then instantiates a script object via `session.create_script(hook)` [keychain_access/keychain_access.py:41](), registers the message callback handler [keychain_access/keychain_access.py:42](), and loads the script into the target process memory space [keychain_access/keychain_access.py:43]().

Sources: [keychain_access/keychain_access.py:28-43]()

---

## 3. Message Handling and Data Aggregation

As the injected JavaScript hook intercepts calls to `SecItemCopyMatching`, it sends JSON messages back to the Python host runner. The host registers `on_message(message, data)` as the callback function via `script.on("message", on_message)` [keychain_access/keychain_access.py:13-18]().

* **Global Accumulator**: A module-level list named `keychainItems` acts as the staging buffer for all captured records [keychain_access/keychain_access.py:10]() (`keychainItems = list()`).
* **Payload Extraction**: When Frida delivers a message, `on_message` prints the raw message structure to standard output and extracts the inner dictionary payload (`message["payload"]`) [keychain_access/keychain_access.py:15-16]().
* **Buffer Append**: The extracted dictionary is appended to the global `keychainItems` list for later serialization [keychain_access/keychain_access.py:17]().

Sources: [keychain_access/keychain_access.py:10-18]()

---

## 4. Lifecycle Management and JSON Serialization

The host script remains active by blocking on standard input using `sys.stdin.read()` [keychain_access/keychain_access.py:44-45](). This allows the user to interact with the target service (e.g., triggering Handoff or daemon query mechanisms) while interception occurs.

```mermaid
title "Keychain Access Lifecycle and Data Flow"

graph TD
    A["main()"] --> B["argparse.ArgumentParser()"]
    B --> C["frida.attach()"]
    C --> D["frida_scripts/hook_SecItemCopyMatching.js"]
    D --> E["script.load()"]
    E --> F["sys.stdin.read() [User presses Ctrl+D]"]
    F --> G["json.dump()"]
    G --> H["session.detach()"]
    
    subgraph "Callback Pipeline"
        I["Target Process Hook"] -->|Frida Message| J["on_message()"]
        J --> K["keychainItems.append()"]
    end
```

Sources: [keychain_access/keychain_access.py:20-50]()

When the user presses `Ctrl+D` (sending an EOF to `sys.stdin.read()`), the blocking read returns, executing the final cleanup sequence [keychain_access/keychain_access.py:44-49]():
1. Prints the contents of `keychainItems` to standard output [keychain_access/keychain_access.py:46]().
2. Opens the target path specified by `args.output_file` in write mode [keychain_access/keychain_access.py:47]().
3. Serializes the `keychainItems` list into JSON format using `json.dump()` [keychain_access/keychain_access.py:48]().
4. Detaches the Frida session to clean up instrumentation resources [keychain_access/keychain_access.py:49]().

Sources: [keychain_access/keychain_access.py:44-50]()

---

# Page: Frida Instrumentation Script — hook_SecItemCopyMatching.js

# Frida Instrumentation Script — hook_SecItemCopyMatching.js

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keychain_access/frida_scripts/hook_SecItemCopyMatching.js](keychain_access/frida_scripts/hook_SecItemCopyMatching.js)

</details>



## Purpose and Scope

The `hook_SecItemCopyMatching.js` script is a Frida instrumentation module designed to intercept and inspect keychain queries and results within target macOS processes. By attaching to the native `SecItemCopyMatching` export in the Security framework, the script extracts input search queries, resolves return pointers in the Objective-C runtime, decodes proprietary binary formats (such as OPACK payloads via CoreUtils), serializes complex dictionaries into JSON-compatible structures, and streams the captured data back to the Python host runner.

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

---

## Hooking Architecture and Interceptor Flow

The script initializes by locating the `SecItemCopyMatching` export within the `Security` framework using `Module.findExportByName` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-164](). It then establishes an `Interceptor.attach` callback handler [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:169-208]().

### `onEnter` and `onLeave` Callbacks

- **`onEnter(args)`**: Intercepts arguments passed to `SecItemCopyMatching`. `args[0]` is cast to an `ObjC.Object` representing the search query `NSDictionary` (`keychainQuery`), and `args[1]` captures the pointer destination for the resulting keychain item or array (`returnPtr`) [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:170-174]().
- **`onLeave(retval)`**: Evaluates the pointer read from `returnPtr` after the function executes. It inspects the Objective-C class name of the result (`$className`) to determine whether it is a `Dictionary`, `Array`, or `Data` buffer, processes each entry, combines it with the original query, and transmits the payload to the host via `send()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:175-207]().

```mermaid
graph TD
    subgraph "Frida Interceptor Space"
    SecItemCopyMatchingExport["Module.findExportByName(Security, SecItemCopyMatching)"] --> Attach["Interceptor.attach"]
    Attach --> OnEnter["onEnter(args)"]
    Attach --> OnLeave["onLeave()"]
    end

    subgraph "Query & Result Processing"
    OnEnter --> StoreQuery["Capture args[0] as keychainQuery"]
    OnLeave --> ReadResult["Memory.readPointer(returnPtr)"]
    ReadResult --> CheckClass{"Result Class?"}
    CheckClass -->|Dictionary| ParseDict["keychainItemToJson(result)"]
    CheckClass -->|Array| ParseArray["Iterate objectAtIndex_() -> keychainItemToJson()"]
    CheckClass -->|Data| ParseData["nsDataToHex(result)"]
    end

    ParseDict --> SendPayload["send({query, result})"]
    ParseArray --> SendPayload
    ParseData --> SendPayload

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Data flow and execution path of `SecItemCopyMatching` interception.*

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:144-208]()

---

## Objective-C Runtime Conversion Helpers

To bridge Objective-C data types with JavaScript objects, the script implements helper functions that interact directly with the Objective-C runtime via Frida's `ObjC` API.

### `nsDataToHex`

Converts `NSData` pointers into hexadecimal string representations [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:5-24](). It reads the byte array from the native pointer using `data.bytes()` and `data.length()`, iterates over the buffer, and constructs a hex string prefixed with `0x` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:6-23]().

### `dictionaryToJSObject`

Iterates over all keys of an `NSDictionary` using `dict.allKeys()` and `dict.objectForKey_()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:55-72](). If a value's class name includes `Data`, it calls `nsDataToHex`; otherwise, it extracts the primitive value using `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:65-69]().

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:5-72]()

---

## OPACK Decoding via CoreUtils

Keychain items often store serialized property lists or binary structures inside the `v_Data` attribute using Apple's proprietary **OPACK** format.

### `decodeOPACKFromNSData`

- **Export Resolution**: Locates the `OPACKDecodeData` function within the `CoreUtils` library using `Module.findExportByName("CoreUtils", "OPACKDecodeData")` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-36]().
- **Invocation**: Invokes `OPACKDecodeData` with the `NSData` pointer, flags (`0`), and an error pointer `errorPtr` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:32-40]().
- **Conversion**: If decoding succeeds, the resulting raw pointer is wrapped in an `ObjC.Object` and returned for dictionary translation [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:41-45]().

```mermaid
graph TD
    subgraph "OPACK Decoding Pipeline"
    NSDataInput["NSData Pointer (v_Data)"] --> FindOPACK["Module.findExportByName(CoreUtils, OPACKDecodeData)"]
    FindOPACK --> NativeCall["OPACKDecodeData(data, 0, errorPtr)"]
    NativeCall --> CheckSuccess{"opackDictionary != null?"}
    CheckSuccess -->|Yes| WrapObjC["new ObjC.Object(opackDictionary)"]
    CheckSuccess -->|No| LogError["console.error(OPACK decoding failed)"]
    WrapObjC --> ReturnDict["dictionaryToJSObject(opackDictionary)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: OPACK decoding workflow for binary keychain values.*

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49]()

---

## Keychain Record Serialization (`keychainItemToJson`)

The core serialization routine `keychainItemToJson(entry)` parses individual keychain attribute dictionaries into structured JSON objects [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:78-142]().

### Attribute Mappings and Handled Keys

| Keychain Attribute Key | JSON Output Field | Processing Logic / Conversion |
| :--- | :--- | :--- |
| `v_Data` | `Data` / `KeyData` | Converted to hex via `nsDataToHex()`; if OPACK decodes successfully, parsed into nested object `KeyData` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:83-92]() |
| `agrp` | `KeychainAccessGroup` | Extracted via `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:94-96]() |
| `cdat` | `CreationTime` | Extracted date value via `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:98-101]() |
| `pdmn` | `Protection` | Mapped through the `constants` lookup table [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:103-107]() |
| `acct` | `Account` | Extracted via `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:109-111]() |
| `svce` | `Service` | Extracted via `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:113-115]() |
| `mdat` | `ModifiedTime` | Extracted date value via `.valueOf()` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:117-120]() |
| *Other Keys* | Dynamic Key | Iterated and serialized based on whether the value is `NSData` or a primitive [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:122-139]() |

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:78-142]()

---

## Accessibility Constants and Class Mappings

To improve readability of captured keychain query parameters and return payloads, the script maintains a dictionary of abbreviated key constants mapped to their official Security framework string representations [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:144-158]().

```javascript
var constants = {
  ck: "kSecAttrAccessibleAfterFirstUnlock",
  ak: "kSecAttrAccessibleWhenUnlocked",
  cku: "kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly",
  dk: "kSecAttrAccessibleAlways",
  dku: "kSecAttrAccessibleAlwaysThisDeviceOnly",
  akpu: "kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly",
  aku: "kSecAttrAccessibleWhenUnlockedThisDeviceOnly",
  cert: "kSecClassCertificate",
  class: "kSecClass",
  genp: "kSecClassGenericPassword",
  idnt: "kSecClassIdentity",
  inet: "kSecClassInternetPassword",
  keys: "kSecClassKey",
};
```

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:144-158]()

---

# Page: Keychain Access Testing Infrastructure

# Keychain Access Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keychain_access/.gitignore](keychain_access/.gitignore)
- [keychain_access/tests/.gitignore](keychain_access/tests/.gitignore)
- [keychain_access/tests/Makefile](keychain_access/tests/Makefile)
- [keychain_access/tests/hackme.m](keychain_access/tests/hackme.m)
- [keychain_access/tests/hackme.swift](keychain_access/tests/hackme.swift)
- [keychain_access/tests/test.sh](keychain_access/tests/test.sh)
- [keychain_access/tests/test_keychain_item.py](keychain_access/tests/test_keychain_item.py)

</details>



This page covers the test suite and verification pipeline for the `keychain_access` subsystem (`keychain_access/tests/`) [keychain_access/tests/test.sh](). The testing framework verifies that Frida-based interception correctly captures `SecItemCopyMatching` queries, extracts correct attributes (such as `org.owlink.findme`), and correctly dumps secrets to JSON output files.

---

## 1. Test Integration Pipeline (`test.sh`)

The integration pipeline is orchestrated by `keychain_access/tests/test.sh`. It performs an end-to-end test cycle: seeding a known secret into the macOS keychain, compiling test binaries, launching the target binary under Frida supervision, verifying the extracted JSON output, and cleaning up system state.

### Pipeline Workflow

```mermaid
graph TD
    sub5["KeychainAccessTestingPipeline"]
    sub5 --> Start["Start test.sh"]
    Start --> Seed["Seed Keychain: security add-generic-password"]
    Seed --> Build["Compile Binaries: make (tests/Makefile)"]
    Build --> Launch["Launch Target: hackme-swift &"]
    Launch --> Intercept["Run Host: keychain_access.py"]
    Intercept --> Validate["Validate Output: test_keychain_item.py"]
    Validate --> Clean["Cleanup: rm json & security delete-generic-password"]
    Clean --> Exit["Exit with Status Code"]

    sub5 -.->|"Script File"| F1["keychain_access/tests/test.sh:1-32"]
    sub5 -.->|"Validation Script"| F2["keychain_access/tests/test_keychain_item.py:9-41"]
    sub5 -.->|"Build Makefile"| F3["keychain_access/tests/Makefile:1-12"]

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style Exit fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `keychain_access/tests/test.sh:1-32`, `keychain_access/tests/test_keychain_item.py:9-41`, `keychain_access/tests/Makefile:1-12`

---

## 2. Test Binaries (`hackme.m` and `hackme.swift`)

The test suite provides two identical implementations of a test binary—one in Objective-C (`hackme.m`) and one in Swift (`hackme.swift`). Both binaries query the macOS Keychain for a generic password item matching the label `org.owlink.findme`.

### Test Binary Implementation Details

- **Objective-C (`hackme.m`)**: Sleeps for 1 second to allow Frida attachment, builds an `NSDictionary` query dictionary with `kSecClassGenericPassword` and `kSecAttrLabel` set to `org.owlink.findme`, and invokes `SecItemCopyMatching` [keychain_access/tests/hackme.m:4-16]().
- **Swift (`hackme.swift`)**: Sleeps for 1 second, sets up a query dictionary for `kSecClassGenericPassword` with `kSecAttrLabel` as `"org.owlink.findme"`, and performs `SecItemCopyMatching` [keychain_access/tests/hackme.swift:6-20]().

```mermaid
graph TD
    sub6["TestBinaryExecution"]
    sub6 --> Sleep["sleep(1) // Wait for Frida"]
    Sleep --> Query["Construct Query: kSecClassGenericPassword, kSecAttrLabel='org.owlink.findme'"]
    Query --> Call["SecItemCopyMatching(query, &item)"]
    Call --> Success["Return Status"]

    sub6 -.->|"Objective-C Source"| M1["keychain_access/tests/hackme.m:4-16"]
    sub6 -.->|"Swift Source"| M2["keychain_access/tests/hackme.swift:6-20"]
```

Sources: `keychain_access/tests/hackme.m:4-16`, `keychain_access/tests/hackme.swift:6-20`

---

## 3. Validation Script (`test_keychain_item.py`)

The validation script `test_keychain_item.py` parses the JSON export generated by `keychain_access.py` and asserts correctness against expected test parameters.

### Assertion Logic
1. Loads the JSON export file specified via `-f` / `--file` [keychain_access/tests/test_keychain_item.py:16-17]().
2. Asserts that the export contains at least one intercepted item [keychain_access/tests/test_keychain_item.py:19-21]().
3. Verifies that the query label (`labl`) matches the expected service label (`-l` / `--label`) [keychain_access/tests/test_keychain_item.py:23-26]().
4. Decodes the hex-encoded result string (stripping the `0x` prefix) and verifies it matches the expected secret (`-s` / `--secret`) [keychain_access/tests/test_keychain_item.py:28-35]().

Sources: `keychain_access/tests/test_keychain_item.py:9-41`

---

## 4. Build System and Artifacts (`tests/Makefile` & `.gitignore`)

### Build Rules (`tests/Makefile`)
The `tests/Makefile` builds both test executables from their respective source files using native toolchains:
- `hackme-objc`: Compiled via `gcc -framework Foundation -framework Security` [keychain_access/tests/Makefile:5-6]().
- `hackme-swift`: Compiled via `swiftc` [keychain_access/tests/Makefile:8-9]().

### Excluded Artifacts (`.gitignore`)
To prevent test outputs and compiled binaries from leaking into version control, ignore files are configured at both the root test directory and subdirectory levels:
- `keychain_access/.gitignore`: Ignores `keychain_items.json` [keychain_access/.gitignore:1]().
- `keychain_access/tests/.gitignore`: Ignores `hackme-swift` and `hackme-objc` [keychain_access/tests/.gitignore:1-2]().

Sources: `keychain_access/tests/Makefile:1-12`, `keychain_access/.gitignore:1-2`, `keychain_access/tests/.gitignore:1-3`

---

# Page: Continuity Messages Tool (continuity_messages)

# Continuity Messages Tool (continuity_messages)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuity_messages/README.md](continuity_messages/README.md)
- [continuity_messages/continuity_messages.sh](continuity_messages/continuity_messages.sh)

</details>



The `continuity_messages` subsystem provides a mechanism to intercept and inspect Apple Continuity protocol communications—such as Handoff and Universal Clipboard data exchanges—by attaching an LLDB debugger session to the macOS system daemon `_rapportd` [continuity_messages/README.md:1-4](). 

Rather than utilizing a compiled binary or script runtime interface, this tool orchestrates runtime instrumentation via LLDB breakpoint script files [continuity_messages/continuity_messages.sh:1-3](). For details on invocation and environment requirements, see [LLDB Debugging Setup — continuity_messages.sh](#4.1). For details on the underlying breakpoint definitions and protocol parsing hooks, see [Packet Breakpoints Configuration — rapportd Instrumentation](#4.2).

Sources: `continuity_messages/README.md:1-4()`, `continuity_messages/continuity_messages.sh:1-4()`

---

## Subsystem Architecture and Execution Flow

The `continuity_messages` subsystem bridges native macOS daemon execution with interactive debugger scripts. The entrypoint shell script invokes `lldb` with a pre-configured breakpoint command file, which attaches to `_rapportd` and registers interceptors on incoming and outgoing `Rapport` framework methods [continuity_messages/README.md:3-12](), [continuity_messages/continuity_messages.sh:3-3]().

```mermaid
graph TD
    subgraph "Execution Wrapper"
        CMS[continuity_messages.sh] -->|Invokes| LLDB[lldb -S packet_breakpoints.txt]
    end

    subgraph "Debugger Instrumentation"
        LLDB -->|Attaches to| RAPPROD[_rapportd]
        RAPPROD -->|Triggers| RPCONN[RPConnection]
    end

    subgraph "Target Framework Methods"
        RPCONN -->|Ingress Hook| REC_OBJ["-[RPConnection _receivedObject:ctx:]"]
        RPCONN -->|Ingress Header| REC_HDR["-[RPConnection _receivedHeader:encryptedObjectData:ctx:]"]
    end
```
*Figure 1: Architectural overview of the `continuity_messages` startup and debugger attachment pipeline.*

Sources: `continuity_messages/README.md:3-12()`, `continuity_messages/continuity_messages.sh:1-4()`

---

## Component Interaction and Data Flow

When target devices (such as an iPhone or nearby Apple devices) synchronize state via Continuity protocols, `_rapportd` handles the payload serialization and network transport [continuity_messages/README.md:16-18](). The breakpoint configuration intercepts these calls at the `RPConnection` layer, printing register states (`$arg1` through `$arg6`) and stack backtraces (`bt`) to the interactive LLDB console [continuity_messages/README.md:23-40]().

```mermaid
graph TD
    subgraph "Runtime Environment Space"
        DEV[NearbyDevice] -->|Continuity Protocol| DAEMON[_rapportd]
    end

    subgraph "Code Entity Space"
        DAEMON -->|TCP Read Complete| TCPCONN[CUTCPConnection]
        TCPCONN -->|Receive Completion| REC_COMP["-[RPConnection _receiveCompletion:]"]
        REC_COMP -->|Header Processing| REC_HDR["-[RPConnection _receivedHeader:body:ctx:]"]
        REC_HDR -->|Encrypted Payload| REC_ENC["-[RPConnection _receivedHeader:encryptedObjectData:ctx:]"]
        REC_ENC -->|Object Extraction| REC_OBJ["-[RPConnection _receivedObject:ctx:]"]
    end

    subgraph "Debugger Console Output"
        REC_OBJ -->|Prints \$arg1-\$arg4| LLDB_OUT[LLDBConsoleOutput]
    end
```
*Figure 2: Mapping network ingress events from `CUTCPConnection` down to `RPConnection` packet inspection points.*

Sources: `continuity_messages/README.md:38-86()`

---

## Child Pages

- [LLDB Debugging Setup — continuity_messages.sh](#4.1) — Documents the shell script entrypoint, working directory expectations, and invocation wrapper configuration.
- [Packet Breakpoints Configuration — rapportd Instrumentation](#4.2) — Covers the internal mechanics of `packet_breakpoints.txt`, target process attachment, ingress/egress hooks, and register argument inspection strategies.

Sources: `continuity_messages/README.md:1-87()`, `continuity_messages/continuity_messages.sh:1-4()`

---

# Page: LLDB Debugging Setup — continuity_messages.sh

# LLDB Debugging Setup — continuity_messages.sh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuity_messages/continuity_messages.sh](continuity_messages/continuity_messages.sh)

</details>



## Purpose and Scope

The `continuity_messages.sh` script serves as the primary shell entrypoint for the `continuity_messages` subsystem. Its core responsibility is to initialize the LLDB debugging environment with pre-configured breakpoint files designed to intercept and inspect Apple Continuity and Handoff communications within the `rapportd` daemon. 

This page documents the POSIX shell invocation wrapper, working directory constraints, and the structural separation between the invocation wrapper and the underlying LLDB breakpoint command file.

Sources: [continuity_messages/continuity_messages.sh:1-3]()

---

## Script Implementation and Invocation Workflow

The script is written as a POSIX-compliant shell script (`#!/bin/sh`) [continuity_messages/continuity_messages.sh:1] designed to launch the LLDB debugger [continuity_messages/continuity_messages.sh:3] using a batch command file. 

```sh
#!/bin/sh

lldb -S ./packet_breakpoints.txt
```

### Key Execution Parameters
* **`#!/bin/sh`**: Ensures portability across macOS POSIX shells without relying on bash-specific extensions [continuity_messages/continuity_messages.sh:1].
* **`lldb -S ./packet_breakpoints.txt`**: Invokes the LLDB command-line utility [continuity_messages/continuity_messages.sh:3]. The `-S` flag instructs LLDB to execute the commands found in the specified file (`packet_breakpoints.txt`) *after* the debugger initializes, but before interactive control is handed over to the user. This allows automated breakpoint insertion targeting `rapportd` symbols immediately upon debugger startup.

Sources: [continuity_messages/continuity_messages.sh:1-3]()

---

## Working Directory and Execution Requirements

Because `continuity_messages.sh` references `packet_breakpoints.txt` via a relative path (`./packet_breakpoints.txt`) [continuity_messages/continuity_messages.sh:3], the execution context is sensitive to the current working directory:

1. **Required Context**: The script must be executed from within the `continuity_messages/` directory where both the shell script and `packet_breakpoints.txt` reside.
2. **Path Resolution**: If invoked from the repository root without changing directories, LLDB will fail to locate `./packet_breakpoints.txt`, resulting in an empty debugging session without the necessary Continuity packet hooks.

```mermaid
graph LR
    WD["WorkingDirectory: continuity_messages/"] -->|Contains| Script["continuity_messages.sh"]
    WD -->|Contains| Config["packet_breakpoints.txt"]
    Script -->|Spawns| LLDB["lldb Binary"]
    LLDB -->|Reads via -S flag| Config
```
*Sources: [continuity_messages/continuity_messages.sh:1-3]()*

---

## Separation of Concerns: Invocation Wrapper vs. Breakpoint Configuration

The subsystem cleanly separates the *invocation mechanics* from the *debugging logic*:

* **Invocation Wrapper (`continuity_messages.sh`)**: Handles environment entry, shell abstraction, and passes configuration flags to the binary debugger engine. It contains no domain-specific knowledge about Apple Continuity, RPC mechanisms, or `rapportd` symbols.
* **Breakpoint Configuration (`packet_breakpoints.txt`)**: Houses the actual LLDB commands (such as `breakpoint set`, register inspections, and auto-continue rules) required to intercept ingress and egress messages in `rapportd`.

```mermaid
graph TD
    User["Developer"] -->|Executes| ShellScript["continuity_messages.sh"]
    ShellScript -->|Invokes| LLDBEngine["lldb -S"]
    LLDBEngine -->|Parses Commands| BreakpointConfig["packet_breakpoints.txt"]
    BreakpointConfig -->|Attaches To| TargetDaemon["rapportd"]
```
*Sources: [continuity_messages/continuity_messages.sh:1-3]()*

---

# Page: Packet Breakpoints Configuration — rapportd Instrumentation

# Packet Breakpoints Configuration — rapportd Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuity_messages/README.md](continuity_messages/README.md)
- [continuity_messages/packet_breakpoints.txt](continuity_messages/packet_breakpoints.txt)

</details>



## Purpose and Scope

This page provides a deep technical dive into the LLDB breakpoint configuration script `continuity_messages/packet_breakpoints.txt`. This instrumentation mechanism targets the macOS system daemon `rapportd` to intercept, inspect, and log encrypted Continuity protocol messages (such as Handoff, Universal Clipboard, and device-to-device synchronization events) in real time without disrupting system operations.

---

## Attaching to rapportd

The LLDB script begins by attaching to the running `rapportd` target process by name [continuity_messages/packet_breakpoints.txt:1]():

```lldb
attach -n "rapportd"
```

Because `rapportd` runs with elevated system privileges and handles peer-to-peer transport encryption keys, running the LLDB session with superuser privileges (`sudo lldb -S packet_breakpoints.txt`) is recommended to ensure proper task inspection permissions across system boundaries.

---

## Ingress Hooks (Receiving Data)

When incoming TCP or peer-to-peer frames arrive through CoreUtils transport connections (`CUTCPConnection`), `rapportd` processes headers, decrypts payloads, and invokes Objective-C methods on `RPConnection` instances. The breakpoint configuration defines two primary ingress instrumentation hooks [continuity_messages/packet_breakpoints.txt:4-6]():

```lldb
break s -n _receivedHeader:encryptedObjectData:ctx: -C bt -C "po \"Received encrypted Object\"" -C "po $arg3" -C "po $arg4" -C "po $arg5" --auto-continue 1
br disable 1
break s -n _receivedObject:ctx: -C bt -C "po \"---------- Received object --------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" --auto-continue 1
```

### Key Ingress Functions
* **`-[RPConnection _receivedHeader:encryptedObjectData:ctx:]`**: Intercepts encrypted object headers and raw encrypted payloads before decryption/dispatch [continuity_messages/README.md:41]().
* **`-[RPConnection _receivedObject:ctx:]`**: Intercepts fully decrypted and unmarshaled Objective-C objects (dictionaries, command strings, and metadata) ready for consumer dispatch [continuity_messages/README.md:40]().

---

## Egress Hooks (Sending Data)

To capture outgoing Continuity requests, events, and responses dispatched by `rapportd`, breakpoints are placed on several key serialization and dispatch methods in the `Rapport` framework [continuity_messages/packet_breakpoints.txt:9-12]():

```lldb
br s -n _sendEncryptedResponse:error:xid:requestID: -C bt -C "po \"----- Sending object ------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" -C "po $arg5" -C "po $arg6" --auto-continue 1
br s -n sendEncryptedEventID:data:xid:options:completion: -C bt -C "po \"------ Sending object ------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" -C "po $arg5" -C "po $arg6" --auto-continue 1
br s -n _sendEncryptedEventID:data:xid:options:completion: -C bt -C "po \"---------- Sending object --------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" --auto-continue 1
br s -n _sendEncryptedRequestID:request:xpcID:options:sendEntry:responseHandler: -C bt -C "po \"---------- Sending object --------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" --auto-continue 1
```

### Outgoing Message Types
* **Responses**: Intercepted via `_sendEncryptedResponse:error:xid:requestID:`.
* **Events**: Intercepted via `sendEncryptedEventID:data:xid:options:completion:` and its private counterpart `_sendEncryptedEventID:data:xid:options:completion:`.
* **Requests**: Intercepted via `_sendEncryptedRequestID:request:xpcID:options:sendEntry:responseHandler:`.

---

## Bonjour and Identity Hooks

Continuity relies heavily on Bonjour discovery and cryptographic identity verification between trusted Apple devices belonging to the same iCloud account or local proximity network. The breakpoint configuration instruments identity validation and Bonjour device resolution routines [continuity_messages/packet_breakpoints.txt:15-16]():

```lldb
br s -n  "-[RPIdentity verifyAuthTagPtr:authTagLen:dataPtr:dataLen:type:error:]" -C "po \"---------- Verify rpl ad --------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4" -C "po $arg5" -C "po $arg6" --auto-continue 1
br s -n  "-[RPIdentityDaemon resolveIdentityForBonjourDevice:typeFlags:]" -C "po \"---------- Verify read --------\"" -C "po $arg1" -C "po $arg3" -C "po $arg4 --auto-continue 1
```

* **`-[RPIdentity verifyAuthTagPtr:authTagLen:dataPtr:dataLen:type:error:]`**: Verifies cryptographic authentication tags attached to peer messages.
* **`-[RPIdentityDaemon resolveIdentityForBonjourDevice:typeFlags:]`**: Resolves advertised Bonjour service records into known `RPIdentity` records within the daemon.

---

## Auto-Continue Strategy and Register Inspection

### The `--auto-continue` Strategy
Because `rapportd` handles high-frequency network events, manual step-through debugging would immediately freeze the daemon and disrupt the Continuity connection (causing timeouts and peer disconnections). The script uses LLDB's `--auto-continue 1` option on all breakpoints [continuity_messages/packet_breakpoints.txt:4-16](). This automatically executes the command string (`bt` for backtrace, `po` for printing object descriptions) and resumes execution instantly.

### Register Argument Inspection (`$arg1` – `$arg6`)
Under macOS calling conventions (ARM64 and x86_64 Objective-C runtime), method parameters are mapped to register aliases `$arg1`, `$arg2`, etc., where:
* `$arg1`: The `self` pointer (or connection/identity context instance, e.g., `CLinkCnx`) [continuity_messages/README.md:23]()
* `$arg2`: The `SEL` method selector (typically omitted in print commands)
* `$arg3` – `$arg6`: Method arguments (such as payload dictionaries, event IDs, client UUIDs, and options) [continuity_messages/README.md:27-35]()

---

## Architecture and Data Flow

The following diagram illustrates how LLDB breakpoints intercept runtime flow across the `Rapport` framework components within `rapportd`.

```mermaid
graph TD
    subgraph "TransportLayer"
        A["CUTCPConnection"] --> B["RPConnection _receivedHeader:body:ctx:"]
    end

    subgraph "RapportFramework"
        B --> C["RPConnection _receivedHeader:encryptedObjectData:ctx:"]
        C --> D["RPConnection _receivedObject:ctx:"]
        
        E["RPConnection _sendEncryptedRequestID:..."] --> F["Encryption & Transport"]
        G["RPConnection _sendEncryptedResponse:..."] --> F
        
        H["RPIdentityDaemon resolveIdentityForBonjourDevice:"] --> I["RPIdentity verifyAuthTagPtr:..."]
    end

    subgraph "LLDBInstrumentation"
        C -.-> J["Print Encrypted Header & Data"]
        D -.-> K["Print Decrypted Object ($arg3, $arg4)"]
        E -.-> L["Print Outgoing Request"]
        I -.-> M["Print Identity Verification"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- `continuity_messages/README.md`
- `continuity_messages/packet_breakpoints.txt`

---

## Sources

- `continuity_messages/README.md` [continuity_messages/README.md:1-86]()
- `continuity_messages/packet_breakpoints.txt` [continuity_messages/packet_breakpoints.txt:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [continuity_messages/README.md](continuity_messages/README.md)
- [continuity_messages/packet_breakpoints.txt](continuity_messages/packet_breakpoints.txt)
- [keychain_access/README.md](keychain_access/README.md)
- [keychain_access/frida_scripts/hook_SecItemCopyMatching.js](keychain_access/frida_scripts/hook_SecItemCopyMatching.js)
- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



This page provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Apple Continuity Reverse Engineering Toolkit. It is designed to assist onboarding engineers in understanding the underlying architecture, system dependencies, and implementation details.

Sources: [README.md:1-60]()

## Core Subsystems and Daemons

### `process_recon`
A reconnaissance tool that scans macOS unified logs to identify processes, subsystems, and log categories associated with specific Apple Continuity keywords [README.md:43] [process_recon/process_recon.py:28-51]. 
- **Code Reference**: [process_recon/process_recon.py:1-100]()

Sources: [README.md:43](), [process_recon/process_recon.py:1-100]()

### `keychain_access`
An instrumentation tool that hooks into `SecItemCopyMatching` via Frida to intercept, log, and export keychain queries and results from target processes [README.md:44] [keychain_access/README.md:1-4] [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

Sources: [README.md:44](), [keychain_access/README.md:1-4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

### `continuity_messages`
An LLDB-based debugging subsystem that attaches to `rapportd` to capture and print ingress and egress Continuity messages (such as Handoff and Universal Clipboard payloads) [README.md:45] [continuity_messages/README.md:1-4] [continuity_messages/packet_breakpoints.txt:1-18].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-18]()

Sources: [README.md:45](), [continuity_messages/README.md:1-4](), [continuity_messages/packet_breakpoints.txt:1-18]()

### `rapportd`
The Apple system daemon responsible for managing Continuity features, including Handoff and Universal Clipboard, utilizing end-to-end encryption keys stored in the keychain [continuity_messages/README.md:3-4] [keychain_access/README.md:23].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-1()](#), [keychain_access/README.md:21-30]()

Sources: [continuity_messages/README.md:3-4](), [keychain_access/README.md:21-30](), [continuity_messages/packet_breakpoints.txt:1-1]()

---

## Security Framework and Instrumentation APIs

### `SecItemCopyMatching`
A macOS Security Framework function universally utilized by system and third-party applications to query items (passwords, keys, certificates) from the keychain [keychain_access/README.md:4]. The `keychain_access` toolkit intercepts this export via Frida `Interceptor.attach` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208]()

Sources: [keychain_access/README.md:4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208]()

### OPACK
Apple's internal binary serialization format used to encode complex dictionaries and objects. The instrumentation script invokes `OPACKDecodeData` from the `CoreUtils` module to parse serialized binary blobs found within keychain data attributes (`v_Data`) [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49]()

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49]()

### Unified Logging System (`log stream`)
The native macOS logging facility queried by `process_recon.py` via `subprocess.Popen` with JSON formatting and predicate filtering (`CONTAINS[c]`) [process_recon/process_recon.py:28-53].
- **Code Reference**: [process_recon/process_recon.py:28-53]()

Sources: [process_recon/process_recon.py:28-53]()

---

## Security Restrictions and Debugging Runtimes

### SIP (System Integrity Protection)
A macOS security subsystem that restricts root access to protected parts of the OS. Certain tools in this toolkit require SIP to be partially or fully disabled (e.g., via `csrutil disable` or `csrutil enable --without debugging`) to attach debuggers or monitor system daemons [README.md:19-29].
- **Code Reference**: [README.md:19-29]()

Sources: [README.md:19-29]()

### Frida
A dynamic instrumentation toolkit used in `keychain_access` to inject JavaScript (`hook_SecItemCopyMatching.js`) into target native processes [keychain_access/README.md:1-4] [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-209].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

Sources: [keychain_access/README.md:1-4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

### LLDB (Low-Level Debugger)
The debugger invoked via `continuity_messages.sh` using command-file execution (`lldb -S packet_breakpoints.txt`) to intercept `rapportd` method calls and inspect register arguments (`$arg1` through `$arg6`) [continuity_messages/README.md:8-11] [continuity_messages/packet_breakpoints.txt:1-18].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-18]()

Sources: [continuity_messages/README.md:8-11](), [continuity_messages/packet_breakpoints.txt:1-18]()

---

## Build System and Tooling

### Makefile Pipeline
The top-level and test makefiles orchestrate virtual environment creation (`make venv`), dependency compilation via `pip-tools`, automatic code formatting (`black`, `isort`, `prettier`), and test binary compilation [Makefile:1-36].
- **Code Reference**: [Makefile:1-35]()

Sources: [Makefile:1-35]()

---

## Architecture Mapping: Natural Language Space to Code Entity Space

To assist onboarding engineers in bridging high-level domain concepts to concrete codebase entities, the following diagrams map natural language service terms to their corresponding functions, scripts, and processes.

Diagram: Keychain Monitoring Architecture Mapping
```mermaid
graph TD
    A["KeychainMonitoringConcept"] --> B["keychain_access.py"]
    B --> C["frida_scripts/hook_SecItemCopyMatching.js"]
    C --> D["SecItemCopyMatching"]
    C --> E["decodeOPACKFromNSData"]
    C --> F["keychainItemToJson"]
    
    subgraph "Natural Language Space"
    A
    end
    
    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```
Sources: [keychain_access/README.md:1-19](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-208]()

Diagram: Continuity Messaging & Reconnaissance Architecture Mapping
```mermaid
graph TD
    A["LogReconnaissanceConcept"] --> B["process_recon.py"]
    B --> C["construct_predicate"]
    B --> D["gather_logs"]
    
    E["ContinuityMessagingConcept"] --> F["continuity_messages.sh"]
    F --> G["packet_breakpoints.txt"]
    G --> H["_receivedHeader:encryptedObjectData:ctx:"]
    G --> I["_sendEncryptedResponse:error:xid:requestID:"]

    subgraph "Natural Language Space"
    A
    E
    end
    
    subgraph "Code Entity Space"
    B
    C
    D
    F
    G
    H
    I
    end
```
Sources: [process_recon/process_recon.py:28-53](), [continuity_messages/README.md:8-11](), [continuity_messages/packet_breakpoints.txt:1-12]()