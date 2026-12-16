<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 11 Parquet, Columnar Execution, and Variant Type · fetched 2026-11-19 -->

# Parquet, Columnar Execution, and Variant Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/variant/src/main/java/org/apache/spark/types/variant/ShreddingUtils.java](common/variant/src/main/java/org/apache/spark/types/variant/ShreddingUtils.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/Variant.java](common/variant/src/main/java/org/apache/spark/types/variant/Variant.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantBuilder.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantBuilder.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantSchema.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantSchema.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantShreddingWriter.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantShreddingWriter.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantUtil.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantUtil.java)
- [python/docs/source/reference/pyspark.sql/functions.rst](python/docs/source/reference/pyspark.sql/functions.rst)
- [python/pyspark/ml/tests/connect/test_connect_function.py](python/pyspark/ml/tests/connect/test_connect_function.py)
- [python/pyspark/sql/classic/__init__.py](python/pyspark/sql/classic/__init__.py)
- [python/pyspark/sql/connect/functions/builtin.py](python/pyspark/sql/connect/functions/builtin.py)
- [python/pyspark/sql/functions/__init__.py](python/pyspark/sql/functions/__init__.py)
- [python/pyspark/sql/functions/builtin.py](python/pyspark/sql/functions/builtin.py)
- [python/pyspark/sql/pandas/map_ops.py](python/pyspark/sql/pandas/map_ops.py)
- [python/pyspark/sql/tests/connect/client/test_reattach.py](python/pyspark/sql/tests/connect/client/test_reattach.py)
- [python/pyspark/sql/tests/connect/test_connect_function.py](python/pyspark/sql/tests/connect/test_connect_function.py)
- [python/pyspark/sql/tests/test_functions.py](python/pyspark/sql/tests/test_functions.py)
- [sql/api/src/main/scala/org/apache/spark/sql/functions.scala](sql/api/src/main/scala/org/apache/spark/sql/functions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/FunctionRegistry.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/FunctionRegistry.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtils.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtils.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtilsSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtilsSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionSuite.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/PlanGenerationTestSuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/PlanGenerationTestSuite.scala)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_is_variant_null.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_is_variant_null.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_parse_json.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_parse_json.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant_agg.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant_agg.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_try_parse_json.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_try_parse_json.explain)
- [sql/core/benchmarks/ParquetVectorUpdaterBenchmark-jdk21-results.txt](sql/core/benchmarks/ParquetVectorUpdaterBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/ParquetVectorUpdaterBenchmark-jdk25-results.txt](sql/core/benchmarks/ParquetVectorUpdaterBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/ParquetVectorUpdaterBenchmark-results.txt](sql/core/benchmarks/ParquetVectorUpdaterBenchmark-results.txt)
- [sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-jdk21-results.txt](sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-jdk25-results.txt](sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-results.txt](sql/core/benchmarks/VectorizedByteStreamSplitReaderBenchmark-results.txt)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetColumnVector.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetColumnVector.java)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterFactory.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterFactory.java)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedByteStreamSplitValuesReader.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedByteStreamSplitValuesReader.java)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedColumnReader.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedColumnReader.java)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedPlainValuesReader.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedPlainValuesReader.java)
- [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedValuesReader.java](sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedValuesReader.java)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/SchemaMergeUtils.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/SchemaMergeUtils.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetFileFormat.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetFileFormat.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetReadSupport.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetReadSupport.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowConverter.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowConverter.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaConverter.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaConverter.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetUtils.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetUtils.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetWriteSupport.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetWriteSupport.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/SparkShreddingUtils.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/SparkShreddingUtils.scala)
- [sql/core/src/test/resources/sql-functions/sql-expression-schema.md](sql/core/src/test/resources/sql-functions/sql-expression-schema.md)
- [sql/core/src/test/scala/org/apache/spark/sql/TimeFunctionsSuiteBase.scala](sql/core/src/test/scala/org/apache/spark/sql/TimeFunctionsSuiteBase.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantEndToEndSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantEndToEndSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantShreddingSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantShreddingSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantWriteShreddingSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantWriteShreddingSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetIOSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetIOSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetQuerySuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetQuerySuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRebaseDatetimeSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRebaseDatetimeSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowIndexSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowIndexSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetTypeWideningSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetTypeWideningSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVariantShreddingSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVariantShreddingSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterBenchmark.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterBenchmark.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterSuite.scala)
- [sql/hive/src/test/scala/org/apache/spark/sql/hive/HiveParquetSuite.scala](sql/hive/src/test/scala/org/apache/spark/sql/hive/HiveParquetSuite.scala)

