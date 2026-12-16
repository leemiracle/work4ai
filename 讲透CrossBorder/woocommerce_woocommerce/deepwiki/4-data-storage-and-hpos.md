<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 4 Data Storage and HPOS · fetched 2026-11-17 -->

# Data Storage and HPOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/changelog/fix-orders-query-sqlite-limit](plugins/woocommerce/changelog/fix-orders-query-sqlite-limit)
- [plugins/woocommerce/changelog/update-47865-orders-table-query-build](plugins/woocommerce/changelog/update-47865-orders-table-query-build)
- [plugins/woocommerce/changelog/wooplug-6670-untrash-customer-emails](plugins/woocommerce/changelog/wooplug-6670-untrash-customer-emails)
- [plugins/woocommerce/includes/admin/class-wc-admin-settings.php](plugins/woocommerce/includes/admin/class-wc-admin-settings.php)
- [plugins/woocommerce/includes/admin/list-tables/class-wc-admin-list-table-orders.php](plugins/woocommerce/includes/admin/list-tables/class-wc-admin-list-table-orders.php)
- [plugins/woocommerce/includes/admin/settings/class-wc-settings-point-of-sale.php](plugins/woocommerce/includes/admin/settings/class-wc-settings-point-of-sale.php)
- [plugins/woocommerce/includes/admin/wc-admin-functions.php](plugins/woocommerce/includes/admin/wc-admin-functions.php)
- [plugins/woocommerce/includes/class-wc-install.php](plugins/woocommerce/includes/class-wc-install.php)
- [plugins/woocommerce/includes/class-wc-order-refund.php](plugins/woocommerce/includes/class-wc-order-refund.php)
- [plugins/woocommerce/includes/class-wc-order.php](plugins/woocommerce/includes/class-wc-order.php)
- [plugins/woocommerce/includes/data-stores/abstract-wc-order-data-store-cpt.php](plugins/woocommerce/includes/data-stores/abstract-wc-order-data-store-cpt.php)
- [plugins/woocommerce/includes/data-stores/class-wc-order-data-store-cpt.php](plugins/woocommerce/includes/data-stores/class-wc-order-data-store-cpt.php)
- [plugins/woocommerce/includes/data-stores/class-wc-order-refund-data-store-cpt.php](plugins/woocommerce/includes/data-stores/class-wc-order-refund-data-store-cpt.php)
- [plugins/woocommerce/includes/wc-update-functions.php](plugins/woocommerce/includes/wc-update-functions.php)
- [plugins/woocommerce/src/Internal/Admin/Orders/ListTable.php](plugins/woocommerce/src/Internal/Admin/Orders/ListTable.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php](plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php](plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableFieldQuery.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableFieldQuery.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableMetaQuery.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableMetaQuery.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableQuery.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableQuery.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableRefundDataStore.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableRefundDataStore.php)
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableSearchQuery.php](plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableSearchQuery.php)
- [plugins/woocommerce/src/Internal/Features/FeaturesController.php](plugins/woocommerce/src/Internal/Features/FeaturesController.php)
- [plugins/woocommerce/src/Internal/Settings/PointOfSaleDefaultSettings.php](plugins/woocommerce/src/Internal/Settings/PointOfSaleDefaultSettings.php)
- [plugins/woocommerce/src/Internal/Utilities/DatabaseUtil.php](plugins/woocommerce/src/Internal/Utilities/DatabaseUtil.php)
- [plugins/woocommerce/src/Internal/Utilities/PluginInstaller.php](plugins/woocommerce/src/Internal/Utilities/PluginInstaller.php)
- [plugins/woocommerce/src/Utilities/ArrayUtil.php](plugins/woocommerce/src/Utilities/ArrayUtil.php)
- [plugins/woocommerce/src/Utilities/FeaturesUtil.php](plugins/woocommerce/src/Utilities/FeaturesUtil.php)
- [plugins/woocommerce/src/Utilities/PluginUtil.php](plugins/woocommerce/src/Utilities/PluginUtil.php)
- [plugins/woocommerce/tests/legacy/unit-tests/discounts/discounts.php](plugins/woocommerce/tests/legacy/unit-tests/discounts/discounts.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/date-filtering.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/date-filtering.php)
- [plugins/woocommerce/tests/php/includes/admin/list-tables/class-wc-admin-list-table-orders-test.php](plugins/woocommerce/tests/php/includes/admin/list-tables/class-wc-admin-list-table-orders-test.php)
- [plugins/woocommerce/tests/php/includes/data-stores/class-wc-order-data-store-cpt-test.php](plugins/woocommerce/tests/php/includes/data-stores/class-wc-order-data-store-cpt-test.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Orders/ListTableTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Orders/ListTableTest.php)
- [plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/DataSynchronizerTests.php](plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/DataSynchronizerTests.php)
- [plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableDataStoreRestOrdersControllerTests.php](plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableDataStoreRestOrdersControllerTests.php)
- [plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableDataStoreTests.php](plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableDataStoreTests.php)
- [plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableQueryTests.php](plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableQueryTests.php)
- [plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableRefundDataStoreTests.php](plugins/woocommerce/tests/php/src/Internal/DataStores/Orders/OrdersTableRefundDataStoreTests.php)
- [plugins/woocommerce/tests/php/src/Internal/Features/FeaturesControllerTest.php](plugins/woocommerce/tests/php/src/Internal/Features/FeaturesControllerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Utilities/DatabaseUtilTest.php](plugins/woocommerce/tests/php/src/Internal/Utilities/DatabaseUtilTest.php)
- [plugins/woocommerce/tests/php/src/Utilities/ArrayUtilTest.php](plugins/woocommerce/tests/php/src/Utilities/ArrayUtilTest.php)
- [plugins/woocommerce/tests/php/src/Utilities/PluginUtilTests.php](plugins/woocommerce/tests/php/src/Utilities/PluginUtilTests.php)

