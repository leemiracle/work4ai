<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 8 MLlib and Machine Learning · fetched 2026-11-19 -->

# MLlib and Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Estimator](mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Estimator)
- [mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Transformer](mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Transformer)
- [mllib/src/main/scala/org/apache/spark/ml/Estimator.scala](mllib/src/main/scala/org/apache/spark/ml/Estimator.scala)
- [mllib/src/main/scala/org/apache/spark/ml/Model.scala](mllib/src/main/scala/org/apache/spark/ml/Model.scala)
- [mllib/src/main/scala/org/apache/spark/ml/classification/DecisionTreeClassifier.scala](mllib/src/main/scala/org/apache/spark/ml/classification/DecisionTreeClassifier.scala)
- [mllib/src/main/scala/org/apache/spark/ml/classification/GBTClassifier.scala](mllib/src/main/scala/org/apache/spark/ml/classification/GBTClassifier.scala)
- [mllib/src/main/scala/org/apache/spark/ml/classification/RandomForestClassifier.scala](mllib/src/main/scala/org/apache/spark/ml/classification/RandomForestClassifier.scala)
- [mllib/src/main/scala/org/apache/spark/ml/clustering/PowerIterationClustering.scala](mllib/src/main/scala/org/apache/spark/ml/clustering/PowerIterationClustering.scala)
- [mllib/src/main/scala/org/apache/spark/ml/fpm/FPGrowth.scala](mllib/src/main/scala/org/apache/spark/ml/fpm/FPGrowth.scala)
- [mllib/src/main/scala/org/apache/spark/ml/fpm/PrefixSpan.scala](mllib/src/main/scala/org/apache/spark/ml/fpm/PrefixSpan.scala)
- [mllib/src/main/scala/org/apache/spark/ml/regression/DecisionTreeRegressor.scala](mllib/src/main/scala/org/apache/spark/ml/regression/DecisionTreeRegressor.scala)
- [mllib/src/main/scala/org/apache/spark/ml/regression/GBTRegressor.scala](mllib/src/main/scala/org/apache/spark/ml/regression/GBTRegressor.scala)
- [mllib/src/main/scala/org/apache/spark/ml/regression/RandomForestRegressor.scala](mllib/src/main/scala/org/apache/spark/ml/regression/RandomForestRegressor.scala)
- [mllib/src/main/scala/org/apache/spark/ml/stat/ANOVATest.scala](mllib/src/main/scala/org/apache/spark/ml/stat/ANOVATest.scala)
- [mllib/src/main/scala/org/apache/spark/ml/stat/ChiSquareTest.scala](mllib/src/main/scala/org/apache/spark/ml/stat/ChiSquareTest.scala)
- [mllib/src/main/scala/org/apache/spark/ml/stat/Correlation.scala](mllib/src/main/scala/org/apache/spark/ml/stat/Correlation.scala)
- [mllib/src/main/scala/org/apache/spark/ml/stat/FValueTest.scala](mllib/src/main/scala/org/apache/spark/ml/stat/FValueTest.scala)
- [mllib/src/main/scala/org/apache/spark/ml/stat/KolmogorovSmirnovTest.scala](mllib/src/main/scala/org/apache/spark/ml/stat/KolmogorovSmirnovTest.scala)
- [mllib/src/main/scala/org/apache/spark/ml/tree/impl/GradientBoostedTrees.scala](mllib/src/main/scala/org/apache/spark/ml/tree/impl/GradientBoostedTrees.scala)
- [mllib/src/main/scala/org/apache/spark/ml/tree/impl/RandomForest.scala](mllib/src/main/scala/org/apache/spark/ml/tree/impl/RandomForest.scala)
- [mllib/src/main/scala/org/apache/spark/ml/tree/treeParams.scala](mllib/src/main/scala/org/apache/spark/ml/tree/treeParams.scala)
- [mllib/src/main/scala/org/apache/spark/ml/util/ConnectHelper.scala](mllib/src/main/scala/org/apache/spark/ml/util/ConnectHelper.scala)
- [mllib/src/main/scala/org/apache/spark/mllib/tree/configuration/Strategy.scala](mllib/src/main/scala/org/apache/spark/mllib/tree/configuration/Strategy.scala)
- [mllib/src/test/scala/org/apache/spark/ml/ModelSuite.scala](mllib/src/test/scala/org/apache/spark/ml/ModelSuite.scala)
- [mllib/src/test/scala/org/apache/spark/ml/fpm/FPGrowthSuite.scala](mllib/src/test/scala/org/apache/spark/ml/fpm/FPGrowthSuite.scala)
- [mllib/src/test/scala/org/apache/spark/ml/tree/impl/RandomForestSuite.scala](mllib/src/test/scala/org/apache/spark/ml/tree/impl/RandomForestSuite.scala)
- [python/pyspark/ml/classification.py](python/pyspark/ml/classification.py)
- [python/pyspark/ml/clustering.py](python/pyspark/ml/clustering.py)
- [python/pyspark/ml/common.py](python/pyspark/ml/common.py)
- [python/pyspark/ml/connect/readwrite.py](python/pyspark/ml/connect/readwrite.py)
- [python/pyspark/ml/evaluation.py](python/pyspark/ml/evaluation.py)
- [python/pyspark/ml/feature.py](python/pyspark/ml/feature.py)
- [python/pyspark/ml/fpm.py](python/pyspark/ml/fpm.py)
- [python/pyspark/ml/functions.py](python/pyspark/ml/functions.py)
- [python/pyspark/ml/image.py](python/pyspark/ml/image.py)
- [python/pyspark/ml/pipeline.py](python/pyspark/ml/pipeline.py)
- [python/pyspark/ml/regression.py](python/pyspark/ml/regression.py)
- [python/pyspark/ml/stat.py](python/pyspark/ml/stat.py)
- [python/pyspark/ml/tests/connect/test_connect_cache.py](python/pyspark/ml/tests/connect/test_connect_cache.py)
- [python/pyspark/ml/tests/connect/test_connect_model_offloading.py](python/pyspark/ml/tests/connect/test_connect_model_offloading.py)
- [python/pyspark/ml/tests/connect/test_parity_classification.py](python/pyspark/ml/tests/connect/test_parity_classification.py)
- [python/pyspark/ml/tests/connect/test_parity_clustering.py](python/pyspark/ml/tests/connect/test_parity_clustering.py)
- [python/pyspark/ml/tests/connect/test_parity_evaluation.py](python/pyspark/ml/tests/connect/test_parity_evaluation.py)
- [python/pyspark/ml/tests/connect/test_parity_feature.py](python/pyspark/ml/tests/connect/test_parity_feature.py)
- [python/pyspark/ml/tests/connect/test_parity_ovr.py](python/pyspark/ml/tests/connect/test_parity_ovr.py)
- [python/pyspark/ml/tests/connect/test_parity_regression.py](python/pyspark/ml/tests/connect/test_parity_regression.py)
- [python/pyspark/ml/tests/connect/test_parity_tuning.py](python/pyspark/ml/tests/connect/test_parity_tuning.py)
- [python/pyspark/ml/tests/test_algorithms.py](python/pyspark/ml/tests/test_algorithms.py)
- [python/pyspark/ml/tests/test_classification.py](python/pyspark/ml/tests/test_classification.py)
- [python/pyspark/ml/tests/test_clustering.py](python/pyspark/ml/tests/test_clustering.py)
- [python/pyspark/ml/tests/test_evaluation.py](python/pyspark/ml/tests/test_evaluation.py)
- [python/pyspark/ml/tests/test_feature.py](python/pyspark/ml/tests/test_feature.py)
- [python/pyspark/ml/tests/test_fpm.py](python/pyspark/ml/tests/test_fpm.py)
- [python/pyspark/ml/tests/test_linalg.py](python/pyspark/ml/tests/test_linalg.py)
- [python/pyspark/ml/tests/test_model_cache.py](python/pyspark/ml/tests/test_model_cache.py)
- [python/pyspark/ml/tests/test_ovr.py](python/pyspark/ml/tests/test_ovr.py)
- [python/pyspark/ml/tests/test_param.py](python/pyspark/ml/tests/test_param.py)
- [python/pyspark/ml/tests/test_pipeline.py](python/pyspark/ml/tests/test_pipeline.py)
- [python/pyspark/ml/tests/test_regression.py](python/pyspark/ml/tests/test_regression.py)
- [python/pyspark/ml/tests/test_stat.py](python/pyspark/ml/tests/test_stat.py)
- [python/pyspark/ml/tests/test_tuning.py](python/pyspark/ml/tests/test_tuning.py)
- [python/pyspark/ml/tests/tuning/test_tuning.py](python/pyspark/ml/tests/tuning/test_tuning.py)
- [python/pyspark/ml/tree.py](python/pyspark/ml/tree.py)
- [python/pyspark/ml/tuning.py](python/pyspark/ml/tuning.py)
- [python/pyspark/ml/util.py](python/pyspark/ml/util.py)
- [python/pyspark/ml/wrapper.py](python/pyspark/ml/wrapper.py)
- [python/pyspark/mllib/tests/test_linalg.py](python/pyspark/mllib/tests/test_linalg.py)
- [python/pyspark/sql/connect/proto/ml_pb2.py](python/pyspark/sql/connect/proto/ml_pb2.py)
- [python/pyspark/sql/connect/proto/ml_pb2.pyi](python/pyspark/sql/connect/proto/ml_pb2.pyi)
- [python/pyspark/tests/test_worker.py](python/pyspark/tests/test_worker.py)
- [sql/connect/common/src/main/protobuf/spark/connect/ml.proto](sql/connect/common/src/main/protobuf/spark/connect/ml.proto)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLCache.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLCache.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLException.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLException.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLHandler.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLHandler.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLBackendSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLBackendSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLHelper.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLHelper.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/ml/MLSuite.scala)

