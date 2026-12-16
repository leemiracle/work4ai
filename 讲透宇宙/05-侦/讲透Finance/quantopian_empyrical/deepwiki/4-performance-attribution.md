<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/empyrical · page 4 Performance Attribution · fetched 2026-11-12 -->

# Performance Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/perf_attrib.py](empyrical/perf_attrib.py)
- [empyrical/tests/test_perf_attrib.py](empyrical/tests/test_perf_attrib.py)

</details>



## Purpose and Scope

The Performance Attribution module provides tools for attributing portfolio returns to various risk factors. It enables investors and analysts to understand how much of their portfolio's performance is explained by exposure to different factors (such as market, size, value, momentum, etc.) versus security-specific returns. This page documents the performance attribution system within the empyrical library, its core functions, data requirements, and usage patterns.

For information about basic performance metrics like Sharpe ratio or maximum drawdown, see [Core Statistical Functions](#2).

Sources: [empyrical/perf_attrib.py:9-84]()

## System Overview

The performance attribution system analyzes how much of a portfolio's returns can be attributed to:

1. **Common factor returns** - Returns explained by exposure to specified risk factors
2. **Specific returns** - Returns not explained by the factor model (also called idiosyncratic or alpha returns)

Common returns are further broken down into:
- **Tilt returns** - Returns from average exposure to factors over time
- **Timing returns** - Returns from varying factor exposures over time

### Performance Attribution Architecture

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Portfolio Returns"] 
        B["Portfolio Positions"]
        C["Factor Returns"]
        D["Factor Loadings"]
    end
    
    subgraph "Processing" 
        E["compute_exposures()"]
        F["perf_attrib()"]
    end
    
    subgraph "Outputs"
        G["Risk Exposures"]
        H["Performance Breakdown"]
    end
    
    B --> E
    D --> E
    E --> G
    
    A --> F
    B --> F
    C --> F
    D --> F
    G --> H
    F --> H
```

Sources: [empyrical/perf_attrib.py:5-117]()

### Returns Decomposition

```mermaid
flowchart TD
    A["Total Returns"] --> B["Common Returns"]
    A --> C["Specific Returns"]
    B --> D["Factor 1 Returns"]
    B --> E["Factor 2 Returns"]
    B --> F["Factor n Returns"]
    B --> G["Tilt Returns"]
    B --> H["Timing Returns"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [empyrical/perf_attrib.py:100-107](), [empyrical/perf_attrib.py:108-114]()

## Core Functions

The Performance Attribution module consists of two main functions:

### 1. perf_attrib()

The `perf_attrib()` function is the primary entry point that attributes portfolio performance to risk factors.

**Function Signature:**
```python
perf_attrib(returns, positions, factor_returns, factor_loadings)
```

**Parameters:**
- `returns`: Daily portfolio returns (pd.Series)
- `positions`: Daily holdings as percentages (pd.Series with MultiIndex)
- `factor_returns`: Daily returns for each factor (pd.DataFrame)
- `factor_loadings`: Factor loadings for each security (pd.DataFrame with MultiIndex)

**Returns:**
- A tuple containing:
  - Risk exposures (pd.DataFrame)
  - Performance attribution (pd.DataFrame)

Sources: [empyrical/perf_attrib.py:5-117]()

### 2. compute_exposures()

The `compute_exposures()` function calculates daily risk factor exposures for the portfolio.

**Function Signature:**
```python
compute_exposures(positions, factor_loadings)
```

**Parameters:**
- `positions`: Daily holdings as percentages (pd.Series with MultiIndex)
- `factor_loadings`: Factor loadings for each security (pd.DataFrame with MultiIndex)

**Returns:**
- Risk exposures (pd.DataFrame)

Sources: [empyrical/perf_attrib.py:120-161]()

## Data Requirements

### Input Data Formats

1. **Portfolio Returns**

Daily returns series for the portfolio:

| Date       | Return    |
|------------|-----------|
| 2017-01-01 | -0.017098 |
| 2017-01-02 |  0.002683 |
| 2017-01-03 | -0.008669 |

2. **Portfolio Positions**

Holdings as percentages with a MultiIndex of date and ticker:

| Date       | Ticker | Position  |
|------------|--------|-----------|
| 2017-01-01 | AAPL   |  0.417582 |
| 2017-01-01 | TLT    |  0.010989 |
| 2017-01-01 | XOM    |  0.571429 |
| 2017-01-02 | AAPL   |  0.202381 |
| 2017-01-02 | TLT    |  0.535714 |
| 2017-01-02 | XOM    |  0.261905 |

3. **Factor Returns**

Daily returns for each risk factor:

| Date       | momentum | reversal |
|------------|----------|----------|
| 2017-01-01 |  0.002779| -0.005453|
| 2017-01-02 |  0.001096|  0.010290|

4. **Factor Loadings**

Exposures of each security to each factor with a MultiIndex of date and ticker:

| Date       | Ticker | momentum  | reversal  |
|------------|--------|-----------|-----------|
| 2017-01-01 | AAPL   | -1.592914 |  0.852830 |
| 2017-01-01 | TLT    |  0.184864 |  0.895534 |
| 2017-01-01 | XOM    |  0.993160 |  1.149353 |
| 2017-01-02 | AAPL   | -0.140009 | -0.524952 |
| 2017-01-02 | TLT    | -1.066978 |  0.185435 |
| 2017-01-02 | XOM    | -1.798401 |  0.761549 |

Sources: [empyrical/perf_attrib.py:20-58]()

### Output Data

1. **Risk Exposures**

Daily portfolio exposure to each factor:

| Date       | momentum  | reversal  |
|------------|-----------|-----------|
| 2017-01-01 | -0.238655 |  0.077123 |
| 2017-01-02 |  0.821872 |  1.520515 |

2. **Performance Attribution**

Breakdown of returns by factor and component:

| Date       | momentum | reversal | common_returns | specific_returns | tilt_returns | timing_returns | total_returns |
|------------|----------|----------|----------------|------------------|--------------|----------------|---------------|
| 2017-01-01 |  0.249087|  0.935925|        1.185012|          1.185012|      0.050000|        0.000000|       0.100000|
| 2017-01-02 | -0.003194| -0.400786|       -0.403980|         -0.403980|      0.050000|        0.000000|       0.100000|

Sources: [empyrical/perf_attrib.py:64-79](), [empyrical/tests/test_perf_attrib.py:43-55]()

## Calculation Methodology

The performance attribution process follows these steps:

```mermaid
flowchart TD
    A["1. Compute Portfolio Factor Exposures"] --> B["2. Calculate Attribution by Factor"]
    B --> C["3. Calculate Common Returns"]
    C --> D["4. Calculate Tilt Exposure"]
    D --> E["5. Calculate Tilt Returns"]
    E --> F["6. Calculate Timing Returns"]
    C --> G["7. Calculate Specific Returns"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

1. **Compute Portfolio Factor Exposures**:
   - Calculate daily exposures to each factor by multiplying positions by factor loadings
   - Aggregate by date to get portfolio-level exposures

2. **Calculate Attribution by Factor**:
   - Multiply factor exposures by factor returns to get return contribution of each factor

3. **Calculate Common Returns**:
   - Sum all factor contributions to get returns explained by the factor model

4. **Calculate Tilt Exposure**:
   - Calculate average factor exposures over time

5. **Calculate Tilt Returns**:
   - Multiply average exposures by factor returns to get returns from static factor exposures

6. **Calculate Timing Returns**:
   - Subtract tilt returns from common returns to isolate returns from changing exposures

7. **Calculate Specific Returns**:
   - Subtract common returns from total returns to get unexplained (specific) returns

Sources: [empyrical/perf_attrib.py:97-106]()

## Usage Examples

### Basic Usage

```python
# Import the function
from empyrical.perf_attrib import perf_attrib

# Calculate performance attribution
risk_exposures, perf_attribution = perf_attrib(
    returns=portfolio_returns,
    positions=portfolio_positions,
    factor_returns=risk_factor_returns,
    factor_loadings=security_factor_loadings
)

# Analyze the results
print("Risk exposures:\n", risk_exposures.head())
print("\nPerformance attribution:\n", perf_attribution.head())

# Calculate what percentage of returns are explained by the factor model
explained_ratio = perf_attribution['common_returns'].sum() / perf_attribution['total_returns'].sum()
print(f"Percentage of returns explained by factors: {explained_ratio:.2%}")
```

Sources: [empyrical/tests/test_perf_attrib.py:64-67](), [empyrical/tests/test_perf_attrib.py:179-184]()

## Integration with Empyrical

The Performance Attribution module fits into the larger Empyrical library as follows:

```mermaid
graph TD
    subgraph "Empyrical Library"
        A["Basic Returns Processing<br>stats.py"] --> B["Risk Metrics<br>stats.py"]
        B --> C["Performance Ratios<br>stats.py"]
        A --> D["Performance Attribution<br>perf_attrib.py"]
        E["Time Period Handling<br>periods.py"] --> A
        E --> D
        F["Utilities<br>utils.py"] --> A
        F --> D
    end
    
    style D fill:white,stroke:black,stroke-width:2px
```

Performance attribution provides a more advanced analysis than the basic statistical functions, allowing for deeper understanding of portfolio performance drivers.

Sources: [empyrical/perf_attrib.py:1-161]()

## Practical Considerations

When using the performance attribution system, keep in mind:

1. **Factor Selection**: The quality of attribution depends on selecting relevant factors that explain the investment strategy.

2. **Data Alignment**: All inputs must have aligned dates. The function handles this by filtering to the date range of the returns series.

3. **Interpretation**:
   - High specific returns may indicate stock selection skill or missing factors in the model
   - High timing returns suggest successful factor timing
   - Negative specific returns with positive common returns may indicate poor stock selection within factors

4. **Limitations**:
   - The system assumes a linear factor model
   - Factor correlations are not explicitly addressed
   - Results are only as good as the factor model specified

Sources: [empyrical/perf_attrib.py:83-84](), [empyrical/perf_attrib.py:86-90]()

---

