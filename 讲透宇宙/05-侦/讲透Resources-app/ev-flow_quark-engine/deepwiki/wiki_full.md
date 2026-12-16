# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/_sources/index.rst.txt](docs/build/html/_sources/index.rst.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [quark/__init__.py](quark/__init__.py)
- [quark/logo.py](quark/logo.py)
- [setup.py](setup.py)

</details>



This page introduces quark-engine: what it is, why it exists, and how its major subsystems relate to each other. It is the starting point for understanding the codebase. For installation steps, see [Installation](#1.1). For a hands-on walkthrough, see [Quick Start](#1.2). For deeper architectural detail, see [Architecture](#4).

---

## What Is Quark-Engine?

Quark-Engine is an open-source **Android malware scoring system** written in Python. Given an APK or DEX file and a set of behavioral rules, it determines the probability that the application performs malicious behaviors, and reports a confidence percentage for each detected behavior.

Its core identity is captured in its tagline, printed at startup by `logo()` in [quark/logo.py]():

> *An Obfuscation-Neglect Android Malware Scoring System*

The word "obfuscation-neglect" is the central design commitment: the analysis pipeline works at the Dalvik bytecode level and identifies behavioral patterns based on method call sequences and register sharing, which remain detectable even when symbol names, class names, and string literals have been obfuscated.

The current version is `26.2.1`, defined in [quark/__init__.py:1-1]().

**Sources:** [README.md](), [quark/logo.py](), [debian/control](), [quark/__init__.py]()

---

## The Problem It Solves

Traditional signature-based Android malware detectors fail when an attacker repackages an APK with renamed classes and methods. Quark-Engine addresses this by:

1. Loading Dalvik bytecode through a backend-agnostic abstraction layer.
2. Searching for API call pairs specified by rules, regardless of how the surrounding code is named.
3. Confirming behavioral context by checking call order and shared data (registers).

This approach, described in the `debian/control` package description as ideas "decoded from criminal law," frames malware detection as identifying the sequence of actions that constitute a "crime," not just the identity of the actors.

**Sources:** [debian/control](), [README.md]()

---

## Major Subsystems at a Glance

| Subsystem | Primary Location | Role |
|---|---|---|
| CLI | `quark/cli.py` | User-facing command-line interface |
| Rule updater | `quark/freshquark.py` | Downloads/updates the `quark-rules` repository |
| Core analysis engine | `quark/core/quark.py` | Runs the five-stage analysis pipeline |
| APK info abstraction | `quark/core/interface/baseapkinfo.py` | Backend-agnostic API for querying APK data |
| Bytecode evaluator | `quark/evaluator/pyeval.py` | Simulates Dalvik register state |
| Rule objects | `quark/core/struct/ruleobject.py` | Represents a loaded JSON rule |
| Script API | `quark/script/__init__.py` | Programmatic interface for custom scripts |
| Frida integration | `quark/script/frida/` | Dynamic runtime instrumentation hooks |
| QuarkAgent | `quark/agent/quarkAgent.py` | Optional LLM + Flask interface |
| AXML reader | `quark/core/axmlreader/` | Parses binary Android manifest XML |
| APK patcher | `quark/core/apkpatcher.py` | Repairs semi-corrupted APKs before analysis |
| Weight calculator | `quark/utils/weight.py` | Maps rule scores to risk categories |
| Output utilities | `quark/utils/output.py` | Formats and prints reports |
| Web report generator | `quark/webreport/generate.py` | Produces HTML analysis reports |
| Call graph | `quark/utils/graph.py` | Builds and renders call graphs |

**Sources:** [setup.py](), [README.md](), [quark/__init__.py]()

---

## System Architecture

**Diagram: Entry Points, Core Engine, and Backend Layer**

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["quark/cli.py\nentry_point()"]
        FQ["quark/freshquark.py\nentry_point()"]
        ScriptAPI["quark/script/__init__.py\nrunQuarkAnalysis()"]
        FridaHook["quark/script/frida/\nrunFridaHook()"]
        Agent["quark/agent/quarkAgent.py\nentryPoint()"]
    end

    subgraph "Rule Layer"
        RuleObject["quark/core/struct/ruleobject.py\nRuleObject"]
        QuarkRules["~/.quark-engine/quark-rules/\nJSON rule files"]
        FQ -->|"git clone / git pull"| QuarkRules
        QuarkRules -->|"loaded as"| RuleObject
    end

    subgraph "Core Engine"
        Quark["quark/core/quark.py\nQuark"]
        PyEval["quark/evaluator/pyeval.py\nPyEval"]
        QuarkAnalysis["QuarkAnalysis\nresult accumulator"]
        Quark --> PyEval
        Quark --> QuarkAnalysis
    end

    subgraph "APK Backend Layer"
        BaseApkinfo["quark/core/interface/baseapkinfo.py\nBaseApkinfo"]
        AndroguardImp["quark/core/apkinfo.py\nAndroguardImp"]
        RizinImp["quark/core/rzapkinfo.py\nRizinImp"]
        R2Imp["quark/core/r2apkinfo.py\nR2Imp"]
        ShurikenImp["ShurikenImp"]
        BaseApkinfo --> AndroguardImp
        BaseApkinfo --> RizinImp
        BaseApkinfo --> R2Imp
        BaseApkinfo --> ShurikenImp
    end

    subgraph "Supporting Utilities"
        Weight["quark/utils/weight.py\nWeight"]
        Graph["quark/utils/graph.py\ncall_graph()"]
        Output["quark/utils/output.py"]
        WebReport["quark/webreport/generate.py\nReportGenerator"]
        AxmlReader["quark/core/axmlreader/\nAxmlReader"]
        ApkPatcher["quark/core/apkpatcher.py\nApkPatcher"]
    end

    CLI -->|"creates RuleObject,\ncalls Quark.run()"| Quark
    CLI -->|"generates"| WebReport
    ScriptAPI -->|"runQuarkAnalysis()"| Quark
    FridaHook -.->|"dynamic instrumentation"| Quark
    Agent -.->|"natural language interface"| Quark

    RuleObject --> Quark
    Quark -->|"selects backend"| BaseApkinfo
    Quark --> Weight
    Quark --> Graph
    Quark --> Output

    RizinImp --> AxmlReader
    R2Imp --> AxmlReader
    BaseApkinfo --> ApkPatcher
```

**Sources:** [setup.py](), [quark/logo.py](), [README.md](), [debian/control]()

---

## The Five-Stage Analysis Theory

All analysis in quark-engine is driven by a five-stage pipeline implemented in `Quark.run()` in [quark/core/quark.py](). Each stage builds on the previous one and adds confidence. A rule that passes all five stages receives 100% confidence.

**Diagram: Five-Stage Pipeline**

```mermaid
flowchart TD
    Input(["APK File + RuleObject"])
    S1{"Stage 1\nPermission Check\nDoes APK declare required permissions?"}
    S2["Stage 2\nSingle API Check\nfind_api_usage(api[0])\nfind_api_usage(api[1])"]
    S3{"Stage 3\nBoth APIs Present?\nfirst_api_list AND second_api_list non-empty?"}
    S4["Stage 4\nSequence Check\nfind_intersection()\nfind_previous_method()\ncheck_sequence(mutual_parent)"]
    S5["Stage 5\nShared Register Check\ncheck_parameter(parent_method)\nvia PyEval bytecode simulation"]

    F0(["0% confidence"])
    F20(["20% confidence\ncheck_item[0]=True"])
    F40(["40% confidence\ncheck_item[1]=True"])
    F60(["60% confidence\ncheck_item[2]=True"])
    F80(["80% confidence\ncheck_item[3]=True"])
    F100(["100% confidence\ncheck_item[4]=True"])

    Input --> S1
    S1 -->|"fail"| F0
    S1 -->|"pass"| S2
    S2 -->|"both empty"| F20
    S2 -->|"at least one found"| S3
    S3 -->|"one missing"| F40
    S3 -->|"both found"| S4
    S4 -->|"no common caller"| F60
    S4 -->|"sequence confirmed"| S5
    S5 -->|"no shared register"| F80
    S5 -->|"shared register confirmed"| F100
```

The confidence percentage maps directly to which stages passed. For the full explanation of what each stage means and how the score translates to a risk level, see [The Five-Stage Analysis Theory](#2.1) and [Scoring and Confidence](#2.3).

**Sources:** [README.md](), [debian/control]()

---

## Design Philosophy

| Principle | Description |
|---|---|
| **Obfuscation-neglect** | Detection targets call sequences and register sharing at the bytecode level, not symbol names or string values. |
| **Rule-based** | Every behavior being detected is encoded in a separate JSON file. The engine and rules are fully decoupled. |
| **Backend-agnostic** | The `BaseApkinfo` abstract interface allows swapping between Androguard, Rizin, Radare2, or Shuriken as the underlying APK parser without changing the analysis logic. |
| **Composable output** | The engine produces structured `QuarkAnalysis` result objects that can be consumed by CLI reporters, web report generators, call graph tools, or user scripts. |

**Sources:** [debian/control](), [setup.py]()

---

## Entry Points and Console Scripts

Three console scripts are registered by [setup.py:46-52]():

| Command | Module | Purpose |
|---|---|---|
| `quark` | `quark.cli:entry_point` | Main analysis CLI |
| `freshquark` | `quark.freshquark:entry_point` | Downloads or updates the `quark-rules` rule set |
| `quark-agent` | `quark.agent.quarkAgent:entryPoint` | Optional LLM-powered interface (requires `QuarkAgent` extras) |

The `QuarkAgent` extras install `langchain`, `langchain-openai`, and `flask`, as defined in [setup.py:22-27]().

**Sources:** [setup.py]()

---

## Supported Platforms and Python Version

- **Python:** 3.10 or newer ([setup.py:59]())
- **OS:** Linux, macOS, Windows (tested in CI via GitHub Actions, see [.github/workflows/smoke_test.yml]())
- **Dependencies:** `androguard`, `rzpipe`, `r2pipe`, `graphviz`, `plotly`, `click`, `prettytable`, `tqdm`, `colorama`, `prompt-toolkit`, `pathvalidate`

Optional system-level tools for backend selection:

| Backend | Tool Required |
|---|---|
| `AndroguardImp` | None (Python only) |
| `RizinImp` | `rizin` binary |
| `R2Imp` | `radare2` binary |
| `ShurikenImp` | `shuriken` Python bindings |

**Sources:** [setup.py](), [Pipfile](), [.github/workflows/pytest.yml](), [debian/control]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codacy.yml](.codacy.yml)
- [.github/workflows/kali-package.dockerfile](.github/workflows/kali-package.dockerfile)
- [.github/workflows/kali-package.yml](.github/workflows/kali-package.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [debian/quark-engine.links](debian/quark-engine.links)
- [debian/quark-engine.triggers](debian/quark-engine.triggers)
- [debian/rules](debian/rules)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [docs/requirements.txt](docs/requirements.txt)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This page covers all supported methods for installing quark-engine and its system-level prerequisites, including the `freshquark` step required to download the detection rule database before first use. For a walkthrough of running your first analysis after installation, see [Quick Start](#1.2). For documentation on the `freshquark` command in detail, see [Rule Management with freshquark](#3.2).

---

## Prerequisites

Before installing quark-engine, ensure the following are available on your system.

| Requirement | Version | Notes |
|---|---|---|
| Python | ≥ 3.10 | Required; tested on 3.10, 3.11, 3.12 |
| git | any | Required by `freshquark` to clone/pull `quark-rules` |
| graphviz | any | Required for call graph output (`-g` flag) |
| rizin | 0.7.3 | Optional; only needed for the `rizin` backend |
| radare2 | 5.9.0 | Optional; only needed for the `radare2` backend |

graphviz is a system-level package and must be installed through the OS package manager, not pip.

**Installing graphviz:**

| Platform | Command |
|---|---|
| Ubuntu/Debian | `sudo apt-get install graphviz` |
| macOS (MacPorts) | `sudo port install graphviz` |
| Windows (Chocolatey) | `choco install graphviz` |

Sources: [.github/workflows/smoke_test.yml:59-64](), [.travis.yml:14]()

---

## Method 1: pip (Recommended)

The standard installation from PyPI:

```bash
pip3 install -U quark-engine
```

This installs the `quark` and `freshquark` console scripts and all required Python dependencies declared in `install_requires` in [setup.py:8-20]().

**Required Python packages installed automatically:**

| Package | Notes |
|---|---|
| `androguard==3.4.0a1` | Default APK analysis backend |
| `graphviz` | Python bindings (system graphviz still needed) |
| `rzpipe` | Rizin pipe interface |
| `r2pipe==1.8.0` | Radare2 pipe interface |
| `plotly` | Radar chart output |
| `prettytable`, `tqdm`, `colorama`, `click` | CLI utilities |
| `prompt-toolkit` | Interactive menus |
| `pathvalidate==3.2.3` | Path validation |

Sources: [setup.py:8-20](), [setup.py:29-63]()

---

## Method 2: From Source (pipenv)

Clone the repository and install in editable mode using `pipenv`:

```bash
git clone https://github.com/quark-engine/quark-engine.git
cd quark-engine/
pipenv install --skip-lock
pipenv shell
```

The `Pipfile` pins specific maximum versions for all packages and includes development dependencies (`black`, `pytest`, `sphinx`). The `Pipfile` also includes `frida`, `frida-tools`, and `objection` for dynamic analysis workflows.

Sources: [Pipfile:1-34](), [docs/build/html/install.html:97-100]()

---

## Method 3: Docker

A pre-built Docker image is defined at [Dockerfile:1-14](). It:

1. Uses `python:3.10-slim` as the base image.
2. Installs `git` and `graphviz` via `apt-get`.
3. Installs all Python dependencies via `pipenv install --skip-lock`.
4. Runs `freshquark` at **build time**, so the rule database is baked into the image.

```bash
docker build -t quark-engine .
docker run --rm -v $(pwd):/samples quark quark -a /samples/target.apk -s
```

The working directory inside the container is set to `/app/quark`. The entrypoint is `["pipenv", "run"]`, so commands like `quark` and `freshquark` are passed as arguments.

Sources: [Dockerfile:1-14]()

---

## Method 4: Kali Linux Debian Package

A Debian package for Kali Linux is built using `dh-virtualenv`. The packaging configuration is in `debian/rules`, which uses `dh ... --with python-virtualenv`.

The resulting package installs the virtual environment to `/opt/venvs/quark-engine/` and creates symlinks in `/usr/bin/`:

| Symlink | Target |
|---|---|
| `/usr/bin/quark` | `/opt/venvs/quark-engine/bin/quark` |
| `/usr/bin/freshquark` | `/opt/venvs/quark-engine/bin/freshquark` |

The package is built inside a `kalilinux/kali-rolling` Docker container in CI.

Sources: [debian/quark-engine.links:1-2](), [debian/rules:1-8](), [.github/workflows/kali-package.yml:1-35](), [.github/workflows/kali-package.dockerfile:1-15]()

---

## Optional: QuarkAgent

The `QuarkAgent` component (LLM + Flask interface) is not installed by default. It requires an additional extras group:

```bash
pip3 install "quark-engine[QuarkAgent]"
```

This installs the packages defined in `quarkAgentRequirements` in [setup.py:22-27]():

| Package | Version |
|---|---|
| `langchain` | 0.2.11 |
| `langchain-core` | 0.2.23 |
| `langchain-openai` | 0.1.17 |
| `flask` | 2.2.5 |

This also registers the `quark-agent` console script pointing to `quark.agent.quarkAgent:entryPoint`.

Sources: [setup.py:22-27](), [setup.py:46-52](), [setup.py:61-63]()

---

## Optional: Alternative Analysis Backends

The default analysis backend is Androguard. Two additional backends require system-level tool installation.

### Rizin Backend

```bash
# Build from source (tested with v0.7.3)
git clone https://github.com/rizinorg/rizin /opt/rizin/
cd /opt/rizin/
git checkout v0.7.3
meson build
ninja -C build
sudo ninja -C build install
sudo ldconfig -v
```

The `rzpipe` Python package (included in the base install) communicates with the installed `rizin` binary.

### Radare2 Backend

```bash
wget https://github.com/radareorg/radare2/archive/refs/tags/5.9.0.zip -O radare2-5.9.0.zip
unzip radare2-5.9.0.zip -d /opt
cd /opt/radare2-5.9.0
sudo sys/install.sh --without-pull
```

### Shuriken Backend

```bash
pip install git+https://github.com/Fare9/Shuriken-Analyzer.git@main#subdirectory=shuriken/bindings/Python/
```

The active backend is selected at runtime via the `--core-library` CLI flag. See [Command-Line Interface](#3.1) and [APK Info Backend Layer](#4.2) for more detail.

Sources: [.github/workflows/pytest.yml:35-66](), [.github/workflows/smoke_test.yml:45-55](), [quark/cli.py:136-141]()

---

## Post-Install: freshquark

After installation, run `freshquark` to download the detection rule database:

```bash
freshquark
```

**What `freshquark` does** (implemented in [quark/freshquark.py:16-98]()):

- If `~/.quark-engine/quark-rules/` does **not** exist: runs `git clone https://github.com/quark-engine/quark-rules ~/.quark-engine/quark-rules`
- If it **does** exist: runs `git -C ~/.quark-engine/quark-rules pull`

The rule paths are defined in [quark/config.py:7-9]():

| Constant | Value |
|---|---|
| `HOME_DIR` | `~/.quark-engine/` |
| `DIR_PATH` | `~/.quark-engine/quark-rules/rules` |
| `SOURCE` | `https://github.com/quark-engine/quark-rules` |

`DIR_PATH` is the default value for the `-r`/`--rule` flag in the CLI. If `freshquark` has not been run and no custom rule directory is specified, the CLI will find no rules to load.

Sources: [quark/freshquark.py:16-98](), [quark/config.py:1-13](), [quark/cli.py:69-73]()

---

## Installation Flow Diagram

**Diagram: Installation paths and their outputs**

```mermaid
flowchart TD
    pip["pip3 install -U quark-engine"]
    pipenv["pipenv install --skip-lock\n(from source)"]
    docker["docker build\n(Dockerfile)"]
    kali["dpkg-buildpackage\n(debian/rules)"]

    pip --> quark_script["quark console script\n(quark/cli.py:entry_point)"]
    pip --> freshquark_script["freshquark console script\n(quark/freshquark.py:entry_point)"]
    pipenv --> quark_script
    pipenv --> freshquark_script
    docker --> freshquark_script
    docker --> baked["quark-rules baked into image\n(pipenv run freshquark)"]
    kali --> symlink_quark["/usr/bin/quark\n→ /opt/venvs/quark-engine/bin/quark"]
    kali --> symlink_freshquark["/usr/bin/freshquark\n→ /opt/venvs/quark-engine/bin/freshquark"]

    freshquark_script --> rules_dir["~/.quark-engine/quark-rules/rules\n(config.DIR_PATH)"]
    quark_script --> analysis["Quark analysis engine\n(quark/core/quark.py)"]
    rules_dir --> analysis
```

Sources: [setup.py:46-52](), [Dockerfile:1-14](), [debian/quark-engine.links:1-2](), [quark/config.py:7-9]()

---

## Dependency Map Diagram

**Diagram: Python packages and system tools required per feature**

```mermaid
graph TD
    subgraph "pip install quark-engine"
        androguard["androguard==3.4.0a1\n(AndroguardImp backend)"]
        rzpipe["rzpipe\n(RizinImp backend)"]
        r2pipe["r2pipe==1.8.0\n(R2Imp backend)"]
        graphviz_py["graphviz Python pkg\n(quark/utils/graph.py)"]
        plotly["plotly\n(quark/utils/graph.py)"]
        click["click\n(quark/cli.py)"]
        prettytable["prettytable\n(quark/core/quark.py)"]
        tqdm["tqdm\n(quark/cli.py)"]
    end

    subgraph "System tools (manual install)"
        graphviz_sys["graphviz binary\n(apt/port/choco)"]
        rizin_bin["rizin binary\n(v0.7.3, build from source)"]
        radare2_bin["radare2 binary\n(v5.9.0, build from source)"]
        git_bin["git binary"]
    end

    subgraph "Optional: pip install quark-engine[QuarkAgent]"
        langchain["langchain==0.2.11"]
        langchain_openai["langchain-openai==0.1.17"]
        flask["flask==2.2.5"]
        quark_agent["quark-agent console script\n(quark/agent/quarkAgent.py:entryPoint)"]
        langchain --> quark_agent
        langchain_openai --> quark_agent
        flask --> quark_agent
    end

    graphviz_py --> graphviz_sys
    rzpipe --> rizin_bin
    r2pipe --> radare2_bin
    graphviz_py -.->|"call graph PNG output"| graphviz_sys
    rzpipe -.->|"--core-library rizin"| rizin_bin
    r2pipe -.->|"--core-library radare2"| radare2_bin
    git_bin -.->|"freshquark clone/pull"| rules_db["quark-rules repo\n(~/.quark-engine/quark-rules/)"]
```

Sources: [setup.py:8-27](), [.github/workflows/pytest.yml:29-65](), [quark/freshquark.py:23-36]()

---

## Verification

After installing and running `freshquark`, verify the setup:

```bash
quark --help
```

Expected output begins with:

```
Usage: quark [OPTIONS]

  Quark is an Obfuscation-Neglect Android Malware Scoring System
...
```

If the `quark` command is not found after a `pip` install, ensure the Python `bin` directory (e.g., `~/.local/bin`) is on your `PATH`.

Sources: [docs/build/html/install.html:103-140](), [quark/cli.py:27-170]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/core/quark.py](quark/core/quark.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This page walks through the minimal steps to get quark-engine running against an APK file: installing the tool, downloading the rule set, and producing your first analysis reports. It assumes a working Python 3.10+ environment.

For background on *why* the tool works the way it does, see [Core Concepts](#2). For full documentation of every CLI flag, see [Command-Line Interface](#3.1). For installation options beyond `pip` (Docker, Kali, source), see [Installation](#1.1).

---

## Overview of the Workflow

**End-to-end flow diagram:**

```mermaid
flowchart LR
    A["pip install\nquark-engine"] --> B["freshquark\n(git clone / git pull)"]
    B --> C["~/.quark-engine/\nquark-rules/rules/"]
    C --> D["quark -a target.apk -s\n(summary report)"]
    D --> E["Terminal output:\nsummary_report_table\n+ threat level"]
    D --> F["quark -a target.apk -d\n(detail report)"]
    F --> G["Terminal output:\nper-rule confidence\n+ stage breakdown"]
```

Sources: [README.md:62-83](), [quark/freshquark.py:1-102](), [quark/cli.py:152-170]()

---

## Step 1 — Install quark-engine

```bash
pip3 install -U quark-engine
```

This installs two console scripts:

| Script | Entry point | Purpose |
|---|---|---|
| `quark` | `quark.cli:entry_point` | Run analysis, generate reports |
| `freshquark` | `quark.freshquark:entry_point` | Download / update the rule database |

Sources: [setup.py:46-51]()

---

## Step 2 — Download the Rule Database

```bash
freshquark
```

`freshquark` calls `download()` in [quark/freshquark.py:16-88](). It uses `git clone` or `git pull` depending on whether the rules directory already exists.

**Where rules are stored:**

| Config symbol | Default value |
|---|---|
| `HOME_DIR` | `~/.quark-engine/` |
| `DIR_PATH` | `~/.quark-engine/quark-rules/rules` |
| `SOURCE` | `https://github.com/quark-engine/quark-rules` |

These values are defined in [quark/config.py:7-9]().

**freshquark logic diagram:**

```mermaid
flowchart TD
    Start["freshquark entry_point()"] --> Check{"DIR_PATH exists?"}
    Check -->|"No"| Clone["subprocess: git clone SOURCE\ninto HOME_DIR/quark-rules"]
    Check -->|"Yes"| Pull["subprocess: git pull\nin HOME_DIR/quark-rules"]
    Clone --> Done["Rules available at DIR_PATH"]
    Pull --> Done
```

Sources: [quark/freshquark.py:16-98](), [quark/config.py:7-9]()

---

## Step 3 — Run a Summary Report

```bash
quark -a target.apk -s
```

The `-s` / `--summary` flag runs every rule in `DIR_PATH` against the APK and prints a condensed table. The `entry_point` function in [quark/cli.py:152-170]() drives this.

**What happens internally:**

```mermaid
sequenceDiagram
    participant CLI as "quark/cli.py\nentry_point()"
    participant RuleLoader as "update_rule_buffer()"
    participant Engine as "Quark\n(quark/core/quark.py)"
    participant Weight as "Weight\n(quark/utils/weight.py)"

    CLI->>RuleLoader: "load all .json files from DIR_PATH"
    RuleLoader-->>CLI: "list of RuleObject"
    loop "for each RuleObject"
        CLI->>Engine: "data.run(rule_checker)"
        Engine-->>CLI: "rule_obj.check_item updated"
        CLI->>Engine: "data.show_summary_report(rule_checker, threshold)"
    end
    CLI->>Weight: "Weight(score_sum, weight_sum).calculate()"
    Weight-->>CLI: "threat level string"
    CLI->>CLI: "print summary_report_table"
```

Sources: [quark/cli.py:329-351](), [quark/core/quark.py:697-722]()

The table printed to the terminal has five columns:

| Column | Source |
|---|---|
| Rule filename | `rule_obj.rule_filename` |
| Crime description | `rule_obj.crime` |
| Confidence | `check_item.count(True) * 20` → e.g. `60%` |
| Score | `rule_obj.score` |
| Weight | `rule_obj.get_score(conf)` |

After the table, the overall threat level (`Low Risk`, `Moderate Risk`, or `High Risk`) and total score are printed. See [Scoring and Confidence](#2.3) for how those are calculated.

---

## Step 4 — Run a Detail Report

```bash
quark -a target.apk -d
```

The `-d` / `--detail` flag calls `show_detail_report(rule_obj)` [quark/core/quark.py:794-838]() for each rule that passes the confidence threshold. It prints each of the five analysis stages that passed, along with the specific methods and call sites found.

**Detail report stage output:**

| Stage | Label printed | Data shown |
|---|---|---|
| 1 | `1.Permission Request` | Required permissions from rule |
| 2 | `2.Native API Usage` | `full_name` of found API methods |
| 3 | `3.Native API Combination` | Which methods call each API |
| 4 | `4.Native API Sequence` | Parent methods where sequence was confirmed |
| 5 | `5.Native API Use Same Parameter` | Parent methods where register sharing was confirmed |

Each stage only prints if the corresponding `rule_obj.check_item[n]` is `True`.

---

## Step 5 — Additional Output Options

The CLI supports several output formats that can be combined with `-s` or `-d`:

| Flag | Long form | What it produces |
|---|---|---|
| `-o report.json` | `--output` | JSON file with full analysis results |
| `-w report.html` | `--webreport` | HTML web report via `ReportGenerator` |
| `-g` | `--graph` | PNG call graphs in `call_graph_image/` directory |
| `-t 80` | `--threshold` | Filter output to rules with confidence ≥ threshold |

**Example: summary with JSON output**

```bash
quark -a target.apk -s -o results.json
```

**Example: detail report filtered to fully confirmed rules only**

```bash
quark -a target.apk -d -t 100
```

**Example: summary with call graph**

```bash
quark -a target.apk -s -g
```

Sources: [quark/cli.py:28-151](), [.github/workflows/smoke_test.yml:86-91]()

---

## Component Map for This Workflow

This diagram maps the quick start steps to the actual code entities invoked.

```mermaid
graph TD
    freshquark["freshquark\nquark/freshquark.py\nentry_point()"] -->|"git clone/pull"| rules["~/.quark-engine/quark-rules/rules/\n*.json files"]

    rules -->|"loaded by update_rule_buffer()"| RuleObject["RuleObject\nquark/core/struct/ruleobject.py"]

    CLI["quark CLI\nquark/cli.py\nentry_point()"] -->|"instantiates"| QuarkEngine["Quark\nquark/core/quark.py"]
    CLI -->|"passes"| RuleObject

    QuarkEngine -->|"selects backend (default)"| AndroguardImp["AndroguardImp\nquark/core/apkinfo.py"]
    QuarkEngine -->|"calls run(rule_obj)"| FiveStage["Five-Stage Analysis\nquark/core/quark.py\nQuark.run()"]

    FiveStage -->|"score aggregated by"| QuarkAnalysis["QuarkAnalysis\nquark/core/analysis.py"]
    QuarkAnalysis -->|"weighted by"| Weight["Weight\nquark/utils/weight.py"]

    QuarkEngine -->|"show_summary_report()"| SummaryTable["summary_report_table\nPrettyTable"]
    QuarkEngine -->|"show_detail_report()"| DetailOutput["Stage-by-stage\nterminal output"]
    QuarkEngine -->|"get_json_report()"| JSONReport["JSON dict\n→ written to file"]
    JSONReport -->|"ReportGenerator"| WebReport["HTML report\nquark/webreport/generate.py"]
```

Sources: [quark/cli.py:152-443](), [quark/freshquark.py:16-98](), [quark/core/quark.py:46-68](), [quark/config.py:7-9]()

---

## Smoke Test Reference

The CI smoke test in [.github/workflows/smoke_test.yml:82-98]() demonstrates the canonical usage sequence that is validated on every push:

```bash
freshquark
quark -a target.apk -s
quark -a target.apk -d
quark -a target.apk -s -g
quark -a target.apk -d -g
quark -a target.apk -s -c
```

This sequence confirms: freshquark rule download → summary → detail → call graph → classification output, all work end-to-end across Linux, macOS, and Windows with Python 3.10–3.12.

Sources: [.github/workflows/smoke_test.yml:82-98]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This page establishes the vocabulary and foundational design decisions that all of quark-engine's behavior is built on. It is intended as a conceptual reference to read before the user guides or architecture documentation.

For the five-stage theory in detail, see [2.1]. For the rule JSON format and how to write rules, see [2.2]. For how confidence and threat levels are computed, see [2.3].

---

## Design Philosophy

quark-engine is positioned as an **obfuscation-neglect** analysis system. The key observation is that malware can rename classes and methods freely, but it cannot disguise the *sequence of native Android API calls* it must make to accomplish its goal. An APK that exfiltrates location data via SMS must call telephony APIs in a specific order, regardless of how much obfuscation surrounds that code.

Two design decisions follow from this:

1. **Rule-based behavioral detection.** Each suspicious behavior is described declaratively in a JSON rule file specifying which APIs must appear and in what order.
2. **Incremental confidence, not binary detection.** Analysis produces a confidence percentage (0–100%) based on how many behavioral indicators are confirmed, rather than a pass/fail result.

---

## Key Abstractions

The following table maps the central concepts to their concrete code representations.

| Concept | Class / Module | File |
|---|---|---|
| Core analysis engine | `Quark` | `quark/core/quark.py` |
| A single detection rule | `RuleObject` | `quark/core/struct/ruleobject.py` |
| Per-run analysis accumulator | `QuarkAnalysis` | `quark/core/analysis.py` |
| APK/DEX parsing interface | `BaseApkinfo` | `quark/core/interface/baseapkinfo.py` |
| Dalvik bytecode simulator | `PyEval` | `quark/evaluator/pyeval.py` |
| Threat level calculator | `Weight` | `quark/utils/weight.py` |

Sources: [quark/core/quark.py:46-68](), [quark/core/quark.py:580-683]()

---

## The Five-Stage Analysis Model

Detection is modeled as an ordered sequence of five tests, analogous to confirming progressive stages of a crime. Each test that passes increases the confidence that the behavior described by the rule is present in the APK.

The method `Quark.run(rule_obj)` implements all five stages. Results are stored in `rule_obj.check_item`, a five-element boolean list. The confidence percentage is computed as `check_item.count(True) * 20`.

### Stage Summary

| Stage | `check_item` index | What is confirmed | Confidence if last stage reached |
|---|---|---|---|
| 1. Permission Check | `[0]` | APK declares the required permissions | 20% |
| 2. Single Native API | `[1]` | At least one of the two specified APIs is present | 40% |
| 3. Both Native APIs | `[2]` | Both specified APIs are present | 60% |
| 4. Call Sequence | `[3]` | Both APIs are called in the correct order inside a shared parent function | 80% |
| 5. Shared Register | `[4]` | Both APIs operate on the same register (i.e., the same data value) | 100% |

Each stage is an early-exit gate: if a stage fails, `Quark.run()` returns immediately and no further stages are tested.

**Five-Stage Pipeline: Natural Language → Code**

```mermaid
flowchart TD
    R["RuleObject\n(rule JSON → crime, permission, api, score)"] --> run["Quark.run(rule_obj)"]
    APK["APK / DEX file"] --> apkinfo["self.apkinfo\n(BaseApkinfo instance)"]
    apkinfo --> run

    run --> L1["Stage 1: check_item[0]\napkinfo.permissions vs rule_obj.permission"]
    L1 -->|"fail → return"| F1["0% confidence"]
    L1 -->|"pass"| L2["Stage 2: check_item[1]\nfind_api_usage(api[0])\nfind_api_usage(api[1])"]
    L2 -->|"both empty → return"| F2["20% confidence"]
    L2 -->|"at least one found"| L3["Stage 3: check_item[2]\nboth first_api_list AND second_api_list non-empty?"]
    L3 -->|"one missing → return"| F3["40% confidence"]
    L3 -->|"both found"| L4["Stage 4: check_item[3]\nfind_intersection() + check_sequence(mutual_parent)"]
    L4 -->|"no common caller → return"| F4["60% confidence"]
    L4 -->|"sequence confirmed"| L5["Stage 5: check_item[4]\ncheck_parameter() via PyEval bytecode evaluation"]
    L5 -->|"register match"| QA["QuarkAnalysis updated\n100% confidence"]
```

Sources: [quark/core/quark.py:459-578]()

---

## Rules

A rule is a JSON file that describes one specific suspicious behavior. It is loaded and represented as a `RuleObject`, then passed to `Quark.run()`.

### Rule Fields

| Field | Type | Used in Stage | Purpose |
|---|---|---|---|
| `crime` | string | — | Human-readable behavior description |
| `permission` | list of strings | 1 | Android permissions the APK must declare |
| `api` | list of 2 objects | 2–5 | The two native Android APIs to track; each has `class`, `method`, `descriptor` |
| `score` | integer | — | Base severity weight used in threat level calculation |
| `label` | string (optional) | — | Category tag for grouping rules in label reports |

The `api` array always contains exactly two entries. Each entry's `class`, `method`, and `descriptor` fields together form a fully qualified Dalvik method signature.

Example structure (abbreviated):

```
crime       → "Send Location via SMS"
permission  → ["android.permission.SEND_SMS", ...]
api[0]      → class: "Landroid/telephony/TelephonyManager", method: "getCellLocation", descriptor: "()Landroid/telephony/CellLocation;"
api[1]      → class: "Landroid/telephony/SmsManager", method: "sendTextMessage", descriptor: "(Ljava/lang/String;...)V"
score       → 4
```

For the complete format specification and instructions on writing custom rules, see [2.2].

Sources: [quark/core/quark.py:479-486](), [quark/core/quark.py:606-678]()

---

## Confidence and Scoring

Confidence is computed per rule: `check_item.count(True) * 20`. This gives one of six discrete values: 0%, 20%, 40%, 60%, 80%, or 100%.

The overall threat level for an APK is derived from the accumulated scores across all evaluated rules. The `Weight` class in `quark/utils/weight.py` accepts a `score_sum` and a `weight_sum` and maps the ratio to one of three risk categories: **Low Risk**, **Moderate Risk**, or **High Risk**.

Each rule's contribution to `weight_sum` is a function of its base `score` and the number of stages it passed (`get_score(conf)` on `RuleObject`). These values are accumulated in `QuarkAnalysis.score_sum` and `QuarkAnalysis.weight_sum`.

For the exact formula, see [2.3].

Sources: [quark/core/quark.py:586-603](), [quark/core/quark.py:697-723]()

---

## The APK Info Backend

The `Quark` class does not parse APK or DEX files directly. It delegates all file access to an instance of `BaseApkinfo`, a well-defined abstract interface. Multiple backends implement this interface.

**Backend Selection: Natural Language → Code**

```mermaid
flowchart LR
    init["Quark.__init__(apk, core_library)"]
    init -->|"core_library == 'androguard'"| A["AndroguardImp\n(quark/core/apkinfo.py)"]
    init -->|"core_library == 'rizin'"| B["RizinImp\n(quark/core/rzapkinfo.py)"]
    init -->|"core_library == 'radare2'"| C["R2Imp\n(quark/core/r2apkinfo.py)"]
    init -->|"core_library == 'shuriken'"| D["ShurikenImp\n(quark/core/shurikenapkinfo.py)"]
    A --> base["self.apkinfo\n(BaseApkinfo interface)\n\nExposes: permissions, all_methods,\nupperfunc(), lowerfunc(),\nget_method_bytecode(), find_method()"]
    B --> base
    C --> base
    D --> base
```

| Backend | Class | Activated by |
|---|---|---|
| Androguard (default) | `AndroguardImp` | `--core-library androguard` |
| Rizin | `RizinImp` | `--core-library rizin` |
| Radare2 | `R2Imp` | `--core-library radare2` |
| Shuriken-Analyzer | `ShurikenImp` | `--core-library shuriken` |

All five-stage logic in `Quark.run()` interacts only with `self.apkinfo`—the backend is transparent to the detection algorithm.

Sources: [quark/core/quark.py:49-66]()

---

## Dalvik Bytecode Evaluation

Stage 5 requires determining whether the two target APIs receive the same value in their parameters—evidence that data produced by one API is consumed by the other. This cannot be determined from the call graph alone; it requires examining how Dalvik registers are populated.

`PyEval` in `quark/evaluator/pyeval.py` addresses this by simulating Dalvik bytecode execution: it processes instruction sequences (`invoke-*`, `move-result`, `const-*`, `aget`, binary operations, casts) and builds a register usage table tracking the lineage of values. `Quark._evaluate_method()` invokes `PyEval` on the parent function and passes the resulting table to `Quark.check_parameter()`.

Sources: [quark/core/quark.py:204-228](), [quark/core/quark.py:293-371]()

---

## How It All Fits Together

The diagram below shows the relationships between the core classes used throughout every analysis run.

**Class Relationships: `Quark`, `BaseApkinfo`, `RuleObject`, `QuarkAnalysis`**

```mermaid
classDiagram
    class Quark {
        +apkinfo BaseApkinfo
        +quark_analysis QuarkAnalysis
        +run(rule_obj)
        +find_api_usage(class_name, method_name, descriptor)
        +find_intersection(first_set, second_set)
        +find_previous_method(base_method, parent, wrapper)
        +check_sequence(mutual_parent, first_list, second_list)
        +check_parameter(parent_method, first_list, second_list)
        +_evaluate_method(method)
        +get_json_report()
        +show_summary_report(rule_obj)
    }

    class BaseApkinfo {
        <<abstract>>
        +permissions
        +all_methods
        +upperfunc(method)
        +lowerfunc(method)
        +get_method_bytecode(method)
        +find_method(class_name, method_name, descriptor)
        +superclass_relationships
    }

    class RuleObject {
        +crime str
        +permission list
        +api list
        +score int
        +label str
        +check_item list
        +firstApiKeywords
        +secondApiKeywords
        +get_score(conf) float
    }

    class QuarkAnalysis {
        +first_api
        +second_api
        +crime_description str
        +level_2_result list
        +level_3_result list
        +level_4_result list
        +level_5_result list
        +score_sum float
        +weight_sum float
        +json_report list
        +call_graph_analysis_list list
        +clean_result()
    }

    class PyEval {
        +eval dict
        +show_table()
        +get_method_pattern(class_name, method, descriptor)
    }

    class Weight {
        +score_sum float
        +weight_sum float
        +calculate() str
    }

    Quark --> BaseApkinfo : "self.apkinfo"
    Quark --> QuarkAnalysis : "self.quark_analysis"
    Quark ..> RuleObject : "parameter to run()"
    Quark --> PyEval : "instantiated in _evaluate_method()"
    Quark ..> Weight : "used in get_json_report()"
```

Sources: [quark/core/quark.py:46-68](), [quark/core/quark.py:459-604]()

---

# Page: The Five-Stage Analysis Theory

# The Five-Stage Analysis Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build/doctrees/addRules.doctree](docs/build/doctrees/addRules.doctree)
- [docs/build/doctrees/coding_style.doctree](docs/build/doctrees/coding_style.doctree)
- [docs/build/doctrees/contribution.doctree](docs/build/doctrees/contribution.doctree)
- [docs/build/doctrees/dev.doctree](docs/build/doctrees/dev.doctree)
- [docs/build/doctrees/dev_index.doctree](docs/build/doctrees/dev_index.doctree)
- [docs/build/doctrees/index.doctree](docs/build/doctrees/index.doctree)
- [docs/build/doctrees/install.doctree](docs/build/doctrees/install.doctree)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This page explains the conceptual framework that drives all analysis in quark-engine: the "order theory of criminal" and how it is implemented as the five-stage analysis pipeline. It covers what each stage checks, how stages map to confidence output, and which code entities are responsible for each stage.

For details on the rule JSON format that feeds this pipeline, see [Rules](#2.2). For how the resulting confidence scores are aggregated into a threat level, see [Scoring and Confidence](#2.3). For the internal implementation of the `Quark` class methods referenced here, see [Analysis Engine](#4.1).

---

## Conceptual Background

Quark-engine's detection logic is modeled after a legal principle sometimes called the "order theory of criminal": committing a crime requires completing a sequence of steps, and the further along that sequence an actor has progressed, the more certain we are that the crime was actually committed.

For Android malware, quark-engine applies this principle to API-level behavior. A given malicious action (e.g., "Send Location via SMS") requires:
- Requesting the right permissions
- Calling specific Android APIs
- Calling both APIs in combination
- Calling them in the correct order
- Passing the same data between them

Each completed step increases our confidence that the behavior is real. The five stages formalize this progression. An APK can pass zero to five stages per rule, and each stage passed contributes **20% to the confidence score** for that rule.

---

## The Five Stages

The following table summarizes each stage, what it checks, and the corresponding field in the rule object.

| Stage | Name | What is Checked | `check_item` index | Confidence if passed |
|-------|------|-----------------|-------------------|----------------------|
| 1 | Permission Check | APK declares all permissions required by the rule | `[0]` | 20% |
| 2 | Single Native API Check | At least one of the two rule APIs is found in the APK | `[1]` | 40% |
| 3 | Both APIs Present | Both rule APIs are found in the APK | `[2]` | 60% |
| 4 | Sequence Check | Both APIs are called from a common parent, in the correct order | `[3]` | 80% |
| 5 | Same Register Check | Both APIs receive data from the same register (i.e., share data) | `[4]` | 100% |

The pipeline is **sequential and short-circuiting**: if any stage fails, the analysis stops and the current confidence is reported. The stages form a strict subset relationship — a rule cannot pass Stage 3 without having passed Stage 2, and so on.

Sources: [quark/core/quark.py:459-578]()

---

## Stage-by-Stage Detail

### Stage 1 — Permission Check

**Goal:** Confirm the APK has declared the permissions that the criminal behavior requires.

The `run()` method in `Quark` reads `rule_obj.permission` (a list of Android permission strings) and checks whether they are all present in `self.apkinfo.permissions`.

A special case applies when analyzing a raw DEX file (`apkinfo.ret_type == "DEX"`): there is no `AndroidManifest.xml`, so the permission check is automatically passed.

If the permission check fails, `run()` returns immediately and `check_item[0]` stays `False`, leaving confidence at 0%.

Sources: [quark/core/quark.py:469-476]()

---

### Stage 2 — Single Native API Check

**Goal:** Confirm that at least one of the two APIs named in the rule actually appears in the APK's bytecode.

`run()` calls `find_api_usage()` for each of the two APIs defined in `rule_obj.api`. The method searches by class name, method name, and descriptor. If neither API is found at all, `check_item[1]` stays `False` and the analysis stops at 20% confidence.

`find_api_usage()` handles both exact class matches and subclass matches, so rules remain valid even when Android OEMs or malware authors subclass a standard API.

Sources: [quark/core/quark.py:414-503]()

---

### Stage 3 — Both APIs Present

**Goal:** Confirm that *both* APIs are present, not just one.

This stage uses the same results from Stage 2. If `first_api_list` is non-empty and `second_api_list` is also non-empty, `check_item[2]` is set to `True`. The first elements of each list are saved as `quark_analysis.first_api` and `quark_analysis.second_api` for use in later stages.

Sources: [quark/core/quark.py:506-513]()

---

### Stage 4 — Sequence Check

**Goal:** Confirm that both APIs are called from a shared parent function, with API 1 appearing before API 2.

This is the most algorithmically complex stage. It proceeds in three steps:

1. **Find callers:** For each API, `apkinfo.upperfunc()` returns the set of methods that call it.
2. **Find intersection:** `find_intersection()` computes the set of methods that call *both* APIs (directly or through wrappers, up to `MAX_SEARCH_LAYER = 3` call levels deep).
3. **Check sequence:** For each method in the intersection, `check_sequence()` reads the call order using `apkinfo.lowerfunc()` and verifies that API 1's call site appears before API 2's.

`find_previous_method()` is used to trace indirect callers: if API 1 is wrapped inside a helper method, it finds which intermediate method leads to the mutual parent.

If a valid sequence is found, `check_item[3]` is set to `True` and the parent method(s) are recorded in `quark_analysis.level_4_result`.

Sources: [quark/core/quark.py:102-202](), [quark/core/quark.py:517-565]()

---

### Stage 5 — Same Register Check

**Goal:** Confirm that the two APIs operate on the same data — i.e., they share a Dalvik register that carries the same value.

`check_parameter()` evaluates the bytecode of each parent method identified in Stage 4. It instantiates a `PyEval` object, simulates register state through the instruction stream, and then calls `checkParameterOnSingleMethod()` to find pairs of API calls that share a common register value.

Optionally, `rule_obj.firstApiKeywords` and `rule_obj.secondApiKeywords` can restrict matches to cases where specific string values appear in the shared parameters.

If shared register usage is confirmed, `check_item[4]` is set to `True` and the parent method is recorded in `quark_analysis.level_5_result`.

Sources: [quark/core/quark.py:204-371](), [quark/core/quark.py:567-578]()

---

## Pipeline Flow Diagram

**Diagram: `Quark.run()` Five-Stage Pipeline**

```mermaid
flowchart TD
    A["Quark.run(rule_obj)"] --> B["quark_analysis.clean_result()"]
    B --> C{"Stage 1\napkinfo.permissions\n⊇ rule_obj.permission?"}
    C -->|"No (or DEX auto-pass)"| C_fail["check_item[0]=False\nreturn → 0%"]
    C -->|"Yes"| D["check_item[0] = True"]
    D --> E["find_api_usage(api[0])\nfind_api_usage(api[1])"]
    E --> F{"Stage 2\nAt least one\nAPI found?"}
    F -->|"No"| F_fail["check_item[1]=False\nreturn → 20%"]
    F -->|"Yes"| G["check_item[1] = True\nappend to level_2_result"]
    G --> H{"Stage 3\nBoth APIs\nfound?"}
    H -->|"No"| H_fail["check_item[2]=False\nreturn → 40%"]
    H -->|"Yes"| I["check_item[2] = True\nsave first_api, second_api"]
    I --> J["upperfunc(first_api)\nupperfunc(second_api)\nfind_intersection()"]
    J --> K["find_previous_method()\ncheck_sequence(mutual_parent)"]
    K --> L{"Stage 4\nSequence\nconfirmed?"}
    L -->|"No"| L_fail["check_item[3]=False\nreturn → 60%"]
    L -->|"Yes"| M["check_item[3] = True\nappend to level_4_result"]
    M --> N["check_parameter(parent_method)\nPyEval bytecode simulation"]
    N --> O{"Stage 5\nShared register\nfound?"}
    O -->|"No"| O_fail["check_item[4]=False\nreturn → 80%"]
    O -->|"Yes"| P["check_item[4] = True\nappend to level_5_result\n→ 100%"]
```

Sources: [quark/core/quark.py:459-578]()

---

## Code Entity Map

**Diagram: Stage-to-Method Mapping in `Quark` class**

```mermaid
flowchart LR
    subgraph "quark/core/quark.py — Quark class"
        run["run(rule_obj)"]
        fau["find_api_usage()"]
        fi["find_intersection()"]
        fpm["find_previous_method()"]
        cs["check_sequence()"]
        cp["check_parameter()"]
        cpsm["checkParameterOnSingleMethod()"]
        em["_evaluate_method()"]
        fmcp["findMethodCallPairs()"]
    end

    subgraph "quark/evaluator/pyeval.py"
        PyEval["PyEval"]
    end

    subgraph "quark/core/interface/baseapkinfo.py"
        upperfunc["upperfunc()"]
        lowerfunc["lowerfunc()"]
        permissions["permissions (property)"]
        get_method_bytecode["get_method_bytecode()"]
    end

    subgraph "quark/core/analysis.py — QuarkAnalysis"
        check_item["check_item[0..4]"]
        l2["level_2_result"]
        l4["level_4_result"]
        l5["level_5_result"]
    end

    run -->|"Stage 1"| permissions
    run -->|"Stage 2 & 3"| fau
    run -->|"Stage 4"| upperfunc
    run -->|"Stage 4"| fi
    run -->|"Stage 4"| fpm
    run -->|"Stage 4"| cs
    cs -->|"reads call order"| lowerfunc
    run -->|"Stage 5"| cp
    cp --> cpsm
    cp --> em
    em --> get_method_bytecode
    em --> PyEval
    cpsm --> fmcp
    run -->|"sets flags"| check_item
    run -->|"records results"| l2
    run -->|"records results"| l4
    run -->|"records results"| l5
```

Sources: [quark/core/quark.py:1-44](), [quark/core/quark.py:459-578]()

---

## Confidence Calculation

After `run()` completes, confidence is derived from `rule_obj.check_item`, which is a list of five booleans. The formula is:

```
confidence = check_item.count(True) * 20  (percent)
```

This is computed in `generate_json_report()` and `show_summary_report()`.

| `check_item` state | Stages passed | Confidence |
|--------------------|--------------|-----------|
| `[F, F, F, F, F]` | 0 | 0% |
| `[T, F, F, F, F]` | 1 | 20% |
| `[T, T, F, F, F]` | 2 | 40% |
| `[T, T, T, F, F]` | 3 | 60% |
| `[T, T, T, T, F]` | 4 | 80% |
| `[T, T, T, T, T]` | 5 | 100% |

The weighted score for the rule (used in the overall threat level calculation) scales with confidence via `rule_obj.get_score(conf)`. See [Scoring and Confidence](#2.3) for how individual rule scores are combined into an APK-level threat level.

Sources: [quark/core/quark.py:606-683]()

---

## The `QuarkAnalysis` Accumulator

Each call to `run()` clears and repopulates a `QuarkAnalysis` instance (`self.quark_analysis`). The instance stores the evidence collected at each stage for later reporting:

| Field | Stage populated | Contents |
|-------|----------------|---------|
| `crime_description` | Start of `run()` | The `crime` string from the rule |
| `level_2_result` | Stage 2 | Found `MethodObject` instances for each API |
| `level_3_result` | Stage 3 | Caller sets for each API |
| `first_api`, `second_api` | Stage 3 | The canonical API `MethodObject` instances |
| `level_4_result` | Stage 4 | Parent methods where sequence was confirmed |
| `level_5_result` | Stage 5 | Parent methods where shared register was confirmed |
| `parent_wrapper_mapping` | Stage 4 & 5 | Smali bytecode snippets for report output |
| `call_graph_analysis_list` | Stage 5 | Data for call graph generation |

Sources: [quark/core/quark.py:580-578](), [quark/core/quark.py:344-370]()

---

## Obfuscation Tolerance

A key design property of this theory is that it operates on **behavioral patterns**, not on class names or string literals. This makes it resistant to common obfuscation techniques:

- **Stage 1** checks the APK manifest, which cannot be effectively obfuscated (Android requires real permissions to be declared).
- **Stages 2–3** use method name and descriptor matching. `find_api_usage()` also traverses the class hierarchy to find APIs called through subclasses, tolerating inheritance-based obfuscation.
- **Stage 4** works on call graph structure rather than identifiers. As long as the sequence of calls exists, renaming classes and methods does not defeat the check.
- **Stage 5** works at the register level, examining data flow rather than variable names.

This is why quark-engine describes itself as an "obfuscation-neglect" system.

Sources: [quark/core/quark.py:414-457]()

---

# Page: Rules

# Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build/doctrees/addRules.doctree](docs/build/doctrees/addRules.doctree)
- [docs/build/doctrees/coding_style.doctree](docs/build/doctrees/coding_style.doctree)
- [docs/build/doctrees/contribution.doctree](docs/build/doctrees/contribution.doctree)
- [docs/build/doctrees/dev.doctree](docs/build/doctrees/dev.doctree)
- [docs/build/doctrees/dev_index.doctree](docs/build/doctrees/dev_index.doctree)
- [docs/build/doctrees/index.doctree](docs/build/doctrees/index.doctree)
- [docs/build/doctrees/install.doctree](docs/build/doctrees/install.doctree)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/core/struct/registerobject.py](quark/core/struct/registerobject.py)
- [quark/core/struct/ruleobject.py](quark/core/struct/ruleobject.py)
- [quark/evaluator/pyeval.py](quark/evaluator/pyeval.py)
- [quark/freshquark.py](quark/freshquark.py)
- [quark/utils/tools.py](quark/utils/tools.py)

</details>



## Purpose and Scope

This page describes the **JSON rule format** that quark-engine uses to define detectable malicious behaviors, the `RuleObject` class that represents a rule at runtime, how rules are stored on disk, and how to write a new rule.

For information about how a loaded rule progresses through the five analysis stages, see [2.1](). For how rule scores accumulate into a threat level, see [2.3](). For the `freshquark` CLI command that manages rule downloads, see [3.2]().

---

## Rule File Format

Each rule is a single JSON file describing one detectable malicious behavior pattern. The upstream rule collection is maintained at the `quark-rules` repository (`config.SOURCE`) and contains hundreds of pre-written rules.

### Field Reference

| Field | JSON type | Required | Description |
|---|---|---|---|
| `crime` | string | Yes | Human-readable behavior description, conventionally written as `Action + Target` |
| `permission` | array of strings | Yes | Android permissions the APK must declare (checked in Stage 1) |
| `api` | array of 2 objects | Yes | The two Android API calls that together constitute the malicious behavior |
| `api[n].class` | string | Yes | Dalvik class name in `L<package/Class>;` format |
| `api[n].method` | string | Yes | Method name |
| `api[n].descriptor` | string | Yes | Method signature in Dalvik descriptor format |
| `score` | integer | Yes | Threat weight; contributes to the APK's overall risk score |
| `label` | array of strings | Yes | Behavior category tags (e.g. `["network", "collection"]`) |

> **Note:** The `api` field must contain exactly two entries. The two APIs represent the action and target of the crime, respectively. The engine does not support more than two APIs per rule.

### Example Rule

```json
{
    "crime": "Send Location via SMS",
    "permission": [
        "android.permission.SEND_SMS",
        "android.permission.ACCESS_COARSE_LOCATION",
        "android.permission.ACCESS_FINE_LOCATION"
    ],
    "api": [
        {
            "class": "Landroid/telephony/TelephonyManager",
            "method": "getCellLocation",
            "descriptor": "()Landroid/telephony/CellLocation;"
        },
        {
            "class": "Landroid/telephony/SmsManager",
            "method": "sendTextMessage",
            "descriptor": "(Ljava/lang/String; Ljava/lang/String; Ljava/lang/String; Landroid/app/PendingIntent; Landroid/app/PendingIntent;)V"
        }
    ],
    "score": 4,
    "label": ["collection", "network"]
}
```

Sources: [quark/core/struct/ruleobject.py:1-57](), [docs/build/doctrees/addRules.doctree:1-100]()

---

## The `RuleObject` Class

`RuleObject` ([quark/core/struct/ruleobject.py:11-57]()) is the in-memory representation of a single rule. It is instantiated for each JSON rule object and carried through the entire analysis pipeline.

**Diagram: JSON fields mapped to `RuleObject` members**

```mermaid
graph LR
    subgraph "Rule JSON File"
        J1["crime"]
        J2["permission"]
        J3["api"]
        J4["score"]
        J5["label"]
    end

    subgraph "RuleObject (quark/core/struct/ruleobject.py)"
        R1["_crime\n→ .crime property"]
        R2["_permission\n→ .permission property"]
        R3["_api\n→ .api property\n(normalizes descriptor via\ndescriptor_to_androguard_format)"]
        R4["_score\n→ .get_score(confidence)"]
        R5["_label\n→ .label property"]
        R6["check_item\n= [False,False,False,False,False]"]
        R7["rule_filename\n= os.path.basename(ruleJson)"]
    end

    J1 --> R1
    J2 --> R2
    J3 --> R3
    J4 --> R4
    J5 --> R5
```

Sources: [quark/core/struct/ruleobject.py:11-57]()

### Key Members

| Member | Type | Description |
|---|---|---|
| `check_item` | `list[bool]` (length 5) | Tracks which of the five analysis stages have passed; each entry is set by `Quark.run()` |
| `crime` | property → `str` | The rule's crime description string |
| `permission` | property → `list[str]` | Android permission strings required for Stage 1 |
| `api` | property → `list[dict]` | The two API definitions; descriptors are normalized on load |
| `get_score(confidence)` | method | Returns a weighted score based on confidence |
| `label` | property → `list[str]` | Category tags used for label-based filtering |
| `rule_filename` | `str` | Base filename of the source `.json` file |

### Constructor Signature

```python
RuleObject(ruleJson: os.PathLike, jsonData: dict = None)
```

When `jsonData` is `None`, the file at `ruleJson` is opened and parsed with `json.loads`. When `jsonData` is provided (as done by `update_rule_buffer` in the CLI), the dict is used directly without file I/O. See [quark/core/struct/ruleobject.py:25-54]().

### Descriptor Normalization

On load, the constructor calls `descriptor_to_androguard_format` ([quark/utils/tools.py:46-68]()) on each API's `descriptor` field. This inserts spaces between argument types if they are absent, ensuring consistent format regardless of how the rule was authored.

---

## Rule Storage and Discovery

### Storage Paths

All paths are defined in `quark/config.py`:

| Variable | Value | Role |
|---|---|---|
| `HOME_DIR` | `~/.quark-engine/` | Root directory for all quark-engine data |
| `DIR_PATH` | `~/.quark-engine/quark-rules/rules` | Default directory scanned for rule `.json` files |
| `SOURCE` | `https://github.com/quark-engine/quark-rules` | Upstream git repository |

Sources: [quark/config.py:1-13]()

### The `quark-rules` Repository

The official rule collection lives in the `quark-rules` git repository. Running `freshquark` ([quark/freshquark.py:16-88]()) either clones the repository into `~/.quark-engine/quark-rules/` on first run, or performs a `git pull` on subsequent runs.

### Rule File Discovery

At analysis time, the CLI ([quark/cli.py:186-193]()) walks the directory specified by `-r` (defaulting to `config.DIR_PATH`) and collects every file ending in `.json`:

```python
rule_path_list = [
    os.path.join(dir_path, file)
    for dir_path, _, file_list in os.walk(rule)
    for file in file_list
    if file.endswith("json")
]
```

Passing a specific `.json` filename as the argument to `-s` or `-d` bypasses the directory walk and loads only that file.

---

## Rule Loading Pipeline

**Diagram: From `quark-rules` repository to active `RuleObject`**

```mermaid
flowchart TD
    Repo["quark-rules repo\n(config.SOURCE)"]
    FQ["freshquark.download()\n(quark/freshquark.py)"]
    Disk["~/.quark-engine/quark-rules/rules/*.json\n(config.DIR_PATH)"]
    Walk["os.walk(rule)\n(quark/cli.py entry_point)"]
    URB["update_rule_buffer(rule_buffer_list, rule_path_list)\n(quark/cli.py:446-454)"]
    RO["RuleObject(ruleJson, jsonData)\n(quark/core/struct/ruleobject.py)"]
    Buffer["rule_buffer_list\n[ RuleObject, ... ]"]
    Engine["Quark.run(rule_obj)\n(quark/core/quark.py)"]

    Repo -->|"git clone / git pull"| Disk
    FQ --> Disk
    Disk -->|"file paths ending in .json"| Walk
    Walk --> URB
    URB -->|"json.loads + RuleObject()"| RO
    RO --> Buffer
    Buffer --> Engine
```

Sources: [quark/cli.py:170-210](), [quark/cli.py:446-454](), [quark/freshquark.py:16-88](), [quark/core/struct/ruleobject.py:25-54]()

### `update_rule_buffer` Handling of Array vs. Object JSON

A single `.json` file may contain either one rule object or a JSON array of rule objects. `update_rule_buffer` handles both cases ([quark/cli.py:446-454]()):

```python
if isinstance(json_data, list):
    for rule_data in json_data:
        rule_buffer_list.append(RuleObject(rule_path, rule_data))
else:
    rule_buffer_list.append(RuleObject(rule_path, json_data))
```

### Label-Based Filtering

After the buffer is built, the CLI optionally filters it by label. When the `-s` or `-d` argument is neither `"all_rules"` nor a `.json` filename, it is treated as a label name and only rules whose `label` list includes that string are analyzed ([quark/cli.py:199-210]()):

```python
rule_checker_list = [
    rule_checker
    for rule_checker in rule_buffer_list
    if rule_filter in rule_checker.label
]
```

---

## Writing a New Rule

### Design Guidelines

1. **Name the crime as `Action + Target`** — for example, `"Send Location via SMS"`, `"Obtain Contacts via ContentResolver"`.
2. **Select exactly two native Android API calls** that, when called together in sequence on the same data, realize the behavior. The first API typically acquires the target; the second performs the action.
3. **List all permissions** that would be required for the behavior to function. These are the strings declared in `AndroidManifest.xml`.
4. **Set `score`** proportional to the severity of the behavior. Scores accumulate across all matched rules to produce an overall threat level (see [2.3]()).
5. **Add `label` tags** to categorize the rule (e.g. `"network"`, `"collection"`, `"sms"`, `"accessibility service"`).

### Minimal Template

```json
{
    "crime": "<Action> <Target>",
    "permission": [
        "android.permission.<PERMISSION>"
    ],
    "api": [
        {
            "class": "L<package/ClassName>;",
            "method": "<methodName>",
            "descriptor": "(<ArgTypes>)<ReturnType>"
        },
        {
            "class": "L<package/ClassName>;",
            "method": "<methodName>",
            "descriptor": "(<ArgTypes>)<ReturnType>"
        }
    ],
    "score": 4,
    "label": ["<category>"]
}
```

### Dalvik Descriptor Type Reference

| Descriptor | Java / Android type |
|---|---|
| `Z` | `boolean` |
| `B` | `byte` |
| `C` | `char` |
| `S` | `short` |
| `I` | `int` |
| `J` | `long` |
| `F` | `float` |
| `D` | `double` |
| `V` | `void` |
| `Lpackage/Class;` | Object / reference type |
| `[T` | Array of type `T` |

Arguments in descriptors can be written with or without spaces between them. `descriptor_to_androguard_format` ([quark/utils/tools.py:46-68]()) normalizes the format automatically when `RuleObject` is constructed.

**Diagram: How a descriptor is normalized at `RuleObject` creation**

```mermaid
flowchart LR
    RawDesc["api descriptor\n(may lack spaces between args)"]
    Check{"contains space?"}
    Norm["descriptor_to_androguard_format()\n(quark/utils/tools.py:46-68)"]
    Stored["self._api[n]['descriptor']\nstored on RuleObject"]

    RawDesc --> Check
    Check -->|"No"| Norm
    Check -->|"Yes"| Stored
    Norm --> Stored
```

Sources: [quark/core/struct/ruleobject.py:44-50](), [quark/utils/tools.py:46-68]()

### Where to Place the File

- **Using the official `quark-rules` collection:** Place the file in the appropriate category subdirectory under `~/.quark-engine/quark-rules/rules/`.
- **Custom rule directory:** Place the file anywhere and pass the path to the `-r` flag: `quark -a app.apk -r /path/to/my-rules/ -s`.
- **Single-rule analysis:** Pass the file path directly as the argument to `-s` or `-d`: `quark -a app.apk -s /path/to/my_rule.json`.

---

# Page: Scoring and Confidence

# Scoring and Confidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/quark.py](quark/core/quark.py)
- [quark/utils/colors.py](quark/utils/colors.py)
- [quark/utils/weight.py](quark/utils/weight.py)
- [tests/utils/test_weight.py](tests/utils/test_weight.py)

</details>



This page explains how quark-engine converts the binary pass/fail results of its five-stage analysis into a **per-rule confidence percentage** and a **per-APK threat level**. It covers the `Weight` class, the accumulation of `score_sum` and `weight_sum` across rules, and the thresholds that determine Low/Moderate/High risk.

For a description of what the five stages *are*, see [The Five-Stage Analysis Theory](#2.1). For the `score` and `label` fields in rule JSON files, see [Rules](#2.2). For how these values appear in output formats, see [Report Types](#5.1).

---

## Per-Rule Confidence

After `Quark.run(rule_obj)` completes, the result is stored in `rule_obj.check_item`, a list of five booleans — one per analysis stage. The confidence percentage for that rule is:

```
confidence = check_item.count(True) × 20%
```

Each stage that passes adds 20 percentage points. The value is always a multiple of 20, from 0% to 100%.

This calculation appears in both `generate_json_report` and `show_summary_report`:

[quark/core/quark.py:613-615]()
[quark/core/quark.py:705-706]()

**Confidence level table:**

| Stages Passed | Confidence | Meaning |
|---|---|---|
| 0 | 0% | No evidence found |
| 1 | 20% | Required permissions declared |
| 2 | 40% | At least one native API found in the APK |
| 3 | 60% | Both native APIs found |
| 4 | 80% | APIs called in the required sequence |
| 5 | 100% | Same register (data) passed between both APIs |

---

## Per-Rule Weight

Each rule in a JSON file carries a `score` field — a number representing the inherent severity of the behavior the rule describes.

After the five-stage check, a **weight** is computed by calling `rule_obj.get_score(conf)`, where `conf` is the integer count of passed stages (0–5). This scales the raw score according to how strongly the behavior was confirmed.

[quark/core/quark.py:615-617]()

The rule's full `score` value and the scaled `weight` serve different purposes:

| Variable | Source | Description |
|---|---|---|
| `score` | `rule_obj.score` | Raw severity score from the rule's JSON `score` field |
| `weight` | `rule_obj.get_score(conf)` | Score scaled by the number of stages passed (0–5) |

---

## Aggregate Accumulation

`Quark.generate_json_report(rule_obj)` and `Quark.show_summary_report(rule_obj)` both accumulate values across all rules analyzed for an APK:

[quark/core/quark.py:680-683]()
[quark/core/quark.py:719-722]()

```
QuarkAnalysis.score_sum  += score   # sum of all rules' base scores
QuarkAnalysis.weight_sum += weight  # sum of all rules' confidence-adjusted weights
```

`score_sum` therefore represents the total possible severity across all rules; `weight_sum` represents how much of that severity was actually confirmed.

---

## Threat Level: The `Weight` Class

**How `weight_sum` and `score_sum` map to a risk level:**

[quark/utils/weight.py:16-49]()

The `Weight` class takes the two accumulated values and computes a risk category by comparing `weight_sum` to four thresholds derived from `score_sum`:

**Threshold diagram:**

```mermaid
flowchart LR
    A["weight_sum"] --> B{"Compare to thresholds"}
    B --> T1["<= score_sum / 16\n(6.25%)"]
    B --> T2["<= score_sum / 8\n(12.5%)"]
    B --> T3["<= score_sum / 4\n(25%)"]
    B --> T4["<= score_sum / 2\n(50%)"]
    B --> T5["> score_sum / 2\n(>50%)"]
    T1 --> R1["Low Risk"]
    T2 --> R1
    T3 --> R2["Moderate Risk"]
    T4 --> R2
    T5 --> R3["High Risk"]
```

Sources: [quark/utils/weight.py:23-49]()

The two lowest bands both map to Low Risk, and the two middle bands both map to Moderate Risk, so there are effectively three output categories:

| `weight_sum` as fraction of `score_sum` | Risk Level | ANSI color |
|---|---|---|
| ≤ 12.5% | `Low Risk` | green |
| 12.5% – 50% | `Moderate Risk` | yellow |
| > 50% | `High Risk` | red |

The color is applied by `quark/utils/colors.py` using `green()`, `yellow()`, and `red()` respectively. When producing JSON output, the color escape codes are stripped:

[quark/core/quark.py:592-595]()

---

## End-to-End Data Flow

This diagram traces every value from rule file and analysis result through to the final threat level:

```mermaid
flowchart TD
    RuleJSON["rule JSON file\n(score field)"] --> RuleObject["RuleObject\n.score\n.check_item[0..4]\n.get_score(conf)"]
    APK["APK file"] --> QuarkRun["Quark.run(rule_obj)"]
    QuarkRun --> CheckItem["rule_obj.check_item\n[bool × 5]"]
    CheckItem --> ConfCalc["confidence %\n= count(True) × 20"]
    CheckItem --> ConfInt["conf = count(True)\n(integer 0–5)"]
    ConfInt --> GetScore["rule_obj.get_score(conf)\n=> weight"]
    RuleObject --> RawScore["score = rule_obj.score"]
    GetScore --> WeightSum["QuarkAnalysis.weight_sum\n+= weight"]
    RawScore --> ScoreSum["QuarkAnalysis.score_sum\n+= score"]
    WeightSum --> WeightClass["Weight(score_sum, weight_sum)\n.calculate()"]
    ScoreSum --> WeightClass
    WeightClass --> ThreatLevel["LEVEL_INFO\nLow / Moderate / High Risk"]
    ConfCalc --> JSONReport["generate_json_report()\n.confidence field"]
    ThreatLevel --> JSONReport2["get_json_report()\n.threat_level field"]
```

Sources: [quark/core/quark.py:580-683](), [quark/utils/weight.py:16-49]()

---

## Code Entity Reference

**Diagram: Key classes and their roles in scoring:**

```mermaid
classDiagram
    class Weight {
        +score_sum: float
        +weight_sum: float
        +calculate() str
    }
    class LEVEL_INFO {
        <<enumeration>>
        LOW = "Low Risk"
        Moderate = "Moderate Risk"
        High = "High Risk"
    }
    class QuarkAnalysis {
        +score_sum: float
        +weight_sum: float
        +json_report: list
    }
    class RuleObject {
        +score: int
        +check_item: list
        +get_score(conf) float
    }
    class Quark {
        +quark_analysis: QuarkAnalysis
        +run(rule_obj)
        +generate_json_report(rule_obj)
        +show_summary_report(rule_obj, threshold)
        +get_json_report() dict
    }
    Quark --> QuarkAnalysis
    Quark --> RuleObject
    Quark --> Weight
    Weight --> LEVEL_INFO
    QuarkAnalysis --> Weight : "score_sum, weight_sum"
```

Sources: [quark/utils/weight.py:10-49](), [quark/core/quark.py:580-722]()

---

## Threshold CLI Filtering

`show_summary_report` accepts an optional `threshold` argument. When set, a rule's row is only added to the summary table if its confidence meets or exceeds the threshold:

[quark/core/quark.py:711-717]()

This allows users to suppress low-confidence matches from the summary view without affecting the underlying score accumulation. The threshold is expressed as an integer (e.g., `60` to require at least stage 4 to pass).

---

# Page: User Guides

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This section covers all task-oriented documentation for users interacting with quark-engine. It describes how to invoke each interface, what each one does, and when to use it.

For conceptual background (five-stage analysis theory, rule format, scoring), see the [Core Concepts](#2) section. For internal architecture details aimed at contributors, see [Architecture](#4).

---

## Overview of User Entry Points

Quark-engine exposes four distinct interaction modes. Each is a separate entry point with a different use case:

| Interface | Command / Module | Use Case |
|---|---|---|
| `quark` CLI | `quark/cli.py` → `entry_point` | Batch analysis, report generation |
| `freshquark` CLI | `quark/freshquark.py` → `entry_point` | Download / update rule database |
| Quark Script API | `quark/script/__init__.py` | Programmatic, scriptable detection |
| `runFridaHook` | `quark/script/frida/` | Runtime dynamic instrumentation |
| `quark-agent` | `quark/agent/quarkAgent.py` → `entryPoint` | LLM-assisted natural language queries |

All three console scripts are registered in [setup.py:46-52]() via `entry_points`:

```
quark        → quark.cli:entry_point
freshquark   → quark.freshquark:entry_point
quark-agent  → quark.agent.quarkAgent:entryPoint
```

---

## Entry Point Relationships

**Diagram: User Entry Points and Their Backing Code**

```mermaid
flowchart TD
    subgraph "User Commands"
        fq["freshquark"]
        q["quark -a &lt;apk&gt; [options]"]
        qs["Python script\n(import quark.script)"]
        frida["runFridaHook\n(quark.script.frida)"]
        agent["quark-agent"]
    end

    subgraph "Entry Point Functions"
        fq_ep["quark/freshquark.py\nentry_point()"]
        q_ep["quark/cli.py\nentry_point()"]
        qs_ep["quark/script/__init__.py\nrunQuarkAnalysis()"]
        frida_ep["quark/script/frida/__init__.py\nrunFridaHook()"]
        agent_ep["quark/agent/quarkAgent.py\nentryPoint()"]
    end

    subgraph "Core Engine"
        quark_cls["quark/core/quark.py\nQuark"]
        parallel["quark/core/parallelquark.py\nParallelQuark"]
        rules["~/.quark-engine/quark-rules/rules/\n*.json"]
    end

    fq --> fq_ep
    q --> q_ep
    qs --> qs_ep
    frida --> frida_ep
    agent --> agent_ep

    fq_ep -->|"git clone / git pull"| rules
    q_ep -->|"Quark(apk, core_library)"| quark_cls
    q_ep -->|"ParallelQuark(..., num_of_process)"| parallel
    qs_ep --> quark_cls
    frida_ep -.->|"dynamic instrumentation"| quark_cls
    agent_ep -.->|"LLM tool calls"| quark_cls
    rules -->|"RuleObject(path, json_data)"| q_ep
```

Sources: [setup.py:46-52](), [quark/cli.py:1-30](), [quark/freshquark.py:1-20]()

---

## How the Interfaces Differ

**Diagram: Interface Selection by Workflow**

```mermaid
flowchart LR
    start["I want to..."]

    start --> A["Analyze an APK\nfrom the command line"]
    start --> B["Keep rule database\nup to date"]
    start --> C["Write a custom\ndetection script"]
    start --> D["Monitor API calls\nat runtime"]
    start --> E["Ask questions in\nnatural language"]

    A --> A1["quark -a apk -s\nquark -a apk -d\nquark -a apk -o out.json"]
    B --> B1["freshquark"]
    C --> C1["from quark.script import\nrunQuarkAnalysis, QuarkResult"]
    D --> D1["from quark.script.frida import\nrunFridaHook"]
    E --> E1["quark-agent\n(requires QuarkAgent extras)"]
```

Sources: [quark/cli.py:28-170](), [quark/freshquark.py:91-98](), [setup.py:22-27]()

---

## Interface Summary

### `freshquark` — Rule Download

`freshquark` is a thin wrapper around `git clone` / `git pull`. It populates `~/.quark-engine/quark-rules/` with the community rule set. It must be run before using the `quark` CLI with its default rule directory.

- Rules are stored at the path defined in `config.DIR_PATH` ([quark/config.py:9]())
- `HOME_DIR = ~/.quark-engine/`, `DIR_PATH = ~/.quark-engine/quark-rules/rules` ([quark/config.py:7-9]())
- Source repository: `https://github.com/quark-engine/quark-rules` ([quark/config.py:8]())

See [Rule Management with freshquark](#3.2) for full details.

---

### `quark` CLI — Batch Analysis

The `quark` CLI is the primary interface for running analysis against one or more APKs. It drives the `Quark` or `ParallelQuark` engine ([quark/cli.py:285-290]()), loads `RuleObject` instances from JSON files ([quark/cli.py:446-454]()), and dispatches output to one or more report formats.

Key option groups:

| Group | Options | Effect |
|---|---|---|
| APK input | `-a` | Path to APK file(s), required, accepts multiple |
| Report type | `-s`, `-d`, `-o`, `-w` | Summary, detail, JSON file, HTML web report |
| Rule selection | `-r`, `-s <label>`, `-d <label>` | Rule directory or filter by name/label |
| Filtering | `-t` | Minimum confidence threshold (20/40/60/80/100) |
| Extras | `-g`, `-c`, `-l`, `-C`, `-i`, `-p` | Call graphs, classification, label reports, comparison radar, method listing, permissions |
| Backend | `--core-library` | `androguard` (default), `rizin`, `radare2`, `shuriken` |
| Parallelism | `--multi-process N` | Use `ParallelQuark` with N worker processes |
| Rule generation | `--generate-rule` | Auto-generate rules from APK |

See [Command-Line Interface](#3.1) for full flag documentation and examples.

---

### Quark Script API — Programmatic Analysis

The script API exposes `runQuarkAnalysis`, `QuarkResult`, `Method`, `Behavior`, and manifest wrapper classes through `quark/script/__init__.py`. It is intended for writing reusable Python detection scripts rather than one-off CLI invocations.

See [Quark Script API](#3.3) for usage patterns and class documentation.

---

### `runFridaHook` — Dynamic Analysis

`quark/script/frida/` provides a `runFridaHook` function that attaches Frida to a running Android process, intercepts method calls at runtime, and returns `FridaResult` and `Behavior` objects. This complements the static analysis path by tracking actual runtime behavior.

See [Dynamic Analysis with Frida](#3.4) for setup and usage.

---

### `quark-agent` — LLM Interface

`quark-agent` is an optional component that wraps the analysis engine behind a Flask server and LangChain tool interface, allowing natural-language queries. It requires the `QuarkAgent` extras (`langchain`, `langchain-openai`, `flask`) defined in [setup.py:22-27]().

Install with:
```
pip install quark-engine[QuarkAgent]
```

See [QuarkAgent](#3.5) for configuration and invocation details.

---

## Typical Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant FQ as "freshquark\n(quark/freshquark.py)"
    participant GH as "github.com/quark-engine/quark-rules"
    participant CLI as "quark CLI\n(quark/cli.py)"
    participant E as "Quark\n(quark/core/quark.py)"
    participant R as "RuleObject\n(quark/core/struct/ruleobject.py)"

    U->>FQ: freshquark
    FQ->>GH: git clone / git pull
    GH-->>FQ: *.json rule files → ~/.quark-engine/quark-rules/rules/
    U->>CLI: quark -a sample.apk -s
    CLI->>R: RuleObject(path, json_data) for each *.json
    CLI->>E: Quark(apk, core_library)
    loop "for each rule"
        CLI->>E: Quark.run(rule_obj)
        E-->>CLI: confidence, results
    end
    CLI-->>U: summary table + threat level
```

Sources: [quark/cli.py:172-346](), [quark/freshquark.py:16-88](), [quark/config.py:7-9]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/core/quark.py](quark/core/quark.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This page documents every flag and option of the `quark` command-line tool: what each does, what arguments it accepts, and how options combine in practice. For information about downloading and updating the rule database, see [Rule Management with freshquark](#3.2). For the programmatic Python API, see [Quark Script API](#3.3). For output format details, see [Report Types](#5.1).

---

## Overview

The `quark` CLI is the primary user-facing interface to the analysis engine. It is defined in [quark/cli.py]() and registered as the `quark` console script in [setup.py:47-48](). At runtime it:

1. Loads one or more JSON rule files into `RuleObject` instances.
2. Constructs a `Quark` (or `ParallelQuark`) instance backed by the selected analysis library.
3. Iterates over rules, runs the five-stage analysis pipeline, and writes requested outputs.

The tool is built with [Click](https://click.palletsprojects.com/) and is invoked as:

```
quark [OPTIONS]
```

`-a / --apk` is the only required option. Everything else is optional.

Sources: [quark/cli.py:1-30](), [setup.py:46-52]()

---

## CLI Option Reference

The following table covers every option. Detailed explanations follow.

| Short | Long | Type | Default | Description |
|---|---|---|---|---|
| `-a` | `--apk` | `FILE` (repeatable) | — | **Required.** APK file(s) to analyze. |
| `-s` | `--summary` | `TEXT` (optional value) | — | Print summary report table. |
| `-d` | `--detail` | `TEXT` (optional value) | — | Print detail report. |
| `-o` | `--output` | `FILE` | — | Write full JSON report to a file. |
| `-w` | `--webreport` | `FILE` | — | Write HTML web report to a file. |
| `-r` | `--rule` | `PATH` | `~/.quark-engine/quark-rules/rules` | Path to rules directory or single rule file. |
| `-g` | `--graph` | `png` \| `json` | — | Generate call graph images/JSON. |
| `-c` | `--classification` | flag | `False` | Print rule classification table. |
| `-t` | `--threshold` | `100`\|`80`\|`60`\|`40`\|`20` | — | Filter output to rules at or above this confidence. |
| `-i` | `--list` | `all`\|`native`\|`custom` | — | List methods from the APK. |
| `-p` | `--permission` | flag | `False` | List Android permissions declared in the APK. |
| `-l` | `--label` | `max`\|`detailed` | — | Aggregate report grouped by rule labels. |
| `-C` | `--comparison` | flag | `False` | Radar-chart comparison across multiple APKs by label. |
| — | `--generate-rule` | `PATH` | — | Auto-generate rule stubs and write to directory. |
| — | `--core-library` | `androguard`\|`rizin`\|`radare2`\|`shuriken` | `androguard` | Analysis backend to use. |
| — | `--multi-process` | `INT ≥ 1` | `1` | Number of parallel worker processes. |

Sources: [quark/cli.py:29-151]()

---

## Option Details

### `-a / --apk` — APK File

Specifies the target APK. The option is `multiple=True` ([quark/cli.py:63]()), so it can be repeated to supply more than one APK. Multiple APKs are only meaningful when `-C / --comparison` is used. In all other modes only `apk[0]` is processed.

```bash
quark -a sample.apk -s
quark -a malware1.apk -a malware2.apk -C
```

---

### `-s / --summary` — Summary Report

Runs every matched rule through the five-stage pipeline and prints a single-line result per rule in a formatted table. The `Weight` class ([quark/utils/weight.py]()) calculates an overall threat level and total score, which are printed after the table.

The argument value controls which rules are run:

| Value | Behaviour |
|---|---|
| *(no value, used as flag)* | Runs all rules in the rule directory. |
| A label string (e.g., `network`) | Runs only rules whose `label` field contains that string. |
| A `.json` file path | Runs only that specific rule file. |

```bash
quark -a sample.apk -s                     # all rules
quark -a sample.apk -s network             # label filter
quark -a sample.apk -s /path/to/rule.json  # single rule
```

Sources: [quark/cli.py:29-36](), [quark/cli.py:329-351]()

---

### `-d / --detail` — Detail Report

Similar to `-s`, but prints a verbose per-rule breakdown that includes the matching parent method call chain. Accepts the same label/filename argument values as `-s`.

When combined with `-t`, only rules reaching the specified confidence level are printed.

```bash
quark -a sample.apk -d
quark -a sample.apk -d -t 80   # only rules with ≥ 80% confidence
```

Sources: [quark/cli.py:37-43](), [quark/cli.py:354-378]()

---

### `-o / --output` — JSON Report

Runs all rules and writes a structured JSON file. The report object returned by `Quark.get_json_report()` ([quark/core/quark.py:580-604]()) includes:

- `md5`, `apk_filename`, `size_bytes`
- `threat_level` (Low Risk / Moderate Risk / High Risk)
- `total_score`
- `crimes` — list of per-rule results

```bash
quark -a sample.apk -o report.json
```

Sources: [quark/cli.py:47-49](), [quark/cli.py:391-406]()

---

### `-w / --webreport` — Web Report

Generates an HTML file using `ReportGenerator` ([quark/webreport/generate.py]()). Must be combined with `-s` or `-d` to trigger rule evaluation first. The `.html` extension is appended automatically if omitted.

```bash
quark -a sample.apk -s -w report
# produces: report.html
```

Sources: [quark/cli.py:54-56](), [quark/cli.py:409-423]()

---

### `-r / --rule` — Rules Directory

Overrides the default rule path. The default is `config.DIR_PATH`, which resolves to `~/.quark-engine/quark-rules/rules` ([quark/config.py:9]()).

When pointing at a directory, `os.walk` is used to recursively collect all `.json` files ([quark/cli.py:188-193]()). When pointing at a single `.json` file, only that file is loaded.

```bash
quark -a sample.apk -s -r /my/custom/rules/
quark -a sample.apk -s -s /my/custom/rules/my_rule.json
```

Sources: [quark/cli.py:65-73](), [quark/config.py:7-9]()

---

### `-g / --graph` — Call Graph

Generates call graph outputs for every rule that produced a match (i.e., reached at least stage 4). The value selects the output format:

| Value | Output |
|---|---|
| `png` | PNG image files in a `call_graph_image/` directory (uses graphviz). |
| `json` | JSON representation of the call chain. |

When used as a bare flag without a value, defaults to `png` ([quark/cli.py:78-79]()).

```bash
quark -a sample.apk -s -g
quark -a sample.apk -s -g json
```

Sources: [quark/cli.py:75-82](), [quark/cli.py:350-351]()

---

### `-c / --classification` — Rule Classification

Prints a classification table grouping matched rules by category after `-s` or `-d`. Calls `Quark.show_rule_classification()` ([quark/core/quark.py]()).

```bash
quark -a sample.apk -s -c
```

Sources: [quark/cli.py:83-89](), [quark/cli.py:348-349]()

---

### `-t / --threshold` — Confidence Threshold

Filters output. Only rules with a confidence level at or above the given value are shown. Confidence increments are multiples of 20 (one per passed stage), so the only valid values are `20`, `40`, `60`, `80`, and `100`.

```bash
quark -a sample.apk -s -t 100   # only fully-matched rules
quark -a sample.apk -d -t 60
```

Sources: [quark/cli.py:97-101]()

---

### `-i / --list` — List Methods

Enumerates methods found in the APK without running any rules. Output is printed to stdout, one fully-qualified method signature per line.

| Value | What is listed |
|---|---|
| `all` | All methods (`apkinfo.all_methods`) |
| `native` | Android SDK / native API calls (`apkinfo.android_apis`) |
| `custom` | App-defined methods (`apkinfo.custom_methods`) |

```bash
quark -a sample.apk -i native
```

Sources: [quark/cli.py:98-103](), [quark/cli.py:425-435]()

---

### `-p / --permission` — List Permissions

Prints all Android permissions declared in the APK manifest, one per line. Uses `apkinfo.permissions`.

```bash
quark -a sample.apk -p
```

Sources: [quark/cli.py:105-110](), [quark/cli.py:437-439]()

---

### `-l / --label` — Label-Based Report

Aggregates rule results by their `label` field rather than showing per-rule rows. Two display modes:

| Value | Description |
|---|---|
| `max` | For each label, shows the maximum confidence across all rules with that label. |
| `detailed` | Shows every confidence value per label. |

After running, reports how many labels have a maximum confidence ≥ 80%.

```bash
quark -a sample.apk -l max
quark -a sample.apk -l detailed
```

Sources: [quark/cli.py:112-117](), [quark/cli.py:292-327]()

---

### `-C / --comparison` — Radar Chart Comparison

Compares multiple APKs against each other on a radar chart, using label-based max confidence values. Requires two or more `-a` arguments.

On invocation, an interactive label selection menu appears (via `select_label_menu` in [quark/utils/graph.py]()). The user selects 5–15 labels, then `show_comparison_graph` renders a plotly radar chart.

```bash
quark -a malware1.apk -a malware2.apk -a malware3.apk -C
```

Sources: [quark/cli.py:119-124](), [quark/cli.py:212-283]()

---

### `--generate-rule` — Rule Generation

Invokes `RuleGeneration` ([quark/rulegeneration.py]()) to automatically generate rule stubs from the APK's API call patterns. The argument is the output directory path.

When combined with `-w`, also generates an HTML web editor for reviewing the generated rules.

```bash
quark -a sample.apk --generate-rule ./generated_rules/
quark -a sample.apk --generate-rule ./generated_rules/ -w rules_report
```

Sources: [quark/cli.py:127-131](), [quark/cli.py:380-389]()

---

### `--core-library` — Analysis Backend

Selects which backend library powers the `Quark` engine. The choice is passed as a string to `Quark.__init__` ([quark/core/quark.py:49-66]()), which instantiates the appropriate `BaseApkinfo` subclass.

| Value | Class instantiated | Notes |
|---|---|---|
| `androguard` | `AndroguardImp` | Default. Pure Python, no external tools required. |
| `rizin` | `RizinImp` | Requires `rizin` installed system-wide. |
| `radare2` | `R2Imp` | Requires `radare2` installed system-wide. |
| `shuriken` | `ShurikenImp` | Requires the Shuriken-Analyzer Python binding. |

```bash
quark -a sample.apk -s --core-library rizin
quark -a sample.apk -s --core-library androguard  # default
```

For trade-offs between backends, see [APK Info Backend Layer](#4.2).

Sources: [quark/cli.py:133-142](), [quark/core/quark.py:49-66]()

---

### `--multi-process` — Parallel Analysis

When set to a value greater than 1, analysis is delegated to `ParallelQuark` instead of `Quark` ([quark/cli.py:286-290]()). `ParallelQuark` distributes rules across worker processes using `apply_rules()`, then collects results.

The recommended upper bound is one fewer than the number of available CPU cores to avoid memory exhaustion. The option enforces a minimum of 1 (`click.IntRange(min=1)`).

```bash
quark -a sample.apk -s --multi-process 4
```

Sources: [quark/cli.py:143-151](), [quark/cli.py:286-290]()

---

## Internal Execution Flow

The following diagram maps CLI options to the internal code paths they activate inside `entry_point`.

**Diagram: CLI option → internal code path**

```mermaid
flowchart TD
    A["-a / --apk"] --> B["Quark(apk, core_library)\nor ParallelQuark"]
    B --> C["apkinfo: AndroguardImp / RizinImp\n/ R2Imp / ShurikenImp"]

    R["-r / --rule"] --> RL["os.walk(rule)\n→ update_rule_buffer()\n→ RuleObject list"]
    RL --> B

    S["-s / --summary"] --> SR["Quark.run(rule_obj)\nQuark.show_summary_report()\nWeight.calculate()"]
    D["-d / --detail"] --> DR["Quark.run(rule_obj)\nQuark.show_detail_report()"]
    O["-o / --output"] --> OR["Quark.generate_json_report()\nQuark.get_json_report()\njson.dump()"]
    W["-w / --webreport"] --> WR["ReportGenerator.get_analysis_report_html()"]
    G["-g / --graph"] --> GR["Quark.show_call_graph(graph)"]
    C2["-c / --classification"] --> CR["Quark.show_rule_classification()"]
    T["-t / --threshold"] --> TR["filters rule_checker_list\nbefore show_detail_report"]
    I["-i / --list"] --> IR["apkinfo.all_methods\napkinfo.android_apis\napkinfo.custom_methods"]
    P["-p / --permission"] --> PR["apkinfo.permissions"]
    L["-l / --label"] --> LR["Quark.show_label_report()"]
    COMP["-C / --comparison"] --> COMPR["select_label_menu()\nshow_comparison_graph()"]
    GEN["--generate-rule"] --> GENR["RuleGeneration.generate_rule()"]
    MP["--multi-process N"] --> B2["ParallelQuark(apk, core_library, N)"]
```

Sources: [quark/cli.py:152-443]()

---

## Option Compatibility Matrix

Not all options can be combined freely. The table below summarises which combinations are meaningful.

| Option | Requires | Incompatible with | Notes |
|---|---|---|---|
| `-s` | `-a` | — | Can stack with `-g`, `-c`, `-t`, `-w` |
| `-d` | `-a` | — | Can stack with `-g`, `-c`, `-t` |
| `-w` | `-s` or `-d` | — | Without `-s`/`-d` no data is generated |
| `-g` | `-s` or `-d` | — | Only produces output after stage-4 matches |
| `-c` | `-s` or `-d` | — | — |
| `-t` | `-s` or `-d` | — | — |
| `-l` | `-a` | `-s`, `-d` | Runs its own rule loop |
| `-C` | Multiple `-a` | `-s`, `-d` | Runs its own rule loop; needs ≥ 2 APKs |
| `--generate-rule` | `-a` | `-s`, `-d` | Runs `RuleGeneration`, not `Quark.run()` |
| `-i` | `-a` | — | No rule loading needed |
| `-p` | `-a` | — | No rule loading needed |
| `--multi-process N` | `-a` | — | Works with `-s`, `-d`, `-o` |

---

## Rule Loading Logic

Before any analysis, rules are collected and filtered. The following diagram shows this process.

**Diagram: Rule loading and filtering in `entry_point`**

```mermaid
flowchart TD
    A["CLI invoked"] --> B{"rule_filter = summary or detail value"}
    B -->|"ends with .json"| C["rule_path_list = [rule_filter]\n(single file)"]
    B -->|"not .json"| D["os.walk(rule)\ncollect all *.json files"]
    C --> E["update_rule_buffer(rule_buffer_list, rule_path_list)\n→ RuleObject per file"]
    D --> E
    E --> F{"rule_filter is a label string?"}
    F -->|"yes"| G["rule_checker_list = rules where\nlabel contains rule_filter"]
    F -->|"no"| H["rule_checker_list = rule_buffer_list (all)"]
    G --> I["Analysis loop"]
    H --> I
```

Sources: [quark/cli.py:172-210](), [quark/cli.py:446-454]()

---

## Example Workflows

### Minimal scan with summary output

```bash
quark -a sample.apk -s
```

Runs all rules from `~/.quark-engine/quark-rules/rules`, prints a summary table, and displays the overall threat level.

### Summary filtered by label and confidence

```bash
quark -a sample.apk -s network -t 80
```

Runs only rules tagged with the `network` label, and prints only those reaching ≥ 80% confidence.

### Full analysis with all output formats

```bash
quark -a sample.apk -s -o report.json -w report.html -g png
```

Produces a terminal summary table, a JSON report file, an HTML web report, and PNG call-graph images.

### Detail report with a custom rule set and alternative backend

```bash
quark -a sample.apk -d -r ./my_rules/ --core-library rizin
```

### Multi-process scan with JSON output

```bash
quark -a large_sample.apk -o report.json --multi-process 8
```

### Comparison radar chart across three samples

```bash
quark -a a.apk -a b.apk -a c.apk -C
```

Prompts for label selection and renders an interactive radar chart via plotly.

### List all native API calls in an APK

```bash
quark -a sample.apk -i native
```

### Generate rule stubs and preview in browser

```bash
quark -a sample.apk --generate-rule ./new_rules/ -w rule_preview.html
```

Sources: [.github/workflows/smoke_test.yml:83-98](), [quark/cli.py:152-443]()

---

## Configuration and Defaults

| Config symbol | Location | Value |
|---|---|---|
| `HOME_DIR` | [quark/config.py:7]() | `~/.quark-engine/` |
| `DIR_PATH` | [quark/config.py:9]() | `~/.quark-engine/quark-rules/rules` |
| `SOURCE` | [quark/config.py:8]() | `https://github.com/quark-engine/quark-rules` |

The default rule path (`DIR_PATH`) is populated by running `freshquark` (see [Rule Management with freshquark](#3.2)). If the directory does not exist when `quark` runs, it will not find any rules and the rule list will be empty.

Sources: [quark/config.py:1-13](), [quark/cli.py:70-71]()

---

# Page: Rule Management with freshquark

# Rule Management with freshquark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This page documents the `freshquark` command: what it does, how it manages the quark-rules repository on disk, and how to point `quark` at a custom rule directory. For details on the JSON structure of individual rule files, see [Rules](#2.2). For how the `quark` CLI consumes rules during analysis, see [Command-Line Interface](#3.1).

---

## Overview

`freshquark` is a standalone CLI entry point that keeps a local copy of the [quark-rules](https://github.com/quark-engine/quark-rules) repository up to date. It uses `git` to either clone the repository on first run or pull the latest changes on subsequent runs. The downloaded rules are stored in a well-known directory under the user's home folder, which the `quark` CLI reads by default.

---

## Storage Layout

All persistent data for quark-engine lives under a single base directory defined in `quark/config.py`.

| Config constant | Resolved value | Purpose |
|---|---|---|
| `HOME_DIR` | `~/.quark-engine/` | Base directory for all quark-engine data |
| `SOURCE` | `https://github.com/quark-engine/quark-rules` | Upstream Git repository URL |
| `DIR_PATH` | `~/.quark-engine/quark-rules/rules` | Directory scanned for `.json` rule files |

Sources: [quark/config.py:1-13]()

The `quark-rules` repository is cloned into `~/.quark-engine/quark-rules/`. The actual rule `.json` files live one level deeper in the `rules/` subdirectory, which is what `DIR_PATH` points at.

**Directory structure after `freshquark`:**

```
~/.quark-engine/
└── quark-rules/          ← git repository root (cloned/pulled by freshquark)
    └── rules/            ← DIR_PATH: scanned for *.json rule files
        ├── sendLocation.json
        ├── accessCallLog.json
        └── ...
```

---

## How `freshquark` Works

**Flowchart: `freshquark` execution logic**

```mermaid
flowchart TD
    A["entry_point()"] --> B["print source URL from config.SOURCE"]
    B --> C["download()"]
    C --> D{"os.path.isdir(config.DIR_PATH)?"}
    D -->|"No (first run)"| E["subprocess.run: git clone SOURCE into HOME_DIR/quark-rules"]
    D -->|"Yes (already exists)"| F["subprocess.run: git -C HOME_DIR/quark-rules pull"]
    E --> G{"returncode == 0?"}
    F --> H{"returncode == 0?"}
    G -->|"yes"| I["print_success: download complete"]
    G -->|"FileNotFoundError"| J["print_warning: git not found"]
    G -->|"CalledProcessError"| K{"stderr contains 'unable to access'?"}
    H -->|"yes"| L["print_success: rules saved at DIR_PATH"]
    H -->|"CalledProcessError"| M{"stderr contains 'unable to access'?"}
    K -->|"yes"| N["print_warning: network unavailable"]
    M -->|"yes"| N
```

Sources: [quark/freshquark.py:16-98]()

### Entry point

`freshquark` is registered as a console script in `setup.py`:

```
"freshquark=quark.freshquark:entry_point"
```

Sources: [setup.py:48-49]()

The `entry_point()` function prints the source URL from `config.SOURCE`, then calls `download()`.

Sources: [quark/freshquark.py:91-98]()

### First run — `git clone`

When `config.DIR_PATH` does not yet exist on disk, `download()` invokes:

```
git clone https://github.com/quark-engine/quark-rules ~/.quark-engine/quark-rules
```

Sources: [quark/freshquark.py:23-54]()

The clone destination is built from `config.HOME_DIR` with `quark-rules` appended — not from `config.DIR_PATH` directly — because the repository root sits one level above the `rules/` subdirectory.

### Subsequent runs — `git pull`

When `config.DIR_PATH` already exists, `download()` invokes:

```
git -C ~/.quark-engine/quark-rules pull
```

Sources: [quark/freshquark.py:55-88]()

On success, it prints the resolved `config.DIR_PATH` and the expected argument format for referencing individual rules.

### Error handling

| Error condition | Handling |
|---|---|
| `git` not found on `PATH` | `FileNotFoundError` caught; `print_warning` emitted |
| Network unavailable (stderr contains `"unable to access"`) | `subprocess.CalledProcessError` caught; `print_warning` with retry advice |

Sources: [quark/freshquark.py:41-88]()

---

## Code Entity Map

**Diagram: freshquark module relationships**

```mermaid
graph TD
    EP["entry_point()\nquark/freshquark.py:91-98"] --> DL["download()\nquark/freshquark.py:16-88"]
    DL --> CFG_HOME["config.HOME_DIR\n~/.quark-engine/"]
    DL --> CFG_DIR["config.DIR_PATH\n~/.quark-engine/quark-rules/rules"]
    DL --> CFG_SRC["config.SOURCE\nhttps://github.com/quark-engine/quark-rules"]
    CFG_HOME --> REPO["quark-rules git repo\n~/.quark-engine/quark-rules/"]
    REPO --> RULES["*.json rule files\n~/.quark-engine/quark-rules/rules/"]
    CFG_DIR -.->|"default value of -r flag"| CLI["quark CLI -r option\nquark/cli.py:66-73"]
```

Sources: [quark/freshquark.py:1-102](), [quark/config.py:1-13](), [quark/cli.py:66-73]()

---

## Using Rules with the `quark` CLI

The `quark` CLI's `-r` / `--rule` option defaults to `config.DIR_PATH`:

```
-r, --rule PATH   Rules directory  [default: ~/.quark-engine/quark-rules/rules]
```

Sources: [quark/cli.py:66-73]()

After running `freshquark`, the default is ready to use with no additional flags:

```bash
quark -a sample.apk -s
```

### Pointing `quark` at a custom rule directory

Pass any directory containing `.json` rule files to `-r`:

```bash
quark -a sample.apk -s -r /path/to/my-rules/
```

You can also pass a single rule file directly to `-s` or `-d` by specifying its path ending in `.json`:

```bash
quark -a sample.apk -s /path/to/my-rules/sendLocation.json
```

When a `.json`-suffixed string is given to `-s` or `-d`, the CLI treats it as a single rule path rather than a label or keyword filter. If the file is not found, it prints a warning with the expected path format using `config.DIR_PATH`.

Sources: [quark/cli.py:171-193]()

---

## Prerequisites

`freshquark` relies on `git` being available on the system `PATH`. It does not bundle or install `git`. If `git` is missing, a `FileNotFoundError` is raised and the command prints a warning.

Beyond `git`, no additional dependencies are required by `freshquark` itself. The quark-engine package dependencies (androguard, rzpipe, etc.) are documented in [Installation](#1.1).

Sources: [quark/freshquark.py:41-43]()

---

## Typical Workflow

```mermaid
sequenceDiagram
    actor "User"
    participant "freshquark"
    participant "config.py"
    participant "GitHub"
    participant "quark CLI"

    "User"->>"freshquark": freshquark
    "freshquark"->>"config.py": read HOME_DIR, DIR_PATH, SOURCE
    "freshquark"->>"freshquark": os.path.isdir(DIR_PATH)?
    alt "First run"
        "freshquark"->>"GitHub": git clone SOURCE
        "GitHub"-->>"freshquark": quark-rules repository
    else "Subsequent run"
        "freshquark"->>"GitHub": git pull
        "GitHub"-->>"freshquark": latest commits
    end
    "freshquark"->>"User": print_success with DIR_PATH
    "User"->>"quark CLI": quark -a sample.apk -s
    "quark CLI"->>"config.py": read DIR_PATH (default for -r)
    "quark CLI"->>"quark CLI": walk DIR_PATH for *.json files
    "quark CLI"->>"User": analysis output
```

Sources: [quark/freshquark.py:16-98](), [quark/cli.py:66-73](), [quark/cli.py:186-193]()

---

# Page: Quark Script API

# Quark Script API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)
- [quark/script/__init__.py](quark/script/__init__.py)
- [tests/script/test_script.py](tests/script/test_script.py)

</details>



The Quark Script API is the programmatic scripting interface to the Quark analysis engine. It is defined in [quark/script/__init__.py]() and allows analysts to write custom Python scripts that run rule-based analysis, inspect detected behaviors, traverse cross-references, and interrogate the `AndroidManifest.xml` of a target APK — all without using the CLI.

This page covers the public API surface of `quark/script/__init__.py`. For the underlying analysis engine that powers these calls, see [4.1](#4.1). For the CLI interface, see [3.1](#3.1). For dynamic analysis with Frida, see [3.4](#3.4).

---

## Overview

**Title: Quark Script API — module-level object relationships**

```mermaid
graph TD
    subgraph "quark/script/__init__.py"
        runQuarkAnalysis["runQuarkAnalysis()"]
        findMethodInAPK["findMethodInAPK()"]
        checkMethodCalls["checkMethodCalls()"]
        findMethodImpls["findMethodImpls()"]
        isMethodReturnAlwaysTrue["isMethodReturnAlwaysTrue()"]
        getActivities["getActivities()"]
        getReceivers["getReceivers()"]
        getApplication["getApplication()"]
        getProviders["getProviders()"]

        Ruleset["Ruleset"]
        DefaultRuleset["DefaultRuleset"]
        QuarkResult["QuarkResult"]
        Behavior["Behavior"]
        Method["Method"]
        Application["Application"]
        Activity["Activity"]
        Receiver["Receiver"]
        Provider["Provider"]

        DEFAULT_RULESET["DEFAULT_RULESET\n(singleton DefaultRuleset)"]
    end

    subgraph "quark/core"
        QuarkClass["Quark\n(quark/core/quark.py)"]
        RuleObject["RuleObject\n(quark/core/struct/ruleobject.py)"]
        MethodObject["MethodObject\n(quark/core/struct/methodobject.py)"]
        QuarkAnalysis["QuarkAnalysis\n(quark/core/analysis.py)"]
    end

    runQuarkAnalysis -->|"creates"| QuarkResult
    runQuarkAnalysis -->|"accepts"| RuleObject
    QuarkResult -->|"holds ref to"| QuarkClass
    QuarkResult -->|"stores result from"| QuarkAnalysis
    QuarkResult -->|"exposes"| Behavior
    Behavior -->|"holds"| Method
    Method -->|"wraps"| MethodObject
    Ruleset -->|"loads"| RuleObject
    DefaultRuleset -->|"extends"| Ruleset
    DEFAULT_RULESET -->|"instance of"| DefaultRuleset

    getActivities --> Activity
    getReceivers --> Receiver
    getApplication --> Application
    getProviders --> Provider
```

Sources: [quark/script/__init__.py:1-50](), [quark/script/__init__.py:461-599]()

---

## Rule Loading

Before running analysis, a rule must be loaded as a `RuleObject`. The script API provides two classes for this.

### `Ruleset`

[quark/script/__init__.py:27-43]()

`Ruleset(ruleFolder)` loads JSON rule files by exact filename from a directory. Accessing `ruleset["00068.json"]` loads and returns the corresponding `RuleObject`. Results are cached internally via `functools.lru_cache`.

```
ruleset = Ruleset("path/to/rules")
rule = ruleset["00068.json"]
```

A `KeyError` is raised if the file does not exist or does not end with `.json`.

### `DefaultRuleset`

[quark/script/__init__.py:46-51]()

`DefaultRuleset` extends `Ruleset` and accepts integer keys, automatically zero-padding them to a five-digit filename:

```
ruleset = DefaultRuleset("path/to/rules")
rule = ruleset[68]   # loads "00068.json"
```

### `DEFAULT_RULESET`

[quark/script/__init__.py:51]()

A module-level singleton `DEFAULT_RULESET` is created automatically, pointing to the `rules/` subdirectory of the quark-rules directory configured in `quark/config.py`. Scripts can use this directly:

```
from quark.script import DEFAULT_RULESET
rule = DEFAULT_RULESET[68]
```

| Class | Key type | Filename format | Source |
|---|---|---|---|
| `Ruleset` | `str` | exact filename | [quark/script/__init__.py:27-43]() |
| `DefaultRuleset` | `int` or `str` | zero-padded to `{n:05}.json` | [quark/script/__init__.py:46-51]() |

Sources: [quark/script/__init__.py:27-51]()

---

## `runQuarkAnalysis`

[quark/script/__init__.py:588-599]()

This is the primary entry point for running rule-based analysis in a script.

```
runQuarkAnalysis(samplePath: PathLike, ruleInstance: RuleObject) -> QuarkResult
```

Internally it:
1. Retrieves (or creates and caches) a `Quark` instance for the given `samplePath` via `_getQuark`.
2. Wraps it in a `QuarkResult`, which calls `quark.run(ruleInstance)` and captures the resulting `QuarkAnalysis` state.
3. Resets the `Quark` object's `quark_analysis` to a fresh `QuarkAnalysis()` so the same `Quark` instance can be reused by subsequent calls.

The `_getQuark` function ([quark/script/__init__.py:22-24]()) is decorated with `@functools.lru_cache`, so repeated calls with the same APK path return the same `Quark` instance without re-parsing the APK. This is the primary performance optimization when a single script runs multiple rules against one sample.

**Title: runQuarkAnalysis execution flow**

```mermaid
sequenceDiagram
    participant Script
    participant runQuarkAnalysis
    participant _getQuark
    participant Quark
    participant QuarkResult

    Script->>runQuarkAnalysis: "runQuarkAnalysis(samplePath, ruleInstance)"
    runQuarkAnalysis->>_getQuark: "samplePath (lru_cache)"
    _getQuark-->>runQuarkAnalysis: "Quark instance (cached)"
    runQuarkAnalysis->>QuarkResult: "QuarkResult(quark, ruleInstance)"
    QuarkResult->>Quark: "quark.run(ruleInstance)"
    Quark-->>QuarkResult: "quark.quark_analysis populated"
    QuarkResult->>QuarkResult: "store innerObj = quark.quark_analysis"
    QuarkResult->>Quark: "quark.quark_analysis = QuarkAnalysis() (reset)"
    QuarkResult-->>runQuarkAnalysis: "QuarkResult instance"
    runQuarkAnalysis-->>Script: "QuarkResult"
```

Sources: [quark/script/__init__.py:22-24](), [quark/script/__init__.py:461-469](), [quark/script/__init__.py:588-599]()

---

## `QuarkResult`

[quark/script/__init__.py:461-585]()

`QuarkResult` is the object returned by `runQuarkAnalysis`. It exposes the analysis result and provides higher-level querying methods.

### Properties

| Property / Method | Return type | Description |
|---|---|---|
| `behaviorOccurList` | `List[Behavior]` | All detected behavior occurrences that passed Stage 5 (same register check). Lazily computed via `@functools.cached_property`. |
| `getAllStrings()` | `List[str]` | All string literals found in the APK. |
| `isHardcoded(argument)` | `bool` | Returns `True` if `argument` appears verbatim in the APK's string pool. |
| `getMethodXrefTo(method)` | `List[Tuple[Method, int]]` | All methods called by `method`, with bytecode offsets. |
| `getMethodXrefFrom(method)` | `List[Method]` | All methods that call `method`. |
| `findMethodInCaller(callerMethod, targetMethod)` | `List[Method]` | Finds occurrences of `targetMethod` inside `callerMethod`'s call graph. Accepts either `List[str]` (`[className, methodName, descriptor]`) or `Method` instances. |

### `behaviorOccurList` detail

[quark/script/__init__.py:471-496]()

This property iterates `quark_analysis.call_graph_analysis_list` (populated during Stage 5) and constructs a `Behavior` object for each entry. Each `Behavior` contains:
- `methodCaller` — the parent method in which both APIs appear
- `firstAPI` — the first rule API call
- `secondAPI` — the second rule API call

### `findMethodInCaller`

[quark/script/__init__.py:537-585]()

Looks up `callerMethod` in the APK, then walks its `getXrefTo()` list to find calls matching `targetMethod`. Returns a list of `Method` instances (each with `targetMethod` set on it, enabling `getArguments()` to resolve correctly).

Sources: [quark/script/__init__.py:461-585]()

---

## `Behavior`

[quark/script/__init__.py:323-458]()

Represents one detected occurrence of the two-API sequence defined in a rule, within a specific caller method.

### Attributes

| Attribute | Type | Description |
|---|---|---|
| `methodCaller` | `Method` | The method containing both API calls |
| `firstAPI` | `Method` | First API call (matches `rule.api[0]`) |
| `secondAPI` | `Method` | Second API call (matches `rule.api[1]`) |

### Methods

| Method | Signature | Description |
|---|---|---|
| `hasString` | `(pattern: str, isRegex=False) -> List[str]` | Checks if any argument value of either API call contains `pattern`. Returns matched strings. |
| `hasUrl` | `() -> List[str]` | Convenience wrapper over `hasString` using `URL_REGEX`. Returns detected URLs. |
| `getParamValues` | `() -> List[Any]` | Returns the argument values passed to `secondAPI`. |
| `isArgFromMethod` | `(targetMethod: List[str]) -> bool` | Returns `True` if any argument of `secondAPI` was produced by a call to `targetMethod`. |
| `getMethodsInArgs` | `() -> List[Method]` | Returns all methods whose return values flow into `secondAPI`'s arguments. |

All methods internally call `quark._evaluate_method(methodCaller.innerObj)` to get the register usage table, then apply `Quark.findMethodCallPairs` or `iteratePriorCalls` to extract argument provenance.

Sources: [quark/script/__init__.py:323-458]()

---

## `Method`

[quark/script/__init__.py:174-321]()

A wrapper around `MethodObject` that adds cross-reference traversal and argument extraction capabilities.

### Properties

| Property | Type | Description |
|---|---|---|
| `fullName` | `str` | Full Smali-style signature: `Lclass/Name; methodName descriptor` |
| `className` | `str` | Class portion of the full name |
| `methodName` | `str` | Method name |
| `descriptor` | `str` | Parameter/return type descriptor |

Attributes not explicitly defined on `Method` are forwarded to the underlying `MethodObject` via `__getattr__`.

### Methods

| Method | Signature | Description |
|---|---|---|
| `getXrefTo` | `() -> List[Tuple[Method, int]]` | Delegates to `QuarkResult.getMethodXrefTo(self)` |
| `getXrefFrom` | `() -> List[Method]` | Delegates to `QuarkResult.getMethodXrefFrom(self)` |
| `getArguments` | `() -> List[Any]` | Extracts the argument values passed to this method at its call site. Behavior depends on context (see below). |
| `findSuperclassHierarchy` | `() -> List[str]` | Returns a list of superclass names walking up to (but not including) `Ljava/lang/Object;`. |

### `getArguments` context rules

[quark/script/__init__.py:212-271]()

The result depends on how the `Method` was created:

- **If `behavior` is set** (the `Method` is one of `firstAPI` / `secondAPI` inside a `Behavior`): uses `Quark.findMethodCallPairs` on the parent caller's usage table to locate the specific call.
- **If `quark` and `targetMethod` are set** (created via `findMethodInCaller` or `findMethodInAPK`): evaluates the caller's bytecode and searches for a call matching `targetMethod`.
- Returns `[]` if no matching call is found.

Sources: [quark/script/__init__.py:174-321]()

---

## Manifest Wrapper Classes

These classes wrap XML elements parsed from `AndroidManifest.xml`. Each internally reads attributes in the `http://schemas.android.com/apk/res/android` namespace.

**Title: Manifest wrapper class hierarchy and factory functions**

```mermaid
graph LR
    subgraph "Factory functions (quark/script/__init__.py)"
        getApplication["getApplication(samplePath)"]
        getActivities["getActivities(samplePath)"]
        getReceivers["getReceivers(samplePath)"]
        getProviders["getProviders(samplePath)"]
    end

    subgraph "Wrapper classes"
        Application["Application\n.isDebuggable()"]
        Activity["Activity\n.hasIntentFilter()\n.isExported()"]
        Receiver["Receiver\n.hasIntentFilter()\n.isExported()"]
        Provider["Provider\n.isExported()"]
    end

    subgraph "APK Backend"
        apkinfo_application["apkinfo.application\n(XMLElement)"]
        apkinfo_activities["apkinfo.activities\n(List[XMLElement])"]
        apkinfo_receivers["apkinfo.receivers\n(List[XMLElement])"]
        apkinfo_providers["apkinfo.providers\n(List[XMLElement])"]
    end

    getApplication --> apkinfo_application --> Application
    getActivities --> apkinfo_activities --> Activity
    getReceivers --> apkinfo_receivers --> Receiver
    getProviders --> apkinfo_providers --> Provider
```

### `Application`

[quark/script/__init__.py:54-78]()

| Method | Returns | Description |
|---|---|---|
| `isDebuggable()` | `bool` | `True` if `android:debuggable="true"` is set on the `<application>` element |
| `__str__` | `str` | Value of `android:label` |

### `Activity`

[quark/script/__init__.py:81-110]()

| Method | Returns | Description |
|---|---|---|
| `hasIntentFilter()` | `bool` | `True` if any `<intent-filter>` child element exists |
| `isExported()` | `bool` | Value of `android:exported`; defaults to `hasIntentFilter()` if the attribute is absent |
| `__str__` | `str` | Value of `android:name` |

### `Receiver`

[quark/script/__init__.py:112-149]()

Identical interface to `Activity`. The `isExported()` default follows the Android documentation: defaults to `True` if any `<intent-filter>` is present, `False` otherwise.

### `Provider`

[quark/script/__init__.py:152-172]()

| Method | Returns | Description |
|---|---|---|
| `isExported()` | `bool` | Raw value of `android:exported` (may be `None` if unset) |
| `__str__` | `str` | Value of `android:name` |

Sources: [quark/script/__init__.py:54-172](), [quark/script/__init__.py:602-647]()

---

## Standalone Utility Functions

These functions operate on an APK path directly without requiring a rule.

### `findMethodInAPK`

[quark/script/__init__.py:650-693]()

```
findMethodInAPK(samplePath, targetMethod: List[str]) -> List[Method]
```

Finds all methods in the APK that call `targetMethod`. `targetMethod` is a three-element list `[className, methodName, descriptor]`. Returns `Method` instances where each has `quark` and `targetMethod` set to support `getArguments()`.

### `checkMethodCalls`

[quark/script/__init__.py:696-732]()

```
checkMethodCalls(samplePath, targetMethod, checkMethods: List[Tuple[str,str,str]]) -> bool
```

Returns `True` if any method from `checkMethods` appears in the direct callees (`lowerfunc`) of `targetMethod`. Useful for checking whether a specific method body invokes any of a set of sensitive APIs.

### `findMethodImpls`

[quark/script/__init__.py:735-771]()

```
findMethodImpls(samplePath, targetMethod: List[str]) -> List[Method]
```

Finds all concrete implementations of `targetMethod` in the APK. Walks the subclass relationships from the given class name downward and collects all methods matching the given name and descriptor. Useful for finding implementations of interface or abstract methods.

### `isMethodReturnAlwaysTrue`

[quark/script/__init__.py:774-819]()

```
isMethodReturnAlwaysTrue(samplePath, targetMethod: List[str]) -> bool
```

Returns `True` if the method's last two instructions are `const/4 v, 1` followed by `return v` — indicating the method unconditionally returns `true`. The descriptor must end with `)Z` (boolean return) or the function immediately returns `False`.

### Summary table

| Function | Input | Output | Description |
|---|---|---|---|
| `runQuarkAnalysis` | `samplePath`, `RuleObject` | `QuarkResult` | Run five-stage analysis |
| `findMethodInAPK` | `samplePath`, `[cls, name, desc]` | `List[Method]` | Find callers of a method |
| `checkMethodCalls` | `samplePath`, target, check list | `bool` | Check if any of a set of methods are called |
| `findMethodImpls` | `samplePath`, `[cls, name, desc]` | `List[Method]` | Find subclass implementations |
| `isMethodReturnAlwaysTrue` | `samplePath`, `[cls, name, desc]` | `bool` | Detect unconditional `return true` |
| `getActivities` | `samplePath` | `List[Activity]` | Activities from manifest |
| `getReceivers` | `samplePath` | `List[Receiver]` | Receivers from manifest |
| `getApplication` | `samplePath` | `Application` | Application element from manifest |
| `getProviders` | `samplePath` | `List[Provider]` | Providers from manifest |

Sources: [quark/script/__init__.py:588-819]()

---

## Typical Script Patterns

### Pattern 1: Detect a rule and inspect matching behaviors

```
from quark.script import runQuarkAnalysis, Ruleset

SAMPLE = "target.apk"
ruleset = Ruleset("path/to/rules")
result = runQuarkAnalysis(SAMPLE, ruleset["00068.json"])

for behavior in result.behaviorOccurList:
    print(behavior.methodCaller.fullName)
    print(behavior.hasString("ping"))
    print(behavior.getParamValues())
```

### Pattern 2: Check manifest properties

```
from quark.script import getActivities, getApplication

activities = getActivities("target.apk")
for act in activities:
    print(act, "exported:", act.isExported())

app = getApplication("target.apk")
print("Debuggable:", app.isDebuggable())
```

### Pattern 3: Find interface implementations and check behavior

```
from quark.script import findMethodImpls, isMethodReturnAlwaysTrue

impls = findMethodImpls("target.apk", [
    "Ljavax/net/ssl/HostnameVerifier;",
    "verify",
    "(Ljava/lang/String; Ljavax/net/ssl/SSLSession;)Z"
])

for method in impls:
    suspect = [method.className, method.methodName, method.descriptor]
    if isMethodReturnAlwaysTrue("target.apk", suspect):
        print(f"[!] {method.fullName} always returns True")
```

### Pattern 4: Trace argument provenance

```
from quark.script import runQuarkAnalysis, Ruleset

result = runQuarkAnalysis("target.apk", ruleset["00193.json"])
for behavior in result.behaviorOccurList:
    target = ["Landroid/app/PendingIntent;", "getBroadcast",
              "(Landroid/content/Context; I Landroid/content/Intent; I)"
              "Landroid/app/PendingIntent;"]
    if behavior.isArgFromMethod(target):
        print("Argument comes from PendingIntent.getBroadcast")
```

Sources: [tests/script/test_script.py:31-547]()

---

## Object Lifecycle and Caching

**Title: Object lifetime and cache relationships**

```mermaid
graph TD
    samplePath["samplePath\n(PathLike)"]

    subgraph "_getQuark (lru_cache)"
        QuarkInst["Quark instance\n(shared across all runQuarkAnalysis calls\nfor the same samplePath)"]
    end

    subgraph "per-call"
        QR1["QuarkResult (call 1)\n.innerObj = QuarkAnalysis snapshot"]
        QR2["QuarkResult (call 2)\n.innerObj = QuarkAnalysis snapshot"]
    end

    samplePath --> QuarkInst
    QuarkInst -->|"run(rule1) → snapshot"| QR1
    QuarkInst -->|"run(rule2) → snapshot"| QR2

    QR1 -->|"behaviorOccurList (cached_property)"| B1["List[Behavior]"]
    QR2 -->|"behaviorOccurList (cached_property)"| B2["List[Behavior]"]
```

Key points:
- The `Quark` instance is created once per APK path and reused across all `runQuarkAnalysis` calls in a process. The APK is only parsed once.
- Each `QuarkResult` holds its own `QuarkAnalysis` snapshot (in `innerObj`), captured immediately after `quark.run()` completes. The `Quark` object's `quark_analysis` is then reset to a fresh `QuarkAnalysis()`.
- `behaviorOccurList` on `QuarkResult` is computed once and cached via `@functools.cached_property`.

Sources: [quark/script/__init__.py:22-24](), [quark/script/__init__.py:461-469](), [quark/script/__init__.py:471-496]()

---

# Page: Dynamic Analysis with Frida

# Dynamic Analysis with Frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/script/frida/__init__.py](quark/script/frida/__init__.py)
- [quark/script/frida/agent.js](quark/script/frida/agent.js)
- [quark/webreport/analysis_report_layout.html](quark/webreport/analysis_report_layout.html)
- [quark/webreport/generate.py](quark/webreport/generate.py)
- [tests/script/test_frida.py](tests/script/test_frida.py)
- [tests/webreport/test_generate.py](tests/webreport/test_generate.py)

</details>



This page documents the `runFridaHook` API located in `quark/script/frida/`, which enables runtime method-call tracking on live Android applications using Frida. It covers the public API surface (`runFridaHook`, `FridaResult`, `Behavior`), the internal session management classes, and how the Python layer communicates with the JavaScript agent running inside the target process.

For static analysis of APKs without a running device, see the Quark Script API ([3.3](#3.3)) and the core analysis engine ([4.1](#4.1)).

---

## Overview

The Frida integration supplements quark's static analysis by allowing a script to observe actual method invocations at runtime. Rather than inferring parameter values from bytecode, `runFridaHook` hooks a specific Java method on a connected Android device, collects every call made during a time window, and returns the captured data as structured `Behavior` objects.

**Prerequisites:**

- A rooted Android device or emulator with `frida-server` running
- The target application installed on the device
- The `frida` Python package installed (`pip install frida`)
- A USB connection (default) or a configured remote/local Frida server

---

## Public API

### `runFridaHook`

[quark/script/frida/__init__.py:198-224]()

The single entry point for dynamic analysis. It spawns the target app, injects the monitoring agent, waits a fixed number of seconds, then returns the collected events.

**Signature:**

```
runFridaHook(
    apkPackageName: str,
    targetMethod: str,
    methodParamTypes: str,
    secondToWait: int = 10,
) -> FridaResult
```

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `apkPackageName` | `str` | Android package name, e.g. `com.example.app` |
| `targetMethod` | `str` | Fully qualified class + method name, e.g. `com.example.Foo.bar` |
| `methodParamTypes` | `str` | Comma-separated Java parameter types, e.g. `java.lang.String,int` |
| `secondToWait` | `int` | Duration in seconds to collect calls before stopping. Default: `10` |

**Return value:** A `FridaResult` instance wrapping all captured call events.

**Example usage:**

```python
from quark.script.frida import runFridaHook

result = runFridaHook(
    "com.example.app",
    "com.example.app.NetworkUtil.connect",
    "java.lang.String",
    secondToWait=15,
)

for behavior in result.behaviorOccurList:
    print(behavior.getParamValues())
    print(behavior.hasUrl())
```

Sources: [quark/script/frida/__init__.py:198-224]()

---

### `FridaResult`

[quark/script/frida/__init__.py:184-195]()

A dataclass wrapping the raw event buffer collected during the monitoring window.

| Member | Type | Description |
|---|---|---|
| `behaviorOccurList` | `List[Behavior]` | One `Behavior` instance per recorded method invocation |

The list is ordered by time of capture. Each entry in the list represents a distinct call to the watched method.

Sources: [quark/script/frida/__init__.py:184-195]()

---

### `Behavior`

[quark/script/frida/__init__.py:142-181]()

A dataclass wrapping a single `MethodCallEvent` dictionary. It provides convenience methods for inspecting the argument values of a captured call.

| Method | Signature | Description |
|---|---|---|
| `getParamValues` | `() -> List[str]` | Returns the list of argument values as strings |
| `hasString` | `(pattern: str, regex: bool = False) -> List[str]` | Returns matched substrings from any argument value |
| `hasUrl` | `() -> List[str]` | Returns any URLs found in argument values using `URL_REGEX` |

`hasString` with `regex=False` returns `[pattern]` on the first argument that contains the literal pattern. With `regex=True`, it applies `re.finditer` across all arguments and returns all matches.

`hasUrl` delegates to `hasString(URL_REGEX, True)`, where `URL_REGEX` is imported from `quark.utils.regex`.

Sources: [quark/script/frida/__init__.py:142-181]()

---

## Internal Architecture

The diagram below maps the call flow from user code through to the JavaScript agent running inside the Android process.

**Diagram: `runFridaHook` call flow**

```mermaid
sequenceDiagram
    participant "User Script" as user
    participant "runFridaHook" as hook
    participant "_spawnApp (lru_cache)" as spawn
    participant "_injectAgent (lru_cache)" as inject
    participant "MethodCallEventDispatcher" as dispatcher
    participant "agent.js (in-process)" as agent

    user->>hook: "runFridaHook(pkg, method, paramTypes, wait)"
    hook->>spawn: "_spawnApp(pkg)"
    spawn-->>hook: "device, session, pid"
    hook->>inject: "_injectAgent(session)"
    inject->>dispatcher: "new MethodCallEventDispatcher(session)"
    inject->>agent: "session.create_script(agent.js)"
    inject->>agent: "fridaAgent.on('message', handleCapturedEvent)"
    inject->>agent: "fridaAgent.load()"
    inject-->>hook: "dispatcher"
    hook->>dispatcher: "startWatchingMethodCall(method, paramTypes)"
    dispatcher->>agent: "script.exports.watch_method_call(method, paramTypes)"
    dispatcher-->>hook: "eventBuffer (empty list)"
    hook->>spawn: "device.resume(pid)"
    Note over hook: "sleep(secondToWait)"
    agent-->>dispatcher: "send(CallCaptured event)"
    dispatcher->>dispatcher: "handleCapturedEvent → append to eventBuffer"
    hook->>dispatcher: "stopWatchingMethodCall(method, paramTypes)"
    hook-->>user: "FridaResult(eventBuffer)"
```

Sources: [quark/script/frida/__init__.py:89-224]()

---

### `_spawnApp`

[quark/script/frida/__init__.py:89-112]()

Decorated with `@functools.lru_cache`. Spawning only happens once per unique `(appPackageName, protocol)` combination. Subsequent calls return the cached `(device, session, pid)` tuple.

Supported protocols via the `protocol` parameter:

| Value | Frida call used |
|---|---|
| `"usb"` (default) | `frida.get_usb_device()` |
| `"local"` | `frida.get_local_device()` |
| `"remote"` | `frida.get_remote_device()` |

The `**kwargs` are forwarded directly to the corresponding Frida device-getter.

Sources: [quark/script/frida/__init__.py:89-112]()

---

### `_injectAgent`

[quark/script/frida/__init__.py:115-139]()

Also decorated with `@functools.lru_cache`. The agent script is loaded only once per `FridaSession`. It reads `agent.js` from the `quark.script.frida` package resources using `importlib.resources`, loads it into the session, and registers `handleCapturedEvent` as the message handler before returning the `MethodCallEventDispatcher`.

Sources: [quark/script/frida/__init__.py:115-139]()

---

### `MethodCallEventDispatcher`

[quark/script/frida/__init__.py:23-86]()

Manages the mapping between watched methods and their event buffers.

**Diagram: `MethodCallEventDispatcher` component relationships**

```mermaid
classDiagram
    class MethodCallEventDispatcher {
        +frida: FridaSession
        +watchedMethods: Dict
        +script: FridaScript
        +startWatchingMethodCall(targetMethod, methodParamTypes) List
        +stopWatchingMethodCall(targetMethod, methodParamTypes)
        +handleCapturedEvent(eventWrapperFromFrida, _)
        -_getMethodIdentifier(targetMethod, paramType) Tuple
    }

    class FridaResult {
        -_eventBuffer: List[MethodCallEvent]
        +behaviorOccurList: List[Behavior]
    }

    class Behavior {
        -_callEvent: MethodCallEvent
        +getParamValues() List[str]
        +hasString(pattern, regex) List[str]
        +hasUrl() List[str]
    }

    class "agent.js" {
        +watchMethodCall(classAndMethodName, methodParamTypes)
        +replaceMethodImplementation(targetMethod, ...)
    }

    MethodCallEventDispatcher "1" --> "many" FridaResult : "fills eventBuffer"
    FridaResult "1" --> "many" Behavior : "behaviorOccurList"
    MethodCallEventDispatcher ..> "agent.js" : "rpc.exports.watchMethodCall"
    "agent.js" ..> MethodCallEventDispatcher : "send(CallCaptured / FailedToWatch)"
```

**Internal key:** `watchedMethods` uses `(targetMethod, methodParamTypes)` tuples as keys, pointing to the corresponding `eventBuffer` list. The method identifier is produced by `_getMethodIdentifier`.

**Event handling in `handleCapturedEvent`:**

| Event `type` field | Action |
|---|---|
| `"error"` | Prints `description` to `stderr`, returns |
| `"CallCaptured"` | Appends the event dict to the matching `eventBuffer` |
| `"FailedToWatch"` | Removes the method from `watchedMethods` |

Sources: [quark/script/frida/__init__.py:23-86](), [tests/script/test_frida.py:52-164]()

---

## The JavaScript Agent

[quark/script/frida/agent.js:1-58]()

`agent.js` runs inside the Frida context within the target Android process. It uses the Frida Java bridge (`Java.perform`) to hook method implementations at runtime.

**`watchMethodCall(classAndMethodName, methodParamTypes)`**

1. Splits `classAndMethodName` on the last `.` to separate class name from method name.
2. Loads the class using `Java.use(className)`.
3. Filters `possibleMethods.overloads` to find the overload whose argument types (joined with `,`) match `methodParamTypes`.
4. Calls `replaceMethodImplementation` on each matching overload.
5. If the method does not exist, sends a `FailedToWatch` event back to Python.

**`replaceMethodImplementation(targetMethod, classAndMethodName, methodParamTypes, returnType)`**

Replaces the method's `implementation` with a wrapper that:
1. Builds a `CallCaptured` event dict with `identifier` and `paramValues`.
2. Converts each argument to a string (defaulting to `"(none)"` for null).
3. Calls `send(JSON.stringify(callEvent))` to transmit the event to Python.
4. Calls the original method via `targetMethod.apply(this, arguments)` to preserve normal execution.

**Exported RPC surface:**

| Export name | Arguments | Effect |
|---|---|---|
| `watchMethodCall` | `classAndMethodName, methodParamTypes` | Hooks the specified Java method |

Sources: [quark/script/frida/agent.js:1-58]()

---

## Event Data Format

`MethodCallEvent` is a type alias defined as `Dict[str, Union[List[str], str]]`.

A captured call event has the following structure:

```json
{
    "type": "CallCaptured",
    "identifier": [
        "com.example.Class.method",
        "java.lang.String",
        "V"
    ],
    "paramValues": [
        "arg0_value",
        "arg1_value"
    ]
}
```

| Field | Content |
|---|---|
| `type` | Always `"CallCaptured"` for successful captures |
| `identifier[0]` | Fully qualified class and method name |
| `identifier[1]` | Parameter types string as passed to `watchMethodCall` |
| `identifier[2]` | Return type name (e.g. `"V"` for void) |
| `paramValues` | Stringified argument values in call order |

A failed-to-watch event:

```json
{
    "type": "FailedToWatch",
    "identifier": ["com.example.Class.method", "java.lang.String"]
}
```

Sources: [quark/script/frida/__init__.py:62-86](), [tests/script/test_frida.py:31-49](), [quark/script/frida/agent.js:6-21]()

---

## Caching Behaviour

Both `_spawnApp` and `_injectAgent` are decorated with `@functools.lru_cache`. This means:

- Calling `runFridaHook` multiple times in the same Python process for the same `apkPackageName` reuses the existing Frida session without re-spawning the app.
- The same `MethodCallEventDispatcher` instance is reused across calls, allowing multiple `runFridaHook` invocations to watch different methods on the same running process.

Each call to `runFridaHook` still creates a new, independent `eventBuffer` list for the specific `(targetMethod, methodParamTypes)` pair being watched.

Sources: [quark/script/frida/__init__.py:89-139]()

---

## Relationship to the Quark Script API

`runFridaHook` is designed to complement `runQuarkAnalysis` from the Quark Script API ([3.3](#3.3)). A typical combined workflow uses static analysis to identify suspicious method pairs, then uses `runFridaHook` to confirm and inspect their actual runtime arguments.

**Diagram: Static + Dynamic combined workflow**

```mermaid
flowchart TD
    A["runQuarkAnalysis(apk, rule)"]
    B["QuarkResult.behaviorOccurList"]
    C["Behavior.getParamValues() [static]"]
    D["runFridaHook(pkg, method, paramTypes)"]
    E["FridaResult.behaviorOccurList"]
    F["Behavior.getParamValues() [runtime]"]
    G["Behavior.hasUrl()"]
    H["Behavior.hasString(pattern)"]

    A --> B --> C
    A -->|"confirm statically identified method"| D
    D --> E --> F
    F --> G
    F --> H
```

Sources: [quark/script/frida/__init__.py:198-224]()

---

# Page: QuarkAgent

# QuarkAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/_sources/index.rst.txt](docs/build/html/_sources/index.rst.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [quark/__init__.py](quark/__init__.py)
- [setup.py](setup.py)

</details>



This page covers the optional `QuarkAgent` component: what it is, how it fits into the quark-engine ecosystem, its dependencies, how to install and start it, and how it connects natural-language queries to the core analysis engine.

For the underlying analysis engine that QuarkAgent delegates to, see [Analysis Engine](#4.1). For the scripting interface that QuarkAgent's tools wrap, see [Quark Script API](#3.3). For the standard CLI workflow, see [Command-Line Interface](#3.1).

---

## Overview

QuarkAgent is an optional add-on that exposes the quark-engine analysis pipeline through a natural-language interface. A user describes what they want to investigate in plain text; QuarkAgent's LLM backend interprets the request, selects the appropriate analysis tools, invokes the core `Quark` engine, and returns a structured response.

The component has two layers:

| Layer | Technology | Role |
|---|---|---|
| LLM orchestration | LangChain + OpenAI | Converts natural language to tool calls |
| Web interface | Flask | HTTP server that hosts the agent UI |

QuarkAgent is registered as the `quark-agent` console script and is **not** installed with the base `quark-engine` package — it requires the `QuarkAgent` extras group.

Sources: [setup.py:22-27](), [setup.py:46-52](), [setup.py:61-63]()

---

## Position in the System

**Diagram: QuarkAgent in the User Entry Point Layer**

```mermaid
graph TD
    subgraph "User Entry Points"
        CLI["quark CLI\nquark/cli.py"]
        ScriptAPI["Quark Script API\nquark/script/__init__.py"]
        FridaHook["runFridaHook\nquark/script/frida/"]
        Agent["quark-agent\nquark/agent/quarkAgent.py"]
    end

    subgraph "Core Analysis Engine"
        QuarkClass["Quark\nquark/core/quark.py"]
        QuarkAnalysis["QuarkAnalysis\n(result accumulator)"]
    end

    CLI -->|"direct API calls"| QuarkClass
    ScriptAPI -->|"runQuarkAnalysis()"| QuarkClass
    FridaHook -.->|"dynamic instrumentation"| QuarkClass
    Agent -->|"natural language → tool calls"| QuarkClass
    QuarkClass --> QuarkAnalysis
```

Sources: [setup.py:46-52]()

---

## Installation

QuarkAgent is distributed as an optional extras group named `QuarkAgent`. It is not included in the default `pip install quark-engine`.

```bash
pip install quark-engine[QuarkAgent]
```

This installs the four additional packages pinned in `setup.py`:

| Package | Pinned Version | Purpose |
|---|---|---|
| `langchain` | `0.2.11` | Agent orchestration framework |
| `langchain-core` | `0.2.23` | Core LangChain primitives |
| `langchain-openai` | `0.1.17` | OpenAI model integration |
| `flask` | `2.2.5` | Web server for the agent UI |

Sources: [setup.py:22-27](), [setup.py:61-63]()

> **Note:** An OpenAI API key is required at runtime. LangChain reads it from the `OPENAI_API_KEY` environment variable.

---

## Starting the Agent

After installation, the `quark-agent` console script is available:

```bash
quark-agent
```

The entry point is `entryPoint` in `quark/agent/quarkAgent.py`, registered via `setup.py`:

```
quark-agent=quark.agent.quarkAgent:entryPoint
```

This starts the Flask development server. The web interface is then accessible in a browser at the bound address.

Sources: [setup.py:51]()

---

## Architecture

**Diagram: Request Flow from Natural Language to Analysis Result**

```mermaid
sequenceDiagram
    participant U as "User (browser)"
    participant F as "Flask\n(quark/agent/quarkAgent.py)"
    participant LC as "LangChain Agent\n(langchain + langchain-openai)"
    participant OAI as "OpenAI API"
    participant Q as "Quark\n(quark/core/quark.py)"
    participant QA as "QuarkAnalysis\n(result accumulator)"

    U->>F: "HTTP POST — natural language query"
    F->>LC: "invoke agent with query"
    LC->>OAI: "send prompt + tool descriptions"
    OAI-->>LC: "selected tool + parameters"
    LC->>Q: "call analysis tool (e.g. runQuarkAnalysis)"
    Q->>QA: "accumulate results"
    QA-->>LC: "structured analysis result"
    LC->>OAI: "summarize result"
    OAI-->>LC: "natural language response"
    LC-->>F: "final answer"
    F-->>U: "HTTP response — analysis summary"
```

Sources: [setup.py:22-27](), [setup.py:51](), [debian/changelog:222-230]()

---

**Diagram: Component–to–Module Mapping**

```mermaid
graph LR
    subgraph "quark/agent/"
        entryPoint["entryPoint()\nquarkAgent.py"]
        FlaskApp["Flask app\nquarkAgent.py"]
        AgentChain["LangChain agent\nquarkAgent.py"]
    end

    subgraph "quark/core/"
        QuarkClass["Quark\nquark.py"]
        QuarkAnalysis["QuarkAnalysis"]
    end

    subgraph "quark/script/"
        ScriptAPI["runQuarkAnalysis()\n__init__.py"]
    end

    subgraph "External"
        OpenAI["OpenAI API\n(langchain-openai)"]
    end

    entryPoint -->|"starts"| FlaskApp
    FlaskApp -->|"dispatches request to"| AgentChain
    AgentChain -->|"tool call"| ScriptAPI
    AgentChain <-->|"LLM calls"| OpenAI
    ScriptAPI -->|"delegates to"| QuarkClass
    QuarkClass -->|"stores in"| QuarkAnalysis
    QuarkAnalysis -->|"returned to"| AgentChain
```

Sources: [setup.py:46-52](), [setup.py:22-27]()

---

## Dependency Summary

| Dependency | Role | Required by default? |
|---|---|---|
| `langchain==0.2.11` | Agent loop, tool dispatch | No — extras only |
| `langchain-core==0.2.23` | Prompt templates, message types | No — extras only |
| `langchain-openai==0.1.17` | ChatOpenAI model wrapper | No — extras only |
| `flask==2.2.5` | HTTP server for web UI | No — extras only |
| `quark-engine` (base) | Core analysis engine | Yes |

All four extras-only packages must be installed together for `quark-agent` to start.

Sources: [setup.py:22-27](), [setup.py:61-63]()

---

## Feature History

The component was introduced and extended over three consecutive releases:

| Release | Change |
|---|---|
| v24.8.1 | Initial Quark Script Agent with two showcases |
| v24.9.1 | Full QuarkAgent with Flask web interface |
| v24.10.1 | Showcase added for enhancing Quark Reports; web interface style fixes |

Sources: [debian/changelog:219-230](), [debian/changelog:232-244]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This section covers the internal design of quark-engine for contributors and integrators: how subsystems are organized, how data flows through the analysis pipeline, and how key abstractions fit together. For usage-oriented documentation, see the User Guides ([3](#3)). For the conceptual background behind the five-stage theory, see [2.1](#2.1).

---

## Subsystem Overview

The codebase is divided into six primary subsystems. Each is described in detail in a child page.

| Subsystem | Primary Locations | Role | Detail Page |
|---|---|---|---|
| Analysis Engine | `quark/core/quark.py` | Orchestrates the five-stage analysis pipeline | [4.1](#4.1) |
| APK Info Backend Layer | `quark/core/apkinfo.py`, `quark/core/rzapkinfo.py`, `quark/core/r2apkinfo.py`, `quark/core/shurikenapkinfo.py` | Abstracts APK/DEX parsing across multiple tools | [4.2](#4.2) |
| Bytecode Evaluator | `quark/evaluator/pyeval.py` | Simulates Dalvik register state | [4.3](#4.3) |
| Data Structures | `quark/core/struct/` | Shared domain objects used across all subsystems | [4.4](#4.4) |
| AXML Parser | `quark/core/axmlreader/` | Parses binary Android XML using Rizin or Radare2 | [4.5](#4.5) |
| APK Patcher | `quark/core/apkpatcher.py` | Corrects semi-corrupted APK files before analysis | [4.6](#4.6) |

---

## Component Map

The diagram below maps major code entities to their roles and shows how they communicate.

**Figure 1 — Subsystem and Class Map**

```mermaid
graph TD
    subgraph EntryPoints["Entry Points"]
        cli["quark/cli.py"]
        scriptapi["quark/script/__init__.py\nrunQuarkAnalysis()"]
        fridahook["quark/script/frida/\nrunFridaHook()"]
        agentmod["quark/agent/\nQuarkAgent"]
    end

    subgraph RuleLayer["Rule Layer"]
        ruleobj["RuleObject\nquark/core/struct/ruleobject.py"]
        freshquark["quark/freshquark.py\n~/.quark-engine/quark-rules/"]
    end

    subgraph EngineLayer["Analysis Engine"]
        quarkclass["Quark\nquark/core/quark.py"]
        quarkanalysis["QuarkAnalysis\nquark/core/analysis.py"]
        pyevalclass["PyEval\nquark/evaluator/pyeval.py"]
    end

    subgraph BackendLayer["APK Info Backends"]
        baseapkinfo["BaseApkinfo\nquark/core/interface/baseapkinfo.py"]
        androguardimp["AndroguardImp\napkinfo.py"]
        rizinimp["RizinImp\nrzapkinfo.py"]
        r2imp["R2Imp\nr2apkinfo.py"]
        shurikenimp["ShurikenImp\nshurikenapkinfo.py"]
        axmlreader["AxmlReader\nquark/core/axmlreader/"]
        apkpatcher["ApkPatcher\nquark/core/apkpatcher.py"]
    end

    subgraph UtilLayer["Utilities and Output"]
        weightclass["Weight\nquark/utils/weight.py"]
        callgraph["call_graph()\nquark/utils/graph.py"]
        outputfuncs["output_parent_function_*\nquark/utils/output.py"]
        webreportgen["ReportGenerator\nquark/webreport/generate.py"]
    end

    cli --> quarkclass
    scriptapi --> quarkclass
    fridahook -.->|"dynamic instrumentation"| quarkclass
    agentmod -.->|"natural language interface"| quarkclass

    freshquark --> ruleobj
    ruleobj --> quarkclass

    quarkclass --> baseapkinfo
    quarkclass --> quarkanalysis
    quarkclass --> pyevalclass
    quarkclass --> weightclass
    quarkclass --> callgraph
    quarkclass --> outputfuncs
    cli --> webreportgen

    baseapkinfo --> androguardimp
    baseapkinfo --> rizinimp
    baseapkinfo --> r2imp
    baseapkinfo --> shurikenimp

    rizinimp --> axmlreader
    r2imp --> axmlreader
    baseapkinfo --> apkpatcher
```

Sources: [quark/core/quark.py:1-45](), [quark/core/quark.py:46-68]()

---

## Five-Stage Analysis Pipeline

The `Quark.run(rule_obj)` method ([quark/core/quark.py:459-578]()) is the central analysis routine. It implements five sequential gates, each recording its pass/fail outcome into `rule_obj.check_item[0..4]`. Failure at any gate returns early; confidence is always `check_item.count(True) * 20%`.

**Figure 2 — Quark.run() Pipeline with Method Names**

```mermaid
flowchart TD
    input(["APK File + RuleObject"])
    clean["QuarkAnalysis.clean_result()"]

    s1{"Stage 1\napkinfo.permissions\nsubset of rule_obj.permission?"}
    s2["Stage 2\nfind_api_usage(api_1_class, api_1_method, api_1_descriptor)\nfind_api_usage(api_2_class, api_2_method, api_2_descriptor)"]
    s3{"Stage 3\nfirst_api_list AND\nsecond_api_list non-empty?"}
    s4["Stage 4\nupperfunc() on each API pair\nfind_intersection(first_xref, second_xref)\nfind_previous_method()\ncheck_sequence(mutual_parent)"]
    s5["Stage 5\ncheck_parameter(parent_method,\nfirst_wrapper, second_wrapper)\nvia PyEval.eval dispatch"]

    f0(["return — 0%\ncheck_item[0]=False"])
    f20(["return — 20%\ncheck_item[1]=False"])
    f40(["return — 40%\ncheck_item[2]=False"])
    f60(["return — 60%\ncheck_item[3]=False"])
    done(["80–100%\nresults in QuarkAnalysis"])

    input --> clean --> s1
    s1 -->|"fail"| f0
    s1 -->|"check_item[0]=True"| s2
    s2 -->|"both empty"| f20
    s2 -->|"check_item[1]=True"| s3
    s3 -->|"one missing"| f40
    s3 -->|"check_item[2]=True"| s4
    s4 -->|"no mutual parent"| f60
    s4 -->|"check_item[3]=True"| s5
    s5 --> done
```

Sources: [quark/core/quark.py:459-578]()

The results of each stage are stored in the `QuarkAnalysis` instance (`self.quark_analysis`) as `level_2_result`, `level_3_result`, `level_4_result`, and `level_5_result`. The `call_graph_analysis_list` is populated during stage 5 for subsequent call-graph output.

---

## Backend Selection

The `Quark.__init__` method ([quark/core/quark.py:49-68]()) selects the APK parsing backend at construction time. The selection is controlled by the `core_library` string argument, which maps to the `--core-library` CLI flag.

| `core_library` value | Class instantiated | Module |
|---|---|---|
| `"androguard"` *(default)* | `AndroguardImp` | `quark/core/apkinfo.py` |
| `"rizin"` | `RizinImp` | `quark/core/rzapkinfo.py` |
| `"radare2"` | `R2Imp` | `quark/core/r2apkinfo.py` |
| `"shuriken"` | `ShurikenImp` | `quark/core/shurikenapkinfo.py` |

The selected instance is stored as `self.apkinfo`. All remaining engine code calls only the interface defined by `BaseApkinfo` (`quark/core/interface/baseapkinfo.py`). An unrecognized value raises `ValueError`. See [4.2](#4.2) for the full `BaseApkinfo` interface contract and trade-offs between backends.

---

## Inter-Subsystem Data Flow

The following sequence diagram traces a single `Quark.run(rule_obj)` call across all subsystems, showing which objects are passed and returned.

**Figure 3 — Data Flow Across Subsystems During run()**

```mermaid
sequenceDiagram
    participant Caller as "CLI / Script API"
    participant Q as "Quark (quark/core/quark.py)"
    participant AI as "BaseApkinfo impl"
    participant PE as "PyEval (evaluator/pyeval.py)"
    participant QA as "QuarkAnalysis (analysis.py)"
    participant RO as "RuleObject (ruleobject.py)"

    Caller->>Q: "run(rule_obj: RuleObject)"
    Q->>QA: "clean_result()"
    Q->>AI: "permissions, find_method(), upperfunc(), lowerfunc()"
    AI-->>Q: "MethodObject list, bytecodes"
    Q->>QA: "level_2_result, level_3_result, level_4_result"
    Q->>RO: "check_item[0..3] = True"
    Q->>AI: "get_method_bytecode(parent_method)"
    AI-->>Q: "BytecodeObject sequence"
    Q->>PE: "eval[mnemonic](instruction) for each bytecode"
    PE-->>Q: "show_table() → usageTable"
    Q->>Q: "findMethodCallPairs(usageTable, ...)"
    Q->>QA: "call_graph_analysis_list.append(...)"
    Q->>QA: "level_5_result.append(parent_method)"
    Q->>RO: "check_item[4] = True"
    Q-->>Caller: "(results held in self.quark_analysis)"
```

Sources: [quark/core/quark.py:204-371](), [quark/core/quark.py:459-578]()

---

## Search Depth Limit

The constant `MAX_SEARCH_LAYER = 3` ([quark/core/quark.py:43]()) bounds the call-graph traversal in `find_intersection` ([quark/core/quark.py:102-153]()). When no direct common caller is found between the two API usage sets, `method_recursive_search` expands each set upward through caller chains up to `MAX_SEARCH_LAYER` levels. The same value is forwarded to `get_rule_classification_data()` in `show_rule_classification()` ([quark/core/quark.py:848-857]()).

---

## Module Layout

```
quark/
├── core/
│   ├── quark.py                # Quark — analysis orchestrator
│   ├── analysis.py             # QuarkAnalysis — result accumulator
│   ├── apkinfo.py              # AndroguardImp
│   ├── rzapkinfo.py            # RizinImp
│   ├── r2apkinfo.py            # R2Imp
│   ├── shurikenapkinfo.py      # ShurikenImp
│   ├── apkpatcher.py           # ApkPatcher
│   ├── interface/
│   │   └── baseapkinfo.py      # BaseApkinfo (abstract interface)
│   ├── axmlreader/             # AxmlReader
│   └── struct/
│       ├── ruleobject.py       # RuleObject
│       ├── methodobject.py     # MethodObject
│       ├── registerobject.py   # RegisterObject
│       ├── tableobject.py      # TableObject
│       └── valuenode.py        # ValueNode, MethodCall, Primitive, BytecodeOps
├── evaluator/
│   └── pyeval.py               # PyEval
├── utils/
│   ├── weight.py               # Weight
│   ├── graph.py                # call_graph()
│   └── output.py               # output_parent_function_*, get_rule_classification_data()
├── webreport/
│   └── generate.py             # ReportGenerator
├── script/
│   ├── __init__.py             # runQuarkAnalysis, QuarkResult, Method, Behavior
│   └── frida/                  # runFridaHook, FridaResult
├── cli.py                      # quark CLI entry point
└── freshquark.py               # freshquark CLI entry point
```

Sources: [quark/core/quark.py:1-42]()

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/quark.py](quark/core/quark.py)
- [quark/core/struct/registerobject.py](quark/core/struct/registerobject.py)
- [quark/core/struct/ruleobject.py](quark/core/struct/ruleobject.py)
- [quark/core/struct/valuenode.py](quark/core/struct/valuenode.py)
- [quark/evaluator/pyeval.py](quark/evaluator/pyeval.py)
- [quark/utils/tools.py](quark/utils/tools.py)
- [tests/core/struct/test_registerobject.py](tests/core/struct/test_registerobject.py)
- [tests/core/struct/test_ruleobject.py](tests/core/struct/test_ruleobject.py)
- [tests/core/struct/test_valuenode.py](tests/core/struct/test_valuenode.py)
- [tests/core/test_quark.py](tests/core/test_quark.py)
- [tests/evaluator/test_pyeval.py](tests/evaluator/test_pyeval.py)
- [tests/utils/test_tools.py](tests/utils/test_tools.py)

</details>



This page documents the internal design of `quark/core/quark.py`, specifically the `Quark` class, its five-stage analysis pipeline, the helper methods that implement each stage, and how results are accumulated in `QuarkAnalysis`. For the abstract backend interface and concrete implementations see [APK Info Backend Layer](#4.2). For the bytecode evaluator that stage five depends on, see [Bytecode Evaluation (PyEval)](#4.3). For the data structures (`ValueNode`, `RegisterObject`, etc.) referenced here, see [Data Structures](#4.4).

---

## The `Quark` Class

`Quark` ([quark/core/quark.py:46-891]()) is the top-level orchestrator. A single instance is tied to one APK file and one backend library. It holds:

- `self.apkinfo` — the selected backend, a concrete subclass of `BaseApkinfo`
- `self.quark_analysis` — a `QuarkAnalysis` instance that accumulates results across `run()` calls

**Backend selection at construction time** ([quark/core/quark.py:49-66]()):

| `core_library` string | Backend class |
|---|---|
| `"androguard"` (default) | `AndroguardImp` |
| `"rizin"` | `RizinImp` |
| `"radare2"` | `R2Imp` |
| `"shuriken"` | `ShurikenImp` |

Passing any other value raises a `ValueError`.

Sources: [quark/core/quark.py:46-68]()

---

## The Five-Stage Pipeline: `run(rule_obj)`

`Quark.run(rule_obj)` ([quark/core/quark.py:459-578]()) implements the complete five-stage analysis against a single `RuleObject`. It resets state at the start with `self.quark_analysis.clean_result()`, then evaluates each stage in sequence. Failing any stage causes an early return; the `check_item` list on the `RuleObject` records which stages passed.

**Pipeline diagram: `Quark.run(rule_obj)`**

```mermaid
flowchart TD
    A["run(rule_obj)
clean_result()"] --> B

    B{"Stage 1
Permission Check
apkinfo.permissions ⊇ rule.permission?"}
    B -->|"fail"| F1["return
check_item = [F,F,F,F,F]"]
    B -->|"pass
check_item[0]=True"| C

    C["Stage 2
find_api_usage(api[0])
find_api_usage(api[1])"]
    C --> D{"both lists empty?"}
    D -->|"yes"| F2["return
check_item[1]=False"]
    D -->|"no
check_item[1]=True"| E

    E{"Stage 3
Both lists non-empty?"}
    E -->|"one missing"| F3["return
check_item[2]=False"]
    E -->|"both present
check_item[2]=True"| G

    G["Stage 4 – per (first_api, second_api) pair
upperfunc() → find_intersection()
find_previous_method() → check_sequence()"]
    G --> H{"sequence found?"}
    H -->|"no"| F4["return
check_item[3]=False"]
    H -->|"yes
check_item[3]=True"| I

    I["Stage 5
_evaluate_method(parent)
check_parameter()"]
    I --> J{"shared register found?"}
    J -->|"no"| F5["check_item[4]=False"]
    J -->|"yes
check_item[4]=True"| K["level_5_result.append(parent)"]
```

Sources: [quark/core/quark.py:459-578]()

---

## Stage 1 — Permission Check

```
if self.apkinfo.ret_type == "DEX":
    rule_obj.check_item[0] = True          # raw DEX: no manifest, skip check
elif set(rule_obj.permission).issubset(set(self.apkinfo.permissions)):
    rule_obj.check_item[0] = True
```

When the input is a raw DEX file rather than a full APK, there is no manifest to check, so stage 1 is unconditionally passed.

Sources: [quark/core/quark.py:469-476]()

---

## Stage 2 & 3 — API Discovery: `find_api_usage`

`find_api_usage(class_name, method_name, descriptor_name)` ([quark/core/quark.py:414-457]()) resolves a rule's API specification to one or more `MethodObject` instances. The resolution logic has two passes:

1. **Exact match** — calls `apkinfo.find_method(class_name, method_name, descriptor_name)`. Returns immediately if found.
2. **Subclass search** — if the exact class is not found, collects all methods across the APK with matching `name` and `descriptor`, filters to those with no bytecode (i.e., stubs/interface implementations), then walks each method's class hierarchy upward via `apkinfo.superclass_relationships` to check whether it is a subclass of the requested `class_name`.

Stage 2 passes (`check_item[1] = True`) if at least one of the two APIs is found.  
Stage 3 passes (`check_item[2] = True`) if both APIs are found.

Sources: [quark/core/quark.py:414-457](), [quark/core/quark.py:487-513]()

---

## Stage 4 — Sequence Check

Stage 4 consists of three co-operating methods.

### `find_intersection`

```
find_intersection(first_method_set, second_method_set, depth=1)
```

[quark/core/quark.py:102-153]()

Finds the set of methods that are callers of both API sets. It computes `first ∩ second`. If the direct intersection is empty, it expands each set upward through `apkinfo.upperfunc()` and retries recursively. The search is capped at `MAX_SEARCH_LAYER = 3` levels ([quark/core/quark.py:43]()).

### `find_previous_method`

```
find_previous_method(base_method, parent_function, wrapper, visited_methods=None)
```

[quark/core/quark.py:70-100]()

Walks up the call graph from `base_method` until it reaches `parent_function`. The chain of intermediate methods is appended to `wrapper`. `visited_methods` prevents infinite loops.

### `check_sequence`

```
check_sequence(mutual_parent, first_method_list, second_method_list)
```

[quark/core/quark.py:155-202]()

For every pair `(first_call_method, second_call_method)`:
1. Queries `apkinfo.lowerfunc(mutual_parent)` to get all callees with bytecode offsets.
2. Filters the result to only include the two target methods.
3. Sorts by bytecode offset.
4. Uses `tools.contains()` to verify the first method appears before the second in the sequence.

When the sequence is confirmed it records the smali snippet in `quark_analysis.parent_wrapper_mapping`.

**Sequence-check data flow**

```mermaid
flowchart LR
    subgraph "Stage4 inputs"
        FA["first_api_list"]
        SA["second_api_list"]
    end

    FA --> UP1["apkinfo.upperfunc(first_api)"]
    SA --> UP2["apkinfo.upperfunc(second_api)"]

    UP1 --> FI["find_intersection()
depth ≤ MAX_SEARCH_LAYER"]
    UP2 --> FI

    FI -->|"mutual_parent_function_list"| FPM1["find_previous_method()
→ first_wrapper[]"]
    FI -->|"mutual_parent_function_list"| FPM2["find_previous_method()
→ second_wrapper[]"]

    FPM1 --> CS["check_sequence(
mutual_parent,
first_wrapper,
second_wrapper)"]
    FPM2 --> CS

    CS -->|"True"| L4["quark_analysis.level_4_result
check_item[3]=True"]
```

Sources: [quark/core/quark.py:102-202](), [quark/core/quark.py:517-565](), [quark/utils/tools.py:17-43]()

---

## Stage 5 — Register Check

### `_evaluate_method`

[quark/core/quark.py:204-228]()

Creates a fresh `PyEval` instance, iterates the bytecode of `method` via `apkinfo.get_method_bytecode()`, and dispatches each instruction through `PyEval.eval`. Returns `pyeval.show_table()`, a `dict[int, list[RegisterObject]]` mapping register indices to their usage history.

### `check_parameter`

```
check_parameter(parent_method, first_method_list, second_method_list,
                first_method_keywords=None, second_method_keywords=None,
                regex=False)
```

[quark/core/quark.py:293-371]()

Calls `_evaluate_method(parent_method)` to get the register usage table, then iterates the Cartesian product of `first_method_list × second_method_list`, delegating each pair to `checkParameterOnSingleMethod`. On a match it appends to `quark_analysis.call_graph_analysis_list` and records the smali mapping. Returns `True` if any pair matched.

### `checkParameterOnSingleMethod`

[quark/core/quark.py:230-291]()

Uses `findMethodCallPairs` to find all `(firstCall, secondCall)` pairs where the same register was passed to both methods. If keywords are provided it further filters by calling `getMatchedKeywords` against the resolved primitive arguments of each call.

### `findMethodCallPairs`

[quark/core/quark.py:859-890]()

Static method. Scans all `RegisterObject` entries in the usage table, collects every `MethodCall` node (via `iterateInvolvedCalls`) matching the second method, then for each such call walks backward through its argument nodes (via `iteratePriorCalls`) looking for calls matching the first method. Yields `(firstCall, secondCall)` tuples.

### `getMatchedKeywords`

[quark/core/quark.py:373-412]()

Static method. Given a `MethodCall` node and a list of keywords, uses `iteratePriorPrimitives` to collect all primitive string values that contributed to the call's arguments, then checks each value for substring containment or regex match.

**Stage 5 data flow**

```mermaid
flowchart TD
    PM["parent_method"] --> EM["_evaluate_method(parent_method)
→ usageTable: dict[int, list[RegisterObject]]"]

    EM --> CPM["checkParameterOnSingleMethod(
usageTable, firstMethod, secondMethod,
keywords, regex)"]

    CPM --> FMP["findMethodCallPairs(usageTable,
firstMethodInfo, secondMethodInfo)
iterateInvolvedCalls() + iteratePriorCalls()"]

    FMP -->|"(firstCall, secondCall)"| KW{"keywords
provided?"}

    KW -->|"no"| YLD1["yield (pair, [])"]
    KW -->|"yes"| GMK["getMatchedKeywords(call, keywords, regex)
iteratePriorPrimitives()"]

    GMK -->|"matched"| YLD2["yield (pair, matchedKeywords)"]
    GMK -->|"no match"| DROP["skip pair"]
```

Sources: [quark/core/quark.py:204-412](), [quark/core/quark.py:859-890](), [quark/core/struct/valuenode.py:228-248](), [quark/core/struct/registerobject.py:124-129]()

---

## `QuarkAnalysis` — Result Accumulator

`QuarkAnalysis` ([quark/core/analysis.py]()) is instantiated once per `Quark` object. `clean_result()` resets per-rule state before each `run()`. The following fields are written during a run:

| Field | Type | Written at stage |
|---|---|---|
| `crime_description` | `str` | start of `run()` |
| `first_api` / `second_api` | `MethodObject` | Stage 3 |
| `level_2_result` | `list[MethodObject]` | Stage 2 |
| `level_3_result` | `list[set]` (two sets) | Stage 3 |
| `level_4_result` | `list[MethodObject]` | Stage 4 |
| `level_5_result` | `list[MethodObject]` | Stage 5 |
| `parent_wrapper_mapping` | `dict[str, smali]` | Stage 4 & 5 |
| `call_graph_analysis_list` | `list[dict]` | Stage 5 |

The following fields accumulate across multiple `run()` calls (one per rule):

| Field | Purpose |
|---|---|
| `json_report` | List of per-rule crime dicts (filled by `generate_json_report`) |
| `weight_sum` | Running total of weighted scores |
| `score_sum` | Running total of raw scores |
| `summary_report_table` | PrettyTable for `-s` output |
| `label_report_table` | PrettyTable for label-based output |

Sources: [quark/core/quark.py:14](), [quark/core/quark.py:459-578](), [quark/core/quark.py:580-683]()

---

## Reporting Methods

After calling `run(rule_obj)`, the caller is responsible for invoking one or more report methods to accumulate output. These are independent of the analysis itself.

| Method | Purpose |
|---|---|
| `generate_json_report(rule_obj)` | Appends a structured dict to `quark_analysis.json_report`; accumulates `weight_sum` and `score_sum` |
| `get_json_report()` | Returns the full JSON report dict (all rules combined) including threat level from `Weight` |
| `show_summary_report(rule_obj, threshold)` | Adds a row to `summary_report_table`; supports optional confidence threshold filtering |
| `show_detail_report(rule_obj)` | Prints per-stage findings to stdout |
| `show_label_report(rule_path, all_labels, table_version)` | Aggregates confidence values by label tag; supports `"max"` and `"detailed"` table modes |
| `show_call_graph(output_format)` | Iterates `call_graph_analysis_list` and calls `call_graph()` from `quark/utils/graph.py` |
| `show_rule_classification()` | Calls `get_rule_classification_data` then the three output functions in `quark/utils/output.py` |

The threat-level string in `get_json_report()` is produced by constructing a `Weight(score_sum, weight_sum)` and calling `w.calculate()`.

Sources: [quark/core/quark.py:580-857]()

---

## Class and Method Map

This diagram maps the high-level stage labels to their concrete code entities in `quark/core/quark.py`.

```mermaid
classDiagram
    class Quark {
        +apkinfo : BaseApkinfo
        +quark_analysis : QuarkAnalysis
        +run(rule_obj)
        +find_api_usage(class_name, method_name, descriptor_name)
        +find_intersection(first_method_set, second_method_set, depth)
        +method_recursive_search(depth, s1, s2)
        +find_previous_method(base_method, parent_function, wrapper)
        +check_sequence(mutual_parent, first_list, second_list)
        +check_parameter(parent_method, first_list, second_list, kw1, kw2, regex)
        +checkParameterOnSingleMethod(usageTable, fm, sm, kw1, kw2, regex)
        +_evaluate_method(method)
        +findMethodCallPairs(usageTable, firstInfo, secondInfo)$
        +getMatchedKeywords(methodCall, keywords, regex)$
        +generate_json_report(rule_obj)
        +get_json_report()
        +show_summary_report(rule_obj, threshold)
        +show_detail_report(rule_obj)
        +show_label_report(rule_path, all_labels, table_version)
        +show_call_graph(output_format)
        +show_rule_classification()
    }

    class QuarkAnalysis {
        +crime_description
        +first_api
        +second_api
        +level_2_result
        +level_3_result
        +level_4_result
        +level_5_result
        +parent_wrapper_mapping
        +call_graph_analysis_list
        +json_report
        +weight_sum
        +score_sum
        +summary_report_table
        +label_report_table
        +clean_result()
    }

    class RuleObject {
        +check_item : list[bool]
        +crime : str
        +permission : list
        +api : list
        +score : int
        +label : list
        +firstApiKeywords
        +secondApiKeywords
        +get_score(confidence)
    }

    class PyEval {
        +eval : dict
        +table_obj : TableObject
        +ret_stack : list
        +show_table()
        +get_method_pattern(class_name, method_name, descriptor)$
    }

    Quark --> QuarkAnalysis : "stores results in"
    Quark --> RuleObject : "reads rule from"
    Quark --> PyEval : "instantiates in _evaluate_method"
```

Sources: [quark/core/quark.py:46-891](), [quark/core/struct/ruleobject.py:11-136](), [quark/evaluator/pyeval.py:33-866]()

---

## Constants

| Name | Value | Location | Role |
|---|---|---|---|
| `MAX_SEARCH_LAYER` | `3` | [quark/core/quark.py:43]() | Maximum recursion depth in `find_intersection` / `method_recursive_search` |

---

# Page: APK Info Backend Layer

# APK Info Backend Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/apkinfo.py](quark/core/apkinfo.py)
- [quark/core/apkpatcher.py](quark/core/apkpatcher.py)
- [quark/core/interface/baseapkinfo.py](quark/core/interface/baseapkinfo.py)
- [quark/core/quark.py](quark/core/quark.py)
- [quark/core/r2apkinfo.py](quark/core/r2apkinfo.py)
- [quark/core/rzapkinfo.py](quark/core/rzapkinfo.py)
- [quark/utils/logger.py](quark/utils/logger.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_apkinfo.py](tests/core/test_apkinfo.py)
- [tests/core/test_apkpatcher.py](tests/core/test_apkpatcher.py)

</details>



This page documents the APK info abstraction layer: the `BaseApkinfo` interface and its four concrete implementations (`AndroguardImp`, `RizinImp`, `R2Imp`, `ShurikenImp`). It covers what the interface contracts require, how each backend fulfills them, how to select a backend, and their known trade-offs.

For how the `Quark` analysis engine consumes the backend, see [Analysis Engine](#4.1). For the AXML parsing used internally by the backends, see [AXML Parsing](#4.5). For anti-analysis patching applied before parsing, see [APK Patching](#4.6).

---

## Overview

The APK info layer decouples the rest of the analysis pipeline from the specific disassembly tool used to inspect an APK or DEX file. The `Quark` class holds a reference to a single `BaseApkinfo` instance (`self.apkinfo`) and calls its methods during all five analysis stages. Swapping backends requires only passing a different `core_library` string at construction time.

**Class hierarchy:**

```mermaid
classDiagram
    class BaseApkinfo {
        +filename str
        +filesize int
        +md5 str
        +permissions List~str~
        +application XMLElement
        +activities List~XMLElement~
        +receivers List~XMLElement~
        +providers List~XMLElement~
        +ret_type str
        +core_library str
        +android_apis()* Set~MethodObject~
        +custom_methods()* Set~MethodObject~
        +all_methods()* Set~MethodObject~
        +find_method()* List~MethodObject~
        +upperfunc()* Set~MethodObject~
        +lowerfunc()* list~Tuple~
        +get_method_bytecode()* Generator
        +get_strings()* Set~str~
        +get_wrapper_smali()* Dict
        +superclass_relationships()* Dict
    }
    class AndroguardImp {
        +analysis MethodAnalysis
        -_convert_to_method_object()
    }
    class RizinImp {
        -_rz rzpipe
        -_get_methods_classified() Dict
        -_parse_smali() BytecodeObject
        -_parse_method_from_isj_obj()
    }
    class R2Imp {
        -_r2 r2pipe
        -_get_methods_classified() Dict
        -_parse_smali() BytecodeObject
        -_parse_method_from_isj_obj()
    }
    class ShurikenImp {
    }

    BaseApkinfo <|-- AndroguardImp
    BaseApkinfo <|-- RizinImp
    BaseApkinfo <|-- R2Imp
    BaseApkinfo <|-- ShurikenImp
```

Sources: [quark/core/interface/baseapkinfo.py:1-322](), [quark/core/apkinfo.py:1-298](), [quark/core/rzapkinfo.py:1-50](), [quark/core/r2apkinfo.py:1-50]()

---

## Backend Selection

The `Quark.__init__` method selects a backend by comparing the `core_library` string (lowercased) and instantiating the corresponding class. The default is `"androguard"`.

**Backend selection flow:**

```mermaid
flowchart TD
    A["Quark.__init__(apk, core_library)"]
    B{"core_library.lower()"}
    C["ShurikenImp(apk)"]
    D["RizinImp(apk)"]
    E["R2Imp(apk)"]
    F["AndroguardImp(apk)"]
    G["ValueError: unsupported"]

    A --> B
    B -->|"shuriken"| C
    B -->|"rizin"| D
    B -->|"radare2"| E
    B -->|"androguard"| F
    B -->|"other"| G
    C --> H["self.apkinfo = ..."]
    D --> H
    E --> H
    F --> H
```

Sources: [quark/core/quark.py:49-66]()

The CLI exposes this via the `--core-library` flag; the default value when unspecified is `androguard`.

---

## BaseApkinfo — The Abstract Interface

`BaseApkinfo` is defined in [quark/core/interface/baseapkinfo.py]() and provides:

1. **Shared file handling** — opens the file, applies the `ApkPatcher`, extracts `AndroidManifest.xml`.
2. **Concrete property implementations** — `filename`, `filesize`, `md5`, `permissions`, `application`, `activities`, `receivers`, `providers`.
3. **Abstract method contracts** — all analysis-specific operations that subclasses must implement.

### File Initialization

On construction, `BaseApkinfo.__init__` performs the following steps regardless of which subclass is used:

```mermaid
flowchart TD
    A["open(apk_filepath, 'rb')"]
    B["SeekableMMap(file.fileno(), ACCESS_COPY)"]
    C["_check_file_signature(data)"]
    D{"ret_type?"}
    E["ApkPatcher.patch(data)"]
    F["__extractAndroidManifest(data, tmp_dir)"]
    G["isPatched = False\n_manifest = None"]
    H["Subclass __init__ continues"]

    A --> B --> C --> D
    D -->|"APK"| E --> F --> H
    D -->|"DEX"| G --> H
```

Sources: [quark/core/interface/baseapkinfo.py:36-55]()

Key points:
- The file is memory-mapped with `mmap.ACCESS_COPY`, so in-place patching does not modify the original file on disk.
- `_check_file_signature` identifies `DEX` (magic `dex`), `APK` (magic `PK`), or `AXML` files.
- If the APK is patched, `self.isPatched` is `True` and the Rizin/R2 backends write the patched data to a temp file before opening it with their respective pipes.
- `_manifest` holds the path to the extracted `AndroidManifest.xml` temp file, or `None` for DEX inputs.

Sources: [quark/core/interface/baseapkinfo.py:67-78](), [quark/core/interface/baseapkinfo.py:310-321]()

### Manifest-Derived Properties

These properties are fully implemented in `BaseApkinfo` using `AxmlReader` (the pure-Python AXML implementation). Subclasses do not need to re-implement them unless they want to use a different AXML reader — `RizinImp` and `R2Imp` override these to use their own `AxmlReader` variant.

| Property | Return type | APK only? |
|---|---|---|
| `permissions` | `List[str]` | Yes — returns `[]` for DEX |
| `application` | `XMLElement \| None` | Yes — returns `None` for DEX |
| `activities` | `List[XMLElement] \| None` | Yes — returns `None` for DEX |
| `receivers` | `List[XMLElement] \| None` | Yes — returns `None` for DEX |
| `providers` | `List[XMLElement] \| None` | Yes — returns `None` for DEX |

Sources: [quark/core/interface/baseapkinfo.py:111-192]()

### Abstract Method Contract

Every subclass must implement these methods. The `Quark` analysis engine calls them directly as `self.apkinfo.<method>`.

| Method | Signature | Purpose |
|---|---|---|
| `android_apis` | `→ Set[MethodObject]` | All Android framework APIs referenced by the sample |
| `custom_methods` | `→ Set[MethodObject]` | All app-defined methods |
| `all_methods` | `→ Set[MethodObject]` | Union of the two above |
| `find_method` | `(class_name, method_name, descriptor) → List[MethodObject]` | Lookup by signature; parameters default to `".*"` (wildcard) |
| `upperfunc` | `(MethodObject) → Set[MethodObject]` | Cross-references **from** the method — its callers |
| `lowerfunc` | `(MethodObject) → List[Tuple[MethodObject, int]]` | Cross-references **to** — what the method calls, with offsets |
| `get_method_bytecode` | `(MethodObject) → Generator[BytecodeObject]` | Dalvik bytecode instructions of the method |
| `get_strings` | `() → Set[str]` | All string literals in the binary |
| `get_wrapper_smali` | `(parent, first, second) → Dict` | The `invoke` bytecodes and hex values for two target calls inside a parent |
| `superclass_relationships` | `→ Dict[str, Set[str]]` | Class → set of its superclasses |

Sources: [quark/core/interface/baseapkinfo.py:193-305]()

---

## Concrete Implementations

### AndroguardImp

**File:** [quark/core/apkinfo.py]()  
**External dependency:** `androguard`

`AndroguardImp.__init__` calls `AnalyzeAPK(self.data, raw=True)` for APK files, which returns `(apk, dalvikvmformat, analysis)`. For DEX, it calls `get_default_session().addDEX(...)`. The `analysis` object is the central Androguard `Analysis` instance.

**Cache strategy:** The `cache` field on each `MethodObject` stores the Androguard `MethodAnalysis` object directly. This allows `upperfunc` and `lowerfunc` to call `method_analysis.get_xref_from()` and `method_analysis.get_xref_to()` without re-querying.

The static method `_convert_to_method_object` wraps a `MethodAnalysis` into `MethodObject` and is decorated with `@functools.lru_cache`, ensuring the same `MethodObject` instance is returned for the same `MethodAnalysis`.

Androguard warnings about `AndroidManifest.xml` parsing are suppressed because Quark uses its own AXML reader instead of Androguard's.

Sources: [quark/core/apkinfo.py:22-39](), [quark/core/apkinfo.py:286-297](), [quark/core/apkinfo.py:106-119]()

### RizinImp

**File:** [quark/core/rzapkinfo.py]()  
**External dependency:** `rzpipe`, system-installed `rizin`

`RizinImp` communicates with Rizin through `rzpipe`. The `_rz` property (a `cached_property`) opens the file with `rzpipe.open(...)` and runs `aa` (analyze all) before any queries are made.

**URI scheme:** DEX files are opened as `rzpipe.open(filepath)`; APK files use `rzpipe.open(f"apk://{filepath}")`.

**Cache strategy:** `MethodObject.cache` holds a `RizinCache(address, is_imported)` named tuple. All subsequent operations look up the method by address using Rizin commands.

**Key Rizin commands used:**

| Command | Purpose |
|---|---|
| `isj` | List all symbols — used to build the method dictionary |
| `is.j @ <addr>` | Symbol at a specific address — used to resolve callers/callees |
| `axtj @ <addr>` | Cross-references to an address — implements `upperfunc` |
| `pdfj @ <addr>` | Disassemble function to JSON — implements `lowerfunc`, `get_method_bytecode`, `get_wrapper_smali` |
| `izzj` | List all strings — implements `get_strings` |
| `icj` | List class info — implements `superclass_relationships` |

The `_get_methods_classified` method (cached with `@functools.lru_cache`) calls `isj` once, parses every symbol, and groups `MethodObject` instances by class name into a `defaultdict(list)`.

`_parse_smali` converts a Rizin disassembly string into a `BytecodeObject`. It handles edge cases: ranged registers (`v0..v5`), string address resolution for `const-string`, and `invoke-polymorphic` stripping.

Special characters (`<`, `>`, `$`) have meaning in Rizin's command language; `_escape_str_in_rizin_manner` replaces them with `_` when constructing address-based lookups.

Sources: [quark/core/rzapkinfo.py:43-86](), [quark/core/rzapkinfo.py:246-265](), [quark/core/rzapkinfo.py:433-466](), [quark/core/rzapkinfo.py:749-822]()

### R2Imp

**File:** [quark/core/r2apkinfo.py]()  
**External dependency:** `r2pipe`, system-installed `radare2`

`R2Imp` is structurally very similar to `RizinImp`. It uses `r2pipe` instead of `rzpipe` and stores addresses in `R2Cache(address, is_imported)`. The key behavioral differences arise from differences in how radare2 represents method names compared to Rizin:

- `_parse_method_from_isj_obj` in `R2Imp` uses a regex pattern `(^[\[|L].*)\.method\.(.*)(\(.*\).*)` against the `realname` field, while `RizinImp` uses a different parsing strategy based on flag names.
- String resolution for `const-string` uses `pfq z @ <addr>` (R2) vs. `pr @ <addr>` (Rizin).

`_escape_str_in_r2_manner` handles only `$` (radare2 does not assign special meaning to `<` and `>`).

Sources: [quark/core/r2apkinfo.py:43-86](), [quark/core/r2apkinfo.py:139-189](), [quark/core/r2apkinfo.py:633-641]()

### ShurikenImp

**File:** `quark/core/shurikenapkinfo.py`  
**External dependency:** Shuriken disassembler library

`ShurikenImp` follows the same `BaseApkinfo` contract. Based on test data, it reports 1,438 Android APIs and 3,999 custom methods for the reference sample — counts close to Androguard's but not identical.

Sources: [quark/core/quark.py:15-16](), [tests/core/test_apkinfo.py:283-292](), [tests/core/test_apkinfo.py:309-316]()

---

## MethodObject Cache Field

Each backend stores backend-specific data in `MethodObject.cache`. This is how the backend avoids re-querying for every operation:

| Backend | `MethodObject.cache` type | Contents |
|---|---|---|
| `AndroguardImp` | `MethodAnalysis` (androguard) | Full method analysis object; xref queries are method calls on it |
| `RizinImp` | `RizinCache(address, is_imported)` | Memory address for Rizin queries; `is_imported` flag |
| `R2Imp` | `R2Cache(address, is_imported)` | Memory address for R2 queries; `is_imported` flag |

Sources: [quark/core/apkinfo.py:286-297](), [quark/core/rzapkinfo.py:26-27](), [quark/core/r2apkinfo.py:26-27]()

---

## Data Flow: `upperfunc` Across Backends

The diagram below shows how the same logical operation — "find all callers of this method" — is fulfilled differently by each backend:

```mermaid
flowchart LR
    subgraph "Quark Analysis Engine"
        Q["self.apkinfo.upperfunc(method_object)"]
    end

    subgraph "AndroguardImp"
        AG1["method_object.cache\n(MethodAnalysis)"]
        AG2["method_analysis.get_xref_from()"]
        AG3["_convert_to_method_object(call)\nfor each caller"]
        AG1 --> AG2 --> AG3
    end

    subgraph "RizinImp"
        RZ1["method_object.cache\n(RizinCache.address)"]
        RZ2["rz.cmdj('axtj @ address')"]
        RZ3["_get_method_by_address(xref.from)\nfor each CALL xref"]
        RZ1 --> RZ2 --> RZ3
    end

    subgraph "R2Imp"
        R21["method_object.cache\n(R2Cache.address)"]
        R22["r2.cmdj('axtj @ address')"]
        R23["_get_method_by_address(xref.from)\nfor each CALL xref"]
        R21 --> R22 --> R23
    end

    Q --> AG1
    Q --> RZ1
    Q --> R21
```

Sources: [quark/core/apkinfo.py:106-112](), [quark/core/rzapkinfo.py:433-466](), [quark/core/r2apkinfo.py:376-409]()

---

## Backend Trade-offs

The test suite documents known limitations across backends. The table below summarizes what each backend supports, based on observed test skips and assertions.

| Capability | `androguard` | `rizin` | `radare2` | `shuriken` |
|---|---|---|---|---|
| `all_methods` count (reference APK) | 5,452 | > 0 (varies) | > 0 (varies) | 5,451 |
| `android_apis` count (reference APK) | 1,270 | > 0 | > 0 | 1,438 |
| `upperfunc` (xref from) | ✓ | ✓ | ✗ (upstream issue) | ✓ |
| `lowerfunc` (xref to) | ✓ | ✓ | ✗ (upstream issue) | ✓ |
| `get_method_bytecode` (complete) | ✓ | ✓ | ✗ (partial, latter part missing) | ✓ |
| `const-wide` bytecode | ✓ | ✗ | ✗ | ✓ |
| `get_strings` (complete) | ✓ | ✗ (partial) | ✗ (partial) | ✓ |
| `get_wrapper_smali` | ✓ | ✗ | ✗ | ✓ |
| External dependency | Python package only | system `rizin` | system `radare2` | Shuriken library |

Sources: [tests/core/test_apkinfo.py:420-440](), [tests/core/test_apkinfo.py:648-669](), [tests/core/test_apkinfo.py:629-646](), [tests/core/test_apkinfo.py:709-719](), [tests/core/test_apkinfo.py:721-786]()

> **Note:** The `radare2` backend is known to miss cross-references and bytecodes in the latter portions of methods. Prefer `androguard` (the default) or `rizin` for full analysis. Use `radare2` only when specifically integrating with an existing Radare2 workflow.

---

## APK Patching Integration

Before any backend parses an APK, `BaseApkinfo.__init__` calls `ApkPatcher.patch(self.data)` on the memory-mapped data. If patching occurs:

- For `AndroguardImp`: the patched `mmap` is passed directly to `AnalyzeAPK(self.data, raw=True)`.
- For `RizinImp` and `R2Imp`: because `rzpipe`/`r2pipe` require a file path, the patched bytes are written to a temp file (`patched.apk`) before the pipe is opened.

The `isPatched` flag on the instance records whether any patching was applied.

Sources: [quark/core/interface/baseapkinfo.py:44-51](), [quark/core/rzapkinfo.py:56-67](), [quark/core/r2apkinfo.py:54-67]()

---

# Page: Bytecode Evaluation (PyEval)

# Bytecode Evaluation (PyEval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/struct/registerobject.py](quark/core/struct/registerobject.py)
- [quark/core/struct/ruleobject.py](quark/core/struct/ruleobject.py)
- [quark/core/struct/valuenode.py](quark/core/struct/valuenode.py)
- [quark/evaluator/pyeval.py](quark/evaluator/pyeval.py)
- [quark/utils/tools.py](quark/utils/tools.py)
- [tests/core/struct/test_registerobject.py](tests/core/struct/test_registerobject.py)
- [tests/core/struct/test_ruleobject.py](tests/core/struct/test_ruleobject.py)
- [tests/core/struct/test_valuenode.py](tests/core/struct/test_valuenode.py)
- [tests/core/test_quark.py](tests/core/test_quark.py)
- [tests/evaluator/test_pyeval.py](tests/evaluator/test_pyeval.py)
- [tests/utils/test_tools.py](tests/utils/test_tools.py)

</details>



## Purpose and Scope

This page documents `PyEval` (`quark/evaluator/pyeval.py`), the component that simulates Dalvik bytecode execution to track register values and data flow through a method body. PyEval is driven during Stage 5 of the five-stage analysis pipeline; it is not an independent entry point. For the theory behind Stage 5, see [2.1](#2.1). For how `Quark.check_parameter` invokes PyEval, see [4.1](#4.1). For the data structures `RegisterObject`, `TableObject`, and `ValueNode` that PyEval populates, see [4.4](#4.4).

---

## Role in the Analysis Pipeline

PyEval enters at Stage 5: after a shared calling context (mutual parent) is confirmed in Stage 4, the analysis asks whether the two target APIs receive data flowing from the same register. `Quark.check_parameter` replays the bytecodes of the mutual parent method through PyEval, then queries the resulting `TableObject` for shared register provenance.

**Stage 5 data flow:**

```mermaid
flowchart TD
    MutualParent["mutual_parent method\n(MethodObject)"]
    Bytecodes["bytecode sequence\napkinfo.get_method_bytecode()"]
    Dispatch["PyEval.eval dict\n(opcode → handler method)"]
    Table["TableObject\nreg_idx → list[RegisterObject]"]
    RetStack["ret_stack\nlist[MethodCall]"]
    MoveResult["MOVE_RESULT / MOVE_RESULT_WIDE\n/ MOVE_RESULT_OBJECT handlers"]
    CheckParam["Quark.check_parameter()\nscans table for shared\nMethodCall nodes"]
    Stage5Result["check_item[4] = True/False"]

    MutualParent --> Bytecodes
    Bytecodes --> Dispatch
    Dispatch --> Table
    Dispatch --> RetStack
    RetStack --> MoveResult
    MoveResult --> Table
    Table --> CheckParam
    CheckParam --> Stage5Result
```

Sources: [quark/evaluator/pyeval.py:33-148](), [quark/core/quark.py]()

---

## PyEval Class Overview

`PyEval` is defined in [quark/evaluator/pyeval.py:33-870](). It takes one constructor argument.

**Constructor:** `PyEval(apkinfo)`

| Attribute | Type | Description |
|-----------|------|-------------|
| `eval` | `dict[str, callable]` | Dispatch table mapping Dalvik mnemonics to handler methods |
| `table_obj` | `TableObject` | Maps register indices to their `RegisterObject` histories |
| `ret_stack` | `list[MethodCall]` | Pending return values from non-void method invocations |
| `ret_type` | `str` | Dalvik type descriptor for the most recent pending return |
| `apkinfo` | `BaseApkinfo` subclass | Used for class hierarchy lookups during virtual dispatch |
| `type_mapping` | `dict[str, str]` | Maps primitive type names to Dalvik descriptor chars |

`show_table()` [quark/evaluator/pyeval.py:711-712]() returns the full `dict[int, list[RegisterObject]]`, which `check_parameter` queries after replay.

Sources: [quark/evaluator/pyeval.py:34-148](), [quark/evaluator/pyeval.py:711-712]()

---

## The Instruction Dispatch Table

The `eval` dict, assembled in `__init__` [quark/evaluator/pyeval.py:36-132](), maps every supported Dalvik mnemonic to a handler method. Calling code does `pyeval.eval[opcode](instruction_token_list)` for each bytecode instruction.

| Category | Representative Mnemonics | Handler(s) |
|----------|--------------------------|------------|
| invoke | `invoke-virtual`, `invoke-direct`, `invoke-static`, `invoke-interface`, `invoke-super`, `invoke-polymorphic`, `invoke-custom` (and `/range` variants) | `INVOKE_VIRTUAL`, `INVOKE_DIRECT`, `INVOKE_STATIC`, `INVOKE_INTERFACE`, `INVOKE_SUPER`, `INVOKE_POLYMORPHIC`, `INVOKE_CUSTOM` |
| move-result | `move-result`, `move-result-wide`, `move-result-object` | `MOVE_RESULT`, `MOVE_RESULT_WIDE`, `MOVE_RESULT_OBJECT` |
| instance | `new-instance`, `new-array` | `NEW_INSTANCE`, `NEW_ARRAY` |
| const | `const-string`, `const-string/jumbo`, `const-class`, `const`, `const/4`, `const/16`, `const/high16`, `const-wide`, `const-wide/16`, `const-wide/32`, `const-wide/high16` | `CONST_STRING`, `CONST_CLASS`, `CONST`, `CONST_FOUR`, `CONST_SIXTEEN`, `CONST_HIGHSIXTEEN`, `CONST_WIDE`, `CONST_WIDE_SIXTEEN`, `CONST_WIDE_THIRTY_TWO`, `CONST_WIDE_HIGHSIXTEEN` |
| move | `move`, `move/from16`, `move/16`, `move-object*`, `move-wide*`, `array-length` | `MOVE_KIND` |
| filled-array | `filled-new-array`, `filled-new-array/range` | `FILLED_NEW_ARRAY_KIND` |
| aget | `aget`, `aget-object`, `aget-boolean`, `aget-byte`, `aget-char`, `aget-short` | `AGET_KIND` |
| aget-wide | `aget-wide` | `AGET_WIDE_KIND` |
| aput | `aput`, `aput-object`, `aput-boolean`, `aput-byte`, `aput-char`, `aput-short` | `APUT_KIND` |
| aput-wide | `aput-wide` | `APUT_WIDE_KIND` |
| neg / not | `neg-int`, `neg-long`, `neg-float`, `neg-double`, `not-int` … `not-double` | `NEG_AND_NOT_KIND` |
| type cast | `int-long`, `int-float`, `long-int`, `double-int`, … | `CAST_TYPE` |
| binop | `add-int`, `sub-float/2addr`, `mul-long/lit8`, … | `BINOP_KIND` |
| special | `move-exception`, `fill-array-data` | inline lambdas |

**Mnemonic-to-handler-to-internal-method wiring:**

```mermaid
flowchart LR
    subgraph "PyEval.eval dict"
        INV_V["\"invoke-virtual(-range)\""]
        INV_D["\"invoke-direct(-range)\""]
        INV_S["\"invoke-static(-range)\""]
        INV_I["\"invoke-interface(-range)\""]
        INV_SU["\"invoke-super(-range)\""]
        MR["\"move-result(-wide/-object)\""]
        CS["\"const-string(-jumbo)\""]
        CO["\"const(/4/16/high16)\""]
        CW["\"const-wide(...)\""]
        MK["\"move(-object/-wide/...)\""]
        AG["\"aget(-object/-byte/...)\""]
        BI["\"binop(...)\""]
        CT["\"type-cast(...)\""]
    end

    INV_V --> INVOKE_VIRTUAL["INVOKE_VIRTUAL()"]
    INV_D --> INVOKE_DIRECT["INVOKE_DIRECT()"]
    INV_S --> INVOKE_STATIC["INVOKE_STATIC()"]
    INV_I --> INVOKE_INTERFACE["INVOKE_INTERFACE()"]
    INV_SU --> INVOKE_SUPER["INVOKE_SUPER()"]

    INVOKE_VIRTUAL --> _invoke["_invoke(look_up=True)"]
    INVOKE_DIRECT --> _invoke2["_invoke(look_up=False)"]
    INVOKE_STATIC --> _invoke2
    INVOKE_INTERFACE --> _invoke3["_invoke(look_up=True)"]
    INVOKE_SUPER --> _invoke4["_invoke(look_up=True, skip_self=True)"]

    MR --> _move_result["_move_result()"]
    CS --> _assign_value["_assign_value(value_type=Ljava/lang/String;)"]
    CO --> _assign_value2["_assign_value()"]
    CW --> _assign_value_wide["_assign_value_wide()"]
    MK --> _move_value_to_register["_move_value_to_register()"]
    AG --> _move_value_to_register
    BI --> _binop_dispatch["_move_value_to_register\n/_combine_value_to_register\n/_move_value_and_data_to_register"]
    CT --> _cast_dispatch["_move_value_to_register\n(one or two registers)"]
```

Sources: [quark/evaluator/pyeval.py:36-132]()

---

## Internal Helper Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `_invoke` | `(instruction, look_up, skip_self)` | Core logic for all invoke handlers. Builds a `MethodCall` node, fills missing argument types, updates `called_by_func`, pushes to `ret_stack` if non-void. |
| `_move_result` | `(instruction)` | Pops `ret_stack`, wraps result in `RegisterObject`, inserts into `table_obj`. |
| `_assign_value` | `(instruction, value_type)` | Creates a `Primitive` node for a literal; inserts `RegisterObject` at destination. |
| `_assign_value_wide` | `(instruction, value_type)` | Same, but writes to two consecutive registers for `long`/`double`. |
| `_move_value_to_register` | `(instruction, str_format, wide, value_type)` | Reads source registers, creates a `BytecodeOps` or copies value node, inserts at destination. |
| `_move_value_and_data_to_register` | `(instruction, str_format, wide, value_type)` | Variant of above that also incorporates a literal data operand. |
| `_combine_value_to_register` | `(instruction, str_format, wide, value_type)` | For 2addr forms where destination is also the first source. |
| `_transfer_register` | `(source_list, destination, str_format, data, value_type)` | Low-level: reads source `RegisterObject`s, builds value node, inserts at destination. |
| `_move_object` | `(src_reg_idx, dest_reg_idx)` | Shares the same `RegisterObject` instance between two slots (aliasing, not copying). |
| `_lookup_implement` | `(instance_type, method_full_name, skip_self)` | Walks the class hierarchy to find the concrete implementation for virtual/interface dispatch. |

Sources: [quark/evaluator/pyeval.py:150-867]()

---

## The ret_stack Mechanism

Dalvik separates method invocation (`invoke-*`) from capturing the return value (`move-result*`) into two distinct instructions. PyEval bridges this with `ret_stack` and `ret_type`.

**Sequence for a non-void invoke followed by move-result:**

```mermaid
sequenceDiagram
    participant Caller as "Quark.check_parameter"
    participant EvalInvoke as "PyEval.eval[\"invoke-virtual\"]"
    participant _invoke as "_invoke()"
    participant Stack as "ret_stack"
    participant EvalMR as "PyEval.eval[\"move-result-object\"]"
    participant _moveResult as "_move_result()"
    participant Table as "TableObject"

    Caller->>EvalInvoke: "instruction = [opcode, v0, v1, \"Lfoo;->bar()Ljava/lang/String;\"]"
    EvalInvoke->>_invoke: "delegates"
    _invoke->>Stack: "append(MethodCall(\"Lfoo;->bar()Ljava/lang/String;\", args))"
    Note over _invoke: "ret_type = \"Ljava/lang/String;\""

    Caller->>EvalMR: "instruction = [\"move-result-object\", \"v2\"]"
    EvalMR->>_moveResult: "delegates"
    _moveResult->>Stack: "pop() → MethodCall"
    _moveResult->>Table: "insert(2, RegisterObject(MethodCall, \"Ljava/lang/String;\"))"
```

If the invoked method returns `void` (descriptor ending in `)V`), nothing is pushed to `ret_stack` [quark/evaluator/pyeval.py:232-234]().

Sources: [quark/evaluator/pyeval.py:232-237](), [quark/evaluator/pyeval.py:239-252]()

---

## Instruction Category Details

### invoke-kind

All invoke handlers call `_invoke`. The `look_up` and `skip_self` flags control virtual dispatch resolution:

| Mnemonic | `look_up` | `skip_self` | Notes |
|----------|-----------|-------------|-------|
| `invoke-virtual` | `True` | `False` | Looks up in instance's own class first |
| `invoke-interface` | `True` | `False` | Same lookup; useful for interface implementors |
| `invoke-super` | `True` | `True` | Starts lookup at superclass, skips declaring class |
| `invoke-direct` | `False` | `False` | No lookup; direct call (constructors, private methods) |
| `invoke-static` | `False` | `False` | No lookup; no `this` argument |
| `invoke-polymorphic` | `False` | `False` | No lookup |
| `invoke-custom` | `False` | `False` | No lookup |

Inside `_invoke` [quark/evaluator/pyeval.py:150-237]():

1. Instruction is unpacked as `[opcode, *reg_names, targetMethod]`.
2. If `look_up=True`, `_lookup_implement` is called to resolve the concrete method using the runtime type stored in the first register.
3. For registers with no tracked type, types are inferred from the method descriptor, accounting for the implicit `this` on non-static calls and the double-register occupancy of `long`/`double` parameters.
4. A `MethodCall` value node is constructed.
5. Each argument register's `called_by_func` list is appended with the new `MethodCall`. If the register bears an object (`bears_object()` is `True`) and is not a `String`, its `value` is also updated to the `MethodCall` to reflect potential mutation.
6. If the method is non-void, the `MethodCall` is pushed to `ret_stack`.

### const-kind

All const handlers use `_assign_value` or `_assign_value_wide`. They create a `Primitive` node wrapping the literal and insert a `RegisterObject` at the destination.

- `CONST_STRING` / `CONST_STRING/jumbo` — `value_type = "Ljava/lang/String;"` [quark/evaluator/pyeval.py:427-437]()
- `CONST_CLASS` — `value_type = "Ljava/lang/Class;"` [quark/evaluator/pyeval.py:439-441]()
- Integer constants (`const`, `const/4`, `const/16`, `const/high16`) — no type set; resolved from context later
- Wide variants (`const-wide*`) — write to registers `vx` and `vx+1` [quark/evaluator/pyeval.py:483-517]()

### move-kind

`MOVE_KIND` [quark/evaluator/pyeval.py:549-562]() handles `move`, `move/from16`, `move/16`, `move-object*`, `move-wide*`, and `array-length`.

For `move-object`, `_move_object` is called and the **same `RegisterObject` instance** is shared between source and destination (aliasing). All other variants copy the underlying value node to a new `RegisterObject`.

### aget-kind

`AGET_KIND` [quark/evaluator/pyeval.py:519-547]() models `vx = vy[vz]`. It reads the element type from the array register's `current_type` and calls `_move_value_to_register` with the format string `"{src0}[{src1}]"`, producing a `BytecodeOps` node.

### aput-kind

`APUT_KIND` [quark/evaluator/pyeval.py:601-610]() models `vy[vz] = vx`. The array register is updated with a `BytecodeOps` node using format `"{src0}[{src1}]:{src2}"`.

### binop-kind

`BINOP_KIND` [quark/evaluator/pyeval.py:674-709]() handles all arithmetic, bitwise, and shift operations. The result type is extracted from the mnemonic name (e.g. `add-int` → `I`). Wide types (`double`, `long`) require updating two registers.

| Form | Example Mnemonic | Sub-handler | Format String |
|------|-----------------|-------------|---------------|
| Standard | `add-int v0, v1, v2` | `_move_value_to_register` | `"binop({src0}, {src1})"` |
| 2addr | `add-int/2addr v0, v1` | `_combine_value_to_register` | `"binop({src0}, {src1})"` |
| Literal | `add-int/lit8 v0, v1, 5` | `_move_value_and_data_to_register` | `"binop({src0}, {data})"` |

### cast-kind

`CAST_TYPE` [quark/evaluator/pyeval.py:638-672]() handles all numeric type conversions (e.g. `int-float`, `double-int`). The result type is extracted from the second part of the mnemonic. Wide casts have additional logic:

- If the *source* is wide (`double` or `long`), both source registers are consumed.
- If the *destination* is wide, both `vx` and `vx+1` are written.

---

## Virtual Dispatch Resolution

When `look_up=True`, `_lookup_implement` [quark/evaluator/pyeval.py:734-779]() resolves virtual and interface calls to their concrete implementation. This improves accuracy by using the actual runtime type stored in the register rather than the declared type in the instruction.

**Algorithm:**

```mermaid
flowchart TD
    Start["Start: instance_type from register.current_type"]
    Pool["class_pool = {instance_type}\n(or superclasses if skip_self=True)"]
    Search["For each class_name in class_pool:\napkinfo.find_method(class_name, method_name, descriptor)"]
    Found["Return PyEval.get_method_pattern(class_name, name, descriptor)"]
    Expand["next_class_pool = superclass_relationships[class_name]"]
    End["Raise ValueError: implementation not found"]

    Start --> Pool
    Pool --> Search
    Search -->|"method_list non-empty"| Found
    Search -->|"not found"| Expand
    Expand -->|"class_pool not empty\nand not only Ljava/lang/Object;"| Search
    Expand -->|"only Ljava/lang/Object; or empty"| End
```

`apkinfo.superclass_relationships` is a dict provided by the backend; the lookup walks this hierarchy upward until the method is found or the hierarchy is exhausted.

Sources: [quark/evaluator/pyeval.py:734-779]()

---

## Value Node Tree

PyEval does not compute concrete runtime values. Instead, it builds a tree of immutable `ValueNode` objects ([quark/core/struct/valuenode.py]()) representing how each register's contents were symbolically derived.

**`ValueNode` class hierarchy:**

```mermaid
classDiagram
    class ValueNode {
        +resolve(evaluateArgs: bool) str
        #_getChildren() tuple
        #_assembleResolvedString(childStrs, evaluateArgs) str
        +__eq__(other) bool
        +__hash__() int
    }
    class Primitive {
        +value: Any
        +value_type: str|None
    }
    class MethodCall {
        +method: str
        +argumentNodes: tuple
        +getArguments(evaluateArgs) list
    }
    class BytecodeOps {
        +strFormat: str
        +operands: tuple
        +data: Any
    }
    ValueNode <|-- Primitive
    ValueNode <|-- MethodCall
    ValueNode <|-- BytecodeOps
```

| Class | Created by | Represents |
|-------|------------|------------|
| `Primitive` | `_assign_value`, `_assign_value_wide` | A literal value: a string constant, numeric constant, or class reference |
| `MethodCall` | `_invoke`, `FILLED_NEW_ARRAY_KIND` | A method invocation with a `method` string and a tuple of argument `ValueNode`s |
| `BytecodeOps` | `_transfer_register` (multi-source), array ops, binop, cast | A bytecode operation using a `strFormat` template (e.g. `"binop({src0}, {src1})"`) with operand nodes |

`resolve()` performs an iterative depth-first traversal to produce a human-readable string. The implementation uses a `WeakValueDictionary` cache to avoid recomputing repeated subtrees [quark/core/struct/valuenode.py:136-196](). Cycles in the graph (which should not occur in well-formed bytecode) are detected and emitted as `<recursion>`.

`iteratePriorCalls`, `iteratePriorPrimitives`, and `iteratePriorNodes` in [quark/core/struct/valuenode.py:199-248]() traverse the value node tree breadth-first to enumerate all `MethodCall` or `Primitive` ancestors. These are used by `Quark.check_parameter` to compare the provenance of register values across two API call sites.

Sources: [quark/core/struct/valuenode.py:1-272]()

---

## Register State: RegisterObject and TableObject

**`RegisterObject`** ([quark/core/struct/registerobject.py:15-130]()) captures a single register's state at one point in the execution trace:

| Field | Type | Description |
|-------|------|-------------|
| `value` | `ValueNode` | Symbolic value in the register |
| `current_type` | `str\|None` | Dalvik type descriptor (`I`, `Ljava/lang/String;`, `[B`, etc.) |
| `called_by_func` | `list[MethodCall]` | Every `MethodCall` that has consumed this register as an argument |

`bears_object()` returns `True` if `current_type` is `None` or starts with `L`, indicating a reference type [quark/core/struct/registerobject.py:114-122]().

`iterateInvolvedCalls()` yields all `MethodCall` nodes transitively reachable through `called_by_func` [quark/core/struct/registerobject.py:124-129]().

**`TableObject`** (referenced in [quark/evaluator/pyeval.py:145]()) acts as the register file. It maps each register index to a list of `RegisterObject` instances, preserving the full history of writes. Key methods:

| Method | Description |
|--------|-------------|
| `insert(index, obj)` | Appends a `RegisterObject` to the history for register `index` |
| `getLatestRegValue(index)` | Returns the most recently inserted `RegisterObject` for `index` |
| `getRegValues(index)` | Returns the full history list for `index` |
| `getTable()` | Returns the complete `dict[int, list[RegisterObject]]` |

**Data flow from a single bytecode instruction to the register table:**

```mermaid
flowchart LR
    I["Dalvik instruction\n[opcode, regs..., operand]"]
    D["PyEval.eval[opcode](instruction)"]
    H["Handler method\ne.g. INVOKE_VIRTUAL, CONST_STRING"]
    V["Create ValueNode\n(Primitive / MethodCall / BytecodeOps)"]
    R["Create RegisterObject\n(value=ValueNode, current_type=...)"]
    T["TableObject.insert(dest_idx, RegisterObject)"]
    S["ret_stack.append(MethodCall)\nif return type is non-void"]

    I --> D --> H
    H --> V --> R --> T
    H --> S
```

Sources: [quark/core/struct/registerobject.py:15-130](), [quark/evaluator/pyeval.py:145-148](), [quark/evaluator/pyeval.py:265-289]()

---

## Primitive Type Mapping

`type_mapping` [quark/evaluator/pyeval.py:134-143]() translates primitive type names (as they appear in Dalvik mnemonics) to single-character Dalvik descriptor codes. This is used in `BINOP_KIND` and `CAST_TYPE` to set `value_type` on result registers.

| Type name in mnemonic | Dalvik descriptor |
|-----------------------|-------------------|
| `boolean` | `Z` |
| `byte` | `B` |
| `char` | `C` |
| `short` | `S` |
| `int` | `I` |
| `long` | `J` |
| `float` | `F` |
| `double` | `D` |

Types `J` and `D` are *wide*: they occupy two consecutive Dalvik registers. Any handler producing or consuming a `long` or `double` must also handle the `index + 1` register.

Sources: [quark/evaluator/pyeval.py:134-143]()

---

## get_method_pattern

The static method `get_method_pattern(class_name, method_name, descriptor)` [quark/evaluator/pyeval.py:854-866]() produces the canonical string form used throughout the codebase to identify a method:

```
Lcom/example/Foo;->bar(I Ljava/lang/String;)V
```

This is stored as the `method` field of every `MethodCall` node and is used for comparisons when `check_parameter` identifies which method calls correspond to the two APIs specified in a rule.

Sources: [quark/evaluator/pyeval.py:854-866]()

---

## Logging

The module-level `logger` decorator [quark/evaluator/pyeval.py:24-30]() is applied to most public handler methods. It logs the method name and arguments at `INFO` level. Logging is enabled only when `quark.config.DEBUG` is `True`; it is disabled by default [quark/evaluator/pyeval.py:21]().

Sources: [quark/evaluator/pyeval.py:9-30]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/apkinfo.py](quark/core/apkinfo.py)
- [quark/core/interface/baseapkinfo.py](quark/core/interface/baseapkinfo.py)
- [quark/core/rzapkinfo.py](quark/core/rzapkinfo.py)
- [quark/core/struct/registerobject.py](quark/core/struct/registerobject.py)
- [quark/core/struct/ruleobject.py](quark/core/struct/ruleobject.py)
- [quark/core/struct/valuenode.py](quark/core/struct/valuenode.py)
- [quark/evaluator/pyeval.py](quark/evaluator/pyeval.py)
- [quark/utils/tools.py](quark/utils/tools.py)
- [tests/core/struct/test_registerobject.py](tests/core/struct/test_registerobject.py)
- [tests/core/struct/test_ruleobject.py](tests/core/struct/test_ruleobject.py)
- [tests/core/struct/test_valuenode.py](tests/core/struct/test_valuenode.py)
- [tests/core/test_apkinfo.py](tests/core/test_apkinfo.py)
- [tests/core/test_quark.py](tests/core/test_quark.py)
- [tests/evaluator/test_pyeval.py](tests/evaluator/test_pyeval.py)
- [tests/utils/test_tools.py](tests/utils/test_tools.py)

</details>



This page documents the core data structures used throughout the quark-engine analysis pipeline. These types live primarily under `quark/core/struct/` and `quark/evaluator/`, and are consumed by the analysis engine (`Quark`), the bytecode evaluator (`PyEval`), and all APK info backends. For how these structures participate in the five-stage analysis logic, see [4.1](#4.1). For how `PyEval` uses `TableObject` and `RegisterObject` during bytecode simulation, see [4.3](#4.3).

---

## Structural Overview

The diagram below shows the relationships between all the key types.

**Struct relationships across the analysis pipeline**

```mermaid
classDiagram
    class "ValueNode" {
        <<abstract>>
        +resolve(evaluateArgs) str
        +_getChildren() tuple
        +_assembleResolvedString(childStrs, evaluateArgs) str
    }
    class "Primitive" {
        +value: Any
        +value_type: str
    }
    class "MethodCall" {
        +method: str
        +argumentNodes: tuple[ValueNode]
        +getArguments(evaluateArgs) list
    }
    class "BytecodeOps" {
        +strFormat: str
        +operands: tuple[ValueNode]
        +data: Any
    }
    class "RegisterObject" {
        +value: ValueNode
        +called_by_func: list[MethodCall]
        +current_type: str
        +bears_object() bool
        +iterateInvolvedCalls() Generator
    }
    class "TableObject" {
        +insert(index, RegisterObject)
        +getLatestRegValue(index) RegisterObject
        +getRegValues(index) list[RegisterObject]
        +getTable() dict[int, list[RegisterObject]]
    }
    class "BytecodeObject" {
        +mnemonic: str
        +registers: list[str]
        +parameter: Any
    }
    class "MethodObject" {
        +class_name: str
        +name: str
        +descriptor: str
        +cache: Any
        +access_flags: str
        +is_android_api() bool
    }
    class "RuleObject" {
        +check_item: list[bool]
        +crime: str
        +permission: list[str]
        +api: list[dict]
        +score: int
        +label: list[str]
        +firstApiKeywords: list or None
        +secondApiKeywords: list or None
        +get_score(confidence) float
    }

    "ValueNode" <|-- "Primitive"
    "ValueNode" <|-- "MethodCall"
    "ValueNode" <|-- "BytecodeOps"
    "RegisterObject" --> "ValueNode" : value
    "RegisterObject" --> "MethodCall" : called_by_func
    "TableObject" --> "RegisterObject" : stores lists of
```

Sources: [quark/core/struct/valuenode.py:1-249](), [quark/core/struct/registerobject.py:1-133](), [quark/core/struct/ruleobject.py:1-140](), [quark/evaluator/pyeval.py:1-70]()

---

## `ValueNode` and Its Subclasses

**File:** [quark/core/struct/valuenode.py]()

`ValueNode` is an abstract base class that represents a single node in a data-flow tree. During bytecode simulation, `PyEval` builds trees of `ValueNode` instances to track how values flow through Dalvik registers. The tree can later be `resolve()`d into a string for keyword matching and reporting.

All `ValueNode` subclasses use identity-based equality (`__eq__` returns `self is value`) and `id(self)` as the hash, so two distinct node instances are never considered equal even if their contents match. This is intentional — it enables tracking individual register assignments.

### `Primitive`

[quark/core/struct/valuenode.py:53-74]()

Represents a concrete value: a string constant, an integer literal, a class reference, etc.

| Field | Type | Description |
|---|---|---|
| `value` | `Any` | The raw Python value (e.g., `"SMS"`, `42`, `"Ljava/lang/String;"`) |
| `value_type` | `str \| None` | JVM type descriptor (e.g., `"I"`, `"Ljava/lang/String;"`, `None`) |

When `resolve()` is called, `evaluateArgument(value, value_type)` converts the raw string to the appropriate Python type (e.g., `"42"` with type `"I"` becomes the integer `42`).

### `MethodCall`

[quark/core/struct/valuenode.py:77-104]()

Represents the invocation of a method, linking it to the `ValueNode` trees that were passed as its arguments. This is the primary node that the analysis engine inspects when checking for shared register usage.

| Field | Type | Description |
|---|---|---|
| `method` | `str` | Full method signature in `Lclass;->name(desc)ret` format |
| `argumentNodes` | `tuple[ValueNode, ...]` | The argument trees passed to this call |

`getArguments(evaluateArgs=True)` walks `argumentNodes` and returns each argument's resolved value.

### `BytecodeOps`

[quark/core/struct/valuenode.py:107-131]()

Represents the result of a bytecode operation that is not a method call — for example, a binary operation, a type cast, or an array access. The result is encoded as a format string that references its operands by position.

| Field | Type | Description |
|---|---|---|
| `strFormat` | `str` | Template string with `{src0}`, `{src1}`, `{data}` placeholders |
| `operands` | `tuple[ValueNode, ...]` | Input value nodes |
| `data` | `Any` | Optional literal data (e.g., an array literal, a constant) |

For example, a `binop` instruction would produce a `BytecodeOps` with `strFormat="binop({src0}, {src1})"`.

### Resolution and Traversal Utilities

[quark/core/struct/valuenode.py:146-248]()

| Function | Description |
|---|---|
| `iterativeResolve(node, evaluateArgs)` | Iteratively resolves a `ValueNode` tree to a string; handles cycles via `<recursion>` sentinel |
| `iteratePriorCalls(methodCall)` | Yields all `MethodCall` nodes that transitively contribute arguments to the given call |
| `iteratePriorPrimitives(valueNode)` | Yields all `Primitive` leaf nodes reachable from the given node |
| `evaluateArgument(argument, typeHint)` | Converts a string value to `int`, `float`, or `bool` based on a JVM type hint |

Sources: [quark/core/struct/valuenode.py:1-272](), [tests/core/struct/test_valuenode.py:1-137]()

---

## `RegisterObject`

**File:** [quark/core/struct/registerobject.py]()

Represents the state of a single Dalvik virtual register at one point in time during bytecode simulation.

| Slot | Type | Description |
|---|---|---|
| `_value` | `ValueNode` | The current value in the register |
| `_called_by_func` | `list[MethodCall]` | All method calls that have consumed this register as an argument |
| `_current_type` | `str \| None` | JVM type of the register's current value |

Each time a method reads a register, it appends a `MethodCall` to `called_by_func`. This is what allows the analysis to determine whether two API calls share a register.

**`bears_object() → bool`** — Returns `True` if `current_type` is `None` or starts with `"L"`. This is used to decide whether a method invocation should update the register's `value` (since a method may mutate the internal state of an object).

**`iterateInvolvedCalls() → Generator[MethodCall]`** — Yields every `MethodCall` that has used this register, plus all prior calls that fed arguments into those calls (via `iteratePriorCalls`).

Sources: [quark/core/struct/registerobject.py:1-133](), [tests/core/struct/test_registerobject.py:1-87]()

---

## `TableObject`

**File:** `quark/core/struct/tableobject.py`

`TableObject` is the register file used by `PyEval`. It maps integer register indices to ordered lists of `RegisterObject` instances. The list grows as the same register is written more than once; `getLatestRegValue` always returns the most recent assignment.

| Method | Description |
|---|---|
| `insert(index, RegisterObject)` | Appends a new `RegisterObject` for the given register index |
| `getLatestRegValue(index)` | Returns the most recently inserted `RegisterObject` for the index |
| `getRegValues(index)` | Returns all `RegisterObject` instances for the index |
| `getTable()` | Returns the full `dict[int, list[RegisterObject]]` |

In `PyEval`, a single `TableObject` instance is held in `self.table_obj` and is shared across the entire bytecode simulation for one method. `PyEval.show_table()` delegates directly to `table_obj.getTable()`.

Sources: [quark/evaluator/pyeval.py:144-148](), [quark/evaluator/pyeval.py:711-712](), [tests/evaluator/test_pyeval.py:8-9](), [tests/evaluator/test_pyeval.py:271-275]()

---

## How `PyEval` Uses These Types Together

The following diagram shows how a single bytecode instruction transforms into entries in the register table.

**Data flow: bytecode instruction → TableObject**

```mermaid
flowchart LR
    A["BytecodeObject\n(mnemonic, registers, parameter)"]
    B["PyEval.eval dispatch"]
    C["_invoke / _assign_value\n/ _move_value_to_register"]
    D["Primitive / MethodCall / BytecodeOps\n(ValueNode)"]
    E["RegisterObject\n(value=ValueNode, current_type)"]
    F["TableObject\ndict[int, list[RegisterObject]]"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"insert(index, obj)"| F
```

Sources: [quark/evaluator/pyeval.py:150-290](), [quark/evaluator/pyeval.py:825-852]()

---

## `MethodObject`

**File:** `quark/core/struct/methodobject.py`

`MethodObject` is the universal representation of a single Dalvik method across all APK info backends. Every backend (`AndroguardImp`, `RizinImp`, `R2Imp`, `ShurikenImp`) converts its internal method representation into a `MethodObject`.

| Field | Type | Description |
|---|---|---|
| `class_name` | `str` | JVM class descriptor, e.g. `"Landroid/telephony/SmsManager;"` |
| `name` | `str` | Method name, e.g. `"sendTextMessage"` |
| `descriptor` | `str` | JVM method descriptor, e.g. `"(Ljava/lang/String; ...)V"` |
| `cache` | `Any` | Backend-specific data. For androguard: `MethodAnalysis`. For rizin: `RizinCache(address, is_imported)`. |
| `access_flags` | `str` | Access modifiers (e.g., `"public static"`) |

`MethodObject` uses `(class_name, name, descriptor)` for equality and hashing, so two objects with the same signature are considered the same method regardless of their `cache`. This means methods from different backends can be compared.

`is_android_api()` checks whether `class_name` starts with known Android package prefixes (`"Landroid/"`, `"Ljava/"`, etc.).

**Example construction across backends:**

| Backend | Source | Cache type |
|---|---|---|
| `AndroguardImp` | `_convert_to_method_object(MethodAnalysis)` | `MethodAnalysis` |
| `RizinImp` | `_parse_method_from_isj_obj(json_obj)` | `RizinCache(address, is_imported)` |

Sources: [quark/core/apkinfo.py:286-297](), [quark/core/rzapkinfo.py:236-244](), [tests/core/test_apkinfo.py:272-295]()

---

## `BytecodeObject`

**File:** `quark/core/struct/bytecodeobject.py`

`BytecodeObject` is the representation of a single decoded Dalvik bytecode instruction. It is produced by `get_method_bytecode()` in each backend and consumed by `PyEval`.

| Field | Type | Description |
|---|---|---|
| `mnemonic` | `str` | Instruction opcode name, e.g. `"invoke-virtual"`, `"const-string"` |
| `registers` | `list[str] \| None` | Register operands in `"vN"` format, e.g. `["v0", "v1"]` |
| `parameter` | `Any \| None` | Non-register operand: method reference, string literal, integer literal |

Two `BytecodeObject` instances are equal if `mnemonic`, `registers`, and `parameter` all match.

**Typical instruction forms:**

| Example instruction | `mnemonic` | `registers` | `parameter` |
|---|---|---|---|
| `const-string v4, "SMS"` | `"const-string"` | `["v4"]` | `"SMS"` |
| `invoke-virtual {v0, v1}, Lfoo;->bar()V` | `"invoke-virtual"` | `["v0", "v1"]` | `"Lfoo;->bar()V"` |
| `array-length v5, v5` | `"array-length"` | `["v5", "v5"]` | `None` |
| `return v0` | `"return"` | `["v0"]` | `None` |

Sources: [quark/core/rzapkinfo.py:749-822](), [quark/core/apkinfo.py:121-176](), [tests/core/test_apkinfo.py:450-487]()

---

## `RuleObject`

**File:** [quark/core/struct/ruleobject.py]()

`RuleObject` wraps a single JSON rule file and tracks detection state for one analysis run. Every call to `Quark.run(rule_obj)` operates on a `RuleObject`.

**Slots:**

| Slot | Type | Description |
|---|---|---|
| `check_item` | `list[bool]` (length 5) | One entry per analysis stage; `True` means the stage passed |
| `_crime` | `str` | Human-readable description of the detected behavior |
| `_permission` | `list[str]` | Required Android permissions |
| `_api` | `list[dict]` | Two API descriptors (`class`, `method`, `descriptor`, optional `match_keywords`) |
| `_score` | `int` | Base score used for confidence weighting |
| `_label` | `list[str]` | Classification labels (e.g., `["sms", "collection"]`) |
| `rule_filename` | `str` | Basename of the source JSON file |

**Properties:**

| Property | Returns | Description |
|---|---|---|
| `crime` | `str` | Short description of the rule |
| `permission` | `list[str]` | Required permissions list |
| `api` | `list[dict]` | The two target APIs |
| `score` | `int` | Base integer score |
| `label` | `list[str]` | Classification labels |
| `firstApiKeywords` | `list \| None` | `match_keywords` for the first API, or `None` if absent/empty |
| `secondApiKeywords` | `list \| None` | `match_keywords` for the second API, or `None` if absent/empty |

**`get_score(confidence) → float`**

Converts a stage number (1–5) to a weighted score using exponential growth:

```
score = (2^(confidence-1) × base_score) / 2^4
```

For a rule with `score=4`, the five confidence levels produce `0.25, 0.5, 1.0, 2.0, 4.0`.

**Mapping from JSON to `RuleObject`:**

```mermaid
flowchart LR
    J["rule JSON file\n(e.g. 00001.json)"]
    RO["RuleObject"]
    CI["check_item\n[False, False, False, False, False]"]
    CR["crime: str"]
    PM["permission: list"]
    AP["api: list[dict]\n(class, method, descriptor,\noptional match_keywords)"]
    SC["score: int"]
    LB["label: list[str]"]

    J -->|"RuleObject.__init__"| RO
    RO --> CI
    RO --> CR
    RO --> PM
    RO --> AP
    RO --> SC
    RO --> LB
```

Sources: [quark/core/struct/ruleobject.py:1-140](), [tests/core/struct/test_ruleobject.py:105-165]()

---

## Summary: Which Layer Uses Which Struct

The table below shows where each data structure is primarily created and consumed.

| Struct | Defined in | Created by | Consumed by |
|---|---|---|---|
| `RuleObject` | `quark/core/struct/ruleobject.py` | CLI / `Quark.run()` | `Quark` (all five stages) |
| `MethodObject` | `quark/core/struct/methodobject.py` | APK info backends | `Quark`, `PyEval`, reporting utilities |
| `BytecodeObject` | `quark/core/struct/bytecodeobject.py` | `get_method_bytecode()` in each backend | `PyEval` dispatch loop |
| `Primitive` | `quark/core/struct/valuenode.py` | `PyEval` (`_assign_value`) | `getArguments()`, `resolve()`, keyword matching |
| `MethodCall` | `quark/core/struct/valuenode.py` | `PyEval` (`_invoke`) | `RegisterObject.iterateInvolvedCalls()`, `Quark.findMethodCallPairs()` |
| `BytecodeOps` | `quark/core/struct/valuenode.py` | `PyEval` (`_transfer_register`) | `resolve()` for reporting |
| `RegisterObject` | `quark/core/struct/registerobject.py` | `PyEval` (every instruction handler) | `TableObject`, `Quark.check_parameter()` |
| `TableObject` | `quark/core/struct/tableobject.py` | `PyEval.__init__()` | `PyEval` throughout simulation |

Sources: [quark/evaluator/pyeval.py:33-148](), [quark/core/struct/ruleobject.py:11-54](), [quark/core/interface/baseapkinfo.py:195-275]()

---

# Page: AXML Parsing

# AXML Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/apkinfo.py](quark/core/apkinfo.py)
- [quark/core/axmlreader/__init__.py](quark/core/axmlreader/__init__.py)
- [quark/core/axmlreader/radare2/axml_definition](quark/core/axmlreader/radare2/axml_definition)
- [quark/core/axmlreader/rizin/axml_definition](quark/core/axmlreader/rizin/axml_definition)
- [quark/core/interface/baseapkinfo.py](quark/core/interface/baseapkinfo.py)
- [quark/core/rzapkinfo.py](quark/core/rzapkinfo.py)
- [tests/core/test_apkinfo.py](tests/core/test_apkinfo.py)
- [tests/core/test_axmlreader.py](tests/core/test_axmlreader.py)

</details>



This page covers the `AxmlReader` component and its binary Android XML (AXML) parsing pipeline. It explains the file format structures, how Rizin or Radare2 are used as parsing backends, and how the component produces a standard Python `ElementTree`. For the broader APK info abstraction layer that *calls* `AxmlReader`, see [4.2](#4.2). For APK patching that runs *before* the manifest is extracted, see [4.6](#4.6).

---

## Background

Android stores `AndroidManifest.xml` inside the APK as a compact binary format (AXML) rather than plain text. Quark-Engine cannot rely on Androguard's AXML parser for the Rizin and Radare2 backends because those backends have no equivalent built-in capability. The `AxmlReader` class fills that gap by using Rizin or Radare2 as a structured binary reader, delegating all low-level byte interpretation to them while implementing the higher-level chunk-walking logic itself.

Sources: [quark/core/axmlreader/__init__.py:1-20](), [quark/core/apkinfo.py:31-33]()

---

## Where AxmlReader Fits

**Figure 1 — AxmlReader call sites**

```mermaid
flowchart TD
    BaseApkinfo["BaseApkinfo\n(quark/core/interface/baseapkinfo.py)"]
    RizinImp["RizinImp\n(quark/core/rzapkinfo.py)"]
    AndroguardImp["AndroguardImp\n(quark/core/apkinfo.py)"]

    PythonImp["PythonImp\n(quark/core/axmlreader/python)"]
    AxmlReader["AxmlReader\n(quark/core/axmlreader/__init__.py)"]

    Manifest["AndroidManifest.xml\n(binary AXML, extracted from APK zip)"]

    BaseApkinfo -->|"permissions, application,\nactivities, receivers, providers"| PythonImp
    RizinImp -->|"permissions, application,\nactivities, receivers"| AxmlReader
    AndroguardImp -->|"suppresses androguard AXML\nlogging; does NOT use AxmlReader"| AxmlReader

    PythonImp --> Manifest
    AxmlReader --> Manifest
```

Sources: [quark/core/interface/baseapkinfo.py:18-19](), [quark/core/interface/baseapkinfo.py:121-191](), [quark/core/rzapkinfo.py:17-18](), [quark/core/rzapkinfo.py:278-334](), [quark/core/apkinfo.py:31-33]()

`BaseApkinfo` uses a pure-Python implementation (`PythonImp`) so it has no binary tool dependency. `RizinImp` uses `AxmlReader` with the `rizin` backend for the same manifest properties. A third variant using `radare2` is also supported.

---

## AXML Binary Format Overview

The format follows Android's `ResourceTypes.h` specification. The file is organized as a sequence of chunks, each prefixed by a `ResChunk_header`.

**Table 1 — Top-level chunk type constants**

| Constant | Value | Purpose |
|---|---|---|
| `RES_NULL_TYPE` | `0x0000` | Null / padding |
| `RES_STRING_POOL_TYPE` | `0x0001` | Global string pool |
| `RES_TABLE_TYPE` | `0x0002` | Resource table |
| `RES_XML_TYPE` | `0x0003` | Binary XML file header |

**Table 2 — XML chunk types (within an `RES_XML_TYPE` file)**

| Constant | Value | Meaning |
|---|---|---|
| `RES_XML_START_NAMESPACE_TYPE` | `0x0100` | Namespace declaration open |
| `RES_XML_END_NAMESPACE_TYPE` | `0x0101` | Namespace declaration close |
| `RES_XML_START_ELEMENT_TYPE` | `0x0102` | Element open tag |
| `RES_XML_END_ELEMENT_TYPE` | `0x0103` | Element close tag |
| `RES_XML_CDATA_TYPE` | `0x0104` | Character data |
| `RES_XML_RESOURCE_MAP_TYPE` | `0x0180` | Resource ID map (optional) |

Sources: [quark/core/axmlreader/__init__.py:22-44]()

---

## File Layout and Parsing Sequence

**Figure 2 — AXML file structure and `__init__` parsing steps**

```mermaid
flowchart TD
    A["File offset 0\naxml_ResChunk_header\n(type must be RES_XML_TYPE, size=8)"]
    B["Offset 8\naxml_ResStringPool_header\n(type must be RES_STRING_POOL_TYPE, headersize=28)\nstringCount, isUtf8, stringStart"]
    C["Offset 8 + string_pool_size\naxml_ResChunk_header\ncheck type"]
    D{"type ==\nRES_XML_RESOURCE_MAP_TYPE?"}
    E["Optional resource map\nskip map_size bytes"]
    F["XML element nodes\nwalked by __iter__"]

    A --> B --> C --> D
    D -->|"yes"| E --> F
    D -->|"no"| F
```

The constructor validates the header, locates the string pool, sets named flags (`string_pool_header`, `string_pool_index`, `string_pool_data`) in the Rizin/R2 session, then optionally skips the resource map. After construction, `self._ptr` points to the first XML node chunk.

Sources: [quark/core/axmlreader/__init__.py:92-210]()

---

## Backend Definition Files

`AxmlReader` loads a binary structure definition file via `pfo` before any parsing. These files use Rizin/Radare2 `pf` format syntax to declare C-like struct layouts that mirror the Android `ResourceTypes.h` structs.

**Table 3 — Defined structures and their fields**

| Struct name | Fields | Used to parse |
|---|---|---|
| `axml_ResChunk_header` | `type headersize size` | Every chunk header |
| `axml_Res_value` | `size res0 datatype data` | Attribute typed values |
| `axml_ResStringPool_ref` | `index` | Any reference into string pool |
| `axml_ResStringPool_header` | `header stringCount styleCount flags stringStart styleStart` | String pool header |
| `axml_ResXMLTree_node` | `header lineNumber comment` | Every XML node |
| `axml_ResXMLTree_attrExt` | `ns name attributeStart attributeSize attributeCount ...` | Element open-tag metadata |
| `axml_ResXMLTree_attribute` | `ns name rawValue typedValue` | Individual attributes |
| `axml_ResXMLTree_namespaceExt` | `prefix uri` | Namespace events |
| `axml_ResXMLTree_endElementExt` | `ns name` | Close-tag events |
| `axml_ResXMLTree_cdataExt` | `data typedData` | Character data |

The Rizin definition file uses `pfn` syntax and the Radare2 definition file uses `pf.` syntax, but the field layout is identical.

Sources: [quark/core/axmlreader/rizin/axml_definition:1-22](), [quark/core/axmlreader/radare2/axml_definition:1-23]()

The correct definition file is selected at construction time via `importlib.resources`:

```
base_path = f"quark.core.axmlreader.{core_library}"
axmlDefinitionPath = importlib.resources.files(base_path) / "axml_definition"
```

[quark/core/axmlreader/__init__.py:94-114]()

---

## Key Classes and Data Structures

**Figure 3 — AxmlReader class relationships**

```mermaid
classDiagram
    class AxmlReader {
        +_core : rzpipe | r2pipe
        +_file_size : int
        +_axml_size : int
        +_ptr : int
        +_stringCount : int
        +_isUtf8Used : bool
        +file_size : int
        +axml_size : int
        +get_string(index) str
        +get_attributes(chunk) List~ResValue~
        +get_xml_tree() XMLElementTree
        +__iter__() Iterator~ResChunkHeader~
    }

    class ResValue {
        <<namedtuple>>
        +namespace : int
        +name : int
        +type : int
        +value : int
        +data : int
    }

    class Res_value_type {
        <<enum>>
        TYPE_NULL
        TYPE_REFERENCE
        TYPE_STRING
        TYPE_INT_BOOLEAN
        TYPE_INT_DEC
        TYPE_INT_HEX
        ...
    }

    class AxmlException {
        <<Exception>>
        +message : str
    }

    AxmlReader --> ResValue : "get_attributes() returns"
    AxmlReader --> Res_value_type : "used in __convert_tag_to_xml_element"
    AxmlReader --> AxmlException : "raises on format errors"
```

Sources: [quark/core/axmlreader/__init__.py:46-84](), [quark/core/axmlreader/__init__.py:78-84]()

`ResChunkHeader` is a plain `Dict[str, Any]`. Its keys vary by chunk type:

**Table 4 — `ResChunkHeader` dict keys by node type**

| Node type | Keys always present | Additional keys |
|---|---|---|
| `RES_XML_START_ELEMENT_TYPE` | `Address`, `Type` | `Namespace`, `Name` |
| `RES_XML_END_ELEMENT_TYPE` | `Address`, `Type` | `Namespace`, `Name` |
| `RES_XML_START_NAMESPACE_TYPE` | `Address`, `Type` | `Prefix`, `Uri` |
| `RES_XML_END_NAMESPACE_TYPE` | `Address`, `Type` | `Prefix`, `Uri` |
| `RES_XML_CDATA_TYPE` | `Address`, `Type` | `Data` |

Sources: [quark/core/axmlreader/__init__.py:218-292]()

---

## Iteration Protocol (`__iter__`)

Calling `iter(axml)` on an `AxmlReader` walks through each XML node chunk sequentially. For each chunk it:

1. Reads an `axml_ResXMLTree_node` at `self._ptr` via `pfj`.
2. Validates `header_size == 16`.
3. Dispatches on `node_type` to read the appropriate `ext` struct.
4. Yields a `ResChunkHeader` dict.
5. Advances `self._ptr` by `node_size`.

Unrecognized chunk types are silently skipped (the pointer is advanced and the chunk is not yielded).

Sources: [quark/core/axmlreader/__init__.py:218-292]()

---

## String Pool Access (`get_string`)

All string values in AXML are stored by index into the string pool. `get_string(index)` uses the named flags set during construction to resolve an index to the actual string:

- If the file uses UTF-8 (flag bit `1 << 8` set in `flags`), it reads using format `z` (null-terminated ASCII/UTF-8).
- Otherwise it reads using format `Z` (null-terminated UTF-16).

The lookup formula executed in the Rizin/R2 session is:

```
pfj {z|Z} @ string_pool_data + `pfv n4 @ string_pool_index + {index}*4` + 2
```

Results are cached via `functools.lru_cache`.

Sources: [quark/core/axmlreader/__init__.py:302-316]()

---

## Attribute Parsing (`get_attributes`)

`get_attributes(chunk)` only operates on `RES_XML_START_ELEMENT_TYPE` chunks. It:

1. Reads `axml_ResXMLTree_attrExt` to obtain `attributeStart`, `attributeSize`, and `attributeCount`.
2. Iterates `attributeCount` times, reading one `axml_ResXMLTree_attribute` per iteration.
3. Packs each attribute into a `ResValue` namedtuple.

`ResValue.namespace` and `ResValue.name` are string pool indices, not strings. Callers must call `get_string()` to resolve them. `ResValue.type` is an integer from `Res_value_type`. `ResValue.data` is the raw integer value.

Sources: [quark/core/axmlreader/__init__.py:318-352]()

---

## XML Tree Construction (`get_xml_tree`)

`get_xml_tree()` produces a standard `xml.etree.ElementTree.ElementTree` that callers such as `RizinImp.application` and `RizinImp.activities` can query with standard XPath expressions like `root.find("application")`.

**Figure 4 — `get_xml_tree` control flow**

```mermaid
flowchart TD
    A["get_xml_tree()"]
    B["iter(self) → file_iterator"]
    C["_find_manifest(file_iterator)\nadvance iterator to first 'manifest' element\nreturn XMLElement as root"]
    D["stack = root"]
    E{"next tag\nfrom file_iterator"}
    F["RES_XML_END_ELEMENT_TYPE\nstack.pop()"]
    G["RES_XML_START_ELEMENT_TYPE\n__convert_tag_to_xml_element(tag)\nparent.append(element)\nstack.push(element)"]
    H["XMLElementTree(root)"]

    A --> B --> C --> D --> E
    E -->|"end"| F --> E
    E -->|"start"| G --> E
    E -->|"exhausted"| H
```

`__convert_tag_to_xml_element` resolves each attribute name and value through `get_string()` and interprets the value type using `Res_value_type`:

- `TYPE_STRING` → `get_string(raw_data)`
- `TYPE_INT_BOOLEAN` → `bool(abs(raw_data))`
- All other types → the raw integer `data`

Attribute names are qualified with their namespace URI when `attr_namespace` is non-empty, using the Clark notation `{namespace_uri}attr_name`.

Sources: [quark/core/axmlreader/__init__.py:354-432]()

---

## Usage Patterns

**Iterating chunks manually** (as used by `RizinImp.permissions`):

```python
# quark/core/rzapkinfo.py, lines 278-290
axml = AxmlReader(self._manifest)
for tag in axml:
    label = tag.get("Name")
    if label and axml.get_string(label) == "uses-permission":
        attrs = axml.get_attributes(tag)
        if attrs:
            permission = axml.get_string(attrs[0].value)
```

**Getting the full XML tree** (as used by `RizinImp.activities`):

```python
# quark/core/rzapkinfo.py, lines 316-319
axml = AxmlReader(self._manifest)
root = axml.get_xml_tree()
return root.findall("application/activity")
```

Sources: [quark/core/rzapkinfo.py:278-290](), [quark/core/rzapkinfo.py:306-319]()

---

## Error Handling

`AxmlReader` raises `AxmlException` (a plain `Exception` subclass) for any structural violation detected during construction or iteration. The constructor checks:

| Check | Condition |
|---|---|
| File too large | `file_size > 0xFFFF_FFFF` |
| File too small | `file_size < 8` |
| Wrong file type | `data_type != RES_XML_TYPE` or `header_size != 8` |
| Declared size exceeds file | `axml_size > file_size` |
| String pool type wrong | `header_type != RES_STRING_POOL_TYPE` |
| String pool header size wrong | `header_size != 28` |
| String pool overflows file | `string_pool_size > axml_size - ptr` |
| Resource map overflows file | `map_size > axml_size - ptr` |

During iteration, `AxmlException` is raised if `header_size != 16` or if `node_size` would exceed remaining bytes.

Sources: [quark/core/axmlreader/__init__.py:121-209](), [quark/core/axmlreader/__init__.py:232-243]()

---

## Manifest Extraction

Before `AxmlReader` is called, `BaseApkinfo.__extractAndroidManifest()` extracts `AndroidManifest.xml` from the APK zip to a temporary directory and stores the path in `self._manifest`. This path is what is passed to `AxmlReader(file_path, ...)`.

[quark/core/interface/baseapkinfo.py:67-78]()

If the APK was patched (see [4.6](#4.6)), the patched in-memory data is written to disk before extraction occurs.

Sources: [quark/core/interface/baseapkinfo.py:46-51](), [quark/core/rzapkinfo.py:58-68]()

---

# Page: APK Patching

# APK Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/apkinfo.py](quark/core/apkinfo.py)
- [quark/core/apkpatcher.py](quark/core/apkpatcher.py)
- [quark/core/interface/baseapkinfo.py](quark/core/interface/baseapkinfo.py)
- [quark/core/r2apkinfo.py](quark/core/r2apkinfo.py)
- [quark/core/rzapkinfo.py](quark/core/rzapkinfo.py)
- [quark/utils/logger.py](quark/utils/logger.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_apkinfo.py](tests/core/test_apkinfo.py)
- [tests/core/test_apkpatcher.py](tests/core/test_apkpatcher.py)

</details>



This page documents the `ApkPatcher` component: what anti-analysis techniques it detects and corrects, how it modifies APK data in memory, and where it is invoked in the analysis pipeline. For an overview of the backends that consume the patched output, see [APK Info Backend Layer](#4.2). For AXML parsing (which runs on the manifest extracted after patching), see [AXML Parsing](#4.5).

---

## Purpose

Some APKs deliberately contain malformed ZIP or AXML data to defeat analysis tools. The `ApkPatcher` class detects and corrects these structural anomalies **in memory** before any backend (Androguard, Rizin, Radare2, or Shuriken) attempts to parse the file. It operates entirely on a copy of the file data via `mmap`, so the original file on disk is never modified.

---

## Key Types

| Type | File | Role |
|---|---|---|
| `SeekableMMap` | `quark/core/apkpatcher.py` | `mmap.mmap` subclass; adds `seekable()` for Python 3.12 compatibility |
| `ApkPatcher` | `quark/core/apkpatcher.py` | Static methods for detecting and patching APK anomalies |

**Diagram: ApkPatcher Class Structure**

```mermaid
classDiagram
    class SeekableMMap {
        +seekable() bool
    }
    class ApkPatcher {
        +patch(raw_data) bool
        -_find_eocd(raw_data) int
        -_parse_eocd(raw_data, eocd_offset) Tuple
        -_iter_cdh(raw_data, cdh_count, cdh_start_offset) Iterator
        -_patch_invalid_compression_method(raw_data, cdh_count, cdh_start_offset) bool
        -_patch_manifest_signature(raw_data, cdh_count, cdh_start_offset) bool
    }
    SeekableMMap --|> mmap
    ApkPatcher ..> SeekableMMap : "operates on"
```

Sources: [quark/core/apkpatcher.py:26-38](), [quark/core/apkpatcher.py:40-71]()

---

## Integration Point: BaseApkinfo

`ApkPatcher.patch()` is called once, unconditionally, in `BaseApkinfo.__init__()` for every APK file opened. The result is stored as `self.isPatched`.

**Diagram: Invocation in the Initialization Chain**

```mermaid
sequenceDiagram
    participant Caller as "RizinImp / R2Imp / AndroguardImp"
    participant Base as "BaseApkinfo.__init__"
    participant MMap as "SeekableMMap (ACCESS_COPY)"
    participant Patcher as "ApkPatcher.patch()"

    Caller->>Base: "__init__(apk_filepath)"
    Base->>MMap: "open file as ACCESS_COPY mmap"
    Base->>Patcher: "patch(self.data)"
    Patcher-->>Base: "True (patched) or False (clean)"
    Base->>Base: "self.isPatched = result"
    Base->>Base: "__extractAndroidManifest(self.data)"
    Base-->>Caller: "init complete"
```

Sources: [quark/core/interface/baseapkinfo.py:36-56]()

The `mmap.ACCESS_COPY` flag ensures that all writes performed by `ApkPatcher` affect only the in-memory copy, not the original file.

---

## Consumed by Rizin and Radare2 Backends

`AndroguardImp` reads directly from `self.data` (the in-memory mmap), so it automatically uses the patched bytes without any extra steps.

`RizinImp` and `R2Imp` pass the APK path as a filesystem URI (`apk://...`) to their respective tools via subprocess. These backends cannot use an in-memory buffer directly. If `self.isPatched` is `True`, both backends write the patched mmap data to a temporary file and redirect `self.apk_filepath` to point at it before opening the tool.

**Diagram: Backend Handling of Patched Data**

```mermaid
flowchart TD
    A["BaseApkinfo.__init__"] -->|"isPatched=True"| B{"backend?"}
    A -->|"isPatched=False"| C["use self.apk_filepath as-is"]
    B -->|"RizinImp"| D["write self.data to tmp/patched.apk\nself.apk_filepath = tmp/patched.apk\nopen rzpipe on apk://tmp/patched.apk"]
    B -->|"R2Imp"| E["write self.data to tmp/patched.apk\nself.apk_filepath = tmp/patched.apk\nopen r2pipe on apk://tmp/patched.apk"]
    B -->|"AndroguardImp"| F["AnalyzeAPK(self.data, raw=True)\n(reads mmap directly)"]
```

Sources: [quark/core/rzapkinfo.py:55-67](), [quark/core/r2apkinfo.py:54-66](), [quark/core/apkinfo.py:33-34]()

---

## ZIP Structure Background

An APK is a ZIP archive. The ZIP format defines three record types that `ApkPatcher` reads and modifies:

| Record | Signature | Role |
|---|---|---|
| Local File Header (LFH) | `PK\x03\x04` | Per-entry header immediately before file data |
| Central Directory Header (CDH) | `PK\x01\x02` | Per-entry metadata in the Central Directory |
| End of Central Directory (EOCD) | `PK\x05\x06` | Single record at end of archive; points to CDH |

The patcher navigates this structure by first locating the EOCD, then following its pointer to the CDH array, and finally (where needed) following each CDH's LFH offset pointer to reach raw file data.

---

## The `patch()` Method

`ApkPatcher.patch(raw_data)` is the public entry point. It orchestrates all detection and correction steps and returns `True` if any bytes were changed.

```mermaid
flowchart TD
    entry["ApkPatcher.patch(raw_data)"]
    eocd["_find_eocd(raw_data)\nrfind PK 05 06"]
    parse["_parse_eocd(raw_data, eocd_offset)\nread cdh_count, cdh_start_offset"]
    comp["_patch_invalid_compression_method(...)"]
    manifest["_patch_manifest_signature(...)"]
    ret["return compression_patched OR manifest_patched"]

    entry --> eocd --> parse --> comp --> manifest --> ret
```

All exceptions during any step are caught and suppressed via `suppress`, logged, and the method returns `False`. This prevents a malformed APK from crashing the entire analysis run.

Sources: [quark/core/apkpatcher.py:45-71]()

---

## Patch 1: Invalid Compression Method

**What it fixes:** Some APKs store a ZIP compression method code that falls outside the range defined by the ZIP specification. This causes many parsers and tools to fail when attempting to open the archive.

**Valid methods** are defined as:

```
VALID_COMPRESSION_METHODS = set(range(0, 21)) | set(range(93, 100))
```

The method `_patch_invalid_compression_method()` iterates over every CDH entry. For each entry whose compression method is not in `VALID_COMPRESSION_METHODS`, it performs three writes:

| Location | Field | New Value |
|---|---|---|
| CDH offset + 10 | Compression method | `0` (STORED) |
| CDH offset + 20 | Compressed size | Set equal to uncompressed size |
| LFH offset + 8 | Compression method | `0` (STORED) |
| LFH offset + 18 | Compressed size | Set equal to uncompressed size |

Setting compressed size equal to uncompressed size is required when the method is STORED, because the data is treated as raw bytes with no decompression applied.

Sources: [quark/core/apkpatcher.py:141-213](), [quark/core/apkpatcher.py:22-23]()

---

## Patch 2: Malformed AndroidManifest.xml Signature

**What it fixes:** Android binary XML (AXML) files must begin with the byte `0x03` as the first byte of the file content (the low byte of the `RES_XML_TYPE` chunk type `0x0003`). Some APKs store a different value there, causing AXML parsers to reject the manifest.

`_patch_manifest_signature()` scans the CDH entries for the entry named `AndroidManifest.xml`. When found:

1. It checks that the entry uses compression method `0` (STORED). Compressed manifests are not patched.
2. It calculates the data start offset by following: CDH → LFH offset → LFH filename/extra lengths → data start.
3. If `raw_data[data_offset] != 0x03`, it writes `0x03` at that position.
4. It recalculates the CRC-32 of the entire manifest content in 64 KB chunks.
5. It writes the new CRC to both the CDH (offset + 16) and the LFH (offset + 14).

The CRC update is necessary because most ZIP readers validate the checksum, and changing a byte without updating the CRC would cause extraction to fail.

Sources: [quark/core/apkpatcher.py:215-333]()

---

## Helper: `_iter_cdh()`

Both patching methods share the private helper `_iter_cdh()`, which walks the Central Directory and yields `(offset, is_valid_signature)` for each entry. Invalid CDH signatures are logged as warnings but do not stop iteration—the patcher attempts to parse and patch the entry anyway, since the entry boundaries can still be computed from the length fields.

The CDH entry size is computed as:
```
46 + filename_len + extra_field_len + comment_len
```

Sources: [quark/core/apkpatcher.py:105-138]()

---

## `SeekableMMap`

`SeekableMMap` is a minimal subclass of `mmap.mmap` that adds a `seekable()` method returning `True`. This is required because `zipfile.ZipFile` in Python 3.12 and earlier calls `seekable()` on file-like objects and raises an error if it is absent.

`BaseApkinfo.__init__()` always opens the APK through `SeekableMMap` with `mmap.ACCESS_COPY`, so the in-memory buffer supports both seeking and in-place writes without touching the original file.

Sources: [quark/core/apkpatcher.py:26-38](), [quark/core/interface/baseapkinfo.py:43]()

---

## End-to-End Flow Summary

**Diagram: Full ApkPatcher Integration Flow**

```mermaid
flowchart LR
    file["APK file on disk"]
    smmap["SeekableMMap\nACCESS_COPY in-memory buffer"]
    patcher["ApkPatcher.patch(self.data)"]
    comp_patch["_patch_invalid_compression_method\nfix ZIP compression method codes"]
    mani_patch["_patch_manifest_signature\nfix AXML first byte + CRC"]
    isPatched["self.isPatched = True / False"]
    ag["AndroguardImp\nreads self.data directly"]
    rz["RizinImp\nwrites tmp/patched.apk if isPatched"]
    r2["R2Imp\nwrites tmp/patched.apk if isPatched"]
    manifest["__extractAndroidManifest\nextracts AndroidManifest.xml from self.data"]

    file --> smmap --> patcher
    patcher --> comp_patch
    patcher --> mani_patch
    patcher --> isPatched
    smmap --> manifest
    isPatched --> ag
    isPatched --> rz
    isPatched --> r2
```

Sources: [quark/core/interface/baseapkinfo.py:36-78](), [quark/core/apkpatcher.py:45-71](), [quark/core/rzapkinfo.py:55-67](), [quark/core/r2apkinfo.py:54-66](), [quark/core/apkinfo.py:33-34]()

---

## Test Coverage

The test suite for this component is in `tests/core/test_apkpatcher.py`. It opens a real-world APK sample (`3d52b5728af...apk`) known to contain both patching triggers, applies `ApkPatcher.patch()`, and then opens the result with `zipfile.ZipFile` to verify:

- Every entry's `compress_type` is in `VALID_COMPRESSION_METHODS`.
- Every STORED entry has `compress_size == file_size`.
- `AndroidManifest.xml` exists and its first byte is `0x03`.

Sources: [tests/core/test_apkpatcher.py:21-66]()

---

# Page: Reports and Output

# Reports and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This section documents all output formats that quark-engine can produce from an APK analysis run. It covers the types of reports available, the internal methods and data structures that produce them, and how they are triggered. For details on specific output modes, see the child pages:

- For text-based report formats (summary, detail, JSON, label), see [Report Types](#5.1).
- For the HTML web report, see [Web Report Generation](#5.2).
- For call graph and rule classification output, see [Call Graphs and Classification Output](#5.3).

---

## Output Overview

Every output type is derived from two sources:

1. **`QuarkAnalysis`** — an accumulator object attached to the `Quark` instance that collects per-rule analysis results across the five analysis stages.
2. **`RuleObject`** — the rule being evaluated, which records which of the five `check_item` stages passed.

After `Quark.run(rule_obj)` completes, one or more reporting methods on the `Quark` class are called to produce output. The following diagram maps each output type to the method that produces it.

**Diagram: Output types and their producing methods**

```mermaid
flowchart LR
    subgraph "QuarkAnalysis State"
        QA["QuarkAnalysis\n(result accumulator)"]
    end

    subgraph "Quark Reporting Methods"
        SM["show_summary_report()"]
        DM["show_detail_report()"]
        JM["generate_json_report()\n+ get_json_report()"]
        LM["show_label_report()"]
        CG["show_call_graph()"]
        RC["show_rule_classification()"]
    end

    subgraph "Output Targets"
        T1["Terminal table\n(summary_report_table)"]
        T2["Terminal stdout\n(stage-by-stage detail)"]
        T3["JSON dict / file\n(json_report list)"]
        T4["Terminal table\n(label_report_table)"]
        T5["Graphviz / Plotly\ncall graph image"]
        T6["Table + JSON + Graph\n(parent function classification)"]
        T7["HTML web report\n(ReportGenerator)"]
    end

    QA --> SM --> T1
    QA --> DM --> T2
    QA --> JM --> T3
    QA --> LM --> T4
    QA --> CG --> T5
    QA --> RC --> T6
    T3 --> T7
```

Sources: [quark/core/quark.py:580-857]()

---

## Report Method Reference

The following table lists every reporting method on the `Quark` class, the CLI flag that invokes it, and the output it produces.

| Method | CLI flag | Output |
|---|---|---|
| `show_summary_report(rule_obj, threshold)` | `-s` | Colored `prettytable` row per rule |
| `show_detail_report(rule_obj)` | `-d` | Per-stage stdout text |
| `generate_json_report(rule_obj)` | (internal step for `-o`, `-w`) | Appends to `quark_analysis.json_report` |
| `get_json_report()` | `-o` | Top-level JSON dict (md5, threat level, crimes) |
| `show_label_report(rule_path, all_labels, table_version)` | `-l` | Label-grouped `prettytable` |
| `show_call_graph(output_format)` | `-g` | Graphviz or Plotly call graph image |
| `show_rule_classification()` | `-c` | Table + JSON + graph for parent function categorization |
| `ReportGenerator` (in `quark/webreport/generate.py`) | `-w` | HTML report from JSON data |

Sources: [quark/core/quark.py:580-857]()

---

## Data Flow Through the Reporting Pipeline

The diagram below maps code entities to the data each reporting method reads from `QuarkAnalysis`.

**Diagram: QuarkAnalysis fields consumed by each reporter**

```mermaid
flowchart TD
    subgraph "QuarkAnalysis fields"
        F1["json_report\n(list of crime dicts)"]
        F2["summary_report_table\n(PrettyTable)"]
        F3["label_report_table\n(PrettyTable)"]
        F4["level_2_result\n(found API MethodObjects)"]
        F5["level_3_result\n(caller sets per API)"]
        F6["level_4_result\n(sequence parent methods)"]
        F7["level_5_result\n(register-sharing parents)"]
        F8["parent_wrapper_mapping\n(method → smali snippet)"]
        F9["call_graph_analysis_list\n(dicts for graph building)"]
        F10["score_sum / weight_sum"]
    end

    subgraph "Reporters"
        R1["generate_json_report()"]
        R2["get_json_report()"]
        R3["show_summary_report()"]
        R4["show_detail_report()"]
        R5["show_label_report()"]
        R6["show_call_graph()"]
        R7["show_rule_classification()"]
    end

    F4 --> R1
    F5 --> R1
    F6 --> R1
    F7 --> R1
    F8 --> R1
    F1 --> R2
    F10 --> R2
    F10 --> R3
    F4 --> R4
    F5 --> R4
    F6 --> R4
    F7 --> R4
    F9 --> R6
    F9 --> R7
    F2 --> R3
    F3 --> R5
```

Sources: [quark/core/quark.py:580-857]()

---

## Confidence and Threat Level in Output

Every report format expresses the confidence for a given rule as:

```
confidence = check_item.count(True) * 20  (as a percentage string)
```

Each `True` entry in `rule_obj.check_item` represents one of the five analysis stages that passed [quark/core/quark.py:613-615](). The maximum is 100%.

The overall **threat level** (`Low Risk`, `Moderate Risk`, `High Risk`) is computed by the `Weight` class in `quark/utils/weight.py` using the accumulated `score_sum` and `weight_sum` across all rules. This is reported in the JSON output under the `threat_level` key [quark/core/quark.py:580-604]().

For a full explanation of how scores map to risk categories, see [Scoring and Confidence](#2.3).

---

## JSON Report Structure

`get_json_report()` returns a single dictionary with the following top-level fields:

| Field | Source |
|---|---|
| `md5` | `apkinfo.md5` |
| `apk_filename` | `apkinfo.filename` |
| `size_bytes` | `apkinfo.filesize` |
| `threat_level` | Computed by `Weight.calculate()` |
| `total_score` | `quark_analysis.score_sum` (rounded) |
| `crimes` | `quark_analysis.json_report` (list of per-rule dicts) |

Each entry in `crimes` is built by `generate_json_report()` and contains:

| Field | Content |
|---|---|
| `rule` | Rule filename |
| `crime` | Human-readable crime description |
| `label` | Label tags from the rule |
| `score` | Rule base score |
| `weight` | Weighted score for this confidence level |
| `confidence` | e.g. `"80%"` |
| `permissions` | Permissions checked at stage 1 (empty if failed) |
| `native_api` | APIs found at stage 2 |
| `combination` | API pair from stage 3 |
| `sequence` | Parent methods from stage 4, mapped to their smali snippet |
| `register` | Parent methods from stage 5 |

Sources: [quark/core/quark.py:606-683]()

---

## Label Report

`show_label_report()` provides an aggregated view across all rules that share the same `label` value. It has two display modes controlled by the `table_version` parameter:

| Mode (`table_version`) | Columns displayed |
|---|---|
| `"max"` | Label, Description, Number of rules, MAX Confidence % |
| `"detail"` | Label, Description, Number of rules, MAX Confidence %, AVG Confidence, Std Deviation, # Rules ≥ 80% |

Descriptions for labels are optionally loaded from a `label_desc.csv` file placed in the same directory as the rule files [quark/core/quark.py:724-792](). The CSV format is `label,description`.

Sources: [quark/core/quark.py:724-792]()

---

## Summary of Output Subsystems

| Subsystem | Key file(s) | Page |
|---|---|---|
| Summary, detail, JSON, label reports | `quark/core/quark.py` | [Report Types](#5.1) |
| HTML web report | `quark/webreport/generate.py` | [Web Report Generation](#5.2) |
| Call graph + rule classification | `quark/utils/graph.py`, `quark/utils/output.py` | [Call Graphs and Classification Output](#5.3) |
| Risk level calculation | `quark/utils/weight.py` | [Scoring and Confidence](#2.3) |
| CLI flags that trigger output | `quark/cli.py` | [Command-Line Interface](#3.1) |

---

# Page: Report Types

# Report Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/_sources/index.rst.txt](docs/build/html/_sources/index.rst.txt)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This page documents the report formats that quark-engine produces after running its five-stage analysis against an APK. It covers the data included in each format, how confidence and threat level are calculated and presented, and the mechanics of label-based and comparison reports.

For the web report (HTML output), see [Web Report Generation](#5.2). For call graph output and rule classification tables, see [Call Graphs and Classification Output](#5.3). For the scoring system that drives threat levels, see [Scoring and Confidence](#2.3).

---

## Report Types at a Glance

Every report draws from the same analysis results stored in `QuarkAnalysis` after `Quark.run()` is called for each rule. The specific report format is chosen by the CLI flag used or the method called directly.

| CLI Flag | Method | Report Type | Output Destination |
|---|---|---|---|
| `-s` / `--summary` | `show_summary_report()` | Summary table | stdout |
| `-d` / `--detail` | `show_detail_report()` | Per-stage detail | stdout |
| `-o` / `--output` | `generate_json_report()` + `get_json_report()` | JSON | file |
| `-l max` | `show_label_report(..., "max")` | Label summary table | stdout |
| `-l detailed` | `show_label_report(..., "detailed")` | Label detail table | stdout |
| `-C` / `--comparison` | (radar chart) | Comparison chart | file |
| `-g` / `--graph` | `show_call_graph()` | Call graph images | `call_graph_image/` dir |
| `-c` / `--classification` | `show_rule_classification()` | Classification table+graph | stdout + file |

Sources: [quark/core/quark.py:697-857]()

---

## Confidence and Threat Level

All report types share the same confidence calculation. Each of the five analysis stages contributes 20% when it passes.

**Confidence mapping:**

| `check_item` True count | Confidence | Highest Stage Reached |
|---|---|---|
| 0 | 0% | None |
| 1 | 20% | Permission check |
| 2 | 40% | Single native API found |
| 3 | 60% | Both APIs found together |
| 4 | 80% | Correct call sequence confirmed |
| 5 | 100% | Shared register confirmed |

The confidence per rule is computed as:

```python
confidence = f"{rule_obj.check_item.count(True) * 20}%"
```

[quark/core/quark.py:705]()

**Threat level** is a property of the entire APK (across all applied rules), not a single rule. It is computed by the `Weight` class in `quark/utils/weight.py` using `score_sum` and `weight_sum` accumulated across all rules. The result is one of: `Low Risk`, `Moderate Risk`, `High Risk`. For the exact formula, see [Scoring and Confidence](#2.3).

Sources: [quark/core/quark.py:580-604](), [quark/utils/weight.py]()

---

## Report Generation Architecture

The diagram below maps report methods to the data structures they consume.

**Report methods and their data sources**

```mermaid
flowchart TD
    RO["RuleObject\n(check_item, score, label, crime, permission, api)"]
    QA["QuarkAnalysis\n(level_2_result, level_3_result,\nlevel_4_result, level_5_result,\njson_report, summary_report_table,\nlabel_report_table, weight_sum, score_sum)"]
    W["Weight\n(quark/utils/weight.py)\n.calculate() → threat level string"]

    RO -->|"check_item, score"| SSR["show_summary_report()\n→ summary_report_table"]
    RO -->|"check_item"| SDR["show_detail_report()\n→ stdout"]
    RO -->|"check_item, label, score"| GJR["generate_json_report()\n→ json_report list"]
    QA -->|"level_2..5_result"| SDR
    QA -->|"level_2..5_result,\nparent_wrapper_mapping"| GJR
    QA -->|"weight_sum, score_sum"| W
    W -->|"threat_level string"| FJR["get_json_report()\n→ final JSON dict"]
    QA -->|"json_report"| FJR
    QA -->|"label_report_table"| SLR["show_label_report()\n→ label_report_table"]
    RO -->|"label"| SLR
```

Sources: [quark/core/quark.py:580-857]()

---

## Summary Report

The summary report displays a condensed table where each row represents one rule evaluated against the APK.

**Triggered by:** `quark -a <apk> -s` or `-s <rule_name>`

**Method:** `show_summary_report(rule_obj, threshold=None)` [quark/core/quark.py:697-722]()

Each row is added by `add_table_row()` [quark/core/quark.py:685-695]() to `quark_analysis.summary_report_table`.

**Columns:**

| Column | Source |
|---|---|
| Rule filename | `rule_obj.rule_filename` |
| Crime description | `rule_obj.crime` |
| Confidence % | `check_item.count(True) * 20` |
| Score | `rule_obj.score` |
| Weight | `rule_obj.get_score(conf)` |

The `-t` / `--threshold` flag filters rows, keeping only rules where confidence ≥ the given threshold. Valid values are `20`, `40`, `60`, `80`, `100`.

After all rules are processed, the `Weight` class is used on the accumulated `score_sum` / `weight_sum` to display a final threat level for the APK.

Sources: [quark/core/quark.py:685-722]()

---

## Detail Report

The detail report prints the specific evidence gathered at each stage for a single rule, showing which permissions, APIs, and methods are involved.

**Triggered by:** `quark -a <apk> -d` or `-d <rule_name>`

**Method:** `show_detail_report(rule_obj)` [quark/core/quark.py:794-838]()

Output is printed to stdout. Each section is only printed if the corresponding stage passed (`check_item[n]` is `True`).

**Sections emitted per rule:**

```mermaid
flowchart LR
    CI["check_item[0..4]"]
    CI -->|"[0] True"| P["1. Permission Request\nlists rule_obj.permission"]
    CI -->|"[1] True"| N["2. Native API Usage\nlists level_2_result full names"]
    CI -->|"[2] True"| C["3. Native API Combination\nlists level_3_result callers per API"]
    CI -->|"[3] True"| S["4. Native API Sequence\nlists level_4_result parent methods"]
    CI -->|"[4] True"| R["5. Native API Use Same Parameter\nlists level_5_result parent methods"]
```

The confidence percentage is printed at the top of each rule's detail block.

Sources: [quark/core/quark.py:794-838]()

---

## JSON Report

The JSON report provides machine-readable output containing APK metadata, overall threat level, and per-rule evidence at every stage.

**Triggered by:** `quark -a <apk> -o <output.json>`

**Methods:**
- `generate_json_report(rule_obj)` — called per rule; appends to `quark_analysis.json_report` [quark/core/quark.py:606-683]()
- `get_json_report()` — called once at the end; assembles the final report dict [quark/core/quark.py:580-604]()

**Top-level structure** (from `get_json_report()`):

| Field | Source |
|---|---|
| `md5` | `apkinfo.md5` |
| `apk_filename` | `apkinfo.filename` |
| `size_bytes` | `apkinfo.filesize` |
| `threat_level` | `Weight(score_sum, weight_sum).calculate()` |
| `total_score` | `int(score_sum + 0.5)` |
| `crimes` | list of per-rule crime dicts |

**Per-rule crime dict** (from `generate_json_report()`):

| Field | Content | Populated when |
|---|---|---|
| `rule` | Rule filename | Always |
| `crime` | Crime description string | Always |
| `label` | List of labels from rule | Always |
| `score` | Rule's base score | Always |
| `weight` | Weighted score for this conf level | Always |
| `confidence` | e.g. `"80%"` | Always |
| `permissions` | List of permission strings | Stage 1 passed |
| `native_api` | List of `{class, method, descriptor}` dicts | Stage 2 passed |
| `combination` | API pair from rule definition | Stage 3 passed |
| `sequence` | List of `{parent_method: smali_snippet}` | Stage 4 passed |
| `register` | List of `{parent_method: smali_snippet}` | Stage 5 passed |

**JSON structure diagram**

```mermaid
flowchart TD
    Root["{md5, apk_filename,\nsize_bytes, threat_level,\ntotal_score, crimes: [...]}"]
    Crime["{rule, crime, label,\nscore, weight, confidence,\npermissions, native_api,\ncombination, sequence, register}"]
    NativeAPI["{class, method, descriptor}"]
    SeqEntry["{parent_full_name: smali_wrapper}"]
    Root -->|"crimes[i]"| Crime
    Crime -->|"native_api[i]"| NativeAPI
    Crime -->|"sequence[i]"| SeqEntry
    Crime -->|"register[i]"| SeqEntry
```

Sources: [quark/core/quark.py:580-683]()

---

## Label Report

The label report aggregates rules by their `label` field and summarizes confidence statistics per label. It is useful for understanding which behavioral categories are most strongly detected in an APK.

**Triggered by:** `quark -a <apk> -l max` or `-l detailed`

**Method:** `show_label_report(rule_path, all_labels, table_version)` [quark/core/quark.py:724-792]()

The `all_labels` dict is built by the CLI as it processes rules: `{ label_string: [confidence_int, ...] }`. Each label maps to a list of confidence values (integers, not percentages) from all rules that carry that label.

An optional `label_desc.csv` file in the same directory as the rule files can provide human-readable descriptions for each label. The CSV format is:

```
label,description
network_exfil,Exfiltrates data over network
sms_abuse,Sends SMS without user consent
```

**Columns by table version:**

| Column | `max` mode | `detailed` mode |
|---|---|---|
| Label | ✓ | ✓ |
| Description | ✓ (from `label_desc.csv`) | ✓ |
| Number of rules | ✓ | ✓ |
| MAX Confidence % | ✓ | ✓ |
| AVG Confidence | — | ✓ (`np.mean`) |
| Std Deviation | — | ✓ (`np.std`) |
| \# Rules with Confidence ≥ 80% | — | ✓ (`np.count_nonzero`) |

The statistics are computed using `numpy` on the array of confidence values for each label.

Sources: [quark/core/quark.py:724-792]()

---

## Comparison Report

**Triggered by:** `quark -a <apk> -C`

The comparison report produces a radar chart that visualizes the maximum confidence reached per label across all applied rules. It is intended for comparing behavioral profiles between multiple APK samples side by side.

The underlying data source is the same label-to-confidence mapping used by the label report. The chart is produced via `plotly` and is documented in detail at [Call Graphs and Classification Output](#5.3).

---

## Relationships Between Reports and the Analysis Pipeline

The diagram below shows how the five-stage pipeline results feed into each report type.

**Analysis results to report mapping**

```mermaid
flowchart LR
    L1["check_item[0]\nPermission Check"]
    L2["check_item[1]\nlevel_2_result\nSingle API"]
    L3["check_item[2]\nlevel_3_result\nBoth APIs"]
    L4["check_item[3]\nlevel_4_result\nSequence"]
    L5["check_item[4]\nlevel_5_result\nSame Register"]

    L1 --> SUM["show_summary_report()\n(confidence only)"]
    L2 --> SUM
    L3 --> SUM
    L4 --> SUM
    L5 --> SUM

    L1 --> DET["show_detail_report()\n(per-stage evidence)"]
    L2 --> DET
    L3 --> DET
    L4 --> DET
    L5 --> DET

    L1 --> JSON["generate_json_report()\n(permissions, native_api,\ncombination, sequence, register)"]
    L2 --> JSON
    L3 --> JSON
    L4 --> JSON
    L5 --> JSON

    L1 --> LAB["show_label_report()\n(confidence per label)"]
    L2 --> LAB
    L3 --> LAB
    L4 --> LAB
    L5 --> LAB
```

Sources: [quark/core/quark.py:580-857]()

---

# Page: Web Report Generation

# Web Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/freshquark.py](quark/freshquark.py)
- [quark/script/frida/__init__.py](quark/script/frida/__init__.py)
- [quark/script/frida/agent.js](quark/script/frida/agent.js)
- [quark/webreport/analysis_report_layout.html](quark/webreport/analysis_report_layout.html)
- [quark/webreport/generate.py](quark/webreport/generate.py)
- [tests/script/test_frida.py](tests/script/test_frida.py)
- [tests/webreport/test_generate.py](tests/webreport/test_generate.py)

</details>



This page documents the web report subsystem of quark-engine: the `ReportGenerator` class, the two HTML templates it populates, the JSON data format it consumes, and how to trigger web report generation via the CLI. For documentation on the underlying JSON report format that feeds into the web report, see [Report Types](#5.1). For information on call graph and classification outputs, see [Call Graphs and Classification Output](#5.3).

---

## Overview

The web report subsystem converts a Quark JSON analysis result into a self-contained HTML file that can be opened in a browser. It supports two distinct report modes:

| Mode | Trigger | Template | Entry method |
|---|---|---|---|
| Analysis report | `-s` or `-d` combined with `-w` | `analysis_report_layout.html` | `get_analysis_report_html()` |
| Rule generation editor | `--generate-rule` combined with `-w` | `genrule_report_layout.html` | `get_rule_generate_editor_html()` |

All logic lives in [quark/webreport/generate.py](), and the templates reside alongside it in the `quark/webreport/` package directory.

Sources: [quark/webreport/generate.py:1-316](), [quark/cli.py:409-423]()

---

## Generating a Web Report

The `-w` / `--webreport` CLI flag specifies the output file path. When used in combination with `-s` (summary) or `-d` (detail), it produces an analysis report. When used with `--generate-rule`, it produces the rule generation editor.

```
quark -a sample.apk -s -w report.html
quark -a sample.apk --generate-rule ./output -w editor.html
```

If the provided path does not end in `.html`, the `.html` extension is appended automatically.

### CLI Code Path

**Analysis report path** ([quark/cli.py:409-423]()):

1. All rules are run and `data.generate_json_report(rule_checker)` is called for each.
2. `data.get_json_report()` returns the accumulated JSON dict.
3. `ReportGenerator(json_report).get_analysis_report_html()` produces the HTML string.
4. The string is written to the output file.

**Rule generation path** ([quark/cli.py:381-389]()):

1. A `RuleGeneration` object is created.
2. `generator.generate_rule(web_editor=webreport_file)` is called, which internally uses `ReportGenerator.get_rule_generate_editor_html()`.

Sources: [quark/cli.py:380-423]()

---

## ReportGenerator Class

**Location:** [quark/webreport/generate.py:4-252]()

The class is constructed with a single argument: the JSON report dictionary. The constructor immediately loads both HTML templates from the package using `importlib.resources`.

**Title: ReportGenerator — methods and collaborators**

```mermaid
flowchart TD
    constructor["ReportGenerator.__init__(json_report)"]
    layout1["analysis_report_layout.html\n(self.analysis_result_layout)"]
    layout2["genrule_report_layout.html\n(self.rulegenerate_layout)"]
    constructor -->|"loads via importlib.resources"| layout1
    constructor -->|"loads via importlib.resources"| layout2

    getAnalysis["get_analysis_report_html()"]
    getGenrule["get_rule_generate_editor_html()"]

    insertSampleInfo["insert_sample_information_html()"]
    insertRadar["insert_radarchart_html()"]
    insertReport["insert_report_html()"]
    insertGenrule["insert_genrule_report_html()"]
    getJsonReportHtml["get_json_report_html() [module-level]"]
    getFiveLabels["get_five_stages_labels() [module-level]"]
    getAllLabels["get_all_labels() [module-level]"]
    countConf["count_confidence_rule_number() [module-level]"]

    getAnalysis --> insertSampleInfo
    getAnalysis --> insertRadar
    getAnalysis --> insertReport
    getAnalysis --> getJsonReportHtml
    getAnalysis --> getFiveLabels
    getAnalysis --> getAllLabels
    getAnalysis --> countConf

    getGenrule --> insertGenrule
    getGenrule --> getJsonReportHtml
```

Sources: [quark/webreport/generate.py:4-91]()

---

## Analysis Report: Data Flow

**Title: JSON report to HTML — analysis report data flow**

```mermaid
flowchart LR
    jsonReport["json_report dict\n(from Quark.get_json_report())"]

    subgraph "Extraction"
        crimes["json_report[\"crimes\"]"]
        meta["apk_filename, md5, size_bytes"]
        confCounts["count_confidence_rule_number()\nfor each confidence level"]
        fiveLabels["get_five_stages_labels()\n→ labels at 100% confidence"]
        allLabels["get_all_labels()\n→ labels above 0% confidence"]
    end

    subgraph "HTML Insertion"
        iSample["insert_sample_information_html()\n→ replaces $filename$, $md5$,\n$filesize$, $effective_rules_number_*$"]
        iRadar["insert_radarchart_html()\n→ replaces $five_labels_html$,\n$all_labels_html$"]
        iReport["insert_report_html()\n→ replaces $report_content$"]
        iJson["get_json_report_html()\n→ replaces $report_data$\nwith inline JS variable"]
    end

    htmlOut["analysis_report_layout.html\n(final HTML string)"]

    jsonReport --> crimes
    jsonReport --> meta
    crimes --> confCounts
    crimes --> fiveLabels
    crimes --> allLabels

    confCounts --> iSample
    meta --> iSample
    fiveLabels --> iSample
    fiveLabels --> iRadar
    allLabels --> iRadar
    crimes --> iReport
    crimes --> iJson

    iSample --> htmlOut
    iRadar --> htmlOut
    iReport --> htmlOut
    iJson --> htmlOut
```

Sources: [quark/webreport/generate.py:53-91](), [quark/webreport/generate.py:255-316]()

---

## Template Placeholder System

Both HTML layouts use `$placeholder$` tokens that are replaced via Python string `.replace()` calls. The full set of placeholders for `analysis_report_layout.html` is listed below.

| Placeholder | Populated by | Content |
|---|---|---|
| `$filename$` | `insert_sample_information_html()` | APK file name |
| `$md5$` | `insert_sample_information_html()` | MD5 hash of the sample |
| `$filesize$` | `insert_sample_information_html()` | File size in MB (2 decimal places) |
| `$all_rules_number$` | `insert_sample_information_html()` | Total number of rules evaluated |
| `$effective_rules_number_100$` | `insert_sample_information_html()` | Count of rules at 100% confidence |
| `$effective_rules_number_80$` | `insert_sample_information_html()` | Count of rules at 80% confidence |
| `$effective_rules_number_60$` | `insert_sample_information_html()` | Count of rules at 60% confidence |
| `$effective_rules_number_40$` | `insert_sample_information_html()` | Count of rules at 40% confidence |
| `$effective_rules_number_20$` | `insert_sample_information_html()` | Count of rules at 20% confidence |
| `$effective_rules_number_0$` | `insert_sample_information_html()` | Count of rules at 0% confidence |
| `$five_labels_html$` | `insert_sample_information_html()` and `insert_radarchart_html()` | HTML tags for labels with 100% confidence crimes |
| `$all_labels_html$` | `insert_radarchart_html()` | Checkbox HTML for all labels above 0% |
| `$report_content$` | `insert_report_html()` | Table rows for each crime entry |
| `$report_data$` | `get_json_report_html()` | Inline `<script>` tag embedding full JSON as `var reportData` |

For `genrule_report_layout.html`, the relevant placeholders are `$genrule_report$`, `$filename$`, `$md5$`, `$filesize$`, and `$rule_numbers$`, populated by `insert_genrule_report_html()`.

Sources: [quark/webreport/generate.py:132-253](), [quark/webreport/analysis_report_layout.html:355-476]()

---

## Analysis Report Sections

The rendered `analysis_report_layout.html` contains four main sections.

### 1. Sample Information Panel

Populated by `insert_sample_information_html()` ([quark/webreport/generate.py:214-252]()). Displays:

- APK file name, MD5 hash, and file size.
- A circular progress indicator showing the count of 100%-confidence rules out of all rules evaluated.
- A breakdown of rule counts for each confidence level (100%, 80%, 60%, 40%, 20%, 0%).
- Label tags for behaviors detected at 100% confidence.

### 2. Radar Chart Panel

Populated by `insert_radarchart_html()` ([quark/webreport/generate.py:92-131]()). Contains:

- A Chart.js radar chart rendered in-browser. The chart axes are rule labels; each axis shows the maximum confidence achieved across all rules sharing that label.
- Checkbox controls for each label found above 0% confidence. Selecting checkboxes updates the radar chart interactively via JavaScript.
- A static display of labels that reached 100% confidence.

Some label names are shortened for display: `"power manager"` → `"power"`, `"accessibility service"` → `"accessibility"`, `"dexClassLoader"` → `"dex"`.

### 3. Filter Bar

Provides a keyword search input (filters the crime table by description) and a confidence-level dropdown filter. Both operate on the rendered table rows using inline JavaScript.

### 4. Crime Table

Populated by `insert_report_html()` ([quark/webreport/generate.py:178-212]()). Each row contains:

| Column | Source field | Notes |
|---|---|---|
| Rule No. | `crime["rule"]` | Filename stem only (before the first `.`) |
| Crime Description | `crime["crime"]` | Plain text description |
| Confidence | `crime["confidence"]` | Styled Bootstrap badge |

Confidence badge color mapping:

| Confidence | Bootstrap class |
|---|---|
| `0%` | `badge-secondary` |
| `20%` | `badge-success` |
| `40%` | `badge-info` |
| `60%` | `badge-primary` |
| `80%` | `badge-warning` |
| `100%` | `badge-danger` |

Sources: [quark/webreport/generate.py:178-212](), [quark/webreport/analysis_report_layout.html:346-645]()

---

## Embedded JSON Data

`get_json_report_html()` ([quark/webreport/generate.py:255-266]()) appends a `<script>` block to the HTML that assigns the full analysis result array to a JavaScript variable:

```
<script>var reportData = [...]</script>
```

The radar chart's interactive label-filtering logic reads directly from `reportData` at runtime in the browser, making the report fully self-contained without any server backend.

Sources: [quark/webreport/generate.py:255-266](), [quark/webreport/analysis_report_layout.html:477-498]()

---

## Rule Generation Editor Report

`get_rule_generate_editor_html()` ([quark/webreport/generate.py:30-51]()) targets a different workflow: displaying API pairs discovered during rule generation so a user can review and edit them before saving as rules.

The JSON input structure differs from the analysis report:

| Field | Description |
|---|---|
| `json_report["result"]` | List of generated rule candidate dicts |
| `json_report["apk_filename"]` | APK file name |
| `json_report["md5"]` | MD5 hash |
| `json_report["size_bytes"]` | File size in bytes |

Each entry in `result` is rendered as a table row by `insert_genrule_report_html()` ([quark/webreport/generate.py:132-176]()) showing:
- A sequential rule number (`rule["number"]`)
- API 1: class name (short form) + method name
- API 2: class name (short form) + method name
- An "Edit" button

`<` and `>` characters in API signatures are HTML-escaped (`&lt;`, `&gt;`) to prevent rendering issues.

Sources: [quark/webreport/generate.py:30-51](), [quark/webreport/generate.py:132-176]()

---

## Module-Level Helper Functions

These are standalone functions in [quark/webreport/generate.py](), called by the `ReportGenerator` methods.

| Function | Signature | Purpose |
|---|---|---|
| `get_json_report_html` | `(layout, data)` | Replaces `$report_data$` with an inline `<script>` embedding `data` as `var reportData` |
| `get_five_stages_labels` | `(data)` | Returns a `set` of labels from crime entries where `confidence == "100%"` |
| `get_all_labels` | `(data)` | Returns a `set` of labels from crime entries where `confidence != "0%"` |
| `count_confidence_rule_number` | `(data, confidence)` | Returns the integer count of crime entries matching the given confidence string |

Sources: [quark/webreport/generate.py:255-316]()

---

## External Dependencies in the Template

The `analysis_report_layout.html` template loads the following external resources at render time in the browser:

| Resource | Purpose |
|---|---|
| Bootstrap 4.4.1 (CDN) | Layout and badge styling |
| Font Awesome 4.7.0 (CDN) | Icons |
| Chart.js 3.7.1 (CDN) | Radar chart rendering |
| jQuery 3.4.1 (CDN) | DOM manipulation for search and label filtering |
| Google Fonts (CDN) | Roboto typeface |

The report requires an internet connection to render correctly. All analysis data is embedded locally in the file.

Sources: [quark/webreport/analysis_report_layout.html:1-15](), [quark/webreport/analysis_report_layout.html:477-643]()

---

# Page: Call Graphs and Classification Output

# Call Graphs and Classification Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quark/core/quark.py](quark/core/quark.py)
- [quark/utils/graph.py](quark/utils/graph.py)
- [quark/utils/output.py](quark/utils/output.py)
- [tests/forensic/test_forensic.py](tests/forensic/test_forensic.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/utils/test_graph.py](tests/utils/test_graph.py)
- [tests/utils/test_output.py](tests/utils/test_output.py)

</details>



This page documents how quark-engine renders visual and structured outputs for confirmed rule matches: the per-match call graph produced by `call_graph()`, and the cross-rule parent function classification produced by `output_parent_function_table()`, `output_parent_function_json()`, and `output_parent_function_graph()`.

These outputs are distinct from the summary, detail, and JSON report formats described in [Report Types](#5.1) and [Web Report Generation](#5.2). They are specifically concerned with visualizing the **call chain** leading to malicious API usage and classifying which parent functions participate in multiple crimes.

---

## Data Source: `call_graph_analysis_list`

Both the call graph and rule classification outputs draw from the same list: `QuarkAnalysis.call_graph_analysis_list`, which is a list of dicts accumulated during Stage 5 analysis.

Each entry is appended in `Quark.check_parameter()` whenever shared-register usage between the two APIs is confirmed [quark/core/quark.py:346-357]():

| Key | Value |
|---|---|
| `"parent"` | The mutual parent `MethodObject` |
| `"first_call"` | The method directly called by `parent` toward the first API |
| `"second_call"` | The method directly called by `parent` toward the second API |
| `"first_api"` | The first native API `MethodObject` from the rule |
| `"second_api"` | The second native API `MethodObject` from the rule |
| `"apkinfo"` | The active `BaseApkinfo` backend instance |
| `"crime"` | The crime description string from the rule |

A single `run()` call for one rule can produce multiple entries if several parent functions satisfy Stage 5. Entries from all rules accumulate across calls.

**Data flow from analysis to outputs:**

```mermaid
flowchart TD
    CP["Quark.check_parameter()"]
    CGL["QuarkAnalysis.call_graph_analysis_list"]
    SCG["Quark.show_call_graph()"]
    SRC["Quark.show_rule_classification()"]
    CG["call_graph()\n(quark/utils/graph.py)"]
    GRCD["get_rule_classification_data()\n(quark/utils/output.py)"]
    OPT["output_parent_function_table()"]
    OPJ["output_parent_function_json()"]
    OPG["output_parent_function_graph()"]

    CP -->|"appends dict"| CGL
    CGL --> SCG
    CGL --> SRC
    SCG -->|"one call per entry"| CG
    SRC --> GRCD
    GRCD --> OPT
    GRCD --> OPJ
    GRCD --> OPG
```

Sources: [quark/core/quark.py:340-371](), [quark/core/quark.py:840-857]()

---

## Call Graph Generation

### Entry Point: `show_call_graph()`

`Quark.show_call_graph()` [quark/core/quark.py:840-846]() iterates `call_graph_analysis_list` and calls `call_graph(call_graph_analysis, output_format)` once per entry. The `output_format` parameter (default `"png"`) is forwarded to Graphviz.

### `wrapper_lookup()`

`wrapper_lookup()` [quark/utils/graph.py:14-32]() resolves the intermediate wrapper chain between the direct call (e.g. `first_call`) and the actual native API (e.g. `first_api`). It is invoked only when `first_call != first_api` or `second_call != second_api`.

**Algorithm:** Iterative DFS starting from `method`, traversing `apkinfo.lowerfunc()` at each step. At each node, it checks whether `native_api` is a direct callee. Non-Android-API submethods are added to the stack for further traversal. The function returns `[parent]` — the first-level submethod of the starting method that leads to the native API — or `[]` if no path is found.

```mermaid
flowchart TD
    start["wrapper_lookup(apkinfo, method, native_api)"]
    init["stack = [method]\nvisited = set()"]
    loop["pop parent from stack\n(if not visited)"]
    check["native_api in lowerfunc(parent)?"]
    returnyes["return [parent]"]
    extend["extend stack with non-Android-API submethods"]
    returnno["return []"]

    start --> init --> loop --> check
    check -->|"yes"| returnyes
    check -->|"no"| extend --> loop
    loop -->|"stack empty"| returnno
```

Sources: [quark/utils/graph.py:14-32]()

### `call_graph()` — Graph Structure

`call_graph()` [quark/utils/graph.py:35-219]() builds a Graphviz `Digraph` with three named subgraphs:

| Subgraph | `name=` | Content |
|---|---|---|
| Mutual Parent Function | `cluster_mutual` | One node: the `parent_function`, annotated with access flags, class name, method name, parameter and return types |
| Wrapped Functions | `cluster_0` | Nodes for each wrapper method in `first_wrapper` and `second_wrapper` (only when the call differs from the API) |
| Native API Calls | `cluster_1` | Two nodes: `first_api` and `second_api`, labeled with class and method name |

Edges connect the subgraphs:

- `parent_function` → top of first wrapper chain → `first_api` (labeled "First Call")
- `parent_function` → top of second wrapper chain → `second_api` (labeled "Second Call")
- Wrapper-to-wrapper edges within each chain (labeled "calls")

**Output:** The rendered file is written to `call_graph_image/<sanitized_name>.<format>`, where the name is derived as `{parent.name}_{first_call.name}_{second_call.name}` with `sanitize_filename()` applied.

**Structural diagram of a generated call graph:**

```mermaid
flowchart TD
    subgraph "cluster_mutual [Mutual Parent Function]"
        PF["parent_function\n(class, method, params, return)"]
    end

    subgraph "cluster_0 [Wrapped Functions]"
        FW["first_wrapper[n]...first_wrapper[0]"]
        SW["second_wrapper[n]...second_wrapper[0]"]
    end

    subgraph "cluster_1 [Native API Calls]"
        FA["first_api\n(class, method)"]
        SA["second_api\n(class, method)"]
    end

    PF -->|"First Call"| FW
    FW -->|"calls"| FA
    PF -->|"Second Call"| SW
    SW -->|"calls"| SA
    PF -.->|"direct (if first_call == first_api)"| FA
    PF -.->|"direct (if second_call == second_api)"| SA
```

Sources: [quark/utils/graph.py:35-219]()

---

## Rule Classification Output

### Entry Point: `show_rule_classification()`

`Quark.show_rule_classification()` [quark/core/quark.py:848-857]() orchestrates the classification pipeline:

1. Calls `get_rule_classification_data(call_graph_analysis_list, MAX_SEARCH_LAYER)` — `MAX_SEARCH_LAYER` is `3` [quark/core/quark.py:43]()
2. Passes the resulting data bundle to all three output functions

### `get_rule_classification_data()`

`get_rule_classification_data()` [quark/utils/output.py:38-41]() returns a 2-tuple `(report_dict, reference_dict)`.

**`_collect_crime_description()`** [quark/utils/output.py:44-50]():  
Builds `report_dict`: a `defaultdict(set)` mapping each `parent` `MethodObject` to the set of crime description strings associated with it across all entries in `call_graph_analysis_list`.

**`_search_cross_references()`** [quark/utils/output.py:54-79]():  
Builds `reference_dict`: a `defaultdict(set)` mapping each `parent` to the subset of other parent functions that it calls (directly or transitively, within `search_depth` = 3 levels). This identifies when one parent function is a caller of another parent function that was also flagged.

Algorithm:
- Collect the full set of parent functions from the list
- For each parent, expand its call tree using `apkinfo.lowerfunc()` iteratively for `search_depth` rounds
- Intersect the expanded call set with the full parent set
- Remove self-references

```mermaid
flowchart LR
    CGL["call_graph_analysis_list"]
    CD["_collect_crime_description()"]
    SCR["_search_cross_references()"]
    RD["report_dict\nparent -> set(crime_strings)"]
    REFD["reference_dict\nparent -> set(other_parents_called)"]
    GRCD["get_rule_classification_data()\nreturns (report_dict, reference_dict)"]

    CGL --> CD --> RD
    CGL --> SCR --> REFD
    RD --> GRCD
    REFD --> GRCD
```

Sources: [quark/utils/output.py:38-79]()

### Three Output Functions

All three consume the same `(report_dict, reference_dict)` bundle. Internally, `output_parent_function_table()` and `output_parent_function_json()` first convert the bundle to a `printable_dict` via `_convert_to_printable_dict()` [quark/utils/output.py:82-99](), which merges cross-reference labels (formatted as `"Call <ClassName><MethodName>"`) with crime description strings under each parent function's display name.

| Function | Output |
|---|---|
| `output_parent_function_table()` | Prints one `PrettyTable` per parent function to stdout; each row lists a crime description or cross-reference |
| `output_parent_function_json()` | Writes `rules_classification.json`; top-level key `"rules_classification"` holds a list of `{"parent": str, "crime": list}` objects |
| `output_parent_function_graph()` | Renders `rules_classification` (PNG by default) via Graphviz; each parent function becomes a labeled cluster node, and edges connect parents that call other flagged parents |

**`output_parent_function_graph()` graph structure** [quark/utils/output.py:146-178]():  
- Each parent function gets a `cluster_<identifier>` subgraph labeled with `<ClassName><MethodName>`
- Inside each cluster, a single node lists the crime descriptions
- Directed edges connect clusters where `reference_dict[parent]` is non-empty
- Graph settings are defined in the module-level `_GRAPH_SETTINGS` constant [quark/utils/output.py:13-35]()
- Output file: `rules_classification` (rendered using Graphviz `Digraph.render()`)

```mermaid
flowchart LR
    DB["data_bundle\n(report_dict, reference_dict)"]

    subgraph "output_parent_function_table()"
        PT["PrettyTable per parent\nprinted to stdout"]
    end

    subgraph "output_parent_function_json()"
        JF["rules_classification.json"]
    end

    subgraph "output_parent_function_graph()"
        GV["Graphviz Digraph\n_GRAPH_SETTINGS\nrenders to: rules_classification"]
    end

    DB --> PT
    DB --> JF
    DB --> GV
```

Sources: [quark/utils/output.py:106-178]()

---

## Comparison Radar Chart

`quark/utils/graph.py` also contains `show_comparison_graph()` [quark/utils/graph.py:222-262]() and `select_label_menu()` [quark/utils/graph.py:265-292](), which are used by the label-based comparison report (the `-C` CLI flag). These functions are separate from the per-rule call graph:

- `show_comparison_graph(title, labels, malware_confidences)` renders a Plotly radar chart comparing max label confidence across multiple samples. The chart is also saved to `behaviors_comparison_radar_chart/compariso_image.jpeg`.
- `select_label_menu(all_labels)` presents an interactive checkbox dialog (via `prompt_toolkit`) to let the user pick between 5 and 10 labels for the radar chart.

These are documented alongside the label report in [Report Types](#5.1).

---

## File Reference Summary

| File | Key Symbols |
|---|---|
| `quark/utils/graph.py` | `call_graph()`, `wrapper_lookup()`, `show_comparison_graph()`, `select_label_menu()` |
| `quark/utils/output.py` | `get_rule_classification_data()`, `_collect_crime_description()`, `_search_cross_references()`, `_convert_to_printable_dict()`, `output_parent_function_table()`, `output_parent_function_json()`, `output_parent_function_graph()`, `_GRAPH_SETTINGS` |
| `quark/core/quark.py` | `Quark.show_call_graph()`, `Quark.show_rule_classification()`, `Quark.check_parameter()`, `QuarkAnalysis.call_graph_analysis_list`, `MAX_SEARCH_LAYER` |
| `tests/utils/test_graph.py` | Integration tests for `call_graph()` and `wrapper_lookup()` |
| `tests/utils/test_output.py` | Integration tests for classification output functions |

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build/doctrees/addRules.doctree](docs/build/doctrees/addRules.doctree)
- [docs/build/doctrees/coding_style.doctree](docs/build/doctrees/coding_style.doctree)
- [docs/build/doctrees/contribution.doctree](docs/build/doctrees/contribution.doctree)
- [docs/build/doctrees/dev.doctree](docs/build/doctrees/dev.doctree)
- [docs/build/doctrees/dev_index.doctree](docs/build/doctrees/dev_index.doctree)
- [docs/build/doctrees/index.doctree](docs/build/doctrees/index.doctree)
- [docs/build/doctrees/install.doctree](docs/build/doctrees/install.doctree)
- [docs/build/html/_sources/coding_style.rst.txt](docs/build/html/_sources/coding_style.rst.txt)
- [docs/build/html/_sources/dev.rst.txt](docs/build/html/_sources/dev.rst.txt)
- [docs/source/malware_report.rst](docs/source/malware_report.rst)

</details>



This section covers everything needed to contribute to quark-engine: the repository layout, coding standards, CI/CD pipelines, packaging, and testing infrastructure.

- For details on coding standards, see [Coding Style](#6.2)
- For the test suite layout and how to run tests, see [Testing](#6.5)
- For the CI/CD pipelines, see [CI/CD and Release Workflows](#6.3)
- For packaging details, see [Packaging and Distribution](#6.4)
- For repository layout, see [Project Structure](#6.1)

---

## Git Branching Model

The repository at `https://github.com/quark-engine/quark-engine` uses a structured six-branch model.

**Branch overview**

| Branch | Purpose | Merges into |
|--------|---------|-------------|
| `master` | Stable, production releases | — |
| `dev` | Beta integration; features go here before release | `master` |
| `feature` | New feature development | `dev` |
| `testing` | Unit tests and fixture development | `dev` |
| `hotfix` | Bug fixes | `dev` and `master` |
| `doc` | Documentation updates | `dev` and `master` |

**Branching flow diagram**

```mermaid
gitGraph
   commit id: "release"
   branch dev
   checkout dev
   commit id: "beta"
   branch feature
   checkout feature
   commit id: "new feature"
   checkout dev
   merge feature id: "merge feature"
   branch testing
   checkout testing
   commit id: "add tests"
   checkout dev
   merge testing id: "merge tests"
   branch hotfix
   checkout hotfix
   commit id: "fix bug"
   checkout dev
   merge hotfix id: "merge hotfix to dev"
   checkout master
   merge hotfix id: "merge hotfix to master"
   checkout master
   merge dev id: "stable release"
```

Sources: [docs/build/html/_sources/dev.rst.txt:1-63]()

---

## Release Versioning

Quark-engine uses a calendar-based version scheme: `vYY.MM`, where `YY` is the two-digit year and `MM` is the two-digit month of release. For example, `v19.10` was released in October 2019.

Sources: [docs/build/html/_sources/dev.rst.txt:44-48]()

---

## Contributing

### Submitting Patches

Patches are submitted as GitHub Pull Requests from a fork of the repository. All new code should include unit tests placed in the `tests/` directory. Fixing a bug should include a test that reproduces the bug.

### Ticketing

Bug reports and feature requests are tracked via GitHub Issues at `https://github.com/quark-engine/quark-engine/issues`.

### Contributor Stages

| Stage | Description |
|-------|-------------|
| **Contributor** | Anyone who comments, fixes a typo, asks a question, or reports a bug |
| **Contributor with mentor** | Active contributors identified by core members and assigned a mentor |
| **Core member** | Promoted by private vote among existing core members |

Sources: [docs/build/doctrees/contribution.doctree:1-56](), [docs/build/html/_sources/dev.rst.txt:57-63]()

---

## Codebase Layout and Development Touchpoints

The diagram below maps the major development concerns to their locations in the repository.

```mermaid
graph TD
    subgraph "Source Code"
        core["quark/core/\n(analysis engine, backends)"]
        evaluator["quark/evaluator/pyeval.py\n(bytecode evaluator)"]
        script["quark/script/__init__.py\n(scripting API)"]
        utils["quark/utils/\n(weight, output, exceptions)"]
        webreport["quark/webreport/\n(report generation)"]
        exceptions["quark/utils/exceptions.py\n(QuarkXxxError types)"]
    end
    subgraph "Tests"
        tests["tests/\n(pytest fixtures and unit tests)"]
        conftest["tests/conftest.py\n(APK sample fixtures)"]
    end
    subgraph "CI/CD"
        workflows[".github/workflows/\n(pytest, release, pypi, docker, codeql)"]
        travis[".travis.yml\n(legacy CI)"]
    end
    subgraph "Packaging"
        setup["setup.py\n(PyPI entry points, extras)"]
        debian["debian/\n(Kali/Debian dh-virtualenv package)"]
        docker["Dockerfile\n(Docker image)"]
    end
    subgraph "Docs"
        docs["docs/source/\n(.rst source files)"]
        docsbuild["docs/build/\n(generated HTML)"]
    end

    core --> tests
    evaluator --> tests
    script --> tests
    utils --> tests
    conftest --> tests
    tests --> workflows
    core --> setup
    setup --> docker
```

Sources: [docs/build/doctrees/dev_index.doctree:1-9](), [docs/build/html/_sources/coding_style.rst.txt:1-166]()

---

## Key Coding Conventions at a Glance

The full coding style reference is in [Coding Style](#6.2). The table below is a quick-reference summary of the hard rules.

| Concern | Rule |
|---------|------|
| **File/folder names** | All lowercase |
| **Indentation** | 4 spaces (no tabs) |
| **Max line length** | 79 characters |
| **String delimiters** | Double quotes `"` |
| **Logging** | Use `logging.getLogger(__name__)`, not `print()` |
| **Exceptions file** | `quark/utils/exceptions.py` |
| **Exception naming** | Must start with `Quark` and end with `Error` |
| **Exception catching** | `except Exception as e:` — not the comma syntax |
| **Copyright header** | Every source file starts with the two-line GPL header |
| **Docstrings** | Required on all classes and methods (PEP 257) |
| **Wildcard imports** | Forbidden — always name objects explicitly |

The copyright header that must appear at the top of every source file is:

```
# This file is part of Quark Engine - https://quark-engine.rtfd.io
# See GPLv3 for copying permission.
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:1-166]()

---

## Development Workflow Overview

The diagram below traces a typical contribution from writing code to landing on `master`, identifying the relevant file and tooling touchpoints at each step.

```mermaid
flowchart TD
    A["Fork repository\ngithub.com/quark-engine/quark-engine"]
    B["Create branch\nfeature/* or hotfix/*"]
    C["Write code\nquark/core/, quark/utils/, etc."]
    D["Add / update tests\ntests/ directory"]
    E["Verify style\nPEP 8 + PEP 257\nquark/utils/exceptions.py for new exceptions"]
    F["Open Pull Request\nto dev branch"]
    G["CI runs\n.github/workflows/ (pytest, smoke tests, codeql)"]
    H["Review + merge to dev"]
    I["Merge dev to master\nTag release vYY.MM"]
    J["Automated publish\n.github/workflows/ PyPI + Docker"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [docs/build/html/_sources/dev.rst.txt:1-63](), [docs/build/doctrees/dev_index.doctree:1-9]()

---

## Sub-section Guide

| Section | What it covers |
|---------|---------------|
| [6.1 Project Structure](#6.1) | Directory layout of all packages, tests, CI config, and docs |
| [6.2 Coding Style](#6.2) | PEP 8/257 rules, naming conventions, logging, docstrings, copyright header |
| [6.3 CI/CD and Release Workflows](#6.3) | GitHub Actions pipelines, PyPI publish, Docker build, CodeQL, Travis CI |
| [6.4 Packaging and Distribution](#6.4) | `setup.py` entry points, Debian/Kali package, Docker image build |
| [6.5 Testing](#6.5) | Test suite layout under `tests/`, fixtures in `conftest.py`, coverage |

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/doctrees/environment.pickle](docs/build/doctrees/environment.pickle)
- [docs/build/html/_sources/index.rst.txt](docs/build/html/_sources/index.rst.txt)
- [docs/build/html/index.html](docs/build/html/index.html)
- [docs/build/html/objects.inv](docs/build/html/objects.inv)
- [docs/build/html/searchindex.js](docs/build/html/searchindex.js)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [quark/__init__.py](quark/__init__.py)
- [quark/logo.py](quark/logo.py)

</details>



## Purpose and Scope

This page describes the physical layout of the `quark-engine` repository: its top-level directories, the organization of the `quark/` Python package, and the role of each significant file or sub-package. It is a navigation reference for contributors.

For deeper detail on individual systems, see:
- Analysis engine internals: [Analysis Engine](#4.1)
- APK backend layer: [APK Info Backend Layer](#4.2)
- Bytecode evaluation: [Bytecode Evaluation (PyEval)](#4.3)
- Data structures: [Data Structures](#4.4)
- AXML parsing and APK patching: [AXML Parsing](#4.5), [APK Patching](#4.6)
- Packaging and distribution: [Packaging and Distribution](#6.4)
- CI/CD pipelines: [CI/CD and Release Workflows](#6.3)
- Test suite: [Testing](#6.5)

---

## Repository Root

| Entry | Type | Purpose |
|---|---|---|
| `quark/` | Python package | All source code |
| `tests/` | directory | pytest test suite |
| `docs/` | directory | Sphinx documentation source and build output |
| `debian/` | directory | Debian/Kali packaging metadata |
| `.github/` | directory | GitHub Actions workflow definitions |
| `setup.py` | file | PyPI package config; declares `quark` and `freshquark` entry points |
| `Dockerfile` | file | Docker image definition |
| `.travis.yml` | file | Legacy Travis CI configuration |
| `Pipfile` | file | `pipenv` dependency definition |

**Repository Top-Level Directory Structure**

```mermaid
graph TD
    root["quark-engine/ (repo root)"]

    root --> quark["quark/ (main package)"]
    root --> tests["tests/ (pytest suite)"]
    root --> docs["docs/ (Sphinx docs)"]
    root --> debian["debian/ (Kali .deb packaging)"]
    root --> github[".github/ (CI/CD workflows)"]
    root --> setuppy["setup.py (PyPI entry points)"]
    root --> dockerfile["Dockerfile"]

    quark --> core["quark/core/"]
    quark --> evaluator["quark/evaluator/"]
    quark --> script["quark/script/"]
    quark --> utils["quark/utils/"]
    quark --> webreport["quark/webreport/"]
    quark --> forensic["quark/forensic/"]
    quark --> toplevel["cli.py  freshquark.py  config.py  report.py  ..."]
```

Sources: [quark/__init__.py:1-1](), [debian/control:1-37](), [docs/source/conf.py:1-59]()

---

## The `quark/` Package

### Top-Level Modules

These modules sit directly in `quark/` and form the user-facing entry points.

| File | Key Symbol | Purpose |
|---|---|---|
| `quark/__init__.py` | `__version__` | Package version string (e.g. `"26.2.1"`) |
| `quark/cli.py` | `quark` CLI | Main CLI entry point; orchestrates rule loading, analysis, and report output |
| `quark/freshquark.py` | `freshquark` CLI | Clones or pulls the `quark-rules` git repository to `~/.quark-engine/` |
| `quark/config.py` | `HOME_DIR`, `DIR_PATH` | Path constants for the default rules directory |
| `quark/report.py` | `QuarkReport` | High-level report formatter consumed by the CLI |
| `quark/radiocontrast.py` | `radiocontrast` | Radar-chart comparison output across multiple APKs |
| `quark/rulegeneration.py` | `RuleGenerator` | Rule-generation helper invoked via `--generate-rule` |
| `quark/logo.py` | `logo()` | ASCII logo printed at CLI startup |

Sources: [quark/__init__.py:1-1](), [quark/logo.py:1-37]()

---

### Sub-Package Overview

**Module-to-Class Map (quark/ sub-packages)**

```mermaid
graph LR
    subgraph "quark/core/"
        quarkpy["quark.py"] --> Quark["Quark"]
        quarkpy --> QuarkAnalysis["QuarkAnalysis"]
        parallelpy["parallelquark.py"] --> ParallelQuark["ParallelQuark"]
        apkinfopy["apkinfo.py"] --> AndroguardImp["AndroguardImp"]
        rzpy["rzapkinfo.py"] --> RizinImp["RizinImp"]
        r2py["r2apkinfo.py"] --> R2Imp["R2Imp"]
        patcherpy["apkpatcher.py"] --> ApkPatcher["ApkPatcher"]
        baseapy["interface/baseapkinfo.py"] --> BaseApkinfo["BaseApkinfo (abstract)"]
    end

    subgraph "quark/core/struct/"
        ruleobj["ruleobject.py"] --> RuleObject["RuleObject"]
        methobj["methodobject.py"] --> MethodObject["MethodObject"]
        byteobj["bytecodeobject.py"] --> BytecodeObject["BytecodeObject"]
        regobj["registerobject.py"] --> RegisterObject["RegisterObject"]
        tabobj["tableobject.py"] --> TableObject["TableObject"]
    end

    subgraph "quark/core/axmlreader/"
        axmlinit["__init__.py"] --> AxmlReader["AxmlReader"]
    end

    subgraph "quark/evaluator/"
        pyevalpy["pyeval.py"] --> PyEval["PyEval"]
    end

    subgraph "quark/script/"
        scriptinit["__init__.py"] --> runQuarkAnalysis["runQuarkAnalysis()"]
        scriptinit --> Method["Method"]
        scriptinit --> Behavior["Behavior"]
        fridainit["frida/__init__.py"] --> runFridaHook["runFridaHook()"]
    end

    subgraph "quark/utils/"
        weightpy["weight.py"] --> Weight["Weight"]
        graphpy["graph.py"] --> call_graph["call_graph()"]
        outputpy["output.py"] --> output_fns["output_parent_function_table()"]
    end

    subgraph "quark/webreport/"
        generatepy["generate.py"] --> ReportGenerator["ReportGenerator"]
    end
```

Sources: [quark/__init__.py:1-1](), [quark/logo.py:1-37](), [debian/control:1-37](), [docs/source/conf.py:1-59]()

---

### `quark/core/`

The largest sub-package. Contains the analysis engine, all APK info backends, data structures, AXML parsing, and APK patching.

| File | Key Class | Role |
|---|---|---|
| `quark/core/quark.py` | `Quark`, `QuarkAnalysis` | Five-stage analysis engine and result accumulator |
| `quark/core/parallelquark.py` | `ParallelQuark` | Multi-process wrapper around `Quark` |
| `quark/core/interface/baseapkinfo.py` | `BaseApkinfo` | Abstract base class defining the backend API |
| `quark/core/apkinfo.py` | `AndroguardImp` | Androguard-based APK backend |
| `quark/core/rzapkinfo.py` | `RizinImp`, `RizinCache` | Rizin-based APK backend |
| `quark/core/r2apkinfo.py` | `R2Imp` | Radare2-based APK backend |
| `quark/core/apkpatcher.py` | `ApkPatcher` | Patches semi-corrupted APK data in-memory before analysis |
| `quark/core/analysis.py` | — | Shared analysis helpers |
| `quark/core/axmlreader/` | `AxmlReader` | Binary AXML parser; produces a Python `ElementTree` |
| `quark/core/struct/` | (see below) | Data structure classes |

---

### `quark/core/struct/`

All data structure classes used throughout the analysis pipeline.

| File | Class | Purpose |
|---|---|---|
| `quark/core/struct/ruleobject.py` | `RuleObject` | Parsed representation of a JSON rule file |
| `quark/core/struct/methodobject.py` | `MethodObject` | Represents a Dalvik method |
| `quark/core/struct/bytecodeobject.py` | `BytecodeObject` | Represents a single Dalvik bytecode instruction |
| `quark/core/struct/registerobject.py` | `RegisterObject` | Represents a Dalvik register and its current value |
| `quark/core/struct/tableobject.py` | `TableObject` | Tabular data container used in report output |

See [Data Structures](#4.4) for full documentation of each class.

---

### `quark/evaluator/`

| File | Class | Purpose |
|---|---|---|
| `quark/evaluator/pyeval.py` | `PyEval` | Simulates Dalvik bytecode execution to track register state |

`PyEval` is invoked by `Quark.check_parameter()` during Stage 5 of the five-stage pipeline. See [Bytecode Evaluation (PyEval)](#4.3).

---

### `quark/script/`

The scripting API layer used directly by end users writing custom detection scripts.

| File | Key Symbol | Purpose |
|---|---|---|
| `quark/script/__init__.py` | `runQuarkAnalysis()`, `Method`, `Behavior`, `QuarkResult` | Public scripting API |
| `quark/script/frida/__init__.py` | `runFridaHook()`, `FridaResult` | Runtime dynamic analysis via Frida |
| `quark/script/utils.py` | — | Internal helpers for the script layer |
| `quark/script/ciphey.py` | — | Optional Ciphey integration for string decryption |
| `quark/script/objection.py` | — | Optional Objection integration |

See [Quark Script API](#3.3) and [Dynamic Analysis with Frida](#3.4).

---

### `quark/utils/`

Shared utilities consumed by the core engine, CLI, and reporting layers.

| File | Key Symbol | Purpose |
|---|---|---|
| `quark/utils/weight.py` | `Weight` | Maps `score_sum` and `weight_sum` to a risk level |
| `quark/utils/graph.py` | `call_graph()` | Builds and renders call graphs |
| `quark/utils/output.py` | `output_parent_function_table()`, `output_parent_function_json()`, `output_parent_function_graph()` | Rule classification output formatters |
| `quark/utils/colors.py` | `bold()`, `lightyellow()`, `lightblue()` | Terminal color helpers |
| `quark/utils/pprint.py` | — | Pretty-print helpers |
| `quark/utils/regex.py` | — | Shared regular expressions |
| `quark/utils/tools.py` | — | Miscellaneous utilities |

See [Scoring and Confidence](#2.3) for the `Weight` class and [Call Graphs and Classification Output](#5.3) for the output utilities.

---

### `quark/webreport/`

| File | Class | Purpose |
|---|---|---|
| `quark/webreport/generate.py` | `ReportGenerator` | Renders HTML reports from JSON analysis results using Jinja2 templates |

See [Web Report Generation](#5.2).

---

### `quark/forensic/`

| File | Key Symbol | Purpose |
|---|---|---|
| `quark/forensic/forensic.py` | — | Static forensic helpers |
| `quark/forensic/vt_analysis.py` | `VtAnalysis` | VirusTotal API integration |

---

## `docs/`

Sphinx documentation. The build configuration is at `docs/source/conf.py` and uses `sphinx_rtd_theme`. `sphinx.ext.autodoc` is enabled, so module-level docstrings are included in generated API reference pages.

```
docs/
├── source/
│   ├── conf.py        # Sphinx configuration (theme, extensions, version)
│   ├── index.rst      # Root TOC
│   └── *.rst          # Individual documentation pages
└── build/
    ├── html/          # Generated HTML output
    └── doctrees/      # Sphinx intermediate build artefacts
```

Sources: [docs/source/conf.py:1-59](), [docs/source/index.rst:1-42]()

---

## `debian/`

Debian/Kali packaging metadata used to produce the `quark-engine` `.deb` package via `dh-virtualenv`.

| File | Purpose |
|---|---|
| `debian/control` | Package metadata; declares `rizin` as a runtime dependency |
| `debian/changelog` | Debian-format changelog mirroring the release history |
| `debian/rules` | `debhelper` build rules |
| `debian/links` | Symlinks installed into the system path |
| `debian/source/format` | `"3.0 (quilt)"` |

See [Packaging and Distribution](#6.4).

Sources: [debian/control:1-37](), [debian/changelog:1-50](), [debian/source/format:1-1]()

---

## `tests/`

The test suite uses `pytest`. A `conftest.py` at the test root defines fixtures for downloading sample APKs. See [Testing](#6.5) for how to run the tests and read coverage reports.

---

## `.github/`

GitHub Actions workflow YAML files live under `.github/workflows/`. Covered workflows include:

- Unit tests via `pytest`
- Smoke tests (full CLI run against real APKs)
- Automated release preparation (changelog and version bump)
- PyPI publish
- Docker image build and push
- CodeQL security scanning

See [CI/CD and Release Workflows](#6.3).

---

## Configuration and Packaging Files

| File | Purpose |
|---|---|
| `setup.py` | PyPI package definition; declares `quark` and `freshquark` console scripts, optional `quark-agent` extras |
| `Dockerfile` | Docker image; runs `freshquark` at build time to pre-populate rules |
| `.travis.yml` | Legacy Travis CI configuration |
| `Pipfile` / `Pipfile.lock` | `pipenv` development dependency specification |

See [Packaging and Distribution](#6.4) for detail on `setup.py` entry points and the Docker build process.

---

# Page: Coding Style

# Coding Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build/doctrees/addRules.doctree](docs/build/doctrees/addRules.doctree)
- [docs/build/doctrees/coding_style.doctree](docs/build/doctrees/coding_style.doctree)
- [docs/build/doctrees/contribution.doctree](docs/build/doctrees/contribution.doctree)
- [docs/build/doctrees/dev.doctree](docs/build/doctrees/dev.doctree)
- [docs/build/doctrees/dev_index.doctree](docs/build/doctrees/dev_index.doctree)
- [docs/build/doctrees/index.doctree](docs/build/doctrees/index.doctree)
- [docs/build/doctrees/install.doctree](docs/build/doctrees/install.doctree)
- [docs/build/html/_sources/coding_style.rst.txt](docs/build/html/_sources/coding_style.rst.txt)
- [docs/build/html/_sources/dev.rst.txt](docs/build/html/_sources/dev.rst.txt)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [docs/source/malware_report.rst](docs/source/malware_report.rst)

</details>



This page documents the coding standards that all contributors to quark-engine are expected to follow. The style applies to all Python source files under the `quark/` package tree.

For information about the project's physical directory layout, see [6.1](#6.1). For information about the test suite and how to run it, see [6.5](#6.5). For CI/CD enforcement details, see [6.3](#6.3).

---

## Overview

Quark-engine's style is based on **PEP 8** and **PEP 257**, following conventions similar to those used by the Cuckoo Sandbox project. The rules below apply to all files in the repository. Code refactoring assistance is available from the core team where needed, but contributors are expected to apply these rules before submitting a pull request.

Sources: [docs/build/html/_sources/coding_style.rst.txt:1-16]()

---

## Formatting

### Summary Table

| Rule | Requirement |
|---|---|
| File/folder names | All lowercase letters |
| Indentation | 4 spaces (no tabs) |
| Maximum line length | 79 characters |
| String delimiters | Double quotes `"` |
| Inter-method spacing | Single blank line between methods in a class |
| Import style | `from lib import a, b, c` (not `import *`, not one-per-line for same module) |
| Logging | Use `logging` module; avoid `print()` |

Sources: [docs/build/html/_sources/coding_style.rst.txt:20-100]()

---

### File and Folder Naming

All characters in filenames and folder names must be lowercase letters. This applies to every module and sub-package under `quark/`.

**Examples of compliant names:**
- `quark/core/apkinfo.py`
- `quark/utils/exceptions.py`
- `quark/core/struct/ruleobject.py`

Sources: [docs/build/html/_sources/coding_style.rst.txt:20-23]()

---

### Copyright Header

Every source file must begin with the following two-line copyright header:

```
# This file is part of Quark Engine - https://quark-engine.rtfd.io
# See GPLv3 for copying permission.
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:25-31]()

---

### Indentation

Use 4-space indentation. Tabs are not permitted. Configure your editor to emit spaces on the tab key to avoid accidental mixed-indentation errors, which Python will reject at parse time.

Sources: [docs/build/html/_sources/coding_style.rst.txt:33-38]()

---

### Blank Lines

Blank lines follow these rules:

- Class definitions and top-level functions are separated from surrounding code by **one blank line**.
- Method definitions within a class are separated by **one blank line**.
- Within function bodies, blank lines may be used sparingly to separate logical sections.
- Import blocks are separated from each other by one blank line, and from the first class definition by one blank line.

The following pattern illustrates the expected blank-line structure:

```python
class MyClass:
    """Doing something."""

    def __init__(self):
        """Initialize"""
        pass

    def do_it(self, what):
        """Do it.
        @param what: do what.
        """
        pass
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:45-64]()

---

### Imports

**Correct — multiple names from one module on a single line:**
```python
from lib import a, b, c
```

**Incorrect — repeated single-name imports from the same module:**
```python
from lib import a
from lib import b
from lib import c
```

**Incorrect — wildcard import:**
```python
from lib import *
```

Always import explicit names. Wildcard imports obscure what names are introduced into the namespace and make static analysis tools unreliable.

Sources: [docs/build/html/_sources/coding_style.rst.txt:66-90]()

---

### Strings

Strings must be delimited by **double quotes** (`"`). Single-quoted strings are not standard in this codebase.

Sources: [docs/build/html/_sources/coding_style.rst.txt:92-95]()

---

### Printing and Logging

`print()` is discouraged for event reporting. Instead, use Python's `logging` module, which is already initialized by Quark. Add the following at the top of any module that needs to log:

```python
import logging
log = logging.getLogger(__name__)
```

Then use the handle for all diagnostic output:

```python
log.info("Log message")
```

**Where logging is used in the codebase:**

The diagram below maps the logging convention to concrete module usage.

**Diagram: Logging Convention in Code**

```mermaid
flowchart LR
  subgraph "Convention"
    A["import logging"]
    B["log = logging.getLogger(__name__)"]
    C["log.info / log.debug / log.warning"]
  end
  subgraph "Example: quark/evaluator/pyeval.py"
    D["logger (module-level variable)"]
  end
  A --> B --> C
  B -.->|"implemented as"| D
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:97-115](), [docs/build/html/genindex.html:643-644]()

---

## Exceptions

### Location

All custom exception classes must be defined in `quark/utils/exceptions.py`. Do not define exception classes inline in feature modules.

### Naming Convention

Custom exception class names must:

1. Start with `"Quark"`.
2. End with `"Error"` if the exception represents an unexpected malfunction.

**Examples of compliant names:**
- `QuarkFileNotFoundError`
- `QuarkValueError`

**Non-malfunction exceptions** (e.g., structural parse markers) may omit the `"Error"` suffix, as seen with `AxmlException` in `quark/core/axmlreader/`.

The diagram below maps the naming convention to concrete examples found in the codebase.

**Diagram: Exception Naming Convention to Code**

```mermaid
flowchart TD
  subgraph "Naming Rule"
    N1["Starts with 'Quark'"]
    N2["Ends with 'Error' (if malfunction)"]
  end
  subgraph "quark/utils/exceptions.py"
    E1["QuarkXxxError (custom exceptions)"]
  end
  subgraph "quark/core/axmlreader/__init__.py"
    E2["AxmlException (non-malfunction marker)"]
  end
  N1 --> E1
  N2 --> E1
  N1 -.->|"prefix only, no Error suffix"| E2
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:117-132](), [docs/build/html/genindex.html:189-191]()

---

### Exception Handling

When catching an exception and referencing it, use the `as e` syntax:

**Correct:**
```python
try:
    foo()
except Exception as e:
    bar()
```

**Incorrect (Python 2 syntax — not used):**
```python
try:
    foo()
except Exception, something:
    bar()
```

Use `e` directly rather than `e.message`. The `.message` attribute was removed in Python 3 and is not reliable.

Sources: [docs/build/html/_sources/coding_style.rst.txt:134-154]()

---

## Documentation

All public classes, methods, and functions must have docstrings conforming to **PEP 257**. The `@param name: description` style is used for parameter documentation within multi-line docstrings, consistent with the blank-line example shown in the Blank Lines section above.

Additional inline comments may be placed inside function bodies to explain non-obvious logic steps.

**Documentation build:** When contributing to the Sphinx docs under `docs/`, run `make html` to rebuild the HTML output and commit both the `.rst` source files and the generated HTML files together so that users can read docs when offline.

Sources: [docs/build/html/_sources/coding_style.rst.txt:156-168]()

---

## Automated Testing

All new code must be accompanied by unit tests. Bug fixes in particular should include a test that reproduces the bug before the fix is applied.

- **Framework:** `pytest`
- **Test location:** `tests/` directory at the repository root
- **CI:** GitHub Actions (see [6.3](#6.3)) and legacy Travis CI configuration

Sources: [docs/build/html/_sources/coding_style.rst.txt:170-186]()

---

## Convention Reference Diagram

The following diagram summarizes how the major style rules map to concrete artifacts in the repository.

**Diagram: Style Rules to Repository Artifacts**

```mermaid
flowchart LR
  subgraph "Style Rules"
    R1["Lowercase filenames"]
    R2["GPLv3 copyright header"]
    R3["4-space indentation"]
    R4["79-char line limit"]
    R5["Double-quote strings"]
    R6["logging not print"]
    R7["QuarkXxxError names"]
    R8["PEP 257 docstrings"]
    R9["Explicit imports"]
  end

  subgraph "Repository"
    F1["quark/core/apkinfo.py"]
    F2["quark/utils/exceptions.py"]
    F3["quark/evaluator/pyeval.py"]
    F4["quark/core/axmlreader/__init__.py"]
    F5["All .py files under quark/"]
  end

  R1 --> F5
  R2 --> F5
  R3 --> F5
  R4 --> F5
  R5 --> F5
  R6 --> F3
  R7 --> F2
  R8 --> F5
  R9 --> F5
  R7 -.->|"AxmlException (partial)"| F4
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:1-186](), [docs/build/html/genindex.html:189-191](), [docs/build/html/genindex.html:643-644]()

---

# Page: CI/CD and Release Workflows

# CI/CD and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/github-release-draft.yml](.github/workflows/github-release-draft.yml)
- [.github/workflows/github-release-issue-pr.yml](.github/workflows/github-release-issue-pr.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [setup.py](setup.py)

</details>



This page documents every automated pipeline that runs against the quark-engine repository: continuous integration tests, release preparation automation, PyPI publishing, Docker image builds, and security scanning. For information about the test suite itself (fixture setup, coverage targets, test layout), see [6.5](#6.5). For packaging specifics (Debian package, Docker image contents, `setup.py` entry points), see [6.4](#6.4).

---

## Overview

All pipelines are implemented as GitHub Actions workflows in [.github/workflows/]() plus a legacy Travis CI configuration at [.travis.yml](). The workflows cover two distinct lifecycle phases:

| Phase | Trigger | Workflows involved |
|---|---|---|
| **Integration** | Push / PR to `master` | `pytest.yml`, `smoke_test.yml`, `docker-image.yml`, `codeql-analysis.yml` |
| **Release** | Schedule / PR merge / GitHub Release published | `github-release-issue-pr.yml`, `github-release-draft.yml`, `pythonpublish.yml`, `docker-publish.yml` |

**Pipeline overview — from commit to release:**

```mermaid
flowchart TD
    PushOrPR["Push or PR to master"]

    subgraph "Continuous Integration"
        Pytest[".github/workflows/pytest.yml\n(build)"]
        Smoke[".github/workflows/smoke_test.yml\n(Smoke Test)"]
        DockerCI[".github/workflows/docker-image.yml\n(Docker Image CI)"]
        CodeQL[".github/workflows/codeql-analysis.yml\n(CodeQL)"]
    end

    subgraph "Release Preparation"
        Schedule["Monday schedule\n(first Wed of month)"]
        ReleasePR[".github/workflows/github-release-issue-pr.yml\n(Generate GitHub Release Issue/PR)"]
        MergedPR["Release PR merged"]
        ReleaseDraft[".github/workflows/github-release-draft.yml\n(Generate GitHub Release Draft)"]
    end

    subgraph "Publish"
        RelPublished["GitHub Release published"]
        PyPI[".github/workflows/pythonpublish.yml\n(Upload Python Package)"]
        DockerPub[".github/workflows/docker-publish.yml\n(Docker)"]
    end

    PushOrPR --> Pytest
    PushOrPR --> Smoke
    PushOrPR --> DockerCI
    PushOrPR --> CodeQL

    Schedule --> ReleasePR
    ReleasePR --> MergedPR
    MergedPR --> ReleaseDraft
    ReleaseDraft --> RelPublished
    RelPublished --> PyPI
    PushOrPR --> DockerPub
```

Sources: [.github/workflows/pytest.yml](), [.github/workflows/smoke_test.yml](), [.github/workflows/docker-image.yml](), [.github/workflows/codeql-analysis.yml](), [.github/workflows/github-release-issue-pr.yml](), [.github/workflows/github-release-draft.yml](), [.github/workflows/pythonpublish.yml](), [.github/workflows/docker-publish.yml]()

---

## Continuous Integration

### Unit Test Workflow (`pytest.yml`)

**File:** [.github/workflows/pytest.yml]()

**Triggers:** Push to `master`; `pull_request_target` targeting `master`.

**Runner:** `ubuntu-latest`, Python 3.10 only.

**What it installs:**

| Component | Version / Source |
|---|---|
| Rizin | v0.7.3 (built from source via `meson`/`ninja`) |
| Radare2 | 5.9.0 (built from source via `sys/install.sh`) |
| Shuriken-Analyzer | `main` branch via pip git URL |
| langchain / langchain-openai | pinned versions |
| click | `<=8.1.7` |
| project_ares | `0.10.0` via `cargo install` |
| quark-engine | `pip install .` (current source) |

**Test execution:**

```
pytest --cov=./ --cov-report=xml
```

Coverage results are uploaded to Codecov using the `codecov/codecov-action@v4.4.0` action. The `CODECOV_TOKEN` secret is required. The `codecov.yml` configuration [codecov.yml:1-8]() sets a project coverage threshold of `0.14` and excludes `*/tests/*` from the coverage report.

Sources: [.github/workflows/pytest.yml](), [codecov.yml]()

---

### Smoke Test Workflow (`smoke_test.yml`)

**File:** [.github/workflows/smoke_test.yml]()

**Triggers:** Push to `master`; pull request targeting `master`; manual dispatch.

**Matrix:** 3 operating systems × 3 Python versions = 9 combinations.

| OS | Python versions |
|---|---|
| `ubuntu-latest` | 3.10, 3.11, 3.12 |
| `macos-latest` | 3.10, 3.11, 3.12 |
| `windows-latest` | 3.10, 3.11, 3.12 |

`fail-fast: false` is set, so a failure in one matrix cell does not cancel the others.

**Platform-specific steps:**

- **Linux only:** `sudo apt-get -y install graphviz`, installs Shuriken-Analyzer.
- **macOS only:** MacPorts (`sudo port install graphviz libzip`), creates a `libzip.5.dylib` symlink, installs `cython numpy versioneer pybind11 matplotlib lxml`, installs Shuriken-Analyzer.
- **Windows only:** `choco install graphviz`.

**Smoke test commands executed:**

```bash
quark --help
git clone https://github.com/quark-engine/apk-samples
quark -a <apk> -s
quark -a <apk> -d
quark -a <apk> -s -g
quark -a <apk> -d -g
quark -a <apk> -s -c
```

**Accuracy assertions:**

The workflow verifies detection accuracy against three known malware samples by checking that exact counts of 100%-confidence behaviors are found:

| Sample | Expected 100% behaviors |
|---|---|
| `Ahmyth.apk` | 39 |
| `13667fe3b0ad496a0cd157f34b7e0c991d72a4db.apk` | 19 |
| `14d9f1a92dd984d6040cc41ed06e273e.apk` | 41 |

The rule set is fetched via `freshquark` before each test run [.github/workflows/smoke_test.yml:80-80]().

Sources: [.github/workflows/smoke_test.yml]()

---

### Docker Image CI (`docker-image.yml`)

**File:** [.github/workflows/docker-image.yml]()

**Triggers:** Push to `master`; pull request targeting `master`.

Performs a single `docker build . --file Dockerfile` to verify the image builds without error. Does not push any image.

Sources: [.github/workflows/docker-image.yml]()

---

### CodeQL Security Scanning (`codeql-analysis.yml`)

**File:** [.github/workflows/codeql-analysis.yml]()

**Triggers:** Push to `master`; pull request targeting `master`; weekly schedule (`cron: '15 18 * * 2'`, i.e. every Tuesday at 18:15 UTC).

Analyzes the `python` language using GitHub's CodeQL engine. The `autobuild` step handles dependency discovery automatically.

Sources: [.github/workflows/codeql-analysis.yml]()

---

## Release Workflow

The release process is fully automated across three sequential workflow files. The only required human actions are: reviewing and merging the release PR, and clicking "Publish" on the GitHub Release draft.

**Release pipeline detail:**

```mermaid
sequenceDiagram
    participant Scheduler as "Cron (Monday 00:00 UTC)"
    participant IssuerPR as "github-release-issue-pr.yml"
    participant Codex as "OpenAI Codex CLI"
    participant GH as "GitHub (Issues / PRs)"
    participant DraftWF as "github-release-draft.yml"
    participant PyPIWF as "pythonpublish.yml"
    participant DockerWF as "docker-publish.yml"

    Scheduler->>IssuerPR: "trigger (weekly)"
    IssuerPR->>IssuerPR: "check: week contains first Wednesday?"
    IssuerPR->>Codex: "summarize commits since last tag"
    Codex->>GH: "gh issue create (release issue)"
    IssuerPR->>Codex: "update debian/changelog"
    IssuerPR->>Codex: "bump version in debian/control, docs/source/conf.py, quark/__init__.py"
    IssuerPR->>GH: "create PR: Update version information to vYY.M.X"
    Note over GH: "Human reviews and merges PR"
    GH->>DraftWF: "PR merged (title starts with 'Update version information to')"
    DraftWF->>Codex: "clean changelog.txt"
    DraftWF->>GH: "gh release create --draft"
    Note over GH: "Human publishes the draft release"
    GH->>PyPIWF: "release published event"
    GH->>DockerWF: "push to master (from merge)"
    PyPIWF->>PyPIWF: "python setup.py sdist bdist_wheel && twine upload"
    DockerWF->>DockerWF: "docker build + push to GitHub Packages"
```

Sources: [.github/workflows/github-release-issue-pr.yml](), [.github/workflows/github-release-draft.yml](), [.github/workflows/pythonpublish.yml](), [.github/workflows/docker-publish.yml]()

---

### Release Preparation Workflow (`github-release-issue-pr.yml`)

**File:** [.github/workflows/github-release-issue-pr.yml]()

**Triggers:** Manual dispatch; weekly schedule on Mondays at 00:00 UTC (08:00 Taipei time).

**Gate condition:** When triggered automatically, the workflow checks whether the upcoming Wednesday is the first Wednesday of the month. If not, it cancels itself via `gh run cancel` [.github/workflows/github-release-issue-pr.yml:22-33]().

**Version numbering scheme:**

- Default: `vYY.M.1` where the date is the upcoming Wednesday (e.g., `v25.4.1`).
- If a release already exists for this month, the patch component is incremented: `v25.4.2`.

**Steps in detail:**

| Step | Tool | Output |
|---|---|---|
| Check Wednesday gate | Bash date arithmetic | Cancel or continue |
| Summarize commits since last tag | `codex -a auto-edit` reading git log | `ISSUE_BODY.md` with PR references |
| Create GitHub issue | `gh issue create` | Issue number stored as output |
| Update `debian/changelog` | `codex -a auto-edit` | New stanza prepended to `debian/changelog` |
| Bump versions | `codex -a auto-edit` | `debian/control`, `docs/source/conf.py`, `quark/__init__.py` |
| Commit | `git commit` | Commit on branch `update_version_info_vYY.M.X` |
| Create PR | `peter-evans/create-pull-request@v5` | PR resolving the release issue |

**Files modified by this workflow:**

```
debian/control          ← Standards-Version field
debian/changelog        ← New release stanza prepended
docs/source/conf.py     ← release variable
quark/__init__.py       ← __version__ string
```

**Required secrets:** `OPENAI_KEY`, `GITHUB_TOKEN`.

Sources: [.github/workflows/github-release-issue-pr.yml]()

---

### Release Draft Workflow (`github-release-draft.yml`)

**File:** [.github/workflows/github-release-draft.yml]()

**Trigger:** Pull request closed event, filtered to PRs where `merged == true` and title starts with `"Update version information to"` [.github/workflows/github-release-draft.yml:9-11]().

**Steps:**

1. Extracts the changelog body from `debian/changelog` using `sed` to isolate the most recent entry.
2. Uses `codex -a auto-edit` to strip Debian-specific formatting (asterisks and indentation) from `changelog.txt`.
3. Creates a GitHub Release draft via `gh release create --draft` using the version number extracted from the PR title.

**Required secrets:** `OPENAI_KEY`, `GITHUB_TOKEN`.

Sources: [.github/workflows/github-release-draft.yml]()

---

### PyPI Publish Workflow (`pythonpublish.yml`)

**File:** [.github/workflows/pythonpublish.yml]()

**Trigger:** GitHub Release `published` event (human clicks "Publish" on a draft release).

**Steps:**

```
pip install setuptools wheel twine
python setup.py sdist bdist_wheel
twine upload dist/*
```

Uses `TWINE_USERNAME` and `TWINE_PASSWORD` secrets to authenticate to PyPI. The package name is `quark-engine` as declared in [setup.py:30]().

Sources: [.github/workflows/pythonpublish.yml](), [setup.py]()

---

### Docker Publish Workflow (`docker-publish.yml`)

**File:** [.github/workflows/docker-publish.yml]()

**Triggers:**
- Push to `master` → publishes as `latest`.
- Push of a tag matching `v*` → publishes as that version tag (with `v` prefix stripped).
- Pull request → build/test only, no push.

**Registry:** GitHub Packages (`docker.pkg.github.com`). Authentication uses `GITHUB_TOKEN`.

**Image tag logic:**

| Git ref | Docker tag |
|---|---|
| `refs/heads/master` | `latest` |
| `refs/tags/v1.2.3` | `1.2.3` |

The workflow uses `docker build . --file Dockerfile` [.github/workflows/docker-publish.yml:51]() which refers to the root [Dockerfile](). The `Dockerfile` installs dependencies via `pipenv` and runs `freshquark` at build time [Dockerfile:11]().

Sources: [.github/workflows/docker-publish.yml](), [Dockerfile]()

---

## Workflow Trigger Summary

The table below maps each workflow file to all its trigger conditions in one place.

| Workflow file | Push to `master` | PR to `master` | Schedule | Release published | Manual |
|---|:---:|:---:|:---:|:---:|:---:|
| `pytest.yml` | ✓ | ✓ (target) | | | |
| `smoke_test.yml` | ✓ | ✓ | | | ✓ |
| `docker-image.yml` | ✓ | ✓ | | | |
| `codeql-analysis.yml` | ✓ | ✓ | Weekly (Tue) | | |
| `github-release-issue-pr.yml` | | | Weekly (Mon) | | ✓ |
| `github-release-draft.yml` | | On merge | | | |
| `pythonpublish.yml` | | | | ✓ | |
| `docker-publish.yml` | ✓ | ✓ (test only) | | | |

Sources: All workflow files in [.github/workflows/]()

---

## Coverage Configuration

Coverage is tracked via Codecov. The configuration at [codecov.yml:1-8]() applies the following settings:

- **Project coverage threshold:** `0.14` — the CI will fail if project coverage drops below this.
- **Excluded paths:** `*/tests/*` — test files themselves are not counted toward coverage.

The `pytest.yml` workflow uploads the XML coverage report using the `CODECOV_TOKEN` secret [.github/workflows/pytest.yml:77-82]().

Sources: [codecov.yml](), [.github/workflows/pytest.yml:76-82]()

---

## Legacy Travis CI Configuration

**File:** [.travis.yml]()

The Travis CI configuration predates the GitHub Actions setup and is no longer the primary CI mechanism. It runs on Python 3.10 and performs the same `pytest --cov=./` execution, reporting results via `coveralls`. It installs Rizin from the latest GitHub release binary, whereas the GitHub Actions workflow builds Rizin v0.7.3 from source.

```
language: python
python: 3.10
# installs rizin from latest binary release
# pipenv install -e . --skip-lock
# pytest --cov=./
# after_success: coveralls
```

This file is retained for reference but the active CI configuration is entirely in [.github/workflows/]().

Sources: [.travis.yml]()

---

## Workflow and File Cross-Reference

The diagram below maps each workflow to the specific source files and secrets it reads from or modifies.

```mermaid
graph LR
    subgraph "Workflows"
        PY[".github/workflows/pytest.yml"]
        SM[".github/workflows/smoke_test.yml"]
        RP[".github/workflows/github-release-issue-pr.yml"]
        RD[".github/workflows/github-release-draft.yml"]
        PP[".github/workflows/pythonpublish.yml"]
        DP[".github/workflows/docker-publish.yml"]
        CQ[".github/workflows/codeql-analysis.yml"]
    end

    subgraph "Artifacts / Files Modified"
        INIT["quark/__init__.py\n(__version__)"]
        DCLOG["debian/changelog"]
        DCTRL["debian/control\n(Standards-Version)"]
        CONF["docs/source/conf.py\n(release)"]
        DIST["dist/ (sdist + wheel)"]
        IMG["Docker image\n(GitHub Packages)"]
        COV["coverage.xml\n(Codecov)"]
    end

    subgraph "External Services"
        PYPI["PyPI"]
        CODECOV["Codecov"]
        OPENAI["OpenAI Codex API"]
    end

    PY --> COV
    COV --> CODECOV

    RP --> INIT
    RP --> DCLOG
    RP --> DCTRL
    RP --> CONF
    RP --> OPENAI

    RD --> DCLOG
    RD --> OPENAI

    PP --> DIST
    DIST --> PYPI

    DP --> IMG

    SM -.->|"freshquark + quark CLI"| SM
```

Sources: [.github/workflows/pytest.yml](), [.github/workflows/github-release-issue-pr.yml](), [.github/workflows/github-release-draft.yml](), [.github/workflows/pythonpublish.yml](), [.github/workflows/docker-publish.yml](), [setup.py]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codacy.yml](.codacy.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/github-release-draft.yml](.github/workflows/github-release-draft.yml)
- [.github/workflows/github-release-issue-pr.yml](.github/workflows/github-release-issue-pr.yml)
- [.github/workflows/kali-package.dockerfile](.github/workflows/kali-package.dockerfile)
- [.github/workflows/kali-package.yml](.github/workflows/kali-package.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [debian/quark-engine.links](debian/quark-engine.links)
- [debian/quark-engine.triggers](debian/quark-engine.triggers)
- [debian/rules](debian/rules)
- [docs/requirements.txt](docs/requirements.txt)
- [setup.py](setup.py)

</details>



This page documents how quark-engine is packaged and distributed across its three supported channels: PyPI, the Debian/Kali Linux apt repository, and Docker. It covers the build inputs (configuration files, Dockerfiles, debian control files), what each channel produces, and the GitHub Actions workflows that automate publishing. For the CI/CD workflows that trigger these builds, see [6.3](#6.3). For installation instructions from a user perspective, see [1.1](#1.1).

---

## Distribution Channels Overview

quark-engine is published through three independent distribution mechanisms, each targeting a different installation workflow.

**Distribution channels and their artifacts:**

```mermaid
graph TD
    repo["quark-engine repository"]

    subgraph "PyPI"
        setup["setup.py"]
        pypi["PyPI: quark-engine"]
        publish["pythonpublish.yml\n(twine upload)"]
        setup --> publish --> pypi
    end

    subgraph "Docker"
        dockerfile["Dockerfile"]
        dockerpublish["docker-publish.yml"]
        ghcr["GitHub Packages\n(docker.pkg.github.com)"]
        dockerfile --> dockerpublish --> ghcr
    end

    subgraph "Debian/Kali"
        debianrules["debian/rules\n(dh + python-virtualenv)"]
        kalipkg["kali-package.yml"]
        kalidos["kali-package.dockerfile"]
        deb[".deb artifact\n(Kali apt repository)"]
        debianrules --> kalidos --> kalipkg --> deb
    end

    repo --> setup
    repo --> dockerfile
    repo --> debianrules
```

Sources: [setup.py](), [Dockerfile](), [debian/rules](), [.github/workflows/pythonpublish.yml](), [.github/workflows/docker-publish.yml](), [.github/workflows/kali-package.yml]()

---

## PyPI Package

### Package Metadata

The PyPI package is defined entirely in [setup.py](). The package name on PyPI is `quark-engine`. The version is imported at the top of `setup.py` from `quark/__init__.py` via `from quark import __version__`.

| Field | Value |
|---|---|
| Package name | `quark-engine` |
| Python requirement | `>=3.10` |
| License | GPLv3 |
| Long description source | `README.md` |
| Source discovery | `find_packages(exclude=("tests",))` |

### Entry Points

[setup.py:46-52]() registers three console scripts:

| Script name | Module path | Function |
|---|---|---|
| `quark` | `quark.cli` | `entry_point` |
| `freshquark` | `quark.freshquark` | `entry_point` |
| `quark-agent` | `quark.agent.quarkAgent` | `entryPoint` |

These are installed into the environment's `bin/` directory as executable wrappers when the package is installed.

### Required Dependencies

[setup.py:8-20]() lists the `install_requires` dependencies that are always installed:

| Package | Purpose |
|---|---|
| `prettytable>=1.0.0` | Terminal table rendering for reports |
| `androguard==3.4.0a1` | Default APK analysis backend |
| `tqdm` | Progress bars |
| `colorama` | Cross-platform terminal color output |
| `graphviz` | Call graph rendering (Python bindings) |
| `prompt-toolkit` | Interactive terminal prompts |
| `plotly` | Interactive chart output |
| `rzpipe` | Rizin pipe interface for `RizinImp` backend |
| `click` | CLI framework |
| `r2pipe==1.8.0` | Radare2 pipe interface for `R2Imp` backend |
| `pathvalidate==3.2.3` | File path validation |

### Optional Extras: `QuarkAgent`

[setup.py:22-27]() defines an `extras_require` group named `QuarkAgent`:

```
pip install quark-engine[QuarkAgent]
```

This installs the following additional packages:

| Package | Version |
|---|---|
| `langchain` | `0.2.11` |
| `langchain-core` | `0.2.23` |
| `langchain-openai` | `0.1.17` |
| `flask` | `2.2.5` |

These are required only for the `quark-agent` console script. The main `quark` and `freshquark` commands do not need them. For more information on QuarkAgent itself, see [3.5](#3.5).

### Package Data

[setup.py:39-45]() declares non-Python files that must be included in the distribution:

| Package | Included files |
|---|---|
| `quark.webreport` | `analysis_report_layout.html`, `genrule_report_layout.html` |
| `quark.script.frida` | `agent.js` |

These files are required at runtime for web report generation and Frida-based dynamic analysis respectively.

### PyPI Publish Workflow

[.github/workflows/pythonpublish.yml]() automates PyPI publishing. It triggers when a GitHub Release is published (`on: release: types: [published]`).

**Build and publish steps:**

```mermaid
sequenceDiagram
    participant "GitHub Release" as rel
    participant "pythonpublish.yml" as wf
    participant "setup.py" as sp
    participant "twine" as tw
    participant "PyPI" as pypi

    rel->>"pythonpublish.yml": published event triggers workflow
    "pythonpublish.yml"->>"setup.py": python setup.py sdist bdist_wheel
    "setup.py"->>"twine": produces dist/*.tar.gz and dist/*.whl
    "twine"->>"PyPI": twine upload dist/* (TWINE_USERNAME/TWINE_PASSWORD secrets)
```

Sources: [.github/workflows/pythonpublish.yml](), [setup.py]()

---

## Debian / Kali Linux Package

### Build Tool Chain

The Debian package uses `dh-virtualenv` to bundle all Python dependencies into a self-contained virtual environment under `/opt/venvs/quark-engine/`. This avoids conflicts with system Python packages on Kali Linux.

[debian/rules]() is the primary makefile for the Debian build:

```
export PYBUILD_NAME=quark-engine
export PYBUILD_DISABLE=test

%:
    dh $@ --with python-virtualenv
```

The two key declarations:
- `PYBUILD_NAME=quark-engine` — tells `dh-virtualenv` which package to build.
- `PYBUILD_DISABLE=test` — skips the test suite during package build.
- `--with python-virtualenv` — activates the `dh-virtualenv` debhelper sequence.

### Binary Symlinks

After `dh-virtualenv` installs the package into `/opt/venvs/quark-engine/`, [debian/quark-engine.links]() creates symlinks so the CLI commands are on the system `PATH`:

| Source (in virtualenv) | Symlink destination |
|---|---|
| `/opt/venvs/quark-engine/bin/quark` | `usr/bin/quark` |
| `/opt/venvs/quark-engine/bin/freshquark` | `usr/bin/freshquark` |

The `quark-agent` script is not symlinked in the Debian package because its optional LLM dependencies are not included.

### Kali Package Build Pipeline

The Kali package is assembled inside a `kalilinux/kali-rolling` container. [.github/workflows/kali-package.dockerfile]() defines the build environment:

**Build dependencies installed in the container:**

| Package | Role |
|---|---|
| `git`, `python3`, `python3-pip` | Basic toolchain |
| `debhelper` | Debian helper scripts |
| `dh-virtualenv` | virtualenv-based packaging |
| `build-essential` | C compiler and make |
| `devscripts` | Debian dev utilities |
| `equivs` | Dependency satisfier |

The container entrypoint is:
```
dpkg-buildpackage -us -uc -b
```

- `-us` — do not sign the source package
- `-uc` — do not sign the `.changes` file
- `-b` — build binary packages only

[.github/workflows/kali-package.yml]() orchestrates the full pipeline on every push or PR to `master`:

```mermaid
flowchart TD
    push["Push to master / PR"]
    build["kali-package.yml: build job"]
    dockerbuild["docker build kali-package.dockerfile\n→ packaging_for_kali image"]
    run["docker run packaging_for_kali\n→ dpkg-buildpackage -us -uc -b"]
    copy["docker cp factory:/root/ .\n(copy .deb out of container)"]
    artifact["Upload artifact: root/*.deb"]

    push --> build --> dockerbuild --> run --> copy --> artifact
```

The resulting `.deb` file is uploaded as a GitHub Actions artifact named `kali-package`.

Sources: [debian/rules](), [debian/quark-engine.links](), [.github/workflows/kali-package.yml](), [.github/workflows/kali-package.dockerfile]()

---

## Docker Image

### Dockerfile

[Dockerfile]() produces an image based on `python:3.10-slim`. It is intentionally minimal:

```mermaid
flowchart TD
    base["FROM python:3.10-slim"]
    copy["COPY . /app"]
    apt["apt-get install: git, graphviz"]
    pipenv["pip install pipenv"]
    install["pipenv install --skip-lock\n(installs all Pipfile dependencies)"]
    fq["pipenv run freshquark\n(clones quark-rules repo at build time)"]
    wd["WORKDIR /app/quark"]
    ep["ENTRYPOINT [pipenv, run]"]

    base --> copy --> apt --> pipenv --> install --> fq --> wd --> ep
```

Key design decisions:

| Decision | Detail |
|---|---|
| Base image | `python:3.10-slim` — matches the minimum Python version in `setup.py` |
| System packages | Only `git` and `graphviz` are installed; `git` is needed by `freshquark` to clone the rules repo, `graphviz` is needed for call graph rendering |
| Dependency install | Uses `Pipfile` via `pipenv install --skip-lock` rather than `setup.py` directly |
| Rule pre-download | `pipenv run freshquark` runs at image build time, so the container ships with a rule database already populated in `~/.quark-engine/quark-rules/` |
| Entrypoint | `["pipenv", "run"]` — users invoke commands as `docker run <image> quark -a ...` |
| Working directory | `/app/quark` — the inner `quark/` package directory |

### Docker Publish Workflow

[.github/workflows/docker-publish.yml]() pushes the image to the GitHub Container Registry (`docker.pkg.github.com`).

**Tag mapping:**

| Git ref | Docker image tag |
|---|---|
| Push to `master` | `latest` |
| Push of a `v*` tag | version number (e.g. `1.2.3`, with `v` prefix stripped) |

The workflow only publishes on push events, not on pull requests (pull requests only trigger the build/test step from [.github/workflows/docker-image.yml]()).

Sources: [Dockerfile](), [.github/workflows/docker-publish.yml](), [.github/workflows/docker-image.yml](), [Pipfile]()

---

## Development Installation (Pipenv)

For contributors installing from source, [Pipfile]() provides a locked development environment. It installs the package in editable mode:

```
quark-engine = {editable = true, path = "."}
```

This is equivalent to `pip install -e .` and allows source changes to take effect immediately without reinstallation. The Pipfile also pins additional development tools not present in `setup.py`:

| Package | Role |
|---|---|
| `frida`, `frida-tools` | Dynamic analysis backends |
| `objection` | Frida-based Android testing tool |
| `black`, `pytest`, `sphinx` | Developer tooling |

The `.travis.yml` legacy config installs with `pipenv install -e . --skip-lock`, confirming that `pipenv` is the canonical source installation method.

Sources: [Pipfile](), [.travis.yml]()

---

## Entry Point to Code Mapping

The following diagram connects each distributed CLI command to the code it invokes:

```mermaid
graph LR
    quark_cmd["quark\n(console script)"] --> entry_point["quark/cli.py\nentry_point()"]
    freshquark_cmd["freshquark\n(console script)"] --> fq_entry["quark/freshquark.py\nentry_point()"]
    agent_cmd["quark-agent\n(console script)"] --> agent_entry["quark/agent/quarkAgent.py\nentryPoint()"]

    entry_point --> cli_click["@click.group()\nquark CLI flags"]
    fq_entry --> git_ops["git clone / git pull\nquark-rules repository"]
    agent_entry --> flask_app["Flask app\n+ langchain chain"]

    deb_quark["/usr/bin/quark\n(debian symlink)"] --> quark_venv["/opt/venvs/quark-engine/bin/quark"]
    deb_fresh["/usr/bin/freshquark\n(debian symlink)"] --> fresh_venv["/opt/venvs/quark-engine/bin/freshquark"]
    quark_venv --> quark_cmd
    fresh_venv --> freshquark_cmd
```

Sources: [setup.py:46-52](), [debian/quark-engine.links]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [quark/core/apkpatcher.py](quark/core/apkpatcher.py)
- [quark/core/r2apkinfo.py](quark/core/r2apkinfo.py)
- [quark/core/struct/valuenode.py](quark/core/struct/valuenode.py)
- [quark/utils/logger.py](quark/utils/logger.py)
- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/struct/test_registerobject.py](tests/core/struct/test_registerobject.py)
- [tests/core/struct/test_ruleobject.py](tests/core/struct/test_ruleobject.py)
- [tests/core/struct/test_valuenode.py](tests/core/struct/test_valuenode.py)
- [tests/core/test_apkpatcher.py](tests/core/test_apkpatcher.py)
- [tests/core/test_quark.py](tests/core/test_quark.py)
- [tests/evaluator/test_pyeval.py](tests/evaluator/test_pyeval.py)
- [tests/utils/test_tools.py](tests/utils/test_tools.py)

</details>



This page covers the layout of the `tests/` directory, how APK sample fixtures are provided, how to run the test suite locally, and how coverage is reported. For the GitHub Actions workflows that execute these tests in CI (including the release pipeline), see [CI/CD and Release Workflows](#6.3). For packaging-related validation, see [Packaging and Distribution](#6.4).

---

## Test Suite Layout

The test suite mirrors the top-level package hierarchy under `tests/`. Each subdirectory corresponds to a subpackage of `quark/`.

```
tests/
├── conftest.py                        # Session-scoped APK download fixtures
├── core/
│   ├── test_quark.py                  # Quark (five-stage analysis engine)
│   ├── test_apkpatcher.py             # ApkPatcher (ZIP/manifest patching)
│   ├── json_report_sample.json        # Expected JSON report for regression test
│   └── struct/
│       ├── test_valuenode.py          # Primitive, MethodCall, BytecodeOps
│       ├── test_registerobject.py     # RegisterObject
│       └── test_ruleobject.py         # RuleObject
├── evaluator/
│   └── test_pyeval.py                 # PyEval (Dalvik bytecode evaluator)
└── utils/
    └── test_tools.py                  # contains, remove_dup_list, descriptor_to_androguard_format
```

**Diagram: Test modules mapped to source modules**

```mermaid
graph LR
    subgraph "tests/"
        T1["test_quark.py"]
        T2["test_apkpatcher.py"]
        T3["test_valuenode.py"]
        T4["test_registerobject.py"]
        T5["test_ruleobject.py"]
        T6["test_pyeval.py"]
        T7["test_tools.py"]
    end
    subgraph "quark/"
        S1["quark/core/quark.py\n(Quark)"]
        S2["quark/core/apkpatcher.py\n(ApkPatcher)"]
        S3["quark/core/struct/valuenode.py\n(Primitive, MethodCall, BytecodeOps)"]
        S4["quark/core/struct/registerobject.py\n(RegisterObject)"]
        S5["quark/core/struct/ruleobject.py\n(RuleObject)"]
        S6["quark/evaluator/pyeval.py\n(PyEval)"]
        S7["quark/utils/tools.py"]
    end
    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    T5 --> S5
    T6 --> S6
    T7 --> S7
```

Sources: [tests/core/test_quark.py:1-20](), [tests/core/test_apkpatcher.py:1-10](), [tests/core/struct/test_valuenode.py:1-12](), [tests/core/struct/test_registerobject.py:1-5](), [tests/core/struct/test_ruleobject.py:1-6](), [tests/evaluator/test_pyeval.py:1-10](), [tests/utils/test_tools.py:1-6]()

---

## APK Sample Fixtures (`conftest.py`)

Real APK files are required for integration tests. `tests/conftest.py` defines session-scoped pytest fixtures that download sample APKs from the `quark-engine/apk-samples` GitHub repository on first use within a test session.

### Sample registry

[tests/conftest.py:11-59]()

The `SAMPLES` list holds `sourceUrl` and `fileName` pairs for each APK:

| Fixture name | File name | APK type |
|---|---|---|
| `SAMPLE_PATH_14d9f` | `14d9f1a92dd984d6040cc41ed06e273e.apk` | Malware |
| `SAMPLE_PATH_13667` | `13667fe3b0ad496a0cd157f34b7e0c991d72a4db.apk` | Malware |
| `SAMPLE_PATH_Ahmyth` | `Ahmyth.apk` | Malware (RAT) |
| `SAMPLE_PATH_pivaa` | `pivaa.apk` | Vulnerable app |
| `SAMPLE_PATH_Vuldroid` | `Vuldroid.apk` | Vulnerable app |
| `SAMPLE_PATH_3d52b` | `3d52b5728af55c37d5bd74c3f9b7e9ea6b007a9ec202a648ce3dc7e37ff49b29.apk` | Malware (anti-analysis) |

### Download mechanism

The `downloadSample` helper [tests/conftest.py:62-75]() uses `requests.get` with `allow_redirects=True` and writes the binary response into a pytest-managed temp directory created by `tmp_path_factory.mktemp()`. Each fixture is `scope="session"`, so the download happens once per test session regardless of how many test functions consume it.

**Diagram: Session-scoped fixture and download flow**

```mermaid
sequenceDiagram
    participant pytest as "pytest runner"
    participant conftest as "conftest.py\ndownloadSample()"
    participant tmpdir as "tmp_path_factory\n(pytest temp dir)"
    participant github as "github.com/quark-engine/apk-samples"
    participant testfn as "test function\n(e.g. test_pyeval.py)"

    pytest->>conftest: "request SAMPLE_PATH_13667 (scope=session)"
    conftest->>tmpdir: "mktemp('conftest')"
    tmpdir-->>conftest: "folder path"
    conftest->>github: "requests.get(sourceUrl)"
    github-->>conftest: "APK bytes"
    conftest->>tmpdir: "write APK to folder/fileName"
    conftest-->>pytest: "str path to APK file"
    pytest->>testfn: "inject SAMPLE_PATH_13667"
    testfn->>testfn: "AndroguardImp(SAMPLE_PATH_13667)"
```

Sources: [tests/conftest.py:62-105]()

---

## Test Modules in Detail

### `test_quark.py` — Core Analysis Engine

[tests/core/test_quark.py:37-70]()

This file contains two levels of fixtures:

- `simple_quark_obj` — creates a `Quark` instance from the `14d9f1a92dd984d6040cc41ed06e273e.apk` sample. Each test using this gets a fresh download.
- `quark_obj` — wraps `simple_quark_obj` and runs all rules found under `quark/rules/`, building up a fully-populated `QuarkAnalysis`. Used for structural and report tests.

The `TestQuark` class covers:

| Test method | What it validates |
|---|---|
| `test_find_previous_method_with_result` | `Quark.find_previous_method` traverses the call graph correctly |
| `test_find_intersection_with_result` | `Quark.find_intersection` returns the correct mutual parent set |
| `test_check_sequence_is_true / is_false` | `Quark.check_sequence` correctly detects ordered API calls |
| `test_check_parameter_is_True / is_False` | `Quark.check_parameter` detects shared register usage |
| `test_getMatchedKeywords_*` | `Quark.getMatchedKeywords` matches/misses keyword strings in `MethodCall` trees |
| `test_get_json_report` | `Quark.get_json_report` returns a dict with correct MD5 |
| `test_json_report_format` | Full JSON output matches `tests/core/json_report_sample.json` |
| `testLabelReportWithMaxTable` | `Quark.show_label_report` builds the correct `label_report_table` row |
| `testReturnsSinglePairWhenFirstCallFeedsSecond` | `Quark.findMethodCallPairs` yields one pair |
| `testReturnsMultiplePairs*` | `Quark.findMethodCallPairs` yields multiple pairs for multi-arg calls |
| `testReturnsEmptyWhen*` | `Quark.findMethodCallPairs` returns empty when no match |

Tests marked `@pytest.mark.skip(reason="discussion needed.")` are excluded from normal runs.

Sources: [tests/core/test_quark.py:118-614]()

---

### `test_pyeval.py` — Dalvik Bytecode Evaluator

[tests/evaluator/test_pyeval.py:30-84]()

The `apkinfo` fixture (module-scoped) loads `13667fe3b0ad496a0cd157f34b7e0c991d72a4db.apk` via `AndroguardImp`. The `pyeval` fixture (function-scoped) creates a fresh `PyEval` instance and pre-populates registers `v4`–`v9` with mock `RegisterObject` values.

Instruction coverage is achieved through parametrized fixtures that generate all valid mnemonic variants:

| Fixture | Mnemonics covered |
|---|---|
| `move_kind` | `move`, `move-object`, `/from16`, `/16`, `array-length` |
| `move_wide_kind` | `move-wide`, `/from16`, `/16` |
| `aget_kind` | `aget`, `-object`, `-byte`, `-char`, `-short`, `-boolean` |
| `aput_kind` | `aput`, `-object`, `-byte`, `-char`, `-short`, `-boolean` |
| `simple_binop_kind` | `add/sub/mul/div/rem/and/or/xor/shl/shr/ushr` × `int/float/long` |
| `binop_wide_kind` | same prefixes × `double` |
| `cast_kind` / `cast_simple_to_wide_kind` / `cast_wide_to_simple_kind` | numeric cast instruction variants |

`TestPyEval` verifies that each `_invoke`, `INVOKE_VIRTUAL`, `INVOKE_DIRECT`, `INVOKE_STATIC`, `INVOKE_INTERFACE`, `INVOKE_SUPER`, `INVOKE_POLYMORPHIC`, and `INVOKE_CUSTOM` handler calls the underlying `PyEval._invoke` with the expected arguments, and that `ret_stack` and `ret_type` are set correctly.

Sources: [tests/evaluator/test_pyeval.py:87-270]()

---

### `test_valuenode.py` — Data Structure: ValueNode hierarchy

[tests/core/struct/test_valuenode.py:15-137]()

Tests the three concrete `ValueNode` subclasses:

- `TestPrimitive` — `Primitive.resolve()` produces correct string, identity-based `__eq__`.
- `TestMethodCall` — `MethodCall.resolve()` on flat and nested structures; `getArguments()` calls `evaluateArgument`.
- `TestBytecodeOps` — `BytecodeOps.resolve()` substitutes `{src0}`, `{src1}`, `{data}` slots.
- `TestIterators` — `iteratePriorCalls`, `iteratePriorPrimitives`, deduplication of shared nodes, and detection of direct/indirect recursion cycles (`<recursion>` sentinel).

The parametrized `test_evaluateArgument_converts_values` covers type hints `I`, `Z`, `F`, and `None`.

Sources: [tests/core/struct/test_valuenode.py:1-137]()

---

### `test_registerobject.py` — Data Structure: RegisterObject

[tests/core/struct/test_registerobject.py:15-87]()

Tests initialization with and without a `called_by_func`, the `called_by_func` setter (appends to the list), `bears_object()` (returns `True` for object/None type hints, `False` for primitives), and `iterateInvolvedCalls()` which recursively yields all nested `MethodCall` nodes from `called_by_func` history.

Sources: [tests/core/struct/test_registerobject.py:1-87]()

---

### `test_ruleobject.py` — Data Structure: RuleObject

[tests/core/struct/test_ruleobject.py:105-199]()

Tests `RuleObject` initialization edge cases (invalid path type, non-existent file, non-JSON content, incomplete JSON), the correct parsing of `crime`, `permission`, `api`, `score`, `label`, and `rule_filename`, automatic normalization of API descriptors from Java format to Androguard format via `descriptor_to_androguard_format`, and `get_score` calculation.

Also tests the optional `match_keywords` field (`firstApiKeywords`, `secondApiKeywords`) returning `None` when the field is absent or not a non-empty list.

Sources: [tests/core/struct/test_ruleobject.py:105-199]()

---

### `test_apkpatcher.py` — APK Anti-Analysis Patcher

[tests/core/test_apkpatcher.py:13-66]()

The `apkContent` fixture (session-scoped) opens `SAMPLE_PATH_3d52b` as a `SeekableMMap` with `ACCESS_COPY`, so writes do not affect the source file. `TestApkPatcher.test_patch` asserts:

1. `ApkPatcher.patch()` returns `True` (the sample contains anti-analysis artifacts).
2. After patching, all ZIP entries have compression methods within `VALID_COMPRESSION_METHODS`.
3. All STORED entries have `compress_size == file_size`.
4. `AndroidManifest.xml` is present and its first byte is `0x03`.

Sources: [tests/core/test_apkpatcher.py:1-66]()

---

### `test_tools.py` — Utility Functions

[tests/utils/test_tools.py:1-114]()

Unit tests for three functions in `quark/utils/tools.py`:

- `remove_dup_list` — rejects non-list input, deduplicates numbers/strings/floats while preserving order.
- `contains` — verifies ordered subsequence detection used in `check_sequence`.
- `descriptor_to_androguard_format` — converts compact JVM descriptors like `(ILjava/lang/String;[BJ)` to spaced Androguard format `(I Ljava/lang/String; [B J)`.

Sources: [tests/utils/test_tools.py:1-114]()

---

## Running Tests Locally

Install the required test dependencies:

```bash
pip install pytest pytest-cov coverage
```

Run the full suite from the repository root:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=./ --cov-report=xml
```

Run a specific module:

```bash
pytest tests/core/test_quark.py -v
```

Skip slow tests (those requiring APK downloads in individual test files rather than the session-scoped conftest fixtures):

```bash
pytest -m "not slow"
```

> **Note:** Tests in `test_quark.py` and `test_pyeval.py` require network access to download APK samples at session start. Tests in `test_tools.py`, `test_valuenode.py`, and `test_registerobject.py` are fully offline.

---

## Coverage Reporting

The project uses [Codecov](https://codecov.io) for coverage reporting. The `codecov.yml` file configures a project-level pass threshold of 0.14 (14%) and excludes the `tests/` directory itself from coverage measurement.

[codecov.yml:1-8]()

In CI, coverage is collected via:

```bash
pytest --cov=./ --cov-report=xml
```

and uploaded using the `codecov/codecov-action` step in `.github/workflows/pytest.yml`.

Sources: [codecov.yml:1-8](), [.github/workflows/pytest.yml:73-82]()

---

## CI Workflows

### Unit Test Workflow (`pytest.yml`)

Runs on every push and pull request to `master` on a single `ubuntu-latest` runner.

**Diagram: pytest CI workflow steps**

```mermaid
flowchart TD
    A["checkout@v3"] --> B["setup-python 3.10"]
    B --> C["pip install pytest rzpipe r2pipe\nfrida frida-tools coverage coveralls"]
    C --> D["apt-get install graphviz ninja-build"]
    D --> E["git clone rizinorg/rizin\nbuild v0.7.3 with meson/ninja"]
    E --> F["install radare2 5.9.0"]
    F --> G["pip install langchain\nlangchain-core langchain-openai"]
    G --> H["pip install Shuriken-Analyzer\n(from GitHub)"]
    H --> I["pip install . (quark-engine)"]
    I --> J["pytest --cov=./ --cov-report=xml"]
    J --> K["codecov/codecov-action upload"]
```

Sources: [.github/workflows/pytest.yml:1-82]()

### Smoke Test Workflow (`smoke_test.yml`)

Validates the full CLI against real malware samples. Runs on push and pull request to `master`, using a matrix of three operating systems × three Python versions (9 combinations total).

[.github/workflows/smoke_test.yml:1-129]()

**Matrix:**

| OS | Python versions |
|---|---|
| `ubuntu-latest` | 3.10, 3.11, 3.12 |
| `macos-latest` | 3.10, 3.11, 3.12 |
| `windows-latest` | 3.10, 3.11, 3.12 |

**What it validates:**

1. `freshquark` successfully downloads the rule database.
2. `quark -a <apk> -s`, `-d`, `-s -g`, `-d -g`, `-s -c` all exit without error.
3. Accuracy assertions — the number of 100%-confidence behaviors detected in three known samples must equal fixed expected values:

| Sample | Expected 100% behaviors |
|---|---|
| `Ahmyth.apk` | 39 |
| `13667fe3b0ad496a0cd157f34b7e0c991d72a4db.apk` | 19 |
| `14d9f1a92dd984d6040cc41ed06e273e.apk` | 41 |

These expected counts act as regression guards for the core analysis engine.

Sources: [.github/workflows/smoke_test.yml:83-128]()

**Diagram: Smoke test accuracy check flow**

```mermaid
flowchart TD
    A["git clone quark-engine/apk-samples"] --> B["quark -a Ahmyth.apk -s -t 100"]
    A --> C["quark -a 13667fe...apk -s -t 100"]
    A --> D["quark -a 14d9f1...apk -s -t 100"]
    B --> E["grep 100% | wc -l\nExpect: 39"]
    C --> F["grep 100% | wc -l\nExpect: 19"]
    D --> G["grep 100% | wc -l\nExpect: 41"]
    E --> H{"Ahmyth_RESULT == 39?"}
    F --> I{"a4db_RESULT == 19?"}
    G --> J{"e273e_RESULT == 41?"}
    H -- "yes" --> K["exit 0"]
    H -- "no" --> L["exit 1 (CI failure)"]
    I -- "yes" --> K
    I -- "no" --> L
    J -- "yes" --> K
    J -- "no" --> L
```

Sources: [.github/workflows/smoke_test.yml:93-128]()

### Legacy Travis CI (`.travis.yml`)

[.travis.yml:1-26]()

The `.travis.yml` configuration is a legacy file. It uses `pipenv` to install dependencies and runs `pytest --cov=./` followed by `coveralls` for coverage upload. It is superseded by the GitHub Actions workflows described above but remains in the repository.

---

## Summary Table

| File | Scope | Network required | Backend required |
|---|---|---|---|
| `tests/conftest.py` | Session fixtures | Yes (APK download) | None |
| `tests/core/test_quark.py` | Integration | Yes (APK download in fixtures) | Androguard (default) |
| `tests/core/test_apkpatcher.py` | Integration | Yes (via `SAMPLE_PATH_3d52b`) | None |
| `tests/evaluator/test_pyeval.py` | Integration | Yes (via `SAMPLE_PATH_13667`) | Androguard |
| `tests/core/struct/test_valuenode.py` | Unit | No | None |
| `tests/core/struct/test_registerobject.py` | Unit | No | None |
| `tests/core/struct/test_ruleobject.py` | Unit | Yes (fetches one rule from quark-rules) | None |
| `tests/utils/test_tools.py` | Unit | No | None |