</details>



## Purpose and Scope

This document covers WooCommerce’s High-Performance Order Storage (HPOS) system, also known as Custom Orders Tables (COT). HPOS is an alternative storage backend for orders that uses dedicated database tables instead of the WordPress posts/postmeta tables. This page provides a high-level overview of HPOS, its design rationale, synchronization mechanisms, data stores, and its relationship with legacy CPT storage.

For detailed information on enabling the feature, database schema, query implementation, data synchronization, and migration, please refer to the relevant child pages:
- [HPOS Architecture Overview](#4.1)
- [Data Synchronization Engine](#4.2)
- [OrdersTableDataStore Implementation](#4.3)
- [Legacy CPT Data Store](#4.4)
- [Product Attributes Lookup Table](#4.5)

## Overview

WooCommerce traditionally stores order data as Custom Post Types (CPT) in WordPress tables `wp_posts` and `wp_postmeta`. While simple, this approach suffers from performance limitations at scale, especially as the number of orders grows. To mitigate these issues, HPOS introduces custom, dedicated database tables optimized specifically for order data storage and querying.

HPOS supports multiple operational modes:

1. **CPT Authoritative** (Legacy Mode) — Order data stored and managed exclusively in WordPress `wp_posts` and `wp_postmeta` tables.

2. **HPOS Authoritative** — Order data stored exclusively in custom, optimized tables designed for high-speed access.

3. **Sync Mode** — Both storage systems are kept synchronized during migration or transitional phases, allowing safe switching between modes.

This layered approach ensures backward compatibility, provides a path for migration, and allows third-party plugin compatibility checks before full enablement.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:1-28](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:1-23]()

## Custom Table Schema

### Table Structure

HPOS replaces the `wp_posts`/`wp_postmeta` storage with a set of four main dedicated tables, each optimized for particular subdomains of order data:

```mermaid
erDiagram
    wc_orders ||--o{ wc_order_addresses : "has"
    wc_orders ||--|| wc_order_operational_data : "has"
    wc_orders ||--o{ wc_orders_meta : "has"
    wc_orders ||--o{ woocommerce_order_items : "has"
    woocommerce_order_items ||--o{ woocommerce_order_itemmeta : "has"
    
    wc_orders {
        bigint id PK
        string status
        string type
        string currency
        decimal tax_amount
        decimal total_amount
        bigint customer_id
        string billing_email
        datetime date_created_gmt
        datetime date_updated_gmt
        bigint parent_order_id
        string payment_method
        string payment_method_title
        string ip_address
        string transaction_id
        string user_agent
        text customer_note
    }
    
    wc_order_addresses {
        bigint id PK
        bigint order_id FK
        string address_type
        string first_name
        string last_name
        string company
        string address_1
        string address_2
        string city
        string state
        string postcode
        string country
        string email
        string phone
    }
    
    wc_order_operational_data {
        bigint id PK
        bigint order_id FK
        string created_via
        string woocommerce_version
        bool prices_include_tax
        bool coupon_usages_are_counted
        bool download_permission_granted
        string cart_hash
        bool new_order_email_sent
        string order_key
        bool order_stock_reduced
        datetime date_paid_gmt
        datetime date_completed_gmt
        decimal shipping_tax_amount
        decimal shipping_total_amount
        decimal discount_tax_amount
        decimal discount_total_amount
        bool recorded_sales
    }
    
    wc_orders_meta {
        bigint id PK
        bigint order_id FK
        string meta_key
        text meta_value
    }
```

The `woocommerce_order_items` and `woocommerce_order_itemmeta` tables are shared with legacy CPT storage, to preserve compatibility with item-level data abstractions.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:154-261](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:268-518]()

### Table Name Resolution

Table names use the WordPress database prefix dynamically:

| Identifier           | Table Name                         | Purpose                      |
|----------------------|----------------------------------|------------------------------|
| `orders`             | `${wpdb->prefix}wc_orders`       | Core order data              |
| `addresses`          | `${wpdb->prefix}wc_order_addresses` | Billing & shipping addresses |
| `operational_data`   | `${wpdb->prefix}wc_order_operational_data` | Operational flags & metadata |
| `meta`               | `${wpdb->prefix}wc_orders_meta`  | Flexible order metadata      |
| `items`              | `${wpdb->prefix}woocommerce_order_items` | Order items (shared with CPT) |

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:187-261]()

### Column Mappings

The `OrdersTableDataStore` class maintains mappings linking database columns across the multiple tables to corresponding `WC_Order` object properties. This facilitates transparent CRUD and query operations.

```mermaid
graph LR
    subgraph "WC_Order Properties"
        WC_ORDER["id<br/>status<br/>currency<br/>total<br/>customer_id<br/>billing_email<br/>date_created<br/>date_modified"]
    end
    
    subgraph "wc_orders Table"
        ORDERS_TBL["id<br/>status<br/>currency<br/>total_amount<br/>customer_id<br/>billing_email<br/>date_created_gmt<br/>date_updated_gmt"]
    end
    
    subgraph "wc_order_addresses Table"
        ADDR_TBL["billing_first_name<br/>billing_last_name<br/>billing_address_1<br/>shipping_first_name<br/>..."]
    end
    
    subgraph "wc_order_operational_data Table"
        OP_TBL["created_via<br/>woocommerce_version<br/>prices_include_tax<br/>date_paid_gmt<br/>date_completed_gmt<br/>..."]
    end
    
    WC_ORDER -->|order_column_mapping| ORDERS_TBL
    WC_ORDER -->|billing_address_mapping| ADDR_TBL
    WC_ORDER -->|shipping_address_mapping| ADDR_TBL
    WC_ORDER -->|operational_data_mapping| OP_TBL
```

These mappings enable highly efficient queries and updates, separating concerns among tables and avoiding expensive joins with WordPress core tables.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:268-543]()

## Architecture Components

### Data Store Selection and Switching

WooCommerce uses a hook-driven mechanism to select the appropriate order data store backend depending on whether HPOS is enabled or disabled:

```mermaid
graph TB
    WC_ORDER["WC_Order Object"]
    WC_DS["WC_Data_Store::load()"]
    FILTER["'woocommerce_order_data_store' filter"]
    COT_CONTROLLER["CustomOrdersTableController"]
    
    OTDS["OrdersTableDataStore (HPOS)"]
    CPT_DS["WC_Order_Data_Store_CPT (Legacy CPT)"]
    
    WC_ORDER -->|"load data store"| WC_DS
    WC_DS -->|"fires filter"| FILTER
    FILTER --> COT_CONTROLLER
    COT_CONTROLLER -->|"HPOS enabled"| OTDS
    COT_CONTROLLER -->|"HPOS disabled"| CPT_DS
    
    OPTION["Option: 'woocommerce_custom_orders_table_enabled'"]
    COT_CONTROLLER -.->|"checks"| OPTION
```

The `CustomOrdersTableController` intercepts the filter to provide either the custom tables data store or the legacy CPT data store based on the current feature flag.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:139-257]()

