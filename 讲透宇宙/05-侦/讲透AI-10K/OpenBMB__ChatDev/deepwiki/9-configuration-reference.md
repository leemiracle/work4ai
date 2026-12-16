<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 9 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [yaml_instance/demo_human.yaml](yaml_instance/demo_human.yaml)

</details>



This page serves as a comprehensive reference for all configuration options available in ChatDev 2.0. Understanding these configurations is crucial for customizing workflows, integrating with external services, and optimizing the platform's behavior. This page provides a high-level overview of the different configuration categories and links to dedicated child pages for in-depth details.

The configuration system in ChatDev 2.0 is primarily driven by environment variables, YAML workflow definitions, and Python dataclass schemas. These mechanisms allow for flexible and powerful customization of agents, tools, providers, and workflow execution.

## Environment Variables

Environment variables are used to configure global settings, API keys for external services, and runtime parameters. They are typically defined in a `.env` file and can be overridden by system environment variables. These variables are critical for connecting to LLM providers, web search APIs, and other external tools.

For details on all available environment variables, their purpose, and how they are used, see [Environment Variables](#9.1).

```mermaid
graph TD
    subgraph "Environment Variables"
        ENV_FILE[".env file"]
        SYSTEM_ENV["System Environment"]
    end

    subgraph "Key Variables"
        API_KEY["API_KEY"]
        BASE_URL["BASE_URL"]
        SERPER_DEV_API_KEY["SERPER_DEV_API_KEY"]
        JINA_API_KEY["JINA_API_KEY"]
        VITE_API_BASE_URL["VITE_API_BASE_URL"]
    end

    ENV_FILE --> API_KEY
    ENV_FILE --> BASE_URL
    ENV_FILE --> SERPER_DEV_API_KEY
    ENV_FILE --> JINA_API_KEY
    ENV_FILE --> VITE_API_BASE_URL

    SYSTEM_ENV --> API_KEY
    SYSTEM_ENV --> BASE_URL
    SYSTEM_ENV --> SERPER_DEV_API_KEY
    SYSTEM_ENV --> JINA_API_KEY
    SYSTEM_ENV --> VITE_API_BASE_URL

    API_KEY -- "Authenticates LLM" --> LLM_PROVIDERS[Model Providers]
    BASE_URL -- "Specifies LLM Endpoint" --> LLM_PROVIDERS
    SERPER_DEV_API_KEY -- "Enables Web Search" --> TOOL_MANAGER[Tool Manager]
    JINA_API_KEY -- "Enables Web Reading" --> TOOL_MANAGER
    VITE_API_BASE_URL -- "Frontend API Endpoint" --> FRONTEND[Frontend Layer]

    LLM_PROVIDERS --> AGENT_NODE_EXECUTOR[AgentNodeExecutor]
    TOOL_MANAGER --> AGENT_NODE_EXECUTOR
    AGENT_NODE_EXECUTOR -- "Uses config.base_url, config.api_key" --> yaml_instance_demo_human_yaml_10_15[yaml_instance/demo_human.yaml:10-15]
```
Sources: [.env.example:1-24](), [yaml_instance/demo_human.yaml:10-15]()

## YAML Schema Reference

Workflow definitions in ChatDev 2.0 are primarily expressed using YAML files. These files adhere to a strict schema that dictates the structure and valid options for defining nodes, edges, agents, and other workflow components. The schema ensures consistency and enables validation of workflow configurations.

For a complete documentation of the YAML schema, including all fields, their types, and validation rules, see [YAML Schema Reference](#9.2). This section also covers the contract between the YAML files and the `field_specs/config_schema` module.

```mermaid
graph TD
    subgraph "YAML Workflow Configuration"
        DesignConfig[DesignConfig]
        GraphDefinition[GraphDefinition]
        NodeConfig[NodeConfig]
        EdgeConfig[EdgeConfig]
    end

    subgraph "Schema Enforcement"
        ConfigSchema[config_schema.py]
        FieldSpecs[field_specs.py]
        ValidateAllYamls[tools/validate_all_yamls.py]
    end

    DesignConfig -- "Defines workflow structure" --> GraphDefinition
    GraphDefinition -- "Contains nodes and edges" --> NodeConfig
    GraphDefinition -- "Contains nodes and edges" --> EdgeConfig

    DesignConfig -- "Validated by" --> ConfigSchema
    NodeConfig -- "Validated by" --> ConfigSchema
    EdgeConfig -- "Validated by" --> ConfigSchema

    ConfigSchema -- "Uses definitions from" --> FieldSpecs
    ValidateAllYamls -- "Applies validation using" --> ConfigSchema

    yaml_instance_demo_human_yaml_1_59[yaml_instance/demo_human.yaml:1-59] -- "Example of" --> DesignConfig
```
Sources: [yaml_instance/demo_human.yaml:1-58]()

## Entity Definitions

The `entity/` module defines the Python dataclasses and Pydantic models that represent the core configurable components of ChatDev 2.0, such as nodes, edges, agents, and tools. These entity definitions include their configuration schemas, default values, and validation rules. At startup, these schemas are populated into a `schema_registry` for runtime validation and UI generation.

For detailed information on each entity's definition, its schema, and how the `schema_registry` is populated, see [Entity Definitions](#9.3).

```mermaid
graph TD
    subgraph "Entity Definitions"
        NodeConfig_py[entity/node_config.py]
        EdgeConfig_py[entity/edge_config.py]
        AgentConfig_py[entity/agent_config.py]
        ToolConfig_py[entity/tool_config.py]
    end

    subgraph "Schema Management"
        SchemaRegistry[schema_registry.py]
        Bootstrap[bootstrap/schema_registry.py]
    end

    NodeConfig_py -- "Defines NodeConfig" --> SchemaRegistry
    EdgeConfig_py -- "Defines EdgeConfig" --> SchemaRegistry
    AgentConfig_py -- "Defines AgentConfig" --> SchemaRegistry
    ToolConfig_py -- "Defines ToolConfig" --> SchemaRegistry

    Bootstrap -- "Populates" --> SchemaRegistry

    SchemaRegistry -- "Used by" --> FormGenerator[Frontend Form Generator]
    SchemaRegistry -- "Used by" --> WorkflowValidator[Workflow Validator]
```

## Testing and Validation

Ensuring the correctness and validity of configurations is paramount. ChatDev 2.0 includes a robust testing and validation suite. This includes unit and integration tests in the `tests/` directory, specific validators in the `check/` module, and a `validate_all_yamls` script to check all workflow YAML files. The `sync_vuegraphs` utility helps maintain consistency between YAML definitions and the frontend's visual representation. These validation steps are often integrated into the CI/CD pipeline to prevent invalid configurations from being deployed.

For a comprehensive overview of the testing and validation mechanisms, including how to run them and their role in maintaining configuration integrity, see [Testing and Validation](#9.4).

```mermaid
graph TD
    subgraph "Configuration Artifacts"
        WorkflowYAMLs["yaml_instance/*.yaml"]
        VueGraphs["frontend/src/assets/vuegraphs/*.json"]
    end

    subgraph "Validation Tools"
        ValidateAllYamls_script["tools/validate_all_yamls.py"]
        SyncVuegraphs_script["tools/sync_vuegraphs.py"]
        CheckValidators["check/validators/*.py"]
        PytestSuite["tests/"]
    end

    WorkflowYAMLs -- "Validated by" --> ValidateAllYamls_script
    WorkflowYAMLs -- "Synchronized with" --> SyncVuegraphs_script
    ValidateAllYamls_script -- "Uses" --> CheckValidators
    PytestSuite -- "Tests" --> CheckValidators
    PytestSuite -- "Tests" --> ValidateAllYamls_script

    ValidateAllYamls_script -- "Integrated into" --> CI_YAML_VALIDATION["CI YAML Validation Workflow"]
    SyncVuegraphs_script -- "Integrated into" --> CI_YAML_VALIDATION
```

---

