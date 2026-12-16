<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [spacy_transformers/layers/hf_shim.py](spacy_transformers/layers/hf_shim.py)
- [spacy_transformers/layers/hf_wrapper.py](spacy_transformers/layers/hf_wrapper.py)
- [spacy_transformers/tests/test_model_sequence_classification.py](spacy_transformers/tests/test_model_sequence_classification.py)

</details>



This page covers the contributor workflow for the `spacy-transformers` package: setting up a development environment, building the Cython extension from source, running the test suite locally, using type checking, and understanding the CI pipeline.

For details on what the build system compiles and why, see the [Build System](#7.1) page. For the test suite's contents and CI matrix specifics, see [Testing and CI](#7.2).

---

## Development Environment Setup

### Prerequisites

| Requirement | Version Constraint | Notes |
|---|---|---|
| Python | 3.10 – 3.12 (CI tested) | 3.7+ required for mypy |
| Cython | `>=0.25` | Required for building from source |
| spaCy | `>=3.5.0,<4.1.0` | Runtime dependency |
| transformers | `>=3.4.0,<4.53.3` | Must include sentencepiece extra |
| torch | `>=1.8.0` | CPU build is sufficient for tests |
| numpy | `>=1.15.0` | Also used by build step |

Sources: [requirements.txt:1-14]()

---

### Installing from Source

The package contains a compiled Cython extension (`spacy_transformers/align.pyx`) that must be compiled before the package can be imported from a source checkout.

```
# 1. Install build and dev dependencies
python -m pip install -U build pip setuptools wheel
python -m pip install -r requirements.txt --force-reinstall

# 2. Build the sdist (compiles Cython)
python -m build --sdist

# 3. Install the built sdist
pip install dist/<generated-sdist>.tar.gz
```

Alternatively, to install directly in editable/development mode, invoke `setup.py` so that Cython compilation runs in place:

```
python setup.py build_ext --inplace
pip install -e .
```

The extension is declared in `setup.py` as the `spacy_transformers.align` module, compiled from `spacy_transformers/align.pyx` using C++ mode.

Sources: [setup.py:46-64](), [.github/workflows/tests.yml:50-83]()

---

## Build System Overview

The diagram below maps the source files to the Cython compilation pipeline defined in `setup.py`.

**Cython Build Pipeline**

```mermaid
flowchart TD
    A["align.pyx\n(spacy_transformers/)"] --> B["cythonize()\nwith COMPILER_DIRECTIVES"]
    B --> C["Extension: spacy_transformers.align\n(C++ language, numpy include)"]
    C --> D["build_ext_subclass.build_extensions()"]
    D -->|"applies COMPILE_OPTIONS\n(per compiler type)"| E["Compiled .so / .pyd\nshared library"]
    E --> F["Imported as\nspacy_transformers.align"]
```

Sources: [setup.py:12-64]()

**Compiler option dispatch** in `build_ext_options.build_options` selects flags based on `self.compiler.compiler_type`:

| Compiler Type | Extra Compile Args | Extra Link Args |
|---|---|---|
| `msvc` | `/Ox /EHsc` | `-std=c++11` |
| `mingw32` | `-O2 -Wno-strict-prototypes -Wno-unused-function` | `-std=c++11` |
| other (gcc/clang) | `-O2 -Wno-strict-prototypes -Wno-unused-function` | _(none)_ |

Cython compiler directives applied unconditionally:

| Directive | Value | Effect |
|---|---|---|
| `language_level` | `-3` | Python 3 semantics |
| `embedsignature` | `True` | Preserves function signatures in docstrings |
| `annotation_typing` | `False` | Skips annotation-based type checks in Cython |

Sources: [setup.py:12-22](), [setup.py:27-56]()

---

## Running Type Checks

`mypy` is used for static type checking of the `spacy_transformers` package.

```
python -m mypy spacy_transformers
```

The `mypy` step only runs on Python 3.7+ and is skipped on `aarch64` machines. This restriction is specified in `requirements.txt`:

```
mypy>=1.0.0,<1.6.0; platform_machine!='aarch64' and python_version >= "3.7"
```

Type stubs for `contextvars` and `dataclasses` are included for Python < 3.7:

```
types-contextvars>=0.1.2; python_version < "3.7"
types-dataclasses>=0.1.3; python_version < "3.7"
```

Sources: [requirements.txt:12-14](), [.github/workflows/tests.yml:57-61]()

---

## Running Tests Locally

After installing the package and dev requirements:

```
python -m pytest --pyargs spacy_transformers --cov=spacy_transformers
```

`--pyargs` causes pytest to locate the installed package rather than the source directory. This matches the CI behavior, which deletes the source tree before running tests to verify the installed package is self-contained.

Sources: [.github/workflows/tests.yml:85-92]()

---

## CI Pipeline

The CI workflow is defined in [.github/workflows/tests.yml:1-105](). It triggers on `push` and `pull_request` events, ignoring changes to Markdown files.

**Environment variable** `RUN_MYPY` controls whether the mypy step executes (defaults to `"true"`).

**Test Matrix**

The matrix runs across multiple OS and Python version combinations:

| OS | Python Version |
|---|---|
| ubuntu-latest | 3.12 |
| windows-latest | 3.11 |
| windows-latest | 3.12 |
| macos-latest | 3.12 |
| macos-13 | 3.10 |
| macos-13 | 3.12 |

Sources: [.github/workflows/tests.yml:22-36]()

**CI Step Flow**

```mermaid
flowchart TD
    A["Checkout repo"] --> B["Setup Python (matrix version)"]
    B --> C["Install requirements.txt\n+ build/setuptools/wheel"]
    C --> D["python -m build --sdist\n(compiles Cython extension)"]
    D --> E["Run mypy spacy_transformers\n(skipped on aarch64 or py3.6)"]
    E --> F["Delete source directory\n(rm -rf spacy_transformers)"]
    F --> G["Uninstall all packages\n(except pywin32 and torch)"]
    G --> H["Install torch CPU\n(download.pytorch.org/whl/cpu)"]
    H --> I["Install from sdist\n(dist/*.tar.gz)"]
    I --> J["Reinstall requirements.txt\n+ pin numpy<2"]
    J --> K["pytest --pyargs spacy_transformers\n--cov=spacy_transformers"]
    K --> L{{"python_version == '3.9'?"}}
    L -->|Yes| M["Test backwards compat:\nen_core_web_trf-3.1.0\nen_core_web_trf-3.4.0"]
    L -->|No| N["Done"]
    M --> N
```

Sources: [.github/workflows/tests.yml:39-104]()

### Backwards Compatibility Tests

On Python 3.9, the CI also installs and loads two historical spaCy transformer model releases to verify that serialized models from older versions remain loadable:

| Model | spacy-transformers version | spaCy model release |
|---|---|---|
| `en_core_web_trf-3.1.0` | v1.0 era | 3.1.0 |
| `en_core_web_trf-3.4.0` | v1.1 era | 3.4.0 |

Each test loads the model with `spacy.load()` and runs a single forward pass to confirm no deserialization errors occur.

Sources: [.github/workflows/tests.yml:94-104]()

---

## Dependency Map

The diagram below shows the relationship between the package's runtime and development dependencies, mapped to the code modules that depend on them.

**Module-to-Dependency Relationships**

```mermaid
flowchart LR
    subgraph "Runtime"
        spaCy["spacy\n>=3.5.0,<4.1.0"]
        transformers["transformers[sentencepiece]\n>=3.4.0,<4.53.3"]
        torch["torch\n>=1.8.0"]
        numpy["numpy\n>=1.15.0"]
        srsly["srsly\n>=2.4.0,<3.0.0"]
        alignments["spacy-alignments\n>=0.7.2,<1.0.0"]
    end

    subgraph "Dev / Build"
        cython["cython>=0.25"]
        pytest_["pytest>=5.2.0"]
        pytest_cov["pytest-cov"]
        mypy_["mypy>=1.0.0,<1.6.0"]
    end

    hf_shim["hf_shim.py\nHFShim"] --> torch
    hf_shim --> transformers
    hf_shim --> srsly
    hf_wrapper["hf_wrapper.py\nHFWrapper"] --> transformers
    align_pyx["align.pyx\n(spacy_transformers.align)"] --> cython
    align_pyx --> numpy
    tests["spacy_transformers/tests/"] --> pytest_
    tests --> pytest_cov
```

Sources: [requirements.txt:1-14](), [setup.py:1-7](), [spacy_transformers/layers/hf_shim.py:1-15](), [spacy_transformers/layers/hf_wrapper.py:1-10]()

---