### CustomOrdersTableController

This class is the main orchestrator of the HPOS feature, handling:

- Data store selection for orders and refunds
- Display and integration of HPOS settings in WooCommerce admin
- Tools for syncing and database table management
- Coordination with the data synchronization engine

| Responsibility       | Description                                        |
|---------------------|--------------------------------------------------|
| Data store selection | Implements `woocommerce_order_data_store` filter |
| Feature enablement   | Reads and writes from `'woocommerce_custom_orders_table_enabled'` option |
| Table management     | Creates, verifies, and deletes custom order tables |
| Settings integration | Adds UI and admin sections for HPOS configuration |
| Sync coordination    | Triggers sync operations and interacts with `DataSynchronizer` |

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:28-152]()

### OrdersTableDataStore

The core `OrdersTableDataStore` class implements the CRUD operations for orders stored in custom tables. It extends legacy `Abstract_WC_Order_Data_Store_CPT` but overrides the data management to use the new four-table schema.

```mermaid
graph TB
    subgraph "OrdersTableDataStore Methods"
        CREATE["create()"]
        READ["read()"]
        UPDATE["update()"]
        DELETE["delete()"]
        QUERY["query()"]
    end
    
    subgraph "Database Operations"
        INSERT_DB["INSERT queries"]
        SELECT_DB["SELECT joins queries"]
        UPDATE_DB["UPDATE and INSERT ON DUPLICATE"]
        DELETE_DB["DELETE or soft delete"]
    end
    
    subgraph "Supporting Components"
        META["OrdersTableDataStoreMeta"]
        CACHE["WPCacheEngine"]
        BACKFILL["backfill_post_record()"]
    end
    
    CREATE --> INSERT_DB
    READ --> SELECT_DB
    UPDATE --> UPDATE_DB
    DELETE --> DELETE_DB
    
    CREATE -.-> BACKFILL
    UPDATE -.-> BACKFILL
    
    READ -.-> CACHE
    UPDATE -.-> CACHE
    
    CREATE -.-> META
    UPDATE -.-> META
```