</details>



Spark MLlib is the native machine learning library for Apache Spark, designed to make practical machine learning scalable and easy. It provides a high-level API for building machine learning pipelines, a rich set of distributed algorithms, and integration with Spark Connect for remote execution.

---

## Architecture Overview

MLlib is built around the concept of **ML Pipelines**, which provide a uniform set of high-level APIs built on top of DataFrames to help users create and tune practical machine learning workflows [python/pyspark/ml/pipeline.py:1-20](). The library consists of two main components:

- The classic library implemented in the `org.apache.spark.ml` package, providing local and distributed ML algorithms and pipeline abstractions.
- The Spark Connect ML integration, which enables machine learning operations over the Spark Connect protocol, allowing thin clients (such as Python clients) to run ML tasks remotely without requiring a local JVM.

The following diagram illustrates the relationship between the core ML abstractions in natural language and their corresponding key code entities, as well as how these relate to the Spark Connect infrastructure:

**MLlib Component Relationship: Natural Language and Code Entities**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        P["Pipeline"]
        E["Estimator"]
        T["Transformer"]
        M["Model"]
    end

    subgraph "MLlib_Code_Entities"
        PipelinePy["pyspark.ml.Pipeline"]
        EstimatorTrait["org.apache.spark.ml.Estimator"]
        TransformerTrait["org.apache.spark.ml.Transformer"]
        ModelPy["pyspark.ml.Model"]

        MLHandler["org.apache.spark.sql.connect.ml.MLHandler"]
        MLUtils["org.apache.spark.sql.connect.ml.MLUtils"]
    end

    P --> PipelinePy
    E --> EstimatorTrait
    T --> TransformerTrait
    M --> ModelPy

    PipelinePy --> MLHandler
    MLHandler --> MLUtils
    MLUtils --> EstimatorTrait
