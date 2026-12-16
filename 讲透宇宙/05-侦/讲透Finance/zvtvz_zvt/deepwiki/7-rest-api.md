<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 7 REST API · fetched 2026-11-12 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The REST API component in ZVT (Zhou Variable Trading) provides a standardized interface for accessing ZVT's data, analysis, and trading capabilities through HTTP requests. It enables integration with custom applications, third-party systems, and the included web UI, allowing for flexible interaction with the framework's functionality.

## Server Setup and Configuration

### Prerequisites

Before starting the API server, you need to initialize the tag system by running these scripts in sequence:

```shell
python src/zvt/tasks/init_tag_system.py
python src/zvt/tasks/stock_pool_runner.py
python src/zvt/tasks/qmt_data_runner.py
python src/zvt/tasks/qmt_tick_runner.py
```

Sources: [src/zvt/tasks/init_tag_system.py](), [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/qmt_data_runner.py](), [src/zvt/tasks/qmt_tick_runner.py]()

### Installing Dependencies

Make sure Uvicorn is installed:

```shell
pip install uvicorn
```

Sources: [README.md:65-67]()

### Starting the Server

Start the server using the `zvt_server` command:

```shell
zvt_server
```

Or run it directly from the source code:

```shell
python src/zvt/zvt_server.py
```

The server runs on port 8090 by default. You can access the API documentation at:

```
http://127.0.0.1:8090/docs
```

Sources: [src/zvt/zvt_server.py:44-46](), [README.md:68-79]()

## API Architecture

### API Router Structure

```mermaid
graph TD
    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        
        subgraph "Routers"
            DataRouter["Data Router (zvt.rest.data)"]
            FactorRouter["Factor Router (zvt.rest.factor)"]
            TradingRouter["Trading Router (zvt.rest.trading)"]
            WorkRouter["Work Router (zvt.rest.work)"]
            MiscRouter["Misc Router (zvt.rest.misc)"]
        end
    end

    FastAPI --> DataRouter
    FastAPI --> FactorRouter
    FastAPI --> TradingRouter
    FastAPI --> WorkRouter
    FastAPI --> MiscRouter

    DataRouter --> DataEndpoints["Data Endpoints (/data/*)"]
    FactorRouter --> FactorEndpoints["Factor Endpoints (/factor/*)"]
    TradingRouter --> TradingEndpoints["Trading Endpoints (/trading/*)"]
    WorkRouter --> WorkEndpoints["Work Endpoints (/work/*)"]
    MiscRouter --> MiscEndpoints["Misc Endpoints (/misc/*)"]
```

Sources: [src/zvt/zvt_server.py:11-39]()

### Client-Server Interaction

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web UI"]
        Scripts["Python Scripts"]
        OtherClients["Other Clients"]
    end

    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        DataRouter["Data Router"]
        FactorRouter["Factor Router"]
        TradingRouter["Trading Router"]
        WorkRouter["Work Router"]
        MiscRouter["Misc Router"]
    end

    subgraph "Backend Services"
        DataLayer["Data Layer"]
        AnalysisLayer["Analysis Layer"]
        TradingSystem["Trading System"]
    end

    WebUI --> FastAPI
    Scripts --> FastAPI
    OtherClients --> FastAPI

    FastAPI --> DataRouter
    FastAPI --> FactorRouter
    FastAPI --> TradingRouter
    FastAPI --> WorkRouter
    FastAPI --> MiscRouter

    DataRouter --> DataLayer
    FactorRouter --> AnalysisLayer
    TradingRouter --> TradingSystem
    WorkRouter --> DataLayer
    WorkRouter --> AnalysisLayer
    WorkRouter --> TradingSystem
    MiscRouter --> DataLayer
