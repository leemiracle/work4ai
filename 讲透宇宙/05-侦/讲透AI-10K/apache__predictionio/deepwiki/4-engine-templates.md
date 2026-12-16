<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 4 Engine Templates · fetched 2026-11-19 -->

# Engine Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doap.rdf](doap.rdf)
- [docs/manual/lib/gallery_generator.rb](docs/manual/lib/gallery_generator.rb)
- [docs/manual/source/community/submit-template.html.md](docs/manual/source/community/submit-template.html.md)
- [docs/manual/source/gallery/templates.yaml](docs/manual/source/gallery/templates.yaml)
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
- [docs/manual/source/stylesheets/partials/_tabs.css.scss](docs/manual/source/stylesheets/partials/_tabs.css.scss)
- [docs/manual/source/templates/classification/quickstart.html.md.erb](docs/manual/source/templates/classification/quickstart.html.md.erb)
- [docs/manual/source/templates/complementarypurchase/quickstart.html.md.erb](docs/manual/source/templates/complementarypurchase/quickstart.html.md.erb)
- [docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb](docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb](docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb)
- [docs/manual/source/templates/javaecommercerecommendation/quickstart.html.md.erb](docs/manual/source/templates/javaecommercerecommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/leadscoring/quickstart.html.md.erb](docs/manual/source/templates/leadscoring/quickstart.html.md.erb)
- [docs/manual/source/templates/productranking/quickstart.html.md.erb](docs/manual/source/templates/productranking/quickstart.html.md.erb)
- [docs/manual/source/templates/recommendation/quickstart.html.md.erb](docs/manual/source/templates/recommendation/quickstart.html.md.erb)
- [docs/manual/source/templates/similarproduct/quickstart.html.md.erb](docs/manual/source/templates/similarproduct/quickstart.html.md.erb)
- [docs/manual/source/templates/vanilla/quickstart.html.md.erb](docs/manual/source/templates/vanilla/quickstart.html.md.erb)
- [docs/manual/source/tryit/index.html.slim](docs/manual/source/tryit/index.html.slim)

</details>



## Purpose and Overview

Engine templates are pre-implemented, customizable machine learning engines that form a core component of the Apache PredictionIO system. They provide standardized implementations of common machine learning tasks such as recommendation, classification, and clustering, allowing developers to quickly build production-ready predictive applications without starting from scratch.

This document explains what engine templates are, how they work within PredictionIO's architecture, the types of templates available, and how to use them to create predictive engines.

## DASE Architecture

All engine templates in PredictionIO implement the DASE architecture, which stands for Data Source, Algorithm, Serving, and Evaluation. This architecture standardizes how machine learning components interact within the system.

```mermaid
graph TD
    subgraph "DASE Architecture"
        DS["DataSource"] --> Prep["Preparator"]
        Prep --> Algo["Algorithm"]
        Algo --> Serv["Serving"]
    end
    
    subgraph "Evaluation"
        DS --> Eval["Evaluation"]
        Algo --> Eval
    end
    
    EventSource["Event Store"] -->|"readTraining()"| DS
    Algo -->|"train()"| Model[("Trained Model")]
    Model -->|"predict()"| Serv
    Query["Query Input"] -->|"Request"| Serv
    Serv -->|"Response"| Prediction["Prediction Result"]
```

The DASE components have the following responsibilities:

- **Data Source**: Reads and selects relevant data from the Event Store
- **Preparator**: Processes data for algorithm consumption (feature extraction, transformation)
- **Algorithm**: Implements the machine learning algorithm and trains a model
- **Serving**: Handles prediction requests, applies the model, and returns results
- **Evaluation** (optional): Evaluates algorithm performance using metrics

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb](), [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb]()

## Template Engine Structure

When you create a new engine from a template, PredictionIO generates a structured set of classes that implement the DASE architecture. The key components include:

```mermaid
graph TD
    subgraph "Engine Template Implementation"
        EngineFactory["Engine Factory Class"] -->|"defines"| Engine["Engine<DS, P, A, S>"]
        Engine --> DataSource["DataSource Class"]
        Engine --> Preparator["Preparator Class"]
        Engine --> Algorithm["Algorithm Class"]
        Engine --> Serving["Serving Class"]
        
        DataSource -->|"returns"| TrainingData["TrainingData Class"]
        Preparator -->|"returns"| PreparedData["PreparedData Class"]
        Algorithm -->|"returns"| Model["Model Class"]
        Query["Query Class"] -->|"input to"| Serving
        Serving -->|"returns"| PredictedResult["PredictedResult Class"]
    end
```

Each engine template includes these standardized classes with specific implementations for the template's machine learning task:

- **Engine Factory Class**: Defines the components (DS, P, A, S) to be used in the engine
- **Query Class**: Defines the input format for prediction requests
- **PredictedResult Class**: Defines the output format for predictions
- **Data Classes**: Define data structures for passing information between components
- **Model Class**: Represents the trained machine learning model

Sources: [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:79-91]()

## Available Engine Templates

PredictionIO includes a variety of official engine templates organized by machine learning task. These templates are maintained in separate repositories but are cataloged in the PredictionIO documentation.

