<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 7 CLI Reference · fetched 2026-11-19 -->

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

