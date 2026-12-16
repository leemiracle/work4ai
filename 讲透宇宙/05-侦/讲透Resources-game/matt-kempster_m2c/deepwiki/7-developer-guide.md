<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [run_tests.py](run_tests.py)

</details>



This guide provides technical documentation for developers who want to contribute to m2c, extend its functionality, or understand its internal implementation. It covers development environment setup, testing workflows, code organization, and contribution practices.

For practical usage of m2c as a tool, see [User Guide](#6). For detailed implementation of specific subsystems, see [Core Architecture](#3) and [Architecture Support](#4).

## Development Environment Setup

m2c uses Poetry for dependency management and requires Python 3.8 or higher. The development environment includes tools for testing, type checking, and code formatting.

### Installation

Install development dependencies using Poetry:

```bash
poetry install --with=dev
```

This installs the following development tools:
- `mypy` (^1.8.0): Static type checker
- `black` (24.4.2): Code formatter
- `coverage` (^7.2.7): Code coverage measurement
- `pre-commit` (^2.20.0): Git hook framework

Sources: [pyproject.toml:18-26](), [poetry.lock:1-478]()

### Project Entry Points

The main m2c executable is defined as a Poetry script:

```toml
[tool.poetry.scripts]
m2c = "m2c.main:main"
```

This maps the `m2c` command to the `main()` function in `m2c/main.py`.

Sources: [pyproject.toml:15-16]()

## Development Workflow

```mermaid
flowchart TD
    Start["Developer makes code changes"]
    Run["Run local tests:<br/>./run_tests.py"]
    TypeCheck["Run type checker:<br/>poetry run mypy"]
    Format["Run formatter:<br/>poetry run black ."]
    PreCommit["Git commit<br/>(pre-commit hooks)"]
    Push["Push to GitHub"]
    CI["GitHub Actions CI"]
    
    CITests["Run test suite<br/>run_tests.py"]
    CIType["Type check<br/>mypy"]
    CIFormat["Format check<br/>black --check"]
    
    Success["CI passes"]
    Merge["Merge to master"]
    
    Start --> Run
    Run --> TypeCheck
    TypeCheck --> Format
    Format --> PreCommit
    PreCommit --> Push
    Push --> CI
    
    CI --> CITests
    CI --> CIType
    CI --> CIFormat
    
    CITests --> Success
    CIType --> Success
    CIFormat --> Success
    
    Success --> Merge
```

**Development Workflow Diagram**: Shows the complete cycle from code changes through CI validation to merge. All checks must pass before code can be merged.

Sources: [.github/workflows/python-app.yml:1-34](), [pyproject.toml:22-29]()

## Testing Infrastructure

### Test Orchestration Architecture

```mermaid
graph TB
    RunTests["run_tests.py<br/>Main test orchestrator"]
    TestOptions["TestOptions dataclass<br/>Configuration"]
    TestCase["TestCase dataclass<br/>Individual test"]
    
    E2ECreate["create_e2e_tests()<br/>Line 131-151"]
    ProjectCreate["create_project_tests()<br/>Line 207-259"]
    
    RunTest["run_test()<br/>Line 262-269"]
    DecompileCompare["decompile_and_compare()<br/>Line 67-112"]
    DecompileCapture["decompile_and_capture_output()<br/>Line 115-128"]
    
    UnitTests["unittest.defaultTestLoader<br/>Line 345"]
    
    RunTests --> TestOptions
    RunTests --> E2ECreate
    RunTests --> ProjectCreate
    RunTests --> UnitTests
    
    E2ECreate --> TestCase
    ProjectCreate --> TestCase
    
    TestCase --> RunTest
    RunTest --> DecompileCompare
    DecompileCompare --> DecompileCapture
    
    DecompileCapture --> M2CMain["m2c.main.run()"]
```

**Test Infrastructure Components**: Maps key functions and classes in the testing system with their line numbers.

Sources: [run_tests.py:1-507]()

### Test Types

m2c uses three categories of tests:

| Test Type | Location | Purpose | Count Method |
|-----------|----------|---------|--------------|
| End-to-End | `tests/end_to_end/` | Assembly → C comparison | `create_e2e_tests()` |
| Project | `tests/project/` | Real decompilation projects | `create_project_tests()` |
| Unit | `tests/unit/` | Python unittest suite | `unittest.defaultTestLoader.discover()` |

### Test Execution

The `run()` function [run_tests.py:272-365]() orchestrates all test execution:

```python
def run(
    project_dirs: List[Tuple[Path, bool]],
    test_options: TestOptions,
) -> int:
```

Key features:
- **Parallel execution**: Uses `multiprocessing.Pool` when `--parallel` is specified [run_tests.py:319-325]()
- **Test filtering**: Supports regex filtering via `--filter` [run_tests.py:312-313]()
- **Coverage tracking**: Integrates with `coverage.py` [run_tests.py:266-267]()

### Test Case Structure

Each test case is defined by the `TestCase` dataclass [run_tests.py:35-41]():

```python
@dataclass(frozen=True, order=True)
class TestCase:
    name: str
    asm_file: Path
    output_file: Path
    flags_path: Optional[Path] = None
    flags: List[str] = field(default_factory=list)
```

End-to-end tests follow a naming convention:
- Assembly input: `{name}.s`
- Expected output: `{name}-out.c`
- Optional flags: `{name}-flags.txt`

Sources: [run_tests.py:35-41](), [run_tests.py:131-151]()

## Continuous Integration

### GitHub Actions Workflow

```mermaid
flowchart LR
    Trigger["Push/PR Trigger"]
    Checkout["actions/checkout@v2"]
    Poetry["Install Poetry<br/>pipx install poetry"]
    Python["Setup Python 3.8<br/>with Poetry cache"]
    Install["poetry install --with=dev"]
    
    Tests["poetry run ./run_tests.py"]
    TypeCheck["poetry run mypy"]
    FormatCheck["poetry run black --check ."]
    
    Trigger --> Checkout
    Checkout --> Poetry
    Poetry --> Python
    Python --> Install
    Install --> Tests
    Install --> TypeCheck
    Install --> FormatCheck
```

**CI Pipeline**: GitHub Actions workflow that runs on every push to master and on all pull requests.

The workflow is defined in `.github/workflows/python-app.yml` and executes three critical checks:

1. **Test execution** [.github/workflows/python-app.yml:25-27](): Runs the complete test suite via `run_tests.py`
2. **Type checking** [.github/workflows/python-app.yml:28-30](): Validates type hints with mypy
3. **Format checking** [.github/workflows/python-app.yml:31-33](): Ensures code follows Black formatting

All three checks must pass for a build to succeed.

Sources: [.github/workflows/python-app.yml:1-34]()

## Code Quality Tools

### Type Checking with mypy

m2c uses mypy for static type analysis. Configuration is minimal, relying on mypy's defaults. Run type checking locally:

```bash
poetry run mypy
```

The codebase includes type hints throughout, particularly in:
- Data structures (e.g., `TestCase`, `TestOptions`)
- Function signatures in core modules
- Architecture interfaces

Sources: [pyproject.toml:24](), [.github/workflows/python-app.yml:28-30]()

### Code Formatting with Black

Black enforces consistent code style. The configuration excludes the vendored pycparser directory:

```toml
[tool.black]
force-exclude = "/m2c_pycparser/"
```

Format code locally:

```bash
poetry run black .
```

Check formatting without modifying files:

```bash
poetry run black --check .
```

Sources: [pyproject.toml:28-29](), [.github/workflows/python-app.yml:31-33]()

### Code Coverage

The test runner integrates coverage measurement via the `coverage` library [run_tests.py:12]():

```bash
./run_tests.py --coverage --coverage-html htmlcov/
```

This generates an HTML coverage report showing:
- Line coverage percentages
- Branch coverage
- Context-aware coverage (which tests exercise which code)

The coverage configuration [run_tests.py:476]():
- Includes only `src/*` files
- Enables branch coverage tracking
- Optionally emits `.coverage` data file for CI integration

Sources: [run_tests.py:446-501](), [pyproject.toml:25]()

## Running Tests Locally

### Basic Test Execution

Run all tests:

```bash
./run_tests.py
```

Run tests in parallel (4 processes):

```bash
./run_tests.py -j 4
```

Run specific tests matching a pattern:

```bash
./run_tests.py --filter "mips.*div"
```

### Test Options

The `TestOptions` dataclass [run_tests.py:24-32]() configures test execution:

| Option | Flag | Purpose |
|--------|------|---------|
| `should_overwrite` | `--overwrite` | Update expected output files |
| `diff_context` | `--diff-context N` | Lines of diff context (default 3) |
| `filter_re` | `--filter REGEX` | Run tests matching regex |
| `fraction` | `-K N` | Run every Nth test |
| `parallel` | `-j N` | Parallel execution with N processes |
| `extra_flags` | After `--` | Additional flags passed to m2c |

### Updating Test Expectations

When intentionally changing decompiler output, update test expectations:

```bash
./run_tests.py --overwrite
```

This runs all tests and writes their current output to the `-out.c` files, allowing you to review changes via git diff.

Sources: [run_tests.py:24-32](), [run_tests.py:368-445]()

## Project Testing

### Integrating Real Decompilation Projects

m2c supports testing against real decompilation projects. The test runner automatically detects project types and applies appropriate settings.

```mermaid
graph TB
    ProjectDir["Project Directory"]
    
    DetectOOT["Detect 'oot' in path"]
    DetectMM["Detect 'mm' in path"]
    DetectPM["Detect 'papermario' in path"]
    Default["Default/doldecomp"]
    
    OOTFind["find_tests_oot()<br/>Line 160-175"]
    MMFind["find_tests_mm()<br/>Line 178-189"]
    SplatFind["find_tests_splat()<br/>Line 192-204"]
    BasicFind["find_tests_basic()<br/>Line 154-157"]
    
    OOTFlags["Target: mips-ido-c<br/>--stack-structs<br/>--unk-underscore"]
    MMFlags["Target: mips-ido-c<br/>--stack-structs<br/>--unk-underscore"]
    PMFlags["Target: mips-gcc-c<br/>--stack-structs<br/>--unk-underscore<br/>--pointer-style=left"]
    DefaultFlags["--incbin-dir<br/>--stack-structs<br/>--unk-underscore"]
    
    ProjectDir --> DetectOOT
    ProjectDir --> DetectMM
    ProjectDir --> DetectPM
    ProjectDir --> Default
    
    DetectOOT --> OOTFind
    DetectMM --> MMFind
    DetectPM --> SplatFind
    Default --> BasicFind
    
    OOTFind --> OOTFlags
    MMFind --> MMFlags
    SplatFind --> PMFlags
    BasicFind --> DefaultFlags
```

**Project Type Detection**: The test runner automatically configures flags based on project structure.

### Project-Specific File Discovery

Different projects organize assembly files differently:

- **OOT** (`find_tests_oot()`): Looks for `.s` files and associated `.rodata.s`/`.rodata2.s` files [run_tests.py:160-175]()
- **MM** (`find_tests_mm()`): Finds `.text.s` files and corresponding data files [run_tests.py:178-189]()
- **Paper Mario** (`find_tests_splat()`): Searches `nonmatchings/` and links data files [run_tests.py:192-204]()
- **Basic** (`find_tests_basic()`): Simple recursive `.s` file search [run_tests.py:154-157]()

Run project tests:

```bash
./run_tests.py --project /path/to/oot
./run_tests.py --project-with-context /path/to/mm  # Uses ctx.c
```

Sources: [run_tests.py:154-259]()

## Key Development Files

### Repository Structure

| Path | Purpose |
|------|---------|
| `m2c/` | Core decompiler source code |
| `m2c_pycparser/` | Vendored pycparser library |
| `tests/end_to_end/` | End-to-end test cases |
| `tests/unit/` | Python unit tests |
| `tests/project/` | Generated project test outputs |
| `run_tests.py` | Test orchestration script |
| `pyproject.toml` | Poetry project configuration |
| `.github/workflows/` | CI/CD configuration |
| `poetry.lock` | Locked dependency versions |

### Package Configuration

The `pyproject.toml` defines two packages [pyproject.toml:13]():

```toml
packages = [{include = "m2c"}, {include = "m2c_pycparser"}]
```

- `m2c`: Main decompiler package
- `m2c_pycparser`: Modified pycparser for C parsing

Sources: [pyproject.toml:1-34]()

## Making Code Changes

### Development Cycle

1. **Make changes**: Edit source files in `m2c/`
2. **Run tests**: `./run_tests.py -j 4`
3. **Type check**: `poetry run mypy`
4. **Format**: `poetry run black .`
5. **Commit**: Git hooks run pre-commit checks
6. **Push**: CI validates changes

### Pre-commit Hooks

The repository can be configured with pre-commit hooks [pyproject.toml:23]():

```bash
poetry run pre-commit install
```

This automatically runs checks before each commit, preventing commits that would fail CI.

Sources: [pyproject.toml:23]()

## Debugging Test Failures

### Viewing Test Differences

When tests fail, `decompile_and_compare()` [run_tests.py:67-112]() generates unified diffs:

```python
difflib.unified_diff(
    original_contents.splitlines(),
    final_contents.splitlines(),
    n=test_options.diff_context,
)
```

Adjust diff context for more/less detail:

```bash
./run_tests.py --diff-context 10
```

### Debugging Individual Tests

Run a single test with verbose output:

```bash
./run_tests.py --filter "^e2e:control_flow/switch.s$" --debug
```

The `--debug` flag enables detailed logging [run_tests.py:44-48]():

```python
logging.basicConfig(
    format="[%(levelname)s] %(message)s",
    level=logging.DEBUG if debug else logging.INFO,
)
```

### Test Crashes

When m2c crashes during a test, the output file contains:

```
CRASHED

[traceback output]
```

The constant `CRASH_STRING` [run_tests.py:19]() marks crashed tests, and `decompile_and_capture_output()` [run_tests.py:115-128]() captures both stdout and error information.

Sources: [run_tests.py:19](), [run_tests.py:115-128]()

## Dependency Management

### Adding Dependencies

Add runtime dependencies:

```bash
poetry add package-name
```

Add development dependencies:

```bash
poetry add --group dev package-name
```

### Current Dependencies

**Runtime** [pyproject.toml:18-20]():
- `python` (^3.8)
- `graphviz` (^0.20.1)

**Development** [pyproject.toml:22-26]():
- `pre-commit` (^2.20.0)
- `mypy` (^1.8.0)
- `coverage` (^7.2.7)
- `black` (24.4.2)

The `poetry.lock` file [poetry.lock:1-478]() pins exact versions for reproducible builds.

Sources: [pyproject.toml:18-26](), [poetry.lock:1-478]()

## Understanding the Module System

For detailed information about the codebase organization and module responsibilities, see [Code Structure](#7.1).

For step-by-step instructions on extending m2c with new architecture support, see [Adding Architecture Support](#7.2).

For contribution guidelines including code style and testing requirements, see [Contributing Guidelines](#7.3).

---