</details>



This page provides a high-level overview of Spark's integration with the Apache Parquet file format, its vectorized columnar execution engine, the `Variant` data type for semi-structured data, and in-memory columnar caching. These components are foundational in enabling Spark SQL to efficiently process both structured and semi-structured data with high performance and schema flexibility.

---

## Parquet Integration and Vectorized Reading

Apache Spark includes deep integration with the Apache Parquet columnar storage file format, leveraging vectorized processing to speed up data reading and improve memory efficiency.

- **Schema Conversion**  
  Spark converts Parquet schemas (`MessageType`) into Catalyst’s internal schema representation (`StructType`) via converters like `ParquetToSparkSchemaConverter`. This mapping includes handling Parquet logical types such as `INT96`, `DECIMAL`, and `TIMESTAMP`, ensuring accurate type representation in Spark SQL [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaConverter.scala:57-101]().

- **Vectorized Columnar Execution**  
  Instead of iterating row-by-row, Spark reads data in batches by using `WritableColumnVector` implementations for storing a batch of column values contiguously in memory. `OnHeapColumnVector` stores data in JVM heap memory, whereas `OffHeapColumnVector` uses memory off the JVM heap for better performance under some workloads [sql/core/src/main/java/org/apache/spark/sql/execution/vectorized/OnHeapColumnVector.java:31-56](). This greatly reduces CPU overhead during deserialization and improves cache locality.

- **Data Reading Pipeline**  
  The `ParquetFileFormat` initiates Parquet data input, calls the `VectorizedColumnReader` to parse Parquet data pages, which use `ParquetVectorUpdaterFactory` to populate column vectors with decoded values. This pipeline efficiently handles type widening, timestamp rebase, and other legacy compatibility issues [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowConverter.scala:140-156](), [sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterFactory.java:73-124]().

For details, see [Parquet Integration and Vectorized Reading](#11.1).

### Parquet Vectorization Flow

```mermaid
graph TD
    subgraph "Parquet File Space"
        P_FILE["Parquet File"]
        P_PAGE["Data Page (Columnar)"]
    end

    subgraph "Spark Execution Space (Code Entities)"
        P_FORMAT["ParquetFileFormat"]
        V_READER["VectorizedColumnReader"]
        V_UPDATER["ParquetVectorUpdaterFactory"]
        C_VECTOR["OnHeapColumnVector / OffHeapColumnVector"]
    end

    P_FILE --> P_FORMAT
    P_FORMAT --> V_READER
    P_PAGE --> V_READER
    V_READER --> V_UPDATER
    V_UPDATER --> C_VECTOR
    C_VECTOR -->|"InternalRow Batch"| PLAN_EXEC["SparkPlan Execution"]
```

Sources:  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaConverter.scala:57-101](),  
[sql/core/src/main/java/org/apache/spark/sql/execution/vectorized/OnHeapColumnVector.java:31-56](),  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowConverter.scala:140-156](),  
[sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterFactory.java:73-124](),  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetFileFormat.scala]()  

---

## Variant Type and Semi-Structured Data

The `Variant` type is a core feature for handling semi-structured and schema-flexible data, such as JSON, within Spark SQL. It provides a performant binary format for storage and expression evaluation.

- **Binary Format and Representation**  
  `VariantVal` represents a Variant value as two compact byte arrays: one for the value data and one for metadata like dictionary-encoded keys. This design allows highly efficient serialization and deserialization, supporting fast query execution on semi-structured data [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala:43-45]().

- **Expressions for Parsing and Access**  
  Expressions like `ParseJson` transform JSON strings into `VariantType` objects in Catalyst. The `VariantGet` expression extracts nested values using JSONPath-like syntax, enabling direct access without full deserialization [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala:55-78]().

- **Shredding for Parquet Storage**  
  To improve query performance on Variant columns stored in Parquet, Spark supports "shredding," a mechanism where common nested sub-fields are extracted into dedicated top-level Parquet columns. This is implemented in utilities such as `SparkShreddingUtils`, and writing is handled by `VariantShreddingWriter`. Shredding enables pruning and predicate pushdown on nested data more efficiently [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/SparkShreddingUtils.scala:38-59](), [common/variant/src/main/java/org/apache/spark/types/variant/VariantShreddingWriter.java]().

