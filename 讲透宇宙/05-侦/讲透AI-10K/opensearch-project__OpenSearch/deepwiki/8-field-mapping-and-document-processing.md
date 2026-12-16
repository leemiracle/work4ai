<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 8 Field Mapping and Document Processing · fetched 2026-11-19 -->

# Field Mapping and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/src/main/java/org/opensearch/core/common/io/stream/StreamInput.java](libs/core/src/main/java/org/opensearch/core/common/io/stream/StreamInput.java)
- [libs/core/src/main/java/org/opensearch/core/xcontent/AbstractXContentParser.java](libs/core/src/main/java/org/opensearch/core/xcontent/AbstractXContentParser.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/XContentConstraints.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/XContentConstraints.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/cbor/CborXContent.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/cbor/CborXContent.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContent.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContent.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContentGenerator.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContentGenerator.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContentParser.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/json/JsonXContentParser.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/smile/SmileXContent.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/smile/SmileXContent.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/yaml/YamlXContent.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/yaml/YamlXContent.java)
- [libs/x-content/src/main/java/org/opensearch/common/xcontent/yaml/YamlXContentParser.java](libs/x-content/src/main/java/org/opensearch/common/xcontent/yaml/YamlXContentParser.java)
- [libs/x-content/src/test/java/org/opensearch/common/xcontent/XContentParserTests.java](libs/x-content/src/test/java/org/opensearch/common/xcontent/XContentParserTests.java)
- [modules/mapper-extras/src/javaRestTest/java/org/opensearch/index/mapper/ScaledFloatDerivedSourceIT.java](modules/mapper-extras/src/javaRestTest/java/org/opensearch/index/mapper/ScaledFloatDerivedSourceIT.java)
- [rest-api-spec/src/main/resources/rest-api-spec/test/index/110_strict_allow_templates.yml](rest-api-spec/src/main/resources/rest-api-spec/test/index/110_strict_allow_templates.yml)
- [rest-api-spec/src/main/resources/rest-api-spec/test/index/111_false_allow_templates.yml](rest-api-spec/src/main/resources/rest-api-spec/test/index/111_false_allow_templates.yml)
- [rest-api-spec/src/main/resources/rest-api-spec/test/indices.put_mapping/all_path_options.yml](rest-api-spec/src/main/resources/rest-api-spec/test/indices.put_mapping/all_path_options.yml)
- [server/src/internalClusterTest/java/org/opensearch/index/mapper/StarTreeMapperIT.java](server/src/internalClusterTest/java/org/opensearch/index/mapper/StarTreeMapperIT.java)
- [server/src/main/java/org/opensearch/index/compositeindex/CompositeIndexSettings.java](server/src/main/java/org/opensearch/index/compositeindex/CompositeIndexSettings.java)
- [server/src/main/java/org/opensearch/index/compositeindex/datacube/MetricStat.java](server/src/main/java/org/opensearch/index/compositeindex/datacube/MetricStat.java)
- [server/src/main/java/org/opensearch/index/compositeindex/datacube/startree/StarTreeIndexSettings.java](server/src/main/java/org/opensearch/index/compositeindex/datacube/startree/StarTreeIndexSettings.java)
- [server/src/main/java/org/opensearch/index/compositeindex/datacube/startree/StarTreeValidator.java](server/src/main/java/org/opensearch/index/compositeindex/datacube/startree/StarTreeValidator.java)
- [server/src/main/java/org/opensearch/index/mapper/DocumentParser.java](server/src/main/java/org/opensearch/index/mapper/DocumentParser.java)
- [server/src/main/java/org/opensearch/index/mapper/DynamicProperty.java](server/src/main/java/org/opensearch/index/mapper/DynamicProperty.java)
- [server/src/main/java/org/opensearch/index/mapper/DynamicPropertyFieldTypeResolver.java](server/src/main/java/org/opensearch/index/mapper/DynamicPropertyFieldTypeResolver.java)
- [server/src/main/java/org/opensearch/index/mapper/DynamicTemplate.java](server/src/main/java/org/opensearch/index/mapper/DynamicTemplate.java)
- [server/src/main/java/org/opensearch/index/mapper/FieldMapper.java](server/src/main/java/org/opensearch/index/mapper/FieldMapper.java)
- [server/src/main/java/org/opensearch/index/mapper/FieldTypeLookup.java](server/src/main/java/org/opensearch/index/mapper/FieldTypeLookup.java)
- [server/src/main/java/org/opensearch/index/mapper/LuceneFieldTracker.java](server/src/main/java/org/opensearch/index/mapper/LuceneFieldTracker.java)
- [server/src/main/java/org/opensearch/index/mapper/MapperService.java](server/src/main/java/org/opensearch/index/mapper/MapperService.java)
- [server/src/main/java/org/opensearch/index/mapper/MappingLookup.java](server/src/main/java/org/opensearch/index/mapper/MappingLookup.java)
- [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java](server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java)
- [server/src/main/java/org/opensearch/index/mapper/ParseContext.java](server/src/main/java/org/opensearch/index/mapper/ParseContext.java)
- [server/src/main/java/org/opensearch/index/mapper/RootObjectMapper.java](server/src/main/java/org/opensearch/index/mapper/RootObjectMapper.java)
- [server/src/main/java/org/opensearch/index/mapper/StarTreeMapper.java](server/src/main/java/org/opensearch/index/mapper/StarTreeMapper.java)
- [server/src/main/java/org/opensearch/index/mapper/StrictDynamicMappingException.java](server/src/main/java/org/opensearch/index/mapper/StrictDynamicMappingException.java)
- [server/src/test/java/org/opensearch/cluster/metadata/TranslogFlushIntervalSettingsTests.java](server/src/test/java/org/opensearch/cluster/metadata/TranslogFlushIntervalSettingsTests.java)
- [server/src/test/java/org/opensearch/common/io/stream/StreamInputMaxDepthTests.java](server/src/test/java/org/opensearch/common/io/stream/StreamInputMaxDepthTests.java)
- [server/src/test/java/org/opensearch/common/xcontent/XContentParserMaxDepthTests.java](server/src/test/java/org/opensearch/common/xcontent/XContentParserMaxDepthTests.java)
- [server/src/test/java/org/opensearch/index/codec/composite912/datacube/startree/AbstractStarTreeDVFormatTests.java](server/src/test/java/org/opensearch/index/codec/composite912/datacube/startree/AbstractStarTreeDVFormatTests.java)
- [server/src/test/java/org/opensearch/index/mapper/CopyToMapperTests.java](server/src/test/java/org/opensearch/index/mapper/CopyToMapperTests.java)
- [server/src/test/java/org/opensearch/index/mapper/DocumentParserTests.java](server/src/test/java/org/opensearch/index/mapper/DocumentParserTests.java)
- [server/src/test/java/org/opensearch/index/mapper/DynamicMappingTests.java](server/src/test/java/org/opensearch/index/mapper/DynamicMappingTests.java)
- [server/src/test/java/org/opensearch/index/mapper/DynamicTemplateTests.java](server/src/test/java/org/opensearch/index/mapper/DynamicTemplateTests.java)
- [server/src/test/java/org/opensearch/index/mapper/MapperServiceTests.java](server/src/test/java/org/opensearch/index/mapper/MapperServiceTests.java)
- [server/src/test/java/org/opensearch/index/mapper/ObjectMapperTests.java](server/src/test/java/org/opensearch/index/mapper/ObjectMapperTests.java)
- [server/src/test/java/org/opensearch/index/mapper/ParametrizedMapperTests.java](server/src/test/java/org/opensearch/index/mapper/ParametrizedMapperTests.java)
- [server/src/test/java/org/opensearch/index/mapper/StarTreeMapperTests.java](server/src/test/java/org/opensearch/index/mapper/StarTreeMapperTests.java)

