<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 3 Master Data Management · fetched 2026-11-17 -->

# Master Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/buying/doctype/supplier/supplier.js](erpnext/buying/doctype/supplier/supplier.js)
- [erpnext/buying/doctype/supplier/supplier.json](erpnext/buying/doctype/supplier/supplier.json)
- [erpnext/buying/doctype/supplier/supplier.py](erpnext/buying/doctype/supplier/supplier.py)
- [erpnext/buying/doctype/supplier/test_supplier.py](erpnext/buying/doctype/supplier/test_supplier.py)
- [erpnext/controllers/item_variant.py](erpnext/controllers/item_variant.py)
- [erpnext/controllers/tests/test_item_variant.py](erpnext/controllers/tests/test_item_variant.py)
- [erpnext/exceptions.py](erpnext/exceptions.py)
- [erpnext/selling/doctype/customer/customer.js](erpnext/selling/doctype/customer/customer.js)
- [erpnext/selling/doctype/customer/customer.json](erpnext/selling/doctype/customer/customer.json)
- [erpnext/selling/doctype/customer/customer.py](erpnext/selling/doctype/customer/customer.py)
- [erpnext/selling/doctype/customer/test_customer.py](erpnext/selling/doctype/customer/test_customer.py)
- [erpnext/setup/doctype/sales_partner/sales_partner.js](erpnext/setup/doctype/sales_partner/sales_partner.js)
- [erpnext/stock/doctype/item/item.js](erpnext/stock/doctype/item/item.js)
- [erpnext/stock/doctype/item/item.json](erpnext/stock/doctype/item/item.json)
- [erpnext/stock/doctype/item/item.py](erpnext/stock/doctype/item/item.py)
- [erpnext/stock/doctype/item/test_item.py](erpnext/stock/doctype/item/test_item.py)
- [erpnext/stock/doctype/item_attribute/item_attribute.json](erpnext/stock/doctype/item_attribute/item_attribute.json)
- [erpnext/stock/doctype/item_attribute/item_attribute.py](erpnext/stock/doctype/item_attribute/item_attribute.py)
- [erpnext/stock/doctype/item_attribute/test_item_attribute.py](erpnext/stock/doctype/item_attribute/test_item_attribute.py)
- [erpnext/stock/doctype/item_attribute_value/item_attribute_value.json](erpnext/stock/doctype/item_attribute_value/item_attribute_value.json)
- [erpnext/stock/doctype/item_default/item_default.json](erpnext/stock/doctype/item_default/item_default.json)
- [erpnext/stock/doctype/item_default/item_default.py](erpnext/stock/doctype/item_default/item_default.py)
- [erpnext/stock/doctype/item_variant/item_variant.json](erpnext/stock/doctype/item_variant/item_variant.json)
- [erpnext/stock/doctype/item_variant_attribute/__init__.py](erpnext/stock/doctype/item_variant_attribute/__init__.py)
- [erpnext/stock/doctype/item_variant_attribute/item_variant_attribute.json](erpnext/stock/doctype/item_variant_attribute/item_variant_attribute.json)
- [erpnext/stock/doctype/item_variant_attribute/item_variant_attribute.py](erpnext/stock/doctype/item_variant_attribute/item_variant_attribute.py)

</details>



## Purpose and Scope

Master Data Management in ERPNext encompasses the core business entities that form the backbone of the entire transactional system. This overview introduces the foundational master data entities and their interrelations, setting the stage for the detailed processes covered on child pages:

- **Item Master** — detailing products and services, including multi-variant support and inventory-relevant configurations.
- **Party Management** — encompassing Customers and Suppliers collectively known as Parties, including credit limits and internal party linking.
- **Accounting Dimensions** — enabling granular financial tracking via Cost Centers, Projects, and customizable accounting dimensions.
- **CRM Master Data** — managing Leads, Opportunities, and Prospects that are essential to the pre-sales lifecycle.

