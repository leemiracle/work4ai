<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 12 Development Environment · fetched 2026-11-16 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/out_of_tree/.gitignore](examples/out_of_tree/.gitignore)
- [examples/out_of_tree/README.md](examples/out_of_tree/README.md)
- [examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py](examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py)
- [examples/out_of_tree/pyproject.toml](examples/out_of_tree/pyproject.toml)
- [software/glasgow/abstract.py](software/glasgow/abstract.py)
- [software/glasgow/hardware/assembly.py](software/glasgow/hardware/assembly.py)
- [software/glasgow/legacy.py](software/glasgow/legacy.py)
- [software/glasgow/simulation/assembly.py](software/glasgow/simulation/assembly.py)
- [software/glasgow/support/plugin.py](software/glasgow/support/plugin.py)
- [software/glasgow/support/usb/webusb.py](software/glasgow/support/usb/webusb.py)
- [software/pdm.min.lock](software/pdm.min.lock)
- [software/pyproject.toml](software/pyproject.toml)
- [software/ruff.toml](software/ruff.toml)

</details>



This document describes the development environment setup for the Glasgow Interface Explorer project, including dependency management, build system configuration, continuous integration pipeline, code quality tooling, and testing infrastructure. For information about the software framework architecture and applet development, see [Software Framework](#4).

## Scope and Organization

The Glasgow development environment uses modern Python tooling to ensure consistent builds, enforce code quality, and facilitate both in-tree and out-of-tree development. The project is structured as a Python package with FPGA gateware synthesis capabilities, automated testing, and a plugin system for extensibility.

**Key Development Tools:**
- **PDM** (Python Development Master) for dependency management and build orchestration
- **Ruff** for code linting and formatting checks
- **Pre-commit** for automated code quality enforcement
- **GitHub Actions** for continuous integration and deployment
- **Python unittest** for test execution

Sources: [software/pyproject.toml:1-187](), [.github/workflows/main.yml:1-251](), [.pre-commit-config.yaml:1-37]()

---

## Dependency Management Architecture

```mermaid
graph TB
    subgraph "Project Configuration"
        pyproject["pyproject.toml<br/>[project] section"]
        build_sys["[build-system]<br/>PDM Backend"]
        pdm_cfg["[tool.pdm.*]<br/>PDM Configuration"]
    end
    
    subgraph "Dependency Groups"
        core["Core Dependencies<br/>amaranth, fx2, libusb1<br/>packaging, platformdirs"]
        toolchain["builtin-toolchain<br/>amaranth-yosys<br/>yowasp-yosys<br/>yowasp-nextpnr-ice40"]
        http["http<br/>aiohttp<br/>aiohttp-remotes"]
        numpy["numpy<br/>numpy, matplotlib"]
    end
    
    subgraph "Lock Files"
        min_lock["pdm.min.lock<br/>Minimal Versions<br/>direct_minimal_versions"]
        full_lock["pdm.lock<br/>Latest Versions<br/>full resolution"]
    end
    
    subgraph "Entry Points"
        cli_ep["[project.scripts]<br/>glasgow = glasgow.cli:run_main"]
        applet_ep["[project.entry-points.'glasgow.applet']<br/>60+ applet registrations"]
        tool_ep["[project.entry-points.'glasgow.applet.tool']<br/>Tool registrations"]
    end
    
    pyproject --> core
    pyproject --> toolchain
    pyproject --> http
    pyproject --> numpy
    
    core --> min_lock
    core --> full_lock
    toolchain --> min_lock
    toolchain --> full_lock
    
    pyproject --> cli_ep
    pyproject --> applet_ep
    pyproject --> tool_ep
    
    pdm_cfg --> min_lock
    pdm_cfg --> full_lock
    build_sys --> pyproject
```

**Dependency Management with PDM**

Glasgow uses PDM for dependency management and build orchestration. The `pyproject.toml` file defines all dependencies with explicit version constraints and rationale comments.

| Dependency Group | Purpose | Optional |
|-----------------|---------|----------|
| Core | Essential runtime dependencies | No |
| `builtin-toolchain` | YoWASP FPGA synthesis tools | Yes |
| `http` | HTTP server for web-based applets | Yes |
| `numpy` | Numerical processing for data visualization | Yes |

**Core Dependencies:**
- `amaranth>=0.5.8,<0.6` - Hardware description language (SemVer)
- `fx2>=0.11,<1` - FX2 microcontroller support (SemVer)
- `libusb1>=3.3.0` - USB device communication
- `packaging>=23.0` - Plugin system version parsing (CalVer)
- `platformdirs>=3.0.0,<5` - Platform-specific cache directories
- `typing_extensions>=4.8,<5` - Typing features for older Python versions

**Lock File Strategy:**

The project maintains two lock files to ensure compatibility across Python versions and dependency ranges:
- `pdm.min.lock` - Generated with `direct_minimal_versions` strategy, tests minimum supported versions
- `pdm.lock` - Generated with default resolution, tests latest compatible versions

Sources: [software/pyproject.toml:21-81](), [software/pdm.min.lock:1-8](), [.github/workflows/main.yml:48-51]()

---

## Build System Configuration

```mermaid
graph LR
    subgraph "Build Configuration"
        scm_version["[tool.pdm.version]<br/>source = 'scm'<br/>Git-based versioning"]
        backend["[build-system]<br/>requires = ['pdm-backend']<br/>build-backend = 'pdm.backend'"]
        dynamic["[project]<br/>dynamic = ['version']"]
    end
    
    subgraph "PDM Scripts"
        update_lock["update-pdm.min.lock<br/>pdm lock -L pdm.min.lock<br/>-S direct_minimal_versions"]
        test["test<br/>python -m unittest"]
    end
    
    subgraph "Build Outputs"
        wheel["glasgow-0.1.dev0-py3-none-any.whl<br/>Python wheel distribution"]
        sdist["glasgow-0.1.dev0.tar.gz<br/>Source distribution"]
    end
    
    scm_version --> dynamic
    backend --> wheel
    backend --> sdist
    
    update_lock --> pdm.min.lock
    test --> unittest
    
    dynamic --> wheel
```

**Version Management**

Glasgow uses SCM (Source Control Management) versioning, extracting version information from Git tags. This is configured in `[tool.pdm.version]` with `source = "scm"`, which dynamically generates version strings based on the current Git state.

**Build Backend**

The project uses `pdm-backend` as its PEP 517 build backend. This provides:
- Automatic SCM version injection
- Entry point processing for CLI and plugin system
- Wheel and source distribution generation

**Custom PDM Scripts:**

Two custom scripts are defined in `[tool.pdm.scripts]`:
- `update-pdm.min.lock` - Regenerates the minimal version lock file
- `test` - Runs the unittest test suite

Sources: [software/pyproject.toml:1-187](), [.github/workflows/main.yml:178-183]()

---

## Continuous Integration Pipeline

```mermaid
graph TB
    subgraph "Trigger Events"
        push["push"]
        pr["pull_request"]
        merge["merge_group"]
    end
    
    subgraph "Parallel Jobs"
        lint["lint-software<br/>ruff-action@v3<br/>check --ignore-noqa"]
        
        test["test-software<br/>Matrix:<br/>- Python 3.11-3.15<br/>- deps: minimal/latest<br/>- OS: ubuntu-24.04"]
        
        firmware["build-firmware<br/>Build FX2 firmware<br/>./deploy-firmware.sh"]
        
        manual["build-manual<br/>Sphinx documentation<br/>pdm run build"]
    end
    
    subgraph "Test Workflow Details"
        cache_glasgow["Cache: Glasgow build products<br/>~/.cache/GlasgowEmbedded"]
        cache_pdm["Cache: PDM packages<br/>~/.cache/pdm"]
        cache_venv["Cache: Virtual environment"]
        cache_yowasp["Cache: YoWASP WASM<br/>~/.cache/YoWASP"]
        
        lock_gen["pdm lock<br/>Generate lockfile"]
        lock_verify["git diff --exit-code<br/>Verify pdm.min.lock"]
        
        install["pdm sync<br/>Install dependencies"]
        
        run_help["pdm run glasgow --help"]
        run_build["pdm run glasgow build<br/>--rev C3 uart"]
        run_test["pdm run test --verbose"]
    end
    
    subgraph "Deployment"
        publish["publish-manual<br/>GitHub Pages<br/>pages/ branch"]
        inject_wheel["Inject wheel to<br/>pages/latest/dist/"]
    end
    
    push --> lint
    pr --> lint
    merge --> lint
    
    push --> test
    pr --> test
    merge --> test
    
    push --> firmware
    pr --> firmware
    
    push --> manual
    pr --> manual
    
    test --> cache_glasgow
    test --> cache_pdm
    test --> cache_venv
    test --> cache_yowasp
    
    cache_glasgow --> lock_gen
    lock_gen --> lock_verify
    lock_verify --> install
    install --> run_help
    run_help --> run_build
    run_build --> run_test
    
    manual --> publish
    manual --> inject_wheel
```

**CI/CD Workflow Structure**

The `.github/workflows/main.yml` file defines a comprehensive CI pipeline with four primary jobs that run in parallel:

**Job 1: `lint-software`**
- Runs `astral-sh/ruff-action@v3`
- Checks code style with `--ignore-noqa` flag (ignoring `noqa:` directives)
- Runs on all push, pull request, and merge group events

**Job 2: `test-software`**
- Matrix testing across multiple configurations:
  - Python versions: 3.11.x, 3.12.x, 3.13.x, 3.14.x, pypy-3.11
  - Dependency versions: minimal (pdm.min.lock), latest (pdm.lock)
  - Development versions: 3.15-dev (allowed to fail)
- Implements four-layer caching strategy:
  - Glasgow build products: `~/.cache/GlasgowEmbedded`
  - PDM package data: `~/.cache/pdm`
  - Virtual environment: Platform-specific
  - YoWASP WebAssembly binaries: `~/.cache/YoWASP`
- Executes three validation steps:
  1. `glasgow --help` - Verifies CLI loads
  2. `glasgow build --rev C3 uart` - Tests bitstream generation
  3. `python -m unittest` - Runs test suite

**Job 3: `build-firmware`**
- Builds FX2 microcontroller firmware
- Executes `./deploy-firmware.sh` script
- Verifies generated firmware matches checked-in version

**Job 4: `build-manual`**
- Builds Sphinx documentation
- Uploads artifact for deployment
- Publishes to GitHub Pages on main branch

Sources: [.github/workflows/main.yml:1-251]()

---

## Code Quality Infrastructure

```mermaid
graph TB
    subgraph "Ruff Configuration"
        ruff_toml["ruff.toml<br/>Line length: 100<br/>Target: py311"]
        
        select["Selected Rules:<br/>W* - Whitespace<br/>E* - Pycodestyle errors<br/>F* - Pyflakes<br/>B* - Bugbear<br/>UP* - Pyupgrade<br/>RUF* - Ruff-specific<br/>PLE* - Pylint errors"]
        
        ignore["Ignored Rules:<br/>PLE0605 - invalid-all-format"]
        
        fixes["Auto-fixable:<br/>E - Pycodestyle<br/>F401 - unused-import<br/>C4 - Comprehensions<br/>UP - Pyupgrade"]
        
        unfixable["Never Auto-fix:<br/>F523 - format-extra-args<br/>B033 - duplicate-value<br/>RUF017 - quadratic-summation"]
    end
    
    subgraph "Pre-commit Hooks"
        pc_yaml[".pre-commit-config.yaml<br/>files: software/"]
        
        pre_commit_hooks["pre-commit-hooks@v6.0.0<br/>- check-merge-conflict<br/>- check-ast<br/>- check-toml<br/>- end-of-file-fixer<br/>- trailing-whitespace"]
        
        ruff_fix["ruff-check (ruff-fix)<br/>--ignore-noqa --fix-only<br/>Auto-fix issues"]
        
        ruff_annotate["ruff-check (ruff-annotate)<br/>--ignore-noqa<br/>Report unfixable"]
    end
    
    subgraph "CI Integration"
        gh_ruff["GitHub Actions<br/>ruff-action@v3<br/>check --ignore-noqa<br/>--fix --no-show-fixes"]
        
        ci_skip["pre-commit.ci<br/>skip: ruff-annotate"]
    end
    
    ruff_toml --> select
    ruff_toml --> ignore
    ruff_toml --> fixes
    ruff_toml --> unfixable
    
    pc_yaml --> pre_commit_hooks
    pc_yaml --> ruff_fix
    pc_yaml --> ruff_annotate
    
    ruff_fix --> ci_skip
    gh_ruff --> select
```

**Ruff Configuration**

Ruff is configured in `software/ruff.toml` with a conservative, opinionated ruleset. The configuration philosophy explicitly rejects `noqa:` directives:

> "I (Catherine) do not believe in `noqa:` directives: they pollute the codebase with noise and allow false positives to proliferate in tooling. These directives are disabled on CI."

**Configuration Parameters:**
- `src = ["glasgow", "tests"]` - Source directories
- `line-length = 100` - Maximum line length
- `target-version = "py311"` - Minimum Python version

**Selected Rule Categories:**

| Category | Examples | Purpose |
|----------|----------|---------|
| W* | W191, W291, W292 | Whitespace issues |
| E* | E101, E302, E501 | PEP 8 errors |
| F* | F401, F6*, F7* | Pyflakes checks |
| B* | B005, B023, B024 | Flake8-bugbear patterns |
| UP* | All UP rules | Pyupgrade modernization |
| RUF* | RUF006, RUF027 | Ruff-specific checks |

**Auto-fix Strategy:**

Rules are classified into three categories:
1. **Auto-fixable** - Applied by pre-commit and CI (E*, F401, C4*, UP*, PERF*)
2. **Unfixable** - Must be manually corrected (F523, B033, RUF017)
3. **Extended Safe Fixes** - Conservative auto-fixes that preserve semantics

**Per-File Overrides:**
- `glasgow/arch/*` - Allow compact formatting (ignore E302, E305)
- `glasgow/database/*` - Allow long lines (ignore E501)
- `glasgow/applet/__init__.py`, `glasgow/gateware/ports.py` - Allow late imports (ignore E402)

Sources: [software/ruff.toml:1-205](), [.pre-commit-config.yaml:1-37]()

---

## Pre-commit Hook Configuration

**Hook Execution Model**

The pre-commit configuration uses a dual-ruff-hook strategy:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PC as Pre-commit
    participant Fix as ruff-fix hook
    participant Ann as ruff-annotate hook
    participant CI as GitHub Actions
    
    Dev->>PC: git commit
    PC->>Fix: Run with --fix-only
    Fix->>Fix: Auto-fix issues
    Fix-->>PC: Modified files
    PC->>Ann: Run with --ignore-noqa
    Ann->>Ann: Check unfixable issues
    Ann-->>PC: Report violations
    
    alt Violations found
        PC-->>Dev: Commit blocked
    else No violations
        PC-->>Dev: Commit succeeds
    end
    
    Dev->>CI: git push
    CI->>CI: Run ruff-action
    CI->>CI: check --ignore-noqa
    
    alt Issues found
        CI-->>Dev: CI fails
    else Clean
        CI-->>Dev: CI passes
    end
```

**Hook 1: `ruff-fix` (id: ruff-check, alias: ruff-fix)**
- Args: `[--ignore-noqa, --fix-only]`
- Purpose: Automatically fix all auto-fixable issues
- Behavior: Modifies files in place

**Hook 2: `ruff-annotate` (id: ruff-check, alias: ruff-annotate)**
- Args: `[--ignore-noqa]`
- Purpose: Report issues that cannot be auto-fixed
- Behavior: Blocks commit if violations found
- CI Skip: `skip: [ruff-annotate]` - pre-commit.ci only runs fixes

**Standard Pre-commit Hooks:**
- `check-merge-conflict` - Detects merge conflict markers
- `check-ast` - Validates Python syntax
- `check-toml` - Validates TOML file syntax
- `end-of-file-fixer` - Ensures files end with newline
- `trailing-whitespace` - Removes trailing whitespace

Sources: [.pre-commit-config.yaml:1-37](), [.github/workflows/main.yml:14-19]()

---

## Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Entry Points"
        pdm_test["pdm run test<br/>python -m unittest"]
        direct["python -m unittest<br/>discover"]
        ci_test["CI: pdm run test --verbose"]
    end
    
    subgraph "Test Discovery"
        unittest["unittest.TestLoader<br/>discover()"]
        pattern["pattern: test*.py"]
        top_level["top_level_dir: software/"]
    end
    
    subgraph "Test Types"
        unit["Unit Tests<br/>Individual components"]
        integration["Integration Tests<br/>Applet functionality"]
        hardware["Hardware Tests<br/>HardwareAssembly"]
        simulation["Simulation Tests<br/>SimulationAssembly"]
    end
    
    subgraph "Test Infrastructure Classes"
        abstract_asm["AbstractAssembly<br/>Base interface"]
        hw_asm["HardwareAssembly<br/>USB device interaction"]
        sim_asm["SimulationAssembly<br/>Amaranth simulator"]
        
        hw_pipe["HardwareInPipe<br/>HardwareOutPipe<br/>USB bulk transfers"]
        sim_pipe["SimulationPipe<br/>Bytearray buffers"]
        
        hw_reg["HardwareRORegister<br/>HardwareRWRegister<br/>I2C register access"]
        sim_reg["SimulationRORegister<br/>SimulationRWRegister<br/>Direct signal access"]
    end
    
    pdm_test --> unittest
    direct --> unittest
    ci_test --> unittest
    
    unittest --> pattern
    pattern --> unit
    pattern --> integration
    pattern --> hardware
    pattern --> simulation
    
    hardware --> hw_asm
    simulation --> sim_asm
    
    hw_asm --> hw_pipe
    hw_asm --> hw_reg
    
    sim_asm --> sim_pipe
    sim_asm --> sim_reg
    
    abstract_asm --> hw_asm
    abstract_asm --> sim_asm
```

**Test Execution**

Glasgow uses Python's built-in `unittest` framework for testing. Tests are discovered automatically using the standard pattern `test*.py` in the source tree.

**Testing Command:**
```
pdm run test        # Short form (defined in pyproject.toml)
python -m unittest  # Direct invocation
```

**Assembly Abstraction for Testing**

The `AbstractAssembly` class provides a common interface that allows applets to be tested in both hardware and simulation modes without modification:

| Method | Hardware Implementation | Simulation Implementation |
|--------|------------------------|--------------------------|
| `add_in_pipe()` | `HardwareInPipe` with USB bulk reads | `SimulationPipe` with bytearray buffer |
| `add_out_pipe()` | `HardwareOutPipe` with USB bulk writes | `SimulationPipe` with bytearray buffer |
| `add_ro_register()` | `HardwareRORegister` with I2C reads | `SimulationRORegister` with signal access |
| `add_rw_register()` | `HardwareRWRegister` with I2C writes | `SimulationRWRegister` with signal access |
| `sys_clk_period` | Real hardware clock (1/48MHz) | Simulation clock (1/1MHz) |

**SimulationAssembly Features:**

The `SimulationAssembly` class ([software/glasgow/simulation/assembly.py:89-254]()) provides:
- Amaranth simulator integration
- Pin connectivity simulation via jumpers
- Automatic testbench generation for pipes
- VCD waveform output support
- Fast simulation clock (1 MHz) for test performance

**Key Simulation Methods:**
- `add_testbench(constructor, *, background=False)` - Adds custom testbenches
- `connect_pins(*pin_names)` - Creates electrical jumpers between pins
- `run(fn, *, vcd_file=None, gtkw_file=None)` - Executes simulation

Sources: [software/pyproject.toml:186](), [software/glasgow/abstract.py:268-377](), [software/glasgow/simulation/assembly.py:89-254](), [.github/workflows/main.yml:104-109]()

---

## Plugin System Architecture

```mermaid
graph TB
    subgraph "Entry Point Groups"
        applet_group["glasgow.applet<br/>60+ registered applets"]
        tool_group["glasgow.applet.tool<br/>Tool subcommands"]
    end
    
    subgraph "Plugin Discovery"
        metadata_all["importlib.metadata<br/>entry_points(group=GROUP_NAME)"]
        metadata_get["entry_points(group=..., name=handle)"]
        
        loadable_check["PluginMetadata._loadable()<br/>Check dist_name == 'glasgow'<br/>or GLASGOW_OUT_OF_TREE_APPLETS"]
    end
    
    subgraph "Plugin Loading"
        plugin_meta["PluginMetadata<br/>- handle<br/>- module<br/>- cls_name<br/>- requirements"]
        
        check_deps["Check unmet_requirements<br/>_unmet_requirements_in()"]
        
        load_class["entry_point.load()<br/>Import and return class"]
    end
    
    subgraph "Exception Handling"
        req_unmet["PluginRequirementsUnmet<br/>Missing dependencies"]
        load_error["PluginLoadError<br/>Import exception"]
        
        fallback_synopsis["synopsis =<br/>'unavailable due to...'"]
    end
    
    subgraph "Entry Point Examples"
        ep_uart["uart =<br/>glasgow.applet.interface.uart:UARTApplet"]
        ep_spi["spi-controller =<br/>glasgow.applet.interface.spi_controller:SPIControllerApplet"]
        ep_memory25x["memory-25x =<br/>glasgow.applet.memory._25x:Memory25xApplet"]
    end
    
    applet_group --> metadata_all
    tool_group --> metadata_all
    
    metadata_all --> loadable_check
    metadata_get --> loadable_check
    
    loadable_check --> plugin_meta
    
    plugin_meta --> check_deps
    
    check_deps -->|No unmet deps| load_class
    check_deps -->|Unmet deps| req_unmet
    
    load_class -->|Success| plugin_meta
    load_class -->|Exception| load_error
    
    req_unmet --> fallback_synopsis
    load_error --> fallback_synopsis
    
    ep_uart --> applet_group
    ep_spi --> applet_group
    ep_memory25x --> applet_group
```

**Plugin Registration**

Glasgow uses Python entry points for plugin registration. Entry points are declared in `[project.entry-points."<group>"]` sections of `pyproject.toml`:

**Applet Entry Points:**
```toml
[project.entry-points."glasgow.applet"]
uart = "glasgow.applet.interface.uart:UARTApplet"
spi-controller = "glasgow.applet.interface.spi_controller:SPIControllerApplet"
memory-25x = "glasgow.applet.memory._25x:Memory25xApplet"
```

**Tool Entry Points:**
```toml
[project.entry-points."glasgow.applet.tool"]
memory-25x = "glasgow.applet.memory._25x.decode:Memory25xAppletTool"
memory-floppy = "glasgow.applet.memory.floppy:MemoryFloppyAppletTool [numpy]"
```

**PluginMetadata Class**

The `PluginMetadata` class ([software/glasgow/support/plugin.py:73-168]()) handles plugin discovery, dependency checking, and loading:

**Key Methods:**
- `PluginMetadata.all()` - Returns dictionary of all loadable plugins
- `PluginMetadata.get(handle)` - Loads specific plugin by handle
- `_loadable(entry_point)` - Checks if plugin is in-tree or out-of-tree allowed

**Dependency Resolution:**

The plugin system automatically extracts optional dependencies from entry point extras syntax:
```toml
audio-yamaha-opx = "glasgow.applet.audio.yamaha_opx:AudioYamahaOPxApplet [http]"
```

This declares that the `audio-yamaha-opx` applet requires the `http` optional dependency group.

**Dependency Checking Flow:**
1. Extract requirements from `entry_point.extras` using `_requirements_for_optional_dependencies()`
2. Check installed packages with `importlib.metadata.version()`
3. Verify version constraints with `requirement.specifier.contains(version)`
4. Generate install command with `_install_command_for_requirements()`

**Error Handling:**

Plugins that fail to load remain discoverable but display error information:
- `PluginRequirementsUnmet` - Missing dependencies, shows install command
- `PluginLoadError` - Import exception, shows full traceback
- Fallback `synopsis` and `description` explain the error

Sources: [software/pyproject.toml:86-170](), [software/glasgow/support/plugin.py:1-168]()

---

## Out-of-Tree Plugin Development

```mermaid
graph TB
    subgraph "Out-of-Tree Package Structure"
        oot_proj["pyproject.toml<br/>name = 'glasgowcontrib-applet-*'<br/>requires-python = '~=3.11'<br/>dependencies = ['glasgow']"]
        
        oot_ep["[project.entry-points.'glasgow.applet']<br/>exampleoot = 'glasgowcontrib.applet.exampleoot:ExampleOOTApplet'"]
        
        oot_build["[tool.pdm.build]<br/>includes = ['glasgowcontrib']"]
        
        namespace["glasgowcontrib/<br/>├── applet/<br/>│   └── exampleoot/<br/>│       └── __init__.py<br/>PEP 420 namespace (no __init__.py at top)"]
    end
    
    subgraph "Installation Methods"
        pipx["pipx inject glasgow ./path<br/>Add to Glasgow's isolated env"]
        pip_venv["pip install ./path<br/>Install in virtual environment"]
        pip_user["pip install --user ./path<br/>Install in user site-packages"]
    end
    
    subgraph "Runtime Requirements"
        env_var["Environment Variable:<br/>GLASGOW_OUT_OF_TREE_APPLETS=<br/>I-am-okay-with-breaking-changes"]
        
        warning["Logger Warning:<br/>'loading out-of-tree plugin...<br/>plugin API is currently unstable'"]
        
        loadable["PluginMetadata._loadable()<br/>Check dist_name != 'glasgow'<br/>and environment variable"]
    end
    
    subgraph "Discovery and Loading"
        discover["importlib.metadata.entry_points()<br/>group='glasgow.applet'"]
        
        filter["Filter by _loadable():<br/>- In-tree: always load<br/>- Out-of-tree: check env var"]
        
        load["Standard plugin loading:<br/>Dependency check → Import → Use"]
    end
    
    oot_proj --> oot_ep
    oot_proj --> oot_build
    oot_build --> namespace
    
    namespace --> pipx
    namespace --> pip_venv
    namespace --> pip_user
    
    pipx --> discover
    pip_venv --> discover
    pip_user --> discover
    
    discover --> filter
    
    env_var --> loadable
    filter --> loadable
    
    loadable -->|Pass| load
    loadable -->|Fail| warning
    
    load --> warning
```

**Out-of-Tree Development Process**

Glasgow supports out-of-tree applet development on an **experimental** basis. This allows developers to create external packages that extend Glasgow without modifying the core repository.

**Package Structure Requirements:**

1. **Namespace Package** - Must use PEP 420 namespace packages under `glasgowcontrib`:
   - No `glasgowcontrib/__init__.py` file
   - No `glasgowcontrib/applet/__init__.py` file
   - Only leaf modules contain `__init__.py`

2. **Package Naming** - Follow the convention `glasgowcontrib-applet-<name>`

3. **Dependencies** - Declare `glasgow` as a dependency

**Example pyproject.toml:**
```toml
[project]
name = "glasgowcontrib-applet-exampleoot"
version = "0"
requires-python = "~=3.11"
dependencies = ["glasgow"]

[project.entry-points."glasgow.applet"]
exampleoot = "glasgowcontrib.applet.exampleoot:ExampleOOTApplet"

[tool.pdm.build]
includes = ["glasgowcontrib"]
```

**Installation:**

With pipx (recommended):
```bash
pipx inject -e glasgow ./examples/out_of_tree
```

With pip in venv:
```bash
pip install ./examples/out_of_tree
```

**Enabling Out-of-Tree Applets:**

Set the environment variable before running Glasgow:
```bash
export GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes
glasgow run exampleoot
```

**Warning System:**

The first time an out-of-tree plugin is loaded, Glasgow logs a warning:
```
W: g.support.plugin: loading out-of-tree plugin 'glasgowcontrib-applet-exampleoot'; 
   plugin API is currently unstable and subject to change without warning
```

This warning is only printed once per package name per process.

**Plugin Filtering Logic:**

The `PluginMetadata._loadable()` method ([software/glasgow/support/plugin.py:82-93]()) implements the following logic:
1. If `entry_point.dist.name == "glasgow"` → Always loadable (in-tree)
2. If `GLASGOW_OUT_OF_TREE_APPLETS == "I-am-okay-with-breaking-changes"` → Loadable with warning
3. Otherwise → Not loadable

Sources: [examples/out_of_tree/README.md:1-21](), [examples/out_of_tree/pyproject.toml:1-20](), [software/glasgow/support/plugin.py:82-93]()

---

## CI/CD Caching Strategy

```mermaid
graph TB
    subgraph "Cache Layers"
        glasgow["Glasgow Build Products<br/>~/.cache/GlasgowEmbedded<br/>Key: Python + deps + source hash"]
        
        pdm["PDM Package Data<br/>~/.cache/pdm<br/>Key: deps + lockfile hash"]
        
        venv["Virtual Environment<br/>Platform-specific path<br/>Key: OS + Python + deps + lockfile"]
        
        yowasp["YoWASP WASM Binaries<br/>~/.cache/YoWASP<br/>Key: OS + Python + deps + WASM hash"]
    end
    
    subgraph "Cache Keys"
        composite1["Glasgow-{python}-{deps}-<br/>{source-hash}"]
        composite2["PDM-{deps}-{lockfile-hash}"]
        composite3["venv-{os}-{python}-<br/>{deps}-{lockfile-hash}"]
        composite4["YoWASP-{os}-{python}-<br/>{deps}-{wasm-hash}"]
    end
    
    subgraph "Restore Keys"
        restore1["Glasgow-{python}-{deps}-<br/>Glasgow-{python}-<br/>Glasgow-"]
        restore2["PDM-{deps}-<br/>PDM-"]
        restore3["venv-{os}-{python}-{deps}-<br/>venv-{os}-{python}-"]
        restore4["YoWASP-{os}-{python}-{deps}-<br/>YoWASP-{os}-{python}-<br/>YoWASP-{os}-"]
    end
    
    subgraph "Build Steps"
        lock["Generate lockfile:<br/>pdm lock"]
        sync["Install dependencies:<br/>pdm sync"]
        build_gateware["Build gateware:<br/>glasgow build --rev C3 uart"]
        test["Run tests:<br/>pdm run test --verbose"]
    end
    
    glasgow --> composite1
    pdm --> composite2
    venv --> composite3
    yowasp --> composite4
    
    composite1 --> restore1
    composite2 --> restore2
    composite3 --> restore3
    composite4 --> restore4
    
    restore1 --> lock
    restore2 --> lock
    lock --> sync
    
    restore3 --> sync
    sync --> build_gateware
    
    restore4 --> build_gateware
    build_gateware --> test
```

**Multi-Layer Cache Architecture**

The CI pipeline implements a sophisticated four-layer caching strategy to minimize build times and network usage:

**Cache Layer 1: Glasgow Build Products**
- Path: `~/.cache/GlasgowEmbedded`
- Contains: FPGA bitstreams, compiled gateware
- Key: `Glasgow-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles('./software/**') }}`
- Restore Keys: Hierarchical fallback to older builds

**Cache Layer 2: PDM Package Data**
- Path: `~/.cache/pdm`
- Contains: Downloaded PyPI packages
- Key: `PDM-${{ matrix.dep-versions }}-${{ hashFiles(lockfile) }}`
- Purpose: Avoid re-downloading unchanged dependencies

**Cache Layer 3: Virtual Environment**
- Path: Platform-specific (typically `~/.cache/pdm`)
- Contains: Installed Python packages
- Key: `venv-${{ runner.os }}-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles(lockfile) }}`
- Purpose: Skip installation when dependencies unchanged

**Cache Layer 4: YoWASP Build Products**
- Path: `~/.cache/YoWASP`
- Contains: WebAssembly JIT compilation artifacts
- Key: `YoWASP-${{ runner.os }}-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles('.venv/**/*.wasm') }}`
- Purpose: Speed up WASM execution

**Cache Key Strategy:**

The cache keys use hierarchical restore keys (fallback mechanism):
```yaml
key: Glasgow-3.11-minimal-abc123...
restore-keys: |
  Glasgow-3.11-minimal-
  Glasgow-3.11-
  Glasgow-
```

This allows partial cache hits when exact keys don't match, significantly improving cache effectiveness across branches and updates.

Sources: [.github/workflows/main.yml:56-103]()

---

## Test Matrix Configuration

| Python Version | Dependency Set | Platform | Allow Failure |
|----------------|----------------|----------|---------------|
| 3.11.x | minimal | ubuntu-24.04 | No |
| 3.11.x | latest | ubuntu-24.04 | No |
| 3.12.x | minimal | ubuntu-24.04 | No |
| 3.12.x | latest | ubuntu-24.04 | No |
| 3.13.x | minimal | ubuntu-24.04 | No |
| 3.13.x | latest | ubuntu-24.04 | No |
| 3.14.x | minimal | ubuntu-24.04 | No |
| 3.14.x | latest | ubuntu-24.04 | No |
| pypy-3.11 | minimal | ubuntu-24.04 | No |
| pypy-3.11 | latest | ubuntu-24.04 | No |
| 3.15-dev | minimal | ubuntu-24.04 | Yes |
| 3.15-dev | latest | ubuntu-24.04 | Yes |

**Matrix Strategy Rationale:**

The test matrix ensures compatibility across:
- **Python Versions**: Tests against four stable versions plus PyPy and development versions
- **Dependency Versions**: Validates both minimal (oldest supported) and latest versions
- **Development Versions**: Allows early detection of incompatibilities with pre-release Python

Sources: [.github/workflows/main.yml:22-45]()