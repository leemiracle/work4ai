# Page: AuctionGym Overview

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

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document outlines the dependencies required to run AuctionGym and provides instructions for installation. AuctionGym is a Python-based simulation environment for evaluating bidding strategies in online advertising auctions. For information about running your first simulation after installation, see [Getting Started](#1.2).

## System Requirements

AuctionGym requires Python and several supporting libraries. All dependencies are specified in the `requirements.txt` file.

### Dependency Structure

The following diagram illustrates the main dependencies required by AuctionGym:

```mermaid
graph TD
    AuctionGym["AuctionGym Framework"] --> Computation["Numerical Computation"]
    AuctionGym --> ML["Machine Learning"]
    AuctionGym --> Viz["Data Visualization"]
    AuctionGym --> Utils["Utilities"]
    
    Computation --> NumPy["numpy 1.22.0"]
    Computation --> Pandas["pandas 1.3.5"]
    Computation --> SciPy["scipy 1.10.0"]
    Computation --> Numba["numba 0.55.1"]
    
    ML --> PyTorch["torch 2.6.0"]
    ML --> ScikitLearn["scikit-learn 1.5.0"]
    
    Viz --> Matplotlib["matplotlib 3.5.1"]
    Viz --> Seaborn["seaborn 0.11.2"]
    
    Utils --> TQDM["tqdm 4.66.3"]
    Utils --> Others["Other utility libraries"]
```

Sources: [requirements.txt]()

### Framework Components and Dependencies

This diagram shows how AuctionGym's components utilize the key dependencies:

```mermaid
graph TD
    Main["src/main.py"] --> SimEngine["Simulation Engine"]
    Main --> OutputGen["Output Generation"]
    
    SimEngine --> Agents["Agent Components"]
    SimEngine --> Auctions["Auction Mechanisms"]
    
    Agents --> PyTorch["torch"]
    Agents --> NumPy["numpy"]
    
    Auctions --> NumPy["numpy"]
    
    OutputGen --> ResultsData["Results Processing"]
    OutputGen --> Visualization["Visualization"]
    
    ResultsData --> Pandas["pandas"]
    Visualization --> Matplotlib["matplotlib"]
    Visualization --> Seaborn["seaborn"]
```

Sources: [requirements.txt](), [README.md]()

## Dependencies List

The complete list of dependencies required by AuctionGym is provided in the table below:

| Package | Version | Purpose |
|---------|---------|---------|
| cycler | 0.11.0 | Support for matplotlib |
| fonttools | 4.43.0 | Font handling for visualizations |
| joblib | 1.2.0 | Parallel processing utilities |
| kiwisolver | 1.4.2 | Constraint solving for matplotlib |
| llvmlite | 0.38.0 | Required by Numba |
| matplotlib | 3.5.1 | Data visualization and plotting |
| numba | 0.55.1 | JIT compilation for performance |
| numpy | 1.22.0 | Core numerical computations |
| packaging | 21.3 | Package metadata handling |
| pandas | 1.3.5 | Data manipulation and analysis |
| Pillow | 10.3.0 | Image processing support |
| pyparsing | 3.0.8 | Parsing library |
| python-dateutil | 2.8.2 | Date utilities |
| pytz | 2022.1 | Timezone utilities |
| scikit-learn | 1.5.0 | Machine learning algorithms |
| scipy | 1.10.0 | Scientific computing |
| seaborn | 0.11.2 | Statistical data visualization |
| six | 1.16.0 | Python 2/3 compatibility |
| threadpoolctl | 3.1.0 | Thread pool control |
| torch | 2.6.0 | Deep learning framework |
| tqdm | 4.66.3 | Progress bar for iterations |
| typing_extensions | 4.2.0 | Type hint extensions |

Sources: [requirements.txt]()

## Installation Process

The installation process for AuctionGym is straightforward:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Verify Installation"]
    
    C --> D["Explore Jupyter Notebooks"]
    C --> E["Run Example Configuration"]
```

Sources: [README.md]()

### Installing Dependencies

To install all required dependencies:

```bash
pip install -r requirements.txt
```

This command will install all the packages listed in the `requirements.txt` file with their specified versions.

### Verifying Installation

You can verify your installation by running one of the example configurations mentioned in the README:

```bash
python src/main.py config/SP_Oracle.json
```

A successful installation will create a `results` directory containing:
- CSV files with raw metrics
- PDF files with visualizations

As stated in the README:
> A `results`-directory will be created, with a subdirectory per configuration file that was ran. This subdirectory will contain .csv-files with raw metrics, and .pdf-files with general visualisations.

## Jupyter Notebooks

AuctionGym provides introductory notebooks to help you get familiar with the environment. As mentioned in the README:

> We provide two introductory and exploratory notebooks. To open them, run `jupyter notebook` in the main directory and navigate to `src`.

The available notebooks are:
1. "Getting Started with AuctionGym (1. Effects of Competition)" - Simulates second-price auctions with varying competition levels
2. "Getting Started with AuctionGym (2. Effects of Bid Shading)" - Simulates first-price auctions comparing truthful bidding vs. bid shading

To access these notebooks:
```bash
jupyter notebook
```

Then navigate to the `src` directory to find the notebooks.

Sources: [README.md:17-22]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/SP_Oracle.json](config/SP_Oracle.json)
- [src/main.py](src/main.py)

</details>



This guide provides a quick-start introduction to running simulations with AuctionGym, a simulation environment for evaluating bidding strategies in online advertising auctions. For detailed information about installation and dependencies, see [Installation & Dependencies](#1.1).

## Running Your First Simulation

AuctionGym allows you to quickly run auction simulations using predefined configuration files. The simplest way to start is by using one of the provided example configurations.

### Basic Execution

To run a simulation with a predefined configuration file:

```bash
python src/main.py config/SP_Oracle.json
```

This command runs a simulation of a second-price auction with truthful bidders using oracle allocators. After execution, a `results` directory will be created containing CSV files with raw metrics and PDF files with visualizations.

Sources: [README.md:32-34](), [src/main.py:157-161]()

## Simulation Workflow

The following diagram shows the basic workflow when running an AuctionGym simulation:

```mermaid
flowchart TB
    subgraph "Input"
        config["Configuration File (.json)"]
    end
    
    subgraph "Execution"
        main["main.py"]
        parse["parse_config()"]
        agents["instantiate_agents()"]
        auction["instantiate_auction()"]
        simulate["simulation_run()"]
    end
    
    subgraph "Output"
        csv["Metrics (.csv)"]
        pdf["Visualizations (.pdf)"]
    end
    
    config --> main
    main --> parse
    parse --> agents
    parse --> auction
    agents --> simulate
    auction --> simulate
    simulate --> csv
    simulate --> pdf
```

Sources: [src/main.py:19-109](), [src/main.py:112-156](), [src/main.py:162-345]()

## Understanding Configuration Files

Configuration files in JSON format control all aspects of the simulation. Here's the structure of a basic configuration file:

```mermaid
classDiagram
    class "Configuration File" {
        random_seed
        num_runs
        num_iter
        rounds_per_iter
        num_participants_per_round
        embedding_size
        embedding_var
        obs_embedding_size
        allocation
        agents[]
        output_dir
    }
    
    class "Agent Configuration" {
        name
        num_copies
        num_items
        allocator
        bidder
    }
    
    class "Allocator Configuration" {
        type
        kwargs
    }
    
    class "Bidder Configuration" {
        type
        kwargs
    }
    
    "Configuration File" --> "Agent Configuration" : contains
    "Agent Configuration" --> "Allocator Configuration" : contains
    "Agent Configuration" --> "Bidder Configuration" : contains
```

Sources: [config/SP_Oracle.json:1-26](), [src/main.py:24-74]()

### Key Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `random_seed` | Seed for random number generation to ensure reproducibility |
| `num_runs` | Number of independent simulation runs |
| `num_iter` | Number of iterations per run |
| `rounds_per_iter` | Number of auction rounds per iteration |
| `num_participants_per_round` | Number of agents participating in each auction round |
| `embedding_size` | Size of latent item embeddings |
| `embedding_var` | Variance of latent item embeddings |
| `obs_embedding_size` | Size of observable item embeddings |
| `allocation` | Auction mechanism type (FirstPrice or SecondPrice) |
| `agents` | Array of agent configurations |
| `output_dir` | Directory where results will be stored |

Sources: [config/SP_Oracle.json:1-26](), [src/main.py:24-74]()

## Example Configuration

Here's an example configuration that sets up a second-price auction with oracle-based truthful bidders:

```json
{
  "random_seed": 0,
  "num_runs": 3,
  "num_iter": 20,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "SecondPrice",
  "agents": [
    {
      "name": "Truthful Oracle",
      "num_copies": 6,
      "num_items": 12,
      "allocator": {
        "type": "OracleAllocator",
        "kwargs": {}
      },
      "bidder": {
        "type": "TruthfulBidder",
        "kwargs": {}
      }
    }
  ],
  "output_dir": "results/SP_Oracle/"
}
```

Sources: [config/SP_Oracle.json:1-26]()

## Simulation Process

When you run a simulation, AuctionGym follows this process:

```mermaid
sequenceDiagram
    participant config as "Configuration File"
    participant main as "main.py"
    participant agents as "Agents"
    participant auction as "Auction"
    participant metrics as "Metrics"
    
    config->>main: Load configuration
    main->>main: Parse configuration
    main->>agents: Instantiate agents
    main->>auction: Set up auction
    
    loop for each run
        loop for each iteration
            loop for rounds_per_iter
                auction->>agents: Request bids
                agents->>auction: Submit bids
                auction->>auction: Determine winner
                auction->>agents: Charge winner
                agents->>agents: Update strategy
            end
            auction->>metrics: Collect iteration metrics
            agents->>agents: Clear utility and logs
        end
    end
    
    metrics->>metrics: Generate CSV files
    metrics->>metrics: Generate visualizations
```

Sources: [src/main.py:112-156](), [src/main.py:185-222]()

## Introductory Notebooks

For a more interactive introduction to AuctionGym, you can use the provided Jupyter notebooks:

1. "Getting Started with AuctionGym (1. Effects of Competition)" - Simulates second-price auctions with varying levels of competition, visualizing effects on advertiser welfare, surplus, and auctioneer revenue.

2. "Getting Started with AuctionGym (2. Effects of Bid Shading)" - Simulates first-price auctions comparing truthful bidding versus bid shading.

To access these notebooks:
```bash
jupyter notebook
```
Then navigate to the `src` directory and open the notebooks.

Sources: [README.md:17-22]()

## Understanding Simulation Output

After running a simulation, AuctionGym generates several output files in the specified `output_dir`:

```mermaid
graph LR
    A["Simulation Output"] --> B["CSV Files"]
    A --> C["PDF Visualizations"]
    
    subgraph "CSV Files"
        B1["net_utility.csv"]
        B2["gross_utility.csv"]
        B3["overbid_regret.csv"]
        B4["underbid_regret.csv"]
        B5["results.csv"]
    end
    
    subgraph "PDF Visualizations"
        C1["Net_Utility.pdf"]
        C2["Net_Utility_Cumulative.pdf"]
        C3["Gross_Utility.pdf"]
        C4["Gross_Utility_Cumulative.pdf"]
        C5["Mean_Expected_Value_for_Top_Ad.pdf"]
        C6["Allocation_Regret.pdf"]
        C7["Estimation_Regret.pdf"]
        C8["Overbid_Regret.pdf"]
        C9["Underbid_Regret.pdf"]
        C10["CTR_RMSE.pdf"]
        C11["CTR_Bias.pdf"]
        C12["Shading_Factors.pdf"]
        C13["Auction_Revenue.pdf"]
        C14["Social_Surplus.pdf"]
        C15["Social_Welfare.pdf"]
    end
    
    B --> B1 & B2 & B3 & B4 & B5
    C --> C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 & C10 & C11 & C12 & C13 & C14 & C15
```

Sources: [src/main.py:224-345]()

## Next Steps

After getting familiar with basic simulations, you can:

1. Explore different auction mechanisms - see [Auction Types](#2.3)
2. Try different bidding strategies - see [Bidding Strategies](#2.2)
3. Create custom configurations - see [Configuration System](#3)
4. Analyze results from different experiments - see [Metrics and Evaluation](#2.4)

For practical examples of how to use AuctionGym for different research scenarios, see [Use Cases and Examples](#4).

Sources: [README.md:25-38]()

---

# Page: System Architecture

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

# Page: Agent Components

# Agent Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Agent.py](src/Agent.py)
- [src/main.py](src/main.py)

</details>



This page explains the Agent architecture in AuctionGym, including how agents make decisions using bidders and allocators. An Agent represents an advertiser who participates in auction rounds by selecting items (ads) to bid on and determining bid amounts for each auction opportunity.

For information about specific bidding strategies, see [Bidding Strategies](#2.2).
For information about auction mechanisms, see [Auction Types](#2.3).

## Agent Structure and Core Components

In AuctionGym, each Agent is composed of two main components that handle the critical decision-making processes:

1. **Allocator**: Responsible for selecting which item to bid on given a context
2. **Bidder**: Responsible for determining the bid amount given the item value and context

### Agent Component Architecture

```mermaid
graph TD
    Agent["Agent"] --> Allocator["Allocator"]
    Agent --> Bidder["Bidder"]
    Allocator --> ItemSelection["Item Selection"]
    Bidder --> BidDetermination["Bid Determination"]
    Context["Context"] --> Agent
    Agent --> Bid["Bid"]
    Bid --> AuctionMechanism["Auction Mechanism"]
    AuctionMechanism --> Outcome["Outcome & Price"]
    Outcome --> Agent
```

Sources: [src/Agent.py:8-130](), [src/main.py:77-95]()

## Agent Class Implementation

The `Agent` class encapsulates all the functionality needed for an advertiser to participate in auctions.

### Agent Class Diagram

```mermaid
classDiagram
    class Agent {
        +name: string
        +num_items: int
        +item_values: array
        +allocator: Allocator
        +bidder: Bidder
        +memory: int
        +logs: array
        +net_utility: float
        +gross_utility: float
        +select_item(context)
        +bid(context)
        +charge(price, second_price, outcome)
        +update(iteration, ...)
        +get_allocation_regret()
        +get_estimation_regret()
        +get_overbid_regret()
        +get_underbid_regret()
        +get_CTR_RMSE()
        +get_CTR_bias()
    }
```

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | string | Identifier for the agent |
| `num_items` | int | Number of items in the agent's catalog |
| `item_values` | array | Values the agent places on its items |
| `allocator` | Allocator | Component that selects which item to bid on |
| `bidder` | Bidder | Component that determines the bid amount |
| `memory` | int | Number of past impression opportunities to retain (0 = no memory) |
| `logs` | array | History of impression opportunities, bids, and outcomes |
| `net_utility` | float | Accumulated utility (value minus price) |
| `gross_utility` | float | Accumulated value (without subtracting prices) |

### Key Methods

| Method | Description |
|--------|-------------|
| `select_item(context)` | Selects the best item to bid on given a context, returns the item and estimated CTR |
| `bid(context)` | Generates a bid given a context, calls `select_item()` and then `bidder.bid()` |
| `charge(price, second_price, outcome)` | Records a successful bid and calculates utility |
| `update(iteration, ...)` | Updates the agent's allocator and bidder based on observed outcomes |
| `get_allocation_regret()` | Calculates value lost due to suboptimal item selection |
| `get_estimation_regret()` | Calculates value lost due to incorrect CTR estimation |
| `get_overbid_regret()` | Calculates excess payment due to bidding too high |
| `get_underbid_regret()` | Calculates value lost due to bidding too low |

Sources: [src/Agent.py:8-130]()

## Allocator Component

The Allocator component is responsible for estimating the click-through rate (CTR) for each item given a context, helping the agent select the best item to bid on.

### Allocator Class Hierarchy

```mermaid
classDiagram
    class Allocator {
        <<interface>>
        +estimate_CTR(context)
        +update(contexts, items, outcomes, ...)
    }
    
    class OracleAllocator {
        +update_item_embeddings(embeddings)
        +estimate_CTR(context)
        +update(contexts, items, outcomes, ...)
    }
    
    class LogisticTSAllocator {
        +embedding_size: int
        +num_items: int
        +thompson_sampling: bool
        +estimate_CTR(context)
        +estimate_CTR(context, sample)
        +update(contexts, items, outcomes, ...)
    }
    
    Allocator <|-- OracleAllocator
    Allocator <|-- LogisticTSAllocator
```

### Allocator Interface

- `estimate_CTR(context)`: Estimates the CTR for all items given a context
- `update(contexts, items, outcomes, ...)`: Updates the CTR estimation model based on observations

### Types of Allocators

| Allocator Type | Description |
|----------------|-------------|
| `OracleAllocator` | Perfect-information allocator that knows the true CTR model, used as a baseline |
| `LogisticTSAllocator` | Learning-based allocator that uses Thompson Sampling with logistic regression |

Sources: [src/Agent.py:24-42](), [src/main.py:92-93]()

## Bidder Component

The Bidder component determines the bid amount given an item value and context. It implements various bidding strategies ranging from simple truth-telling to sophisticated learning-based approaches.

### Bidder Class Hierarchy

```mermaid
classDiagram
    class Bidder {
        <<interface>>
        +bid(value, context, estimated_CTR)
        +update(contexts, values, bids, prices, outcomes, ...)
        +clear_logs(memory)
    }
    
    class TruthfulBidder {
        +truthful: bool
        +bid(value, context, estimated_CTR)
    }
    
    class ValueLearningBidder {
        +truthful: bool
        +gamma_sigma: float
        +init_gamma: float
        +gammas: array
        +bid(value, context, estimated_CTR)
        +update(contexts, values, bids, prices, outcomes, ...)
    }
    
    class PolicyLearningBidder {
        +truthful: bool
        +gamma_sigma: float
        +init_gamma: float
        +gammas: array
        +bid(value, context, estimated_CTR)
        +update(contexts, values, bids, prices, outcomes, ...)
    }
    
    class DoublyRobustBidder {
        +truthful: bool
        +gamma_sigma: float
        +init_gamma: float
        +gammas: array
        +bid(value, context, estimated_CTR)
        +update(contexts, values, bids, prices, outcomes, ...)
    }
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
```

### Bidder Interface

- `bid(value, context, estimated_CTR)`: Determines the bid amount given a value, context, and estimated CTR
- `update(contexts, values, bids, prices, outcomes, ...)`: Updates the bidding strategy based on observations
- `clear_logs(memory)`: Clears historical data, keeping only the specified number of recent entries

### Types of Bidders

| Bidder Type | Description |
|-------------|-------------|
| `TruthfulBidder` | Always bids the true value (value * estimated_CTR) |
| `ValueLearningBidder` | Learns to estimate the true value of an item based on outcomes |
| `PolicyLearningBidder` | Uses policy optimization to learn bidding strategies |
| `DoublyRobustBidder` | Combines value and policy learning approaches |

Sources: [src/Agent.py:52-66](), [src/main.py:86]()

## Agent Lifecycle

The lifecycle of an agent during a simulation involves initialization, participation in auction rounds, and updates to its allocator and bidder components.

### Agent Lifecycle Diagram

```mermaid
sequenceDiagram
    participant Agent
    participant Allocator
    participant Bidder
    participant Auction
    
    Note over Agent,Auction: Initialization
    Agent->>Allocator: Create
    Agent->>Bidder: Create
    
    loop For each auction round
        Note over Agent,Auction: Bidding
        Auction->>Agent: Provide context
        Agent->>Allocator: select_item(context)
        Allocator->>Agent: best_item, estimated_CTR
        Agent->>Bidder: bid(value, context, estimated_CTR)
        Bidder->>Agent: bid_amount
        Agent->>Auction: Submit bid(bid_amount, best_item)
        
        Note over Agent,Auction: Outcome
        Auction->>Agent: Notify outcome(price, outcome)
        Agent->>Agent: charge(price, second_price, outcome)
        
        Note over Agent,Auction: Update
        Agent->>Allocator: update(contexts, items, outcomes, ...)
        Agent->>Bidder: update(contexts, values, bids, prices, outcomes, ...)
    end
```

The lifecycle consists of:

1. **Initialization**: Agent is created with an allocator, bidder, and item catalog
2. **Auction Rounds**: For each round:
   - Agent receives a context for an auction opportunity
   - Agent selects an item using its allocator
   - Agent determines a bid amount using its bidder
   - If the agent wins, it is charged the price and receives a click outcome
3. **Updates**: After a batch of rounds:
   - Agent updates its allocator based on observed outcomes
   - Agent updates its bidder based on observed outcomes
   - Agent calculates performance metrics (utility, regret)

Sources: [src/Agent.py:29-94](), [src/main.py:112-156]()

## Agent Instantiation

Agents are instantiated in `src/main.py` using configuration parameters. Each agent is created with a specific allocator and bidder, which determines its behavior in the auction.

### Agent Instantiation Flow

```mermaid
flowchart TD
    ConfigFile["Configuration File"] --> ParseConfig["Parse Config"]
    ParseConfig --> GenerateCatalog["Generate Item Catalog"]
    GenerateCatalog --> InitializeAgents["Initialize Agents"]
    InitializeAgents --> CreateAllocators["Create Allocators"]
    InitializeAgents --> CreateBidders["Create Bidders"]
    CreateAllocators --> AgentInstances["Agent Instances"]
    CreateBidders --> AgentInstances
    AgentInstances --> RunSimulation["Run Simulation"]
```

The agent instantiation process in `main.py` follows these steps:

1. Parse the configuration file to extract agent settings
2. Generate item catalogs (embeddings and values) for each agent
3. Create allocators and bidders as specified in the configuration
4. Instantiate agent objects with the created components
5. Run the simulation with the instantiated agents

Sources: [src/main.py:77-95](), [src/main.py:184-189]()

## Performance Metrics

Agents track various performance metrics to evaluate their strategies. These metrics are used to compare different agent configurations in the auction simulation.

### Agent Metrics Overview

```mermaid
mindmap
    root(("Agent Metrics"))
        Utility
            ("Net Utility")
            ("Gross Utility")
        Regret
            ("Allocation Regret")
            ("Estimation Regret")
            ("Overbid Regret")
            ("Underbid Regret")
        Accuracy
            ("CTR RMSE")
            ("CTR Bias")
```

### Metrics Table

| Metric | Description | Method |
|--------|-------------|--------|
| Net Utility | Value received minus price paid | `agent.net_utility` |
| Gross Utility | Value received (without subtracting prices) | `agent.gross_utility` |
| Allocation Regret | Value lost due to suboptimal item selection | `get_allocation_regret()` |
| Estimation Regret | Value lost due to incorrect CTR estimation | `get_estimation_regret()` |
| Overbid Regret | Excess payment due to bidding too high | `get_overbid_regret()` |
| Underbid Regret | Value lost due to bidding too low | `get_underbid_regret()` |
| CTR RMSE | Root mean squared error of CTR estimates | `get_CTR_RMSE()` |
| CTR Bias | Bias in CTR estimates | `get_CTR_bias()` |

These metrics are collected after each iteration and can be visualized to analyze agent performance over time. The metrics are also stored in CSV files for further analysis.

Sources: [src/Agent.py:96-118](), [src/main.py:131-141]()

---

# Page: Bidding Strategies

# Bidding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/FP_DM_Oracle.json](config/FP_DM_Oracle.json)
- [config/FP_DR_TS.json](config/FP_DR_TS.json)
- [config/FP_IPS_TS.json](config/FP_IPS_TS.json)
- [src/main.py](src/main.py)

</details>



## Purpose and Overview

This document details the various bidding strategies available in AuctionGym. Bidding strategies define how agents calculate bid values in auction simulations. They range from simple truthful bidding to sophisticated learning-based approaches that adapt over time to maximize agent utility. This page focuses specifically on the bidder components; for information about how these integrate with the overall agent architecture, see [Agent Components](#2.1), and for details about auction mechanisms, see [Auction Types](#2.3).

## Bidder Interface

All bidding strategies in AuctionGym implement a common `Bidder` interface:

```mermaid
classDiagram
    class Bidder {
        <<interface>>
        +bid(value, context) float
        +update(outcome, context) void
        +truthful bool
        +gammas list
    }
    
    class TruthfulBidder {
        +truthful = True
        +bid(value, context) float
        +update(outcome, context) void
    }
    
    class ValueLearningBidder {
        +truthful = False
        +gamma_sigma float
        +gammas list
        +init_gamma float
        +inference string
        +bid(value, context) float
        +update(outcome, context) void
    }
    
    class PolicyLearningBidder {
        +truthful = False
        +gamma_sigma float
        +gammas list
        +init_gamma float
        +loss string
        +bid(value, context) float
        +update(outcome, context) void
    }
    
    class DoublyRobustBidder {
        +truthful = False
        +gamma_sigma float
        +gammas list
        +init_gamma float
        +bid(value, context) float
        +update(outcome, context) void
    }
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
```

Sources: [src/main.py:15]()

## Core Bidding Strategies

AuctionGym implements four primary bidding strategies, each representing different approaches to determining optimal bids:

### TruthfulBidder

The simplest bidding strategy where agents always bid their true valuation for items. This serves as a baseline strategy and is theoretically optimal in second-price auctions but typically suboptimal in first-price auctions.

```
bid(value, context) = value
```

The truthful bidder does not require learning or adaptation as it simply returns the true value as the bid.

### ValueLearningBidder

This bidder learns to estimate the optimal bidding strategy by directly modeling the value function. It applies a shading factor (gamma) to the true value to determine the bid amount.

```
bid(value, context) = gamma * value
```

Where gamma is learned over time to maximize expected utility.

Key parameters:
- `gamma_sigma`: Standard deviation for exploration in gamma
- `init_gamma`: Initial shading factor
- `inference`: Method used for inference (e.g., "search")

### PolicyLearningBidder

This bidder employs reinforcement learning approaches to learn a policy that maximizes expected utility. It directly optimizes the bidding policy without explicitly modeling the value function.

Key parameters:
- `gamma_sigma`: Standard deviation for exploration in gamma
- `init_gamma`: Initial shading factor
- `loss`: Loss function used for policy optimization (e.g., "PPO")

### DoublyRobustBidder

This bidder combines elements of both value-based and policy-based approaches to achieve more robust performance. It uses doubly robust estimation techniques to reduce variance in learning.

Key parameters:
- `gamma_sigma`: Standard deviation for exploration in gamma
- `init_gamma`: Initial shading factor

Sources: [src/main.py:142-145]()

## Bidding Strategy Decision Flow

The following diagram illustrates the decision flow in different bidding strategies:

```mermaid
flowchart LR
    subgraph "TruthfulBidder"
        TB["Input Value"] --> TB1["bid = value"]
        TB1 --> TB_out["Output Bid"]
    end
    
    subgraph "ValueLearningBidder"
        VL["Input Value"] --> VL1["Estimated gamma"]
        VL1 --> VL2["bid = gamma * value"]
        VL2 --> VL3["Add exploration noise"]
        VL3 --> VL_out["Output Bid"]
    end
    
    subgraph "PolicyLearningBidder"
        PL["Input Value"] --> PL1["Apply learned policy"]
        PL1 --> PL2["Calculate gamma"]
        PL2 --> PL3["bid = gamma * value"]
        PL3 --> PL4["Add exploration noise"]
        PL4 --> PL_out["Output Bid"]
    end
    
    subgraph "DoublyRobustBidder"
        DR["Input Value"] --> DR1["Combine value and policy approaches"]
        DR1 --> DR2["Calculate gamma"]
        DR2 --> DR3["bid = gamma * value"]
        DR3 --> DR4["Add exploration noise"]
        DR4 --> DR_out["Output Bid"]
    end
```

Sources: [src/main.py:142-145]()

## Shading Factors and Exploration

A central concept in AuctionGym's bidding strategies is the **shading factor** (gamma):

- A gamma of 1.0 means bidding the true value (truthful bidding)
- A gamma less than 1.0 means bidding less than the true value (shading the bid)
- A gamma greater than 1.0 means bidding more than the true value (overbidding)

Learning-based bidders (ValueLearningBidder, PolicyLearningBidder, DoublyRobustBidder) use exploration to discover optimal gamma values:

- `gamma_sigma` controls the amount of random noise added to the gamma value during exploration
- Higher `gamma_sigma` values encourage more exploration but can increase short-term regret
- Lower `gamma_sigma` values provide more stable bidding but may prevent finding optimal strategies

```mermaid
graph TD
    subgraph "Bidding Process with Exploration"
        Start["Calculate base bid\n(gamma * value)"] --> 
        Explore["Add exploration noise\n(controlled by gamma_sigma)"] -->
        Bid["Submit final bid"]
        
        Win["Win auction?"] -->|"Yes"| Feedback["Receive feedback\n(outcome, payment)"]
        Win -->|"No"| NoFeedback["Limited feedback"]
        
        Bid --> Win
        
        Feedback --> Update["Update bidding strategy\n(adjust gamma)"]
        NoFeedback --> Update
        
        Update --> NewGamma["New gamma for future rounds"]
    end
```

Sources: [src/main.py:142-145]()

## Configuring Bidding Strategies

Bidding strategies are configured in JSON configuration files. Here are examples for each bidder type:

### ValueLearningBidder Configuration

```json
"bidder": {
    "type": "ValueLearningBidder",
    "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0,
        "inference": "\"search\"" 
    }
}
```

Sources: [config/FP_DM_Oracle.json:19-26]()

### PolicyLearningBidder Configuration

```json
"bidder": {
    "type": "PolicyLearningBidder",
    "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0,
        "loss": "\"PPO\""
    }
}
```

Sources: [config/FP_IPS_TS.json:19-26]()

### DoublyRobustBidder Configuration

```json
"bidder": {
    "type": "DoublyRobustBidder",
    "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0
    }
}
```

Sources: [config/FP_DR_TS.json:19-25]()

## Integration with Agent and Auction Systems

Bidding strategies work in conjunction with other components in the AuctionGym system:

```mermaid
flowchart TD
    subgraph "Agent Structure"
        Agent["Agent"] --> Bidder["Bidder Component"]
        Agent --> Allocator["Allocator Component"]
        Agent --> Memory["Memory/Experience"]
    end
    
    subgraph "Auction Process"
        Auction["Auction Instance"] --> SelectAgents["Select Participating Agents"]
        SelectAgents --> GetItems["Agents Select Items"]
        GetItems --> CalculateBids["Agents Calculate Bids"]
        CalculateBids --> DetermineWinner["Determine Winner & Payment"]
        DetermineWinner --> UpdateAgents["Update Agent States"]
    end
    
    Bidder --> CalculateBids
    Allocator --> GetItems
    DetermineWinner --> Memory
    Memory --> Bidder