```

Sources: [src/zvt/zvt_server.py]()

### Data Flow Through the API

```mermaid
sequenceDiagram
    participant ClientApp as "Client Application"
    participant APIServer as "REST API Server"
    participant DataLayer as "Data Layer"
    participant AnalysisLayer as "Analysis Layer"
    participant TradingSystem as "Trading System"

    ClientApp->>APIServer: GET /data/entities/stock
    APIServer->>DataLayer: Query Stock Entities
    DataLayer-->>APIServer: Return Stock Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: GET /data/kdata/stock_sz_000001
    APIServer->>DataLayer: Query Price Data
    DataLayer-->>APIServer: Return Price Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: POST /factor/calculate
    APIServer->>DataLayer: Get Raw Data
    DataLayer-->>APIServer: Return Raw Data
    APIServer->>AnalysisLayer: Calculate Factor
    AnalysisLayer-->>APIServer: Return Factor Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: POST /trading/execute
    APIServer->>DataLayer: Get Market Data
    DataLayer-->>APIServer: Return Market Data
    APIServer->>AnalysisLayer: Get Trading Signals
    AnalysisLayer-->>APIServer: Return Signals
    APIServer->>TradingSystem: Execute Trade
    TradingSystem-->>APIServer: Trade Result
    APIServer-->>ClientApp: JSON Response
```

Sources: [src/zvt/zvt_server.py]()

## API Components to Code Mapping

```mermaid
graph TD
    subgraph "REST API"
        DataRouter["Data Router (zvt.rest.data)"]
        FactorRouter["Factor Router (zvt.rest.factor)"]
        TradingRouter["Trading Router (zvt.rest.trading)"]
        WorkRouter["Work Router (zvt.rest.work)"]
    end

    subgraph "Core Code Entities"
        EntitySchemas["Entity Schemas (zvt.domain.*)"]
        FactorClasses["Factor Classes (zvt.factors.*)"]
        TraderClasses["Trader Classes (zvt.trader.*)"] 
        TaskClasses["Task Classes (zvt.contract.zvt_info)"]
    end

    DataRouter --> EntitySchemas
    FactorRouter --> FactorClasses
    TradingRouter --> TraderClasses
    WorkRouter --> TaskClasses

    EntitySchemas --> Stock["Stock (zvt.domain.meta.stock_meta)"]
    EntitySchemas --> Kdata["Kdata (Stock1dHfqKdata)"]
    EntitySchemas --> FinanceFactor["FinanceFactor"]
    
    FactorClasses --> TechnicalFactor["TechnicalFactor"]
    FactorClasses --> BullFactor["BullFactor"]
    
    TraderClasses --> StockTrader["StockTrader"]
    TraderClasses --> FollowIITrader["FollowIITrader"]
    
    TaskClasses --> RecorderState["RecorderState"]
    TaskClasses --> TaggerState["TaggerState"]
    TaskClasses --> FactorState["FactorState"]
```

Sources: [src/zvt/zvt_server.py:11-15](), [src/zvt/contract/zvt_info.py:19-41]()

## API Endpoints

The ZVT REST API provides access to various components of the system through organized endpoint categories:

### Data Endpoints

The data endpoints provide access to the ZVT database:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/data/entities/{entity_type}` | Retrieve entities of a specific type (stock, etf, index) |
| `/data/kdata/{entity_id}` | Get price data for a specific entity |
| `/data/fundamentals/{entity_id}` | Get fundamental data for an entity |
| `/data/tags/{entity_id}` | Get tags for a specific entity |
| `/data/stock_pools` | Get stock pools and their constituents |

Sources: [src/zvt/zvt_server.py:35](), [README.md:79]()

### Factor Endpoints

