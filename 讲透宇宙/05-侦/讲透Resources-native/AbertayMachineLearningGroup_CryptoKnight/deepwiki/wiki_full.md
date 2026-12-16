# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [crypto.py](crypto.py)
- [knight.py](knight.py)

</details>



CryptoKnight is an automated framework designed for the generation and deep-learning classification of compiled cryptographic primitives [README.md:1-3](). By leveraging Intel Pin dynamic binary instrumentation [README.md:1-3]() and PyTorch-based deep convolutional neural networks (DCNN), CryptoKnight bridges the gap between binary analysis and cryptographic identification. It procedurally generates synthetic C programs implementing various cryptographic algorithms (e.g., AES, Blowfish, RC4, MD5, RSA) [README.md:22()], compiles them into binaries [crypto.py:43-46](), traces their execution via a custom Intel Pin tool (`CryptoTrace.so`) [crypto.py:52](), featurizes the dynamic traces [Track.hpp], and trains a classification model to identify the underlying primitives [crypto.py:83]().

## High-Level Pipeline

The CryptoKnight pipeline orchestrates several distinct phases, transitioning from high-level cryptographic specifications to low-level binary analysis and neural network classification.

```mermaid
graph TD
    subgraph "Generation Phase"
        A[DataConfigPool] -->|consumes| B[GenerateClass]
    end
    subgraph "Compilation & Tracing"
        B -->|emits Makefile| C[CompileBinaries]
        C -->|executes binary| D[CryptoTracePintool]
    end
    subgraph "Classification"
        D -->|outputs features| E[DCNNClassifier]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: CryptoKnight execution pipeline linking configuration, generation, instrumentation, and classification code entities.*

Sources: `crypto.py:41-56`, `src/generate.py:Generate`, `pin_tool/source/tools/CryptoKnight/Trace.cpp`, `src/Model/dcnn.py`

1. **Generation (`src/generate.py`)**: Fabricates source files and Makefiles from JSON templates and cryptographic parameter pools.
2. **Compilation (`crypto.py`)**: Compiles generated C code into standalone executable binaries (`.exe`) [crypto.py:43-46]().
3. **Tracing (`pin_tool/.../Trace.cpp`)**: Executes binaries under Intel Pin control using the `CryptoTrace.so` pintool to capture basic blocks, memory writes, and Shannon entropy [crypto.py:52-53]().
4. **Featurization (`Track.hpp` / `Track.cpp`)**: Encodes instruction traces and basic block metrics into structured distribution feature vectors.
5. **Classification (`src/Model/dcnn.py`)**: Trains and evaluates a PyTorch DCNN model on the generated distribution matrices [crypto.py:83]().

Sources: `README.md:1-3`, `crypto.py:41-86`, `src/generate.py`

## Repository Layout

The CryptoKnight repository is organized into core functional modules:
* `crypto.py`: Primary orchestration script for distribution generation, compilation, analysis, and model training [crypto.py:92-188]().
* `knight.py`: Assessment entrypoint for single-binary prediction and distribution evaluation [knight.py:21-132]().
* `src/`: Python source directory containing procedural generation (`generate.py`), environment setup (`setup.py`), UI banners (`title.py`), and the PyTorch model (`Model/`) [crypto.py:10-12]().
* `pin_tool/`: Intel Pin workspace housing the `CryptoTrace` dynamic instrumentation tool (`Trace.cpp`, `Track.hpp`) [crypto.py:52]().
* `data/`: Configuration schemas (`config/`), fabrication templates (`fab/`), RSA certificates (`certs/`), and distribution datasets (`dist/`) [crypto.py:15-20]().

Sources: `crypto.py:14-22`, `knight.py:12-15`

## Getting Started & Environment Setup

To initialize the CryptoKnight environment, install system packages (such as `python-pip`, `python-tk`, `libssl-dev`, and PyTorch dependencies), and execute the setup routines [README.md:5-9](). The setup script automatically downloads and extracts Intel Pin into `pin_tool/` and compiles the `CryptoTrace` pintool [README.md:8]().

For details, see [Getting Started & Environment Setup](#1.1).

Sources: `README.md:5-9`, `crypto.py:96-110`, `knight.py:27-41`

## Command-Line Entrypoints

CryptoKnight provides two primary command-line interfaces: `crypto.py` for batch generation and model training via distribution scales (`-d / --dist`, `--tune`) [crypto.py:92-97](), and `knight.py` for single-binary classification (`-p / --predict`) and evaluation (`-e / --evaluate`) [knight.py:21-28](). Both entrypoints handle signal interception [crypto.py:24-27](), terminal state management [crypto.py:143](), and execution progress rendering.

For details, see [Command-Line Entrypoints](#1.2).

Sources: `crypto.py:92-97`, `knight.py:21-28`

---

# Page: Getting Started & Environment Setup

# Getting Started & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/setup.py](src/setup.py)
- [src/setup.pyc](src/setup.pyc)

</details>



### Purpose and Scope
This page details the environment setup, system requirements, third-party library dependencies, and automated installation routines for CryptoKnight. It covers the end-to-end execution of `src/setup.py` [src/setup.py:1-76](), the acquisition and compilation of the Intel Pin dynamic binary instrumentation framework, and the repository file exclusion patterns defined in `.gitignore` [.gitignore:1-15]().

---

## 1. System Requirements and Package Dependencies

CryptoKnight requires a Linux environment (tested with GCC-compatible toolchains) along with OpenSSL development libraries for compiling cryptographic test samples [README.md:1-10](). The core framework relies on Python 2.7, PyTorch [README.md:3](), and several utility libraries specified in `requirements.txt` [requirements.txt:1-6]().

System-level dependencies can be installed via package managers:
* `python-pip` and `python-tk` [README.md:6]()
* `libssl-dev` (OpenSSL headers) [README.md:9]()

Python package dependencies defined in `requirements.txt` include:
```text
argparse
pycrypto
numpy
datetime
torchvision
matplotlib
```
[requirements.txt:1-6]()

Note that PyTorch must be installed manually prior to running the setup toolkit, as checked by the `setup()` function in `src/setup.py` [src/setup.py:57-61]().

Sources: [README.md:1-10](), [requirements.txt:1-6](), [src/setup.py:57-61]()

---

## 2. Automated Toolkit Setup (`src/setup.py`)

The environment can be fully provisioned by invoking the setup script directly or via the CLI wrapper:
```bash
python knight.py --setup
```
[README.md:8]()

### Setup Execution Flow

```mermaid
graph TD
    Start["CLIInvocation(--setup)"] --> CallSetup["setup() in src/setup.py"]
    CallSetup --> CheckPip["Check pip import"]
    CheckPip -- Missing --> InstallPip["apt-get install python-pip"]
    CheckPip -- Present --> CheckTorch["Check torch import"]
    InstallPip --> CheckTorch
    CheckTorch -- Missing --> TorchWarning["Print [!] Install PyTorch manually & return False"]
    CheckTorch -- Present --> CallInstallPin["install_pin()"]
    
    CallInstallPin --> CheckPinDir{"Exists pin_tool/?"}
    CheckPinDir -- No --> DownloadPin["Download pin-3.4 tar.gz from Intel URL"]
    DownloadPin --> ExtractPin["Extract tar archive & rename to pin_tool/"]
    CheckPinDir -- Yes --> CheckToolDir{"Exists pin_tool/source/tools/CryptoKnight/?"}
    ExtractPin --> CheckToolDir
    
    CheckToolDir -- Yes --> RemoveTool["shutil.rmtree() existing CryptoKnight tool"]
    CheckToolDir -- No --> MkdirTool["Create pin_tool/source/tools/CryptoKnight/"]
    RemoveTool --> MkdirTool
    MkdirTool --> CopySources["Copy files from src/Trace/ to pin_tool/source/tools/CryptoKnight/"]
    CopySources --> CompileTool["os.system('cd .../CryptoKnight; make all')"]
    CompileTool --> EndSetup["Return True"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [src/setup.py:1-76]()*, [README.md:8]()

### Implementation Details of `src/setup.py`

1. **`alive()`**: Verifies whether both the `pin_tool/` directory and the `source/tools/CryptoKnight/` subdirectory exist [src/setup.py:17-22]().
2. **`install_pin()`**: 
   - Downloads the Intel Pin 3.4 release archive from `https://software.intel.com/sites/landingpage/pintool/downloads/pin-3.4-97438-gf90d1f746-gcc-linux.tar.gz` [src/setup.py:10]().
   - Extracts the tarball [src/setup.py:35-36](), removes the archive [src/setup.py:39](), and renames the root directory to `pin_tool/` [src/setup.py:40]().
   - Purges any existing `CryptoKnight` tool directory if present, recreates it [src/setup.py:41-46](), and copies all instrumentation source files from `src/Trace/` into `pin_tool/source/tools/CryptoKnight/` [src/setup.py:47-48]().
   - Compiles the pintool by invoking `make all` inside the tool directory [src/setup.py:49]().
3. **`setup()`**: Orchestrates dependency validation (`pip`, `torch`) [src/setup.py:52-61]() and triggers `install_pin()` [src/setup.py:63](), catching `OSError` if administrative privileges are absent [src/setup.py:70-72]().

Sources: [src/setup.py:1-76]()

---

## 3. Gitignored Files and Runtime Artifacts

To prevent local build artifacts, raw traces, and binary datasets from cluttering version control, CryptoKnight defines strict exclusion rules in `.gitignore`.

```mermaid
graph TD
    GitIgnore[".gitignore Rules"] --> PinTool["pin_tool/ (Intel Pin Framework)"]
    GitIgnore --> PinLog["pin.log (Pin Execution Logs)"]
    GitIgnore --> TrainingData["data/training/* (Compiled Primitives)"]
    GitIgnore --> TestingData["data/testing/* (Compiled Primitives)"]
    GitIgnore --> SampleData["data/sample (Single Prediction Artifacts)"]
    GitIgnore --> ReportTxt["report.txt (Evaluation Reports)"]
    GitIgnore --> TmpBuffers["tmp/* (Rotating Trace Buffers)"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [.gitignore:1-15]()*, [src/setup.py:13]()

### Explanation of Ignored Paths
* `pin_tool/`: Excludes the downloaded and extracted Intel Pin framework binary distribution [.gitignore:2](), [.src/setup.py:13]().
* `pin.log`: Excludes diagnostic logs generated by the Pin runtime engine [.gitignore:3]().
* `data/training/*` & `data/testing/*`: Excludes procedurally generated and compiled C binaries used for model training and evaluation [.gitignore:6-7]().
* `data/sample`: Excludes temporary feature vectors and samples extracted during single binary prediction [.gitignore:10]().
* `report.txt`: Excludes evaluation classification reports generated by `knight.py` [.gitignore:11]().
* `tmp/*`: Excludes rotating raw binary trace buffers written during dynamic instrumentation [.gitignore:14]().

Sources: [.gitignore:1-15]()

---

# Page: Command-Line Entrypoints

# Command-Line Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.py](crypto.py)
- [knight.py](knight.py)
- [src/logo](src/logo)
- [src/title.py](src/title.py)
- [src/title.pyc](src/title.pyc)

</details>



## Overview and Purpose
The CryptoKnight codebase exposes its capabilities via two primary command-line interface (CLI) entrypoints: `crypto.py` and `knight.py`. These scripts manage the orchestration of procedural sample generation, dynamic binary instrumentation (DBI) via Intel Pin, dataset scaling, model training, and sample inference. 

This page provides a detailed technical walkthrough of how these entrypoints parse arguments, handle system signals, maintain terminal states, render custom progress and spinner user interfaces, and initialize execution banners using `src/title.py`.

---

## 1. Argument Parsing and Initialization

Both `crypto.py` and `knight.py` rely on Python's built-in `argparse` module to define their CLI parameter spaces. Before executing tasks, both entrypoints validate the environment using `src.setup.alive()` and optionally provision dependencies via `src.setup.setup()` when `--setup` is passed [crypto.py:92-110](), [knight.py:21-41]().

### `crypto.py` Argument Space
The `crypto.py` script acts as the heavy orchestration engine for generating datasets, compiling variants, running tracing analyses, and training or tuning the DCNN model:
* `-d`, `--dist` (`type=int`, `nargs='?'`, `const=10`, `default=None`): Defines the distribution scale `N` (defaulting to 10 instances if specified without an explicit value) [crypto.py:94]().
* `--tune` (`type=int`, `nargs='?'`, `const=10`, `default=None`): Specifies the number of tuning epochs for the deep learning model (defaulting to 10) [crypto.py:95]().
* `--setup` (`action='store_true'`): Triggers the environment installation routine [crypto.py:96]().

### `knight.py` Argument Space
The `knight.py` script serves as the assessment and deployment wrapper for classifying custom binaries or evaluating existing test distributions:
* `-p`, `--predict` (`type=str`, `metavar='args'`): Specifies executable arguments as a string literal for runtime tracing and prediction [knight.py:23-24]().
* `-e`, `--evaluate` (`type=str`, `metavar='distribution'`): Specifies an existing distribution set to evaluate [knight.py:25-26]().
* `--setup` (`action='store_true'`): Triggers environment setup [knight.py:27]().

```mermaid
graph TD
    A["User CLI Input"] --> B{"Script Selection"}
    B -->|"crypto.py"| C["argparse Parser crypto.py:92-97"]
    B -->|"knight.py"| D["argparse Parser knight.py:21-28"]
    C --> E{"Check args.setup?"}
    D --> F{"Check args.setup?"}
    E -->|True| G["src.setup.setup() crypto.py:106"]
    E -->|False| H["src.setup.alive() crypto.py:102"]
    F -->|True| I["src.setup.setup() knight.py:37"]
    F -->|False| J["src.setup.alive() knight.py:33"]
    H --> K["Execute Pipeline crypto.py:112"]
    J --> L["Execute Assessment knight.py:46"]

    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [crypto.py:92-110](), [knight.py:21-41]()*

---

## 2. Signal Handling and Terminal State Management

During intensive operations such as building thousands of compiled variants or running Intel Pin tracing sessions (`CryptoTrace.so`), terminal control must be carefully managed to prevent corrupting terminal buffers or leaving processes orphaned upon interruption.

### Signal Interception
Both scripts register a POSIX signal handler for `SIGINT` (Ctrl+C) via `signal.signal(signal.SIGINT, signal_handler)` [crypto.py:99](), [knight.py:30](). The `signal_handler` function guarantees terminal restoration before termination:
```python
def signal_handler(signal, frame):
	print("\n\n[!] Killing remaining processes and exiting.")
	os.system('stty echo; setterm -cursor on;')
	sys.exit(0)
```
*(See `[crypto.py:24-27]()` and `[knight.py:16-19]()`)*

### Terminal State Locking
To prevent user input noise and cursor jitter during batch processing and progress bar rendering, both scripts disable local echo and hide the hardware cursor using system calls:
* Disabling input: `os.system('stty -echo; setterm -cursor off;')` [crypto.py:143](), [knight.py:53]()
* Restoring input: `os.system('stty echo; setterm -cursor on;')` [crypto.py:184](), [knight.py:128]()

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant Script as "crypto.py / knight.py"
    participant OS as "OS Terminal (stty/setterm)"
    participant Subprocess as "Subprocess / Pintool"

    User->>Script: "Interrupt (SIGINT)"
    Script->>OS: "signal_handler() stty echo; setterm -cursor on;"
    Script->>Subprocess: "p.terminate() / kill"
    Script->>User: "Exit execution cleanly"

    style Script fill:#fff,stroke:#333,stroke-width:2px
    style OS fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [crypto.py:24-27](), [crypto.py:143](), [crypto.py:184](), [knight.py:16-19](), [knight.py:53](), [knight.py:128]()*

---

## 3. UI Components, Spinners, and Banners

### Banner Rendering (`src/title.py`)
At startup, both entrypoints invoke `title()` from `src/title.py` [crypto.py:100](), [knight.py:31](). This function queries the current terminal column width using `stty size`, reads the ASCII art asset from `src/logo`, centers each line horizontally, and appends the author handle `@gregorydhill` [src/title.py:12-19](), [src/logo:1-5]().

### Progress Bar (`crypto.py`)
During dataset generation and distribution tracing (`run_analysis`), `crypto.py` calculates the active terminal width minus a margin (`PROGRESS`) and renders a dynamic ASCII progress bar showing percentage completion and elapsed blocks [crypto.py:22](), [crypto.py:29-35](), [crypto.py:48-49]():
```python
def update_progress(count, total, distribution):
	filled_len = int(round(PROGRESS * count / float(total)))
	percents = round(100.0 * count / float(total), 1)
	bar = '=' * filled_len + '-' * (PROGRESS - filled_len)
	sys.stdout.write("[%s] %s%s\r" % (bar, percents, "%"))
	sys.stdout.flush()
```
*(See `[crypto.py:29-35]()`)*

### Spinner Animation (`knight.py`)
When `knight.py` executes a single-sample trace via `-p` / `--predict`, it spawns a daemon thread running `animate()`. This cycles through rotation characters (`|`, `/`, `-`, `\`) to provide visual feedback while the Intel Pin DBI tool executes the target binary [knight.py:68-88]():
```python
	def animate():
		for c in itertools.cycle(['|', '/', '-', '\\']):
			if begin: break
			sys.stdout.write('\r[*] Tracing ' + c)
			sys.stdout.flush()
			time.sleep(0.2)
```
*(See `[knight.py:68-74]()`)*

```mermaid
graph TD
    A["title() src/title.py:12"] --> B["Read stty size src/title.py:14"]
    B --> C["Open src/logo src/title.py:15"]
    C --> D["Center & Print ASCII Banner src/title.py:17-19"]
    
    E["run_analysis() crypto.py:37"] --> F["update_progress() crypto.py:29"]
    F --> G["Calculate filled_len crypto.py:31"]
    G --> H["Write progress bar to stdout crypto.py:34"]

    I["predict mode knight.py:23"] --> J["animate() thread knight.py:68"]
    J --> K["Cycle ['|', '/', '-', '\\'] knight.py:70"]
    K --> L["Write spinning indicator knight.py:72"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [src/title.py:12-19](), [src/logo:1-5](), [crypto.py:22](), [crypto.py:29-35](), [knight.py:68-88]()*

---

## Summary of CLI Execution Modes

| Entrypoint | Flag | Action Performed | Key Code Reference |
| :--- | :--- | :--- | :--- |
| `crypto.py` | `-d N`, `--dist N` | Generates procedural C primitives, compiles variants, runs `CryptoTrace.so`, and trains DCNN. | `[crypto.py:94](), [crypto.py:146-181]()` |
| `crypto.py` | `--tune N` | Trains/fine-tunes the DCNN model with specified tuning epochs. | `[crypto.py:95](), [crypto.py:77-89]()` |
| `crypto.py` | `--setup` | Installs system dependencies and sets up the Intel Pin toolchain. | `[crypto.py:96](), [src/setup.py]()` |
| `knight.py` | `-p`, `--predict` | Traces a custom compiled binary using Intel Pin and predicts its cryptographic primitive via the DCNN. | `[knight.py:23](), [knight.py:90-125]()` |
| `knight.py` | `-e`, `--evaluate` | Evaluates the DCNN model on an existing test distribution, generating a confusion matrix. | `[knight.py:25](), [knight.py:56-61]()` |
| `knight.py` | `--setup` | Installs system dependencies and sets up the Intel Pin toolchain. | `[knight.py:27](), [src/setup.py]()` |

Sources: [crypto.py:92-97](), [knight.py:21-28](), [src/setup.py]()

---

# Page: Sample Generation Subsystem

# Sample Generation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.py](crypto.py)
- [data/config/README.md](data/config/README.md)
- [src/generate.py](src/generate.py)

</details>



The Sample Generation Subsystem is responsible for the automated procedural fabrication of synthetic cryptographic C programs, compiling them into binary variants, and organizing them into training and testing distributions for the deep-learning classifier. Orchestrated primarily through `crypto.py` [crypto.py:92-188]() and executed by the `src/generate.py` module [src/generate.py:41-49](), this subsystem bridges high-level cryptographic specifications with concrete, instrumentable executable code.

For detailed technical breakdowns, refer to the child pages:
- [Procedural Generator (src/generate.py)](#2.1) — Covers the `Application` class, obfuscation modes, noise insertion, and parameter synthesis.
- [Generation Configuration Schema](#2.2) — Covers configuration pools, label mappings, fabrication templates (`data/config/fab`), and RSA certificates (`data/config/certs`).

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Distribution Manager"]
    B["Procedural Generator"]
    C["Fabrication Templates"]
    D["Obfuscation Engine"]
  end
  subgraph "Code Entity Space"
    E["crypto.py:main"]
    F["src/generate.py:Application"]
    G["data/config/fab/"]
    H["src/generate.py:Application.__init__"]
  end
  A --> E
  B --> F
  C --> G
  D --> H
```
Sources: [crypto.py:92-188](), [src/generate.py:41-53]()

---

## 2.1 Procedural Generator (`src/generate.py`)

The core procedural engine is encapsulated in the `Application` class (`src/generate.py`) [src/generate.py:41-49](). It dynamically constructs C source files by embedding cryptographic primitives into structured boilerplates, injecting randomized noise instructions (arithmetic, logic, bitwise shifts, loops, increments, and decrements) [src/generate.py:54-122](), and applying structural obfuscation modes (`normal`, `aggregate`, and `split`) [src/generate.py:49-53](). Key and IV parameters are synthesized based on primitive requirements [src/generate.py:127-155]().

For details, see [Procedural Generator (src/generate.py)](#2.1).

Sources: [src/generate.py:41-155]()

---

## 2.2 Generation Configuration Schema (`data/config`)

The behavior of the generation engine is governed by configuration files stored under `data/config/` [data/config/README.md:1-26](). These files define the available cryptographic algorithms (`data/config/pool`) [crypto.py:18](), classifier class index order (`data/config/labels`) [crypto.py:17](), and GCC compilation flags (`data/config/flags`) [crypto.py:16](). 

Fabrication templates (`data/config/fab`) [data/config/README.md:9-13]() supply required import statements and encryption routines with placeholder tokens like `__key_def__` and `__iv_def__` [src/generate.py:156-173](), while asymmetric configurations leverage PEM public key blobs from `data/config/certs`.

```mermaid
graph TD
  I["crypto.py:main"] --> J["src/generate.py:Generate.create"]
  J --> K["src/generate.py:Application"]
  K --> L["data/config/fab JSON"]
  K --> M["data/config/certs"]
  K --> N["Generated C Source Code"]
  N --> O["Makefile Emission"]
  O --> P["Compiled Binaries .exe"]
```
Sources: [crypto.py:157-169](), [src/generate.py:175-189](), [data/config/README.md:1-26]()

For details, see [Generation Configuration Schema](#2.2).

Sources: [data/config/README.md:1-26](), [crypto.py:16-19]()

---

# Page: Procedural Generator (src/generate.py)

# Procedural Generator (src/generate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__init__.py](src/__init__.py)
- [src/__pycache__/generate.cpython-36.pyc](src/__pycache__/generate.cpython-36.pyc)
- [src/generate.py](src/generate.py)
- [src/generate.pyc](src/generate.pyc)

</details>



### Purpose and Scope

The procedural generator subsystem is responsible for automatically fabricating synthetic, compilable C source files implementing various cryptographic primitives (symmetric ciphers, asymmetric ciphers, and cryptographic hash functions). Driven by configuration parameters and template files, `src/generate.py` injects control-flow and data-flow noise, applies distinct obfuscation strategies (normal, aggregate, and split), synthesizes key and initialization vector (IV) parameters, and emits C source files along with build makefiles for subsequent dynamic binary instrumentation.

Sources: `[src/generate.py:1-40]()`

---

## The `Application` Class and Obfuscation Modes

The core procedural engine is encapsulated within the `Application` class (`[src/generate.py:41-155]()`). When initialized, it accepts base paths, targeted cryptographic primitives, class labels, probability weights, and unique variant identifiers. 

The constructor determines the structural transformation strategy for the sample by randomly selecting an obfuscation mode from `aggregate`, `split`, or `normal` based on provided probability weights (`[src/generate.py:49]()`). If the target crypto primitive is a hash function or asymmetric cipher, the obfuscation mode is strictly forced to `normal` (`[src/generate.py:50-52]()`).

```mermaid
graph TD
    A["Application.__init__"] --> B{"Crypto Length == 1?"}
    B -->|Yes| C{"Is Hash or Asymmetric?"}
    C -->|Yes| D["Set obfuscation = 'normal'"]
    C -->|No| E["Sample weights via np.random.choice"]
    B -->|No| E
    E --> F["Assign strategy: aggregate / split / normal"]

    sub: Code Entity Mapping
    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F code;
```
*Diagram 1: Obfuscation Mode Selection Flow bridging logical configuration to `Application.__init__` execution.*

Sources: `[src/generate.py:41-53]()`

---

## Noise Instruction Synthesis Engine

To hinder static analysis and enrich the feature space captured by the dynamic binary instrumentation tool, the generator populates the C code with procedural noise. This is handled via several interconnected helper methods:

*   **`Application.instruction`**: Selects random arithmetic (`+`, `-`, `*`, `/`), logical (`&`, `|`, `^`), or bitwise shift (`<<`, `>>`) operators (`[src/generate.py:54-83]()`). It either initializes new local integer variables (`op_<op>_<id>`) or reuses existing variables within the function scope.
*   **`Application.inc_dec`**: Emits increment (`++`) or decrement (`--`) operations on currently tracked variables (`[src/generate.py:85-91]()`).
*   **`Application.loop`**: Generates synthetic `for` loops bounded by random iteration limits, nesting calls to `instruction` and `inc_dec` (`[src/generate.py:93-109]()`).
*   **`Application.noise`**: Integrates noise into the output C file stream by shuffling method pointers to `instruction`, `inc_dec`, and `loop` (`[src/generate.py:111-122]()`).

```mermaid
graph TD
    N["Application.noise"] --> S["Randomly shuffle methods"]
    S --> I["Application.instruction"]
    S --> D["Application.inc_dec"]
    S --> L["Application.loop"]
    I --> O["Emit arithmetic/logic/shift C code"]
    D --> O
    L --> Nested["Nested instruction/inc_dec inside for-loop"]
    Nested --> O

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class N,S,I,D,L,O,Nested code;
```
*Diagram 2: Noise Generation Entity Interaction Flow (`Application.noise`, `Application.instruction`, `Application.loop`).*

Sources: `[src/generate.py:54-122]()`

---

## Key and IV Parameter Synthesis

The generator synthesizes cryptographic keys and initialization vectors dynamically via `Application.parameter` (`[src/generate.py:127-155]()`). It reads definitions from the global `symmetric` dictionary (`[src/generate.py:32-34]()`) and applies transformations depending on the selected obfuscation mode:

1.  **Normal Mode**: Allocates standard byte arrays initialized with random bit sequences.
2.  **Aggregate Mode**: Packs keys and IVs into a unified C `struct X` container, modifying reference syntax accordingly (`[src/generate.py:138-144]()`).
3.  **Split Mode**: For key parameters under the `split` configuration, the parameter byte array is divided into two separate component arrays (`rand1` and `rand2`) using bitwise masks (`0x000FFFFF` and `0x00000FFF`), which are later reassembled via bitwise OR operations in `Application.review` (`[src/generate.py:150-165]()`).

Sources: `[src/generate.py:32-34]`, `[src/generate.py:127-174]()`

---

## JSON Template Fabrication and Makefile Emission

The top-level assembly of the C source file is governed by `Application.create` (`[src/generate.py:175-316]()`). The process follows these programmatic steps:

1.  **Template Loading**: Opens and parses JSON configuration templates located in the fabricator directory (`data/config/fab/<crypto>.json`), extracting required C header imports and encryption routine snippets (`[src/generate.py:182-186]()`).
2.  **Parameter Injection**: Invokes `parameter()` for keys and IVs, then uses `review()` to substitute placeholders like `__key_def__` and `__iv_def__` with synthesized C variable definitions (`[src/generate.py:187-188]`, `[src/generate.py:156-174]()`).
3.  **Boilerplate Wrapping**: Wraps variables, header inclusions, noise instructions, and the `main()` function framework into a cohesive C source file (`[src/generate.py:175-316]()`).
4.  **Makefile Emission**: Generates compilation infrastructure, writing out makefiles and assigning unique variant IDs to track experimental outputs across dataset scales.

Sources: `[src/generate.py:156-316]()`

---

# Page: Generation Configuration Schema

# Generation Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config/README.md](data/config/README.md)
- [data/config/flags](data/config/flags)
- [data/config/labels](data/config/labels)
- [data/config/pool](data/config/pool)

</details>



## Purpose and Scope

The generation configuration schema defines the structural layout, classification mappings, and compilation parameters consumed by the procedural generation engine (`src/generate.py`) to synthesize cryptographic C test programs. Stored within `data/config/`, these configuration files specify the active primitive algorithms, class label indices, and compiler optimization flags used during binary fabrication.

This parent page outlines the high-level format and semantics of the configuration files and their consumption by the codebase. For deep technical details regarding individual cryptographic implementations or certificate embeddings, refer to the child pages:
- Fabrication Templates: [Fabrication Templates (data/config/fab)](#2.2.1)
- RSA Certificate Pool: [RSA Certificate Pool (data/config/certs)](#2.2.2)

---

## 1. Configuration Components Overview

The configuration directory houses flat-text files that govern the capabilities and build parameters of generated binaries:
- `pool`: Defines generatable cryptographic algorithms, their categories (`symmetric`, `asymmetric`, `hash`), and descriptive names [data/config/pool:1-5]().
- `labels`: Establishes the ordered class index mapping for the deep learning classifier, ensuring asymmetric routines are positioned first [data/config/labels:1-6](), [data/config/README.md:14-19]().
- `flags`: Provides a whitelist of GCC optimization and debugging flags applied to variant builds [data/config/flags:1-17](), [data/config/README.md:21-26]().

```mermaid
Title: "Config Schema Consumption in src/generate.py"
graph TD
  A["data/config/pool"] --> C["src/generate.py"]
  B["data/config/labels"] --> C
  D["data/config/flags"] --> C
  C --> E["Application.generate_variants()"]
```
*Sources: [data/config/pool:1-5](), [data/config/labels:1-6](), [data/config/flags:1-17](), [data/config/README.md:1-26]()*

---

## 2. Structure and Semantics

The configuration files adhere to strict formatting rules parsed by the generation subsystem:

1. **`pool` File**: Each line specifies an algorithm identifier, its structural type, and a quoted descriptive string separated by commas [data/config/README.md:1-5](). For example, AES is defined as `aes,symmetric,'Advanced Encryption Standard (AES)'` [data/config/pool:1-1]().
2. **`labels` File**: Lists the class labels in sequence [data/config/labels:1-6](). The position in this file directly dictates the integer class index assigned by the training pipeline. Asymmetric primitives and composite multi-class configurations (e.g., `rsa,aes`) must be ordered before single symmetric or hash primitives [data/config/README.md:14-19]().
3. **`flags` File**: Contains standard GCC flags such as `-O2`, `-O3`, `-Os`, `-g`, and `-ggdb` [data/config/flags:1-17](). Each generated variant randomly samples from these optimization and debug flags during Makefile emission [data/config/README.md:21-26]().

```mermaid
Title: "Generation Configuration Hierarchy"
graph TD
  cfg["data/config/"] --> pool["pool"]
  cfg --> labels["labels"]
  cfg --> flags["flags"]
  cfg --> fab["fab/ (Child 2.2.1)"]
  cfg --> certs["certs/ (Child 2.2.2)"]
```
*Sources: [data/config/README.md:1-26]()*

---

## 3. Fabrication Templates

For each algorithm declared in `pool`, a corresponding JSON markup file inside the `data/config/fab/` directory supplies the necessary C import statements, key/IV definition placeholders, and encryption routine implementations. 

For complete details on markup keys, placeholder syntax (`__key_def__`, `__iv_def__`), and primitive-specific templates for AES, Blowfish, RC4, MD5, and RSA, see [Fabrication Templates (data/config/fab)](#2.2.1).

*Sources: [data/config/README.md:9-13]()*

---

## 4. RSA Certificate Pool

To ensure realistic profiling of asymmetric cryptographic binaries, RSA samples incorporate varying certificate structures. The `data/config/certs/` directory supplies C header snippets (`cert_0` through `cert_9`) that define `publicKey[]` PEM byte arrays and padding configurations like `RSA_PKCS1_PADDING`.

For details on the structure of these certificate snippets and how they are randomly embedded into asymmetric generation targets, see [RSA Certificate Pool (data/config/certs)](#2.2.2).

*Sources: [data/config/README.md:1-26]()*, [data/config/pool:1-5]()

---

# Page: Fabrication Templates (data/config/fab)

# Fabrication Templates (data/config/fab)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config/fab/aes.json](data/config/fab/aes.json)
- [data/config/fab/blowfish.json](data/config/fab/blowfish.json)
- [data/config/fab/md5.json](data/config/fab/md5.json)
- [data/config/fab/rc4.json](data/config/fab/rc4.json)
- [data/config/fab/rsa.json](data/config/fab/rsa.json)

</details>



## Purpose and Scope
This section details the JSON markup templates stored under `data/config/fab/` [data/config/fab/aes.json:1-4](). These templates define the primitive-specific C header inclusions and core cryptographic execution routines utilized by the procedural generator (`src/generate.py`). Each template supplies two primary JSON keys: `"import"` (containing necessary C header `#include` statements) and `"encrypt"` (containing the target cryptographic operation implementation). Crucially, symmetric primitives leverage string placeholders (`__key_def__` and `__iv_def__`) that are dynamically populated during source code synthesis.

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/blowfish.json:1-4](), [data/config/fab/md5.json:1-4](), [data/config/fab/rc4.json:1-4](), [data/config/fab/rsa.json:1-4]()

---

## JSON Markup Schema and Placeholder Mechanics
The procedural generator parses these JSON files to construct valid C source files. During the fabrication phase, templates undergo string replacement where:
- `__key_def__` is replaced with the generated key variable or byte array.
- `__iv_def__` is replaced with the generated Initialization Vector (IV) variable or byte array.

```mermaid
graph TD
    A["FabricationJSON"] -->|Load| B["src/generate.py"]
    B -->|Substitute| C["__key_def__"]
    B -->|Substitute| D["__iv_def__"]
    B -->|Inject| E["Synthesized C Source"]

    sub: "Template Pipeline"
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping the fabrication process.*

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/rc4.json:1-4]()

---

## Primitive Template Implementations

### AES Template (`aes.json`)
The AES template targets OpenSSL's EVP high-level cryptographic API. It loads error strings, initializes algorithms, creates an `EVP_CIPHER_CTX` context, and applies `EVP_aes_256_cbc()` using `__key_def__` and `__iv_def__` [data/config/fab/aes.json:1-4]().

```json
{
	"import": "#include <openssl/conf.h>\n#include <openssl/evp.h>\n#include <openssl/err.h>\n#include <string.h>\n",
	"encrypt": "ERR_load_crypto_strings();\n\tOpenSSL_add_all_algorithms();\n\tOPENSSL_config(NULL);\n\tEVP_CIPHER_CTX *aes_ctx = EVP_CIPHER_CTX_new();\n\tEVP_EncryptInit_ex(aes_ctx, EVP_aes_256_cbc(), NULL, __key_def__, __iv_def__);\n\tEVP_EncryptUpdate(aes_ctx, ciphertext, &len, plaintext, strlen ((char *)plaintext));\n\tciphertext_len = len;\n\tEVP_EncryptFinal_ex(aes_ctx, ciphertext + len, &len);\n\tciphertext_len += len;\n\tEVP_CIPHER_CTX_free(aes_ctx);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, ciphertext_len);\n\t"
}
```

Sources: [data/config/fab/aes.json:1-4]()

### Blowfish Template (`blowfish.json`)
The Blowfish template utilizes the low-level OpenSSL Blowfish API (`BF_KEY`, `BF_set_key`, and `BF_cbc_encrypt`) with `__key_def__` and `__iv_def__` parameters [data/config/fab/blowfish.json:1-4]().

```json
{
	"import": "#include <openssl/err.h>\n#include <openssl/blowfish.h>\n#include <string.h>\n",
	"encrypt": "BF_KEY bkey;\n\tBF_set_key(&bkey, strlen(__key_def__), __key_def__);\n\tBF_cbc_encrypt (plaintext, ciphertext, strlen((char *) plaintext), &bkey, __iv_def__, BF_ENCRYPT);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, strlen ((char *) plaintext));\n\t"
}
```

Sources: [data/config/fab/blowfish.json:1-4]()

### RC4 Template (`rc4.json`)
The RC4 template leverages OpenSSL's EVP streaming cipher interface with `EVP_rc4()`, configuring the context via `EVP_EncryptInit_ex` using `__key_def__` and `__iv_def__` [data/config/fab/rc4.json:1-4]().

```json
{
	"import": "#include <openssl/evp.h>\n#include <string.h>\n",
	"encrypt": "EVP_CIPHER_CTX *ctx_rc4;\n\tctx_rc4 = EVP_CIPHER_CTX_new();\n\tEVP_EncryptInit_ex(ctx_rc4, EVP_rc4(), NULL, __key_def__, __iv_def__);\n\tEVP_EncryptUpdate(ctx_rc4, ciphertext, &len, plaintext, strlen((char *)plaintext));\n\tciphertext_len = len;\n\tEVP_EncryptFinal_ex(ctx_rc4, ciphertext + len, &len);\n\tciphertext_len += len;\n\tEVP_CIPHER_CTX_free(ctx_rc4);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, ciphertext_len);\n\t"
}
```

Sources: [data/config/fab/rc4.json:1-4]()

### MD5 Template (`md5.json`)
The MD5 hashing template initializes an `MD5_CTX` structure, updates it with plaintext data, and finalizes the digest computation [data/config/fab/md5.json:1-4]().

```json
{
	"import": "#include <openssl/md5.h>\n#include <openssl/conf.h>\n#include <string.h>\n",
	"encrypt": "MD5_CTX md5_ctx;\n\tMD5_Init(&md5_ctx);\n\tMD5_Update(&md5_ctx, plaintext, strlen(plaintext));\n\tMD5_Final(digest, &md5_ctx);\n\tBIO_dump_fp (stdout, (const char *)digest, 16);\n\t"
}
```

Sources: [data/config/fab/md5.json:1-4]()

### RSA Template (`rsa.json`)
The RSA template handles asymmetric encryption by reading an in-memory public key PEM buffer (`publicKey`) using `BIO_new_mem_buf` and `PEM_read_bio_RSA_PUBKEY`, followed by `RSA_public_encrypt` [data/config/fab/rsa.json:1-4]().

```json
{
	"import": "#include <openssl/pem.h>\n#include <openssl/ssl.h>\n#include <openssl/rsa.h>\n#include <openssl/evp.h>\n#include <openssl/bio.h>\n#include <openssl/err.h>\n#include <stdio.h>\n",
	"encrypt": "RSA *rsa = NULL;\n\tBIO *keybio;\n\tkeybio = BIO_new_mem_buf(publicKey, -1);\n\trsa = PEM_read_bio_RSA_PUBKEY(keybio, &rsa, NULL, NULL);\n\tRSA_public_encrypt(strlen(plaintext), plaintext, rivest, rsa, padding);\n\tBIO_dump_fp (stdout, (const char *)rivest, strlen(plaintext));\n\t"
}
```

Sources: [data/config/fab/rsa.json:1-4]()

---

## Template Integration Flow
The following diagram illustrates how template files are read from disk and integrated into the generated C source files prior to compilation.

```mermaid
graph TD
    sub: "Filesystem"
    A["data/config/fab/aes.json"]
    B["data/config/fab/blowfish.json"]
    C["data/config/fab/rc4.json"]
    D["data/config/fab/md5.json"]
    E["data/config/fab/rsa.json"]
    
    sub: "Generator Engine"
    F["src/generate.py"]
    
    sub: "Output Artifacts"
    G["Generated C Source Files"]

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Data flow of template ingestion and source generation.*

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/blowfish.json:1-4](), [data/config/fab/md5.json:1-4](), [data/config/fab/rc4.json:1-4](), [data/config/fab/rsa.json:1-4]()

---

# Page: RSA Certificate Pool (data/config/certs)

# RSA Certificate Pool (data/config/certs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config/certs/cert_0](data/config/certs/cert_0)
- [data/config/certs/cert_1](data/config/certs/cert_1)
- [data/config/certs/cert_2](data/config/certs/cert_2)
- [data/config/certs/cert_3](data/config/certs/cert_3)
- [data/config/certs/cert_4](data/config/certs/cert_4)
- [data/config/certs/cert_5](data/config/certs/cert_5)
- [data/config/certs/cert_6](data/config/certs/cert_6)
- [data/config/certs/cert_7](data/config/certs/cert_7)
- [data/config/certs/cert_8](data/config/certs/cert_8)
- [data/config/certs/cert_9](data/config/certs/cert_9)

</details>



## Purpose and Scope

The `data/config/certs/` directory serves as a static repository of cryptographic material used exclusively by CryptoKnight's procedural sample generation subsystem. Specifically, it houses ten pre-generated RSA public key C header snippets (`cert_0` through `cert_9`) [data/config/certs/cert_0:1-11](). 

These snippets provide realistic PEM-encoded public key blobs and padding definitions that are randomly selected and embedded into synthetic asymmetric RSA cryptographic C programs. This ensures that generated RSA binaries feature distinct, realistic key structures, preventing the compiler or tracing engine from relying on trivial or empty key constants while introducing valid variations for the deep learning classifier.

Sources: `[data/config/certs/cert_0:1-11]`, `[data/config/certs/cert_1:1-11]`, `[data/config/certs/cert_2:1-11]`, `[data/config/certs/cert_3:1-11]`, `[data/config/certs/cert_4:1-11]`, `[data/config/certs/cert_5:1-11]`, `[data/config/certs/cert_6:1-11]`, `[data/config/certs/cert_7:1-11]`, `[data/config/certs/cert_8:1-11]`, `[data/config/certs/cert_9:1-10]()`

---

## Certificate Snippet Anatomy (`cert_0` through `cert_9`)

Each file within the `data/config/certs/` pool contains two primary C variable definitions required by OpenSSL-based RSA encryption routines:

1. **`publicKey`**: A multi-line string literal containing a standard 2048-bit RSA public key formatted in PEM structure (`-----BEGIN PUBLIC KEY-----` through `-----END PUBLIC KEY-----`) [data/config/certs/cert_0:1-9]().
2. **`padding`**: An integer configuration variable set to `RSA_PKCS1_PADDING` to specify the standard padding scheme [data/config/certs/cert_0:10-10]().

Below is an structural representation derived from the pool elements:

* **`cert_0`**: Contains PEM block starting with `MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAlYSCpBIfPDEiejxcPU+S` and standard PKCS1 padding [data/config/certs/cert_0:1-10]().
* **`cert_1` through `cert_9`**: Contain alternate unique 2048-bit RSA public key blobs (e.g., `cert_9` initializes `publicKey` with `MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAxzXCia2tKyPi7rW4C1bI`) [data/config/certs/cert_9:1-10]().

Sources: `[data/config/certs/cert_0:1-10]`, `[data/config/certs/cert_9:1-10]()`

---

## Pool Integration and Code Mapping

To bridge the conceptual certificate pool with the actual codebase implementation, the following diagram maps the natural language entities to their respective files and variables in the CryptoKnight repository.

```mermaid
graph TD
    A["RSACertificatePool"] --> B["data/config/certs/cert_0"]
    A --> C["data/config/certs/cert_1"]
    A --> D["data/config/certs/cert_9"]
    
    B --> E["publicKey[]"]
    B --> F["RSA_PKCS1_PADDING"]
    
    C --> G["publicKey[]"]
    C --> H["RSA_PKCS1_PADDING"]
    
    D --> I["publicKey[]"]
    D --> J["RSA_PKCS1_PADDING"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[data/config/certs/cert_0:1-10]`, `[data/config/certs/cert_1:1-10]`, `[data/config/certs/cert_9:1-10]()`

---

## Data Flow During Asymmetric Sample Fabrication

When the sample generation subsystem processes asymmetric cryptographic primitives, it queries the certificate pool to populate template placeholders (such as `__key_def__` or equivalent key insertion hooks). 

```mermaid
graph TD
    Subsystem["src/generate.py"] -->|SelectsRandomIndex| Pool["data/config/certs/"]
    Pool -->|LoadsSnippet| CertFile["cert_0..cert_9"]
    CertFile -->|Extracts| Blob["publicKey[] and padding"]
    Blob -->|InjectsInto| Template["Fabrication Template"]
    Template -->|Outputs| CSource["Compiled RSA Binary"]

    style Subsystem fill:#fff,stroke:#000,stroke-width:1px
    style Pool fill:#fff,stroke:#000,stroke-width:1px
    style CertFile fill:#fff,stroke:#000,stroke-width:1px
    style Blob fill:#fff,stroke:#000,stroke-width:1px
    style Template fill:#fff,stroke:#000,stroke-width:1px
    style CSource fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[data/config/certs/cert_0:1-11]`, `[data/config/certs/cert_9:1-10]()`

---

# Page: Dynamic Binary Instrumentation (CryptoTrace Pintool)

# Dynamic Binary Instrumentation (CryptoTrace Pintool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Trace/Trace.cpp](src/Trace/Trace.cpp)
- [src/Trace/Track.cpp](src/Trace/Track.cpp)

</details>



## Purpose and Scope

This section provides a high-level overview of the dynamic binary instrumentation subsystem located in `src/Trace`. By leveraging the Intel Pin framework, CryptoKnight intercepts instruction execution in compiled cryptographic binaries, records behavioral traits, computes Shannon entropy on memory write values, and constructs structured feature vectors. 

This is a parent page. For deep technical details, refer to the following child pages:
- Instrumentation and Entropy Analysis: [Instrumentation and Entropy Analysis (Trace.cpp)](#3.1)
- Basic-Block Tracking and Feature Construction: [Basic-Block Tracking and Feature Construction (Track)](#3.2)
- Pintool Build System: [Pintool Build System](#3.3)

---

## 3.1 Instrumentation and Entropy Analysis (`Trace.cpp`)

The pintool entrypoint is implemented in `src/Trace/Trace.cpp`. It configures Intel Pin execution knobs (`KnobOutputFile`, `KnobLabel`, `KnobOctal`) to accept command-line parameters specifying the output destination, sample classification label, and verbosity flags `[src/Trace/Trace.cpp:62-69]()`.

During runtime, `ImageLoad` identifies the main executable image boundaries (`main_begin` and `main_end`) `[src/Trace/Trace.cpp:201-214]()`. The `Instruction` instrumentation routine monitors memory writes and instruction fall-throughs, registering analysis callbacks via `INS_InsertPredicatedCall` and `INS_InsertCall` `[src/Trace/Trace.cpp:173-199]()`. When memory writes occur, `analyseWrite` captures the target address and operand size `[src/Trace/Trace.cpp:131-136]`. The `analyseINS` routine logs instruction pointers, opcodes, disassembly strings, branch flags, and Shannon entropy values computed over modified memory buffers `[src/Trace/Trace.cpp:138-171]()`. Trace buffers are rotated dynamically into `tmp/trace-file.bin.*` when instruction counts exceed predefined thresholds `[src/Trace/Trace.cpp:47-56]()`.

```mermaid
graph TD
    A["BinaryExecution"] --> B["ImageLoad[src/Trace/Trace.cpp:201]"]
    B --> C["InstructionInstrumentation[src/Trace/Trace.cpp:173]"]
    C --> D["MemoryWriteCapture[src/Trace/Trace.cpp:131]"]
    D --> E["EntropyCalculation[src/Trace/Trace.cpp:87]"]
    E --> F["RotatingBuffer[src/Trace/Trace.cpp:47]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.1: Instruction Instrumentation and Trace Emission Flow*

Sources: `[src/Trace/Trace.cpp:47-257]()`

For details, see [Instrumentation and Entropy Analysis (Trace.cpp)](#3.1).

---

## 3.2 Basic-Block Tracking and Feature Construction (`Track`)

Once binary execution completes, the `End` function initializes the `Track` class using the generated trace file paths and entropy logs `[src/Trace/Trace.cpp:216-227]()`. Implemented across `src/Trace/Track.hpp` and `src/Trace/Track.cpp`, the tracking subsystem processes raw instruction logs into Basic Blocks (BBLs).

The `trackBBL` method parses trace files, groups instructions into basic blocks based on control-flow boundaries, evaluates loop iterations, and computes entropy fluctuation scores via `trackENT` `[src/Trace/Track.cpp:65-93, 169-235]()`. Subsequently, `createWord` tallies XED instruction classes (such as comparison, move, arithmetic, and logic operations) into a fixed-size embedding vector (`ATR`), modulating features with loop multipliers and entropy weights `[src/Trace/Track.cpp:95-147]()`.

```mermaid
graph TD
    A["TraceFiles"] --> B["Track::trackBBL[src/Trace/Track.cpp:169]"]
    B --> C["Track::trackENT[src/Trace/Track.cpp:65]"]
    B --> D["Track::createWord[src/Trace/Track.cpp:95]"]
    D --> E["FeatureSentence[src/Trace/Track.cpp:144]"]
    E --> F["DistributionOutput[src/Trace/Trace.cpp:225]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.2: Basic Block Analysis and Feature Construction Pipeline*

Sources: `[src/Trace/Track.cpp:65-235]()`

For details, see [Basic-Block Tracking and Feature Construction (Track)](#3.2).

---

## 3.3 Pintool Build System

The CryptoTrace pintool integration relies on makefile rules integrated with the Intel Pin SDK directory structure. The top-level setup script (`src/setup.py`) copies the pintool source directory into the Intel Pin workspace tree (`pin_tool/source/tools/CryptoKnight`), where compilation targets are resolved via `makefile` and `makefile.rules`.

Building the tool compiles the source files against the Pin headers and XED decoders, yielding the shared object `obj-intel64/CryptoTrace.so`. This artifact is subsequently invoked during automated sample tracing workflows.

Sources: `[src/Trace/Trace.cpp:1-258]`, `[src/Trace/Track.cpp:1-265]()`

For details, see [Pintool Build System](#3.3).

---

# Page: Instrumentation and Entropy Analysis (Trace.cpp)

# Instrumentation and Entropy Analysis (Trace.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Trace/Trace.cpp](src/Trace/Trace.cpp)

</details>



This page details the implementation of `src/Trace/Trace.cpp`, which serves as the core Intel Pin dynamic binary instrumentation (DBI) pintool for CryptoKnight [src/Trace/Trace.cpp:1-258]. The pintool intercepts instructions in compiled cryptographic binaries, filters execution to the main executable image, captures memory writes, computes Shannon entropy on written values, maintains rotating trace buffers, and passes intermediate traces to the basic-block tracking engine (`Track.hpp`) [src/Trace/Trace.cpp:47-227].

---

## 1. PIN Command-Line Knobs

The pintool accepts three runtime parameters through the Intel Pin knob mechanism to configure output behavior, sample labeling, and verbosity flags [src/Trace/Trace.cpp:62-70]:

*   `-o` (`KnobOutputFile`): Specifies the target output dataset filename where the final processed feature vectors will be recorded [src/Trace/Trace.cpp:62-63]. Defaults to `Trace.out`.
*   `-l` (`KnobLabel`): Specifies the cryptographic primitive class label associated with the binary sample being executed [src/Trace/Trace.cpp:65-66]. Defaults to an empty string.
*   `-v` (`KnobOctal`): Specifies an octal verbosity bitmask (`options`) that controls tracking and feature generation toggles (e.g., bit 0 enables instrumentation, bit 2 activates specialized tracking options) [src/Trace/Trace.cpp:68-69, 221-222, 245]. Defaults to `"3"`.

```
Sources: [src/Trace/Trace.cpp:62-70]()
```

---

## 2. Rotating Trace Buffer Management

To handle large instruction traces without exhausting memory or overwhelming single files, `src/Trace/Trace.cpp` implements a rotating buffer mechanism [src/Trace/Trace.cpp:34-36, 47-56]. 

Each buffer is bounded to `1,000,000` instruction lines (`lines`) [src/Trace/Trace.cpp:34, 143]. When the instruction count exceeds this threshold, `createBuffer()` closes the active `TraceFile` stream, increments the file index counter (`file`), registers the new path under `tmp/trace-file.bin.<index>` in the `path` vector, and opens a new output stream [src/Trace/Trace.cpp:47-56].

```mermaid
graph TD
    subgraph Natural Language Space
        A["Instruction Counter Exceeds Threshold"] --> B["Close Current Trace File"]
        B --> C["Increment Buffer File Index"]
        C --> D["Register Path in Vector"]
        D --> E["Open New tmp/trace-file.bin Buffer"]
    end

    subgraph Code Entity Space
        A'["lines >= 1000000\n[src/Trace/Trace.cpp:143]()"] --> B'["TraceFile.close()\n[src/Trace/Trace.cpp:49]()"]
        B' --> C'["file++\n[src/Trace/Trace.cpp:55]()"]
        C' --> D'["path.push_back(buff)\n[src/Trace/Trace.cpp:52]()"]
        D' --> E'["TraceFile.open(buff.c_str())\n[src/Trace/Trace.cpp:54]()"]
    end

    A --- A'
    B --- B'
    C --- C'
    D --- D'
    E --- E'
```
*Sources: [src/Trace/Trace.cpp:34-56](), [src/Trace/Trace.cpp:143-144]()*

---

## 3. Main-Image Address Filtering

To eliminate noise from shared libraries, dynamic linkers, and operating system runtime stubs, CryptoKnight restricts instrumentation exclusively to the target binary's main executable image [src/Trace/Trace.cpp:175-177, 201-214].

When an image is loaded, `ImageLoad()` checks whether it is the main executable using `IMG_IsMainExecutable(img)` [src/Trace/Trace.cpp:201-204]. If matched, it resolves the low and high virtual address bounds (`main_begin` and `main_end`) and derives the entropy metrics file path (`ent_file`) based on the binary name [src/Trace/Trace.cpp:205-212]. During instruction inspection, `Instruction()` immediately returns if the instruction pointer (`ip`) falls below `main_begin` [src/Trace/Trace.cpp:173-177].

```
Sources: [src/Trace/Trace.cpp:173-177](), [src/Trace/Trace.cpp:201-214]()
```

---

## 4. Instruction-Level Callbacks and Memory-Write Capture

The instrumentation engine registers callbacks at the instruction level via `INS_AddInstrumentFunction()` [src/Trace/Trace.cpp:250]. 

For every instruction encountered:
1. `Instruction()` checks for memory writes using `INS_IsMemoryWrite(ins)` [src/Trace/Trace.cpp:180]. If a write occurs, an analysis call (`analyseWrite`) is inserted *before* the instruction to capture the effective memory address (`IARG_MEMORYWRITE_EA`) and access size (`IARG_MEMORYWRITE_SIZE`) [src/Trace/Trace.cpp:183-189].
2. If the instruction has a fall-through, `analyseINS()` is instrumented to run *before* execution [src/Trace/Trace.cpp:138-139, 191-198].
3. `analyseINS()` increments the line counter, manages buffer rotation, evaluates control flow branch/call status (`tail` and `head` flags), disassembles the instruction into hex, and logs the instruction pointer, opcode, disassembly, register written, and calculated entropy [src/Trace/Trace.cpp:140-171].

```mermaid
graph TD
    subgraph Natural Language Space
        A["Inspect Instruction IP"] --> B["Filter by Main Image Range"]
        B --> C{"Is Memory Write?"}
        C -- Yes --> D["Insert analyseWrite Callback"]
        C -- No --> E["Insert analyseINS Callback"]
        D --> E
        E --> F["Log Instruction and Entropy to TraceFile"]
    end

    subgraph Code EntitySpace
        A'["Instruction(INS ins, VOID *v)\n[src/Trace/Trace.cpp:173]()"] --> B'["ip < main_begin\n[src/Trace/Trace.cpp:176]()"]
        B' --> C'["INS_IsMemoryWrite(ins)\n[src/Trace/Trace.cpp:180]()"]
        C' -- Yes --> D'["INS_InsertPredicatedCall(..., analyseWrite, ...)\n[src/Trace/Trace.cpp:183]()"]
        C' -- No --> E'["INS_InsertCall(..., analyseINS, ...)\n[src/Trace/Trace.cpp:192]()"]
        D' --> E'
        E' --> F'["analyseINS(...)\n[src/Trace/Trace.cpp:138]()"]
    end

    A --- A'
    B --- B'
    C --- C'
    D --- D'
    E --- E'
    F --- F'
```
*Sources: [src/Trace/Trace.cpp:138-199]() *

---

## 5. Shannon Entropy Calculation

To detect cryptographic operations, transformations, and keys, CryptoKnight calculates the Shannon entropy of values written to memory [src/Trace/Trace.cpp:87-109, 159-165].

When a memory write is analyzed, if the write size exceeds 8 bytes (`WriteSize > 8`) and the read value is non-zero, `PIN_SafeCopy` safely extracts the written value from memory [src/Trace/Trace.cpp:159-163]. `getEntropy(uint64_t value)` then computes the byte/character frequency distribution of the numerical string representation and applies Shannon's entropy formula [src/Trace/Trace.cpp:87-109]:

$$H(X) = -\sum_{i=1}^{n} P(x_i) \log_2 P(x_i)$$

```cpp
double getEntropy(uint64_t value) 
{
	if (value==0)
		return 0;
	ostringstream o;
	o << value;
	string str(o.str());

	map<char, int> frequencies;
	for (const auto& s : str) frequencies[s]++;

	int numlen = str.length();
	double entropy = 0 ;

	for (const auto& f : frequencies) 
	{	
		double freq = static_cast<double>(f.second) / numlen;
		entropy += freq * log2(freq);
	}
	entropy *= -1;
	return entropy;
}
```

```
Sources: [src/Trace/Trace.cpp:81-109](), [src/Trace/Trace.cpp:159-165]()
```

---

## 6. Execution Lifecycle and Termination (`End`)

When the instrumented binary terminates, Intel Pin invokes the FINI callback function `End()` [src/Trace/Trace.cpp:216, 251]. 

`End()` performs the following cleanup and feature-extraction steps:
1. Closes the active `TraceFile` stream [src/Trace/Trace.cpp:218].
2. Instantiates the `Track` feature-extraction object using the rotating buffer paths vector (`path`) and entropy file path (`ent_file`) [src/Trace/Trace.cpp:219].
3. Checks verbosity options (`opts & 2`) to determine if specific tracking modes should be activated [src/Trace/Trace.cpp:221-222].
4. Invokes `trackBBL()` to process basic blocks, `buildFeature()` to construct the final feature matrix using `data_set` and `label`, and `write()` to output the result [src/Trace/Trace.cpp:224-226].

```
Sources: [src/Trace/Trace.cpp:216-227]()
```

---

# Page: Basic-Block Tracking and Feature Construction (Track)

# Basic-Block Tracking and Feature Construction (Track)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Trace/Track.cpp](src/Trace/Track.cpp)
- [src/Trace/Track.hpp](src/Trace/Track.hpp)

</details>



The purpose and scope of `Track.hpp` and `Track.cpp` are to ingest raw dynamic binary instrumentation (DBI) trace files emitted by the CryptoTrace pintool, reconstruct basic blocks (BBLs), analyze instruction distributions and memory entropy fluctuations, and encode this information into structured feature vectors suitable for consumption by the PyTorch Deep Convolutional Neural Network (DCNN).

---

## 1. Data Structures and Core Components (`BLOCK` & `Track`)

The tracking subsystem relies on two primary data constructs: the `BLOCK` structure, which models an individual basic block, and the `Track` class, which manages the processing lifecycle, file aggregation, entropy scoring, and feature word generation.

The `BLOCK` structure maintains state for a single basic block head address, including its disassembled string representation, execution iteration count, instruction body payload, memory entropy states, loop indicators, and processing interest reason flags `[src/Trace/Track.hpp:9-17]()`.

The `Track` class coordinates the parsing of temporary trace files, computes metric scoring, and builds the intermediate sentence structures `[src/Trace/Track.hpp:19-51]()`.

```mermaid
graph TD
    NL_Block["Basic Block Model"] --> Code_Block["struct BLOCK\n[src/Trace/Track.hpp:9-17]()"]
    NL_Tracker["Tracking Manager"] --> Code_Track["class Track\n[src/Trace/Track.hpp:19-51]()"]
    Code_Track --> Code_TrackBBL["trackBBL()\n[src/Trace/Track.cpp:169-235]()"]
    Code_Track --> Code_CreateWord["createWord()\n[src/Trace/Track.cpp:95-147]()"]
    Code_Track --> Code_TrackEnt["trackENT()\n[src/Trace/Track.cpp:65-93]()"]

    subgraph "Natural Language to Code Entity Space"
        NL_Block
        NL_Tracker
    end

    subgraph "Code Entity Space"
        Code_Block
        Code_Track
        Code_TrackBBL
        Code_CreateWord
        Code_TrackEnt
    end
```

Sources: `[src/Trace/Track.hpp:9-51](), [src/Trace/Track.cpp:65-235]()`

---

## 2. Basic-Block Parsing and Iteration Tracking (`trackBBL`)

The `Track::trackBBL()` function acts as the primary orchestrator for parsing serialized execution records [src/Trace/Track.cpp:169-235](). It iterates through the paths of temporary trace files generated during instrumentation, opening each as a binary input stream [src/Trace/Track.cpp:177-180]().

Each line in a trace file contains whitespace-delimited fields: instruction address (`addr`), Intel XED opcode (`op`), disassembled instruction (`dis`), block header flag (`head`), block tail flag (`tail`), register state (`reg`), and Shannon entropy value (`ent`) [src/Trace/Track.cpp:183-192]().

```cpp
while (_ifile >> addr >> op >> dis >> head >> tail >> reg >> ent)
{
    string regist = "";
    if (reg!="0") regist = hex_to_string(reg);
    ADDRINT ins = AddrintFromString(addr);
    OPCODE opcode = Uint64FromString(op);
    double entropy = atof(ent.c_str());
    // ...
}
```
*Code snippet reference: `[src/Trace/Track.cpp:186-192]()`*

If `head` is true, execution enters a new basic block or re-enters an existing one, incrementing block iterations and registering block headers in `bbl_order` [src/Trace/Track.cpp:194-201](). Loop detection is performed by checking if the current block head matches the previous block head while iteration counts advance [src/Trace/Track.cpp:202-205](). Non-head instructions are appended to the active block's instruction body vector `[src/Trace/Track.cpp:208-211]()`, while memory write registers and entropy metrics are accumulated in the block's entropy vector `[src/Trace/Track.cpp:213]()`.

Sources: `[src/Trace/Track.cpp:169-235]()`

---

## 3. Instruction Embedding & Feature Vector Construction (`createWord`)

Once basic blocks are parsed, `Track::createWord(BLOCK bbl)` constructs a 16-dimensional feature vector (`ATR = 16`) representing the frequency distribution of specific Intel XED instruction classes within the block [src/Trace/Track.cpp:95-147]().

The instruction classifier maps opcodes to vector indices:
* Index 0: `XED_ICLASS_CMP` `[src/Trace/Track.cpp:106]()`
* Index 1: `XED_ICLASS_MOV` `[src/Trace/Track.cpp:107]()`
* Index 2: `XED_ICLASS_TEST` `[src/Trace/Track.cpp:108]()`
* Index 3: `XED_ICLASS_LEA` `[src/Trace/Track.cpp:109]()`
* Index 4: `XED_ICLASS_AND` `[src/Trace/Track.cpp:110]()`
* Index 5: `XED_ICLASS_OR` `[src/Trace/Track.cpp:111]()`
* Index 6: `XED_ICLASS_XOR` `[src/Trace/Track.cpp:112]()`
* Index 7: `XED_ICLASS_PXOR` `[src/Trace/Track.cpp:113]()`
* Index 8: `XED_ICLASS_ADD` `[src/Trace/Track.cpp:114]()`
* Index 9: `XED_ICLASS_SUB` `[src/Trace/Track.cpp:115]()`
* Index 10: `XED_ICLASS_INC` `[src/Trace/Track.cpp:116]()`
* Index 11: `XED_ICLASS_DEC` `[src/Trace/Track.cpp:117]()`
* Index 12: `XED_ICLASS_SHR` `[src/Trace/Track.cpp:118]()`
* Index 13: `XED_ICLASS_SHL` `[src/Trace/Track.cpp:119]()`
* Index 14: `XED_ICLASS_SAR` `[src/Trace/Track.cpp:120]()`
* Index 15: `XED_ICLASS_NOT` `[src/Trace/Track.cpp:121]()`

Bitmask trace flags determine how features are weighted:
* **Trace Bit 1 (Ratio Toggle):** Activated if instruction matching ratio exceeds 55% of the block size `[src/Trace/Track.cpp:126]()`.
* **Trace Bit 2 (Loop Toggle):** Activated if `bbl.loop` is true `[src/Trace/Track.cpp:127]()`, scaling word frequencies by iteration counts `[src/Trace/Track.cpp:134-136]()`.
* **Trace Bit 4 (Entropy Toggle):** Activated if entropy score variance is non-zero `[src/Trace/Track.cpp:128]()`, scaling word frequencies by the entropy score `[src/Trace/Track.cpp:138-140]()`.

Sources: `[src/Trace/Track.cpp:95-147], [src/Trace/Track.hpp:25]()`

---

## 4. Shannon Entropy Tracking (`trackENT`)

Memory entropy fluctuations are analyzed via `Track::trackENT(vector<pair<string, double>> mem)` [src/Trace/Track.cpp:65-93](). This function evaluates sequence changes in Shannon entropy values associated with memory write operations across registers or memory locations.

```cpp
int Track::trackENT(vector<pair<string, double> > mem)
{
	map<string, long> score;
	map<string, double> last_ent;

	for (const auto& ent : mem) 
	{
		if (ent.first=="") continue;
		if (score.find(ent.first) == score.end()) {
			score[ent.first]=0;
			last_ent[ent.first]=ent.second;
		}
		else {
			if (ent.second>last_ent[ent.first]) score[ent.first]+=1;
			else score[ent.first]-=1;
			last_ent[ent.first] = ent.second;
		}
	}
    // ...
```
*Code snippet reference: `[src/Trace/Track.cpp:65-82]()`*

The resulting aggregate score is written out to the entropy log file (`EntFile`) and returned for feature weight calculation `[src/Trace/Track.cpp:90-92]()`.

Sources: `[src/Trace/Track.cpp:65-93]()`

---

## 5. Data Flow and Feature Encoding Pipeline

The complete pipeline transforms raw DBI trace logs into distribution files formatted with label and feature matrices.

```mermaid
graph LR
    TraceFiles["Trace Files\n(tmp/trace-file.bin)"] --> TrackBBL["Track::trackBBL()\n[src/Trace/Track.cpp:169-219]()"]
    TrackBBL --> BlockMap["BLOCK Map\n[src/Trace/Track.hpp:9-17]()"]
    BlockMap --> CreateWord["Track::createWord()\n[src/Trace/Track.cpp:95-147]()"]
    CreateWord --> SentenceVec["sentence vector\n[src/Trace/Track.hpp:25]()"]
    SentenceVec --> BuildFeature["buildFeature()\n(Feature Encoding)"]
    BuildFeature --> DistFile["Distribution File\n(label;feature matrix)"]

    subgraph "Execution Trace Space"
        TraceFiles
        TrackBBL
    end

    subgraph "Feature Construction Space"
        BlockMap
        CreateWord
        SentenceVec
        BuildFeature
        DistFile
    end
```

Sources: `[src/Trace/Track.cpp:169-235](), [src/Trace/Track.hpp:25-50]()`

---

# Page: Pintool Build System

# Pintool Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Trace/makefile](src/Trace/makefile)
- [src/Trace/makefile.rules](src/Trace/makefile.rules)
- [src/setup.py](src/setup.py)

</details>



## Purpose and Scope
This page details the Pintool Build System for CryptoKnight. It covers how the build script (`src/setup.py`) fetches and deploys the Intel Pin dynamic binary instrumentation framework, how source files from `src/Trace` are mirrored into the Pin directory structure, and how the compilation rules defined in `src/Trace/makefile` and `src/Trace/makefile.rules` compile the instrumentation library (`CryptoTrace.so`).

Sources: `src/setup.py:1-22](), [src/Trace/makefile:1-16](), [src/Trace/makefile.rules:1-22]()

---

## 1. Environment Provisioning and Source Integration (`src/setup.py`)

The build system is bootstrapped via `src/setup.py`, which handles dependencies, downloads the Intel Pin framework, and compiles the custom pintool.

### Pin Framework Acquisition
The `install_pin()` function checks whether the Pin framework is present in the `pin_tool/` directory relative to the script location [src/setup.py:12-22](). If missing, it downloads the Intel Pin 3.4 tarball from the official repository URL defined in `URL` [src/setup.py:10-33](). 

```python
URL = 'https://software.intel.com/sites/landingpage/pintool/downloads/pin-3.4-97438-gf90d1f746-gcc-linux.tar.gz'
```

Once downloaded, the archive is extracted using `tarfile.open()`, stripped of its top-level directory prefix using `os.path.commonprefix()`, and renamed to `pin_tool/` [src/setup.py:35-40]().

### Source File Synchronization and Compilation
After ensuring the Pin root directory exists, `install_pin()` populates the target tool directory (`pin_tool/source/tools/CryptoKnight/`) with the instrumentation sources [src/setup.py:41-48]().
1. It clears any existing contents in `pin_tool/source/tools/CryptoKnight/` using `shutil.rmtree()` [src/setup.py:44-46]().
2. It iterates through all files in `src/Trace/` (`SRC`) and copies them to the destination directory [src/setup.py:47-48]().
3. It triggers the compilation by executing `make all` inside the target tool directory [src/setup.py:49]().

```mermaid
graph TD
    A["setup()"] --> B["install_pin()"]
    B --> C["exists(PIN)"]
    C -- "False" --> D["urllib.urlretrieve(URL)"]
    D --> E["tarfile.extractall()"]
    E --> F["os.rename(sub_name, PIN)"]
    C -- "True" --> G["shutil.rmtree(PIN/TOOL)"]
    F --> G
    G --> H["os.mkdir(PIN/TOOL)"]
    H --> I["shutil.copyfile(SRC, PIN/TOOL)"]
    I --> J["os.system('cd PIN/TOOL; make all')"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Setup and build workflow executed by `src/setup.py`.*

Sources: `src/setup.py:10-73]()

---

## 2. Makefile Architecture (`src/Trace/makefile` & `makefile.rules`)

The build configuration leverages Intel Pin's standard makefile infrastructure while introducing custom compilation targets for CryptoKnight.

### Top-Level Makefile (`src/Trace/makefile`)
The wrapper `makefile` located in `src/Trace/` delegates build logic to the Pin kit configuration engine [src/Trace/makefile:1-16](). It checks for the `PIN_ROOT` environment variable to locate the Pin kit root, defaulting to a relative path (`../Config`) if unspecified [src/Trace/makefile:8-12](). It then includes Pin's standard configuration and rule files:
* `$(CONFIG_ROOT)/makefile.config` [src/Trace/makefile:13]()
* `makefile.rules` (local rules) [src/Trace/makefile:14]()
* `$(TOOLS_ROOT)/Config/makefile.default.rules` [src/Trace/makefile:15]()

### Rule Definitions (`src/Trace/makefile.rules`)
The `makefile.rules` file defines tool-specific build parameters and target recipes [src/Trace/makefile.rules:1-22](). 

* **Tool Root & Flags**: The tool is defined under `TOOL_ROOTS := CryptoTrace`. C++14 is enforced (`CXX += -std=c++14`), with non-optimized debugging flags enabled (`TOOL_CXXFLAGS_NOOPT=1`, `DEBUG = 1`) [src/Trace/makefile.rules:7-10]().
* **Object Compilation**:
  * `Trace.cpp` is compiled into `$(OBJDIR)Trace$(OBJ_SUFFIX)` [src/Trace/makefile.rules:13-14]().
  * `Track.cpp` and its header `Track.hpp` are compiled into `$(OBJDIR)Track$(OBJ_SUFFIX)` [src/Trace/makefile.rules:17-18]().
* **Shared Object Linking**: The final dynamic library (`CryptoTrace.so`) is linked via `$(LINKER)` combining the intermediate object files [src/Trace/makefile.rules:20-22]().

```mermaid
graph TD
    subgraph "SourceFiles"
        A["Trace.cpp"]
        B["Track.cpp"]
        C["Track.hpp"]
    end

    subgraph "MakefileRules"
        D["makefile.rules"]
        E["makefile"]
    end

    subgraph "CompilationOutputs"
        F["Trace.o"]
        G["Track.o"]
        H["CryptoTrace.so"]
    end

    A --> D
    B --> D
    C --> D
    E --> D
    D --> F
    D --> G
    F --> H
    G --> H
    C --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Compilation dependency graph defined in `makefile.rules`.*

Sources: `src/Trace/makefile:1-16](), [src/Trace/makefile.rules:1-22]()

---

# Page: Deep Learning Model

# Deep Learning Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Model/dcnn.py](src/Model/dcnn.py)
- [src/Model/plot.py](src/Model/plot.py)

</details>



## Purpose and Scope

The deep learning subsystem of CryptoKnight employs a PyTorch-based Dynamic Convolutional Neural Network (DCNN) [src/Model/dcnn.py:168-173]() designed to process and classify variable-length execution traces gathered from compiled cryptographic primitives. This parent page provides a high-level architectural overview of the model, its training and evaluation pipelines, and its plotting mechanisms. 

For granular technical specifications, consult the child pages:
- [DCNN Architecture and Features](#4.1)
- [Training, Tuning, Prediction and Evaluation](#4.2)
- [Metrics Plotting and Model Artifacts](#4.3)

### Subsystem Mapping: Natural Language to Code Entity Space

The following diagram bridges high-level architectural concepts with their concrete implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Dataset Loader"]
        NC2["Dynamic Convolutional Network"]
        NC3["Pooling and Folding Operations"]
        NC4["Metrics Tracker"]
    end
    
    subgraph "Code Entity Space"
        NC1 --> CE1["Features class in src/Model/dcnn.py"]
        NC2 --> CE2["Net class in src/Model/dcnn.py"]
        NC3 --> CE3["k_max_pool & fold functions in src/Model/dcnn.py"]
        NC4 --> CE4["Plot class in src/Model/plot.py"]
    end
```
Sources: [src/Model/dcnn.py:61-166](), [src/Model/dcnn.py:168-191](), [src/Model/plot.py:5-48]()

---

## 4.1 DCNN Architecture and Features

The neural network is inspired by research on Dynamic Convolutional Neural Networks for semantic sentence classification [src/Model/dcnn.py:168-173](). It ingests structured feature distributions via the `Features` class [src/Model/dcnn.py:61-92](), parses custom execution samples using `buildCustomSample` [src/Model/dcnn.py:95-106](), and processes feature matrices through specialized structural transformations including `k_max_pool` [src/Model/dcnn.py:116-137] and `fold` [src/Model/dcnn.py:139-166]. The core architecture is governed by network hyperparameters `hyperparams` [src/Model/dcnn.py:28-28] and mapped against primitive labels loaded from configuration paths [src/Model/dcnn.py:16-18], [src/Model/dcnn.py:50-55].

For detailed information on layer configurations, dataset loaders, tensor dimensions, and pooling behavior, see [DCNN Architecture and Features](#4.1).

Sources: [src/Model/dcnn.py:16-55](), [src/Model/dcnn.py:61-191]()

---

## 4.2 Training, Tuning, Prediction and Evaluation

Execution of the machine learning lifecycle is coordinated through `src/Model/dcnn.py` via an argument parser supporting flags such as `--train`, `--test`, `--tune`, `--epochs`, `--predict`, `--evaluate`, `--no-cuda`, and `--seed` [src/Model/dcnn.py:30-46]. High-level orchestrators (`crypto.py` and `knight.py`) invoke these execution routines to train models on generated trace distributions, tune hyperparameters, generate single-sample predictions, and evaluate performance using confusion matrices.

For details on command-line flags, execution flows, checkpointing, and evaluation logic, see [Training, Tuning, Prediction and Evaluation](#4.2).

Sources: [src/Model/dcnn.py:30-48]()

---

## 4.3 Metrics Plotting and Model Artifacts

Model training progress is monitored and visualized using the `Plot` class defined in `src/Model/plot.py` [src/Model/plot.py:5-48]. It instantiates figures for loss and accuracy curves [src/Model/dcnn.py:56-58], tracks data points across training epochs [src/Model/plot.py:30-32], and serializes raw metric data points to output files under `src/Model/data` [src/Model/plot.py:38-45].

For further details regarding matplotlib curve generation, figure management, and model output artifacts, see [Metrics Plotting and Model Artifacts](#4.3).

Sources: [src/Model/dcnn.py:56-58](), [src/Model/plot.py:5-48]()

---

### Pipeline Execution Flow

```mermaid
graph TD
    CLI["dcnn.py CLI Parser"] -->|"--train / --test"| Dataset["Features class"]
    Dataset -->|"(x_plane, y_onehot)"| Forward["Net Module Forward Pass"]
    Forward -->|Width / Channel transforms| Pooling["k_max_pool & fold"]
    Forward -->|Epoch metrics| Plotter["Plot class in src/Model/plot.py"]
    Plotter -->|Loss & Accuracy coords| Artifacts["src/Model/data outputs"]
```
Sources: [src/Model/dcnn.py:30-92](), [src/Model/dcnn.py:116-191](), [src/Model/plot.py:30-45]()

---

# Page: DCNN Architecture and Features

# DCNN Architecture and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Model/dcnn.py](src/Model/dcnn.py)

</details>



## Purpose and Scope
This page details the implementation of the PyTorch-based Dynamic Convolutional Neural Network (DCNN) architecture used within CryptoKnight to classify compiled cryptographic primitives based on dynamic binary instrumentation traces. It covers global hyperparameter configurations, dataset loaders (`Features`), custom sample construction (`buildCustomSample`), dynamic architectural operations (`k_max_pool` and `fold`), the `Net` module definition, and configuration mappings linking numeric class labels to primitive descriptions.

Sources: `[src/Model/dcnn.py:1-191]()`

---

## Configuration and Mapping (Primitives and Labels)
The DCNN subsystem reads configuration files from the `data/config` directory to map runtime numeric classifications back to human-readable cryptographic primitive names and descriptions. 

Primitives are loaded from the pool configuration file into a Python dictionary, while class identifiers are loaded sequentially into a list.

```python
primitives = {}
with open(POOL, 'rb') as samples:
	cores = csv.reader(samples)
	for core in cores:
		primitives[core[0]] = core[2]
```
*Source mapping implementation:* `[src/Model/dcnn.py:21-26]()`

Similarly, class indices are mapped from `data/config/labels`:
```python
classes = []
with open(LABELS, 'rb') as pool:
	reader = csv.reader(pool)
	for row in reader:
		classes.append(row)
```
*Class loading implementation:* `[src/Model/dcnn.py:50-55]()`

Sources: `[src/Model/dcnn.py:21-55]()`

---

## Dataset Loader and Custom Sample Construction

### The `Features` Dataset Class
Because traced binaries yield variable-length execution traces, standard PyTorch batching cannot be applied directly without padding. The `Features` class parses distribution files where each line consists of a label separated by a semicolon from a feature matrix encoded as colon-separated words and comma-separated embeddings.

```
Label ; EmbeddingWord1 : EmbeddingWord2 : ...
```

The class parses these structures, shuffles them across training/testing epochs, and yields individual sample tensors via the `next()` method.

```python
class Features():
	def __init__(self, data_set):
		self.features = []
		self.labels = []
		self.m = 0
		with open(data_set) as f:
			for line in f:
				matrix = []
				sentence = line.split(";")
				self.labels.append(int(sentence[0]))
				words = sentence[1].split(":")
				for word in words:
					embeddings = word.split(",")
					matrix.append([ int(i) for i in embeddings])
				self.features.append(matrix)
		z = zip(self.features, self.labels)
		random.shuffle(z)
		self.features, self.labels = zip(*z)
		self.length = len(self.features)

	def next(self):
		x_plane = torch.Tensor([[self.features[self.m]]])
		y_onehot = torch.LongTensor([self.labels[self.m]])
		if self.m == (self.size()-1):
			self.m = 0
		else:
			self.m += 1
		return (x_plane, y_onehot)

	def size(self):
		return self.length
```
*Dataset loader implementation:* `[src/Model/dcnn.py:61-92]()`

### Custom Sample Construction (`buildCustomSample`)
When performing single-sample prediction or evaluation outside of bulk distribution files, `buildCustomSample()` parses a raw trace file and converts it into a single PyTorch tensor suitable for model inference.

```python
def buildCustomSample(sample):
	features = []
	with open(sample) as f:
		for line in f:
			vector = []
			sentence = line.split(";")
			words = sentence[0].split(":")
			for word in words:
				embeddings = word.split(",")
				vector.append([ int(i) for i in embeddings])
			features.append(vector)
	return torch.Tensor([[features[0]]])
```
*Custom sample builder implementation:* `[src/Model/dcnn.py:95-107]()`

### Data Loading Architecture
```mermaid
graph TD
    A["data/dist/"] --> B["Features.__init__"]
    B --> C["Features.next"]
    D["RawTraceFile"] --> E["buildCustomSample"]
    C --> F["TensorBatch"]
    E --> F
```
Sources: `[src/Model/dcnn.py:61-107]()`

---

## Dynamic Operations: `k_max_pool` and `fold`

Following Kalchbrenner et al.'s Dynamic Convolutional Neural Network design, variable-length outputs from convolutional layers are resized to fixed dimensions using dynamic pooling (`k_max_pool`) and subsampling (`fold`).

### `k_max_pool`
The `k_max_pool` function selects the top-$k$ highest activations across each row of the feature map, preserving the most salient feature indicators regardless of sequence length.

```python
def k_max_pool(x, k):
	vectors = len(x)
	if args.cuda: a = torch.cuda.FloatTensor()
	else: a = torch.Tensor()
	for m in range(0, vectors):
		if args.cuda: b = torch.cuda.FloatTensor()
		else: b = torch.Tensor()
		channels = len(x[m])
		for n in range(0, channels):
			if args.cuda: c = torch.cuda.FloatTensor()
			else: c = torch.Tensor()
			rows = len(x[m][n][0])
			cols = len(x[m][n])
			for o in range(0, rows):
				if args.cuda: row = torch.cuda.LongTensor([o])
				else: row = torch.LongTensor([o])
				r = torch.index_select(x.data, 3, row)
				y = torch.topk(r, k, 2, sorted=False)
				c = torch.cat((c, y[0]), 3)
			b = torch.cat((b, c), 2)
		a = torch.cat((a, b), 1)
	return createVar(c)
```
*Dynamic pooling implementation:* `[src/Model/dcnn.py:116-137]()`

### `fold`
The `fold` operation performs element-wise addition on adjacent pairs of rows (reducing dimension $d$ by half, i.e., $d/2$) to reduce resolution across successive layers of the network.

```python
def fold(x):
	vectors = len(x)
	if args.cuda: a = torch.cuda.FloatTensor()
	else: a = torch.Tensor()
	for m in range(0, vectors):
		if args.cuda: b = torch.cuda.FloatTensor()
		else: b = torch.Tensor()
		channels = len(x[m])
		for n in range(0, channels):
			if args.cuda: c = torch.cuda.FloatTensor()
			else: c = torch.Tensor()
			rows = len(x[m][n][0])
			cols = len(x[m][n])
			for o in range(0, rows, 2):
				if args.cuda:
					row1 = torch.cuda.LongTensor([o])
					row2 = torch.cuda.LongTensor([o+1])
				else:
					row1 = torch.LongTensor([o])
					row2 = torch.LongTensor([o+1])
				r1 = torch.index_select(x.data, 3, row1)
				r2 = torch.index_select(x.data, 3, row2)
				d = torch.add(r1, r2)
				c = torch.cat((c, d), 3)
			b = torch.cat((b, c), 2)
		a = torch.cat((a, b), 1)
	return createVar(a)
```
*Matrix folding implementation:* `[src/Model/dcnn.py:139-166]()`

Sources: `[src/Model/dcnn.py:116-166]()`

---

## The `Net` Module Architecture

### Hyperparameters
The global `hyperparams` list defines the structural parameters of the DCNN:
```python
hyperparams = [16, 20, [99, 9, 358], [1, 2, 5], 800, 200]
```
1. Embedding dimension ($d$): `16` `[src/Model/dcnn.py:28]()`
2. Total convolutional layers ($L$): `20` `[src/Model/dcnn.py:28]()`
3. Filter widths ($m$): `[99, 9, 358]` `[src/Model/dcnn.py:28]()`
4. Channel counts ($c$): `[1, 2, 5]` `[src/Model/dcnn.py:28]()`
5. Topmost convolutional layer pool size ($k_{top}$): `800` `[src/Model/dcnn.py:28]()`
6. Fully-connected layer size ($fc2$): `200` `[src/Model/dcnn.py:28]()`

### Network Class Definition
The `Net` module inherits from `nn.Module` and instantiates a sequence of 2D convolutions conforming to the parameter specifications.

```python
class Net(nn.Module):
	def __init__(self):
		self.d = hyperparams[0]
		self.L = hyperparams[1]
		self.m = hyperparams[2]
		self.c = hyperparams[3]
		self.k_top = hyperparams[4]
		self.fc1 = self.k_top*2
		self.fc2 = hyperparams[5]

		super(Net, self).__init__()
		self.conv0 	= nn.Conv2d(self.c[0], self.c[1], kernel_size=(self.m[0],1), stride=(1,1), padding=(self.m[0]-1,0), bias=True)
		self.conv1 	= nn.Conv2d(self.c[1], self.c[1], kernel_size=(self.m[1],1), stride=(1,1), padding=(self.m[1]-1,0), bias=True)
		# ... (conv2 through conv6 defined similarly)
```
*Net module initialization:* `[src/Model/dcnn.py:168-191]()`

### DCNN Execution Flow
```mermaid
graph TD
    InputTensor["Features.next()"] --> ConvLayer["Net.conv0"]
    ConvLayer --> DynamicPool["k_max_pool"]
    DynamicPool --> Folding["fold"]
    Folding --> FullyConnected["Net FullyConnected Layers"]
    FullyConnected --> SoftmaxOutput["Classification Output"]
```
Sources: `[src/Model/dcnn.py:28]`, `[src/Model/dcnn.py:116-191]()`

---

# Page: Training, Tuning, Prediction and Evaluation

# Training, Tuning, Prediction and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.py](crypto.py)
- [knight.py](knight.py)
- [src/Model/dcnn.py](src/Model/dcnn.py)

</details>



## Purpose and Scope
This page details the execution mechanics, command-line interface arguments, and orchestration pathways for training, tuning, predicting, and evaluating the Dynamic Convolutional Neural Network (DCNN) implemented in `src/Model/dcnn.py`. It explains how top-level controllers `crypto.py` and `knight.py` interface with the model, how distribution datasets are ingested via the `Features` class, and how inference samples are converted into tensors.

Sources: `[crypto.py:1-189]`, `[knight.py:1-133]`, `[src/Model/dcnn.py:1-191]()`

---

## 1. Command-Line Interface of `src/Model/dcnn.py`

The core entry point for model execution is `src/Model/dcnn.py`, which exposes several command-line arguments configured via `argparse` `[src/Model/dcnn.py:30-47]()`:

*   `--predict <sample>`: Specifies a single traced variant file to classify against trained weights `[src/Model/dcnn.py:31-32]()`.
*   `--evaluate <set>`: Specifies a distribution set path used to generate a confusion matrix and assess accuracy `[src/Model/dcnn.py:33-34]()`.
*   `--train <set>`: Defines the file path for the training distribution dataset `[src/Model/dcnn.py:35-36]()`.
*   `--test <set>`: Defines the file path for the testing distribution dataset `[src/Model/dcnn.py:37-38]()`.
*   `--tune [N]`: Triggers model tuning for `N` epochs (defaulting to 10 if flag is present without a value) `[src/Model/dcnn.py:39-40]()`.
*   `--epochs <N>`: Sets the total number of training epochs (default: 200) `[src/Model/dcnn.py:41-42]()`.
*   `--no-cuda`: Disables GPU acceleration, forcing CPU execution `[src/Model/dcnn.py:43-44]()`.
*   `--seed <S>`: Sets the pseudo-random number generator seed (default: 1) `[src/Model/dcnn.py:45-46]()`.

CUDA availability is automatically evaluated based on PyTorch configuration and the presence of `--no-cuda` `[src/Model/dcnn.py:48]()`.

Sources: `[src/Model/dcnn.py:30-48]()`

---

## 2. Orchestration via `crypto.py` and `knight.py`

High-level runner scripts invoke `dcnn.py` as a child process depending on the user's intent.

### Training and Tuning via `crypto.py`
The `train_model()` function inside `crypto.py` constructs shell commands targeting `src/Model/dcnn.py`. If tuning is not requested, it runs standard training with the training and testing sets; otherwise, it passes the `--tune` flag with the epoch count `[crypto.py:77-89]()`.

```python
def train_model(sets, tune):
	try:
		train = os.path.join(DIST, sets[0][0])
		test = os.path.join(DIST, sets[1][0])
		if not tune:
			print("\n[+] Training...")
			os.system("cd src/Model/; python dcnn.py --train " + train + " --test " + test)
		else:
			print("\n[+] Tuning...")
			os.system("cd src/Model/; python dcnn.py --train " + train + " --test " + test + " --tune " + str(tune))
	except IndexError:
		print("[!] Training requires a distribution.")
```
*Snippet: `crypto.py:77-89`*

### Evaluation and Prediction via `knight.py`
`knight.py` handles interactive assessment. When invoked with `--evaluate`, it executes `dcnn.py` directly with the specified distribution set `[knight.py:56-61]()`. When invoked with `--predict`, it traces a custom binary into `data/sample` and executes `dcnn.py --predict data/sample` `[knight.py:124-126]()`.

```mermaid
graph TD
    A["crypto.py"] -->|"train_model()"| B["src/Model/dcnn.py --train/--test/--tune"]
    C["knight.py"] -->|"--evaluate"| D["src/Model/dcnn.py --evaluate"]
    C -->|"--predict"| E["data/sample"]
    E --> F["src/Model/dcnn.py --predict"]
```
*Diagram 1: Control Flow Bridge between Runner Scripts and DCNN CLI*

Sources: `[crypto.py:77-89]`, `[knight.py:56-61]`, `[knight.py:124-126]`, `[src/Model/dcnn.py:30-48]()`

---

## 3. Dataset Ingestion and Tensor Preparation

Because cryptographic trace samples vary in length, batching conventional uniform tensors is non-trivial. Data is structured and loaded using custom helper classes.

### The `Features` Class
The `Features` class parses distribution files where each line consists of an integer label, a semicolon separator, and a colon/comma-delimited feature embedding matrix `[src/Model/dcnn.py:61-75]()`. Loaded samples are randomly shuffled using Python's `random.shuffle()` `[src/Model/dcnn.py:76-78]`. Because of variable sequence lengths, samples are iterated individually via the `next()` method rather than standard batched DataLoaders `[src/Model/dcnn.py:81-89]()`.

### Custom Sample Construction
For single-binary predictions (`--predict`), `buildCustomSample()` reads a raw trace file, parses its embedding layout, and wraps it into a PyTorch `Tensor` `[src/Model/dcnn.py:95-106]()`. `createVar()` subsequently wraps tensors into auto-grad `Variable` objects, targeting GPU memory if CUDA is enabled `[src/Model/dcnn.py:109-114]()`.

```mermaid
graph TD
    subCode["Code Entity Space"]
    subCode --> FClass["Features Class src/Model/dcnn.py:61"]
    subCode --> BCS["buildCustomSample src/Model/dcnn.py:95"]
    subCode --> CV["createVar src/Model/dcnn.py:109"]
    
    FClass -->|"Parses distribution file"| Parse["Extract label & feature embeddings"]
    Parse --> Shuf["random.shuffle()"]
    Shuf --> NextFn["next() Tensor yield"]

    BCS -->|"Reads single sample file"| ParseSample["Parse feature vector"]
    ParseSample --> TensorBuild["torch.Tensor()"]
    TensorBuild --> CV
```
*Diagram 2: Dataset Loading and Tensor Construction Pipeline*

Sources: `[src/Model/dcnn.py:61-114]()`

---

## Summary of Key Functions and Classes

| Entity Name | Type | File Path & Line Range | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| `Features` | Python Class | `[src/Model/dcnn.py:61-93]()` | Parses distribution datasets, handles shuffling, and yields individual data planes. |
| `buildCustomSample` | Python Function | `[src/Model/dcnn.py:95-106]()` | Constructs evaluation tensors from single trace sample files. |
| `createVar` | Python Function | `[src/Model/dcnn.py:109-114]()` | Wraps tensors into PyTorch `Variable` instances with optional CUDA mapping. |
| `k_max_pool` | Python Function | `[src/Model/dcnn.py:116-137]()` | Extracts top-$k$ activations across rows for dynamic convolution layers. |
| `fold` | Python Function | `[src/Model/dcnn.py:139-166]()` | Collapses adjacent embedding dimensions by pairwise addition. |
| `Net` | PyTorch Module | `[src/Model/dcnn.py:168-191]()` | Core DCNN architecture containing convolutional layers and fully connected classifiers. |

Sources: `[src/Model/dcnn.py:61-191]()`

---

# Page: Metrics Plotting and Model Artifacts

# Metrics Plotting and Model Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Model/data/accuracy](src/Model/data/accuracy)
- [src/Model/data/conv.data](src/Model/data/conv.data)
- [src/Model/data/loss](src/Model/data/loss)
- [src/Model/plot.py](src/Model/plot.py)
- [src/Model/plot.pyc](src/Model/plot.pyc)

</details>



## Purpose and Scope
This page details the implementation of the metrics visualization and logging infrastructure within CryptoKnight, focusing on the `Plot` class in `src/Model/plot.py` and the persistent model artifacts stored under `src/Model/data/`. These components handle tracking, serializing, and visualizing network loss and accuracy metrics across training epochs, as well as preserving model weights (`conv.data`).

---

## 1. The `Plot` Class Implementation (`src/Model/plot.py`)

The `Plot` class provides an object-oriented wrapper around `matplotlib.pyplot` and `numpy` to handle figure generation, point accumulation, drawing, and raw data serialization to disk [src/Model/plot.py:1-48]().

### State Management and Class Attributes
The `Plot` class manages multiple figures and datasets using class-level lists:
- `number_of_figures`: Integer tracking total initialized figures [src/Model/plot.py:6]().
- `figures`: List of figure identifiers [src/Model/plot.py:7]().
- `figure_names`: List of logical names associated with each figure [src/Model/plot.py:8]().
- `axis`: List of matplotlib axis objects [src/Model/plot.py:9]().
- `x` and `y`: Nested lists storing data coordinates for each figure [src/Model/plot.py:10-11]().

### Core Methods
- `create(title, x_label, y_label, name)`: Initializes a new matplotlib figure, sets titles and labels, and registers empty coordinate vectors `new_x` and `new_y` [src/Model/plot.py:13-28]().
- `add_points(x, y, name)`: Appends coordinate values `x` and `y` to the dataset matching the specified logical `name` [src/Model/plot.py:30-32]().
- `draw(label, name)`: Invokes `plt.plot()` for the specified figure name using the accumulated coordinate arrays [src/Model/plot.py:34-36]().
- `points(label, name)`: Serializes the registered coordinates to disk in the `data/` directory using `(x,y)` text tuples [src/Model/plot.py:38-45]().
- `show()`: Renders all active figures using `plt.show()` [src/Model/plot.py:47-48]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        Initialization["Figure Initialization"] -->|"Calls Plot.create()"| CreateMethod["src/Model/plot.py:13-28"]
        DataRecording["Record Epoch Metrics"] -->|"Calls Plot.add_points()"| AddMethod["src/Model/plot.py:30-32"]
        DiskPersistence["Serialize to Disk"] -->|"Calls Plot.points()"| PointsMethod["src/Model/plot.py:38-45"]
        InteractiveDisplay["Render GUI Window"] -->|"Calls Plot.show()"| ShowMethod["src/Model/plot.py:47-48"]
    end
```

Sources: `src/Model/plot.py:1-48()`

---

## 2. Model Artifacts and Data Persistence (`src/Model/data/`)

CryptoKnight persists training progress and neural network parameters in the `src/Model/data/` directory. These files allow verification, resumption, and evaluation without retraining the DCNN.

### Accuracy and Loss Serialization Format
The `Plot.points()` function writes raw metric tuples directly to `src/Model/data/accuracy` and `src/Model/data/loss`. Each file contains contiguous coordinate pairs `(epoch, value)` representing training progression over iterations [src/Model/data/accuracy:1-1](), [src/Model/data/loss:1-1]().

```
(0,0.0)(1,65.3846153846)(2,80.7692307692)...(200,96.1538461538)
```

```
(0,6.91735877135)(1,0.860787857801)...(200,0.358808936217)
```

### Model Weights (`src/Model/data/conv.data`)
The `conv.data` file stores serialized PyTorch tensor dictionaries (`state_dict`) containing weights and biases for all convolutional layers (`conv0` through `conv19`), pre-activation layers (`prelu1`, `prelu2`), and fully-connected projection layers (`fc`) [src/Model/data/conv.data:5-20](). It utilizes Python's pickling mechanism to store tensor storage locations (e.g., `cuda:0` or CPU storage) and tensor dimensions [src/Model/data/conv.data:7-9]().

```mermaid
graph LR
    subgraph "Natural Language Space to Code Entity Space"
        AccuracyTracking["Accuracy Curve Log"] -->|"Serialized via Plot.points()"| AccFile["src/Model/data/accuracy"]
        LossTracking["Loss Curve Log"] -->|"Serialized via Plot.points()"| LossFile["src/Model/data/loss"]
        ModelWeights["DCNN Weights and Biases"] -->|"Pickled PyTorch state_dict"| ConvDataFile["src/Model/data/conv.data"]
    end
```

Sources: `src/Model/plot.py:38-45()`, `src/Model/data/accuracy:1-1()`, `src/Model/data/loss:1-1()`, `src/Model/data/conv.data:1-22()`

---

# Page: Datasets and Experimental Results

# Datasets and Experimental Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/dist/testing](data/dist/testing)
- [data/dist/training](data/dist/training)

</details>



The `data/` directory in CryptoKnight serves as the centralized repository for generated cryptographic samples, extracted dynamic binary instrumentation features, dataset scale splits, and empirical evaluation artifacts. This subsystem manages the transition from raw binary execution traces into structured feature vectors used by the Deep Convolutional Neural Network (DCNN).

For an overview of how these datasets are produced and evaluated, refer to the following child pages:
- For distribution file structures and dataset scales, see [Distribution Files and Scales](#5.1).
- For experimental ablation variants and training metrics, see [Ablation Experiments (data/dist/main)](#5.2).

---

## 5.1 Distribution Files and Scales

The distribution files within the `data/` directory store flattened feature vectors emitted by the dynamic binary instrumentation pintool. Each line in a distribution file represents a single compiled cryptographic sample, formatted as a classification label followed by a semicolon and a colon-delimited feature matrix (`label;feature_matrix`). The dataset uses a standard split (such as a 75/25 training-to-testing ratio) to evaluate model generalization. 

Additionally, CryptoKnight organizes datasets across multiple scaling tiers—specifically directories `1`, `3`, `10`, `50`, and `100`—to test model robustness under varying sample densities and class distributions. These scale directories isolate experimental runs and determine how data volume affects classification convergence.

For full technical details, formatting specifications, and scale directory structures, see [Distribution Files and Scales](#5.1).

```mermaid
graph TD
    A["RootDataDirectory"] --> B["TrainingDistributionFile"]
    A --> C["TestingDistributionFile"]
    A --> D["ScaleDirectory1"]
    A --> E["ScaleDirectory10"]
    
    B --> F["FeatureMatrixFormat"]
    C --> F
    F --> G["LabelAndColonDelimitedVectors"]

    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style C fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
    style E fill:#none,stroke:#000,stroke-width:2px
    style F fill:#none,stroke:#000,stroke-width:2px
    style G fill:#none,stroke:#000,stroke-width:2px
```

*Figure 1: Natural Language to Code Entity Mapping for Distribution Scales.*

Sources: `data/dist/training()`, `data/dist/testing()`

---

## 5.2 Ablation Experiments (data/dist/main)

To measure the contribution of individual feature extraction mechanisms, CryptoKnight maintains specialized ablation directories under `data/dist/main`. These experiments evaluate the performance impact of disabling specific instrumentation features, resulting in three primary experimental variants:
1. `normal`: The baseline configuration including all basic block, loop, and entropy features.
2. `no_ent`: A variant where Shannon entropy calculations are disabled during dynamic instrumentation.
3. `no_loops`: A variant with basic-block loop tracking disabled.

Each experiment variant records detailed evaluation artifacts including convergence logs (`conv.data`), loss trajectories (`loss`), and accuracy benchmarks (`accuracy`). Additional datasets such as `data/dist/10/data` provide fine-grained intermediate states for validation.

For comprehensive documentation on ablation variants, metric schemas, and specific performance outcomes, see [Ablation Experiments (data/dist/main)](#5.2).

```mermaid
graph TD
    Root["AblationRoot(data/dist/main)"] --> Normal["VariantNormal"]
    Root --> NoEnt["VariantNoEnt"]
    Root --> NoLoops["VariantNoLoops"]
    
    Normal --> MetricsN["AccuracyLossConvData"]
    NoEnt --> MetricsNE["AccuracyLossConvData"]
    NoLoops --> MetricsNL["AccuracyLossConvData"]

    style Root fill:#none,stroke:#000,stroke-width:2px
    style Normal fill:#none,stroke:#000,stroke-width:2px
    style NoEnt fill:#none,stroke:#000,stroke-width:2px
    style NoLoops fill:#none,stroke:#000,stroke-width:2px
    style MetricsN fill:#none,stroke:#000,stroke-width:2px
    style MetricsNE fill:#none,stroke:#000,stroke-width:2px
    style MetricsNL fill:#none,stroke:#000,stroke-width:2px
```

*Figure 2: Natural Language to Code Entity Mapping for Ablation Experiments.*

Sources: `.gitignore()`, `data/dist/training()`

---

# Page: Distribution Files and Scales

# Distribution Files and Scales

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dist/1/testing](data/dist/1/testing)
- [data/dist/1/training](data/dist/1/training)
- [data/dist/10/testing](data/dist/10/testing)
- [data/dist/10/training](data/dist/10/training)
- [data/dist/100/testing](data/dist/100/testing)
- [data/dist/100/training](data/dist/100/training)
- [data/dist/3/testing](data/dist/3/testing)
- [data/dist/3/training](data/dist/3/training)
- [data/dist/50/testing](data/dist/50/testing)
- [data/dist/50/training](data/dist/50/training)
- [data/dist/testing](data/dist/testing)
- [data/dist/training](data/dist/training)

</details>



## Purpose and Scope

The `data/dist/` subsystem stores serialized feature datasets generated from compiled cryptographic binaries. These distribution files provide the direct input data structures consumed by the Deep Convolutional Neural Network (DCNN) training and evaluation pipelines. This page details the file layout, record formatting (`label;feature matrix`), the 75/25 training-to-testing split methodology, and the organizational semantics of the per-scale directory tiers (`1`, `3`, `10`, `50`, `100`).

Sources: `data/dist/training:1-1]`, `data/dist/testing:1-1]()`

---

## Distribution File Format (`label;feature matrix`)

Each file within the distribution directories (e.g., `data/dist/training`, `data/dist/1/training`) consists of newline-delimited text records. Each record represents a featurized sample corresponding to a compiled binary execution trace.

The record syntax adheres strictly to a semicolon-delimited key-value structure:
$$\text{label};\text{feature\_matrix}$$

- **Label**: An integer value indicating the cryptographic primitive class index. Asymmetric primitives occupy specific initial indices as defined in the configuration schema [data/dist/training:1-1]().
- **Feature Matrix**: A sequence of basic-block feature vectors separated by colons (`:`), where individual feature dimensions within a block are comma-separated (`data/dist/training:1-1]`).

```mermaid
Title: "Distribution Record Parsing Flow"
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawBinaryExecutionTrace"] --> B["SerializedSampleRecord"]
    end
    subgraph "CodeEntitySpace"
        B --> C["data/dist/training"]
        C --> D["IntegerLabel"]
        C --> E["ColonSeparatedFeatureMatrix"]
        E --> F["CommaSeparatedFeatureDimensions"]
    end
```

Sources: `data/dist/training:1-1]`, `data/dist/1/training:1-1]()`

---

## Train/Test Split (75/25 Partitioning)

To evaluate generalization performance, the generated sample pool is partitioned into distinct training and testing files. Across all scale directories, data files follow a strict partition ratio:
- **Training Set (`training`)**: Comprises approximately 75% of the generated variant samples, used for gradient descent and weight optimization.
- **Testing Set (`testing`)**: Comprises approximately 25% of the generated variant samples, held out exclusively for model validation and confusion matrix metrics generation.

```mermaid
Title: "Dataset Partitioning Bridge"
graph LR
    subgraph "NaturalLanguageSpace"
        N1["GeneratedVariantPool"] --> N2["TrainTestSplitter"]
    end
    subgraph "CodeEntitySpace"
        N2 --> E1["data/dist/training"]
        N2 --> E2["data/dist/testing"]
        E1 --> E3["75PercentSampleMatrix"]
        E2 --> E4["25PercentSampleMatrix"]
    end
```

Sources: `data/dist/training:1-1]`, `data/dist/testing:1-1]`, `data/dist/1/training:1-1]`, `data/dist/1/testing:1-1]()`

---

## Per-Scale Directory Hierarchy (`1`, `3`, `10`, `50`, `100`)

The numerical subdirectories under `data/dist/` (`1`, `3`, `10`, `50`, `100`) isolate experiments run at varying scale factors or sample density multipliers. These scales dictate the volume of procedural variations generated per primitive template during the sample fabrication phase.

| Directory Path | Scale Factor | Primary Purpose / Characteristics |
| :--- | :--- | :--- |
| `data/dist/` (Root) | Baseline | Default dataset distribution files for primary execution runs. |
| `data/dist/1/` | 1x Multiplier | Minimal density scale used for rapid integration testing and validation. |
| `data/dist/3/` | 3x Multiplier | Expanded feature density providing broader code coverage variations. |
| `data/dist/10/` | 10x Multiplier | Intermediate scale for robust model training iterations. |
| `data/dist/50/` | 50x Multiplier | High-density scale containing extensive obfuscation permutations. |
| `data/dist/100/` | 100x Multiplier | Maximum density scale containing complete combinatorial instruction noise variations. |

```mermaid
Title: "Scale Directory Structure Mapping"
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["DatasetScale1Multiplier"]
        NL2["DatasetScale100Multiplier"]
    end
    subgraph "CodeEntitySpace"
        CE1["data/dist/1/training"]
        CE2["data/dist/1/testing"]
        CE3["data/dist/100/training"]
        CE4["data/dist/100/testing"]
    end
    NL1 --> CE1
    NL1 --> CE2
    NL2 --> CE3
    NL2 --> CE4
```

Sources: `data/dist/1/training:1-7]`, `data/dist/10/training:1-49]`, `data/dist/100/training:1-151]`, `data/dist/3/training:1-19]`, `data/dist/50/training:1-79]()`

---

# Page: Ablation Experiments (data/dist/main)

# Ablation Experiments (data/dist/main)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dist/10/data/accuracy](data/dist/10/data/accuracy)
- [data/dist/10/data/conv.data](data/dist/10/data/conv.data)
- [data/dist/10/data/loss](data/dist/10/data/loss)
- [data/dist/main/no_ent/data/accuracy](data/dist/main/no_ent/data/accuracy)
- [data/dist/main/no_ent/data/conv.data](data/dist/main/no_ent/data/conv.data)
- [data/dist/main/no_ent/data/loss](data/dist/main/no_ent/data/loss)
- [data/dist/main/no_ent/testing](data/dist/main/no_ent/testing)
- [data/dist/main/no_ent/training](data/dist/main/no_ent/training)
- [data/dist/main/no_loops/data/accuracy](data/dist/main/no_loops/data/accuracy)
- [data/dist/main/no_loops/data/conv.data](data/dist/main/no_loops/data/conv.data)
- [data/dist/main/no_loops/data/loss](data/dist/main/no_loops/data/loss)
- [data/dist/main/no_loops/testing](data/dist/main/no_loops/testing)
- [data/dist/main/no_loops/training](data/dist/main/no_loops/training)
- [data/dist/main/normal/data/accuracy](data/dist/main/normal/data/accuracy)
- [data/dist/main/normal/data/conv.data](data/dist/main/normal/data/conv.data)
- [data/dist/main/normal/data/loss](data/dist/main/normal/data/loss)
- [data/dist/main/normal/testing](data/dist/main/normal/testing)
- [data/dist/main/normal/training](data/dist/main/normal/training)

</details>



## Purpose and Scope

This page details the ablation experiments stored under `data/dist/main/` within the CryptoKnight codebase. It covers the three primary experimental configurations—`normal`, `no_ent` (no Shannon entropy features), and `no_loops` (no basic-block loop tracking)—alongside their respective training and testing datasets, accuracy logs, loss trajectories, serialized model checkpoints (`conv.data`), and scale-specific references such as `data/dist/10/data`.

---

## 1. Experimental Variants and Ablation Design (`data/dist/main`)

The `data/dist/main/` directory houses comparative evaluations designed to measure the impact of specific feature extraction components on the Deep Convolutional Neural Network's (DCNN) classification efficacy. 

The evaluation framework partitions experiments into three variants:
* **`normal`**: The baseline configuration, retaining both Shannon entropy calculations of memory writes and basic-block loop frequency tracking [data/dist/main/normal/training:1-1]().
* **`no_ent`**: An ablation variant where Shannon entropy metrics are excluded from the instrumentation feature vectors, testing the model's reliance on write-value randomness [data/dist/main/no_ent/training:1-1]().
* **`no_loops`**: An ablation variant where loop-iteration metrics are omitted from the basic-block tracking sequences, isolating the contribution of control-flow loop counts [data/dist/main/no_loops/training:1-1]().

```mermaid
graph TD
  A["data/dist/main"] --> B["normal"]
  A --> C["no_ent"]
  A --> D["no_loops"]
  B --> B1["training / testing"]
  B --> B2["data/accuracy & loss"]
  C --> C1["training / testing"]
  C --> C2["data/accuracy & loss"]
  D --> D1["training / testing"]
  D --> D2["data/accuracy & loss"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [data/dist/main/normal/training:1-1](), [data/dist/main/no_ent/training:1-1](), [data/dist/main/no_loops/training:1-1]()*

---

## 2. Dataset Layout and Feature Encoding (`training` & `testing`)

Each variant directory contains `training` and `testing` text files structured around label-prefixed feature matrices.

### Format Specifications
* **Row Structure**: Each line follows a `label;feature_vector` syntax [data/dist/main/no_ent/testing:1-1]().
* **Delimiter Encoding**: Semicolons (`;`) separate the integer class label from the multidimensional feature block. Colons (`:`) and commas (`,`) delineate basic block entries and individual feature values respectively [data/dist/main/no_ent/testing:1-1]().
* **Split Ratios**: Datasets maintain a deterministic train/test partition (typically 75/25 split of synthesized cryptographic variants).

| Variant Directory | File Path | Format Description |
| :--- | :--- | :--- |
| `normal` | `data/dist/main/normal/training`<br/>`data/dist/main/normal/testing` | Baseline feature sets including entropy and loop metrics. |
| `no_ent` | `data/dist/main/no_ent/training`<br/>`data/dist/main/no_ent/testing` | Feature sets with entropy tracking disabled [data/dist/main/no_ent/training:1-1](). |
| `no_loops` | `data/dist/main/no_loops/training`<br/>`data/dist/main/no_loops/testing` | Feature sets with loop iteration tracking disabled [data/dist/main/no_loops/testing:1-1](). |

```mermaid
graph LR
  sub5["Dataset Files"]
  sub5 --> T1["data/dist/main/normal/training"]
  sub5 --> T2["data/dist/main/no_ent/training"]
  sub5 --> T3["data/dist/main/no_loops/training"]
  T1 --> LD["DCNN Training Pipeline"]
  T2 --> LD
  T3 --> LD

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [data/dist/main/no_ent/training:1-1](), [data/dist/main/no_loops/testing:1-1]() *

---

## 3. Recorded Metrics and Model Artifacts (`accuracy`, `loss`, `conv.data`)

Performance and convergence metrics are logged across epochs within each experiment's `data/` subdirectory.

### Metrics Logging
* **`accuracy`**: Records epoch iteration paired with validation accuracy percentages (e.g., `(1,44.8717948718)(2,44.8717948718)...`) [data/dist/main/no_ent/data/accuracy:1-1](). In ablated variants such as `no_ent` and `no_loops`, accuracy curves illustrate degradation or stagnation compared to the `normal` baseline or `data/dist/10/data/accuracy` which reaches 100.0% convergence [data/dist/10/data/accuracy:1-1]().
* **`loss`**: Records cross-entropy loss per training epoch (e.g., `(0,6.912424491)(1,1.39516399763)...`) [data/dist/main/no_ent/data/loss:1-1]().
* **`conv.data`**: A pickled PyTorch state dictionary containing serialized convolutional layer weights (`conv0.weight` through `conv19.weight`), biases, PReLU parameters, and fully connected layers (`fc.weight`, `fc.bias`) target-mapped to CUDA/CPU storage [data/dist/10/data/conv.data:1-24]().

```mermaid
graph TD
  M1["data/dist/main/no_ent/data/accuracy"] --> P1["Epoch-wise Accuracy Curves"]
  M2["data/dist/main/no_ent/data/loss"] --> P2["Cross-Entropy Loss Trajectory"]
  M3["data/dist/10/data/conv.data"] --> P3["Serialized PyTorch OrderedDict (conv0..conv19, fc)"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [data/dist/10/data/accuracy:1-1](), [data/dist/10/data/conv.data:1-24](), [data/dist/main/no_ent/data/accuracy:1-1](), [data/dist/main/no_ent/data/loss:1-1]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [data/config/README.md](data/config/README.md)
- [src/Model/dcnn.py](src/Model/dcnn.py)
- [src/Trace/Track.hpp](src/Trace/Track.hpp)
- [src/__init__.pyc](src/__init__.pyc)
- [src/__pycache__/__init__.cpython-36.pyc](src/__pycache__/__init__.cpython-36.pyc)
- [src/generate.py](src/generate.py)

</details>



This leaf page provides comprehensive technical definitions for CryptoKnight-specific terms, architectural concepts, configuration schemas, and instrumentation artifacts. Each term includes code pointers, underlying implementation mechanisms, and data flow descriptions across the codebase.

---

## Core Runtime & Instrumentation Terms

### Pin and Pintool (`CryptoTrace.so`)
* **Pin**: Intel's dynamic binary instrumentation (DBI) framework (`[README.md:3]`) used to inspect, monitor, and collect execution traces of compiled cryptographic binaries without requiring source code access.
* **Pintool**: A custom instrumentation tool compiled as a shared object (`CryptoTrace.so`) that plugs into the Pin runtime engine. In CryptoKnight, the pintool intercepts instructions, tracks basic blocks, computes memory entropy, and emits feature vectors [README.md:3]().
* **`CryptoTrace.so`**: The compiled target shared library built from the pintool sources [src/Trace/Track.hpp:1]() and loaded by the Pin runner to execute tracing callbacks.

```mermaid
graph TD
    A["UserExecutable"] --> B["PinRuntimeEngine"]
    B --> C["CryptoTrace.so"]
    C --> D["Track::trackBBL()"]
    C --> E["Track::trackENT()"]
    D --> F["report.txt"]
    E --> F
    
    subgraph NaturalLanguageSpace
        1["IntelPinDBI"]
        2["SharedLibraryPintool"]
    end

    subgraph CodeEntitySpace
        3["src/Trace/Track.hpp"]
        4["src/Trace/Track.cpp"]
    end
```
**Sources:** `[README.md:3]`, `[src/Trace/Track.hpp:1-52]()`

---

### Basic Block (`BBL`)
* **Definition**: A straight-line code sequence with no branches entering and no branches leaving except at the entry and the exit. In `CryptoKnight`, basic blocks (`BLOCK` structures) are intercepted during execution to record instruction opcodes, execution iterations, and memory access patterns [src/Trace/Track.hpp:9-17]().
* **Implementation**: Defined in `[src/Trace/Track.hpp:9-17]()`, each `BLOCK` tracks disassembly strings, iteration counts, opcode bodies, and entropy measurements.

**Sources:** `[src/Trace/Track.hpp:9-17]()`

---

### Shannon Entropy
* **Definition**: A measure of randomness or information density calculated across memory writes performed by cryptographic routines. High entropy values typically indicate encrypted ciphertexts, compressed data, or pseudorandom keys.
* **Implementation**: Computed within `Track::trackENT()` in `[src/Trace/Track.hpp:40]()` and evaluated against memory write buffers to populate feature vectors.

**Sources:** `[src/Trace/Track.hpp:40-40]()`

---

### `report.txt` and Temporary Buffers (`tmp buffers`)
* **`report.txt`**: The structured output report generated by the pintool detailing basic block execution orders, execution frequency maps, and entropy metrics [src/Trace/Track.hpp:48]().
* **Temporary Buffers (`tmp buffers`)**: Rotating file-based or memory buffers used by the pintool to temporarily store intermediate trace chunks (`tmp/trace-file.bin`) during execution before featurization.

**Sources:** `[src/Trace/Track.hpp:21-28]()`

---

## Generation & Configuration Terms

### Variant and Sample
* **Variant**: A uniquely compiled C program instance generated procedurally by `[src/generate.py:41]()` using specific compiler flags, noise instructions, and obfuscation modes.
* **Sample**: A processed instance of a compiled variant after execution under `CryptoTrace.so`, resulting in a featurized text file containing semicolon-, colon-, and comma-delimited embeddings ready for DCNN consumption `[src/Model/dcnn.py:95-107]()`.

```mermaid
graph LR
    A["PythonGenerator"] --> B["CSourceVariant"]
    B --> C["GCCCompiler"]
    C --> D["BinaryExecutable"]
    D --> E["CryptoTrace.so"]
    E --> F["SampleFeatureFile"]

    subgraph CodeEntitySpace
        1["src/generate.py:Application"]
        2["src/Model/dcnn.py:buildCustomSample"]
    end
```
**Sources:** `[src/generate.py:41-49]()`, `[src/Model/dcnn.py:95-107]()`

---

### Obfuscation Modes (`aggregate`, `split`, `normal`)
* **`normal`**: Standard procedural generation where cryptographic keys and initialization vectors (IVs) are initialized directly without structural rearrangement. Applied by default to hash and asymmetric primitives [src/generate.py:49-53]().
* **`aggregate`**: Structures key and IV data into composite data structures (`X.key`, `X.iv`), altering memory layout and reference offsets [src/generate.py:138-144]().
* **`split`**: Deconstructs key and IV byte arrays into separate components or performs bitwise transformations (`& 0x000FFFFF`) before reassembly at runtime [src/generate.py:150-154]().

**Sources:** `[src/generate.py:49-53]`, `[src/generate.py:138-154]()`

---

### Fabrication Tree
* **Definition**: A set of JSON markup templates stored under `data/config/fab/` that supply import statements, function signatures, and encryption routine stubs with placeholders like `__key_def__` and `__iv_def__` for procedural code generation [data/config/README.md:9-13]().

**Sources:** `[data/config/README.md:9-13]`, `[src/generate.py:182-189]()`

---

### Pool, Labels, and Flags
* **Pool (`data/config/pool`)**: A CSV file defining generatable algorithms, primitive types (symmetric, asymmetric, hash), and descriptive names [data/config/README.md:4]().
* **Labels (`data/config/labels`)**: An ordered list of class identifiers mapped to numerical indices for the DCNN classifier. Asymmetric primitives must be listed first [data/config/README.md:14-19]().
* **Flags (`data/config/flags`)**: A collection of GCC compilation flags used to build application variants with varying optimization levels [data/config/README.md:21-26]().

**Sources:** `[data/config/README.md:1-27]`, `[src/Model/dcnn.py:16-54]()`

---

### Primitives (Symmetric, Asymmetric, Hash)
* **Symmetric**: Encryption algorithms using shared secret keys (e.g., `aes`, `blowfish`, `rc4`) with key and IV definitions `[src/generate.py:32-34]()`.
* **Asymmetric**: Public-key cryptography routines (e.g., `rsa`) utilizing certificate blobs from `data/config/certs` `[src/generate.py:51-52]()`.
* **Hash**: One-way cryptographic hashing functions (e.g., `md5`) that produce fixed-size digests `[src/generate.py:30]()`.

**Sources:** `[src/generate.py:29-34]`, `[src/generate.py:51-52]()`

---

### Distribution Scale
* **Definition**: The scale parameter (`-d` / `--dist`) passed to `crypto.py` that determines the volume and complexity of generated training/testing datasets across scale directories (`1`, `3`, `10`, `50`, `100`) [README.md:13]().

**Sources:** `[README.md:11-14]`, `[src/Model/dcnn.py:30-48]()`

---

## Deep Learning & Model Architecture Terms

### DCNN (Dynamic Convolutional Neural Network)
* **Definition**: A PyTorch-based neural network architecture specialized for sentence and sequence classification using dynamic k-max pooling and folding layers, adapted here for cryptographic execution trace classification [src/Model/dcnn.py:30]().
* **Implementation**: Defined by `class Net` in `[src/Model/dcnn.py:168-191]()`, utilizing hyperparameters for embedding dimensions, convolutional layers, and channel counts [src/Model/dcnn.py:28]().

**Sources:** `[src/Model/dcnn.py:28]`, `[src/Model/dcnn.py:168-191]()`

---

### Embeddings
* **Definition**: Integer-encoded vector representations of instruction opcodes, entropy values, and basic block features parsed from feature files [src/Model/dcnn.py:73-74]().
* **Implementation**: Extracted by `Features` dataset loader in `[src/Model/dcnn.py:61-75]()` and custom sample builder in `[src/Model/dcnn.py:95-106]()`.

**Sources:** `[src/Model/dcnn.py:61-106]()`

---

### k-Max Pooling
* **Definition**: A pooling operation that selects the $k$ highest activation values across feature maps, allowing the network to retain the most salient features regardless of sequence length [src/Model/dcnn.py:116]().
* **Implementation**: Implemented in `k_max_pool(x, k)` at `[src/Model/dcnn.py:116-137]()`.

**Sources:** `[src/Model/dcnn.py:116-137]()`

---

### Folding
* **Definition**: A matrix transformation operation that halves the dimensionality of feature maps by summing adjacent rows pairwise (`r1 + r2`) [src/Model/dcnn.py:139-166]().
* **Implementation**: Implemented in `fold(x)` at `[src/Model/dcnn.py:139-166]().`

**Sources:** `[src/Model/dcnn.py:139-166]()`

---

### Tune
* **Definition**: An optional CLI mode (`--tune`) in `dcnn.py` that executes a fine-tuning or secondary training phase over a specified number of epochs (default: 10) [src/Model/dcnn.py:39-40]().

**Sources:** `[src/Model/dcnn.py:39-40]()`