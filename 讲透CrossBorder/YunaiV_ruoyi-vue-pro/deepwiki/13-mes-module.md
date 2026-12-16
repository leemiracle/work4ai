<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 13 MES Module · fetched 2026-11-17 -->

# MES Module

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
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/MesWmMaterialStockController.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/MesWmMaterialStockController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockFreezeReqVO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockFreezeReqVO.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockListReqVO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockListReqVO.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockPageReqVO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockPageReqVO.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockRespVO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/materialstock/vo/MesWmMaterialStockRespVO.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/materialstock/MesWmMaterialStockDO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/dataobject/wm/materialstock/MesWmMaterialStockDO.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/materialstock/MesWmMaterialStockMapper.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/materialstock/MesWmMaterialStockMapper.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/transaction/MesWmTransactionMapper.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/transaction/MesWmTransactionMapper.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/ErrorCodeConstants.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/ErrorCodeConstants.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/MesWmReturnIssueTypeEnum.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/MesWmReturnIssueTypeEnum.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockService.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockService.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/productsales/MesWmProductSalesDetailServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/productsales/MesWmProductSalesDetailServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/MesWmTransactionService.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/MesWmTransactionService.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/MesWmTransactionServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/MesWmTransactionServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/dto/MesWmTransactionSaveReqDTO.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/transaction/dto/MesWmTransactionSaveReqDTO.java)
- [yudao-module-mes/src/test/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/productsales/MesWmProductSalesDetailMapperTest.java](yudao-module-mes/src/test/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/productsales/MesWmProductSalesDetailMapperTest.java)

</details>



The Manufacturing Execution System (MES) module provides a comprehensive suite for managing industrial production lifecycles. It bridges the gap between enterprise-level planning (ERP) and shop-floor control by managing master data, production execution, warehouse operations, quality control, and equipment maintenance.

## Module Overview

The MES module is organized into several functional areas, each represented by specific code packages and database entities. The system utilizes a standardized error coding scheme in the `1-040-000-000` range [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/ErrorCodeConstants.java:8-10]() and extensive dictionary types for state management [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:8-103]().

### MES Functional Map
The following diagram maps high-level MES functions to their corresponding code entities and database table prefixes.

```mermaid
graph TD
    subgraph "Production Management (PRO)"
        PRO_WO["Work Order (MesProWorkOrderDO)"]
        PRO_TASK["Task (MesProTaskDO)"]
        PRO_FB["Feedback (MesProFeedbackDO)"]
    end

    subgraph "Master Data (MD)"
        MD_ITEM["Item/BOM (MesMdItemDO)"]
        MD_WS["Workstation (MesMdWorkstationDO)"]
        MD_ROUTE["Route (MesProRouteDO)"]
    end

    subgraph "Warehouse (WM)"
        WM_STOCK["Stock (MesWmMaterialStockDO)"]
        WM_TRANS["Transaction (MesWmTransactionDO)"]
        WM_BARCODE["Barcode (MesWmBarcodeDO)"]
    end

    subgraph "Quality (QC)"
        QC_IQC["Incoming (IQC)"]
        QC_IPQC["In-Process (IPQC)"]
        QC_OQC["Outgoing (OQC)"]
    end

    MD_ITEM --> PRO_WO
    PRO_WO --> PRO_TASK
    PRO_TASK --> PRO_FB
    PRO_FB --> WM_STOCK
    QC_IQC --> WM_STOCK
```
**Sources:** [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:10-103](), [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java:15-55]()

---

## 13.1 MES Master Data and Production
Master data forms the foundation of the MES, defining the "what" (Items/BOM), "where" (Workshops/Workstations), and "how" (Routes/Processes) of production. The production execution sub-module handles the lifecycle of Work Orders, from creation to task assignment and final feedback (reporting).

*   **Key Entities:** `MesMdItemDO`, `MesMdWorkstationDO`, `MesProWorkOrderDO`, `MesProTaskDO`.
*   **Key Logic:** Automatic code generation for items, workstations, and orders [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java:15-20]().

For details, see [MES Master Data and Production](#13.1).

---

## 13.2 MES Warehouse Management
The MES Warehouse Management (WM) sub-module tracks material flow within the factory. Unlike a standalone WMS, it is tightly integrated with production tasks, handling material issuing for work orders and receiving finished goods.

*   **Stock Management:** The `MesWmMaterialStockService` manages inventory levels, supporting frozen states and composite key lookups (Item + Warehouse + Location + Area + Batch) [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockServiceImpl.java:149-153]().
*   **Transactions:** Every stock movement is recorded via `MesWmTransactionService` to ensure full traceability [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:35]().
*   **Traceability:** Supports SN (Serial Number) and Batch management [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java:26-28]().

### Stock Management Entity Relation
This diagram shows how code entities interact during stock updates.

```mermaid
sequenceDiagram
    participant S as MesWmMaterialStockService
    participant M as MesWmMaterialStockMapper
    participant D as MesWmMaterialStockDO

    S->>M: selectByCompositeKey(itemId, warehouseId, ..., batchId)
    alt Stock Exists
        M-->>S: return MesWmMaterialStockDO
    else Stock Not Found
        S->>M: insert(newStock)
    end
    S->>M: updateQuantity(id, count, checkFlag)
    Note over M: SQL: quantity = quantity + count
```
**Sources:** [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/materialstock/MesWmMaterialStockServiceImpl.java:149-168](), [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/materialstock/MesWmMaterialStockMapper.java:78-86]()

For details, see [MES Warehouse Management](#13.2).

---

## 13.3 MES Quality Control
The Quality Control (QC) sub-module ensures product standards through various inspection stages. It supports multiple inspection types defined in `MesQcTypeEnum` including IQC (Incoming), IPQC (In-Process), OQC (Outgoing), and RQC (Returns) [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:75]().

*   **Inspection Logic:** Records defect types, levels, and inspection indicators [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:72-74]().
*   **Workflow Integration:** Quality status (Qualified/Unqualified/Pending) directly affects the availability of stock in the WM module [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:36]().

For details, see [MES Quality Control](#13.3).

---

## 13.4 Equipment Maintenance
The MES module includes features for managing the lifecycle of production machinery and tools. This includes:
*   **Machinery Management:** Tracking equipment status and types [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:82]().
*   **Maintenance & Inspection:** Scheduled maintenance (Preventive) and ad-hoc repairs [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:84-90]().
*   **Tooling:** Management of jigs, fixtures, and molds required for specific workstation operations [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/ErrorCodeConstants.java:97-98]().

**Sources:** [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/DictTypeConstants.java:81-92](), [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/md/autocode/MesMdAutoCodeRuleCodeEnum.java:43-46]()

---

