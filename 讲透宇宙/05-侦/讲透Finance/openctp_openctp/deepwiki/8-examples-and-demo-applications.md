<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 8 Examples and Demo Applications · fetched 2026-11-12 -->

# Examples and Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/settlement_parser.py](demo/settlement_parser.py)

</details>



## Purpose and Overview

This page documents the example applications provided in the `demo/` directory of the OpenCTP repository. These applications serve as practical, runnable code examples that demonstrate how to use the CTPAPI for common trading tasks. Unlike the development tools covered in page 5, these demos are designed primarily as learning resources and starting points for custom application development.

The demo applications illustrate:
- **Connection and authentication** flow with CTP servers
- **Query operations** for instruments, positions, accounts, and orders
- **Trading operations** including order placement and cancellation
- **Market data subscription** and real-time quote handling
- **Data processing** of settlement documents and trading records

For detailed information about interactive development tools (ctpcommand, ctpping, ctpdump), see page 5. For core CTPAPI architecture, see page 2.1.

## Demo Applications in the Repository

The `demo/` directory contains four primary demonstration applications:

```mermaid
graph TB
    subgraph "demo_folder[demo/ Directory]"
        ctpprint["ctpprint<br/>Trading Interface Demo"]
        ctpoptprint["ctpoptprint<br/>Stock Options Demo"]
        prices_demo["prices<br/>Market Data Demo"]
        parser["settlement_parser.py<br/>Settlement Parsing"]
    end
    
    subgraph "CTPAPI_Interfaces[CTPAPI Core Interfaces]"
        TraderAPI["CThostFtdcTraderApi<br/>Trading Operations"]
        MdAPI["CThostFtdcMdApi<br/>Market Data"]
        TraderSPI["CThostFtdcTraderSpi<br/>Trading Callbacks"]
        MdSPI["CThostFtdcMdSpi<br/>Market Data Callbacks"]
    end
    
    subgraph "outputs[Output Products]"
        console["Console Output<br/>Query Results"]
        excel["Excel Files<br/>Parsed Data"]
    end
    
    ctpprint --> TraderAPI
    ctpprint --> TraderSPI
    ctpprint --> console
    
    ctpoptprint --> TraderAPI
    ctpoptprint --> TraderSPI
    ctpoptprint --> console
    
    prices_demo --> MdAPI
    prices_demo --> MdSPI
    prices_demo --> console
    
    parser --> console
    parser --> excel
```

**Diagram: Demo Applications Architecture** - Shows how each demo application interfaces with CTPAPI components and produces outputs.

Sources: [demo/README.md:1-20]()

## Demo Applications Summary

| Demo Application | Purpose | API Used | Input Parameters | Output |
|-----------------|---------|----------|------------------|--------|
| **ctpprint** | Comprehensive trading interface demo showing authentication, queries, and trading operations | `CThostFtdcTraderApi` | host, broker, user, password, appid, authcode | Console output of query results |
| **ctpoptprint** | Stock options trading interface demo | `CThostFtdcTraderApi` | host, broker, user, password, appid, authcode | Console output of options data |
| **prices** | Market data subscription and display demo | `CThostFtdcMdApi` | Configuration varies by implementation | Real-time market quotes |
| **settlement_parser.py** | Settlement document parsing utility | Python standard library | settlement.txt file | Excel file with parsed data |

Sources: [demo/README.md:1-20]()

## Trading Interface Demos (ctpprint and ctpoptprint)

The `ctpprint` and `ctpoptprint` demos are comprehensive examples of using the `CThostFtdcTraderApi` for futures and stock options trading respectively. These applications demonstrate the complete lifecycle of a trading session.

### Architecture Pattern

Both demos follow a similar architecture pattern:

```mermaid
graph TB
    main["main() Function"]
    params["Parse Command Line<br/>host, broker, user, etc."]
    api_create["CThostFtdcTraderApi::CreateFtdcTraderApi()"]
    spi_impl["CSimpleTradeSpi<br/>Implements CThostFtdcTraderSpi"]
    register["RegisterSpi(), RegisterFront()"]
    init["Init() - Start Connection"]
    
    subgraph "Callback_Handlers[Callback Handlers in CSimpleTradeSpi]"
        onconnect["OnFrontConnected()"]
        onauth["OnRspAuthenticate()"]
        onlogin["OnRspUserLogin()"]
        onsettle["OnRspSettlementInfoConfirm()"]
        onquery["OnRspQry*() callbacks"]
    end
    
    subgraph "Operations[Trading Operations]"
        auth["ReqAuthenticate()"]
        login["ReqUserLogin()"]
        settle["ReqSettlementInfoConfirm()"]
        queries["ReqQry*() - Instruments, Positions, etc."]
        orders["ReqOrderInsert(), ReqOrderAction()"]
    end
    
    main --> params
    params --> api_create
    api_create --> spi_impl
    spi_impl --> register
    register --> init
    
    init --> onconnect
    onconnect --> auth
    auth --> onauth
    onauth --> login
    login --> onlogin
    onlogin --> settle
    settle --> onsettle
    onsettle --> queries
    queries --> onquery
```

