<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 4 Tagging and Stock Pool System · fetched 2026-11-12 -->

# Tagging and Stock Pool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



## Purpose and Scope

The Tagging and Stock Pool System is a core component of ZVT that provides flexible categorization and grouping mechanisms for stocks. It enables users to categorize stocks beyond traditional industry classifications and to create custom collections of stocks for analysis, trading, and reporting. This system plays a critical role in filtering the market universe, managing watchlists, and supporting trading strategies.

For information about using these stock pools within the Trading System, see [Trading System](#6).

## System Overview

The Tagging and Stock Pool System consists of two interconnected subsystems:

1. **Tag System**: Provides hierarchical categorization of stocks with main tags, sub tags, and hidden tags
2. **Stock Pool System**: Manages collections of stocks based on various criteria, including tags

```mermaid
graph TD
    subgraph "Tag System"
        MainTags["Main Tag Info"]
        SubTags["Sub Tag Info"]
        HiddenTags["Hidden Tag Info"]
        IndustryInfo["Industry Info"]
        StockTags["Stock Tags"]
    end

    subgraph "Stock Pool System"
        StockPoolInfo["Stock Pool Info"]
        StockPools["Stock Pools"]
        TagStats["Tag Statistics"]
    end

    subgraph "Services"
        TagService["Tag Service API"]
        WorkRouter["REST API Endpoints"]
    end

    subgraph "Integration"
        Trading["Trading System"]
        Reporting["Reporting System"]
        UI["Web UI"]
    end

    IndustryInfo -->|"maps to"| MainTags
    MainTags -->|"has many"| SubTags
    MainTags & SubTags & HiddenTags -->|"applied to"| StockTags
    
    StockTags -->|"filtered into"| StockPools
    StockPools -->|"categorized by"| TagStats
    
    TagService -->|"manages"| StockTags & StockPools & TagStats
    WorkRouter -->|"exposes"| TagService
    
    StockPools -->|"used by"| Trading
    TagStats -->|"used by"| Reporting
    WorkRouter -->|"accessed by"| UI
```

Sources: [src/zvt/tag/tag_service.py](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py), [src/zvt/rest/work.py](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py)

## Tag System Architecture

The Tag System uses a hierarchical approach to categorize stocks with three levels of tags:

1. **Main Tags**: Primary categorization, often aligned with industry sectors
2. **Sub Tags**: Secondary categorization, often based on business concepts or themes
3. **Hidden Tags**: Additional attributes that can be activated as needed

Each stock is assigned one main tag, one sub tag, and can have multiple hidden tags activated.

```mermaid
classDiagram
    class MainTagInfo {
        +String tag
        +String tag_reason
    }
    
    class SubTagInfo {
        +String tag
        +String tag_reason
    }
    
    class HiddenTagInfo {
        +String tag
        +String tag_reason
    }
    
    class IndustryInfo {
        +String industry_name
        +String description
        +String main_tag
    }
    
    class StockTags {
        +String entity_id
        +String main_tag
        +String main_tag_reason
        +Dict main_tags
        +String sub_tag
        +String sub_tag_reason
        +Dict sub_tags
        +Dict active_hidden_tags
        +Dict hidden_tags
        +Boolean set_by_user
    }
    
    IndustryInfo "1" --> "1" MainTagInfo: maps to
    MainTagInfo "1" --> "*" SubTagInfo: relates to
    MainTagInfo "1" <-- "1" StockTags: has main tag
    SubTagInfo "1" <-- "1" StockTags: has sub tag
    HiddenTagInfo "*" <-- "1" StockTags: has hidden tags
```

Sources: [src/zvt/tag/tag_models.py:12-47](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_models.py#L12-L47), [src/zvt/tag/tag_service.py:44-120](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L44-L120)

### Tag Relationships

Main tags and sub tags have defined relationships:

1. **Industry to Main Tag**: Industries from external data providers are mapped to main tags
2. **Main Tag to Sub Tag**: Each main tag can have multiple related sub tags

The system maintains these relationships to ensure consistency when tags are applied to stocks.

```mermaid
graph TD
    subgraph "External Data"
        Industry["Industry Categories"]
    end
    
    subgraph "Tag System"
        MainTag["Main Tags"]
        SubTag["Sub Tags"]
        HiddenTag["Hidden Tags"]
    end
    
    subgraph "Tag Application"
        Stock["Stock"]
        StockPool["Stock Pool"]
    end
    
    Industry -->|"build_main_tag_industry_relation"| MainTag
    MainTag -->|"build_main_tag_sub_tag_relation"| SubTag
    
    Stock -->|"has one"| MainTag
    Stock -->|"has one"| SubTag
    Stock -->|"has many"| HiddenTag
    
    MainTag & SubTag & HiddenTag -->|"filter into"| StockPool
```

Sources: [src/zvt/tag/tag_service.py:252-269](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L252-L269), [src/zvt/rest/work.py:108-126](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L108-L126)

### Tag Management Functions

The system provides several functions for managing tags:

| Function | Description |
|----------|-------------|
| `build_tag_info` | Creates tag information for main, sub, or hidden tags |
| `build_stock_tags` | Applies tags to a specific stock |
| `batch_set_stock_tags` | Applies the same tag to multiple stocks |
| `build_default_main_tag` | Automatically builds main tags based on industry |
| `build_default_sub_tags` | Automatically builds sub tags based on concepts |
| `refresh_main_tag_by_sub_tag` | Updates main tag based on the sub tag |
| `activate_sub_tags` | Activates specific sub tags for stocks |

Sources: [src/zvt/tag/tag_service.py:137-262](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L137-L262), [src/zvt/tag/tag_service.py:339-454](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L339-L454)

## Stock Pool System Architecture

The Stock Pool System manages collections of stocks based on various criteria, including tags. Stock pools are used for analysis, trading strategy development, and reporting.

```mermaid
classDiagram
    class StockPoolInfo {
        +String stock_pool_name
        +StockPoolType stock_pool_type
    }
    
    class StockPools {
        +String stock_pool_name
        +List[String] entity_ids
        +Timestamp timestamp
    }
    
    class TagStats {
        +String stock_pool_name
        +String main_tag
        +Integer entity_count
        +Float turnover
        +Integer position
        +Boolean is_main_line
        +Integer main_line_continuous_days
        +List[String] entity_ids
    }
    
    StockPoolInfo "1" --> "1..*" StockPools: defines
    StockPools "1" --> "1..*" TagStats: analyzed by
```

Sources: [src/zvt/tag/tag_models.py:139-178](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_models.py#L139-L178), [src/zvt/tag/tag_service.py:505-573](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L573)

### Stock Pool Types

Stock pools can be categorized into two types:

1. **System Pools**: Automatically generated based on system criteria
   - Examples: "main_line" (main trend stocks), "vol_up" (volume breakthrough)
2. **Custom Pools**: Created by users for specific purposes
   - Examples: Watchlists, sector-specific pools, strategy-specific pools

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124), [src/zvt/rest/work.py:51-70](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L51-L70)

### Stock Pool Management

The system provides functions for creating and managing stock pools:

```mermaid
flowchart TD
    A["build_stock_pool_info"]
    B["build_stock_pool"]
    C["build_stock_pool_tag_stats"]
    D["query_stock_tag_stats"]
    E["build_system_stock_pools"]
    
    A -->|"Creates pool metadata"| B
    B -->|"Adds stocks to pool"| C
    C -->|"Analyzes tag distribution"| D
    E -->|"Creates system pools"| B
```

Sources: [src/zvt/tag/tag_service.py:505-648](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L648), [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124)

## Rest API Integration

The tag and stock pool system is exposed through REST API endpoints in the `work_router`:

| Endpoint | Function | Description |
|----------|----------|-------------|
| `/api/work/create_stock_pool_info` | `create_stock_pool_info` | Creates stock pool metadata |
| `/api/work/create_stock_pools` | `create_stock_pools` | Creates a stock pool with stocks |
| `/api/work/get_stock_pools` | `get_stock_pools` | Retrieves stock pool data |
| `/api/work/del_stock_pool` | `del_stock_pool` | Deletes a stock pool |
| `/api/work/get_main_tag_info` | `get_main_tag_info` | Gets available main tags |
| `/api/work/get_sub_tag_info` | `get_sub_tag_info` | Gets available sub tags |
| `/api/work/get_hidden_tag_info` | `get_hidden_tag_info` | Gets available hidden tags |
| `/api/work/set_stock_tags` | `set_stock_tags` | Sets tags for a stock |
| `/api/work/batch_set_stock_tags` | `batch_set_stock_tags` | Sets tags for multiple stocks |
| `/api/work/query_stock_tag_stats` | `query_stock_tag_stats` | Gets tag statistics for a pool |

These endpoints enable the web UI to interact with the tag and stock pool system.

Sources: [src/zvt/rest/work.py:44-273](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L44-L273), [src/zvt/zvt_server.py:36-39](https://github.com/zvtvz/zvt/blob/master/src/zvt/zvt_server.py#L36-L39)

## Integration with Trading System

The tag and stock pool system integrates with the trading system in several ways:

1. **Stock Selection**: Stock pools provide filtered universes for trading strategies
2. **Tag-Based Trading**: Tags are used to identify stocks with specific characteristics
3. **Quote Analysis**: The system can analyze quote data by tag categories

```mermaid
flowchart TD
    A["Stock Pools"]
    B["Tag Statistics"]
    C["Trading System"]
    D["Query Stock Quotes"]
    E["Query Tag Quotes"]
    F["Build Trading Plan"]
    
    A -->|"provides universe"| C
    B -->|"provides insights"| C
    C -->|"query_stock_quotes"| D
    C -->|"query_tag_quotes"| E
    C -->|"build_trading_plan"| F
```

Key trading service functions that use the tag system:

- `query_tag_quotes`: Gets quotes for stocks with specific tags in a pool
- `query_stock_quotes`: Gets quotes for stocks in a pool with tag filtering
- `cal_tag_quote_stats`: Calculates quote statistics by tag category

Sources: [src/zvt/trading/trading_service.py:288-329](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L288-L329), [src/zvt/trading/trading_service.py:331-399](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L331-L399)

## System Initialization and Maintenance

The tag and stock pool system requires initialization and regular maintenance:

### Initialization

The initialization process sets up the base tag and pool structures:

```mermaid
flowchart TD
    A["init_tag_system.py"]
    B["build_initial_industry_info"]
    C["build_initial_main_tag_info"]
    D["build_initial_sub_tag_info"]
    E["build_initial_stock_pool_info"]
    F["build_default_main_tag"]
    G["build_default_sub_tags"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [src/zvt/tasks/init_tag_system.py:12-29](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/init_tag_system.py#L12-L29)

### Scheduled Maintenance

The system is regularly updated to reflect market changes:

```mermaid
flowchart TD
    A["stock_pool_runner.py"]
    B["record_stock_data"]
    C["compute_top_stocks"]
    D["build_system_stock_pools"]
    E["build_stock_pool_tag_stats"]
    
    A -->|"daily 16:00"| B
    B --> C
    C --> D
    D --> E
```

Sources: [src/zvt/tasks/stock_pool_runner.py:115-132](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L132)

## Real-time Market Integration

The system also integrates with real-time market data for intraday tag-based analysis:

```mermaid
flowchart TD
    A["qmt_tick_runner.py"]
    B["record_tick"]
    C["tick_to_quote"]
    D["StockQuote"]
    E["build_stock_pool_and_tag_stats"]
    F["today_shoot_runner.py"]
    G["get_shoot_today"]
    
    A -->|"9:18 daily"| B
    B --> C
    C -->|"updates"| D
    F -->|"detects anomalies"| G
    G --> E
```

The system can detect market anomalies in real-time and automatically create stock pools for stocks with unusual movements.

Sources: [src/zvt/tasks/qmt_tick_runner.py:5-13](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/qmt_tick_runner.py#L5-L13), [src/zvt/broker/qmt/qmt_quote.py:190-290](https://github.com/zvtvz/zvt/blob/master/src/zvt/broker/qmt/qmt_quote.py#L190-L290), [src/zvt/tasks/today_shoot_runner.py:22-55](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/today_shoot_runner.py#L22-L55)

## Common Workflows

### Adding Tags to Stocks

1. Get available tag options:
   ```python
   tag_options = get_stock_tag_options(entity_id="stock_sz_000001")
   ```

2. Set tags for a stock:
   ```python
   set_stock_tags_model = SetStockTagsModel(
       entity_id="stock_sz_000001",
       main_tag="科技",
       main_tag_reason="主营业务为技术服务",
       sub_tag="人工智能",
       sub_tag_reason="有AI相关业务",
       active_hidden_tags={"成长": "收入增长超过30%"}
   )
   build_stock_tags(set_stock_tags_model, timestamp=now_pd_timestamp(), set_by_user=True)
   ```

3. Set the same tag for multiple stocks:
   ```python
   batch_set_stock_tags_model = BatchSetStockTagsModel(
       entity_ids=["stock_sz_000001", "stock_sz_000002"],
       tag="人工智能",
       tag_reason="AI业务",
       tag_type=TagType.sub_tag
   )
   batch_set_stock_tags(batch_set_stock_tags_model)
   ```

Sources: [src/zvt/tag/tag_service.py:62-224](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L62-L224), [src/zvt/tag/tag_service.py:272-336](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L272-L336)

### Creating and Using Stock Pools

1. Create a stock pool:
   ```python
   create_stock_pool_info_model = CreateStockPoolInfoModel(
       stock_pool_type=StockPoolType.custom,
       stock_pool_name="my_watchlist"
   )
   build_stock_pool_info(create_stock_pool_info_model, timestamp=current_date())
   
   create_stock_pools_model = CreateStockPoolsModel(
       stock_pool_name="my_watchlist",
       entity_ids=["stock_sz_000001", "stock_sz_000002"],
       insert_mode=InsertMode.overwrite
   )
   build_stock_pool(create_stock_pools_model, target_date=current_date())
   ```

2. Query tag statistics for a stock pool:
   ```python
   query_model = QueryStockTagStatsModel(
       stock_pool_name="my_watchlist",
       query_type=TagStatsQueryType.details
   )
   stats = query_stock_tag_stats(query_model)
   ```

3. Use the pool in trading:
   ```python
   quote_model = QueryTagQuoteModel(
       stock_pool_name="my_watchlist",
       main_tags=["科技", "消费"]
   )
   quotes = query_tag_quotes(quote_model)
   ```

Sources: [src/zvt/tag/tag_service.py:505-648](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L648), [src/zvt/trading/trading_service.py:288-399](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L288-L399)

### System-Generated Stock Pools

The system automatically generates several stock pools:

1. **Main Line Stocks**: Stocks showing strong trend following characteristics
2. **Volume Up Stocks**: Stocks with significant volume increases
3. **Limit Up Stocks**: Stocks that hit their daily price limit
4. **Top Performing Stocks**: Stocks with the best performance over different periods

These pools are generated daily after market close and are available for trading strategies the next day.

```python
# Example of system pool generation
compute_top_stocks()  # Calculate top performing and volume up stocks
build_system_stock_pools()  # Build system stock pools
build_stock_pool_tag_stats(stock_pool_name="main_line", force_rebuild_latest=True)
```

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124), [src/zvt/factors/top_stocks.py:154-236](https://github.com/zvtvz/zvt/blob/master/src/zvt/factors/top_stocks.py#L154-L236)

## Conclusion

The Tagging and Stock Pool System provides powerful capabilities for organizing, filtering, and analyzing stocks in the Chinese market. It serves as a foundation for trading strategies, reporting, and market analysis within the ZVT framework. The hierarchical tag structure and flexible stock pool management enable both systematic and discretionary approaches to trading and investment.

---

