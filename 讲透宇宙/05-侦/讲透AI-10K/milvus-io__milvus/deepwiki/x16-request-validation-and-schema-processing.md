<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Request Validation and Schema Processing · fetched 2026-11-19 -->

# Request Validation and Schema Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/common/FieldMeta.cpp](internal/core/src/common/FieldMeta.cpp)
- [internal/core/src/common/FieldMeta.h](internal/core/src/common/FieldMeta.h)
- [internal/core/src/common/FieldMetaTest.cpp](internal/core/src/common/FieldMetaTest.cpp)
- [internal/core/src/common/Schema.cpp](internal/core/src/common/Schema.cpp)
- [internal/core/src/common/Schema.h](internal/core/src/common/Schema.h)
- [internal/core/src/common/SchemaTest.cpp](internal/core/src/common/SchemaTest.cpp)
- [internal/datacoord/index_engine_version_manager.go](internal/datacoord/index_engine_version_manager.go)
- [internal/datacoord/index_engine_version_manager_test.go](internal/datacoord/index_engine_version_manager_test.go)
- [internal/datacoord/mock_index_engine_version_manager.go](internal/datacoord/mock_index_engine_version_manager.go)
- [internal/proxy/impl.go](internal/proxy/impl.go)
- [internal/proxy/impl_test.go](internal/proxy/impl_test.go)
- [internal/proxy/meta_cache.go](internal/proxy/meta_cache.go)
- [internal/proxy/meta_cache_test.go](internal/proxy/meta_cache_test.go)
- [internal/proxy/mock_cache.go](internal/proxy/mock_cache.go)
- [internal/proxy/proxy_test.go](internal/proxy/proxy_test.go)
- [internal/proxy/search_pipeline.go](internal/proxy/search_pipeline.go)
- [internal/proxy/search_pipeline_test.go](internal/proxy/search_pipeline_test.go)
- [internal/proxy/search_util.go](internal/proxy/search_util.go)
- [internal/proxy/task.go](internal/proxy/task.go)
- [internal/proxy/task_delete.go](internal/proxy/task_delete.go)
- [internal/proxy/task_delete_test.go](internal/proxy/task_delete_test.go)
- [internal/proxy/task_index.go](internal/proxy/task_index.go)
- [internal/proxy/task_index_test.go](internal/proxy/task_index_test.go)
- [internal/proxy/task_insert.go](internal/proxy/task_insert.go)
- [internal/proxy/task_insert_test.go](internal/proxy/task_insert_test.go)
- [internal/proxy/task_query.go](internal/proxy/task_query.go)
- [internal/proxy/task_query_namespace_test.go](internal/proxy/task_query_namespace_test.go)
- [internal/proxy/task_query_test.go](internal/proxy/task_query_test.go)
- [internal/proxy/task_search.go](internal/proxy/task_search.go)
- [internal/proxy/task_search_namespace_test.go](internal/proxy/task_search_namespace_test.go)
- [internal/proxy/task_search_test.go](internal/proxy/task_search_test.go)
- [internal/proxy/task_statistic.go](internal/proxy/task_statistic.go)
- [internal/proxy/task_statistic_test.go](internal/proxy/task_statistic_test.go)
- [internal/proxy/task_test.go](internal/proxy/task_test.go)
- [internal/proxy/task_upsert.go](internal/proxy/task_upsert.go)
- [internal/proxy/task_upsert_test.go](internal/proxy/task_upsert_test.go)
- [internal/proxy/util.go](internal/proxy/util.go)
- [internal/proxy/util_test.go](internal/proxy/util_test.go)
- [internal/querynodev2/segments/utils.go](internal/querynodev2/segments/utils.go)
- [internal/querynodev2/segments/utils_test.go](internal/querynodev2/segments/utils_test.go)
- [pkg/util/cache/cache.go](pkg/util/cache/cache.go)
- [pkg/util/cache/cache_test.go](pkg/util/cache/cache_test.go)
- [pkg/util/cache/monitor.go](pkg/util/cache/monitor.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



## Purpose and Scope

This document describes how the Proxy service validates incoming requests and processes collection schemas in Milvus. It covers the validation logic applied to DDL operations (create/alter collection), DML operations (insert/upsert/delete), and DQL operations (search/query), including recent additions such as `TEXT` field storage requirements and struct field name handling. For information about task execution and lifecycle management, see [Task Management and Execution](#2.1.1). For details on metadata caching, see [Meta Cache and ID Management](#2.1.3).

Sources: [internal/proxy/task.go:147-152](), [internal/proxy/util.go:93-145]()

## Request Validation Flow

The Proxy validates requests during the `PreExecute` phase of task processing. Each task type implements specific validation logic appropriate to its operation:

```mermaid
graph TD
    Client["Client Request"] --> ProxyAPI["Proxy API Handler"]
    ProxyAPI --> TaskCreate["Create Task Object"]
    TaskCreate --> OnEnqueue["OnEnqueue()"]
    OnEnqueue --> PreExecute["PreExecute()"]
    
    PreExecute --> ValidateName["Validate Names<br/>(collection, field, partition)"]
    PreExecute --> ValidateSchema["Validate Schema<br/>(if DDL)"]
    PreExecute --> ValidateData["Validate Data<br/>(if DML)"]
    
    ValidateName --> CheckFormat["Check Name Format<br/>validateCollectionName<br/>validateFieldName"]
    ValidateName --> CheckLength["Check Length Limits<br/>MaxNameLength"]
    
    ValidateSchema --> ValidateFields["Validate Field Definitions"]
    ValidateSchema --> ValidateConstraints["Validate Constraints<br/>(PK, AutoID, PartitionKey)"]
    ValidateSchema --> TransformStructs["Transform Struct Field Names<br/>transformStructFieldNames"]
    
    ValidateData --> ValidateTypes["Validate Data Types"]
    ValidateData --> ValidateValues["Validate Values<br/>(dimensions, lengths, NaN)"]
    
    ValidateName --> Execute["Execute()"]
    ValidateSchema --> Execute
    ValidateData --> Execute
    
    CheckFormat -.fail.-> ErrorReturn["Return Error"]
    CheckLength -.fail.-> ErrorReturn
    ValidateFields -.fail.-> ErrorReturn
    ValidateConstraints -.fail.-> ErrorReturn
    ValidateTypes -.fail.-> ErrorReturn
    ValidateValues -.fail.-> ErrorReturn
```

**Sources:** [internal/proxy/task.go:1-160](), [internal/proxy/task_search.go:161-186](), [internal/proxy/task_upsert.go:151-209]()

### Key Validation Functions

| Validation Function | Purpose | Location |
|-------------------|---------|----------|
| `validateCollectionName` | Validates collection/alias names | [internal/proxy/util_test.go:112-138]() |
| `transformStructFieldNames` | Transforms struct field names to `structName[fieldName]` format | [internal/proxy/util.go:93-104]() |
| `restoreStructFieldNames` | Restores original field names from structured format | [internal/proxy/util.go:106-121]() |
| `extractOriginalFieldName` | Extracts original field name from transformed struct format | [internal/proxy/util.go:123-145]() |
| `validateTextStorageV3Enabled` | Validates that `TEXT` fields require StorageV3 (`useLoonFFI`) | [internal/proxy/task.go:147-152]() |
| `validateGroupByFieldSchema` | Validates data types supported for `GROUP BY` | [internal/proxy/task_query.go:138-148]() |
| `validateOrderByFieldsWithGroupBy` | Validates compatibility between `ORDER BY` and `GROUP BY` | [internal/proxy/task_query.go:179-208]() |

**Sources:** [internal/proxy/util.go:93-145](), [internal/proxy/task.go:147-152](), [internal/proxy/task_query.go:138-208]()

## Schema Validation

### Collection Schema Validation

When creating or altering a collection, the Proxy performs comprehensive schema validation in the `PreExecute` phase of tasks. This includes checking resource limits, structural integrity, and type-specific rules such as ensuring `TEXT` fields meet StorageV3 constraints (`useLoonFFI`).

```mermaid
graph TD
    CreateTask["createCollectionTask.PreExecute"] --> UnmarshalSchema["Unmarshal CollectionSchema"]
    UnmarshalSchema --> ValidateBasic["Basic Validation"]
    
    ValidateBasic --> CheckShards["Check ShardsNum ≤ MaxShardNum"]
    ValidateBasic --> CheckFields["Check Field Count ≤ MaxFieldNum"]
    ValidateBasic --> CheckVectors["Check Vector Fields ≤ MaxVectorFieldNum"]
    ValidateBasic --> CheckCollName["validateCollectionName()"]
    
    CheckShards --> ValidateStructure["Validate Schema Structure"]
    CheckFields --> ValidateStructure
    CheckVectors --> ValidateStructure
    CheckCollName --> ValidateStructure
    
    ValidateStructure --> ValidatePK["validatePrimaryKey()"]
    ValidateStructure --> ValidateDynamic["validateDynamicField()"]
    ValidateStructure --> ValidateAutoID["ValidateFieldAutoID()"]
    ValidateStructure --> ValidateTypes["validateFieldType()"]
    
    ValidatePK --> ValidateKeys["Validate Special Keys"]
    ValidateDynamic --> ValidateKeys
    ValidateAutoID --> ValidateKeys
    ValidateTypes --> ValidateKeys
    
    ValidateKeys --> ValidatePartKey["validatePartitionKey()"]
    ValidateKeys --> ValidateClusterKey["validateClusteringKey()"]
    
    ValidatePartKey --> ValidateEachField["Validate Each Field"]
    ValidateClusterKey --> ValidateEachField
    
    ValidateEachField --> FieldLoop["For each field:<br/>ValidateField()"]
    ValidateEachField --> StructLoop["For each struct array:<br/>ValidateStructArrayField()"]
    
    FieldLoop --> TransformStructs["transformStructFieldNames()"]
    StructLoop --> TransformStructs
    
    TransformStructs --> CheckDuplicates["validateDuplicatedFieldName()"]
    CheckDuplicates --> CheckMultiVec["validateMultipleVectorFields()"]
    CheckMultiVec --> CheckLoadFields["validateLoadFieldsList()"]
    
    CheckLoadFields --> ValidateFunc["validateFunction()"]
    ValidateFunc --> MarshalSchema["Marshal Schema"]
```

**Sources:** [pkg/util/typeutil/schema.go:97-115](), [internal/proxy/task.go:147-152]()

### Struct Array Field Handling

Milvus supports struct array fields, requiring transformation functions to maintain global uniqueness while allowing identical field names across distinct structs. The `transformStructFieldNames` and `restoreStructFieldNames` functions manage this mapping [internal/proxy/util.go:93-121]().

```mermaid
graph LR
    subgraph "Original Schema"
        Struct1["StructArrayField: 'user_data'"]
        Field1["Field: 'age'"]
        Field2["Field: 'score'"]
        Struct1 --> Field1
        Struct1 --> Field2
        
        Struct2["StructArrayField: 'item_data'"]
        Field3["Field: 'age'"]
        Field4["Field: 'price'"]
        Struct2 --> Field3
        Struct2 --> Field4
    end
    
    subgraph "After transformStructFieldNames()"
        Struct1T["StructArrayField: 'user_data'"]
        Field1T["Field: 'user_data[age]'"]
        Field2T["Field: 'user_data[score]'"]
        Struct1T --> Field1T
        Struct1T --> Field2T
        
        Struct2T["StructArrayField: 'item_data'"]
        Field3T["Field: 'item_data[age]'"]
        Field4T["Field: 'item_data[price]'"]
        Struct2T --> Field3T
        Struct2T --> Field4T
    end
    
    Struct1 -.transform.-> Struct1T
    Struct2 -.transform.-> Struct2T
```

**Sources:** [internal/proxy/util.go:93-121]()

## Index Parameter Checking

The Proxy validates index parameters during `createIndexTask.PreExecute` [internal/proxy/task_index.go:139-188](). It expands index parameters, verifies their size limits, checks mmap and auto-index configurations, and ensures scalar or vector index compatibility.

```mermaid
graph TD
    IndexTask["createIndexTask.PreExecute"] --> GetSchema["Get Collection Schema"]
    GetSchema --> ParseParams["parseIndexParams()"]
    
    ParseParams --> CheckSize["ValidateIndexParamsSize()"]
    CheckSize --> IsVector{"Is Vector Field?"}
    
    IsVector -->|Yes| VecCheck["Check Vector Index"]
    IsVector -->|No| ScalarCheck["Check Scalar Index"]
    
    VecCheck --> AutoIndex{"Is AutoIndex?"}
    AutoIndex -->|Yes| FillAuto["Fill AutoIndex Params"]
    AutoIndex -->|No| ValidateManual["Validate User Params"]
    
    FillAuto --> CheckMetric["Validate Metric Type"]
    ValidateManual --> CheckMetric
    
    CheckMetric --> CheckType["Validate Index Type"]
    CheckType --> Done["Validation Complete"]
```

**Sources:** [internal/proxy/task_index.go:139-188]()

### AutoIndex and Metric Mapping
Milvus supports `AutoIndex` configuration where the system dynamically resolves index parameters. For `ArrayOfVector` fields, element-level metrics are mapped to list-level metrics (e.g., `COSINE` to `MaxSimCosine`) via `mapVectorMetricToEmbListMetric` [internal/proxy/task_index.go:61-76]().

**Sources:** [internal/proxy/task_index.go:61-76](), [internal/proxy/task_index.go:139-188]()

---

**Page Sources:**
- [internal/proxy/impl.go:90-99]() - External collection write blocking checks.
- [internal/proxy/util.go:93-145]() - Struct field name transformation utilities.
- [internal/proxy/task.go:147-152]() - Text storage V3 requirements validation.
- [internal/proxy/task_query.go:138-208]() - Group by and order by field validation logic.
- [internal/proxy/task_index.go:61-188]() - Index parameter parsing and metric mapping.
- [pkg/util/typeutil/schema.go:97-115]() - Schema text field detection and storage requirements.

---

