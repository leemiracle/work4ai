<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 8 Asset Management · fetched 2026-11-17 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/accounts/doctype/journal_entry/mapper.py](erpnext/accounts/doctype/journal_entry/mapper.py)
- [erpnext/assets/doctype/asset/asset.js](erpnext/assets/doctype/asset/asset.js)
- [erpnext/assets/doctype/asset/asset.json](erpnext/assets/doctype/asset/asset.json)
- [erpnext/assets/doctype/asset/asset.py](erpnext/assets/doctype/asset/asset.py)
- [erpnext/assets/doctype/asset/depreciation.py](erpnext/assets/doctype/asset/depreciation.py)
- [erpnext/assets/doctype/asset/mapper.py](erpnext/assets/doctype/asset/mapper.py)
- [erpnext/assets/doctype/asset/test_asset.py](erpnext/assets/doctype/asset/test_asset.py)
- [erpnext/assets/doctype/asset_capitalization/asset_capitalization.js](erpnext/assets/doctype/asset_capitalization/asset_capitalization.js)
- [erpnext/assets/doctype/asset_capitalization/asset_capitalization.json](erpnext/assets/doctype/asset_capitalization/asset_capitalization.json)
- [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py](erpnext/assets/doctype/asset_capitalization/asset_capitalization.py)
- [erpnext/assets/doctype/asset_capitalization/test_asset_capitalization.py](erpnext/assets/doctype/asset_capitalization/test_asset_capitalization.py)
- [erpnext/assets/doctype/asset_capitalization_asset_item/asset_capitalization_asset_item.json](erpnext/assets/doctype/asset_capitalization_asset_item/asset_capitalization_asset_item.json)
- [erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.js](erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.js)
- [erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.json](erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.json)
- [erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.py](erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.py)
- [erpnext/assets/doctype/asset_depreciation_schedule/test_asset_depreciation_schedule.py](erpnext/assets/doctype/asset_depreciation_schedule/test_asset_depreciation_schedule.py)
- [erpnext/assets/doctype/asset_finance_book/asset_finance_book.json](erpnext/assets/doctype/asset_finance_book/asset_finance_book.json)
- [erpnext/assets/doctype/asset_finance_book/asset_finance_book.py](erpnext/assets/doctype/asset_finance_book/asset_finance_book.py)
- [erpnext/assets/doctype/asset_repair/asset_repair.js](erpnext/assets/doctype/asset_repair/asset_repair.js)
- [erpnext/assets/doctype/asset_repair/asset_repair.json](erpnext/assets/doctype/asset_repair/asset_repair.json)
- [erpnext/assets/doctype/asset_repair/asset_repair.py](erpnext/assets/doctype/asset_repair/asset_repair.py)
- [erpnext/assets/doctype/asset_repair/test_asset_repair.py](erpnext/assets/doctype/asset_repair/test_asset_repair.py)
- [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.js](erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.js)
- [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.json](erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.json)
- [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py](erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py)
- [erpnext/assets/doctype/asset_value_adjustment/test_asset_value_adjustment.py](erpnext/assets/doctype/asset_value_adjustment/test_asset_value_adjustment.py)
- [erpnext/patches/v15_0/create_asset_depreciation_schedules_from_assets.py](erpnext/patches/v15_0/create_asset_depreciation_schedules_from_assets.py)

</details>



## Purpose and Scope

ERPNext’s Asset Management module provides records and workflows for fixed assets across acquisition, depreciation, maintenance, value changes, and disposal. The `Asset` DocType holds asset identity, purchase references, accounting values, finance-book settings, and operational status; related DocTypes support depreciation schedules, repairs, capitalization, and value adjustments. [erpnext/assets/doctype/asset/asset.json:12-89]()

