<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 2 Market Dynamics Modeling System · fetched 2026-11-12 -->

# Market Dynamics Modeling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py)
- [configs/_base_/market_dynamics_model/custom/custom/mdm.py](configs/_base_/market_dynamics_model/custom/custom/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py)
- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/labeling_util.py](trademaster/utils/labeling_util.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



The Market Dynamics Modeling System is a specialized component of TradeMaster that analyzes and labels financial time-series data to identify and categorize different market regimes or "dynamics." This system enables users to segment market data based on underlying patterns, which can then be used to train and evaluate trading strategies under specific market conditions. For broader information about the overall TradeMaster platform, see [Overview](#1).

## System Architecture

```mermaid
graph TD
    subgraph "Market Dynamics Modeling System"
        A["Raw Market Data"] --> B["Worker Class"]
        B --> C["Data Preprocessing"]
        C --> D["Segment Identification"]
        D --> E["Segment Merging"]
        E --> F["Dynamic_labeler Class"]
        F --> G["Labeled Market Data"]
        
        H["Configuration Parameters"] --> B
        
        subgraph "Labeling Methods"
            I["Slope-based"]
            J["Quantile-based"]
            K["DTW-based"]
        end
        
        F --- I
        F --- J
        F --- K
        
        G --> L["MarketDynamicsModelingAnalysis"]
        L --> M["Metrics & Visualization"]
    end
    
    subgraph "Integration Points"
        G --> N["Trading Environment"]
        M --> O["Performance Evaluation"]
        G --> P["Market Sandbox"]
    end
```

Sources: [trademaster/utils/labeling_util.py](), [trademaster/utils/market_dynamics_modeling_analysis.py](), [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py]()

## Core Components

### Worker Class

The `Worker` class is the primary engine for processing market data and identifying distinct market patterns. It handles the entire pipeline from data loading to segment identification.

Key functionalities:
- Data preprocessing and filtering
- Turning point detection
- Segment merging based on similarity metrics
- Linear regression for slope calculation
- Visualization of market dynamics

```mermaid
classDiagram
    class Worker {
        +data_dict
        +key_indicator
        +timestamp
        +tic
        +labeling_method
        +merging_metric
        +merging_threshold
        +filter_parameters_calculation()
        +preprocess()
        +fit()
        +label()
        +get_turning_points()
        +plot()
    }
```

Sources: [trademaster/utils/labeling_util.py:68-669]()

### Dynamic_labeler Class

The `Dynamic_labeler` class assigns labels to market segments identified by the `Worker` class. It supports multiple labeling strategies to categorize market dynamics.

```mermaid
classDiagram
    class Dynamic_labeler {
        +labeling_method
        +dynamic_num
        +segments
        +DTW_clustering()
        +get()
    }
```

Sources: [trademaster/utils/labeling_util.py:21-66]()

### Market Dynamics Analysis

The `MarketDynamicsModelingAnalysis` class performs statistical analysis on labeled market segments, calculating key metrics for each market dynamic type.

```mermaid
classDiagram
    class MarketDynamicsModelingAnalysis {
        +data_path
        +key_indicator
        +calculate_mdd_k()
        +calculate_mpp_k()
        +calculate_average_k()
        +save_data_by_dynamics()
        +calculate_metrics()
        +run_analysis()
    }
```

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:7-319]()

## Labeling Methods

The system supports three distinct labeling methods:

| Method | Description | Best Use Case |
|--------|-------------|---------------|
| Slope-based | Labels segments based on the slope of linear regression lines, categorizing them by rate of change | When direction and magnitude of price movement is most important |
| Quantile-based | Divides segments into quantiles based on their normalized coefficients | When relative performance across all segments matters |
| DTW-based | Uses Dynamic Time Warping to cluster similar patterns regardless of their specific timing | When the shape of price movements matters more than specific rates |

Sources: [trademaster/utils/labeling_util.py:25-46](), [trademaster/utils/labeling_util.py:178-201]()

## Configuration Parameters

The Market Dynamics Modeling System is highly configurable, with numerous parameters to customize the labeling process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_path` | Path to the raw market data | Required input |
| `method` | Method for segmentation (currently only 'slice_and_merge' is supported) | 'slice_and_merge' |
| `filter_strength` | Strength of the low-pass Butterworth filter for noise reduction | 1 |
| `key_indicator` | Column name of the main price indicator | 'adjcp' |
| `dynamic_number` | Number of distinct market dynamics to identify | 3-5 |
| `min_length_limit` | Minimum allowed length for a market segment | 12-24 ticks |
| `max_length_expectation` | Expected maximum length for a segment | 100-150 ticks |
| `labeling_method` | Method to categorize segments | 'quantile' |
| `merging_threshold` | Threshold for merging similar segments | 0.005-0.03 |
| `merging_dynamic_constraint` | Prevents merging segments from different dynamics if their labels differ by this value | 1 |

Sources: [tools/market_dynamics_labeling/run.py:24-48](), [configs/market_dynamics_modeling/market_dynamics_modeling.py](), [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py]()

## Workflow Process

The Market Dynamics Modeling workflow follows these steps:

```mermaid
sequenceDiagram
    participant U as User
    participant M as Linear_Market_Dynamics_Model
    participant W as Worker
    participant D as Dynamic_labeler
    participant A as MarketDynamicsModelingAnalysis
    
    U->>M: Configure parameters
    M->>W: Initialize
    W->>W: Preprocess data
    W->>W: Apply filters
    
    W->>W: Find turning points
    Note over W: Points where trend changes direction
    
    W->>W: Calculate segment slopes
    W->>W: Merge short segments
    
    M->>W: Fit
    W->>D: Create labeler
    M->>W: Label
    W->>D: Get dynamic labels
    D-->>W: Return labels
    W-->>M: Return labeled data
    
    M->>W: Generate visualizations
    M->>A: Analyze dynamics
    A->>A: Calculate metrics
    A->>A: Generate statistical plots
    A-->>M: Return analysis results
    
    M-->>U: Return labeled data & visualizations
```

Sources: [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:54-150](), [trademaster/utils/labeling_util.py:398-631]()

## Segment Identification and Merging

The system identifies market segments through these key steps:

1. **Turning point detection**: Identifies points where the price trend changes direction (pct_return crosses zero)
2. **Linear fitting**: Fits a linear regression line to each segment to calculate its slope
3. **Segment merging**: Merges segments that are too short or too similar based on DTW distance

The merging process uses a threshold-based approach with these criteria:
- Segments shorter than `min_length_limit` must be merged
- Segments with DTW distance less than `merging_threshold` may be merged if it improves overall segmentation
- Segments with dynamic label difference greater than `merging_dynamic_constraint` will not be merged

Sources: [trademaster/utils/labeling_util.py:340-401](), [trademaster/utils/labeling_util.py:398-631]()

## Market Dynamics Analysis

After labeling, the system calculates metrics for each market dynamic:

1. **Average slope**: Mean rate of price change within segments
2. **Maximum uptrend characteristics**: 
   - Maximum percentage profit
   - Length of maximum uptrend
   - Percentage of segment in uptrend
3. **Maximum downtrend characteristics**:
   - Maximum drawdown
   - Length of maximum drawdown
   - Percentage of segment in downtrend
4. **Length distribution**: Statistical distribution of segment lengths by dynamic type

The system visualizes these metrics to provide insights into the characteristics of each market dynamic.

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:19-296]()

## Integration with Trading Environment

Labeled market dynamics can be used to:

1. **Train specialized agents**: Develop agents optimized for specific market conditions
2. **Evaluate performance across dynamics**: Test how strategies perform in different market regimes
3. **Create targeted trading strategies**: Design strategies that adapt to detected market dynamics

The labeled data includes a `label` column that identifies the market dynamic at each timestamp, allowing for dynamic-specific analysis and strategy development.

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:1-54](), [deploy/backend_service.py:63-189]()

## Visualization Examples

The system generates several types of visualizations:

1. **Labeled time series**: Shows original price data with colored segments indicating different market dynamics
2. **Dynamic metrics boxplots**: Displays statistical distributions of key metrics for each dynamic
3. **Radar plots**: Compares strategy performance across different dynamics

These visualizations help users understand the characteristics of identified market dynamics and evaluate how trading strategies perform under different market conditions.

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:215-277](), [trademaster/utils/utils.py:352-419]()

## Usage Example

To use the Market Dynamics Modeling system:

1. Configure parameters in a configuration file or through command-line arguments
2. Run the `run.py` script in the `tools/market_dynamics_labeling` directory
3. Review the generated visualizations and metrics
4. Use the labeled data for training or evaluating trading strategies

```
python tools/market_dynamics_labeling/run.py --data_path data/your_data.csv --dynamic_number 5 --labeling_method quantile
```

For evaluation on specific market dynamics:

```
python tools/algorithmic_trading/train.py --task_name dynamics_test --test_dynamic 0
```

Sources: [tools/market_dynamics_labeling/run.py:63-113](), [docs/source/tool/EvaluationSandbox_MDM.md:12-24]()

## Performance Evaluation

The system includes tools to evaluate trading strategy performance across different market dynamics:

1. **Dynamic-specific testing**: Test strategies on data with specific dynamic labels
2. **Radar plot visualization**: Compare strategy performance across metrics like Sharpe ratio, max drawdown, and volatility
3. **Baseline comparison**: Compare against baseline strategies (Do Nothing, Blind Buy, Buy and Hold)

This allows users to understand how their strategies perform in specific market conditions and identify areas for improvement.

Sources: [trademaster/utils/utils.py:222-351](), [docs/source/tool/EvaluationSandbox_MDM.md:30-40]()

---

