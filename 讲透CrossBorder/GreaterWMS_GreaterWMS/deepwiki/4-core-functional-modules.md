<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 4 Core Functional Modules · fetched 2026-11-17 -->

# Core Functional Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asn/serializers.py](asn/serializers.py)
- [asn/views.py](asn/views.py)
- [cyclecount/filter.py](cyclecount/filter.py)
- [cyclecount/models.py](cyclecount/models.py)
- [cyclecount/serializers.py](cyclecount/serializers.py)
- [cyclecount/urls.py](cyclecount/urls.py)
- [cyclecount/views.py](cyclecount/views.py)
- [dn/serializers.py](dn/serializers.py)
- [dn/views.py](dn/views.py)
- [stock/views.py](stock/views.py)
- [templates/dist/spa/index.html](templates/dist/spa/index.html)
- [templates/src/boot/axios_request.js](templates/src/boot/axios_request.js)
- [templates/src/i18n/ja/index.js](templates/src/i18n/ja/index.js)
- [templates/src/i18n/zh-hans/index.js](templates/src/i18n/zh-hans/index.js)
- [templates/src/i18n/zh-hant/index.js](templates/src/i18n/zh-hant/index.js)
- [templates/src/layouts/MainLayout.vue](templates/src/layouts/MainLayout.vue)
- [templates/src/pages/Index.vue](templates/src/pages/Index.vue)
- [templates/src/pages/dashboard/dashboard.vue](templates/src/pages/dashboard/dashboard.vue)
- [templates/src/pages/goods/goodslist.vue](templates/src/pages/goods/goodslist.vue)
- [templates/src/pages/inbound/asn.vue](templates/src/pages/inbound/asn.vue)
- [templates/src/pages/outbound/dn.vue](templates/src/pages/outbound/dn.vue)
- [templates/src/pages/staff/stafflist.vue](templates/src/pages/staff/stafflist.vue)
- [templates/src/router/routes.js](templates/src/router/routes.js)
- [utils/datasolve.py](utils/datasolve.py)

</details>



This page provides an overview of the main functional modules that form the core of the GreaterWMS system. It describes the key operational components, their interactions, and how they work together to provide comprehensive warehouse management capabilities. 

