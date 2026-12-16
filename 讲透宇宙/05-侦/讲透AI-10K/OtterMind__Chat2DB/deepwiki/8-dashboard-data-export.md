<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 8 Dashboard & Data Export · fetched 2026-11-19 -->

# Dashboard & Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/i18n/en-us/dashboard.ts](chat2db-client/src/i18n/en-us/dashboard.ts)
- [chat2db-client/src/i18n/zh-cn/dashboard.ts](chat2db-client/src/i18n/zh-cn/dashboard.ts)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.less](chat2db-client/src/pages/main/dashboard/chart-item/index.less)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx](chat2db-client/src/pages/main/dashboard/chart-item/index.tsx)
- [chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx](chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx)
- [chat2db-client/src/pages/main/dashboard/index.tsx](chat2db-client/src/pages/main/dashboard/index.tsx)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java)

</details>



The **Dashboard and Data Export** systems in Chat2DB provide users with the ability to visualize query results through interactive charts and share database information via various export formats. The Dashboard system leverages **ECharts** for frontend visualization, while the export system handles both raw data extraction (DML) and schema documentation (DDL).

## Dashboard & Charts

The Dashboard feature allows users to organize multiple SQL-driven visualizations into a single view. Each visualization is encapsulated in a `ChartItem`, which maps a specific SQL query to a graphical representation like a Pie, Bar, or Line chart.

### Core Components
- **Dashboard Management**: The `DashboardController` handles the lifecycle of dashboard containers, including creation, deletion, and layout persistence [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java:1-50]().
- **Chart Items**: Individual charts are managed via `ChartController` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:35-37](). The frontend `ChartItem` component uses `ConsoleEditor` to define the SQL `ddl` and `sqlService.executeSql` to fetch data [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:12-14]().
- **Visualization**: Data is transformed from SQL result sets into ECharts-compatible formats using `handleSQLResult2ChartData` [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:20-30](). Supported types include `PieChart` [chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx:11-54](), Bar, and Line.

### Dashboard Architecture

The following diagram illustrates the flow from a SQL query defined in the UI to a rendered chart persisted in the database.

**Chart Creation and Rendering Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["Dashboard Page"] -- "contains" --> B["ChartItem Component"]
        B -- "SQL Editor" --> C["ConsoleEditor"]
        B -- "Execute SQL" --> D["sqlService.executeSql"]
        B -- "Render" --> E["ReactEcharts (Pie/Bar/Line)"]
    end

    subgraph "Backend (Spring Boot)"
        F["ChartController"] -- "CRUD" --> G["ChartService"]
        G -- "Persist" --> H["ChartMapper (MyBatis)"]
        H -- "Store" --> I[("H2/CHART Table")]
    end

    D -- "REST API" --> J["RdbDmlController"]
    C -- "Update Config" --> F
```
**Sources:** [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:121-151](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:81-85](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java:19-22]()

For details on chart types and the ECharts integration, see [Dashboard & Charts](#8.1).

---

## Data Export

Chat2DB supports exporting data at two levels: query results (DML) and database structures (DDL/Documentation).

### Export Capabilities
- **Query Results**: Users can export the output of any SQL execution. This is primarily handled by the `RdbDmlExportController`.
- **Database Documentation**: The `DatabaseExportService` generates comprehensive schema documentation. Supported formats typically include Excel, Markdown, HTML, and Word.
- **Configuration Import**: The `ConverterController` allows users to transition from other tools by importing connection configurations from Navicat or DBeaver.

### Export Entity Mapping

The system uses specific enums and models to manage export parameters.

| Entity / Enum | Role | Code Reference |
| :--- | :--- | :--- |
| `ChartDO` | Persistence model for chart metadata and SQL | [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java:22]() |
| `ChartCreateRequest` | API request body for new charts | [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java:11]() |
| `onExport2Image` | Frontend function to export charts as PNG | [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:196-218]() |

**Data Export Flow**
```mermaid
graph LR
    subgraph "User Action"
        U["Export Request"]
    end

    subgraph "Backend Services"
        CTRL["RdbDmlExportController / RdbDocController"]
        SRV["DatabaseExportService"]
        EXP["ExportTypeEnum (Excel/MD/HTML)"]
    end

    subgraph "Output"
        FILE["Generated Document / CSV"]
    end

    U --> CTRL
    CTRL --> SRV
    SRV --> EXP
    SRV --> FILE
```

For details on the export implementation and supported file formats, see [Data Export](#8.2).

---

## Child Pages
- [Dashboard & Charts](#8.1) — Deep dive into `ChartController`, `DashboardService`, and the `ECharts` frontend implementation.
- [Data Export](#8.2) — Technical details of `RdbDmlExportController`, `DatabaseExportService`, and cross-tool configuration converters.

---