```

Sources: [src/main.py:13-16](), [src/main.py:77-95]()

## Performance Comparison

The following table summarizes key characteristics of each bidding strategy:

| Bidding Strategy | Learning Approach | Optimal For | Key Advantages | Key Disadvantages |
|------------------|-------------------|-------------|----------------|-------------------|
| TruthfulBidder | None (static) | Second-price auctions | Simple, no regret in second-price | Suboptimal in first-price |
| ValueLearningBidder | Value function learning | Settings with stable values | More sample-efficient | May have high variance |
| PolicyLearningBidder | Policy optimization | Dynamic environments | Can adapt to complex dynamics | Requires more samples |
| DoublyRobustBidder | Hybrid approach | Uncertain environments | More robust to estimation errors | More complex implementation |

Sources: [src/main.py:269-295]()

## Performance Metrics

AuctionGym evaluates bidding strategy performance using several metrics:

1. **Net Utility**: Value gained minus payment
2. **Gross Utility**: Total value from won auctions
3. **Allocation Regret**: Regret from bidding on suboptimal items
4. **Estimation Regret**: Regret from incorrect value estimation
5. **Overbid Regret**: Regret from bidding too high
6. **Underbid Regret**: Regret from bidding too low
7. **CTR RMSE**: Root Mean Squared Error in Click-Through Rate estimation
8. **CTR Bias**: Systematic bias in CTR estimation
9. **Shading Factors**: Average value of gamma across rounds

Comparing these metrics across bidding strategies provides insights into their relative performance in different auction settings.

Sources: [src/main.py:131-145](), [src/main.py:269-295]()

## Choosing a Bidding Strategy

Guidelines for selecting an appropriate bidding strategy:

1. For **baseline comparisons** or **second-price auctions**: Use `TruthfulBidder`
2. For **sample-efficient learning** in first-price auctions: Use `ValueLearningBidder`
3. For **complex, dynamic environments**: Use `PolicyLearningBidder`
4. For **environments with high estimation uncertainty**: Use `DoublyRobustBidder`

The optimal choice depends on the specific auction mechanism, competition dynamics, and learning requirements of your simulation scenario.

Sources: [src/main.py:142-145]()

---

# Page: Auction Types

# Auction Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/FP_DM_TS.json](config/FP_DM_TS.json)
- [config/SP_Oracle.json](config/SP_Oracle.json)
- [src/main.py](src/main.py)

</details>



This document describes the auction mechanisms available in AuctionGym for simulating online advertising auctions. Understanding these auction types is essential for using the simulation framework effectively and interpreting results correctly.

For information about bidding strategies that can be used with these auction types, see [Bidding Strategies](#2.2). For details on how to configure specific auction types, see [First-Price Auction Configurations](#3.1) and [Second-Price Auction Configurations](#3.2).

## Supported Auction Mechanisms

AuctionGym currently implements two fundamental auction mechanisms that are widely used in online advertising:

1. **First-Price Auction**: The highest bidder wins and pays exactly what they bid
2. **Second-Price Auction**: The highest bidder wins but pays the second-highest bid amount

### Auction Type Selection

The auction mechanism is specified in the configuration JSON file using the `allocation` parameter:

```json
"allocation": "FirstPrice"
```
or
```json
"allocation": "SecondPrice"
```

The system instantiates the appropriate auction mechanism at runtime based on this configuration value.

Sources: [src/main.py:99-101]()

## Auction Type Architecture

The following diagram illustrates how auction types are implemented and integrated within the AuctionGym system:

```mermaid
graph TD
    ConfigFile["Configuration file"] --> MainParser["main.py:parse_config()"]
    MainParser --> AuctionInstantiation["instantiate_auction()"]
    AuctionInstantiation --> AuctionType["Auction Type Selection"]
    AuctionType -->|"FirstPrice()"| FirstPriceAuction["First-Price Auction"]
    AuctionType -->|"SecondPrice()"| SecondPriceAuction["Second-Price Auction"]
    
    FirstPriceAuction --> AuctionSimulation["Auction.simulate_opportunity()"]
    SecondPriceAuction --> AuctionSimulation
    
    AuctionSimulation --> MetricsCollection["Metrics Collection"]