For details, see [Variant Type and Semi-Structured Data](#11.2).

### Variant Data Lifecycle

```mermaid
graph LR
    subgraph "Natural Language Space"
        JSON["JSON String"]
        PATH["JSON Path ($.a.b)"]
    end

    subgraph "Code Entity Space"
        P_JSON["ParseJson Expression"]
        V_VAL["VariantVal (Binary)"]
        V_GET["VariantGet Expression"]
        S_UTILS["SparkShreddingUtils"]
        P_WRITE["ParquetWriteSupport"]
    end

    JSON --> P_JSON
    P_JSON --> V_VAL
    V_VAL --> V_GET
    PATH --> V_GET
    V_VAL --> S_UTILS
    S_UTILS --> P_WRITE
    P_WRITE -->|"Shredded Columns"| PARQUET["Parquet File"]
```

Sources:  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala:55-72](),  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/SparkShreddingUtils.scala:18-59](),  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetWriteSupport.scala](),  
[common/variant/src/main/java/org/apache/spark/types/variant/VariantShreddingWriter.java]()  

---

## In-Memory Columnar Caching

Although this page focuses mainly on Parquet and Variant, it is important to note the use of in-memory columnar caching in Spark as an optimization technique. Caching data in a columnar format aligns well with Spark’s vectorized execution model and SIMD optimizations, improving CPU efficiency during query execution downstream.

The column vectors (`OnHeapColumnVector`, `OffHeapColumnVector`) used in caching share the same underlying data structures as the ones populated by Parquet readers, enabling seamless operability and efficient memory usage across IO and compute stages.

---

## Key Components and APIs Overview

| Component               | Role                                                    | Primary Files/Classes                                           |
|------------------------|---------------------------------------------------------|----------------------------------------------------------------|
| **ParquetFileFormat**    | Entry point for reading/writing Parquet files           | `ParquetFileFormat.scala`                                      |
| **ParquetSchemaConverter** | Schema translation between Parquet and Spark internal types | `ParquetSchemaConverter.scala`                                |
| **ParquetRowConverter** | Conversion from Parquet row data to Spark internal rows | `ParquetRowConverter.scala`                                    |
| **VectorizedColumnReader** | Batch column reading from Parquet pages                  | `VectorizedColumnReader.java`                                  |
| **ParquetVectorUpdaterFactory** | Creates vector updaters to decode and write columns     | `ParquetVectorUpdaterFactory.java`                            |
| **OnHeapColumnVector / OffHeapColumnVector** | In-memory columnar batch storage                        | `OnHeapColumnVector.java`, `OffHeapColumnVector.java`          |
| **VariantType / VariantVal** | Binary representation of semi-structured data            | `variantExpressions.scala`, `VariantVal` (unsafe types)       |
| **ParseJson / VariantGet Expressions** | Parsing and querying Variant data                       | `variantExpressions.scala`                                     |
| **SparkShreddingUtils / VariantShreddingWriter** | Mechanisms to optimize Variant column storage            | `SparkShreddingUtils.scala`, `VariantShreddingWriter.java`    |
| **ParquetWriteSupport** | Supports writing complex and shredded Variant data to Parquet | `ParquetWriteSupport.scala`                                    |

This modular design allows Spark to efficiently read, process, and write structured and semi-structured datasets with excellent performance and flexibility.

Sources:  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetFileFormat.scala]()  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetSchemaConverter.scala]()  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetRowConverter.scala]()  
[sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/VectorizedColumnReader.java]()  
[sql/core/src/main/java/org/apache/spark/sql/execution/datasources/parquet/ParquetVectorUpdaterFactory.java]()  
[sql/core/src/main/java/org/apache/spark/sql/execution/vectorized/OnHeapColumnVector.java:31-56]()  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala]()  
[common/variant/src/main/java/org/apache/spark/types/variant/VariantBuilder.java]()  
[common/variant/src/main/java/org/apache/spark/types/variant/VariantUtil.java]()  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/SparkShreddingUtils.scala]()  
[common/variant/src/main/java/org/apache/spark/types/variant/VariantShreddingWriter.java]()  
[sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/parquet/ParquetWriteSupport.scala]()  

---

This concludes the high-level overview of Parquet integration, vectorized columnar execution, and the Variant semi-structured data type in Spark SQL. For in-depth technical details and implementation, please consult the child pages:

- [Parquet Integration and Vectorized Reading](#11.1)  
- [Variant Type and Semi-Structured Data](#11.2)

---

