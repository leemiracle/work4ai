<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/kwok/main.go](cmd/kwok/main.go)
- [cmd/kwokctl/main.go](cmd/kwokctl/main.go)
- [kustomize/crd/bases/kwok.x-k8s.io_stages.yaml](kustomize/crd/bases/kwok.x-k8s.io_stages.yaml)
- [pkg/apis/internalversion/conversion.go](pkg/apis/internalversion/conversion.go)
- [pkg/apis/internalversion/stage_types.go](pkg/apis/internalversion/stage_types.go)
- [pkg/apis/internalversion/zz_generated.deepcopy.go](pkg/apis/internalversion/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/stage_types.go](pkg/apis/v1alpha1/stage_types.go)
- [pkg/apis/v1alpha1/zz_generated.deepcopy.go](pkg/apis/v1alpha1/zz_generated.deepcopy.go)
- [pkg/apis/v1alpha1/zz_generated.defaults.go](pkg/apis/v1alpha1/zz_generated.defaults.go)
- [pkg/config/config.go](pkg/config/config.go)
- [pkg/config/config_test.go](pkg/config/config_test.go)
- [pkg/config/flags.go](pkg/config/flags.go)
- [pkg/config/flags_test.go](pkg/config/flags_test.go)
- [pkg/kwok/server/convert.go](pkg/kwok/server/convert.go)
- [pkg/kwokctl/runtime/kind/doc.go](pkg/kwokctl/runtime/kind/doc.go)
- [pkg/utils/signals/signals.go](pkg/utils/signals/signals.go)
- [pkg/utils/signals/signals_other.go](pkg/utils/signals/signals_other.go)
- [pkg/utils/signals/signals_windows.go](pkg/utils/signals/signals_windows.go)
- [pkg/utils/slices/ref.go](pkg/utils/slices/ref.go)
- [test/kwokctl/kwokctl_auto_detect.test.sh](test/kwokctl/kwokctl_auto_detect.test.sh)

</details>



## Purpose and Scope

The Configuration System in KWOK manages the loading, validation, marshaling, and conversion of configuration objects across different API versions. It provides a unified interface for handling various configuration types including cluster management settings, resource simulation stages, and runtime options. This system supports multiple input sources (files, stdin, Kustomize), API version conversion, and type-safe configuration handling.