```

Sources: [src/main.py:13-14](), [src/main.py:98-109]()

## First-Price Auction

In a First-Price auction, the highest bidder wins the ad slot and pays exactly what they bid. This straightforward mechanism is common in many real-world advertising platforms.

### Key Characteristics

- **Winner Selection**: Highest bidder wins
- **Payment Rule**: Winner pays their own bid
- **Strategic Behavior**: Encourages bid shading (bidding below true value)
- **Implementation Class**: `FirstPrice` from `AuctionAllocation`

### Process Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Auction as "Auction"
    participant FirstPrice as "FirstPrice Allocator"
    
    Agent->>Auction: Agent.bid()
    Auction->>FirstPrice: determine winner and payment
    FirstPrice->>FirstPrice: sort bids in descending order
    FirstPrice->>Auction: highest bidder wins, pays own bid
    Auction->>Agent: Agent.charge()
```

Sources: [src/main.py:13](), [src/main.py:99-101]()

### Configuration Example

```json
{
  "random_seed": 0,
  "num_runs": 2,
  "num_iter": 3,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [
    {
      "name": "DM (policy)",
      "num_copies": 3,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "ValueLearningBidder",
        "kwargs": {
          "gamma_sigma": 0.02,
          "init_gamma": 1.0,
          "inference": "\"policy\""
        }
      }
    }
  ],
  "output_dir": "results/FP_DM_TS/"
}
```

Sources: [config/FP_DM_TS.json:1-29]()

## Second-Price Auction

In a Second-Price auction (also known as a Vickrey auction), the highest bidder wins but pays the second-highest bid amount. This mechanism has the theoretical advantage of incentivizing truthful bidding.

### Key Characteristics

- **Winner Selection**: Highest bidder wins
- **Payment Rule**: Winner pays the second-highest bid
- **Strategic Behavior**: Truthful bidding (bidding true value) is the dominant strategy
- **Implementation Class**: `SecondPrice` from `AuctionAllocation`

### Process Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Auction as "Auction"
    participant SecondPrice as "SecondPrice Allocator"
    
    Agent->>Auction: Agent.bid()
    Auction->>SecondPrice: determine winner and payment
    SecondPrice->>SecondPrice: sort bids in descending order
    SecondPrice->>Auction: highest bidder wins, pays second-highest bid
    Auction->>Agent: Agent.charge()
```

Sources: [src/main.py:13](), [src/main.py:99-101]()

### Configuration Example

```json
{
  "random_seed": 0,
  "num_runs": 3,
  "num_iter": 20,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "SecondPrice",
  "agents": [
    {
      "name": "Truthful Oracle",
      "num_copies": 6,
      "num_items": 12,
      "allocator": {
        "type": "OracleAllocator",
        "kwargs": {}
      },
      "bidder": {
        "type": "TruthfulBidder",
        "kwargs": {}
      }
    }
  ],
  "output_dir": "results/SP_Oracle/"
}
```

Sources: [config/SP_Oracle.json:1-26]()

## Auction Types and System Integration

The auction type serves as a core component in the AuctionGym simulation framework, directly influencing bidding behavior, agent performance, and economic outcomes.

```mermaid
graph TD
    ConfigFile["Configuration File"] --> ParseConfig["main.py:parse_config()"]
    ParseConfig --> InstantiateAuction["main.py:instantiate_auction()"]
    InstantiateAuction --> AuctionObject["Auction Object"]
    
    subgraph "Auction Components"
        AuctionObject --> AllocationMechanism["Allocation Mechanism\n(FirstPrice/SecondPrice)"]
        AuctionObject --> Agents["Agents"]
        Agents --> Bidders["Bidders"]
        Agents --> Allocators["Allocators"]
    end
    
    AllocationMechanism --> WinnerDetermination["Winner Determination"]
    AllocationMechanism --> PaymentCalculation["Payment Calculation"]
    
    AuctionObject --> MetricsCollection["Metrics Collection\nmain.py:simulation_run()"]
```

Sources: [src/main.py:112-155](), [src/main.py:270-295]()

## Comparative Analysis

The choice of auction mechanism significantly impacts bidder behavior and resulting metrics:

| Aspect | First-Price Auction | Second-Price Auction |
|--------|---------------------|----------------------|
| **Optimal Bidding Strategy** | Bid shading (bid < value) | Truthful bidding (bid = value) |
| **Recommended Bidder Classes** | `ValueLearningBidder`, `PolicyLearningBidder`, `DoublyRobustBidder` | `TruthfulBidder` |
| **Strategic Complexity** | Higher (requires learning optimal shading) | Lower (truthful bidding is dominant) |
| **Overbid Regret** | Common | Rare (no incentive to overbid) |
| **Underbid Regret** | Common (strategic underbidding) | Rare (no incentive to underbid) |

Sources: [src/main.py:131-147]()

## Conclusion

AuctionGym's auction mechanisms provide a framework for evaluating bidding strategies under different payment rules. The choice between First-Price and Second-Price auctions depends on the research questions being investigated and the strategic behaviors being studied.

For detailed information on configuring specific experiments with these auction types, see [First-Price Auction Configurations](#3.1) and [Second-Price Auction Configurations](#3.2).

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Agent.py](src/Agent.py)
- [src/main.py](src/main.py)

</details>



This document describes the metrics and evaluation framework used in AuctionGym to analyze and compare bidding strategies and auction outcomes. AuctionGym collects a comprehensive set of metrics at both the agent (bidder) level and the auction level, providing insights into the performance of different bidding strategies across various dimensions.

## Metrics Overview

AuctionGym tracks several categories of metrics to evaluate bidding performance:

```mermaid
flowchart TD
    subgraph "AuctionGym Metrics"
        A["Agent-Level Metrics"]
        B["Auction-Level Metrics"]
        
        A --> A1["Utility Metrics"]
        A --> A2["Regret Metrics"]
        A --> A3["Estimation Metrics"]
        A --> A4["Bidding Metrics"]
        
        B --> B1["Revenue"]
        B --> B2["Social Metrics"]
        
        A1 --> A11["Net Utility"]
        A1 --> A12["Gross Utility"]
        
        A2 --> A21["Allocation Regret"]
        A2 --> A22["Estimation Regret"]
        A2 --> A23["Overbid Regret"]
        A2 --> A24["Underbid Regret"]
        
        A3 --> A31["CTR RMSE"]
        A3 --> A32["CTR Bias"]
        
        A4 --> A41["Shading Factors"]
        
        B2 --> B21["Social Surplus"]
        B2 --> B22["Social Welfare"]
    end
```

Sources: [src/main.py:131-152](), [src/main.py:270-292](), [src/Agent.py:96-118]()

## Agent-Level Metrics

Agent-level metrics measure the performance of individual bidding agents across different dimensions. These metrics help evaluate how well each agent is optimizing its bidding strategy.

### Utility Metrics

Utility metrics measure the value obtained by agents from participating in auctions:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Net Utility | The total value gained minus costs | `value * outcome - price` |
| Gross Utility | The total value gained without subtracting costs | `value * outcome` |

In these metrics, `outcome` is binary (1 for click, 0 for no click), `value` is the item's value to the agent, and `price` is what the agent paid in the auction.

Sources: [src/Agent.py:72-74](), [src/main.py:120-122]()

### Regret Metrics

Regret metrics quantify missed opportunities and inefficiencies in bidding:

```mermaid
graph TD
    subgraph "Regret Metrics Framework"
        A["Agent Decision"] --> B["Bid Calculation"]
        B --> C["Auction Participation"]
        C --> D["Outcome & Evaluation"]
        
        E["Allocation Regret"] --> |"Measures"|F["Loss from choosing\nsuboptimal items"]
        G["Estimation Regret"] --> |"Measures"|H["Loss from inaccurate\nCTR estimation"]
        I["Overbid Regret"] --> |"Measures"|J["Overpayment from\nexcessive bidding"]
        K["Underbid Regret"] --> |"Measures"|L["Loss from\ninsufficient bidding"]
    end
