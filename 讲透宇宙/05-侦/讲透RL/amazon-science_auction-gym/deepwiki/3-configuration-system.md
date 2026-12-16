<!-- source: DeepWiki mcp.deepwiki.com · repo amazon-science/auction-gym · page 3 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [README.md](README.md)

</details>



The Configuration System in AuctionGym provides a flexible framework for defining and controlling all aspects of auction simulations without modifying code. This page describes how to configure simulations using JSON configuration files, their structure, and how they relate to the underlying simulation components.

For information about specific auction type configurations, see [First-Price Auction Configurations](#3.1) and [Second-Price Auction Configurations](#3.2).

## Overview

AuctionGym uses JSON configuration files to define simulation parameters, auction mechanisms, agent behaviors, and output settings. These configuration files serve as the primary interface for researchers to design and execute experiments.

```mermaid
graph TD
    A["Configuration File (.json)"] --> B["Main Simulation"]
    B --> C["Generate Results"]
    
    subgraph "Configuration Components"
        E1["Simulation Parameters"]
        E2["Auction Parameters"]
        E3["Agent Configurations"]
        E4["Output Settings"]
    end
    
    A --> E1
    A --> E2
    A --> E3
    A --> E4
```

Sources: [README.md:28-30](), [CONFIG.md:3-5]()

## Configuration File Structure

A typical configuration file contains four main sections:

1. **Simulation parameters** - Define the experiment scale and randomization
2. **Auction parameters** - Specify auction mechanism and context modeling
3. **Agent configurations** - Define bidder types and behaviors
4. **Output parameters** - Specify where results should be stored

The following diagram illustrates the hierarchical structure of a configuration file:

```mermaid
graph TD
    A["Configuration File"] --> B["Simulation Parameters"]
    A --> C["Auction Parameters"]
    A --> D["Agent Configurations"]
    A --> E["Output Parameters"]
    
    B --> B1["random_seed"]
    B --> B2["num_runs"]
    B --> B3["num_iter"]
    B --> B4["rounds_per_iter"]
    B --> B5["num_participants_per_round"]
    
    C --> C1["allocation"]
    C --> C2["embedding_size"]
    C --> C3["embedding_var"]
    C --> C4["obs_embedding_size"]
    
    D --> D1["List of Agent Configs"]
    D1 --> D1A["Agent 1"]
    D1 --> D1B["Agent 2"]
    D1 --> D1C["..."]
    
    D1A --> D1A1["name"]
    D1A --> D1A2["num_copies"]
    D1A --> D1A3["num_items"]
    D1A --> D1A4["allocator"]
    D1A --> D1A5["bidder"]
    
    E --> E1["output_dir"]
```

Sources: [CONFIG.md:8-22]()

## Simulation Parameters

Simulation parameters control the overall experiment design, including:

| Parameter | Description |
|-----------|-------------|
| `random_seed` | Seed for the random number generator to ensure reproducibility |
| `num_runs` | Number of experiment runs to average results over |
| `num_iter` | Number of iterations; agents update beliefs after each iteration |
| `rounds_per_iter` | Number of auction rounds per iteration |
| `num_participants_per_round` | Number of agents participating in each auction round |

Example simulation parameter section:
```json
{
  "random_seed": 42,
  "num_runs": 5,
  "num_iter": 20,
  "rounds_per_iter": 100,
  "num_participants_per_round": 10
}
```

Sources: [CONFIG.md:9-15]()

## Auction Parameters

Auction parameters define the auction mechanism and the embedding characteristics:

| Parameter | Description |
|-----------|-------------|
| `allocation` | Auction mechanism type ("FirstPrice" or "SecondPrice") |
| `embedding_size` | Dimensionality of context and item embeddings |
| `embedding_var` | Variance of the Gaussian from which embeddings are sampled |
| `obs_embedding_size` | Dimensionality of observable context embeddings |

Example auction parameter section:
```json
{
  "allocation": "SecondPrice",
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 5
}
```

Sources: [CONFIG.md:16-19]()

## Agent Configuration

The agent configuration section defines the behavior of bidding agents in the simulation. It contains a list of agent configurations, each specifying:

```mermaid
graph TD
    A["Agent Configuration"] --> B["Basic Properties"]
    A --> C["Allocator Configuration"]
    A --> D["Bidder Configuration"]
    
    B --> B1["name - unique identifier"]
    B --> B2["num_copies - number of similar agents"]
    B --> B3["num_items - size of ad catalog"]
    
    C --> C1["allocator_type"]
    C --> C2["allocator_parameters"]
    
    C1 --> C1A["OracleAllocator"]
    C1 --> C1B["PyTorchLogisticRegressionAllocator"]
    
    D --> D1["bidder_type"]
    D --> D2["bidder_parameters"]
    
    D1 --> D1A["TruthfulBidder"]
    D1 --> D1B["ValueLearningBidder"]
    D1 --> D1C["PolicyLearningBidder"]
    D1 --> D1D["DoublyRobustBidder"]
```

The agent configuration maps directly to the agent component classes in the codebase:

```mermaid
classDiagram
    class Agent {
        +name: string
        +num_items: int
        +item_values: array
        +allocator: Allocator
        +bidder: Bidder
        +update()
        +bid()
        +select_item()
        +charge()
    }
    
    class Allocator {
        <<interface>>
        +estimate_CTR()
        +update()
    }
    
    class Bidder {
        <<interface>>
        +bid()
        +update()
    }
    
    class OracleAllocator {
        +estimate_CTR()
    }
    
    class PyTorchLogisticRegressionAllocator {
        +embedding_size: int
        +num_items: int
        +estimate_CTR()
        +update()
    }
    
    class TruthfulBidder {
        +bid()
    }
    
    class ValueLearningBidder {
        +gamma_sigma: float
        +init_gamma: float
        +bid()
        +update()
    }
    
    Agent o-- Allocator
    Agent o-- Bidder
    Allocator <|-- OracleAllocator
    Allocator <|-- PyTorchLogisticRegressionAllocator
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
```

Example agent configuration section:
```json
{
  "agents": [
    {
      "name": "TruthfulAgent",
      "num_copies": 5,
      "num_items": 10,
      "allocator": {
        "type": "OracleAllocator"
      },
      "bidder": {
        "type": "TruthfulBidder"
      }
    },
    {
      "name": "LearningAgent",
      "num_copies": 5,
      "num_items": 10,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "embedding_size": 5,
        "num_items": 10
      },
      "bidder": {
        "type": "ValueLearningBidder",
        "gamma_sigma": 0.1,
        "init_gamma": 0.0
      }
    }
  ]
}
```

Sources: [CONFIG.md:24-38]()

## Available Allocator Types

The allocator component determines which item to show for a given context and estimates the click-through rate (CTR):

1. **OracleAllocator** - Has perfect knowledge of the true CTRs
2. **PyTorchLogisticRegressionAllocator** (also referred to as LogisticTSAllocator) - Uses logistic regression with Thompson Sampling to learn CTRs

Parameters for PyTorchLogisticRegressionAllocator:
- `embedding_size` - Dimensionality of the feature space
- `num_items` - Number of items in the catalog

Sources: [CONFIG.md:35-36]()

## Available Bidder Types

The bidder component determines the bidding strategy:

1. **TruthfulBidder** - Bids the true expected value (no bid shading)
2. **ValueLearningBidder** - Learns values from historical data and applies bid shading
3. **PolicyLearningBidder** - Directly learns bidding policies without explicit value learning
4. **DoublyRobustBidder** - Combines value learning with policy learning

Parameters for learning bidders typically include:
- `gamma_sigma` - Controls exploration in the bidding strategy
- `init_gamma` - Initial bid shading factor

Sources: [CONFIG.md:37]()

## Output Configuration

The output configuration specifies where simulation results should be stored:

| Parameter | Description |
|-----------|-------------|
| `output_dir` | Path to the directory where results will be saved |

Example output configuration:
```json
{
  "output_dir": "results/my_experiment"
}
```

The system will create this directory if it doesn't exist and will store CSV files with raw metrics and PDF files with visualizations.

Sources: [README.md:36-37](), [CONFIG.md:21-22]()

## Configuration Processing Flow

The following diagram illustrates how configuration files are processed by the system:

```mermaid
flowchart LR
    A["JSON Config File"] --> B["Config Parser"]
    B --> C["Simulation Engine"]
    C --> D["Agent Creation"]
    D --> E["Allocator Instantiation"]
    D --> F["Bidder Instantiation"]
    
    E --> G["Run Simulation"]
    F --> G
    
    G --> H["Generate Results"]
    H --> I["CSV Metrics"]
    H --> J["Visualizations"]
```

Sources: [README.md:28-38]()

## Example Configuration

Here's a simple example of a complete configuration file for a second-price auction with truthful bidders:

```json
{
  "random_seed": 42,
  "num_runs": 5,
  "num_iter": 20,
  "rounds_per_iter": 100,
  "num_participants_per_round": 10,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 5,
  "allocation": "SecondPrice",
  "agents": [
    {
      "name": "TruthfulAgent",
      "num_copies": 10,
      "num_items": 10,
      "allocator": {
        "type": "OracleAllocator"
      },
      "bidder": {
        "type": "TruthfulBidder"
      }
    }
  ],
  "output_dir": "results/sp_truthful"
}
```

To run the simulation with this configuration:

```
python src/main.py config/SP_Oracle.json
```

Sources: [README.md:32-34]()

## Configuration Guidelines

When creating configuration files, consider the following guidelines:

1. Use descriptive names for agents to make results interpretable
2. Ensure the `random_seed` is set to enable reproducibility
3. Run multiple runs (`num_runs` > 1) to get statistically significant results
4. Set the `num_iter` and `rounds_per_iter` based on the learning curve of your agents
5. Ensure that `num_participants_per_round` reflects realistic competition levels
6. Store different experiments in separate output directories

Sources: [README.md:28-38](), [CONFIG.md:3-38]()

---

