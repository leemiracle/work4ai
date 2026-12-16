<!-- source: DeepWiki mcp.deepwiki.com · repo stefan-jansen/machine-learning-for-trading · page 3 Data Acquisition & Processing · fetched 2026-11-12 -->

# Data Acquisition & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_market_and_fundamental_data/01_NASDAQ_TotalView-ITCH_Order_Book/01_parse_itch_order_flow_messages.ipynb](02_market_and_fundamental_data/01_NASDAQ_TotalView-ITCH_Order_Book/01_parse_itch_order_flow_messages.ipynb)
- [data/README.md](data/README.md)
- [data/create_datasets.ipynb](data/create_datasets.ipynb)
- [data/create_yelp_review_data.ipynb](data/create_yelp_review_data.ipynb)
- [data/glove_word_vectors.ipynb](data/glove_word_vectors.ipynb)
- [data/twitter_sentiment.ipynb](data/twitter_sentiment.ipynb)
- [data/us_equities_meta_data.csv](data/us_equities_meta_data.csv)
- [data/wiki_stocks.csv](data/wiki_stocks.csv)
- [installation/windows/ml4t.yml](installation/windows/ml4t.yml)

</details>



## Purpose and Scope

This document describes the data acquisition and processing systems used throughout the ML4T (Machine Learning for Trading) codebase. It covers the methods for sourcing financial data from various providers, processing different data formats, and storing them efficiently for machine learning applications. 

