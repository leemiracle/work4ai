<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 15 Serialization · fetched 2026-11-19 -->

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_serialization.py](scripts/generate_serialization.py)
- [scripts/generate_util.py](scripts/generate_util.py)
- [src/common/util/util_parsed_expression.cpp](src/common/util/util_parsed_expression.cpp)
- [src/execution/operator/csv_scanner/util/csv_reader_options.cpp](src/execution/operator/csv_scanner/util/csv_reader_options.cpp)
- [src/include/duckdb/common/optionally_owned_ptr.hpp](src/include/duckdb/common/optionally_owned_ptr.hpp)
- [src/include/duckdb/execution/operator/csv_scanner/csv_reader_options.hpp](src/include/duckdb/execution/operator/csv_scanner/csv_reader_options.hpp)
- [src/include/duckdb/main/relation/materialized_relation.hpp](src/include/duckdb/main/relation/materialized_relation.hpp)
- [src/include/duckdb/parser/expression/star_expression.hpp](src/include/duckdb/parser/expression/star_expression.hpp)
- [src/include/duckdb/parser/parsed_expression.hpp](src/include/duckdb/parser/parsed_expression.hpp)
- [src/include/duckdb/parser/tableref/column_data_ref.hpp](src/include/duckdb/parser/tableref/column_data_ref.hpp)
- [src/include/duckdb/storage/serialization/create_info.json](src/include/duckdb/storage/serialization/create_info.json)
- [src/include/duckdb/storage/serialization/logical_operator.json](src/include/duckdb/storage/serialization/logical_operator.json)
- [src/include/duckdb/storage/serialization/nodes.json](src/include/duckdb/storage/serialization/nodes.json)
- [src/include/duckdb/storage/serialization/parsed_expression.json](src/include/duckdb/storage/serialization/parsed_expression.json)
- [src/include/duckdb/storage/serialization/query_node.json](src/include/duckdb/storage/serialization/query_node.json)
- [src/include/duckdb/storage/serialization/tableref.json](src/include/duckdb/storage/serialization/tableref.json)
- [src/main/relation/materialized_relation.cpp](src/main/relation/materialized_relation.cpp)
- [src/parser/expression/star_expression.cpp](src/parser/expression/star_expression.cpp)
- [src/parser/tableref/column_data_ref.cpp](src/parser/tableref/column_data_ref.cpp)
- [src/planner/binder/tableref/bind_column_data_ref.cpp](src/planner/binder/tableref/bind_column_data_ref.cpp)
- [src/storage/serialization/serialize_create_info.cpp](src/storage/serialization/serialize_create_info.cpp)
- [src/storage/serialization/serialize_logical_operator.cpp](src/storage/serialization/serialize_logical_operator.cpp)
- [src/storage/serialization/serialize_nodes.cpp](src/storage/serialization/serialize_nodes.cpp)
- [src/storage/serialization/serialize_parsed_expression.cpp](src/storage/serialization/serialize_parsed_expression.cpp)
- [src/storage/serialization/serialize_query_node.cpp](src/storage/serialization/serialize_query_node.cpp)
- [src/storage/serialization/serialize_result_modifier.cpp](src/storage/serialization/serialize_result_modifier.cpp)
- [src/storage/serialization/serialize_tableref.cpp](src/storage/serialization/serialize_tableref.cpp)

</details>



DuckDB’s serialization infrastructure converts internal structures—including logical operators, parsed expressions, table references, and catalog creation information—into serialized properties and reconstructs them during deserialization. The generated serialization code uses `Serializer` and `Deserializer`, and some properties are conditional on storage versions. [src/storage/serialization/serialize_logical_operator.cpp:15-25](), [src/storage/serialization/serialize_parsed_expression.cpp:12-30](), [src/storage/serialization/serialize_create_info.cpp:20-58]()

