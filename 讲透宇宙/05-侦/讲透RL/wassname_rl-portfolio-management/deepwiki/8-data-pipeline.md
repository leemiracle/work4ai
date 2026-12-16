<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 8 Data Pipeline · fetched 2026-12-07 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/0. load poliniex data 30m multindex.ipynb](data/0. load poliniex data 30m multindex.ipynb)
- [data/poloniex_30m.hf](data/poloniex_30m.hf)
- [data/poloniex_30m_vol.hf](data/poloniex_30m_vol.hf)
- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)

</details>



This document covers the cryptocurrency data pipeline used in the reinforcement learning portfolio management system, from raw Poloniex market data to processed datasets ready for training. The pipeline handles data ingestion, preprocessing, storage, and runtime serving to the RL environment.

For information about how this processed data is consumed by the RL environment, see [Core Environment System](#3). For details about the specific portfolio simulation mechanics, see [Portfolio Simulation (PortfolioSim)](#3.3).

## Overview

The data pipeline transforms raw cryptocurrency trading data from Poloniex exchange into a structured, multi-asset dataset suitable for reinforcement learning training. The pipeline supports 30-minute OHLCV (Open, High, Low, Close, Volume) data for multiple cryptocurrency pairs trading against Bitcoin.

```mermaid
graph TD
    A["Raw CSV Files\n(Poloniex Exchange Data)"] --> B["Data Preprocessing\n(0. load poliniex data 30m multindex.ipynb)"]
    B --> C["HDF5 Storage\n(poloniex_30m.hf)"]
    C --> D["DataSrc Class\n(portfolio.py:20-126)"]
    D --> E["PortfolioEnv\n(Training Episodes)"]
    
    F["Data Augmentation\n(Noise Injection)"] --> D
    G["Scaling & Normalization\n(Price Relatives)"] --> D
    H["Windowing\n(Historical Context)"] --> D
```

**Data Pipeline Flow**
Sources: [rl_portfolio_management/environments/portfolio.py:20-126](), [data/0. load poliniex data 30m multindex.ipynb:1-440]()

## Raw Data Format

The pipeline begins with raw CSV files containing Poloniex exchange data. Each file represents a single cryptocurrency pair (e.g., LTCBTC, DASHBTC, XMRBTC) and contains the following columns:

| Column | Description |
|--------|-------------|
| `date` | Unix timestamp |
| `close` | Closing price |
| `high` | Highest price in period |
| `low` | Lowest price in period |
| `open` | Opening price |
| `volume` | Trading volume in base currency |
| `quoteVolume` | Trading volume in quote currency |

The raw data is resampled to 30-minute intervals using pandas' `resample('30T').first()` method to ensure consistent temporal granularity across all assets.

Sources: [data/0. load poliniex data 30m multindex.ipynb:74-92]()

## Data Preprocessing Pipeline

```mermaid
graph LR
    A["CSV Files\n(Multiple Assets)"] --> B["Load & Parse\n(pd.read_csv)"]
    B --> C["Timestamp Conversion\n(pd.to_datetime)"]
    C --> D["30min Resampling\n(resample('30T'))"]
    D --> E["Asset Filtering\n(BTC pairs only)"]
    E --> F["Blacklist Removal\n(DOGEBTC, XRPBTC)"]
    F --> G["Multi-Index Creation\n(Pair, Price)"]
    G --> H["HDF5 Export\n(poloniex_30m.hf)"]
```

**Data Preprocessing Steps**
Sources: [data/0. load poliniex data 30m multindex.ipynb:74-252]()

### Asset Selection and Filtering

The preprocessing pipeline applies several filters to ensure data quality:

1. **Temporal Filter**: Only assets with data starting before July 1, 2014 are included to ensure sufficient historical depth
2. **Currency Filter**: Only BTC-denominated pairs are retained (assets ending with 'BTC')
3. **Quality Filter**: Assets with known data quality issues are blacklisted

The current dataset includes three primary assets: `LTCBTC`, `DASHBTC`, and `XMRBTC`.

Sources: [data/0. load poliniex data 30m multindex.ipynb:185-210]()

### Multi-Index DataFrame Structure

The processed data uses a pandas multi-index structure with two levels:

```python
# Level 0: Asset pairs ['LTCBTC', 'DASHBTC', 'XMRBTC']
# Level 1: Price features ['close', 'high', 'low', 'open', 'volume', 'quoteVolume']
```

This structure enables efficient vectorized operations across multiple assets and features simultaneously.

Sources: [data/0. load poliniex data 30m multindex.ipynb:243-252](), [rl_portfolio_management/environments/portfolio.py:49-55]()

## DataSrc Class Architecture

The `DataSrc` class serves as the runtime data provider for training episodes, implementing sophisticated data augmentation and normalization techniques.

```mermaid
graph TB
    A["DataSrc.__init__\n(portfolio.py:23-70)"] --> B["Data Loading\n(df processing)"]
    B --> C["NaN Handling\n(fillna, replace)"]
    C --> D["Matrix Conversion\n(reshape to 3D array)"]
    D --> E["Statistics Calculation\n(mean, std for scaling)"]
    
    F["DataSrc._step\n(portfolio.py:72-102)"] --> G["Window Extraction\n(historical context)"]
    G --> H["Price Relatives\n(y1 calculation)"]
    H --> I["Feature Scaling\n(price normalization)"]
    I --> J["Return Data\n(history, y1, done)"]
    
    K["DataSrc.reset\n(portfolio.py:104-126)"] --> L["Random Reset\n(episode start point)"]
    L --> M["Data Augmentation\n(Gaussian noise)"]
    M --> N["Episode Data\n(windowed subset)"]
```

**DataSrc Method Flow**
Sources: [rl_portfolio_management/environments/portfolio.py:20-126]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `steps` | int | Total steps in episode (default: 252) |
| `scale` | bool | Apply price scaling per episode |
| `scale_extra_cols` | bool | Scale non-price columns globally |
| `augment` | float | Noise augmentation factor (default: 0.00) |
| `window_length` | int | Historical context window (default: 50) |
| `random_reset` | bool | Randomize episode start points |

Sources: [rl_portfolio_management/environments/portfolio.py:23-42]()

### Data Augmentation Strategy

The `DataSrc` class implements episode-level data augmentation to prevent overfitting:

1. **Gaussian Noise Injection**: Random noise proportional to `augment` parameter is added to all price data
2. **Random Episode Starts**: Training episodes begin at random time points within the dataset
3. **Price Scaling**: Prices are normalized by the last closing price in each episode window

```python
# Augmentation implementation (line 123)
data += np.random.normal(loc=0, scale=self.augment, size=data.shape)
```

Sources: [rl_portfolio_management/environments/portfolio.py:108-123]()

### Price Relative Calculation

The pipeline calculates price relatives (returns) according to equation (1) from the Jiang et al. 2017 paper:

```python
# Price relatives calculation (lines 77-79)
y1 = data_window[:, -1, 0] / data_window[:, -2, 0]
y1 = np.concatenate([[1.0], y1])  # add cash price
```

This represents the relative price change between consecutive time steps, with cash (Bitcoin) always having a relative price of 1.0.

Sources: [rl_portfolio_management/environments/portfolio.py:77-79]()

### Feature Scaling Implementation

The class applies two types of scaling:

1. **Price Column Scaling**: Divides all price features by the last closing price (equation 18 from paper)
2. **Non-Price Column Scaling**: Normalizes volume features using global dataset statistics with clipping

```python
# Price scaling (lines 82-86)
if self.scale:
    last_close_price = data_window[:, -1, 0]
    data_window[:, :, :nb_pc] /= last_close_price[:, np.newaxis, np.newaxis]

# Non-price scaling with clipping (lines 88-96)
data_window[:, :, nb_pc:] -= self.stats["mean"][None, None, nb_pc:]
data_window[:, :, nb_pc:] /= self.stats["std"][None, None, nb_pc:]
data_window[:, :, nb_pc:] = np.clip(...)
```

Sources: [rl_portfolio_management/environments/portfolio.py:82-96]()

## Storage Format

The processed data is stored in HDF5 format (`poloniex_30m.hf`) with separate train/test splits. HDF5 provides:

- **Efficient Storage**: Compressed binary format
- **Fast Random Access**: Optimized for time series queries
- **Cross-Platform**: Compatible across different systems
- **Metadata Support**: Preserves DataFrame structure and indexing

The file contains hierarchical datasets with preserved pandas multi-index structure, enabling direct loading without additional preprocessing.

Sources: [data/poloniex_30m.hf:1-3]()

## Integration with RL Environment

The `DataSrc` instance is integrated into the `PortfolioEnv` through composition, providing episode-based data serving:

```mermaid
graph LR
    A["PortfolioEnv.__init__\n(portfolio.py:252-254)"] --> B["DataSrc Instance\n(self.src)"]
    B --> C["PortfolioEnv._step\n(portfolio.py:319)"]
    C --> D["DataSrc._step\n(history, y1, done)"]
    D --> E["Portfolio Simulation\n(PortfolioSim._step)"]
    
    F["PortfolioEnv._reset\n(portfolio.py:346)"] --> G["DataSrc.reset\n(new episode data)"]
```

**Environment Integration**
Sources: [rl_portfolio_management/environments/portfolio.py:252-254](), [rl_portfolio_management/environments/portfolio.py:319](), [rl_portfolio_management/environments/portfolio.py:346]()

The data pipeline ensures consistent, high-quality financial data delivery to the reinforcement learning training process, with built-in augmentation and normalization strategies to improve model generalization.

---

