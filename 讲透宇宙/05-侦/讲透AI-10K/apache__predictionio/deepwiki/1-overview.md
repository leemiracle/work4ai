<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
- [docs/manual/source/archived/launch-aws.html.md.erb](docs/manual/source/archived/launch-aws.html.md.erb)
- [docs/manual/source/batchpredict/index.html.md](docs/manual/source/batchpredict/index.html.md)
- [docs/manual/source/cli/index.html.md](docs/manual/source/cli/index.html.md)
- [docs/manual/source/community/contribute-code.html.md](docs/manual/source/community/contribute-code.html.md)
- [docs/manual/source/community/contribute-sdk.html.md](docs/manual/source/community/contribute-sdk.html.md)
- [docs/manual/source/community/contribute-webhook.html.md](docs/manual/source/community/contribute-webhook.html.md)
- [docs/manual/source/community/projects.html.md](docs/manual/source/community/projects.html.md)
- [docs/manual/source/customize/dase.html.md.erb](docs/manual/source/customize/dase.html.md.erb)
- [docs/manual/source/customize/index.html.md](docs/manual/source/customize/index.html.md)
- [docs/manual/source/customize/troubleshooting.html.md](docs/manual/source/customize/troubleshooting.html.md)
- [docs/manual/source/datacollection/batchimport.html.md](docs/manual/source/datacollection/batchimport.html.md)
- [docs/manual/source/datacollection/eventapi.html.md](docs/manual/source/datacollection/eventapi.html.md)
- [docs/manual/source/datacollection/eventmodel.html.md.erb](docs/manual/source/datacollection/eventmodel.html.md.erb)
- [docs/manual/source/datacollection/index.html.md](docs/manual/source/datacollection/index.html.md)
- [docs/manual/source/deploy/index.html.md](docs/manual/source/deploy/index.html.md)
- [docs/manual/source/deploy/monitoring.html.md](docs/manual/source/deploy/monitoring.html.md)
- [docs/manual/source/evaluation/evaluationdashboard.html.md](docs/manual/source/evaluation/evaluationdashboard.html.md)
- [docs/manual/source/evaluation/history.html.md](docs/manual/source/evaluation/history.html.md)
- [docs/manual/source/evaluation/index.html.md](docs/manual/source/evaluation/index.html.md)
- [docs/manual/source/images/monit.png](docs/manual/source/images/monit.png)
- [docs/manual/source/index.html.md.erb](docs/manual/source/index.html.md.erb)
- [docs/manual/source/install/install-docker.html.md.erb](docs/manual/source/install/install-docker.html.md.erb)
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



Apache PredictionIO is an open source machine learning server built on top of a powerful stack of open source technologies. It provides a comprehensive framework for developers and data scientists to build, evaluate, and deploy machine learning applications with minimal effort. This document introduces the key components, architecture, and concepts of PredictionIO.

## System Architecture

PredictionIO consists of several integrated components that work together to provide a complete machine learning platform:

```mermaid
graph TD
    Client["Client Applications"] -->|"Sends events"| EventServer["Event Server"]
    Client -->|"Makes predictions"| EngineServer["Engine Server"]
    CLI["Command Line Interface"] -->|"Manages"| EventServer
    CLI -->|"Builds, trains, deploys"| EngineServer
    EventServer -->|"Stores events"| Storage
    EngineServer -->|"Reads/writes models"| Storage
    EngineServer -->|"Processes data"| Spark["Apache Spark"]
    
    subgraph "Storage Layer"
        ES["Elasticsearch"]
        JDBC["PostgreSQL/MySQL"]
        HB["HBase"]
        S3["S3 Storage"]
        LocalFS["Local File System"]
    end
```

Sources: [README.md:23-28](), [docs/manual/source/index.html.md.erb:25-46]()

The main components are:

1. **Event Server**: Collects data in an event-based style via a RESTful API. This server stores user behaviors, item properties, and other events that can be used for training machine learning models.

2. **Engine Server**: Deploys trained prediction engines as web services that respond to real-time queries.

3. **Command Line Interface (CLI)**: Provides tools for managing applications, building, training, and deploying engines.

4. **Storage Layer**: A flexible storage architecture supporting multiple backends for different types of data:
   - Metadata storage: Elasticsearch, PostgreSQL, MySQL
   - Event data storage: Elasticsearch, HBase, PostgreSQL, MySQL
   - Model data storage: PostgreSQL, MySQL, HDFS, S3, Local File System

5. **Apache Spark**: Used for distributed data processing and model training.

## DASE Architecture (Engine Templates)

The core of PredictionIO is its DASE architecture (Data Source, Algorithm, Serving, Evaluation) which provides a standardized framework for building prediction engines:

```mermaid
graph TD
    subgraph "DASE Architecture"
        DS["Data Source"] --> Prep["Preparator"]
        Prep --> Algo["Algorithm"]
        Algo --> Serv["Serving"]
    end
    
    subgraph "Evaluation"
        DS --> Eval["Evaluation"]
        Algo --> Eval
    end
    
    EventStore["Event Store"] -->|"Read Data"| DS
    Algo -->|"Train"| Model[("Trained Model")]
    Model -->|"Predict"| Serv
    Query["Query Input"] -->|"Request"| Serv
    Serv -->|"Response"| Prediction["Prediction Result"]
```

Sources: [docs/manual/source/customize/index.html.md:22-46](), [docs/manual/source/customize/dase.html.md.erb:24-246]()

Components of the DASE architecture:

1. **Data Source**: Reads data from the Event Store and transforms it into a format suitable for training. Implements `readTraining()` method using the `PEventStore` API to access stored events.