The class optimizes single-query reads by joining across the HPOS tables and handles synchronization back to the CPT tables when enabled.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:26-186]()  

### Key Public Methods

| Method               | Purpose                                           | Location                          |
|----------------------|-------------------------------------------------|----------------------------------|
| `create()`           | Inserts a new order into all related custom tables | [OrdersTableDataStore.php:1768-1903]() |
| `read()`             | Reads order data using a single joined query     | [OrdersTableDataStore.php:1905-2012]() |
| `update()`           | Updates row data for an order in all tables       | [OrdersTableDataStore.php:2013-2158]() |
| `delete()`           | Deletes or trashes an order                        | [OrdersTableDataStore.php:2160-2243]() |
| `backfill_post_record()` | Synchronizes order data back to CPT tables (post/postmeta) | [OrdersTableDataStore.php:669-727]() |
| `get_order_data_for_ids()` | Batch fetches multiple orders via optimized query  | [OrdersTableDataStore.php:1567-1679]() |

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:1768-2243]()

## Data Synchronization System

### DataSynchronizer Class Overview

`DataSynchronizer` is responsible for keeping the legacy CPT tables and the HPOS custom tables in sync when sync mode or migration mode is active.

```mermaid
graph TB
    subgraph "Sync Triggers"
        REALTIME["Order lifecycle hooks"]
        BACKGROUND["Batch sync via background processing"]
        MANUAL["Manual sync via admin/UI"]
    end
    
    subgraph "DataSynchronizer"
        PENDING["get_ids_of_orders_pending_sync()"]
        BATCH["get_next_batch_to_process()"]
        PROCESS["process_batch()"]
        MIGRATOR["PostsToOrdersMigrationController"]
    end
    
    subgraph "Sync Direction Decision"
        AUTH_CHECK{"Check authoritative data source"}
        CPT_TO_HPOS["Sync CPT → HPOS"]
        HPOS_TO_CPT["Backfill HPOS → CPT"]
    end
    
    subgraph "Storage Backends"
        CPT["wp_posts / wp_postmeta"]
        HPOS["wc_orders / wc_order_*"]
    end
    
    REALTIME --> PENDING
    BACKGROUND --> PENDING
    MANUAL --> PENDING
    
    PENDING --> BATCH
    BATCH --> PROCESS
    PROCESS --> AUTH_CHECK
    
    AUTH_CHECK -->|CPT authoritative| CPT_TO_HPOS
    AUTH_CHECK -->|HPOS authoritative| HPOS_TO_CPT
    
    CPT_TO_HPOS --> MIGRATOR
    HPOS_TO_CPT -.-> HPOS
    
    MIGRATOR --> HPOS
    CPT_TO_HPOS -.-> CPT
    HPOS_TO_CPT -.-> CPT
```

The class registers real-time hooks for create/update/delete interactions and supports batch background processing for bulk migrations or resync.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:1-155]()

### Synchronization Modes

Synchronization can run in three background modes, configured via the option `'woocommerce_custom_orders_table_background_sync_mode'`:

| Mode       | Value      | Behavior                                      |
|------------|------------|-----------------------------------------------|
| Interval   | `interval` | Sync happens on schedule (default: hourly)    |
| Continuous | `continuous` | Sync processor runs continuously on shutdown |
| Off        | `off`      | No background sync; only real-time sync       |

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:43-48](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:231-251]()

### Real-time Sync Hooks

When sync is enabled (`woocommerce_custom_orders_table_data_sync_enabled`), the synchronizer listens to WooCommerce order lifecycle events:

