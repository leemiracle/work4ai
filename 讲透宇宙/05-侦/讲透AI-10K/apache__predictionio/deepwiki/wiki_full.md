# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/algorithm/index.html.md](docs/manual/source/algorithm/index.html.md)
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
- [docs/manual/source/install/sdk.html.md](docs/manual/source/install/sdk.html.md)
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/partials/nav/_main.html.slim](docs/manual/source/partials/nav/_main.html.slim)
- [docs/manual/source/partials/shared/install/_dependent_services.html.erb](docs/manual/source/partials/shared/install/_dependent_services.html.erb)
- [docs/manual/source/partials/shared/install/_hbase.html.erb](docs/manual/source/partials/shared/install/_hbase.html.erb)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/resources/upgrade.html.md](docs/manual/source/resources/upgrade.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/download.html.md](docs/manual/source/start/download.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



This document describes the overall architecture of Apache PredictionIO, explaining the main components and how they interact with each other. It provides a technical overview of how the system is designed to support machine learning workflows from data collection to prediction serving. For information about specific topics, see the related wiki pages such as [Event Server Overview](#3.1), [Engine Templates](#4), or [Storage Layer](#6).

## Core Components Overview

PredictionIO consists of several main components that work together to create a complete machine learning server platform:

- **Event Server**: Collects and stores data from applications
- **Engine Server**: Hosts machine learning models and handles prediction queries
- **Command Line Interface**: Manages the lifecycle of engines and applications
- **Storage Layer**: Configurable storage backends for different types of data
- **Engine Templates**: Reusable templates for common machine learning tasks

### High-Level System Architecture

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

Sources: [README.md:23-28](), [docs/manual/source/index.html.md.erb:24-46]()

## DASE Architecture

The DASE architecture (Data Source, Algorithm, Serving, Evaluation) is the core pattern for building prediction engines in PredictionIO. Each engine component is designed to be modular and customizable.

### DASE Components

1. **Data Source**: Reads data from the Event Store and transforms it into a desired format for training
2. **Preparator**: Preprocesses the data and forwards it to the algorithm (sometimes considered part of Data Source)
3. **Algorithm**: Implements the machine learning algorithm and constructs the predictive model
4. **Serving**: Takes prediction queries and returns results, optionally combining results from multiple algorithms
5. **Evaluation**: Quantifies prediction accuracy with numerical scores

### DASE Architecture Diagram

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
    
    EventSource["Event Store"] -->|"Read Data"| DS
    Algo -->|"Train"| Model[("Trained Model")]
    Model -->|"Predict"| Serv
    Query["Query Input"] -->|"Request"| Serv
    Serv -->|"Response"| Prediction["Prediction Result"]
```

Sources: [docs/manual/source/customize/index.html.md:21-46](), [docs/manual/source/customize/dase.html.md.erb:22-246]()

## Training and Prediction Workflows

PredictionIO handles two main workflows: training and prediction.

### Training Workflow

During training (`pio train`), the system:
1. Data Source reads data from Event Store
2. Preparator preprocesses the data
3. Algorithm trains the model
4. Model is saved to storage

### Prediction Workflow 

During prediction serving (`pio deploy`):
1. Engine Server loads the trained model
2. Client sends query to Engine Server
3. Serving layer processes the query using the model
4. Prediction result is returned to client

### Data Flow Sequence Diagram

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

Sources: [docs/manual/source/datacollection/eventapi.html.md:22-398](), [docs/manual/source/deploy/index.html.md:22-93]()

## Storage Architecture

PredictionIO's storage architecture is highly configurable and supports multiple backends for different types of data. The system requires three types of storage repositories:

1. **Metadata Repository**: Stores system metadata (apps, engine instances, etc.)
2. **Event Data Repository**: Stores events collected from applications
3. **Model Data Repository**: Stores trained machine learning models

These repositories can be configured to use different storage backends.

| Repository Type | Supported Backends |
|-----------------|-------------------|
| Metadata | Elasticsearch, PostgreSQL, MySQL |
| Event Data | Elasticsearch, PostgreSQL, MySQL, HBase |
| Model Data | PostgreSQL, MySQL, HDFS, S3, Local File System |

### Storage Architecture Diagram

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

Sources: [docs/manual/source/resources/upgrade.html.md:93-106](), [docs/manual/source/partials/shared/install/_hbase.html.erb:18-73]()

## Event Server

The Event Server is responsible for collecting data in an event-based style. It provides a RESTful API for applications to send events and uses configured storage backends to store the data.

### Event Types

The Event Server handles several types of events:

1. **Generic events**: Events performed by an entity (e.g., user views item)
2. **Property change events**: Special events for tracking entity properties
   - `$set`: Sets properties of an entity
   - `$unset`: Unsets properties of an entity
   - `$delete`: Deletes an entity
3. **Batch events**: For bulk import of events

### Event Server Architecture

```mermaid
graph TD
    App["Client Application"] -->|"HTTP/SDK"| EventAPI["Event API"]
    EventAPI --> EventValidation["Event Validation"]
    EventValidation --> EventStorage["Event Storage"]
    EventStorage --> StorageBackend["Storage Backend"]
    
    subgraph "Event Server"
        EventAPI
        EventValidation
        EventStorage
    end
    
    subgraph "Storage Backends"
        HBase["HBase"]
        PGSQL["PostgreSQL"]
        ES["Elasticsearch"]
    end
    
    StorageBackend --> HBase
    StorageBackend --> PGSQL
    StorageBackend --> ES
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:22-296](), [docs/manual/source/datacollection/eventmodel.html.md.erb:22-366]()

## Development and Deployment Workflow

The typical workflow for developing and deploying a PredictionIO application follows these steps:

1. Create an app in PredictionIO: `pio app new`
2. Collect events through Event Server
3. Build the engine: `pio build`
4. Train the model: `pio train`
5. Deploy the engine as a service: `pio deploy`
6. Make prediction queries to the deployed engine

### Development Workflow Diagram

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

Sources: [docs/manual/source/cli/index.html.md:21-76](), [docs/manual/source/deploy/index.html.md:22-93]()

## Engine Templates

PredictionIO provides a gallery of engine templates for common machine learning tasks. These templates can be downloaded, customized, and deployed to solve specific business problems.

### Common Engine Templates

| Template Type | Examples | Use Case |
|---------------|----------|----------|
| Recommendation | Universal Recommender, E-Commerce | Item recommendations |
| Classification | Text Classification, Lead Scoring | Categorizing items |
| Regression | Various | Predicting numerical values |
| Similarity | Similar Product | Finding similar items |
| Custom | N/A | Build from scratch |

### Engine Template Architecture

```mermaid
graph TD
    PIO["PredictionIO"] --> Templates["Engine Templates"]
    
    Templates --> Recommenders["Recommender Engines"]
    Templates --> Classification["Classification Engines"]
    Templates --> Regression["Regression Engines"]
    Templates --> NLP["NLP Engines"]
    Templates --> Other["Other Engines"]
    
    Recommenders --> Universal["Universal Recommender"]
    Recommenders --> ECommerce["E-Commerce Recommender"]
    Recommenders --> SimilarProduct["Similar Product"]
    
    Classification --> TextClass["Text Classification"]
    Classification --> LeadScoring["Lead Scoring"]
    
    NLP --> TextClass
    
    Other --> ComplementaryPurch["Complementary Purchase"]
```

Sources: [docs/manual/source/start/download.html.md:21-32](), [docs/manual/data/nav/main.yml:156-205]()

## Build and Deployment Options

PredictionIO supports multiple deployment options to suit different environments:

1. **Binary Installation**: Standard installation from source or binary
2. **Docker Deployment**: Containerized deployment
3. **AWS Marketplace**: Cloud deployment on AWS

### Build and Deployment Architecture

```mermaid
flowchart LR
    BuildSBT["build.sbt"] --> SBT["SBT Build"]
    SBT --> Distribution["PredictionIO Distribution"]
    
    Distribution --> BinaryInstall["Binary Installation"]
    Distribution --> DockerDeploy["Docker Deployment"]
    Distribution --> AWSMarketplace["AWS Marketplace"]
    
    subgraph "Deployment Options"
        BinaryInstall
        DockerDeploy
        AWSMarketplace
    end
    
    subgraph "Engine Development & Deployment"
        EngineDev["Engine Development"]
        EngineBuild["pio build"]
        EngineTrain["pio train"]
        EngineDeploy["pio deploy"]
    end
    
    EngineDev --> EngineBuild
    EngineBuild --> EngineTrain
    EngineTrain --> EngineDeploy
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:21-128](), [docs/manual/source/archived/launch-aws.html.md.erb:21-78]()

## Summary

Apache PredictionIO's architecture follows a modular design that separates concerns among different components. The DASE architecture provides a consistent pattern for building prediction engines, while the flexible storage architecture allows for various backend configurations. The CLI tools and engine templates simplify development and deployment workflows.

The system is designed to scale horizontally, with Apache Spark providing distributed computation capabilities for training models on large datasets. The event-based data collection model allows for flexible modeling of user behaviors and entity properties.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/images/monit.png](docs/manual/source/images/monit.png)
- [docs/manual/source/index.html.md.erb](docs/manual/source/index.html.md.erb)
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/partials/shared/dase/_dase.html.md.erb](docs/manual/source/partials/shared/dase/_dase.html.md.erb)
- [docs/manual/source/resources/faq.html.md](docs/manual/source/resources/faq.html.md)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)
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



This document explains the fundamental concepts that make up Apache PredictionIO, including its architecture, components, event model, and engine patterns. It provides a technical foundation for understanding how PredictionIO works as a machine learning server. For detailed information about system architecture, see [System Architecture](#1.1).

## Platform Components

PredictionIO consists of several core components that work together to provide its machine learning capabilities:

```mermaid
graph TD
    subgraph "PredictionIO Platform"
        CLI["CLI Tools"] --> EventServer["Event Server"]
        CLI --> EngineServer["Engine Server"]
        EventServer --> DataStorage["Storage Layer"]
        EngineServer --> DataStorage
        EngineServer --> SparkML["Apache Spark MLlib"]
    end
    
    App["Application"] -- "Events" --> EventServer
    App -- "Queries" --> EngineServer
    EngineServer -- "Predictions" --> App
```

- **Event Server**: Collects and stores data about user actions and item properties
- **Engine Server**: Serves prediction requests using trained machine learning models
- **CLI Tools**: Command-line interface for managing apps, building engines, training models, and deployment
- **Storage Layer**: Underlying storage for events, metadata, and models

The Event Server collects data from your application through REST APIs or SDK clients. The Engine Server processes prediction queries and returns responses using trained models. The CLI tools provide commands for managing the entire workflow.

Sources: [docs/manual/source/index.html.md:21-46](). [docs/manual/source/start/index.html.md:21-42]().

## DASE Architecture

PredictionIO engines follow the DASE architecture pattern, which stands for **D**ata Source, **A**lgorithm, **S**erving, and **E**valuation:

```mermaid
graph LR
    subgraph "DASE Architecture"
        DS["Data Source"] --> PREP["Preparator"]
        PREP --> ALGO["Algorithm"]
        ALGO --> SERV["Serving"]
    end
    
    ES["Event Store"] --> DS
    ALGO -- "Train" --> MODEL[("Model")]
    MODEL -- "Predict" --> SERV
    QUERY["Query"] --> SERV
    SERV --> RESULT["Prediction Result"]
    
    subgraph "Evaluation"
        EVAL["Evaluation"]
        DS --> EVAL
        ALGO --> EVAL
    end
```

- **Data Source**: Reads events from storage and prepares training data
- **Preparator**: Preprocesses training data for the algorithm
- **Algorithm**: Builds predictive models using the prepared data
- **Serving**: Processes queries and returns predictions
- **Evaluation**: Tests and validates engine performance

Each component is modular and can be customized to suit specific needs, providing flexibility in how your machine learning application is built.

Sources: [docs/manual/source/customize/index.html.md:1-15](). [docs/manual/source/templates/recommendation/dase.html.md.erb:70-98]().

## Engine Development Workflow

Building and deploying a predictive engine with PredictionIO follows this workflow:

```mermaid
flowchart LR
    AppCreate["pio app new"] --> EventCollect["Event Collection"]
    EventCollect --> Build["pio build"]
    Build --> Train["pio train"]
    Train --> Deploy["pio deploy"]
    Deploy --> Query["Query Engine API"]
    
    subgraph "Optional Steps"
        Eval["pio eval"]
        Batch["pio batchpredict"]
    end
    
    Train --> Eval
    Train --> Batch
```

1. Create an application with `pio app new`
2. Collect events through the Event API
3. Build the engine with `pio build`
4. Train a model with `pio train`
5. Deploy the engine with `pio deploy`
6. Query the engine for predictions

This workflow is managed through the command-line interface, allowing you to iterate on your machine learning models in a structured way.

Sources: [docs/manual/source/deploy/index.html.md:21-58](). [docs/manual/source/evaluation/paramtuning.html.md:47-57]().

## Event Model

Events are the core data structure in PredictionIO, representing interactions between entities in your application:

```mermaid
graph TD
    subgraph "Event Types"
        GE["Generic Events"]
        PE["Property Events"]
        BE["Batch Events"]
    end
    
    GE --> ER["Event Record"]
    PE --> ER
    BE --> ER
    
    subgraph "Special Property Events"
        SET["$set - Set Properties"]
        UNSET["$unset - Unset Properties"] 
        DEL["$delete - Delete Entity"]
    end
    
    PE --- SET
    PE --- UNSET
    PE --- DEL
    
    ER --> ES["Event Store"]
```

An event consists of:
- `event`: Type of event (e.g., "view", "purchase", "$set")
- `entityType`: Type of the entity performing the action (e.g., "user")
- `entityId`: Unique identifier for the entity
- `targetEntityType`: Type of the target entity (optional)
- `targetEntityId`: Unique identifier for the target entity (optional)
- `properties`: Additional data associated with the event
- `eventTime`: When the event occurred

### Event Types

| Event Type | Purpose | Example |
|------------|---------|---------|
| Generic Events | Record actions or interactions | User views an item |
| Property Events | Manage entity properties | Set user preferences |
| Batch Events | Import multiple events at once | Bulk data import |

### Special Property Events

- **$set**: Creates or updates entity properties
- **$unset**: Removes properties from an entity
- **$delete**: Deletes an entity

Sources: [docs/manual/source/datacollection/eventapi.html.md:20-167](). [docs/manual/source/datacollection/eventmodel.html.md.erb:20-366]().

## Storage Architecture

PredictionIO uses a flexible storage architecture that supports multiple backends:

```mermaid
graph TD
    PIO["PredictionIO"] --> REPOS["Storage Repositories"]
    
    REPOS --> META["Metadata Repository"]
    REPOS --> EVENT["Event Data Repository"]
    REPOS --> MODEL["Model Data Repository"]
    
    META --> METASRC["Metadata Sources"]
    EVENT --> EVENTSRC["Event Data Sources"]
    MODEL --> MODELSRC["Model Data Sources"]
    
    METASRC --> ESPG["Elasticsearch/PostgreSQL"]
    EVENTSRC --> ESPHB["Elasticsearch/PostgreSQL/HBase"]
    MODELSRC --> HDFSFS["PostgreSQL/HDFS/LocalFS"]
    
    CONFIG["pio-env.sh"] --> META
    CONFIG --> EVENT
    CONFIG --> MODEL
```

The storage layer is divided into three repositories:

1. **Metadata Repository**: Stores engine and application metadata
2. **Event Data Repository**: Stores events collected by the Event Server
3. **Model Data Repository**: Stores trained machine learning models

Each repository can use different storage backends:
- Elasticsearch: Used for metadata and event storage
- HBase: Commonly used for event storage
- PostgreSQL/MySQL: Alternative for metadata and event storage
- HDFS/Local Filesystem: For model storage

The storage configuration is defined in the `pio-env.sh` file, making it adaptable to different deployment scenarios.

Sources: [docs/manual/source/resources/faq.html.md:97-124](). [docs/manual/source/system/anotherdatastore.html.md]().

## Engine Templates

PredictionIO provides reusable engine templates for common machine learning tasks:

```mermaid
graph TD
    PIO["PredictionIO"] --> TEMPLATES["Engine Templates"]
    
    TEMPLATES --> RECOM["Recommendation Engines"]
    TEMPLATES --> CLASS["Classification Engines"]
    TEMPLATES --> REG["Regression Engines"]
    TEMPLATES --> NLP["NLP Engines"]
    TEMPLATES --> OTHER["Other Engines"]
    
    RECOM --> REC1["Universal Recommender"]
    RECOM --> REC2["E-Commerce Recommender"]
    RECOM --> REC3["Similar Product"]
    
    CLASS --> CLASS1["Text Classification"]
    CLASS --> CLASS2["Lead Scoring"]
    
    OTHER --> CP["Complementary Purchase"]
```

Templates serve as starting points for building specific types of prediction engines. Each template implements the DASE architecture with components customized for particular machine learning tasks.

### Common Engine Templates

| Template | Purpose | Key Features |
|----------|---------|--------------|
| Recommendation | Recommend items to users | Collaborative filtering, ALS algorithm |
| E-Commerce | Product recommendations | Support for views, purchases, ratings |
| Similar Product | Find similar items | Item-to-item similarity |
| Classification | Categorize items | Naive Bayes, Random Forest |
| Lead Scoring | Score sales leads | Priority ranking of leads |

Templates can be customized by modifying their DASE components to meet specific requirements.

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:21-98](). [docs/manual/source/templates/classification/dase.html.md.erb:21-74](). [docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb:21-70]().

## Query-Prediction Flow

When a deployed engine receives a query, it processes it through several steps to generate a prediction:

```mermaid
sequenceDiagram
    participant App as Application
    participant ES as Engine Server
    participant AL as Algorithm
    participant SV as Serving
    participant M as Model
    
    App->>ES: Query JSON
    ES->>AL: Parse Query object
    AL->>M: Load trained model
    AL->>AL: Apply algorithm to query
    AL->>SV: Raw prediction result
    SV->>SV: Process result
    SV->>ES: Final prediction
    ES->>App: JSON response
```

1. Application sends a JSON query to the Engine Server
2. Query is parsed into a Query object defined by the engine
3. The algorithm component loads the trained model
4. The algorithm applies the model to the query data
5. Raw prediction results are passed to the Serving component
6. Serving processes and possibly combines multiple algorithm results
7. The Engine Server returns the final prediction as JSON

Each engine defines its own Query and PredictedResult classes that determine the format of the input and output.

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:27-65](). [docs/manual/source/templates/recommendation/dase.html.md.erb:29-65]().

## Evaluation Framework

PredictionIO includes a comprehensive evaluation framework for testing and tuning engines:

```mermaid
graph TD
    DATA["Training Data"] --> SPLIT["K-Fold Splitting"]
    SPLIT --> TRAIN["Training Set"]
    SPLIT --> VAL["Validation Set"]
    
    TRAIN --> EP1["Engine Params Set 1"]
    TRAIN --> EP2["Engine Params Set 2"]
    TRAIN --> EP3["Engine Params Set 3"]
    
    EP1 --> MODEL1["Model 1"]
    EP2 --> MODEL2["Model 2"]
    EP3 --> MODEL3["Model 3"]
    
    MODEL1 --> EVAL["Metric Evaluator"]
    MODEL2 --> EVAL
    MODEL3 --> EVAL
    VAL --> EVAL
    
    EVAL --> BEST["Best Engine Params"]
    BEST --> DEPLOY["pio deploy"]
```

The evaluation framework enables:

- Hyperparameter tuning to find optimal engine parameters
- K-fold cross-validation to ensure model robustness
- Custom evaluation metrics for specific business objectives
- Automated selection of the best performing model

This allows you to systematically improve your models' performance before deployment.

Sources: [docs/manual/source/evaluation/index.html.md:21-57](). [docs/manual/source/evaluation/paramtuning.html.md:121-157]().

## Command-Line Interface (CLI)

The `pio` command-line interface is the primary tool for interacting with PredictionIO:

| Command | Purpose | Example |
|---------|---------|---------|
| `pio status` | Check system status | `pio status` |
| `pio app new` | Create a new application | `pio app new MyApp` |
| `pio app list` | List all applications | `pio app list` |
| `pio build` | Build an engine | `pio build` |
| `pio train` | Train a model | `pio train` |
| `pio deploy` | Deploy an engine as a service | `pio deploy` |
| `pio eval` | Evaluate engine performance | `pio eval org.example.Evaluation org.example.EngineParamsList` |
| `pio eventserver` | Start the Event Server | `pio eventserver` |

The CLI provides a unified interface for the complete machine learning lifecycle, from data collection to model deployment.

Sources: [docs/manual/source/cli/index.html.md](). [docs/manual/source/evaluation/paramtuning.html.md:47-57]().

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [README.md](README.md)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/archived/launch-aws.html.md.erb](docs/manual/source/archived/launch-aws.html.md.erb)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-docker.html.md.erb](docs/manual/source/install/install-docker.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This document provides a comprehensive guide to installing Apache PredictionIO on your system. It covers the different installation methods available, system requirements, and step-by-step instructions for each approach. For information about using PredictionIO after installation, see [Getting Started](#3).

## System Requirements

Before installing PredictionIO, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Java | Java SE Development Kit 8 |
| Apache Spark | Version 2.0+ |
| Apache Hadoop | Version 2.6 or 2.7 |
| Storage Options | One of the following combinations: <br>- PostgreSQL 9.6 or MySQL 5.1<br>- Apache HBase 1.2<br>- Elasticsearch 6.x (5.6 deprecated) |
| Operating System | Linux, macOS or systems that support the above software |
| Memory | Minimum 4GB RAM (8GB+ recommended) |
| Disk Space | 300MB for PredictionIO + additional space for data |

Sources: [docs/manual/source/install/index.html.md.erb:21-35](), [build.sbt:58-67]()

## Installation Methods Overview

PredictionIO offers several installation methods to suit different deployment needs:

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    Binary["Binary Installation
    - Simple setup
    - Pre-built packages"]
    Source["Source Installation
    - Customizable build
    - Latest features"]
    Docker["Docker Installation
    - Containerized
    - Isolated environment"]
    AWS["AWS Marketplace
    - Cloud deployment
    - Managed infrastructure"]

    Start --> Binary
    Start --> Source
    Start --> Docker
    Start --> AWS
```

Sources: [README.md:42-48](), [docs/manual/source/install/index.html.md.erb:37-54]()

## Binary Installation

The binary installation method is the quickest way to get started with PredictionIO.

### Download Binary Distribution

1. Download the latest release from an Apache mirror:
   ```
   wget https://archive.apache.org/dist/predictionio/0.14.0/apache-predictionio-0.14.0-bin.tar.gz
   ```

2. Verify the release using signatures and checksums:
   ```
   # Download KEYS file
   wget https://www.apache.org/dist/predictionio/KEYS
   
   # Import keys
   gpg --import KEYS
   
   # Verify the release
   gpg --verify apache-predictionio-0.14.0-bin.tar.gz.asc apache-predictionio-0.14.0-bin.tar.gz
   ```

3. Extract the archive:
   ```
   tar zxvf apache-predictionio-0.14.0-bin.tar.gz
   ```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:25-61]()

## Source Installation

Building from source gives you more control over PredictionIO's components.

### Getting the Source Code

1. Download the source release:
   ```
   wget https://archive.apache.org/dist/predictionio/0.14.0/apache-predictionio-0.14.0.tar.gz
   ```

2. Verify the release:
   ```
   gpg --verify apache-predictionio-0.14.0.tar.gz.asc apache-predictionio-0.14.0.tar.gz
   ```

3. Extract the source:
   ```
   tar zxvf apache-predictionio-0.14.0.tar.gz
   ```

### Building from Source

1. Navigate to the source directory:
   ```
   cd apache-predictionio-0.14.0
   ```

2. Build using the make-distribution script:
   ```
   ./make-distribution.sh
   ```

   You can customize the build by passing additional parameters:
   ```
   ./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.4.2
   ```

3. Extract the built distribution:
   ```
   tar zxvf PredictionIO-0.14.0.tar.gz
   ```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:63-125](), [make-distribution.sh:1-124]()

### Customization Options

When building from source, you can customize various components:

| Parameter | Description | Default |
|-----------|-------------|---------|
| scala.version | Scala version | 2.11.12 |
| spark.version | Apache Spark version | 2.1.3 |
| hadoop.version | Apache Hadoop version | 2.7.7 |
| elasticsearch.version | Elasticsearch version | 6.8.1 |
| hbase.version | Apache HBase version | 1.2.6 |

Sources: [build.sbt:38-70](), [make-distribution.sh:32-71]()

## Installing Dependencies

After obtaining the PredictionIO distribution, you need to set up its dependencies.

```mermaid
flowchart TD
    PIO["PredictionIO"]
    Spark["Apache Spark"]
    Storage["Storage Layer"]
    PGSQL["PostgreSQL"]
    MySQL["MySQL"]
    ES["Elasticsearch"]
    HBase["HBase"]
    HDFS["HDFS"]
    S3["S3"]
    LocalFS["Local File System"]
    
    PIO --> Spark
    PIO --> Storage
    Storage --> PGSQL
    Storage --> MySQL
    Storage --> ES
    Storage --> HBase
    Storage --> HDFS
    Storage --> S3
    Storage --> LocalFS
```

Sources: [bin/install.sh:20-26](), [conf/pio-env.sh.template:26-107]()

### Using the Automated Installation Script

PredictionIO provides an automated installation script that can set up everything for you:

1. Run the installation script:
   ```
   curl -sSL https://raw.githubusercontent.com/apache/predictionio/master/bin/install.sh | bash
   ```

2. The script will:
   - Detect your operating system
   - Install Java if needed
   - Set up PredictionIO in $HOME/PredictionIO
   - Install and configure Spark
   - Set up your chosen storage options

3. You can customize the installation by answering the prompts during the installation process.

Sources: [bin/install.sh:1-486]()

### Manual Dependency Installation

If you prefer to install dependencies manually:

#### 1. Spark Setup

1. Create a vendors directory:
   ```
   mkdir PredictionIO-0.14.0/vendors
   ```

2. Download and install Spark:
   ```
   wget https://archive.apache.org/dist/spark/spark-2.4.0/spark-2.4.0-bin-hadoop2.7.tgz
   tar xvfz spark-2.4.0-bin-hadoop2.7.tgz -C PredictionIO-0.14.0/vendors
   ```

3. Update the Spark configuration in `conf/pio-env.sh`:
   ```
   SPARK_HOME=/path/to/PredictionIO-0.14.0/vendors/spark-2.4.0-bin-hadoop2.7
   ```

#### 2. Storage Backend Setup

Choose one of the following storage options:

##### Option 1: PostgreSQL

1. Install PostgreSQL:
   ```
   # For Debian/Ubuntu
   sudo apt-get install postgresql-9.6
   
   # Create database and user
   sudo -u postgres createdb pio
   sudo -u postgres createuser -P pio
   ```

2. Download JDBC driver:
   ```
   wget https://jdbc.postgresql.org/download/postgresql-42.0.0.jar -P PredictionIO-0.14.0/lib/
   ```

3. Configure in `conf/pio-env.sh` (already set by default).

##### Option 2: Elasticsearch + HBase

1. Install Elasticsearch:
   ```
   wget https://download.elasticsearch.org/elasticsearch/elasticsearch/elasticsearch-6.8.1.tar.gz
   tar zxf elasticsearch-6.8.1.tar.gz -C PredictionIO-0.14.0/vendors
   ```

2. Configure Elasticsearch:
   ```
   echo 'network.host: 127.0.0.1' >> PredictionIO-0.14.0/vendors/elasticsearch-6.8.1/config/elasticsearch.yml
   ```

3. Install HBase:
   ```
   wget http://archive.apache.org/dist/hbase/1.2.6/hbase-1.2.6-bin.tar.gz
   tar zxf hbase-1.2.6-bin.tar.gz -C PredictionIO-0.14.0/vendors
   ```

4. Configure HBase:
   ```
   cat > PredictionIO-0.14.0/vendors/hbase-1.2.6/conf/hbase-site.xml << EOT
   <configuration>
     <property>
       <name>hbase.rootdir</name>
       <value>file:///$HOME/PredictionIO-0.14.0/vendors/hbase-1.2.6/data</value>
     </property>
     <property>
       <name>hbase.zookeeper.property.dataDir</name>
       <value>$HOME/PredictionIO-0.14.0/vendors/zookeeper</value>
     </property>
   </configuration>
   EOT
   ```

5. Update `conf/pio-env.sh` to use Elasticsearch and HBase.

Sources: [bin/install.sh:316-445](), [docs/manual/source/install/install-sourcecode.html.md.erb:138-174]()

## Configuration

The main configuration file for PredictionIO is `conf/pio-env.sh`. Create this file from the template:

```
cp conf/pio-env.sh.template conf/pio-env.sh
```

Key configuration settings include:

```mermaid
flowchart LR
    subgraph "Configuration Flow"
        Config["pio-env.sh"] --> Env["Environment Variables"]
        Env --> Meta["Metadata Storage"]
        Env --> Event["Event Storage"]
        Env --> Model["Model Storage"]
    end
    
    subgraph "Storage Options"
        PGSQL["PostgreSQL"]
        MySQL["MySQL"]
        ES["Elasticsearch"]
        HBase["HBase"]
        LocalFS["Local File System"]
        HDFS["HDFS"]
        S3["S3"]
    end
    
    Meta --> PGSQL
    Meta --> MySQL
    Meta --> ES
    
    Event --> PGSQL
    Event --> MySQL
    Event --> ES
    Event --> HBase
    
    Model --> PGSQL
    Model --> MySQL
    Model --> LocalFS
    Model --> HDFS
    Model --> S3
```

Sources: [conf/pio-env.sh.template:1-107](), [bin/install.sh:374-407]()

## Docker Installation

Docker provides an isolated, containerized environment for running PredictionIO.

### Prerequisites

- Docker and Docker Compose installed
- Basic knowledge of Docker containerization

### Installation Steps

1. Clone the PredictionIO repository to get the Docker files:
   ```
   git clone https://github.com/apache/predictionio.git
   cd predictionio/docker
   ```

2. Build the PredictionIO Docker image:
   ```
   docker build -t predictionio/pio pio
   ```

3. Use Docker Compose to start PredictionIO with your chosen storage backend:
   ```
   # For PostgreSQL storage
   docker-compose -f docker-compose.yml \
       -f pgsql/docker-compose.base.yml \
       -f pgsql/docker-compose.meta.yml \
       -f pgsql/docker-compose.event.yml \
       -f pgsql/docker-compose.model.yml \
       up
   ```

4. Verify the installation:
   ```
   export PATH=`pwd`/bin:$PATH
   pio-docker status
   ```

Sources: [docs/manual/source/install/install-docker.html.md.erb:1-128](), [tests/docker-compose.yml:1-46](), [tests/Dockerfile:1-71]()

## Verifying Installation

After installation, verify that everything is working correctly:

1. Set up environment variables:
   ```
   export PATH=$PATH:/path/to/PredictionIO-0.14.0/bin
   ```

2. Check the status:
   ```
   pio status
   ```

You should see output similar to:
```
[INFO] [Management$] Your system is all ready to go.
```

If there are issues, the output will provide specific error messages to help you troubleshoot.

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:99-180]()

## Installation Architecture

This diagram illustrates the installation architecture and the relationships between components:

```mermaid
graph TD
    subgraph "Installation Process"
        Install["Installation"]
        Binary["Binary Installation"]
        Source["Source Code Installation"]
        Docker["Docker Installation"]
        Deps["Dependencies"]
        Config["Configuration"]
        Verify["Verification"]
        
        Install --> Binary
        Install --> Source
        Install --> Docker
        Binary --> Deps
        Source --> Deps
        Docker --> Config
        Deps --> Config
        Config --> Verify
    end
    
    subgraph "PredictionIO Components"
        PIO["PredictionIO"]
        ES["Event Server"]
        Engine["Engine Server"]
        Spark["Apache Spark"]
        Storage["Storage Layer"]
        
        PIO --> ES
        PIO --> Engine
        PIO --> Spark
        PIO --> Storage
        
        Storage --> Meta["Metadata Repository"]
        Storage --> Event["Event Repository"]
        Storage --> Model["Model Repository"]
    end
    
    Verify --> PIO
```

Sources: [build.sbt:93-171](), [bin/install.sh:374-442]()

## Next Steps

After successfully installing PredictionIO:

1. Set up your first application using the CLI:
   ```
   pio app new MyFirstApp
   ```

2. Start the Event Server (if not already running):
   ```
   pio eventserver
   ```

3. Continue to the [Getting Started](#3) guide to create your first prediction engine.

Sources: [README.md:50-61]()

## Troubleshooting

Here are solutions to common installation issues:

| Issue | Solution |
|-------|----------|
| Java version mismatch | Ensure you have Java 8 installed and JAVA_HOME is correctly set |
| Storage connection failures | Check that your storage backends are properly configured in pio-env.sh |
| Permission issues | Ensure proper file permissions for the PredictionIO installation directory |
| Out of memory errors | Increase Java heap size by setting appropriate JVM options |
| Network issues | Verify that all required ports are accessible and not blocked by firewalls |

If you encounter problems not listed here, check the [JIRA issue tracker](https://issues.apache.org/jira/browse/PIO) or seek help from the user mailing list.

Sources: [bin/install.sh:482-484](), [README.md:63-65]()

---

# Page: Binary and Source Installation

# Binary and Source Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This document explains how to install Apache PredictionIO® using either pre-built binary packages or by building from source code. For Docker-based installation methods, see [Docker Installation](#2.2).

## Installation Methods

Apache PredictionIO® can be installed through two primary methods, plus Docker as an alternative approach:

```mermaid
flowchart TD
    A["Apache PredictionIO Installation"]
    A --> B["Binary Installation"]
    A --> C["Source Installation"]
    A --> D["Docker Installation"]
    
    B --> E["Direct Download from Apache Mirror"]
    B --> F["Using install.sh Script"]
    
    C --> G["Download Source from Apache Mirror"]
    C --> H["Build with make-distribution.sh"]
    
    E --> J["Extract and Configure Dependencies"]
    F --> J
    H --> J
```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:1-61](), [docs/manual/source/install/index.html.md.erb:1-54]()

## Prerequisites

Before installing Apache PredictionIO®, ensure your system meets these requirements:

| Component | Required Version |
|-----------|------------------|
| Java | Java SE Development Kit 8 |
| Apache Spark | 2.0+ |
| Apache Hadoop | 2.6, 2.7 |
| Storage | One of the following combinations: |
| | - PostgreSQL 9.6+ or MySQL 5.1+ |
| | - Apache HBase 1.2+ |
| | - Elasticsearch 6.x (5.6 deprecated) |

Sources: [docs/manual/source/install/index.html.md.erb:21-45]()

## Binary Installation

The binary installation is the quickest way to get started with PredictionIO. The pre-built distributions are compiled with:

- Scala 2.11
- Apache Spark 2.4
- Apache Hadoop 2.7
- Elasticsearch 6.8

### Downloading Binary Distribution

1. Download the binary distribution from an Apache mirror:

```bash
$ wget https://www.apache.org/dyn/closer.lua/predictionio/0.14.0/apache-predictionio-0.14.0-bin.tar.gz
```

2. Verify the distribution using signatures and checksums:

```bash
$ gpg --import KEYS
$ gpg --verify apache-predictionio-0.14.0-bin.tar.gz.asc apache-predictionio-0.14.0-bin.tar.gz
```

3. Extract the distribution:

```bash
$ tar zxvf apache-predictionio-0.14.0-bin.tar.gz
```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:26-61]()

### Using the Installation Script

For convenience, you can use the provided `install.sh` script which automates the installation process:

```bash
$ curl -sSL https://raw.githubusercontent.com/apache/predictionio/master/bin/install.sh | bash
```

The script provides these installation options:

```mermaid
flowchart TD
    A["install.sh Script"]
    A --> B["PostgreSQL"]
    A --> C["MySQL"]
    A --> D["Elasticsearch + PostgreSQL"]
    A --> E["Elasticsearch + HBase"]
    
    B --> F["Storage for Metadata, Events, and Models"]
    C --> F
    
    D --> G["Elasticsearch for Metadata"]
    D --> H["PostgreSQL for Events and Models"]
    
    E --> I["Elasticsearch for Metadata"]
    E --> J["HBase for Event Data"]
    E --> K["Local File System for Models"]
```

Sources: [bin/install.sh:54-175](), [bin/install.sh:328-443]()

## Source Installation

Building from source allows you to customize PredictionIO for your specific requirements and environment.

### Build Process Overview

```mermaid
flowchart LR
    A["Source Code"]
    B["SBT Build"]
    C["Assembly"]
    D["Distribution Package"]
    E["Installation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Build Configuration"
        F["build.sbt"]
        G["project/plugins.sbt"]
        H["make-distribution.sh"]
    end
    
    F --> B
    G --> B
    H --> C
```

Sources: [make-distribution.sh:1-124](), [build.sbt:1-40]()

### Downloading Source Code

1. Download source code from an Apache mirror:

```bash
$ wget https://archive.apache.org/dist/predictionio/0.14.0/apache-predictionio-0.14.0.tar.gz
```

2. Verify the source release:

```bash
$ gpg --import KEYS
$ gpg --verify apache-predictionio-0.14.0.tar.gz.asc apache-predictionio-0.14.0.tar.gz
```

3. Extract the source code:

```bash
$ tar zxvf apache-predictionio-0.14.0.tar.gz
$ cd apache-predictionio-0.14.0
```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:63-91]()

### Building from Source

By default, the build will use:
- Scala 2.11.12
- Spark 2.1.3
- Hadoop 2.7.7
- Elasticsearch 6.8.1

You can customize the build by providing specific versions as parameters:

```bash
$ ./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.4.2
```

The build process performs these steps:
1. Clean previous builds
2. Compile the code
3. Create assemblies
4. Package into a distributable tarball

After a successful build, you'll see output similar to:

```
PredictionIO binary distribution created at PredictionIO-0.14.0.tar.gz
```

Extract the distribution package:

```bash
$ tar zxvf PredictionIO-0.14.0.tar.gz
```

Sources: [make-distribution.sh:19-124](), [docs/manual/source/install/install-sourcecode.html.md.erb:92-125](), [build.sbt:38-46]()

## Storage Layer Configuration

PredictionIO's storage architecture is highly modular, supporting multiple backends for different data types:

```mermaid
flowchart TD
    A["PredictionIO"]
    
    A --> B["Storage Repositories"]
    B --> C["Metadata Repository"]
    B --> D["Event Data Repository"]
    B --> E["Model Data Repository"]
    
    C --> F["Metadata Sources"]
    D --> G["Event Data Sources"]
    E --> H["Model Data Sources"]
    
    F --> I["PostgreSQL/MySQL/Elasticsearch"]
    G --> J["PostgreSQL/MySQL/HBase/Elasticsearch"]
    H --> K["PostgreSQL/LocalFS/HDFS/S3"]
    
    L["pio-env.sh"] --> C
    L --> D
    L --> E
```

The storage configuration is controlled by the `pio-env.sh` file which defines:
1. Storage repositories - what types of data are stored
2. Storage sources - where each type of data is stored

Sources: [conf/pio-env.sh.template:50-113]()

### Setting Up Dependencies

Create a vendors directory for dependencies:

```bash
$ mkdir PredictionIO-0.14.0/vendors
```

#### Apache Spark Setup

1. Download and extract Apache Spark:

```bash
$ wget https://www.apache.org/dyn/closer.lua?action=download&filename=spark/spark-2.4.0/spark-2.4.0-bin-hadoop2.7.tgz
$ tar zxvf spark-2.4.0-bin-hadoop2.7.tgz -C PredictionIO-0.14.0/vendors/
```

2. Update the configuration file to point to your Spark installation:

```bash
$ vim PredictionIO-0.14.0/conf/pio-env.sh
# Set SPARK_HOME to your Spark installation path
SPARK_HOME=/path/to/PredictionIO-0.14.0/vendors/spark-2.4.0-bin-hadoop2.7
```

Sources: [conf/pio-env.sh.template:25-27](), [bin/install.sh:312-326]()

#### Storage Backend Setup

Depending on your selected storage configuration, you'll need to:

1. Install and configure PostgreSQL, MySQL, Elasticsearch, or HBase
2. Update the `pio-env.sh` file to point to your storage backends
3. Set storage repository sources in the configuration

Example PostgreSQL configuration in `pio-env.sh`:

```bash
# Storage Repositories
PIO_STORAGE_REPOSITORIES_METADATA_NAME=pio_meta
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_EVENTDATA_NAME=pio_event
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL

# PostgreSQL settings
PIO_STORAGE_SOURCES_PGSQL_TYPE=jdbc
PIO_STORAGE_SOURCES_PGSQL_URL=jdbc:postgresql://localhost/pio
PIO_STORAGE_SOURCES_PGSQL_USERNAME=pio
PIO_STORAGE_SOURCES_PGSQL_PASSWORD=pio
```

Sources: [conf/pio-env.sh.template:57-84](), [bin/install.sh:328-350]()

Example Elasticsearch + HBase configuration:

```bash
# Storage Repositories
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=LOCALFS

# Elasticsearch settings
PIO_STORAGE_SOURCES_ELASTICSEARCH_TYPE=elasticsearch
PIO_STORAGE_SOURCES_ELASTICSEARCH_HOSTS=localhost
PIO_STORAGE_SOURCES_ELASTICSEARCH_PORTS=9200
PIO_STORAGE_SOURCES_ELASTICSEARCH_HOME=/path/to/elasticsearch

# HBase settings
PIO_STORAGE_SOURCES_HBASE_TYPE=hbase
PIO_STORAGE_SOURCES_HBASE_HOME=/path/to/hbase
```

Sources: [conf/pio-env.sh.template:85-113](), [bin/install.sh:397-443]()

## Verifying Installation

After installation, verify that PredictionIO is working correctly:

```bash
$ PredictionIO-0.14.0/bin/pio status
```

This command checks:
1. PredictionIO installation
2. Apache Spark availability
3. Storage backend connections

If everything is set up correctly, you should see:

```
Your system is all ready to go.
```

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:97-179]()

## Troubleshooting

### Common Issues

1. **Java Version**: Ensure Java 8 is installed and `JAVA_HOME` is set correctly
2. **Spark Issues**: Verify Spark is installed and `SPARK_HOME` points to the correct location
3. **Storage Connection Errors**: Check your database connections and credentials in `pio-env.sh`

### Version Compatibility

PredictionIO requires specific versions of its dependencies:

| PredictionIO Version | Spark | Scala | Elasticsearch | HBase |
|----------------------|-------|-------|--------------|-------|
| 0.14.0 | 2.1+ | 2.11 | 6.x (5.6 deprecated) | 1.2+ |

Sources: [.travis.yml:46-97](), [build.sbt:19-36]()

## Next Steps

After successfully installing PredictionIO, you can:

1. Create a new application: `pio app new [APP_NAME]`
2. Start collecting data through the Event Server (see [Event Collection](#3.1))
3. Build and deploy a prediction engine (see [Building and Training an Engine](#3.2))

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:183-184]()

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/manual/source/algorithm/index.html.md](docs/manual/source/algorithm/index.html.md)
- [docs/manual/source/archived/launch-aws.html.md.erb](docs/manual/source/archived/launch-aws.html.md.erb)
- [docs/manual/source/install/install-docker.html.md.erb](docs/manual/source/install/install-docker.html.md.erb)
- [docs/manual/source/install/sdk.html.md](docs/manual/source/install/sdk.html.md)
- [docs/manual/source/partials/nav/_main.html.slim](docs/manual/source/partials/nav/_main.html.slim)
- [docs/manual/source/partials/shared/install/_dependent_services.html.erb](docs/manual/source/partials/shared/install/_dependent_services.html.erb)
- [docs/manual/source/partials/shared/install/_hbase.html.erb](docs/manual/source/partials/shared/install/_hbase.html.erb)
- [docs/manual/source/resources/upgrade.html.md](docs/manual/source/resources/upgrade.html.md)
- [docs/manual/source/start/download.html.md](docs/manual/source/start/download.html.md)
- [make-distribution.sh](make-distribution.sh)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)

</details>



This page provides instructions for installing and running Apache PredictionIO using Docker. Docker containerization simplifies deployment by packaging PredictionIO and its dependencies into isolated containers, ensuring consistent environments across different systems.

## Overview

Docker provides an alternative installation method for PredictionIO that addresses several challenges:

- Eliminates the need to manually install and configure dependencies
- Ensures consistent environments across development, testing, and production
- Simplifies storage configuration with pre-configured options
- Makes it easier to scale PredictionIO components

This document covers how to install PredictionIO using Docker images, configure storage backends, and verify your installation.

## Prerequisites

Before proceeding with the Docker installation, ensure you have:

- [Docker](https://www.docker.com/get-started) installed (version 18.03 or higher)
- [Docker Compose](https://docs.docker.com/compose/install/) installed (version 1.21 or higher)
- At least 4GB of memory allocated to Docker
- Internet connection to download Docker images

Sources: [docs/manual/source/install/install-docker.html.md.erb:22-24]()

## PredictionIO Docker Architecture

```mermaid
graph TB
    subgraph "Docker Environment"
        PIO["PredictionIO Container"]
        Spark["Apache Spark"]
        
        subgraph "Storage Options"
            ES["Elasticsearch Container"]
            PG["PostgreSQL Container"]
            MySQL["MySQL Container"]
            HBase["HBase Container"]
        end
        
        PIO --- Spark
        PIO --> ES
        PIO --> PG
        PIO --> MySQL
        PIO --> HBase
        
        subgraph "Exposed Services"
            EventServer["Event Server (Port 7070)"]
            EngineServer["Engine Server (Port 8000)"]
        end
        
        PIO --> EventServer
        PIO --> EngineServer
    end
```

The architecture includes:
- **PredictionIO Container**: The main service container running PredictionIO
- **Storage Containers**: Various backend options for storing metadata, events, and models
- **Apache Spark**: For data processing and model training
- **Exposed Services**: Endpoints for collecting events and serving predictions

Sources: [docs/manual/source/install/install-docker.html.md.erb](), [tests/docker-compose.yml:16-46]()

## Installation Process

```mermaid
flowchart TB
    Start(["Start"]) --> GetConfig["Get PredictionIO Docker Configuration"]
    GetConfig --> BuildImage["Build Docker Image"]
    BuildImage --> ConfigureStorage["Configure Storage Backends"]
    ConfigureStorage --> StartServices["Start Services with Docker Compose"]
    StartServices --> VerifyInstall["Verify Installation"]
    VerifyInstall --> End(["End"])
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:26-124]()

### 1. Get PredictionIO Docker Configuration

Clone the PredictionIO repository to access the Docker configuration files:

```bash
git clone https://github.com/apache/predictionio.git
cd predictionio/docker
```

The Docker configuration is contained in the `docker` directory of the PredictionIO repository.

Sources: [docs/manual/source/install/install-docker.html.md.erb:30-36]()

### 2. Build the Docker Image

Build the PredictionIO Docker image using the provided Dockerfile:

```bash
docker build -t predictionio/pio pio
```

Alternatively, you can pull a pre-built image from Docker Hub:

```bash
docker pull predictionio/pio
```

**Note**: The image on Docker Hub is not an official ASF release and may differ from your desired PredictionIO version. Building locally is recommended for production environments.

Sources: [docs/manual/source/install/install-docker.html.md.erb:38-50]()

## Storage Configuration

PredictionIO requires three types of storage repositories:

| Repository Type | Purpose | Supported Backends |
|----------------|---------|-------------------|
| Metadata Storage | Stores app and engine metadata | PostgreSQL, MySQL, Elasticsearch |
| Event Storage | Stores event data | PostgreSQL, MySQL, Elasticsearch |
| Model Storage | Stores trained machine learning models | PostgreSQL, MySQL, LocalFS |

Sources: [docs/manual/source/install/install-docker.html.md.erb:55-68]()

```mermaid
graph TB
    subgraph "PredictionIO Storage Architecture"
        subgraph "Storage Repositories"
            MetadataRepo["Metadata Repository"]
            EventRepo["Event Repository"]
            ModelRepo["Model Repository"]
        end
        
        subgraph "Storage Backends"
            PG["PostgreSQL"]
            MySQL["MySQL"]
            ES["Elasticsearch"]
            LocalFS["Local File System"]
        end
        
        MetadataRepo -->|"Can use"| PG
        MetadataRepo -->|"Can use"| MySQL
        MetadataRepo -->|"Can use"| ES
        
        EventRepo -->|"Can use"| PG
        EventRepo -->|"Can use"| MySQL
        EventRepo -->|"Can use"| ES
        
        ModelRepo -->|"Can use"| PG
        ModelRepo -->|"Can use"| MySQL
        ModelRepo -->|"Can use"| LocalFS
    end
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:55-68](), [tests/docker-files/env-conf/pio-env.sh:58-67]()

## Starting the Services

Use Docker Compose to start PredictionIO and its dependencies. For example, to use PostgreSQL for all storage needs:

```bash
docker-compose -f docker-compose.yml \
    -f pgsql/docker-compose.base.yml \
    -f pgsql/docker-compose.meta.yml \
    -f pgsql/docker-compose.event.yml \
    -f pgsql/docker-compose.model.yml \
    up
```

This command:
1. Pulls the PostgreSQL image and PredictionIO image
2. Configures PostgreSQL for metadata, event, and model storage
3. Starts the containers and connects them

When the services start successfully, you should see logs indicating the Event Server is running on port 7070:

```
pio_1       | [INFO] [Management$] Your system is all ready to go.
pio_1       | [INFO] [Management$] Creating Event Server at 0.0.0.0:7070
pio_1       | [INFO] [HttpListener] Bound to /0.0.0.0:7070
pio_1       | [INFO] [EventServerActor] Bound received. EventServer is ready.
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:73-96]()

## Verifying the Installation

The Docker configuration includes a command tool called `pio-docker` that lets you run PredictionIO commands in the container:

```bash
export PATH=`pwd`/bin:$PATH
pio-docker status
```

A successful installation will show output similar to:

```
[INFO] [Management$] Inspecting PredictionIO...
[INFO] [Management$] PredictionIO 0.13.0 is installed at /usr/share/predictionio
[INFO] [Management$] Inspecting Apache Spark...
[INFO] [Management$] Apache Spark is installed at /usr/share/spark-2.2.2-bin-hadoop2.7
[INFO] [Management$] Apache Spark 2.2.2 detected (meets minimum requirement of 1.3.0)
[INFO] [Management$] Inspecting storage backend connections...
[INFO] [Storage$] Verifying Meta Data Backend (Source: PGSQL)...
[INFO] [Storage$] Verifying Model Data Backend (Source: PGSQL)...
[INFO] [Storage$] Verifying Event Data Backend (Source: PGSQL)...
[INFO] [Storage$] Test writing to Event Store (App Id 0)...
[INFO] [Management$] Your system is all ready to go.
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:98-121]()

## Working with PredictionIO in Docker

After installation, you can use the `pio-docker` command to interact with PredictionIO:

- `pio-docker status` - Check the system status
- `pio-docker app new [app-name]` - Create a new application
- `pio-docker import` - Import data
- `pio-docker build` - Build an engine
- `pio-docker train` - Train a model
- `pio-docker deploy` - Deploy an engine

For example, to create a new application:

```bash
pio-docker app new MyRecommendationApp
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:123]()

## Docker Container Environment Configuration

The PredictionIO Docker containers use environment variables to configure storage backends:

```
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=PGSQL
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL
```

These variables determine which backend to use for each repository type. The Docker Compose files handle setting these variables automatically.

Sources: [tests/docker-files/env-conf/pio-env.sh:58-67](), [tests/Dockerfile:54-56]()

## Troubleshooting

If you encounter issues with your Docker installation:

1. **Check container logs:**
   ```bash
   docker-compose logs pio
   ```

2. **Verify all containers are running:**
   ```bash
   docker-compose ps
   ```

3. **Access the PredictionIO container shell:**
   ```bash
   docker-compose exec pio bash
   ```

4. **Check storage connectivity:**
   ```bash
   pio-docker status
   ```

For more information about using PredictionIO, see [Getting Started](#3) and [DASE Architecture](#5).

Sources: [tests/docker-compose.yml:16-46](), [tests/run_docker.sh:19-55]()

## Community Docker Support

Additional Docker images and configurations for PredictionIO are available from the community. For more information, see the [Community Projects](#9) section.

Sources: [docs/manual/source/install/install-docker.html.md.erb:127]()

## Related Pages

- For binary and source installation, see [Binary and Source Installation](#2.1)
- For configuring dependencies, see [Dependencies and Configuration](#2.3)
- For getting started with PredictionIO, see [Getting Started](#3)

---

# Page: Dependencies and Configuration

# Dependencies and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/algorithm/index.html.md](docs/manual/source/algorithm/index.html.md)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/install/sdk.html.md](docs/manual/source/install/sdk.html.md)
- [docs/manual/source/partials/nav/_main.html.slim](docs/manual/source/partials/nav/_main.html.slim)
- [docs/manual/source/partials/shared/install/_dependent_services.html.erb](docs/manual/source/partials/shared/install/_dependent_services.html.erb)
- [docs/manual/source/partials/shared/install/_hbase.html.erb](docs/manual/source/partials/shared/install/_hbase.html.erb)
- [docs/manual/source/resources/upgrade.html.md](docs/manual/source/resources/upgrade.html.md)
- [docs/manual/source/start/download.html.md](docs/manual/source/start/download.html.md)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page provides detailed information about Apache PredictionIO's dependencies, required versions, and configuration options. It covers the main system components (Spark, Elasticsearch, HBase, etc.) and how to properly configure them for your deployment. For instructions on installing these dependencies, see [Binary and Source Installation](#2.1) and [Docker Installation](#2.2).

## Dependency Overview

Apache PredictionIO relies on several key dependencies to function properly. The table below shows the main dependencies and their default versions:

| Dependency | Default Version | Supported Versions | Purpose |
|------------|----------------|-------------------|---------|
| Java | JDK 8 | OpenJDK 8, Oracle JDK 8 | Runtime environment |
| Scala | 2.11.12 | 2.11.x | Programming language |
| Apache Spark | 2.1.3 | 2.0.x, 2.1.x, 2.2.x, 2.3.x, 2.4.x | Data processing and machine learning |
| Hadoop | 2.7.7 | 2.6.x, 2.7.x | Distributed storage |
| Elasticsearch | 6.8.1 | 5.6.x (deprecated), 6.x | Storage backend |
| HBase | 1.2.6 | 1.2.x | Storage backend |
| PostgreSQL | 9.4+ | 9.4+ | Storage backend (alternative) |
| MySQL | 5.1+ | 5.1+ | Storage backend (alternative) |

Sources: [build.sbt:44-69](), [.travis.yml:40-97](), [docs/manual/source/install/index.html.md.erb:21-35]()

## Storage Architecture

PredictionIO uses a flexible storage architecture that allows you to configure different storage backends for different types of data.

### Storage Architecture Diagram

```mermaid
graph TD
    PIO["PredictionIO System"] --> Repos["Storage Repositories"]
    
    Repos --> MetaRepo["Metadata Repository"]
    Repos --> EventRepo["Event Data Repository"]
    Repos --> ModelRepo["Model Data Repository"]
    
    MetaRepo --> MetaSources["Metadata Sources"]
    EventRepo --> EventSources["Event Data Sources"]
    ModelRepo --> ModelSources["Model Data Sources"]
    
    MetaSources --> ES["Elasticsearch"]
    MetaSources --> PGSQL["PostgreSQL"]
    
    EventSources --> ES
    EventSources --> PGSQL
    EventSources --> HBase["HBase"]
    
    ModelSources --> PGSQL
    ModelSources --> HDFS["HDFS"]
    ModelSources --> S3["AWS S3"]
    ModelSources --> LocalFS["Local File System"]
    
    PIOEnv["pio-env.sh"] --> MetaRepo
    PIOEnv --> EventRepo
    PIOEnv --> ModelRepo
```

Sources: [conf/pio-env.sh.template:50-108](), [build.sbt:92-114]()

The storage architecture consists of three main repositories:

1. **Metadata Repository** - Stores metadata about apps, users, engines, etc.
2. **Event Data Repository** - Stores event data used for training
3. **Model Data Repository** - Stores trained models

Each repository can be configured to use different storage backends:

| Repository | Supported Backends |
|------------|-------------------|
| Metadata | PostgreSQL, MySQL, Elasticsearch |
| Event Data | PostgreSQL, MySQL, Elasticsearch, HBase |
| Model Data | PostgreSQL, MySQL, HDFS, S3, Local File System |

Sources: [conf/pio-env.sh.template:57-67](), [conf/pio-env.sh.template:71-107]()

## Configuration

PredictionIO is configured through the `pio-env.sh` file located in the `conf` directory. A template file (`pio-env.sh.template`) is provided and should be copied to `pio-env.sh` and modified according to your environment.

### Core Configuration

The core configuration section controls the basic behavior of PredictionIO.

```
# PredictionIO Main Configuration
#
# This section controls core behavior of PredictionIO. It is very likely that
# you need to change these to fit your site.

# SPARK_HOME: Apache Spark is a hard dependency and must be configured.
SPARK_HOME=$PIO_HOME/vendors/spark-2.1.1-bin-hadoop2.6

POSTGRES_JDBC_DRIVER=$PIO_HOME/lib/postgresql-42.0.0.jar
MYSQL_JDBC_DRIVER=$PIO_HOME/lib/mysql-connector-java-5.1.41.jar

# ES_CONF_DIR: You must configure this if you have advanced configuration for
#              your Elasticsearch setup.
# ES_CONF_DIR=/opt/elasticsearch

# HADOOP_CONF_DIR: You must configure this if you intend to run PredictionIO
#                  with Hadoop 2.
# HADOOP_CONF_DIR=/opt/hadoop

# HBASE_CONF_DIR: You must configure this if you intend to run PredictionIO
#                 with HBase on a remote cluster.
# HBASE_CONF_DIR=$PIO_HOME/vendors/hbase-1.2.6/conf
```

Sources: [conf/pio-env.sh.template:21-42]()

Key configurations include:

- **SPARK_HOME**: Path to your Apache Spark installation
- **POSTGRES_JDBC_DRIVER/MYSQL_JDBC_DRIVER**: Path to JDBC drivers
- **ES_CONF_DIR**: Path to Elasticsearch configuration (optional)
- **HADOOP_CONF_DIR**: Path to Hadoop configuration (required for Hadoop integration)
- **HBASE_CONF_DIR**: Path to HBase configuration (required for HBase integration)

### Storage Configuration

The storage configuration section defines where and how data is stored.

```
# PredictionIO Storage Configuration
#
# This section controls programs that make use of PredictionIO's built-in
# storage facilities.

# Storage Repositories
PIO_STORAGE_REPOSITORIES_METADATA_NAME=pio_meta
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_EVENTDATA_NAME=pio_event
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL
```

Sources: [conf/pio-env.sh.template:49-67]()

This defines which backend to use for each repository. The default is PostgreSQL for all repositories.

### Storage Data Sources

Each storage backend requires specific configuration:

#### PostgreSQL Configuration

```
# PostgreSQL Default Settings
PIO_STORAGE_SOURCES_PGSQL_TYPE=jdbc
PIO_STORAGE_SOURCES_PGSQL_URL=jdbc:postgresql://localhost/pio
PIO_STORAGE_SOURCES_PGSQL_USERNAME=pio
PIO_STORAGE_SOURCES_PGSQL_PASSWORD=pio
```

#### MySQL Configuration

```
# MySQL Example
# PIO_STORAGE_SOURCES_MYSQL_TYPE=jdbc
# PIO_STORAGE_SOURCES_MYSQL_URL=jdbc:mysql://localhost/pio
# PIO_STORAGE_SOURCES_MYSQL_USERNAME=pio
# PIO_STORAGE_SOURCES_MYSQL_PASSWORD=pio
```

#### Elasticsearch Configuration

```
# Elasticsearch Example
# PIO_STORAGE_SOURCES_ELASTICSEARCH_TYPE=elasticsearch
# PIO_STORAGE_SOURCES_ELASTICSEARCH_HOSTS=localhost
# PIO_STORAGE_SOURCES_ELASTICSEARCH_PORTS=9200
# PIO_STORAGE_SOURCES_ELASTICSEARCH_SCHEMES=http
# PIO_STORAGE_SOURCES_ELASTICSEARCH_HOME=$PIO_HOME/vendors/elasticsearch-6.8.1
# Optional basic HTTP auth
# PIO_STORAGE_SOURCES_ELASTICSEARCH_USERNAME=my-name
# PIO_STORAGE_SOURCES_ELASTICSEARCH_PASSWORD=my-secret
```

#### Local File System Configuration

```
# Local File System Example
# PIO_STORAGE_SOURCES_LOCALFS_TYPE=localfs
# PIO_STORAGE_SOURCES_LOCALFS_PATH=$PIO_FS_BASEDIR/models
```

#### HBase Configuration

```
# HBase Example
# PIO_STORAGE_SOURCES_HBASE_TYPE=hbase
# PIO_STORAGE_SOURCES_HBASE_HOME=$PIO_HOME/vendors/hbase-1.2.6
```

#### S3 Configuration

```
# AWS S3 Example
# PIO_STORAGE_SOURCES_S3_TYPE=s3
# PIO_STORAGE_SOURCES_S3_BUCKET_NAME=pio_bucket
# PIO_STORAGE_SOURCES_S3_BASE_PATH=pio_model
```

Sources: [conf/pio-env.sh.template:71-107]()

### Filesystem Paths

PredictionIO requires specific paths for storing data locally:

```
# Filesystem paths where PredictionIO uses as block storage.
PIO_FS_BASEDIR=$HOME/.pio_store
PIO_FS_ENGINESDIR=$PIO_FS_BASEDIR/engines
PIO_FS_TMPDIR=$PIO_FS_BASEDIR/tmp
```

Sources: [conf/pio-env.sh.template:44-47]()

## Common Configuration Scenarios

Below are diagrams illustrating the most common configuration scenarios.

### PostgreSQL Configuration

```mermaid
graph TB
    PIO["PredictionIO"] --> PGSQL["PostgreSQL"]
    
    PGSQL --> Meta["Metadata Repository<br>(pio_meta)"]
    PGSQL --> Event["Event Data Repository<br>(pio_event)"]
    PGSQL --> Model["Model Data Repository<br>(pio_model)"]
    
    Config["Configuration:
    PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=PGSQL
    PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL
    PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL"] --> PIO
```

Sources: [bin/install.sh:329-344](), [conf/pio-env.sh.template:59-67]()

### Elasticsearch + HBase Configuration

```mermaid
graph TB
    PIO["PredictionIO"] --> ES["Elasticsearch"]
    PIO --> HB["HBase"]
    PIO --> LFS["Local File System"]
    
    ES --> Meta["Metadata Repository<br>(pio_meta_*)"]
    HB --> Event["Event Data Repository<br>(pio_event)"]
    LFS --> Model["Model Data Repository<br>(models)"]
    
    Config["Configuration:
    PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
    PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE
    PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=LOCALFS"] --> PIO
```

Sources: [bin/install.sh:397-442](), [conf/pio-env.sh.template:86-98]()

### Elasticsearch + PostgreSQL Configuration

```mermaid
graph TB
    PIO["PredictionIO"] --> ES["Elasticsearch"]
    PIO --> PGSQL["PostgreSQL"]
    
    ES --> Meta["Metadata Repository<br>(pio_meta_*)"]
    PGSQL --> Event["Event Data Repository<br>(pio_event)"]
    PGSQL --> Model["Model Data Repository<br>(pio_model)"]
    
    Config["Configuration:
    PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
    PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL
    PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL"] --> PIO
```

Sources: [bin/install.sh:370-376](), [conf/pio-env.sh.template:86-92]()

### MySQL Configuration

```mermaid
graph TB
    PIO["PredictionIO"] --> MYSQL["MySQL"]
    
    MYSQL --> Meta["Metadata Repository<br>(pio_meta)"]
    MYSQL --> Event["Event Data Repository<br>(pio_event)"]
    MYSQL --> Model["Model Data Repository<br>(pio_model)"]
    
    Config["Configuration:
    PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=MYSQL
    PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=MYSQL
    PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=MYSQL"] --> PIO
```

Sources: [bin/install.sh:377-396](), [conf/pio-env.sh.template:81-84]()

## Dependency Version Compatibility

When building PredictionIO from source or using with different dependency versions, the following compatibility matrix applies:

### Spark-Scala Version Compatibility

```mermaid
graph LR
    Scala["Scala Versions"] --> Scala211["Scala 2.11.x"]
    
    Spark["Spark Versions"] --> Spark20["Spark 2.0.x"]
    Spark --> Spark21["Spark 2.1.x"]
    Spark --> Spark22["Spark 2.2.x"]
    Spark --> Spark23["Spark 2.3.x"]
    Spark --> Spark24["Spark 2.4.x"]
    
    Scala211 --- Spark20
    Scala211 --- Spark21
    Scala211 --- Spark22
    Scala211 --- Spark23
    Scala211 --- Spark24
```

Sources: [build.sbt:19-36](), [.travis.yml:60-97]()

## Verifying Your Configuration

You can verify your PredictionIO configuration by running:

```
$ pio status
```

This command checks:
1. PredictionIO version
2. Apache Spark availability and version
3. Storage backend connections

If there are configuration issues, the command will output detailed error messages.

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:99-181]()

## Troubleshooting

### Common Configuration Issues

1. **Spark Configuration**: Ensure `SPARK_HOME` is correctly set in `pio-env.sh`
2. **Storage Connectivity**: Verify credentials and connection details for your storage backends
3. **Version Incompatibility**: Check that your dependency versions match the compatibility matrix

For issues with specific storage backends, consult the respective documentation:
- [Elasticsearch Storage](#6.1)
- [HBase Storage](#6.2)
- [Other Storage Options](#6.3)

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:154-177]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/manual/source/archived/launch-aws.html.md.erb](docs/manual/source/archived/launch-aws.html.md.erb)
- [docs/manual/source/install/install-docker.html.md.erb](docs/manual/source/install/install-docker.html.md.erb)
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

</details>



This guide provides a step-by-step introduction to Apache PredictionIO, helping you set up your first predictive engine. PredictionIO is an open-source machine learning server that allows you to build and deploy custom machine learning applications quickly with minimal effort.

For information about specific engine templates, see [Engine Templates](#4).

## System Overview

Apache PredictionIO is built on top of popular open source technologies including Apache Spark, HBase, and Elasticsearch. It provides a complete machine learning stack with components for event collection, algorithm development, evaluation, and deployment.

```mermaid
graph TD
    subgraph "PredictionIO System"
        CLI["Command Line Interface (pio)"]
        ES["Event Server"]
        Engine["Engine"]
        EngineServer["Engine Server"]
    end
    
    subgraph "External Components"
        Spark["Apache Spark"]
        Storage["Storage Layer"]
    end
    
    Client["Client Application"] -->|"Sends events"| ES
    Client -->|"Makes prediction requests"| EngineServer
    CLI -->|"Manages"| ES
    CLI -->|"Builds/Trains/Deploys"| Engine
    Engine -->|"Reads/writes models"| Storage
    Engine -->|"Processes data"| Spark
    EngineServer -->|"Serves predictions"| Client
    ES -->|"Stores events"| Storage
    Engine -.->|"Deployed as"| EngineServer
```

Sources: [README.md:23-29]()

## Installation and Setup

You have several options for installing PredictionIO:

### Option 1: Binary/Source Installation

1. Download and install PredictionIO from the [official website](http://predictionio.apache.org/install/install-sourcecode/)
2. Ensure prerequisites are installed (Java, Spark, etc.)
3. Configure storage backends

### Option 2: Docker Installation

```bash
git clone https://github.com/apache/predictionio.git
cd predictionio/docker
docker build -t predictionio/pio pio
docker-compose -f docker-compose.yml -f pgsql/docker-compose.base.yml -f pgsql/docker-compose.meta.yml -f pgsql/docker-compose.event.yml -f pgsql/docker-compose.model.yml up
```

### Option 3: AWS Marketplace

PredictionIO is available as a pre-configured image on AWS Marketplace.

After installation, start all PredictionIO components:

```bash
$ pio-start-all
```

You can check the status of your installation:

```bash
$ pio status
```

Sources: [docs/manual/source/install/install-docker.html.md.erb:22-121](), [docs/manual/source/partials/shared/quickstart/_install.html.md.erb:18-71](), [docs/manual/source/archived/launch-aws.html.md.erb:22-78]()

## Creating Your First Application

After installation, you need to create a new application in PredictionIO. Each application has its own data storage, models, and configuration.

```bash
$ pio app new MyApp1
```

This command generates an App ID and Access Key that you'll need for data collection:

```
[INFO] [App$] Created new app:
[INFO] [App$]       Name: MyApp1
[INFO] [App$]         ID: 1
[INFO] [App$] Access Key: 3mZWDzci2D5YsqAnqNnXH9SB6Rg3dsTBs8iHkK6X2i54IQsIZI1eEeQQyMfs7b3F
```

You can list all your applications:

```bash
$ pio app list
```

Sources: [docs/manual/source/partials/shared/quickstart/_create_app.html.md.erb:18-54]()

## Understanding the DASE Architecture

PredictionIO engines follow the DASE (Data Source, Algorithm, Serving, Evaluation) architecture:

```mermaid
graph LR
    subgraph "DASE Architecture"
        DS["Data Source"]
        Algo["Algorithm"]
        Serv["Serving"]
        Eval["Evaluation"]
    end
    
    Events["Event Store"] -->|"Read Data"| DS
    DS -->|"Prepare Data"| Algo
    Algo -->|"Train"| Model["Model"]
    Algo -->|"Test"| Eval
    Model -->|"Predict"| Serv
    Query["User Query"] -->|"Request"| Serv
    Serv -->|"Response"| Result["Prediction Result"]
```

* **Data Source**: Reads and selects data from the Event Store
* **Algorithm**: Processes data and builds a predictive model
* **Serving**: Takes user queries and returns predictions using the model
* **Evaluation**: Evaluates and fine-tunes the algorithm

Sources: [README.md:29-97]()

## Collecting Data

Before building a predictive engine, you need to collect data. PredictionIO uses an Event Server to collect and store events.

### Setting Up Your Access Key

For convenience, set your access key as an environment variable:

```bash
$ ACCESS_KEY=<YOUR_ACCESS_KEY>
```

### Sending Events

You can send events to the Event Server via REST API or SDKs in various languages:

#### REST API Example
```bash
$ curl -i -X POST http://localhost:7070/events.json?accessKey=$ACCESS_KEY \
-H "Content-Type: application/json" \
-d '{
  "event" : "rate",
  "entityType" : "user",
  "entityId" : "u0",
  "targetEntityType" : "item",
  "targetEntityId" : "i0",
  "properties" : {
    "rating" : 5
  }
}'
```

#### Python SDK Example
```python
import predictionio

client = predictionio.EventClient(
    access_key=ACCESS_KEY,
    url="http://localhost:7070",
    threads=5,
    qsize=500
)

# A user rates an item
client.create_event(
    event="rate",
    entity_type="user",
    entity_id="u0",
    target_entity_type="item",
    target_entity_id="i0",
    properties= { "rating" : 5.0 }
)
```

You can verify your events using:

```bash
$ curl -i -X GET "http://localhost:7070/events.json?accessKey=$ACCESS_KEY"
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:64-255](), [docs/manual/source/partials/shared/quickstart/_collect_data.html.md.erb:18-30](), [docs/manual/source/partials/shared/quickstart/_query_eventserver.html.md.erb:18-35]()

## Creating an Engine from a Template

PredictionIO provides several engine templates for common machine learning tasks. You can create a new engine from a template using the `pio template` command:

```bash
$ pio template get <template-repo> <engine-name>
```

For example, to create a recommendation engine:

```bash
$ pio template get apache/predictionio-template-recommender MyRecommendation
```

Available templates include:
* Recommendation Engine (`apache/predictionio-template-recommender`)
* Classification Engine (`apache/predictionio-template-attribute-based-classifier`)
* Similar Product Engine (`apache/predictionio-template-similar-product`)
* E-Commerce Recommendation (`apache/predictionio-template-ecom-recommender`)
* And many more...

Sources: [README.md:52-60](), [docs/manual/source/templates/recommendation/quickstart.html.md.erb:56-63](), [docs/manual/source/templates/classification/quickstart.html.md.erb:62-64]()

## Configuring Your Engine

After creating an engine, you need to configure it by editing the `engine.json` file:

```bash
$ cd MyRecommendation
$ nano engine.json
```

Make sure to update the `appName` parameter to match your app name:

```json
{
  "id": "default",
  "description": "Default settings",
  "engineFactory": "org.template.recommendation.RecommendationEngine",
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

Sources: [docs/manual/source/partials/shared/quickstart/_deploy_enginejson.html.md.erb:18-44]()

## Build, Train, and Deploy Your Engine

The PredictionIO workflow follows these steps:

```mermaid
flowchart LR
    Build["pio build"] --> Train["pio train"]
    Train --> Deploy["pio deploy"]
    Deploy --> Query["Query Engine API"]
```

### Building

```bash
$ pio build --verbose
```

### Training

```bash
$ pio train
```

### Deploying

```bash
$ pio deploy
```

After successful deployment, your engine will be running at `http://localhost:8000`. You can visit this URL to check the engine status.

Sources: [docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb:18-72]()

## Making Predictions

Once your engine is deployed, you can make prediction requests:

### REST API Example

```bash
$ curl -H "Content-Type: application/json" \
-d '{ "user": "u1", "num": 4 }' \
http://localhost:8000/queries.json
```

### Python SDK Example

```python
import predictionio
engine_client = predictionio.EngineClient(url="http://localhost:8000")
response = engine_client.send_query({"user": "u1", "num": 4})
print(response)
```

The response will contain the prediction results:

```json
{
  "itemScores": [
    {"item": "i43", "score": 0.7071},
    {"item": "i21", "score": 0.7071},
    {"item": "i46", "score": 0.5773},
    {"item": "i8", "score": 0.5773}
  ]
}
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:296-376](), [docs/manual/source/templates/similarproduct/quickstart.html.md.erb:372-510]()

## Next Steps

After getting your first engine up and running, you might want to:

1. **Explore different templates**: Try other engine templates for different machine learning tasks
2. **Customize your engine**: Modify the DASE components to fit your specific requirements
3. **Scale your deployment**: Learn about production deployment and scaling strategies
4. **Advanced features**: Explore batch predictions, parameter tuning, and custom algorithms

For more detailed documentation on specific engine templates and advanced features, refer to the [official PredictionIO documentation](http://predictionio.apache.org).

Sources: [README.md:60-97]()

---

# Page: Event Collection

# Event Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala)
- [tests/pio_tests/engines/recommendation-engine/build.sbt](tests/pio_tests/engines/recommendation-engine/build.sbt)

</details>



This document explains how to collect and import data into Apache PredictionIO using the Event Server. The event collection system allows applications to send user behavior data to PredictionIO, which can later be used to train machine learning models.

## Overview of Event Collection

The Event Collection system is a core component of PredictionIO that enables applications to record user interactions and other events. These events form the data foundation for building machine learning models in the PredictionIO framework.

```mermaid
flowchart TD
    Client["Client Applications"] -->|"POST /events.json"| EventServer["Event Server"]
    EventServer -->|"Store Events"| Storage["Storage Layer"]
    
    subgraph "Storage Options"
        ES["Elasticsearch"]
        HB["HBase"]
        JDBC["JDBC (PostgreSQL/MySQL)"]
    end
    
    Storage --- ES
    Storage --- HB
    Storage --- JDBC
    
    EventServer -->|"Authentication"| AccessKeys["Access Keys"]
    CLI["Command Line Interface"] -->|"pio app new/data-*"| EventServer
```

Sources: [data/README.md:18-20](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala]()

## Event Data Model

An event in PredictionIO is a structured record of something that happened at a specific time. Events have a standardized format with both required and optional fields.

### Event Structure

```mermaid
classDiagram
    class Event {
        eventId: String (optional)
        event: String
        entityType: String
        entityId: String
        targetEntityType: String (optional)
        targetEntityId: String (optional)
        properties: Map (optional)
        eventTime: DateTime (optional)
        tags: List[String] (optional)
        prId: String (optional)
        creationTime: DateTime
    }
```

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:107-118](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala:42-85]()

### Required and Optional Fields

| Field | Required | Description |
|-------|----------|-------------|
| event | Yes | Name of the event (e.g., "purchase", "view", "rate") |
| entityType | Yes | Type of the entity performing the action (e.g., "user") |
| entityId | Yes | ID of the entity performing the action |
| targetEntityType | No | Type of the entity receiving the action (e.g., "item") |
| targetEntityId | No | ID of the entity receiving the action |
| properties | No | Additional attributes as a JSON object |
| eventTime | No | Time when the event occurred (defaults to current time) |
| tags | No | List of string tags for categorizing events |
| prId | No | Reference ID for the event |

Sources: [data/test.sh:63-276](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:96-139]()

### Special Event Types

PredictionIO reserves certain event names for specific operations:

| Event Name | Purpose |
|------------|---------|
| $set | Set properties for an entity |
| $unset | Remove properties from an entity |
| $delete | Delete an entity |

Sources: [data/test.sh:63-93](), [data/test2.sh:26-50]()

## Event API

### REST Endpoints

PredictionIO provides a REST API for sending events to the Event Server. The main endpoints are:

- `POST /events.json` - Submit a single event
- `POST /batch/events.json` - Submit multiple events at once
- `GET /events.json` - Query events (primarily for debugging)

Sources: [data/test.sh:452-461](), [data/test.sh:467-497]()

### Authentication

The Event API requires an access key for authentication. The access key is passed as a query parameter:

```
POST /events.json?accessKey=YOUR_ACCESS_KEY
```

You can create access keys using the PredictionIO CLI with the `pio app new` command, which returns an access key for the application.

Sources: [data/test.sh:454-455](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala]()

### Single Event Submission

To send a single event, make a POST request to `/events.json` with the event data in JSON format:

```json
{
  "event": "purchase",
  "entityType": "user",
  "entityId": "u-123",
  "targetEntityType": "item",
  "targetEntityId": "i-456",
  "properties": {
    "amount": 25.99,
    "category": "electronics"
  },
  "eventTime": "2023-01-15T20:33:41.452Z"
}
```

Sources: [data/test.sh:116-134](), [data/test-normal.sh:22-30]()

### Batch Event Submission

For improved performance when submitting many events, use the batch endpoint:

```json
[
  {
    "event": "view",
    "entityType": "user",
    "entityId": "u-123",
    "targetEntityType": "item",
    "targetEntityId": "i-789"
  },
  {
    "event": "purchase",
    "entityType": "user",
    "entityId": "u-123",
    "targetEntityType": "item",
    "targetEntityId": "i-456"
  }
]
```

The batch API is limited to 50 events per request by default.

Sources: [data/test.sh:468-485](), [data/test.sh:499-501]()

## Event Storage Architecture

The following diagram shows how events are stored and accessed in PredictionIO:

```mermaid
flowchart TD
    subgraph "Event Storage System"
        LEvents["LEvents Interface"] -->|"Real-time event storage"| ESLEvents["ESLEvents Implementation"]
        PEvents["PEvents Interface"] -->|"Batch event processing"| ESPEvents["ESPEvents Implementation"]
        
        ESLEvents -->|"write"| ElasticsearchIndex["Elasticsearch Index\n(events_APP_ID)"]
        ESPEvents -->|"read/write"| ElasticsearchIndex
        
        ESLEvents -->|"uses"| ESUtils["ESUtils"]
        ESPEvents -->|"uses"| ESUtils
        ESUtils -->|"createEventQuery()"| QueryBuilder["Query Builder"]
    end
    
    EventAPI["Event API"] -->|"futureInsert()"| LEvents
    SparkJobs["Spark Jobs"] -->|"find()"| PEvents
```

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:219-256]()

### Storage Backends

PredictionIO supports multiple storage backends for events:

1. **Elasticsearch** - Default and most commonly used
2. **HBase** - Good for high volume of events
3. **JDBC (PostgreSQL/MySQL)** - SQL-based option

Each implementation follows the same interfaces (`LEvents` for local events and `PEvents` for parallel events processing with Spark), but with backend-specific optimizations.

The storage backend is configured in the `pio-env.sh` file.

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-43](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-46]()

### Index Structure

Events are stored in indices named according to the pattern:

```
{eventdata_name}_{app_id}_{channel_id}
```

For example, events for app ID 1 might be stored in `predictionio_events_1`.

Each event is stored as a JSON document with mapping for efficient querying by fields like `entityType`, `entityId`, `event`, and `eventTime`.

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:45-51](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:55-70]()

## Event Flow in PredictionIO

The following diagram illustrates the end-to-end flow of events in PredictionIO:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ES as "Event Server"
    participant SL as "Storage Layer"
    participant EB as "Engine Builder"
    participant TS as "Training Service"
    
    App->>ES: POST /events.json
    ES->>ES: Validate Event
    ES->>SL: futureInsert(event)
    SL-->>ES: eventId
    ES-->>App: 201 Created
    
    Note over App,TS: Later when training a model
    EB->>SL: find(appId, eventNames, etc.)
    SL-->>EB: Iterator[Event]
    EB->>TS: Process Events
    TS->>TS: Train Model
```

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:96-139](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:65-94]()

## Using the Event API

### Creating Your First Application

Before sending events, you need to create an application in PredictionIO:

```bash
$ pio app new MyFirstApp
```

This command returns an access key that you'll use to authenticate event API requests.

### Sending Events with curl

You can use curl to send events to PredictionIO:

```bash
$ curl -i -X POST http://localhost:7070/events.json?accessKey=YOUR_ACCESS_KEY \
-H "Content-Type: application/json" \
-d '{
  "event": "view",
  "entityType": "user",
  "entityId": "u-123",
  "targetEntityType": "item",
  "targetEntityId": "i-789",
  "eventTime": "2023-04-15T20:33:41.452Z"
}'
```

Sources: [data/test-normal.sh:22-30](), [data/test3.sh:20-36]()

### Using SDKs

PredictionIO provides SDKs for various programming languages to make it easier to send events:

- Java SDK
- PHP SDK
- Python SDK
- Ruby SDK
- JavaScript SDK

Refer to the documentation site for more information on using the SDKs.

Sources: [data/README.md:20]()

## Best Practices

### Event Design

1. **Consistent Naming** - Use consistent event names, entity types, and property names
2. **Minimal Properties** - Include only relevant properties in events
3. **Timestamps** - Use accurate event times when possible
4. **Entity IDs** - Use stable and unique identifiers for entities

### Performance Considerations

1. **Batch Processing** - Use batch API for large volumes of events
2. **Event Volume** - Consider the storage backend based on expected event volume
3. **Event Retention** - Implement a policy for old event cleanup

## Troubleshooting

### Common Issues

1. **Authentication Failures** - Check the access key is correct and active
2. **Validation Errors** - Ensure required fields are present and formatted correctly
3. **Timeouts** - For large batch requests, consider breaking them into smaller batches

### Monitoring

Monitor the event server logs for errors and performance issues. The Event Server logs provide valuable information for diagnosing issues.

## Next Steps

After collecting events, the next step is to build and train an engine using this data. For more information on building and training an engine, see [Building and Training an Engine](#3.2).

---

# Page: Building and Training an Engine

# Building and Training an Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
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

</details>



This page describes the process of building and training a PredictionIO engine. These steps are essential in the development lifecycle of a prediction engine, coming after setting up PredictionIO and creating an engine template, but before deploying and making predictions. For information about creating an engine from a template, see [Getting Started](#3), and for deploying an engine and making predictions, see [Deploying and Making Predictions](#3.3).

## Engine Structure and DASE Architecture

Before diving into the build and training processes, it's important to understand the architecture of PredictionIO engines.

PredictionIO engines follow the DASE (Data Source, Algorithm, Serving, Evaluation) architecture. This modular approach separates concerns and makes it easier to develop and maintain prediction engines.

```mermaid
flowchart TD
    subgraph "DASE Architecture"
        DS["Data Source"] --> Prep["Preparator"]
        Prep --> Algo["Algorithm"]
        Algo --> Serv["Serving"]
    end
    
    ES["Event Store"] -->|"Read Training Data"| DS
    Algo -->|"Train"| Model[("Trained Model")]
    Model -->|"Predict"| Serv
    Query["Query Input"] -->|"Request"| Serv
    Serv -->|"Response"| Pred["Prediction Result"]
```

Sources: [docs/manual/source/templates/classification/quickstart.html.md.erb:20-36]()

The components of the DASE architecture are:

1. **Data Source**: Reads and selects data from the Event Store for training.
2. **Preparator**: Prepares data for the algorithm to consume.
3. **Algorithm**: Implements the machine learning algorithm, training logic, and prediction logic.
4. **Serving**: Determines how predictions are served based on the trained model.

## Engine Configuration (engine.json)

The `engine.json` file is a crucial configuration file that defines the engine's parameters and components. This file needs to be properly configured before building and training your engine.

Here's a sample structure of an `engine.json` file:

```
{
  "id": "default",
  "description": "Default engine",
  "engineFactory": "org.example.RecommendationEngine",
  "datasource": {
    "params": {
      "appName": "MyApp1"
    }
  },
  "algorithms": [
    {
      "name": "als",
      "params": {
        "appName": "MyApp1",
        "rank": 10,
        "iteration": 20,
        "lambda": 0.01
      }
    }
  ]
}
```

Sources: [docs/manual/source/partials/shared/quickstart/_deploy_enginejson.html.md.erb:17-43]()

The key parameters in `engine.json` include:

- **id**: A unique identifier for the engine
- **description**: A short description of the engine
- **engineFactory**: The fully qualified name of the engine factory class
- **datasource**: Configuration for the data source component
- **algorithms**: Configuration for one or more algorithms

Make sure the `appName` parameter in the datasource and algorithm sections matches the name of your app.

## The Building Process

Building an engine compiles the engine code and prepares it for training. The build process is triggered by the `pio build` command.

```mermaid
flowchart TD
    Code["Engine Code"] --> Build["pio build"]
    Build --> CompiledCode["Compiled Engine"]
    
    subgraph "Build Process"
        SrcCode["Source Code"]
        Dependencies["Dependencies"]
        SBT["SBT Build"]
        Artifact["Engine Artifact"]
        
        SrcCode --> SBT
        Dependencies --> SBT
        SBT --> Artifact
    end
    
    CompiledCode -.-> SrcCode
```

Sources: [docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb:18-35]()

### Steps to Build an Engine

1. Navigate to your engine directory:
   ```
   $ cd MyEngine
   ```

2. Make sure your `engine.json` file is properly configured.

3. Run the build command:
   ```
   $ pio build --verbose
   ```

The build process involves:
- Resolving and downloading dependencies
- Compiling the engine code
- Packaging the engine into a deployable artifact

Upon successful build, you should see a message like:
```
[INFO] [Console$] Your engine is ready for training.
```

The first build may take several minutes, but subsequent builds should be faster.

## The Training Process

Training an engine creates a predictive model based on the data in the Event Store. The training process is triggered by the `pio train` command.

```mermaid
flowchart TD
    Build["Compiled Engine"] --> Train["pio train"]
    Train --> Model["Trained Model"]
    
    subgraph "Training Process"
        ReadData["Data Source\nReads Data"]
        PrepData["Preparator\nPrepares Data"]
        TrainAlgo["Algorithm\nTrains Model"]
        SaveModel["Save Trained Model"]
        
        ReadData --> PrepData
        PrepData --> TrainAlgo
        TrainAlgo --> SaveModel
    end
    
    EventServer["Event Server"] -->|"Provides Events"| ReadData
    Model -.-> SaveModel
```

Sources: [docs/manual/source/partials/shared/quickstart/_deploy.html.md.erb:37-49](), [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:96-132](), [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:278-300]()

### Steps to Train an Engine

1. Ensure you have already built your engine.

2. Run the training command:
   ```
   $ pio train
   ```

The training process involves:
- The Data Source reading training data from the Event Store
- The Preparator processing the training data
- The Algorithm training a model using the prepared data
- Storing the trained model for later use

Upon successful training, you should see a message like:
```
[INFO] [CoreWorkflow$] Training completed successfully.
```

The training time depends on the amount of data and the complexity of the algorithm. For large datasets and complex algorithms, training may take a significant amount of time.

## Training Process in Detail

Let's examine what happens during the training process in more detail:

### 1. Data Source

The Data Source component reads and selects data from the Event Store. It typically defines a `readTraining` method that returns training data for the Preparator.

For example, in a recommendation engine, the Data Source might read user events, item properties, and user-item interactions:

```java
public TrainingData readTraining(SparkContext sc) {
  // Read user data
  JavaPairRDD<String,User> usersRDD = PJavaEventStore.aggregateProperties(...);
  
  // Read item data
  JavaPairRDD<String, Item> itemsRDD = PJavaEventStore.aggregateProperties(...);
  
  // Read view events
  JavaRDD<UserItemEvent> viewEventsRDD = PJavaEventStore.find(...);
  
  // Read buy events
  JavaRDD<UserItemEvent> buyEventsRDD = PJavaEventStore.find(...);
  
  return new TrainingData(usersRDD, itemsRDD, viewEventsRDD, buyEventsRDD);
}
```

Sources: [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:113-129]()

### 2. Preparator

The Preparator processes the training data and prepares it for the Algorithm. It typically defines a `prepare` method that takes the output of the Data Source and returns prepared data for the Algorithm.

A simple Preparator might just pass the data through:

```java
public PreparedData prepare(SparkContext sc, TrainingData trainingData) {
  return new PreparedData(trainingData);
}
```

Sources: [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:287-294]()

### 3. Algorithm

The Algorithm trains a model using the prepared data. It typically defines a `train` method that takes the output of the Preparator and returns a trained model.

For example, in a recommendation engine using Spark MLlib's ALS algorithm:

```java
public Model train(SparkContext sc, PreparedData preparedData) {
  // Convert prepared data to the format expected by ALS
  JavaRDD<Rating> ratings = preparedData.getRatings();
  
  // Train the model using ALS
  MatrixFactorizationModel mfModel = ALS.train(JavaRDD.toRDD(ratings), rank, iterations, lambda);
  
  return new Model(mfModel);
}
```

Sources: [docs/manual/source/templates/javaecommercerecommendation/dase.html.md.erb:306-325]()

### 4. Model Storage

After training, the model is stored for later use during prediction. PredictionIO automatically handles the storage and retrieval of models.

## Best Practices and Troubleshooting

### Best Practices

1. **Use appropriate data**: Ensure you have sufficient and relevant data in your Event Store.

2. **Tune algorithm parameters**: Experiment with different algorithm parameters in your `engine.json` file to improve model performance.

3. **Evaluate model performance**: Use the evaluation components to assess model performance before deployment.

4. **Incremental training**: For large datasets, consider implementing incremental training to update the model with new data without retraining from scratch.

### Troubleshooting

Here are some common issues that may arise during building and training:

1. **Build failures**:
   - Ensure all dependencies are available
   - Check for compilation errors in your code
   - Verify that your engine.json is correctly formatted

2. **Training failures**:
   - Ensure your App ID and Access Key are correct
   - Check that you have sufficient data in your Event Store
   - Verify that your algorithm parameters are valid

3. **Long training times**:
   - Consider using a subset of your data for initial experiments
   - Optimize algorithm parameters
   - Use a more powerful machine or cluster

## Summary

Building and training a PredictionIO engine involves:

1. Configuring the engine through `engine.json`
2. Building the engine with `pio build`
3. Training the engine with `pio train`

The DASE architecture provides a modular framework for developing prediction engines, with each component having a specific role in the training process.

After successfully building and training your engine, you're ready to deploy it and start making predictions. For information on deployment, see [Deploying and Making Predictions](#3.3).

---

# Page: Deploying and Making Predictions

# Deploying and Making Predictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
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
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)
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

</details>



This document provides a technical guide on how to deploy trained Apache PredictionIO engines as web services and use them to make real-time predictions. It covers the deployment process, configuration options, and various methods for querying a deployed engine to obtain predictions. For information about building and training engines, see [Building and Training an Engine](#3.2).

## Deployment Process

Before you can deploy an engine, you must first build and train it. The deployment process follows these steps:

1. Build the engine with `pio build`
2. Train the engine with `pio train` to create a predictive model
3. Deploy the engine as a web service with `pio deploy`

```mermaid
flowchart TD
    A["Engine Template<br/>(engine.json)"] --> B["pio build"]
    B --> C["Built Engine<br/>(JAR file)"]
    C --> D["pio train"]
    D --> E["Trained Model<br/>(saved in data store)"]
    E --> F["pio deploy"]
    F --> G["Deployed Engine Service<br/>(port 8000)"]
    G --> H["Accept Queries"]
    H --> I["Return Predictions"]
```

Sources: [docs/manual/source/deploy/index.html.md]()

### Initial Deployment

After downloading an engine template, you can deploy it with these steps:

1. Create an app: `pio app new <your-app-name>`
2. Configure the app name in the engine's `engine.json` file
3. Build the engine: `pio build --verbose`
4. Train a model with your data: `pio train`
5. Deploy the engine: `pio deploy`

A deployed engine listens on port 8000 by default and provides a REST API for making predictions.

Sources: [docs/manual/source/deploy/index.html.md]()

### Updating Models with New Data

To update your trained model with newly collected data:

```bash
$ pio train
$ pio deploy
```

You can automate this process with a cron job to regularly retrain and redeploy:

```bash
0 0 * * *   $PIO_HOME/bin/pio train; $PIO_HOME/bin/pio deploy
```

A ready-to-use script is available in the examples/redeploy-script directory of the PredictionIO repository.

Sources: [docs/manual/source/deploy/index.html.md]()

## Deployment Configuration Options

You can customize the deployment with various command-line options.

### Port and IP Configuration

By default, `pio deploy` uses port 8000 and binds to localhost. To change these settings:

```bash
# Deploy on a different port
$ pio deploy --port 8123

# Deploy with a specific IP address
$ pio deploy --port 8123 --ip 1.2.3.4
```

Sources: [docs/manual/source/deploy/index.html.md]()

## Making Predictions

Once an engine is deployed, you can make predictions by sending queries to its REST API or using one of the PredictionIO SDKs.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant EngineServer as "Engine Server (port 8000)"
    participant Model as "Trained Model"
    
    Client->>EngineServer: HTTP POST /queries.json<br/>(JSON query)
    EngineServer->>Model: Process query
    Model->>EngineServer: Generate prediction
    EngineServer->>Client: JSON response<br/>(prediction result)
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb](), [docs/manual/source/templates/classification/quickstart.html.md.erb](), [docs/manual/source/templates/similarproduct/quickstart.html.md.erb]()

### Query Format

The query format depends on the engine template you're using. Here are examples for common engine templates:

| Engine Template | Query Format | Description |
|-----------------|--------------|-------------|
| Recommendation | `{ "user": "1", "num": 4 }` | Get 4 recommendations for user 1 |
| Classification | `{ "attr0": 2, "attr1": 0, "attr2": 0 }` | Predict class with given attributes |
| Similar Product | `{ "items": ["i1"], "num": 4 }` | Get 4 similar products to item i1 |
| E-Commerce Recommendation | `{ "user": "u1", "num": 4, "categories": ["c4", "c3"] }` | Get 4 recommendations in specific categories |
| Lead Scoring | `{ "landingPageId": "example.com/page9", "referrerId": "referrer10.com", "browser": "Firefox" }` | Get lead score for a visitor |

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb](), [docs/manual/source/templates/classification/quickstart.html.md.erb](), [docs/manual/source/templates/similarproduct/quickstart.html.md.erb](), [docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb](), [docs/manual/source/templates/leadscoring/quickstart.html.md.erb]()

### Using the REST API

You can query the engine directly using HTTP requests. For example, with `curl`:

```bash
$ curl -H "Content-Type: application/json" \
-d '{ "user": "1", "num": 4 }' \
http://localhost:8000/queries.json
```

Example response for a recommendation engine:
```json
{
  "itemScores":[
    {"item":"22","score":4.072304374729956},
    {"item":"62","score":4.058482414005789},
    {"item":"75","score":4.046063009943821},
    {"item":"68","score":3.8153661512945325}
  ]
}
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb]()

### Using SDK Clients

PredictionIO provides SDKs for various programming languages to make querying easier.

#### Python SDK

```python
import predictionio
engine_client = predictionio.EngineClient(url="http://localhost:8000")
response = engine_client.send_query({"user": "1", "num": 4})
print(response)
```

#### PHP SDK

```php
<?php
require_once("vendor/autoload.php");
use predictionio\EngineClient;

$client = new EngineClient('http://localhost:8000');
$response = $client->sendQuery(array('user'=> 1, 'num'=> 4));
print_r($response);
?>
```

#### Ruby SDK

```ruby
# Create client object
client = PredictionIO::EngineClient.new('http://localhost:8000')

# Query PredictionIO
response = client.send_query('user' => 1, 'num' => 4)
puts response
```

#### Java SDK

```java
import com.google.common.collect.ImmutableMap;
import com.google.gson.JsonObject;
import org.apache.predictionio.EngineClient;

// Create client object
EngineClient engineClient = new EngineClient("http://localhost:8000");

// Query PredictionIO
JsonObject response = engineClient.sendQuery(ImmutableMap.<String, Object>of(
    "user", "1",
    "num", 4
));
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb](), [docs/manual/source/sdk/index.html.md]()

## Advanced Query Options

PredictionIO engines often support additional query parameters for filtering and customizing recommendations.

### Common Query Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `num` | Number of items to recommend | `"num": 4` |
| `categories` | Filter by item categories | `"categories": ["c4", "c3"]` |
| `whiteList` | Only include these items | `"whiteList": ["i21", "i26", "i40"]` |
| `blackList` | Exclude these items | `"blackList": ["i21", "i26", "i40"]` |

### E-Commerce Engine Constraints

For the E-Commerce Recommendation Engine, you can set global constraints like unavailable items:

```bash
$ curl -i -X POST http://localhost:7070/events.json?accessKey=$ACCESS_KEY \
-H "Content-Type: application/json" \
-d '{
  "event" : "$set",
  "entityType" : "constraint",
  "entityId" : "unavailableItems",
  "properties" : {
    "items": ["i4", "i14", "i11"]
  }
  "eventTime" : "2015-02-17T02:11:21.934Z"
}'
```

These items will then be excluded from all recommendations.

Sources: [docs/manual/source/templates/ecommercerecommendation/quickstart.html.md.erb]()

## Monitoring and Maintenance

### Engine Status

You can check if your engine is running with a simple HTTP request:

```bash
$ curl -i http://localhost:8000
```

Sources: [docs/manual/source/deploy/monitoring.html.md]()

### Batch Predictions

For processing large volumes of queries, you can use batch predictions instead of real-time queries. This is covered in [Batch Predictions](#9.1).

Sources: [docs/manual/source/batchpredict/index.html.md]()

## Production Deployment Considerations

When deploying in production, consider the following:

1. **Multiple Variants**: You can deploy multiple variants of an engine for A/B testing.
2. **High Availability**: Deploy multiple instances behind a load balancer.
3. **Monitoring**: Set up monitoring to track prediction performance and server health.
4. **Regular Retraining**: Schedule regular retraining to keep models up-to-date.
5. **Security**: The engine server has no built-in authentication, so deploy in a trusted environment or implement authentication at a proxy layer.

Sources: [docs/manual/source/deploy/index.html.md](), [docs/manual/source/deploy/monitoring.html.md]()

## Summary

Apache PredictionIO provides a straightforward process for deploying trained engines and making predictions:

1. Build and train your engine
2. Deploy it as a web service
3. Send queries via REST API or SDK
4. Receive and use predictions

Each engine template has its own query format and response structure, so refer to the template documentation for specific details.

---

# Page: Engine Templates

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

# Page: Recommendation Engine

# Recommendation Engine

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



This document provides a comprehensive overview of Apache PredictionIO's Recommendation Engine template, which enables personalized item recommendations for users based on their past behaviors. The template leverages Apache Spark MLlib's Collaborative Filtering algorithm to predict items users may be interested in.

For related recommendation systems, see [E-Commerce Recommendation Engine Template](#4.3) which extends this basic template with additional features like excluding out-of-stock items and whitelisting/blacklisting functionality.

## Purpose and Capabilities

The Recommendation Engine template serves as a foundation for building recommendation systems that can:

- Provide personalized item recommendations based on user behavior
- Process explicit ratings (e.g., 1-5 star ratings) and implicit preferences (e.g., view, buy events)
- Recommend new, unseen items to users
- Rank items according to predicted user preference

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:22-29]()

## System Architecture

The Recommendation Engine implements PredictionIO's DASE (Data Source, Algorithm, Serving, Evaluation) architecture, which separates concerns into distinct components while maintaining a cohesive prediction pipeline.

```mermaid
graph TD
    subgraph "DASE Architecture"
        DS["DataSource"] -->|"RDD[Rating]"| Prep["Preparator"]
        Prep -->|"PreparedData"| Algo["ALSAlgorithm"]
        Algo -->|"ALSModel"| Serv["Serving"]
    end
    
    EventStore["Event Store"] -->|"Events"| DS
    Query["Query (user, num)"] --> Serv
    Serv --> Result["PredictedResult (itemScores)"]
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:72-82](), [docs/manual/source/templates/recommendation/dase.html.md.erb:32-65]()

### Key Components

1. **DataSource**: Reads user-item interaction events from the Event Store and converts them to `Rating` objects
2. **Preparator**: Processes the data for use with the algorithm
3. **Algorithm**: Implements the MLlib ALS collaborative filtering algorithm
4. **Serving**: Handles prediction queries and returns ranked recommendations

Each component serves a specific purpose in the recommendation pipeline and can be customized to meet specific requirements.

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:98-105]()

## Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant EventServer as "Event Server"
    participant Engine as "Recommendation Engine"
    participant Storage
    
    Note over Client,EventServer: Training Data Collection
    Client->>EventServer: Send events (rate, buy)
    EventServer->>Storage: Store events
    
    Note over Engine,Storage: Training Phase
    Engine->>Storage: Read training data
    Engine->>Engine: Process data & train model
    Engine->>Storage: Store model
    
    Note over Client,Engine: Prediction Phase
    Client->>Engine: Query for prediction (user, num)
    Engine->>Storage: Load model
    Engine->>Client: Return ranked recommendations
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:35-46](), [docs/manual/source/templates/recommendation/dase.html.md.erb:106-238]()

## Event Data Requirements

The Recommendation Engine template relies on specific event data to train its model:

### Required Events

1. **Rate Events**: Explicit user ratings for items
2. **Buy Events**: Implicit user preference signals

### Event Format

Rate events include a rating value, while buy events are treated as positive signals with a default rating value of 4.0.

```
Rate Event: {"event":"rate", "entityType":"user", "entityId":"u0", "targetEntityType":"item", "targetEntityId":"i0", "properties":{"rating":5}}
Buy Event: {"event":"buy", "entityType":"user", "entityId":"u1", "targetEntityType":"item", "targetEntityId":"i2"}
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:66-108](), [docs/manual/source/templates/recommendation/quickstart.html.md.erb:179-198]()

## Query and Result Format

### Input Query

The engine accepts a simple JSON query specifying the user and number of recommendations to return:

```json
{
  "user": "1",
  "num": 4
}
```

### Output Result

The engine returns a ranked list of recommended items with corresponding scores:

```json
{
  "itemScores": [
    {"item": "22", "score": 4.072304374729956},
    {"item": "62", "score": 4.058482414005789},
    {"item": "75", "score": 4.046063009943821},
    {"item": "68", "score": 3.8153661512945325}
  ]
}
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:296-375](), [docs/manual/source/templates/recommendation/dase.html.md.erb:32-65]()

## Implementation Details

The recommendation engine is implemented using Scala and integrates with Apache Spark's MLlib library. The key classes involved are:

```mermaid
classDiagram
    class Query {
        +String user
        +Int num
    }
    
    class PredictedResult {
        +Array[ItemScore] itemScores
    }
    
    class ItemScore {
        +String item
        +Double score
    }
    
    class DataSource {
        +DataSourceParams dsp
        +TrainingData readTraining(SparkContext)
        +readEval()
    }
    
    class Preparator {
        +PreparedData prepare(SparkContext, TrainingData)
    }
    
    class ALSAlgorithm {
        +ALSAlgorithmParams ap
        +ALSModel train(SparkContext, PreparedData)
        +PredictedResult predict(ALSModel, Query)
    }
    
    class Serving {
        +PredictedResult serve(Query, PredictedResult)
    }
    
    class RecommendationEngine {
        +Engine apply()
    }
    
    RecommendationEngine --> DataSource
    RecommendationEngine --> Preparator
    RecommendationEngine --> ALSAlgorithm
    RecommendationEngine --> Serving
    ALSAlgorithm --> PredictedResult
    Query --> Serving
    Serving --> PredictedResult
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:32-82]()

### Algorithm Details

The engine uses Spark MLlib's Alternating Least Squares (ALS) algorithm, which works by:

1. Decomposing the user-item interaction matrix into lower-dimensional user and item factors
2. Using these factors to estimate unknown ratings
3. Recommending items with the highest predicted ratings

The following parameters control the algorithm behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| rank | Number of latent factors | 10 |
| numIterations | Number of iterations | 20 |
| lambda | Regularization parameter | 0.01 |
| seed | Random seed | 3 |

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:238-270]()

## Using the Engine

### Basic Usage

To use the recommendation engine:

1. Install and run PredictionIO
2. Create a new engine from the template:
   ```
   pio template get apache/predictionio-template-recommender MyRecommendation
   ```
3. Generate an App ID and Access Key
4. Import training data
5. Build and deploy the engine
6. Query for recommendations

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:52-58](), [docs/manual/source/templates/recommendation/quickstart.html.md.erb:290-381]()

### Querying the Engine

You can query the engine using REST API or SDKs:

```bash
curl -H "Content-Type: application/json" \
-d '{ "user": "1", "num": 4 }' http://localhost:8000/queries.json
```

Or using the Python SDK:

```python
import predictionio
engine_client = predictionio.EngineClient(url="http://localhost:8000")
print(engine_client.send_query({"user": "1", "num": 4}))
```

Sources: [docs/manual/source/templates/recommendation/quickstart.html.md.erb:304-360]()

## Evaluation

The template includes tools for evaluating and tuning recommendation performance:

```mermaid
graph TD
    Data["Training Data"] -->|"k-fold split"| TrainData["Training Data"]
    Data -->|"k-fold split"| ValidData["Validation Data"]
    TrainData --> TrainEngine["Train Engine"]
    TrainEngine --> Model["Trained Model"]
    ValidData --> Evaluate["Evaluate Performance"]
    Model --> Evaluate
    Evaluate --> Metrics["Performance Metrics"]
    Metrics --> Tune["Tune Parameters"]
    Tune --> TrainEngine
```

### Metrics

The template supports multiple evaluation metrics:

- **Precision@K**: Measures the proportion of recommended items that are relevant
- **PositiveCount**: A helper metric that counts the number of positive samples

These metrics can be used to tune engine parameters for optimal performance.

Sources: [docs/manual/source/templates/recommendation/evaluation.html.md.erb:132-170](), [docs/manual/source/templates/recommendation/evaluation.html.md.erb:282-341]()

## Advanced Features

The recommendation engine template supports several advanced features:

1. **Training with Implicit Preference**: You can train the model with implicit feedback events like views or purchases instead of explicit ratings.

2. **Customizing Data Preparation**: The `Preparator` component can be customized to implement specific data preparation logic.

3. **Custom Serving Logic**: The `Serving` component can be customized to implement business rules or filtering logic.

4. **Blacklisting Items**: You can add a blacklist to exclude specific items from recommendations.

5. **Parameter Tuning**: The engine parameters can be tuned to optimize recommendation quality.

Sources: [docs/manual/source/templates/recommendation/blacklist-items.html.md:22-30](), [docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md](), [docs/manual/source/templates/recommendation/customize-data-prep.html.md](), [docs/manual/source/templates/recommendation/customize-serving.html.md]()

## Conclusion

The Recommendation Engine template provides a solid foundation for building personalized recommendation systems. With its modular DASE architecture, it can be easily customized and extended to meet specific requirements. The integration with Apache Spark MLlib enables scalable processing of large datasets and efficient model training.

---

# Page: Classification Engine

# Classification Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/images/demo/text_classification_template/engine_overview.png](docs/manual/source/images/demo/text_classification_template/engine_overview.png)
- [docs/manual/source/images/icons/sketch-64.png](docs/manual/source/images/icons/sketch-64.png)
- [docs/manual/source/machinelearning/modelingworkflow.html.md](docs/manual/source/machinelearning/modelingworkflow.html.md)
- [docs/manual/source/partials/_segment.html.slim](docs/manual/source/partials/_segment.html.slim)
- [docs/manual/source/partials/head/_javascripts.html.slim](docs/manual/source/partials/head/_javascripts.html.slim)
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



This document covers the Classification Engine template in Apache PredictionIO, which provides a framework for building classification models using machine learning. Classification is a task that assigns predefined categories (classes) to new observations based on training data. For information about recommendation systems, see [Recommendation Engine Template](#4.1).

## Overview

The Classification Engine template implements a machine learning pipeline for classifying entities based on their features. It follows the DASE (Data-Algorithm-Serving-Evaluation) architecture that is standard across PredictionIO engine templates.

```mermaid
flowchart TB
    subgraph "Classification Engine"
        DS["Data Source"] --> Prep["Preparator"]
        Prep --> Algo["Algorithm (Naive Bayes)"]
        Algo --> Serv["Serving"]
    end
    
    subgraph "Evaluation"
        Eval["Evaluation Metrics"] --> Results["Optimal Parameters"]
    end
    
    EventServer["Event Server"] --> DS
    Algo --> Model[("Trained Model")]
    Model --> Serv
    Query["Query Input (Features)"] --> Serv
    Serv --> Prediction["Predicted Result (Label)"]
    DS --> Eval
    Algo --> Eval
```

Sources: 
- [templates/classification/dase.html.md.erb:1-307]()
- [evaluation/paramtuning.html.md:1-427]()

By default, the Classification Engine uses Spark MLlib's Naive Bayes algorithm, but it can be customized to use other classification algorithms such as Random Forest. The engine reads feature data from the PredictionIO Event Server and produces a model that can predict labels for new observations.

## Data Components

### Data Source

The Data Source component reads training data from the PredictionIO Event Server and transforms it into a format suitable for the algorithm.

```mermaid
flowchart LR
    EventServer["Event Server"] --> DataSource
    DataSource --> Properties["User Properties\n(attr0, attr1, attr2, plan)"]
    Properties --> LabeledPoints["RDD[LabeledPoint]"]
    LabeledPoints --> TrainingData["TrainingData"]
```

Sources: 
- [templates/classification/dase.html.md.erb:92-135]()

By default, the Data Source reads the following properties for each user entity:
- `attr0`, `attr1`, `attr2`: These are the feature values
- `plan`: This is the label to be predicted

These properties are combined into `LabeledPoint` objects, which are then used to create the `TrainingData`.

```scala
val labeledPoints: RDD[LabeledPoint] = PEventStore.aggregateProperties(
  appName = dsp.appName,
  entityType = "user",
  required = Some(List("plan", "attr0", "attr1", "attr2")))(sc)
  .map { case (entityId, properties) =>
    try {
      LabeledPoint(properties.get[Double]("plan"),
        Vectors.dense(Array(
          properties.get[Double]("attr0"),
          properties.get[Double]("attr1"),
          properties.get[Double]("attr2")
        ))
      )
    } catch {
      // Error handling
    }
  }.cache()
```

Sources: 
- [templates/classification/dase.html.md.erb:107-130]()

The data source can be customized to read different properties or entity types. You can modify the `readTraining` method to read custom properties, as shown in the "Reading Custom Properties" documentation.

### Data Preparator

The Data Preparator takes the `TrainingData` from the Data Source and prepares it for the algorithm. By default, the Preparator simply passes the unprocessed `TrainingData` to the algorithm.

```scala
def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData = {
  new PreparedData(trainingData.labeledPoints)
}
```

Sources: 
- [templates/classification/dase.html.md.erb:187-193]()

## Algorithm Component

The Algorithm component uses the prepared data to train a model and make predictions. By default, the Classification Engine uses MLlib's Naive Bayes algorithm.

```mermaid
flowchart TB
    subgraph "Algorithm Component"
        TrainingData["PreparedData\nRDD[LabeledPoint]"] --> Train["train()"]
        Train --> Model["NaiveBayesModel"]
        Query["Query\n(attr0, attr1, attr2)"] --> Predict["predict()"]
        Model --> Predict
        Predict --> Result["PredictedResult\n(label)"]
    end
    
    subgraph "Parameters"
        Lambda["AlgorithmParams\n(lambda)"] --> Train
    end
```

Sources: 
- [templates/classification/dase.html.md.erb:199-266]()
- [templates/classification/add-algorithm.html.md:1-165]()

### Default Algorithm: Naive Bayes

The default algorithm is Naive Bayes with a smoothing parameter `lambda`. The `train` method uses MLlib's `NaiveBayes.train` to create a model:

```scala
def train(sc: SparkContext, data: PreparedData): NaiveBayesModel = {
  NaiveBayes.train(data.labeledPoints, ap.lambda)
}
```

Sources: 
- [templates/classification/dase.html.md.erb:212-214]()

The `predict` method uses the trained model to make predictions:

```scala
def predict(model: NaiveBayesModel, query: Query): PredictedResult = {
  val label = model.predict(Vectors.dense(
    query.attr0, query.attr1, query.attr2
  ))
  PredictedResult(label)
}
```

Sources: 
- [templates/classification/dase.html.md.erb:259-266]()

### Adding Alternative Algorithms

You can extend the Classification Engine by adding alternative algorithms. For example, you can add MLlib's Random Forest algorithm by:

1. Creating a new file `RandomForestAlgorithm.scala`
2. Defining a parameter class for the algorithm
3. Implementing the `train` and `predict` methods
4. Updating the engine factory in `Engine.scala` to include the new algorithm
5. Modifying `engine.json` to use the new algorithm

```scala
// Algorithm parameters for Random Forest
case class RandomForestAlgorithmParams(
  numClasses: Int,
  numTrees: Int,
  featureSubsetStrategy: String,
  impurity: String,
  maxDepth: Int,
  maxBins: Int
) extends Params
```

Sources: 
- [templates/classification/add-algorithm.html.md:31-66]()
- [templates/classification/add-algorithm.html.md:76-108]()

## Serving Component

The Serving component processes the prediction results. By default, it simply returns the predicted result from the algorithm:

```scala
def serve(query: Query,
  predictedResults: Seq[PredictedResult]): PredictedResult = {
  predictedResults.head
}
```

Sources: 
- [templates/classification/dase.html.md.erb:282-289]()

## Evaluation and Hyperparameter Tuning

The Classification Engine includes an evaluation module for assessing model performance and tuning hyperparameters.

```mermaid
flowchart TB
    TrainingData["Training Data"] --> Split["K-Fold Split"]
    Split --> TrainSet["Training Set"] & ValidSet["Validation Set"]
    TrainSet --> Train["Train Model"]
    Train --> Model["Model"]
    ValidSet --> Test["Test Model"]
    Model --> Test
    Test --> Metrics["Evaluation Metrics\n(Accuracy, Precision)"]
    Metrics --> BestParams["Best Parameters"]
    BestParams --> Deploy["Deploy Engine"]
```

Sources: 
- [evaluation/paramtuning.html.md:1-427]()
- [evaluation/metricbuild.html.md:1-189]()

### Built-in Metrics

The engine comes with built-in evaluation metrics:

- **Accuracy**: Measures the portion of correct predictions among all data points.
- **Precision**: Measures the portion of correct positive predictions among all positive predictions (for binary classification).

```scala
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Double = (if (predicted.label == actual.label) 1.0 else 0.0)
}
```

Sources: 
- [evaluation/metricbuild.html.md:56-61]()
- [evaluation/metricchoose.html.md:1-109]()

### Hyperparameter Tuning

You can tune the algorithm parameters using the evaluation module:

1. Define the parameters to evaluate in `EngineParamsList`
2. Implement the `Evaluation` object to specify the engine and metrics
3. Run the evaluation using `pio eval`

```scala
object EngineParamsList extends EngineParamsGenerator {
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appId = <YOUR_APP_ID>, evalK = Some(5)))
  
  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0)))))
}
```

Sources: 
- [evaluation/paramtuning.html.md:329-346]()
- [evaluation/paramtuning.html.md:366-416]()

To run the evaluation:

```
$ pio eval org.example.classification.AccuracyEvaluation org.example.classification.EngineParamsList
```

This command evaluates all parameter sets and outputs the optimal parameters based on the specified metric.

## Query and Prediction Format

### Query Format

Queries to the Classification Engine use a JSON format with feature values:

```json
{
  "attr0": 4,
  "attr1": 3,
  "attr2": 8
}
```

The query is represented by the `Query` case class:

```scala
case class Query(
  attr0: Double,
  attr1: Double,
  attr2: Double
)
```

Sources: 
- [templates/classification/dase.html.md.erb:39-43]()

### Prediction Result Format

The prediction result is a JSON object with a label:

```json
{
  "label": 2.0
}
```

Represented by the `PredictedResult` case class:

```scala
case class PredictedResult(
  val label: Double
)
```

Sources: 
- [templates/classification/dase.html.md.erb:51-53]()

## Customization Examples

### Reading Custom Properties

You can customize the Data Source to read different properties or entity types:

```scala
val labeledPoints: RDD[LabeledPoint] = PEventStore.aggregateProperties(
  appName = dsp.appName,
  entityType = "item", // Changed from "user"
  required = Some(List( // Changed property names
    "featureA", "featureB", "featureC", "featureD", "label")))(sc)
  .map { case (entityId, properties) =>
    try {
      LabeledPoint(properties.get[Double]("label"), // Changed label property
        Vectors.dense(Array(
          properties.get[Double]("featureA"), // Changed feature properties
          properties.get[Double]("featureB"),
          properties.get[Double]("featureC"),
          properties.get[Double]("featureD")
        ))
      )
    } catch {
      // Error handling
    }
  }.cache()
```

Sources: 
- [templates/classification/reading-custom-properties.html.md:1-75]()

### Creating Custom Evaluation Metrics

You can create custom evaluation metrics by extending the appropriate metric class:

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
      None  // Unrelated case for calculating precision
    }
  }
}
```

Sources: 
- [evaluation/metricbuild.html.md:109-124]()
- [evaluation/metricchoose.html.md:1-109]()

## Summary

The Classification Engine template provides a flexible framework for building classification models in PredictionIO. By default, it uses Naive Bayes for classification, but it can be customized with different algorithms, data sources, and evaluation metrics to meet specific requirements.

Sources: 
- [templates/classification/dase.html.md.erb:1-307]()
- [templates/classification/add-algorithm.html.md:1-165]()
- [evaluation/paramtuning.html.md:1-427]()
- [evaluation/metricbuild.html.md:1-189]()

---

# Page: Other Engine Templates

# Other Engine Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doap.rdf](doap.rdf)
- [docs/manual/lib/gallery_generator.rb](docs/manual/lib/gallery_generator.rb)
- [docs/manual/source/community/submit-template.html.md](docs/manual/source/community/submit-template.html.md)
- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/gallery/templates.yaml](docs/manual/source/gallery/templates.yaml)
- [docs/manual/source/partials/shared/dase/_dase.html.md.erb](docs/manual/source/partials/shared/dase/_dase.html.md.erb)
- [docs/manual/source/resources/faq.html.md](docs/manual/source/resources/faq.html.md)
- [docs/manual/source/stylesheets/partials/_tabs.css.scss](docs/manual/source/stylesheets/partials/_tabs.css.scss)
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
- [docs/manual/source/tryit/index.html.slim](docs/manual/source/tryit/index.html.slim)

</details>



## Purpose and Scope

This document provides an overview of additional engine templates available in Apache PredictionIO beyond the core Recommendation and Classification engines (covered in [Recommendation Engine](#4.1) and [Classification Engine](#4.2) respectively). These templates implement various machine learning algorithms for specific use cases such as similar product recommendations, clustering, lead scoring, text analysis, and regression problems. Each template follows PredictionIO's DASE (Data source, Algorithm, Serving, Evaluation) architecture but is tailored for specialized prediction tasks.

## Template Categories Overview

PredictionIO templates are organized into categories based on their purpose and underlying algorithms. The following diagram illustrates the major template categories and their relationships:

```mermaid
graph TD
    subgraph "PredictionIO Engine Templates"
        Core["Core Templates"]
        Sim["Similarity Templates"]
        Clust["Clustering Templates"]
        Rec["Recommender Templates"]
        Class["Classification Templates"]
        Reg["Regression Templates"]
        NLP["NLP Templates"]
        Other["Other Templates"]
    end
    
    Core --> Rec
    Core --> Class
    Core --> Sim
    Core --> Clust
    Core --> Reg
    Core --> NLP
    Core --> Other
    
    Sim --> |"Item Similarity"| SP["Similar Product"]
    Sim --> |"Content-based"| CBSS["Content-Based SVD"]
    Sim --> |"Text-based"| TS["Text Similarity"]
    
    Clust --> |"K-Means"| KM["K-Means Clustering"]
    Clust --> |"Topic Modeling"| LDA["Latent Dirichlet Allocation"]
    Clust --> |"Bayesian"| CRP["Chinese Restaurant Process"]
    
    Rec --> |"Cross-occurrence"| UR["Universal Recommender"]
    Rec --> |"E-commerce"| ECOM["E-Commerce Recommendation"]
    Rec --> |"Complementary"| CP["Complementary Purchase"]
    
    Class --> |"Scoring"| LS["Lead Scoring"]
    Class --> |"Sentiment"| SA["Sentiment Analysis"]
    Class --> |"Deep Learning"| DL["Deep Learning Classification"]
    
    Reg --> |"Survival Analysis"| SR["Survival Regression"]
    Reg --> |"Energy"| ELF["Electric Load Forecasting"]
    
    NLP --> |"Word Vectors"| W2V["Word2Vec"]
    NLP --> |"Sentiment"| RNTN["Recursive Neural Tensor Network"]
```

Sources: [docs/manual/source/gallery/templates.yaml:1-737]()

## Similarity Templates

Similarity templates focus on finding items similar to a given item or set of items, which is useful for "people who viewed this also viewed" features in e-commerce applications.

### Similar Product Template

The Similar Product template recommends products that are "similar" to the input product(s). Unlike user-based recommendation systems, similarity is determined by users' previous actions rather than item attributes.

Key features:
- Finds items that are viewed together by the same users
- Supports filtering by item categories
- Includes whitelist and blacklist functionality
- Uses collaborative filtering approach with ALS algorithm

```mermaid
sequenceDiagram
    participant User
    participant EventServer as "Event Server"
    participant SP as "Similar Product Engine"
    participant DB as "Item Database"
    
    User->>EventServer: View item A
    EventServer->>DB: Store view event
    User->>SP: Query for items similar to A
    SP->>DB: Retrieve view patterns
    SP->>SP: Apply ALS algorithm
    SP->>User: Return similar items list
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:1-590]()

### Content-Based SVD Item Similarity

This template calculates similarity between items based on their attributes—sometimes called content-based similarity. It uses SVD (Singular Value Decomposition) for dimensionality reduction.

Key features:
- Works with both numeric and categorical attributes
- Converts categorical data using one-hot encoding
- Uses cosine similarity for comparing items
- Reduces dimensionality for performance

Sources: [docs/manual/source/gallery/templates.yaml:3-15]()

### Text Similarity Classification

This template finds text documents similar to a given text, useful for document search and classification.

Key features:
- Based on Word2Vec algorithm
- Builds vectors of full documents during training
- Finds documents with similar semantic meaning
- Handles natural language text data

Sources: [docs/manual/source/gallery/templates.yaml:17-29]()

## Clustering Templates

Clustering templates group similar items together without predefined categories, useful for discovering patterns and customer segmentation.

### K-Means Clustering Templates

Multiple templates implement K-Means clustering, which partitions data into k clusters where each observation belongs to the cluster with the nearest mean.

Key features:
- Groups similar items together based on features
- Requires specifying number of clusters (k) upfront
- Can be deployed on Spark cluster for scalability
- Useful for customer segmentation and pattern discovery

Sources: [docs/manual/source/gallery/templates.yaml:34-73]()

### Topic Modeling (LDA)

The Latent Dirichlet Allocation template discovers topics within text documents.

Key features:
- Learns topic models from raw text
- Groups documents by topic similarity
- Can discover hidden themes in document collections
- Works with unstructured text data

Sources: [docs/manual/source/gallery/templates.yaml:47-59]()

### Bayesian Nonparametric Chinese Restaurant Process

This template implements a Bayesian clustering approach that doesn't require pre-specifying the number of clusters.

Key features:
- Automatically determines optimal number of clusters
- Based on Chinese restaurant process stochastic model
- More flexible than traditional clustering methods
- Adapts to the underlying data structure

```mermaid
graph TD
    subgraph "Clustering Template Comparison"
        KM["KMeans"] -->|"Fixed k"| FNC["Fixed Number of Clusters"]
        CRP["Chinese Restaurant Process"] -->|"Dynamic k"| ANC["Automatic Number of Clusters"]
        LDA["Topic Model (LDA)"] -->|"Document-Topic"| DTP["Document-Topic Probabilities"]
    end
    
    subgraph "Input Data Types"
        VD["Vector Data"] --> KM
        VD --> CRP
        TD["Text Data"] --> LDA
    end
    
    subgraph "Applications"
        FNC --> CS["Customer Segmentation"]
        ANC --> ED["Exploratory Data Analysis"]
        DTP --> TC["Text Categorization"]
    end
```

Sources: [docs/manual/source/gallery/templates.yaml:90-101]()

## Recommender Templates

Beyond the core Recommendation engine, PredictionIO offers specialized recommender templates for specific use cases.

### Universal Recommender

The Universal Recommender is a versatile template that can handle multiple types of recommendations:

Key features:
- Personalized user-based recommendations
- Similar items recommendations
- Cross-action recommendations (viewed/bought relationships)
- Popular items and user-defined ranking
- Item-set recommendations for complementary purchases
- Hybrid collaborative filtering and content-based approaches
- Business rules implementation

The Universal Recommender uses the Cross-Occurrence (CCO) algorithm to correlate user actions, profile data, contextual information, and content types.

Sources: [docs/manual/source/gallery/templates.yaml:105-128]()

### E-Commerce Recommendation

This specialized template is designed for e-commerce applications with features that address common retail requirements:

Key features:
- Excludes out-of-stock items from recommendations
- Provides recommendations to new users who sign up after model training
- Can be configured to recommend only unseen items
- Recommends popular items when no user information is available
- Available in both Scala and Java implementations

Sources: [docs/manual/source/gallery/templates.yaml:144-198]()

### Complementary Purchase

This template specifically recommends items that are frequently purchased together:

Key features:
- Uses association rule learning to find complementary items
- Identifies which items are often purchased together
- Returns confidence scores and other association metrics
- Useful for "frequently bought together" features

```mermaid
graph LR
    subgraph "Complementary Purchase Engine"
        BuyEvents["Buy Events"] --> Basket["Basket Analysis"]
        Basket --> RuleMining["Association Rule Mining"]
        RuleMining --> Rules["Item Association Rules"]
        Rules --> Filtering["Rule Filtering & Scoring"]
        Filtering --> Recommendations["Complementary Items"]
    end
    
    subgraph "Parameters"
        BP1["basketWindow"]
        BP2["maxRuleLength"]
        BP3["minSupport"]
        BP4["minConfidence"] 
        BP5["minLift"]
    end
    
    BP1 --> Basket
    BP2 --> RuleMining
    BP3 --> RuleMining
    BP4 --> Filtering
    BP5 --> Filtering
```

Sources: [docs/manual/source/templates/complementarypurchase/dase.html.md.erb:1-500](), [docs/manual/source/gallery/templates.yaml:214-224]()

## Classification Templates

Beyond the core Classification engine, specialized classification templates are available:

### Lead Scoring

This template predicts the probability a user will convert (perform a conversion event) in their current session:

Key features:
- Helps prioritize leads based on conversion likelihood
- Uses user behavior data to predict conversion
- Useful for sales and marketing applications
- Generates probability scores for targeting

Sources: [docs/manual/source/gallery/templates.yaml:326-336](), [docs/manual/source/templates/leadscoring/dase.html.md.erb:1-100]()

### Text Classification

This template classifies text documents into predefined categories:

Key features:
- Uses OpenNLP for text vectorization
- Includes TF-IDF-based feature transformation and reduction
- Implements Spark MLlib's Multinomial Naive Bayes
- Suitable for spam detection, sentiment analysis, topic classification

Sources: [docs/manual/source/gallery/templates.yaml:338-350]()

### Deep Learning Classification

Several templates implement deep learning approaches for classification:

Key features:
- Integration with Deeplearning4j library
- Support for neural network architectures
- More complex feature learning for hard classification problems
- Higher accuracy for certain domains like image or text classification

Sources: [docs/manual/source/gallery/templates.yaml:367-378](), [docs/manual/source/gallery/templates.yaml:451-462]()

## Regression Templates

Regression templates predict continuous values rather than discrete categories.

### Survival Regression

Based on Spark's Accelerated Failure Time survival analysis algorithm:

Key features:
- Predicts time until a particular event occurs
- Applications in business planning, lifetime value prediction
- Useful for predicting customer churn and activity timing
- Can evaluate campaign effects on customer retention

Sources: [docs/manual/source/gallery/templates.yaml:509-528]()

### Electric Load Forecasting

Predicts electricity usage over time:

Key features:
- Uses linear regression with stochastic gradient descent
- Predicts energy consumption based on historical patterns
- Useful for utilities and energy management systems
- Can incorporate temporal and environmental factors

```mermaid
graph TD
    subgraph "Regression Templates"
        LR["Linear Regression"] --> TS["Time Series Prediction"]
        LR --> AFT["Accelerated Failure Time"]
        DL["Deep Learning"] --> EP["Energy Prediction"]
    end
    
    subgraph "Use Cases"
        TS --> ELF["Electric Load Forecasting"]
        AFT --> SR["Survival Regression"]
        EP --> HDP["High-Dimensional Prediction"]
    end
    
    subgraph "Business Applications"
        ELF --> EM["Energy Management"]
        SR --> CV["Customer Value Prediction"] 
        SR --> CP["Churn Prediction"]
        HDP --> PF["Price Forecasting"]
    end
```

Sources: [docs/manual/source/gallery/templates.yaml:544-556]()

## NLP Templates

Natural Language Processing templates focus on text analysis and language understanding.

### Word2Vec

Creates vector representations of words that capture semantic relationships:

Key features:
- Integrates Deeplearning4j's Word2Vec implementation
- Computes vector representations for words from text corpus
- Captures semantic relationships between words
- Provides foundation for many NLP tasks

Sources: [docs/manual/source/gallery/templates.yaml:602-614]()

### Sentiment Analysis Templates

Multiple templates are available for analyzing sentiment in text:

Key features:
- Several implementations using different algorithms
- Returns sentiment scores (typically 0-4 scale)
- Some use recursive neural networks for deeper analysis
- Others use bag-of-words or other approaches
- Useful for social media monitoring, customer feedback analysis

```mermaid
graph TD
    subgraph "NLP Template Types"
        SA["Sentiment Analysis"] 
        TS["Text Similarity"]
        W2V["Word2Vec"]
        TM["Topic Modeling"]
    end
    
    subgraph "Implementations"
        RNN["Recursive Neural Network"]
        RNTN["Recursive Neural Tensor Network"]
        BOW["Bag of Words Model"]
        ON["OpenNLP"]
    end
    
    SA --> RNN
    SA --> RNTN
    SA --> BOW
    SA --> ON
    
    W2V --> |"Builds"| WV["Word Vectors"]
    WV --> TS
    WV --> SA
```

Sources: [docs/manual/source/gallery/templates.yaml:579-601](), [docs/manual/source/gallery/templates.yaml:634-656]()

## Using Multiple Algorithms in One Engine

PredictionIO supports combining multiple algorithms in a single engine. For example, you can process different event types with different algorithms and combine their outputs during serving.

Key steps to implement multiple algorithms:
1. Create additional algorithm classes
2. Modify Engine.scala to include the new algorithms
3. Update engine.json to configure multiple algorithms
4. Customize the Serving component to combine results

This approach allows for more sophisticated recommendation strategies, such as combining view-based and purchase-based recommendations.

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:1-422]()

## Evaluation and Parameter Tuning

All templates can be evaluated and fine-tuned using PredictionIO's evaluation framework. The process involves:

1. Defining evaluation metrics appropriate for the template
2. Creating an Evaluation class
3. Specifying parameter sets to test
4. Running evaluation with `pio eval`
5. Deploying with the optimal parameters

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        TD["Training Data"] --> KF["K-Fold Split"]
        KF --> |"For each fold"| Train["Train Model"]
        Train --> Predict["Make Predictions"]
        Predict --> Compare["Compare with Actual"]
        Compare --> Score["Calculate Metrics"]
        Score --> |"Repeat for all parameters"| Select["Select Best Parameters"]
        Select --> Deploy["Deploy Best Model"]
    end
    
    subgraph "Common Metrics"
        PM["Precision@K"]
        RMSE["RMSE"]
        ACC["Accuracy"]
        AUC["AUC"]
    end
    
    PM --> Score
    RMSE --> Score
    ACC --> Score
    AUC --> Score
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:1-427]()

## Community Contributed Templates

Many of the templates are community contributions. To contribute your template:

1. Follow the template guidelines for code organization and documentation
2. Tag your repository for versioning
3. Include a comprehensive README with quickstart instructions
4. Provide sample data and clear usage examples
5. Submit your template for inclusion in the gallery

Sources: [docs/manual/source/community/submit-template.html.md:1-81]()

## Conclusion

PredictionIO's template system offers a wide range of specialized engines to address various machine learning tasks. By selecting the appropriate template for your use case, you can significantly reduce development time while maintaining the flexibility to customize components as needed. Each template follows the DASE architecture pattern, making it easier to understand and modify regardless of the underlying algorithm or prediction task.

---

# Page: DASE Architecture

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

# Page: Data Sources and Preparators

# Data Sources and Preparators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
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



This page explains the Data Source and Preparator components in PredictionIO's DASE (Data Source, Algorithm, Serving, Evaluation) architecture. These components are responsible for retrieving data from storage systems and preparing it for algorithm training and evaluation.

For information about algorithms, see [Algorithms](#5.2). For information about the serving layer, see [Serving Layer](#5.3).

## Overview of Data Flow

Before diving into the details of Data Source and Preparator components, it's helpful to understand the overall data flow in PredictionIO and where these components fit in.

```mermaid
flowchart TD
    ES["Event Server"] --> |stores events| Storage[(Storage Layer)]
    
    subgraph "Engine Training"
        DataSource --> |readTraining()| TrainingData
        TrainingData --> Preparator
        Preparator --> |prepare()| PreparedData
        PreparedData --> Algorithm
        Algorithm --> |train()| Model[(Trained Model)]
    end
    
    subgraph "Engine Evaluation"
        DataSource --> |readEval()| EvalData["Training & Validation Data"]
        EvalData --> Evaluation
    end
    
    Storage --> DataSource
    Model --> |predict()| EngineServer["Engine Server"]
    Client --> |Query| EngineServer
    EngineServer --> |Prediction| Client
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb](), [docs/manual/source/templates/recommendation/dase.html.md.erb](), [docs/manual/source/templates/classification/dase.html.md.erb]()

## Data Source Component

The Data Source component is responsible for reading and retrieving data from the storage layer. It is the first component in the data processing pipeline of PredictionIO.

### Purpose and Responsibilities

- Connects to the storage layer (Event Store) to read event data
- Selects and filters relevant events based on event types, entity types, and properties
- Transforms raw event data into a `TrainingData` object for the Preparator
- Provides separate methods for training and evaluation data

```mermaid
classDiagram
    class PDataSource {
        +readTraining(sc: SparkContext): TrainingData
        +readEval(sc: SparkContext): Seq[(TrainingData, EvaluationInfo, RDD[(Query, ActualResult)])]
    }
    
    class DataSource {
        -dsp: DataSourceParams
        +readTraining(sc: SparkContext): TrainingData
        +readEval(sc: SparkContext): Seq[(TrainingData, EvaluationInfo, RDD[(Query, ActualResult)])]
    }
    
    class DataSourceParams {
        +appName: String
        +evalParams: Option[EvalParams]
    }
    
    class TrainingData {
        +Various data fields
    }
    
    PDataSource <|-- DataSource
    DataSource o-- DataSourceParams
    DataSource --> TrainingData: creates
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb](), [docs/manual/source/templates/classification/dase.html.md.erb](), [docs/manual/source/templates/similarproduct/dase.html.md.erb]()

### Key Implementations

DataSource classes typically extend the `PDataSource` trait and implement two key methods:

1. **readTraining**: Reads data for training purposes
2. **readEval**: Reads data for evaluation purposes, typically implementing k-fold cross-validation

### Common Operations

#### Reading Events from Event Store

```scala
val eventsRDD: RDD[Event] = PEventStore.find(
  appName = dsp.appName,
  entityType = Some("user"),
  eventNames = Some(List("view", "buy")),
  targetEntityType = Some(Some("item")))(sc)
```

#### Filtering Events by Type

```scala
val viewEventsRDD: RDD[ViewEvent] = eventsRDD
  .filter { event => event.event == "view" }
  .map { event =>
    ViewEvent(
      user = event.entityId,
      item = event.targetEntityId.get,
      t = event.eventTime.getMillis
    )
  }
```

#### Aggregating Entity Properties

```scala
val usersRDD: RDD[(String, User)] = PEventStore.aggregateProperties(
  appName = dsp.appName,
  entityType = "user"
)(sc).map { case (entityId, properties) =>
  val user = User()
  (entityId, user)
}.cache()
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:99-259](), [docs/manual/source/templates/recommendation/dase.html.md.erb:100-157](), [docs/manual/source/templates/classification/dase.html.md.erb:92-134]()

### DataSource Parameters

DataSource parameters are specified in the `engine.json` configuration file:

```json
{
  "datasource": {
    "params" : {
      "appName": "MyApp1",
      "evalParams": {
        "kFold": 5,
        "queryNum": 10
      }
    }
  }
}
```

Sources: [docs/manual/source/templates/recommendation/evaluation.html.md.erb:38-46](), [docs/manual/source/templates/recommendation/dase.html.md.erb:164-176]()

## Preparator Component

The Preparator component takes data from the DataSource and prepares it for algorithm training. It performs any necessary data processing, feature extraction, or transformation.

### Purpose and Responsibilities

- Takes `TrainingData` as input and produces `PreparedData` as output
- Performs feature selection and data processing
- Transforms data into the format expected by the algorithm
- Can apply business logic for data filtering or transformation

```mermaid
classDiagram
    class PPreparator {
        +prepare(sc: SparkContext, trainingData: TrainingData): PreparedData
    }
    
    class Preparator {
        -pp: PreparatorParams
        +prepare(sc: SparkContext, trainingData: TrainingData): PreparedData
    }
    
    class PreparatorParams {
        +Various parameters
    }
    
    class TrainingData {
        +Various data fields
    }
    
    class PreparedData {
        +Various prepared data fields
    }
    
    PPreparator <|-- Preparator
    Preparator o-- PreparatorParams
    Preparator ..> TrainingData: consumes
    Preparator ..> PreparedData: produces
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:216-229](), [docs/manual/source/templates/classification/dase.html.md.erb:182-194](), [docs/manual/source/templates/similarproduct/dase.html.md.erb:294-307]()

### Key Implementations

Preparator classes typically extend the `PPreparator` trait and implement the `prepare` method:

```scala
def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData
```

### Common Operations

#### Simple Pass-Through

In many cases, the Preparator simply passes the data through without modification:

```scala
def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData = {
  new PreparedData(
    users = trainingData.users,
    items = trainingData.items,
    viewEvents = trainingData.viewEvents
  )
}
```

#### Data Filtering

Preparators can filter out data based on specific criteria:

```scala
def prepare(sc: SparkContext, trainingData: TrainingData): PreparedData = {
  val noTrainItems = Source.fromFile("./data/sample_not_train_data.txt")
    .getLines.toSet
  
  val ratings = trainingData.ratings.filter( r =>
    !noTrainItems.contains(r.item)
  )
  
  new PreparedData(ratings)
}
```

Sources: [docs/manual/source/templates/recommendation/customize-data-prep.html.md:77-87](), [docs/manual/source/templates/similarproduct/dase.html.md.erb:294-307]()

### Preparator Parameters

Like DataSource, Preparator can have its own parameters specified in `engine.json`:

```json
{
  "preparator": {
    "params": {
      "filepath": "./data/sample_not_train_data.txt"
    }
  }
}
```

Sources: [docs/manual/source/templates/recommendation/customize-data-prep.html.md:180-183]()

## Data Flow Between Components

The following diagram shows how data flows between the DataSource and Preparator components:

```mermaid
sequenceDiagram
    participant EventServer
    participant DataSource
    participant Preparator
    participant Algorithm
    
    Note over DataSource: readTraining() or readEval()
    DataSource->>EventServer: PEventStore.find()
    EventServer-->>DataSource: RDD[Event]
    DataSource->>EventServer: PEventStore.aggregateProperties()
    EventServer-->>DataSource: RDD[(String, PropertyMap)]
    
    Note over DataSource: Process raw events
    DataSource-->>Preparator: TrainingData
    
    Note over Preparator: prepare()
    Note over Preparator: Apply transformations
    Preparator-->>Algorithm: PreparedData
    
    Note over Algorithm: train()
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb](), [docs/manual/source/templates/recommendation/dase.html.md.erb]()

## Special Data Processing for Evaluation

When using the evaluation module, the DataSource needs to implement the `readEval` method which splits data into training and validation sets. This is typically done using k-fold cross-validation:

```scala
def readEval(sc: SparkContext)
: Seq[(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])] = {
  require(!dsp.evalParams.isEmpty, "Must specify evalParams")
  val evalParams = dsp.evalParams.get

  val kFold = evalParams.kFold
  val ratings: RDD[(Rating, Long)] = getRatings(sc).zipWithUniqueId

  (0 until kFold).map { idx => {
    val trainingRatings = ratings.filter(_._2 % kFold != idx).map(_._1)
    val testingRatings = ratings.filter(_._2 % kFold == idx).map(_._1)

    val testingUsers: RDD[(String, Iterable[Rating])] = testingRatings.groupBy(_.user)

    (new TrainingData(trainingRatings),
      new EmptyEvaluationInfo(),
      testingUsers.map {
        case (user, ratings) => (Query(user, evalParams.queryNum), ActualResult(ratings.toArray))
      }
    )
  }}
}
```

Sources: [docs/manual/source/templates/recommendation/evaluation.html.md.erb:239-261](), [docs/manual/source/evaluation/paramtuning.html.md:207-267]()

## Customizing Data Sources and Preparators

You can customize these components to meet your specific needs:

### Common Customizations for DataSource

1. **Reading custom events**: Modify to read different event types
2. **Reading custom properties**: Change the properties being read from entities
3. **Implementing different evaluation strategies**: Customize the k-fold strategy or implement other validation approaches

### Common Customizations for Preparator

1. **Filtering data**: Exclude certain items or users based on business rules
2. **Feature engineering**: Transform or combine features
3. **Normalization or scaling**: Prepare numerical values for algorithm consumption

Sources: [docs/manual/source/templates/recommendation/customize-data-prep.html.md](), [docs/manual/source/templates/recommendation/reading-custom-events.html.md](), [docs/manual/source/templates/classification/reading-custom-properties.html.md]()

## Data Formats

Different engine templates use different data formats depending on the requirements of their algorithms:

| Engine Template | TrainingData Contains | PreparedData Contains | Algorithm Requires |
|-----------------|------------------------|------------------------|------------------|
| Recommendation | `RDD[Rating]` | `RDD[Rating]` | `RDD[MLlibRating]` |
| Classification | `RDD[LabeledPoint]` | `RDD[LabeledPoint]` | `RDD[LabeledPoint]` |
| Similar Product | `RDD[ViewEvent]`, `RDD[(String, User)]`, `RDD[(String, Item)]` | Same as TrainingData | `MLlibRating` |
| Lead Scoring | `RDD[TrainingPoint]`, `RDD[ItemInfo]` | `RDD[LabeledPoint]` | `RDD[LabeledPoint]` |

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb](), [docs/manual/source/templates/classification/dase.html.md.erb](), [docs/manual/source/templates/similarproduct/dase.html.md.erb](), [docs/manual/source/templates/leadscoring/dase.html.md.erb]()

## Practical Example: Training Data Preparation Flow

The following diagram shows a complete flow of data preparation for a recommendation engine:

```mermaid
flowchart TD
    subgraph "DataSource"
        A["PEventStore.find()"] --> B["Read View Events"]
        A --> C["Read Buy Events"]
        B --> D["Map to ViewEvent objects"]
        C --> E["Map to BuyEvent objects"]
        F["PEventStore.aggregateProperties()"] --> G["Read User Properties"]
        F --> H["Read Item Properties"]
        G --> I["Map to User objects"]
        H --> J["Map to Item objects"]
        D & E & I & J --> K["Create TrainingData"]
    end
    
    subgraph "Preparator"
        K --> L["Optional Filtering"]
        L --> M["Optional Transformation"]
        M --> N["Create PreparedData"]
    end
    
    subgraph "Algorithm"
        N --> O["Convert String IDs to Int indices"]
        O --> P["Create RDD[MLlibRating]"]
        P --> Q["Train model with ALS"]
    end
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb](), [docs/manual/source/templates/similarproduct/dase.html.md.erb](), [docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb]()

---

# Page: Algorithms

# Algorithms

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



This page provides a comprehensive overview of Algorithms as a core component in PredictionIO's DASE architecture (Data Source, Algorithm, Serving, Evaluation). Algorithms are responsible for implementing machine learning models that learn from prepared data and make predictions based on queries. For information about algorithm evaluation and parameter tuning, see [Evaluation and Metrics](#5.4).

## Algorithm Component in the DASE Architecture

Algorithms fit into PredictionIO's architecture as follows:

```mermaid
flowchart TD
    DS["Data Source"] --> Prep["Preparator"]
    Prep --> Algo["Algorithm"]
    Algo --> Serv["Serving"]
    
    subgraph "Training Phase"
        Algo -- "train()" --> Model["Trained Model"]
    end
    
    subgraph "Prediction Phase"
        Query --> Algo
        Model --> Algo
        Algo -- "predict()" --> PredictedResult
    end
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb](). [docs/manual/source/templates/classification/dase.html.md.erb](). [docs/manual/source/templates/recommendation/dase.html.md.erb]().

The Algorithm component has two main functions:
1. **Training**: Consuming prepared data to build a model
2. **Prediction**: Using the trained model to make predictions based on queries

## Algorithm Types

PredictionIO supports two main algorithm types that handle different model sizes and storage needs:

```mermaid
classDiagram
    class Algorithm {
        +train(sc: SparkContext, data: PreparedData): Model
        +predict(model: Model, query: Query): PredictedResult
    }
    
    class P2LAlgorithm {
        +train(sc: SparkContext, data: PreparedData): Model
        +predict(model: Model, query: Query): PredictedResult
    }
    
    class PAlgorithm {
        +train(sc: SparkContext, data: PreparedData): Model
        +predict(model: Model, query: Query): PredictedResult
    }
    
    class IPersistentModel {
        +save(id: String, params: AlgorithmParams, sc: SparkContext): Unit
    }
    
    Algorithm <|-- P2LAlgorithm: "For models without RDD"
    Algorithm <|-- PAlgorithm: "For models with RDD"
    IPersistentModel <-- PAlgorithm: "Requires for persistence"
```

Sources: [docs/manual/source/templates/vanilla/dase.html.md.erb]().

### P2LAlgorithm

Used when the trained model does not contain Spark RDD objects. Models from P2LAlgorithm are automatically serialized and persisted by PredictionIO after training.

Example from the Classification template:

```scala
class NaiveBayesAlgorithm(val ap: AlgorithmParams)
  extends P2LAlgorithm[PreparedData, NaiveBayesModel, Query, PredictedResult] {

  def train(sc: SparkContext, data: PreparedData): NaiveBayesModel = {
    NaiveBayes.train(data.labeledPoints, ap.lambda)
  }

  def predict(model: NaiveBayesModel, query: Query): PredictedResult = {
    val label = model.predict(Vectors.dense(query.attr0, query.attr1, query.attr2))
    PredictedResult(label)
  }
}
```

Sources: [docs/manual/source/templates/classification/dase.html.md.erb:204-216]().

### PAlgorithm

Used when the trained model contains Spark RDD objects. When using PAlgorithm, you need to implement model persistence yourself by:

1. Extending the `IPersistentModel` trait in your Model class 
2. Implementing the `save()` method
3. Creating a Model factory object that extends `IPersistentModelLoader`

## Core Components

### Algorithm Parameters

Algorithm parameters control how the algorithm behaves and are specified in the `engine.json` file:

```json
{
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

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:427-442](). [docs/manual/source/templates/recommendation/dase.html.md.erb:327-341]().

Parameters are loaded into a case class, typically named `AlgorithmParams` or similar:

```scala
case class ALSAlgorithmParams(
  rank: Int,
  numIterations: Int,
  lambda: Double,
  seed: Option[Long]) extends Params
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:345-350]().

### Train Method

The `train` method builds a model from prepared data:

```scala
def train(sc: SparkContext, data: PreparedData): Model
```

It typically performs the following steps:
1. Process the prepared data as needed by the algorithm
2. Call the underlying machine learning algorithm (often from Spark MLlib)
3. Return a model object that will be stored by PredictionIO

Sources: [docs/manual/source/templates/classification/dase.html.md.erb:209-213](). [docs/manual/source/templates/similarproduct/dase.html.md.erb:284-326]().

### Predict Method

The `predict` method uses the trained model to make predictions for new data:

```scala
def predict(model: Model, query: Query): PredictedResult
```

It typically:
1. Converts the query into the format needed by the model
2. Uses the model to make a prediction
3. Formats the prediction as a `PredictedResult` object

Sources: [docs/manual/source/templates/classification/dase.html.md.erb:259-265](). [docs/manual/source/templates/similarproduct/dase.html.md.erb:482-541]().

## Integrating Machine Learning Algorithms

PredictionIO integrates with various machine learning libraries, primarily Spark MLlib. Here's how different algorithms are integrated in the templates:

```mermaid
graph TD
    subgraph "Spark MLlib Algorithms"
        ALS["ALS \nCollaborative Filtering"]
        NB["Naive Bayes"]
        RF["Random Forest"]
        LogReg["Logistic Regression"]
    end
    
    subgraph "PredictionIO Templates"
        RecTemp["Recommendation\nTemplate"] --> ALS
        ClassTemp["Classification\nTemplate"] --> NB
        ClassTemp -.-> RF
        SimilarTemp["Similar Product\nTemplate"] --> ALS
        LeadTemp["Lead Scoring\nTemplate"] --> RF
    end
    
    subgraph "Custom Algorithms"
        CustomAlgo["Custom Algorithms"]
        AssocRule["Association Rules"]
    end
    
    CompTemp["Complementary\nPurchase Template"] --> AssocRule
    CustomTemp["Custom Template"] --> CustomAlgo
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb](). [docs/manual/source/templates/classification/dase.html.md.erb](). [docs/manual/source/templates/similarproduct/dase.html.md.erb](). [docs/manual/source/templates/complementarypurchase/dase.html.md.erb](). [docs/manual/source/templates/leadscoring/dase.html.md.erb]().

### Using Spark MLlib

Most templates use Spark MLlib algorithms. For example:

- **Recommendation Template**: Uses ALS (Alternating Least Squares) for collaborative filtering
- **Classification Template**: Uses Naive Bayes classifier by default
- **Similar Product Template**: Uses ALS for finding similar items
- **Lead Scoring Template**: Uses Random Forest for classification

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:85-95](). [docs/manual/source/templates/classification/dase.html.md.erb:72-81](). [docs/manual/source/templates/similarproduct/dase.html.md.erb:82-95](). [docs/manual/source/templates/leadscoring/dase.html.md.erb:72]().

### Customizing Algorithms

You can use either explicit or implicit preferences in algorithms:

#### Explicit Preferences

Used when you have direct user ratings. For example, in the Recommendation template:

```scala
val m = ALS.train(
  ratings = mllibRatings,
  rank = ap.rank,
  iterations = ap.numIterations,
  lambda = ap.lambda,
  blocks = -1,
  seed = seed)
```

Sources: [docs/manual/source/templates/recommendation/dase.html.md.erb:277-283]().

#### Implicit Preferences

Used when inferring preferences from user behavior (views, clicks, purchases):

```scala
val m = ALS.trainImplicit(
  ratings = mllibRatings,
  rank = ap.rank,
  iterations = ap.numIterations,
  lambda = ap.lambda,
  blocks = -1,
  alpha = 1.0,
  seed = seed)
```

Sources: [docs/manual/source/templates/recommendation/training-with-implicit-preference.html.md](). [docs/manual/source/templates/similarproduct/dase.html.md.erb:261-268]().

## Adding Custom Algorithms

You can extend PredictionIO by adding your own algorithm implementations:

1. Create a new algorithm class that extends `P2LAlgorithm` or `PAlgorithm`
2. Implement the `train()` and `predict()` methods
3. Register the algorithm in the engine factory in `Engine.scala`
4. Add parameters for the algorithm in `engine.json`

Example of adding a Random Forest algorithm to the Classification template:

```scala
class RandomForestAlgorithm(val ap: RandomForestAlgorithmParams)
  extends P2LAlgorithm[PreparedData, RandomForestModel, Query, PredictedResult] {

  def train(sc: SparkContext, data: PreparedData): RandomForestModel = {
    // Implementation using Spark RandomForest
  }

  def predict(model: RandomForestModel, query: Query): PredictedResult = {
    // Implementation of prediction
  }
}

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
```

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:43-108](). [docs/manual/source/templates/classification/add-algorithm.html.md:116-125]().

## Using Multiple Algorithms

PredictionIO supports using multiple algorithms in a single engine. This can be useful for:

1. Handling different types of events
2. Combining predictions from multiple approaches
3. A/B testing different algorithms

```mermaid
sequenceDiagram
    participant Client
    participant Engine
    participant Algorithm1
    participant Algorithm2
    participant Serving
    
    Client->>Engine: Query
    Engine->>Algorithm1: predict(query)
    Engine->>Algorithm2: predict(query)
    Algorithm1->>Engine: PredictedResult1
    Algorithm2->>Engine: PredictedResult2
    Engine->>Serving: serve(query, Seq[PredictedResult])
    Serving->>Engine: Combined PredictedResult
    Engine->>Client: JSON Response
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb]().

### Combining Algorithm Results in Serving

The Serving component is responsible for combining results from multiple algorithms:

```scala
class Serving
  extends LServing[Query, PredictedResult] {

  override
  def serve(query: Query,
    predictedResults: Seq[PredictedResult]): PredictedResult = {
    // Combine results from multiple algorithms
    // Example: standardize scores and sum them
    val standard: Seq[Array[ItemScore]] = if (query.num == 1) {
      predictedResults.map(_.itemScores)
    } else {
      // Standardize scores before combining
      // ...
    }
    
    // Combine standardized scores
    val combined = standard.flatten
      .groupBy(_.item)
      .mapValues(itemScores => itemScores.map(_.score).reduce(_ + _))
      .toArray
      .sortBy(_._2)(Ordering.Double.reverse)
      .take(query.num)
      .map { case (k,v) => ItemScore(k, v) }

    PredictedResult(combined)
  }
}
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:289-336]().

## Algorithm Evaluation and Parameter Tuning

Algorithms often have hyperparameters that need tuning. PredictionIO provides built-in support for:

1. K-fold cross-validation
2. Hyperparameter search
3. Custom evaluation metrics

```mermaid
flowchart TD
    Data["Training Data"] --> Split["K-Fold Split"]
    Split --> |"Fold 1"| Train1["Training Set"]
    Split --> |"Fold 1"| Val1["Validation Set"]
    Split --> |"Fold 2...K"| TrainK["Training Sets"]
    Split --> |"Fold 2...K"| ValK["Validation Sets"]
    
    Train1 --> |"train()"| Model1["Model 1"]
    TrainK --> |"train()"| ModelK["Model K"]
    
    Model1 --> |"predict()"| Pred1["Predictions"]
    ModelK --> |"predict()"| PredK["Predictions"]
    
    Val1 --> Metric1["Metric Calculation"]
    Pred1 --> Metric1
    ValK --> MetricK["Metric Calculation"]
    PredK --> MetricK
    
    Metric1 --> Avg["Average Metric Score"]
    MetricK --> Avg
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:41-57](). [docs/manual/source/evaluation/paramtuning.html.md:140-175]().

### Evaluation Metrics

Common evaluation metrics include:

- For classification: Accuracy, Precision, Recall
- For recommendation: Precision@K, RMSE, MAP

```scala
// Example of an Accuracy metric
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Double = (if (predicted.label == actual.label) 1.0 else 0.0)
}

// Example of Precision@K metric
case class PrecisionAtK(k: Int, ratingThreshold: Double)
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  // Implementation
}
```

Sources: [docs/manual/source/evaluation/metricbuild.html.md:55-61](). [docs/manual/source/templates/recommendation/evaluation.html.md.erb:304-308]().

### Defining Parameter Spaces

Define different algorithm parameters to evaluate:

```scala
object EngineParamsList extends EngineParamsGenerator {
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appId = 18, evalK = Some(5)))

  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0)))))
}
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:328-345]().

## Best Practices

1. **Understand your data**: Different algorithms work better for different data distributions and amounts
2. **Parameter tuning**: Use the evaluation module to find the best parameters for your algorithms
3. **Multiple algorithms**: Consider combining multiple algorithms for better results
4. **Feature selection**: Process your data appropriately before feeding it to algorithms
5. **Evaluation**: Always evaluate your algorithms against appropriate metrics for your use case

Sources: [docs/manual/source/evaluation/paramtuning.html.md](). [docs/manual/source/templates/recommendation/evaluation.html.md.erb]().

---

# Page: Serving Layer

# Serving Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/evaluation/metricbuild.html.md](docs/manual/source/evaluation/metricbuild.html.md)
- [docs/manual/source/evaluation/metricchoose.html.md](docs/manual/source/evaluation/metricchoose.html.md)
- [docs/manual/source/evaluation/paramtuning.html.md](docs/manual/source/evaluation/paramtuning.html.md)
- [docs/manual/source/images/monit.png](docs/manual/source/images/monit.png)
- [docs/manual/source/index.html.md.erb](docs/manual/source/index.html.md.erb)
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/partials/shared/dase/_dase.html.md.erb](docs/manual/source/partials/shared/dase/_dase.html.md.erb)
- [docs/manual/source/resources/faq.html.md](docs/manual/source/resources/faq.html.md)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)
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



The Serving Layer is a core component in Apache PredictionIO's DASE (Data Source, Algorithm, Serving, Evaluation) architecture. It is responsible for processing prediction requests from clients, handling prediction results from algorithms, and applying any final business logic before returning predictions to end-users. This page explains the purpose, implementation, and customization options for the Serving component in PredictionIO engines.

For information about other DASE components, see [Data Sources and Preparators](#5.1) and [Algorithms](#5.2).

## Position in the Architecture

The Serving Layer is the final component in the prediction pipeline that directly interfaces with client applications querying the engine for predictions.

```mermaid
flowchart LR
    Client["Client Application"] -->|"Query (JSON)"|EngineServer
    
    subgraph EngineServer["Engine Server"]
        subgraph DASE["DASE Architecture"]
            DS["Data Source"]
            Prep["Preparator"] 
            Algo["Algorithm(s)"]
            Serving["Serving Layer"]
            
            DS --> Prep
            Prep --> Algo
            Algo --> Serving
        end
    end
    
    EngineServer -->|"Result (JSON)"| Client
    
    subgraph Storage["Storage Layer"]
        ModelData["Model Data"]
    end
    
    Algo -.->|"Read Model"| ModelData
```

Sources: `docs/manual/source/customize/index.html.md`, `docs/manual/source/start/index.html.md`

## Interface and Implementation

The Serving Layer is implemented as a class that extends either `LServing` or `PServing` trait, depending on whether the algorithm is local (running on a single node) or parallel (distributed across multiple nodes).

```mermaid
classDiagram
    class LServing~Q, P~ {
        <<trait>>
        +serve(query: Q, predictedResults: Seq[P]): P
    }
    
    class Serving {
        +serve(query: Query, predictedResults: Seq[PredictedResult]): PredictedResult
    }
    
    LServing <|-- Serving
```

Sources: `docs/manual/source/templates/recommendation/dase.html.md.erb`, `docs/manual/source/templates/classification/dase.html.md.erb`, `docs/manual/source/templates/similarproduct/dase.html.md.erb`

The primary method to implement is the `serve` method, which takes:
1. A `Query` object representing the client's prediction request
2. A sequence of `PredictedResult` objects (one for each algorithm in the engine)

And returns:
1. A final `PredictedResult` that will be converted to JSON and sent back to the client

## Basic Implementation Example

Here's a basic implementation example of a Serving class, taken from the Classification template:

```scala
class Serving
  extends LServing[Query, PredictedResult] {

  override
  def serve(query: Query,
    predictedResults: Seq[PredictedResult]): PredictedResult = {
    predictedResults.head
  }
}
```

This simple implementation just returns the prediction result from the first algorithm. In engines with multiple algorithms, more complex logic can be implemented to combine results.

Sources: `docs/manual/source/templates/classification/dase.html.md.erb`

## Advanced Serving Features

The Serving Layer can implement various advanced features, including:

### 1. Combining Results from Multiple Algorithms

When an engine uses multiple algorithms, the Serving Layer is responsible for combining their results into a single prediction response.

```mermaid
flowchart LR
    subgraph "Engine"
        Query["Query"] --> Algo1["Algorithm 1"]
        Query --> Algo2["Algorithm 2"]
        Query --> Algo3["Algorithm 3"]
        
        Algo1 --> |"PredictedResult 1"| Serving
        Algo2 --> |"PredictedResult 2"| Serving
        Algo3 --> |"PredictedResult 3"| Serving
        
        Serving --> |"Combined PredictedResult"| Response
    end
```

Sources: `docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb`

### 2. Filtering and Post-Processing

The Serving Layer can apply business rules to filter or modify algorithm results before returning them to the client.

Common post-processing operations include:
- Filtering items by category or other attributes
- Applying business rules to recommendation scores
- Removing blacklisted items
- Normalizing scores across algorithms
- Adding additional information to the prediction results

Sources: `docs/manual/source/templates/recommendation/customize-serving.html.md`, `docs/manual/source/templates/recommendation/blacklist-items.html.md`

## Customization Example

Here's an example of a more sophisticated Serving implementation from the Similar Product template that standardizes scores across multiple algorithms and combines them:

```scala
class Serving
  extends LServing[Query, PredictedResult] {

  override
  def serve(query: Query,
    predictedResults: Seq[PredictedResult]): PredictedResult = {

    // Standardize the score before combine
    val standard: Seq[Array[ItemScore]] = if (query.num == 1) {
      // if query 1 item, don't standardize
      predictedResults.map(_.itemScores)
    } else {
      // Standardize scores using z-score
      val mvList: Seq[MeanAndVariance] = predictedResults.map { pr =>
        meanAndVariance(pr.itemScores.map(_.score))
      }

      predictedResults.zipWithIndex
        .map { case (pr, i) =>
          pr.itemScores.map { is =>
            // standardize score (z-score)
            val score = if (mvList(i).stdDev == 0) {
              0
            } else {
              (is.score - mvList(i).mean) / mvList(i).stdDev
            }

            ItemScore(is.item, score)
          }
        }
    }

    // sum the standardized score if same item
    val combined = standard.flatten // Array of ItemScore
      .groupBy(_.item) // groupBy item id
      .mapValues(itemScores => itemScores.map(_.score).reduce(_ + _))
      .toArray // array of (item id, score)
      .sortBy(_._2)(Ordering.Double.reverse)
      .take(query.num)
      .map { case (k,v) => ItemScore(k, v) }

    PredictedResult(combined)
  }
}
```

Sources: `docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb`

## Implementation Across Different Templates

Different engine templates implement the Serving Layer with variations tailored to their specific prediction tasks:

| Template | Serving Features |
|----------|-----------------|
| Recommendation | Basic serving that returns top recommendations; can be customized to filter by categories or blacklists |
| Classification | Simple serving that returns the classification result |
| Similar Product | Can combine results from multiple algorithms, standardize scores, and filter by categories |
| E-Commerce Recommendation | Advanced serving with category filtering, blacklists/whitelists, and score adjustments |
| Complementary Purchase | Processes association rules and can filter results by confidence and support metrics |

Sources: `docs/manual/source/templates/recommendation/dase.html.md.erb`, `docs/manual/source/templates/classification/dase.html.md.erb`, `docs/manual/source/templates/similarproduct/dase.html.md.erb`, `docs/manual/source/templates/ecommercerecommendation/dase.html.md.erb`, `docs/manual/source/templates/complementarypurchase/dase.html.md.erb`

## Query Processing Flow

The typical flow of a prediction request through the Serving Layer:

```mermaid
sequenceDiagram
    participant Client
    participant EngineServer as Engine Server
    participant Serving as Serving Layer
    participant Algorithm as Algorithm(s)
    participant Model as Trained Model
    
    Client->>EngineServer: HTTP POST /queries.json
    EngineServer->>EngineServer: Convert JSON to Query object
    EngineServer->>Algorithm: predict(model, query)
    Algorithm->>Model: Load model data
    Model-->>Algorithm: Return model data
    Algorithm-->>EngineServer: Return PredictedResult
    EngineServer->>Serving: serve(query, predictedResults)
    Serving->>Serving: Apply business logic
    Serving-->>EngineServer: Return final PredictedResult
    EngineServer->>EngineServer: Convert to JSON
    EngineServer-->>Client: Return JSON response
```

Sources: `docs/manual/source/deploy/index.html.md`, `docs/manual/source/templates/recommendation/dase.html.md.erb`

## Best Practices

When customizing the Serving Layer for your engine:

1. **Performance considerations**: The Serving Layer runs for every prediction request, so performance is critical. Keep computation efficient.

2. **Error handling**: Implement robust error handling to ensure graceful responses even when unexpected inputs are received.

3. **Business logic separation**: Keep complex business logic in the Serving Layer rather than the Algorithm component to maintain algorithm reusability.

4. **Comprehensive logging**: Add appropriate logging to help with debugging and monitoring.

5. **Testing**: Test the Serving Layer with a variety of inputs to ensure it behaves as expected in all scenarios.

Sources: `docs/manual/source/customize/troubleshooting.html.md`

## Engine Configuration

The Serving component is registered in the Engine.scala file along with other DASE components:

```scala
object MyEngine extends IEngineFactory {
  def apply() = {
    new Engine(
      classOf[DataSource],
      classOf[Preparator],
      Map("algorithm1" -> classOf[Algorithm1]),
      classOf[Serving])
  }
}
```

This registers your custom Serving class as the Serving component for your engine.

Sources: `docs/manual/source/templates/recommendation/dase.html.md.erb`, `docs/manual/source/templates/classification/dase.html.md.erb`, `docs/manual/source/templates/similarproduct/dase.html.md.erb`

## Related Topics

- For more information on deploying an engine with your Serving implementation, see [Deploying an Engine](/deploy/).
- To learn about how to implement a complete engine, see [Learning DASE](/customize/).
- For examples of custom Serving implementations in templates, see [Customize Serving (Recommendation)](/templates/recommendation/customize-serving/).

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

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



This page explains how PredictionIO's evaluation system works and how to use metrics to assess and optimize engine performance. It covers the process of evaluating different algorithm parameters to find the optimal configuration and details how to implement and choose appropriate evaluation metrics.

For information about parameter tuning for specific algorithms, see the individual engine template pages.

## Overview of Evaluation in PredictionIO

The evaluation module in PredictionIO streamlines the process of tuning engine parameters to find the optimal configuration. Evaluation follows a systematic approach where different parameter sets are tested against existing data to determine which parameters yield the best performance according to specified metrics.

```mermaid
flowchart TD
    Data["Training Data"] --> Split["Data Splitting"]
    Split --> TrainData["Training Set"]
    Split --> ValidationData["Validation Set"]
    
    TrainData --> Train["Train Model"]
    Train --> Model["Trained Model"]
    
    ValidationData --> Query["Generate Queries"]
    Query --> PredictedResult["Predicted Results"]
    
    Model --> PredictedResult
    
    ValidationData --> ActualResult["Actual Results"]
    
    PredictedResult --> Metrics["Evaluate Metrics"]
    ActualResult --> Metrics
    
    Metrics --> BestParams["Select Best Parameters"]
    BestParams --> Deploy["Deploy Optimal Engine"]
```

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:24-139]()
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:124-170]()

## Evaluation Process

The evaluation process in PredictionIO works as follows:

1. **Dataset Preparation**: The data is divided into training and validation sets.
2. **Engine Parameter Generation**: Multiple sets of parameters to be evaluated are defined.
3. **Model Training**: For each parameter set, a model is trained using the training data.
4. **Prediction Generation**: The trained model makes predictions based on queries derived from the validation set.
5. **Metric Calculation**: Evaluation metrics compare predicted results with actual results.
6. **Parameter Selection**: The parameter set that yields the best metric score is selected.

### Evaluation Data Generation

The `readEval` method in the `DataSource` class is responsible for generating evaluation data. It typically implements a k-fold cross-validation approach where data is split into k folds. For each fold, one is used for validation and the rest for training.

```mermaid
graph TD
    Data["Raw Data"] --> KFolds["K-Fold Split"]
    KFolds --> Fold1["Fold 1"]
    KFolds --> Fold2["Fold 2"]
    KFolds --> FoldDots["..."]
    KFolds --> FoldK["Fold K"]
    
    Fold1 --> Train1["Training Set 1<br>(Folds 2-K)"]
    Fold1 --> Valid1["Validation Set 1<br>(Fold 1)"]
    
    Fold2 --> Train2["Training Set 2<br>(Folds 1,3-K)"]
    Fold2 --> Valid2["Validation Set 2<br>(Fold 2)"]
    
    FoldK --> TrainK["Training Set K<br>(Folds 1-(K-1))"]
    FoldK --> ValidK["Validation Set K<br>(Fold K)"]
    
    Train1 --> Eval1["(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])"]
    Valid1 --> Eval1
    
    Train2 --> Eval2["(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])"]
    Valid2 --> Eval2
    
    TrainK --> EvalK["(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])"]
    ValidK --> EvalK
    
    Eval1 --> EvalReturn["Return Seq of Evaluation Data Sets"]
    Eval2 --> EvalReturn
    EvalK --> EvalReturn
```

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:176-284]()
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:186-262]()

Example implementation of `readEval` from the classification template:

```scala
override
def readEval(sc: SparkContext)
: Seq[(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])] = {
  require(!dsp.evalK.isEmpty, "DataSourceParams.evalK must not be None")

  // Load data from storage
  val labeledPoints: RDD[LabeledPoint] = /* data loading logic */

  // K-fold splitting
  val evalK = dsp.evalK.get
  val indexedPoints: RDD[(LabeledPoint, Long)] = labeledPoints.zipWithIndex

  (0 until evalK).map { idx =>
    val trainingPoints = indexedPoints.filter(_._2 % evalK != idx).map(_._1)
    val testingPoints = indexedPoints.filter(_._2 % evalK == idx).map(_._1)

    (
      new TrainingData(trainingPoints),
      new EmptyEvaluationInfo(),
      testingPoints.map {
        p => (new Query(p.features.toArray), new ActualResult(p.label))
      }
    )
  }
}
```

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:210-270]()

## Evaluation Metrics

Metrics in PredictionIO are used to measure how well a model performs. Each metric provides a score that represents the quality of predictions, with higher scores generally indicating better performance.

### Common Metrics

#### Accuracy

Accuracy measures the proportion of correct predictions among all predictions. This is one of the simplest metrics and is commonly used for classification problems.

```scala
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Double = (if (predicted.label == actual.label) 1.0 else 0.0)
}
```

Sources:
- [docs/manual/source/evaluation/metricbuild.html.md:55-61]()
- [docs/manual/source/evaluation/metricchoose.html.md:66-72]()

#### Precision

Precision measures the proportion of correct positive predictions among all positive predictions. It is particularly useful for binary classification tasks.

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
      None  // Unrelated case for calculating precision
    }
  }
}
```

Sources:
- [docs/manual/source/evaluation/metricbuild.html.md:109-123]()
- [docs/manual/source/evaluation/metricchoose.html.md:74-103]()

#### Precision@K (for Recommendation)

For recommendation engines, Precision@K measures the proportion of relevant items among the top K recommended items.

```scala
case class PrecisionAtK(k: Int, ratingThreshold: Double)
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult): Double = {
    // Count how many items among the top K have ratings greater than the threshold
    val relevantCount = predicted.itemScores
      .take(k)
      .map(_.item)
      .count { item =>
        actual.ratings.exists(r => r.item == item && r.rating >= ratingThreshold)
      }
    
    // Precision = relevantCount / k
    relevantCount.toDouble / k
  }
}
```

Sources:
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:292-316]()

### Building Custom Metrics

PredictionIO allows you to build custom metrics to evaluate your models according to your specific requirements. There are two main classes you can extend:

1. **AverageMetric**: For metrics that return a numerical score for each prediction, which are then averaged.
2. **OptionAverageMetric**: Similar to AverageMetric but allows for ignoring certain test cases by returning None.

Custom metrics are implemented by extending one of these classes and overriding the `calculate` method, which takes a query, a predicted result, and an actual result and returns a score.

Example of a custom metric:

```scala
case class MyCustomMetric
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult): Double = {
    // Custom logic to calculate a score
    val score = /* calculation logic */
    score
  }
}
```

Sources:
- [docs/manual/source/evaluation/metricbuild.html.md:22-68]()

### Choosing Appropriate Metrics

The choice of metric depends on your problem and what aspect of performance you want to optimize:

1. **Classification Problems**:
   - Accuracy: When classes are balanced
   - Precision/Recall: When false positives/negatives have different costs
   - F1 Score: When you need a balance between precision and recall

2. **Recommendation Problems**:
   - Precision@K: When you care about relevance of top recommendations
   - Recall@K: When you want to ensure relevant items are not missed
   - Mean Average Precision: When the order of recommendations matters

Multiple metrics can and should be used together to get a comprehensive view of model performance.

Sources:
- [docs/manual/source/evaluation/metricchoose.html.md:21-103]()
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:324-346]()

## Hyperparameter Tuning

Hyperparameter tuning is the process of finding the optimal parameters for a machine learning algorithm. In PredictionIO, this is done through the evaluation module.

### Engine Parameters Generator

To define parameters for evaluation, create an object that extends `EngineParamsGenerator` and implements the `engineParamsList` method to provide a sequence of `EngineParams` to evaluate.

```scala
object EngineParamsList extends EngineParamsGenerator {
  // Define base engine parameters
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appName = "MyApp", evalK = Some(5))
  )

  // Generate a list of engine parameters to evaluate
  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0))))
  )
}
```

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:328-346]()

### Running Evaluation

To run an evaluation, use the `pio eval` command, specifying the Evaluation object and the EngineParamsGenerator:

```bash
$ pio eval org.example.classification.AccuracyEvaluation org.example.classification.EngineParamsList
```

This will:
1. Load the engine parameters from the EngineParamsGenerator
2. Train models with each parameter set
3. Evaluate each model against the validation data
4. Score each model using the specified metrics
5. Select the parameter set with the best score

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:356-416]()

### Deploying the Best Model

After evaluation, the best engine parameters are saved to `best.json`. You can deploy the best model using:

```bash
$ pio train -v best.json
$ pio deploy -v best.json
```

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:122-134]()

## Multiple Metrics for Comprehensive Evaluation

In real-world scenarios, a single metric may not provide a complete picture of model performance. PredictionIO supports using multiple metrics simultaneously for a more comprehensive evaluation.

```scala
object ComprehensiveRecommendationEvaluation extends Evaluation {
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

This example evaluates a recommendation engine using multiple thresholds for rating relevance and multiple values of K for Precision@K.

Sources:
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:328-341]()

## Batch Evaluation for Large-Scale Testing

For large-scale evaluation or offline analysis, PredictionIO provides a `BatchPersistableEvaluator` that can persist predicted results for a batch of queries.

```mermaid
graph TD
    Queries["Batch Queries"] --> EvalEngine["Evaluation Engine"]
    EvalEngine --> Models["Engine Variants"]
    Models --> Predictions["Predicted Results"]
    Predictions --> Persist["Persist to Disk"]
    Persist --> Analysis["Offline Analysis"]
```

Sources:
- [docs/manual/source/templates/recommendation/batch-evaluator.html.md:21-65]()

## Key Considerations and Best Practices

1. **Separation of Concerns**: Keep training, validation, and test sets separate to avoid data leakage.

2. **Cross-Validation**: Use k-fold cross-validation to get robust performance estimates.

3. **Multiple Metrics**: Use multiple metrics to get a comprehensive view of model performance.

4. **Parameter Range**: Test a wide range of parameter values to find the optimal settings.

5. **Business Relevance**: Choose metrics that align with your business goals.

Sources:
- [docs/manual/source/evaluation/paramtuning.html.md:419-426]()
- [docs/manual/source/templates/recommendation/evaluation.html.md.erb:118-170]()

## Conclusion

Evaluation and metrics are crucial components of the PredictionIO system that enable you to assess and optimize the performance of your predictive engines. By understanding and properly using these tools, you can ensure that your deployed models provide the best possible predictions for your specific use case.

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala)
- [tests/pio_tests/engines/recommendation-engine/build.sbt](tests/pio_tests/engines/recommendation-engine/build.sbt)

</details>



The Storage Layer in Apache PredictionIO provides a flexible abstraction for persisting various types of data required by the system. It supports multiple storage backends and defines a consistent API for accessing and managing different data entities. This page explains the architecture and components of the storage system, how storage backends are configured, and how different types of data are stored.

For information about specific storage backend configurations, see [Storage Configuration](#6.1), [HBase Storage](#6.2), and [Other Storage Options](#6.3).

## Architecture Overview

The Storage Layer in PredictionIO is designed to be pluggable, allowing different storage backends to be used for different types of data. The system divides storage into three main repositories: Event Data Repository, Metadata Repository, and Model Data Repository.

```mermaid
flowchart TD
    subgraph "PredictionIO Storage Layer"
        SL["Storage Layer"]
        SL --> ER["Event Repository"]
        SL --> MR["Metadata Repository"]
        SL --> MDR["Model Data Repository"]
        
        ER --> LES["LEvents Interface"]
        ER --> PES["PEvents Interface"]
        
        MR --> AP["Apps"]
        MR --> AK["AccessKeys"]
        MR --> CH["Channels"]
        MR --> EI["EngineInstances"]
        MR --> EV["EvaluationInstances"]
        
        LES -.-> ESLE["ESLEvents Implementation"]
        PES -.-> ESPE["ESPEvents Implementation"]
        AP -.-> ESAP["ESApps Implementation"]
        AK -.-> ESAK["ESAccessKeys Implementation"]
        CH -.-> ESCH["ESChannels Implementation"]
        EI -.-> ESEI["ESEngineInstances Implementation"]
        EV -.-> ESEV["ESEvaluationInstances Implementation"]
    end

    CLI["Command Line Interface"] --> SL
    ES["Event Server"] --> SL
    ENG["Engine Server"] --> SL
```

Sources: 
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala:39-158]()

## Storage Repositories

The Storage Layer divides data into three primary repositories, each with specific responsibilities:

### 1. Event Data Repository

The Event Data Repository stores user events collected through the Event Server. These events are the primary input data for training machine learning models. The repository provides two interfaces:

- **LEvents (Local Events)**: For direct, local access to event data.
- **PEvents (Parallel Events)**: For distributed access to event data via Apache Spark.

### 2. Metadata Repository

The Metadata Repository stores system metadata such as:

- **Apps**: Application information
- **AccessKeys**: API access keys for applications
- **Channels**: Data channels for applications
- **EngineInstances**: Engine instance metadata
- **EvaluationInstances**: Evaluation instance metadata

### 3. Model Data Repository

The Model Data Repository stores trained machine learning models. This allows trained models to be persisted and loaded for making predictions.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()

## Storage Backend Configuration

PredictionIO supports multiple storage backends. The configuration for these backends is specified in the `pio-env.sh` file. Different storage backends can be configured for different repositories.

```mermaid
flowchart TD
    subgraph "Configuration"
        conf["pio-env.sh"]
    end

    subgraph "Storage Layer"
        SL["Storage Layer"]
        
        subgraph "Event Data Repository"
            ER["Event Repository"]
            ER --> ES_E["Elasticsearch"]
            ER --> HB_E["HBase"]
            ER --> JDBC_E["JDBC (MySQL/PostgreSQL)"]
        end
        
        subgraph "Metadata Repository"
            MR["Metadata Repository"]
            MR --> ES_M["Elasticsearch"]
            MR --> JDBC_M["JDBC (MySQL/PostgreSQL)"]
        end
        
        subgraph "Model Data Repository"
            MDR["Model Data Repository"]
            MDR --> LOCAL["Local File System"]
            MDR --> HDFS["Hadoop Distributed File System"]
            MDR --> S3["Amazon S3"]
        end
        
        SL --> ER
        SL --> MR
        SL --> MDR
    end
    
    conf --> SL
```

The storage configuration includes the following types of settings:

1. **Storage Sources**: Specifies which storage backend to use for each repository
2. **Connection Parameters**: Host, port, credentials, etc. for each storage backend
3. **Storage-Specific Settings**: Settings specific to each storage backend type

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:258-270]()

## Event Storage Interface

The event storage system is a core component of PredictionIO's storage layer. It provides interfaces for storing and retrieving events, which are the primary input data for training machine learning models.

### Local Events (LEvents)

The `LEvents` interface provides methods for direct access to event data:

```mermaid
classDiagram
    class LEvents {
        +init(appId, channelId): Boolean
        +remove(appId, channelId): Boolean
        +close(): Unit
        +futureInsert(event, appId, channelId): Future[String]
        +futureInsertBatch(events, appId, channelId): Future[Seq[String]]
        +futureGet(eventId, appId, channelId): Future[Option[Event]]
        +futureDelete(eventId, appId, channelId): Future[Boolean]
        +futureFind(appId, channelId, startTime, untilTime, ...): Future[Iterator[Event]]
    }
```

The Elasticsearch implementation of this interface (`ESLEvents`) creates an index for each app and channel combination and stores events as documents within that index. The document schema includes fields such as `eventId`, `event`, `entityType`, `entityId`, `targetEntityType`, `targetEntityId`, `properties`, `eventTime`, `tags`, `prId`, and `creationTime`.

### Parallel Events (PEvents)

The `PEvents` interface provides methods for distributed access to event data via Apache Spark:

```mermaid
classDiagram
    class PEvents {
        +find(appId, channelId, startTime, untilTime, ...): RDD[Event]
        +write(events, appId, channelId): Unit
        +delete(eventIds, appId, channelId): Unit
    }
```

The Elasticsearch implementation of this interface (`ESPEvents`) uses Elasticsearch's Hadoop integration to read and write data in a distributed manner.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()

## Metadata Storage

The metadata storage system stores various types of metadata required by PredictionIO:

```mermaid
classDiagram
    class Apps {
        +insert(app): Option[Int]
        +get(id): Option[App]
        +getByName(name): Option[App]
        +getAll(): Seq[App]
        +update(app): Unit
        +delete(id): Unit
    }
    
    class AccessKeys {
        +insert(accessKey): Option[String]
        +get(id): Option[AccessKey]
        +getAll(): Seq[AccessKey]
        +getByAppid(appid): Seq[AccessKey]
        +update(accessKey): Unit
        +delete(id): Unit
    }
    
    class Channels {
        +insert(channel): Option[Int]
        +get(id): Option[Channel]
        +getByAppid(appid): Seq[Channel]
        +update(channel): Boolean
        +delete(id): Unit
    }
    
    class EngineInstances {
        +insert(i): String
        +get(id): Option[EngineInstance]
        +getAll(): Seq[EngineInstance]
        +getCompleted(engineId, engineVersion, engineVariant): Seq[EngineInstance]
        +getLatestCompleted(engineId, engineVersion, engineVariant): Option[EngineInstance]
        +update(i): Unit
        +delete(id): Unit
    }
    
    class EvaluationInstances {
        +insert(i): String
        +get(id): Option[EvaluationInstance]
        +getAll(): Seq[EvaluationInstance]
        +getCompleted(): Seq[EvaluationInstance]
        +update(i): Unit
        +delete(id): Unit
    }
```

The Elasticsearch implementations of these interfaces create separate indices for each type of metadata and provide methods for CRUD operations on those indices.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala:39-158]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala:38-154]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala:39-225]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala:39-177]()

## Event Data Structure

The Event is the core data structure used in the storage layer to capture user interactions. Events are collected through the Event Server API and stored in the Event Data Repository. The Event structure includes:

| Field | Type | Description |
|-------|------|-------------|
| eventId | String | Unique identifier for the event |
| event | String | Name of the event (e.g., "purchase", "view", etc.) |
| entityType | String | Type of the entity associated with the event |
| entityId | String | ID of the entity |
| targetEntityType | Option[String] | Type of the target entity, if any |
| targetEntityId | Option[String] | ID of the target entity, if any |
| properties | DataMap | Additional properties of the event |
| eventTime | DateTime | Time when the event occurred |
| tags | Seq[String] | Tags associated with the event |
| prId | Option[String] | Prediction ID, if this event was generated from a prediction |
| creationTime | DateTime | Time when the event was created in the system |

The Elasticsearch implementation indexes these fields to enable efficient querying and filtering of events.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:107-118]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala:88-100]()

## Event Storage Flow

The following diagram illustrates the flow of events through the storage layer:

```mermaid
sequenceDiagram
    participant Client
    participant EventServer
    participant ESLEvents
    participant Elasticsearch
    participant ESPEvents
    participant Spark
    
    Client->>EventServer: Send event
    EventServer->>ESLEvents: futureInsert(event, appId, channelId)
    ESLEvents->>Elasticsearch: PUT /{index}/{type}/{id}
    Elasticsearch-->>ESLEvents: Response
    ESLEvents-->>EventServer: eventId
    EventServer-->>Client: Success response
    
    note over ESPEvents,Spark: Batch training or query operation
    Spark->>ESPEvents: find(appId, channelId, ...)
    ESPEvents->>Elasticsearch: Query via Elasticsearch-Hadoop
    Elasticsearch-->>ESPEvents: Events as RDD
    ESPEvents-->>Spark: RDD[Event]
```

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:96-139]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:65-94]()

## Storage Backend Implementations

The storage layer is designed to support multiple backend implementations. The provided code primarily demonstrates the Elasticsearch implementation, but the architecture supports other backends such as JDBC (MySQL/PostgreSQL), HBase, and local file system.

### Elasticsearch Implementation

The Elasticsearch implementation uses the Elasticsearch REST client to interact with the Elasticsearch cluster. It creates indices for each type of data and maps the domain objects to JSON documents that can be stored in Elasticsearch. The implementation includes:

1. **Index Mapping**: Defines the structure of the indices in Elasticsearch
2. **Data Conversion**: Converts between domain objects and JSON documents
3. **Query Building**: Constructs queries to retrieve data from Elasticsearch
4. **Batch Operations**: Supports batch insertions and updates for efficiency

### Storage Client Configuration

The storage client configuration is encapsulated in the `StorageClientConfig` class. This configuration is used to initialize the storage clients and includes properties such as:

1. **Hosts**: The hostnames of the storage servers
2. **Ports**: The ports on which the storage servers are listening
3. **Schemes**: The protocols to use (e.g., http, https)
4. **Refresh Policy**: Whether to refresh indices immediately after writes

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:258-270]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()

## Sequence Generation

The storage layer includes a sequence generation mechanism for creating unique IDs for entities such as Apps, Channels, and Engine Instances. The sequence generator uses the storage backend to maintain sequence counters.

In the Elasticsearch implementation, the sequence generator is implemented in the `ESSequences` class, which uses Elasticsearch's document versioning to generate monotonically increasing sequence numbers.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala:37-73]()

## Integration with Spark

PredictionIO uses Apache Spark for distributed data processing and machine learning. The storage layer integrates with Spark through the `PEvents` interface, which provides methods for reading and writing event data in a distributed manner.

The Elasticsearch implementation of the `PEvents` interface uses Elasticsearch's Hadoop integration to efficiently transfer data between Elasticsearch and Spark. This allows for efficient distributed processing of large event datasets during model training and evaluation.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()

## Summary

The Storage Layer in Apache PredictionIO provides a flexible, pluggable architecture for storing and retrieving various types of data required by the system. It supports multiple storage backends and defines a consistent API for accessing and managing different data entities. The event storage is particularly important as it stores the primary input data for training machine learning models.

Key features of the Storage Layer include:
- Support for multiple storage backends
- Separate repositories for different types of data
- Interfaces for both direct and distributed access to data
- Integration with Apache Spark for distributed processing
- Flexible configuration of storage backends

By understanding the Storage Layer, developers can effectively configure and customize PredictionIO to meet their specific storage requirements and scale their machine learning applications.

---

# Page: Elasticsearch Storage

# Elasticsearch Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/pio_tests/engines/recommendation-engine/build.sbt](tests/pio_tests/engines/recommendation-engine/build.sbt)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page provides a comprehensive guide to using Elasticsearch as a storage backend in Apache PredictionIO. Elasticsearch can be used for both metadata storage (apps, engines, etc.) and event data storage (user interactions, etc.). For information about other storage options like HBase, see [Storage Layer](#6).

## Overview

Elasticsearch is a distributed search and analytics engine that PredictionIO can use as a storage backend. It offers several advantages including:

- Scalability through distributed architecture
- Full-text search capabilities
- RESTful API
- JSON-based document storage
- High performance for read-heavy workloads

Within PredictionIO, Elasticsearch can serve as a storage backend for:
- Metadata (apps, channels, engines, etc.)
- Event data (user interactions like views, clicks, purchases)

```mermaid
graph TD
    subgraph "PredictionIO Storage Layer"
        Meta["Metadata Repository"]
        Event["Event Data Repository"]
        Model["Model Data Repository"]
    end
    
    subgraph "Elasticsearch Implementation"
        ES["Elasticsearch Cluster"]
        ES_Meta["ES Metadata Storage"]
        ES_Event["ES Event Storage"]
    end
    
    Meta --> ES_Meta
    Event --> ES_Event
    
    ES_Meta --> ES
    ES_Event --> ES
    
    subgraph "Metadata Storage Classes"
        ESApps["ESApps"]
        ESChannels["ESChannels"]
        ESEngineInstances["ESEngineInstances"]
        ESEvaluationInstances["ESEvaluationInstances"]
        ESAccessKeys["ESAccessKeys"]
        ESSequences["ESSequences"]
    end
    
    subgraph "Event Storage Classes"
        ESLEvents["ESLEvents (Local API)"]
        ESPEvents["ESPEvents (Spark API)"]
    end
    
    ES_Meta --> ESApps
    ES_Meta --> ESChannels
    ES_Meta --> ESEngineInstances
    ES_Meta --> ESEvaluationInstances
    ES_Meta --> ESAccessKeys
    ES_Meta --> ESSequences
    
    ES_Event --> ESLEvents
    ES_Event --> ESPEvents
```

Sources: [storage/elasticsearch/build.sbt](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/]()

## Configuration

### Enabling Elasticsearch Storage

To use Elasticsearch as a storage backend in PredictionIO, configure the following settings in your `pio-env.sh` file:

```bash
# Enable Elasticsearch as the metadata storage source
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH

# Enable Elasticsearch as the event data storage source
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=ELASTICSEARCH

# Configure the Elasticsearch connection
PIO_STORAGE_SOURCES_ELASTICSEARCH_TYPE=elasticsearch
PIO_STORAGE_SOURCES_ELASTICSEARCH_HOSTS=localhost
PIO_STORAGE_SOURCES_ELASTICSEARCH_PORTS=9200
PIO_STORAGE_SOURCES_ELASTICSEARCH_SCHEMES=http
PIO_STORAGE_SOURCES_ELASTICSEARCH_HOME=$PIO_HOME/vendors/elasticsearch-6.8.1

# Optional: Basic HTTP authentication
# PIO_STORAGE_SOURCES_ELASTICSEARCH_USERNAME=username
# PIO_STORAGE_SOURCES_ELASTICSEARCH_PASSWORD=password
```

Sources: [conf/pio-env.sh.template:86-94]()

### Installing Elasticsearch

You can install Elasticsearch using the provided installation script:

```bash
$ ./bin/install.sh
```

Or manually:

```bash
$ mkdir PredictionIO/vendors
$ cd PredictionIO/vendors
$ wget https://download.elasticsearch.org/elasticsearch/elasticsearch/elasticsearch-6.8.1.tar.gz
$ tar zxf elasticsearch-6.8.1.tar.gz
$ echo 'network.host: 127.0.0.1' >> elasticsearch-6.8.1/config/elasticsearch.yml
```

Sources: [bin/install.sh:346-360](), [docs/manual/source/install/install-sourcecode.html.md.erb:157]()

### Elasticsearch Version Compatibility

PredictionIO is compatible with Elasticsearch 6.8.1 by default:

```scala
elasticsearchVersion in ThisBuild := sys.props.getOrElse("elasticsearch.version", "6.8.1")
```

You can override this when building from source:

```bash
$ ./make-distribution.sh -Delasticsearch.version=6.4.2
```

Sources: [build.sbt:67](), [docs/manual/source/install/install-sourcecode.html.md.erb:107]()

## Data Storage Structure

### Index Naming Conventions

PredictionIO uses specific naming conventions for Elasticsearch indices:

- Metadata indices: `metadataName_metadataKey`
  - Examples: `pio_meta_apps`, `pio_meta_channels`

- Event data indices: `eventdataName_appId_channelId` or `eventdataName_appId`
  - Examples: `pio_event_1` (for app ID 1), `pio_event_1_2` (for app ID 1, channel ID 2)

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:54](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:44]()

### Elasticsearch Mappings

PredictionIO defines specific mappings for different data types. For example, the event data mapping:

```json
{
  "mappings": {
    "properties": {
      "name": { "type": "keyword" },
      "eventId": { "type": "keyword" },
      "event": { "type": "keyword" },
      "entityType": { "type": "keyword" },
      "entityId": { "type": "keyword" },
      "targetEntityType": { "type": "keyword" },
      "targetEntityId": { "type": "keyword" },
      "properties": { "enabled": false },
      "eventTime": { "type": "date" },
      "tags": { "type": "keyword" },
      "prId": { "type": "keyword" },
      "creationTime": { "type": "date" }
    }
  }
}
```

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:56-69]()

## Event Storage

PredictionIO provides two APIs for working with events in Elasticsearch:

1. **Local Events API** (`ESLEvents`): For single-node operations
2. **Parallel Events API** (`ESPEvents`): For distributed operations using Spark

```mermaid
classDiagram
    class LEvents {
        <<Interface>>
        +init(appId, channelId)
        +remove(appId, channelId)
        +close()
        +futureInsert(event, appId, channelId)
        +futureInsertBatch(events, appId, channelId)
        +futureGet(eventId, appId, channelId)
        +futureDelete(eventId, appId, channelId)
        +futureFind(appId, channelId, startTime, untilTime, entityType, entityId, eventNames, targetEntityType, targetEntityId, limit, reversed)
    }
    
    class PEvents {
        <<Interface>>
        +find(appId, channelId, startTime, untilTime, entityType, entityId, eventNames, targetEntityType, targetEntityId)
        +write(events, appId, channelId)
        +delete(eventIds, appId, channelId)
    }
    
    class ESLEvents {
        -client: RestClient
        -config: StorageClientConfig
        -eventdataName: String
        +eventdataKey(appId, channelId)
        +init(appId, channelId)
        +remove(appId, channelId)
        +close()
        +futureInsert(event, appId, channelId)
        +futureInsertBatch(events, appId, channelId)
        +futureGet(eventId, appId, channelId)
        +futureDelete(eventId, appId, channelId)
        +futureFind(appId, channelId, startTime, untilTime, entityType, entityId, eventNames, targetEntityType, targetEntityId, limit, reversed)
    }
    
    class ESPEvents {
        -client: RestClient
        -config: StorageClientConfig
        -eventdataName: String
        +eventdataKey(appId, channelId)
        +getESNodes()
        +find(appId, channelId, startTime, untilTime, entityType, entityId, eventNames, targetEntityType, targetEntityId)
        +write(events, appId, channelId)
        +delete(eventIds, appId, channelId)
    }
    
    LEvents <|.. ESLEvents : Implements
    PEvents <|.. ESPEvents : Implements
```

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala]()

### Local Events API (ESLEvents)

The `ESLEvents` class provides synchronous and asynchronous methods for working with events:

- `init(appId, channelId)`: Creates an index for storing events
- `remove(appId, channelId)`: Removes an event index
- `futureInsert(event, appId, channelId)`: Inserts a single event asynchronously
- `futureInsertBatch(events, appId, channelId)`: Inserts multiple events in batch asynchronously
- `futureGet(eventId, appId, channelId)`: Retrieves a specific event asynchronously
- `futureDelete(eventId, appId, channelId)`: Deletes a specific event asynchronously
- `futureFind(...)`: Finds events matching specific criteria asynchronously

These methods use the Elasticsearch REST client to perform operations on the event index.

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()

### Parallel Events API (ESPEvents)

The `ESPEvents` class provides methods for working with events in a distributed environment using Spark:

- `find(appId, channelId, ...)`: Finds events matching specific criteria using Spark RDDs
- `write(events, appId, channelId)`: Writes event RDDs in parallel using Spark
- `delete(eventIds, appId, channelId)`: Deletes events in parallel using Spark

This implementation leverages Elasticsearch-Hadoop for efficient distributed processing.

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()

## Metadata Storage

PredictionIO uses Elasticsearch to store various types of metadata:

### Apps (ESApps)

The `ESApps` class stores application information with methods for:

- `insert(app)`: Creates a new application
- `get(id)`: Retrieves an application by ID
- `getByName(name)`: Finds an application by name
- `getAll()`: Lists all applications
- `update(app)`: Updates an application
- `delete(id)`: Removes an application

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()

### Channels (ESChannels)

The `ESChannels` class manages event channels within applications:

- `insert(channel)`: Creates a new channel
- `get(id)`: Retrieves a channel by ID
- `getByAppid(appid)`: Lists channels for an application
- `update(channel)`: Updates a channel
- `delete(id)`: Removes a channel

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala:38-154]()

### Engine Instances (ESEngineInstances)

The `ESEngineInstances` class stores engine instance metadata:

- `insert(i)`: Creates a new engine instance
- `get(id)`: Retrieves an engine instance
- `getAll()`: Lists all engine instances
- `getCompleted(engineId, engineVersion, engineVariant)`: Finds completed engine instances
- `getLatestCompleted(engineId, engineVersion, engineVariant)`: Gets the latest completed instance
- `update(i)`: Updates an engine instance
- `delete(id)`: Removes an engine instance

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala:39-225]()

### Evaluation Instances (ESEvaluationInstances)

The `ESEvaluationInstances` class manages evaluation instance metadata:

- `insert(i)`: Creates a new evaluation instance
- `get(id)`: Retrieves an evaluation instance
- `getAll()`: Lists all evaluation instances
- `getCompleted()`: Finds completed evaluation instances
- `update(i)`: Updates an evaluation instance
- `delete(id)`: Removes an evaluation instance

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala:39-177]()

### Access Keys (ESAccessKeys)

The `ESAccessKeys` class manages API access keys:

- `insert(accessKey)`: Creates a new access key
- `get(id)`: Retrieves an access key
- `getAll()`: Lists all access keys
- `getByAppid(appid)`: Finds access keys for an application
- `update(accessKey)`: Updates an access key
- `delete(id)`: Removes an access key

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala:39-158]()

### Sequences (ESSequences)

The `ESSequences` class generates sequence numbers for IDs:

- `genNext(name)`: Generates the next number in a named sequence

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala:37-73]()

## Utility Classes

PredictionIO provides several utility classes for Elasticsearch operations:

### ESUtils

The `ESUtils` class contains helper methods for Elasticsearch operations:

- `toEvent(value)`: Converts a JSON value to an Event object
- `getEvents(client, index, query, size)`: Retrieves events from Elasticsearch
- `getEventAll(client, index, query)`: Retrieves all events from Elasticsearch
- `createIndex(client, index, json)`: Creates an Elasticsearch index with a specified mapping
- `esType(client, index)`: Determines the Elasticsearch type for an index
- `formatUTCDateTime(dt)`: Formats a DateTime in UTC
- `parseUTCDateTime(str)`: Parses a UTC DateTime string
- `createEventQuery(...)`: Creates a query for finding events
- `getHttpHosts(config)`: Gets HTTP hosts from configuration
- `getEventDataRefresh(config)`: Gets event data refresh settings

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:38-271]()

### ESEventsUtil

The `ESEventsUtil` class provides utilities specifically for event data:

- `resultToEvent(id, result, appId)`: Converts an Elasticsearch result to an Event object
- `eventToPut(event, appId)`: Converts an Event object to an Elasticsearch document
- `getBase64UUID()`: Generates a Base64-encoded UUID for events

Sources: [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala:38-188]()

## Performance Considerations

When using Elasticsearch for storage in PredictionIO, consider these performance factors:

1. **Indexing Performance**: Batch operations (`futureInsertBatch`) are more efficient than individual inserts

2. **Query Performance**: Queries using indexed fields (like `eventId`, `entityType`, `entityId`) perform better

3. **Resource Allocation**: Elasticsearch requires adequate memory and disk space, especially for large datasets

4. **Refresh Settings**: The `EVENTDATA_REFRESH` configuration controls how quickly data becomes available for search

5. **Shard Configuration**: For large datasets, consider optimizing the number of shards and replicas

## Troubleshooting

### Common Issues

1. **Connection Refused**: Ensure Elasticsearch is running and configuration (hosts/ports) is correct

2. **Mapping Conflicts**: If you see mapping errors, you may need to delete and recreate the index

3. **Version Incompatibility**: Verify you're using a compatible Elasticsearch version (6.8.1 is recommended)

4. **Memory Issues**: Increase JVM heap size for Elasticsearch if you encounter out-of-memory errors

5. **Slow Queries**: Check for inefficient queries or consider adding appropriate index mappings

### Checking Elasticsearch Status

To verify your Elasticsearch installation:

```bash
curl -X GET "localhost:9200/_cluster/health?pretty"
```

This should return a JSON response with cluster status information.

## Conclusion

Elasticsearch provides a flexible, scalable storage backend for PredictionIO. It's particularly well-suited for:

- Applications requiring fast event querying
- Systems with moderate to large amounts of event data
- Deployments that need horizontal scalability
- Use cases benefiting from full-text search capabilities

For very large-scale deployments or when high write throughput is required, consider using [HBase Storage](#6.2) in combination with Elasticsearch.

Sources: [storage/elasticsearch/build.sbt](), [conf/pio-env.sh.template:86-94](), [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/]()

---

# Page: HBase Storage

# HBase Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/README.md](data/README.md)
- [data/build.sbt](data/build.sbt)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page describes the HBase storage backend for Apache PredictionIO, focusing on its configuration, usage, and integration with the platform's components. For information about other storage options, see [Elasticsearch Storage](#6.1) and [Other Storage Options](#6.3).

## Overview

HBase is an open-source, distributed, non-relational database that runs on top of Hadoop Distributed File System (HDFS). In PredictionIO, HBase serves as one of the primary storage options, particularly well-suited for storing event data due to its ability to handle high write throughput and large data volumes. 

The HBase storage implementation is defined in the `storage/hbase` module in the PredictionIO codebase.

Sources: [build.sbt:96-97]()

## Role in PredictionIO's Storage Architecture

Within PredictionIO's storage architecture, HBase is typically used for the Event Data Repository, which stores user interactions and behaviors collected through the Event Server. The system defines three main repositories, and HBase can be configured to serve different roles:

```mermaid
graph TD
    subgraph "PredictionIO Storage Layer"
        PIO["Storage Layer"] --> Repos["Storage Repositories"]
        Repos --> Meta["Metadata Repository"]
        Repos --> Event["Event Data Repository"]
        Repos --> Model["Model Data Repository"]
        
        Event -->|"Typically backed by"| HBase["HBase"]
        Meta -->|"Can be backed by"| ES["Elasticsearch"]
        Meta -->|"Or backed by"| JDBC["JDBC (PostgreSQL/MySQL)"]
        Model -->|"Can be backed by"| FS["Local File System"]
        Model -->|"Or backed by"| S3["S3 Storage"]
    end
    
    HBase -->|"Interfaces with"| HBaseCluster["HBase Cluster"]
    HBaseCluster -->|"Uses"| HDFS["HDFS"]
    HBaseCluster -->|"Coordination"| ZK["ZooKeeper"]
```

Sources: [build.sbt:92-112](), [conf/pio-env.sh.template:57-108]()

## Configuration

### Basic Setup

To use HBase as a storage backend in PredictionIO, you need to configure it in the `pio-env.sh` file. The following settings are required:

```
# Specify HBase for event data storage
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE

# Configure HBase connection
PIO_STORAGE_SOURCES_HBASE_TYPE=hbase
PIO_STORAGE_SOURCES_HBASE_HOME=/path/to/hbase
HBASE_CONF_DIR=/path/to/hbase/conf
```

Sources: [conf/pio-env.sh.template:63-64](), [conf/pio-env.sh.template:100-102]()

### Version Compatibility

PredictionIO is compatible with HBase 1.2.6 by default. This version is specified in the build configuration and used during installation unless otherwise specified.

Sources: [build.sbt:69](), [.travis.yml:55]()

### Installation and Setup

During PredictionIO installation, HBase can be set up automatically using the installation script. The script performs the following steps:

1. Downloads the HBase distribution
2. Creates a default configuration in `hbase-site.xml`
3. Sets up data directories
4. Configures HBase to use the local filesystem for storage by default

The default HBase configuration created during installation includes:

```xml
<configuration>
  <property>
    <name>hbase.rootdir</name>
    <value>file://${hbase_dir}/data</value>
  </property>
  <property>
    <name>hbase.zookeeper.property.dataDir</name>
    <value>${zookeeper_dir}</value>
  </property>
</configuration>
```

Sources: [bin/install.sh:411-442]()

## Data Flow Architecture

The following diagram illustrates how data flows through HBase storage in PredictionIO:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant EventServer as "Event Server"
    participant Storage as "Storage Layer"
    participant HBEvents as "HBEvents Implementation"
    participant HBase as "HBase Cluster"
    
    Client->>EventServer: Send Event
    EventServer->>Storage: Store Event
    Storage->>HBEvents: Insert Event
    HBEvents->>HBase: Put Operation
    HBase-->>HBEvents: Confirmation
    HBEvents-->>Storage: Success
    Storage-->>EventServer: Success
    EventServer-->>Client: Event Stored
    
    Note over Storage,HBEvents: Later, during engine training
    
    Storage->>HBEvents: Find Events (with filters)
    HBEvents->>HBase: Scan Operation
    HBase-->>HBEvents: Event Data
    HBEvents-->>Storage: Processed Results
```

In this flow:
1. Client applications send events to the Event Server
2. The Event Server stores events through the Storage Layer
3. The Storage Layer uses the HBase implementation to store events in HBase
4. During engine training, the Storage Layer retrieves events from HBase
5. The events are processed and used for model training

Sources: [data/README.md:18-30]()

## Integration with PredictionIO Components

HBase integrates with various PredictionIO components as follows:

```mermaid
graph TD
    subgraph "PredictionIO Components"
        EventServer["Event Server"] -->|"Store events"| Storage["Storage Layer"]
        EngineServer["Engine Server"] -->|"Read events"| Storage
        CLI["Command Line Interface"] -->|"Manage"| Storage
    end
    
    Storage -->|"HBEvents implementation"| HBase["HBase Cluster"]
    
    subgraph "DASE Engine Structure"
        DataSource["Data Source"] -->|"Fetch events"| Storage
        Preparator["Preparator"]
        Algorithm["Algorithm"]
        Serving["Serving"]
        
        DataSource --> Preparator --> Algorithm --> Serving
    end
```

Sources: [bin/install.sh:401-407]()

## Performance Considerations

When using HBase with PredictionIO, consider the following performance factors:

### Table Structure and Row Keys

HBase performance is heavily influenced by how data is distributed across the cluster, which is determined by row key design. For PredictionIO event data:

1. **Row Key Design**: Design row keys to distribute data evenly across regions
2. **Pre-splitting**: Consider pre-splitting tables for large applications
3. **Time-Series Data**: For time-based event data, avoid creating hotspots with sequential timestamps

### Memory Configuration

HBase memory settings significantly impact performance:

| Parameter | Description | Recommendation |
|-----------|-------------|----------------|
| hbase.regionserver.handler.count | Number of RPC handlers | Increase for high throughput workloads |
| hbase.hregion.max.filesize | Maximum region size | Adjust based on data volume |
| hbase.hregion.memstore.flush.size | Memstore flush size | Adjust based on memory availability |
| hbase.client.write.buffer | Client write buffer size | Increase for bulk writes |

## Best Practices

### Operation and Maintenance

1. **Regular Backups**: Implement regular backups of your HBase data
2. **Monitoring**: Set up monitoring for HBase metrics
3. **Compaction**: Regularly perform major compactions to optimize storage
4. **Scaling**: Scale your HBase cluster based on data volume and query patterns

### Configuration for High Availability

For production deployments, configure HBase for high availability:

1. Use at least three ZooKeeper instances for quorum
2. Configure multiple HBase RegionServers
3. Set up HBase master high availability

Sources: [bin/install.sh:411-442]()

## Switching Storage Backends

To switch from another storage backend to HBase (or vice versa), modify the following settings in `pio-env.sh`:

```
# Change from PGSQL to HBASE for event data
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE

# Enable HBase configuration
PIO_STORAGE_SOURCES_HBASE_TYPE=hbase
PIO_STORAGE_SOURCES_HBASE_HOME=/path/to/hbase
HBASE_CONF_DIR=/path/to/hbase/conf
```

After changing the storage backend, you'll need to import any existing data to the new backend.

Sources: [conf/pio-env.sh.template:57-108](), [bin/install.sh:401-407]()

## Troubleshooting

Common issues when using HBase with PredictionIO include:

1. **Connection Issues**: Ensure HBase is running and ZooKeeper is accessible
2. **Version Compatibility**: Verify HBase version compatibility with PredictionIO
3. **Memory Errors**: Check JVM heap settings for HBase Region Servers
4. **Data Access Errors**: Verify permissions on HBase data directories

If you experience performance issues, review the row key design and consider monitoring HBase region distribution.

Sources: [.travis.yml:52-55](), [bin/install.sh:411-442]()

## Conclusion

HBase provides a scalable and reliable storage backend for PredictionIO event data, particularly for applications with high event volumes. By following the configuration guidelines and best practices outlined in this page, you can effectively leverage HBase in your PredictionIO deployment.

Sources: [build.sbt:96-97](), [conf/pio-env.sh.template:100-102]()

---

# Page: Other Storage Options

# Other Storage Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/algorithm/index.html.md](docs/manual/source/algorithm/index.html.md)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/install/sdk.html.md](docs/manual/source/install/sdk.html.md)
- [docs/manual/source/partials/nav/_main.html.slim](docs/manual/source/partials/nav/_main.html.slim)
- [docs/manual/source/partials/shared/install/_dependent_services.html.erb](docs/manual/source/partials/shared/install/_dependent_services.html.erb)
- [docs/manual/source/partials/shared/install/_hbase.html.erb](docs/manual/source/partials/shared/install/_hbase.html.erb)
- [docs/manual/source/resources/upgrade.html.md](docs/manual/source/resources/upgrade.html.md)
- [docs/manual/source/start/download.html.md](docs/manual/source/start/download.html.md)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page documents the alternative storage options available in Apache PredictionIO beyond the primary storage backends (Elasticsearch and HBase). It covers JDBC (PostgreSQL/MySQL), HDFS, Local File System, and Amazon S3 storage implementations, their configuration, and use cases.

For information about Elasticsearch storage, see [Elasticsearch Storage](#6.1). For HBase storage, see [HBase Storage](#6.2).

## Storage Architecture Overview

PredictionIO implements a flexible storage architecture that divides data into three repository types, each of which can use different storage backends:

```mermaid
graph TD
    subgraph "PredictionIO Storage Architecture"
        PIO["PredictionIO Core"] --> StorageFactory["Storage.getMetaDataXXX()\nStorage.getModelDataXXX()"]
        StorageFactory --> MetadataRepo["Metadata Repository"]
        StorageFactory --> EventDataRepo["Event Data Repository"] 
        StorageFactory --> ModelDataRepo["Model Data Repository"]
        
        MetadataRepo --> JDBC["JDBC (PostgreSQL/MySQL)"]
        MetadataRepo --> ES["Elasticsearch"]
        
        EventDataRepo --> JDBC
        EventDataRepo --> ES
        EventDataRepo --> HBase["HBase"]
        
        ModelDataRepo --> JDBC
        ModelDataRepo --> LocalFS["LocalFSModels"]
        ModelDataRepo --> HDFS["HDFSModels"]
        ModelDataRepo --> S3["S3Models"]
        
        Config["pio-env.sh Configuration"] --> StorageFactory
    end
```

Sources: [build.sbt:92-113](), [conf/pio-env.sh.template:45-107]()

Each repository type serves a specific purpose:

| Repository Type | Purpose | Available Backends |
|----------------|---------|-------------------|
| Metadata Repository | Stores app configurations, engine instances, and system metadata | JDBC (PostgreSQL/MySQL), Elasticsearch |
| Event Data Repository | Stores user interaction events for training | JDBC (PostgreSQL/MySQL), Elasticsearch, HBase |
| Model Data Repository | Stores trained machine learning models | JDBC (PostgreSQL/MySQL), Local File System, HDFS, S3 |

All storage options are configured through the `pio-env.sh` configuration file. The default template is located at `conf/pio-env.sh.template` in the PredictionIO installation directory.

## JDBC Storage (PostgreSQL/MySQL)

JDBC storage allows PredictionIO to use relational databases for storing metadata, events, and models. This implementation supports both PostgreSQL and MySQL.

### Implementation Details

```mermaid
graph TD
    subgraph "JDBC Storage Implementation"
        JDBCA["JDBCApps"] --> JDBCU["JDBCUtils"]
        JDBCA["JDBCAccessKeys"] --> JDBCU
        JDBCE["JDBCEvents"] --> JDBCU
        JDBCL["JDBCLEvents"] --> JDBCU
        JDBCM["JDBCModels"] --> JDBCU
        
        JDBCU --> DB[("PostgreSQL/MySQL\nDatabase")]
    end
```

The JDBC implementation is located in the `storage/jdbc` module. Key classes include:
- `JDBCUtils` - Common utilities for database operations
- `JDBCApps`, `JDBCAccessKeys` - Metadata storage implementations
- `JDBCEvents`, `JDBCLEvents` - Event storage implementations
- `JDBCModels` - Model storage implementation

Sources: [build.sbt:103-105](), [data/build.sbt:26-33]()

### Configuration

To use PostgreSQL for all data storage, configure `pio-env.sh` as follows:

```
# Storage Repositories
PIO_STORAGE_REPOSITORIES_METADATA_NAME=pio_meta
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_EVENTDATA_NAME=pio_event
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL

PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL

# PostgreSQL Settings
PIO_STORAGE_SOURCES_PGSQL_TYPE=jdbc
PIO_STORAGE_SOURCES_PGSQL_URL=jdbc:postgresql://localhost/pio
PIO_STORAGE_SOURCES_PGSQL_USERNAME=pio
PIO_STORAGE_SOURCES_PGSQL_PASSWORD=pio
```

For MySQL:

```
# Storage Repositories
PIO_STORAGE_REPOSITORIES_METADATA_NAME=pio_meta
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=MYSQL

PIO_STORAGE_REPOSITORIES_EVENTDATA_NAME=pio_event
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=MYSQL

PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=MYSQL

# MySQL Settings
PIO_STORAGE_SOURCES_MYSQL_TYPE=jdbc
PIO_STORAGE_SOURCES_MYSQL_URL=jdbc:mysql://localhost/pio
PIO_STORAGE_SOURCES_MYSQL_USERNAME=pio
PIO_STORAGE_SOURCES_MYSQL_PASSWORD=pio
```

You must place the appropriate JDBC driver in the `lib` directory:
- For PostgreSQL: `postgresql-42.0.0.jar`
- For MySQL: `mysql-connector-java-5.1.41.jar`

Sources: [conf/pio-env.sh.template:70-84](), [bin/install.sh:340-344](), [bin/install.sh:394-395]()

### Use Cases and Considerations

**Best for:**
- Smaller deployments
- Environments already using PostgreSQL or MySQL
- Scenarios where SQL querying capabilities are important

**Considerations:**
- Performance may degrade with large volumes of event data
- Less horizontally scalable than distributed options like HBase
- Good for metadata, but may not be optimal for high-volume event storage

## HDFS Storage

HDFS (Hadoop Distributed File System) storage allows model data to be stored on a Hadoop cluster.

### Implementation Details

```mermaid
graph TD
    subgraph "HDFS Storage Implementation"
        HDFSModels["HDFSModels"] --> HadoopConf["Hadoop Configuration\nHADOOP_CONF_DIR"]
        HDFSModels --> HDFS[("Hadoop Distributed\nFile System")]
    end
```

The HDFS implementation is in the `storage/hdfs` module and is primarily used for model storage, not for metadata or event data.

Sources: [build.sbt:99-101]()

### Configuration

To use HDFS for model storage:

```
# Storage Repositories
PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=HDFS

# HDFS Settings are picked up from HADOOP_CONF_DIR environment variable
```

You must set the `HADOOP_CONF_DIR` environment variable to point to your Hadoop configuration:

```
export HADOOP_CONF_DIR=/path/to/hadoop/conf
```

Sources: [conf/pio-env.sh.template:36-38](), [.travis.yml:94-95]()

### Use Cases and Considerations

**Best for:**
- Organizations already running Hadoop clusters
- Large-scale model storage with fault tolerance requirements
- Integration with existing Hadoop-based workflows

**Considerations:**
- Requires a functioning Hadoop cluster
- More complex setup than local storage
- Only used for model storage, not for metadata or events

## Local File System Storage

Local File System storage uses the server's local file system for storing model data.

### Implementation Details

```mermaid
graph TD
    subgraph "LocalFS Storage Implementation"
        LocalFSModels["LocalFSModels"] --> BaseDirConfig["PIO_FS_BASEDIR Configuration"]
        LocalFSModels --> LocalFS[("Server's Local\nFile System")]
    end
```

The Local File System implementation is in the `storage/localfs` module and is used for model storage in development or small deployments.

Sources: [build.sbt:107-109]()

### Configuration

To use the local file system for model storage:

```
# Storage Repositories
PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=LOCALFS

# Local File System Settings
PIO_STORAGE_SOURCES_LOCALFS_TYPE=localfs
PIO_STORAGE_SOURCES_LOCALFS_PATH=$PIO_FS_BASEDIR/models
```

By default, `PIO_FS_BASEDIR` is set to `$HOME/.pio_store` in `pio-env.sh`.

Sources: [conf/pio-env.sh.template:45-47](), [conf/pio-env.sh.template:96-98]()

### Use Cases and Considerations

**Best for:**
- Development and testing environments
- Small-scale deployments
- Scenarios where simplicity is preferred over scalability

**Considerations:**
- No built-in redundancy or fault tolerance
- Limited by disk space on a single machine
- Simplest configuration, no additional dependencies

## S3 Storage

Amazon S3 storage allows model data to be stored in Amazon's Simple Storage Service.

### Implementation Details

```mermaid
graph TD
    subgraph "S3 Storage Implementation"
        S3Models["S3Models"] --> S3Client["AWS S3 Client"]
        S3Client --> S3Bucket["S3 Bucket\nPIO_STORAGE_SOURCES_S3_BUCKET_NAME"]
    end
```

The S3 storage implementation is in the `storage/s3` module and is primarily used for model storage in AWS deployments.

Sources: [build.sbt:111-113]()

### Configuration

To use S3 for model storage:

```
# Storage Repositories
PIO_STORAGE_REPOSITORIES_MODELDATA_NAME=pio_model
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=S3

# S3 Settings
PIO_STORAGE_SOURCES_S3_TYPE=s3
PIO_STORAGE_SOURCES_S3_BUCKET_NAME=pio_bucket
PIO_STORAGE_SOURCES_S3_BASE_PATH=pio_model
```

AWS credentials should be configured in your environment using standard AWS credential methods (environment variables, credential files, instance profiles, etc.).

Sources: [conf/pio-env.sh.template:104-107](), [.travis.yml:51-52]()

### Use Cases and Considerations

**Best for:**
- AWS-based deployments
- Scenarios requiring high durability and availability
- Cloud-native applications

**Considerations:**
- Requires AWS credentials and permissions
- Costs based on storage and API usage
- Network latency may impact performance

## Hybrid Storage Configurations

A key advantage of PredictionIO's storage architecture is the ability to mix different backends for different types of data. Below are some common hybrid configurations:

### Elasticsearch + PostgreSQL

```
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=PGSQL
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=PGSQL
```

### Elasticsearch + HBase + LocalFS

```
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=LOCALFS
```

This configuration is common for development environments with distributed event storage.

### Elasticsearch + HBase + S3

```
PIO_STORAGE_REPOSITORIES_METADATA_SOURCE=ELASTICSEARCH
PIO_STORAGE_REPOSITORIES_EVENTDATA_SOURCE=HBASE
PIO_STORAGE_REPOSITORIES_MODELDATA_SOURCE=S3
```

This configuration is well-suited for AWS deployments with high scalability requirements.

Sources: [bin/install.sh:372-376](), [bin/install.sh:401-407](), [.travis.yml:47-56]()

## Storage Backend Testing

PredictionIO's CI system regularly tests various storage backend combinations to ensure compatibility:

```
METADATA_REP=PGSQL EVENTDATA_REP=PGSQL MODELDATA_REP=PGSQL
METADATA_REP=ELASTICSEARCH EVENTDATA_REP=ELASTICSEARCH MODELDATA_REP=S3
METADATA_REP=ELASTICSEARCH EVENTDATA_REP=HBASE MODELDATA_REP=LOCALFS
METADATA_REP=PGSQL EVENTDATA_REP=PGSQL MODELDATA_REP=HDFS
```

This ensures that all storage backends are maintained and function properly across PredictionIO versions.

Sources: [.travis.yml:47-76]()

## Storage Verification

PredictionIO includes a storage verification mechanism to check if all configured storage backends are functioning properly. This is used by the `pio status` command to validate your storage configuration.

```mermaid
graph TD
    subgraph "Storage Verification Process"
        Status["pio status command"] --> Management["Management.status()"]
        Management --> Storage["Storage.verifyAllDataObjects()"]
        Storage --> MetadataVerify["Verify Metadata Storage"]
        Storage --> EventDataVerify["Verify Event Data Storage"]
        Storage --> ModelDataVerify["Verify Model Data Storage"]
    end
```

If any storage backend is misconfigured or inaccessible, the verification will fail and provide diagnostic information.

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:155-177]()

## Summary

PredictionIO offers flexible storage options to fit different deployment scenarios and infrastructure requirements. By selecting the appropriate storage backend for each repository type, you can optimize for performance, scalability, and integration with your existing systems.

When choosing storage backends, consider:
- Data volume and access patterns
- Existing infrastructure and expertise
- Scalability and high availability requirements
- Development vs. production environment needs
- Cost and maintenance considerations

For more details on the primary storage options, see [Elasticsearch Storage](#6.1) and [HBase Storage](#6.2).

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



This document provides a comprehensive guide to Apache PredictionIO's command-line interface (CLI), which is the primary method for interacting with the system. The CLI enables users to manage applications, data, build and deploy engines, and perform various other tasks within the PredictionIO ecosystem.

## Overview of the CLI

The PredictionIO CLI offers a set of commands organized by functionality. All commands follow the format:

```
pio <command> [options] <args>...
```

You can run `pio help` to display a summary of all available commands, or `pio help <command>` to get detailed information about a specific command.

## Command Categories

The PredictionIO CLI commands can be organized into three main categories:

```mermaid
graph TD
    CLI["PredictionIO CLI"]
    CLI --> General["General Commands"]
    CLI --> EventServer["Event Server Commands"]
    CLI --> Engine["Engine Commands"]
    
    General --> G1["pio help"]
    General --> G2["pio version"]
    General --> G3["pio status"]
    
    EventServer --> E1["pio eventserver"]
    EventServer --> E2["pio app"]
    EventServer --> E3["pio accesskey"]
    
    Engine --> EN1["pio build"]
    Engine --> EN2["pio train"]
    Engine --> EN3["pio deploy"]
    Engine --> EN4["pio batchpredict"]
    Engine --> EN5["pio eval"]
```

Sources:
- [docs/manual/source/cli/index.html.md:33-65]()

## General Commands

These commands provide general information and system status:

| Command | Description |
|---------|-------------|
| `pio help` | Display usage summary. Use `pio help <command>` for command-specific help. |
| `pio version` | Display the installed PredictionIO version. |
| `pio status` | Show installation path and status of PredictionIO and its dependencies. |

### Examples

```bash
# Check the PredictionIO version
pio version

# Get detailed help for the deploy command
pio help deploy

# Check status of all services
pio status
```

Sources:
- [docs/manual/source/cli/index.html.md:35-41]()

## Event Server Commands

These commands manage the Event Server and application data:

```mermaid
flowchart TD
    subgraph "Event Server Commands"
        eventserver["pio eventserver"]
        app["pio app"]
        accesskey["pio accesskey"]
    end
    
    eventserver --> StartES["Start Event Server"]
    
    app --> NewApp["new: Create app"]
    app --> ListApp["list: List apps"]
    app --> DeleteApp["delete: Delete app"]
    app --> DataDeleteApp["data-delete: Delete app data"]
    
    accesskey --> NewKey["new: Create access key"]
    accesskey --> ListKey["list: List access keys"]
    accesskey --> DeleteKey["delete: Delete access key"]
```

Sources:
- [docs/manual/source/cli/index.html.md:44-59]()
- [docs/manual/source/datacollection/eventapi.html.md:32-97]()

### `pio eventserver`

Launches the Event Server which collects data from applications.

```bash
pio eventserver [--ip <value>] [--port <value>]
```

Options:
- `--ip <value>`: IP to bind to (default: 0.0.0.0)
- `--port <value>`: Port to bind to (default: 7070)

Example:
```bash
# Start the event server on default port (7070)
pio eventserver

# Start the event server on localhost only
pio eventserver --ip 127.0.0.1
```

Sources:
- [docs/manual/source/datacollection/eventapi.html.md:52-58]()

### `pio app`

Manages applications in the Event Server.

```bash
pio app <subcommand> [options]
```

Subcommands:
- `new <name>`: Create a new application
- `list`: List all applications
- `delete <name>`: Delete an application and its data
- `data-delete <name>`: Delete all data associated with an application

Example:
```bash
# Create a new application
pio app new MyRecommendationApp

# Delete all data for an application
pio app data-delete MyRecommendationApp
```

Sources:
- [docs/manual/source/datacollection/eventapi.html.md:79-97]()
- [docs/manual/source/cli/index.html.md:46-51]()

### `pio accesskey`

Manages access keys for applications, which are required to send data to the Event Server.

```bash
pio accesskey <subcommand> [options]
```

Subcommands:
- `new <app_name>`: Create a new access key for an application
- `list`: List all access keys
- `delete <access_key>`: Delete an access key

Sources:
- [docs/manual/source/cli/index.html.md:58]()

## Engine Commands

These commands build, train, deploy, and evaluate engines:

```mermaid
flowchart LR
    subgraph "Engine Development Workflow"
        Build["pio build"]
        Train["pio train"]
        Deploy["pio deploy"]
        Eval["pio eval"]
        BatchPredict["pio batchpredict"]
    end
    
    Build --> Train
    Train --> Deploy
    Train --> Eval
    Train --> BatchPredict
    Eval --> Train
    
    Build -.- BuildDesc["Compile engine code"]
    Train -.- TrainDesc["Create a model using data"]
    Deploy -.- DeployDesc["Serve model as web service"]
    Eval -.- EvalDesc["Evaluate model performance"]
    BatchPredict -.- BPDesc["Run predictions in batch"]
```

Sources:
- [docs/manual/source/cli/index.html.md:61-73]()
- [docs/manual/source/deploy/index.html.md:28-40]()
- [docs/manual/source/batchpredict/index.html.md:21-139]()

### `pio build`

Builds the engine at the current directory. This command compiles the engine code and prepares it for training.

```bash
pio build [--verbose] [--debug]
```

Options:
- `--verbose`: Display more detailed information
- `--debug`: Display debug information

Example:
```bash
# Build the engine in the current directory
pio build

# Build with detailed output
pio build --verbose
```

Sources:
- [docs/manual/source/cli/index.html.md:66]()

### `pio train`

Trains a model using an engine. This command processes the data and creates a predictive model.

```bash
pio train [options]
```

Options:
- `--verbose`: Display more detailed information
- `--debug`: Display debug information
- `--stop-after-read`: Stop after data is read
- `--stop-after-prepare`: Stop after data preparation
- `--skip-sanity-check`: Skip data sanity check

Example:
```bash
# Train the engine
pio train

# Train with data validation only (no actual training)
pio train --stop-after-read
```

Sources:
- [docs/manual/source/cli/index.html.md:68]()
- [docs/manual/source/customize/troubleshooting.html.md:25-129]()

### `pio deploy`

Deploys an engine as a web service, making it available to serve real-time prediction queries.

```bash
pio deploy [--ip <value>] [--port <value>] [--engine-instance-id <value>]
```

Options:
- `--ip <value>`: IP to bind to (default: localhost)
- `--port <value>`: Port to bind to (default: 8000)
- `--engine-instance-id <value>`: Specific engine instance to deploy (defaults to latest)

Example:
```bash
# Deploy the engine on default port (8000)
pio deploy

# Deploy on a specific port and IP
pio deploy --port 8123 --ip 1.2.3.4
```

Sources:
- [docs/manual/source/cli/index.html.md:70]()
- [docs/manual/source/deploy/index.html.md:62-75]()

### `pio batchpredict`

Processes bulk predictions using a trained engine. This is useful for generating predictions in batch rather than one at a time via the API.

```bash
pio batchpredict [--input <path>] [--output <path>] [--query-partitions <value>] [--engine-instance-id <value>]
```

Options:
- `--input <path>`: Path to input file with queries (default: `batchpredict-input.json`)
- `--output <path>`: Path for output results (default: `batchpredict-output.json`)
- `--query-partitions <value>`: Number of partitions for query processing
- `--engine-instance-id <value>`: Specific engine instance to use (defaults to latest)

Example:
```bash
# Run batch prediction with default files
pio batchpredict

# Specify custom input and output files
pio batchpredict --input my-queries.json --output my-results.json
```

Sources:
- [docs/manual/source/cli/index.html.md:72]()
- [docs/manual/source/batchpredict/index.html.md:48-85]()

## Typical Workflow

The following diagram illustrates a typical workflow using the PredictionIO CLI:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as PredictionIO CLI
    participant ES as Event Server
    participant Engine as Engine
    
    Dev->>CLI: pio app new MyApp
    CLI->>ES: Create application
    ES-->>CLI: Return App ID and Access Key
    
    Dev->>CLI: pio eventserver
    CLI->>ES: Start Event Server
    
    Note over Dev, ES: Collect data through Event API
    
    Dev->>CLI: pio build
    CLI->>Engine: Compile engine code
    
    Dev->>CLI: pio train
    CLI->>Engine: Train model
    Engine->>ES: Read data from Event Store
    
    Dev->>CLI: pio deploy
    CLI->>Engine: Deploy as web service
    
    Note over Dev, Engine: Engine now serving predictions
```

Sources:
- [docs/manual/source/deploy/index.html.md:28-40]()
- [docs/manual/source/datacollection/eventapi.html.md:32-97]()

## Additional Utility: pio-shell

Beyond the standard `pio` commands, PredictionIO provides `pio-shell`, which gives you interactive access to the PredictionIO API and Spark context for debugging and testing.

```bash
pio-shell [--with-spark]
```

Options:
- `--with-spark`: Initialize a Spark context (available as variable `sc`)

Example usage:
```bash
# Start pio-shell with Spark context
pio-shell --with-spark

# Example command within the shell to access event data
scala> import org.apache.predictionio.data.store.PEventStore
scala> val eventsRDD = PEventStore.find(appName="MyApp")(sc)
scala> val count = eventsRDD.count()
```

Sources:
- [docs/manual/source/customize/troubleshooting.html.md:134-161]()

## Resource Integration

The PredictionIO CLI integrates with various components of the system as shown:

```mermaid
graph TD
    subgraph "PredictionIO Components"
        EventServer["Event Server"]
        EventStore["Event Store (HBase)"]
        ModelStore["Model Storage"]
        EngineServer["Engine Server"]
    end
    
    subgraph "CLI Commands"
        eventserver["pio eventserver"]
        app["pio app"]
        accesskey["pio accesskey"]
        build["pio build"]
        train["pio train"]
        deploy["pio deploy"]
        batchpredict["pio batchpredict"]
    end
    
    eventserver --> EventServer
    app --> EventServer
    accesskey --> EventServer
    
    EventServer --> EventStore
    
    build --> EngineComponents["Engine Components"]
    train --> EngineComponents
    train --> EventStore
    train --> ModelStore
    
    deploy --> EngineServer
    deploy --> ModelStore
    
    batchpredict --> ModelStore
    
    EngineServer --> PredictionAPI["Prediction API (port 8000)"]
    EventServer --> EventAPI["Event API (port 7070)"]
```

Sources:
- [docs/manual/source/index.html.md:41-57]()
- [docs/manual/source/datacollection/eventapi.html.md:21-31]()
- [docs/manual/source/deploy/index.html.md:28-40]()

## Conclusion

The PredictionIO CLI provides a comprehensive set of tools for managing the entire lifecycle of a machine learning application, from data collection to model deployment. By mastering these commands, you can efficiently develop, test, and deploy predictive engines for your applications.

For more detailed information about specific aspects of PredictionIO:
- For Event Server operation, see [Event Collection Overview](#3.1)
- For engine deployment details, see [Deploying an Engine](#3.3)
- For app integration, see [App Integration Overview](#3)

---

# Page: App and Data Management Commands

# App and Data Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



This section documents the commands provided by Apache PredictionIO for managing applications and their event data. These commands allow you to create and manage apps in the Event Server, control access through keys, import data in batch, and delete app data when necessary. For information about engine-related commands like building, training, and deploying, see [Engine Commands](#7.2).

## Event Server and App Lifecycle

Apache PredictionIO organizes data within logical containers called "apps". Each app has a unique identifier and at least one access key that authenticates requests to the Event Server API. The following diagram illustrates the typical app lifecycle and management commands:

```mermaid
flowchart TD
    START["Start Event Server<br>pio eventserver"] --> CREATE["Create App<br>pio app new &lt;name&gt;"]
    CREATE --> COLLECT["Collect Events<br>via REST API/SDKs<br>using Access Key"]
    
    subgraph "Data Management Operations"
        COLLECT --> IMPORT["Import Batch Data<br>pio import --appid &lt;id&gt; --input &lt;file&gt;"]
        COLLECT --> DELETE_DATA["Delete App Data<br>pio app data-delete &lt;name&gt;"]
        COLLECT --> DELETE_APP["Delete App<br>pio app delete &lt;name&gt;"]
    end
```

Sources: [docs/manual/source/cli/index.html.md:44-58](), [docs/manual/source/datacollection/eventapi.html.md:79-97]()

## Command Reference

### Event Server Commands

The Event Server is responsible for collecting and storing event data.

```
pio eventserver
```

Options:
- `--ip <value>`: IP address to bind to (default: 0.0.0.0)
- `--port <value>`: Port to bind to (default: 7070)

Example:
```
pio eventserver --ip 127.0.0.1
```

This binds the Event Server to localhost only, which is useful for development or to improve security by not exposing it to external traffic.

Sources: [docs/manual/source/datacollection/eventapi.html.md:40-58](), [docs/manual/source/cli/index.html.md:53-56]()

### App Management Commands

#### Creating a New App

```
pio app new <app_name>
```

This command creates a new application with the specified name and generates an App ID and Access Key.

Example output:
```
[INFO] [App$] Created new app:
[INFO] [App$]         Name: MyTestApp
[INFO] [App$]           ID: 6
[INFO] [App$]   Access Key: WPgcXKd42FPQpZHVbVeMyqF4CQJUnXQmIMTHhX3ZUrSzvy1KXJjdFUrslifa9rnB
```

#### Deleting App Data

To delete all event data associated with an app while keeping the app itself:

```
pio app data-delete <app_name>
```

#### Deleting an App

To delete an app and all its associated data permanently:

```
pio app delete <app_name>
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:79-97](), [docs/manual/source/cli/index.html.md:47-50]()

### Access Key Management

The `accesskey` command manages app access keys:

```
pio accesskey
```

The access keys are used to authenticate requests to the Event API. Each app can have multiple access keys.

Sources: [docs/manual/source/cli/index.html.md:58](), [docs/manual/source/datacollection/eventapi.html.md:89-97]()

### Batch Data Import

For importing large volumes of data, PredictionIO provides a batch import command:

```
pio import --appid <app_id> --input <file_path>
```

Parameters:
- `--appid`: The ID of the app to import data into
- `--input`: Path to the input file containing event data

The input file should contain JSON objects, one per line, each representing an event:

```json
{"event":"buy","entityType":"user","entityId":"3","targetEntityType":"item","targetEntityId":"0","eventTime":"2014-11-21T01:04:14.716Z"}
{"event":"buy","entityType":"user","entityId":"3","targetEntityType":"item","targetEntityId":"1","eventTime":"2014-11-21T01:04:14.722Z"}
```

Sources: [docs/manual/source/datacollection/batchimport.html.md:139-147]()

## System Architecture

The following diagram illustrates how the app and data management commands interact with the PredictionIO system components:

```mermaid
graph TD
    subgraph "PredictionIO Command Line Interface"
        CLI_EVENTSERVER["pio eventserver"]
        CLI_APP["pio app"]
        CLI_ACCESSKEY["pio accesskey"]
        CLI_IMPORT["pio import"]
    end
    
    subgraph "Event Server"
        APP_MANAGER["App Manager"]
        EVENT_API["Event API"]
        EVENT_STORE["Event Store"]
    end
    
    CLI_EVENTSERVER --> EVENT_API
    CLI_APP --> APP_MANAGER
    CLI_ACCESSKEY --> APP_MANAGER
    CLI_IMPORT --> EVENT_STORE
    
    APP_MANAGER --> EVENT_API
    EVENT_API --> EVENT_STORE
    
    CLIENT["Client Application"] -- "sends events via<br>REST API/SDKs" --> EVENT_API
    
    EVENT_STORE -- "provides training data" --> ENGINE["PredictionIO Engine"]
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:22-30](), [docs/manual/source/datacollection/index.html.md:22-26]()

## Data Flow Between Components

This sequence diagram shows the data flow when using the app and data management commands:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "PIO CLI"
    participant ES as "Event Server"
    participant DB as "Storage Backend"
    
    User->>CLI: pio eventserver
    CLI->>ES: Start Event Server
    
    User->>CLI: pio app new MyApp
    CLI->>DB: Create app record
    DB-->>CLI: Return App ID and Access Key
    CLI-->>User: Display App ID and Access Key
    
    User->>ES: Send events with Access Key
    ES->>DB: Store events
    
    User->>CLI: pio import --appid <id> --input <file>
    CLI->>DB: Import events in batch
    
    User->>CLI: pio app data-delete MyApp
    CLI->>DB: Delete events for app
    
    User->>CLI: pio app delete MyApp
    CLI->>DB: Delete app record and all events
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:22-30](), [docs/manual/source/cli/index.html.md:44-58]()

## Command Hierarchy

This diagram shows the hierarchy of app and data management commands:

```mermaid
graph TD
    PIO["pio"] --> EVENTSERVER["eventserver"]
    PIO --> APP["app"]
    PIO --> ACCESSKEY["accesskey"]
    PIO --> IMPORT["import"]
    
    APP --> APP_NEW["new &lt;app_name&gt;"]
    APP --> APP_DATA_DELETE["data-delete &lt;app_name&gt;"]
    APP --> APP_DELETE["delete &lt;app_name&gt;"]
    
    EVENTSERVER --> ES_IP["--ip &lt;value&gt;"]
    EVENTSERVER --> ES_PORT["--port &lt;value&gt;"]
    
    IMPORT --> IMPORT_APPID["--appid &lt;app_id&gt;"]
    IMPORT --> IMPORT_INPUT["--input &lt;file_path&gt;"]
```

Sources: [docs/manual/source/cli/index.html.md:44-58](), [docs/manual/source/datacollection/batchimport.html.md:139-147]()

## Practical Examples

### Setting Up a New App

```bash
# Start the Event Server
$ pio eventserver

# In another terminal, create a new app
$ pio app new MyRecommendationApp
[INFO] [App$] Created new app:
[INFO] [App$]         Name: MyRecommendationApp
[INFO] [App$]           ID: 1
[INFO] [App$]   Access Key: s7vCPv9oxLGYYlumJJJ4qIacPQJpr77Z9lnnWFsCYtFwtD6Qdio80ykOaQdt9elX

# You can now use the Access Key to send events to the Event Server
```

### Importing Events in Batch

First, create a JSON file (events.json) with events:
```json
{"event":"buy","entityType":"user","entityId":"3","targetEntityType":"item","targetEntityId":"0","eventTime":"2014-11-21T01:04:14.716Z"}
{"event":"view","entityType":"user","entityId":"5","targetEntityType":"item","targetEntityId":"1","eventTime":"2014-11-21T01:05:14.722Z"}
```

Then import the events:
```bash
$ pio import --appid 1 --input events.json
```

### Data Management

```bash
# Delete all event data for an app
$ pio app data-delete MyRecommendationApp

# Delete an app completely
$ pio app delete MyRecommendationApp
```

Sources: [docs/manual/source/datacollection/eventapi.html.md:79-97](), [docs/manual/source/datacollection/batchimport.html.md:139-147](), [docs/manual/source/cli/index.html.md:47-50](), [data/test.sh:38-46]()

## Related Topics

For more information on related topics, see:

- [Event Server Overview](#3.1) - Detailed explanation of the Event Server
- [Collecting Data through REST/SDKs](#3.1) - How to send events to the Event Server
- [Events Modeling](#3.1) - Understanding how to model your data as events
- [Engine Commands](#7.2) - Commands for building, training, and deploying engines

---

# Page: Engine Commands

# Engine Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



This page documents the command-line interface (CLI) commands for working with prediction engines in Apache PredictionIO. Engine commands allow you to build, train, deploy, and run batch predictions with your customized machine learning engines.

## Overview

Engine commands form the core workflow for developing and operating machine learning services with PredictionIO. These commands help you transform your engine template code into a running prediction service.

The main engine commands are:

| Command | Purpose |
|---------|---------|
| `pio build` | Compile the engine code and prepare it for training |
| `pio train` | Train a model using the engine's algorithm(s) and data source |
| `pio deploy` | Deploy a trained engine as a web service that responds to prediction queries |
| `pio batchpredict` | Process bulk predictions using a trained engine |

## Command Workflow

The following diagram illustrates the typical workflow of using engine commands in Apache PredictionIO:

```mermaid
graph TD
    EngineDir["Engine Template Directory"] --> Build["pio build"]
    Build --> Train["pio train"]
    Train --> Deploy["pio deploy"]
    Train --> BatchPredict["pio batchpredict"]
    Deploy --> Query["Real-time Prediction Queries"]
    BatchPredict --> Results["Batch Prediction Results"]
```

Sources: [docs/manual/source/cli/index.html.md](), [docs/manual/source/deploy/index.html.md](), [docs/manual/source/batchpredict/index.html.md]()

## Detailed Command Architecture

The following diagram shows how engine commands interact with the DASE architecture components and the storage layer:

```mermaid
graph TB
    subgraph "Engine Commands"
        Build["pio build"]
        Train["pio train"]
        Deploy["pio deploy"]
        BatchPredict["pio batchpredict"]
    end
    
    subgraph "DASE Architecture"
        DS["DataSource"] --> Prep["Preparator"]
        Prep --> Algo["Algorithm"]
        Algo --> Serv["Serving"]
        DS --> Eval["Evaluation"]
    end
    
    subgraph "Storage Layer"
        EventStore["Event Store"]
        ModelStore["Model Data Store"]
        MetaStore["Metadata Store"]
    end
    
    subgraph "Runtime"
        EngineServer["Akka HTTP Server"]
        SparkContext["Spark Context"]
    end
    
    DS --> EventStore
    Train --> DS
    Train --> Prep
    Train --> Algo
    Train --> ModelStore
    
    Deploy --> ModelStore
    Deploy --> EngineServer
    Deploy --> Serv
    
    BatchPredict --> ModelStore
    BatchPredict --> SparkContext
    
    Build --> Train
```

Sources: [docs/manual/source/customize/index.html.md](), [docs/manual/source/deploy/index.html.md](), [docs/manual/source/batchpredict/index.html.md]()

## Detailed Command Reference

### `pio build`

Compiles the engine code into a binary package that can be used for training and deployment.

**Usage:**
```
pio build [options]
```

**Common Options:**
- `--verbose`: Display full stack trace when error occurs
- `--debug`: Enable debug output

**Notes:**
- Must be run from the directory containing the engine project
- Uses SBT (Simple Build Tool) to compile Scala code

Sources: [docs/manual/source/cli/index.html.md]()

### `pio train`

Trains a model using the engine's algorithm(s) and data from the configured data source.

**Usage:**
```
pio train [options]
```

**Common Options:**
- `--verbose`: Display full stack trace when error occurs
- `--debug`: Enable debug output
- `--stop-after-read`: Stop training after data is read from the data source
- `--stop-after-prepare`: Stop training after data is prepared but before algorithm training
- `--skip-sanity-check`: Skip sanity check on training data

**Notes:**
- The training process follows the DASE architecture flow:
  1. DataSource reads data and returns TrainingData
  2. Preparator processes the TrainingData and returns PreparedData
  3. Algorithm trains on PreparedData and produces a Model
- The trained model is stored in the configured storage backend

Sources: [docs/manual/source/cli/index.html.md](), [docs/manual/source/customize/troubleshooting.html.md]()

### `pio deploy`

Deploys a trained engine as a web service that can respond to prediction queries.

**Usage:**
```
pio deploy [options]
```

**Common Options:**
- `--ip <value>`: IP to bind to (default: localhost)
- `--port <value>`: Port to bind to (default: 8000)
- `--engine-instance-id <value>`: Specific engine instance ID to deploy (default: latest trained instance)
- `--verbose`: Display full stack trace when error occurs
- `--debug`: Enable debug output

**Notes:**
- Starts an Akka HTTP server that exposes the engine's prediction API
- The prediction workflow:
  1. Receives query via HTTP POST
  2. Loads model and algorithm from storage
  3. Calls the algorithm's predict method
  4. Returns the prediction result as JSON response

Sources: [docs/manual/source/cli/index.html.md](), [docs/manual/source/deploy/index.html.md]()

### `pio batchpredict`

Processes bulk predictions using a trained engine, leveraging Spark for parallel processing.

**Usage:**
```
pio batchpredict [options]
```

**Common Options:**
- `--input <value>`: Path to input file (default: batchpredict-input.json)
- `--output <value>`: Path to output directory (default: batchpredict-output.json)
- `--query-partitions <value>`: Number of partitions for query RDD
- `--engine-instance-id <value>`: Engine instance ID (default: latest trained instance)
- `--verbose`: Display full stack trace when error occurs
- `--debug`: Enable debug output

**Notes:**
- Input file should be a multi-object JSON file with one query per line
- Output will be written as multiple part files in the specified output directory
- Uses Spark RDD to process predictions in parallel

Sources: [docs/manual/source/cli/index.html.md](), [docs/manual/source/batchpredict/index.html.md]()

## Common Workflows and Examples

### Basic Development Workflow

The standard workflow for developing an engine consists of:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Build as pio build
    participant Train as pio train
    participant Deploy as pio deploy
    
    Dev->>Build: pio build
    Note over Build: Compiles engine code
    Build->>Train: pio train
    Note over Train: Trains model with data
    Train->>Deploy: pio deploy
    Note over Deploy: Starts prediction service
    Dev->>Deploy: HTTP Query
    Deploy->>Dev: Prediction Result
```

Sources: [docs/manual/source/deploy/index.html.md]()

### Automated Retraining

For production scenarios, you may want to retrain your model periodically:

```bash
# Example cron job to retrain daily at midnight
0 0 * * * $PIO_HOME/bin/pio train; $PIO_HOME/bin/pio deploy
```

Sources: [docs/manual/source/deploy/index.html.md]()

### Batch Prediction Example

To process predictions for a large set of queries:

1. Create an input file with one JSON query per line:
```json
{"user":"1"}
{"user":"2"}
{"user":"3"}
```

2. Run batch prediction:
```bash
pio batchpredict --input user_queries.json --output user_predictions.json
```

3. Process the output files (which will be in `user_predictions.json/part-*`):
```bash
cat user_predictions.json/part-* > all_predictions.json
```

Sources: [docs/manual/source/batchpredict/index.html.md]()

## Troubleshooting Engine Commands

### Common Issues

- **Build errors**: Check your engine's dependencies and Scala code for errors
- **Training failures**: Use `--stop-after-read` or `--stop-after-prepare` to isolate issues
- **Deployment errors**: Verify that the model was trained successfully and the port is available
- **Batch prediction errors**: Ensure your input file format is correct and follows the required JSON format

### Debug Options

All engine commands support the following debug flags:

- `--verbose`: Display full stack trace when error occurs
- `--debug`: Enable debug output from third-party libraries

Sources: [docs/manual/source/cli/index.html.md](), [docs/manual/source/customize/troubleshooting.html.md]()

## Additional Resources

For more information on specific aspects of engine management:

- For app and data management commands, see [App and Data Management Commands](#7.1)
- For details on customizing engines, see [Learning DASE](#5) and [Implementing DASE](#5.1)
- For engine evaluation, see [Evaluation Overview](#5.4)

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page provides comprehensive information for developers who want to understand PredictionIO's architecture or contribute to the project. It covers the build system, project structure, development workflow, testing framework, and contribution guidelines for Apache PredictionIO.

For information on using PredictionIO in your applications, see [Getting Started](#3) and [Engine Templates](#4).

## Project Structure

Apache PredictionIO is organized into several modules, each responsible for specific functionality. Understanding this structure is essential for effective development and contribution.

```mermaid
flowchart TD
    subgraph "Core Components"
        common["common"] --> data["data"]
        data --> core["core"]
        core --> e2["e2"]
        e2 --> tools["tools"]
    end

    subgraph "Storage Implementations"
        storage["storage"]
        storage --> elastic["elasticsearch"]
        storage --> hbase["hbase"]
        storage --> hdfs["hdfs"]
        storage --> jdbc["jdbc"]
        storage --> localfs["localfs"]
        storage --> s3["s3"]
    end

    subgraph "Build & Distribution"
        sbt["SBT Build"] --> assembly["assembly"]
    end

    core --> storage
    tools --> assembly
```

Sources: [build.sbt:112-172]()

### Module Descriptions

| Module | Description | Key Files |
|--------|-------------|-----------|
| common | Base utilities and common code | common/build.sbt |
| data | Data storage abstractions and APIs | data/build.sbt |
| core | Core engine components and DASE architecture | core/build.sbt |
| e2 | Evaluation framework | e2/build.sbt |
| tools | Command-line tools and utilities | tools/build.sbt |
| storage | Storage layer abstraction and implementations | storage/* |
| assembly | Packaging for distribution | assembly/build.sbt |

The project follows a modular architecture where each module has well-defined responsibilities and dependencies. This separation of concerns facilitates easier maintenance and contribution.

Sources: [build.sbt:112-172](), [core/build.sbt](), [data/build.sbt]()

## Build System

PredictionIO uses SBT (Scala Build Tool) as its primary build system. This section details how to set up and use the build system.

### Requirements

To build PredictionIO from source, you need:

- JDK 8
- Scala 2.11+
- SBT 1.2.8+

PredictionIO has the following dependencies that must be compatible:

```mermaid
graph TD
    subgraph "PredictionIO Dependencies"
        PIO["Apache PredictionIO"]
        Scala["Scala 2.11.x"]
        Spark["Apache Spark 2.x"]
        Hadoop["Apache Hadoop 2.6/2.7"]
        ES["Elasticsearch 5.x/6.x"]
        HBase["Apache HBase 1.2.x"]
        SBT["SBT 1.2.8"]
    end
    
    PIO --> Scala
    PIO --> Spark
    PIO --> Hadoop
    PIO --> ES
    PIO --> HBase
    PIO --> SBT
```

Sources: [build.sbt:19-76](), [conf/pio-vendors.sh:19-42]()

### Building from Source

To build PredictionIO from source:

1. Clone the repository
2. Run `make-distribution.sh` with desired configuration

```bash
./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.8.1
```

The build script performs the following steps:

```mermaid
flowchart TD
    clean["Clean Project"] --> compileLocal["Compile & Publish Locally"]
    compileLocal --> assembleJARs["Assemble JARs"]
    assembleJARs --> packageUniversal["Package Universal Distribution"]
    packageUniversal --> createTarball["Create Distribution Tarball"]
```

Sources: [make-distribution.sh:18-123]()

### Build Configurations

PredictionIO supports various configuration parameters to customize the build:

| Parameter | Description | Default |
|-----------|-------------|---------|
| scala.version | Scala version | 2.11.12 |
| spark.version | Apache Spark version | 2.1.3 |
| hadoop.version | Apache Hadoop version | 2.7.7 |
| elasticsearch.version | Elasticsearch version | 6.8.1 |
| hbase.version | Apache HBase version | 1.2.6 |

These parameters can be passed to the build script or set in the environment.

Sources: [build.sbt:38-69](), [make-distribution.sh:32-46]()

## Development Workflow

This section describes the recommended development workflow for contributing to PredictionIO.

### Setting Up Development Environment

1. Fork the GitHub repository at https://github.com/apache/predictionio
2. Clone your fork locally
3. Set up the required dependencies (Java, Scala, SBT)
4. Configure storage backends for testing

```mermaid
flowchart LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> setupDeps["Setup Dependencies"]
    setupDeps --> configStorage["Configure Storage"]
    configStorage --> develop["Start Development"]
```

Sources: [.travis.yml:26-98]()

### Making Changes

The development cycle typically follows these steps:

1. Create a feature branch
2. Make code changes
3. Add/update tests
4. Run tests locally
5. Submit a pull request

### Running Local Tests

To run tests locally:

```bash
sbt/sbt test
```

For individual modules:

```bash
sbt/sbt "project core" test
```

To run with specific configurations:

```bash
sbt/sbt -Dspark.version=2.4.0 test
```

Sources: [.travis.yml:101-117](), [core/build.sbt:38](), [data/build.sbt:35]()

## Testing Framework

PredictionIO has a comprehensive testing framework that ensures code quality and prevents regressions.

### Unit Tests

Unit tests check individual components in isolation. They are implemented using:

- ScalaTest
- Specs2
- ScalaMock

Key test files are located in the `src/test` directory of each module.

Sources: [core/build.sbt:22-35](), [data/build.sbt:22-33]()

### Integration Tests

Integration tests verify that different components work together correctly. The testing infrastructure uses Docker to create reproducible test environments.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        docker["Docker"]
        compose["Docker Compose"]
        testRunner["Test Runner"]
    end
    
    subgraph "Test Services"
        elasticsearch["Elasticsearch"]
        hbase["HBase"]
        postgres["PostgreSQL"]
        localstack["LocalStack (S3)"]
    end
    
    docker --> compose
    compose --> elasticsearch
    compose --> hbase
    compose --> postgres
    compose --> localstack
    compose --> testRunner
    testRunner --> runTests["Run Tests"]
```

Sources: [tests/docker-compose.yml:16-46](), [tests/Dockerfile:18-70]()

### Docker-based Testing

The Docker testing environment supports various storage backend configurations:

1. Elasticsearch + PostgreSQL
2. Elasticsearch + HBase
3. PostgreSQL only
4. HBase only

To run tests using Docker:

```bash
./tests/run_docker.sh PGSQL PGSQL PGSQL "python3 /PredictionIO/tests/pio_tests/tests.py"
```

Where the arguments define the metadata, event data, and model data storage backends.

Sources: [tests/run_docker.sh:19-55](), [tests/script.travis.sh:19-27]()

## Contribution Guidelines

This section outlines the process for contributing to PredictionIO.

### Code Style

- Follow Scala style guidelines
- Use the provided scalastyle configuration
- Keep code clean and well-documented

The project uses SBT scalastyle plugin to check code style:

```bash
sbt/sbt scalastyle
```

Sources: [project/plugins.sbt:9](), [tests/unit.sh:31-36]()

### Pull Request Process

```mermaid
flowchart LR
    fork["Fork Repository"] --> branch["Create Branch"]
    branch --> change["Make Changes"]
    change --> test["Run Tests"]
    test --> pr["Create Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge"]
```

1. Create a topic branch for your changes
2. Ensure all tests pass
3. Ensure code adheres to style guidelines
4. Submit a pull request to the main repository
5. Address reviewer feedback

### License Requirements

All contributions must adhere to the Apache License 2.0:

1. Include the Apache License header in all new files
2. Run license checks before submitting changes
3. Ensure third-party dependencies have compatible licenses

The project uses automated license checking:

```bash
./tests/check_libraries.sh
```

This tool verifies that all dependencies are properly documented in LICENSE.txt.

Sources: [LICENSE.txt:1-384](), [tests/check_libraries.sh:1-90]()

## Continuous Integration

PredictionIO uses Travis CI for continuous integration. The CI system runs tests on different configurations:

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        pr["Pull Request"] --> travisCI["Travis CI"]
        travisCI --> unitTests["Unit Tests"]
        travisCI --> integrationTests["Integration Tests"]
        travisCI --> licenseChecks["License Checks"]
    end
    
    subgraph "Test Matrices"
        scalaVersions["Scala Versions"]
        sparkVersions["Spark Versions"]
        hadoopVersions["Hadoop Versions"]
        storageConfigs["Storage Configs"]
    end
    
    unitTests --> pass["Pass/Fail"]
    integrationTests --> pass
    licenseChecks --> pass
    
    scalaVersions --> integrationTests
    sparkVersions --> integrationTests
    hadoopVersions --> integrationTests
    storageConfigs --> integrationTests
```

Travis CI tests various combinations of:
- Scala versions
- Spark versions
- Hadoop versions
- Storage backend configurations

This ensures the project works across supported environments.

Sources: [.travis.yml:46-99](), [.travis.yml:101-117]()

## Build Distribution Packages

PredictionIO can be packaged in different formats for distribution:

```mermaid
flowchart TD
    build["./make-distribution.sh"] --> tar["Tarball (.tar.gz)"]
    build --> rpm["RPM Package"] 
    build --> deb["Debian Package"]
    
    tar --> release["Release Distribution"]
    rpm --> release
    deb --> release
```

To build specific package formats:

```bash
# Build tarball only (default)
./make-distribution.sh

# Build RPM package
./make-distribution.sh --with-rpm

# Build Debian package
./make-distribution.sh --with-deb
```

The distribution packages include all necessary components for running PredictionIO.

Sources: [make-distribution.sh:28-79](), [make-distribution.sh:80-123]()

## Documentation

Documentation is an important part of the contribution process. PredictionIO includes:

1. API documentation (ScalaDoc/JavaDoc)
2. User guides and tutorials
3. Wiki pages
4. README files

The project uses SBT to generate API documentation:

```bash
sbt/sbt pioUnidoc
```

This command generates unified documentation for all modules.

Sources: [build.sbt:241-253]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



The Apache PredictionIO build system provides the infrastructure for compiling, testing, packaging, and distributing the project. This page explains the build architecture, components, and workflows used in the PredictionIO codebase.

## Overview

The PredictionIO build system is primarily based on SBT (Scala Build Tool) with additional scripts for creating binary distributions and supporting various deployment options. It manages multi-module compilation, dependency resolution, version compatibility, and artifact creation.

## Build Components and Architecture

The build system consists of several core components that work together:

```mermaid
graph TD
    subgraph "Build Configuration Files"
        BuildSBT["build.sbt\n(Main build definition)"]
        ProjectPlugins["project/plugins.sbt\n(SBT plugins)"]
        BuildProps["project/build.properties\n(SBT version)"]
        ModuleBuildFiles["Module build.sbt files\n(Module-specific configs)"]
    end
    
    subgraph "Build Tools"
        SBT["SBT\n(Primary build tool)"]
        MakeScript["make-distribution.sh\n(Distribution creator)"]
        DockerBuild["Docker build scripts"]
        TravisCI["Travis CI configuration"]
    end
    
    subgraph "Build Outputs"
        BinaryDist["Binary Distribution\n(tar.gz)"]
        RPMPackage["RPM Package"]
        DEBPackage["DEB Package"]
        DockerImage["Docker Image"]
    end
    
    BuildSBT --> SBT
    ProjectPlugins --> SBT
    BuildProps --> SBT
    ModuleBuildFiles --> SBT
    
    SBT --> BinaryDist
    SBT --> RPMPackage
    SBT --> DEBPackage
    
    MakeScript --> SBT
    MakeScript --> BinaryDist
    
    DockerBuild --> DockerImage
    
    TravisCI --> SBT
    TravisCI --> DockerBuild
```

Sources: [build.sbt](), [project/plugins.sbt](), [project/build.properties](), [make-distribution.sh](), [tests/build_docker.sh](), [.travis.yml]()

## Module Structure

PredictionIO is organized as a multi-module project with clear dependencies between components:

```mermaid
graph TD
    Root["apache-predictionio-parent"]
    
    subgraph "Core Modules"
        Common["common\n(Base utilities)"]
        Data["data\n(Storage abstractions)"]
        Core["core\n(Core engine functionality)"]
        E2["e2\n(Engine-to-engine API)"]
        Tools["tools\n(CLI and admin tools)"]
        Assembly["assembly\n(Distribution packaging)"]
    end
    
    subgraph "Storage Modules"
        Storage["storage\n(Parent storage module)"]
        ES["dataElasticsearch"]
        HBase["dataHbase"]
        HDFS["dataHdfs"]
        JDBC["dataJdbc"]
        LocalFS["dataLocalfs"]
        S3["dataS3"]
    end
    
    Root --> Common
    Root --> Data
    Root --> Core
    Root --> E2
    Root --> Tools
    Root --> Storage
    Root --> Assembly
    
    Common --> Data
    Data --> Core
    Core --> E2
    E2 --> Tools
    
    Storage --> ES
    Storage --> HBase
    Storage --> HDFS
    Storage --> JDBC
    Storage --> LocalFS
    Storage --> S3
```

Sources: [build.sbt:92-172]()

## Main Build Configuration

The root `build.sbt` file defines:

1. Project metadata (name, version, organization)
2. Scala and dependency version settings
3. Module definitions and their relationships
4. Compilation and packaging options

Key build properties include:

```scala
version in ThisBuild := "0.15.0-SNAPSHOT"
organization in ThisBuild := "org.apache.predictionio"
scalaVersion in ThisBuild := sys.props.getOrElse("scala.version", "2.11.12")
sparkVersion in ThisBuild := sys.props.getOrElse("spark.version", "2.1.3")
hadoopVersion in ThisBuild := sys.props.getOrElse("hadoop.version", "2.7.7")
elasticsearchVersion in ThisBuild := sys.props.getOrElse("elasticsearch.version", "6.8.1")
hbaseVersion in ThisBuild := sys.props.getOrElse("hbase.version", "1.2.6")
```

Sources: [build.sbt:38-69]()

## Dependency Version Management

PredictionIO uses a sophisticated dependency management system to ensure compatibility between different versions of Scala, Spark, Hadoop, and other components. The build system manages these version compatibilities through:

1. Default versions defined in the root `build.sbt`
2. Version maps for cross-library compatibility
3. System properties to override versions at build time

For example, the build maintains a version compatibility matrix for Scala and Spark:

```scala
lazy val scalaSparkDepsVersion = Map(
  "2.11" -> Map(
    "2.0" -> Map(
      "akka" -> "2.5.16",
      "hadoop" -> "2.7.7",
      "json4s" -> "3.2.11"),
    "2.1" -> Map(
      "akka" -> "2.5.17",
      "hadoop" -> "2.7.7",
      "json4s" -> "3.2.11"),
    // ... more versions
  ))
```

Sources: [build.sbt:19-36]()

## SBT Plugins

The build system uses several SBT plugins to extend its functionality:

| Plugin | Purpose |
|--------|---------|
| `sbt-buildinfo` | Generates build information for runtime access |
| `sbt-pgp` | Signing artifacts for release |
| `sbt-twirl` | Template compilation for Scala |
| `sbt-sonatype` | Publishing to Sonatype/Maven Central |
| `sbt-native-packager` | Creating native distribution packages |
| `sbt-assembly` | Creating "fat JARs" with all dependencies |
| `sbt-license-report` | Generating license reports |

Sources: [project/plugins.sbt]()

## Creating Distributions

### Binary Distribution

The `make-distribution.sh` script automates the process of creating binary distributions:

```mermaid
flowchart TD
    A["./make-distribution.sh Invocation"] --> B["SBT Clean"]
    B --> C["Print Build Info"]
    C --> D["SBT Publish Local & Assembly"]
    D --> E["Package Creation\n(Universal/Zip/Tarball)"]
    E --> F["RPM Package\n(Optional)"]
    E --> G["DEB Package\n(Optional)"]
    E --> H["Create Distribution Directory"]
    H --> I["Copy Files to Distribution"]
    I --> J["Create Tarball"]
    J --> K["Output Final Package"]
```

The script:
1. Runs SBT commands to build the project
2. Creates the distribution directory structure
3. Packages the distribution as a tarball
4. Optionally creates RPM/DEB packages

Sources: [make-distribution.sh:20-123]()

### Build Command Options

The `make-distribution.sh` script accepts several options:

```
Usage: ./make-distribution.sh [-h|--help]
  -h|--help    Show usage
  --with-rpm   Build distribution for RPM package
  --with-deb   Build distribution for DEB package
  -D<prop>=<value>  Pass system property to build process
```

Sources: [make-distribution.sh:22-30]()

## Customizing the Build

You can customize the build by passing system properties:

```bash
./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.8.1
```

This allows building PredictionIO with different dependency versions.

Sources: [make-distribution.sh:32-59](), [docs/manual/source/install/install-sourcecode.html.md.erb:104-108]()

## Testing Infrastructure

The build system integrates with a comprehensive testing infrastructure:

```mermaid
flowchart TD
    subgraph "Test Configuration"
        Travis[".travis.yml\nCI definition"]
        DockerCompose["docker-compose.yml\nTest environment"]
        TestScripts["test/*.sh scripts"]
    end
    
    subgraph "Test Types"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        License["License Checks"]
    end
    
    subgraph "Storage Backends"
        PGSQL["PostgreSQL"]
        ES["Elasticsearch"]
        HBase["HBase"]
        HDFS["HDFS"]
        S3["S3/LocalStack"]
    end
    
    Travis --> TestScripts
    TestScripts --> Unit
    TestScripts --> Integration
    TestScripts --> License
    
    DockerCompose --> PGSQL
    DockerCompose --> ES
    DockerCompose --> HBase
    DockerCompose --> S3
    
    Unit --> SBT["sbt test"]
    Integration --> Docker["Docker Test Environment"]
    Docker --> DockerCompose
```

The Travis CI configuration tests multiple combinations of:
- Storage backends (PostgreSQL, Elasticsearch, HBase, HDFS, S3)
- Scala/Spark/Hadoop versions

Sources: [.travis.yml:46-99](), [tests/docker-compose.yml]()

## Docker Build System

PredictionIO includes a Docker build system for creating testing and deployment containers:

```mermaid
flowchart TD
    A["tests/build_docker.sh"] --> B["Download Dependencies"]
    B --> C["Build PredictionIO\n(make-distribution.sh)"]
    C --> D["Build Base Docker Image\n(predictionio/pio)"]
    D --> E["Build Testing Image\n(predictionio/pio-testing)"]
    E --> F["Ready for Tests"]
```

The Docker build:
1. Downloads necessary dependencies (PostgreSQL JDBC, Spark)
2. Builds PredictionIO from source
3. Creates Docker images with the built artifacts and dependencies

Sources: [tests/build_docker.sh](), [tests/Dockerfile]()

## Module-specific Build Configurations

Each module has its own build configuration that defines:
- Module-specific dependencies
- Compilation settings
- Assembly/packaging rules

For example, the core module's build configuration:

```scala
val core = (project in file("core")).
  dependsOn(data).
  settings(commonSettings: _*).
  settings(commonTestSettings: _*).
  enablePlugins(GenJavadocPlugin).
  enablePlugins(BuildInfoPlugin).
  settings(
    buildInfoKeys := Seq[BuildInfoKey](
      name, version, scalaVersion, scalaBinaryVersion,
      sbtVersion, sparkVersion, hadoopVersion),
    buildInfoPackage := "org.apache.predictionio.core"
  ).
  enablePlugins(SbtTwirl).
  disablePlugins(sbtassembly.AssemblyPlugin)
```

Sources: [build.sbt:127-145](), [core/build.sbt]()

## Related Pages

- For installation from built packages, see [Installation](#2)
- For testing, see [Testing Framework](#8.2)
- For documentation generation, see [Documentation System](#8.3)

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [make-distribution.sh](make-distribution.sh)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)

</details>



This page documents the testing framework used in Apache PredictionIO for verification of system functionality. It outlines how to run existing tests and create new ones to ensure reliability as the system evolves. For information about the build system, see [Build System](#8.1).

## Overview

Apache PredictionIO's testing framework is built around a Docker-based infrastructure that enables consistent test execution across different environments. The framework supports testing against various storage backends (PostgreSQL, Elasticsearch, HBase, S3) and provides dedicated testing utilities for both unit and integration tests.

Sources: [tests/docker-compose.yml](), [tests/Dockerfile]()

## Test Architecture

The testing architecture consists of several key components organized to support different storage backends and test isolation.

### Docker-Based Test Environment

```mermaid
graph TD
    subgraph "PredictionIO Testing Environment"
        TestRunner["Test Runner Container"]
        
        subgraph "Storage Services"
            ES["Elasticsearch"]
            HBase["HBase"]
            Postgres["PostgreSQL"]
            S3["LocalStack/S3"]
        end
        
        TestRunner -->|"Reads/Writes Events"| ES
        TestRunner -->|"Reads/Writes Events"| HBase
        TestRunner -->|"Reads/Writes Data"| Postgres
        TestRunner -->|"Stores Models"| S3
    end

    subgraph "Test Types"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        LicenseCheck["License Checks"]
    end
    
    Unit --> TestRunner
    Integration --> TestRunner
    LicenseCheck --> TestRunner
```

Sources: [tests/docker-compose.yml](), [tests/Dockerfile](), [tests/run_docker.sh]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as Script.travis.sh
    participant Docker as Docker
    participant Test as Test Container
    participant Storage as Storage Services
    
    Dev->>Script: Run tests
    Script->>Script: Determine test type
    Script->>Docker: Launch containers
    Docker->>Storage: Start storage services
    Docker->>Test: Start test container
    Test->>Test: Initialize environment
    Test->>Storage: Configure connections
    Test->>Test: Run specified tests
    Test->>Script: Return test results
    Script->>Dev: Report test status
```

Sources: [tests/script.travis.sh](), [tests/before_script.travis.sh](), [tests/after_script.travis.sh]()

## Storage Backend Configuration

PredictionIO's tests are designed to run against multiple storage backends, allowing comprehensive verification of the system's storage abstraction layer.

### Supported Storage Combinations

| Metadata Repository | Event Data Repository | Model Data Repository |
|--------------------|----------------------|---------------------|
| PostgreSQL         | PostgreSQL           | PostgreSQL           |
| PostgreSQL         | HBase                | PostgreSQL           |
| PostgreSQL         | Elasticsearch        | PostgreSQL           |
| Elasticsearch      | PostgreSQL           | PostgreSQL           |
| Elasticsearch      | HBase                | PostgreSQL           |
| Elasticsearch      | Elasticsearch        | PostgreSQL           |
| PostgreSQL         | PostgreSQL           | LocalFS              |
| PostgreSQL         | PostgreSQL           | HDFS                 |
| PostgreSQL         | PostgreSQL           | S3                   |

Sources: [tests/run_docker.sh](), [tests/docker-files/env-conf/pio-env.sh]()

## Running Tests

The testing framework provides scripts for both local execution and continuous integration.

### Local Test Execution

To run tests locally, use the `run_docker.sh` script with the desired storage configuration:

```
./tests/run_docker.sh <meta> <event> <model> <command>
```

Where:
- `<meta>` is the metadata repository (PGSQL or ELASTICSEARCH)
- `<event>` is the event data repository (PGSQL, HBASE, or ELASTICSEARCH)
- `<model>` is the model data repository (PGSQL, LOCALFS, HDFS, or S3)
- `<command>` is the command to run in the container

Example:
```
./tests/run_docker.sh PGSQL ELASTICSEARCH PGSQL "python3 /PredictionIO/tests/pio_tests/tests.py"
```

Sources: [tests/run_docker.sh]()

### Continuous Integration Tests

The project uses Travis CI for continuous integration testing. The CI process uses three main scripts:

1. `before_script.travis.sh`: Builds the Docker image for testing
2. `script.travis.sh`: Runs the appropriate tests based on the build type
3. `after_script.travis.sh`: Cleans up Docker containers after testing

The build types include:
- `Unit`: Runs unit tests
- `LicenseCheck`: Checks license compliance
- Integration tests (default): Runs Python-based integration tests

Sources: [tests/before_script.travis.sh](), [tests/script.travis.sh](), [tests/after_script.travis.sh]()

## Test Types

### Unit Tests

Unit tests focus on individual components of the system, testing their functionality in isolation. These tests are written in Scala and are executed using the SBT test framework.

To run unit tests:
```
./tests/run_docker.sh PGSQL PGSQL PGSQL "/PredictionIO/tests/unit.sh"
```

### Integration Tests

Integration tests verify the interaction between different components of the system. These tests are written in Python and test the system as a whole.

To run integration tests:
```
./tests/run_docker.sh PGSQL PGSQL PGSQL "python3 /PredictionIO/tests/pio_tests/tests.py"
```

### License Compliance Tests

License compliance tests ensure that all dependencies comply with Apache License requirements.

To run license compliance tests:
```
./tests/check_libraries.sh
```

Sources: [tests/script.travis.sh]()

## Docker Test Environment

The Docker test environment provides a consistent platform for running tests across different configurations.

### Environment Components

```mermaid
graph LR
    subgraph "Docker Test Environment"
        PIO["PredictionIO Core"]
        Spark["Apache Spark"]
        JVM["Java VM"]
        Python["Python Environment"]
        
        subgraph "Configuration"
            PIOEnv["pio-env.sh"]
            HBaseSite["hbase-site.xml"]
        end
        
        subgraph "Storage Drivers"
            PGJDBC["PostgreSQL JDBC"]
            ElasticClient["Elasticsearch Client"]
            HBaseClient["HBase Client"]
            AWSSDK["AWS SDK"]
        end
    end
    
    PIOEnv -->|"Configures"| PIO
    HBaseSite -->|"Configures"| HBaseClient
    PIO -->|"Uses"| Spark
    PIO -->|"Uses"| PGJDBC
    PIO -->|"Uses"| ElasticClient
    PIO -->|"Uses"| HBaseClient
    PIO -->|"Uses"| AWSSDK
    Python -->|"Tests"| PIO
```

Sources: [tests/Dockerfile](), [tests/docker-files/env-conf/pio-env.sh](), [tests/docker-files/env-conf/hbase-site.xml]()

### Docker Container Configuration

The Docker test container is configured with:

1. PredictionIO core installation
2. Apache Spark for processing
3. Storage client configurations
4. Test execution environment
5. Python testing libraries

The container is initialized by `init.sh`, which sets up the test environment and ensures all required services are available.

Sources: [tests/Dockerfile](), [tests/docker-files/init.sh]()

## Creating New Tests

When creating new tests for PredictionIO, you can choose between unit tests (for testing individual components) or integration tests (for testing system behavior).

### Writing Unit Tests

Unit tests should be placed in the appropriate package directory under `src/test/scala` and be written using ScalaTest. Each test class should extend the appropriate test trait (e.g., `FunSuite`, `FlatSpec`).

Example test structure:
```
src/test/scala/org/apache/predictionio/data/storage/TestStorage.scala
```

### Writing Integration Tests

Integration tests should be added to the `tests/pio_tests` directory and be written in Python. These tests interact with a running PredictionIO instance through its REST APIs and other interfaces.

Example test structure:
```
tests/pio_tests/test_eventserver.py
```

## Testing Distribution

The distribution build process includes running tests to ensure the correctness of the packaged system.

```mermaid
flowchart TD
    BuildSrc["Source Code"] -->|"SBT Build"| CompileCode["Compiled Code"]
    CompileCode -->|"Unit Tests"| TestedCode["Tested Code"]
    TestedCode -->|"Assembly"| DistPackage["Distribution Package"]
    DistPackage -->|"Integration Tests"| ValidatedDist["Validated Distribution"]
    ValidatedDist -->|"make-distribution.sh"| FinalDist["Final Distribution"]
```

Sources: [make-distribution.sh]()

## Best Practices

When working with the testing framework, consider the following best practices:

1. **Test against multiple storage backends**: Ensure your tests work with different storage configurations.
2. **Isolate test data**: Use unique identifiers for test data to avoid conflicts.
3. **Clean up after tests**: Remove any test data created during the test run.
4. **Use container environment**: Run tests using the Docker-based test environment for consistency.
5. **Test both APIs and internals**: Cover both public APIs and internal components.

## Conclusion

The PredictionIO testing framework provides a comprehensive environment for verifying system functionality across different configurations. By using Docker containers and supporting multiple storage backends, it ensures consistent test execution and thorough coverage of the system's capabilities.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/config.rb](docs/manual/config.rb)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/helpers/application_helpers.rb](docs/manual/helpers/application_helpers.rb)
- [docs/manual/helpers/table_of_contents_helpers.rb](docs/manual/helpers/table_of_contents_helpers.rb)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/images/icons/down-arrow.png](docs/manual/source/images/icons/down-arrow.png)
- [docs/manual/source/images/icons/up-arrow.png](docs/manual/source/images/icons/up-arrow.png)
- [docs/manual/source/images/monit.png](docs/manual/source/images/monit.png)
- [docs/manual/source/index.html.md.erb](docs/manual/source/index.html.md.erb)
- [docs/manual/source/javascripts/application.js](docs/manual/source/javascripts/application.js)
- [docs/manual/source/layouts/layout.html.slim](docs/manual/source/layouts/layout.html.slim)
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/partials/_search_bar.html.slim](docs/manual/source/partials/_search_bar.html.slim)
- [docs/manual/source/partials/_swiftype.html.slim](docs/manual/source/partials/_swiftype.html.slim)
- [docs/manual/source/partials/nav/_breadcrumbs.html.slim](docs/manual/source/partials/nav/_breadcrumbs.html.slim)
- [docs/manual/source/partials/nav/_header.html.slim](docs/manual/source/partials/nav/_header.html.slim)
- [docs/manual/source/partials/nav/_page.html.slim](docs/manual/source/partials/nav/_page.html.slim)
- [docs/manual/source/partials/nav/_swiftype.html.slim](docs/manual/source/partials/nav/_swiftype.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/samples/narrow.html.md](docs/manual/source/samples/narrow.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/stylesheets/partials/_breadcrumbs.css.scss](docs/manual/source/stylesheets/partials/_breadcrumbs.css.scss)
- [docs/manual/source/stylesheets/partials/_classes.css.scss](docs/manual/source/stylesheets/partials/_classes.css.scss)
- [docs/manual/source/stylesheets/partials/_copyright.css.scss](docs/manual/source/stylesheets/partials/_copyright.css.scss)
- [docs/manual/source/stylesheets/partials/_footer.css.scss](docs/manual/source/stylesheets/partials/_footer.css.scss)
- [docs/manual/source/stylesheets/partials/_global.css.scss](docs/manual/source/stylesheets/partials/_global.css.scss)
- [docs/manual/source/stylesheets/partials/_hacks.css.scss](docs/manual/source/stylesheets/partials/_hacks.css.scss)
- [docs/manual/source/stylesheets/partials/_header.css.scss](docs/manual/source/stylesheets/partials/_header.css.scss)
- [docs/manual/source/stylesheets/partials/_layout.css.scss](docs/manual/source/stylesheets/partials/_layout.css.scss)
- [docs/manual/source/stylesheets/partials/_modules.css.scss](docs/manual/source/stylesheets/partials/_modules.css.scss)
- [docs/manual/source/stylesheets/partials/_off_canvas.css.scss](docs/manual/source/stylesheets/partials/_off_canvas.css.scss)
- [docs/manual/source/stylesheets/partials/_responsive.css.scss](docs/manual/source/stylesheets/partials/_responsive.css.scss)
- [docs/manual/source/stylesheets/partials/_table_of_contents.css.scss](docs/manual/source/stylesheets/partials/_table_of_contents.css.scss)
- [docs/manual/source/stylesheets/partials/nav/_header.css.scss](docs/manual/source/stylesheets/partials/nav/_header.css.scss)
- [docs/manual/source/stylesheets/partials/nav/_main.css.scss](docs/manual/source/stylesheets/partials/nav/_main.css.scss)
- [docs/manual/source/stylesheets/partials/nav/_swiftype.css.scss](docs/manual/source/stylesheets/partials/nav/_swiftype.css.scss)
- [docs/manual/source/stylesheets/variables/_colors.css.scss](docs/manual/source/stylesheets/variables/_colors.css.scss)
- [docs/manual/source/stylesheets/variables/_fonts.css.scss](docs/manual/source/stylesheets/variables/_fonts.css.scss)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



This page provides an overview of Apache PredictionIO's documentation system architecture, explaining how it's structured and how to contribute to it. The documentation system generates the project's official website and documentation using a static site generator approach.

## Purpose and Scope

The Documentation System in Apache PredictionIO is responsible for:

- Generating the project's public-facing documentation website
- Providing a consistent structure for technical documentation
- Supporting contributions from community members 
- Ensuring documentation stays in sync with code features

For information about running PredictionIO, see [Installation](#2) and [Getting Started](#3). For information about building and testing PredictionIO, see [Build System](#8.1) and [Testing Framework](#8.2).

## Architecture Overview

The Documentation System uses Middleman, a Ruby-based static site generator, to convert Markdown and template files into HTML content. The system processes various source files to generate a complete documentation website.

```mermaid
flowchart TD
    md["Markdown Content<br>(.md/.md.erb files)"] --> middleman["Middleman<br>Static Site Generator"]
    yaml["Navigation Config<br>(main.yml)"] --> middleman
    slim["Layout Templates<br>(.slim files)"] --> middleman
    scss["Stylesheets<br>(.scss files)"] --> middleman
    js["JavaScript<br>(.js files)"] --> middleman
    helpers["Ruby Helpers<br>(.rb files)"] --> middleman
    
    middleman --> html["Static HTML<br>Output"]
    html --> website["PredictionIO<br>Documentation Website"]
    
    website --> users["End Users"]
```

Sources: [docs/manual/config.rb:1-117](), [docs/manual/Gemfile:20-36]()

## Directory Structure

The documentation system is organized into the following directory structure:

| Directory/File | Purpose |
|----------------|---------|
| `docs/manual/` | Root directory for documentation |
| `docs/manual/source/` | Content source files (.md, .html.md, .html.md.erb) |
| `docs/manual/data/` | Configuration data including navigation |
| `docs/manual/data/nav/main.yml` | Main navigation structure definition |
| `docs/manual/source/layouts/` | Page layout templates (.html.slim) |
| `docs/manual/source/partials/` | Reusable template components |
| `docs/manual/source/stylesheets/` | CSS styling using SCSS |
| `docs/manual/source/javascripts/` | Client-side JavaScript functionality |
| `docs/manual/source/images/` | Image assets for the documentation |
| `docs/manual/lib/` | Ruby library code for content processing |
| `docs/manual/helpers/` | Helper functions for templates |
| `docs/manual/config.rb` | Middleman configuration |
| `docs/manual/Gemfile` | Ruby gem dependencies |

Sources: [docs/manual/config.rb:22-25](), [docs/manual/Gemfile:20-40]()

## Content Files and Processing

The documentation content is primarily authored in Markdown format, with the following processing pipeline:

```mermaid
flowchart LR
    src["Markdown Source Files"] --> frontmatter["YAML Front Matter<br>Processing"]
    frontmatter --> markdown["Markdown<br>Rendering"]
    markdown --> layout["Layout<br>Application"]
    layout --> final["Final HTML<br>Output"]
```

Each content file begins with YAML front matter that specifies metadata like the page title:

```markdown
---
title: Documentation System
---

Content goes here...
```

The Markdown processor used is Redcarpet, which supports extended features like:
- Fenced code blocks with syntax highlighting
- Tables
- Autolinks
- Strikethrough and superscript text

Sources: [docs/manual/config.rb:32-42](), [docs/manual/helpers/table_of_contents_helpers.rb:1-57]()

## Navigation System

The documentation navigation is structured hierarchically in `data/nav/main.yml`. This YAML file defines the entire site's navigation tree.

```mermaid
flowchart TD
    root["root: Navigation Root"] --> sections["Main Sections"]
    sections --> children["Subsections (children)"]
    children --> grandchildren["Nested Subsections"]
    
    classDef default font-family:monospace;
```

The navigation structure in the YAML file follows this pattern:

```yaml
root:
  - body: 'Section Title'
    url: '/section-url/'
    children:
      - body: 'Subsection Title'
        url: '/section-url/subsection/'
```

Sources: [docs/manual/data/nav/main.yml:1-354](), [docs/manual/source/layouts/layout.html.slim:12]()

## Page Structure and Layout

Each documentation page follows a consistent structure defined by the layout templates:

```mermaid
flowchart TD
    page["Page"] --> header["Header<br>(logo, navigation)"]
    page --> searchbar["Search Bar"]
    page --> content["Content Container"]
    page --> footer["Footer"]
    
    content --> leftmenu["Left Menu<br>(Navigation)"]
    content --> maincontent["Main Content"]
    
    maincontent --> pagetitle["Page Title"]
    maincontent --> tableofcontents["Table of Contents"]
    maincontent --> articlecontent["Article Content"]
```

The main layout is defined in `source/layouts/layout.html.slim` and incorporates various partials for components like the header, footer, and table of contents.

Sources: [docs/manual/source/layouts/layout.html.slim:1-30](), [docs/manual/source/partials/_header.html.slim:1-16](), [docs/manual/source/partials/_footer.html.slim:1-44]()

## Styling System

The documentation uses SCSS for styling, with variables defined for consistent colors, fonts, and other design elements:

```mermaid
flowchart TD
    variables["Variables<br>(_colors.scss, _fonts.scss)"] --> partials["Partial Stylesheets<br>(header, footer, etc.)"]
    partials --> main["Main Stylesheet<br>(application.css.scss)"]
    main --> compiled["Compiled CSS"]
```

Key styling components include:
- Color variables defined in `_colors.scss`
- Font definitions in `_fonts.scss`
- Responsive design rules for mobile compatibility
- Component-specific styles in separate partial files

Sources: [docs/manual/source/stylesheets/variables/_colors.css.scss:1-166](), [docs/manual/source/stylesheets/variables/_fonts.css.scss:1-4](), [docs/manual/source/stylesheets/partials/_header.css.scss:1-96]()

## Helper Functions

The documentation system includes several Ruby helper functions that assist with common tasks:

| Helper | Purpose |
|--------|---------|
| `table_of_contents_helpers.rb` | Generates table of contents from page headings |
| `application_helpers.rb` | Page title rendering, GitHub links, breadcrumbs |

The table of contents is automatically generated from headings in the Markdown content using the `table_of_contents` helper function.

Sources: [docs/manual/helpers/table_of_contents_helpers.rb:1-57](), [docs/manual/helpers/application_helpers.rb:1-87]()

## Interactive Features

The documentation includes several interactive features powered by JavaScript:

- Search functionality via Swiftype integration
- Responsive navigation for mobile devices
- Code tabs for displaying examples in different programming languages

Sources: [docs/manual/source/javascripts/application.js:1-301](), [docs/manual/source/partials/nav/_swiftype.html.slim:1-7]()

## Building and Deploying

The documentation is built using Middleman's build process, which is configured in `config.rb`:

```bash
bundle exec middleman build
```

This generates static HTML files in the `build/` directory, which can then be deployed to a web server.

Different build environments (development vs. production) are configured in the `config.rb` file, with production settings enabling optimizations like asset hashing, minification of CSS, JavaScript, and HTML.

Sources: [docs/manual/config.rb:51-86]()

## Contributing to Documentation

To contribute to PredictionIO's documentation:

1. Fork the [PredictionIO repository](https://github.com/apache/predictionio)
2. Make your changes to the documentation files in `docs/manual/source/`
3. Submit a pull request with your changes

When contributing documentation:
- Follow the existing structure and formatting
- Use Markdown for content
- Include appropriate YAML front matter
- Test your changes locally by running the Middleman preview server
- Submit a pull request against the `livedoc` branch

Sources: [docs/manual/source/community/projects.html.md:26-28](), [docs/manual/source/community/contribute-code.html.md:1-201]()

## Search Integration

The documentation integrates with Swiftype for search functionality:

```mermaid
flowchart LR
    user["User"] --> searchbox["Search Box<br>(Swiftype Input)"]
    searchbox --> swiftypeapi["Swiftype API"]
    swiftypeapi --> results["Search Results"]
    results --> user
```

The search configuration is defined in the Swiftype JavaScript initialization code and the SCSS styling for search results.

Sources: [docs/manual/source/partials/_swiftype.html.slim:1-8](), [docs/manual/source/stylesheets/partials/nav/_swiftype.css.scss:1-242]()

## Conclusion

Apache PredictionIO's documentation system provides a robust framework for creating, organizing, and publishing project documentation. The use of Middleman allows for powerful templating and preprocessing while generating static HTML files that can be efficiently served to users.

Contributors can focus on writing content in Markdown format while the system handles the conversion to HTML and ensures consistent styling and navigation across the documentation.

---

# Page: Advanced Topics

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

# Page: Batch Predictions

# Batch Predictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [docs/manual/Gemfile](docs/manual/Gemfile)
- [docs/manual/Gemfile.lock](docs/manual/Gemfile.lock)
- [docs/manual/data/nav/main.yml](docs/manual/data/nav/main.yml)
- [docs/manual/source/appintegration/index.html.md](docs/manual/source/appintegration/index.html.md)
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
- [docs/manual/source/partials/_action_call.html.slim](docs/manual/source/partials/_action_call.html.slim)
- [docs/manual/source/partials/_footer.html.slim](docs/manual/source/partials/_footer.html.slim)
- [docs/manual/source/partials/_header.html.slim](docs/manual/source/partials/_header.html.slim)
- [docs/manual/source/resources/release.html.md](docs/manual/source/resources/release.html.md)
- [docs/manual/source/sdk/index.html.md](docs/manual/source/sdk/index.html.md)
- [docs/manual/source/start/index.html.md](docs/manual/source/start/index.html.md)
- [docs/manual/source/support/index.html.md.erb](docs/manual/source/support/index.html.md.erb)

</details>



## Purpose and Overview

Batch Predictions in Apache PredictionIO provides a mechanism for processing large volumes of prediction queries in parallel using Apache Spark. Unlike real-time predictions that process individual queries through a REST API, batch predictions allow you to:

1. Process many queries at once from an input file
2. Generate predictions in bulk for mass auditing purposes
3. Pre-compute predictions to be imported into other systems
4. Leverage Spark's efficient parallelization for high-throughput prediction processing

For information about deploying engines for real-time predictions, see [Deploying an Engine](#9).

## System Architecture and Integration

Batch predictions fit into the overall PredictionIO architecture as shown below:

```mermaid
graph TD
    subgraph "PredictionIO System"
        EventServer["Event Server"] -- "stores events" --> EventStore["Event Store"]
        CLI["PIO CLI"] -- "pio train" --> TrainEngine["Engine Training"]
        TrainEngine -- "reads" --> EventStore
        TrainEngine -- "produces" --> Model["Trained Model"]
        Model -- "loads" --> Deploy["pio deploy"]
        Model -- "loads" --> BatchPredict["pio batchpredict"]
        Deploy -- "serves" --> RestAPI["REST API"]
        Query["Query Input"] -- "real-time predictions" --> RestAPI
        BatchInput["Batch Input File"] -- "bulk queries" --> BatchPredict
        BatchPredict -- "writes" --> BatchOutput["Batch Output Files"]
    end
```

Sources: [docs/manual/source/batchpredict/index.html.md:21-46]

## Batch Prediction Workflow

The detailed workflow of the batch prediction process is illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "PIO CLI"
    participant Engine as "Engine Instance"
    participant Spark as "Spark Context"
    participant Storage as "Model Storage"
    
    User->>CLI: pio batchpredict --input queries.json --output results.json
    CLI->>Storage: Load trained model instance
    Storage-->>CLI: Return model data
    CLI->>Engine: Initialize engine with model
    CLI->>Spark: Create RDD from input file
    Spark-->>CLI: Return queries RDD
    CLI->>Engine: Process predictions using queries RDD
    Engine->>Spark: Execute predictions in parallel
    Spark-->>Engine: Return predictions RDD
    Engine-->>CLI: Return results
    CLI->>Storage: Write results to output directory
    CLI-->>User: Batch process complete
```

Sources: [docs/manual/source/batchpredict/index.html.md:43-139]

## Requirements and Compatibility

The batch prediction functionality requires that all algorithm classes used in the engine must be serializable. This is a specific requirement for batch prediction (beyond what is needed for `pio deploy`).

```mermaid
graph TD
    subgraph "Engine Components"
        DASE["DASE Architecture"]
        DASE --> DS["Data Source"]
        DASE --> P["Preparator"]
        DASE --> A["Algorithm"]
        DASE --> S["Serving"]
    end
    
    A --> |"must be serializable"| BatchPredict["Batch Prediction"]
    BatchPredict --> |"if not serializable"| Error["Serialization Error"]
    BatchPredict --> |"if serializable"| Success["Successful Processing"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

This serialization requirement exists because:

1. Input queries are processed as a Spark RDD
2. Processing occurs in parallel across multiple executor nodes/threads
3. Algorithms must be serialized to be distributed with the Spark job

**Note:** This is already true for PredictionIO's base algorithm classes, but may be broken if you include non-serializable fields in your algorithm constructors.

Sources: [docs/manual/source/batchpredict/index.html.md:31-41]

## Command Line Usage

The batch prediction functionality is accessed through the `pio batchpredict` command with the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--input <value>` | Path to file containing queries (multi-object JSON file with one query object per line) | `batchpredict-input.json` |
| `--output <value>` | Path to directory to receive results | `batchpredict-output.json` |
| `--query-partitions <value>` | Number of partitions for the RDD of queries | Number created by Spark context's `textFile` |
| `--engine-instance-id <value>` | Identifier for the trained instance to use | Latest trained instance |

Additionally, `pio batchpredict` accepts all the same options as `pio deploy` for engine configuration.

Sources: [docs/manual/source/batchpredict/index.html.md:49-85], [docs/manual/source/cli/index.html.md:72]

## Input and Output Format

### Input Format

The input file should be a multi-object JSON file with one query object per line. Each object should match the format expected by the engine's query API:

```json
{"user":"1"}
{"user":"2"}
{"user":"3"}
{"user":"4"}
{"user":"5"}
```

The format matches what you would send in the request body when making a POST request to the engine's REST API when deployed.

### Output Format

The output is written as a multi-object JSON file with one object per line. Each result contains both the original query and the prediction:

```json
{"query":{"user":"1"},"prediction":{"itemScores":[{"item":"1","score":33},{"item":"2","score":32}]}}
{"query":{"user":"3"},"prediction":{"itemScores":[{"item":"2","score":16},{"item":"3","score":12}]}}
```

**Important:** The results are written via Spark's `saveAsTextFile` method, which means the output will be a directory containing multiple part files:

```
batchpredict-output.json/
  part-00000
  part-00001
  ... (more parts depending on partitioning)
```

Each partition will be written to its own `part-*` file. You can concatenate these parts after processing if needed.

Sources: [docs/manual/source/batchpredict/index.html.md:86-138]

## Example Usage

A complete example workflow:

1. Create an input file with queries:

```json
{"user":"1"}
{"user":"2"}
{"user":"3"}
```

2. Run the batch prediction command:

```bash
pio batchpredict --input my-queries.json --output my-results.json
```

3. After successful completion, examine the results in the output directory:

```
my-results.json/
  part-00000
  part-00001
```

4. Optionally concatenate the parts into a single file:

```bash
cat my-results.json/part-* > my-results-all.json
```

Sources: [docs/manual/source/batchpredict/index.html.md:86-148]

## Performance Considerations

When using batch predictions, consider the following for optimal performance:

1. **Partitioning**: The `--query-partitions` parameter controls parallelism. Setting this to `1` will create a single output file but removes parallelization, reducing performance and potentially causing memory issues.

2. **Memory Requirements**: Ensure your Spark environment has sufficient memory allocated, especially for large models or complex queries.

3. **File Systems**: Both input and output can use any valid Hadoop file URL, including local file system, HDFS, S3, etc.

4. **Post-processing**: For large outputs, consider processing the part files directly rather than concatenating them first, to avoid memory issues.

Sources: [docs/manual/source/batchpredict/index.html.md:73-81], [docs/manual/source/batchpredict/index.html.md:142-148]

## Integration with Data Pipelines

Batch predictions are particularly valuable for integrating PredictionIO with broader data workflows:

```mermaid
graph LR
    subgraph "Data Pipeline Integration"
        ETL["ETL Process"] --> |"produces"| BatchInput["Query File"]
        BatchInput --> BatchPredict["pio batchpredict"]
        BatchPredict --> |"produces"| BatchOutput["Results"]
        BatchOutput --> Warehouse["Data Warehouse"]
        BatchOutput --> Analytics["Analytics System"]
        BatchOutput --> Reports["Reporting"]
    end
```

Common use cases include:
- Pre-computing recommendations for a catalog
- Generating predictions for A/B testing evaluation
- Auditing model outputs across different versions
- Creating offline recommendation datasets

Sources: [docs/manual/source/batchpredict/index.html.md:22-26]

## Troubleshooting

If you encounter issues with batch predictions, consider these common problems:

1. **Serialization Errors**: Ensure all algorithm components are serializable. Use `@transient` annotation for any non-serializable fields.

2. **Memory Errors**: Increase executor memory in Spark configuration if processing large datasets or models.

3. **Empty Results**: Verify that your input file format is correct with one JSON object per line and no empty lines.

4. **Partition Issues**: If some records are missing in output, ensure that the Spark job completed successfully by checking for any error messages.

Sources: [docs/manual/source/batchpredict/index.html.md:31-41]

## Conclusion

Batch predictions provide a powerful complement to real-time predictions in PredictionIO. They allow for efficient bulk processing of queries by leveraging Spark's parallel computing capabilities. This feature is particularly valuable for scenarios where real-time predictions aren't needed or when you need to generate large volumes of predictions for offline use.

---

# Page: Parameter Tuning

# Parameter Tuning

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



Parameter tuning is a crucial step in machine learning engine development that helps you find the optimal configuration for your engine to achieve the best predictive performance. This document explains how to use PredictionIO's evaluation module to systematically test different parameter configurations and select the best one for your specific use case.

For information about specific algorithm implementations and their parameters, see [Algorithm Details](#5.2). For information about evaluation metrics, see [Evaluation and Metrics](#5.4).

## Overview of Parameter Tuning in PredictionIO

In PredictionIO, an engine is instantiated by a set of parameters that define which algorithm to use and configure the algorithm's behavior. The process of finding the optimal set of parameters is facilitated by the evaluation module, which helps you:

1. Define multiple parameter configurations to test
2. Evaluate each configuration using specific metrics
3. Select the best performing parameter set
4. Deploy your engine with the optimal configuration

```mermaid
flowchart TD
    subgraph "Parameter Tuning Workflow"
        EngineParams["EngineParamsGenerator"] --> ParamsList["List of Parameter Configurations"]
        ParamsList --> Evaluation["Evaluation Process"]
        Metrics["Evaluation Metrics"] --> Evaluation
        DataSource["DataSource.readEval()"] --> Evaluation
        Evaluation --> Results["Evaluation Results"]
        Results --> BestParams["Best Parameter Configuration"]
        BestParams --> Deploy["Deploy Engine"]
    end
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:24-41](), [docs/manual/source/evaluation/paramtuning.html.md:138-176]()

## Engine Parameters Structure

PredictionIO engines follow the DASE (Data, Algorithm, Serving, Evaluation) architecture. Engine parameters are organized accordingly:

```mermaid
flowchart TD
    subgraph "Engine Parameters Structure"
        EP["EngineParams"]
        DSP["DataSourceParams"]
        PP["PreparatorParams"]
        AP["AlgorithmParamsList"]
        SP["ServingParams"]
        
        EP --> DSP
        EP --> PP
        EP --> AP
        EP --> SP
        
        AP --> ALG1["Algorithm 1 Params"]
        AP --> ALG2["Algorithm 2 Params"]
        AP --> ALG3["Algorithm n Params"]
        
        ALG1 --> PARAM1["rank"]
        ALG1 --> PARAM2["numIterations"]
        ALG1 --> PARAM3["lambda"]
        ALG1 --> PARAM4["seed"]
    end
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:42-60](). [docs/manual/source/templates/recommendation/evaluation.html.md.erb:74-114]()

## Quick Start: Parameter Tuning with Classification

Let's start with a concrete example using the classification template.

### Setting Up Your Engine For Evaluation

1. Edit the evaluation file to specify your app ID:

```scala
object EngineParamsList extends EngineParamsGenerator {
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appId = <YOUR_APP_ID>, evalK = Some(5)))
  ...
}
```

2. Build your engine and run the evaluation:

```
$ pio build
$ pio eval org.example.classification.AccuracyEvaluation org.example.classification.EngineParamsList
```

3. The evaluation will output results like:

```
[INFO] [MetricEvaluator] Iteration 0
[INFO] [MetricEvaluator] EngineParams: {...}
[INFO] [MetricEvaluator] Result: MetricScores(0.9281045751633987,List())
[INFO] [MetricEvaluator] Iteration 1
[INFO] [MetricEvaluator] EngineParams: {...}
[INFO] [MetricEvaluator] Result: MetricScores(0.9150326797385621,List())
[INFO] [MetricEvaluator] Iteration 2
[INFO] [MetricEvaluator] EngineParams: {...}
[INFO] [MetricEvaluator] Result: MetricScores(0.4444444444444444,List())
```

4. Deploy the engine with the best parameters:

```
$ pio train -v best.json
$ pio deploy -v best.json
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:28-137]()

## The Evaluation Design

PredictionIO's evaluation module tests engine parameters by:

1. Splitting data into training and validation sets
2. Training an engine with each parameter configuration using the training set
3. Evaluating the engine's predictions against the validation set using a metric
4. Selecting the parameter configuration that maximizes the metric score

```mermaid
flowchart TD
    subgraph "K-Fold Validation Process"
        FullData["Complete Dataset"] --> |"Split into K folds"| Folds["K Data Folds"]
        Folds --> |"For each fold i"| Train["Training Set (K-1 folds)"]
        Folds --> |"For each fold i"| Validate["Validation Set (1 fold)"]
        
        Train --> TrainModel["Train Model with Parameters"]
        TrainModel --> Model["Trained Model"]
        
        Model --> Predict["Make Predictions"]
        Validate --> |"Generate queries"| Query["Query"]
        Query --> Predict
        Validate --> |"Actual results"| ActualResult["Actual Results"]
        
        Predict --> PredictedResult["Predicted Results"]
        PredictedResult --> Compare["Compare with Actual"]
        ActualResult --> Compare
        
        Compare --> MetricScore["Metric Score for Fold i"]
        MetricScore --> AggregateScores["Aggregate Scores Across Folds"]
        AggregateScores --> FinalScore["Final Metric Score for Parameters"]
    end
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:140-176](), [docs/manual/source/templates/recommendation/evaluation.html.md.erb:124-147]()

## Evaluation Data Generation

To enable evaluation data generation, you need to implement the `readEval` method in your DataSource component. This method should:

1. Generate multiple tuples of (training, validation) datasets
2. Define the structure of the "actual result" for validation

Here's how the method is implemented in the classification template:

```scala
override
def readEval(sc: SparkContext)
: Seq[(TrainingData, EmptyEvaluationInfo, RDD[(Query, ActualResult)])] = {
  require(!dsp.evalK.isEmpty, "DataSourceParams.evalK must not be None")

  // Read data from data store
  val labeledPoints: RDD[LabeledPoint] = eventsDb.aggregateProperties(...)
  
  // K-fold splitting
  val evalK = dsp.evalK.get
  val indexedPoints: RDD[(LabeledPoint, Long)] = labeledPoints.zipWithIndex

  (0 until evalK).map { idx =>
    val trainingPoints = indexedPoints.filter(_._2 % evalK != idx).map(_._1)
    val testingPoints = indexedPoints.filter(_._2 % evalK == idx).map(_._1)

    (
      new TrainingData(trainingPoints),
      new EmptyEvaluationInfo(),
      testingPoints.map {
        p => (new Query(p.features.toArray), new ActualResult(p.label))
      }
    )
  }
}
```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:178-270]()

## Evaluation Metrics

Metrics quantify how well an engine performs. A good metric should align with your business objectives and help differentiate between good and poor parameter configurations.

### Common Metrics Types

PredictionIO provides several base classes to implement metrics:

1. `AverageMetric`: Calculates the average score across all predictions
2. `OptionAverageMetric`: Similar to AverageMetric but allows skipping certain cases (returning None)

Here's an example implementation of an Accuracy metric:

```scala
case class Accuracy
  extends AverageMetric[EmptyEvaluationInfo, Query, PredictedResult, ActualResult] {
  def calculate(query: Query, predicted: PredictedResult, actual: ActualResult)
  : Double = (if (predicted.label == actual.label) 1.0 else 0.0)
}
```

For recommendation engines, more complex metrics like Precision@K can be used:

```scala
object ComprehensiveRecommendationEvaluation extends Evaluation {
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

Sources: [docs/manual/source/evaluation/paramtuning.html.md:291-309](), [docs/manual/source/templates/recommendation/evaluation.html.md.erb:291-342](), [docs/manual/source/evaluation/metricbuild.html.md:28-124]()

## Parameters Generation

To test different parameter configurations, implement an `EngineParamsGenerator`. The simplest approach is to explicitly list all the parameter sets you want to evaluate:

```scala
object EngineParamsList extends EngineParamsGenerator {
  // Define base parameters common to all configurations
  private[this] val baseEP = EngineParams(
    dataSourceParams = DataSourceParams(appId = 18, evalK = Some(5)))

  // List all parameter configurations to test
  engineParamsList = Seq(
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(10.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(100.0)))),
    baseEP.copy(algorithmParamsList = Seq(("naive", AlgorithmParams(1000.0)))))
}
```

This generator creates three engine parameter configurations with different smoothing values (lambda) for a Naive Bayes algorithm.

Sources: [docs/manual/source/evaluation/paramtuning.html.md:325-346]()

## Running the Evaluation

To run the evaluation process:

1. Build your engine:
   ```
   $ pio build
   ```

2. Run the evaluation with your Evaluation object and EngineParamsGenerator:
   ```
   $ pio eval org.example.classification.AccuracyEvaluation org.example.classification.EngineParamsList
   ```

3. Analyze the results:
   ```
   # engine params evaluated: 3
   Optimal Engine Params:
     {
     "dataSourceParams":{
       "":{
         "appId":19,
         "evalK":5
       }
     },
     ...
     "algorithmParamsList":[
       {
         "naive":{
           "lambda":10.0
         }
       }
     ],
     ...
   }
   Metrics:
     org.example.classification.Accuracy: 0.9281045751633987
   ```

4. Deploy with the best parameters:
   ```
   $ pio train -v best.json
   $ pio deploy -v best.json
   ```

Sources: [docs/manual/source/evaluation/paramtuning.html.md:356-416]()

## Best Practices for Parameter Tuning

1. **Start with reasonable ranges**: Begin with wide ranges to understand the parameter space, then narrow down for fine-tuning.

2. **Use multiple metrics**: Evaluate your engine with multiple metrics to get a more comprehensive view of its performance.

3. **Consider cross-validation**: The higher the `evalK` value, the more robust your evaluation, but at the cost of longer training time.

4. **Test and validation separation**: For critical applications, consider having a separate test set that isn't used during parameter tuning to get an unbiased estimate of your final model's performance.

5. **Algorithm-specific considerations**:
   - For ALS in recommendation engines, parameters like `rank`, `numIterations`, and `lambda` significantly impact performance
   - For Naive Bayes classification, the `lambda` smoothing parameter is crucial
   - For Random Forest, parameters like `numTrees` and `maxDepth` control model complexity

6. **Don't overfit**: Be cautious of configurations that perform extremely well on your validation data but might not generalize to new data.

Sources: [docs/manual/source/evaluation/paramtuning.html.md:418-426](), [docs/manual/source/templates/recommendation/evaluation.html.md.erb:326-342](), [docs/manual/source/templates/classification/add-algorithm.html.md:53-61]()

## Parameter Tuning with Multiple Algorithms

PredictionIO supports engines with multiple algorithms. When tuning such engines, you need to specify parameters for each algorithm:

```json
{
  "algorithms": [
    {
      "name": "als",
      "params": {
        "rank": 10,
        "numIterations": 20,
        "lambda": 0.01,
        "seed": 3
      }
    },
    {
      "name": "randomforest",
      "params": {
        "numClasses": 4,
        "numTrees": 5,
        "maxDepth": 4,
        "maxBins": 100
      }
    }
  ]
}
```

During evaluation, all algorithms will be trained and their predictions combined by the Serving component.

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:367-398](), [docs/manual/source/templates/classification/add-algorithm.html.md:119-162]()

## Conclusion

Parameter tuning is an essential step in developing high-performance prediction engines. PredictionIO's evaluation module provides a structured approach to finding optimal parameters, helping you deliver the best possible predictions to your users. By following the processes and best practices outlined in this document, you can systematically improve your engine's performance.

---

# Page: Custom Algorithms

# Custom Algorithms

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



This document explains how to create and implement custom algorithms in Apache PredictionIO. It covers the architecture for algorithm integration, implementation requirements, and best practices for developing your own algorithms. For information about parameter tuning for algorithms, see [Hyperparameter Tuning](#9.2).

## Algorithm Integration Architecture

PredictionIO follows the DASE (Data Source, Algorithm, Serving, Evaluation) architecture, where the Algorithm component is responsible for training a model and making predictions. Custom algorithms can be created to implement different machine learning techniques or to adapt existing algorithms to specific use cases.

```mermaid
flowchart TD
    subgraph "DASE Architecture"
        DS["Data Source"] --> P["Preparator"]
        P --> A["Algorithm"]
        A --> S["Serving"]
    end
    
    subgraph "Algorithm Component"
        TD["TrainingData"] --> Train["train()"]
        Train --> Model["Model"]
        Model --> Predict["predict()"]
        Query["Query"] --> Predict
        Predict --> PR["PredictedResult"]
    end
    
    Engine["Engine Factory"] --> DASE
    CustomAlgo["Custom Algorithm Implementation"] --> A
```

Sources: [docs/manual/source/partials/shared/dase/_dase.html.md.erb:17-27](), [docs/manual/source/templates/classification/dase.html.md.erb:74-82]()

## Types of Algorithms

PredictionIO supports two main types of algorithm interfaces, which differ based on how the trained model is handled:

| Algorithm Type | Model Storage | Use Case |
|---------------|--------------|----------|
| `P2LAlgorithm` | Automatically serialized | Models without RDD data (smaller models) |
| `PAlgorithm` | Manual persistence required | Models containing RDD data (distributed models) |

### P2LAlgorithm

Use this interface when your model is relatively small and doesn't contain RDD elements. PredictionIO automatically handles the serialization and persistence of your model.

### PAlgorithm

Use this interface when your model contains RDD elements that need to be distributed. With this type, you must implement explicit persistence methods in your model.

```mermaid
classDiagram
    class IAlgorithm {
        <<interface>>
        +train(sc, data): Model
        +predict(model, query): PredictedResult
    }
    
    class P2LAlgorithm {
        <<interface>>
        +train(sc, data): Model
        +predict(model, query): PredictedResult
    }
    
    class PAlgorithm {
        <<interface>>
        +train(sc, data): Model
        +predict(model, query): PredictedResult
    }
    
    class CustomAlgorithm {
        +AlgorithmParams ap
        +train(sc, data): Model
        +predict(model, query): PredictedResult
    }
    
    IAlgorithm <|-- P2LAlgorithm
    IAlgorithm <|-- PAlgorithm
    P2LAlgorithm <|-- CustomAlgorithm
```

Sources: [docs/manual/source/templates/vanilla/dase.html.md.erb:28-33]()

## Implementing a Custom Algorithm

To implement a custom algorithm, create a new class that extends either `P2LAlgorithm` or `PAlgorithm` and implement the required methods.

### Basic Structure

```scala
class MyCustomAlgorithm(val ap: AlgorithmParams) 
  extends P2LAlgorithm[PreparedData, Model, Query, PredictedResult] {
  
  def train(sc: SparkContext, data: PreparedData): Model = {
    // Implementation of the training logic
    // Return a Model object
  }
  
  def predict(model: Model, query: Query): PredictedResult = {
    // Implementation of the prediction logic
    // Return a PredictedResult object
  }
}
```

### Algorithm Parameters

Create a case class to define parameters for your algorithm. These parameters will be loaded from the engine.json configuration file.

```scala
case class AlgorithmParams(
  param1: Double,
  param2: Int,
  param3: String
) extends Params
```

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:49-61](), [docs/manual/source/templates/classification/dase.html.md.erb:238-246]()

## Training Implementation

The `train` method is responsible for creating a predictive model using the prepared data. It takes two parameters:

1. `sc`: SparkContext - Used for distributed computing operations
2. `data`: PreparedData - The prepared data from the Data Preparator

```scala
def train(sc: SparkContext, data: PreparedData): Model = {
  // Use a machine learning algorithm to train a model
  // For example, with MLlib:
  val model = SomeMLlibAlgorithm.train(
    data.trainingData,
    ap.param1,
    ap.param2
  )
  
  // Return your model object
  new Model(model)
}
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:284-369](), [docs/manual/source/templates/classification/dase.html.md.erb:202-216]()

## Prediction Implementation

The `predict` method uses the trained model to make predictions for new data. It takes two parameters:

1. `model`: Model - The trained model returned by the `train` method
2. `query`: Query - The prediction query containing input features

```scala
def predict(model: Model, query: Query): PredictedResult = {
  // Use the model to make predictions
  val predictedValue = model.somePredictionMethod(
    extractFeaturesFromQuery(query)
  )
  
  // Return the prediction result
  PredictedResult(predictedValue)
}
```

Sources: [docs/manual/source/templates/similarproduct/dase.html.md.erb:483-541](), [docs/manual/source/templates/classification/dase.html.md.erb:258-269]()

## Model Persistence

### For P2LAlgorithm

Models created by P2LAlgorithm are automatically persisted by PredictionIO, so no additional code is needed.

### For PAlgorithm

Models created by PAlgorithm must implement persistence manually:

```scala
class Model(
  val someData: Int,
  val someRDD: RDD[Double]
) extends IPersistentModel[AlgorithmParams] {
  
  def save(id: String, params: AlgorithmParams, sc: SparkContext): Boolean = {
    // Save RDD data
    someRDD.saveAsObjectFile(s"/path/to/$id/rdd")
    // Save non-RDD data
    sc.parallelize(Seq(someData)).saveAsObjectFile(s"/path/to/$id/data")
    true
  }
}

object ModelCompanion extends IPersistentModelLoader[AlgorithmParams, Model] {
  def apply(id: String, params: AlgorithmParams, sc: SparkContext): Model = {
    // Load the saved model data
    val someRDD = sc.objectFile[Double](s"/path/to/$id/rdd")
    val someData = sc.objectFile[Int](s"/path/to/$id/data").first()
    new Model(someData, someRDD)
  }
}
```

Sources: [docs/manual/source/templates/vanilla/dase.html.md.erb:73-109]()

## Registering Custom Algorithms

To use your custom algorithm, you need to register it in the Engine Factory and configure it in the engine.json file.

### Registering in Engine.scala

```scala
object RecommendationEngine extends IEngineFactory {
  def apply() = {
    new Engine(
      classOf[DataSource],
      classOf[Preparator],
      Map(
        "als" -> classOf[ALSAlgorithm],
        "myCustomAlgo" -> classOf[MyCustomAlgorithm]  // Add your algorithm here
      ),
      classOf[Serving])
  }
}
```

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:111-127](), [docs/manual/source/templates/similarproduct/dase.html.md.erb:71-81]()

### Configuring in engine.json

```json
{
  "algorithms": [
    {
      "name": "myCustomAlgo",
      "params": {
        "param1": 10.0,
        "param2": 20,
        "param3": "someValue"
      }
    }
  ]
}
```

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:132-152](), [docs/manual/source/templates/similarproduct/dase.html.md.erb:424-440]()

## Working with Multiple Algorithms

You can implement and use multiple algorithms in a single engine. The prediction results from all algorithms will be passed to the Serving component, which can combine them in different ways.

```mermaid
flowchart TD
    Query["Query"] --> Engine
    
    subgraph "Engine"
        Engine --> Algo1["Algorithm 1"]
        Engine --> Algo2["Algorithm 2"]
        Engine --> Algo3["Algorithm 3"]
        
        Algo1 --> Model1["Model 1"]
        Algo2 --> Model2["Model 2"]
        Algo3 --> Model3["Model 3"]
        
        Model1 --> PR1["PredictedResult 1"]
        Model2 --> PR2["PredictedResult 2"]
        Model3 --> PR3["PredictedResult 3"]
        
        PR1 --> Serving["Serving Component"]
        PR2 --> Serving
        PR3 --> Serving
    end
    
    Serving --> FinalResult["Final PredictedResult"]
```

### Combining Multiple Algorithm Results in Serving

The Serving component is responsible for combining the results from multiple algorithms into a single prediction result.

```scala
class Serving extends LServing[Query, PredictedResult] {
  override def serve(query: Query, 
                   predictedResults: Seq[PredictedResult]): PredictedResult = {
    // Combine results from all algorithms
    val combinedScores = predictedResults.flatMap(_.itemScores)
      .groupBy(_.item)
      .mapValues(itemScores => itemScores.map(_.score).sum)
      .toArray
      .sortBy(-_._2)
      .take(query.num)
      .map { case (item, score) => ItemScore(item, score) }
    
    PredictedResult(combinedScores)
  }
}
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:289-336]()

## Specialized Algorithm Types

There are special algorithm implementations for specific use cases:

### MLlib Integration

Many algorithms in PredictionIO integrate with Spark MLlib. For example:

1. **ALS (Alternating Least Squares)** - For collaborative filtering recommendation systems
2. **Naive Bayes** - For classification tasks
3. **Random Forest** - For classification and regression tasks

When integrating with MLlib algorithms, you typically need to:

1. Convert data from the PredictionIO format to the format expected by the MLlib algorithm
2. Train the MLlib model
3. Convert the predictions from the MLlib model back to the format expected by PredictionIO

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:42-48](), [docs/manual/source/templates/recommendation/dase.html.md.erb:83-96]()

## Examples of Custom Algorithm Implementations

### Example 1: Extending an Existing Algorithm

This example shows how to create a new algorithm that extends an existing one:

```scala
// Extends original ALSAlgorithm and override train() function
class LikeAlgorithm(ap: ALSAlgorithmParams) extends ALSAlgorithm(ap) {
  override def train(sc: SparkContext, data: PreparedData): ALSModel = {
    // Custom implementation of the train method
    // ...
    
    // Train the MLlib model
    val m = ALS.trainImplicit(
      ratings = mllibRatings,
      rank = ap.rank,
      iterations = ap.numIterations,
      lambda = ap.lambda,
      blocks = -1,
      alpha = 1.0,
      seed = seed)
    
    // Return the model
    new ALSModel(
      productFeatures = m.productFeatures.collectAsMap.toMap,
      itemStringIntMap = itemStringIntMap,
      items = items
    )
  }
}
```

Sources: [docs/manual/source/templates/similarproduct/multi-events-multi-algos.html.md.erb:189-278]()

### Example 2: Creating a New Algorithm Implementation

This example shows how to create a completely new algorithm:

```scala
class RandomForestAlgorithm(val ap: RandomForestAlgorithmParams)
  extends P2LAlgorithm[PreparedData, RandomForestModel, Query, PredictedResult] {

  def train(sc: SparkContext, data: PreparedData): RandomForestModel = {
    // Empty categoricalFeaturesInfo indicates all features are continuous
    val categoricalFeaturesInfo = Map[Int, Int]()
    RandomForest.trainClassifier(
      data.labeledPoints,
      ap.numClasses,
      categoricalFeaturesInfo,
      ap.numTrees,
      ap.featureSubsetStrategy,
      ap.impurity,
      ap.maxDepth,
      ap.maxBins)
  }

  def predict(model: RandomForestModel, query: Query): PredictedResult = {
    val label = model.predict(Vectors.dense(
      Array(query.attr0, query.attr1, query.attr2)
    ))
    PredictedResult(label)
  }
}
```

Sources: [docs/manual/source/templates/classification/add-algorithm.html.md:77-108]()

## Best Practices for Custom Algorithm Development

1. **Start by extending existing algorithms** when possible
2. **Understand the data format** expected by both PredictionIO and the underlying ML library
3. **Properly manage algorithm parameters** by defining them in a case class and loading from engine.json
4. **Use appropriate algorithm type** (P2LAlgorithm or PAlgorithm) based on your model's characteristics
5. **Implement proper model persistence** for PAlgorithm implementations
6. **Optimize for performance** in both training and prediction phases
7. **Test with evaluation metrics** to ensure your algorithm performs as expected

## Conclusion

Custom algorithms are a powerful way to extend PredictionIO to support your specific machine learning needs. By following the architecture and implementation patterns described in this guide, you can create algorithms that integrate seamlessly with the PredictionIO engine framework.

For more information on tuning algorithm parameters, see [Hyperparameter Tuning](#9.2), and for examples of implementing evaluation metrics for your algorithms, see [Building Evaluation Metrics](#5.4).