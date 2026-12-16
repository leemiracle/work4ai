<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 9 Module Structure · fetched 2026-11-19 -->

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [MANIFEST.in](MANIFEST.in)
- [cirq-aqt/cirq_aqt/_version.py](cirq-aqt/cirq_aqt/_version.py)
- [cirq-aqt/cirq_aqt/_version_test.py](cirq-aqt/cirq_aqt/_version_test.py)
- [cirq-aqt/setup.py](cirq-aqt/setup.py)
- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/_compat.py](cirq-core/cirq/_compat.py)
- [cirq-core/cirq/_compat_test.py](cirq-core/cirq/_compat_test.py)
- [cirq-core/cirq/_version.py](cirq-core/cirq/_version.py)
- [cirq-core/cirq/_version_test.py](cirq-core/cirq/_version_test.py)
- [cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py](cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py)
- [cirq-core/cirq/contrib/json.py](cirq-core/cirq/contrib/json.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/json_serialization.py](cirq-core/cirq/protocols/json_serialization.py)
- [cirq-core/cirq/protocols/json_serialization_test.py](cirq-core/cirq/protocols/json_serialization_test.py)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/testing/_compat_test_data/__init__.py](cirq-core/cirq/testing/_compat_test_data/__init__.py)
- [cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py](cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/setup.py](cirq-core/setup.py)
- [cirq-google/cirq_google/_version.py](cirq-google/cirq_google/_version.py)
- [cirq-google/cirq_google/_version_test.py](cirq-google/cirq_google/_version_test.py)
- [cirq-google/cirq_google/api/v1/__init__.py](cirq-google/cirq_google/api/v1/__init__.py)
- [cirq-google/setup.py](cirq-google/setup.py)
- [cirq-ionq/cirq_ionq/_version.py](cirq-ionq/cirq_ionq/_version.py)
- [cirq-ionq/cirq_ionq/_version_test.py](cirq-ionq/cirq_ionq/_version_test.py)
- [cirq-ionq/setup.py](cirq-ionq/setup.py)
- [cirq-pasqal/cirq_pasqal/_version.py](cirq-pasqal/cirq_pasqal/_version.py)
- [cirq-pasqal/cirq_pasqal/_version_test.py](cirq-pasqal/cirq_pasqal/_version_test.py)
- [cirq-pasqal/setup.py](cirq-pasqal/setup.py)
- [cirq-web/cirq_web/_version.py](cirq-web/cirq_web/_version.py)
- [cirq-web/cirq_web/_version_test.py](cirq-web/cirq_web/_version_test.py)
- [cirq-web/setup.py](cirq-web/setup.py)
- [dev_tools/cloned_env_test.py](dev_tools/cloned_env_test.py)
- [dev_tools/codeowners_test.py](dev_tools/codeowners_test.py)
- [dev_tools/conf/pip-install-minimal-for-pytest-changed-files.sh](dev_tools/conf/pip-install-minimal-for-pytest-changed-files.sh)
- [dev_tools/modules.py](dev_tools/modules.py)
- [dev_tools/modules_test.py](dev_tools/modules_test.py)
- [dev_tools/modules_test_data/mod1/setup.py](dev_tools/modules_test_data/mod1/setup.py)
- [dev_tools/requirements/deps/packaging.txt](dev_tools/requirements/deps/packaging.txt)
- [dev_tools/requirements/deps/pytest.txt](dev_tools/requirements/deps/pytest.txt)
- [dev_tools/version_test.py](dev_tools/version_test.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page explains the organization of Cirq into multiple Python modules, including the core functionality in `cirq-core` and various extension modules for hardware-specific integrations. Understanding this modular structure is essential for developers who want to contribute to Cirq or build extensions on top of it.

## Modular Architecture Overview

Cirq uses a modular architecture that separates functionality into distinct packages. The main `cirq` package is a metapackage that installs all component modules by listing them in its requirements [setup.py:41-42]().

Title: Cirq Module Dependency Graph
```mermaid
graph TD
    subgraph "Main Package"
        Cirq["cirq\n(metapackage)"]
    end
    
    subgraph "Core System"
        Core["cirq-core\n(fundamental abstractions)"]
    end
    
    subgraph "Hardware Platforms"
        Google["cirq-google\n(Google Quantum hardware)"]
        Ionq["cirq-ionq\n(IonQ hardware)"]
        Aqt["cirq-aqt\n(Alpine Quantum Tech)"]
        Pasqal["cirq-pasqal\n(Pasqal hardware)"]
    end
    
    subgraph "Utilities"
        Web["cirq-web\n(visualization tools)"]
    end
    
    Cirq --> Core
    Cirq --> Google
    Cirq --> Ionq
    Cirq --> Aqt
    Cirq --> Pasqal
    Cirq --> Web
    
    Google --> Core
    Ionq --> Core
    Aqt --> Core
    Pasqal --> Core
    Web --> Core
```

This architecture allows users to install only the modules they need. For example, a user might install `cirq-core` and `cirq-google` to work exclusively with Google's hardware [setup.py:31-42]().

Sources:
- [setup.py:31-42]()
- [cirq-core/cirq/__init__.py:19-60]()
- [.github/CODEOWNERS:15-30]()

## Version Management

All Cirq modules share a synchronized version number, which is centrally defined in `cirq-core/cirq/_version.py` [setup.py:27-28](). The top-level `setup.py` and each sub-module's setup script reference this single source of truth to ensure consistency across the ecosystem.

Title: Version Propagation
```mermaid
graph TD
    VersionFile["cirq-core/cirq/_version.py\n(__version__)"]
    
    MainSetup["setup.py"] -- "runpy.run_path" --> VersionFile
    CoreInit["cirq-core/cirq/__init__.py"] -- "from _version import" --> VersionFile
    
    MainSetup --> MetaPkg["cirq metapackage"]
    CoreInit --> Runtime["cirq.__version__"]
```

Sources:
- [setup.py:27-29]()
- [cirq-core/cirq/_version.py:1-20]()
- [cirq-core/cirq/__init__.py:63-63]()

## cirq-core Module Structure

The `cirq-core` module is the foundation of Cirq. Its internal organization is strictly managed via `cirq-core/cirq/__init__.py` to enforce a specific dependency order at import time [cirq-core/cirq/__init__.py:23-26]().

### Core Sub-modules

| Module | Purpose | File Reference |
|--------|---------|----------------|
| `protocols` | Type interfaces and structural typing | [cirq-core/cirq/protocols/__init__.py]() |
| `ops` | Gates, Operations, and Qubits | [cirq-core/cirq/ops/__init__.py]() |
| `linalg` | Linear algebra utilities for quantum states | [cirq-core/cirq/linalg/__init__.py]() |
| `circuits` | Circuit and Moment representations | [cirq-core/cirq/circuits/__init__.py]() |
| `transformers` | Circuit optimization and compilation | [cirq-core/cirq/transformers/__init__.py]() |
| `sim` | Quantum simulators (StateVector, DensityMatrix) | [cirq-core/cirq/sim/__init__.py]() |

The import order in `cirq-core/cirq/__init__.py` is:
1. Low-level (`_version`, `_doc`) [cirq-core/cirq/__init__.py:27-31]()
2. Core Abstractions (`protocols`, `value`, `linalg`, `qis`, `ops`, `devices`, `study`) [cirq-core/cirq/__init__.py:33-43]()
3. Higher-level (`circuits`, `work`, `sim`, `vis`, `experiments`) [cirq-core/cirq/__init__.py:44-59]()

Sources:
- [cirq-core/cirq/__init__.py:19-61]()
- [cirq-core/cirq/ops/__init__.py:1-214]()
- [cirq-core/cirq/transformers/__init__.py:1-156]()

## JSON Serialization System

Cirq implements a registry-based JSON serialization system. Objects that support serialization implement the `SupportsJSON` protocol via a `_json_dict_` method [cirq-core/cirq/protocols/json_serialization.py:101-114]().

### Resolver Registry
To deserialize objects, Cirq uses a list of `JsonResolver` functions in `DEFAULT_RESOLVERS` [cirq-core/cirq/protocols/json_serialization.py:59-76](). These resolvers map a string `cirq_type` back to a Python class or factory [cirq-core/cirq/protocols/json_serialization.py:37-40]().

The `cirq-core` resolver is populated in `cirq-core/cirq/json_resolver_cache.py` [cirq-core/cirq/json_resolver_cache.py:44-294]().

Title: JSON Serialization Flow
```mermaid
graph LR
    Obj["Python Object\n(e.g. LineQubit)"] -- "_json_dict_" --> JSON["JSON String\n{'cirq_type': 'LineQubit', ...}"]
    JSON -- "read_json" --> Resolver["DEFAULT_RESOLVERS"]
    Resolver -- "Lookup" --> Cache["_class_resolver_dictionary"]
    Cache -- "Factory" --> NewObj["New Python Object"]
```

Sources:
- [cirq-core/cirq/protocols/json_serialization.py:37-114]()
- [cirq-core/cirq/json_resolver_cache.py:44-104]()
- [cirq-core/cirq/protocols/json_test_data/spec.py:23-28]()

## Transformers and Analytical Decompositions

The `transformers` module handles the logic for modifying circuits. It is organized into functional categories:
*   **Analytical Decompositions**: Mathematical rules for breaking down gates (e.g., `two_qubit_matrix_to_cz_operations`) [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:17-42]().
*   **Target Gatesets**: Definitions of hardware-native operations like `CZTargetGateset` [cirq-core/cirq/transformers/target_gatesets.py:62-62]().
*   **Routing**: Mapping logical qubits to physical device topologies [cirq-core/cirq/transformers/routing/__init__.py:50-57]().

Sources:
- [cirq-core/cirq/transformers/__init__.py:17-156]()
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:17-42]()

## Module Dependencies and Tooling

Cirq uses several development tools to maintain this structure:
*   **Import Testing**: Enforced by `dev_tools/import_test.py` to ensure import order is respected [cirq-core/cirq/__init__.py:23-25]().
*   **JSON Testing**: `ModuleJsonTestSpec` in `cirq-core/cirq/protocols/json_test_data/spec.py` ensures all registered types can round-trip through JSON [cirq-core/cirq/protocols/json_test_data/spec.py:23-28]().
*   **Metapackage Management**: `dev_tools/modules.py` handles the listing and versioning of all sub-packages [setup.py:24-25]().

Sources:
- [setup.py:21-25]()
- [cirq-core/cirq/protocols/json_serialization_test.py:50-58]()
- [cirq-core/cirq/protocols/json_test_data/spec.py:1-182]()

---