</details>



Field mapping and document processing form the core of how OpenSearch transforms raw JSON input into structured Lucene indices. This subsystem defines the schema (mappings), parses incoming documents, and translates high-level query DSL into low-level Lucene queries based on specific field types.

## Document Parsing and Object Mapping

Document processing begins with the `DocumentParser`, which orchestrates the transformation of a `SourceToParse` into a `ParsedDocument` [server/src/main/java/org/opensearch/index/mapper/DocumentParser.java:89-122](). The parser traverses the JSON structure using an `XContentParser` and manages state via an `InternalParseContext` [server/src/main/java/org/opensearch/index/mapper/DocumentParser.java:96-107](). It utilizes `ObjectMapper` and `RootObjectMapper` to handle nested or hierarchical data structures [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java:69-100]().

The framework supports **dynamic mapping**, where the system automatically creates new field mappers when encountering previously unknown keys. This behavior is controlled by the `Dynamic` enum (values: `TRUE`, `FALSE`, `STRICT`, `STRICT_ALLOW_TEMPLATES`, `FALSE_ALLOW_TEMPLATES`) at the object level [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java:93-99](). Recent updates also include `dynamic_properties`, which allow matching patterns to create Lucene fields independently of the OpenSearch mapping state via a `LuceneFieldTracker` [server/src/main/java/org/opensearch/index/mapper/MapperService.java:158-166]().

### Document Ingestion Flow

The following diagram illustrates the relationship between the parsing logic and the mapping hierarchy:

**Document Parsing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["JSON Document"]
        Schema["Index Mapping"]
    end

    subgraph "Code Entity Space"
        DP["DocumentParser"]
        ROM["RootObjectMapper"]
        OM["ObjectMapper"]
        FM["FieldMapper"]
        PC["ParseContext.InternalParseContext"]
        XCP["XContentParser"]
        ML["MappingLookup"]
    end

    Input --> XCP
    XCP --> DP
    Schema --> ML
    ML --> ROM
    DP --> PC
    PC --> ROM
    ROM --> OM
    OM --> FM
    FM --> Lucene["Lucene Document/Fields"]
