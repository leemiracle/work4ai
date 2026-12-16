<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 12 ERP Module · fetched 2026-11-17 -->

# ERP Module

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



The ERP (Enterprise Resource Planning) module provides a comprehensive suite for managing core business operations, including procurement, sales, inventory, and financial accounting. It is designed to streamline the flow of information between all business functions and manage connections to outside stakeholders.

## 12.1 Purchase and Sales Order Management

The order management system handles the full lifecycle of commercial transactions. It manages the procurement process from initial purchase orders to receipt and potential returns, as well as the sales side from customer orders to outbound delivery.

The system utilizes standardized service patterns for these operations. For example, business logic is encapsulated in service implementations like `MesWmBarcodeServiceImpl` [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java:30-30](), which manages the identification of goods throughout the supply chain.

### Key Workflows
*   **Procurement**: Tracks purchase orders, manages the receipt of goods into warehouses, and handles vendor returns.
*   **Sales**: Manages customer orders, coordinates the outbound shipping process, and processes customer returns.

For technical details on order states and service methods, see [Purchase and Sales Order Management](#12.1).

### Order Logic Mapping
The following diagram illustrates the relationship between business concepts and the code entities responsible for managing order flows.

**Order Management Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Purchase Order"]
        B["Sales Order"]
        C["Goods Receipt"]
        D["Barcode Tracking"]
    end

    subgraph "Code Entity Space"
        E["MesBizTypeConstants.WM_ITEM_RECEIPT_IN"]
        F["MesBizTypeConstants.WM_PRODUCT_SALES"]
        G["MesWmBarcodeService"]
        H["MesWmBarcodeMapper"]
    end

    A --- E
    B --- F
    C --- E
    D --- G
    G --- H
```
**Sources:**
* [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java:33-41]()
* [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java:30-33]()

---

## 12.2 Inventory and Financial Management

The Inventory and Financial sub-module provides granular control over physical assets and their monetary representations. It integrates warehouse management with financial accounting to ensure that physical stock movements are reflected in the company's ledger.

### Inventory Control
Inventory is managed through specific business types defined in `MesBizTypeConstants`, such as `WM_STOCK` (106) for current levels and `WM_TRANSACTION` (108) for movement history [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java:29-31](). The system supports complex warehouse hierarchies including Warehouses, Locations, and Storage Areas [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java:25-27]().

### Financial Integration
The financial component tracks payments and receipts associated with ERP transactions. It leverages the underlying `yudao-module-pay` infrastructure for payment processing [yudao-module-pay/src/main/java/cn/iocoder/yudao/module/pay/service/order/PayOrderServiceImpl.java:28-28]().

For details on warehouse configuration and financial account mapping, see [Inventory and Financial Management](#12.2).

### Inventory and Finance Architecture
The following diagram bridges the gap between physical inventory operations and their technical implementation in the ERP module.

**Inventory Technical Mapping**
```mermaid
graph LR
    subgraph "Inventory Operations"
        "Stock Check"
        "Warehouse Move"
        "Batch Tracking"
        "SN Management"
    end

    subgraph "System Implementation"
        "MesBizTypeConstants.WM_STOCK"
        "MesBizTypeConstants.WM_TRANSFER_OUT"
        "MesBizTypeConstants.WM_BATCH"
        "MesWmSnServiceImpl"
    end

    "Stock Check" --> "MesBizTypeConstants.WM_STOCK"
    "Warehouse Move" --> "MesBizTypeConstants.WM_TRANSFER_OUT"
    "Batch Tracking" --> "MesBizTypeConstants.WM_BATCH"
    "SN Management" --> "MesWmSnServiceImpl"
```
**Sources:**
* [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java:29-35]()
* [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java:36-36]()

---

## Module Utilities

The ERP module utilizes several framework-level utilities for data processing and reporting:
*   **Excel Export**: Standardized reporting using `ExcelUtils` [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java:20-20]() and `SelectSheetWriteHandler` [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/SelectSheetWriteHandler.java:39-39]() for generating complex spreadsheets with dropdown selections.
*   **Database Schema**: Core tables are defined across multiple supported databases including MySQL [sql/mysql/ruoyi-vue-pro.sql:24-52]() and PostgreSQL [sql/postgresql/ruoyi-vue-pro.sql:34-60]().

**Sources:**
* [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/util/ExcelUtils.java:20-45]()
* [yudao-framework/yudao-spring-boot-starter-excel/src/main/java/cn/iocoder/yudao/framework/excel/core/handler/SelectSheetWriteHandler.java:39-57]()
* [sql/mysql/ruoyi-vue-pro.sql:24-52]()

---