2. **Preparator**: Preprocesses the data and prepares it for algorithm training. Implements the `prepare()` method to transform `TrainingData` into `PreparedData`.

3. **Algorithm**: Contains the machine learning implementation with two key methods:
   - `train()`: Builds a predictive model using prepared data
   - `predict()`: Uses the trained model to make predictions

4. **Serving**: Processes prediction queries and returns results. Can combine outputs from multiple algorithms if needed.

5. **Evaluation**: Provides metrics and tools to evaluate prediction accuracy.

## Data Flow

The following sequence diagram illustrates the typical data flow in PredictionIO:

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

Sources: [docs/manual/source/start/index.html.md:30-38](), [docs/manual/source/datacollection/eventapi.html.md:22-32]()

## Event Model

PredictionIO's Event Server collects data using a flexible event model that can represent various types of interactions and properties:

| Event Type | Purpose | Example |
|------------|---------|---------|
| Generic Events | User actions/behaviors | User views item, user rates product |
| Property Events | Entity property changes | Set user properties, update item attributes |
| System Events | Entity management | Create/delete users or items |

Events follow this format:

```json
{
  "event": "view",
  "entityType": "user",
  "entityId": "u123",
  "targetEntityType": "item",
  "targetEntityId": "i456",
  "properties": {
    "someProperty": "value1",
    "anotherProperty": 2
  },
  "eventTime": "2023-01-15T14:30:45.123Z"
}
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:100-126](), [docs/manual/source/datacollection/eventmodel.html.md.erb:38-77]()

## Storage Architecture

PredictionIO implements a flexible storage architecture:

```mermaid
graph TD
    PIO["PredictionIO"] --> Repos["Storage Repositories"]
    
    Repos --> MetaRepo["Metadata Repository"]
    Repos --> EventRepo["Event Data Repository"]
    Repos --> ModelRepo["Model Data Repository"]
    
    MetaRepo --> MetaSources["Metadata Sources"]
    EventRepo --> EventSources["Event Data Sources"]
    ModelRepo --> ModelSources["Model Data Sources"]
    
    MetaSources --> ESPG["Elasticsearch/PostgreSQL"]
    EventSources --> ESPGHB["Elasticsearch/PostgreSQL/HBase"]
    ModelSources --> PGFS["PostgreSQL/HDFS/S3/LocalFS"]
    
    subgraph "Configuration"
        Config["pio-env.sh"]
    end
    
    Config --> MetaRepo
    Config --> EventRepo
    Config --> ModelRepo
```

Sources: [docs/manual/source/system/anotherdatastore.html.md](), [RELEASE.md:42-57]()

## Development Workflow

The typical development workflow with PredictionIO:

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

Sources: [docs/manual/source/cli/index.html.md:43-76](), [docs/manual/source/deploy/index.html.md:28-34]()

1. **Create an App**: `pio app new <APP_NAME>` creates a new application in PredictionIO
2. **Collect Data**: Send events to the Event Server
3. **Build Engine**: `pio build` compiles the engine code
4. **Train Engine**: `pio train` trains a model using collected data
5. **Deploy Engine**: `pio deploy` launches the engine as a web service
6. **Make Predictions**: Send queries to the deployed engine

Advanced options include:
- **Evaluate Performance**: `pio eval` tests different algorithms/parameters
- **Batch Predictions**: `pio batchpredict` processes multiple predictions efficiently

## Available Engine Templates

PredictionIO provides ready-to-use templates for common machine learning tasks:

| Template Type | Examples | Use Case |
|--------------|----------|----------|
| Recommendation | Universal Recommender, E-Commerce, Similar Product | Suggest items to users |
| Classification | Text Classification, Lead Scoring | Categorize items or predict outcomes |
| Regression | Various regression models | Predict numerical values |
| NLP | Text Classification | Process and analyze text data |

Sources: [docs/manual/source/data/nav/main.yml:166-249](), [docs/manual/source/templates/index.html.md]()

## Integration Options

PredictionIO offers multiple integration options for different programming languages:

1. **Official SDKs**:
   - Java & Android
   - PHP
   - Python
   - Ruby

2. **REST APIs**:
   - Event API: `http://localhost:7070/events.json?accessKey=<ACCESS_KEY>`
   - Query API: `http://localhost:8000/queries.json`

3. **Community SDKs**: Additional language support provided by the community

Sources: [docs/manual/source/sdk/index.html.md:22-31](), [docs/manual/source/appintegration/index.html.md:21-33]()

## Advanced Features

PredictionIO includes several advanced features:

1. **Batch Predictions**: Process multiple predictions efficiently using Spark
   - Command: `pio batchpredict --input <file> --output <directory>`

2. **Evaluation Dashboard**: Web interface for comparing algorithm performance
   - Command: `pio dashboard`

3. **Engine Variants**: Deploy multiple versions of engines with different configurations

4. **Webhooks**: Collect data from third-party services through webhook connectors

Sources: [docs/manual/source/batchpredict/index.html.md:22-47](), [docs/manual/source/evaluation/evaluationdashboard.html.md:22-39]()

## Recent Developments

Recent PredictionIO releases have added:

- Support for Spark 2.2, 2.3, and 2.4
- Elasticsearch 5.x and 6.x compatibility
- PySpark support
- S3 model data storage
- Batch prediction capabilities
- Docker support

Sources: [RELEASE.md:24-57](), [docs/manual/source/install/install-docker.html.md.erb:24-52]()

PredictionIO provides an excellent foundation for building machine learning applications by combining the power of modern open-source technologies with a developer-friendly framework.

---