For an in-depth treatment of each area, please refer to the respective detailed child pages: [Item Master and Variants](#3.1), [Party Management](#3.2), [Accounting Dimensions and Cost Centers](#3.3), and [CRM and Lead Management](#3.4).

---

## Item Master Structure

The `Item` DocType is the core master record representing all products and services in ERPNext. Items vary from physical stock items to intangible services and fixed assets. Core mechanisms include inventory tracking, variant management, and defaults for transactions.

### Core Item Architecture and Key Attributes

```mermaid
graph TB
    Item["Item DocType<br/>(erpnext/stock/doctype/item/item.py:59)"]

    subgraph Classification
        StockFlag["is_stock_item<br/>is_fixed_asset<br/>is_sales_item<br/>is_purchase_item"]
        GroupBrand["item_group<br/>brand"]
    end

    subgraph InventoryTracking
        SerialNo["has_serial_no<br/>serial_no_series"]
        BatchNo["has_batch_no<br/>batch_number_series<br/>has_expiry_date"]
        Valuation["valuation_method<br/>valuation_rate<br/>stock_uom"]
    end

    subgraph Variants
        HasVariants["has_variants<br/>variant_based_on"]
        VariantRef["variant_of<br/>attributes"]
    end

    subgraph DefaultsAndConfig
        ItemDefaults["item_defaults<br/>(ItemDefault)"]
        UOMs["uoms<br/>(UOMConversionDetail)"]
        Barcodes["barcodes<br/>(ItemBarcode)"]
    end

    Item --> Classification
    Item --> GroupBrand
    Item --> InventoryTracking
    Item --> Variants
    Item --> DefaultsAndConfig
```

#### Explanation

- **Classification Flags** determine whether the item is a stock item, fixed asset, sales item, or purchase item, guiding transaction and inventory behavior [erpnext/stock/doctype/item/item.py:78-120]().
- **Grouping and Branding** link the item to hierarchical item groups and brands for reporting and segmentation [erpnext/stock/doctype/item/item.py:87-123]().
- **Inventory Tracking Fields** govern serial number and batch tracking, including expiry for perishable items [erpnext/stock/doctype/item/item.py:106-108]().
- **Variant System** allows items to be variants of template items, with variant attributes defining differentiating characteristics [erpnext/stock/doctype/item/item.py:109]().
- **Defaults and Unit Conversions** include default warehouses, price lists, tax templates, and UOM conversions [erpnext/stock/doctype/item/item.py:122-152]().

**Sources:** [erpnext/stock/doctype/item/item.py:59-160](), [erpnext/stock/doctype/item/item.json:1-150]()

### Item Validation and Business Logic Layer

The `Item` class code holds rich validation enforcing data integrity and business rules, including handling unit of measure changes [erpnext/stock/doctype/item/item.js:30-34]() and valuation method updates [erpnext/stock/doctype/item/item.js:36-63](). The variant creation and attribute copying functionalities are part of supporting modules referenced from item management.

For detailed workflows surrounding item variants, defaults, and stock/non-stock configurations, refer to [Item Master and Variants](#3.1).

**Sources:** [erpnext/stock/doctype/item/item.py:59-160](), [erpnext/stock/doctype/item/item.js:30-63]()

---

## Party Management

"Party" denotes entities involved in business transactions, primarily **Customers** and **Suppliers**. Both share foundational logic through the `TransactionBase` controller to streamline accounting, contact/address management, and permissions [erpnext/selling/doctype/customer/customer.py:41](), [erpnext/buying/doctype/supplier/supplier.py:28]().

### Party DocType Overview

```mermaid
graph TB
    subgraph Customer ["Customer DocType (erpnext/selling/doctype/customer/customer.py:41)"]
        CustMain["customer_name<br/>customer_group<br/>territory"]
        CustAccounts["accounts (PartyAccount child table)"]
        CustCredit["credit_limits (CustomerCreditLimit child table)"]
    end

    subgraph Supplier ["Supplier DocType (erpnext/buying/doctype/supplier/supplier.py:28)"]
        SuppMain["supplier_name<br/>supplier_group"]
        SuppAccounts["accounts (PartyAccount child table)"]
        SuppHold["on_hold<br/>hold_type flags"]
    end

    subgraph CommonPartyFeatures
        Addr["Address (Dynamic Link)"]
        Cont["Contact (Dynamic Link)"]
        Defaults["default_currency<br/>default_price_list"]
        InternalFlags["is_internal_customer / is_internal_supplier<br/>represents_company"]
        PortalUsers["portal_users"]
    end

    Customer --> CustAccounts
    Customer --> CustCredit
    Customer --> Addr
    Customer --> Cont
    Supplier --> SuppAccounts
    Supplier --> Addr
    Supplier --> Cont
    Customer --> InternalFlags
    Supplier --> InternalFlags
    Customer --> Defaults
    Supplier --> Defaults
    Customer --> PortalUsers
    Supplier --> PortalUsers
```

#### Explanation of Party Features

- Both Customers and Suppliers can be **internal to a company** enabling inter-company transactions via `is_internal_customer` and `represents_company` (similarly for suppliers) [erpnext/selling/doctype/customer/customer.py:88](), [erpnext/buying/doctype/supplier/supplier.py:64]().
- Party documents maintain **credit limits per company**, supporting multi-company scenarios and credit control [erpnext/selling/doctype/customer/customer.py:67]().
- The **accounts child table** allows mapping receivable (customers) or payable (suppliers) ledger accounts by company, critical for accurate accounting integration [erpnext/selling/doctype/customer/customer.py:63](), [erpnext/buying/doctype/supplier/supplier.py:47]().
- Contact and Address management leverages document linking to centralized reusable entities via `load_address_and_contact` [erpnext/selling/doctype/customer/customer.py:119](), [erpnext/buying/doctype/supplier/supplier.py:95]().
- Role assignment and management of portal users associated with parties is included for integrated system access and communication [erpnext/selling/doctype/customer/customer.py:100](), [erpnext/buying/doctype/supplier/supplier.py:71]().

For detailed coverage of party-related features and credit control, please consult the [Party Management](#3.2) child page.

**Sources:** [erpnext/selling/doctype/customer/customer.py:41-115](), [erpnext/buying/doctype/supplier/supplier.py:28-91]()

---

## Accounting Dimensions and Cost Centers

Accounting Dimensions extend standard accounting to allow tagging of transactions with flexible metadata (dimensions). This facilitates detailed financial analysis without bloating the chart of accounts.

- **Cost Centers:** Hierarchically structured entities categorizing costs and revenues by department, location, or function.
- **Projects:** Track financial results related to specific initiatives or contracts.
- **Custom Dimensions:** Users may define tailored accounting dimensions to fit organizational reporting needs.

Accounting dimensions work seamlessly with transactions to ensure expenses and incomes can be consistently tracked by dimension through the ERPNext controller logic.

For an in-depth explanation of dimension setup and usage, see [Accounting Dimensions and Cost Centers](#3.3).

---

## CRM and Lead Management

ERPNext CRM manages the customer acquisition and sales pipeline stages. The key master data entities involved include:

- **Lead:** Preliminary contacts or potential customers entered into the system.
- **Opportunity:** A qualified Lead with potential sales value tracked through stages.
- **Prospect:** Represents a transitional state between a Lead and an actual Customer.

The `Customer` DocType logic supports linking to leads (`lead_name`) and opportunities (`opportunity_name`), ensuring sales pipeline integrity [erpnext/selling/doctype/customer/customer.py:91-98]().

Further details on CRM lifecycle, pipeline management, and appointment scheduling are elaborated in the [CRM and Lead Management](#3.4) child page.

**Sources:** [erpnext/selling/doctype/customer/customer.py:91-98]()

---

## Master Data Integration with Transactions

Master data is consumed and enriched during transactional processing through specialized utilities and controllers.

### Data Flow Between Master and Transaction Logic

```mermaid
flowchart LR
    IMaster["Item Master<br/>Item class (item.py:59)"]
    PMaster["Party Master<br/>Customer or Supplier classes"]
    GID["get_item_details()<br/>(function in stock/get_item_details.py)"]
    Controllers["AccountsController<br/>(and BuyingController/SellingController)"]
    TransDoc["Sales/Purchase Document Rows"]

    IMaster --> GID
    PMaster --> GID
    GID --> Controllers
    Controllers --> TransDoc
```

- `get_item_details` fetches real-time item pricing, tax templates, inventory defaults, and party-specific rates, essential for accurate transaction row computation [erpnext/stock/doctype/item/test_item.py:176]().
- Controllers combine master data and runtime logic to enforce validations, pricing, taxes, and linkages.
- Master data entities support transactional integrity and smooth workflow through comprehensive validation and default management.

### Functions and Components Linking Master Data to Transactions

| Logic Element | Description | Location |
|---------------|-------------|----------|
| `get_item_details` | Server API returning item pricing, taxes, and warehouse defaults adjusted by party and transaction | `erpnext.stock.get_item_details` |
| Variant Logic | Automates creation and management of item variants based on attribute combinations | `erpnext.controllers.item_variant` |
| Party Account Validation | Ensures party accounts are correctly configured for transactions | `erpnext.accounts.party` utilities |

**Sources:** [erpnext/stock/doctype/item/item.py:59-160](), [erpnext/selling/doctype/customer/customer.py:41-115](), [erpnext/controllers/item_variant.py:30-61]()

---

This completes the high-level overview of ERPNext's Master Data Management layer. For each section, detailed explanations, UI flow, and API references are available in the child pages:

- [Item Master and Variants](#3.1)
- [Party Management](#3.2)
- [Accounting Dimensions and Cost Centers](#3.3)
- [CRM and Lead Management](#3.4)

---

