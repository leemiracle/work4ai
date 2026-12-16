<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 11 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/testing/json.py](cirq-core/cirq/testing/json.py)
- [dev_tools/conf/apt-list-dev-tools.txt](dev_tools/conf/apt-list-dev-tools.txt)
- [dev_tools/docs/build_api_docs.py](dev_tools/docs/build_api_docs.py)
- [dev_tools/requirements/deps/tensorflow-docs.txt](dev_tools/requirements/deps/tensorflow-docs.txt)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/_template.ipynb](docs/_template.ipynb)
- [docs/build/_index.yaml](docs/build/_index.yaml)
- [docs/build/ecosystem.md](docs/build/ecosystem.md)
- [docs/build/interop.ipynb](docs/build/interop.ipynb)
- [docs/build/pauli_observables.ipynb](docs/build/pauli_observables.ipynb)
- [docs/citation.md](docs/citation.md)
- [docs/dev/development.md](docs/dev/development.md)
- [docs/dev/gates.md](docs/dev/gates.md)
- [docs/dev/modules.md](docs/dev/modules.md)
- [docs/dev/notebooks.md](docs/dev/notebooks.md)
- [docs/dev/plotting.md](docs/dev/plotting.md)
- [docs/dev/rfc_process.md](docs/dev/rfc_process.md)
- [docs/dev/serialization.md](docs/dev/serialization.md)
- [docs/dev/style.md](docs/dev/style.md)
- [docs/dev/support.md](docs/dev/support.md)
- [docs/dev/triage.md](docs/dev/triage.md)
- [docs/dev/versions.md](docs/dev/versions.md)
- [docs/experiments/_index.yaml](docs/experiments/_index.yaml)
- [docs/experiments/variational_algorithm.ipynb](docs/experiments/variational_algorithm.ipynb)
- [docs/google/access.md](docs/google/access.md)
- [docs/google/calibration.md](docs/google/calibration.md)
- [docs/google/devices.md](docs/google/devices.md)
- [docs/google/engine.md](docs/google/engine.md)
- [docs/google/internal_gates.ipynb](docs/google/internal_gates.ipynb)
- [docs/google/specification.md](docs/google/specification.md)
- [docs/hardware/_index.yaml](docs/hardware/_index.yaml)
- [docs/hardware/aqt/getting_started.ipynb](docs/hardware/aqt/getting_started.ipynb)
- [docs/images/notebook_header.png](docs/images/notebook_header.png)
- [docs/noise/_index.yaml](docs/noise/_index.yaml)
- [docs/noise/qcvv/parallel_xeb.ipynb](docs/noise/qcvv/parallel_xeb.ipynb)
- [docs/noise/qcvv/xeb_theory.ipynb](docs/noise/qcvv/xeb_theory.ipynb)
- [docs/simulate/_index.yaml](docs/simulate/_index.yaml)
- [docs/start/install.md](docs/start/install.md)
- [docs/transform/_index.yaml](docs/transform/_index.yaml)

</details>



This page describes how Cirq's documentation is structured, maintained, and deployed. It outlines the organization of documentation files, the standards for writing and formatting documentation, the automated generation of API references, and the processes for testing and publishing documentation.

## Overview of Cirq's Documentation

Cirq provides comprehensive documentation through multiple channels:

1.  **API Reference Documentation**: Generated from docstrings in the code using `tensorflow-docs` [dev_tools/docs/build_api_docs.py:33-40]().
2.  **Tutorials and Guides**: Markdown and Jupyter Notebook files explaining concepts with examples.
3.  **Notebooks**: Interactive examples of Cirq features, often hosted as Colabs [docs/build/interop.ipynb:54-55]().
4.  **Landing Pages**: Overview pages for main documentation sections defined by `_index.yaml` files.

The documentation is hosted on the Google Quantum site and is designed for a technical audience ranging from quantum algorithm researchers to hardware engineers.

Sources: [docs/_book.yaml:16-283](), [dev_tools/docs/build_api_docs.py:15-24](), [docs/dev/development.md:271-312]()

## Documentation Structure and Organization

### Documentation File Organization

```mermaid
graph TD
    subgraph "Natural Language Space (Documentation Root)"
        docRoot["docs/"]
        
        docRoot --> book["_book.yaml (Navigation)"]
        docRoot --> startDir["start/ (Getting Started)"]
        docRoot --> buildDir["build/ (Construction)"]
        docRoot --> simDir["simulate/ (Simulation)"]
        docRoot --> transDir["transform/ (Transformers)"]
        docRoot --> hwDir["hardware/ (Hardware)"]
        docRoot --> noiseDir["noise/ (Noise Models)"]
        docRoot --> expDir["experiments/ (Experiments)"]
        docRoot --> devDir["dev/ (Contributor Guides)"]
        docRoot --> googleDir["google/ (Google Service)"]
    end

    subgraph "Code Entity Space (Maintainance Tools)"
        buildScript["dev_tools/docs/build_api_docs.py"]
        protoGen["dev_tools/build-protos.sh"]
        jsonTest["cirq-core/cirq/testing/json.py"]
    end

    book -.-> |"Defines Menu for"| quantumSite["Google Quantum AI Site"]
    buildScript --> |"Generates"| apiDocs["docs/api_docs/"]
```