### Recommendation Templates

These templates predict items that users might be interested in based on past behavior:

| Template | Description | Repository |
|----------|-------------|------------|
| Recommendation | Collaborative filtering with Apache Spark MLlib | apache/predictionio-template-recommender |
| E-Commerce Recommendation | Features for e-commerce like excluding out-of-stock items | apache/predictionio-template-ecom-recommender |
| Similar Product | Recommends similar products based on view behavior | apache/predictionio-template-similar-product |
| Universal Recommender | Multi-action, hybrid recommendations | actionml/universal-recommender |

Sources: [docs/manual/source/gallery/templates.yaml:103-177]()

### Classification Templates

These templates categorize items or predict discrete labels:

| Template | Description | Repository |
|----------|-------------|------------|
| Classification | Naive Bayes classification with MLlib | apache/predictionio-template-attribute-based-classifier |
| Text Classification | Classification for text documents | apache/predictionio-template-text-classifier |
| Lead Scoring | Predicts user conversion probability | PredictionIO/template-scala-parallel-leadscoring |

Sources: [docs/manual/source/gallery/templates.yaml:298-350]()

### Other Template Categories

PredictionIO also offers templates for:

- **Regression**: Predicting continuous numerical values
- **Clustering**: Grouping similar items together
- **NLP**: Processing natural language text
- **Similarity**: Finding similar items

Sources: [docs/manual/source/gallery/templates.yaml:1-574]()

## Using Engine Templates

### Development Workflow

The typical workflow for creating and deploying an engine from a template is:

1. **Create Engine**: Generate a new engine from a template
2. **Customize**: Modify components as needed
3. **Build**: Compile and package the engine
4. **Train**: Train the model with data
5. **Deploy**: Deploy the engine as a service
6. **Query**: Make prediction requests to the deployed engine

Sources: [docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb:18-70]()

### Configuration with engine.json

Each engine template is configured through an `engine.json` file that specifies:

- Data source parameters (app name, event types)
- Algorithm parameters (model settings)
- Serving parameters (business rules)

```json
{
  "id": "default",
  "description": "Default settings",
  "engineFactory": "org.template.RecommendationEngine",
  "datasource": {
    "params" : {
      "appName": "MyApp1"
    }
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
  ]
}
```

Sources: [docs/manual/source/partials/shared/quickstart/_deploy_enginejson.html.md.erb:17-43]()

## Engine Template Gallery

PredictionIO maintains a gallery of engine templates contributed by the community. The gallery is organized by machine learning task and includes information about:

- Template name and description
- GitHub repository
- Supported PredictionIO version
- Template status (stable, alpha, etc.)
- Implementation language
- License information

The gallery is defined in `templates.yaml` and rendered on the PredictionIO website.

Sources: [docs/manual/source/gallery/templates.yaml](), [docs/manual/lib/gallery_generator.rb]()

## Creating Custom Templates

Developers can customize existing templates or create new ones. Common customization points include:

### Data Source Customization

Modify the `readTraining()` method to read different event types or properties from the Event Store.

```scala
class DataSource(val dsp: DataSourceParams)
  extends PDataSource[TrainingData, EmptyEvaluationInfo, Query, EmptyActualResult] {

  @transient lazy val logger = Logger[this.type]

  override def readTraining(sc: SparkContext): TrainingData = {
    // Read and select data from Event Store
    // ...
    new TrainingData(ratings)
  }
}
```

### Algorithm Customization

Implement custom algorithms by extending the `P2LAlgorithm` trait and implementing the `train()` and `predict()` methods.

```scala
class Algorithm(val ap: AlgorithmParams)
  extends P2LAlgorithm[PreparedData, Model, Query, PredictedResult] {

  def train(sc: SparkContext, data: PreparedData): Model = {
    // Train model using prepared data
    // ...
    new Model(model)
  }

  def predict(model: Model, query: Query): PredictedResult = {
    // Generate predictions using the model
    // ...
    new PredictedResult(itemScores)
  }
}
```

Sources: [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:114-180]()

## Template Submission Process

The community can contribute new engine templates to the gallery by:

1. Creating a template with proper directory structure:
   ```
   data/          # Sample data or related files
   project/       # Build configuration
   src/           # Template source code
   README.md      # Documentation
   build.sbt      # Build definition
   engine.json    # Engine configuration
   template.json  # Template metadata
   ```

2. Including comprehensive documentation with:
   - Overview of the template
   - Required events and data
   - Query and prediction format
   - Sample data and usage instructions

3. Submitting a pull request that adds the template to the gallery YAML file

Sources: [docs/manual/source/community/submit-template.html.md:21-82]()

## Conclusion

Engine templates are a fundamental building block in PredictionIO that enable rapid development of machine learning applications. By providing standardized implementations of common ML tasks and following the DASE architecture, templates significantly reduce the effort required to deploy production-ready predictive services while maintaining flexibility for customization.

For specific templates, see the following pages:
- [Recommendation Engine Templates](#4.1)
- [Classification Engine Templates](#4.2)
- [Other Engine Templates](#4.3)

---

