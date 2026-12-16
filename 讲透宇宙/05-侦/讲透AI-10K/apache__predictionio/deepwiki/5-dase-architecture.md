<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 5 DASE Architecture · fetched 2026-11-19 -->

# DASE Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/partials/shared/dase/_dase.html.md.erb](docs/manual/source/partials/shared/dase/_dase.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_collect_data.html.md.erb](docs/manual/source/partials/shared/quickstart/_collect_data.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_create_app.html.md.erb](docs/manual/source/partials/shared/quickstart/_create_app.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb](docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_deploy_enginejson.html.md.erb](docs/manual/source/partials/shared/quickstart/_deploy_enginejson.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_import_sample_data.html.md.erb](docs/manual/source/partials/shared/quickstart/_import_sample_data.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_install.html.md.erb](docs/manual/source/partials/shared/quickstart/_install.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_install_python_sdk.html.md.erb](docs/manual/source/partials/shared/quickstart/_install_python_sdk.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_install_sdk.html.md.erb](docs/manual/source/partials/shared/quickstart/_install_sdk.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_query_eventserver.html.md.erb](docs/manual/source/partials/shared/quickstart/_query_eventserver.html.md.erb)
- [docs/manual/source/partials/shared/quickstart/_query_eventserver_short.html.md.erb](docs/manual/source/partials/shared/quickstart/_query_eventserver_short.html.md.erb)
- [docs/manual/source/resources/faq.html.md](docs/manual/source/resources/faq.html.md)
- [docs/manual/source/templates/classification/add-algorithm.html.md](docs/manual/source/templates/classification/add-algorithm.html.md)
- [docs/manual/source/templates/classification/dase.html.md.erb](docs/manual/source/templates/classification/dase.html.md.erb)
- [docs/manual/source/templates/classification/how-to.html.md](docs/manual/source/templates/classification/how-to.html.md)
- [docs/manual/source/templates/classification/quickstart.html.md.erb](docs/manual/source/templates/classification/quickstart.html.md.erb)
- [docs/manual/source/templates/classification/reading-custom-properties.html.md](docs/manual/source/templates/classification/reading-custom-properties.html.md)
- [docs/manual/source/templates/complementarypurchase/dase.html.md.erb](docs/manual/source/templates/complementarypurchase/dase.html.md.erb)
- [docs/manual/source/templates/complementarypurchase/quickstart.html.md.erb](docs/manual/source/templates/complementarypurchase/quickstart.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb](docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/how-to.html.md](docs/manual/source/templates/ecommercerecommendation/how-to.html.md)
- [docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb](docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/train-with-rate-event.html.md.erb](docs/manual/source/templates/ecommercerecommendation/train-with-rate-event.html.md.erb)
- [docs/manual/source/templates/index.html.md](docs/manual/source/templates/index.html.md)
- [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb](docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb)
- [docs/manual/source/templates/javaecommercerecommendation/quickstart.html.md.erb](docs/manual/source/templates/javaecommercerecommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/leadscoring/dase.html.md.erb](docs/manual/source/templates/leadscoring/dase.html.md.erb)
- [docs/manual/source/templates/leadscoring/quickstart.html.md.erb](docs/manual/source/templates/leadscoring/quickstart.html.md.erb)
- [docs/manual/source/templates/productranking/dase.html.md.erb](docs/manual/source/templates/productranking/dase.html.md.erb)
- [docs/manual/source/templates/productranking/quickstart.html.md.erb](docs/manual/source/templates/productranking/quickstart.html.md.erb)
- [docs/manual/source/templates/recommendation/batch-evaluator.html.md](docs/manual/source/templates/recommendation/batch-evaluator.html.md)
- [docs/manual/source/templates/recommendation/blacklist-items.html.md](docs/manual/source/templates/recommendation/blacklist-items.html.md)
- [docs/manual/source/templates/recommendation/customize-data-prep.html.md](docs/manual/source/templates/recommendation/customize-data-prep.html.md)
- [docs/manual/source/templates/recommendation/customize-serving.html.md](docs/manual/source/templates/recommendation/customize-serving.html.md)
- [docs/manual/source/templates/recommendation/dase.html.md.erb](docs/manual/source/templates/recommendation/dase.html.md.erb)
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb](docs/manual/source/templates/recommendation/evaluation.html.md.erb)
- [docs/manual/source/templates/recommendation/how-to.html.md](docs/manual/source/templates/recommendation/how-to.html.md)
- [docs/manual/source/templates/recommendation/quickstart.html.md.erb](docs/manual/source/templates/recommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/recommendation/reading-custom-events.html.md](docs/manual/source/templates/recommendation/reading-custom-events.html.md)
- [docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md](docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md)
- [docs/manual/source/templates/similarproduct/dase.html.md.erb](docs/manual/source/templates/similarproduct/dase.html.md.erb)
- [docs/manual/source/templates/similarproduct/how-to.html.md](docs/manual/source/templates/similarproduct/how-to.html.md)
- [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb](docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb)
- [docs/manual/source/templates/similarproduct/quickstart.html.md.erb](docs/manual/source/templates/similarproduct/quickstart.html.md.erb)
- [docs/manual/source/templates/similarproduct/return-item-properties.html.md.erb](docs/manual/source/templates/similarproduct/return-item-properties.html.md.erb)
- [docs/manual/source/templates/vanilla/dase.html.md.erb](docs/manual/source/templates/vanilla/dase.html.md.erb)
- [docs/manual/source/templates/vanilla/quickstart.html.md.erb](docs/manual/source/templates/vanilla/quickstart.html.md.erb)

