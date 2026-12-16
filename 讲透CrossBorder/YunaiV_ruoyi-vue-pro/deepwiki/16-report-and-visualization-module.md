<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 16 Report and Visualization Module · fetched 2026-11-17 -->

# Report and Visualization Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/dm/ruoyi-vue-pro-dm8.sql](sql/dm/ruoyi-vue-pro-dm8.sql)
- [sql/kingbase/ruoyi-vue-pro.sql](sql/kingbase/ruoyi-vue-pro.sql)
- [sql/mysql/ruoyi-vue-pro.sql](sql/mysql/ruoyi-vue-pro.sql)
- [sql/opengauss/ruoyi-vue-pro.sql](sql/opengauss/ruoyi-vue-pro.sql)
- [sql/oracle/ruoyi-vue-pro.sql](sql/oracle/ruoyi-vue-pro.sql)
- [sql/postgresql/ruoyi-vue-pro.sql](sql/postgresql/ruoyi-vue-pro.sql)
- [sql/sqlserver/ruoyi-vue-pro.sql](sql/sqlserver/ruoyi-vue-pro.sql)
- [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/ColumnWidthMatchStyleStrategy.java](yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/ColumnWidthMatchStyleStrategy.java)
- [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/SelectSheetWriteHandler.java](yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/SelectSheetWriteHandler.java)
- [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java](yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java)
- [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/package-info.java](yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/package-info.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/convert/aftersale/AfterSaleConvert.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/convert/aftersale/AfterSaleConvert.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/convert/order/TradeOrderConvert.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/convert/order/TradeOrderConvert.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/aftersale/AfterSaleServiceImpl.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/aftersale/AfterSaleServiceImpl.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/brokerage/BrokerageWithdrawServiceImpl.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/brokerage/BrokerageWithdrawServiceImpl.java)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/order/TradeOrderUpdateServiceImpl.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/service/order/TradeOrderUpdateServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java)
- [yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/controller/admin/message/vo/message/MpMessagePageReqVO.java](yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/controller/admin/message/vo/message/MpMessagePageReqVO.java)
- [yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/mysql/message/MpMessageMapper.java](yudao-module-mp/src/main/java/cn/iocoder/yudao/module/mp/dal/mysql/message/MpMessageMapper.java)
- [yudao-module-pay/pom.xml](yudao-module-pay/pom.xml)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/order/dto/PayOrderCreateReqDTO.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/order/dto/PayOrderCreateReqDTO.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/refund/dto/PayRefundCreateReqDTO.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/refund/dto/PayRefundCreateReqDTO.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/transfer/dto/PayTransferCreateReqDTO.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/api/transfer/dto/PayTransferCreateReqDTO.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/controller/admin/demo/PayDemoWithdrawController.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/controller/admin/demo/PayDemoWithdrawController.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/controller/app/order/AppPayOrderController.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/controller/app/order/AppPayOrderController.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/convert/order/PayOrderConvert.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/convert/order/PayOrderConvert.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/mysql/order/PayOrderMapper.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/dal/mysql/order/PayOrderMapper.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/framework/pay/core/client/impl/alipay/AbstractAlipayPayClient.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/framework/pay/core/client/impl/alipay/AbstractAlipayPayClient.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/service/order/PayOrderService.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/service/order/PayOrderService.java)
- [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/service/order/PayOrderServiceImpl.java](yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/service/order/PayOrderServiceImpl.java)

</details>



The Report and Visualization Module provides the system with robust data analysis and presentation capabilities. It integrates two primary third-party tools to cover different reporting needs: **GoView** for high-impact, real-time data visualization dashboards, and **JimuReport** (积木报表) for complex, low-code document and spreadsheet reporting.

## Overview

This module bridges the gap between raw database records and actionable business intelligence. It allows administrators to design visual layouts, configure data sources via SQL, and embed these reports directly into the management console.

### System Integration Map

The following diagram illustrates how the reporting engines interact with the core system components.