Data acquisition and processing form the foundation of any machine learning trading strategy. This page provides an overview of how to obtain and prepare data for subsequent feature engineering (see [Feature Engineering for Trading](#4)) and model training (see [Machine Learning Models](#5)).

## Overview of Data Acquisition Pipeline

The ML4T framework works with a diverse range of financial and alternative data sources. The data acquisition and processing pipeline follows a systematic approach:

```mermaid
flowchart LR
    A["Data Sources"] --> B["Data Acquisition"]
    B --> C["Data Cleaning & Processing"]
    C --> D["Data Storage"]
    D --> E["Feature Engineering"]
    
    subgraph "Data Sources"
        A1["Market Data\n(OHLCV)"]
        A2["Fundamental Data\n(SEC Filings)"]
        A3["Alternative Data\n(Text/Sentiment)"]
        A4["Order Book Data\n(NASDAQ ITCH)"]
    end
    
    subgraph "Storage Formats"
        D1["HDF5 (.h5)"]
        D2["Parquet (.parquet)"]
        D3["CSV (.csv)"]
    end
```

Sources: [data/README.md](), [data/create_datasets.ipynb]()

## Supported Data Sources

The ML4T framework supports multiple data sources, each with different characteristics, formats, and acquisition methods:

```mermaid
graph TD
    Root["ML4T Data Sources"] --> A["Market Data"]
    Root --> B["Fundamental Data"]
    Root --> C["Alternative Data"]
    Root --> D["Intraday Data"]
    
    A --> A1["Quandl Wiki Prices\n(3,000+ US stocks)"]
    A --> A2["STOOQ\n(JP equities, US ETFs)"]
    A --> A3["Yahoo Finance\n(US stocks)"]
    A --> A4["S&P 500\n(FRED, STOOQ)"]
    
    B --> B1["SEC EDGAR Filings"]
    B --> B2["Company Fundamentals"]
    B --> B3["Earnings Call Transcripts\n(Seeking Alpha)"]
    
    C --> C1["Twitter Sentiment Data"]
    C --> C2["Yelp Business Reviews"]
    C --> C3["Financial News\n(Reuters)"]
    C --> C4["GloVe Word Vectors"]
    
    D --> D1["NASDAQ ITCH\n(Order Book Data)"]
    D --> D2["Algoseek\n(Minute Bar Data)"]
```

Sources: [data/README.md](), [data/create_datasets.ipynb](), [data/twitter_sentiment.ipynb](), [data/create_yelp_review_data.ipynb](), [data/glove_word_vectors.ipynb]()

## Data Storage Formats

The ML4T system uses efficient data storage formats to handle large financial datasets:

### HDF5 (Hierarchical Data Format)

HDF5 is the primary storage format for most datasets in the ML4T framework. It provides efficient storage and retrieval for large datasets.

```python
# Example of storing data in HDF5 format
with pd.HDFStore(DATA_STORE) as store:
    store.put('quandl/wiki/prices', df)
```

### Parquet

Parquet is used for storing structured data, particularly for alternative data sources like Yelp reviews.

```python
# Example of storing data in Parquet format
df.to_parquet(yelp_dir / 'user_reviews.parquet')
```

### CSV and JSON

These formats are primarily used for data acquisition before conversion to more efficient formats.

Sources: [data/create_datasets.ipynb:156-164](), [data/create_yelp_review_data.ipynb:170]()

## Core Data Acquisition Processes

### Market Data Acquisition

Market data primarily consists of OHLCV (Open, High, Low, Close, Volume) prices for various securities. The system supports multiple sources:

#### Quandl Wiki Prices

This dataset contains daily prices, dividends, and splits for over 3,000 US publicly-traded companies.

```mermaid
flowchart TD
    A["Download Quandl Wiki CSV"] --> B["Parse CSV with pandas"]
    B --> C["Convert to DataFrame"]
    C --> D["Store in HDF5 format"]
    D -- "Access Path" --> E["'quandl/wiki/prices'"]
```

#### S&P 500 Data

The system provides methods to download S&P 500 historical prices from FRED (Federal Reserve Economic Data) and STOOQ.

```python
# Example of downloading S&P 500 data from FRED
df = web.DataReader(name='SP500', data_source='fred', start=2009).squeeze().to_frame('close')
```

Sources: [data/create_datasets.ipynb:156-164](), [data/create_datasets.ipynb:252-255]()

### NASDAQ ITCH Order Book Data

NASDAQ ITCH is a direct data-feed protocol that allows tracking individual orders for equity instruments. The ML4T framework provides tools to:

1. Download sample ITCH data files from NASDAQ
2. Parse binary message formats using Python's `struct` module
3. Reconstruct the order book to track market depth

```mermaid
flowchart TD
    A["Download NASDAQ ITCH Binary File"] --> B["Unzip .gz File"]
    B --> C["Parse Binary Messages\nusing struct Module"]
    C --> D["Define Message Specifications"]
    D --> E["Extract Trading Messages"]
    E --> F["Reconstruct Order Book"]
    F --> G["Store in HDF5 Format"]
```

The system handles various ITCH message types:
- System Event Messages
- Stock Directory Messages
- Trading Action Messages
- Order Messages (Add, Modify, Delete)
- Trade Messages
- Cross Trade Messages

Sources: [02_market_and_fundamental_data/01_NASDAQ_TotalView-ITCH_Order_Book/01_parse_itch_order_flow_messages.ipynb:81-96](), [02_market_and_fundamental_data/01_NASDAQ_TotalView-ITCH_Order_Book/01_parse_itch_order_flow_messages.ipynb:209-224]()

### Alternative Data Acquisition

The ML4T framework also supports alternative data sources for sentiment analysis and natural language processing:

#### Twitter Sentiment Data

The system can download and process Twitter data containing 1.6 million training and 350k test tweets with binary sentiment scores.

```python
# Twitter sentiment data acquisition
response = requests.get(URL).content
with ZipFile(BytesIO(response)) as zip_file:
    # Extract files to sentiment140 directory
```

#### Yelp Review Data

The framework provides methods to download and process Yelp business reviews for sentiment analysis, combining text data with additional numerical features.

```mermaid
flowchart TD
    A["Yelp JSON Data"] --> B["Parse JSON"]
    B --> C["Convert to DataFrame"]
    C --> D["Process Dates and Numeric Fields"]
    D --> E["Store as Parquet Files"]
    E --> F["Merge User and Review Data"]
```

#### GloVe Word Vectors

Pre-trained Global Vectors (GloVe) for word representation are used for NLP tasks:

```python
# Download and extract GloVe word vectors
response = requests.get(url).content
with ZipFile(BytesIO(response)) as zip_file:
    # Extract target word vector files
```

Sources: [data/twitter_sentiment.ipynb:98-123](), [data/create_yelp_review_data.ipynb:142-170](), [data/glove_word_vectors.ipynb:210-221]()

## Data Processing Techniques

After acquisition, the ML4T framework employs various processing techniques to prepare data for feature engineering and modeling:

### Data Cleaning

```python
# Example of cleaning message types for NASDAQ ITCH data
def clean_message_types(df):
    df.columns = [c.lower().strip() for c in df.columns]
    df.value = df.value.str.strip()
    df.name = (df.name
               .str.strip()
               .str.lower()
               .str.replace(' ', '_')
               .str.replace('-', '_')
               .str.replace('/', '_'))
    df.notes = df.notes.str.strip()
    df['message_type'] = df.loc[df.name == 'message_type', 'value']
    return df
```

### Date Handling

```python
# Example of date processing in Yelp data
df.date = pd.to_datetime(df.date)
df['year'] = df.date.dt.year
df['month'] = df.date.dt.month
```

### Numeric Conversion

```python
# Example of converting market cap strings to numeric values
mcap.marketcap = pd.to_numeric(mcap.marketcap.str[1:-1])
mcaps = {'M': 1e6, 'B': 1e9}
for symbol, factor in mcaps.items():
    mcap.loc[mcap.suffix == symbol, 'marketcap'] *= factor
```

Sources: [02_market_and_fundamental_data/01_NASDAQ_TotalView-ITCH_Order_Book/01_parse_itch_order_flow_messages.ipynb:813-824](), [data/create_yelp_review_data.ipynb:161-163](), [data/create_datasets.ipynb:773-776]()

## Data Storage Architecture

The ML4T framework utilizes a structured approach to data storage, organizing data in hierarchical paths within HDF5 stores:

```mermaid
graph TD
    Root["assets.h5"] --> A["quandl"]
    Root --> B["sp500"]
    Root --> C["us_equities"]
    
    A --> A1["wiki"]
    A1 --> A11["prices"]
    A1 --> A12["stocks"]
    
    B --> B1["fred"]
    B --> B2["stooq"]
    B --> B3["stocks"]
    
    C --> C1["stocks"]
```

The system also uses dedicated directories for specialized data types:
- `yelp/` - For Yelp review data
- `glove/` - For GloVe word vectors
- `sentiment140/` - For Twitter sentiment data

Sources: [data/create_datasets.ipynb:164](), [data/create_datasets.ipynb:213](), [data/create_datasets.ipynb:315](), [data/create_datasets.ipynb:536](), [data/create_datasets.ipynb:880]()

## Environment Requirements

The ML4T system requires a specific Python environment with numerous dependencies for data acquisition and processing:

Key dependencies include:
- `pandas` and `numpy` for data manipulation
- `pandas-datareader` for accessing financial data APIs
- `requests` for HTTP requests
- `zipfile` for handling compressed files
- `h5py` for HDF5 file handling
- `pyarrow` for Parquet file support
- `quandl` for Quandl API access
- `yfinance` for Yahoo Finance data

See the complete environment configuration in the conda environment files:

Sources: [installation/windows/ml4t.yml]()

## Example Workflow: Creating a Dataset

Below is an illustration of a typical data acquisition and processing workflow in the ML4T framework:

```mermaid
sequenceDiagram
    participant User
    participant DataSource as "External Data Source"
    participant Processor as "ML4T Data Processor"
    participant Storage as "HDF5/Parquet Storage"
    
    User->>Processor: Request data acquisition
    Processor->>DataSource: Download raw data
    DataSource-->>Processor: Return raw data
    Processor->>Processor: Clean and process data
    Processor->>Processor: Convert to appropriate format
    Processor->>Storage: Store processed data
    Storage-->>User: Provide access paths
```

A typical workflow involves:
1. Identifying the data source
2. Downloading the raw data
3. Processing and cleaning the data
4. Converting to efficient storage formats
5. Storing with appropriate access paths
6. Documenting the data acquisition process

Sources: [data/create_datasets.ipynb](), [data/README.md]()

## Conclusion

The data acquisition and processing component of the ML4T framework provides a robust foundation for developing machine learning trading strategies. By supporting a wide range of data sources and providing efficient processing and storage mechanisms, it enables researchers and traders to focus on feature engineering and modeling rather than the complexities of data management.

The next step in the ML4T workflow is to use the processed data for [Feature Engineering for Trading](#4), where raw data is transformed into features suitable for machine learning models.

---