```mermaid
sequenceDiagram
    participant User
    participant WC_Order
    participant DataStore
    participant Synchronizer
    participant CPT_DataStore
    participant HPOS_DataStore

    User->>WC_Order: save()
    WC_Order->>DataStore: update()
    
    alt HPOS Authoritative Mode
        DataStore->>HPOS_DataStore: update HPOS tables
        HPOS_DataStore-->>DataStore: success
        DataStore->>Synchronizer: handle_updated_order()
        Synchronizer->>CPT_DataStore: backfill_post_record()
    else CPT Authoritative Mode
        DataStore->>CPT_DataStore: update wp_posts
        CPT_DataStore-->>DataStore: success
        DataStore->>Synchronizer: handle_updated_order()
        Synchronizer->>HPOS_DataStore: migrate order to HPOS
    end
```

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:100-127]()

### Detecting Orders Pending Sync

`DataSynchronizer` detects orders needing synchronization by comparing both storage systems, checking for:

- Orders missing in one storage
- Different last-modified timestamps
- Orders marked deleted in one system

```mermaid
graph TD
    START["get_current_orders_pending_sync_count()"]

    subgraph "Query Logic"
        QUERY["query_orders_pending_sync_count()"]
        MISS_IN_CPT{{"Orders missing in CPT"}}
        MISS_IN_HPOS{{"Orders missing in HPOS"}}
        DIFF_DATE{{"Orders with different update dates"}}
        DELETED_CHECK{{"Deleted flagged orders"}}
    end

    COUNT["Sum all counts"]
    CACHE["Cache pending count"]

    START --> QUERY
    QUERY --> MISS_IN_CPT
    QUERY --> MISS_IN_HPOS
    QUERY --> DIFF_DATE
    QUERY --> DELETED_CHECK

    MISS_IN_CPT --> COUNT
    MISS_IN_HPOS --> COUNT
    DIFF_DATE --> COUNT
    DELETED_CHECK --> COUNT
    
    COUNT --> CACHE
```

This count drives batch processing and UI indications.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:463-535]()

### Batch Processing Interface

`DataSynchronizer` implements `BatchProcessorInterface` to process order synchronization in batches:

| Method                | Description                             |
|-----------------------|--------------------------------------|
| `get_next_batch_to_process()` | Returns next batch of order IDs to sync (default batch size 250) |
| `process_batch()`      | Synchronizes the batch of orders      |
| `get_total_pending_count()` | Returns number of orders pending sync |
| `get_batch_size()`     | Returns batch size                     |

Batch processing integrates with WooCommerce's batch processing framework to automate syncing.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:798-936]()

## Query System

### OrdersTableQuery Class

The `OrdersTableQuery` class provides a `WP_Query`-like interface to query orders stored in the custom tables. It supports a rich set of query parameters and is optimized for performance by using SQL joins and filters.

```mermaid
graph TB
    subgraph "Input Query"
        ARGS["Raw query args"]
        REMAP["Remap legacy WP_Query args"]
        VALIDATE["Sanitize and validate inputs"]
    end

    subgraph "Query Components"
        FIELDS["Fields to SELECT"]
        JOIN["Table JOIN clauses"]
        WHERE["WHERE conditions"]
        ORDERBY["ORDER BY clause"]
        LIMIT["LIMIT and OFFSET"]
    end

    subgraph "Execute Query"
        SQL_GEN["Build final SQL"]
        EXECUTE["Run query against DB"]
        RESULT["Return order IDs"]
    end

    subgraph "Subqueries"
        FIELD_Q["OrdersTableFieldQuery"]
        META_Q["OrdersTableMetaQuery"]
        DATE_Q["WP_Date_Query"]
        SEARCH_Q["OrdersTableSearchQuery"]
    end

    ARGS --> REMAP --> VALIDATE
    VALIDATE --> FIELDS
    VALIDATE --> JOIN
    VALIDATE --> WHERE
    VALIDATE --> ORDERBY
    VALIDATE --> LIMIT
    
    WHERE -.-> FIELD_Q
    WHERE -.-> META_Q
    WHERE -.-> DATE_Q
    WHERE -.-> SEARCH_Q
    
    FIELDS --> SQL_GEN
    JOIN --> SQL_GEN
    WHERE --> SQL_GEN
    ORDERBY --> SQL_GEN
    LIMIT --> SQL_GEN
    
    SQL_GEN --> EXECUTE --> RESULT
```

This class enables flexible, performant querying directly on HPOS tables with fallback and compatibility for legacy arguments.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableQuery.php:22-213]()

### Query Argument Remapping

Many legacy `WP_Query` query variables are remapped to their HPOS column equivalents for compatibility:

