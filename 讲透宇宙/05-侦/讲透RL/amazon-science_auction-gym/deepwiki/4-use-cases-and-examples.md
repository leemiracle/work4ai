<!-- source: DeepWiki mcp.deepwiki.com · repo amazon-science/auction-gym · page 4 Use Cases and Examples · fetched 2026-12-07 -->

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

