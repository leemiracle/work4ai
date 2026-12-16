<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 5 JVM Packages · fetched 2026-11-19 -->

# JVM Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/README.md](jvm-packages/README.md)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkMLlibPipeline.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkMLlibPipeline.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkTraining.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkTraining.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/java/example/flink/DistTrainWithFlinkExampleTest.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/java/example/flink/DistTrainWithFlinkExampleTest.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlinkSuite.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlinkSuite.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkExamplesTest.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkExamplesTest.scala)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)

</details>



XGBoost JVM Packages provide Java, Scala, and other JVM language interfaces to XGBoost's core C++ implementation. These packages enable JVM developers to leverage XGBoost's powerful gradient boosting capabilities directly within JVM-based applications and frameworks. Additionally, they offer specialized integration with popular distributed computing frameworks such as Apache Spark and Apache Flink [jvm-packages/README.md:10-17]().

Sources: [jvm-packages/README.md:1-17](), [jvm-packages/pom.xml:1-42]()

## Package Structure

The XGBoost JVM ecosystem consists of several Maven modules, each serving a specific purpose within the distributed data processing landscape.

1.  **xgboost4j** - Core Java/Scala interface to XGBoost [jvm-packages/xgboost4j/pom.xml:11-14]().
2.  **xgboost4j-spark** - XGBoost integration with Apache Spark [jvm-packages/xgboost4j-spark/pom.xml:11-12]().
3.  **xgboost4j-flink** - XGBoost integration with Apache Flink [jvm-packages/xgboost4j-flink/pom.xml:12-14]().
4.  **xgboost4j-spark-gpu** - GPU-accelerated XGBoost for Spark [jvm-packages/xgboost4j-spark-gpu/pom.xml:11-15]().
5.  **xgboost4j-example** - Example applications using the above packages [jvm-packages/xgboost4j-example/pom.xml:11-14]().

### JVM Package Structure and Dependencies

```mermaid
graph TD
    Root["xgboost-jvm_2.12<br/>Root Maven project"] 
    XGB4J["xgboost4j_2.12<br/>Core Java/Scala interface"]
    XGB4JSpark["xgboost4j-spark_2.12<br/>Spark integration"]
    XGB4JFlink["xgboost4j-flink_2.12<br/>Flink integration"]
    XGB4JSparkGPU["xgboost4j-spark-gpu_2.12<br/>GPU-accelerated Spark"]
    XGB4JExample["xgboost4j-example_2.12<br/>Example applications"]
    
    Root --> XGB4J
    Root --> XGB4JSpark
    Root --> XGB4JFlink
    Root --> XGB4JSparkGPU
    Root --> XGB4JExample
    
    XGB4J --> XGB4JSpark
    XGB4J --> XGB4JFlink
    XGB4J --> XGB4JSparkGPU
    XGB4JSpark --> XGB4JExample
    XGB4JFlink --> XGB4JExample
    XGB4JSpark --> XGB4JSparkGPU
```

Sources: [jvm-packages/pom.xml:93-137](), [jvm-packages/xgboost4j/pom.xml:6-12](), [jvm-packages/xgboost4j-spark/pom.xml:6-12](), [jvm-packages/xgboost4j-flink/pom.xml:6-14](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:6-12](), [jvm-packages/xgboost4j-example/pom.xml:6-14]()

## XGBoost4J Core

XGBoost4J is the foundational module that provides the core Java/Scala API for XGBoost. It serves as a bridge between the native C++ implementation and the JVM, using JNI (Java Native Interface) for communication.

### Architecture: Core C++ to JVM Integration

```mermaid
graph TD
    subgraph "Native Layer"
        CoreCPP["XGBoost C++ Core"]
        CAPI["C API"]
    end
    
    subgraph "JNI Bridge"
        JNI["JNI Layer<br/>create_jni.py"]
    end
    
    subgraph "Java Layer"
        JavaAPI["Java Native Methods"]
        ScalaAPI["Scala API Wrappers"]
    end
    
    CoreCPP --> CAPI
    CAPI --> JNI
    JNI --> JavaAPI
    JavaAPI --> ScalaAPI
```

The XGBoost4J module manages native library lifecycle and provides the essential `Booster` and `DMatrix` abstractions to the JVM [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:24-24](). It uses `create_jni.py` during the `generate-sources` phase to produce the necessary native bindings [jvm-packages/xgboost4j/pom.xml:83-115]().

For details on Maven structure and JNI generation, see [Build and Module Architecture](#5.1).

Sources: [jvm-packages/xgboost4j/pom.xml:16-115](), [jvm-packages/pom.xml:104-105]()

## Spark and Flink Integration

The JVM ecosystem provides high-level wrappers for distributed processing frameworks, allowing XGBoost to run as a stage in a larger data pipeline.

### XGBoost Framework Integration Architecture

```mermaid
graph TD
    subgraph "Framework Adapters"
        XGB4JSpark["xgboost4j-spark<br/>ml.dmlc.xgboost4j.scala.spark"]
        XGB4JFlink["xgboost4j-flink<br/>ml.dmlc.xgboost4j.java.flink"]
    end
    
    subgraph "Distributed Engines"
        Spark["Apache Spark<br/>RDD/DataFrame"]
        Flink["Apache Flink<br/>DataSet"]
    end
    
    XGB4JSpark -- "wraps" --> Spark
    XGB4JFlink -- "wraps" --> Flink
    
    XGB4JSpark -- "uses" --> XGB4J["xgboost4j core"]
    XGB4JFlink -- "uses" --> XGB4J
```

*   **Spark Integration**: Provides `XGBoostClassifier` and `XGBoostRegressor` compatible with Spark MLlib [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:112-114](). It supports advanced features like stage-level scheduling for GPU resources [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:31-79]().
*   **Flink Integration**: Enables training on Flink `DataSet` and inference via `XGBoostModel` [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala:27-27]().

For details on shading, GPU support, and distributed training, see [Spark and Flink Integration](#5.2).

Sources: [jvm-packages/xgboost4j-spark/pom.xml:58-82](), [jvm-packages/xgboost4j-flink/pom.xml:42-63](), [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala:89-90]()

## Build Profiles and Configuration

The JVM build is highly configurable via Maven profiles to support different environments (CPU vs GPU) and release stages [jvm-packages/pom.xml:96-121]().

| Profile | Description | Key Properties |
|---------|-------------|----------------|
| `default` | Standard CPU build | `use.cuda=OFF` [jvm-packages/pom.xml:97-109]() |
| `gpu` | CUDA-enabled build | `use.cuda=ON` [jvm-packages/pom.xml:111-121]() |
| `release` | Production deployment | Native jar packaging [jvm-packages/pom.xml:139-160]() |

Sources: [jvm-packages/pom.xml:43-68](), [jvm-packages/pom.xml:96-140]()

## Version Information

The current version of XGBoost JVM packages is `3.3.0-SNAPSHOT`, which tracks the core XGBoost development version [jvm-packages/pom.xml:9](), [include/xgboost/version_config.h:7-9]().

Sources: [jvm-packages/pom.xml:9](), [include/xgboost/version_config.h:7-9](), [python-package/xgboost/VERSION:1]()

---