| WP_Query Arg     | HPOS Column/Parameter          | Note                    |
|------------------|-------------------------------|-------------------------|
| `post_status`    | `status`                      | from `wc_orders.status`  |
| `post_date`      | `date_created`                | mapped to `wc_orders.date_created_gmt` |
| `post_modified`  | `date_updated`                | mapped to `wc_orders.date_updated_gmt` |
| `post__in`       | `id`                         | order ID filter          |
| `customer_user`  | `customer_id`                 | filters on `wc_orders.customer_id` |
| `order_currency` | `currency`                   | filters on `wc_orders.currency` |

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableQuery.php:264-341]()

### Query Optimization Strategies

- **Single-Query Reads:** All related order data is fetched with a single SQL query that joins the four HPOS tables.
- **Selective Fields:** The query builder selects only the necessary columns depending on requested return data.
- **Indexed Columns:** Common filter columns are indexed for fast lookups.
- **Caching:** Integration with WP object caching (`WPCacheEngine`) minimizes repeated database hits.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:1567-1679]()

### Full-Text Search Support

When enabled via the `woocommerce_hpos_fts_index_enabled` option, HPOS utilizes full-text search (FTS) indexes on address and order item columns. This provides faster and more accurate text-based searches compared to traditional `LIKE` queries.

```mermaid
graph LR
    SEARCH["Search Query"]
    CHECK_FTS{"Is FTS Index Enabled?"}

    subgraph "With FTS"
        MATCH_ADDR["MATCH against address columns"]
        MATCH_ITEMS["MATCH against product name columns"]
        FAST_RESULTS["Fast and accurate search"]
    end

    subgraph "Without FTS"
        LIKE_QUERY["LIKE queries on text columns"]
        SLOW_RESULTS["Slower and less relevant"]
    end

    SEARCH --> CHECK_FTS
    CHECK_FTS -->|Yes| MATCH_ADDR
    CHECK_FTS -->|Yes| MATCH_ITEMS
    CHECK_FTS -->|No| LIKE_QUERY

    MATCH_ADDR --> FAST_RESULTS
    MATCH_ITEMS --> FAST_RESULTS
    LIKE_QUERY --> SLOW_RESULTS
```

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:52-56](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:352-396]()

## Feature Management

### Enabling and Managing HPOS

The `FeaturesController` manages HPOS as a toggleable feature, tracking plugin compatibility and allowing safe enablement only when no incompatible plugins exist unless forcibly overridden.

```mermaid
graph TB
    ADMIN_ENABLE["Admin or WP-CLI enables HPOS"]

    subgraph "Pre-enable Checks"
        TABLES_EXIST{"Do required tables exist?"}
        CREATE_TABLES["Create tables via DataSynchronizer"]
        SYNC_PENDING{"Are there orders pending sync?"}
    end

    subgraph "Compatibility"
        INCOMPATIBLE_PLUGINS{"Are incompatible plugins active?"}
        FORCE_ALLOW["Override incompatibility?"]
    end

    ENABLE_RESULT["HPOS enabled / blocked"]

    ADMIN_ENABLE --> TABLES_EXIST
    TABLES_EXIST -->|No| CREATE_TABLES
    CREATE_TABLES --> TABLES_EXIST
    TABLES_EXIST -->|Yes| SYNC_PENDING

    SYNC_PENDING --> INCOMPATIBLE_PLUGINS
    INCOMPATIBLE_PLUGINS --> FORCE_ALLOW

    FORCE_ALLOW -->|No| ENABLE_RESULT
    FORCE_ALLOW -->|Yes| ENABLE_RESULT
    INCOMPATIBLE_PLUGINS -->|No| ENABLE_RESULT
```

HPOS is typically enabled via the WooCommerce admin features page, WP-CLI commands, or programmatically by setting the option `woocommerce_custom_orders_table_enabled`.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:432-472]()

### Database Table Creation and Deletion

The custom tables are created and deleted using WordPress's `dbDelta()` function:

| Method                         | Purpose                                          |
|--------------------------------|-------------------------------------------------|
| `DataSynchronizer::create_database_tables()` | Creates all HPOS database tables              |
| `DataSynchronizer::check_orders_table_exists()` | Verifies if tables exist                        |
| `DataSynchronizer::delete_database_tables()` | Deletes all HPOS custom tables                   |

The table schema is retrieved via `OrdersTableDataStore::get_database_schema()`.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:157-219]()

### Plugin Compatibility System

Plugins can declare compatibility or incompatibility with HPOS through functions (like `declare_compatibility('custom_order_tables')`). The `FeaturesController` tracks these declarations:

