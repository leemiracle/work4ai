<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 8 Extensions System · fetched 2026-11-19 -->

# Extensions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/connectors/sql/poetry.lock](extensions/connectors/sql/poetry.lock)
- [extensions/connectors/sql/pyproject.toml](extensions/connectors/sql/pyproject.toml)
- [extensions/connectors/yfinance/poetry.lock](extensions/connectors/yfinance/poetry.lock)
- [extensions/connectors/yfinance/pyproject.toml](extensions/connectors/yfinance/pyproject.toml)

</details>



The Extensions System provides a pluggable architecture for data connectors, LLM providers, and other extensible components within PandasAI. This system allows third-party developers to create specialized connectors and providers as separate packages that integrate seamlessly with the core framework. For information about core data loading functionality, see [Data Loaders](#4.2). For details about LLM integration, see [LLM Integration](#3.3).

## Extension Architecture

The extension system is built around a modular package architecture where extensions are distributed as separate Python packages that depend on the core `pandasai` library. Each extension follows a standardized pattern for integration and discovery.

### Extension Package Structure

```mermaid
graph TB
    subgraph "Core PandasAI"
        CorePkg["pandasai"]
        ExtensionRegistry["Extension Registry"]
        LoaderFactory["Loader Factory"]
        LLMFactory["LLM Factory"]
    end
    
    subgraph "SQL Extension Package"
        SQLPkg["pandasai-sql"]
        SQLConnector["SQL Connector"]
        PostgresExtra["postgres extras"]
        MySQLExtra["mysql extras"]
        CockroachExtra["cockroach extras"]
    end
    
    subgraph "YFinance Extension Package"
        YFinancePkg["pandasai-yfinance"]
        YFinanceConnector["YFinance Connector"]
        YFinanceDeps["yfinance + pyarrow"]
    end
    
    subgraph "Custom Extensions"
        CustomPkg["pandasai-custom"]
        CustomConnector["Custom Connector"]
        CustomLLM["Custom LLM Provider"]
    end
    
    SQLPkg --> CorePkg
    YFinancePkg --> CorePkg
    CustomPkg --> CorePkg
    
    SQLConnector --> LoaderFactory
    YFinanceConnector --> LoaderFactory
    CustomConnector --> LoaderFactory
    CustomLLM --> LLMFactory
    
    SQLConnector --> PostgresExtra
    SQLConnector --> MySQLExtra
    SQLConnector --> CockroachExtra
    YFinanceConnector --> YFinanceDeps
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

### Extension Discovery and Registration

The extension system uses Python's package discovery mechanisms to locate and register available extensions at runtime. Extensions register themselves with the core system through well-defined interfaces and factory patterns.

```mermaid
graph LR
    subgraph "Runtime Discovery"
        PkgDiscovery["Package Discovery"]
        EntryPoints["Entry Points"]
        ImportSystem["Import System"]
    end
    
    subgraph "Registration Process"
        ExtensionInit["Extension __init__"]
        FactoryReg["Factory Registration"]
        CapabilityReg["Capability Registration"]
    end
    
    subgraph "Core Integration"
        ConnectorFactory["ConnectorFactory"]
        LLMRegistry["LLM Registry"]
        ValidatorRegistry["Validator Registry"]
    end
    
    PkgDiscovery --> EntryPoints
    EntryPoints --> ImportSystem
    ImportSystem --> ExtensionInit
    ExtensionInit --> FactoryReg
    FactoryReg --> CapabilityReg
    
    CapabilityReg --> ConnectorFactory
    CapabilityReg --> LLMRegistry
    CapabilityReg --> ValidatorRegistry
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

## Data Connector Extensions

Data connector extensions provide specialized interfaces for different data sources. Each connector implements a standardized interface that allows the core system to interact with various data backends uniformly.

### SQL Connector Extension

The SQL connector extension (`pandasai-sql`) provides comprehensive database connectivity through SQLAlchemy with support for multiple database backends.

```mermaid
graph TB
    subgraph "pandasai-sql Package"
        SQLBase["SQL Base Connector"]
        SQLAlchemy["SQLAlchemy Integration"]
        
        subgraph "Database Drivers"
            PostgresDriver["PostgreSQL Driver"]
            MySQLDriver["MySQL Driver"]  
            CockroachDriver["CockroachDB Driver"]
        end
        
        subgraph "Optional Dependencies"
            Psycopg2["psycopg2-binary"]
            PyMySQL["pymysql"]
            CockroachDB["cockroachdb"]
        end
    end
    
    subgraph "Core Integration"
        DataLoader["DataLoader Interface"]
        VirtualDataFrame["VirtualDataFrame"]
        QueryExecutor["Query Executor"]
    end
    
    SQLBase --> SQLAlchemy
    SQLAlchemy --> PostgresDriver
    SQLAlchemy --> MySQLDriver
    SQLAlchemy --> CockroachDriver
    
    PostgresDriver --> Psycopg2
    MySQLDriver --> PyMySQL
    CockroachDriver --> CockroachDB
    
    SQLBase --> DataLoader
    DataLoader --> VirtualDataFrame
    DataLoader --> QueryExecutor
```

**Package Configuration:**
- Package name: `pandasai-sql`
- Version: `0.1.7`
- Core dependency: `pandasai >= 3.0.0b4`
- Base dependency: `sqlalchemy ^2.0.0`

**Optional Database Extras:**
- `postgres`: Installs `psycopg2-binary ^2.9.10`
- `mysql`: Installs `pymysql ^1.1.1`  
- `cockroach`: Installs `cockroachdb ^0.3.5`

Sources: [extensions/connectors/sql/pyproject.toml:1-33]()

### YFinance Connector Extension

The YFinance connector extension (`pandasai-yfinance`) provides financial data connectivity through the Yahoo Finance API.

```mermaid
graph TB
    subgraph "pandasai-yfinance Package"
        YFinanceConnector["YFinance Connector"]
        YFinanceAPI["yfinance Library"]
        ArrowSupport["PyArrow Support"]
    end
    
    subgraph "Data Pipeline"
        FinancialData["Financial Data Fetcher"]
        DataTransformer["Data Transformer"]
        CacheLayer["Cache Layer"]
    end
    
    subgraph "Core Integration"
        APIConnector["API Connector Interface"]
        DataFrameWrapper["DataFrame Wrapper"]
        MetadataProvider["Metadata Provider"]
    end
    
    YFinanceConnector --> YFinanceAPI
    YFinanceConnector --> ArrowSupport
    YFinanceConnector --> FinancialData
    
    FinancialData --> DataTransformer
    DataTransformer --> CacheLayer
    
    YFinanceConnector --> APIConnector
    APIConnector --> DataFrameWrapper
    APIConnector --> MetadataProvider
```

**Package Configuration:**
- Package name: `pandasai-yfinance`
- Version: `0.1.4`
- Core dependency: `pandasai >= 3.0.0b4`
- Required dependencies: `yfinance ^0.2.35`, `pyarrow ^14.0.1`

Sources: [extensions/connectors/yfinance/pyproject.toml:1-26]()

## LLM Provider Extensions

The extension system supports pluggable LLM providers that implement the core LLM interface. This allows integration of custom or specialized language models beyond the built-in providers.

```mermaid
graph TB
    subgraph "Core LLM System"
        LLMBase["LLM Base Class"]
        LLMFactory["LLM Factory"]
        PromptSystem["Prompt System"]
    end
    
    subgraph "Built-in Providers"
        OpenAIProvider["OpenAI Provider"]
        AnthropicProvider["Anthropic Provider"] 
        VertexAIProvider["VertexAI Provider"]
    end
    
    subgraph "Extension Providers"
        CustomLLMExt["Custom LLM Extension"]
        LocalModelExt["Local Model Extension"]
        SpecializedExt["Specialized LLM Extension"]
    end
    
    subgraph "Provider Interface"
        ProviderInterface["Provider Interface"]
        AuthManager["Auth Manager"]
        ResponseParser["Response Parser"]
        ErrorHandler["Error Handler"]
    end
    
    LLMFactory --> LLMBase
    LLMBase --> PromptSystem
    
    OpenAIProvider --> LLMBase
    AnthropicProvider --> LLMBase
    VertexAIProvider --> LLMBase
    
    CustomLLMExt --> ProviderInterface
    LocalModelExt --> ProviderInterface
    SpecializedExt --> ProviderInterface
    
    ProviderInterface --> LLMBase
    ProviderInterface --> AuthManager
    ProviderInterface --> ResponseParser
    ProviderInterface --> ErrorHandler
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

## Extension Development Patterns

### Package Structure Standards

All extensions follow a consistent package structure and dependency pattern:

| Component | Requirement | Example |
|-----------|-------------|---------|
| Package Name | `pandasai-{extension}` | `pandasai-sql`, `pandasai-yfinance` |
| Core Dependency | `pandasai >= 3.0.0b4` | Ensures compatibility |
| Python Version | `>=3.9,<3.12` | Matches core constraints |
| Build System | `poetry-core` | Standardized build |
| License | `MIT` | Consistent licensing |

### Extension Registration Interface

Extensions register with the core system through standardized interfaces:

```mermaid
graph LR
    subgraph "Extension Package"
        ExtensionModule["Extension Module"]
        ConnectorClass["Connector Class"]
        ProviderClass["Provider Class"]
    end
    
    subgraph "Registration APIs"
        RegisterConnector["register_connector()"]
        RegisterLLM["register_llm_provider()"]
        RegisterValidator["register_validator()"]
    end
    
    subgraph "Core Registry"
        ConnectorRegistry["Connector Registry"]
        LLMRegistry["LLM Provider Registry"]
        ValidatorRegistry["Validator Registry"]
    end
    
    ExtensionModule --> ConnectorClass
    ExtensionModule --> ProviderClass
    
    ConnectorClass --> RegisterConnector
    ProviderClass --> RegisterLLM
    ExtensionModule --> RegisterValidator
    
    RegisterConnector --> ConnectorRegistry
    RegisterLLM --> LLMRegistry
    RegisterValidator --> ValidatorRegistry
```

### Testing and Quality Standards

Extensions maintain the same testing standards as the core system:

| Test Type | Framework | Coverage Requirement |
|-----------|-----------|---------------------|
| Unit Tests | `pytest ^7.4.0` | Full coverage |
| Coverage Analysis | `pytest-cov ^4.1.0` | Automated reporting |
| Mock Testing | `pytest-mock ^3.11.1` | External dependencies |

Sources: [extensions/connectors/sql/pyproject.toml:22-29](), [extensions/connectors/yfinance/pyproject.toml:15-22]()

## Extension Lifecycle Management

The extension system manages the complete lifecycle of extensions from discovery to cleanup:

```mermaid
graph TD
    subgraph "Discovery Phase"
        PkgScan["Package Scanning"]
        DepCheck["Dependency Checking"]
        VersionValidation["Version Validation"]
    end
    
    subgraph "Loading Phase"
        ModuleImport["Module Import"]
        InterfaceValidation["Interface Validation"]
        Registration["Registration"]
    end
    
    subgraph "Runtime Phase"
        FactoryLookup["Factory Lookup"]
        InstanceCreation["Instance Creation"]
        Capability["Capability Execution"]
    end
    
    subgraph "Cleanup Phase"
        ResourceCleanup["Resource Cleanup"]
        ConnectionClose["Connection Close"]
        MemoryRelease["Memory Release"]
    end
    
    PkgScan --> DepCheck
    DepCheck --> VersionValidation
    VersionValidation --> ModuleImport
    
    ModuleImport --> InterfaceValidation
    InterfaceValidation --> Registration
    Registration --> FactoryLookup
    
    FactoryLookup --> InstanceCreation
    InstanceCreation --> Capability
    Capability --> ResourceCleanup
    
    ResourceCleanup --> ConnectionClose
    ConnectionClose --> MemoryRelease
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

---