This page gives a high-level overview. For details, see [Generated Serializers](#15.1) for the JSON-schema-driven generator and serializer infrastructure, and [Plan and Expression Serialization](#15.2) for plan and expression handling and compatibility considerations. [scripts/generate_serialization.py:26-56]()

Sources: [src/storage/serialization/serialize_logical_operator.cpp:15-25](), [src/storage/serialization/serialize_parsed_expression.cpp:12-30](), [src/storage/serialization/serialize_create_info.cpp:20-58](), [scripts/generate_serialization.py:26-56]()

---

## 1. Generated Serializers Overview

DuckDB uses JSON specifications to describe serializable classes and their members. The `scripts/generate_serialization.py` script discovers JSON inputs and generates corresponding C++ files; the default targets include the core serialization definitions as well as Parquet and JSON extension definitions. [scripts/generate_serialization.py:26-56]()

Examples of generated files include `serialize_nodes.cpp`, `serialize_logical_operator.cpp`, and `serialize_create_info.cpp`. The generated source identifies itself as generator output and contains the `Serialize` and `Deserialize` implementations. [src/storage/serialization/serialize_nodes.cpp:1-7](), [src/storage/serialization/serialize_logical_operator.cpp:1-7](), [src/storage/serialization/serialize_create_info.cpp:1-7]()

### Code Generation Pipeline

```mermaid
graph TD
    Nodes["nodes.json"] --> Generator["scripts/generate_serialization.py"]
    Logical["logical_operator.json"] --> Generator
    CreateInfo["create_info.json"] --> Generator
    Parsed["parsed_expression.json"] --> Generator
    TableRef["tableref.json"] --> Generator
    Generator --> GeneratedNodes["serialize_nodes.cpp"]
    Generator --> GeneratedLogical["serialize_logical_operator.cpp"]
    Generator --> GeneratedCreateInfo["serialize_create_info.cpp"]
```

Sources: [scripts/generate_serialization.py:26-56](), [src/include/duckdb/storage/serialization/nodes.json:1-18](), [src/include/duckdb/storage/serialization/logical_operator.json:1-28](), [src/include/duckdb/storage/serialization/create_info.json:1-16](), [src/include/duckdb/storage/serialization/parsed_expression.json:1-20](), [src/storage/serialization/serialize_nodes.cpp:1-7](), [src/storage/serialization/serialize_logical_operator.cpp:1-7](), [src/storage/serialization/serialize_create_info.cpp:1-7]()

For details on schema properties, version flags, property IDs, and the serializer and stream abstractions, see [Generated Serializers](#15.1).

Sources: [scripts/generate_serialization.py:26-56]()

---

## 2. Plan and Expression Serialization Overview

Serialization covers multiple kinds of internal structures. `LogicalOperator` writes its type and children, while deserialization dispatches on the operator type to reconstruct a concrete operator. `ParsedExpression` similarly writes identifying properties and uses its expression class to choose the concrete expression type during deserialization. [src/storage/serialization/serialize_logical_operator.cpp:15-25](), [src/storage/serialization/serialize_parsed_expression.cpp:12-30]()

Catalog creation information is also serialized: `CreateInfo` writes common catalog properties and dispatches to concrete creation-info types during deserialization. The generated implementations use property identifiers and, for selected properties, `StorageVersion` conditions; the generator consults the serialization version map when processing version declarations. [src/storage/serialization/serialize_create_info.cpp:20-58](), [scripts/generate_serialization.py:59-72]()

### Plan Serialization Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        LogicalOperator["LogicalOperator"]
        ParsedExpression["ParsedExpression"]
        CreateInfo["CreateInfo"]
    end

    subgraph "SerializationFlow"
        Serialize["Serialize(Serializer)"]
        Deserialize["Deserialize(Deserializer)"]
    end

    subgraph "ReconstructedEntities"
        OperatorTree["LogicalOperator tree"]
        ExpressionTree["ParsedExpression tree"]
        CatalogInfo["CreateInfo"]
    end

    LogicalOperator --> Serialize
    ParsedExpression --> Serialize
    CreateInfo --> Serialize
    Serialize --> Deserialize
    Deserialize --> OperatorTree
    Deserialize --> ExpressionTree
    Deserialize --> CatalogInfo
```

Sources: [src/storage/serialization/serialize_logical_operator.cpp:15-25](), [src/storage/serialization/serialize_parsed_expression.cpp:12-30](), [src/storage/serialization/serialize_create_info.cpp:20-58]()

For details on logical operators, bound expressions, function invocations, the `serialized_plans` test corpus, and backward-compatibility considerations, see [Plan and Expression Serialization](#15.2).

Sources: [src/storage/serialization/serialize_logical_operator.cpp:15-25](), [src/storage/serialization/serialize_parsed_expression.cpp:12-30]()

---