```mermaid
graph TB
    PLUGIN["Plugin declares HPOS compatibility/incompatibility"]

    subgraph "Declaration"
        DECLARE_COMPAT["declare_compatibility('custom_order_tables')"]
        DECLARE_INCOMPAT["declare_incompatibility('custom_order_tables')"]
    end

    FEATURES_CTRL["FeaturesController"]

    subgraph "Compatibility Data Stores"
        COMPAT_BY_PLUGIN["compatibility_info_by_plugin"]
        COMPAT_BY_FEATURE["compatibility_info_by_feature"]
    end

    UI_WARNINGS["Admin UI Compatibility Warnings"]
    ENABLE_CHECKS["Enablement Validation Logic"]

    PLUGIN --> DECLARE_COMPAT
    PLUGIN --> DECLARE_INCOMPAT
    DECLARE_COMPAT --> FEATURES_CTRL
    DECLARE_INCOMPAT --> FEATURES_CTRL
    FEATURES_CTRL --> COMPAT_BY_PLUGIN
    FEATURES_CTRL --> COMPAT_BY_FEATURE
    COMPAT_BY_PLUGIN --> UI_WARNINGS
    COMPAT_BY_FEATURE --> UI_WARNINGS
    COMPAT_BY_FEATURE --> ENABLE_CHECKS
```

This ensures safe enablement and administration of the feature.

**Sources:**  
[plugins/woocommerce/src/Internal/Features/FeaturesController.php:37-279]()

## Migration Process

### CLI Migration Commands

WooCommerce provides WP-CLI commands to manage migration to HPOS:

| Command                     | Description                            |
|-----------------------------|------------------------------------|
| `wp wc hpos sync`            | Synchronize orders between tables   |
| `wp wc hpos verify_data`     | Verify data integrity and consistency |
| `wp wc hpos count_unmigrated`| Count orders pending migration        |
| `wp wc hpos backfill`        | Backfill data from HPOS to CPT      |
| `wp wc hpos status`          | Show HPOS status                     |
| `wp wc hpos diff`            | Show data differences between tables|

These commands facilitate controlled migration and verification.

**Sources:**  
[plugins/woocommerce/src/Database/Migrations/CustomOrderTable/CLIRunner.php:20-85]()

### Migration Flow Summary

```mermaid
sequenceDiagram
    participant Admin
    participant SettingsPage
    participant DataSynchronizer
    participant BatchProcessor
    participant Migrator
    participant HPOS
    participant CPT

    Admin->>SettingsPage: Enable "Order data sync"
    SettingsPage->>DataSynchronizer: Enable sync option
    DataSynchronizer->>DataSynchronizer: create_database_tables()
    DataSynchronizer->>BatchProcessor: enqueue batch sync processor

    loop Batch Processing
        BatchProcessor->>DataSynchronizer: get_next_batch_to_process()
        DataSynchronizer-->>BatchProcessor: List of order IDs
        BatchProcessor->>DataSynchronizer: process_batch()
        DataSynchronizer->>Migrator: migrate_orders()
        Migrator->>CPT: read legacy data
        Migrator->>HPOS: write to custom tables
    end

    DataSynchronizer-->>Admin: Migration complete notification

    Admin->>SettingsPage: Switch to HPOS authoritative mode
    SettingsPage->>DataSynchronizer: Check pending sync count
    DataSynchronizer-->>SettingsPage: Confirm ready
    SettingsPage->>Admin: HPOS activated
```

This process ensures safe, gradual migration without data loss.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:280-298](),  
[plugins/woocommerce/src/Database/Migrations/CustomOrderTable/CLIRunner.php:181-274]()

### Verification and Rollback

The HPOS migration framework supports:

- **Data verification:** Compare order data between CPT and HPOS using WP-CLI commands to detect discrepancies.
- **Automatic re-migration:** Fix detected issues by re-migrating affected orders.
- **Safe rollback:** The system can switch back to CPT authoritative mode if necessary.
- **Cleanup tools:** The `LegacyDataCleanup` class ensures removal of stale CPT data after migration.

**Sources:**  
[plugins/woocommerce/src/Database/Migrations/CustomOrderTable/CLIRunner.php:349-498]()

## Caching and Performance

### Data Store Caching

To improve performance, `OrdersTableDataStore` supports an internal caching layer powered by the `WPCacheEngine`. When enabled via the option `'woocommerce_hpos_datastore_caching_enabled'`, reads first check cached order objects, falling back to database queries if cache misses occur.

```mermaid
graph LR
    READ_CALL["read(order)"]
    CACHE_CHECK{"Is order in cache?"}
    DB_QUERY["Run DB query"]
    CACHE_SET["Cache order data"]
    RETURN["Return order"]

    UPDATE_CALL["update(order)"]
    CACHE_CLEAR["Clear order cache"]

    READ_CALL --> CACHE_CHECK
    CACHE_CHECK -->|Yes| RETURN
    CACHE_CHECK -->|No| DB_QUERY
    DB_QUERY --> CACHE_SET
    CACHE_SET --> RETURN

    UPDATE_CALL --> CACHE_CLEAR
    CACHE_CLEAR -.->|invalidate cache| CACHE_CHECK
```