**Reporting Engine Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Dashboard Design"
        "Report Templates"
        "Data Sources"
    end

    subgraph "Code Entity Space"
        GOVIEW["GoView (Visualization)"]
        JIMU["JimuReport (Low-code Reports)"]
        SQL["SQL Queries / API"]
        AUTH["Security Framework"]
        
        GOVIEW -->|Fetches Data| SQL
        JIMU -->|Fetches Data| SQL
        SQL --> DB[("Database (MySQL/PG/Oracle)")]
        
        JIMU -.->|Uses| AUTH
    end

    "Dashboard Design" --> GOVIEW
    "Report Templates" --> JIMU
    "Data Sources" --> SQL
```

Sources: [sql/mysql/ruoyi-vue-pro.sql:1-52](), [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java:20-45]()

---

## Key Components

### GoView Data Visualization
GoView is an open-source, drag-and-drop visualization platform. In this module, it is used to create "Large Screen" (大屏) displays. Users can drag components (charts, maps, indicators) onto a canvas and bind them to backend data sources.

*   **Project Management**: Organize dashboards into projects with specific access controls.
*   **Data Binding**: Supports direct SQL execution or HTTP API calls to populate chart data.
*   **Real-time Updates**: Configurable refresh intervals for live monitoring.

For details, see [GoView Data Visualization](#16.1).

### JimuReport Integration
JimuReport (积木报表) is a low-code tool similar to Excel, designed for creating complex printable reports, invoices, and data statements.

*   **Designer**: A web-based spreadsheet interface for designing layouts without coding.
*   **Token Security**: Integrated with the system's security framework to ensure only authorized users can view or edit reports.
*   **Multi-Format Export**: Supports exporting reports to PDF, Excel, and image formats.

For details, see [JimuReport Integration](#16.2).

---

## Data Flow and Entities

The module interacts with the infrastructure and system layers to retrieve data and manage permissions.

**Report Execution Flow**
```mermaid
sequenceDiagram
    participant User as "Admin User"
    participant Engine as "Report Engine (Jimu/GoView)"
    participant Context as "Security Context"
    participant DB as "Database (infra_api_access_log, etc)"

    User->>Engine: Open Report
    Engine->>Context: Validate Token/Permissions
    Context-->>Engine: Authorized
    Engine->>DB: Execute SQL Query
    DB-->>Engine: ResultSet
    Engine->>User: Rendered Visualization/Report
```

### Database Support
The reporting module leverages the system's multi-database support, allowing reports to be generated from various data sources including:
*   **MySQL**: [sql/mysql/ruoyi-vue-pro.sql:1-52]()
*   **PostgreSQL**: [sql/postgresql/ruoyi-vue-pro.sql:31-60]()
*   **Oracle**: [sql/oracle/ruoyi-vue-pro.sql:13-41]()
*   **SQL Server**: [sql/sqlserver/ruoyi-vue-pro.sql:38-68]()
*   **DM8 / KingBase / OpenGauss**: [sql/dm/ruoyi-vue-pro-dm8.sql:13-41](), [sql/kingbase/ruoyi-vue-pro.sql:31-60]()

Sources: [sql/mysql/ruoyi-vue-pro.sql:21-52](), [sql/postgresql/ruoyi-vue-pro.sql:31-60](), [sql/oracle/ruoyi-vue-pro.sql:13-41](), [sql/sqlserver/ruoyi-vue-pro.sql:38-68](), [sql/dm/ruoyi-vue-pro-dm8.sql:13-41]()

---

## Related Modules
*   **Infrastructure Module**: Provides the underlying database connections and logging (e.g., `infra_api_access_log`) that reports often analyze. [sql/mysql/ruoyi-vue-pro.sql:24-52]()
*   **Excel Starter**: While the visualization module handles dashboards, the `yudao-spring-boot-starter-excel` handles standard data exports using `FastExcelFactory`. [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java:33-45]()

---