```
Sources: [server/src/main/java/org/opensearch/index/mapper/DocumentParser.java:77-122](), [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java:69-100](), [server/src/main/java/org/opensearch/index/mapper/MapperService.java:158-166]()

For details on the parsing pipeline and dynamic mapping, see [Document Parser and Object Mapping](#8.1).

## Field Types and Mapper Framework

Every field in an OpenSearch index is managed by a specific `FieldMapper`. The mapper defines how data is indexed (inverted index, BKD trees), stored, and whether it supports `doc_values` for sorting and aggregations [server/src/main/java/org/opensearch/index/mapper/FieldMapper.java:73-96]().

### Core Field Mappers

| Field Type | Class | Primary Characteristics |
| :--- | :--- | :--- |
| **Keyword** | `KeywordFieldMapper` | Indexes strings as-is for exact matches. Supports `normalizer` [server/src/test/java/org/opensearch/index/mapper/MapperServiceTests.java:54-54](). |
| **Numeric** | `NumberFieldMapper` | Handles numeric types (long, integer, date, etc.) for range queries [server/src/test/java/org/opensearch/index/mapper/MapperServiceTests.java:56-56](). |
| **Object** | `ObjectMapper` | Handles JSON objects and hierarchical structures [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java:69-74](). |
| **Nested** | `ObjectMapper` (Nested) | Specialized object mapper that indexes sub-documents as separate Lucene documents [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java:107-127](). |
| **Star-Tree** | `StarTreeMapper` | Specialized mapper for composite indices and pre-aggregated data cubes [server/src/main/java/org/opensearch/index/mapper/StarTreeMapper.java:47-56](). |

### Query Integration

Field mappers translate high-level Query Builders into Lucene `Query` objects via the `MappedFieldType` interface. The `MapperService` provides a centralized point to retrieve these field types and handle mapping merges [server/src/main/java/org/opensearch/index/mapper/MapperService.java:100-127]().

**Query Translation Bridge**
```mermaid
graph LR
    subgraph "Query Space"
        QB["QueryBuilder (e.g., TermQueryBuilder)"]
    end

    subgraph "Mapping Space"
        MS["MapperService"]
        KFT["KeywordFieldType"]
        NFT["NumberFieldType"]
    end

    subgraph "Lucene Space"
        TQ["Lucene TermQuery"]
        IPR["Lucene IndexPointInSetQuery"]
    end

    QB --> MS
    MS -->|lookup| KFT
    MS -->|lookup| NFT
    KFT -->|termQuery| TQ
    NFT -->|pointRangeQuery| IPR
```
Sources: [server/src/main/java/org/opensearch/index/mapper/MapperService.java:100-127](), [server/src/test/java/org/opensearch/index/mapper/MapperServiceTests.java:54-57]()

For details on specific field implementations and their integration with the query shard context, see [Field Types and Query Integration](#8.2).

## Advanced Mapping Features

OpenSearch includes specialized mappers and optimizations for modern workloads:
*   **Star-Tree Indexing**: Integrates with `StarTreeIndexSettings` to manage pre-aggregated data cubes within the mapping framework. It defines `ordered_dimensions` and `metrics` for optimized aggregation performance [server/src/main/java/org/opensearch/index/mapper/StarTreeMapper.java:48-56]().
*   **Total Fields Limit**: The `MapperService` enforces `index.mapping.total_fields.limit` (default 1000) to prevent "mapping explosion" [server/src/main/java/org/opensearch/index/mapper/MapperService.java:145-151]().
*   **Lucene Field Limit**: A separate limit, `index.mapping.dynamic_properties.lucene_field.limit` (default 10,000), caps the number of Lucene fields created by dynamic property matching to protect heap usage [server/src/main/java/org/opensearch/index/mapper/MapperService.java:160-166]().
*   **Depth and Constraint Limits**: To prevent resource exhaustion during parsing, the system enforces `index.mapping.depth.limit` [server/src/main/java/org/opensearch/index/mapper/MapperService.java:167-172]() and checks against `XContentConstraints` for maximum string lengths and nesting depth [libs/x-content/src/main/java/org/opensearch/common/xcontent/XContentConstraints.java:23-40]().

Sources:
* [server/src/main/java/org/opensearch/index/mapper/DocumentParser.java]()
* [server/src/main/java/org/opensearch/index/mapper/MapperService.java]()
* [server/src/main/java/org/opensearch/index/mapper/ObjectMapper.java]()
* [server/src/main/java/org/opensearch/index/mapper/StarTreeMapper.java]()
* [server/src/main/java/org/opensearch/index/mapper/FieldMapper.java]()

---

