<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 11 Components Framework · fetched 2026-11-19 -->

# Components Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/pr-update-expert.md](.claude/agents/pr-update-expert.md)
- [TODO.md](TODO.md)
- [python_modules/dagster/dagster/_utils/tags.py](python_modules/dagster/dagster/_utils/tags.py)
- [python_modules/dagster/dagster/components/component/component.py](python_modules/dagster/dagster/components/component/component.py)
- [python_modules/dagster/dagster/components/core/component_tree.py](python_modules/dagster/dagster/components/core/component_tree.py)
- [python_modules/dagster/dagster/components/core/component_tree_state.py](python_modules/dagster/dagster/components/core/component_tree_state.py)
- [python_modules/dagster/dagster/components/core/context.py](python_modules/dagster/dagster/components/core/context.py)
- [python_modules/dagster/dagster/components/core/decl.py](python_modules/dagster/dagster/components/core/decl.py)
- [python_modules/dagster/dagster/components/core/defs_module.py](python_modules/dagster/dagster/components/core/defs_module.py)
- [python_modules/dagster/dagster/components/resolved/base.py](python_modules/dagster/dagster/components/resolved/base.py)
- [python_modules/dagster/dagster/components/resolved/context.py](python_modules/dagster/dagster/components/resolved/context.py)
- [python_modules/dagster/dagster/components/resolved/core_models.py](python_modules/dagster/dagster/components/resolved/core_models.py)
- [python_modules/dagster/dagster/components/resolved/form_config.py](python_modules/dagster/dagster/components/resolved/form_config.py)
- [python_modules/dagster/dagster/components/resolved/model.py](python_modules/dagster/dagster/components/resolved/model.py)
- [python_modules/dagster/dagster/components/resolved/scopes.py](python_modules/dagster/dagster/components/resolved/scopes.py)
- [python_modules/dagster/dagster/components/testing/deprecated/utils.py](python_modules/dagster/dagster/components/testing/deprecated/utils.py)
- [python_modules/dagster/dagster/components/testing/utils.py](python_modules/dagster/dagster/components/testing/utils.py)
- [python_modules/dagster/dagster/components/utils/__init__.py](python_modules/dagster/dagster/components/utils/__init__.py)
- [python_modules/dagster/dagster/components/utils/translation.py](python_modules/dagster/dagster/components/utils/translation.py)
- [python_modules/dagster/dagster_tests/components_tests/code_locations/component_component_deps/defs/depends_on_my_python_defs/definitions.py](python_modules/dagster/dagster_tests/components_tests/code_locations/component_component_deps/defs/depends_on_my_python_defs/definitions.py)
- [python_modules/dagster/dagster_tests/components_tests/code_locations/component_component_deps_custom_component/defs/depends_on_my_python_defs/custom_component.py](python_modules/dagster/dagster_tests/components_tests/code_locations/component_component_deps_custom_component/defs/depends_on_my_python_defs/custom_component.py)
- [python_modules/dagster/dagster_tests/components_tests/code_locations/python_script_location/defs/scripts/defs.yaml](python_modules/dagster/dagster_tests/components_tests/code_locations/python_script_location/defs/scripts/defs.yaml)
- [python_modules/dagster/dagster_tests/components_tests/integration_tests/test_cross_component_deps.py](python_modules/dagster/dagster_tests/components_tests/integration_tests/test_cross_component_deps.py)
- [python_modules/dagster/dagster_tests/components_tests/integration_tests/test_cross_folder_resources.py](python_modules/dagster/dagster_tests/components_tests/integration_tests/test_cross_folder_resources.py)
- [python_modules/dagster/dagster_tests/components_tests/integration_tests/test_definitions_autoload.py](python_modules/dagster/dagster_tests/components_tests/integration_tests/test_definitions_autoload.py)
- [python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_custom_scope.py](python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_custom_scope.py)
- [python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_env.py](python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_env.py)
- [python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_resolved.py](python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_resolved.py)
- [python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_resolved_from.py](python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_resolved_from.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_decl.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_decl.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_root_decl.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_root_decl.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_pipes_subprocess_script_collection.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_pipes_subprocess_script_collection.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_spec_processing.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_spec_processing.py)
- [python_modules/dagster/dagster_tests/components_tests/utils.py](python_modules/dagster/dagster_tests/components_tests/utils.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli/utils/yaml_template_generator.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli/utils/yaml_template_generator.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/api_tests/conftest.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/api_tests/conftest.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/yaml_template/__init__.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/yaml_template/__init__.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/yaml_template/regenerate_test_data.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/yaml_template/regenerate_test_data.py)

</details>



The `dagster-components` framework provides a configuration-driven approach to defining Dagster pipelines. It allows users to encapsulate complex orchestration logic into reusable, schema-backed building blocks that can be instantiated via YAML or Python. This system is designed to simplify the development of common patterns, such as dbt integrations, SQL executions, and data ingestion, by moving repetitive boilerplate into structured components.

### Architecture Overview

The framework bridges the gap between high-level YAML configuration and the underlying Dagster `Definitions` system. It relies on a discovery mechanism that traverses a project's `defs` folder to find and load component declarations.

