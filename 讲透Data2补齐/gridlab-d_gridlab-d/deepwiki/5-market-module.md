<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 5 Market Module · fetched 2026-11-22 -->

# Market Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/auction.cpp](market/auction.cpp)
- [market/auction.h](market/auction.h)
- [market/bid.cpp](market/bid.cpp)
- [market/bid.h](market/bid.h)
- [market/controller.cpp](market/controller.cpp)
- [market/controller.h](market/controller.h)
- [market/controller2.cpp](market/controller2.cpp)
- [market/controller2.h](market/controller2.h)
- [market/double_controller.cpp](market/double_controller.cpp)
- [market/double_controller.h](market/double_controller.h)
- [market/generator_controller.cpp](market/generator_controller.cpp)
- [market/generator_controller.h](market/generator_controller.h)
- [market/market.h](market/market.h)
- [market/passive_controller.cpp](market/passive_controller.cpp)
- [market/passive_controller.h](market/passive_controller.h)
- [market/stub_bidder.cpp](market/stub_bidder.cpp)
- [market/stub_bidder.h](market/stub_bidder.h)
- [market/stubauction.cpp](market/stubauction.cpp)
- [market/stubauction.h](market/stubauction.h)

</details>



The Market Module in GridLAB-D provides a framework for implementing transactive energy systems through market-based mechanisms. It enables the simulation of energy markets where various entities (such as generators, loads, and controllers) can participate by submitting bids to buy or sell energy. This module is essential for studying price-responsive demand, distributed energy resource integration, and market-based grid operations.

## Overview

The Market Module consists of several key components that work together to simulate market operations:

1. **Auction** - The core market clearing mechanism that collects bids, determines clearing prices, and manages market periods
2. **Controllers** - Entities that respond to price signals and submit bids to the market
3. **Bidding System** - Infrastructure for submitting and processing bids

```mermaid
graph TD
    subgraph "Market Module Components"
        A["Auction"] --> |"clears market"| B["Bid Collection"]
        B --> |"processes"| C["Bid Curves"]
        D["Controllers"] --> |"submit bids"| B
        E["Stub Auction"] --> |"simplified version of"| A
        F["Bidding System"] --> |"supports"| D
        F --> |"enables"| B
    end
```

Sources: [market/auction.h:54-178](), [market/controller.h:17-272](), [market/bid.h:12-54]()

## Auction Class

The `auction` class is the central component of the Market Module. It implements a market clearing mechanism that collects bids from buyers and sellers, constructs supply and demand curves, and determines the market clearing price and quantity.

### Key Properties

| Property | Description |
|----------|-------------|
| `unit` | Unit of quantity for the market (e.g., kW, kWh) |
| `period` | Time interval between market clearings (seconds) |
| `latency` | Delay after clearing before unit commitment (seconds) |
| `market_id` | Unique identifier for each market clearing |
| `pricecap` | Maximum price allowed in the market |
| `clearing_price` | The current market clearing price |
| `clearing_quantity` | The current market clearing quantity |
| `clearing_type` | The type of clearing (marginal seller, marginal buyer, etc.) |

Sources: [market/auction.h:85-153](), [market/auction.cpp:85-153]()

### Market Clearing Process

The auction class implements a market clearing process that occurs at regular intervals defined by the `period` property. The process involves:

1. Collecting bids from buyers and sellers
2. Constructing supply and demand curves
3. Finding the intersection of these curves to determine the clearing price and quantity
4. Communicating results to market participants

```mermaid
sequenceDiagram
    participant A as "Auction"
    participant C as "Controllers"
    participant B as "Bid Collection"
    
    A->>A: Initialize market period
    C->>B: Submit bids
    B->>A: Collect bids
    A->>A: Sort bids
    A->>A: Construct curves
    A->>A: Find clearing point
    A->>A: Update market state
    A->>C: Publish clearing results
```

Sources: [market/auction.cpp:866-1100](), [market/auction.cpp:750-800]()

### Bid Curves

The auction constructs supply and demand curves from the submitted bids. The supply curve represents sell bids sorted by increasing price, while the demand curve represents buy bids sorted by decreasing price.

```mermaid
graph LR
    subgraph "Bid Curve Construction"
        A["Collect Bids"] --> B["Sort Bids"]
        B --> C["Create Supply Curve"]
        B --> D["Create Demand Curve"]
        C --> E["Find Intersection"]
        D --> E
        E --> F["Determine Clearing Price/Quantity"]
    end
```

Sources: [market/auction.cpp:866-900](), [market/curve.cpp]()

## Controller Classes

The Market Module includes several controller classes that enable devices to participate in markets by submitting bids based on their operating conditions and constraints.

### Controller Types

| Controller Type | Description |
|-----------------|-------------|
| `controller` | Basic controller that responds to price signals |
| `passive_controller` | Controller that responds to price without bidding |
| `double_controller` | Controller for devices with both heating and cooling modes |
| `generator_controller` | Controller for generators with bidding capabilities |

Sources: [market/controller.h:17-272](), [market/passive_controller.h:17-233](), [market/double_controller.h:17-126](), [market/generator_controller.h:14-146]()

### Controller Operation