</details>



The DASE (Data Source, Algorithm, Serving, Evaluation) Architecture is the core organizational pattern for building prediction engines in PredictionIO. This document explains each component, how data flows through the system, and how these components work together to create machine learning applications.

## Purpose and Scope

DASE provides a structured approach to developing machine learning applications by separating concerns into distinct components, each with specific responsibilities in the prediction pipeline. This architecture makes prediction engines modular, maintainable, and customizable.

This document covers:
- The responsibilities of each DASE component
- Data flow through the components
- Implementation details for each component
- How components work together within the PredictionIO framework

For specific algorithm implementations, refer to documentation for individual engine templates such as [Recommendation Engine](#4), [Classification Engine](#4.2), or [Similar Product Engine](#4.1).

## DASE Components Overview

The DASE Architecture consists of four main components, plus an additional Preparator component that sits between the Data Source and Algorithm:

```mermaid
graph TD
    DS["Data Source"] --> Prep["Preparator"]
    Prep --> Algo["Algorithm"]
    Algo --> Serv["Serving"]
    
    subgraph "Evaluation"
        DS --> Eval["Evaluation"]
        Algo --> Eval
    end
    
    EventSource["Event Store"] -->|"Read Data"| DS
    Algo -->|"Train"| Model[("Trained Model")]
    Model -->|"Predict"| Serv
    Query["Query Input"] -->|"Request"| Serv
    Serv -->|"Response"| Prediction["Prediction Result"]
```

Each component has specific responsibilities:

1. **Data Source**: Reads data from the Event Store and prepares it as TrainingData
2. **Preparator**: Transforms TrainingData into PreparedData suitable for the algorithm
3. **Algorithm**: Trains a model using PreparedData
4. **Serving**: Uses the trained model to generate predictions based on queries
5. **Evaluation** (optional): Evaluates and tunes engine performance

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:22-100]()), [docs/manual/source/templates/recommendation/dase.html.md.erb:22-82]())

## Data Flow in DASE

The following diagram illustrates the data flow during both training and prediction phases:

```mermaid
sequenceDiagram
    participant Client
    participant EventServer
    participant Storage
    participant EngineServer
    participant SparkCluster
    
    Client->>EventServer: Send events (user behavior)
    EventServer->>Storage: Store events
    
    Note over EngineServer,SparkCluster: Training phase
    EngineServer->>Storage: Read training data
    EngineServer->>SparkCluster: Process data & train model
    SparkCluster->>EngineServer: Return trained model
    EngineServer->>Storage: Store model
    
    Note over Client,EngineServer: Prediction phase  
    Client->>EngineServer: Query for prediction
    EngineServer->>Storage: Load model
    EngineServer->>Client: Return prediction
```