For information about resource lifecycle simulation using Stage configurations, see [Stages Configuration](#3.2). For details about metrics and observability configuration, see [Metrics and Resource Usage](#3.3).

## System Architecture

The configuration system is built around a handler-based architecture that manages different configuration types through a unified interface:

```mermaid
graph TB
    subgraph "Configuration Loading"
        LoadFunc["Load()"]
        LoadRawMessages["loadRawMessages()"]
        LoadRaw["loadRaw()"]
        LoadKustomize["loadRawFromKustomize()"]
        LoadFile["loadRawFromFile()"]
    end
    
    subgraph "Configuration Registry"
        ConfigHandlers["configHandlers map"]
        KwokConfigHandler["KwokConfiguration handler"]
        KwokctlConfigHandler["KwokctlConfiguration handler"]
        StageHandler["Stage handler"]
        PortForwardHandler["PortForward handler"]
        ExecHandler["Exec handler"]
        ResourceUsageHandler["ResourceUsage handler"]
    end
    
    subgraph "Type Conversion"
        MutateToInternal["MutateToInternal()"]
        MutateToVersiond["MutateToVersiond()"]
        ConversionFuncs["internalversion.Convert*()"]
    end
    
    subgraph "Serialization"
        MarshalFunc["Marshal()"]
        UnmarshalFunc["Unmarshal()"]
        SaveFunc["Save()"]
        SaveTo["SaveTo()"]
    end
    
    LoadFunc --> LoadRawMessages
    LoadRawMessages --> LoadRaw
    LoadRawMessages --> LoadKustomize
    LoadRawMessages --> LoadFile
    
    LoadFunc --> ConfigHandlers
    ConfigHandlers --> KwokConfigHandler
    ConfigHandlers --> KwokctlConfigHandler
    ConfigHandlers --> StageHandler
    ConfigHandlers --> PortForwardHandler
    ConfigHandlers --> ExecHandler
    ConfigHandlers --> ResourceUsageHandler
    
    KwokConfigHandler --> MutateToInternal
    StageHandler --> MutateToInternal
    MutateToInternal --> ConversionFuncs
    
    MarshalFunc --> MutateToVersiond
    MutateToVersiond --> ConversionFuncs
    
    SaveFunc --> SaveTo
    SaveTo --> MarshalFunc
```

**Sources:** [pkg/config/config.go:273-333](), [pkg/config/config.go:94-185](), [pkg/config/config.go:464-494]()

## Configuration Handler System

The configuration system uses a registry of typed handlers to manage different configuration kinds. Each handler provides four key operations:

| Operation | Purpose | Function Signature |
|-----------|---------|-------------------|
| `Unmarshal` | Parse raw bytes into versioned objects | `func(raw []byte) (versiondObject, error)` |
| `Marshal` | Serialize versioned objects to bytes | `func(obj versiondObject) ([]byte, error)` |
| `MutateToInternal` | Convert to internal representation | `func(objs []versiondObject) ([]InternalObject, error)` |
| `MutateToVersiond` | Convert from internal representation | `func(objs []InternalObject) ([]versiondObject, error)` |

```mermaid
graph LR
    subgraph "Configuration Types"
        KwokConfiguration["KwokConfiguration"]
        KwokctlConfiguration["KwokctlConfiguration"]
        KwokctlResource["KwokctlResource"]
        Stage["Stage"]
        PortForward["PortForward/ClusterPortForward"]
        Exec["Exec/ClusterExec"]
        Logs["Logs/ClusterLogs"]
        Attach["Attach/ClusterAttach"]
        ResourceUsage["ResourceUsage/ClusterResourceUsage"]
        Metric["Metric"]
    end
    
    subgraph "Handler Registry"
        ConfigHandlers["configHandlers map[string]configHandler"]
    end
    
    subgraph "Handler Interface"
        UnmarshalOp["Unmarshal: []byte → versiondObject"]
        MarshalOp["Marshal: versiondObject → []byte"]
        ToInternalOp["MutateToInternal: []versiondObject → []InternalObject"]
        ToVersiondOp["MutateToVersiond: []InternalObject → []versiondObject"]
    end
    
    KwokConfiguration --> ConfigHandlers
    KwokctlConfiguration --> ConfigHandlers
    Stage --> ConfigHandlers
    PortForward --> ConfigHandlers
    Exec --> ConfigHandlers
    ResourceUsage --> ConfigHandlers
    
    ConfigHandlers --> UnmarshalOp
    ConfigHandlers --> MarshalOp
    ConfigHandlers --> ToInternalOp
    ConfigHandlers --> ToVersiondOp
```

**Sources:** [pkg/config/config.go:87-92](), [pkg/config/config.go:94-185](), [pkg/config/config.go:187-195]()

## API Version Management

KWOK implements a robust API versioning system that separates external versioned APIs from internal representations:

```mermaid
graph TB
    subgraph "External API (v1alpha1)"
        V1Alpha1Stage["v1alpha1.Stage"]
        V1Alpha1KwokConfig["v1alpha1.KwokConfiguration"]
        V1Alpha1PortForward["v1alpha1.PortForward"]
        V1Alpha1Exec["v1alpha1.Exec"]
    end
    
    subgraph "Internal Version"
        InternalStage["internalversion.Stage"]
        InternalKwokConfig["internalversion.KwokConfiguration"]
        InternalPortForward["internalversion.PortForward"]
        InternalExec["internalversion.Exec"]
    end
    
    subgraph "Conversion Functions"
        ConvertToInternal["ConvertToInternal*()"]
        ConvertToV1Alpha1["ConvertToV1Alpha1*()"]
        AutoConvert["autoConvert_*()"]
    end
    
    subgraph "Special Conversions"
        StageNextConversion["Convert_v1alpha1_StageNext_To_internalversion_StageNext()"]
        MatchExprConversion["Convert_v1alpha1_MatchExpression_To_internalversion_MatchExpression()"]
        ExprFromConversion["Convert_v1alpha1_ExpressionFrom_To_internalversion_ExpressionFrom()"]
    end
    
    V1Alpha1Stage --> ConvertToInternal
    V1Alpha1KwokConfig --> ConvertToInternal
    ConvertToInternal --> InternalStage
    ConvertToInternal --> InternalKwokConfig
    
    InternalStage --> ConvertToV1Alpha1
    InternalKwokConfig --> ConvertToV1Alpha1
    ConvertToV1Alpha1 --> V1Alpha1Stage
    ConvertToV1Alpha1 --> V1Alpha1KwokConfig
    
    ConvertToInternal --> AutoConvert
    ConvertToV1Alpha1 --> AutoConvert
    
    V1Alpha1Stage --> StageNextConversion
    StageNextConversion --> InternalStage
```

**Sources:** [pkg/apis/internalversion/conversion.go:27-91](), [pkg/apis/internalversion/conversion.go:408-489](), [pkg/config/config.go:197-271]()

## Configuration Loading Pipeline

The system supports multiple configuration sources through a flexible loading pipeline:

```mermaid
graph TB
    subgraph "Input Sources"
        FileInput["File Path"]
        StdinInput["Standard Input (-)"]
        KustomizeInput["Kustomize Directory"]
        MultipleFiles["Multiple Files"]
    end
    
    subgraph "Raw Loading"
        LoadRawMessages["loadRawMessages()"]
        LoadRawFromFile["loadRawFromFile()"]
        LoadRawFromKustomize["loadRawFromKustomize()"]
        LoadRaw["loadRaw()"]
    end
    
    subgraph "Processing Pipeline"
        YAMLToJSON["yaml.YAMLToJSON()"]
        TypeMeta["metav1.TypeMeta extraction"]
        HandlerLookup["configHandlers[kind] lookup"]
        Unmarshal["handler.Unmarshal()"]
        ToInternal["handler.MutateToInternal()"]
    end
    
    subgraph "Output"
        InternalObjects["[]InternalObject"]
    end
    
    FileInput --> LoadRawMessages
    StdinInput --> LoadRawMessages
    KustomizeInput --> LoadRawMessages
    MultipleFiles --> LoadRawMessages
    
    LoadRawMessages --> LoadRawFromFile
    LoadRawMessages --> LoadRawFromKustomize
    LoadRawFromFile --> LoadRaw
    LoadRawFromKustomize --> LoadRaw
    
    LoadRaw --> YAMLToJSON
    YAMLToJSON --> TypeMeta
    TypeMeta --> HandlerLookup
    HandlerLookup --> Unmarshal
    Unmarshal --> ToInternal
    ToInternal --> InternalObjects
```

**Sources:** [pkg/config/config.go:51-74](), [pkg/config/config.go:536-595](), [pkg/config/config.go:273-333]()

## Configuration Sources and Context

KWOK loads configuration from multiple sources with a specific precedence order managed through command-line flags:

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConfig["~/.kwok/kwok.yaml"]
        CLIFlags["--config flags"]
        StdinConfig["stdin (-)"]
        CustomPaths["Custom file paths"]
    end
    
    subgraph "Loading Logic"
        InitFlags["InitFlags()"]
        LoadConfig["loadConfig()"]
        PathExpansion["path.Expand()"]
        ExistenceCheck["file.Exists()"]
    end
    
    subgraph "Context Setup"
        SetupContext["setupContext()"]
        ConfigContext["Configuration Context"]
        FilterFunctions["FilterWithType*()"]
    end
    
    DefaultConfig --> InitFlags
    CLIFlags --> InitFlags
    InitFlags --> LoadConfig
    LoadConfig --> PathExpansion
    PathExpansion --> ExistenceCheck
    
    LoadConfig --> SetupContext
    SetupContext --> ConfigContext
    ConfigContext --> FilterFunctions
```

The system provides context-aware configuration access through several utility functions:

| Function | Purpose |
|----------|---------|
| `FilterWithType[T]()` | Extract objects of specific type from slice |
| `FilterWithoutType[T]()` | Remove objects of specific type from slice |
| `FilterWithTypeFromContext[T]()` | Get typed objects from context |
| `UnmarshalWithType[T]()` | Type-safe unmarshaling |

**Sources:** [pkg/config/flags.go:33-78](), [pkg/config/flags.go:80-97](), [pkg/config/config.go:496-534]()

## Validation and Defaults

The configuration system includes comprehensive validation and default value application:

```mermaid
graph TB
    subgraph "Default Application"
        SchemeDefaults["scheme.AddTypeDefaultingFunc()"]
        SetObjectDefaults["SetObjectDefaults_*()"]
        StageDefaults["Stage.ResourceRef.APIGroup = 'v1'"]
        MetricDefaults["Metric.Dimension = 'node'"]
    end
    
    subgraph "Validation Pipeline"
        JSONValidation["JSON Schema Validation"]
        KubebuilderValidation["Kubebuilder Constraints"]
        ConversionValidation["Conversion Validation"]
        PathExpansion["Path Expansion for file paths"]
    end
    
    subgraph "Special Processing"
        LogsFileExpansion["Logs file path expansion"]
        AttachFileExpansion["Attach file path expansion"]
        StatusTemplateConversion["StatusTemplate → Patches conversion"]
        DeprecatedFieldHandling["Deprecated field migration"]
    end
    
    SchemeDefaults --> SetObjectDefaults
    SetObjectDefaults --> StageDefaults
    SetObjectDefaults --> MetricDefaults
    
    JSONValidation --> KubebuilderValidation
    KubebuilderValidation --> ConversionValidation
    ConversionValidation --> PathExpansion
    
    PathExpansion --> LogsFileExpansion
    PathExpansion --> AttachFileExpansion
    LogsFileExpansion --> StatusTemplateConversion
    AttachFileExpansion --> DeprecatedFieldHandling
```

**Sources:** [pkg/apis/v1alpha1/zz_generated.defaults.go:55-63](), [pkg/apis/internalversion/conversion.go:408-489](), [pkg/apis/internalversion/conversion.go:181-277]()

## Error Handling and Logging

The configuration system implements comprehensive error handling with structured logging:

```mermaid
graph LR
    subgraph "Error Types"
        UnsupportedType["errUnsupportedType"]
        UnmarshalError["Unmarshal errors"]
        ConversionError["Conversion errors"]
        ValidationError["Validation errors"]
    end
    
    subgraph "Logging Levels"
        DebugLogs["Debug: Load config details"]
        WarnLogs["Warn: Unsupported types"]
        ErrorLogs["Error: Critical failures"]
    end
    
    subgraph "Error Context"
        FileContext["Source file paths"]
        TypeContext["Object kinds and versions"]
        ContentContext["Configuration content"]
    end
    
    UnsupportedType --> WarnLogs
    UnmarshalError --> ErrorLogs
    ConversionError --> ErrorLogs
    ValidationError --> ErrorLogs
    
    DebugLogs --> FileContext
    WarnLogs --> TypeContext
    ErrorLogs --> ContentContext
```

**Sources:** [pkg/config/config.go:47-49](), [pkg/config/config.go:287-302](), [pkg/config/flags.go:58-77]()

---

