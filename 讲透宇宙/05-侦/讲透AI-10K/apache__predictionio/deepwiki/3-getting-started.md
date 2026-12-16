<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 3 Getting Started · fetched 2026-11-19 -->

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