1. **Data Collection**: Clients send events (views, purchases, ratings) to Event Server
2. **Training Phase**: 
   - Engine Server reads from storage via Data Source
   - Data flows through Preparator and Algorithm components
   - A model is trained and stored
3. **Prediction Phase**:
   - Clients send queries to Engine Server
   - Serving component uses the model to generate predictions
   - Predictions are returned to the client

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:22-60]()), [docs/manual/source/templates/classification/quickstart.html.md.erb:22-55]())

## Detailed Component Descriptions

### Data Source

The Data Source component is responsible for reading and selecting data from the Event Store. It defines what data will be used for training and how it's initially structured.

```mermaid
graph TD
    EventStore["PEventStore"] -->|"find()"| DS["DataSource"]
    EventStore -->|"aggregateProperties()"| DS
    DS -->|"readTraining()"| TrainingData
    DS -.->|"readEval()"| EvalData["Training/Validation Data"]
```

Key responsibilities:
- Retrieve events from PEventStore
- Transform events into training data format
- Support evaluation with training/validation data splits

The Data Source typically implements two key methods:
- `readTraining()`: Returns training data for regular model training
- `readEval()`: Returns training/validation data pairs for evaluation

Example implementation pattern from a recommendation engine:

```scala
class DataSource(val dsp: DataSourceParams)
  extends PDataSource[TrainingData, EmptyEvaluationInfo, Query, ActualResult] {

  def readTraining(sc: SparkContext): TrainingData = {
    // Read events from PEventStore
    val eventsRDD: RDD[Event] = PEventStore.find(
      appName = dsp.appName,
      entityType = Some("user"),
      eventNames = Some(List("rate", "buy")),
      targetEntityType = Some(Some("item")))(sc)

    // Transform events to ratings
    val ratingsRDD: RDD[Rating] = eventsRDD.map { event =>
      // Map events to Rating objects
      // ...
    }

    new TrainingData(ratingsRDD)
  }

  // Implementation for evaluation
  def readEval(sc: SparkContext): Seq[(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])] = {
    // K-fold cross-validation implementation
    // ...
  }
}
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:100-150]()), [docs/manual/source/templates/classification/dase.html.md.erb:90-135]())

### Preparator

The Preparator takes data from the Data Source and prepares it for the Algorithm. While often simple, this component can be used for feature engineering, data normalization, or other transformations.

```mermaid
graph TD
    TrainingData -->|"Input"| Preparator
    Preparator -->|"prepare()"| PreparedData
```

The Preparator typically implements a single method:
- `prepare()`: Transforms TrainingData into PreparedData

Example implementation pattern:

```scala
class Preparator
  extends PPreparator[TrainingData, PreparedData] {

  def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData = {
    // Transform trainingData
    // May include feature extraction, normalization, etc.
    new PreparedData(/* transformed data */)
  }
}
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:150-170]()), [docs/manual/source/templates/similarproduct/dase.html.md.erb:240-270]())

### Algorithm

The Algorithm component implements the machine learning logic. It takes prepared data, trains a model, and defines how to use that model for predictions.

```mermaid
graph TD
    PreparedData -->|"Input"| Algorithm
    Algorithm -->|"train()"| Model
    Query -->|"Input"| Algorithm
    Model -->|"Input"| Algorithm
    Algorithm -->|"predict()"| PredictedResult
```

The Algorithm implements two key methods:
- `train()`: Trains a model using prepared data
- `predict()`: Generates predictions using the model and a query

Example implementation pattern using Spark MLlib's ALS:

