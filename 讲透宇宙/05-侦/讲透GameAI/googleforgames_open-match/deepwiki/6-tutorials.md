<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 6 Tutorials · fetched 2026-11-12 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/solution/director/go.mod
- tutorials/custom_evaluator/solution/evaluator/go.mod
- tutorials/custom_evaluator/solution/frontend/go.mod
- tutorials/custom_evaluator/solution/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker102/director/go.mod
- tutorials/matchmaker102/frontend/go.mod
- tutorials/matchmaker102/matchfunction/go.mod

</details>



This page provides an overview of the available tutorials for Open Match, a scalable matchmaking framework for online games. These tutorials offer hands-on guidance for implementing matchmaking systems using Open Match, ranging from basic concepts to advanced customizations.

For a high-level introduction to Open Match concepts, see [Core Concepts](#1.1). For deployment information, see [Deployment](#4).

## Tutorial Overview

The Open Match tutorials are designed to progressively build your understanding of the framework. Each tutorial focuses on specific aspects of matchmaking implementation:

| Tutorial | Focus | Complexity |
|----------|-------|------------|
| Getting Started | Basic matchmaking setup and configuration | Beginner |
| Custom Evaluator | Creating your own match evaluator | Intermediate |
| Default Evaluator | Using the built-in evaluator | Beginner |
| Redis Enterprise Cloud | Using Open Match with Redis Enterprise Cloud | Intermediate |
| Scale Testing | Performance testing at scale | Advanced |

## Learning Path

Below is a recommended learning path through the tutorial series:

```mermaid
graph TD
    A["Getting Started"] --> B["Default Evaluator"]
    B --> C["Custom Evaluator"]
    B --> D["Redis Enterprise Cloud"]
    C --> E["Scale Testing"]
    D --> E
```

Sources: 
- tutorials/matchmaker101 directory structure
- tutorials/matchmaker102 directory structure
- tutorials/custom_evaluator directory structure

## Getting Started Tutorial

The Getting Started tutorial (Matchmaker101) introduces the basic components of Open Match and guides you through implementing a simple matchmaking system.

### Components Covered

```mermaid
graph TD
    Client["Game Client"] --> Frontend["Frontend Service"]
    Frontend --> StateStore["State Store (Redis)"]
    
    Director["Director"] --> Backend["Backend Service"]
    MatchFunction["Match Function"] --> Query["Query Service"]
    Backend --> MatchFunction
    
    Backend --> StateStore
    Query --> StateStore
    
    subgraph "Tutorial Components"
        Frontend
        Backend
        MatchFunction
        Director
    end
```

The tutorial implements four main components:

1. **Frontend Service Client**: Creates and manages player tickets
2. **Director**: Initiates matchmaking requests
3. **Match Function**: Implements matchmaking logic
4. **Backend Service Client**: Fetches results and makes assignments

### Tutorial Structure

```mermaid
graph TD
    subgraph "matchmaker101"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
    end

    FE -->|"implements"| Frontend["FrontendService client"]
    MF -->|"implements"| MatchFunc["MatchFunction server"]
    DIR -->|"implements"| Director["BackendService client"]
```

Sources:
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod

## Custom Evaluator Tutorial

The Custom Evaluator tutorial teaches you how to implement a custom evaluator for Open Match. Evaluators are responsible for selecting which matches to create when there are conflicting proposals.

### Architecture with Custom Evaluator

```mermaid
graph TD
    Director["Director"] -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"runs"| MatchFunction["Match Function"]
    MatchFunction -->|"generates proposals"| Backend
    Backend -->|"sends proposals"| Synchronizer["Synchronizer"]
    Synchronizer -->|"evaluates proposals"| CustomEvaluator["Custom Evaluator"]
    CustomEvaluator -->|"returns selections"| Synchronizer
    Synchronizer -->|"returns results"| Backend
```

### Implementation Components

```mermaid
graph TD
    subgraph "custom_evaluator"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
        EVAL["evaluator/"]
        SOL["solution/"]
    end

    FE -->|"implements"| Frontend["FrontendService client"]
    MF -->|"implements"| MatchFunc["MatchFunction server"]
    DIR -->|"implements"| Director["BackendService client"]
    EVAL -->|"implements"| Evaluator["Evaluator server"]
    SOL -->|"contains"| CompleteSolution["Complete solution code"]
```

The tutorial guides you through:

1. Creating a custom evaluator service
2. Implementing evaluation logic
3. Configuring Open Match to use your custom evaluator
4. Testing the complete system

Sources:
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/solution/ directory structure

## Default Evaluator Tutorial

This tutorial explains how to use the built-in evaluator provided by Open Match. The default evaluator simplifies deployment by removing the need to implement a custom evaluation service.

### Default Evaluator Architecture

```mermaid
graph TD
    Director["Director"] -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"runs"| MatchFunction["Match Function"]
    MatchFunction -->|"generates proposals"| Backend
    Backend -->|"sends proposals"| Synchronizer["Synchronizer"]
    Synchronizer -->|"uses built-in"| DefaultEvaluator["Default Evaluator"]
    DefaultEvaluator -->|"returns selections"| Synchronizer
    Synchronizer -->|"returns results"| Backend
```

The tutorial covers:

1. Configuring the default evaluator
2. Setting evaluation criteria (score-based)
3. Testing with different match configurations

Sources:
- Based on repository structure and context

## Redis Enterprise Cloud Tutorial

This tutorial demonstrates how to configure Open Match to use Redis Enterprise Cloud as the state storage backend instead of self-hosted Redis.

### Architecture with Redis Enterprise Cloud

```mermaid
graph TD
    Frontend["Frontend Service"] -->|"stores tickets"| RedisCloud["Redis Enterprise Cloud"]
    Backend["Backend Service"] -->|"reads/writes"| RedisCloud
    Query["Query Service"] -->|"queries for matches"| RedisCloud
    
    subgraph "Cloud Provider"
        RedisCloud
    end
    
    subgraph "Kubernetes Cluster"
        Frontend
        Backend
        Query
    end
```

The tutorial covers:

1. Setting up a Redis Enterprise Cloud instance
2. Configuring Open Match connection strings
3. Securing the connection with TLS
4. Performance considerations

Sources:
- Based on repository structure and context

## Scale Testing Tutorial

The Scale Testing tutorial provides guidance on performance testing Open Match at scale, which is crucial for production deployments.

### Scale Testing Architecture

```mermaid
graph TD
    LoadGenerator["Load Generator"] -->|"creates tickets"| Frontend["Frontend Service"]
    Frontend -->|"stores"| Redis[(Redis)]
    LoadGenerator -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"fetches tickets"| Redis
    Backend -->|"runs"| MatchFunction["Match Function"]
    
    subgraph "Metrics Collection"
        Prometheus["Prometheus"]
        Grafana["Grafana Dashboard"]
    end
    
    Frontend -->|"reports metrics"| Prometheus
    Backend -->|"reports metrics"| Prometheus
    MatchFunction -->|"reports metrics"| Prometheus
    Redis -->|"reports metrics"| Prometheus
    Prometheus -->|"visualizes"| Grafana
```

This tutorial demonstrates:

1. Setting up a load generation environment
2. Configuring metrics collection
3. Running various scale tests (throughput, latency)
4. Analyzing performance bottlenecks
5. Tuning for optimal performance

Sources:
- Based on repository structure and context

## Code Organization

The tutorial code is organized to provide clear examples of each Open Match component:

```mermaid
graph TD
    subgraph "Tutorials Directory"
        MM101["matchmaker101/"]
        MM102["matchmaker102/"]
        CE["custom_evaluator/"]
    end
    
    subgraph "Component Types"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
        EVAL["evaluator/"]
    end
    
    MM101 --- FE
    MM101 --- MF
    MM101 --- DIR
    
    MM102 --- FE
    MM102 --- MF
    MM102 --- DIR
    
    CE --- FE
    CE --- MF
    CE --- DIR
    CE --- EVAL
```

Each tutorial component follows the same structure:
- `main.go` - Entry point for the component
- Configuration files
- Service implementation code

Sources:
- tutorials/matchmaker101 directory structure
- tutorials/matchmaker102 directory structure
- tutorials/custom_evaluator directory structure

## Relationship to Open Match Services

The tutorials demonstrate how to interact with the core Open Match services:

```mermaid
graph TD
    Frontend["Tutorial Frontend"] -->|"uses"| FrontendService["Open Match Frontend Service"]
    MatchFunction["Tutorial MatchFunction"] -->|"implements"| MatchFunctionAPI["Match Function API"]
    Director["Tutorial Director"] -->|"uses"| BackendService["Open Match Backend Service"]
    Evaluator["Tutorial Evaluator"] -->|"implements"| EvaluatorAPI["Evaluator API"]
    
    FrontendService -->|"creates/gets tickets"| Redis[(Redis)]
    BackendService -->|"assigns tickets"| Redis
    MatchFunctionAPI -->|"queries tickets"| QueryService["Open Match Query Service"]
    QueryService -->|"reads from"| Redis
```

Sources:
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod
- tutorials/custom_evaluator/evaluator/go.mod

## Getting Started with Tutorials

To begin working with the tutorials:

1. Clone the Open Match repository:
   ```
   git clone https://github.com/googleforgames/open-match
   ```

2. Navigate to the tutorials directory:
   ```
   cd open-match/tutorials
   ```

3. Follow the README in each tutorial directory for specific instructions

The tutorial code is designed to be modular, allowing you to focus on understanding individual components before combining them into a complete matchmaking system.

---

