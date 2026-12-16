<!-- source: DeepWiki mcp.deepwiki.com · repo stefan-jansen/machine-learning-for-trading · page 4 Feature Engineering for Trading · fetched 2026-11-19 -->

# Feature Engineering for Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04_alpha_factor_research/01_feature_engineering.ipynb](04_alpha_factor_research/01_feature_engineering.ipynb)
- [04_alpha_factor_research/02_how_to_use_talib.ipynb](04_alpha_factor_research/02_how_to_use_talib.ipynb)
- [04_alpha_factor_research/03_kalman_filter_and_wavelets.ipynb](04_alpha_factor_research/03_kalman_filter_and_wavelets.ipynb)
- [04_alpha_factor_research/04_single_factor_zipline.ipynb](04_alpha_factor_research/04_single_factor_zipline.ipynb)
- [04_alpha_factor_research/06_performance_eval_alphalens.ipynb](04_alpha_factor_research/06_performance_eval_alphalens.ipynb)
- [06_machine_learning_process/01_machine_learning_workflow.ipynb](06_machine_learning_process/01_machine_learning_workflow.ipynb)
- [06_machine_learning_process/02_mutual_information.ipynb](06_machine_learning_process/02_mutual_information.ipynb)
- [06_machine_learning_process/03_bias_variance.ipynb](06_machine_learning_process/03_bias_variance.ipynb)
- [07_linear_models/02_fama_macbeth.ipynb](07_linear_models/02_fama_macbeth.ipynb)

</details>



Feature engineering is a critical process in quantitative trading where raw financial data is transformed into predictive signals (features or factors) that can be used by machine learning models to forecast market movements or identify trading opportunities. This page covers techniques, workflows, and best practices for creating, evaluating, and selecting effective features for trading models.