This page gives a high-level map of those workflows and links to child pages for implementation details. For purchase-document context, see [Purchase Cycle](#4.3); for accounting entries, see [General Ledger System](#7.1).

Sources: [erpnext/assets/doctype/asset/asset.json:12-89]()

## Asset DocType and Core Structure

`Asset` is the central record and extends `AccountsController`. Its fields connect it to an Item, Asset Category, Company, purchase documents, finance books, and operational details such as location, custodian, and maintenance requirement. [erpnext/assets/doctype/asset/asset.py:38-41](), [erpnext/assets/doctype/asset/asset.py:50-119]()

| Area | Representative fields or records | Role |
|---|---|---|
| Identity and ownership | `item_code`, `asset_name`, `asset_owner`, `company` | Identifies the item and owning context. |
| Acquisition | `purchase_receipt`, `purchase_invoice`, `purchase_date`, `net_purchase_amount` | Connects the asset to purchase records and amounts. |
| Depreciation | `calculate_depreciation`, `finance_books`, `Asset Depreciation Schedule` | Holds depreciation settings and schedule links. |
| Operations | `location`, `custodian`, `maintenance_required`, `status` | Tracks asset assignment and operating state. |

Sources: [erpnext/assets/doctype/asset/asset.py:50-119](), [erpnext/assets/doctype/asset/asset.json:12-89]()

### Asset records and related code entities

The diagram connects user-facing asset concepts to the DocTypes and controller symbols used in the codebase.

Title: Asset Management entity map
```mermaid
flowchart LR
    Item["Item"] --> Asset["Asset"]
    Asset --> AssetFinanceBook["Asset Finance Book"]
    Asset --> AssetDepreciationSchedule["Asset Depreciation Schedule"]
    AssetDepreciationSchedule --> DepreciationSchedule["Depreciation Schedule"]
    Asset --> AssetRepair["Asset Repair"]
    Asset --> AssetValueAdjustment["Asset Value Adjustment"]
    Asset --> AssetCapitalization["Asset Capitalization"]
    Asset --> AssetActivity["Asset Activity"]
```

Sources: [erpnext/assets/doctype/asset/asset.py:50-75](), [erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.py:27-50](), [erpnext/assets/doctype/asset_repair/asset_repair.py:39-67](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:33-45](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:56-88]()

## Asset Lifecycle

For details on asset creation from purchase documents, asset categories, CWIP accounting, and asset movement tracking, see [Asset Lifecycle](#8.1).

The `Asset` record includes links to Purchase Receipt and Purchase Invoice, as well as asset types including Existing Asset, Composite Asset, and Composite Component. Its status field represents lifecycle and operational states such as Submitted, Partially Depreciated, Sold, Scrapped, In Maintenance, and Work In Progress. [erpnext/assets/doctype/asset/asset.py:59-60](), [erpnext/assets/doctype/asset/asset.py:95-115]()

The form exposes actions for asset movement, repair, value adjustment, transfer, sale, and scrapping, reflecting the connection between asset administration and accounting or operational workflows. [erpnext/assets/doctype/asset/asset.js:43-62](), [erpnext/assets/doctype/asset/asset.js:101-193]()

Title: Asset lifecycle concepts mapped to code
```mermaid
flowchart LR
    PurchaseDocuments["Purchase Receipt or Purchase Invoice"] --> Asset["Asset"]
    Asset --> AssetDepreciationSchedule["Asset Depreciation Schedule"]
    Asset --> AssetMovement["Asset Movement"]
    Asset --> AssetRepair["Asset Repair"]
    Asset --> AssetValueAdjustment["Asset Value Adjustment"]
    Asset --> Disposal["Sell Asset or Scrap Asset"]
```

Sources: [erpnext/assets/doctype/asset/asset.py:83-99](), [erpnext/assets/doctype/asset/asset.js:43-62](), [erpnext/assets/doctype/asset/asset.js:101-193]()

## Depreciation System

For details on schedule creation, depreciation methods, automatic posting, and reports, see [Depreciation Schedules](#8.2).

Depreciation settings are stored on the Asset and its finance-book rows. `Asset.create_asset_depreciation_schedule()` creates or evaluates draft `Asset Depreciation Schedule` records when depreciation is enabled. The schedule DocType supports Straight Line, Double Declining Balance, Written Down Value, and Manual methods. [erpnext/assets/doctype/asset/asset.py:145-169](), [erpnext/assets/doctype/asset_depreciation_schedule/asset_depreciation_schedule.py:29-50]()

Automatic posting is gated by the `Accounts Settings` option `book_asset_depreciation_entry_automatically`. When enabled, `post_depreciation_entries()` calls `book_depreciation_entries()` to process eligible schedules. [erpnext/assets/doctype/asset/depreciation.py:37-44]()

Title: Depreciation posting code path
```mermaid
flowchart LR
    AccountsSettings["book_asset_depreciation_entry_automatically"] --> post_depreciation_entries["post_depreciation_entries()"]
    post_depreciation_entries --> book_depreciation_entries["book_depreciation_entries()"]
    book_depreciation_entries --> get_depreciable_assets_data["get_depreciable_assets_data()"]
    get_depreciable_assets_data --> AssetDepreciationSchedule["Asset Depreciation Schedule"]
    book_depreciation_entries --> JournalEntry["Journal Entry"]
```

Sources: [erpnext/assets/doctype/asset/depreciation.py:37-50](), [erpnext/assets/doctype/asset/depreciation.py:81-110]()

## Asset Repairs and Capitalization

For details on repair workflows, maintenance schedules and logs, cost capitalization, and repair-related asset value changes, see [Asset Repairs and Capitalization](#8.3).

`AssetRepair` records the affected asset, repair status, dates, costs, consumed stock items, and purchase invoices. It validates the asset and repair dates and calculates repair costs; its fields also include options to capitalize repair cost and increase asset life. [erpnext/assets/doctype/asset_repair/asset_repair.py:46-67](), [erpnext/assets/doctype/asset_repair/asset_repair.py:69-106]()

`AssetCapitalization` is a related workflow for assembling or updating an asset using asset, stock, and service items. On submission it updates stock and GL records and updates the target asset. [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:66-88](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:109-120]()

Title: Repair and capitalization code entities
```mermaid
flowchart LR
    Asset["Asset"] --> AssetRepair["AssetRepair"]
    AssetRepair --> PurchaseInvoice["Purchase Invoice"]
    AssetRepair --> ConsumedItem["Asset Repair Consumed Item"]
    AssetRepair --> reschedule_depreciation["reschedule_depreciation()"]
    AssetCapitalization["AssetCapitalization"] --> StockLedger["Stock Ledger"]
    AssetCapitalization --> make_gl_entries["make_gl_entries()"]
    AssetCapitalization --> TargetAsset["Target Asset"]
```

Sources: [erpnext/assets/doctype/asset_repair/asset_repair.py:39-67](), [erpnext/assets/doctype/asset_repair/asset_repair.py:69-78](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:56-88](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:109-120]()

## Asset Value Adjustments

For details on revaluation, depreciation schedule regeneration, and GL entry creation, see [Asset Value Adjustments](#8.4).

`AssetValueAdjustment` records the asset, adjustment date, current and new values, difference account, and finance book. On submission it creates a revaluation entry, updates the asset, and logs an asset activity; the controller imports `reschedule_depreciation` for schedule-related handling. [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:33-45](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:150-158](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:170-188]()

Sources: [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:13-20](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:33-45](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:150-188]()

## Integration Points

Asset management connects to purchasing through purchase-document references on `Asset`, and to accounting through its `AccountsController` inheritance and depreciation or revaluation workflows. Repair and capitalization records can also involve stock items and accounting entries. [erpnext/assets/doctype/asset/asset.py:38-41](), [erpnext/assets/doctype/asset/asset.py:83-99](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:109-120](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:170-188]()

For the detailed subsystem documentation, see [Asset Lifecycle](#8.1), [Depreciation Schedules](#8.2), [Asset Repairs and Capitalization](#8.3), and [Asset Value Adjustments](#8.4).

Sources: [erpnext/assets/doctype/asset/asset.py:38-41](), [erpnext/assets/doctype/asset/asset.py:83-99](), [erpnext/assets/doctype/asset_capitalization/asset_capitalization.py:109-120](), [erpnext/assets/doctype/asset_value_adjustment/asset_value_adjustment.py:170-188]()

---

