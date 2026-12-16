<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 5 Inventory Management · fetched 2026-11-17 -->

# Inventory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/accounts/doctype/cost_center/cost_center.json](erpnext/accounts/doctype/cost_center/cost_center.json)
- [erpnext/patches/v13_0/item_reposting_for_incorrect_sl_and_gl.py](erpnext/patches/v13_0/item_reposting_for_incorrect_sl_and_gl.py)
- [erpnext/setup/doctype/customer_group/customer_group.json](erpnext/setup/doctype/customer_group/customer_group.json)
- [erpnext/setup/doctype/item_group/item_group.json](erpnext/setup/doctype/item_group/item_group.json)
- [erpnext/setup/doctype/sales_partner/sales_partner.json](erpnext/setup/doctype/sales_partner/sales_partner.json)
- [erpnext/setup/doctype/sales_person/sales_person.json](erpnext/setup/doctype/sales_person/sales_person.json)
- [erpnext/setup/doctype/supplier_group/supplier_group.json](erpnext/setup/doctype/supplier_group/supplier_group.json)
- [erpnext/setup/doctype/territory/territory.json](erpnext/setup/doctype/territory/territory.json)
- [erpnext/stock/__init__.py](erpnext/stock/__init__.py)
- [erpnext/stock/doctype/bin/bin.json](erpnext/stock/doctype/bin/bin.json)
- [erpnext/stock/doctype/bin/bin.py](erpnext/stock/doctype/bin/bin.py)
- [erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.json](erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.json)
- [erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py](erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py)
- [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.js](erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.js)
- [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.json](erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.json)
- [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py](erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py)
- [erpnext/stock/doctype/stock_reconciliation/test_stock_reconciliation.py](erpnext/stock/doctype/stock_reconciliation/test_stock_reconciliation.py)
- [erpnext/stock/doctype/stock_reconciliation_item/__init__.py](erpnext/stock/doctype/stock_reconciliation_item/__init__.py)
- [erpnext/stock/doctype/stock_reconciliation_item/stock_reconciliation_item.json](erpnext/stock/doctype/stock_reconciliation_item/stock_reconciliation_item.json)
- [erpnext/stock/doctype/stock_reconciliation_item/stock_reconciliation_item.py](erpnext/stock/doctype/stock_reconciliation_item/stock_reconciliation_item.py)
- [erpnext/stock/doctype/warehouse/test_warehouse.py](erpnext/stock/doctype/warehouse/test_warehouse.py)
- [erpnext/stock/doctype/warehouse/warehouse.js](erpnext/stock/doctype/warehouse/warehouse.js)
- [erpnext/stock/doctype/warehouse/warehouse.json](erpnext/stock/doctype/warehouse/warehouse.json)
- [erpnext/stock/doctype/warehouse/warehouse.py](erpnext/stock/doctype/warehouse/warehouse.py)
- [erpnext/stock/stock_balance.py](erpnext/stock/stock_balance.py)
- [erpnext/stock/stock_ledger.py](erpnext/stock/stock_ledger.py)
- [erpnext/stock/utils.py](erpnext/stock/utils.py)

</details>



## Purpose and Scope

This document covers ERPNext's stock management system, which tracks stock quantities, valuations, and movements across warehouses. The architecture relies on an immutable ledger (`Stock Ledger Entry`) paired with an aggregated performance layer (`Bin`), supporting multiple valuation techniques, serial/batch tracking, adjustments, perpetual accounting integration, and analytics.