```scala
class ALSAlgorithm(val ap: ALSAlgorithmParams)
  extends PAlgorithm[PreparedData, ALSModel, Query, PredictedResult] {

  def train(sc: SparkContext, data: PreparedData): ALSModel = {
    // Convert data to MLlib format
    // ...

    // Train the model using MLlib
    val m = ALS.train(
      ratings = mllibRatings,
      rank = ap.rank,
      iterations = ap.numIterations,
      lambda = ap.lambda,
      blocks = -1,
      seed = seed)

    // Return model wrapper
    new ALSModel(/* model parameters */)
  }

  def predict(model: ALSModel, query: Query): PredictedResult = {
    // Use model to generate predictions
    // ...
    PredictedResult(/* prediction results */)
  }
}
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:170-250]()), [docs/manual/source/templates/classification/dase.html.md.erb:135-205]())

### Serving

The Serving component handles prediction queries and applies business rules or filters to the results before returning them to the client.

```mermaid
graph TD
    Query -->|"Input"| Serving
    PredictedResults["PredictedResults[]"] -->|"Input"| Serving
    Serving -->|"serve()"| FinalResult["Final PredictedResult"]
```

The Serving component implements:
- `serve()`: Processes prediction results, possibly applying business logic

Examples of serving implementations:

Simple pass-through:
```scala
class Serving
  extends LServing[Query, PredictedResult] {
  def serve(query: Query, predictedResults: Seq[PredictedResult]): PredictedResult = {
    predictedResults.head
  }
}
```

Multi-algorithm result combination:
```scala
class Serving
  extends LServing[Query, PredictedResult] {
  def serve(query: Query, predictedResults: Seq[PredictedResult]): PredictedResult = {
    // Standardize scores from different algorithms
    val standard: Seq[Array[ItemScore]] = predictedResults.map { pr =>
      // Standardization logic
      // ...
    }
    
    // Combine scores from multiple algorithms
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

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:250-280]()), [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:290-350]())

### Evaluation

The Evaluation component helps tune and evaluate engine performance. It's used to select the best parameters for an engine through metrics like accuracy, precision, and recall.

```mermaid
graph TD
    Engine -->|"(TrainingData, ValidationData)"| MetricEvaluator
    Engine -->|"Engine Parameters"| MetricEvaluator
    MetricEvaluator -->|"MetricScores"| Engine
    Engine -->|"Best Parameters"| JSON["best.json"]
```

Evaluation components include:
- Metrics: Define how to score prediction quality
- Parameter Generators: Define parameter sets to evaluate

Example implementation pattern:

```scala
// Define a metric for classification
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult): Double = 
    (if (predicted.label == actual.label) 1.0 else 0.0)
}

// Define an evaluation
object AccuracyEvaluation extends Evaluation {
  engineMetric = (ClassificationEngine(), new Accuracy())
}

// Define parameter sets to evaluate
object EngineParamsList extends EngineParamsGenerator {
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appId = 18, evalK = Some(5)))

  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0)))))
}
```

To run evaluation:
```
$ pio eval org.example.classification.AccuracyEvaluation org.example.classification.EngineParamsList
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:145-220]()), [docs/manual/source/evaluation/metricbuild.html.md:45-65]())

## Engine Configuration and Integration

The DASE components are connected through two key mechanisms:

1. The Engine Factory, which defines the components to use:

```scala
object RecommendationEngine extends IEngineFactory {
  def apply() = {
    new Engine(
      classOf[DataSource],
      classOf[Preparator],
      Map("als" -> classOf[ALSAlgorithm]),
      classOf[Serving])
  }
}
```

2. The `engine.json` file, which configures the parameters for each component:

```json
{
  "id": "default",
  "description": "Default settings",
  "engineFactory": "org.template.recommendation.RecommendationEngine",
  "datasource": {
    "params": {
      "appName": "MyApp1"
    }
  },
  "preparator": {
    "params": {}
  },
  "algorithms": [
    {
      "name": "als",
      "params": {
        "rank": 10,
        "numIterations": 20,
        "lambda": 0.01,
        "seed": 3
      }
    }
  ],
  "serving": {
    "params": {}
  }
}
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:70-85]()), [docs/manual/source/templates/classification/dase.html.md.erb:60-70]())

## Advanced DASE: Multiple Algorithms and Event Types

The DASE architecture supports using multiple algorithms and event types in a single engine, allowing for sophisticated prediction strategies.