```

| Regret Type | Description | Implementation |
|-------------|-------------|----------------|
| Allocation Regret | Value missed due to suboptimal item selection | `sum(best_expected_value - true_CTR * value)` |
| Estimation Regret | Value lost due to CTR misestimation | `sum(estimated_CTR * value - true_CTR * value)` |
| Overbid Regret | Extra payment due to bidding too high | `sum((price - second_price) * won)` |
| Underbid Regret | Value lost due to bidding too low | `sum((price - bid) * (not won) * (price < true_CTR * value))` |

Sources: [src/Agent.py:96-112](), [src/main.py:134-137]()

### Estimation Quality Metrics

These metrics measure how accurately agents estimate Click-Through Rates (CTR):

| Metric | Description | Implementation |
|--------|-------------|----------------|
| CTR RMSE | Root Mean Square Error of CTR estimation | `sqrt(mean((true_CTR - estimated_CTR)²))` |
| CTR Bias | Average ratio of estimated to true CTR for won impressions | `mean(estimated_CTR / true_CTR)` |

Sources: [src/Agent.py:114-118](), [src/main.py:139-140]()

### Bidding Strategy Metrics

| Metric | Description |
|--------|-------------|
| Shading Factors | The factor by which bids are adjusted relative to true value |

Sources: [src/main.py:142-146]()

## Auction-Level Metrics

These metrics evaluate the overall auction performance:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Auction Revenue | Total payment received by the auctioneer | Sum of all payments |
| Social Surplus | Total net utility across all agents | Sum of all agents' net utility |
| Social Welfare | Total gross utility across all agents | Sum of all agents' gross utility |

Sources: [src/main.py:126-154](), [src/main.py:330-334]()

## Evaluation Process

AuctionGym evaluates bidding strategies through a structured simulation process:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Sim as "Simulation Engine"
    participant Agents as "Agents"
    participant Metrics as "Metrics Collection"
    participant Output as "Output Generation"
    
    Config->>Sim: Initialize parameters
    Sim->>Agents: Instantiate agents
    
    loop for each run
        loop for each iteration
            loop for rounds_per_iter
                Sim->>Agents: simulate_opportunity()
                Agents->>Sim: Return bids
                Sim->>Agents: Assign wins/losses & prices
            end
            
            Sim->>Metrics: Collect iteration metrics
            Agents->>Agents: update()
            Agents->>Metrics: Record regrets, utilities, etc.
            Metrics->>Sim: Store metrics
            
            Agents->>Agents: clear_utility()
            Agents->>Agents: clear_logs()
        end
    end
    
    Metrics->>Output: Generate CSV files
    Metrics->>Output: Create visualization plots
```

Sources: [src/main.py:112-156](), [src/main.py:185-222]()

The evaluation workflow consists of:

1. **Multiple runs**: Each complete simulation is repeated `num_runs` times with different random seeds
2. **Iterations**: Within each run, the simulation progresses through `num_iter` iterations
3. **Rounds**: Each iteration consists of `rounds_per_iter` auction rounds
4. **Metrics collection**: After each iteration, metrics are collected from all agents
5. **Agent updates**: Agents update their models based on observed outcomes

Sources: [src/main.py:163-184](), [src/main.py:107-109]()

## Output and Visualization

AuctionGym generates two types of outputs for analysis:

### CSV Data Files

Detailed metric data is stored in CSV files for further analysis:

| File Type | Contents | Implementation |
|-----------|----------|----------------|
| Net Utility | Per-agent net utility over iterations | [src/main.py:271]() |
| Gross Utility | Per-agent gross utility over iterations | [src/main.py:277]() |
| Regret Metrics | Per-agent regret metrics | [src/main.py:287-289]() |
| Aggregate Results | Combined auction-level metrics | [src/main.py:345]() |

### Visualization Plots

```mermaid
graph TD
    subgraph "Visualization System"
        A["plot_measure_per_agent()"] --> A1["Agent-Level Metrics"]
        B["plot_measure_overall()"] --> B1["Auction-Level Metrics"]
        
        A1 --> C1["Net Utility"]
        A1 --> C2["Gross Utility"]
        A1 --> C3["Regret Metrics"]
        A1 --> C4["CTR Metrics"]
        A1 --> C5["Shading Factors"]
        
        B1 --> D1["Auction Revenue"]
        B1 --> D2["Social Surplus"]
        B1 --> D3["Social Welfare"]
    end
```

The visualizations include:
1. Line plots showing metric progression over iterations
2. Per-agent metrics with agent-based coloring
3. Auction-level aggregate metrics
4. Both raw and cumulative metrics where appropriate

Sources: [src/main.py:239-326]()

## Using Metrics for Strategy Comparison

When comparing bidding strategies, consider the following metrics:

1. **For agent profitability**: Focus on Net Utility
2. **For estimation quality**: Examine CTR RMSE and CTR Bias
3. **For bidding efficiency**: Analyze the different Regret metrics
4. **For auction design**: Consider Revenue, Social Surplus, and Social Welfare

The relative importance of these metrics depends on your research goals. For advertisers optimizing their own strategies, Net Utility and Regret metrics may be most important. For marketplace designers, Revenue and Social metrics may be more relevant.

Sources: [src/main.py:270-334]()

## Metric Calculation Implementation

The core metric calculations are implemented in the `Agent` class, with data collection and visualization handled in `main.py`. Each agent maintains logs of all auction interactions, which are used to compute the various metrics.

Key implementation details:
- Agent metrics are calculated in [src/Agent.py:96-118]()
- Metrics collection happens in [src/main.py:131-152]()
- Visualization and output generation in [src/main.py:270-345]()

---

# Page: Configuration System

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

# Page: First-Price Auction Configurations

# First-Price Auction Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [config/FP_DM_Oracle.json](config/FP_DM_Oracle.json)
- [config/FP_DM_TS.json](config/FP_DM_TS.json)
- [config/FP_DR_TS.json](config/FP_DR_TS.json)
- [config/FP_IPS_TS.json](config/FP_IPS_TS.json)

</details>