```

Sources: [python/pyspark/ml/pipeline.py:1-100](), [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala:49-74](), [mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Estimator:1-10]()

---

## ML Pipeline API and Algorithms

The ML Pipeline API is designed to simplify the construction and tuning of complex machine learning workflows. It introduces key abstractions:

- **Transformer**: An algorithm or model that converts a DataFrame into another DataFrame by appending new columns or modifying existing columns. Models are a common example of transformers that generate predictions [python/pyspark/ml/feature.py:139-149]().
- **Estimator**: An algorithm which can be fit on a DataFrame to produce a Transformer (usually a trained Model). Examples include training algorithms like logistic regression or k-means clustering [python/pyspark/ml/classification.py:158-163]().
- **Pipeline**: A sequence of PipelineStage components (Estimators and Transformers) chained together to define an end-to-end machine learning workflow [python/pyspark/ml/pipeline.py:25-50]().

MLlib offers a large suite of supported distributed algorithms across various domains:

| Category             | Key Algorithms/Classes                                         | Description                                                      |
|----------------------|---------------------------------------------------------------|------------------------------------------------------------------|
| **Classification**   | LogisticRegression, RandomForestClassifier, GBTClassifier, NaiveBayes, DecisionTreeClassifier [python/pyspark/ml/classification.py]() | For binary and multiclass classification tasks                   |
| **Regression**       | LinearRegression, GeneralizedLinearRegression, DecisionTreeRegressor, GBTRegressor, SurvivalRegression [python/pyspark/ml/regression.py]()   | Ordinary and advanced regression algorithms                      |
| **Clustering**       | KMeans, BisectingKMeans, GaussianMixture, LDA [python/pyspark/ml/clustering.py]()                                   | Unsupervised clustering algorithms                               |
| **Feature Engineering** | StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler, PCA, Word2Vec, HashingTF [python/pyspark/ml/feature.py]()              | Transformations to prepare data for ML                            |
| **Frequent Pattern Mining** | FPGrowth and related algorithms [mllib/src/main/scala/org/apache/spark/ml/fpm/FPGrowth.scala]()                  | Mining frequent itemsets and association rules                   |
| **Tuning and Evaluation** | CrossValidator, TrainValidationSplit, ParamGridBuilder [python/pyspark/ml/tuning.py]()                                  | Model selection and hyperparameter tuning                        |

For extensive details on the Pipeline API, Transformers, Estimators, algorithms, tuning, and evaluation, see [ML Pipeline API and Algorithms](#8.1).

Sources: [python/pyspark/ml/classification.py:158-163](), [python/pyspark/ml/feature.py:139-149](), [python/pyspark/ml/pipeline.py:1-50](), [python/pyspark/ml/clustering.py:24-78](), [mllib/src/main/resources/META-INF/services/org.apache.spark.ml.Estimator:1-74]()

---

## Spark Connect ML Integration

Spark Connect ML extends MLlib’s capabilities into the Spark Connect architecture, providing remote execution of machine learning operations through a gRPC protocol. This allows clients, such as Python bindings, to perform ML operations on Spark clusters without requiring JVM bindings locally.

Key components of this integration include:

- **MLHandler**: A server-side component responsible for processing ML commands in Spark Connect, including fitting models, transforming datasets, and managing remote ML objects [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLHandler.scala:120-194]().
- **MLUtils**: Provides utility functions such as loading registered ML operators via Java's `ServiceLoader`, deserializing complex types like Vectors and Matrices from protobuf messages, and setting parameters on ML instances [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala:49-162]().
- **MLCache and RemoteModelRef**: Models and summaries can be cached and offloaded on the server side with handles (object references) passed to clients to efficiently manage memory and lifecycle of ML objects [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLCache.scala:40-170](), [python/pyspark/ml/util.py:141-168]().

The following sequence diagram describes the flow of ML commands in Spark Connect:

**Spark Connect ML Operation Flow**

```mermaid
sequenceDiagram
    participant Client as "pyspark.ml (Spark Connect)"
    participant Server as "Spark Connect Server"
    participant MLlib as "org.apache.spark.ml Core"

    Client->>Server: Submit MlCommand (fit/transform)
    Server->>Server: Load Operators (MLUtils.loadOperators)
    Server->>MLlib: Invoke fit()/transform() methods
    MLlib-->>Server: Return Model or Result DataFrame
    Server->>Server: Cache Model in MLCache
    Server-->>Client: Return RemoteModelRef (ObjectRef)
