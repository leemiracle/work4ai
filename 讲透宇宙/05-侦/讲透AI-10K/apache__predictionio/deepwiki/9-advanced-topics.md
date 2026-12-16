<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/partials/shared/dase/_dase.html.md.erb](docs/manual/source/partials/shared/dase/_dase.html.md.erb)
- [docs/manual/source/resources/faq.html.md](docs/manual/source/resources/faq.html.md)
- [docs/manual/source/templates/classification/add-algorithm.html.md](docs/manual/source/templates/classification/add-algorithm.html.md)
- [docs/manual/source/templates/classification/dase.html.md.erb](docs/manual/source/templates/classification/dase.html.md.erb)
- [docs/manual/source/templates/classification/how-to.html.md](docs/manual/source/templates/classification/how-to.html.md)
- [docs/manual/source/templates/classification/reading-custom-properties.html.md](docs/manual/source/templates/classification/reading-custom-properties.html.md)
- [docs/manual/source/templates/complementarypurchase/dase.html.md.erb](docs/manual/source/templates/complementarypurchase/dase.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb](docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/how-to.html.md](docs/manual/source/templates/ecommercerecommendation/how-to.html.md)
- [docs/manual/source/templates/ecommercerecommendation/train-with-rate-event.html.md.erb](docs/manual/source/templates/ecommercerecommendation/train-with-rate-event.html.md.erb)
- [docs/manual/source/templates/index.html.md](docs/manual/source/templates/index.html.md)
- [docs/manual/source/templates/leadscoring/dase.html.md.erb](docs/manual/source/templates/leadscoring/dase.html.md.erb)
- [docs/manual/source/templates/productranking/dase.html.md.erb](docs/manual/source/templates/productranking/dase.html.md.erb)
- [docs/manual/source/templates/recommendation/batch-evaluator.html.md](docs/manual/source/templates/recommendation/batch-evaluator.html.md)
- [docs/manual/source/templates/recommendation/blacklist-items.html.md](docs/manual/source/templates/recommendation/blacklist-items.html.md)
- [docs/manual/source/templates/recommendation/customize-data-prep.html.md](docs/manual/source/templates/recommendation/customize-data-prep.html.md)
- [docs/manual/source/templates/recommendation/customize-serving.html.md](docs/manual/source/templates/recommendation/customize-serving.html.md)
- [docs/manual/source/templates/recommendation/dase.html.md.erb](docs/manual/source/templates/recommendation/dase.html.md.erb)
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb](docs/manual/source/templates/recommendation/evaluation.html.md.erb)
- [docs/manual/source/templates/recommendation/how-to.html.md](docs/manual/source/templates/recommendation/how-to.html.md)
- [docs/manual/source/templates/recommendation/reading-custom-events.html.md](docs/manual/source/templates/recommendation/reading-custom-events.html.md)
- [docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md](docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md)
- [docs/manual/source/templates/similarproduct/dase.html.md.erb](docs/manual/source/templates/similarproduct/dase.html.md.erb)
- [docs/manual/source/templates/similarproduct/how-to.html.md](docs/manual/source/templates/similarproduct/how-to.html.md)
- [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb](docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb)
- [docs/manual/source/templates/similarproduct/return-item-properties.html.md.erb](docs/manual/source/templates/similarproduct/return-item-properties.html.md.erb)
- [docs/manual/source/templates/vanilla/dase.html.md.erb](docs/manual/source/templates/vanilla/dase.html.md.erb)

</details>



This page covers advanced features and configurations of Apache PredictionIO that are useful for experienced users looking to optimize and extend their prediction engines. The topics include batch predictions, parameter tuning, and creating custom algorithms, all aimed at getting the most out of your PredictionIO deployment.

