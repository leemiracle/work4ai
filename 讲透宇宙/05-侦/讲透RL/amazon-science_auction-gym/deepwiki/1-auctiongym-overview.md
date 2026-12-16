<!-- source: DeepWiki mcp.deepwiki.com · repo amazon-science/auction-gym · page 1 AuctionGym Overview · fetched 2026-12-07 -->

# AuctionGym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope

AuctionGym is a simulation environment that enables reproducible offline evaluation of bidding strategies in online advertising auctions. It provides a framework for benchmarking and comparing different approaches to ad allocation and bidding, particularly focusing on bandit and reinforcement learning methods.

The system addresses key challenges in offline evaluation of bidding strategies:
- Lack of publicly available datasets
- Difficulty in obtaining experimental data with diverse interventions
- Challenges of Goodhart's Law ("when a measure becomes a target, it ceases to be a good measure")

For installation instructions, see [Installation & Dependencies](#1.1), and for a quick-start guide, see [Getting Started](#1.2).

Sources: [README.md:1-14]()

## System Architecture

### High-Level Architecture

AuctionGym employs a modular, configuration-driven architecture that simulates online advertising auctions.

```mermaid
graph TD
    Config["Configuration Files (.json)"] --> Main["main.py"]
    Main --> Parser["parse_config()"]
    Parser --> AgentInst["instantiate_agents()"]
    Parser --> AuctionInst["instantiate_auction()"]
    AgentInst --> SimRun["simulation_run()"]
    AuctionInst --> SimRun
    SimRun --> Results["Results Collection"]
    Results --> CSV["CSV Output"]
    Results --> Vis["Visualization"]
    
    Agent["Agent.py"] --- Bidder["Bidder.py"]
    Agent --- Allocator["BidderAllocation.py"]
    AuctionClass["Auction.py"] --- AuctionMech["AuctionAllocation.py"]
    
    AgentInst --> Agent
    AuctionInst --> AuctionClass
```

The entry point is `main.py`, which:
1. Parses JSON configuration files
2. Initializes the random number generator for reproducibility
3. Creates agents with specified bidding and allocation strategies
4. Sets up the auction environment
5. Runs multiple simulation iterations
6. Collects performance metrics
7. Generates visualizations and CSV output

Sources: [src/main.py:1-35](), [src/main.py:112-156]()

### Simulation Workflow

```mermaid
sequenceDiagram
    participant Config as "Configuration File"
    participant Main as "main.py"
    participant Agent as "Agent"
    participant Auction as "Auction"
    participant Results as "Results Processing"
    
    Config->>Main: Load configuration
    Main->>Main: Parse configuration
    Main->>Agent: Instantiate agents
    Main->>Auction: Instantiate auction
    
    loop For each run
        loop For each iteration
            loop For each round
                Auction->>Agent: Request bid
                Agent->>Auction: Submit bid
                Auction->>Auction: Determine winner
                Auction->>Agent: Notify outcome
                Agent->>Agent: Update strategies
            end
            Main->>Results: Collect metrics
        end
    end
    
    Results->>Results: Generate CSV files
    Results->>Results: Create visualizations
```

Sources: [src/main.py:112-156](), [src/main.py:227-345]()

## Core Components

### Agent

The `Agent` class represents participants in the auction. Each agent:
- Has a set of items with associated values
- Employs a bidding strategy (via a `Bidder` object)
- Uses an allocation strategy (via an `Allocator` object)
- Tracks its performance through various metrics

```mermaid
classDiagram
    class Agent {
        +name: string
        +num_items: int
        +item_values: array
        +allocator: Allocator
        +bidder: Bidder
        +memory: int
        +update(iteration, plot)
        +bid(item_index, context)
        +select_item(context)
        +charge(price)
    }
    
    Agent o-- "1" Bidder: has
    Agent o-- "1" Allocator: has
```

Sources: [src/main.py:80-95]()

### Bidding Strategies

The `Bidder` classes implement different approaches to determine bid values:

```mermaid
classDiagram
    class Bidder {
        <<interface>>
        +truthful: bool
        +bid(item_value)
        +update(rewards)
    }
    
    class TruthfulBidder {
        +truthful = True
        +bid(item_value)
    }
    
    class ValueLearningBidder {
        +truthful = False
        +gamma_sigma: float
        +gammas: array
        +bid(item_value)
        +update(rewards)
    }
    
    class PolicyLearningBidder {
        +truthful = False
        +gamma_sigma: float
        +gammas: tensor
        +bid(item_value)
        +update(rewards)
    }
    
    class DoublyRobustBidder {
        +truthful = False
        +gamma_sigma: float
        +gammas: tensor
        +bid(item_value)
        +update(rewards)
    }
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
```

- **TruthfulBidder**: Bids the true value of items (optimal for second-price auctions)
- **ValueLearningBidder**: Learns empirical bid shading factors based on historical outcomes
- **PolicyLearningBidder**: Uses reinforcement learning to optimize bidding policy
- **DoublyRobustBidder**: Combines value and policy learning approaches

Sources: [src/main.py:15](), [src/main.py:142-145]()

### Allocation Strategies

Allocation strategies determine which item to bid on in a given context:

```mermaid
classDiagram
    class Allocator {
        <<interface>>
        +estimate_CTR(item_index, context)
        +update(rewards)
    }
    
    class OracleAllocator {
        +item_embeddings: array
        +estimate_CTR(item_index, context)
        +update_item_embeddings(embeddings)
    }
    
    class LogisticTSAllocator {
        +embedding_size: int
        +num_items: int
        +estimate_CTR(item_index, context)
        +update(rewards)
    }
    
    Allocator <|-- OracleAllocator
    Allocator <|-- LogisticTSAllocator
```

- **OracleAllocator**: Has perfect information about Click-Through Rates (CTRs)
- **LogisticTSAllocator**: Uses Thompson Sampling with logistic regression to estimate CTRs

Sources: [src/main.py:16](), [src/main.py:92-93]()

### Auction Mechanisms

AuctionGym supports different auction mechanisms:

```mermaid
classDiagram
    class AuctionAllocation {
        <<interface>>
        +get_allocation(bids, slots)
    }
    
    class FirstPrice {
        +get_allocation(bids, slots)
    }
    
    class SecondPrice {
        +get_allocation(bids, slots)
    }
    
    AuctionAllocation <|-- FirstPrice
    AuctionAllocation <|-- SecondPrice
```

- **FirstPrice**: Highest bidder wins and pays their bid
- **SecondPrice**: Highest bidder wins but pays the second-highest bid

Sources: [src/main.py:13](), [src/main.py:100]()

## Metrics and Evaluation

AuctionGym collects comprehensive metrics to evaluate bidding strategies:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Net Utility | Revenue minus cost (agent profit) | `agent.net_utility` |
| Gross Utility | Total value gained | `agent.gross_utility` |
| Allocation Regret | Measures suboptimal item selection | `agent.get_allocation_regret()` |
| Estimation Regret | Measures errors in CTR estimation | `agent.get_estimation_regret()` |
| Overbid Regret | Measures excess payment over optimal | `agent.get_overbid_regret()` |
| Underbid Regret | Measures lost opportunity due to underbidding | `agent.get_underbid_regret()` |
| CTR RMSE | Root Mean Square Error of CTR estimation | `agent.get_CTR_RMSE()` |
| CTR Bias | Systematic bias in CTR estimation | `agent.get_CTR_bias()` |
| Shading Factors | How much bids are shaded below true values | `agent.bidder.gammas` |

These metrics are collected during simulation and visualized through plots:

```mermaid
flowchart LR
    A["Raw Agent Data"] --> B["Net Utility"]
    A --> C["Gross Utility"]
    A --> D["Regret Metrics"]
    A --> E["CTR Estimation"]
    A --> F["Bid Shading"]
    
    B & C & D & E & F --> G["CSV Output"]
    B & C & D & E & F --> H["Visualization"]
    
    G --> I["Analysis"]
    H --> I
```

Sources: [src/main.py:131-145](), [src/main.py:270-295]()

## Configuration System

AuctionGym is driven by JSON configuration files that define all aspects of the simulation:

```mermaid
graph TD
    Config["Configuration File"] --> SimParams["Simulation Parameters"]
    Config --> AuctionParams["Auction Parameters"]
    Config --> AgentParams["Agent Parameters"]
    Config --> OutputParams["Output Parameters"]
    
    SimParams --> rng["random_seed"]
    SimParams --> runs["num_runs"]
    SimParams --> iter["num_iter"]
    SimParams --> rounds["rounds_per_iter"]
    SimParams --> participants["num_participants_per_round"]
    
    AuctionParams --> auction_type["allocation: FirstPrice/SecondPrice"]
    AuctionParams --> embeddings["embedding_size/var/obs_size"]
    
    AgentParams --> agent_type["name"]
    AgentParams --> copies["num_copies"]
    AgentParams --> items["num_items"]
    AgentParams --> allocator_cfg["allocator config"]
    AgentParams --> bidder_cfg["bidder config"]
    
    OutputParams --> output_dir["output_dir"]
```

Key configuration parameters include:
- `random_seed`: Controls randomness for reproducibility
- `num_runs`: Number of independent simulation runs
- `num_iter`: Number of iterations per run
- `rounds_per_iter`: Number of auction rounds per iteration
- `num_participants_per_round`: Number of agents in each auction
- `allocation`: Auction mechanism (FirstPrice/SecondPrice)
- `agents`: Array of agent configurations including bidding and allocation strategies

For detailed configuration options, see [Configuration System](#3).

Sources: [src/main.py:24-74](), [README.md:29-38]()

## Research Use Cases

AuctionGym was developed to support research in online advertising auctions, with particular focus on:

1. **Evaluating bidding strategies**: Compare different bidding algorithms in a controlled environment
2. **Analyzing auction mechanisms**: Study the effects of first-price vs. second-price auctions
3. **Understanding competition effects**: Examine how number of participants affects auction outcomes
4. **Developing bid shading techniques**: Test and refine bid shading approaches for first-price auctions

The framework has been used in published research, including "Off-Policy Learning to Bid with AuctionGym" (KDD '23) and a best paper at AdKDD '22.

For detailed examples and use cases, see [Use Cases and Examples](#4).

Sources: [README.md:3-14](), [README.md:42-64]()

## Getting Started

For a quick introduction to AuctionGym:

1. Run the provided Jupyter notebooks in the `src` directory
2. Explore the effects of competition in second-price auctions
3. Analyze bid shading in first-price auctions

To reproduce research results:

```
python src/main.py config/SP_Oracle.json
```

This will create a `results` directory with CSV files containing metrics and PDF files with visualizations.

For detailed installation instructions and dependencies, see [Installation & Dependencies](#1.1) and for more examples, see [Getting Started](#1.2).

Sources: [README.md:17-38]()

---