For transaction document workflows that trigger stock movements, see [Transaction Processing](#4). For manufacturing-specific stock movements, see [Manufacturing](#6). For financial ledger integration, see [Perpetual Inventory Integration](#5.7).

---

## System Architecture

ERPNext's inventory model uses a dual-layer design: detailed transaction ledger entries that record every physical or logical quantity change, and aggregated `Bin` records that maintain current balances and projected commitments for fast retrieval.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Transaction Layer"
        PR["Purchase Receipt"]
        DN["Delivery Note"]
        SE["Stock Entry<br/>erpnext/stock/doctype/stock_entry/stock_entry.py"]
        SR["Stock Reconciliation<br/>StockReconciliation<br/>erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py"]
    end
    
    subgraph "Stock Ledger Layer"
        MakeSLE["make_sl_entries()<br/>erpnext/stock/stock_ledger.py"]
        SLE["Stock Ledger Entry<br/>StockLedgerEntry<br/>erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py"]
    end
    
    subgraph "Aggregation Layer"
        Bin["Bin DocType<br/>Bin<br/>erpnext/stock/doctype/bin/bin.py"]
        GetStockBalance["_get_stock_balance()<br/>erpnext/stock/utils.py"]
    end
    
    subgraph "Warehouse Master"
        WH["Warehouse DocType<br/>Warehouse<br/>erpnext/stock/doctype/warehouse/warehouse.py"]
    end

    PR --> MakeSLE
    DN --> MakeSLE
    SE --> MakeSLE
    SR --> MakeSLE
    
    MakeSLE --> SLE
    SLE --> Bin
    Bin --> GetStockBalance
    WH --> Bin
```

Sources: [erpnext/stock/stock_ledger.py:104-166](), [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:46-73](), [erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py:43-83](), [erpnext/stock/doctype/bin/bin.py:24-49](), [erpnext/stock/doctype/warehouse/warehouse.py:21-51](), [erpnext/stock/utils.py:143-217]()

---

## 5.1. Stock Ledger System

The `Stock Ledger Entry` (SLE) DocType is the immutable audit trail for all stock movements [erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py:43-83](). The system validates posting dates against standard cost boundaries [erpnext/stock/stock_ledger.py:75-96]() and closing entries [erpnext/stock/stock_ledger.py:160-184]() before committing records. Bins aggregate these entries per item and warehouse to supply real-time actual quantities, valuation rates, and stock values [erpnext/stock/doctype/bin/bin.py:63-77](). Warehouses are organized as hierarchical trees using `NestedSet` [erpnext/stock/doctype/warehouse/warehouse.py:21-51]().

For details on `make_sl_entries` logic, SLE structure, and bin updates, see [Stock Ledger System](#5.1).

Sources: [erpnext/stock/stock_ledger.py:75-96](), [erpnext/stock/stock_ledger.py:160-184](), [erpnext/stock/doctype/stock_ledger_entry/stock_ledger_entry.py:43-83](), [erpnext/stock/doctype/bin/bin.py:63-77](), [erpnext/stock/doctype/warehouse/warehouse.py:21-51]()

---

## 5.2. Stock Entry and Transfers

Stock Entries handle material transfers between warehouses, material issues, receipts, manufacturing consumption, and repacking operations. They inherit core validation and processing logic from `StockController`, managing source and target warehouse validations, pick lists, and stock reservation entries.

For details on Stock Entry types, pick lists, and transfer workflows, see [Stock Entry and Transfers](#5.2).

Sources: [erpnext/stock/stock_ledger.py:104-166]()

---

## 5.3. Stock Valuation Methods

ERPNext supports FIFO, LIFO, Moving Average, and Standard Cost valuation models. Incoming rates are determined dynamically via `_get_incoming_rate` and valuation queues (`FIFOValuation`, `LIFOValuation`), while Landed Cost Vouchers allocate additional procurement expenses (shipping, customs) to received inventory items.

For details on valuation algorithms and incoming rate resolution, see [Stock Valuation Methods](#5.3).

Sources: [erpnext/stock/valuation.py:1-43](), [erpnext/stock/utils.py:30-41]()

---

## 5.4. Serial and Batch Tracking

Items requiring granular traceability utilize the Serial Number and Batch DocTypes, unified under the `Serial and Batch Bundle` (SABB) system. Bundles capture specific serial or batch allocations for transaction line items, ensuring strict traceability across inward and outward movements.

For details on serial/batch bundle creation and validation, see [Serial and Batch Tracking](#5.4).

Sources: [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:79-116]()

---

## 5.5. Stock Reconciliation

The `Stock Reconciliation` DocType aligns system stock records with physical audit counts [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:46-73](). It generates automatic serial and batch bundles for current quantities [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:157](), updates the stock ledger [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:159](), and posts corresponding GL entries for inventory value discrepancies [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:160]().

For details on reconciliation workflows and adjustment entries, see [Stock Reconciliation](#5.5).

Sources: [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:46-73](), [erpnext/stock/doctype/stock_reconciliation/stock_reconciliation.py:149-162]()

---

## 5.6. Stock Reposting and Future Entries

When backdated stock transactions or rate corrections occur, the background reposting mechanism (`repost_future_sle`, `repost_stock`) recalculates chronological stock ledger entries and updates subsequent valuation rates and quantities using `Repost Item Valuation` jobs [erpnext/stock/stock_balance.py:13-75](). Stock closing entries can freeze historical stock transactions [erpnext/stock/stock_ledger.py:160-184]().

For details on backdated entry handling and reposting queues, see [Stock Reposting and Future Entries](#5.6).

Sources: [erpnext/stock/stock_ledger.py:160-184](), [erpnext/stock/stock_balance.py:13-75]()

---

## 5.7. Perpetual Inventory Integration

When perpetual inventory is enabled on a company, stock movements automatically generate General Ledger entries. Warehouses map directly to specific Chart of Accounts nodes (`Stock` account type), synchronizing physical inventory valuation changes with financial ledgers [erpnext/stock/doctype/warehouse/warehouse.py:21-51]().

For details on automatic GL posting and warehouse account mapping, see [Perpetual Inventory Integration](#5.7).

Sources: [erpnext/stock/doctype/warehouse/warehouse.py:21-51]()

---

## 5.8. Stock Reporting and Analytics

ERPNext provides analytical reports including Stock Balance, Stock Ledger, Stock Ageing, and item reorder dashboards. These reports query SLEs, Bins, and valuation tables to supply actionable insights into inventory turnover, stock-out risks, and warehouse-wise analytics [erpnext/stock/utils.py:65-141]().

For details on stock reports and query logic, see [Stock Reporting and Analytics](#5.8).

Sources: [erpnext/stock/utils.py:65-141]()

---