```

Sources: [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala:49-162](), [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLHandler.scala:120-194](), [python/pyspark/ml/util.py:141-168](), [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLCache.scala:40-170]()

For an in-depth description of Spark Connect ML architecture, components like MLHandler and MLCache, and the ml.proto protocol definition, see [Spark Connect ML Integration](#8.2).

---

## Algorithms and Features Summary

The following table summarizes key MLlib algorithms and features with references to the main code entities:

| Category              | Notable Classes / Components              | Notes and References                                      |
|-----------------------|------------------------------------------|-----------------------------------------------------------|
| **Linear Algebra**     | `Vector`, `Matrix`, `Vectors`             | Core vector/matrix abstractions used extensively in ML [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/ml/MLUtils.scala:76-119]() |
| **Classification**    | LogisticRegression, RandomForestClassifier, DecisionTreeClassifier, NaiveBayes | Models and estimators in `org.apache.spark.ml.classification` and Python [python/pyspark/ml/classification.py]() |
| **Regression**        | LinearRegression, GeneralizedLinearRegression, DecisionTreeRegressor | Regression models and estimators [python/pyspark/ml/regression.py]() |
| **Clustering**        | KMeans, BisectingKMeans, GaussianMixture   | Clustering implementations and data summaries [python/pyspark/ml/clustering.py]() |
| **Feature Extraction**| Word2Vec, CountVectorizer, HashingTF, StringIndexer | Tools for processing raw data into features [python/pyspark/ml/feature.py]() |
| **Frequent Pattern Mining (FPM)** | FPGrowth                             | Mining frequent itemsets [mllib/src/main/scala/org/apache/spark/ml/fpm/FPGrowth.scala]() |
| **Model Tuning**      | CrossValidator, ParamGridBuilder            | Hyperparameter tuning utilities [python/pyspark/ml/tuning.py]() |
| **Evaluation**        | BinaryClassificationEvaluator, RegressionEvaluator | Metrics and evaluators [python/pyspark/ml/evaluation.py]() |

Sources: [python/pyspark/ml/feature.py:78-135](), [python/pyspark/ml/classification.py:112-144](), [python/pyspark/ml/tuning.py:1-100]()

---

# References to Child Pages

- [ML Pipeline API and Algorithms](#8.1): Detailed coverage of Estimator/Transformer/Model abstractions, Pipelines, classification, regression, clustering, feature engineering, model tuning, and evaluation.
- [Spark Connect ML Integration](#8.2): In-depth discussion of MLHandler, MLCache, utilities like MLUtils, model offloading mechanisms, Connect-based ML operations, and the ml.proto protocol.

For further technical detail on each topic, please refer to the corresponding subpages.

---

# Summary

Spark MLlib provides scalable, distributed machine learning with a rich set of algorithms and a powerful pipeline API to build end-to-end workflows. The integration with Spark Connect extends these capabilities to thin clients over a remote protocol, enabling flexible and efficient ML deployments. MLlib's modular design and extensive algorithm support make it a foundational element of Apache Spark's machine learning ecosystem.

# End of MLlib and Machine Learning (Section 8)

---

