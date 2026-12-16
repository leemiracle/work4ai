<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 4 Bond Data · fetched 2026-11-12 -->

# Bond Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/bond/info/bond_code.py](adata/bond/info/bond_code.py)
- [adata/common/utils/code_utils.py](adata/common/utils/code_utils.py)
- [adata/stock/finance/core.py](adata/stock/finance/core.py)

</details>



This document outlines the bond data functionality within the adata package. The Bond Module provides capabilities to retrieve and analyze bond-related data, currently focusing on convertible bonds. It integrates with external data sources to deliver comprehensive bond information.

## Overview

The Bond Module is part of the adata ecosystem, connecting primarily to Tonghuashun (THS) as its data source. While currently more limited in scope compared to the Stock and Fund modules, it provides essential bond information with a focus on convertible bonds - debt securities that can be converted into shares of the issuing company.

## Convertible Bond Data

The primary functionality available in the Bond Module is retrieving information about convertible bonds through the `BondCode` class.

### Data Structure

The convertible bond data is returned as a pandas DataFrame with the following columns:

| Column | Description |
|--------|-------------|
| bond_code | Unique identifier for the bond |
| bond_name | Name of the bond |
| stock_code | Code of the associated stock |
| short_name | Short name of the associated stock |
| sub_date | Subscription date |
| issue_amount | Issuance amount (in CNY) |
| listing_date | Date when the bond was listed |
| expire_date | Expiration date of the bond |
| convert_price | Price at which the bond can be converted to stock |

Sources: [adata/bond/info/bond_code.py:24-33]()

### Usage Example

```python
from adata.bond.info.bond_code import BondCode

# Get information about all convertible bonds
convert_bonds = BondCode().all_convert_code()

# Display the data
print(convert_bonds.head())
```

## Technical Implementation

### BondCode Class

The primary class in the bond module is `BondCode`, which provides methods to retrieve bond data from external sources. Following the pattern used throughout adata, it exposes public methods that define the interface while using private implementation methods for specific data sources.

The main method `all_convert_code()` retrieves information about all available convertible bonds by calling the private implementation method `__convert_code_ths()`, which fetches data from Tonghuashun.

Sources: [adata/bond/info/bond_code.py:16-32]()

### Data Acquisition Process

The `__convert_code_ths()` method:
1. Defines the expected columns for the output DataFrame
2. Makes an HTTP request to the Tonghuashun API endpoint
3. Sets custom headers required by the THS API
4. Processes the JSON response data
5. Transforms and cleans the data (e.g., converting issue amounts to the correct scale)
6. Returns a standardized pandas DataFrame

Sources: [adata/bond/info/bond_code.py:34-60]()

## Bond Data Architecture

The following diagram illustrates the architecture of the Bond Data module and its connections:

Bond Data Architecture:
```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Code"]
    end
    
    subgraph "Bond Module API"
        BondAPI["BondCode Class"]
    end
    
    subgraph "Data Source Adapter"
        THSAdapter["__convert_code_ths()"]
    end
    
    subgraph "Network Layer"
        Headers["THS Headers"]
        RequestsLib["adata.common.requests"]
    end
    
    subgraph "External API"
        THSAPI["Tonghuashun API<br>(data.10jqka.com.cn)"]
    end
    
    subgraph "Data Processing"
        DataFrame["Pandas DataFrame"]
    end
    
    Client --> BondAPI
    BondAPI --> THSAdapter
    THSAdapter --> Headers
    THSAdapter --> RequestsLib
    Headers --> THSAPI
    RequestsLib --> THSAPI
    THSAPI --> THSAdapter
    THSAdapter --> DataFrame
    DataFrame --> BondAPI
    BondAPI --> Client
```

Sources: [adata/bond/info/bond_code.py:16-60]()

## Convertible Bond Data Model

The following diagram illustrates the conceptual model of convertible bond data and its relationship to stocks:

Convertible Bond Data Model:
```mermaid
erDiagram
    CONVERTIBLE_BOND {
        string bond_code
        string bond_name
        string stock_code
        string short_name
        date sub_date
        float issue_amount
        date listing_date
        date expire_date
        float convert_price
    }
    STOCK {
        string stock_code
        string short_name
    }
    CONVERTIBLE_BOND ||--|| STOCK : "can be converted to"
```

Sources: [adata/bond/info/bond_code.py:24-33]()

## Integration with Common Utilities

The Bond module leverages common utilities from the adata package:

1. **HTTP Request Handling**: Uses the centralized request mechanism from `adata.common.requests` for making API calls
2. **Headers Management**: Utilizes predefined headers for THS from `adata.common.headers.ths_headers` to ensure proper API access
3. **Data Processing**: Follows similar patterns to other modules for transforming raw data into standardized DataFrames

While not currently used directly in the observed code, the bond module could potentially leverage utilities like those in `adata.common.utils.code_utils` for handling bond codes in the future, similar to how stock codes are processed.

Sources: [adata/bond/info/bond_code.py:8-14](), [adata/common/utils/code_utils.py:1-39]()

## Current Limitations and Future Potential

The current implementation focuses exclusively on convertible bonds. Potential areas for expansion include:

1. Regular bond market data (pricing, yields)
2. Bond ratings and analysis
3. Historical bond performance metrics
4. Bond indices

These enhancements would likely follow the same architectural patterns established in the existing implementation, leveraging the adata framework's common utilities and multi-source data acquisition approach.

---