**Core System Mapping**

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Component** | `Component` [python_modules/dagster/dagster/components/component/component.py:78-78]() | The abstract base class that defines how to build Dagster definitions. |
| **Declaration** | `ComponentDecl` [python_modules/dagster/dagster/components/core/decl.py:53-53]() | A lightweight reference to a component found on disk before it is fully instantiated. |
| **Loading Context** | `ComponentLoadContext` [python_modules/dagster/dagster/components/core/context.py:165-165]() | Provides environment info (paths, project root) to components during the build phase. |
| **Discovery** | `ComponentTree` [python_modules/dagster/dagster/components/core/component_tree.py:68-68]() | Manages the hierarchy of components and coordinates the loading process. |
| **Resolution** | `Resolvable` [python_modules/dagster/dagster/components/resolved/base.py:49-49]() | Mixin class that enables Pydantic-based YAML schema derivation and Jinja templating. |

**Component Discovery and Resolution Flow**

This diagram illustrates how the `dg` CLI and Dagster's loading logic transform a directory structure into a `Definitions` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want to load my defs folder'"]
        B["'Parse my YAML config'"]
    end

    subgraph "Code Entity Space"
        C["ComponentTree.for_project()"]
        D["ComponentTree.build_defs()"]
        E["ComponentDecl._load_component()"]
        F["Component.build_defs()"]
        G["Definitions.merge()"]
    end

    A --> C
    C --> D
    D -- "scans filesystem via" --> E
    E -- "instantiates" --> F
    B -- "validates against" --> F
    F --> G
```
**Sources:** [python_modules/dagster/dagster/components/core/component_tree.py:139-181](), [python_modules/dagster/dagster/components/core/component_tree.py:210-225](), [python_modules/dagster/dagster/components/core/decl.py:62-65]()

---

## 11.1 Component Abstraction and Loading

The `Component` class is the primary building block. To create a component, developers implement `build_defs`, which serves as a factory for creating Dagster definitions [python_modules/dagster/dagster/components/component/component.py:96-96](). Components can optionally inherit from `Resolvable` and `Model` to add schema-based configuration capabilities, enabling parameterization through YAML files [python_modules/dagster/dagster/components/component/component.py:97-98]().

The loading process is managed by the `ComponentTree`, which coordinates finding component declarations (`ComponentDecl`) [python_modules/dagster/dagster/components/core/component_tree.py:71-74](). The framework supports several declaration types, including `YamlBackedComponentDecl` for YAML files [python_modules/dagster/dagster/components/core/decl.py:172-172]() and `PythonFileDecl` for components defined in Python [python_modules/dagster/dagster/components/core/decl.py:103-103]().

For details, see [Component Abstraction and Loading](#11.1).

**Sources:** [python_modules/dagster/dagster/components/component/component.py:78-99](), [python_modules/dagster/dagster/components/core/component_tree.py:68-80](), [python_modules/dagster/dagster/components/core/decl.py:53-65]()

---

## 11.2 dg CLI Tool

The `dg` command-line tool is the interface for managing component-based projects. It provides commands to:
* **Scaffold**: Generate project structures or component instances. Components can define custom scaffolders by using the `@scaffold_with` decorator [python_modules/dagster/dagster/components/component/component.py:77-77]().
* **List**: Discover available component types registered in the project's `pyproject.toml` [python_modules/dagster/dagster/components/component/component.py:153-163]().
* **Environment Management**: Integrates with the Python environment to load components from specified `registry_modules` [python_modules/dagster/dagster/components/component/component.py:159-162]().

For details, see [dg CLI Tool](#11.2).

**Sources:** [python_modules/dagster/dagster/components/component/component.py:153-170](), [python_modules/dagster/dagster/components/component/component.py:77-77]()

---

## 11.3 Integration Components

Dagster provides built-in component types for common integrations such as dbt, Sling, DLT, and Fivetran. These components allow users to define assets by simply providing configuration in a `defs.yaml` file. The framework uses `Resolvable` to handle complex types like `AssetKey` [python_modules/dagster/dagster/components/resolved/core_models.py:176-183]() and `PartitionsDefinition` [python_modules/dagster/dagster/components/resolved/core_models.py:90-130]() directly from YAML.

**Example Component Resolution**

This diagram shows how a component instance is resolved from YAML configuration using the `ResolutionContext` and `Resolver` system.

```mermaid
graph LR
    subgraph "Configuration Space"
        YAML["defs.yaml (attributes)"]
        Jinja["'{{ env.DB_SCHEMA }}'"]
    end

    subgraph "Resolution Engine"
        RC["ResolutionContext"]
        RES["Resolver"]
        PM["Pydantic Model"]
    end

    subgraph "Code Entity Space"
        COMP["Component Instance"]
        ASSET["AssetsDefinition"]
    end

    YAML -- "contains" --> Jinja
    Jinja -- "rendered by" --> RC
    RC -- "passed to" --> RES
    RES -- "populates" --> PM
    PM -- "initializes" --> COMP
    COMP -- "build_defs()" --> ASSET
```

For details, see [Integration Components](#11.3).

**Sources:** [python_modules/dagster/dagster/components/resolved/base.py:49-60](), [python_modules/dagster/dagster/components/resolved/context.py:23-47](), [python_modules/dagster/dagster/components/resolved/model.py:89-117]()

---

