<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 5 Web Interface and Visualization · fetched 2026-11-12 -->

# Web Interface and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/12.jpg](img/12.jpg)
- [img/13.jpg](img/13.jpg)
- [instock/core/kline/visualization.py](instock/core/kline/visualization.py)
- [instock/web/dataIndicatorsHandler.py](instock/web/dataIndicatorsHandler.py)
- [instock/web/templates/stock_web.html](instock/web/templates/stock_web.html)

</details>



This document covers the comprehensive web-based interface system that provides interactive data visualization, analysis tools, and user interaction capabilities for the InStock quantitative investment platform. The web interface serves as the primary user-facing component, delivering real-time stock data, technical analysis charts, and portfolio management tools through a modern browser-based application.

For information about the underlying web application architecture and request handling, see [Web Application Architecture](#5.1). For details about interactive data tables and spreadsheet functionality, see [Interactive Data Tables and Spreadsheets](#5.2). For technical charting and visualization components, see [K-line Charts and Technical Visualization](#5.3).

## System Architecture Overview

The web interface operates as a multi-layered system built on Tornado web server, integrating sophisticated data visualization libraries and providing responsive user interactions.

```mermaid
graph TB
    subgraph "Client Browser"
        Browser["Web Browser"]
        ClientJS["Client-side JavaScript<br/>jQuery, Bootstrap, Bokeh"]
        SpreadJS["SpreadJS Components<br/>Interactive Tables"]
    end
    
    subgraph "Tornado Web Server"
        WebService["web_service.py<br/>Main Server Entry"]
        
        subgraph "Request Handlers"
            DataIndicators["dataIndicatorsHandler.py<br/>GetDataIndicatorsHandler<br/>SaveCollectHandler"]
            BaseHandler["base.py<br/>BaseHandler"]
        end
        
        subgraph "Templates & Assets"
            StockWebHTML["stock_web.html<br/>Main Data Interface"]
            StockIndicatorsHTML["stock_indicators.html<br/>Chart Interface"]
            StaticFiles["Static Assets<br/>CSS, JS, Images"]
        end
    end
    
    subgraph "Visualization Engine"
        VisualizationPy["visualization.py<br/>get_plot_kline()"]
        BokehCharts["Bokeh Components<br/>K-line, Volume, Indicators"]
        CustomJS["cyq.js<br/>Chip Distribution Logic"]
    end
    
    subgraph "Data Layer"
        StockFetch["stockfetch.py<br/>Data Retrieval"]
        Database[(MySQL Database<br/>Stock Data)]
    end
    
    Browser --> WebService
    WebService --> DataIndicators
    DataIndicators --> BaseHandler
    
    DataIndicators --> StockWebHTML
    DataIndicators --> StockIndicatorsHTML
    StockWebHTML --> SpreadJS
    StockIndicatorsHTML --> VisualizationPy
    
    VisualizationPy --> BokehCharts
    VisualizationPy --> CustomJS
    BokehCharts --> ClientJS
    
    DataIndicators --> StockFetch
    StockFetch --> Database
    
    StaticFiles --> Browser
```

Sources: [instock/web/dataIndicatorsHandler.py:1-66](), [instock/core/kline/visualization.py:1-275](), [instock/web/templates/stock_web.html:1-217]()

## Core Web Components

The web interface consists of three primary functional components that work together to deliver a comprehensive user experience.

### Request Handler Architecture

```mermaid
graph LR
    subgraph "Handler Inheritance"
        BaseHandler["webBase.BaseHandler<br/>Base Functionality"]
        GetDataIndicators["GetDataIndicatorsHandler<br/>Chart Data Requests"]
        SaveCollect["SaveCollectHandler<br/>Watchlist Management"]
    end
    
    subgraph "Request Processing"
        GetMethod["get() method<br/>@gen.coroutine"]
        ParamExtraction["Parameter Extraction<br/>code, date, name"]
        DataFetching["Data Fetching<br/>stf.fetch_stock_hist()"]
        ChartGeneration["Chart Generation<br/>vis.get_plot_kline()"]
    end
    
    subgraph "Response Generation"
        TemplateRender["Template Rendering<br/>stock_indicators.html"]
        JSONResponse["JSON Response<br/>Watchlist Updates"]
    end
    
    BaseHandler --> GetDataIndicators
    BaseHandler --> SaveCollect
    
    GetDataIndicators --> GetMethod
    GetMethod --> ParamExtraction
    ParamExtraction --> DataFetching
    DataFetching --> ChartGeneration
    ChartGeneration --> TemplateRender
    
    SaveCollect --> JSONResponse
```

Sources: [instock/web/dataIndicatorsHandler.py:16-41](), [instock/web/dataIndicatorsHandler.py:44-66]()

### Data Table Interface Components

The main data interface uses SpreadJS to provide Excel-like functionality for stock data manipulation and analysis.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `GC.Spread.Sheets.Workbook` | Main spreadsheet container | Sheet management, data binding |
| `TableSheet` | Data table implementation | Filtering, sorting, hyperlinks |
| `StatusBar` | User feedback and metrics | Record counts, current position |
| `DataManager` | Data source management | Remote API integration, schema definition |
| `HyperLink` | Interactive navigation | Stock detail page integration |

```mermaid
graph TD
    subgraph "SpreadJS Components"
        Workbook["GC.Spread.Sheets.Workbook<br/>Main Container"]
        TableSheet["TableSheet<br/>Data Display"]
        DataManager["DataManager<br/>API Integration"]
        StatusBar["StatusBar<br/>User Feedback"]
    end
    
    subgraph "Data Flow"
        APIEndpoint["/instock/api_data<br/>Data API"]
        RemoteRead["Remote Read Configuration<br/>URL Parameters"]
        SchemaConfig["Schema Configuration<br/>Date Field Mapping"]
    end
    
    subgraph "User Interactions"
        DatePicker["Date Picker<br/>Bootstrap Datepicker"]
        FilterControls["Filter Controls<br/>Row Filtering"]
        ExcelExport["Excel Export<br/>GC.Spread.Excel.IO"]
    end
    
    Workbook --> TableSheet
    TableSheet --> DataManager
    DataManager --> APIEndpoint
    APIEndpoint --> RemoteRead
    RemoteRead --> SchemaConfig
    
    StatusBar --> Workbook
    DatePicker --> DataManager
    FilterControls --> TableSheet
    ExcelExport --> Workbook
```

Sources: [instock/web/templates/stock_web.html:39-87](), [instock/web/templates/stock_web.html:143-183]()

## Visualization System Architecture

The visualization system centers around Bokeh-based charting with extensive customization for financial data display.

### Chart Generation Pipeline

```mermaid
graph TB
    subgraph "Data Preparation"
        InputData["Stock DataFrame<br/>OHLCV + Indicators"]
        DataProcessing["Data Processing<br/>get_indicators()<br/>get_pattern_recognitions()"]
        DataSource["ColumnDataSource<br/>Bokeh Data Binding"]
    end
    
    subgraph "Chart Components"
        KlineChart["p_kline Figure<br/>Candlestick + Moving Averages"]
        VolumeChart["p_volume Figure<br/>Volume Bars + Volume MA"]
        CYQChart["p_cyq Figure<br/>Chip Distribution"]
        IndicatorCharts["p_indicator Figures<br/>MACD, RSI, KDJ, etc."]
    end
    
    subgraph "Interactive Elements"
        PatternLabels["Pattern Labels<br/>LabelSet Components"]
        CheckboxControls["CheckboxGroup<br/>Pattern Visibility"]
        HoverTools["HoverTool<br/>Data Inspection"]
        CrosshairTool["CrosshairTool<br/>Price Tracking"]
    end
    
    subgraph "Custom Features"
        CYQCallback["CustomJS Callback<br/>cyq.js Integration"]
        AttentionButton["Attention Button<br/>Watchlist Management"]
        ExternalLinks["External Links<br/>Eastmoney Integration"]
    end
    
    InputData --> DataProcessing
    DataProcessing --> DataSource
    DataSource --> KlineChart
    DataSource --> VolumeChart
    DataSource --> CYQChart
    DataSource --> IndicatorCharts
    
    DataSource --> PatternLabels
    PatternLabels --> CheckboxControls
    KlineChart --> HoverTools
    KlineChart --> CrosshairTool
    
    CYQChart --> CYQCallback
    KlineChart --> AttentionButton
    KlineChart --> ExternalLinks
```

Sources: [instock/core/kline/visualization.py:29-275]()

### Technical Indicator Integration

The system supports a comprehensive range of technical indicators organized through a tabbed interface.

```mermaid
graph LR
    subgraph "Indicator Categories"
        MovingAverages["Moving Averages<br/>MA10, MA20, MA50, MA200"]
        Oscillators["Oscillators<br/>MACD, RSI, KDJ"]
        VolumeIndicators["Volume Indicators<br/>VOL_5, VOL_10"]
        CustomIndicators["Custom Indicators<br/>CYQ, Pattern Recognition"]
    end
    
    subgraph "Rendering Methods"
        LineCharts["Line Charts<br/>p_indicator.line()"]
        BarCharts["Bar Charts<br/>p_indicator.vbar()"]
        AreaCharts["Area Charts<br/>p_cyq.varea()"]
        LabelOverlays["Label Overlays<br/>LabelSet Components"]
    end
    
    subgraph "Configuration"
        IndicatorDic["indicators_dic<br/>Configuration Array"]
        ColorPalette["Spectral11<br/>Color Palette"]
        TabPanels["TabPanel<br/>Indicator Organization"]
    end
    
    MovingAverages --> LineCharts
    Oscillators --> LineCharts
    VolumeIndicators --> BarCharts
    CustomIndicators --> AreaCharts
    CustomIndicators --> LabelOverlays
    
    IndicatorDic --> TabPanels
    ColorPalette --> LineCharts
    TabPanels --> LineCharts
```

Sources: [instock/core/kline/visualization.py:189-216](), [instock/core/kline/visualization.py:66-77]()

## Integration Points and Data Flow

The web interface integrates with multiple system components to provide a cohesive user experience.

### Data Retrieval and Processing Flow

```mermaid
sequenceDiagram
    participant Browser
    participant DataIndicatorsHandler
    participant StockFetch
    participant IndicatorCalculator
    participant PatternRecognition
    participant VisualizationEngine
    participant Database
    
    Browser->>DataIndicatorsHandler: GET /instock/data/indicators?code=XXX&date=YYYY-MM-DD
    DataIndicatorsHandler->>StockFetch: fetch_stock_hist() or fetch_etf_hist()
    StockFetch->>Database: Query historical data
    Database-->>StockFetch: OHLCV data
    StockFetch-->>DataIndicatorsHandler: Stock DataFrame
    
    DataIndicatorsHandler->>VisualizationEngine: get_plot_kline(code, stock, date, name)
    VisualizationEngine->>IndicatorCalculator: get_indicators(stock, date, threshold=360)
    IndicatorCalculator-->>VisualizationEngine: Enhanced DataFrame with indicators
    
    VisualizationEngine->>PatternRecognition: get_pattern_recognitions(data, columns, threshold=120)
    PatternRecognition-->>VisualizationEngine: DataFrame with pattern signals
    
    VisualizationEngine-->>DataIndicatorsHandler: {"script": bokeh_script, "div": bokeh_div}
    DataIndicatorsHandler-->>Browser: Rendered stock_indicators.html with charts
```

Sources: [instock/web/dataIndicatorsHandler.py:17-41](), [instock/core/kline/visualization.py:29-45]()

### Watchlist Management Integration

```mermaid
graph LR
    subgraph "Client Actions"
        AttentionButton["Attention Button<br/>onclick='attention(code,this)'"]
        ClientJS["Client JavaScript<br/>AJAX Request"]
    end
    
    subgraph "Server Processing"
        SaveCollectHandler["SaveCollectHandler<br/>GET /instock/save_collect"]
        DatabaseQuery["Database Operations<br/>INSERT/DELETE CN_STOCK_ATTENTION"]
    end
    
    subgraph "Database Schema"
        AttentionTable["CN_STOCK_ATTENTION<br/>datetime, code"]
        ExistsCheck["EXISTS Query<br/>Check Current Status"]
    end
    
    AttentionButton --> ClientJS
    ClientJS --> SaveCollectHandler
    SaveCollectHandler --> ExistsCheck
    ExistsCheck --> AttentionTable
    SaveCollectHandler --> DatabaseQuery
    DatabaseQuery --> AttentionTable
```

Sources: [instock/web/dataIndicatorsHandler.py:44-66](), [instock/core/kline/visualization.py:217-237]()

The web interface system provides a sophisticated platform for financial data analysis, combining modern web technologies with specialized financial visualization components to deliver professional-grade tools for quantitative investment analysis.

---