The documentation is organized hierarchically. Each directory contains Markdown files for specific topics, and YAML files define landing pages for each section.

Sources: [docs/_book.yaml:16-283](), [dev_tools/docs/build_api_docs.py:43-53](), [docs/dev/development.md:158-161]()

### Navigation Structure

Cirq's documentation uses a hierarchical navigation structure defined in `_book.yaml` [docs/_book.yaml:16-18](), which organizes content for the "devsite" platform:

| Section | Purpose |
|---------|---------|
| **Start** | Installation, "Hello Qubit", and basics [docs/_book.yaml:28-40]() |
| **Build** | Qubits, Gates, and Circuit construction [docs/_book.yaml:46-73]() |
| **Simulate** | Exact/Noisy simulation and Quantum Virtual Machine [docs/_book.yaml:75-98]() |
| **Transform** | Circuit Transformers and Routing [docs/_book.yaml:100-109]() |
| **Hardware** | AQT, IonQ, Pasqal, and Google hardware integrations [docs/_book.yaml:111-160]() |
| **Noise** | XEB theory, characterization, and heatmaps [docs/_book.yaml:162-179]() |
| **Experiments** | Shor's, VQE, and textbook algorithm workshops [docs/_book.yaml:181-198]() |
| **Contribute** | Style guides, RFC process, and development setup [docs/_book.yaml:200-243]() |
| **Reference** | Generated Python API reference for all modules [docs/_book.yaml:245-281]() |

Sources: [docs/_book.yaml:20-283]()

## Documentation Content Standards

### Docstring and Type Annotation Format

Cirq uses Google-style docstrings with Markdown and LaTeX support. For technical precision, type annotations are strictly enforced.

```mermaid
graph TD
    subgraph "Docstring Structure (Code Entity Space)"
        docstring["Google-style Docstring"]
        
        docstring --> summary["One-line summary"]
        docstring --> typeCheck["TYPE_CHECKING guarded imports"]
        docstring --> latex["LaTeX equations ($$)"]
        docstring --> args["Args: Param descriptions"]
        docstring --> returns["Returns: Type & behavior"]
    end

    subgraph "Implementation (cirq-core)"
        typeChecking["typing.TYPE_CHECKING"]
        futureAnn["from __future__ import annotations"]
    end

    typeCheck --> typeChecking
    docstring --> futureAnn
```

To avoid circular dependencies while maintaining rich documentation, `cirq-core` uses `from __future__ import annotations` and guards top-level `cirq` imports inside `if TYPE_CHECKING:` blocks [docs/dev/style.md:87-99]().

Sources: [docs/dev/style.md:73-106](), [docs/dev/development.md:271-312]()

## Documentation Testing and Generation

### Reference Documentation Generation
The `dev_tools/docs/build_api_docs.py` script automates the creation of external API documentation. It uses `tensorflow_docs.api_generator` to process the following modules:
*   `cirq` (core) [dev_tools/docs/build_api_docs.py:92-129]()
*   `cirq_google` [dev_tools/docs/build_api_docs.py:202-214]()
*   `cirq_aqt`, `cirq_ionq`, `cirq_pasqal`, `cirq_web` [dev_tools/docs/build_api_docs.py:86-89]()

The generator filters unwanted inherited methods (e.g., from `networkx.DiGraph` for `CircuitDag`) to reduce noise in the reference docs [dev_tools/docs/build_api_docs.py:58-72]().

### Automated Testing
Documentation quality is enforced via CI:
*   **Doctest**: Runs `pytest` on code snippets within docstrings [docs/dev/development.md:166-169]().
*   **Notebook Testing**: Validates that Jupyter notebooks in `docs/` execute without error using `papermill` or specialized notebook testers [docs/dev/development.md:200-203]().
*   **Format Checks**: `ruff` and `pylint` ensure docstrings adhere to style guidelines [docs/dev/development.md:191-195]().

Sources: [dev_tools/docs/build_api_docs.py:15-133](), [docs/dev/development.md:162-204]()

## Sub-Topic Details

### Developer Guide
Provides granular details on the RFC process for major features [docs/dev/rfc_process.md:1-9]() and coding standards like timezone-aware datetimes [docs/dev/style.md:123-145]().
For details, see [Developer Guide](#11.1).

### Tutorials and Experiment Notebooks
Describes the collection of interactive content, ranging from `basics.ipynb` to complex algorithm implementations like Shor's algorithm [docs/_book.yaml:188-189]().
For details, see [Tutorials and Experiment Notebooks](#11.2).

## JSON Serialization Documentation
Cirq maintains strict documentation and testing for JSON serialization. Every public class must have a corresponding `.json` and `.repr` file in the package's `json_test_data` directory to ensure backwards compatibility [docs/dev/serialization.md:82-116]().
*   `_json_dict_`: Method defining the serialization schema [docs/dev/serialization.md:59-60]().
*   `_from_json_dict_`: Method defining the deserialization logic [docs/dev/serialization.md:78-79]().

Sources: [docs/dev/serialization.md:1-166](), [cirq-core/cirq/testing/json.py:1-50]()

---