For basic setup and usage information, see [Getting Started](#3). For information on templates and their components, see [Engine Templates](#4).

## Batch Predictions

While PredictionIO's default mode is to serve real-time predictions via a REST API, batch predictions allow you to generate predictions for multiple queries at once. This can be significantly more efficient for applications that don't require immediate results.

```mermaid
flowchart TD
    DS["Data Source"] --> BP["Batch Prediction Engine"]
    BP --> Q["Query Generator"]
    Q --> ENG["Engine"]
    ENG --> ALG["Algorithm"]
    ALG --> M["Model"]
    M --> P["Predictions"]
    P --> S["Storage"]
    
    subgraph "Batch Process"
        Q
        ENG
        ALG
        M
        P
    end
    
    BP --> O["Output Directory"]
    P --> O
```

Sources: [docs/manual/source/templates/recommendation/batch-evaluator.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/batch-evaluator.html.md)

### How to Run Batch Predictions

PredictionIO provides a `batchpredict` command that processes multiple queries and stores results to the specified output directory:

```
pio batchpredict --engine-instance-id <instance_id> --output <output_path>
```

Alternatively, you can use a custom evaluator to persist the prediction results:

1. Create a batch persistable evaluator (see example in `BatchPersistableEvaluator.scala`)
2. Modify your DataSource's `readEval()` method to generate batch queries
3. Run the evaluation with `pio eval`

### Example Implementation

The following implementation shows how to use the batch evaluation to store predictions:

```scala
def evaluateBase(
  sc: SparkContext,
  evaluation: Evaluation,
  engineEvalDataSet: Seq[(
    EngineParams,
    Seq[(EmptyEvaluationInfo, RDD[(Query, PredictedResult, ActualResult)])])],
  params: WorkflowParams): BatchPersistableEvaluatorResult = {
  
  // extract the first data set
  val evalDataSet = engineEvalDataSet.head._2
  require(evalDataSet.size == 1, "Only supports one data set")
  
  val outputDir = params.outputPath.getOrElse(
    "../batch_results_" + System.currentTimeMillis)
  
  val qpaRDD = evalDataSet.head._2
  
  implicit val formats: Formats = DefaultFormats
  
  qpaRDD.map { case (q, p, a) => 
    Row(query = q, predictedResult = p)
  }.map { row =>
    Serialization.write(row)
  }.saveAsTextFile(outputDir)
}
```

Sources: [docs/manual/source/templates/recommendation/batch-evaluator.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/batch-evaluator.html.md)

## Parameter Tuning

Hyperparameter tuning is a critical step in optimizing machine learning models. PredictionIO provides a built-in framework for systematically evaluating different parameter combinations to find the optimal configuration.

```mermaid
flowchart TD
    PP["Parameter Sets"] --> EVF["Evaluation Framework"]
    EVF --> DS["Data Source"]
    DS --> TD["Training Data"] & VD["Validation Data"]
    TD --> MT1["Model Training 1"] & MT2["Model Training 2"] & MTN["Model Training N"]
    MT1 & MT2 & MTN --> M1["Model 1"] & M2["Model 2"] & MN["Model N"]
    M1 & M2 & MN --> PRED["Predictions"]
    PRED --> EVAL["Evaluation Metrics"]
    VD --> EVAL
    EVAL --> RES["Best Parameters"]
    
    subgraph "For each parameter set"
        MT1
        MT2
        MTN
    end
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/paramtuning.html.md)

### The Evaluation Process

The evaluation module tests multiple engine parameters against your data:

1. Your data is split into training and validation sets using k-fold cross-validation
2. For each parameter set, a model is trained using the training data
3. The model makes predictions on the validation data
4. A metric compares predictions to actual results
5. The parameter set with the best metric score is selected

### Setting Up Parameter Tuning

To use parameter tuning:

1. Define your evaluation metrics in an `Evaluation` object
2. Create an `EngineParamsGenerator` with different parameter combinations to test
3. Run evaluation with `pio eval`

Example of parameter generator:

```scala
object EngineParamsList extends EngineParamsGenerator {
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appName = 18, evalK = Some(5)))

  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0)))))
}
```

The result is stored in `best.json` which can be used to deploy the optimized engine:

```
$ pio train -v best.json
$ pio deploy -v best.json
```

### Choosing Evaluation Metrics

Different machine learning tasks require different evaluation metrics. PredictionIO provides several built-in metrics and allows you to create custom ones:

- Classification: Accuracy, Precision, Recall
- Recommendation: Precision@k, Mean Average Precision, AUC

You can use multiple metrics simultaneously for a more comprehensive evaluation:

```scala
object ComprehensiveEvaluation extends Evaluation {
  val ratingThresholds = Seq(0.0, 2.0, 4.0)
  val ks = Seq(1, 3, 10)

  engineEvaluator = (
    RecommendationEngine(),
    MetricEvaluator(
      metric = PrecisionAtK(k = 3, ratingThreshold = 2.0),
      otherMetrics = (
        (for (r <- ratingThresholds) yield PositiveCount(ratingThreshold = r)) ++
        (for (r <- ratingThresholds; k <- ks) yield PrecisionAtK(k = k, ratingThreshold = r))
      )))
}
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/paramtuning.html.md), [docs/manual/source/evaluation/metricchoose.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/metricchoose.html.md), [docs/manual/source/evaluation/metricbuild.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/metricbuild.html.md)

## Custom Algorithms

PredictionIO allows you to implement custom algorithms tailored to your specific needs. You can also incorporate multiple algorithms into a single engine for ensemble approaches.