This document details the configuration options for First-Price auctions in AuctionGym, including parameter settings, agent configurations, and example use cases. For Second-Price auction configurations, see [Second-Price Auction Configurations](#3.2).

## Configuration Structure

First-Price auctions in AuctionGym are specified through JSON configuration files with the `allocation` parameter set to `"FirstPrice"`. These configurations control all aspects of the simulation environment, bidding strategies, and auction dynamics.

```json
{
  "random_seed": 0,
  "num_runs": 3,
  "num_iter": 20,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [ ... ],
  "output_dir": "results/output_directory/"
}
```

Sources: [CONFIG.md:5-22]()

## Core Parameters

| Parameter | Description |
|-----------|-------------|
| `random_seed` | Seed for random number generation to ensure reproducibility |
| `num_runs` | Number of simulation runs to average results over |
| `num_iter` | Number of iterations (bidders update beliefs after each iteration) |
| `rounds_per_iter` | Number of auction rounds per iteration |
| `num_participants_per_round` | Number of bidders participating in each auction round |
| `embedding_size` | Dimension of underlying context and item embeddings |
| `embedding_var` | Variance of the Gaussian distribution for sampling embeddings |
| `obs_embedding_size` | Dimension of observable context embeddings available to bidders |
| `allocation` | Set to `"FirstPrice"` for First-Price auctions |
| `agents` | List of agent configurations (bidders with their strategies) |
| `output_dir` | Directory where simulation results will be stored |

Sources: [CONFIG.md:9-21]()

## Agent Configuration

Each agent in a First-Price auction requires an allocator component and a bidder component:

```json
{
  "name": "Agent name",
  "num_copies": 3,
  "num_items": 12,
  "allocator": {
    "type": "AllocatorType",
    "kwargs": {}
  },
  "bidder": {
    "type": "BidderType",
    "kwargs": {}
  }
}
```

Sources: [CONFIG.md:26-32](), [config/FP_DM_Oracle.json:11-27]()

### First-Price Auction Component Types

#### Allocator Types

1. **OracleAllocator**: Perfect-information allocator that knows the true CTR values
   ```json
   "allocator": {
     "type": "OracleAllocator",
     "kwargs": {}
   }
   ```

2. **PyTorchLogisticRegressionAllocator**: Learning-based allocator that estimates CTR using logistic regression
   ```json
   "allocator": {
     "type": "PyTorchLogisticRegressionAllocator",
     "kwargs": {"embedding_size": 4, "num_items": 12}
   }
   ```

Sources: [CONFIG.md:35](), [config/FP_DM_Oracle.json:15-18](), [config/FP_DM_TS.json:16-18]()

#### Bidder Types

1. **TruthfulBidder**: Always bids the true value
   ```json
   "bidder": {
     "type": "TruthfulBidder",
     "kwargs": {}
   }
   ```

2. **ValueLearningBidder**: Learns to shade bids based on value estimates
   ```json
   "bidder": {
     "type": "ValueLearningBidder",
     "kwargs": {
       "gamma_sigma": 0.02,
       "init_gamma": 1.0,
       "inference": "\"search\""  // or "\"policy\""
     }
   }
   ```

3. **PolicyLearningBidder**: Learns bidding policy using reinforcement learning
   ```json
   "bidder": {
     "type": "PolicyLearningBidder",
     "kwargs": {
       "gamma_sigma": 0.02,
       "init_gamma": 1.0,
       "loss": "\"PPO\""
     }
   }
   ```

4. **DoublyRobustBidder**: Uses doubly robust estimation for bidding
   ```json
   "bidder": {
     "type": "DoublyRobustBidder",
     "kwargs": {
       "gamma_sigma": 0.02,
       "init_gamma": 1.0
     }
   }
   ```

Sources: [CONFIG.md:37](), [config/FP_DM_Oracle.json:19-26](), [config/FP_IPS_TS.json:19-26](), [config/FP_DR_TS.json:19-25]()

## Common Bidder Parameters

Most bidding strategies include these common parameters:

| Parameter | Description |
|-----------|-------------|
| `gamma_sigma` | Standard deviation for exploring different bid shading factors |
| `init_gamma` | Initial bid shading factor (1.0 means bidding true value initially) |

Additional parameters depend on the specific bidding strategy:
- For ValueLearningBidder: `inference` can be `"search"` or `"policy"`
- For PolicyLearningBidder: `loss` specifies the reinforcement learning algorithm (e.g., `"PPO"`)

Sources: [config/FP_DM_Oracle.json:22-24](), [config/FP_IPS_TS.json:22-24](), [config/FP_DR_TS.json:22-23]()

## Configuration to System Mapping

The following diagram shows how First-Price auction configuration parameters map to AuctionGym system components:

```mermaid
flowchart TD
    ConfigFile["JSON Configuration File"] --> SimParams["Simulation Parameters
    random_seed, num_runs, num_iter, 
    rounds_per_iter, num_participants_per_round"]
    
    ConfigFile --> AuctionParams["Auction Parameters
    allocation='FirstPrice', embedding_size, 
    embedding_var, obs_embedding_size"]
    
    ConfigFile --> AgentParams["Agent Parameters
    name, num_copies, num_items"]
    
    AgentParams --> AllocatorConfig["Allocator Configuration
    type, kwargs"]
    
    AgentParams --> BidderConfig["Bidder Configuration
    type, kwargs"]
    
    ConfigFile --> OutputConfig["Output Configuration
    output_dir"]
    
    SimParams --> SimEngine["Simulation Engine"]
    AuctionParams --> AuctionMech["First-Price Auction Mechanism"]
    
    AllocatorConfig --> Allocator["Allocator Instance
    - OracleAllocator
    - PyTorchLogisticRegressionAllocator"]
    
    BidderConfig --> Bidder["Bidder Instance
    - TruthfulBidder
    - ValueLearningBidder
    - PolicyLearningBidder
    - DoublyRobustBidder"]
    
    Allocator --> Agent["Agent Instance"]
    Bidder --> Agent
    
    Agent --> AuctionMech
    AuctionMech --> SimEngine
    SimEngine --> Results["Simulation Results"]
    OutputConfig --> Results
```

Sources: [CONFIG.md:5-37]()

## First-Price Auction Execution Flow

The following diagram illustrates the execution flow of a First-Price auction simulation:

```mermaid
sequenceDiagram
    participant Config as Configuration File
    participant SimEngine as Simulation Engine
    participant Agents as Agents
    participant FPAuction as First-Price Auction
    participant Results as Results
    
    Config->>SimEngine: Initialize with parameters
    SimEngine->>Agents: Create agents with specified bidders and allocators
    
    loop For each run
        loop For each iteration
            loop For rounds_per_iter
                SimEngine->>Agents: Generate context
                Agents->>Agents: Select item (allocator)
                Agents->>Agents: Determine bid amount (bidder)
                Agents->>FPAuction: Submit bids
                FPAuction->>FPAuction: Determine winner (highest bid)
                FPAuction->>Agents: Charge winner their bid amount
                Agents->>Agents: Update beliefs based on outcome
            end
            SimEngine->>Results: Record metrics for iteration
        end
    end
    SimEngine->>Results: Aggregate results across runs
```

Sources: [CONFIG.md:3-5]()

## Example Configurations

### Example 1: Value Learning Bidders with Oracle Allocator

This configuration uses the Oracle allocator (which knows true CTRs) with Value Learning bidders that use search for inference:

```json
{
  "random_seed": 0,
  "num_runs": 3,
  "num_iter": 20,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [{
    "name": "Oracle, DM (search)",
    "num_copies": 6,
    "num_items": 12,
    "allocator": {
      "type": "OracleAllocator",
      "kwargs": {}
    },
    "bidder": {
      "type": "ValueLearningBidder",
      "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0,
        "inference": "\"search\""
      }
    }
  }],
  "output_dir": "results/FP_DM_Oracle/"
}
```

Sources: [config/FP_DM_Oracle.json:1-29]()

### Example 2: Policy Learning Bidders with Thompson Sampling Allocator

This configuration uses the PyTorchLogisticRegressionAllocator with Policy Learning bidders:

```json
{
  "random_seed": 0,
  "num_runs": 2,
  "num_iter": 3,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [{
    "name": "IPS",
    "num_copies": 3,
    "num_items": 12,
    "allocator": {
      "type": "PyTorchLogisticRegressionAllocator",
      "kwargs": {"embedding_size": 4, "num_items": 12}
    },
    "bidder": {
      "type": "PolicyLearningBidder",
      "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0,
        "loss": "\"PPO\""
      }
    }
  }],
  "output_dir": "results/FP_IPS_TS/"
}
```

Sources: [config/FP_IPS_TS.json:1-29]()

### Example 3: Doubly Robust Bidders with Thompson Sampling Allocator

This configuration uses the PyTorchLogisticRegressionAllocator with Doubly Robust bidders:

```json
{
  "random_seed": 0,
  "num_runs": 2,
  "num_iter": 3,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [{
    "name": "DR",
    "num_copies": 3,
    "num_items": 12,
    "allocator": {
      "type": "PyTorchLogisticRegressionAllocator",
      "kwargs": {"embedding_size": 4, "num_items": 12}
    },
    "bidder": {
      "type": "DoublyRobustBidder",
      "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0
      }
    }
  }],
  "output_dir": "results/FP_DR_TS/"
}
```

Sources: [config/FP_DR_TS.json:1-29]()

## Parameter Tuning Guidelines

| Parameter | Impact | Recommendation |
|-----------|--------|----------------|
| `num_runs` | Statistical significance | 3-5 for reliable results |
| `num_iter` | Learning progression | 10-20 for convergence |
| `rounds_per_iter` | Learning stability | 10,000+ for learning-based bidders |
| `gamma_sigma` | Exploration vs. exploitation | 0.01-0.05, lower for conservative bidding |
| `init_gamma` | Initial bidding behavior | 1.0 (true value) is standard starting point |

Sources: [config/FP_DM_Oracle.json:3-5](), [config/FP_DM_TS.json:3-5](), [config/FP_DM_Oracle.json:22-23]()

## Related Resources

- For general configuration information, see [Configuration System](#3)
- For Second-Price auction configurations, see [Second-Price Auction Configurations](#3.2)
- For understanding bidding strategies, see [Bidding Strategies](#2.2)
- For auction mechanisms, see [Auction Types](#2.3)

---

# Page: Second-Price Auction Configurations

# Second-Price Auction Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIG.md](CONFIG.md)
- [config/SP_Oracle.json](config/SP_Oracle.json)
- [config/SP_Truthful_TS.json](config/SP_Truthful_TS.json)

</details>



This document provides comprehensive information on configuring Second-Price auctions in AuctionGym. Second-Price auctions (also known as Vickrey auctions) are a mechanism where the highest bidder wins but pays the second-highest bid price. For information about First-Price auction configurations, see [First-Price Auction Configurations](#3.1).

## Overview of Second-Price Auctions in AuctionGym

Second-Price auctions in AuctionGym are implemented as one of the core auction mechanisms. In these auctions:

1. Multiple agents submit bids for items based on a given context
2. The agent with the highest bid wins the auction
3. The winning agent pays the amount of the second-highest bid
4. The auction outcome affects the agent's utility and informs future bidding strategies

```mermaid
flowchart LR
    subgraph "Second-Price Auction Flow"
        A["Context Generation"] --> B["Agents Select Items"]
        B --> C["Agents Submit Bids"]
        C --> D["Determine Winner\n(Highest Bid)"]
        D --> E["Winner Pays\nSecond-Highest Bid"]
        E --> F["Update Agent Beliefs"]
    end
```

Sources: [CONFIG.md:19-19]()

## Configuration Structure

Second-Price auction configurations in AuctionGym follow the same general JSON structure as other auction types, with the key distinction being the `allocation` parameter set to `"SecondPrice"`.

```mermaid
graph TD
    Config["Configuration File"] --> GenParams["General Parameters"]
    Config --> AgentDefs["Agent Definitions"]
    Config --> OutputSettings["Output Settings"]
    
    GenParams --> A1["random_seed"]
    GenParams --> A2["num_runs"]
    GenParams --> A3["num_iter"]
    GenParams --> A4["rounds_per_iter"]
    GenParams --> A5["num_participants_per_round"]
    GenParams --> A6["embedding_size/var/obs_size"]
    GenParams --> A7["allocation: 'SecondPrice'"]
    
    AgentDefs --> B1["name"]
    AgentDefs --> B2["num_copies"]
    AgentDefs --> B3["num_items"]
    AgentDefs --> B4["allocator configuration"]
    AgentDefs --> B5["bidder configuration"]
    
    OutputSettings --> C1["output_dir"]
```

Sources: [CONFIG.md:9-21](), [config/SP_Oracle.json:1-26]()

## Core Configuration Parameters

The following parameters are essential for setting up Second-Price auctions:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `allocation` | Specifies the auction mechanism | `"SecondPrice"` |
| `num_participants_per_round` | Number of bidders in each auction round | `2` |
| `rounds_per_iter` | Number of auction rounds per iteration | `10000` |
| `num_iter` | Number of iterations (for metrics reporting) | `20` |
| `embedding_size` | Dimension of context and item embeddings | `5` |
| `embedding_var` | Variance of the embedding distribution | `1.0` |
| `obs_embedding_size` | Dimension of observable context embeddings | `4` |

Sources: [CONFIG.md:9-21](), [config/SP_Oracle.json:1-10]()

## Agent Configuration

Each agent in a Second-Price auction requires configuration of both allocator and bidder components:

```mermaid
classDiagram
    class AgentConfig {
        name: string
        num_copies: integer
        num_items: integer
        allocator: AllocatorConfig
        bidder: BidderConfig
    }
    
    class AllocatorConfig {
        type: string
        kwargs: object
    }
    
    class BidderConfig {
        type: string
        kwargs: object
    }
    
    AgentConfig *-- AllocatorConfig
    AgentConfig *-- BidderConfig
```

Sources: [CONFIG.md:24-32]()

### Allocator Options for Second-Price Auctions

Allocators determine which item to select for a given context:

| Allocator Type | Description | Required kwargs |
|----------------|-------------|----------------|
| `OracleAllocator` | Perfect-information allocator that knows true CTRs | None |
| `PyTorchLogisticRegressionAllocator` | Learning-based allocator using logistic regression | `embedding_size`, `num_items` |

Sources: [CONFIG.md:35-35](), [config/SP_Oracle.json:15-18](), [config/SP_Truthful_TS.json:15-18]()

### Bidder Options for Second-Price Auctions

Bidders determine how to bid based on welfare estimates:

| Bidder Type | Description | Required kwargs |
|-------------|-------------|----------------|
| `TruthfulBidder` | Bids true estimated value | None |
| `ValueLearningBidder` | Learns item values | Various |
| `PolicyLearningBidder` | Learns bidding policies | Various |
| `DoublyRobustBidder` | Combines value and policy learning | Various |

Sources: [CONFIG.md:37-37]()

## Example Configurations

### Oracle Allocator with Truthful Bidder

This configuration uses perfect information allocators and truthful bidders:

```json
{
  "allocation": "SecondPrice",
  "agents": [{
    "name": "Truthful Oracle",
    "num_copies": 6,
    "num_items": 12,
    "allocator": {
      "type": "OracleAllocator",
      "kwargs": {}
    },
    "bidder": {
      "type": "TruthfulBidder",
      "kwargs": {}
    }
  }]
}
```

Sources: [config/SP_Oracle.json:10-24]()

### Learned Allocator with Truthful Bidder

This configuration uses learning-based allocators with truthful bidders:

```json
{
  "allocation": "SecondPrice",
  "agents": [{
    "name": "Truthful Learnt",
    "num_copies": 6,
    "num_items": 12,
    "allocator": {
      "type": "PyTorchLogisticRegressionAllocator",
      "kwargs": {"embedding_size": 4, "num_items": 12}
    },
    "bidder": {
      "type": "TruthfulBidder",
      "kwargs": {}
    }
  }]
}
```

Sources: [config/SP_Truthful_TS.json:10-24]()

## Configuration to Code Entity Mapping

The following diagram shows how configuration parameters map to code entities in the AuctionGym system:

```mermaid
graph TD
    subgraph "Configuration File"
        SecondPriceConfig["allocation: 'SecondPrice'"]
        AgentConfig["agents configuration"]
    end
    
    subgraph "Code Entities"
        SPAuction["SecondPriceAuction Class"]
        AgentClass["Agent Class"]
        AllocatorClass["Allocator Interface"]
        BidderClass["Bidder Interface"]
        
        OracleAlloc["OracleAllocator Class"]
        LogisticTSAlloc["PyTorchLogisticRegressionAllocator Class"]
        
        TruthfulBid["TruthfulBidder Class"]
        ValueLearningBid["ValueLearningBidder Class"]
        PolicyLearningBid["PolicyLearningBidder Class"]
        DoublyRobustBid["DoublyRobustBidder Class"]
    end
    
    SecondPriceConfig --> SPAuction
    AgentConfig --> AgentClass
    AgentClass --> AllocatorClass
    AgentClass --> BidderClass
    
    AllocatorClass --> OracleAlloc
    AllocatorClass --> LogisticTSAlloc
    
    BidderClass --> TruthfulBid
    BidderClass --> ValueLearningBid
    BidderClass --> PolicyLearningBid
    BidderClass --> DoublyRobustBid
```

Sources: [CONFIG.md:19-37]()

## Auction Execution Flow

This diagram illustrates how a Second-Price auction executes in the system:

```mermaid
sequenceDiagram
    participant Sim as "Simulation Engine"
    participant Auction as "SecondPriceAuction"
    participant AgentA as "Agent A"
    participant AgentB as "Agent B"
    
    Sim->>Auction: initialize(config)
    Sim->>Auction: run_round()
    Auction->>Sim: generate_context()
    
    Auction->>AgentA: select_item(context)
    AgentA->>AgentA: allocator.estimate_CTR()
    AgentA->>Auction: item_selection
    
    Auction->>AgentB: select_item(context)
    AgentB->>AgentB: allocator.estimate_CTR()
    AgentB->>Auction: item_selection
    
    Auction->>AgentA: bid(context, item)
    AgentA->>AgentA: bidder.bid()
    AgentA->>Auction: bid_value
    
    Auction->>AgentB: bid(context, item)
    AgentB->>AgentB: bidder.bid()
    AgentB->>Auction: bid_value
    
    Auction->>Auction: determine_winner()
    Auction->>Auction: calculate_payment(second_highest_bid)
    
    Auction->>AgentA: update(context, outcome)
    Auction->>AgentB: update(context, outcome)
    
    Auction->>Sim: return metrics
```

Sources: [CONFIG.md:9-37]()

## Best Practices for Second-Price Auction Configuration

When configuring Second-Price auctions in AuctionGym, consider the following best practices:

1. **Participant Count**: Ensure `num_participants_per_round` is at least 2 for the second-price mechanism to be meaningful
2. **Iteration Planning**: Set `num_iter` and `rounds_per_iter` to allow sufficient learning for agents with learning-based components
3. **Mixed Agent Environments**: Include multiple agent types to study competitive bidding behavior
4. **Embedding Dimensions**: Choose appropriate `embedding_size` and `obs_embedding_size` values based on the complexity of the bidding environment
5. **Multiple Runs**: Use `num_runs` > 1 to average results across different random initializations

Sources: [config/SP_Oracle.json:1-26](), [config/SP_Truthful_TS.json:1-26]()

## Output and Results

The output directory (specified by `output_dir`) will contain metrics specific to Second-Price auctions, including:

- Agent utilities
- Allocation and estimation regrets
- Overbid and underbid statistics
- CTR estimation accuracy

Results are stored as CSV files and can be further analyzed or visualized to compare different agent strategies in Second-Price auction settings.

Sources: [config/SP_Oracle.json:25-25](), [config/SP_Truthful_TS.json:25-25]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/FP_DM_Oracle.json](config/FP_DM_Oracle.json)
- [config/SP_Oracle.json](config/SP_Oracle.json)

</details>



This page provides practical examples and use cases for AuctionGym, demonstrating how researchers and practitioners can utilize the simulation environment to evaluate bidding strategies and auction mechanisms in online advertising. For information about the overall system architecture, see [System Architecture](#2), and for details on configuring simulations, see [Configuration System](#3).

## Basic Usage Pattern

AuctionGym follows a consistent workflow for running simulations, from configuration to results analysis.

```mermaid
flowchart LR
    A["Configuration File\n(.json)"] --> B["Simulation Engine\n(main.py)"]
    B --> C["Run Simulations"]
    C --> D["Generate Results"]
    D --> E["CSV Metrics"]
    D --> F["Visualizations"]
```

Sources: [README.md:29-38]()

The basic usage pattern involves:
1. Creating or selecting a configuration file
2. Running the simulation using `main.py`
3. Analyzing the results in the generated output directory

Example of running a simulation:

```
python src/main.py config/SP_Oracle.json
```

This will generate a results directory containing CSV files with raw metrics and PDF files with visualizations.

## Common Use Cases

AuctionGym supports several key use cases for auction research and evaluation:

### 1. Comparing Bidding Strategies

One of the primary use cases for AuctionGym is comparing different bidding strategies under controlled conditions.

```mermaid
graph TD
    subgraph "Bidding Strategies in AuctionGym"
        TruthfulBidder["TruthfulBidder\n(Bids true value)"]
        ValueBidder["ValueLearningBidder\n(Learns to estimate value)"]
        PolicyBidder["PolicyLearningBidder\n(Learns bidding policy)"]
        DoublyRobustBidder["DoublyRobustBidder\n(Combines value and policy)"]
    end

    ConfigFile["Configuration File\n(.json)"] --> SimulationSetup
    SimulationSetup --> TruthfulBidder & ValueBidder & PolicyBidder & DoublyRobustBidder
    TruthfulBidder & ValueBidder & PolicyBidder & DoublyRobustBidder --> AuctionMechanism
    AuctionMechanism --> Results["Performance Metrics\n(Utility, Regret, etc.)"]
```

Sources: [config/SP_Oracle.json:19-22](), [config/FP_DM_Oracle.json:19-26]()

To compare bidding strategies:

1. Create configurations with different bidder types while keeping other parameters consistent
2. Run simulations for each configuration
3. Compare metrics across strategies (utility, regret, etc.)

### 2. Evaluating Auction Mechanisms

AuctionGym allows researchers to evaluate different auction mechanisms with the same set of bidders.

```mermaid
graph TD
    subgraph "Auction Mechanisms"
        FP["FirstPrice\n(Highest bidder pays their bid)"]
        SP["SecondPrice\n(Highest bidder pays second highest bid)"]
    end

    Bidders["Agent Bidding Strategies"] --> FP & SP
    FP & SP --> Metrics["Comparative Metrics"]
    Metrics --> Analysis["Mechanism Analysis"]

    class FP,SP,Bidders,Metrics,Analysis default
```

Sources: [config/SP_Oracle.json:10](), [config/FP_DM_Oracle.json:10]()

Key comparisons often include:
- Advertiser welfare (utility)
- Auctioneer revenue
- Allocation efficiency
- Bid shading behavior

### 3. Studying Competition Effects

As mentioned in the README, AuctionGym can be used to study how different levels of competition affect auction outcomes.

```mermaid
flowchart TD
    subgraph "Competition Analysis"
        ConfigLow["Low Competition\n(Few participants)"]
        ConfigMed["Medium Competition"]
        ConfigHigh["High Competition\n(Many participants)"]
    end
    
    ConfigLow & ConfigMed & ConfigHigh --> SimEngine["Simulation Engine"]
    SimEngine --> Results["Comparative Results"]
    Results --> |"Analysis"| Insights["Competition Insights"]
```

Sources: [README.md:21-22]()

To study competition effects:
1. Modify `num_participants_per_round` in configuration files
2. Run simulations with varying levels of competition
3. Analyze how metrics change with increased competition

### 4. Analyzing Bid Shading in First-Price Auctions

AuctionGym is particularly useful for studying bid shading behavior, where bidders strategically reduce their bids in first-price auctions.

```mermaid
graph TD
    subgraph "Bid Shading Analysis"
        TruthfulBids["Truthful Bidding"]
        ShadedBids["Value-based Bid Shading"]
    end
    
    FPAuction["First-Price Auction"] --> TruthfulBids & ShadedBids
    TruthfulBids & ShadedBids --> Comparison["Performance Comparison"]
    Comparison --> |"Shading Factor Analysis"| Insights["Strategic Insights"]
```

Sources: [README.md:22-23](), [config/FP_DM_Oracle.json:19-26]()

## Example Simulation: Second-Price Auction with Truthful Bidders

Below is a walkthrough of a complete simulation example using truthful bidders in a second-price auction.

### Configuration

The configuration file specifies all parameters for the simulation:

```mermaid
graph TD
    subgraph "SP_Oracle.json Configuration"
        SimParams["Simulation Parameters\n- random_seed: 0\n- num_runs: 3\n- num_iter: 20\n- rounds_per_iter: 10000"]
        
        AuctionParams["Auction Parameters\n- allocation: SecondPrice\n- embedding_size: 5\n- embedding_var: 1.0"]
        
        AgentParams["Agent Parameters\n- name: Truthful Oracle\n- num_copies: 6\n- num_items: 12"]
        
        AllocatorParams["Allocator\n- type: OracleAllocator"]
        
        BidderParams["Bidder\n- type: TruthfulBidder"]
    end
    
    SimParams & AuctionParams & AgentParams --> FullConfig["Complete Configuration"]
    AgentParams --> AllocatorParams & BidderParams
    AllocatorParams & BidderParams --> AgentBehavior["Agent Behavior"]
```

Sources: [config/SP_Oracle.json:1-26]()

### Running the Simulation

To run the simulation:

```
python src/main.py config/SP_Oracle.json
```

This will:
1. Initialize the simulation with the specified parameters
2. Create the required number of agents with OracleAllocator and TruthfulBidder components
3. Run the specified number of auction rounds
4. Collect metrics and generate visualizations

### Analyzing Results

The simulation generates:
- CSV files with raw metrics
- PDF visualizations for easy interpretation

Key metrics to analyze include:
- Net utility (profit after costs)
- Gross utility (value obtained)
- Various types of regret (allocation, estimation, overbid, underbid)
- CTR estimation accuracy metrics (RMSE, bias)

## Example Simulation: First-Price Auction with Value Learning

This example demonstrates a more complex scenario with learning-based bidders in a first-price auction.

### Configuration

```mermaid
graph TD
    subgraph "FP_DM_Oracle.json Configuration"
        SimParams["Simulation Parameters\n- random_seed: 0\n- num_runs: 3\n- num_iter: 20\n- rounds_per_iter: 10000"]
        
        AuctionParams["Auction Parameters\n- allocation: FirstPrice\n- embedding_size: 5\n- embedding_var: 1.0"]
        
        AgentParams["Agent Parameters\n- name: Oracle, DM (search)\n- num_copies: 6\n- num_items: 12"]
        
        AllocatorParams["Allocator\n- type: OracleAllocator"]
        
        BidderParams["Bidder\n- type: ValueLearningBidder\n- gamma_sigma: 0.02\n- init_gamma: 1.0\n- inference: search"]
    end
    
    SimParams & AuctionParams & AgentParams --> FullConfig["Complete Configuration"]
    AgentParams --> AllocatorParams & BidderParams
    AllocatorParams & BidderParams --> AgentBehavior["Agent Behavior"]
```

Sources: [config/FP_DM_Oracle.json:1-29]()

### Understanding Value Learning Bidders

In this example, ValueLearningBidder agents:
1. Learn to estimate the true value of items
2. Use a "search" inference method to determine optimal bid amounts
3. Apply controlled bid shading (through gamma parameters) to maximize profit in first-price auctions

## Integrating AuctionGym into Research Workflows

The following diagram illustrates how AuctionGym fits into a typical research workflow for studying auction mechanisms or bidding strategies:

```mermaid
flowchart LR
    subgraph "Research Workflow with AuctionGym"
        HypothesisFormulation["Hypothesis\nFormulation"]
        ExpDesign["Experiment Design\n(Configuration Files)"]
        SimRun["Simulation Run\n(main.py)"]
        ResultsAnalysis["Results Analysis\n(Metrics & Visualizations)"]
        Conclusions["Conclusions"]
        Iteration["Refine Hypothesis\nor Methods"]
    end
    
    HypothesisFormulation --> ExpDesign
    ExpDesign --> SimRun
    SimRun --> ResultsAnalysis
    ResultsAnalysis --> Conclusions
    Conclusions --> Iteration
    Iteration --> ExpDesign
```

Sources: [README.md:8-14](), [README.md:29-38]()

## Comparing Different Bidder Types

The table below summarizes the key bidder types available in AuctionGym and their primary use cases:

| Bidder Type | Description | Primary Use Case |
|-------------|-------------|------------------|
| TruthfulBidder | Always bids true value | Baseline for comparison; optimal in second-price auctions |
| ValueLearningBidder | Learns to estimate value and adjusts bids accordingly | Studying value estimation and optimal bid shading |
| PolicyLearningBidder | Directly learns optimal bidding policy | Comparing direct policy learning vs. value-based approaches |
| DoublyRobustBidder | Combines value and policy learning | Evaluating hybrid approaches to bidding |

Sources: [config/SP_Oracle.json:19-22](), [config/FP_DM_Oracle.json:19-26]()

## Conclusion

AuctionGym provides a flexible and comprehensive environment for evaluating bidding strategies and auction mechanisms. By using the examples and use cases outlined in this document, researchers and practitioners can:

1. Design controlled experiments to test bidding strategies
2. Compare auction mechanisms under different conditions
3. Study the effects of competition and bid shading
4. Develop and evaluate novel approaches to bidding and allocation

The simulation environment offers reproducible results and detailed metrics, allowing for rigorous analysis and comparison of different approaches to online advertising auctions.

---

# Page: Comparing Bidding Strategies

# Comparing Bidding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/FP_DM_TS.json](config/FP_DM_TS.json)
- [config/FP_DR_TS.json](config/FP_DR_TS.json)
- [config/FP_IPS_TS.json](config/FP_IPS_TS.json)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope

This document describes how to effectively compare different bidding strategies using AuctionGym. It covers the configuration setup, execution of comparative experiments, analysis of performance metrics, and visualization of results. For information about specific bidding strategy implementations, see [Bidding Strategies](#2.2). For details on evaluating auction mechanisms rather than bidders, see [Evaluating Auction Mechanisms](#4.2).

## Overview of Available Bidding Strategies

AuctionGym provides several bidding strategy implementations that can be compared in experimental settings:

- **TruthfulBidder**: Bids the true value for items with no strategic shading
- **ValueLearningBidder**: Learns to estimate CTR and shade bids based on value estimates
- **PolicyLearningBidder**: Uses IPS (Inverse Propensity Scoring) to directly learn bidding policies
- **DoublyRobustBidder**: Combines aspects of value and policy learning for more robust performance

### Bidding Strategy Class Hierarchy

```mermaid
classDiagram
    class Bidder {
        <<interface>>
        +bid()
        +update()
    }
    
    class TruthfulBidder {
        +truthful: True
        +bid(): returns true value
        +update(): no-op
    }
    
    class ValueLearningBidder {
        +truthful: False
        +gamma_sigma: float
        +init_gamma: float
        +inference: str
        +gammas: list
        +bid(): shades based on value estimate
        +update(): updates value estimates and shading
    }
    
    class PolicyLearningBidder {
        +truthful: False
        +gamma_sigma: float
        +init_gamma: float
        +loss: str
        +gammas: list
        +bid(): directly outputs bid from policy
        +update(): updates policy via IPS
    }
    
    class DoublyRobustBidder {
        +truthful: False
        +gamma_sigma: float
        +init_gamma: float
        +gammas: list
        +bid(): uses DR estimator to determine bid
        +update(): updates both value and policy components
    }
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
```

Sources: [src/main.py:14-16]()

## Setting Up Strategy Comparisons

To compare different bidding strategies, you need to create appropriate configuration files and run simulations using the main script.

### Configuration File Structure

The core of strategy comparison is creating JSON configuration files that specify the strategies to be compared. Each configuration file follows this basic structure:

```mermaid
graph TD
    subgraph "Configuration File Structure"
        A["Simulation Parameters"] --> B["Random Seed"]
        A --> C["Number of Runs"]
        A --> D["Number of Iterations"]
        A --> E["Rounds per Iteration"]
        A --> F["Participants per Round"]
        
        G["Environment Parameters"] --> H["Embedding Size"]
        G --> I["Embedding Variance"]
        G --> J["Observable Embedding Size"]
        
        K["Auction Parameters"] --> L["Allocation Mechanism"]
        
        M["Agent Specifications"] --> N["Agent Name"]
        M --> O["Number of Copies"]
        M --> P["Number of Items"]
        M --> Q["Allocator Configuration"]
        M --> R["Bidder Configuration"]
        
        S["Output Configuration"] --> T["Output Directory"]
    end
```

Sources: [config/FP_DM_TS.json:1-29](), [config/FP_DR_TS.json:1-29](), [config/FP_IPS_TS.json:1-29]()

### Example Configuration

Here's an example configuration for comparing a DoublyRobustBidder strategy:

```
{
  "random_seed": 0,
  "num_runs": 2,
  "num_iter": 3,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [{
    "name": "DR",
    "num_copies": 3,
    "num_items": 12,
    "allocator": {
      "type": "PyTorchLogisticRegressionAllocator",
      "kwargs": {"embedding_size": 4, "num_items": 12}
    },
    "bidder": {
      "type": "DoublyRobustBidder",
      "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0
      }
    }
  }],
  "output_dir": "results/FP_DR_TS/"
}
```

Sources: [config/FP_DR_TS.json:1-29]()

### Creating Multi-Strategy Comparisons

To directly compare multiple strategies in the same simulation, you can modify your configuration file to include multiple agent definitions. For example:

```
{
  "random_seed": 0,
  "num_runs": 2,
  "num_iter": 3,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [
    {
      "name": "Truthful",
      "num_copies": 1,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "TruthfulBidder",
        "kwargs": {}
      }
    },
    {
      "name": "ValueLearning",
      "num_copies": 1,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "ValueLearningBidder",
        "kwargs": {
          "gamma_sigma": 0.02,
          "init_gamma": 1.0,
          "inference": "\"policy\""
        }
      }
    }
  ],
  "output_dir": "results/strategy_comparison/"
}
```

## Running the Comparison

To run a comparison using a specific configuration file:

```
python src/main.py config/your_comparison_config.json
```

The simulation execution follows this workflow:

```mermaid
flowchart TD
    A["Load Configuration"] --> B["Set Up RNG & Parameters"]
    B --> C["Initialize Item Catalog"]
    C --> D["Instantiate Agents with Bidders/Allocators"]
    D --> E["Run Simulation Loops"]
    
    subgraph "Simulation Loop"
        F["Run for num_runs"] --> G["Run for num_iter per run"]
        G --> H["Run for rounds_per_iter per iteration"]
        H --> I["Simulate auction opportunities"]
        I --> J["Collect and store metrics"]
        J --> K["Agents update strategies"]
    end
    
    E --> L["Generate Summary Statistics"]
    L --> M["Create Visualizations"]
    L --> N["Output CSV Data"]
```

Sources: [src/main.py:112-156](), [src/main.py:183-186]()

## Key Performance Metrics

When comparing bidding strategies, AuctionGym tracks several metrics:

| Metric | Description | Implementation Location |
|--------|-------------|-------------------------|
| Net Utility | Utility after accounting for costs | [src/main.py:120]() |
| Gross Utility | Utility without considering costs | [src/main.py:121]() |
| Allocation Regret | Regret due to suboptimal item allocation | [src/main.py:134]() |
| Estimation Regret | Regret due to incorrect value estimates | [src/main.py:135]() |
| Overbid Regret | Regret from bidding too high | [src/main.py:136]() |
| Underbid Regret | Regret from bidding too low | [src/main.py:137]() |
| CTR RMSE | Root mean squared error of CTR estimates | [src/main.py:139]() |
| CTR Bias | Systematic bias in CTR estimates | [src/main.py:140]() |
| Shading Factors | For non-truthful bidders, the bid-to-value ratio | [src/main.py:142-145]() |

These metrics are tracked per agent, per iteration, and averaged across runs to provide robust comparisons.

Sources: [src/main.py:131-145](), [src/main.py:228-237]()

## Result Analysis and Visualization

AuctionGym automatically generates visualizations and data files to help analyze bidding strategy performance.

### Visualization Pipeline

```mermaid
flowchart LR
    A["Raw Metric Data"] --> B["DataFrame Conversion"]
    B --> C["Plot Generation"]
    C --> D["PDF Output Files"]
    B --> E["CSV Output Files"]
    
    subgraph "Metrics Visualized"
        F["Agent Level Metrics"]
        G["System Level Metrics"]
    end
    
    F --> F1["Net Utility"]
    F --> F2["Gross Utility"]
    F --> F3["Allocation Regret"]
    F --> F4["Estimation Regret"]
    F --> F5["Overbid/Underbid Regret"]
    F --> F6["CTR RMSE & Bias"]
    F --> F7["Shading Factors"]
    
    G --> G1["Auction Revenue"]
    G --> G2["Social Surplus"]
    G --> G3["Social Welfare"]
```

Sources: [src/main.py:270-295](), [src/main.py:328-334]()

### Interpreting Results

When comparing bidding strategies, look for these key indicators:

1. **Net Utility**: Higher values indicate more effective strategies
2. **Regret Metrics**: Lower values indicate better performance
3. **CTR RMSE and Bias**: Measure how well the strategy understands the environment
4. **Shading Factors**: Show how aggressively the strategy shades bids below true value

For learning-based strategies (ValueLearningBidder, PolicyLearningBidder, DoublyRobustBidder), observe the trend over iterations to assess learning effectiveness.

## Example Comparison: Value Learning vs. Policy Learning vs. Doubly Robust

Based on the configuration files provided, here's a demonstration of setting up a comparison between the three learning-based bidding strategies in a first-price auction environment:

### Comparative Configuration

Create a configuration file that includes all three strategy types:

```
{
  "random_seed": 0,
  "num_runs": 3,
  "num_iter": 5,
  "rounds_per_iter": 10000,
  "num_participants_per_round": 2,
  "embedding_size": 5,
  "embedding_var": 1.0,
  "obs_embedding_size": 4,
  "allocation": "FirstPrice",
  "agents": [
    {
      "name": "DM-Policy",
      "num_copies": 1,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator", 
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "ValueLearningBidder",
        "kwargs": {
          "gamma_sigma": 0.02, 
          "init_gamma": 1.0,
          "inference": "\"policy\""
        }
      }
    },
    {
      "name": "IPS-PPO",
      "num_copies": 1,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "PolicyLearningBidder",
        "kwargs": {
          "gamma_sigma": 0.02,
          "init_gamma": 1.0,
          "loss": "\"PPO\""
        }
      }
    },
    {
      "name": "DoublyRobust",
      "num_copies": 1,
      "num_items": 12,
      "allocator": {
        "type": "PyTorchLogisticRegressionAllocator",
        "kwargs": {"embedding_size": 4, "num_items": 12}
      },
      "bidder": {
        "type": "DoublyRobustBidder",
        "kwargs": {
          "gamma_sigma": 0.02,
          "init_gamma": 1.0
        }
      }
    }
  ],
  "output_dir": "results/strategy_comparison/"
}
```

Sources: [config/FP_DM_TS.json:1-29](), [config/FP_DR_TS.json:1-29](), [config/FP_IPS_TS.json:1-29]()

## Best Practices for Strategy Comparison

When comparing bidding strategies with AuctionGym, consider these best practices:

1. **Use consistent random seeds**: To ensure fair comparison, use the same random seed across experiments.

2. **Sufficient iterations and runs**: Learning-based strategies may require multiple iterations to converge. Use enough iterations (e.g., 10+) and runs (e.g., 5+) for robust results.

3. **Balanced competition**: When comparing strategies in direct competition, ensure a balanced number of copies for each strategy type.

4. **Control environment complexity**: Start with simpler environments (fewer items, smaller embedding sizes) and gradually increase complexity.

5. **Compare against baselines**: Always include truthful bidding as a baseline for comparison.

6. **Cross-mechanism validation**: Test strategies across both first-price and second-price auctions to understand their versatility.

7. **Examine all metrics**: Don't focus solely on utility—regret metrics and CTR estimation quality provide deeper insights into strategy performance.

## Conclusion

Comparing bidding strategies effectively is central to researching and developing optimal approaches for online advertising auctions. AuctionGym provides a comprehensive toolkit for configuring experiments, running simulations, and analyzing results across different strategies and auction mechanisms.

For further details on specific auction mechanisms, see [Auction Types](#2.3). To learn about implementing custom bidding strategies, refer to the [Development Guide](#5).

Sources: [src/main.py:1-346]()

---

# Page: Evaluating Auction Mechanisms

# Evaluating Auction Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/FP_DM_Oracle.json](config/FP_DM_Oracle.json)
- [config/SP_Oracle.json](config/SP_Oracle.json)
- [src/main.py](src/main.py)

</details>



## Purpose and Scope

This document explains how to use AuctionGym to evaluate and compare different auction mechanisms, particularly First-Price and Second-Price auctions. It covers configuration setup, the metrics used for evaluation, and how to analyze and interpret the results of auction simulations. This page focuses specifically on comparing auction mechanism designs rather than bidding strategies, which are covered in [Comparing Bidding Strategies](#4.1).

## Overview of Auction Mechanisms in AuctionGym

AuctionGym supports two fundamental auction mechanisms that form the foundation of many online advertising systems:

```mermaid
flowchart TD
    subgraph "AuctionGym Mechanisms"
        FP["FirstPrice"] --> |"Winner pays\ntheir own bid"| Winner1
        SP["SecondPrice"] --> |"Winner pays\nsecond-highest bid"| Winner1
        
        subgraph "Auction Process"
            Items["Item Selection"] --> Bids["Bid Submission"]
            Bids --> Allocation["Allocation Decision"]
            Allocation --> Pricing["Price Determination"]
            Pricing --> Winner1["Winner & Payment"]
        end
    end
```

Sources: [src/main.py:12-16]()

## Configuring Auction Mechanism Evaluations

### Configuration Structure

To evaluate auction mechanisms, you need to set up JSON configuration files that specify the auction type and other simulation parameters.

```mermaid
classDiagram
    class "AuctionConfig" {
        random_seed: integer
        num_runs: integer
        num_iter: integer
        rounds_per_iter: integer
        num_participants_per_round: integer
        embedding_size: integer
        embedding_var: float
        obs_embedding_size: integer
        allocation: string
        agents: array
        output_dir: string
    }
    
    class "Agent" {
        name: string
        num_copies: integer
        num_items: integer
        allocator: object
        bidder: object
    }
    
    "AuctionConfig" --> "Agent": contains
```

Sources: [config/FP_DM_Oracle.json:1-29](), [config/SP_Oracle.json:1-26]()

### Key Configuration Parameters

The following parameters are crucial when setting up auction mechanism evaluations:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `allocation` | Auction mechanism type | `"FirstPrice"`, `"SecondPrice"` |
| `num_runs` | Number of independent simulation runs | `3` |
| `num_iter` | Number of iterations per run | `20` |
| `rounds_per_iter` | Number of auction rounds per iteration | `10000` |
| `num_participants_per_round` | Number of agents participating in each auction round | `2` |
| `agents` | List of agent configurations | See below |

Sources: [config/FP_DM_Oracle.json:2-11](), [config/SP_Oracle.json:2-11]()

### First-Price Auction Configuration Example

```json
{
  "allocation": "FirstPrice",
  "agents": [{
    "name": "Oracle, DM (search)",
    "num_copies": 6,
    "num_items": 12,
    "allocator": {
      "type": "OracleAllocator",
      "kwargs": {}
    },
    "bidder": {
      "type": "ValueLearningBidder",
      "kwargs": {
        "gamma_sigma": 0.02,
        "init_gamma": 1.0,
        "inference": "\"search\""
      }
    }
  }]
}
```

Sources: [config/FP_DM_Oracle.json:10-27]()

### Second-Price Auction Configuration Example

```json
{
  "allocation": "SecondPrice",
  "agents": [{
    "name": "Truthful Oracle",
    "num_copies": 6,
    "num_items": 12,
    "allocator": {
      "type": "OracleAllocator",
      "kwargs": {}
    },
    "bidder": {
      "type": "TruthfulBidder",
      "kwargs": {}
    }
  }]
}
```

Sources: [config/SP_Oracle.json:10-24]()

## Running Auction Mechanism Evaluations

To evaluate auction mechanisms, run the main simulation script with the appropriate configuration files:

```bash
# Run First-Price auction simulation
python src/main.py config/FP_DM_Oracle.json

# Run Second-Price auction simulation
python src/main.py config/SP_Oracle.json
```

The simulation process follows this workflow:

```mermaid
flowchart TD
    Config["Configuration Loading"] --> RNG["Initialize RNG"]
    RNG --> AgentInit["Instantiate Agents"]
    AgentInit --> AuctionInit["Instantiate Auction"]
    AuctionInit --> SimLoop["Simulation Loop"]
    
    subgraph "Simulation Loop"
        IterLoop["Iterations"] --> RoundLoop["Rounds"]
        RoundLoop --> Opportunity["Simulate Opportunity"]
        Opportunity --> Metrics["Collect Metrics"]
        Metrics --> Update["Update Agents"]
    end
    
    SimLoop --> Output["Generate Output"]
    
    subgraph "Output Generation"
        Plots["Generate Plots"]
        CSV["Generate CSV Files"]
    end
    
    Output --> Plots
    Output --> CSV
```

Sources: [src/main.py:157-345]()

## Metrics for Auction Mechanism Evaluation

AuctionGym provides a comprehensive set of metrics to evaluate and compare auction mechanisms:

### Agent-Level Metrics

| Metric | Description | Source Code |
|--------|-------------|-------------|
| Net Utility | Value obtained minus payment | [src/main.py:121]() |
| Gross Utility | Value obtained without subtracting payment | [src/main.py:122]() |
| Allocation Regret | Regret from suboptimal item allocation | [src/main.py:134]() |
| Estimation Regret | Regret from incorrect value estimations | [src/main.py:135]() |
| Overbid Regret | Regret from bidding too high | [src/main.py:136]() |
| Underbid Regret | Regret from bidding too low | [src/main.py:137]() |
| CTR RMSE | Root Mean Square Error in CTR estimation | [src/main.py:139]() |
| CTR Bias | Systematic bias in CTR estimation | [src/main.py:140]() |
| Shading Factors | How much agents shade bids vs. true values | [src/main.py:142-145]() |

Sources: [src/main.py:121-153]()

### System-Level Metrics

| Metric | Description | Source Code |
|--------|-------------|-------------|
| Auction Revenue | Total payments collected by the auction | [src/main.py:126]() |
| Social Surplus | Sum of all agents' net utilities | [src/main.py:330]() |
| Social Welfare | Sum of all agents' gross utilities | [src/main.py:333]() |

Sources: [src/main.py:126-127](), [src/main.py:330-334]()

## Visualizing and Analyzing Auction Performance

AuctionGym automatically generates visualizations to compare auction mechanisms:

```mermaid
flowchart LR
    Data["Simulation Data"] --> Plots["Generate Plots"]
    Plots --> AgentPlots["Agent-Level Plots"]
    Plots --> SystemPlots["System-Level Plots"]
    
    subgraph "Agent-Level Analysis"
        NetUtility["Net Utility Over Time"]
        GrossUtility["Gross Utility Over Time"]
        Regrets["Various Regret Metrics"]
        CTR["CTR Estimation Quality"]
        Shading["Bid Shading Behavior"]
    end
    
    subgraph "System-Level Analysis"
        Revenue["Auction Revenue"]
        Surplus["Social Surplus"]
        Welfare["Social Welfare"]
    end
    
    AgentPlots --> NetUtility
    AgentPlots --> GrossUtility
    AgentPlots --> Regrets
    AgentPlots --> CTR
    AgentPlots --> Shading
    
    SystemPlots --> Revenue
    SystemPlots --> Surplus
    SystemPlots --> Welfare
```

Sources: [src/main.py:238-334]()

### Output Format and Location

The simulation results are stored in:

1. CSV files for detailed analysis
2. PDF plots for visual comparison

All output files are saved to the directory specified by the `output_dir` parameter in the configuration file.

Sources: [src/main.py:224-345]()

## Comparing First-Price and Second-Price Auctions

When evaluating auction mechanisms, pay special attention to these key comparisons:

### First-Price vs. Second-Price: Theoretical Differences

```mermaid
flowchart TD
    subgraph "First-Price Auction"
        FP1["Highest bidder wins"] --> FP2["Winner pays their own bid"]
        FP2 --> FP3["Strategic bidding needed"]
        FP3 --> FP4["Bid shading is optimal"]
    end
    
    subgraph "Second-Price Auction"
        SP1["Highest bidder wins"] --> SP2["Winner pays second-highest bid"]
        SP2 --> SP3["Truth-telling is optimal"]
        SP3 --> SP4["No strategic bidding needed"]
    end
```

Sources: [src/main.py:12-16]()

### Key Comparative Metrics

When comparing First-Price and Second-Price auctions, focus on:

1. **Revenue Comparison**: First-Price auctions may generate different revenue than Second-Price depending on bidding strategies.
2. **Social Welfare**: Measures the total value created, regardless of who captures it.
3. **Bidding Behavior**: First-Price auctions typically show bid shading, while Second-Price should show truthful bidding.
4. **Market Dynamics**: How metrics evolve over time as agents learn.

## Best Practices for Auction Mechanism Evaluation

1. **Run Multiple Independent Simulations**: Use `num_runs` > 1 to account for randomness.
2. **Sufficient Iterations and Rounds**: Ensure `num_iter` and `rounds_per_iter` are large enough for convergence.
3. **Consistent Agent Configuration**: When comparing auction mechanisms, keep agent configurations as similar as possible.
4. **Compare Similar Bidding Strategies**: For First-Price auctions, use strategies that can learn optimal shading.
5. **Analyze Long-Term Behavior**: Focus on metrics after learning has stabilized.

## Example Workflow

A typical workflow for evaluating auction mechanisms includes:

1. Create configuration files for each auction type you want to compare
2. Run simulations for each configuration
3. Compare the output metrics across auction types
4. Analyze how different bidding strategies perform in each auction type
5. Examine both agent-level and system-level metrics to understand the trade-offs

Sources: [src/main.py:157-345]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides essential information for developers who want to contribute to or extend AuctionGym. It covers the codebase structure, extension points, and contribution guidelines. For an overview of AuctionGym's purpose and features, see [AuctionGym Overview](#1). For detailed configuration instructions, refer to [Configuration System](#3).

## Codebase Structure

AuctionGym is designed with modularity and extensibility in mind. Understanding the codebase organization is crucial for effective development.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Components"
        A["Simulation Engine"] --> B["Agents"]
        A --> C["Auction Mechanisms"]
        A --> D["Metrics Collection"]
        B --> E["Bidders"]
        B --> F["Allocators"]
    end
    
    subgraph "Configuration"
        G["JSON Config Files"] --> A
    end
    
    subgraph "Output"
        A --> H["CSV Results"]
        A --> I["Visualizations"]
    end
```

Sources: N/A (Based on system diagrams)

### Component Relationships

The following diagram illustrates the relationships between the main classes in AuctionGym:

```mermaid
classDiagram
    class Agent {
        +bidder
        +allocator
        +bid()
        +select_item()
        +update()
    }
    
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
    
    Agent o-- Bidder : uses
    Agent o-- Allocator : uses
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
    
    Allocator <|-- OracleAllocator
    Allocator <|-- LogisticTSAllocator
```

Sources: N/A (Based on system diagrams)

## Extension Points

AuctionGym is designed to be extensible. The following sections outline how to extend different components of the system.

### Adding New Bidding Strategies

To implement a new bidding strategy, create a new class that inherits from the `Bidder` interface and implements the required methods:

1. Create a new Python file in the appropriate directory for your bidder
2. Implement the `bid()` method to define the bidding logic
3. Implement the `update()` method to handle post-auction updates
4. Register your bidder so it can be instantiated from configuration files

### Adding New Allocators

To implement a new allocator:

1. Create a new class that inherits from the `Allocator` interface
2. Implement the `estimate_CTR()` method to provide CTR estimations
3. Implement the `update()` method to handle learning updates
4. Register your allocator in the system

### Adding New Auction Mechanisms

To add a new auction mechanism:

1. Implement the allocation and pricing rules
2. Ensure proper integration with the existing metrics collection
3. Update the configuration system to support the new auction type

### Adding New Metrics

To add new evaluation metrics:

1. Define the metric calculation logic
2. Add collection points in the simulation flow
3. Update visualization tools to display the new metrics

## Development Workflow

### Setting Up the Development Environment

1. Fork the repository
2. Clone your fork locally
3. Install dependencies
4. Create a branch for your changes

### Testing Your Changes

Before submitting a pull request:

1. Ensure your code follows the project's style guidelines
2. Run tests to verify functionality
3. Check that your changes don't break existing features
4. Document your changes appropriately

## Contribution Process

AuctionGym follows standard open-source contribution practices. The following diagram illustrates the contribution workflow:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Test Changes"]
    D --> E["Commit Changes"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["PR Merged"]
```

Sources: [CONTRIBUTING.md:1-60]()

### Contributing Guidelines

The project welcomes contributions from the community. To contribute effectively:

1. **Before starting work**:
   - Check existing issues and pull requests
   - Open an issue to discuss significant changes
   - Work against the latest source on the main branch

2. **When submitting a pull request**:
   - Focus on specific changes
   - Ensure local tests pass
   - Use clear commit messages
   - Complete the pull request template
   - Respond to CI failures and review comments

For detailed guidelines, refer to [Contributing Guidelines](#5.1).

Sources: [CONTRIBUTING.md:23-40]()

### Reporting Issues

When reporting bugs or requesting features:

1. Use the GitHub issue tracker
2. Check for existing related issues
3. Include detailed information:
   - Reproducible test case
   - Version information
   - Relevant environment details

Sources: [CONTRIBUTING.md:10-20]()

### Code of Conduct

This project has adopted the Amazon Open Source Code of Conduct. All contributors are expected to adhere to this code of conduct.

Sources: [CODE_OF_CONDUCT.md:1-4]()

## Security Considerations

If you discover a potential security issue, please notify AWS/Amazon Security via their vulnerability reporting page instead of creating a public GitHub issue.

Sources: [CONTRIBUTING.md:53-54]()

## Licensing

Contributions to AuctionGym must comply with the project's licensing terms. By submitting a contribution, you confirm that you have the right to license your contribution under the project's license.

For more detailed information about licensing and other legal aspects, see [License and Legal Information](#5.2).

Sources: [CONTRIBUTING.md:57-59]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document outlines the process for contributing to the AuctionGym project. It covers bug reporting, feature requests, and code contributions. For information about licensing and legal aspects, see [License and Legal Information](#5.2).

## Contribution Process Overview

The standard workflow for contributing to AuctionGym follows a typical open-source model:

### Contribution Workflow Diagram

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Check Existing Issues"]
    B --> C["Open New Issue"]
    C --> D["Discuss Implementation"]
    D --> E["Fork Repository"]
    E --> F["Create Branch"]
    F --> G["Implement Changes"]
    G --> H["Run Tests"]
    H --> I["Commit Changes"]
    I --> J["Submit Pull Request"]
    J --> K["Code Review"]
    K --> L{"Approved?"}
    L -->|"Yes"| M["Merge to Main"]
    L -->|"No"| G
```

Sources: [CONTRIBUTING.md:23-40]()

## Reporting Bugs and Feature Requests

Use the GitHub issue tracker to report bugs or suggest features. Before filing an issue, check existing open or recently closed issues to avoid duplicates.

When reporting bugs, include:
- A reproducible test case or series of steps
- The version of the code being used
- Any relevant modifications made
- Environment or deployment details

| Issue Type | Required Information | Best Practices |
|------------|---------------------|----------------|
| Bug Report | Steps to reproduce, code version | Check existing issues first |
| Feature Request | Use case, expected behavior | Discuss implementation details beforehand |

Sources: [CONTRIBUTING.md:10-20]()

## Contributing Code Changes

### Pull Request Process Diagram

```mermaid
graph LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Merge to Main"]
```

Sources: [CONTRIBUTING.md:23-40]()

Before creating a pull request:
1. Work against the latest source on the `main` branch
2. Check existing pull requests to avoid duplication
3. For significant changes, open an issue to discuss implementation

Pull request submission steps:
1. Fork the repository
2. Modify the source, focusing on specific changes
3. Ensure local tests pass
4. Use clear commit messages
5. Submit the pull request
6. Address CI failures and review feedback

Sources: [CONTRIBUTING.md:23-40]()

## Component Development Guide

When developing new components for AuctionGym, follow this workflow:

### Component Development Workflow Diagram

```mermaid
graph TD
    A["Local Development"] --> B["Configure Simulation"]
    B --> C["Develop New Component"]
    C -->|"New Bidder"| D["Implement in src/bidders/"]
    C -->|"New Allocator"| E["Implement in src/allocators/"]
    C -->|"New Auction Type"| F["Implement in src/auctions/"]
    C -->|"New Metric"| G["Implement in src/metrics/"]
    D & E & F & G --> H["Update Tests"]
    H --> I["Run Simulations"]
    I --> J["Create Pull Request"]
```

Sources: Based on repository structure

## Contribution Areas and Codebase Components

This diagram illustrates how different types of contributions relate to AuctionGym's codebase structure:

### Contribution-to-Code Mapping Diagram

```mermaid
flowchart TD
    subgraph "ContributionTypes"
        A["Bug Fixes"]
        B["Feature Additions"]
        C["Documentation"]
        D["Performance Improvements"]
        E["Test Coverage"]
    end
    
    subgraph "AuctionGymComponents"
        F["Agent System (src/agents/)"]
        G["Bidding Strategies (src/bidders/)"]
        H["Allocation Methods (src/allocators/)"]
        I["Auction Mechanisms (src/auctions/)"]
        J["Metrics & Evaluation (src/metrics/)"]
        K["Configuration System (src/config/)"]
    end
    
    A --> F & G & H & I & J & K
    B --> F & G & H & I & J & K
    C --> F & G & H & I & J & K
    D --> F & G & H & I & J & K
    E --> F & G & H & I & J & K
```

Sources: Based on repository structure analysis

## Finding Ways to Contribute

Looking at existing GitHub issues is a good way to find contribution opportunities. Issues labeled as "help wanted" are particularly suitable for new contributors.

Sources: [CONTRIBUTING.md:43-45]()

## Code of Conduct

The AuctionGym project has adopted the Amazon Open Source Code of Conduct. All contributors are expected to adhere to this code when participating in the project.

Sources: [CODE_OF_CONDUCT.md:1-4](), [CONTRIBUTING.md:47-50]()

## Security Issues

If you discover a potential security issue, report it via the AWS vulnerability reporting page rather than creating a public GitHub issue.

Sources: [CONTRIBUTING.md:53-54]()

## Licensing

All contributions to AuctionGym must be licensed under the project's license. You will be asked to confirm the licensing of your contribution during the pull request process.

Sources: [CONTRIBUTING.md:57-59]()

---

# Page: License and Legal Information

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)

</details>



This document provides essential information about the license, copyright, and legal considerations for the AuctionGym framework. It outlines the permissions, limitations, and requirements for using, modifying, and distributing the AuctionGym codebase. For information about contributing to the project, please refer to the [Contributing Guidelines](#5.1).

## License Overview

AuctionGym is released under the Apache License 2.0 (Apache-2.0), which is a permissive open-source license that allows for broad use, modification, and distribution of the software.

### License Structure and Rights

The diagram below illustrates the key components of the Apache 2.0 license as it applies to AuctionGym:

```mermaid
flowchart TD
    subgraph "AuctionGym Software"
        code["Source Code"]
        docs["Documentation"]
        configs["Configuration Files"]
    end

    subgraph "Apache 2.0 License Grants"
        copyright["Copyright License"]
        patent["Patent License"]
        redistribution["Redistribution Rights"]
    end

    subgraph "User Requirements"
        attribution["Attribution Requirements"]
        notices["Preserve Notices"]
        changes["State Changes"]
        license_include["Include License"]
    end

    AuctionGym["AuctionGym Project"] --> code
    AuctionGym --> docs
    AuctionGym --> configs
    
    code & docs & configs --> copyright
    code & docs & configs --> patent
    code & docs & configs --> redistribution
    
    copyright & patent & redistribution --> attribution
    copyright & patent & redistribution --> notices
    copyright & patent & redistribution --> changes
    copyright & patent & redistribution --> license_include
```

Sources: [LICENSE:1-176]()

## Key License Terms

The Apache License 2.0 provides the following key permissions and requirements:

| Permission | Description |
|------------|-------------|
| Commercial Use | You may use the software for commercial purposes |
| Modification | You may modify the software and create derivative works |
| Distribution | You may distribute original or modified versions |
| Patent Use | Contributors grant patent rights to users |
| Private Use | You may use the software privately without distribution |

| Requirement | Description |
|-------------|-------------|
| License and Copyright Notice | Include the original license and copyright notice |
| State Changes | Document any changes you make to the software |
| Trademark Use | Does not grant trademark rights |
| No Warranty | Software is provided "as is" without warranties |
| No Liability | Contributors cannot be held liable for damages |

Sources: [LICENSE:67-88](), [LICENSE:90-129](), [LICENSE:144-164]()

## Copyright Information

The copyright for AuctionGym is owned by Amazon.com, Inc. or its affiliates, as stated in the NOTICE file:

```
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
```

This copyright notice should be preserved in all copies or substantial portions of the software.

Sources: [NOTICE:1-2]()

## License Compliance Workflow

The following diagram outlines the steps to ensure compliance with AuctionGym's license when using or modifying the codebase:

```mermaid
graph TD
    A["Obtain AuctionGym Code"] --> B["Review License Terms"]
    B --> C["Use AuctionGym"]
    
    C --> D["Using As Is"]
    C --> E["Creating Modifications"]
    C --> F["Redistributing"]
    
    D --> D1["Retain All Copyright 
              and License Notices"]
    
    E --> E1["Document Changes"]
    E --> E2["Retain Original Notices"]
    E --> E3["Mark Modified Files"]
    
    F --> F1["Include License Copy"]
    F --> F2["Include NOTICE File Contents"]
    F --> F3["Identify Your Modifications"]
    F --> F4["Not Use Amazon Trademarks"]
```

Sources: [LICENSE:90-130]()

## Relationship to Code Structure

The license applies to all components of the AuctionGym codebase:

```mermaid
classDiagram
    class "Apache License 2.0" {
        +Covers all code components
        +Defines usage terms
        +Specifies attribution requirements
    }
    
    class "AuctionGym Components" {
        +Simulation Engine
        +Agent Components
        +Bidders
        +Allocators
        +Auction Types
        +Configuration System
    }
    
    "Apache License 2.0" --> "AuctionGym Components" : governs
    
    class "User Actions" {
        +Using
        +Modifying
        +Distributing
        +Contributing
    }
    
    "Apache License 2.0" --> "User Actions" : regulates
```

Sources: [LICENSE:1-176]()

## Patent Grant

The Apache License 2.0 includes a patent grant from contributors to users. This provides assurance that contributors cannot sue users for patent infringement related to the contributed code. However, if you file a patent lawsuit against a contributor alleging that AuctionGym infringes your patents, your rights under the license will terminate.

Sources: [LICENSE:74-88]()

## Disclaimer of Warranty and Limitation of Liability

AuctionGym is provided "as is" without warranty of any kind. The license contains explicit disclaimers regarding:

1. No warranty of title, non-infringement, merchantability, or fitness for a particular purpose
2. Limitation of liability for damages (direct, indirect, special, incidental, or consequential)
3. Users assume all risks associated with using the software

These provisions are standard in open-source licenses and protect the contributors from potential legal claims.

Sources: [LICENSE:144-164]()

## Contributions and Licensing

When you submit contributions to AuctionGym, those contributions are automatically licensed under the same Apache License 2.0 terms, unless you explicitly state otherwise. This ensures that the entire codebase remains under consistent licensing terms.

If you're planning to contribute to AuctionGym, please review the [Contributing Guidelines](#5.1) for more information about the contribution process.

Sources: [LICENSE:131-137]()

## Third-Party Dependencies

When using AuctionGym, be aware that it may have dependencies on third-party libraries that might be licensed under different terms. Users are responsible for ensuring compliance with all applicable license terms, including those of any dependencies.

## Contact Information

For questions regarding the license or legal aspects of AuctionGym, please refer to the GitHub repository's issue tracker or contact information provided in the project documentation.