**Diagram: Trading Demo Application Flow** - Illustrates the initialization and operation sequence in ctpprint/ctpoptprint demos.

Sources: [demo/README.md:5-11]()

### Running the Trading Demos

Both applications accept the same command-line parameters:

```
usage: ctpprint host broker user password appid authcode
example: ctpprint tcp://180.168.146.187:10130 9999 000001 888888 simnow_client_test 0000000000000000
```

The demos execute a comprehensive set of operations:
1. Connect to CTP server and authenticate using appid/authcode
2. Login with user credentials
3. Confirm settlement information
4. Query trading system information:
   - Exchanges (via `ReqQryExchange`)
   - Products (via `ReqQryProduct`)
   - Commission rates (via `ReqQryInstrumentCommissionRate`)
   - Margin rates (via `ReqQryInstrumentMarginRate`)
   - Instruments (via `ReqQryInstrument`)
   - Market data (via `ReqQryDepthMarketData`)
   - Orders (via `ReqQryOrder`)
   - Trades (via `ReqQryTrade`)
   - Positions (via `ReqQryInvestorPosition`)
   - Account information (via `ReqQryTradingAccount`)

Sources: [demo/README.md:5-11]()

### Customizing Trading Operations

Both demos include commented-out code sections that can be enabled to demonstrate additional functionality. These sections illustrate proper usage patterns but are disabled by default to prevent accidental order placement:

**Order Placement and Cancellation Example:**
The demos show how to use `OrderInsert()` and `OrderCancel()` wrapper methods, which internally call `ReqOrderInsert()` and `ReqOrderAction()` respectively. To enable, uncomment the relevant lines in the demo source code.

**Bank-Futures Transfer Example (ctpprint only):**
The futures demo includes examples of `MoneyTransferToCTP()` and `MoneyTransferToBank()` operations, demonstrating the bank-futures transfer protocol.

Sources: [demo/README.md:5-8]()

## Market Data Demo (prices)

The `prices` demo application demonstrates using the `CThostFtdcMdApi` to subscribe to and display real-time market data. This demo is particularly useful for understanding market data subscription patterns and handling streaming quote updates.

### Market Data Flow

```mermaid
sequenceDiagram
    participant User
    participant prices as "prices Demo"
    participant MdApi as "CThostFtdcMdApi"
    participant Spi as "Market Data Spi"
    participant Server as "Market Data Server"
    
    User->>prices: "Start with configuration"
    prices->>MdApi: "CreateFtdcMdApi()"
    prices->>MdApi: "RegisterSpi(Spi)"
    prices->>MdApi: "RegisterFront(md_front)"
    prices->>MdApi: "Init()"
    
    MdApi->>Server: "Connect"
    Server-->>MdApi: "Connected"
    MdApi->>Spi: "OnFrontConnected()"
    
    Spi->>MdApi: "ReqUserLogin()"
    Server-->>MdApi: "Login Success"
    MdApi->>Spi: "OnRspUserLogin()"
    
    Spi->>MdApi: "SubscribeMarketData(instruments)"
    Server-->>MdApi: "Subscription Confirmed"
    MdApi->>Spi: "OnRspSubMarketData()"
    
    loop "Real-time Updates"
        Server->>MdApi: "Market Data Tick"
        MdApi->>Spi: "OnRtnDepthMarketData()"
        Spi->>User: "Display Quote"
    end
```

**Diagram: Market Data Demo Sequence** - Shows the flow of market data subscription and real-time updates in the prices demo.

The `prices` demo showcases:
- Connection to market data servers
- Market data user login
- Subscription to multiple instruments
- Processing of real-time `CThostFtdcDepthMarketDataField` updates via `OnRtnDepthMarketData()` callback
- Display formatting of quote data

Sources: [demo/README.md:13-15]()

## Settlement Parser Demo

The `settlement_parser.py` is a Python-based demo that shows how to process CTP settlement documents programmatically. Unlike the C++ demos, this script focuses on data extraction and transformation rather than API interaction.

### Settlement Parser Architecture