```mermaid
flowchart TD
    Q["Query"] --> E["Engine"]
    E --> A1["Algorithm 1"] & A2["Algorithm 2"] & A3["Algorithm 3"]
    A1 --> PR1["Prediction 1"]
    A2 --> PR2["Prediction 2"]
    A3 --> PR3["Prediction 3"]
    PR1 & PR2 & PR3 --> S["Serving"]
    S --> C["Combined Prediction"]
    
    subgraph "Engine Components"
        E
        A1
        A2
        A3
        S
    end
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md), [docs/manual/source/templates/classification/add-algorithm.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/classification/add-algorithm.html.md)

### Adding a New Algorithm

To add a new algorithm to an engine:

1. Create a new algorithm class that extends either `PAlgorithm` or `P2LAlgorithm`
2. Implement the `train` and `predict` methods
3. Add the algorithm to your engine factory in `Engine.scala`
4. Update `engine.json` to include parameters for your algorithm

Example from adding Random Forest to Classification template:

```scala
// In Engine.scala
object ClassificationEngine extends IEngineFactory {
  def apply() = {
    new Engine(
      classOf[DataSource],
      classOf[Preparator],
      Map("naive" -> classOf[NaiveBayesAlgorithm],
        "randomforest" -> classOf[RandomForestAlgorithm]), // Added new algorithm
      classOf[Serving])
  }
}

// In engine.json
"algorithms": [
  {
    "name": "randomforest",
    "params": {
      "numClasses": 4,
      "numTrees": 5,
      "featureSubsetStrategy": "auto",
      "impurity": "gini",
      "maxDepth": 4,
      "maxBins": 100
    }
  }
]
```

### Working with Multiple Algorithms

When an engine uses multiple algorithms, the Serving component combines their predictions:

```scala
class Serving
  extends LServing[Query, PredictedResult] {

  override
  def serve(query: Query,
    predictedResults: Seq[PredictedResult]): PredictedResult = {
    
    // Standard score normalization
    val standard: Seq[Array[ItemScore]] = predictedResults.map { pr =>
      // Standardize scores using z-score
      // (score - mean) / stdDev
      ...
    }
    
    // Combine predictions
    val combined = standard.flatten
      .groupBy(_.item)
      .mapValues(itemScores => itemScores.map(_.score).reduce(_ + _))
      .toArray
      .sortBy(-_._2)
      .take(query.num)
      .map { case (k,v) => ItemScore(k, v) }

    PredictedResult(combined)
  }
}
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md), [docs/manual/source/templates/classification/add-algorithm.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/classification/add-algorithm.html.md)

## Advanced Data Processing

PredictionIO's DASE architecture allows for customization of how data is prepared before feeding into algorithms.

### Custom Data Preparators

The Preparator component can filter or transform data before training:

```scala
class Preparator(pp: CustomPreparatorParams)
  extends PPreparator[TrainingData, PreparedData] {

  def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData = {
    // Filter out unwanted items
    val noTrainItems = Source.fromFile(pp.filepath).getLines.toSet
    val ratings = trainingData.ratings.filter( r =>
      !noTrainItems.contains(r.item)
    )
    new PreparedData(ratings)
  }
}
```

You can pass parameters to your Preparator via `engine.json`:

```json
"preparator": {
  "params": {
    "filepath": "./data/sample_not_train_data.txt"
  }
}
```

### Reading Custom Events

Modify your DataSource to read custom events beyond the default ones:

```scala
val eventsRDD: RDD[Event] = PEventStore.find(
  appName = dsp.appName,
  entityType = Some("user"),
  eventNames = Some(List("view", "like", "dislike")), // Custom events
  targetEntityType = Some(Some("item")))(sc)
```

For implicit preference models, you can use event counts as signals:

```scala
// Map view events to rating of 1.0
case "view" => 1.0

// Reduce by key to get total views per user-item pair
.reduceByKey { case (a, b) => a + b }
```

Sources: [docs/manual/source/templates/recommendation/customize-data-prep.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/customize-data-prep.html.md), [docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md), [docs/manual/source/templates/recommendation/reading-custom-events.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/reading-custom-events.html.md)

## Advanced Serving Options

The Serving component provides post-processing of algorithm results before they're returned to users.

### Filtering Results

You can implement blacklisting or whitelisting to filter recommendation results:

```scala
def serve(query: Query, predictedResults: Seq[PredictedResult]): PredictedResult = {
  // Read blacklist items
  val disabledItems: Set[String] = Source
    .fromFile("./data/sample_disabled_items.txt")
    .getLines
    .toSet

  val itemScores = predictedResults.head.itemScores
  // Filter out blacklisted items
  PredictedResult(itemScores.filter(ps => !disabledItems.contains(ps.item)))
}
```

