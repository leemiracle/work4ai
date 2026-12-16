<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/config/__init__.py](kedro/config/__init__.py)
- [kedro/config/abstract_config.py](kedro/config/abstract_config.py)
- [kedro/config/omegaconf_config.py](kedro/config/omegaconf_config.py)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/tests/test_run.py](kedro/templates/project/{{ cookiecutter.repo_name }}/tests/test_run.py)
- [tests/config/test_omegaconf_config.py](tests/config/test_omegaconf_config.py)

</details>



## Purpose and Scope

The Configuration System provides a flexible framework for loading, merging, and managing configuration files across different environments in Kedro projects. It handles loading of YAML and JSON configuration files from multiple sources, supports variable interpolation, environment-specific overrides, and integrates with OmegaConf for advanced configuration management.

This system primarily manages project-level configurations including data catalogs, parameters, credentials, and custom configuration types. For information about project lifecycle management, see [Session and Context](#5). For data catalog management, see [Data Management: I/O and DataCatalog](#2).

## Architecture Overview

The configuration system is built around a modular architecture with abstract base classes and concrete implementations:

```mermaid
graph TD
    subgraph "Configuration Loading"
        A[AbstractConfigLoader] --> B[OmegaConfigLoader]
        B --> C["OmegaConf Integration"]
    end
    
    subgraph "Configuration Sources"
        D["conf/base/"] --> E["catalog.yml"]
        D --> F["parameters.yml"]
        D --> G["credentials.yml"]
        D --> H["globals.yml"]
        I["conf/local/"] --> J["catalog.yml"]
        I --> K["parameters.yml"]
        I --> L["credentials.yml"]
    end
    
    subgraph "Loading Process"
        M["config_patterns"] --> N["Pattern Matching"]
        N --> O["File Discovery"]
        O --> P["Config Merging"]
        P --> Q["Variable Interpolation"]
    end
    
    subgraph "Output"
        R["Merged Configuration"]
        Q --> R
    end
    
    B --> M
    D --> O
    I --> O
    C --> Q
    
    style A fill:#f9f9f9
    style B fill:#e8f4f8
    style R fill:#f0f8f0
```

Sources: [kedro/config/abstract_config.py:12-41](), [kedro/config/omegaconf_config.py:42-89]()

## AbstractConfigLoader Base Class

The `AbstractConfigLoader` class defines the interface for all configuration loaders in Kedro. It extends `UserDict` to provide dictionary-like access to configuration data:

| Method/Property | Description | Purpose |
|----------------|-------------|---------|
| `__init__` | Initialize with conf_source, env, runtime_params | Set up loader configuration |
| `get` | Retrieve configuration by key with optional default | Safe configuration access |
| `conf_source` | Path to configuration directory | Root configuration location |
| `env` | Current environment name | Environment-specific loading |
| `runtime_params` | Runtime parameter overrides | Dynamic configuration |

The base class also defines key exceptions:
- `BadConfigException`: Raised for syntax or formatting errors
- `MissingConfigException`: Raised when configuration files cannot be found

```mermaid
graph LR
    subgraph "AbstractConfigLoader Interface"
        A["AbstractConfigLoader"] --> B["__init__(conf_source, env, runtime_params)"]
        A --> C["get(key, default)"]
        A --> D["conf_source: str | Path"]
        A --> E["env: str | None"]
        A --> F["runtime_params: dict"]
    end
    
    subgraph "Exception Hierarchy"
        G["BadConfigException"] --> H["Configuration syntax errors"]
        I["MissingConfigException"] --> J["Missing configuration files"]
    end
    
    A --> G
    A --> I
    
    style A fill:#f9f9f9
    style G fill:#ffe6e6
    style I fill:#ffe6e6
```

Sources: [kedro/config/abstract_config.py:12-55]()

## OmegaConfigLoader Implementation

The `OmegaConfigLoader` is the primary configuration loader implementation, built on top of OmegaConf. It provides advanced features including variable interpolation, environment merging, and custom resolvers:

### Key Components

```mermaid
graph TD
    subgraph "OmegaConfigLoader Components"
        A["OmegaConfigLoader"] --> B["config_patterns"]
        A --> C["merge_strategy"]
        A --> D["custom_resolvers"]
        A --> E["_fs: AbstractFileSystem"]
        
        B --> F["catalog: ['catalog*', 'catalog*/**', '**/catalog*']"]
        B --> G["parameters: ['parameters*', 'parameters*/**', '**/parameters*']"]
        B --> H["credentials: ['credentials*', 'credentials*/**', '**/credentials*']"]
        B --> I["globals: ['globals.yml']"]
        
        C --> J["MergeStrategies.SOFT"]
        C --> K["MergeStrategies.DESTRUCTIVE"]
        
        D --> L["globals resolver"]
        D --> M["runtime_params resolver"]
        D --> N["Custom user resolvers"]
    end
    
    style A fill:#e8f4f8
    style B fill:#f0f8f0
    style C fill:#fff8e1
    style D fill:#f3e5f5
```

Sources: [kedro/config/omegaconf_config.py:91-169](), [kedro/config/omegaconf_config.py:135-141]()

### Configuration Loading Process

The loading process follows a systematic approach to discover, load, and merge configuration files:

```mermaid
sequenceDiagram
    participant Client
    participant OmegaConfigLoader
    participant FileSystem
    participant OmegaConf
    
    Client->>OmegaConfigLoader: __getitem__("catalog")
    OmegaConfigLoader->>OmegaConfigLoader: Check config_patterns["catalog"]
    OmegaConfigLoader->>FileSystem: glob(base_path/patterns)
    FileSystem-->>OmegaConfigLoader: List of config files
    OmegaConfigLoader->>OmegaConf: load(file) for each file
    OmegaConf-->>OmegaConfigLoader: Parsed config
    OmegaConfigLoader->>OmegaConfigLoader: _check_duplicates()
    OmegaConfigLoader->>FileSystem: glob(env_path/patterns)
    FileSystem-->>OmegaConfigLoader: Environment config files
    OmegaConfigLoader->>OmegaConfigLoader: _merge_configs()
    OmegaConfigLoader->>OmegaConf: resolve(interpolations)
    OmegaConf-->>OmegaConfigLoader: Resolved config
    OmegaConfigLoader-->>Client: Merged configuration dict
```

Sources: [kedro/config/omegaconf_config.py:176-271](), [kedro/config/omegaconf_config.py:288-381]()

## Configuration Patterns and Environments

### Environment Structure

Kedro's configuration system supports environment-specific configurations with a hierarchical override system:

| Environment | Purpose | Default Patterns |
|------------|---------|------------------|
| `base` | Default configurations | Applied first |
| `local` | Development environment | Overrides base |
| `prod` | Production environment | Overrides base |
| Custom environments | User-defined | Overrides base |

### Configuration Patterns

The system uses glob patterns to discover configuration files:

| Configuration Type | Default Patterns | Purpose |
|-------------------|------------------|---------|
| `catalog` | `["catalog*", "catalog*/**", "**/catalog*"]` | Dataset definitions |
| `parameters` | `["parameters*", "parameters*/**", "**/parameters*"]` | Pipeline parameters |
| `credentials` | `["credentials*", "credentials*/**", "**/credentials*"]` | Sensitive data |
| `globals` | `["globals.yml"]` | Global variables |

Sources: [kedro/config/omegaconf_config.py:135-141]()

### File Discovery and Loading

```mermaid
graph LR
    subgraph "Configuration Discovery"
        A["conf_source"] --> B["base_env/"]
        A --> C["run_env/"]
        
        B --> D["catalog.yml"]
        B --> E["parameters.yml"]
        B --> F["subdirs/nested.yml"]
        
        C --> G["catalog.yml"]
        C --> H["parameters.yml"]
        C --> I["credentials.yml"]
    end
    
    subgraph "Loading Order"
        J["1. Load base configs"] --> K["2. Load env configs"]
        K --> L["3. Merge with strategy"]
        L --> M["4. Apply interpolation"]
    end
    
    D --> J
    E --> J
    F --> J
    G --> K
    H --> K
    I --> K
```

Sources: [kedro/config/omegaconf_config.py:214-271]()

## Variable Interpolation and Resolvers

### Built-in Resolvers

OmegaConfigLoader provides several built-in resolvers for variable interpolation:

| Resolver | Syntax | Purpose | Example |
|----------|--------|---------|---------|
| `globals` | `${globals:key}` | Reference global variables | `${globals:dataset_type}` |
| `runtime_params` | `${runtime_params:key}` | Reference runtime parameters | `${runtime_params:env}` |
| `oc.env` | `${oc.env:VAR}` | Environment variables (credentials only) | `${oc.env:DB_PASSWORD}` |

### Globals Resolver Implementation

```mermaid
graph TD
    subgraph "Globals Resolution Process"
        A["globals.yml"] --> B["_globals cache"]
        C["${globals:key}"] --> D["_get_globals_value()"]
        D --> E["OmegaConf.select()"]
        E --> F["Return value or default"]
        
        B --> E
        
        G["${globals:nested.key,default}"] --> D
        H["InterpolationResolutionError"] --> I["Key not found, no default"]
        
        D --> H
    end
    
    style A fill:#f0f8f0
    style D fill:#e8f4f8
    style H fill:#ffe6e6
```

Sources: [kedro/config/omegaconf_config.py:469-487](), [kedro/config/omegaconf_config.py:454-467]()

### Custom Resolvers

Users can register custom resolvers for advanced interpolation:

```mermaid
graph LR
    subgraph "Custom Resolver Registration"
        A["custom_resolvers dict"] --> B["_register_new_resolvers()"]
        B --> C["OmegaConf.register_new_resolver()"]
        
        D["Custom Function"] --> A
        E["Resolver Name"] --> A
    end
    
    subgraph "Resolution Process"
        F["${custom:arg1,arg2}"] --> G["OmegaConf.resolve()"]
        G --> H["Call custom function"]
        H --> I["Return result"]
    end
    
    C --> G
    
    style A fill:#f3e5f5
    style D fill:#f0f8f0
```

Sources: [kedro/config/omegaconf_config.py:505-511](), [kedro/config/omegaconf_config.py:145-148]()

## Merge Strategies

The configuration system supports different strategies for merging environment-specific configurations with base configurations:

### Strategy Types

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `DESTRUCTIVE` (default) | Environment configs override entire top-level keys | Simple overrides |
| `SOFT` | Deep merge of nested structures | Preserving nested configurations |

### Merge Strategy Implementation

```mermaid
graph TD
    subgraph "Merge Strategy Selection"
        A["merge_strategy config"] --> B["MergeStrategies enum"]
        B --> C["SOFT"]
        B --> D["DESTRUCTIVE"]
        
        C --> E["_soft_merge()"]
        D --> F["_destructive_merge()"]
        
        E --> G["OmegaConf.merge()"]
        F --> H["dict.update()"]
    end
    
    subgraph "Strategy Effects"
        I["Base: {a: {x: 1, y: 2}}"] --> J["Env: {a: {y: 3}}"]
        
        J --> K["SOFT: {a: {x: 1, y: 3}}"]
        J --> L["DESTRUCTIVE: {a: {y: 3}}"]
    end
    
    G --> K
    H --> L
    
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style K fill:#e8f5e8
    style L fill:#fff3e0
```

Sources: [kedro/config/omegaconf_config.py:31-39](), [kedro/config/omegaconf_config.py:566-587]()

## File System Support

### Supported Protocols

The configuration system supports loading from various file systems and protocols:

| Protocol | Description | Example |
|----------|-------------|---------|
| `file` | Local file system | `/path/to/conf` |
| `s3` | Amazon S3 | `s3://bucket/conf/` |
| `gs` | Google Cloud Storage | `gs://bucket/conf/` |
| `tar` | TAR archives | `config.tar.gz` |
| `zip` | ZIP archives | `config.zip` |
| `http/https` | HTTP protocols | `https://example.com/conf/` |

### File System Initialization

```mermaid
graph TD
    subgraph "File System Detection"
        A["conf_source path"] --> B["_initialise_filesystem_and_protocol()"]
        B --> C["Check MIME type"]
        C --> D["application/x-tar"]
        C --> E["application/zip"]
        C --> F["Parse protocol"]
        
        D --> G["fsspec.filesystem('tar')"]
        E --> H["fsspec.filesystem('zip')"]
        F --> I["fsspec.filesystem(protocol)"]
        F --> J["fsspec.filesystem('file')"]
    end
    
    subgraph "Protocol Types"
        K["CLOUD_PROTOCOLS"] --> L["s3, gs, azure, etc."]
        M["HTTP_PROTOCOLS"] --> N["http, https"]
        O["Archive Types"] --> P["tar, zip"]
    end
    
    G --> O
    H --> O
    I --> K
    I --> M
    J --> Q["Local file system"]
    
    style B fill:#e8f4f8
    style K fill:#f3e5f5
    style M fill:#fff3e0
```

Sources: [kedro/config/omegaconf_config.py:383-410](), [kedro/config/omegaconf_config.py:152-159]()

## Integration Points

### KedroContext Integration

The configuration system integrates with `KedroContext` to provide project-wide configuration access:

```mermaid
graph LR
    subgraph "Integration Flow"
        A["KedroContext"] --> B["CONFIG_LOADER_CLASS"]
        B --> C["OmegaConfigLoader"]
        C --> D["config_loader instance"]
        
        D --> E["catalog config"]
        D --> F["parameters config"]
        D --> G["credentials config"]
        
        E --> H["DataCatalog"]
        F --> I["Pipeline parameters"]
        G --> J["Dataset credentials"]
    end
    
    style A fill:#e1f5fe
    style C fill:#e8f4f8
    style H fill:#f3e5f5
```

Sources: [kedro/config/omegaconf_config.py:79-88]()

### Runtime Parameter Handling

Runtime parameters provide dynamic configuration overrides:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Parameter injection | `runtime_params` argument | Override configuration at runtime |
| Resolver access | `${runtime_params:key}` | Reference runtime values in configs |
| Parameter-only scope | Limited to `parameters` config type | Prevent unintended propagation |

```mermaid
graph TD
    subgraph "Runtime Parameters Flow"
        A["kedro run --params=..."] --> B["runtime_params dict"]
        B --> C["OmegaConfigLoader(runtime_params)"]
        C --> D["_register_runtime_params_resolver()"]
        D --> E["${runtime_params:key} resolution"]
        E --> F["parameters config only"]
        
        G["Other config types"] --> H["runtime_params ignored"]
    end
    
    style B fill:#fff3e0
    style F fill:#e8f5e8
    style H fill:#f5f5f5
```

Sources: [kedro/config/omegaconf_config.py:462-502](), [kedro/config/omegaconf_config.py:369-373]()

---