For information about the system architecture, see [System Architecture](#1.2). For development guides on extending these modules, see [Extending the System](#5.3).

## Module Overview

GreaterWMS is organized into several primary functional modules that handle different aspects of warehouse operations. These modules work together to create a complete warehouse management solution.

```mermaid
flowchart TB
    subgraph "Core Functional Modules"
        direction LR
        Inbound["Inbound Management (ASN)"]
        Outbound["Outbound Management (DN)"]
        Stock["Stock Management"]
        CycleCount["Cycle Count"]
        Goods["Goods Management"]
        Warehouse["Warehouse Configuration"]
        Staff["User & Staff Management"]
        Driver["Driver Management"]
        Upload["Upload Center"]
        Download["Download Center"]

        Stock --- Inbound
        Stock --- Outbound
        Stock --- CycleCount
        Inbound --> Stock
        Outbound --> Stock
        Goods --> Inbound
        Goods --> Outbound
        Warehouse --> Stock
        Staff --> Inbound
        Staff --> Outbound
        Driver --> Outbound
        Upload --> Goods
        Download --> Inbound
        Download --> Outbound
    end
```

Sources:
- [templates/src/layouts/MainLayout.vue:302-470]()
- [templates/src/router/routes.js:31-440]()

## Inbound Management (ASN)

The Inbound Management module handles all aspects of receiving goods into the warehouse through a structured workflow called ASN (Advance Shipping Notice). 

### ASN Status Flow

```mermaid
stateDiagram-v2
    [*] --> "ASN Created"
    "ASN Created" --> "Pre-Delivery" : Confirm Delivery
    "Pre-Delivery" --> "Pre-Load" : Finish Loading
    "Pre-Load" --> "Pre-Sort" : Confirm Pre-Sort
    "Pre-Sort" --> "Sorting" : Sort Stock
    "Sorting" --> "ASN Finished" : Complete Sorting
    "Sorting" --> "Shortage" : Record Shortage
    "Sorting" --> "More" : Record Excess
    "Shortage" --> "ASN Finished"
    "More" --> "ASN Finished"
```

Sources:
- [asn/views.py:34-552]()
- [templates/src/pages/inbound/asn.vue:1-130]()

### ASN Process Components

The ASN process consists of several key components:

1. **ASN Creation**: A new receipt notice is created with a unique ASN code.
2. **Supplier Association**: Each ASN is associated with a supplier.
3. **Goods Detail**: Details of expected goods including quantity, weight, and volume.
4. **Status Tracking**: ASN progresses through different statuses from creation to completion.
5. **Stock Updates**: Updates the available stock quantities at each stage.

```mermaid
classDiagram
    class AsnListModel {
        +asn_code: String
        +asn_status: Integer
        +supplier: String
        +total_weight: Float
        +total_volume: Float
        +total_cost: Float
        +is_delete: Boolean
    }
    
    class AsnDetailModel {
        +asn_code: String
        +supplier: String
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +goods_weight: Float
        +goods_volume: Float
        +goods_cost: Float
        +asn_status: Integer
        +is_delete: Boolean
    }
    
    AsnListModel "1" -- "many" AsnDetailModel : contains
```

Sources:
- [asn/views.py:34-135]()
- [asn/serializers.py:1-20]()

### Key ASN Workflow Operations

1. **Create ASN**: 
   - Creates an ASN with a unique code
   - No supplier is initially associated

2. **Add ASN Details**:
   - Associates a supplier with the ASN
   - Adds product details (goods code, quantity)
   - Calculates weight, volume, and transportation fees

3. **Confirm Delivery**:
   - Changes ASN status to "Pre-Load"
   - Updates stock quantities in pre-load status

4. **Complete Unloading**:
   - Changes ASN status to "Pre-Sort"
   - Updates stock quantities in pre-sort status

5. **Complete Sorting**:
   - Changes ASN status to "Finished"
   - Updates final stock quantities

6. **Handle Discrepancies**:
   - Records shortages or excess
   - Updates inventory accordingly

Sources:
- [asn/views.py:86-290]()
- [asn/views.py:487-590]()

## Outbound Management (DN)

The Outbound Management module handles all aspects of shipping goods out of the warehouse through a structured workflow centered around DN (Delivery Note).

### DN Status Flow

```mermaid
stateDiagram-v2
    [*] --> "DN Created"
    "DN Created" --> "New Order" : Confirm Order
    "New Order" --> "Pick Stock" : Generate Picking List
    "Pick Stock" --> "Picked Stock" : Confirm Picking
    "Picked Stock" --> "Shipped" : Dispatch
    "Picked Stock" --> "Back Order" : Create Back Order
    "Shipped" --> "Received" : Confirm Receipt
    "Back Order" --> "Pick Stock" : Release Back Order
```

Sources:
- [dn/views.py:36-440]()
- [templates/src/pages/outbound/dn.vue:1-130]()

### DN Process Components

The DN process consists of several key components:

1. **DN Creation**: A new delivery note is created with a unique DN code.
2. **Customer Association**: Each DN is associated with a customer.
3. **Goods Detail**: Details of goods to be shipped including quantity, weight, and volume.
4. **Picking List**: Generation of picking instructions for warehouse staff.
5. **Status Tracking**: DN progresses through different statuses from creation to delivery.
6. **Stock Updates**: Updates the available stock quantities at each stage.

```mermaid
classDiagram
    class DnListModel {
        +dn_code: String
        +dn_status: Integer
        +customer: String
        +total_weight: Float
        +total_volume: Float
        +total_cost: Float
        +is_delete: Boolean
    }
    
    class DnDetailModel {
        +dn_code: String
        +customer: String
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +pick_qty: Integer
        +picked_qty: Integer
        +intransit_qty: Integer
        +delivery_actual_qty: Integer
        +goods_weight: Float
        +goods_volume: Float
        +goods_cost: Float
        +is_delete: Boolean
    }
    
    class PickingListModel {
        +dn_code: String
        +bin_name: String
        +goods_code: String
        +pick_qty: Integer
        +picked_qty: Integer
        +pick_status: Integer
        +is_delete: Boolean
    }
    
    DnListModel "1" -- "many" DnDetailModel : contains
    DnDetailModel "1" -- "many" PickingListModel : generates
```

Sources:
- [dn/views.py:36-142]()
- [dn/serializers.py:1-40]()

### Key DN Workflow Operations

1. **Create DN**: 
   - Creates a DN with a unique code
   - No customer is initially associated

2. **Add DN Details**:
   - Associates a customer with the DN
   - Adds product details (goods code, quantity)
   - Calculates weight, volume, and transportation fees

3. **Confirm Order**:
   - Changes DN status to "New Order"
   - Reserves stock for the order

4. **Generate Picking List**:
   - Creates picking instructions for warehouse staff
   - Specifies which bins to pick from

5. **Confirm Picking**:
   - Updates quantities that have been picked
   - Changes DN status to "Picked"

6. **Dispatch**:
   - Associates a driver with the shipment
   - Changes DN status to "Shipped"
   - Updates inventory

7. **Confirm Receipt**:
   - Records actual quantities received
   - Handles any discrepancies

Sources:
- [dn/views.py:95-305]()
- [dn/views.py:460-639]()

## Stock Management

The Stock Management module is the central component that tracks all inventory within the warehouse. It maintains accurate counts of goods across different status categories and locations.

### Stock Data Structure

```mermaid
classDiagram
    class StockListModel {
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +onhand_stock: Integer
        +can_order_stock: Integer
        +ordered_stock: Integer
        +inspect_stock: Integer
        +hold_stock: Integer
        +damage_stock: Integer
        +asn_stock: Integer
        +dn_stock: Integer
        +pre_load_stock: Integer
        +pre_sort_stock: Integer
        +sorted_stock: Integer
        +pick_stock: Integer
        +picked_stock: Integer
        +back_order_stock: Integer
    }
    
    class StockBinModel {
        +bin_name: String
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +bin_size: String
        +bin_property: String
        +empty_label: Boolean
    }
    
    StockListModel "1" -- "many" StockBinModel : stored_in
```

Sources:
- [stock/views.py:18-84]()
- [stock/views.py:51-145]()

### Stock Flow Between Statuses

```mermaid
flowchart LR
    subgraph "Inbound Flow"
        direction TB
        asn_stock["ASN Stock"]
        pre_load_stock["Pre-Load Stock"]
        pre_sort_stock["Pre-Sort Stock"]
        sorted_stock["Sorted Stock"]
        
        asn_stock --> pre_load_stock
        pre_load_stock --> pre_sort_stock
        pre_sort_stock --> sorted_stock
        sorted_stock --> onhand_stock
    end
    
    subgraph "Inventory Categories"
        direction TB
        onhand_stock["On-Hand Stock"]
        can_order_stock["Can Order Stock"]
        hold_stock["Hold Stock"]
        inspect_stock["Inspection Stock"]
        damage_stock["Damage Stock"]
    end
    
    subgraph "Outbound Flow"
        direction TB
        dn_stock["DN Stock"]
        pick_stock["Pick Stock"]
        picked_stock["Picked Stock"]
        back_order_stock["Back Order Stock"]
        
        onhand_stock --> dn_stock
        dn_stock --> pick_stock
        pick_stock --> picked_stock
        pick_stock -.-> back_order_stock
    end
```

Sources:
- [stock/views.py:100-142]()
- [asn/views.py:126-132]()
- [dn/views.py:132-136]()

### Bin Management

Bin management is a critical component of stock management, handling the physical location of goods in the warehouse:

1. **Bin Properties**:
   - Regular: Normal storage locations
   - Damage: For damaged goods
   - Inspection: For goods requiring inspection
   - Holding: For goods on hold

2. **Stock Movement Operations**:
   - Move stock between bins
   - Update bin status (empty/occupied)
   - Track stock by bin location

3. **Inventory Status Update**:
   - Moving goods between bins with different properties updates their inventory category
   - For example, moving from a Regular bin to a Damage bin changes the goods status to damaged

Sources:
- [stock/views.py:86-192]()

### Cycle Count

The Cycle Count module allows for periodic inventory verification:

1. **Scheduled Cycle Counts**:
   - System can generate cycle count tasks based on time periods
   - Daily cycle counts focus on specific areas/items

2. **Manual Cycle Counts**:
   - Users can initiate manual counts for specific items
   - Records discrepancies between system and physical counts

3. **Inventory Adjustments**:
   - System updates inventory based on count results
   - Maintains a record of all adjustments for audit purposes

```mermaid
classDiagram
    class CyclecountModeDayModel {
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +physical_inventory: Integer
        +difference: Integer
        +cyclecount_status: Integer
    }
    
    class QTYRecorder {
        +mode_code: String
        +bin_name: String
        +goods_code: String
        +goods_desc: String
        +goods_qty: Integer
        +creater: String
    }
    
    CyclecountModeDayModel -- QTYRecorder : records_changes
```

Sources:
- [cyclecount/views.py:48-104]()
- [cyclecount/models.py:3-20]()

## Goods Management

The Goods Management module handles all aspects of product information and classification. It serves as the master data repository for all items in the warehouse.

### Goods Data Structure

```mermaid
classDiagram
    class GoodsList {
        +goods_code: String
        +goods_desc: String
        +goods_name: String
        +goods_supplier: String
        +goods_weight: Float
        +goods_w: Float
        +goods_d: Float
        +goods_h: Float
        +unit_volume: Float
        +goods_unit: String
        +goods_class: String
        +goods_brand: String
        +goods_color: String
        +goods_shape: String
        +goods_specs: String
        +goods_origin: String
        +goods_cost: Float
        +goods_price: Float
    }
    
    class GoodsUnit {
        +goods_unit: String
    }
    
    class GoodsClass {
        +goods_class: String
    }
    
    class GoodsBrand {
        +goods_brand: String
    }
    
    class GoodsColor {
        +goods_color: String
    }
    
    class GoodsShape {
        +goods_shape: String
    }
    
    class GoodsSpecs {
        +goods_specs: String
    }
    
    class GoodsOrigin {
        +goods_origin: String
    }
    
    GoodsList -- GoodsUnit
    GoodsList -- GoodsClass
    GoodsList -- GoodsBrand
    GoodsList -- GoodsColor
    GoodsList -- GoodsShape
    GoodsList -- GoodsSpecs
    GoodsList -- GoodsOrigin
```

Sources:
- [templates/src/pages/goods/goodslist.vue:1-67]()
- [templates/src/i18n/zh-hans/index.js:261-332]()

### Key Goods Management Features

1. **Product Master Data**:
   - Comprehensive product attributes (dimensions, weight, etc.)
   - Classification systems (category, brand, color, etc.)
   - Cost and pricing information

2. **Bulk Import/Export**:
   - Upload product data from spreadsheets
   - Download templates for standardized imports
   - Export product lists

3. **Product Labeling**:
   - Generate and print product labels with barcodes
   - Associate products with scannable codes

4. **Product Relationships**:
   - Link products to suppliers
   - Associate items with inventory locations

Sources:
- [templates/src/pages/goods/goodslist.vue:67-300]()
- [templates/src/i18n/zh-hans/index.js:244-255]()

## Warehouse Configuration

The Warehouse Configuration module manages all aspects of physical warehouse setup, including bin locations and properties.

### Warehouse Structure

```mermaid
classDiagram
    class Warehouse {
        +warehouse_name: String
        +warehouse_city: String
        +warehouse_address: String
        +warehouse_contact: String
        +warehouse_manager: String
        +square_measure: Float
    }
    
    class BinSet {
        +bin_name: String
        +bin_size: String
        +bin_property: String
        +empty_label: Boolean
    }
    
    class BinSize {
        +bin_size: String
        +bin_size_w: Float
        +bin_size_d: Float
        +bin_size_h: Float
    }
    
    class BinProperty {
        +bin_property: String
    }
    
    Warehouse "1" -- "many" BinSet : contains
    BinSet -- BinSize : has_dimensions
    BinSet -- BinProperty : has_property
```

Sources:
- [templates/src/i18n/zh-hans/index.js:439-484]()
- [templates/src/layouts/MainLayout.vue:393-408]()

### Key Warehouse Configuration Features

1. **Warehouse Settings**:
   - Basic warehouse information (name, location, contact)
   - Space management (available area)

2. **Bin Management**:
   - Create and configure storage locations
   - Define bin dimensions and properties
   - Track bin status (empty/occupied)

3. **Label Generation**:
   - Print bin location labels with barcodes
   - Facilitate scan-based operations

4. **Multi-Warehouse Support**:
   - Support for multiple warehouses
   - Ability to switch between warehouses in the interface

Sources:
- [templates/src/layouts/MainLayout.vue:130-153]()
- [templates/src/i18n/zh-hans/index.js:439-484]()

## User and Staff Management

The User and Staff Management module handles user accounts, permissions, and staff records in the system.

### User System Structure

```mermaid
classDiagram
    class Users {
        +user_id: Integer
        +staff_name: String
        +openid: String
        +is_delete: Boolean
    }
    
    class Staff {
        +staff_name: String
        +staff_type: String
        +check_code: Integer
        +staff_status: Boolean
        +is_delete: Boolean
    }
    
    class Authentication {
        +openid: String
        +api_authorization: String
    }
    
    Users "1" -- "1" Staff : has_profile
    Users -- Authentication : has_credentials
```

Sources:
- [templates/src/pages/staff/stafflist.vue:1-40]()
- [templates/src/layouts/MainLayout.vue:185-255]()

### Key User Management Features

1. **User Types**:
   - Admin users with full permissions
   - Regular staff with role-based access
   - Supplier/Customer accounts with limited access

2. **Authentication**:
   - Token-based authentication system
   - OpenID for user identification
   - Staff check codes for verification

3. **User Management**:
   - Create and edit user accounts
   - Assign roles and permissions
   - Lock/unlock accounts

4. **Login System**:
   - Multiple login methods (admin/user)
   - Session management
   - Security features

Sources:
- [templates/src/layouts/MainLayout.vue:513-642]()
- [templates/src/boot/axios_request.js:46-190]()
- [templates/src/i18n/zh-hans/index.js:381-396]()

## Integration System

The system includes several modules that facilitate data exchange and integration with other systems:

### Upload Center

1. **Data Import**:
   - Import goods data from spreadsheets
   - Import customer/supplier information
   - Standardized templates for consistency

2. **Batch Processing**:
   - Process bulk uploads efficiently
   - Validate data during import
   - Report errors and conflicts

### Download Center

1. **Data Export**:
   - Export inbound/outbound records
   - Generate reports and data extracts
   - Create templates for data entry

2. **Report Generation**:
   - Generate and download operational reports
   - Custom date range filtering
   - Format data for external use

### API Integration

The system provides a comprehensive REST API that allows integration with:

1. **External Systems**:
   - ERP systems
   - E-commerce platforms
   - Customer/supplier systems

2. **Mobile Applications**:
   - Scanning applications
   - Driver applications
   - Field operations tools

Sources:
- [templates/src/layouts/MainLayout.vue:439-468]()
- [templates/src/i18n/zh-hans/index.js:240-257]()
- [templates/src/boot/axios_request.js:16-32]()

## Multi-Language Support

GreaterWMS provides robust internationalization support, making it usable across different regions and languages:

```mermaid
flowchart LR
    subgraph "Language Support"
        direction TB
        English["English (en-US)"]
        ChineseSimple["Chinese Simplified (zh-hans)"]
        ChineseTraditional["Chinese Traditional (zh-hant)"]
        Japanese["Japanese (ja)"]
        French["French (fr)"]
        Portuguese["Portuguese (pt)"]
        Spanish["Spanish (sp)"]
        German["German (de)"]
        Russian["Russian (ru)"]
        Arabic["Arabic (ar)"]
        Italian["Italian (it)"]
    end
```

The system automatically detects and applies the user's language preference. All UI elements, messages, and system notifications are available in multiple languages through a comprehensive translation system.

Sources:
- [templates/src/layouts/MainLayout.vue:746-758]()
- [templates/src/i18n/zh-hans/index.js:1-657]()
- [templates/src/i18n/ja/index.js:1-654]()
- [templates/src/i18n/zh-hant/index.js:1-484]()

## System Dashboard

The system provides comprehensive dashboards for monitoring warehouse operations:

### Dashboard Components

1. **Outbound Statements**:
   - Track sales volumes and trends
   - Monitor outbound performance
   - View shipping metrics

2. **Inbound Statements**:
   - Track receiving volumes
   - Monitor supplier performance
   - View inventory growth

3. **Integrated Reports**:
   - Combined inbound/outbound analytics
   - Inventory level monitoring
   - Operational efficiency metrics

```mermaid
flowchart TD
    subgraph "Dashboard System"
        direction LR
        DashboardHome["Dashboard Home"]
        OutboundDash["Outbound Dashboard"]
        InboundDash["Inbound Dashboard"]
        CombinedDash["Combined Dashboard"]
        
        DashboardHome --> OutboundDash
        DashboardHome --> InboundDash
        DashboardHome --> CombinedDash
    end
    
    subgraph "Metrics"
        direction TB
        TotalSales["Total Sales"]
        CategoryRanking["Category Sales Ranking"]
        SalesVolume["Sales Volume Ranking"]
        TotalReceipts["Total Receipts"]
        ReceivingRanking["Receiving Quantity Ranking"]
    end
    
    OutboundDash --> TotalSales
    OutboundDash --> CategoryRanking
    OutboundDash --> SalesVolume
    InboundDash --> TotalReceipts
    InboundDash --> ReceivingRanking
```

Sources:
- [templates/src/pages/dashboard/dashboard.vue:1-27]()
- [templates/src/i18n/zh-hans/index.js:173-200]()

## Mobile Scanner Support

GreaterWMS includes built-in support for mobile scanning operations, enabling efficient warehouse processes:

### Scanner Functions

1. **Barcode Scanning**:
   - Scan ASN barcodes for receiving
   - Scan DN barcodes for shipping
   - Scan product and bin barcodes for operations

2. **Mobile Operations**:
   - Perform sorting and binning via mobile device
   - Execute picking via scanner
   - Conduct cycle counts with scanner support

3. **Real-time Updates**:
   - Update inventory in real-time via scans
   - Validate operations with immediate feedback
   - Track operation progress on mobile devices

Sources:
- [templates/src/i18n/zh-hans/index.js:486-524]()
- [templates/src/layouts/MainLayout.vue:25-94]()

---

