<!-- source: DeepWiki mcp.deepwiki.com · repo amazon-science/auction-gym · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Agent.py](src/Agent.py)
- [src/main.py](src/main.py)

</details>



This page documents the overall architecture of the AuctionGym system, explaining the key components and their interactions. AuctionGym is designed as a simulation environment for evaluating bidding strategies in online advertising auctions, with a modular structure that allows different bidding strategies, allocation mechanisms, and auction types to be tested and compared.

For specific details about the agent components that operate within this architecture, see [Agent Components](#2.1). For information about the configuration system used to set up simulations, see [Configuration System](#3).

## High-Level Architecture

```mermaid
graph TD
    subgraph "System Components"
        Config["Configuration Files
        (JSON)"] --> Main["src/main.py
        (Simulation Controller)"]
        Main --> Sim["Auction Simulation"]
        Sim --> Results["Results & Metrics"]
    end

    subgraph "Core Modules"
        Sim --> |uses| Agent["Agent.py
        (Advertiser)"]
        Sim --> |uses| Auction["Auction.py
        (Auction Process)"]
        Agent --> |has| Bidder["Bidder Components"]
        Agent --> |has| Allocator["Allocator Components"]
        Auction --> |uses| AuctionAlloc["AuctionAllocation.py
        (Auction Mechanisms)"]
    end

    Results --> Metrics["Metrics:
    - Utility
    - Regret
    - CTR Estimation"]
    Results --> Visual["Visualizations:
    - Performance Plots
    - Learning Curves"]
```

Sources: [README.md:3-14](), [src/main.py:12-16](), [src/Agent.py:8-11]()

## Key Components

AuctionGym consists of several interconnected components that work together to simulate online advertising auctions:

### 1. Simulation Controller

The central component that coordinates the entire simulation process is implemented in `main.py`. It:
- Parses configuration files
- Instantiates all system components
- Runs the simulation loops
- Collects and processes results

```mermaid
classDiagram
    class Main {
        +parse_config()
        +instantiate_agents()
        +instantiate_auction()
        +simulation_run()
    }
```

Sources: [src/main.py:19-109]()

### 2. Agent Framework

Agents represent individual advertisers in the system. Each agent:
- Has a set of items with associated values
- Contains a bidder component that determines bid amounts
- Contains an allocator component that selects which items to bid on
- Tracks utility and logs auction interactions

```mermaid
classDiagram
    class Agent {
        +name
        +num_items
        +item_values
        +net_utility
        +gross_utility
        +logs
        +allocator
        +bidder
        +select_item()
        +bid()
        +charge()
        +update()
    }
```

Sources: [src/Agent.py:8-130]()

### 3. Auction Mechanism

The auction component manages the auction process:
- Collects bids from agents
- Determines winners according to auction rules
- Charges winners and distributes outcomes
- Supports different auction types (First-Price, Second-Price)

### 4. Bidding and Allocation Components

AuctionGym uses a modular approach to bidding strategies and allocation mechanisms:

```mermaid
classDiagram
    class Bidder {
        <<interface>>
        +bid()
        +update()
    }
    
    class Allocator {
        <<interface>>
        +estimate_CTR()
        +update()
    }
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
    
    Allocator <|-- OracleAllocator
    Allocator <|-- LogisticTSAllocator
```

Sources: [src/main.py:12-16](), [src/Agent.py:24-26]()

## Simulation Flow

The simulation follows a structured flow with nested loops:

```mermaid
flowchart TD
    A["Parse Configuration"] --> B["Initialize Simulation"]
    B --> C["Create Agents"]
    C --> D["Create Auction"]
    
    D --> E["Run Loop"]
    
    subgraph "Run Loop (for statistical significance)"
        E --> F["Iteration Loop"]
        
        subgraph "Iteration Loop (model updates)"
            F --> G["Round Loop"]
            
            subgraph "Round Loop (auction rounds)"
                G --> H["Simulate Auction Round"]
                H --> I["Collect Metrics"]
                I --> J{{"More Rounds?"}}
                J -->|Yes| G
            end
            
            J -->|No| K["Update Agent Models"]
            K --> L{{"More Iterations?"}}
            L -->|Yes| F
        end
        
        L -->|No| M{{"More Runs?"}}
        M -->|Yes| E
    end
    
    M -->|No| N["Process & Visualize Results"]
```

Sources: [src/main.py:112-155](), [src/main.py:184-222]()

## Detailed Component Interactions

The following diagram shows how the different components interact during a single auction round:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Auction as "Auction"
    participant Agent as "Agent"
    participant Allocator as "Allocator"
    participant Bidder as "Bidder"
    
    Main->>+Auction: simulate_opportunity()
    Auction->>Auction: generate_context()
    
    loop For each agent
        Auction->>+Agent: bid(context)
        Agent->>+Allocator: estimate_CTR(context)
        Allocator-->>-Agent: CTR estimates
        Agent->>Agent: select best item
        Agent->>+Bidder: bid(value, context, estimated_CTR)
        Bidder-->>-Agent: bid amount
        Agent-->>-Auction: bid, item
    end
    
    Auction->>Auction: determine_winner()
    Auction->>Auction: calculate_price()
    
    Auction->>+Agent: charge(price, second_price, outcome)
    Agent->>Agent: update logs
    Agent->>Agent: update utility
    Agent-->>-Auction: acknowledged
    
    Auction-->>-Main: auction complete
```

Sources: [src/main.py:116-117](), [src/Agent.py:44-74]()

## Data Flow and Metrics Collection

AuctionGym collects various metrics throughout the simulation to evaluate bidding strategies:

```mermaid
graph LR
    subgraph "Data Collection"
        Agent --> |logs| Metrics["Impression Logs"]
        Metrics --> Utility["Utility Metrics:
        - Net Utility
        - Gross Utility"]
        
        Metrics --> RegretMetrics["Regret Metrics:
        - Allocation Regret
        - Estimation Regret
        - Overbid Regret
        - Underbid Regret"]
        
        Metrics --> Estimation["Estimation Metrics:
        - CTR RMSE
        - CTR Bias"]
    end
    
    subgraph "Output"
        Utility --> CSV["CSV Output"]
        RegretMetrics --> CSV
        Estimation --> CSV
        
        Utility --> Plots["Visualization Plots"]
        RegretMetrics --> Plots
        Estimation --> Plots
    end
```

Sources: [src/main.py:130-145](), [src/Agent.py:96-118](), [src/main.py:270-295]()

## Configuration System

The simulation is driven by a JSON configuration system that defines all aspects of the experiment:

```mermaid
graph TD
    Config["Configuration File (.json)"] --> Sim["Simulation Parameters:
    - random_seed
    - num_runs
    - num_iter
    - rounds_per_iter"]
    
    Config --> AuctionParams["Auction Parameters:
    - allocation type
    - embedding_size
    - embedding_var
    - obs_embedding_size"]
    
    Config --> AgentParams["Agent Parameters:
    - name
    - num_copies
    - num_items
    - allocator config
    - bidder config"]
    
    Config --> Output["Output Parameters:
    - output_dir"]
```

Sources: [src/main.py:19-74]()

## Extension Points

AuctionGym is designed to be extensible, with several clear extension points:

1. **New Bidding Strategies**: Implement the Bidder interface to create new bidding strategies
2. **New Allocation Mechanisms**: Implement the Allocator interface for new item selection strategies
3. **New Auction Mechanisms**: Add new auction types by implementing allocation rules
4. **Additional Metrics**: Add new evaluation metrics in the Agent class

Sources: [src/main.py:12-16](), [src/Agent.py:96-118]()

---