For information about applying machine learning models to these features, see [Machine Learning Models](#5). For details about backtesting and performance evaluation of the resulting strategies, see [Strategy Backtesting](#6).

## Feature Engineering Workflow

Feature engineering for trading follows a systematic process that starts with raw data and ends with model-ready features:

```mermaid
flowchart LR
    RawData["Raw Market Data"] --> Preprocessing["Data Preprocessing"]
    Preprocessing --> FeatureCreation["Feature Creation"]
    FeatureCreation --> FeatureEvaluation["Feature Evaluation"]
    FeatureEvaluation --> FeatureSelection["Feature Selection"]
    FeatureSelection --> ModelInput["Model-Ready Features"]
    
    subgraph "Feature Creation Methods"
        Technical["Technical Indicators"]
        Fundamental["Fundamental Data"]
        TimeSeries["Time Series Transformations"]
        MarketSentiment["Market Sentiment"]
        CrossSectional["Cross-Sectional Metrics"]
    end
    
    FeatureCreation --> Feature Creation Methods
```

Sources: [04_alpha_factor_research/01_feature_engineering.ipynb:1-24](), [06_machine_learning_process/01_machine_learning_workflow.ipynb:67-91]()

## Types of Alpha Factors

Alpha factors are engineered features designed to predict future returns. They typically fall into several categories:

```mermaid
flowchart TD
    AlphaFactors["Alpha Factors"] --> Value["Value Factors"]
    AlphaFactors --> Momentum["Momentum Factors"]
    AlphaFactors --> Quality["Quality Factors"]
    AlphaFactors --> Volatility["Volatility Factors"]
    AlphaFactors --> Sentiment["Sentiment Factors"]
    
    Value --> PriceToBook["Price-to-Book Ratio"]
    Value --> PriceToEarnings["Price-to-Earnings Ratio"]
    
    Momentum --> PriceReversals["Short-term Price Reversals"]
    Momentum --> PriceTrends["Medium-term Price Trends"]
    
    Quality --> Profitability["Profitability Metrics"]
    Quality --> CashFlow["Cash Flow Stability"]
    
    Volatility --> HistoricalVol["Historical Volatility"]
    Volatility --> ImpliedVol["Option-implied Volatility"]
    
    Sentiment --> TextAnalysis["News Text Analysis"]
    Sentiment --> AlternativeData["Alternative Data Signals"]
```

Sources: [04_alpha_factor_research/01_feature_engineering.ipynb:92-120](), [07_linear_models/02_fama_macbeth.ipynb:113-136]()

## Creating Features from Financial Data

### Time Series Transformations

Time series transformations convert raw price data into more informative features:

| Transformation | Description | Implementation |
|----------------|-------------|----------------|
| Returns | Percentage change in price | `df.pct_change()` |
| Log Returns | Natural logarithm of returns | `np.log(df / df.shift(1))` |
| Rolling Statistics | Moving averages, standard deviations | `df.rolling(window).mean()` |
| Momentum | Returns over specific lookback periods | `df.pct_change(periods=n)` |
| Mean Reversion | Z-score of current price vs. moving average | Custom calculation |
| Volatility | Rolling standard deviation of returns | `df.rolling(window).std()` |

Sources: [04_alpha_factor_research/01_feature_engineering.ipynb:358-408]()

### Cross-Sectional Features

Cross-sectional features evaluate assets relative to their peers:

1. **Ranking**: Rank assets based on a specific metric (e.g., returns)
2. **Normalization**: Convert features to z-scores relative to peer group
3. **Percentile Scoring**: Assign percentile scores within universe
4. **Industry-Relative Metrics**: Normalize metrics within industry groupings

Example code for creating cross-sectional momentum features:

```python
# Create monthly return series
monthly_prices = prices.resample('M').last()

# Compute momentum factors with different lookback periods
lags = [1, 2, 3, 6, 9, 12]
for lag in lags:
    data[f'return_{lag}m'] = (monthly_prices
                           .pct_change(lag)
                           .stack()
                           .pipe(lambda x: x.clip(lower=x.quantile(outlier_cutoff),
                                                  upper=x.quantile(1-outlier_cutoff)))
                           .pipe(lambda x: x / lag))
```

Sources: [04_alpha_factor_research/01_feature_engineering.ipynb:410-454]()

### Advanced Feature Engineering Techniques

#### Kalman Filters

Kalman filters are used to estimate the hidden state of a dynamic system, useful for tracking time-varying relationships between assets or factors:

```python
kf = KalmanFilter(transition_matrices=[1],
                  observation_matrices=[1],
                  initial_state_mean=0,
                  initial_state_covariance=1,
                  observation_covariance=1,
                  transition_covariance=.01)
state_means, _ = kf.filter(price_series)
```

The Kalman filter provides adaptive estimates that respond more quickly to recent data while maintaining robustness to noise.

Sources: [04_alpha_factor_research/03_kalman_filter_and_wavelets.ipynb:134-181]()

#### Wavelets

Wavelets decompose time series into different frequency components, allowing analysis of signals across multiple timescales:

1. **Decomposition**: Break time series into approximation and detail coefficients
2. **Denoising**: Remove noise while preserving signal structure
3. **Feature Extraction**: Extract coefficients at different scales as features

Sources: [04_alpha_factor_research/03_kalman_filter_and_wavelets.ipynb:186-200]()

## Feature Evaluation and Selection

### Evaluating Features with Mutual Information

Mutual information measures the dependence between features and target variables without assuming linear relationships:

```mermaid
flowchart LR
    Features["Features"] --> MI["Mutual Information\nCalculation"]
    Target["Target Variable\n(Future Returns)"] --> MI
    MI --> FeatureRanking["Feature Ranking"]
    FeatureRanking --> Selection["Feature Selection"]
    
    subgraph "MI Calculation Steps"
        Discretize["Discretize Continuous Features"]
        JointProbability["Calculate Joint Probability Distribution"]
        MIFormula["Apply MI Formula: I(X;Y) = Σ P(x,y) log(P(x,y)/P(x)P(y))"]
    end
    
    MI --> MI Calculation Steps
```

Features with higher mutual information scores have stronger predictive power. The code example below shows how to calculate mutual information for financial features:

```python
from sklearn.feature_selection import mutual_info_classif

mi_reg = pd.Series(mutual_info_classif(X=features, 
                        y=(targets[label]> 0).astype(int),
                        discrete_features=discrete_features,
                        random_state=42),
                   index=features.columns).sort_values(ascending=False)
```

Sources: [06_machine_learning_process/02_mutual_information.ipynb:237-286]()

### Evaluating Alpha Factors with Alphalens

Alphalens provides specialized tools for evaluating alpha factors in trading contexts:

```mermaid
flowchart TD
    AlphaFactor["Alpha Factor"] --> CleanData["get_clean_factor_and_forward_returns()"]
    Prices["Asset Prices"] --> CleanData
    CleanData --> FactorReturns["Factor Returns Analysis"]
    CleanData --> ICAnalysis["Information Coefficient Analysis"]
    CleanData --> Turnover["Turnover Analysis"]
    CleanData --> GroupAnalysis["Group/Sector Analysis"]
    
    FactorReturns --> Quantiles["Quantile Returns"]
    FactorReturns --> LongShort["Long-Short Returns"]
    
    ICAnalysis --> DailyIC["Daily IC"]
    ICAnalysis --> CumulativeIC["Cumulative IC"]
    
    subgraph "Output Visualizations"
        ReturnPlots["Return Plots"]
        ICPlots["IC Plots"]
        TurnoverPlots["Turnover Plots"]
        SectorPlots["Sector Neutrality Plots"]
        Tearsheets["Factor Tearsheets"]
    end
    
    FactorReturns --> Output Visualizations
    ICAnalysis --> Output Visualizations
    Turnover --> Output Visualizations
    GroupAnalysis --> Output Visualizations
```

The process involves:
1. Creating clean factor data with forward returns
2. Analyzing returns by factor quantile
3. Measuring information coefficient (correlation with future returns)
4. Assessing factor turnover

Example implementation:

```python
# Prepare data for alphalens
alphalens_data = get_clean_factor_and_forward_returns(
    factor=factor_data,
    prices=prices,
    periods=HOLDING_PERIODS,
    quantiles=QUANTILES
)

# Create factor tearsheet
create_full_tear_sheet(alphalens_data)
```

Sources: [04_alpha_factor_research/06_performance_eval_alphalens.ipynb:101-143](), [04_alpha_factor_research/06_performance_eval_alphalens.ipynb:307-342]()

## Implementing Alpha Factors with Zipline

Zipline provides a framework for implementing and testing alpha factors. Below is the implementation of a mean reversion factor:

```python
class MeanReversion(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 252
    
    def compute(self, today, assets, out, prices):
        # Get monthly returns
        monthly_returns = pd.DataFrame(prices).pct_change(20).dropna().values
        
        # Calculate z-score of latest return vs. hist distribution
        means = np.mean(monthly_returns[:-1], axis=0)
        stds = np.std(monthly_returns[:-1], axis=0)
        out[:] = (monthly_returns[-1] - means) / stds
        
def compute_factors():
    """Create mean reversion factor pipeline."""
    mean_reversion = MeanReversion()
    
    # Rank assets by their mean reversion score
    mean_reversion_rank = mean_reversion.rank()
    
    # Filter universe to liquid stocks
    universe = AverageDollarVolume(window_length=20).top(500)
    
    # Define longs and shorts based on factor ranking
    longs = mean_reversion_rank.top(50, mask=universe)
    shorts = mean_reversion_rank.bottom(50, mask=universe)
    
    return Pipeline(
        columns={
            'mean_reversion': mean_reversion,
            'longs': longs,
            'shorts': shorts,
            'ranking': mean_reversion_rank
        },
        screen=universe
    )
```

This factor computes the z-score of the most recent monthly return relative to the historical returns, identifying potential mean reversion opportunities.

Sources: [04_alpha_factor_research/04_single_factor_zipline.ipynb:90-107]()

## Best Practices for Feature Engineering in Trading

1. **Handle outliers carefully**: Use robust scaling or winsorization (clipping at percentiles)
2. **Normalize features appropriately**: Use z-scoring or percentile ranks to standardize features
3. **Consider point-in-time data**: Avoid look-ahead bias by using only information available at prediction time
4. **Test for stationarity**: Ensure features maintain stable statistical properties over time
5. **Account for multicollinearity**: Identify and address correlated features
6. **Incorporate domain knowledge**: Financial theory should guide feature creation
7. **Use feature importance**: Regularly evaluate which features contribute most to your models

Sources: [06_machine_learning_process/01_machine_learning_workflow.ipynb:171-235](), [04_alpha_factor_research/01_feature_engineering.ipynb:410-454]()

## Putting It All Together

The complete feature engineering pipeline for trading systems can be visualized as:

```mermaid
graph TB
    subgraph "Data Sources"
        MarketData["Market Data\n(OHLCV)"]
        FundamentalData["Fundamental Data\n(Financial Statements)"]
        AlternativeData["Alternative Data\n(News, Sentiment)"]
    end
    
    subgraph "Preprocessing Steps"
        Cleaning["Data Cleaning"]
        Alignment["Time Alignment"]
        Normalization["Normalization"]
        OutlierTreatment["Outlier Treatment"]
    end
    
    subgraph "Feature Engineering Techniques"
        TechnicalInd["Technical Indicators"]
        FundamentalRatios["Fundamental Ratios"]
        CrossSectional["Cross-Sectional Stats"]
        TimeSeriesTrans["Time Series\nTransformations"]
        AdvancedTech["Advanced Techniques\n(Kalman, Wavelets)"]
    end
    
    subgraph "Evaluation Methods"
        MutualInfo["Mutual Information"]
        Alphalens["Alphalens Analysis"]
        BacktestResults["Backtest Results"]
    end
    
    subgraph "Feature Selection"
        ImportanceRanking["Importance Ranking"]
        ForwardSelection["Forward Selection"]
        L1Regularization["L1 Regularization"]
    end
    
    MarketData --> Cleaning
    FundamentalData --> Cleaning
    AlternativeData --> Cleaning
    
    Cleaning --> Alignment
    Alignment --> Normalization
    Normalization --> OutlierTreatment
    
    OutlierTreatment --> TechnicalInd
    OutlierTreatment --> FundamentalRatios
    OutlierTreatment --> CrossSectional
    OutlierTreatment --> TimeSeriesTrans
    OutlierTreatment --> AdvancedTech
    
    TechnicalInd --> MutualInfo
    FundamentalRatios --> MutualInfo
    CrossSectional --> MutualInfo
    TimeSeriesTrans --> MutualInfo
    AdvancedTech --> MutualInfo
    
    TechnicalInd --> Alphalens
    FundamentalRatios --> Alphalens
    CrossSectional --> Alphalens
    TimeSeriesTrans --> Alphalens
    AdvancedTech --> Alphalens
    
    MutualInfo --> ImportanceRanking
    Alphalens --> ImportanceRanking
    BacktestResults --> ImportanceRanking
    
    ImportanceRanking --> ForwardSelection
    ImportanceRanking --> L1Regularization
    
    ForwardSelection --> ModelReady["Model-Ready Features"]
    L1Regularization --> ModelReady
```

Sources: [04_alpha_factor_research/01_feature_engineering.ipynb:14-24](), [06_machine_learning_process/01_machine_learning_workflow.ipynb:85-91]()

## Conclusion

Feature engineering is the foundation of successful quantitative trading strategies. By transforming raw market data into predictive features, traders can identify and exploit market inefficiencies. The process requires a combination of financial domain knowledge, statistical techniques, and careful evaluation to ensure that the engineered features truly add value to trading models.

---