Caching reduces database load and improves responsiveness.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:546-610](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:57](),  
[plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:203-210]()

### Batch Read Optimization

The method `get_order_data_for_ids()` in `OrdersTableDataStore` optimizes batch reads by consolidating multiple order IDs into a single SQL query with joins across the HPOS tables. It merges cached results with new data for efficient caching and retrieval.

```mermaid
graph TD
    INPUT["Order IDs array"]
    CACHE_LOOKUP["Check cache for each ID"]
    UNCACHED_IDS["Collect uncached IDs"]

    subgraph Single_Query
        SQL_QUERY["SELECT join query for uncached IDs"]
        RESULT_PARSE["Parse query results into arrays"]
    end

    CACHE_WRITE["Cache newly fetched orders"]
    MERGE_RESULTS["Merge cached + fetched"]
    OUTPUT["Return full data array"]

    INPUT --> CACHE_LOOKUP
    CACHE_LOOKUP --> UNCACHED_IDS
    UNCACHED_IDS -->|if not empty| SQL_QUERY
    SQL_QUERY --> RESULT_PARSE
    RESULT_PARSE --> CACHE_WRITE
    CACHE_WRITE --> MERGE_RESULTS
    CACHE_LOOKUP --> MERGE_RESULTS
    MERGE_RESULTS --> OUTPUT
```

This approach avoids multiple round-trips to the database during bulk operations.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:1567-1679]()

## Internal Meta Keys

Both the legacy CPT data store and the HPOS data store maintain a list of **internal meta keys**. These are meta keys that are stored in dedicated columns or tables rather than in generic postmeta/meta tables, enabling optimized access.

| Meta Key Category   | Example Keys                                                                         |
|---------------------|-------------------------------------------------------------------------------------|
| Customer            | `_customer_user`, `_customer_ip_address`, `_customer_user_agent`                    |
| Payment             | `_payment_method`, `_payment_method_title`, `_transaction_id`                       |
| Billing Address     | `_billing_first_name`, `_billing_last_name`, `_billing_company`, `_billing_address_1`, etc. |
| Shipping Address    | `_shipping_first_name`, `_shipping_last_name`, `_shipping_company`, `_shipping_address_1`, etc. |
| Order Amounts       | `_cart_discount`, `_cart_discount_tax`, `_order_shipping`, `_order_shipping_tax`, `_order_tax`, `_order_total` |
| Order Dates         | `_completed_date`, `_paid_date`, `_date_completed`, `_date_paid`                    |
| Flags & States      | `_recorded_sales`, `_recorded_coupon_usage_counts`, `_download_permissions_granted`, `_order_stock_reduced`, `_new_order_email_sent` |
| Other               | `_order_key`, `_order_currency`, `_created_via`, `_order_version`, `_prices_include_tax` |

Handling these keys specially prevents redundant metadata storage and accelerates common queries and updates.

**Sources:**  
[plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:61-114](),  
[plugins/woocommerce/includes/data-stores/abstract-wc-order-data-store-cpt.php:34-50]()

---

This concludes the high-level overview of Data Storage and HPOS. For implementation details, synchronization workflow, query internals, and legacy storage mechanics, please consult the child pages linked below:

- [HPOS Architecture Overview](#4.1)  
- [Data Synchronization Engine](#4.2)  
- [OrdersTableDataStore Implementation](#4.3)  
- [Legacy CPT Data Store](#4.4)  
- [Product Attributes Lookup Table](#4.5)  

**Sources for this page content:**  
- [plugins/woocommerce/src/Internal/DataStores/Orders/CustomOrdersTableController.php:1-257]()  
- [plugins/woocommerce/src/Internal/DataStores/Orders/DataSynchronizer.php:1-155, 43-48, 100-127, 231-251, 463-535, 798-936]()  
- [plugins/woocommerce/src/Internal/DataStores/Orders/OrdersTableDataStore.php:26-186, 61-114, 154-261, 268-543, 546-610, 669-727, 1567-1679, 1768-2243]()  
- [plugins/woocommerce/includes/data-stores/abstract-wc-order-data-store-cpt.php:34-50]()  
- [plugins/woocommerce/src/Internal/Features/FeaturesController.php:37-279]()  
- [plugins/woocommerce/src/Database/Migrations/CustomOrderTable/CLIRunner.php:20-85,181-274,349-498]()

---