```mermaid
graph TB
    input["settlement.txt<br/>Raw Settlement Document"]
    parser_class["SettlementParser Class"]
    
    subgraph "Parsing_Methods[Parsing Methods]"
        parse_header["_parse_header()"]
        parse_account["_parse_account_summary()"]
        parse_deposit["_parse_deposit_withdrawal()"]
        parse_tx["_parse_transactions()"]
        parse_closed["_parse_position_closed()"]
        parse_detail["_parse_positions_detail()"]
        parse_summary["_parse_positions_summary()"]
    end
    
    subgraph "Data_Structures[Data Structures]"
        client_info["client_info dict"]
        account_summary["account_summary dict"]
        deposits["deposit_withdrawal list"]
        transactions["transactions list"]
        positions["positions lists"]
    end
    
    subgraph "Output_Methods[Output Methods]"
        get_df["get_dataframes()<br/>Returns pandas DataFrames"]
        save_excel["save_to_excel()<br/>Writes XLSX"]
        validate["validate_parsing()<br/>Checks Completeness"]
    end
    
    input --> parser_class
    parser_class --> parse_header
    parser_class --> parse_account
    parser_class --> parse_deposit
    parser_class --> parse_tx
    parser_class --> parse_closed
    parser_class --> parse_detail
    parser_class --> parse_summary
    
    parse_header --> client_info
    parse_account --> account_summary
    parse_deposit --> deposits
    parse_tx --> transactions
    parse_closed --> positions
    parse_detail --> positions
    parse_summary --> positions
    
    client_info --> get_df
    account_summary --> get_df
    deposits --> get_df
    transactions --> get_df
    positions --> get_df
    
    get_df --> save_excel
    save_excel --> output["settlement_parsed_YYYYMMDD.xlsx"]
```

**Diagram: Settlement Parser Data Flow** - Shows how the SettlementParser class processes raw settlement documents into structured Excel output.

### Key Features

The `SettlementParser` class demonstrates:
- **Text Parsing**: Regular expression patterns to extract data from formatted text documents
- **Data Structuring**: Converting unstructured settlement text into structured dictionaries and lists
- **Multiple Data Sections**: Parsing client info, account summary, deposits/withdrawals, transactions, positions
- **Data Validation**: `validate_parsing()` method checks completeness of extracted data
- **DataFrame Conversion**: `get_dataframes()` returns pandas DataFrames for easy manipulation
- **Excel Export**: `save_to_excel()` outputs multi-sheet Excel workbooks with categorized data

For a detailed walkthrough of the settlement parser implementation, including code examples and usage patterns, see page 8.1.

Sources: [demo/README.md:17-19](), [demo/settlement_parser.py:1-433]()

## Common Patterns Demonstrated in Examples

All demo applications illustrate important patterns for working with the CTPAPI:

### Asynchronous Callback Handling

CTPAPI uses an asynchronous request-response model where operations are initiated via `Req*()` methods and responses arrive via `OnRsp*()` or `OnRtn*()` callbacks:

```mermaid
graph LR
    subgraph "Application_Thread[Application Thread]"
        req["Call Req*() Method<br/>e.g., ReqQryInstrument()"]
        wait["Wait for Response<br/>Sleep/Semaphore"]
        process["Process Response Data"]
    end
    
    subgraph "CTPAPI_Thread[CTPAPI Callback Thread]"
        callback["OnRsp*() Callback<br/>e.g., OnRspQryInstrument()"]
        store["Store Response in Member Variable"]
        signal["Signal Main Thread<br/>Set Flag/Semaphore"]
    end
    
    req --> callback
    callback --> store
    store --> signal
    signal --> wait
    wait --> process
```

**Diagram: Asynchronous Callback Pattern** - Demonstrates the request-response cycle in CTPAPI applications.

### Rate Limiting Between Queries

The CTPAPI enforces query rate limits. Demo applications demonstrate proper throttling by adding delays between consecutive `ReqQry*()` calls. This prevents `THOST_FTDC_Result_FreqLimit` errors.

### Error Handling

Demo applications show how to:
- Check `pRspInfo` parameters in callbacks for error codes
- Handle connection errors via `OnFrontDisconnected()`
- Validate response data before processing
- Implement retry logic for failed operations

### Resource Management

Demos illustrate proper cleanup:
- Calling `Release()` on API instances before application exit
- Proper memory management for allocated request structures
- Cleanup of flow files and temporary data

Sources: [demo/README.md:1-20]()

## Conclusion

The demo applications provide comprehensive examples of how to use the CTP Trading API to develop trading applications. They demonstrate the essential patterns for handling the asynchronous nature of the API through callbacks and synchronization mechanisms. These applications can serve as a starting point for developers creating their own CTP trading applications.

For more detailed information about specific trading operations, refer to the [Trading Operations Guide](#4).

---