The factor endpoints allow calculation and retrieval of trading factors:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/factor/calculate` | Calculate a factor based on provided parameters |
| `/factor/query/{factor_type}` | Query calculated factors of a specific type |
| `/factor/technical/{entity_id}` | Calculate technical factors for an entity |
| `/factor/fundamentals/{entity_id}` | Calculate fundamental factors for an entity |

Sources: [src/zvt/zvt_server.py:36](), [src/zvt/factors/top_stocks.py]()

### Trading Endpoints

The trading endpoints enable interaction with the trading system:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/trading/plans` | Manage trading plans |
| `/trading/execute` | Execute a trade |
| `/trading/performance` | Monitor trading performance |
| `/trading/backtests` | Run and manage backtests |

Sources: [src/zvt/zvt_server.py:38](), [README.md:96]()

### Work Endpoints

The work endpoints manage background tasks and workflows:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/work/schedule` | Schedule a task |
| `/work/status` | Check status of a task |
| `/work/data_updates` | Schedule and manage data updates |
| `/work/reports` | Generate and manage reports |

Sources: [src/zvt/zvt_server.py:37]()

### Misc Endpoints

The misc endpoints provide utility functions:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/misc/health` | Check the health of the API |
| `/misc/version` | Get the version of the ZVT system |
| `/misc/stats` | Get statistics about the system |

Sources: [src/zvt/zvt_server.py:39]()

## Example Usage

### Querying Stock Data

```python
import requests

# Get all stock entities
response = requests.get("http://127.0.0.1:8090/data/entities/stock")
stocks = response.json()

# Print the first 5 stocks
for stock in stocks["items"][:5]:
    print(f"Code: {stock['code']}, Name: {stock['name']}")

# Get daily price data for a specific stock
entity_id = "stock_sz_000001"
response = requests.get(
    f"http://127.0.0.1:8090/data/kdata/{entity_id}",
    params={"level": "1d", "adjust_type": "hfq"}
)
kdata = response.json()

# Print the most recent price data
for bar in kdata["items"][-5:]:
    print(f"Date: {bar['timestamp']}, Close: {bar['close']}")
```

### Calculating a Factor

```python
import requests

# Calculate a technical factor for a stock
entity_id = "stock_sz_000001"
params = {
    "factor_type": "macd",
    "start_timestamp": "2021-01-01",
    "end_timestamp": "2021-12-31",
    "level": "1d",
    "adjust_type": "hfq"
}
response = requests.post(
    f"http://127.0.0.1:8090/factor/calculate/{entity_id}",
    json=params
)
factor_data = response.json()

# Print the factor data
for item in factor_data["items"][-5:]:
    print(f"Date: {item['timestamp']}, MACD: {item['macd']}")
```

## Integrating with the Frontend

The ZVT system includes a frontend UI that interacts with the REST API:

1. Clone the frontend repository:
   ```shell
   git clone https://github.com/zvtvz/zvt_ui.git
   ```

2. Configure the server address in the `.env` file:
   ```
   NEXT_PUBLIC_SERVER = {your_server_ip}
   ```

3. Start the frontend service following the instructions in its README.

4. Access the trading interface at `http://127.0.0.1:3000/trade`

Sources: [README.md:86-96]()

## Technical Implementation Details

The REST API server is implemented using FastAPI with the following key features:

- ORJSON for high-performance JSON serialization
- CORS middleware enabled for all origins
- FastAPI-pagination for handling paginated responses
- Uvicorn as the ASGI server with hot reload enabled during development

The server is designed to be run as a standalone service, accessible via HTTP on port 8090. It's registered as a console script entry point in the package's setup.py, making it easily executable with the `zvt_server` command after installation.

Sources: [setup.py:72-76](), [src/zvt/zvt_server.py:10-46]()

## Conclusion

The REST API provides a flexible interface to the ZVT system, making it suitable for handling real-time market data and user interaction. Combined with the dynamic tag system provided by ZVT, it offers a trading approach that blends AI-driven analysis with human intervention.

For detailed documentation on specific endpoints, parameters, and responses, refer to the interactive API documentation at `http://127.0.0.1:8090/docs`.

Sources: [README.md:52-53](), [src/zvt/zvt_server.py]()

---