```mermaid
graph TD
    subgraph "Data Sources"
        ViewEvents["View Events"]
        BuyEvents["Buy Events"]
        LikeEvents["Like Events"]
    end

    subgraph "Algorithms"
        ALSAlgo["ALSAlgorithm"]
        LikeAlgo["LikeAlgorithm"]
    end

    ViewEvents --> ALSAlgo
    LikeEvents --> LikeAlgo

    ALSAlgo --> ALSModel["ALSModel"]
    LikeAlgo --> LikeModel["LikeModel"]

    ALSModel --> Serving
    LikeModel --> Serving

    Query --> Serving
    Serving --> PredictedResult
```

To register multiple algorithms in the Engine Factory:

```scala
object SimilarProductEngine extends EngineFactory {
  def apply() = {
    new Engine(
      classOf[DataSource],
      classOf[Preparator],
      Map(
        "als" -> classOf[ALSAlgorithm],
        "likealgo" -> classOf[LikeAlgorithm]),
      classOf[Serving])
  }
}
```

To configure multiple algorithms in `engine.json`:

```json
{
  "algorithms": [
    {
      "name": "als",
      "params": {
        "rank": 10,
        "numIterations": 20,
        "lambda": 0.01
      }
    },
    {
      "name": "likealgo",
      "params": {
        "rank": 8,
        "numIterations": 15,
        "lambda": 0.01
      }
    }
  ]
}
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:345-370]()), [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:140-180]())

## Development Workflow

The DASE architecture is used with the following development workflow:

```mermaid
graph LR
    AppCreation["pio app new"] --> DataCollection["Event Collection"]
    DataCollection --> EngineBuild["pio build"]
    EngineBuild --> EngineTrain["pio train"]
    EngineTrain --> EngineDeploy["pio deploy"]
    EngineDeploy --> MakePredictions["Query Engine API"]
    
    subgraph "Optional Steps"
        Evaluation["pio eval"]
        BatchPredict["pio batchpredict"]
    end
    
    EngineTrain --> Evaluation
    EngineTrain --> BatchPredict
```

1. **Create an app**: `pio app new`
2. **Collect data**: Send events to the Event Server
3. **Build the engine**: `pio build`
4. **Train the engine**: `pio train`
5. **Deploy the engine**: `pio deploy`
6. **Make predictions**: Send queries to the deployed engine

Optionally:
- **Evaluate the engine**: `pio eval` to find the best parameters
- **Train with best parameters**: `pio train -v best.json`
- **Deploy with best parameters**: `pio deploy -v best.json`

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:365-380]()), [docs/manual/source/evaluation/paramtuning.html.md:120-135]())

## Mapping Engine Components to Engine Templates

The following table shows how DASE components map to different engine templates:

| Engine Template | Data Source | Algorithm | Serving | Evaluation |
|-----------------|-------------|-----------|---------|------------|
| Recommendation | User-item events (rate, buy) | ALS collaborative filtering | Result ranking | Precision@K |
| Classification | User properties (plan, attributes) | Naive Bayes, Random Forest | Label prediction | Accuracy |
| Similar Product | User-item events (view) | Item similarity algorithms | Item ranking | Precision@K |
| E-Commerce | User-item events (view, buy) | ALS with real-time constraints | Filtered ranking | Precision@K |
| Lead Scoring | User behavior (page views) | Decision trees, logistic regression | Probability score | AUC |

Sources: [docs/manual/source/templates/classification/dase.html.md.erb:20-60]()), [docs/manual/source/templates/recommendation/dase.html.md.erb:20-70]()), [docs/manual/source/templates/similarproduct/dase.html.md.erb:20-90]())

## Conclusion

The DASE Architecture provides a flexible, modular framework for building machine learning applications with PredictionIO. Key benefits include:

- **Modularity**: Each component has a specific responsibility
- **Customizability**: Components can be modified independently
- **Reusability**: Components can be reused across different engines
- **Evaluation**: Built-in tools for tuning and evaluating engines

By understanding this architecture, developers can effectively work with PredictionIO engine templates or build custom prediction engines tailored to specific use cases.

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:280-300]()), [docs/manual/source/templates/classification/dase.html.md.erb:210-230]())

---