Controllers operate by:
1. Monitoring device state (e.g., temperature, power output)
2. Calculating bid prices and quantities based on device constraints
3. Submitting bids to the market
4. Adjusting device operation based on market clearing results

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> Monitor: "Read device state"
    Monitor --> CalculateBid: "Determine bid parameters"
    CalculateBid --> SubmitBid: "Send bid to market"
    SubmitBid --> WaitForClearing: "Wait for market to clear"
    WaitForClearing --> AdjustOperation: "Receive clearing results"
    AdjustOperation --> Monitor: "Update device state"
```

Sources: [market/controller.cpp:252-450](), [market/passive_controller.cpp:290-410]()

## Bidding System

The bidding system provides the infrastructure for submitting and processing bids in the market.

### Bid Structure

A bid in the Market Module consists of:

| Field | Description |
|-------|-------------|
| `from` | Object from which the bid was received |
| `bid_id` | Unique identifier for the bid |
| `quantity` | Bid quantity (negative for sell, positive for buy) |
| `price` | Bid price |
| `state` | State of the bidder (unknown, off, on) |

Sources: [market/bid.h:12-20](), [market/bid.cpp:3-14]()

### Bid Submission Process

```mermaid
flowchart TD
    A["Controller"] -->|"submit_bid_state()"| B["Bid Submission"]
    B -->|"validate bid"| C["Auction"]
    C -->|"add to bid collection"| D["Bid Storage"]
    D -->|"wait for clearing"| E["Market Clearing"]
    E -->|"determine if bid accepted"| F["Bid Results"]
    F -->|"notify controller"| A
```

Sources: [market/bid.cpp:15-65](), [market/auction.cpp:159-200]()

## Market Clearing Types

The Market Module supports several types of market clearing:

| Clearing Type | Description |
|---------------|-------------|
| `CT_SELLER` | Clearing at the marginal seller's price |
| `CT_BUYER` | Clearing at the marginal buyer's price |
| `CT_PRICE` | Clearing at a specific price point |
| `CT_EXACT` | Exact match between supply and demand |
| `CT_FAILURE` | Market failed to clear |

Sources: [market/market.h:30-37](), [market/auction.cpp:830-865]()

## Integration with Other Modules

The Market Module integrates with other GridLAB-D modules to enable comprehensive transactive energy simulations:

```mermaid
graph TD
    subgraph "Market Module"
        A["Auction"]
        C["Controllers"]
    end
    
    subgraph "Powerflow Module"
        D["Nodes/Loads"]
        E["Generators"]
    end
    
    subgraph "Residential Module"
        F["Houses"]
        G["HVAC Systems"]
        H["Water Heaters"]
    end
    
    A <-->|"price signals"| C
    C <-->|"control signals"| D
    C <-->|"control signals"| E
    C <-->|"control signals"| F
    C <-->|"control signals"| G
    C <-->|"control signals"| H
```

Sources: [market/controller.cpp:324-350](), [market/generator_controller.cpp:73-110]()

## Special Market Modes

The Market Module supports several special operating modes:

| Mode | Description |
|------|-------------|
| `MD_NONE` | Standard market operation |
| `MD_SELLERS` | Market with only sellers |
| `MD_BUYERS` | Market with only buyers |
| `MD_FIXED_BUYER` | Market with a fixed buyer quantity |
| `MD_FIXED_SELLER` | Market with a fixed seller quantity |

Sources: [market/market.h:17-23](), [market/auction.cpp:94-97]()

## Stub Auction

The `stubauction` class provides a simplified version of the auction mechanism for testing and development purposes. It implements basic market clearing functionality without the full complexity of the `auction` class.

Sources: [market/stubauction.h:17-61](), [market/stubauction.cpp:25-57]()

## Example Usage

To create a market in a GridLAB-D model, you would define an auction object and controllers that interact with it:

```
// Define an auction
object auction {
    name "day_ahead_market";
    unit "kWh";
    period 3600;  // 1-hour market
    latency 300;  // 5-minute delay
    pricecap 100.0;
}

// Define a controller
object controller {
    name "hvac_controller";
    market "day_ahead_market";
    bid_mode ON;
    control_mode RAMP;
    range_low -5;
    range_high 5;
    ramp_low -0.5;
    ramp_high 0.5;
    target "air_temperature";
    setpoint "cooling_setpoint";
    demand "cooling_demand";
    load "hvac_load";
    total "total_load";
}
```

## Market Statistics

The Market Module includes functionality for calculating and tracking market statistics, such as average prices and standard deviations over various time periods (24 hours, 72 hours, 168 hours).

Sources: [market/auction.cpp:456-530](), [market/auction.cpp:532-624]()

## Data Collection

The Market Module can record transaction and curve data to log files for analysis:

| Log Type | Description |
|----------|-------------|
| `transaction_log_file` | Records all market transactions |
| `curve_log_file` | Records supply and demand curves |

Sources: [market/auction.cpp:261-290](), [market/auction.cpp:807-864]()

## Conclusion

The Market Module provides a flexible framework for simulating transactive energy systems in GridLAB-D. By implementing auction mechanisms, controller logic, and bidding infrastructure, it enables the study of market-based approaches to grid management and optimization.

---