Add parameters to the Serving component:

```scala
case class ServingParams(blacklistPath: String) extends Params

class Serving(sp: ServingParams)
  extends LServing[Query, PredictedResult] {
  
  val blacklist: Set[String] = Source.fromFile(sp.blacklistPath).getLines.toSet
  
  // Rest of serving code
}
```

### Combining Multiple Algorithm Results

When using multiple algorithms, the Serving component can combine and normalize scores:

```scala
// Standardize scores before combining
val mvList: Seq[MeanAndVariance] = predictedResults.map { pr =>
  meanAndVariance(pr.itemScores.map(_.score))
}

// Standardize each algorithm's scores (z-score)
predictedResults.zipWithIndex.map { case (pr, i) =>
  pr.itemScores.map { is =>
    val score = if (mvList(i).stdDev == 0) {
      0
    } else {
      (is.score - mvList(i).mean) / mvList(i).stdDev
    }
    ItemScore(is.item, score)
  }
}

// Combine standardized scores
val combined = standard.flatten
  .groupBy(_.item)
  .mapValues(itemScores => itemScores.map(_.score).reduce(_ + _))
  .toArray
```

Sources: [docs/manual/source/templates/recommendation/customize-serving.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/customize-serving.html.md), [docs/manual/source/templates/recommendation/blacklist-items.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/recommendation/blacklist-items.html.md), [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md)

## Building Custom Evaluation Metrics

PredictionIO allows you to build custom metrics to evaluate your models according to your specific needs.

### Simple Metrics

For simple metrics like accuracy, extend the `AverageMetric` class:

```scala
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Double = (if (predicted.label == actual.label) 1.0 else 0.0)
}
```

### Handling Special Cases

For metrics that need to handle special cases (like Precision), use `OptionAverageMetric`:

```scala
case class Precision(label: Double)
  extends OptionAverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Option[Double] = {
    if (predicted.label == label) {
      if (predicted.label == actual.label) {
        Some(1.0)  // True positive
      } else {
        Some(0.0)  // False positive
      }
    } else {
      None  // Not relevant for precision calculation
    }
  }
}
```

### Using Multiple Metrics

You can evaluate models using multiple metrics simultaneously:

```scala
object ComprehensiveEvaluation extends Evaluation {
  val metrics = Seq(
    new Accuracy,
    new Precision(label = 1.0),
    new Recall(label = 1.0),
    new F1Score(label = 1.0)
  )
  
  engineEvaluator = (
    ClassificationEngine(),
    MetricEvaluator(
      metric = metrics.head,
      otherMetrics = metrics.tail
    )
  )
}
```

Sources: [docs/manual/source/evaluation/metricbuild.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/metricbuild.html.md), [docs/manual/source/evaluation/metricchoose.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/evaluation/metricchoose.html.md)

## Performance Optimization

### Memory Management

When working with large datasets or complex models, memory management becomes crucial:

1. Increase the JVM heap size for the Event Server:
   ```
   $ JAVA_OPTS=-Xmx16g bin/pio eventserver
   ```

2. Adjust executor and driver memory for Spark:
   ```
   $ pio train -- --master spark://localhost:7077 --driver-memory 16G --executor-memory 24G
   ```

3. Increase frame size if needed:
   ```
   $ pio train -- --conf spark.akka.frameSize=1024
   ```

4. Increase heap space for deployment:
   ```
   $ pio deploy -- --driver-memory 8G
   ```

### Data Caching

Use `.cache()` on RDDs that are reused multiple times to avoid recomputation:

```scala
val trainingData = PEventStore.find(...)(sc).cache()
```

### Parallel Processing

Convert to parallel collections for CPU-intensive operations:

```scala
productFeatures.par // convert to parallel collection
  .mapValues { ... }
  .seq // convert back to sequential collection
```

Sources: [docs/manual/source/resources/faq.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/resources/faq.html.md)

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Exception: No space left on device | Clean up disk, delete old ZooKeeper snapshots |
| Java heap space error | Increase driver/executor memory with `--driver-memory` and `--executor-memory` |
| Model size exceeds frame size | Increase frame size with `--conf spark.akka.frameSize=<size>` |
| No productFeatures vector for query items | Ensure items in queries exist in training data |
| Inconsistent HBase regions | Run `hbase hbck -repair` and `hbase hbck -repairHoles` |

### Checking System Status

Use `pio status` to verify all components are running properly:

```
$ pio status
```

This command checks if Elasticsearch, HBase, and other dependencies are running correctly.

Sources: [docs/manual/source/resources/faq.html.md](https://github.com/apache/predictionio/blob/develop/docs/manual/source/resources/faq.html.md)

---

