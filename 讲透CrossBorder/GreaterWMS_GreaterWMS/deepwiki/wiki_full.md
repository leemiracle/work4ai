# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)

</details>



GreaterWMS is an open-source warehouse management system designed to streamline warehouse operations with a comprehensive set of features for inventory control, order processing, and logistics management. This document provides a high-level overview of the system architecture, core functionality, and deployment options.

For detailed information about specific components, please refer to the corresponding wiki pages: [Backend System](#2), [Frontend System](#3), [Core Functional Modules](#4), [Development Guide](#5), and [Deployment Guide](#6).

Sources: [README.md:55-60]()

## Purpose and Origin

GreaterWMS originated from Ford Asia Pacific's after-sales logistics warehousing supply chain process. The system implements industry-standard warehouse management practices while providing a flexible, multi-platform solution following the "OneAPP" philosophy - enabling users to access the system through web browsers, mobile applications, desktop applications, and scanner PDAs.

Sources: [README.md:57-59]()

## Key Features

GreaterWMS provides a comprehensive set of warehouse management capabilities:

| Feature Category | Capabilities |
|------------------|--------------|
| Infrastructure | Multiple warehouses, API documentation, i18n support |
| Management | Supplier management, Customer management, Staff management |
| Operations | Inbound/ASN processing, Outbound/DN processing, Cycle count |
| Inventory | Stock control, Safety stock monitoring, Bin management |
| Interfaces | Web UI, Mobile app (iOS/Android), Desktop app (Electron), Scanner PDA support |

Sources: [README.md:62-78]()

## System Architecture

GreaterWMS uses a modern multi-tier architecture that separates the frontend, API layer, and backend components.

```mermaid
graph TB
    subgraph "Client Interfaces"
        WebBrowser["Web Browser Interface"]
        MobileApp["Mobile App (iOS/Android)"]
        Desktop["Desktop App (Electron)"]
        Scanner["Scanner PDA"]
    end
    
    subgraph "Frontend Layer"
        WebUI["Vue.js/Quasar UI"]
        MobileUI["Cordova Mobile UI"]
    end
    
    subgraph "API Layer"
        REST["REST API Endpoints"]
        WebSocket["WebSocket Server"]
    end
    
    subgraph "Backend Layer"
        Django["Django Application"]
        DRF["Django REST Framework"]
        Auth["Authentication System"]
        I18n["Internationalization"]
    end
    
    subgraph "Data Layer"
        Database["Database"]
        FileStorage["File Storage (Media)"]
    end
    
    WebBrowser --> WebUI
    MobileApp --> MobileUI
    Desktop --> WebUI
    Scanner --> MobileUI
    
    WebUI --> REST
    WebUI --> WebSocket
    MobileUI --> REST
    
    REST --> DRF
    WebSocket --> Django
    
    DRF --> Django
    Django --> Auth
    Django --> I18n
    
    Django --> Database
    Django --> FileStorage
```

Sources: [README.md:22-26]()

### Technology Stack

The system is built using the following core technologies:

- **Backend**: Python 3.8.10, Django 4.1.2, Django REST Framework
- **Frontend**: Vue 2.6.0, Quasar CLI 1.2.1
- **Mobile**: Cordova with various device plugins
- **Server**: Daphne ASGI server, Nginx, Supervisor
- **Deployment**: Docker, Docker Compose

Sources: [README.md:22-26](), [README.md:81-89]()

## Core Business Modules

GreaterWMS organizes functionality into several interconnected business modules that handle different aspects of warehouse management.

```mermaid
graph LR
    subgraph "Core WMS Functionality"
        Inbound["Inbound Management (ASN)"]
        Outbound["Outbound Management (DN)"]
        Stock["Stock Management"]
        CycleCount["Cycle Count"]
    end
    
    subgraph "Master Data Management"
        Goods["Goods Management"]
        Warehouse["Warehouse Management"]
        BinSet["Bin Management"]
        Supplier["Supplier Management"]
        Customer["Customer Management"]
        Staff["Staff Management"]
    end
    
    Inbound --> Stock
    Outbound --> Stock
    Stock --> CycleCount
    
    Goods --> Inbound
    Goods --> Outbound
    Warehouse --> BinSet
    BinSet --> Stock
    Supplier --> Inbound
    Customer --> Outbound
    Staff --> Inbound
    Staff --> Outbound
```

Sources: [app/src/layouts/MainLayout.vue:91-217]()

### Inbound/Outbound Process Flow

The system implements standardized warehouse processes for handling goods receipt and dispatch:

```mermaid
graph TD
    subgraph "Inbound Process (ASN)"
        A1["Create ASN"] --> A2["Pre-Delivery"]
        A2 --> A3["Pre-Load"]
        A3 --> A4["Pre-Sort"]
        A4 --> A5["Sorting"]
        A5 --> A6["ASN Finished"]
        A5 -.-> A7["Shortage/Excess Handling"]
        A7 -.-> A6
        A6 --> StockI["Update Stock"]
    end
    
    subgraph "Outbound Process (DN)"
        B1["Create DN"] --> B2["Confirm Order"]
        B2 --> B3["Generate Picking List"]
        B3 --> B4["Picking"]
        B4 --> B5["Shipping"]
        B5 --> B6["Delivery"]
        B3 -.-> B7["Back Order"]
        B7 -.-> B3
        B6 --> StockO["Update Stock"]
    end
    
    StockI --> Stock["Stock Management"]
    StockO --> Stock
```

Sources: [app/src/layouts/MainLayout.vue:91-164]()

## Mobile Application Architecture

The mobile application is a crucial component of GreaterWMS, enabling warehouse staff to perform operations directly from mobile devices or PDA scanners.

```mermaid
graph TB
    subgraph "Mobile Application"
        Cordova["Cordova Container"]
        Quasar["Quasar Framework"]
        BarcodeScanner["phonegap-plugin-barcodescanner"]
        DevicePlugin["cordova-plugin-device"]
        InsomniaPlugin["cordova-plugin-insomnia"]
        VibrationPlugin["cordova-plugin-vibration"]
        DialogsPlugin["cordova-plugin-dialogs"]
        KeyboardPlugin["ionic-plugin-keyboard"]
        SplashscreenPlugin["cordova-plugin-splashscreen"]
        
        Cordova --> Quasar
        Cordova --> BarcodeScanner
        Cordova --> DevicePlugin
        Cordova --> InsomniaPlugin
        Cordova --> VibrationPlugin
        Cordova --> DialogsPlugin
        Cordova --> KeyboardPlugin
        Cordova --> SplashscreenPlugin
    end
    
    subgraph "Mobile UI Components"
        ScanApp["ScanAPP.vue"]
        UserLogin["UserLogin.vue"]
        DNAPP["DNAPP.vue"]
        AsnAPP["AsnAPP.vue"]
    end
    
    subgraph "Backend Communication"
        RESTApi["REST API"]
        Authentication["Authentication"]
    end
    
    Quasar --> ScanApp
    Quasar --> UserLogin
    Quasar --> DNAPP
    Quasar --> AsnAPP
    
    ScanApp --> RESTApi
    UserLogin --> Authentication
    DNAPP --> RESTApi
    AsnAPP --> RESTApi
    
    BarcodeScanner --> ScanApp
```

Sources: [app/src-cordova/plugins/fetch.json:1-66](), [app/src/layouts/MainLayout.vue:405-408]()

## Internationalization

GreaterWMS provides comprehensive internationalization (i18n) support with multiple languages:

| Language | Language Code |
|----------|---------------|
| English | en-US |
| Simplified Chinese | zh-hans |
| Traditional Chinese | zh-hant |
| French | fr |
| Portuguese | pt |
| Spanish | sp |
| German | de |
| Russian | ru |
| Arabic | ar |
| Italian | it |
| Japanese | ja |

The language selection is managed through the Vue I18n plugin and can be changed from the user interface.

Sources: [app/src/layouts/MainLayout.vue:277-289](), [app/src/layouts/MainLayout.vue:455-456]()

## Deployment Options

GreaterWMS supports multiple deployment options to suit different environments and requirements.

```mermaid
graph TB
    subgraph "Development Environment"
        DevBackend["daphne -p 8008 greaterwms.asgi:application"]
        DevFrontend["quasar d"]
    end
    
    subgraph "Docker Deployment"
        DockerCompose["docker-compose up -d"]
        DockerCompose --> FrontendContainer["Frontend Container"]
        DockerCompose --> BackendContainer["Backend Container"]
    end
    
    subgraph "Production Deployment"
        Nginx["Nginx Web Server"]
        Supervisor["Supervisor Process Manager"]
        Nginx --> StaticFiles["Static Files (dist/spa)"]
        Nginx --> MediaFiles["Media Files"]
        Nginx --> DjangoProxy["Proxy to Django"]
        Supervisor --> DaphneServer["Daphne ASGI Server"]
        DjangoProxy --> DaphneServer
        Nginx --> WebsocketProxy["Websocket Proxy"]
        WebsocketProxy --> DaphneServer
    end
    
    subgraph "Mobile App Deployment"
        IOSApp["iOS App Store"]
        AndroidApp["Android APKS Package"]
        CordovaBuild["quasar build -m [android, ios]"]
        CordovaBuild --> IOSApp
        CordovaBuild --> AndroidApp
    end
```

Sources: [README.md:118-124](), [README.md:126-130](), [README.md:96-102](), [README.md:152-157]()

## Getting Started

To get started with GreaterWMS:

1. Install the required dependencies:
   - Python 3.8.10
   - Node.js 14.19.3
   - Twisted (for WebSocket support)

2. Clone the repository:
   ```
   git clone https://github.com/GreaterWMS/GreaterWMS.git
   ```

3. Run the backend server:
   ```
   cd GreaterWMS
   daphne -p 8008 greaterwms.asgi:application
   ```

4. Run the frontend development server:
   ```
   cd templates
   quasar d
   ```

5. Access the API documentation at `baseurl + '/docs/'`

For Docker deployment, use:
```
cd GreaterWMS/
docker-compose up -d
```

Sources: [README.md:81-94](), [README.md:118-124](), [README.md:126-130](), [README.md:96-102]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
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

</details>



This page provides a comprehensive overview of the features and capabilities of GreaterWMS, an open-source warehouse management system designed to streamline warehouse operations. The system offers a wide range of functionalities for managing inventory, processing orders, and optimizing logistics processes. For information about the overall system architecture, see [System Architecture](#1.2).

## Core Functional Capabilities

GreaterWMS provides a comprehensive set of features for managing warehouse operations efficiently. The system is built to support the entire inventory management lifecycle from receiving goods to shipping them to customers.

```mermaid
flowchart TD
    subgraph "Core Capabilities"
        direction TB
        WMS["GreaterWMS Core System"]
        WMS --> Inbound["Inbound Management"]
        WMS --> Outbound["Outbound Management"]
        WMS --> Stock["Stock Management"]
        WMS --> CycleCount["Cycle Count"]
        WMS --> MDM["Master Data Management"]
        WMS --> Reports["Dashboards & Reports"]
        WMS --> Support["Support Functions"]
        
        Inbound --> ASN["ASN (Advance Shipping Notice)"]
        Inbound --> Receiving["Receiving Process"]
        Inbound --> Sorting["Sorting"]
        
        Outbound --> DN["DN (Delivery Note)"]
        Outbound --> Picking["Picking Process"]
        Outbound --> Shipping["Shipping"]
        
        Stock --> StockList["Stock List"]
        Stock --> BinManagement["Bin Management"]
        Stock --> StockTransfer["Stock Transfer"]
        
        MDM --> Goods["Goods Management"]
        MDM --> Supplier["Supplier Management"]
        MDM --> Customer["Customer Management"]
        MDM --> Staff["Staff Management"]
        MDM --> Driver["Driver Management"]
        
        Support --> Upload["Upload Center"]
        Support --> Download["Download Center"]
        Support --> Scanner["Scanner Module"]
    end
```

Sources:
- [README.md:62-78]()
- [templates/src/layouts/MainLayout.vue:302-469]()
- [templates/src/router/routes.js:31-127]()

### Inbound Management (ASN)

The inbound management module enables efficient handling of incoming goods through a structured workflow:

```mermaid
flowchart LR
    subgraph "Inbound Process (ASN)"
        direction LR
        A1["Create ASN"] --> A2["Pre-Delivery"]
        A2 --> A3["Pre-Load"]
        A3 --> A4["Pre-Sort"]
        A4 --> A5["Sorting"]
        A5 --> A6["ASN Finished"]
        A5 -.-> A7["Shortage/Excess Handling"]
        A7 -.-> A6
        A6 --> StockI["Update Stock"]
    end
```

Key features include:
- **ASN Management**: Create and track Advance Shipping Notices
- **Pre-delivery tracking**: Monitor expected deliveries
- **Pre-load/Pre-sort management**: Manage the stages before actual sorting
- **Sorting process**: Track and manage the sorting of received goods
- **Shortage/Excess handling**: Manage discrepancies between expected and actual received quantities

Sources:
- [templates/src/pages/inbound/asn.vue:1-1143]()
- [templates/src/router/routes.js:31-76]()
- [templates/src/layouts/MainLayout.vue:318-331]()

### Outbound Management (DN)

The outbound management module facilitates the process of fulfilling orders and shipping goods to customers:

```mermaid
flowchart LR
    subgraph "Outbound Process (DN)"
        direction LR
        B1["Create DN"] --> B2["Confirm Order"]
        B2 --> B3["Generate Picking List"]
        B3 --> B4["Picking"]
        B4 --> B5["Shipping"]
        B5 --> B6["Delivery"]
        B3 -.-> B7["Back Order"]
        B7 -.-> B3
        B6 --> StockO["Update Stock"]
    end
```

Key features include:
- **DN Management**: Create and manage Delivery Notes
- **Order confirmation**: Verify and approve orders for processing
- **Picking list generation**: Automatically generate picking instructions
- **Picking process management**: Track and manage the picking of goods
- **Shipping management**: Handle the shipping process
- **Back order handling**: Manage items that couldn't be fulfilled in the initial order
- **Proof of Delivery (POD)**: Track delivery confirmations

Sources:
- [templates/src/pages/outbound/dn.vue:1-175]()
- [templates/src/router/routes.js:77-127]()
- [templates/src/layouts/MainLayout.vue:332-347]()

### Stock Management

The stock management module provides comprehensive inventory control capabilities:

```mermaid
flowchart TD
    subgraph "Stock Management"
        StockList["Stock List"] --> OnHand["On-hand Inventory"]
        StockList --> Available["Available Stock"]
        StockList --> Reserved["Reserved Stock"]
        
        BinMgmt["Bin Management"] --> EmptyBin["Empty Bin"]
        BinMgmt --> OccupiedBin["Occupied Bin"]
        BinMgmt --> BinTransfer["Bin Transfer"]
        
        CycleCount["Cycle Count"] --> PhysicalCount["Physical Inventory"]
        CycleCount --> CountDisc["Count Discrepancies"]
        CycleCount --> CountRecorder["Count Recorder"]
        
        StockList --- BinMgmt
        BinMgmt --- CycleCount
    end
```

Key features include:
- **Stock List Management**: Track overall inventory levels
- **Bin-level tracking**: Monitor stock at the bin/location level
- **Stock transfers**: Move stock between locations
- **Cycle count**: Perform regular inventory checks
- **Empty/Occupied bin views**: Quickly identify storage space availability
- **Safety stock indicators**: Highlight when stock levels are below safety thresholds

Sources:
- [templates/src/router/routes.js:128-167]()
- [templates/src/layouts/MainLayout.vue:348-357]() 

## Master Data Management

GreaterWMS includes comprehensive master data management capabilities to maintain the foundation of warehouse operations data.

### Goods Management

The goods management module allows for detailed product information tracking:

- Product code, description, and specifications
- Physical attributes (weight, dimensions)
- Classification (units, categories, brands, colors, shapes, specifications, origins)
- Supplier information
- Pricing information (cost, selling price)
- Barcode/label printing capabilities

```mermaid
flowchart TD
    Goods["Goods Management"] --> GoodsAttr["Goods Attributes"]
    Goods --> GoodsClass["Goods Classification"]
    
    GoodsAttr --> Code["Goods Code"]
    GoodsAttr --> Desc["Description"]
    GoodsAttr --> Physical["Physical Attributes"]
    GoodsAttr --> Pricing["Pricing Information"]
    
    GoodsClass --> Unit["Units"]
    GoodsClass --> Category["Categories"]
    GoodsClass --> Brand["Brands"]
    GoodsClass --> Color["Colors"]
    GoodsClass --> Shape["Shapes"]
    GoodsClass --> Specs["Specifications"]
    GoodsClass --> Origin["Origins"]
    
    Physical --> Weight["Weight (g)"]
    Physical --> Dimensions["Dimensions (mm)"]
    Physical --> Volume["Volume"]
```

Sources:
- [templates/src/pages/goods/goodslist.vue:1-150]()
- [templates/src/i18n/zh-hans/index.js:266-332]()

### Warehouse & Bin Management

The warehouse and bin management module enables effective space management:

- Multiple warehouse support
- Bin setup and configuration
- Bin size specifications (width, depth, height)
- Bin property definitions
- Bin labeling and printing
- Empty/occupied bin tracking

```mermaid
entity Warehouse {
    warehouse_name
    warehouse_city
    warehouse_address
    warehouse_contact
    warehouse_manager
    square_measure
}

entity BinSet {
    bin_name
    bin_size
    bin_property
    empty_label
}

entity BinSize {
    bin_size
    bin_size_w (length)
    bin_size_d (width) 
    bin_size_h (height)
}

entity BinProperty {
    bin_property
}

Warehouse ||--o{ BinSet : contains
BinSet }|--|| BinSize : has
BinSet }|--|| BinProperty : has
```

Sources:
- [templates/src/i18n/zh-hans/index.js:439-485]()
- [templates/src/layouts/MainLayout.vue:398-408]()

### Supplier & Customer Management

GreaterWMS provides comprehensive stakeholder management capabilities:

- Supplier information (name, location, contact details, manager, level)
- Customer information (name, location, contact details, manager, level)
- Company information tracking
- Integration with inbound and outbound processes

```mermaid
flowchart TD
    subgraph "Stakeholder Management"
        direction TB
        Supplier["Supplier Management"] --> SupplierInfo["Supplier Information"]
        Customer["Customer Management"] --> CustomerInfo["Customer Information"]
        Company["Company Information"] --> CompanyInfo["Company Details"]
        
        SupplierInfo --> SName["Supplier Name"]
        SupplierInfo --> SCity["City"]
        SupplierInfo --> SAddress["Address"]
        SupplierInfo --> SContact["Contact"]
        SupplierInfo --> SManager["Manager"]
        SupplierInfo --> SLevel["Level"]
        
        CustomerInfo --> CName["Customer Name"]
        CustomerInfo --> CCity["City"]
        CustomerInfo --> CAddress["Address"]
        CustomerInfo --> CContact["Contact"]
        CustomerInfo --> CManager["Manager"]
        CustomerInfo --> CLevel["Level"]
    end
```

Sources:
- [templates/src/i18n/zh-hans/index.js:133-176]()

### Staff & Driver Management

The system includes capabilities for managing personnel involved in warehouse operations:

- Staff information management
- Staff type/role definition
- Staff account locking/unlocking
- Driver information tracking
- Vehicle information management
- Dispatch record keeping

```mermaid
flowchart TD
    subgraph "Personnel Management"
        direction TB
        Staff["Staff Management"] --> StaffInfo["Staff Information"]
        Driver["Driver Management"] --> DriverInfo["Driver Information"]
        Driver --> DispatchList["Dispatch Records"]
        
        StaffInfo --> SName["Staff Name"]
        StaffInfo --> SType["Staff Type"]
        StaffInfo --> SStatus["Account Status (Lock/Unlock)"]
        
        DriverInfo --> DName["Driver Name"]
        DriverInfo --> License["License Plate"]
        DriverInfo --> Contact["Contact Information"]
        
        DispatchList --> DNCode["Delivery Note Code"]
        DispatchList --> DriverAssigned["Driver Assigned"]
    end
```

Sources:
- [templates/src/pages/staff/stafflist.vue:1-113]()
- [templates/src/i18n/zh-hans/index.js:386-397]()
- [templates/src/i18n/zh-hans/index.js:223-244]()

## Additional Capabilities

### Multi-platform Support

GreaterWMS is designed to work across multiple platforms, providing flexibility in how users interact with the system:

| Platform | Type | Features |
|----------|------|----------|
| Web Interface | Browser-based | Full system access, management dashboard, reporting |
| Mobile App (iOS/Android) | Native mobile app | Scanning, ASN/DN lookup, inventory management, picking |
| Desktop App | Electron-based | Full system access, offline capabilities |
| Scanner PDA | Hardware integration | Direct scanning, inventory management, picking support |

The mobile application is particularly useful for warehouse floor operations, supporting scanning via device camera or dedicated scanners.

Sources:
- [README.md:59-60]()
- [README.md:143-162]()
- [app/src/layouts/MainLayout.vue:1-172]()

### Scanning and Barcode Support

The system includes robust scanning capabilities for efficient warehouse operations:

```mermaid
flowchart LR
    subgraph "Scanning Functionality"
        direction LR
        Scanner["Scanner Module"] --> ASNScan["ASN Scanning"]
        Scanner --> DNScan["DN Scanning"]
        Scanner --> SortScan["Sort Scanning"]
        Scanner --> BinScan["Bin Scanning"]
        Scanner --> PickScan["Pick Scanning"]
        Scanner --> ShipScan["Shipping Scan"]
        Scanner --> MoveScan["Move Scanning"]
        Scanner --> InventoryScan["Inventory Scan"]
        
        ASNScan --> ASNLookup["ASN Lookup"]
        DNScan --> DNLookup["DN Lookup"]
        SortScan --> SortProcess["Sorting Process"]
        BinScan --> PutAway["Put Away Process"]
        PickScan --> PickProcess["Picking Process"]
        ShipScan --> ShipProcess["Shipping Process"]
        MoveScan --> BinTransfer["Bin Transfer"]
        InventoryScan --> CycleCount["Cycle Count"]
    end
```

Sources:
- [templates/src/i18n/zh-hans/index.js:486-525]()
- [app/src-cordova/plugins/fetch.json:18-25]()

### Internationalization

GreaterWMS offers comprehensive multi-language support to accommodate global users:

| Language | Code | Notes |
|----------|------|-------|
| English | en-US | Default language |
| Chinese (Simplified) | zh-hans | Comprehensive support |
| Chinese (Traditional) | zh-hant | Comprehensive support |
| Japanese | ja | Comprehensive support |
| French | fr | Supported |
| Portuguese | pt | Supported |
| Spanish | sp | Supported |
| German | de | Supported |
| Russian | ru | Supported |
| Arabic | ar | Supported |
| Italian | it | Supported |

The internationalization extends to:
- User interface elements
- Error messages and notifications
- Reports and documents
- Template files for data imports/exports

Sources:
- [templates/src/layouts/MainLayout.vue:747-759]()
- [templates/src/i18n/zh-hans/index.js:1-657]()
- [templates/src/i18n/ja/index.js:1-655]()
- [templates/src/i18n/zh-hant/index.js:1-650]()

### Finance and Reporting

GreaterWMS includes financial tracking and reporting capabilities:

- Fixed asset management
- Transportation/freight cost tracking and estimation
- Outbound statements
- Inbound statements
- Combined inbound/outbound reporting
- Sales volume tracking
- Category-level sales ranking
- Receiving quantity tracking and ranking

```mermaid
flowchart TD
    subgraph "Finance and Reporting"
        direction TB
        Finance["Finance Center"] --> Capital["Fixed Assets"]
        Finance --> Freight["Transportation Costs"]
        
        Reports["Dashboards"] --> OutboundR["Outbound Reports"]
        Reports --> InboundR["Inbound Reports"]
        Reports --> CombinedR["Combined Reports"]
        
        OutboundR --> SalesTotal["Total Sales"]
        OutboundR --> SalesCat["Category Sales Ranking"]
        OutboundR --> SalesVol["Sales Volume Ranking"]
        
        InboundR --> ReceiptTotal["Total Receipts"]
        InboundR --> ReceiptCat["Category Receipt Ranking"] 
        InboundR --> ReceiptQty["Receiving Quantity Ranking"]
    end
```

Sources:
- [templates/src/pages/dashboard/dashboard.vue:1-52]()
- [templates/src/i18n/zh-hans/index.js:173-200]()
- [templates/src/i18n/zh-hans/index.js:202-222]()

### Data Import/Export

The system provides capabilities for bulk data operations:

- Upload Center for importing data (goods, customers, suppliers)
- Download Center for exporting data
- Template support for standardized imports
- ASN list and detail exports
- DN list and detail exports
- Cycle count template generation and download

Sources:
- [templates/src/i18n/zh-hans/index.js:245-262]()
- [templates/src/layouts/MainLayout.vue:438-468]()

### Authentication and Security

GreaterWMS implements a comprehensive security system for user management:

- User authentication with login/password
- Admin authentication system
- Role-based access control
- Token-based API authentication
- User account locking/unlocking
- OpenID support

```mermaid
sequenceDiagram
    participant User
    participant Auth as Authentication System
    participant API as API Layer
    participant System as GreaterWMS Core
    
    User->>Auth: Login (Username/Password)
    Auth->>Auth: Validate Credentials
    Auth->>User: Return Token (OpenID)
    User->>API: Request with Token
    API->>Auth: Validate Token
    Auth->>API: Validation Result
    API->>System: Authorized Request
    System->>API: Response
    API->>User: Response Data
```

Sources:
- [templates/src/layouts/MainLayout.vue:515-642]()
- [templates/src/boot/axios_request.js:45-191]()

### REST API and Documentation

The system includes a comprehensive API for integration with other systems:

- RESTful API design
- Authentication via token
- API documentation (Swagger/OpenAPI)
- Support for all core operations (CRUD)
- Internationalization support in API

Sources:
- [templates/src/layouts/MainLayout.vue:114-129]()
- [templates/src/boot/axios_request.js:16-45]()
- [README.md:135-141]()

## Platform Support Matrix

GreaterWMS is designed to work across multiple platforms and devices, providing flexibility for different operational needs:

| Feature | Web App | Mobile App | Desktop App | Scanner PDA |
|---------|---------|------------|-------------|------------|
| Dashboard & Reporting | ✓ | ✓ | ✓ | - |
| ASN Management | ✓ | ✓ | ✓ | ✓ |
| DN Management | ✓ | ✓ | ✓ | ✓ |
| Stock Management | ✓ | ✓ | ✓ | ✓ |
| Cycle Count | ✓ | ✓ | ✓ | ✓ |
| Master Data Management | ✓ | Limited | ✓ | - |
| Scanning Functions | - | ✓ | - | ✓ |
| Admin Functions | ✓ | Limited | ✓ | - |
| Import/Export | ✓ | - | ✓ | - |

Sources:
- [README.md:59-60]()
- [README.md:143-162]()
- [app/src/layouts/MainLayout.vue:1-172]()

## System Pre-requisites

GreaterWMS requires the following components to run properly:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.8.10 | Backend runtime |
| Django | 4.1.2 | Web framework |
| Quasar CLI | 1.2.1 | Frontend framework |
| Vue.js | 2.6.0 | JavaScript framework |
| Node.js | 14.19.3 | JavaScript runtime |
| Twisted | Latest | Required for some operations |

The system can be deployed using Docker for simplified installation or set up manually on supported platforms.

Sources:
- [README.md:21-26]()
- [README.md:80-103]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [backend_start.sh](backend_start.sh)
- [docker-compose.yml](docker-compose.yml)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)
- [web_start.sh](web_start.sh)

</details>



This page documents the overall architecture of the GreaterWMS system, detailing how the backend, frontend, and mobile components are structured and interact with each other. For information about setting up the development environment, see [Setting Up Development Environment](#5.1). For deployment instructions, see [Deployment Guide](#6).

## System Overview

GreaterWMS follows a modern multi-tier architecture with a clear separation between frontend and backend services. The system is designed to support multiple client interfaces (web browsers, mobile devices, scanners) through a unified backend.

### Core Technology Stack

| Layer | Technology | Version |
|-------|------------|---------|
| Backend | Python/Django | 3.8.10/4.1.2 |
| API | Django REST Framework | 3.14.0 |
| Server | Daphne (ASGI) | 4.0.0 |
| Frontend | Vue.js/Quasar | 2.6.0/1.2.1 |
| Mobile | Cordova | Latest |
| Database | SQLite (default) | 3 |

Sources: [requirements.txt](), [README.md:21-26]()

## High-Level Architecture

The system uses a service-oriented architecture with the following major components:

```mermaid
flowchart TB
    subgraph "User Interfaces"
        Browser["Web Browser"]
        MobileApp["Mobile App\n(iOS/Android)"]
        Desktop["Desktop App\n(Electron)"]
        Scanner["Scanner/PDA"]
    end

    subgraph "Frontend"
        VueApp["Vue.js SPA\n(Quasar Framework)"]
        MobileUI["Cordova Mobile UI"]
    end

    subgraph "Communication"
        REST["REST API\n(Django REST Framework)"]
        WS["WebSocket\n(Daphne ASGI)"]
    end

    subgraph "Backend (Django)"
        Auth["Authentication\n(JWT Token)"]
        BusinessLogic["Business Logic\nModules"]
        Models["Data Models"]
        I18n["Internationalization"]
    end

    subgraph "Persistence"
        DB[(SQLite Database)]
        MediaFiles["Media Storage"]
    end

    Browser --> VueApp
    MobileApp --> MobileUI
    Desktop --> VueApp
    Scanner --> MobileUI

    VueApp --> REST
    VueApp --> WS
    MobileUI --> REST

    REST --> Auth
    REST --> BusinessLogic
    WS --> BusinessLogic
    BusinessLogic --> Models
    Models --> DB
    BusinessLogic --> MediaFiles
```

Sources: [greaterwms/settings.py:22-65](), [README.md:55-60](), [greaterwms/urls.py:15-56]()

## Backend Architecture

The backend system is built on Django 4.1.2 with Django REST Framework for API endpoints and Daphne as the ASGI server for WebSocket support.

### Module Organization 

The backend is organized into business-specific Django apps with a clear separation of concerns:

```mermaid
flowchart LR
    Client["Client Request"] --> REST["REST API"]
    REST --> Auth["Authentication\n(utils/auth.py)"]
    Auth --> Throttle["Request Throttling\n(utils/throttle.py)"]
    Throttle --> BusinessModules["Business Modules"]
    
    subgraph "Core Infrastructure"
        Auth
        Throttle
        DB[(Database)]
    end
    
    subgraph "Business Modules"
        Warehouse["warehouse\n(Warehouse Management)"]
        Goods["goods\n(Product Management)"]
        Stock["stock\n(Inventory Control)"]
        ASN["asn\n(Inbound Management)"]
        DN["dn\n(Outbound Management)"]
        CycleCount["cyclecount\n(Inventory Counting)"]
        Binset["binset\n(Storage Locations)"]
    end
    
    BusinessModules --> DB
```

Sources: [greaterwms/settings.py:22-65](), [greaterwms/urls.py:15-56](), [utils/auth.py](), [utils/throttle.py]()

### API Layer

The system exposes a RESTful API using Django REST Framework with OpenAPI documentation. The API endpoints are organized by business module and follow a consistent pattern.

```mermaid
flowchart TD
    Client["API Client"] --> Auth["Token Authentication"]
    Auth --> API["API Endpoints"]
    
    subgraph "API Endpoints"
        Goods["goods/"]
        Warehouse["warehouse/"]
        ASN["asn/"]
        DN["dn/"]
        Stock["stock/"]
        CycleCount["cyclecount/"]
        User["login/, register/"]
    end
    
    API --> Serializer["Serializers"]
    Serializer --> Model["Models"]
    Model --> DB[(Database)]
    
    API --> Docs["API Documentation\n(/api/docs/)"]
```

Sources: [greaterwms/urls.py:15-63](), [utils/auth.py:4-20](), [greaterwms/settings.py:160-170]()

### Authentication System

The authentication is token-based using JWT stored in the openid field of the Users model:

```mermaid
sequenceDiagram
    participant Client
    participant API as Django API
    participant Auth as Authentication (utils/auth.py)
    participant DB as Database

    Client->>API: HTTP Request with TOKEN header
    API->>Auth: Process through Authtication class
    Auth->>DB: Check if token exists in Users table
    
    alt Valid Token
        DB-->>Auth: Return user information
        Auth-->>API: Authentication successful
        API-->>Client: Process request & return response
    else Invalid Token
        DB-->>Auth: No user found
        Auth-->>API: Raise APIException
        API-->>Client: 401 Unauthorized
    end
```

Sources: [utils/auth.py:4-20](), [greaterwms/settings.py:190-191]()

## Frontend Architecture

The frontend is a Single Page Application (SPA) built with Vue.js 2.6.0 and the Quasar Framework 1.2.1.

### Component Structure

```mermaid
flowchart TD
    App["App Entry Point"] --> MainLayout["MainLayout.vue\n(Core Layout)"]
    MainLayout --> Router["Vue Router"]
    
    subgraph "Pages/Components"
        Home["Home Page"]
        Login["Login Component"]
        BusinessModules["Business Modules"]
    end
    
    Router --> Home
    Router --> Login
    Router --> BusinessModules
    
    BusinessModules --> Store["Vuex Store\n(State Management)"]
    BusinessModules --> API["API Service\n(Axios)"]
    
    subgraph "Cross-Cutting Concerns"
        I18n["i18n\n(Internationalization)"]
        Auth["Authentication"]
    end
    
    MainLayout --> I18n
    Login --> Auth
    API --> Auth
```

Sources: [app/src/layouts/MainLayout.vue](), [README.md:125-130]()

### Internationalization Support

The frontend supports multiple languages with Vue-i18n:

```mermaid
flowchart LR
    UI["User Interface"] --> I18n["Vue-i18n Plugin"]
    
    subgraph "Language Files"
        EN["English (en-US)"]
        ZH_HANS["Simplified Chinese\n(zh-hans)"]
        ZH_HANT["Traditional Chinese\n(zh-hant)"]
        FR["French (fr)"]
        JA["Japanese (ja)"]
        Others["Other Languages"]
    end
    
    I18n --> EN
    I18n --> ZH_HANS
    I18n --> ZH_HANT
    I18n --> FR
    I18n --> JA
    I18n --> Others
```

Sources: [app/src/layouts/MainLayout.vue:277-289]()

## Mobile Application Architecture

The mobile application is built using Cordova with the Quasar Framework and provides scanning capabilities for warehouse operations.

```mermaid
flowchart TD
    subgraph "Cordova Container"
        App["Mobile Application"]
        Scanner["Barcode Scanner Plugin"]
        Device["Device Plugins"]
    end
    
    subgraph "Application Components"
        Login["UserLogin.vue"]
        ASN["AsnAPP.vue\n(Inbound Management)"]
        DN["DNAPP.vue\n(Outbound Management)"]
        Stock["Stock Management"]
    end
    
    App --> Login
    App --> ASN
    App --> DN
    App --> Stock
    
    Scanner --> App
    Device --> App
    
    App --> API["REST API\nCommunication"]
```

Sources: [app/src-cordova/plugins/fetch.json](), [README.md:143-166](), [app/src/layouts/MainLayout.vue:444-453]()

## Deployment Architecture

The system supports multiple deployment options including Docker containerization.

### Docker Deployment

```mermaid
flowchart TD
    subgraph "Docker Compose"
        Frontend["Frontend Container\n(Node.js/Quasar)"]
        Backend["Backend Container\n(Python/Django/Daphne)"]
    end
    
    Frontend <--> Backend
    
    Backend --> Static["Static Files"]
    Backend --> Media["Media Files"]
    Backend --> DB[(SQLite Database)]
    
    Internet["Client Requests"] --> Frontend
    Internet --> Backend
```

Sources: [docker-compose.yml](), [Dockerfile](), [web_start.sh](), [backend_start.sh]()

### Production Deployment

```mermaid
flowchart TD
    Client["Client"] --> Nginx["Nginx Web Server"]
    
    Nginx --> Static["Static Files"]
    Nginx --> Media["Media Files"]
    Nginx --> Proxy["Proxy Pass"]
    
    Proxy --> Supervisor["Supervisor Process Manager"]
    Supervisor --> Daphne["Daphne ASGI Server"]
    
    Daphne --> Django["Django Application"]
    Django --> DB[(Database)]
```

Sources: [README.md:192-204](), [supervisord.conf](), [greaterwms/asgi.py]()

## Business Module Architecture

The system is organized into core business modules that handle different aspects of warehouse management:

```mermaid
flowchart TD
    subgraph "Master Data"
        Warehouse["warehouse\n(Warehouses)"]
        Goods["goods\n(Products)"]
        Supplier["supplier\n(Suppliers)"]
        Customer["customer\n(Customers)"]
        Binset["binset\n(Storage Locations)"]
    end
    
    subgraph "Operational Modules"
        Inbound["asn\n(Inbound Management)"]
        Outbound["dn\n(Outbound Management)"]
        StockMgmt["stock\n(Stock Management)"]
        CycleCount["cyclecount\n(Inventory Counting)"]
    end
    
    subgraph "Supporting Modules"
        Upload["uploadfile\n(Data Import)"]
        Dashboard["dashboard\n(Reporting)"]
        Scanner["scanner\n(Scanning Interface)"]
    end
    
    Master["Master Data"] --> Operational["Operational Modules"]
    Operational --> Support["Supporting Modules"]
    
    Warehouse --> Binset
    Binset --> StockMgmt
    Goods --> Inbound
    Goods --> Outbound
    Supplier --> Inbound
    Customer --> Outbound
    
    Inbound --> StockMgmt
    Outbound --> StockMgmt
    StockMgmt --> CycleCount
    
    Upload --> Goods
    Upload --> Supplier
    Upload --> Customer
    
    StockMgmt --> Dashboard
    Inbound --> Dashboard
    Outbound --> Dashboard
    
    Scanner --> Inbound
    Scanner --> Outbound
    Scanner --> StockMgmt
    Scanner --> CycleCount
```

Sources: [greaterwms/urls.py:15-56](), [greaterwms/settings.py:22-65]()

## Communication Flow

```mermaid
sequenceDiagram
    participant Client as Client (Web/Mobile)
    participant API as REST API
    participant Business as Business Logic
    participant DB as Database
    
    Client->>API: HTTP Request with TOKEN header
    Note over API: Authenticate via utils/auth.py
    API->>Business: Process business logic
    Business->>DB: Database operations
    DB-->>Business: Return data
    Business-->>API: Process response
    API-->>Client: HTTP Response
```

Sources: [utils/auth.py](), [utils/throttle.py](), [greaterwms/settings.py:173-242]()

## Technology Integration Points

The following table highlights the key technology integration points in the GreaterWMS architecture:

| Component | Technologies | Integration Point |
|-----------|--------------|-------------------|
| Frontend to Backend | Vue.js/Axios to Django | REST API endpoints defined in urls.py |
| Authentication | JWT Token | HTTP headers checked in utils/auth.py |
| Mobile Scanner | Cordova plugin | phonegap-plugin-barcodescanner integration |
| WebSockets | Daphne to Vue.js | ASGI server with frontend connection |
| Internationalization | Django i18n + Vue i18n | Translation files in multiple formats |
| API Documentation | DRF Spectacular | Auto-generated from API endpoints |

Sources: [greaterwms/settings.py:160-170](), [utils/auth.py](), [app/src-cordova/plugins/fetch.json:18-25]()

## System Scalability Considerations

The architecture is designed to allow for system scalability in several ways:

1. **Separation of frontend and backend** - Allows independent scaling of each layer
2. **ASGI server (Daphne)** - Provides better performance for asynchronous operations
3. **Token-based authentication** - Facilitates stateless scaling of API servers
4. **Docker containerization** - Enables easy horizontal scaling in container orchestration

Sources: [docker-compose.yml](), [greaterwms/settings.py:190-191](), [README.md:81-113]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [greaterwms/__init__.py](greaterwms/__init__.py)
- [greaterwms/asgi.py](greaterwms/asgi.py)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)

</details>



This document provides a technical overview of the Django-based backend system that powers GreaterWMS. It covers the architecture, key components, request handling flow, and other technical aspects of the backend implementation. For information about the frontend system, see [Frontend System](#3).

## Core Architecture

The GreaterWMS backend is built on Django and Django REST Framework (DRF), using an ASGI-compatible server to handle both HTTP requests and WebSocket connections. The system follows a modular architecture with distinct components for business logic, data access, and API endpoints.

```mermaid
graph TB
    subgraph "Client Request Flow"
        Client["Client Request"]
        RESTful["RESTful API"]
        WebSockets["WebSockets"]
        Auth["Authentication Layer"]
        Throttle["Rate Limiting"]
        BusinessModules["Business Modules"]
        Database[(Database)]
    end

    Client --> RESTful
    Client --> WebSockets
    RESTful --> Auth
    WebSockets --> Auth
    Auth --> Throttle
    Throttle --> BusinessModules
    BusinessModules --> Database
```

Sources: [greaterwms/settings.py:176-193](), [greaterwms/asgi.py:11-18](), [utils/auth.py:4-20]()

## Django Application Setup

The backend system consists of multiple Django applications, each responsible for a specific business domain or system function. The system uses Django 4.1.2 with numerous installed applications to provide warehouse management functionality.

```mermaid
graph TB
    subgraph "Core System Setup"
        Django["Django 4.1.2"]
        DRF["Django REST Framework"]
        ASGI["ASGI Handler"]
        Database[(SQLite Database)]
    end

    subgraph "Business Modules"
        direction LR
        Goods["Goods Management"]
        Stock["Stock Management"]
        ASN["Inbound (ASN)"]
        DN["Outbound (DN)"]
        Warehouse["Warehouse Management"]
        CycleCount["Cycle Count"]
        User["User Management"]
    end

    subgraph "Support Modules"
        direction LR
        Upload["Upload Center"]
        Payment["Payment Processing"]
        Scanner["Scanner Integration"]
        Dashboard["Dashboard"]
    end

    Django --> DRF
    Django --> ASGI
    Django --> Database
    Django --> Business["Business Modules"]
    Django --> Support["Support Modules"]
    Business --> Goods
    Business --> Stock
    Business --> ASN
    Business --> DN
    Business --> Warehouse
    Business --> CycleCount
    Business --> User
    Support --> Upload
    Support --> Payment
    Support --> Scanner
    Support --> Dashboard
```

Sources: [greaterwms/settings.py:23-65](), [greaterwms/urls.py:15-56]()

## Application and URL Structure

The system follows a modular URL structure, with each module having its own URL namespace. All API endpoints are organized by business function, making the system easy to extend and maintain.

| Module | Purpose | URL Prefix |
|--------|---------|------------|
| ASN | Inbound management | `/asn/` |
| DN | Outbound management | `/dn/` |
| Stock | Inventory management | `/stock/` |
| Goods | Product management | `/goods/` |
| Binset | Storage location management | `/binset/` |
| Warehouse | Warehouse configuration | `/warehouse/` |
| Staff | Staff management | `/staff/` |
| Customer | Customer management | `/customer/` |
| Supplier | Supplier management | `/supplier/` |
| Authentication | User login/registration | `/login/`, `/register/` |
| File Operations | File uploads | `/uploadfile/` |

Sources: [greaterwms/urls.py:15-56]()

## Request Handling Flow

When a request reaches the system, it passes through several layers before reaching the business logic and returning a response. This architecture ensures security, performance, and maintainability.

```mermaid
sequenceDiagram
    participant Client
    participant ASGI as "ASGI Server"
    participant URL as "URL Dispatcher"
    participant Auth as "Authentication"
    participant Throttle as "Rate Limiting"
    participant View as "View Logic"
    participant Model as "Database Models"
    
    Client->>ASGI: HTTP/WebSocket Request
    ASGI->>URL: Route Request
    URL->>Auth: Validate Token
    
    alt Invalid Token
        Auth-->>Client: 401 Unauthorized
    else Valid Token
        Auth->>Throttle: Check Rate Limits
        
        alt Rate Limit Exceeded
            Throttle-->>Client: 429 Too Many Requests
        else Within Rate Limits
            Throttle->>View: Process Request
            View->>Model: Data Operations
            Model-->>View: Return Data
            View-->>Client: HTTP Response
        end
    end
```

Sources: [greaterwms/asgi.py:11-18](), [utils/auth.py:4-20](), [utils/throttle.py:9-150]()

## Authentication System

The system uses a token-based authentication mechanism. Each request must include a token in the HTTP headers, which is validated against the user database. This approach secures all API endpoints while allowing for stateless operation.

```mermaid
graph TB
    subgraph "Authentication Flow"
        Request["Incoming Request"]
        TokenCheck{"Token Present?"}
        UserCheck{"User Exists?"}
        Auth["Authorize Request"]
        Reject["Reject Request"]
    end
    
    Request --> TokenCheck
    TokenCheck -->|Yes| UserCheck
    TokenCheck -->|No| Reject
    UserCheck -->|Yes| Auth
    UserCheck -->|No| Reject
```

Sources: [utils/auth.py:4-20](), [greaterwms/settings.py:190]()

The key implementation is in the `Authtication` class which extracts the token from the request header, validates it against the database, and either allows the request to proceed or raises an exception.

## Rate Limiting

To prevent API abuse and ensure system stability, GreaterWMS implements a comprehensive rate limiting system. Different HTTP methods have different throttling limits that can be configured.

| HTTP Method | Default Limit | Configuration Setting |
|-------------|---------------|----------------------|
| GET | 500 requests | `GET_THROTTLE` |
| POST | 500 requests | `POST_THROTTLE` |
| PUT | 500 requests | `PUT_THROTTLE` |
| PATCH | 500 requests | `PATCH_THROTTLE` |
| DELETE | 500 requests | `DELETE_THROTTLE` |

Sources: [utils/throttle.py:9-150](), [greaterwms/settings.py:350-354]()

## REST API Configuration

The REST API is configured using Django REST Framework with custom settings for authentication, permissions, throttling, and content negotiation. The system also generates interactive API documentation using drf-spectacular.

```mermaid
graph TB
    subgraph "REST Framework Configuration"
        DRF["Django REST Framework"]
        Auth["Custom Authentication"]
        Throttle["Throttling"]
        Permission["Permissions"]
        Parser["Request Parsers"]
        Renderer["Response Renderers"]
    end
    
    DRF --> Auth
    DRF --> Throttle
    DRF --> Permission
    DRF --> Parser
    DRF --> Renderer
    
    subgraph "API Documentation"
        Spectacular["drf-spectacular"]
        Swagger["Swagger UI"]
        Redoc["ReDoc"]
    end
    
    DRF --> Spectacular
    Spectacular --> Swagger
    Spectacular --> Redoc
```

Sources: [greaterwms/settings.py:172-242](), [greaterwms/urls.py:58-63]()

## Database Configuration

The system uses SQLite as the default database, but can be configured to use other databases supported by Django (PostgreSQL, MySQL, etc.). The database models are defined across multiple Django applications, each handling a specific business domain.

Sources: [greaterwms/settings.py:103-111]()

## WebSocket Support

In addition to REST API endpoints, the system supports WebSocket connections for real-time communication. WebSocket handling is implemented using the Django Channels (Daphne) ASGI server.

```mermaid
graph TB
    subgraph "WebSocket Handling"
        WSClient["WebSocket Client"]
        ASGIServer["ASGI Server (Daphne)"]
        WSHandler["WebSocket Handler"]
        Django["Django Application"]
    end
    
    WSClient --> ASGIServer
    ASGIServer --> WSHandler
    WSHandler --> Django
```

Sources: [greaterwms/asgi.py:4-18]()

## Internationalization Support

The system includes support for internationalization (i18n), with templates for different languages. The backend renders files with language-specific content for goods, suppliers, and customers.

Sources: [greaterwms/__init__.py:25-65](), [greaterwms/settings.py:137-145]()

## Static and Media File Handling

The backend system manages both static files (CSS, JavaScript, etc.) and media files (uploaded documents, images, etc.). Static files are served directly by the application in development and can be configured for production deployment with a web server like Nginx.

Sources: [greaterwms/settings.py:149-158](), [greaterwms/views.py:7-47]()

## Logging System

A comprehensive logging system is configured to track application activities and errors. Logs are stored in rotating files with different levels (INFO, ERROR) and formats.

```mermaid
graph TB
    subgraph "Logging Configuration"
        Logger["Django Logger"]
        ConsoleHandler["Console Handler"]
        FileHandler["File Handler"]
        ErrorHandler["Error Handler"]
        LogFiles[("Log Files")]
    end
    
    Logger --> ConsoleHandler
    Logger --> FileHandler
    Logger --> ErrorHandler
    FileHandler --> LogFiles
    ErrorHandler --> LogFiles
```

Sources: [greaterwms/settings.py:244-312]()

## Cross-Origin Resource Sharing (CORS)

The system is configured to allow cross-origin requests from any domain, which is essential for frontend applications running on different domains or ports. This is implemented using the django-cors-headers package.

Sources: [greaterwms/settings.py:314-344]()

## API Documentation

The system provides comprehensive API documentation through Swagger UI and ReDoc interfaces. These interfaces are generated automatically from the API endpoints and are accessible through specific URL paths.

| Documentation Type | URL Path |
|-------------------|----------|
| API Schema | `/api/` |
| Swagger UI | `/api/debug/` |
| ReDoc | `/api/docs/` |

Sources: [greaterwms/urls.py:58-63](), [greaterwms/settings.py:160-170]()

## Development and Deployment

The backend system is designed to work in both development and production environments. In development, Django's built-in server can be used, while production deployments typically use an ASGI server like Daphne behind a reverse proxy like Nginx.

Sources: [greaterwms/asgi.py:4-18](), [greaterwms/settings.py:15-16]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asn/files.py](asn/files.py)
- [asn/serializers.py](asn/serializers.py)
- [asn/views.py](asn/views.py)
- [cyclecount/filter.py](cyclecount/filter.py)
- [cyclecount/models.py](cyclecount/models.py)
- [cyclecount/serializers.py](cyclecount/serializers.py)
- [cyclecount/urls.py](cyclecount/urls.py)
- [cyclecount/views.py](cyclecount/views.py)
- [dn/serializers.py](dn/serializers.py)
- [dn/views.py](dn/views.py)
- [goods/models.py](goods/models.py)
- [goods/page.py](goods/page.py)
- [goods/serializers.py](goods/serializers.py)
- [goods/views.py](goods/views.py)
- [goodscolor/serializers.py](goodscolor/serializers.py)
- [goodsorigin/serializers.py](goodsorigin/serializers.py)
- [goodsspecs/views.py](goodsspecs/views.py)
- [goodsunit/views.py](goodsunit/views.py)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [payment/files.py](payment/files.py)
- [payment/serializers.py](payment/serializers.py)
- [payment/urls.py](payment/urls.py)
- [payment/views.py](payment/views.py)
- [requirements.txt](requirements.txt)
- [staff/files.py](staff/files.py)
- [staff/views.py](staff/views.py)
- [stock/views.py](stock/views.py)
- [utils/auth.py](utils/auth.py)
- [utils/datasolve.py](utils/datasolve.py)
- [utils/throttle.py](utils/throttle.py)
- [warehouse/apps.py](warehouse/apps.py)
- [warehouse/serializers.py](warehouse/serializers.py)
- [warehouse/tests.py](warehouse/tests.py)
- [warehouse/urls.py](warehouse/urls.py)
- [warehouse/views.py](warehouse/views.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference of RESTful API endpoints available in GreaterWMS. It covers the API structure, authentication mechanisms, endpoint organization, and request/response formats. For information about the underlying data models supporting these endpoints, see [Data Models](#2.3).

## API Overview

GreaterWMS provides a comprehensive RESTful API built on Django REST Framework. The API allows clients to interact with all aspects of the warehouse management system, from inventory management to order processing and report generation.

```mermaid
graph TD
    Client["Client Application"]
    APIReq["API Request"]
    Auth["Authentication Middleware"]
    APIRouter["URL Router"]
    Throttle["Rate Limiting"]
    ViewSets["ViewSets/Controllers"]
    Serializers["Serializers"]
    Models["Django Models"]
    Database[(Database)]
    
    Client -->|"HTTP REQUEST with TOKEN header"| APIReq
    APIReq --> Auth
    Auth -->|"Validate Token"| Throttle
    Throttle -->|"Rate Check"| APIRouter
    APIRouter -->|"Route to"| ViewSets
    ViewSets -->|"Process Request"| Serializers
    Serializers -->|"Data Operation"| Models
    Models -->|"Query/Update"| Database
    Database -->|"Data Results"| Models
    Models -->|"Data Objects"| Serializers
    Serializers -->|"Serialized JSON"| ViewSets
    ViewSets -->|"HTTP Response"| Client
```

Sources: [greaterwms/settings.py:174-195](), [utils/throttle.py:9-24](), [utils/auth.py:4-17]()

## Authentication

The API uses token-based authentication. All requests (except the documentation endpoints) must include a token in the HTTP headers.

### Authentication Headers

```
TOKEN: <your_openid_token>
```

Additional headers used by the system:

```
LANGUAGE: en-us or zh-hans
OPERATOR: <staff_id>
```

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as API Gateway
    participant Auth as Authentication Service
    participant DB as User Database
    
    Client->>API: HTTP Request with TOKEN header
    API->>Auth: Validate token
    Auth->>DB: Check token in Users table
    alt Valid Token
        DB-->>Auth: Return user information
        Auth-->>API: Authentication successful
        API-->>Client: Process request normally
    else Invalid Token
        DB-->>Auth: No user found
        Auth-->>API: Authentication failed
        API-->>Client: 401 Unauthorized
    end
```

Sources: [utils/auth.py:4-20](), [greaterwms/settings.py:190-192]()

## API Structure and Organization

The API is organized around different business modules of the warehouse management system. Each module has its own set of endpoints that follow RESTful conventions.

```mermaid
graph LR
    API["API Root"]
    
    subgraph "Inventory Management"
        Stock["stock/*"]
        Goods["goods/*"]
        Cyclecount["cyclecount/*"]
    end
    
    subgraph "Inbound/Outbound"
        ASN["asn/*"]
        DN["dn/*"]
    end
    
    subgraph "Warehouse Setup"
        Warehouse["warehouse/*"]
        Binset["binset/*"]
        BinProps["binproperty/*"]
    end
    
    subgraph "Business Partners"
        Supplier["supplier/*"]
        Customer["customer/*"]
    end
    
    subgraph "User Management"
        Staff["staff/*"]
        Auth["login/*"]
        Register["register/*"]
    end
    
    subgraph "Utilities"
        Upload["uploadfile/*"]
        Payment["payment/*"]
    end
    
    API --> Stock
    API --> Goods
    API --> Cyclecount
    API --> ASN
    API --> DN
    API --> Warehouse
    API --> Binset
    API --> BinProps
    API --> Supplier
    API --> Customer
    API --> Staff
    API --> Auth
    API --> Register
    API --> Upload
    API --> Payment
```

Sources: [greaterwms/urls.py:15-55]()

## Common API Patterns

All endpoints in GreaterWMS follow RESTful conventions:

### HTTP Methods

- `GET`: List or retrieve resources
- `POST`: Create new resources
- `PUT`: Update existing resources
- `PATCH`: Partially update resources
- `DELETE`: Delete resources (soft delete in most cases)

### URL Patterns

Most resources follow this URL pattern:

- List/Create: `/{resource}/`
- Retrieve/Update/Delete: `/{resource}/{id}/`

### Response Format

Most responses are in JSON format with a consistent structure:

```json
{
  "id": 1,
  "field1": "value1",
  "field2": "value2",
  "create_time": "2023-06-15 14:30:45",
  "update_time": "2023-06-15 14:30:45"
}
```

For list endpoints, pagination is applied with the following structure:

```json
{
  "count": 100,
  "next": "http://api.example.org/accounts/?page=2",
  "previous": null,
  "results": [
    // result objects
  ]
}
```

### Error Responses

Error responses follow this format:

```json
{
  "detail": "Error message"
}
```

HTTP status codes:
- 200: Success
- 400: Bad request
- 401: Unauthorized
- 403: Forbidden
- 404: Not found
- 500: Server error

Sources: [utils/auth.py:4-20](), [utils/my_exceptions.py]()

## Core API Endpoints

### ASN (Advance Shipping Notice) Endpoints

ASN endpoints handle inbound shipments from suppliers.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/asn/` | GET | List all ASNs |
| `/asn/` | POST | Create new ASN |
| `/asn/{id}/` | GET | Retrieve ASN details |
| `/asn/{id}/` | PUT | Update ASN |
| `/asn/{id}/` | DELETE | Delete ASN |
| `/asn/detail/` | GET | List ASN details |
| `/asn/detail/` | POST | Add goods to ASN |
| `/asn/detail/{id}/` | PUT | Update ASN details |
| `/asn/preload/{id}/` | POST | Change ASN status to pre-loaded |
| `/asn/presort/{id}/` | POST | Change ASN status to pre-sorted |
| `/asn/sorted/{id}/` | POST | Finish sorting ASN |
| `/asn/print/{id}/` | GET | Retrieve ASN for printing |

Sources: [asn/views.py:34-553](), [asn/serializers.py:5-162]()

### DN (Delivery Note) Endpoints

DN endpoints handle outbound shipments to customers.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/dn/` | GET | List all delivery notes |
| `/dn/` | POST | Create new delivery note |
| `/dn/{id}/` | GET | Retrieve delivery note details |
| `/dn/{id}/` | PUT | Update delivery note |
| `/dn/{id}/` | DELETE | Delete delivery note |
| `/dn/detail/` | GET | List DN details |
| `/dn/detail/` | POST | Add goods to DN |
| `/dn/detail/{id}/` | PUT | Update DN details |
| `/dn/neworder/{id}/` | POST | Change DN status to confirmed |
| `/dn/picking/{id}/` | POST | Create picking list for DN |
| `/dn/pickinglist/` | GET | List all picking lists |
| `/dn/pickingcheck/{id}/` | POST | Check picked items |
| `/dn/dispatch/{id}/` | POST | Dispatch DN for delivery |

Sources: [dn/views.py:36-436](), [dn/serializers.py:4-206]()

### Stock Management Endpoints

Stock endpoints handle inventory tracking and management.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/stock/list/` | GET | List all stock |
| `/stock/bin/` | GET | List stock by bin location |
| `/stock/bin/{id}/` | GET | Get specific stock bin details |
| `/stock/bin/{id}/` | POST | Move stock between bins |
| `/stock/bin/` | PUT | Move multiple stock bins |

Sources: [stock/views.py:18-359]()

### Goods Management Endpoints

Goods endpoints handle product data management.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/goods/` | GET | List all goods |
| `/goods/` | POST | Create new goods |
| `/goods/{id}/` | GET | Get specific goods details |
| `/goods/{id}/` | PUT | Update goods details |
| `/goods/{id}/` | DELETE | Delete goods |
| `/goods/scanner/{bar_code}/` | GET | Scan goods by barcode |

Sources: [goods/views.py:27-252](), [goods/serializers.py:6-131]()

### Cycle Count Endpoints

Cycle count endpoints handle inventory auditing.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cyclecount/` | GET | List cycle counts |
| `/cyclecount/` | POST | Create cycle count |
| `/cyclecount/` | PUT | Update cycle count |
| `/cyclecount/cyclecountrecorder/` | GET | List cycle count records |
| `/cyclecount/filecyclecountday/` | GET | Download daily cycle count |
| `/cyclecount/filecyclecountall/` | GET | Download all cycle counts |
| `/cyclecount/manualcyclecount/` | GET | List manual cycle counts |
| `/cyclecount/manualcyclecount/` | POST | Create manual cycle count |

Sources: [cyclecount/views.py:25-417](), [cyclecount/serializers.py:6-119]()

### User Management Endpoints

Staff and user management endpoints.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/staff/` | GET | List all staff |
| `/staff/` | POST | Create new staff |
| `/staff/{id}/` | GET | Get staff details |
| `/staff/{id}/` | PUT | Update staff details |
| `/staff/{id}/` | DELETE | Delete staff |
| `/login/` | POST | User login |
| `/register/` | POST | User registration |

Sources: [staff/views.py:16-152](), [staff/serializers.py]()

### Warehouse Configuration Endpoints

Warehouse and bin configuration endpoints.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/warehouse/` | GET | List warehouses |
| `/warehouse/` | POST | Create warehouse |
| `/warehouse/{id}/` | GET | Get warehouse details |
| `/warehouse/{id}/` | PUT | Update warehouse |
| `/warehouse/{id}/` | DELETE | Delete warehouse |
| `/binset/` | GET | List bin locations |
| `/binset/` | POST | Create bin location |
| `/binset/{id}/` | GET | Get bin details |
| `/binset/{id}/` | PUT | Update bin |
| `/binset/{id}/` | DELETE | Delete bin |

Sources: [warehouse/views.py:12-122](), [warehouse/serializers.py:6-66]()

## API Request & Response Examples

### Example: Creating a new ASN

**Request:**
```
POST /asn/
Content-Type: application/json
TOKEN: <openid_token>
OPERATOR: <staff_id>

{
  "asn_code": "ASN20230615001",
  "supplier": "Supplier Name",
  "creater": "Staff Name"
}
```

**Response:**
```json
{
  "id": 1,
  "asn_code": "ASN20230615001",
  "asn_status": 1,
  "supplier": "Supplier Name",
  "bar_code": "a1b2c3d4e5f6",
  "creater": "Staff Name",
  "create_time": "2023-06-15 14:30:45",
  "update_time": "2023-06-15 14:30:45"
}
```

### Example: Adding goods to ASN

**Request:**
```
POST /asn/detail/
Content-Type: application/json
TOKEN: <openid_token>
OPERATOR: <staff_id>

{
  "asn_code": "ASN20230615001",
  "supplier": "Supplier Name",
  "goods_code": ["GD001", "GD002"],
  "goods_qty": [10, 20]
}
```

**Response:**
```json
{
  "detail": "success"
}
```

## Rate Limiting

The API implements rate limiting to prevent abuse. Rate limits are configured per HTTP method:

- GET: 500 requests per second
- POST: 500 requests per second
- PUT: 500 requests per second
- PATCH: 500 requests per second
- DELETE: 500 requests per second

When rate limits are exceeded, requests will be rejected with a 429 status code.

Sources: [utils/throttle.py:9-146](), [greaterwms/settings.py:350-354]()

## API Documentation

Interactive API documentation is available at:

- `/api/docs/` - API documentation using ReDoc
- `/api/debug/` - API documentation using Swagger UI

These documentation endpoints do not require authentication and provide a comprehensive overview of all available endpoints, including request/response formats and examples.

Sources: [greaterwms/urls.py:58-62](), [greaterwms/settings.py:160-169]()

## File Upload and Download

Several endpoints support file upload and download operations, particularly for importing and exporting data.

### Upload Endpoints

- `/uploadfile/` - Upload files for data import

### Download Endpoints

- `/cyclecount/filecyclecountday/` - Download daily cycle count reports
- `/cyclecount/filecyclecountall/` - Download all cycle count reports
- `/payment/freightfile/` - Download transportation fee data

File downloads are typically in CSV format.

Sources: [cyclecount/views.py:178-294](), [payment/views.py:112-164]()

## Cross-Origin Resource Sharing (CORS)

The API supports CORS for cross-domain requests with the following configuration:

- All origins are allowed (`CORS_ORIGIN_ALLOW_ALL = True`)
- Credentials are allowed (`CORS_ALLOW_CREDENTIALS = True`)
- Allowed methods: DELETE, GET, OPTIONS, PATCH, POST, PUT, VIEW
- Allowed headers include: accept, accept-encoding, authorization, content-type, token, language, operator

Sources: [greaterwms/settings.py:314-344]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [scanner/models.py](scanner/models.py)
- [scanner/urls.py](scanner/urls.py)
- [scanner/views.py](scanner/views.py)
- [stock/serializers.py](stock/serializers.py)
- [templates/dist/spa/statics/baseurl.txt](templates/dist/spa/statics/baseurl.txt)
- [templates/public/statics/baseurl.txt](templates/public/statics/baseurl.txt)
- [userlogin/views.py](userlogin/views.py)
- [userregister/views.py](userregister/views.py)
- [utils/auth.py](utils/auth.py)
- [utils/jwt.py](utils/jwt.py)
- [utils/throttle.py](utils/throttle.py)

</details>



## Overview

The Authentication System in GreaterWMS provides secure access control mechanisms for both API endpoints and user interfaces. It implements a token-based authentication system with JWT (JSON Web Token) for securing API requests and traditional session-based authentication for web interface users.

This page documents the authentication components, their interactions, and the workflow from user registration to token validation for API requests. For information about API endpoints and their specific access requirements, see [API Endpoints](#2.1).

## Authentication Architecture

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Application"]
        Token["API Token (openid)"]
        Client --> |"Stores"| Token
    end
    
    subgraph "Authentication Flow"
        Login["Login Request"]
        Register["Registration Request"]
        AuthHeader["HTTP Request with Token Header"]
        
        Login --> |"Authenticate"| AuthProcess
        Register --> |"Create New User"| AuthProcess
        AuthHeader --> |"Validate Token"| TokenValidation
    end
    
    subgraph "Server Components"
        AuthProcess["Authentication Process"]
        TokenValidation["Token Validation (utils.auth.Authtication)"]
        Throttle["Request Throttling"]
        
        AuthProcess --> |"Generate"| Token
        TokenValidation --> |"Rate Limit"| Throttle
        TokenValidation --> |"Allow/Deny"| APIAccess["API Access"]
    end
    
    subgraph "Data Models"
        DjangoUser["Django User Model"]
        UserProfile["Users Model (userprofile)"]
        StaffModel["Staff Model"]
        
        AuthProcess --> |"Create/Update"| DjangoUser
        AuthProcess --> |"Create/Update"| UserProfile
        AuthProcess --> |"Associate"| StaffModel
    end
```

Sources: [utils/auth.py](), [greaterwms/settings.py:189-192](), [userlogin/views.py](), [userregister/views.py]()

## Authentication Components

### 1. Models and Database Structure

GreaterWMS uses both Django's built-in User model and custom models to manage user authentication:

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `django.contrib.auth.models.User` | Core user authentication | `username`, `password` |
| `userprofile.models.Users` | Extended user information | `openid` (API token), `appid`, `user_id` |
| `staff.models.ListModel` | Staff information | `staff_name`, `staff_type`, `check_code` |

The `openid` field in the Users model serves as the API authentication token that clients must include in requests.

Sources: [userlogin/views.py:9-32](), [userregister/views.py:99-113]()

### 2. Token Authentication System

The authentication system validates API requests using the `Authtication` class in `utils/auth.py`:

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant API as "Django REST Framework"
    participant Auth as "utils.auth.Authtication"
    participant Users as "Users Model"
    participant View as "API Views"

    Client->>API: HTTP Request with TOKEN header
    API->>Auth: authenticate(request)
    
    alt API Documentation Endpoints
        Auth-->>API: Skip Authentication (False, None)
    else Any Other Endpoint
        Auth->>Auth: Extract TOKEN from headers
        
        alt Missing Token
            Auth-->>API: APIException: "Please Add Token"
        else Has Token
            Auth->>Users: Check if token exists as openid
            
            alt Valid Token
                Users-->>Auth: Return user object
                Auth-->>API: Return (True, user)
                API->>View: Process request with user context
                View-->>Client: Response
            else Invalid Token
                Users-->>Auth: No match
                Auth-->>API: APIException: "User Does Not Exist"
                API-->>Client: 401 Unauthorized
            end
        end
    end
```

Sources: [utils/auth.py:1-20](), [greaterwms/settings.py:189-192]()

### 3. JWT Token Implementation

While the primary authentication uses static tokens, GreaterWMS also implements JWT for certain operations (particularly related to scanner functionality):

```mermaid
graph TD
    subgraph "JWT Creation"
        Data["Payload Data"] --> CreateToken["create_token()"]
        CreateToken --> JWT["JWT Token"]
    end
    
    subgraph "JWT Validation"
        JWT --> ParseToken["parse_payload()"]
        ParseToken --> |"Success"| ValidatedData["Payload Data"]
        ParseToken --> |"Failure"| Errors["Error Messages"]
    end
    
    subgraph "Scanner Implementation"
        ScannerModule["Scanner Module"]
        ScannerModule --> |"Create Process Token"| CreateToken
        ScannerModule --> |"Validate Scanned Code"| ParseToken
    end
```

The JWT implementation uses a secret salt and configures tokens with a very long expiration time (20 years), defined in the settings file.

Sources: [utils/jwt.py:1-31](), [greaterwms/settings.py:356](), [scanner/views.py:91-107]()

## Authentication Workflows

### 1. User Registration Process

The registration process creates a new user account and generates an authentication token:

```mermaid
flowchart TD
    Start["Registration Request"] --> ValidateInput["Validate Input Data"]
    ValidateInput --> |"Valid"| CheckExists["Check if Username Exists"]
    ValidateInput --> |"Invalid"| ReturnError1["Return Error Response"]
    
    CheckExists --> |"Username Available"| CreateUser["Create Django User"]
    CheckExists --> |"Username Exists"| ReturnError2["Return Error Response"]
    
    CreateUser --> GenerateToken["Generate openid Token (MD5)"]
    GenerateToken --> CreateProfile["Create Users Profile"]
    CreateProfile --> CreateStaff["Create Staff Record"]
    CreateStaff --> CreateDemoData["Create Demo Data"]
    CreateDemoData --> ReturnSuccess["Return Success with Token"]
```

Key steps in user registration:
1. Validate username and password
2. Create a Django User with username and password
3. Generate an `openid` token using MD5 hash of the username
4. Create a Users profile with the token and associate it with the Django User
5. Create a Staff record for the user
6. Return the token to the client for future API requests

Sources: [userregister/views.py:54-128]()

### 2. User Login Process

The login process authenticates credentials and returns the existing token:

```mermaid
flowchart TD
    Start["Login Request"] --> ValidateUser["Validate Username"]
    ValidateUser --> |"User Exists"| AuthUser["Authenticate Credentials"]
    ValidateUser --> |"User Not Found"| ReturnError1["Return Error Response"]
    
    AuthUser --> |"Valid Credentials"| GetToken["Get User's openid Token"]
    AuthUser --> |"Invalid Credentials"| ReturnError2["Return Error Response"]
    
    GetToken --> GetStaffID["Get Staff ID"]
    GetStaffID --> ReturnToken["Return Token and User Data"]
```

Sources: [userlogin/views.py:9-40]()

### 3. API Request Authentication

Every API request (except documentation endpoints) goes through token validation:

```mermaid
flowchart TD
    Start["API Request"] --> CheckToken["Check TOKEN Header"]
    CheckToken --> |"Token Present"| ValidateToken["Validate Token"]
    CheckToken --> |"No Token"| ReturnError1["401 Unauthorized"]
    
    ValidateToken --> |"Valid"| RateLimit["Apply Rate Limiting"]
    ValidateToken --> |"Invalid"| ReturnError2["401 Unauthorized"]
    
    RateLimit --> |"Within Limits"| AllowRequest["Process API Request"]
    RateLimit --> |"Rate Limited"| ReturnError3["429 Too Many Requests"]
```

The system includes rate limiting that's tied to authentication:
- Different limits apply to different HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Requests are tracked for each authenticated user (by openid and appid)
- Request throttling is configured in settings with parameters like `GET_THROTTLE`, `POST_THROTTLE`, etc.

Sources: [utils/auth.py:4-20](), [utils/throttle.py:9-150](), [greaterwms/settings.py:350-354]()

## Authentication Configuration

### DRF Authentication Settings

Django REST Framework authentication is configured in the project settings:

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ['utils.auth.Authtication', ],
    'DEFAULT_PERMISSION_CLASSES': ["utils.permission.Normalpermission", ],
    'DEFAULT_THROTTLE_CLASSES': ['utils.throttle.VisitThrottle', ],
}
```

This configuration:
1. Uses the custom `Authtication` class for all API requests
2. Applies custom permission and throttling classes
3. Handles unauthenticated requests with appropriate error responses

Sources: [greaterwms/settings.py:172-242]()

### JWT Settings

JWT token configuration is defined in settings:

```python
JWT_TIME = 60 * 60 * 24 * 365 * 20  # 20 years
```

The extended token lifetime is suitable for long-running device authentication but would not be recommended for security-critical applications.

Sources: [greaterwms/settings.py:356](), [utils/jwt.py:1-31]()

### CORS and Request Headers

The authentication system works with CORS configuration to allow token-based authentication from different origins:

```python
CORS_ALLOW_HEADERS = (
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'token',
    # Other headers...
)
```

The `token` header is specifically allowed in CORS configuration.

Sources: [greaterwms/settings.py:328-344]()

## Security Considerations

1. **Token Storage**:
   - Tokens (openid) are static and don't expire automatically
   - They are generated using MD5 hash of the username, which is not cryptographically secure for sensitive applications

2. **JWT Implementation**:
   - JWT tokens have a very long validity period (20 years)
   - Used primarily for scanner module functionality, not for primary authentication

3. **Session Authentication**:
   - Standard Django session authentication is used for web interface access
   - Session cookies are used alongside the token system

4. **API Rate Limiting**:
   - Prevents brute force attacks and API abuse
   - Configured separately for different HTTP methods

Sources: [utils/auth.py](), [utils/jwt.py](), [greaterwms/settings.py:350-356]()

## Integration with Mobile and Scanner Applications

The authentication system accommodates mobile applications and scanner devices:

```mermaid
graph TD
    subgraph "Scanner Applications"
        ScannerApp["Scanner App"] --> |"Barcode Scan"| ScanProcess["Process Barcode"]
        ScanProcess --> |"JWT Decode"| GetData["Get Encoded Data"]
    end
    
    subgraph "Authentication Flow"
        ScannerAuth["Scanner Authentication"]
        ScannerAuth --> |"TOKEN Header"| APIAuth["API Authentication"]
        ScannerAuth --> |"Create JWT"| CreateBarcode["Create Barcode with JWT"]
    end
    
    subgraph "Mobile Integration"
        MobileApp["Mobile App"]
        MobileApp --> |"Login"| GetToken["Obtain Token"]
        MobileApp --> |"Store"| MobileToken["Store Token Locally"]
        MobileToken --> |"Use in Requests"| APIAuth
    end
```

The scanner module:
1. Uses the authentication system to validate requests
2. Creates JWT tokens that encode process data
3. Generates barcodes that contain these JWT tokens
4. Allows secure scanning and processing of these barcodes

Sources: [scanner/views.py:91-107](), [scanner/views.py:180-187](), [scanner/models.py:1-16]()

## Conclusion

The GreaterWMS authentication system provides a secure and flexible mechanism for API access control. It combines token-based authentication for API requests with traditional session-based authentication for web interfaces. The system is designed to support various client types, including web browsers, mobile applications, and scanner devices.

While the authentication system is suitable for the needs of a warehouse management system, it should be noted that certain security practices (like long-living tokens) might need adjustment for highly sensitive deployments.

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asn/files.py](asn/files.py)
- [asn/serializers.py](asn/serializers.py)
- [asn/views.py](asn/views.py)
- [cyclecount/filter.py](cyclecount/filter.py)
- [cyclecount/models.py](cyclecount/models.py)
- [cyclecount/serializers.py](cyclecount/serializers.py)
- [cyclecount/urls.py](cyclecount/urls.py)
- [cyclecount/views.py](cyclecount/views.py)
- [dn/serializers.py](dn/serializers.py)
- [dn/views.py](dn/views.py)
- [goods/models.py](goods/models.py)
- [goods/page.py](goods/page.py)
- [goods/serializers.py](goods/serializers.py)
- [goods/views.py](goods/views.py)
- [goodscolor/serializers.py](goodscolor/serializers.py)
- [goodsorigin/serializers.py](goodsorigin/serializers.py)
- [goodsspecs/views.py](goodsspecs/views.py)
- [goodsunit/views.py](goodsunit/views.py)
- [payment/files.py](payment/files.py)
- [payment/serializers.py](payment/serializers.py)
- [payment/urls.py](payment/urls.py)
- [payment/views.py](payment/views.py)
- [staff/files.py](staff/files.py)
- [staff/views.py](staff/views.py)
- [stock/views.py](stock/views.py)
- [utils/datasolve.py](utils/datasolve.py)
- [warehouse/apps.py](warehouse/apps.py)
- [warehouse/serializers.py](warehouse/serializers.py)
- [warehouse/tests.py](warehouse/tests.py)
- [warehouse/urls.py](warehouse/urls.py)
- [warehouse/views.py](warehouse/views.py)

</details>



## Purpose and Scope

This document details the core data models used in GreaterWMS and their relationships. These models form the foundation of the warehouse management system, defining how data is structured, stored, and accessed. For information about how the business logic interacts with these models, see [Business Logic](#2.4).

## Core Data Model Overview

GreaterWMS uses a structured approach to data modeling that supports key warehouse management processes: inbound logistics (ASN), outbound logistics (DN), inventory management, and master data management.

```mermaid
erDiagram
    AsnListModel ||--o{ AsnDetailModel : contains
    DnListModel ||--o{ DnDetailModel : contains
    DnListModel ||--o{ PickingListModel : generates
    StockListModel ||--o{ StockBinModel : stores_in
    Goods ||--o{ StockListModel : tracked_as
    Goods ||--o{ AsnDetailModel : received_as
    Goods ||--o{ DnDetailModel : shipped_as
    BinSet ||--o{ StockBinModel : holds
    Supplier ||--o{ AsnListModel : supplies
    Customer ||--o{ DnListModel : receives
    Warehouse ||--|| BinSet : contains
    Staff ||--o{ AsnListModel : manages
    Staff ||--o{ DnListModel : manages
    CyclecountModeDayModel }|--|| StockBinModel : counts
    QTYRecorder }|--|| StockBinModel : records_changes
```

Sources: [asn/views.py:1-60](). [dn/views.py:1-50](). [stock/views.py:1-50](). [cyclecount/models.py:1-50](). [goods/models.py:1-34]().

## Master Data Models

### Goods Model

The Goods model is one of the most fundamental models in the system, storing information about all products managed in the warehouse.

```mermaid
classDiagram
    class ListModel {
        +CharField goods_code
        +CharField goods_desc
        +CharField goods_supplier
        +FloatField goods_weight
        +FloatField goods_w
        +FloatField goods_d
        +FloatField goods_h
        +FloatField unit_volume
        +CharField goods_unit
        +CharField goods_class
        +CharField goods_brand
        +CharField goods_color
        +CharField goods_shape
        +CharField goods_specs
        +CharField goods_origin
        +BigIntegerField safety_stock
        +FloatField goods_cost
        +FloatField goods_price
        +CharField bar_code
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
```

Sources: [goods/models.py:1-34]().

The Goods model stores comprehensive product information including:

- **Physical characteristics**: dimensions, weight, volume
- **Classification**: unit, class, brand, color, shape, specs, origin
- **Financial data**: cost and price
- **Inventory control**: safety stock levels
- **Identification**: product code, bar code

The system allows for detailed product classification through related data models:

- goods_unit (measurement units)
- goods_class (product categories)
- goods_brand (product brands)
- goods_color, goods_shape, goods_specs (physical characteristics)
- goods_origin (country/region of origin)

These supporting models help with product organization and filtering.

Sources: [goods/views.py:80-120](). [goods/serializers.py:35-65]().

### Warehouse and Bin Models

```mermaid
classDiagram
    class Warehouse {
        +CharField warehouse_name
        +CharField warehouse_city
        +CharField warehouse_address
        +CharField warehouse_contact
        +CharField warehouse_manager
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class BinSet {
        +CharField bin_name
        +CharField bin_size
        +CharField bin_property
        +BooleanField empty_label
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    Warehouse "1" --> "*" BinSet : contains
```

Sources: [warehouse/views.py:1-60](). [warehouse/serializers.py:5-40]().

The warehouse model defines physical locations where goods are stored. Each warehouse contains multiple storage bins defined by the BinSet model. Key aspects include:

- Each warehouse has identification, location, and contact information
- Bins have properties like size and type (e.g., "Damage", "Inspection", "Holding", or regular storage)
- Bins track their occupancy status via the empty_label field

The bin properties are especially important for stock management, as they determine what operations can be performed with the goods stored in them.

Sources: [stock/views.py:95-110](). [warehouse/views.py:65-85]().

## Stock Management Models

```mermaid
classDiagram
    class StockListModel {
        +CharField goods_code
        +CharField goods_desc
        +BigIntegerField goods_qty
        +BigIntegerField can_order_stock
        +BigIntegerField ordered_stock
        +BigIntegerField inspect_stock
        +BigIntegerField hold_stock
        +BigIntegerField damage_stock
        +BigIntegerField asn_stock
        +BigIntegerField dn_stock
        +BigIntegerField pre_load_stock
        +BigIntegerField pre_sort_stock
        +BigIntegerField sorted_stock
        +BigIntegerField pick_stock
        +BigIntegerField picked_stock
        +BigIntegerField back_order_stock
        +CharField openid
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class StockBinModel {
        +CharField bin_name
        +CharField goods_code
        +CharField goods_desc
        +BigIntegerField goods_qty
        +BigIntegerField pick_qty
        +BigIntegerField picked_qty
        +CharField bin_size
        +CharField bin_property
        +CharField t_code
        +CharField openid
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    StockListModel "1" --> "*" StockBinModel : stored_in
```

Sources: [stock/views.py:1-50](). [asn/views.py:200-250]().

The stock management models are central to inventory control in GreaterWMS:

- **StockListModel**: Tracks overall quantity of each product, with separate fields for different stock statuses (available, ordered, inspecting, etc.)
- **StockBinModel**: Tracks quantity of each product in specific storage bins

These models support several key operations:
1. Real-time inventory visibility
2. Stock allocation for outbound orders
3. Receiving and putaway operations
4. Stock movements between bins
5. Stock reservations for various processes

The numerous quantity fields in StockListModel (like `can_order_stock`, `inspect_stock`, etc.) provide a detailed breakdown of stock status, allowing the system to maintain accurate inventory counts across different warehouse processes.

Sources: [stock/views.py:85-140](). [cyclecount/views.py:105-125]().

## Inbound Process Models (ASN)

```mermaid
classDiagram
    class AsnListModel {
        +CharField asn_code
        +IntegerField asn_status
        +CharField supplier
        +FloatField total_weight
        +FloatField total_volume
        +FloatField total_cost
        +JSONField transportation_fee
        +CharField bar_code
        +CharField creater
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class AsnDetailModel {
        +CharField asn_code
        +IntegerField asn_status
        +CharField supplier
        +CharField goods_code
        +CharField goods_desc
        +IntegerField goods_qty
        +IntegerField goods_actual_qty
        +IntegerField sorted_qty
        +IntegerField goods_shortage_qty
        +IntegerField goods_more_qty
        +IntegerField goods_damage_qty
        +FloatField goods_weight
        +FloatField goods_volume
        +FloatField goods_cost
        +CharField creater
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    AsnListModel "1" --> "*" AsnDetailModel : contains
```

Sources: [asn/serializers.py:5-65](). [asn/views.py:1-140]().

The ASN (Advanced Shipping Notice) models handle inbound shipments:

- **AsnListModel**: Represents the header information for a shipment, including supplier, overall metrics, and status
- **AsnDetailModel**: Contains line items for each product in the shipment with detailed quantity information

The ASN process tracks goods through several states, represented by the `asn_status` field:
1. Created (status 1)
2. Pre-Delivery (status 2)
3. Pre-Load (status 3) 
4. Pre-Sort
5. Sorting
6. Finished

As goods move through these states, inventory counts in StockListModel and StockBinModel are updated. Fields like `goods_actual_qty` and various shortage/overage fields allow for handling discrepancies between expected and actual received quantities.

Sources: [asn/views.py:85-180](). [asn/views.py:490-620]().

## Outbound Process Models (DN)

```mermaid
classDiagram
    class DnListModel {
        +CharField dn_code
        +IntegerField dn_status
        +CharField customer
        +FloatField total_weight
        +FloatField total_volume
        +FloatField total_cost
        +JSONField transportation_fee
        +CharField bar_code
        +CharField creater
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class DnDetailModel {
        +CharField dn_code
        +IntegerField dn_status
        +CharField customer
        +CharField goods_code
        +CharField goods_desc
        +IntegerField goods_qty
        +IntegerField pick_qty
        +IntegerField picked_qty
        +IntegerField intransit_qty
        +IntegerField delivery_actual_qty
        +IntegerField delivery_shortage_qty
        +IntegerField delivery_more_qty
        +IntegerField delivery_damage_qty
        +FloatField goods_weight
        +FloatField goods_volume
        +FloatField goods_cost
        +CharField creater
        +BooleanField back_order_label
        +CharField openid
        +BooleanField is_delete
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class PickingListModel {
        +CharField dn_code
        +CharField bin_name
        +CharField goods_code
        +IntegerField picking_status
        +IntegerField pick_qty
        +IntegerField picked_qty
        +CharField t_code
        +CharField creater
        +CharField openid
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    DnListModel "1" --> "*" DnDetailModel : contains
    DnListModel "1" --> "*" PickingListModel : generates
```

Sources: [dn/serializers.py:30-145](). [dn/views.py:1-200]().

The DN (Delivery Note) models handle outbound shipments:

- **DnListModel**: Represents the header information for a delivery, including customer, overall metrics, and status
- **DnDetailModel**: Contains line items for each product in the delivery with detailed quantity information
- **PickingListModel**: Manages the picking process from specific bins for fulfilling the DN

The DN process follows these main stages, represented by the `dn_status` field:
1. Created (status 1)
2. Confirmed (status 2)
3. Picking
4. Picked
5. Shipping
6. Shipped

The picking process is particularly detailed, with the PickingListModel identifying specific bins to pick from, quantities to pick, and tracking progress. The system supports back orders through the `back_order_label` field in DnDetailModel, handling cases when stock is insufficient.

Sources: [dn/views.py:520-590](). [dn/views.py:140-300]().

## Inventory Control Models

```mermaid
classDiagram
    class CyclecountModeDayModel {
        +CharField openid
        +IntegerField cyclecount_status
        +CharField bin_name
        +CharField goods_code
        +BigIntegerField goods_qty
        +BigIntegerField physical_inventory
        +BigIntegerField difference
        +CharField creater
        +CharField t_code
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class QTYRecorder {
        +CharField openid
        +CharField mode_code
        +CharField bin_name
        +CharField goods_code
        +CharField goods_desc
        +BigIntegerField goods_qty
        +CharField store_code
        +CharField creater
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    class ManualCyclecountModeModel {
        +CharField openid
        +IntegerField cyclecount_status
        +CharField bin_name
        +CharField goods_code
        +BigIntegerField goods_qty
        +BigIntegerField physical_inventory
        +BigIntegerField difference
        +CharField creater
        +CharField t_code
        +DateTimeField create_time
        +DateTimeField update_time
    }
    
    StockBinModel "1" --> "*" CyclecountModeDayModel : counted_by
    StockBinModel "1" --> "*" QTYRecorder : recorded_by
    StockBinModel "1" --> "*" ManualCyclecountModeModel : manually_counted_by
```

Sources: [cyclecount/models.py:1-58](). [cyclecount/views.py:1-100]().

The inventory control models maintain accuracy of stock quantities:

- **CyclecountModeDayModel**: Supports regular cycle counting operations, comparing system quantities with physical counts
- **QTYRecorder**: Records all quantity changes for audit and traceability
- **ManualCyclecountModeModel**: Enables ad-hoc inventory counting operations

These models support key inventory management processes:
1. Scheduled cycle counting
2. Discrepancy resolution
3. Inventory adjustments
4. Audit trails for stock movements

The cycle count process compares the system quantity (`goods_qty`) with the physical count (`physical_inventory`) and records any `difference`. This drives inventory adjustments to maintain accuracy.

Sources: [cyclecount/views.py:105-125](). [cyclecount/views.py:295-330]().

## Data Flow Between Models

### Inbound Process Flow

```mermaid
sequenceDiagram
    participant ASN as "ASN Models"
    participant Stock as "Stock Models"
    participant Bin as "Bin Models"
    
    ASN->>Stock: Create ASN - Update asn_stock
    ASN->>ASN: Update status (Pre-Delivery)
    ASN->>Stock: Move to pre_load_stock
    ASN->>ASN: Update status (Pre-Load)
    ASN->>Stock: Move to pre_sort_stock
    ASN->>ASN: Update status (Pre-Sort)
    ASN->>Stock: Record actual quantities
    ASN->>Stock: Calculate shortages/overages
    ASN->>Bin: Assign stock to specific bins
    ASN->>Stock: Update goods_qty, can_order_stock
    ASN->>ASN: Update status (Finished)
```

Sources: [asn/views.py:490-610](). [stock/views.py:85-140]().

### Outbound Process Flow

```mermaid
sequenceDiagram
    participant DN as "DN Models"
    participant Stock as "Stock Models"
    participant Picking as "Picking Model"
    
    DN->>Stock: Create DN - Update dn_stock
    DN->>DN: Confirm order - Status 2
    DN->>Stock: Move dn_stock to ordered_stock
    DN->>Picking: Generate picking list
    Picking->>Stock: Update pick_qty in bins
    Picking->>Stock: Update picked_qty when picked
    DN->>Stock: Update pick_stock, picked_stock
    DN->>DN: Update status (Shipped)
    DN->>Stock: Reduce final inventory
```

Sources: [dn/views.py:520-590](). [dn/views.py:140-300]().

### Cycle Count Process Flow

```mermaid
sequenceDiagram
    participant CC as "Cycle Count Models"
    participant Stock as "Stock Models"
    participant QTY as "QTY Recorder"
    
    CC->>Stock: Initiate count - Record current qty
    CC->>CC: Record physical count
    CC->>CC: Calculate difference
    CC->>Stock: If difference, adjust stock
    CC->>QTY: Record adjustment for traceability
    CC->>CC: Update cyclecount_status
```

Sources: [cyclecount/views.py:105-125](). [cyclecount/views.py:295-330]().

## Common Data Model Patterns

Several design patterns are common across the data models in GreaterWMS:

1. **Multi-status tracking**: Models like AsnListModel and DnListModel use status fields to track progress through workflows
2. **Detailed quantity tracking**: Different quantity fields track stock in various statuses (e.g., `can_order_stock`, `ordered_stock`)
3. **Header-detail pattern**: List models (headers) with corresponding detail models for line items
4. **OpenID and authentication**: All models include `openid` field for multi-tenant support
5. **Soft deletion**: `is_delete` flag allows "deletion" without losing data history
6. **Audit fields**: All models track creation and update times, as well as the user who created or modified the record

Sources: [goods/models.py:1-34](). [asn/serializers.py:5-65](). [dn/serializers.py:30-145]().

## Data Integrity and Relationships

The GreaterWMS data models maintain data integrity through several methods:

1. **Foreign key relationships**: Maintained programmatically in the business logic
2. **Transactional operations**: Stock updates are done in coordinated operations
3. **Validation**: Serializers validate input data before it can be saved
4. **Status-based constraints**: Actions are only allowed based on appropriate status values

For example, when creating a DN detail, the system:
1. Validates that the referenced DN exists
2. Validates that the goods code is valid
3. Checks if sufficient stock is available
4. Updates multiple stock quantity fields atomically

Sources: [dn/views.py:185-300](). [asn/views.py:190-300](). [stock/views.py:85-140]().

## Data Model Implementation

The data models in GreaterWMS are implemented as Django models, with extensive use of Django REST Framework for the API layer. The system employs:

1. **Model serializers**: Convert between Python objects and JSON representations
2. **Custom validation**: Data validation through serializer methods and utility functions
3. **Viewsets**: Handle CRUD operations and business logic for each model
4. **Filters**: Allow querying models with complex criteria

This approach allows for a clean separation between data storage, business logic, and the API interface, while maintaining consistency across the system.

Sources: [goods/serializers.py:35-65](). [asn/serializers.py:5-65](). [dn/serializers.py:30-145](). [utils/datasolve.py:1-50]().

---

# Page: Business Logic

# Business Logic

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
- [goods/files.py](goods/files.py)
- [scanner/models.py](scanner/models.py)
- [scanner/urls.py](scanner/urls.py)
- [scanner/views.py](scanner/views.py)
- [stock/views.py](stock/views.py)
- [supplier/files.py](supplier/files.py)
- [templates/dist/spa/statics/baseurl.txt](templates/dist/spa/statics/baseurl.txt)
- [templates/public/statics/baseurl.txt](templates/public/statics/baseurl.txt)
- [uploadfile/serializers.py](uploadfile/serializers.py)
- [uploadfile/urls.py](uploadfile/urls.py)
- [uploadfile/views.py](uploadfile/views.py)
- [utils/datasolve.py](utils/datasolve.py)
- [utils/jwt.py](utils/jwt.py)

</details>



This page details the core business logic that drives warehouse operations in GreaterWMS. It describes the fundamental processes for goods movement, inventory management, and the state transitions that occur during various warehouse operations. For information about the data models that support these operations, see [Data Models](#2.3).

## Overview of Business Process Flow

The GreaterWMS system orchestrates four key business processes that form the foundation of warehouse operations:

1. **Inbound Management (ASN)** - Processing of incoming goods from suppliers
2. **Outbound Management (DN)** - Fulfilling customer orders
3. **Stock Management** - Maintaining accurate inventory records
4. **Cycle Count** - Auditing inventory to ensure accuracy

These processes interact with each other to create a complete warehouse management system:

```mermaid
flowchart TD
    subgraph "Business Process Flow"
        ASN["Inbound Management (ASN)"] --> Stock["Stock Management"]
        Stock --> DN["Outbound Management (DN)"]
        Stock <--> Cycle["Cycle Count"]
        DN --> Stock
    end

    subgraph "Supporting Operations"
        Upload["Data Import"] --> Goods["Goods Management"]
        Upload --> Supplier["Supplier Management"]
        Upload --> Customer["Customer Management"]
        Goods --> ASN
        Goods --> DN
        Supplier --> ASN
        Customer --> DN
    end
```

Sources: [asn/views.py](), [dn/views.py](), [stock/views.py](), [cyclecount/views.py]()

## Inbound Process (ASN)

### ASN Status Flow

The inbound process follows a defined workflow managed through status transitions:

```mermaid
stateDiagram-v2
    [*] --> "Created (1)"
    "Created (1)" --> "Pre-Delivery (2)": Pre-Load
    "Pre-Delivery (2)" --> "Pre-Sort (3)": Pre-Sort
    "Pre-Sort (3)" --> "Sorting (4)": Sorting
    "Sorting (4)" --> "Finished (5)": Complete
    
    state "Sorting (4)" {
        [*] --> CountActual
        CountActual --> RecordShortage: Shortage
        CountActual --> RecordExcess: Excess
        CountActual --> Normal: Match
    }
```

Sources: [asn/views.py:492-610](), [asn/views.py:612-741]()

### ASN Creation and Management

The ASN module handles the creation and management of incoming shipments:

1. **ASN Creation**: Creates a unique ASN code with associated bar code
2. **ASN Detail Addition**: Adds goods details including quantity, weight, volume, etc.
3. **Status Progression**: Manages the transition through warehouse receiving steps

```mermaid
sequenceDiagram
    participant Client
    participant ASNList as "AsnListModel"
    participant ASNDetail as "AsnDetailModel"
    participant Stock as "StockList"
    
    Client->>ASNList: Create ASN (Status 1)
    Client->>ASNDetail: Add Goods Details
    Note over ASNDetail,Stock: Updates asn_stock
    Client->>ASNList: Pre-Load (Status 2)
    Note over ASNDetail,Stock: Transfer asn_stock to pre_load_stock
    Client->>ASNList: Pre-Sort (Status 3)
    Note over ASNDetail,Stock: Transfer pre_load_stock to pre_sort_stock
    Client->>ASNList: Sort (Status 4-5)
    Note over ASNDetail,Stock: Record actual quantities, shortages, excesses
```

Key business logic components:

1. **Automatic ASN Code Generation**: 
   System generates sequential ASN codes with date prefix (e.g., ASN20230501001)
   
2. **Inventory Impact**: 
   - When ASN is created: Increases `asn_stock` for each product
   - During pre-load: Transfers from `asn_stock` to `pre_load_stock`
   - During pre-sort: Transfers from `pre_load_stock` to `pre_sort_stock`
   - During sorting: Records actual received quantities, shortages, or excesses

3. **Stock Reconciliation**:
   During the sorting phase, actual goods quantities are compared to expected quantities, and discrepancies are recorded. Three possible outcomes:
   - Quantity matches: Normal processing
   - Shortage detected: Records shortage quantity
   - Excess detected: Records excess quantity

Sources: [asn/views.py:34-139](), [asn/views.py:140-436](), [asn/views.py:612-741]()

## Outbound Process (DN)

### DN Status Flow

The outbound process follows a series of status transitions from order creation to delivery:

```mermaid
stateDiagram-v2
    [*] --> "Created (1)"
    "Created (1)" --> "Confirmed (2)": Confirm Order
    "Confirmed (2)" --> "Picking (3)": Generate Picking List
    "Picking (3)" --> "Picked (4)": Pick Complete
    "Picked (4)" --> "Shipping (5)": Ship
    "Shipping (5)" --> "Delivered (6)": Deliver
    
    "Confirmed (2)" --> "Back Order": Insufficient Stock
    "Back Order" --> "Confirmed (2)": Reprocess
```

Sources: [dn/views.py:36-140](), [dn/views.py:524-1200]()

### DN Creation and Management

The DN module manages the entire order fulfillment process:

1. **DN Creation**: Creates a delivery note with unique code and bar code
2. **DN Detail Addition**: Adds product details for the order
3. **Order Confirmation**: Allocates inventory for fulfillment
4. **Picking**: Assigns picking tasks from specific bins
5. **Shipping and Delivery**: Tracks shipment and delivery status

```mermaid
sequenceDiagram
    participant Client
    participant DNList as "DnListModel"
    participant DNDetail as "DnDetailModel"
    participant Stock as "StockList"
    participant PickList as "PickingListModel"
    
    Client->>DNList: Create DN (Status 1)
    Client->>DNDetail: Add Order Details
    Note over DNDetail,Stock: Updates dn_stock
    Client->>DNList: Confirm Order (Status 2)
    Note over DNDetail,Stock: Updates can_order_stock, ordered_stock
    Client->>PickList: Generate Picking List (Status 3)
    Note over PickList,Stock: Assigns stock from specific bins
    Client->>PickList: Complete Picking (Status 4)
    Client->>DNList: Ship (Status 5)
    Client->>DNList: Deliver (Status 6)
    Note over DNList,Stock: Final stock reduction
```

Key business logic components:

1. **Automatic DN Code Generation**: 
   System generates sequential DN codes with date prefix (e.g., DN20230501001)
   
2. **Inventory Allocation**: 
   - When DN is created: Increases `dn_stock` for requested goods
   - When confirmed: Allocates actual inventory by reducing `can_order_stock` and increasing `ordered_stock`
   - When delivered: Final adjustment of inventory levels

3. **Back Order Handling**:
   If insufficient stock exists during confirmation, system can create back orders for later fulfillment

4. **Bin Selection Logic**:
   System selects optimal bins for picking based on priorities and bin properties

Sources: [dn/views.py:36-140](), [dn/views.py:142-458](), [dn/views.py:524-747]()

## Stock Management

### Stock Status Model

Stock in GreaterWMS is tracked in multiple statuses to represent different inventory states:

```mermaid
classDiagram
    class StockListModel {
        goods_code: String
        goods_desc: String
        goods_qty: Integer
        can_order_stock: Integer
        ordered_stock: Integer
        asn_stock: Integer
        dn_stock: Integer
        pre_load_stock: Integer
        pre_sort_stock: Integer
        sorted_stock: Integer
        inspect_stock: Integer
        damage_stock: Integer
        hold_stock: Integer
    }
    
    class StockBinModel {
        bin_name: String
        goods_code: String
        goods_qty: Integer
        pick_qty: Integer
        picked_qty: Integer
        bin_property: String
    }
    
    StockListModel "1" -- "many" StockBinModel: stores in
```

Sources: [stock/views.py:18-84](), [stock/views.py:51-189]()

### Stock Movement Logic

Stock movement between different statuses and bins is a critical function:

```mermaid
flowchart TD
    subgraph "Stock Movement Operations"
        direction LR
        ASN("ASN Process") --> |"Updates"| StockList["Stock List"]
        DN("DN Process") --> |"Updates"| StockList
        CycleCount("Cycle Count") --> |"Adjusts"| StockList
        StockList --> |"Distributed in"| Bins["Stock Bins"]
        
        Move["Bin Movement"] --> |"Transfers"| Bins
    end
    
    subgraph "Bin Properties"
        Normal["Normal Bin"]
        Damage["Damage Bin"]
        Inspect["Inspection Bin"]
        Hold["Holding Bin"]
    end
    
    Bins --> Normal
    Bins --> Damage
    Bins --> Inspect
    Bins --> Hold
```

Stock movement operations include:

1. **Bin-to-Bin Transfers**: Moving inventory between bins
2. **Status Changes**: Changing inventory from one status to another
3. **Property Updates**: Moving stock between bins with different properties affects corresponding stock statuses

When stock is moved between bins with different properties, the system automatically updates the corresponding stock status. For example:

- Moving from Normal bin to Damage bin: Decreases `can_order_stock`, increases `damage_stock`
- Moving from Damage bin to Normal bin: Decreases `damage_stock`, increases `can_order_stock`

The system maintains accurate inventory counts across all statuses and locations through these movements.

Sources: [stock/views.py:86-546]()

## Cycle Count Process

Cycle count is the process of auditing inventory to ensure physical stock matches system records:

```mermaid
sequenceDiagram
    participant User
    participant System
    participant CycleCount as "CyclecountModeDayModel"
    participant Stock as "StockList/StockBin"
    
    System->>CycleCount: Generate Count Tasks
    User->>CycleCount: Record Physical Count
    CycleCount->>CycleCount: Calculate Differences
    alt No Discrepancy
        CycleCount->>Stock: No Change Required
    else Discrepancy Found
        CycleCount->>Stock: Adjust Stock Quantities
        CycleCount->>QTYRecorder: Record Adjustment History
    end
```

Sources: [cyclecount/views.py:25-47](), [cyclecount/views.py:48-124]()

### Cycle Count Types

GreaterWMS supports two types of cycle count:

1. **Automatic Cycle Count**: System-generated count tasks based on scheduling rules
2. **Manual Cycle Count**: User-initiated count tasks for specific goods or locations

Key business logic components:

1. **Discrepancy Handling**: 
   - System calculates the difference between expected and actual quantities
   - Adjustments are applied to stock records
   - History of all adjustments is maintained

2. **Multi-Stage Process**:
   - Task generation
   - Physical counting
   - Discrepancy identification
   - Stock adjustment
   - Audit record creation

Sources: [cyclecount/views.py:106-124](), [cyclecount/views.py:296-330]()

## Data Import and Master Data Management

GreaterWMS provides functionality to import and manage master data through file uploads:

```mermaid
flowchart LR
    subgraph "Upload Process"
        Upload["Upload File"] --> Validate["Validate Data"]
        Validate --> Process["Process Records"]
        Process --> Create["Create/Update Records"]
    end
    
    subgraph "Master Data Types"
        Goods["Goods Data"]
        Supplier["Supplier Data"]
        Customer["Customer Data"]
        Capital["Capital Data"]
        Freight["Freight Data"]
    end
    
    Create --> Goods
    Create --> Supplier
    Create --> Customer
    Create --> Capital
    Create --> Freight
```

Key business logic components:

1. **Data Validation**: Ensures imported data meets system requirements
2. **Bulk Processing**: Efficiently processes large volumes of data
3. **Related Data Creation**: Creates associated records automatically

For example, when uploading goods data, the system also:
- Creates supplier records for new suppliers
- Creates unit, class, brand, and other attribute records
- Generates scanner codes for the goods

Sources: [uploadfile/views.py:27-173](), [uploadfile/views.py:275-351](), [uploadfile/views.py:353-429]()

## Integration with Scanner System

The scanner module provides integration with physical barcode scanners to streamline warehouse operations:

```mermaid
sequenceDiagram
    participant Scanner as "Physical Scanner"
    participant App as "Mobile App"
    participant API as "Scanner API"
    participant Business as "Business Logic Modules"
    
    Scanner->>App: Scan Barcode
    App->>API: Send Scan Data
    API->>Business: Process Scan Event
    alt ASN Scan
        Business->>Business: Update ASN Status
    else DN Scan
        Business->>Business: Update DN Status
    else Bin Scan
        Business->>Business: Process Stock Movement
    else Cycle Count Scan
        Business->>Business: Record Count Data
    end
    Business->>API: Return Result
    API->>App: Display Result
```

The scanner system uses JWT tokens to encode process data within barcodes, enabling secure and stateless scanning operations.

Sources: [scanner/views.py:20-187](), [utils/jwt.py:1-31]()

## Cross-Cutting Business Rules

Several business rules apply across multiple processes:

1. **User Authorization**:
   - All operations are tied to the user's openid
   - Data visibility is restricted to the user's authorized data

2. **Soft Deletion**:
   - Records are marked with `is_delete` rather than actually removed
   - This preserves data integrity while hiding obsolete data

3. **Automatic Code Generation**:
   - ASN codes, DN codes, and other identifiers follow consistent patterns
   - Date-based prefixes ensure chronological ordering

4. **Stock Consistency**:
   - All operations that affect stock are carefully balanced
   - Different stock statuses always sum to the total

5. **Bin Empty Management**:
   - Bins track an `empty_label` to indicate when they contain no stock
   - This facilitates warehouse space management

Sources: [asn/views.py:92-115](), [dn/views.py:95-120](), [stock/views.py:165-177](), [cyclecount/views.py:396-416]()

## Summary

The business logic in GreaterWMS implements a complete warehouse management workflow from goods receipt through storage to order fulfillment. Each process maintains the integrity of stock records while efficiently tracking goods movement through the warehouse. The system's approach to status tracking and inventory management provides a comprehensive solution for warehouse operations.

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/dist/spa/index.html](templates/dist/spa/index.html)
- [templates/package.json](templates/package.json)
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

</details>



This document outlines the frontend architecture of GreaterWMS, a warehouse management system built using Vue.js and the Quasar framework. It explains the core components, structure, and functionality of the web interface that users interact with. For information about the backend system, see [Backend System](#2).

## 1. Architecture Overview

The GreaterWMS frontend is built as a single-page application (SPA) using Vue.js and Quasar Framework. It communicates with the backend through RESTful API endpoints and is designed to be responsive, supporting web, mobile, and desktop interfaces.

```mermaid
flowchart TB
    subgraph "Frontend Architecture"
        WebUI["Vue.js/Quasar UI"]
        Router["Vue Router"]
        Store["State Management"]
        i18n["Internationalization"]
        APIClient["Axios API Client"]
        
        WebUI --> Router
        WebUI --> Store
        WebUI --> i18n
        WebUI --> APIClient
        
        subgraph "Views/Pages"
            Dashboard["Dashboard"]
            Inbound["Inbound Management"]
            Outbound["Outbound Management"]
            Stock["Stock Management"]
            Goods["Goods Management"]
            Settings["Settings/Configuration"]
        end
        
        Router --> Views/Pages
        
        subgraph "Components"
            Layout["MainLayout"]
            Tables["Data Tables"]
            Forms["Input Forms"]
            Dialogs["Dialog Boxes"]
            Charts["Charts/Reports"]
        end
        
        WebUI --> Components
        
        APIClient --> |"HTTP Requests"|Backend["Backend API"]
    end
```

Sources:
- [templates/src/layouts/MainLayout.vue]()
- [templates/src/router/routes.js]()
- [templates/src/boot/axios_request.js]()
- [templates/package.json]()

## 2. Key Technologies

The frontend is built using the following key technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| Vue.js | ^2.x | JavaScript framework for building user interfaces |
| Quasar | ^1.15.23 | UI component library and framework based on Vue.js |
| Axios | ^0.21.2 | Promise-based HTTP client for API requests |
| Vue Router | (Quasar bundled) | Official router for Vue.js applications |
| Vue I18n | ^8.24.4 | Internationalization plugin for Vue.js |
| ECharts | ^5.2.1 | Interactive charting and visualization library |
| Dexie | ^3.0.3 | IndexedDB wrapper for client-side storage |

Sources:
- [templates/package.json:12-39]()

## 3. Application Structure

The application is structured around a main layout that includes a header, a side menu, and a content area where different pages are rendered based on the current route.

```mermaid
flowchart TB
    subgraph "MainLayout"
        Header["Header Component<br>(Navigation, Language, User)"]
        Drawer["Side Drawer<br>(Menu Navigation)"]
        Content["Page Container<br>(Router View)"]
        Dialogs["Dialog Components<br>(Login, Register, etc.)"]
        
        Header --> Content
        Drawer --> Content
    end
    
    subgraph "Page Components"
        Index["Index/Home"]
        Dashboard["Dashboard Pages"]
        Inbound["Inbound Pages"]
        Outbound["Outbound Pages"]
        Stock["Stock Pages"]
        Goods["Goods Pages"]
        BaseInfo["BaseInfo Pages"]
        Warehouse["Warehouse Pages"]
        Finance["Finance Pages"]
        Staff["Staff Pages"]
        Driver["Driver Pages"]
        Upload["Upload Center"]
        Download["Download Center"]
    end
    
    Content --> Page Components
```

Sources:
- [templates/src/layouts/MainLayout.vue:1-472]()
- [templates/src/router/routes.js:1-350]()

### 3.1 Main Layout Components

The `MainLayout.vue` component serves as the shell of the application and contains:

1. **Header Bar** - Contains the site title, language selector, and user authentication controls
2. **Side Drawer** - The main navigation menu for the application
3. **Page Container** - Where the router view renders the current page component
4. **Dialog Components** - Modals for login, registration, and user settings

Sources:
- [templates/src/layouts/MainLayout.vue:6-291]()

### 3.2 Routing System

The application uses Vue Router to manage navigation. The routes are defined in `routes.js` and are structured hierarchically to match the application's module organization.

```mermaid
flowchart TB
    Root["/ (Root)"] --> Index["Index Page"]
    Root --> Dashboard["dashboard/*"]
    Root --> Inbound["inbound/*"]
    Root --> Outbound["outbound/*"]
    Root --> Stock["stock/*"]
    Root --> Goods["goods/*"]
    Root --> BaseInfo["baseinfo/*"]
    Root --> Warehouse["warehouse/*"]
    Root --> Finance["finance/*"]
    Root --> Staff["staff/*"]
    Root --> Driver["driver/*"]
    Root --> Upload["uploadcenter/*"]
    Root --> Download["downloadcenter/*"]
    
    Dashboard --> |"outbounddashboard<br>inbounddashboard<br>inboundAndOutbound"| DashboardPages["Dashboard Pages"]
    Inbound --> |"asn, predeliverystock,<br>preloadstock, presortstock,<br>sortstock, shortage, more,<br>asnfinish"| InboundPages["Inbound Pages"]
    Outbound --> |"dn, freshorder, neworder,<br>pickstock, pickedstock,<br>pickinglist, shippedstock,<br>backorder, pod"| OutboundPages["Outbound Pages"]
    Stock --> |"stocklist, stockbinlist,<br>emptybin, occupiedbin,<br>cyclecount, cyclecountrecorder,<br>handcount, handcountrecorder"| StockPages["Stock Pages"]
    Goods --> |"goodslist, goodsunit,<br>goodsclass, goodsbrand,<br>goodscolor, goodsspecs,<br>goodsshape, goodsorigin"| GoodsPages["Goods Pages"]
```

Sources:
- [templates/src/router/routes.js:1-350]()
- [templates/src/pages/Index.vue]()
- [templates/src/pages/dashboard/dashboard.vue]()

## 4. State Management and API Communication

### 4.1 API Communication

The frontend communicates with the backend using Axios, a promise-based HTTP client. API requests are centralized in the `axios_request.js` file, which provides methods for different types of HTTP requests (GET, POST, PUT, DELETE) with proper authentication handling.

```mermaid
sequenceDiagram
    participant Component as Vue Component
    participant API as axios_request.js
    participant Backend as Backend API
    
    Component->>API: Call API method (get, post, etc.)
    API->>API: Add Authentication Headers
    API->>Backend: Send HTTP Request
    Backend-->>API: Response Data
    API->>API: Process Response/Handle Errors
    API-->>Component: Return Processed Data
```

Sources:
- [templates/src/boot/axios_request.js:16-328]()

### 4.2 Request Interceptors

The application uses Axios interceptors to add authentication tokens and process responses, including error handling:

1. **Request Interceptors** - Add authentication headers and language preferences
2. **Response Interceptors** - Process responses, handle errors, and display notifications

Sources:
- [templates/src/boot/axios_request.js:46-190]()

## 5. Authentication System

The frontend includes a comprehensive authentication system that supports both user and admin login methods.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        Login["Login Component"] --> |"User Login"| UserAuth["Staff Authentication<br>(OpenID + Check Code)"]
        Login --> |"Admin Login"| AdminAuth["Admin Authentication<br>(Username + Password)"]
        
        UserAuth --> |"Success"| StoreToken["Store Authentication<br>in LocalStorage"]
        AdminAuth --> |"Success"| StoreToken
        
        StoreToken --> AuthState["Set Authentication State"]
        AuthState --> ProtectedRoutes["Access Protected Routes"]
        
        Login --> |"New User"| Register["Register Component"]
        Register --> |"Success"| StoreToken
    end
```

The authentication process:

1. Users can log in as regular users with OpenID and check code or as administrators with username and password
2. After successful authentication, the token is stored in LocalStorage
3. The token is included in subsequent API requests via the Axios interceptors
4. The authentication state is maintained using LocalStorage

Sources:
- [templates/src/layouts/MainLayout.vue:484-727]()
- [templates/src/layouts/MainLayout.vue:809-932]()

## 6. Internationalization (i18n)

The application supports multiple languages through the Vue I18n plugin. The language files are stored in the `i18n` directory, and the current language can be changed through the UI.

```mermaid
flowchart TB
    subgraph "Internationalization System"
        i18nPlugin["Vue I18n Plugin"]
        
        subgraph "Language Files"
            EN["en-US (English)"]
            ZH-HANS["zh-hans (Chinese Simplified)"]
            ZH-HANT["zh-hant (Chinese Traditional)"]
            JA["ja (Japanese)"]
            Other["Other Languages<br>(French, Portuguese, Spanish, etc.)"]
        end
        
        i18nPlugin --> Language Files
        
        UI["Language Selector UI"] --> |"Change Language"| StoreLocale["Store in LocalStorage"]
        StoreLocale --> LoadLanguage["Load Language File"]
        LoadLanguage --> i18nPlugin
        
        Component["Vue Components"] --> |"$t('key')"| i18nPlugin
        i18nPlugin --> |"Translated Text"| Component
    end
```

Key features of the i18n implementation:

1. Support for multiple languages (English, Chinese, Japanese, etc.)
2. Language selection in the UI
3. Language preference stored in LocalStorage
4. Translation keys organized by functional areas
5. Translation function accessible via `$t('key')` in components

Sources:
- [templates/src/layouts/MainLayout.vue:155-183]()
- [templates/src/i18n/zh-hans/index.js:1-50]()
- [templates/src/i18n/ja/index.js:1-50]()
- [templates/src/i18n/zh-hant/index.js:1-50]()

## 7. UI Components and Page Structure

The UI is built using Quasar components and follows a consistent structure across different functional areas.

### 7.1 Common Page Structure

Most data management pages follow this pattern:

1. **Table Component** - Displays the list of items with pagination
2. **Action Buttons** - For actions like add, edit, delete, refresh
3. **Search/Filter** - For filtering the data
4. **Forms** - For creating and editing items, usually in dialog boxes

```mermaid
flowchart TB
    subgraph "Typical Data Page Structure"
        Header["Page Header<br>(Title, Action Buttons, Search)"]
        Table["Data Table<br>(Rows with Action Buttons)"]
        Pagination["Pagination Controls"]
        
        Header --> Table
        Table --> Pagination
        
        subgraph "Dialogs"
            CreateForm["Creation Form"]
            EditForm["Edit Form"]
            DeleteConfirm["Delete Confirmation"]
        end
        
        Header --> |"New Button"| CreateForm
        Table --> |"Edit Button"| EditForm
        Table --> |"Delete Button"| DeleteConfirm
    end
```

Sources:
- [templates/src/pages/inbound/asn.vue:1-50]()
- [templates/src/pages/outbound/dn.vue:1-50]()
- [templates/src/pages/goods/goodslist.vue:1-50]()
- [templates/src/pages/staff/stafflist.vue:1-50]()

### 7.2 Dashboard Components

The dashboard pages use charts and summary cards to display business analytics:

```mermaid
flowchart TB
    subgraph "Dashboard Structure"
        Tabs["Navigation Tabs<br>(Outbound, Inbound, Combined)"]
        
        subgraph "Dashboard Content"
            SummaryCards["Summary Metric Cards"]
            Charts["ECharts Visualizations"]
            Tables["Data Tables"]
        end
        
        Tabs --> |"Tab Selection"| Dashboard Content
    end
```

Sources:
- [templates/src/pages/dashboard/dashboard.vue:1-52]()

## 8. Form Handling and Validation

Forms for data entry and editing use Quasar's form components with built-in validation:

1. **Input Controls** - Text fields, selects, numeric inputs
2. **Validation Rules** - Required fields, numeric constraints, etc.
3. **Submission Handling** - Form submission with API calls
4. **Error Handling** - Display of validation and server errors

Sources:
- [templates/src/pages/inbound/asn.vue:159-520]()
- [templates/src/pages/staff/stafflist.vue:158-212]()

## 9. Development Guidelines

### 9.1 Adding New Components

When adding new components:

1. Create the Vue component file in the appropriate directory under `pages/`
2. Add the route in `routes.js`
3. Add translations for all supported languages
4. Implement the API integration using the axios_request utility functions

### 9.2 Internationalization

When adding new text:

1. Add the translation key to all language files in the `i18n` directory
2. Use the `$t('key')` function in templates
3. Ensure the key hierarchy matches the module structure

### 9.3 Authentication

For protected routes and API calls:

1. Use the authenticated API methods from `axios_request.js`
2. Check the authentication state before performing sensitive operations
3. Handle unauthorized responses appropriately

## 10. Mobile Integration

The frontend is designed to be responsive and also supports mobile usage through Cordova integration. The mobile implementation uses the same codebase with responsive design considerations.

```mermaid
flowchart TB
    subgraph "Mobile Implementation"
        Cordova["Cordova Container"]
        WebView["WebView"]
        
        subgraph "Vue Application"
            ResponsiveUI["Responsive UI Components"]
            MobileSpecific["Mobile-Specific Views"]
            Scanner["Scanner Integration"]
        end
        
        Cordova --> WebView
        WebView --> Vue Application
        MobileSpecific --> Scanner
    end
```

Sources:
- [templates/package.json:12-39]()
- [templates/src/layouts/MainLayout.vue:24-95]()

This documentation provides an overview of the GreaterWMS frontend system. It covers the architecture, key technologies, component structure, authentication, internationalization, and development guidelines. For specific implementation details, please refer to the corresponding source files.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/dist/spa/index.html](templates/dist/spa/index.html)
- [templates/src/boot/axios_request.js](templates/src/boot/axios_request.js)
- [templates/src/i18n/ja/index.js](templates/src/i18n/ja/index.js)
- [templates/src/i18n/zh-hans/index.js](templates/src/i18n/zh-hans/index.js)
- [templates/src/i18n/zh-hant/index.js](templates/src/i18n/zh-hant/index.js)
- [templates/src/index.template.html](templates/src/index.template.html)
- [templates/src/layouts/MainLayout.vue](templates/src/layouts/MainLayout.vue)
- [templates/src/pages/Index.vue](templates/src/pages/Index.vue)
- [templates/src/pages/baseinfo/company.vue](templates/src/pages/baseinfo/company.vue)
- [templates/src/pages/baseinfo/customer.vue](templates/src/pages/baseinfo/customer.vue)
- [templates/src/pages/baseinfo/supplier.vue](templates/src/pages/baseinfo/supplier.vue)
- [templates/src/pages/dashboard/dashboard.vue](templates/src/pages/dashboard/dashboard.vue)
- [templates/src/pages/driverlist/driver.vue](templates/src/pages/driverlist/driver.vue)
- [templates/src/pages/goods/goodsbrand.vue](templates/src/pages/goods/goodsbrand.vue)
- [templates/src/pages/goods/goodsclass.vue](templates/src/pages/goods/goodsclass.vue)
- [templates/src/pages/goods/goodscolor.vue](templates/src/pages/goods/goodscolor.vue)
- [templates/src/pages/goods/goodslist.vue](templates/src/pages/goods/goodslist.vue)
- [templates/src/pages/goods/goodsorigin.vue](templates/src/pages/goods/goodsorigin.vue)
- [templates/src/pages/goods/goodsshape.vue](templates/src/pages/goods/goodsshape.vue)
- [templates/src/pages/goods/goodsspecs.vue](templates/src/pages/goods/goodsspecs.vue)
- [templates/src/pages/goods/goodsunit.vue](templates/src/pages/goods/goodsunit.vue)
- [templates/src/pages/inbound/asn.vue](templates/src/pages/inbound/asn.vue)
- [templates/src/pages/inbound/asnfinish.vue](templates/src/pages/inbound/asnfinish.vue)
- [templates/src/pages/inbound/inbound.vue](templates/src/pages/inbound/inbound.vue)
- [templates/src/pages/inbound/more.vue](templates/src/pages/inbound/more.vue)
- [templates/src/pages/inbound/predeliverystock.vue](templates/src/pages/inbound/predeliverystock.vue)
- [templates/src/pages/inbound/preloadstock.vue](templates/src/pages/inbound/preloadstock.vue)
- [templates/src/pages/inbound/presortstock.vue](templates/src/pages/inbound/presortstock.vue)
- [templates/src/pages/inbound/shortage.vue](templates/src/pages/inbound/shortage.vue)
- [templates/src/pages/inbound/sortstock.vue](templates/src/pages/inbound/sortstock.vue)
- [templates/src/pages/outbound/dn.vue](templates/src/pages/outbound/dn.vue)
- [templates/src/pages/staff/stafflist.vue](templates/src/pages/staff/stafflist.vue)
- [templates/src/pages/warehouse/binset.vue](templates/src/pages/warehouse/binset.vue)
- [templates/src/pages/warehouse/binsize.vue](templates/src/pages/warehouse/binsize.vue)
- [templates/src/pages/warehouse/warehouseset.vue](templates/src/pages/warehouse/warehouseset.vue)
- [templates/src/router/index.js](templates/src/router/index.js)
- [templates/src/router/routes.js](templates/src/router/routes.js)

</details>



The Web Interface of GreaterWMS provides the primary method for users to interact with the warehouse management system. This document describes the architecture, components, and functionality of the browser-based interface. For information about the mobile application interface, see [Mobile App](#3.2).

## 1. Overview

The GreaterWMS web interface is built using Vue.js with the Quasar framework, creating a responsive single-page application (SPA) that provides access to all warehouse management functions. The interface includes a main layout with navigation menu, dashboard views, and various functional modules for managing warehouse operations.

### Web Interface Architecture

```mermaid
graph TD
    Client["Web Browser"] --> MainLayout["MainLayout.vue"]
    MainLayout --> Router["router/index.js"]
    Router --> Routes["router/routes.js"]
    Routes --> PageComponents["Page Components (pages/*.vue)"]
    
    MainLayout --> AxiosRequests["boot/axios_request.js"]
    AxiosRequests --> API["Backend API"]
    
    MainLayout --> I18n["i18n/index.js"]
    I18n --> LangFiles["i18n/*.js (zh-hans, en-US, etc.)"]
```

Sources: [templates/src/layouts/MainLayout.vue](), [templates/src/router/routes.js](), [templates/src/router/index.js](), [templates/src/boot/axios_request.js]()

## 2. Main Layout Structure

The main layout of the web interface is defined in `MainLayout.vue` and consists of several key components:

1. Header (q-header) - Contains the application title, navigation controls, and user information
2. Left drawer (q-drawer) - Contains the main navigation menu
3. Page container (q-page-container) - Displays the current page component based on the route
4. Dialog components - For login, registration, and other modal interactions

### Layout Component Structure

```mermaid
graph TD
    MainLayout["MainLayout.vue"] --> Header["q-header (lines 6-292)"]
    MainLayout --> Drawer["q-drawer (lines 293-471)"]
    MainLayout --> PageContainer["q-page-container (lines 472-480)"]
    MainLayout --> Dialogs["q-dialog components (lines 481-729)"]
    
    Header --> Title["Title & Menu Button (lines 8-22)"]
    Header --> AppLinks["Mobile App Links (lines 24-95)"]
    Header --> GitHubLink["GitHub Link (lines 97-112)"]
    Header --> ApiLink["API Docs Link (lines 113-128)"]
    Header --> WarehouseSelect["Warehouse Selection (lines 130-154)"]
    Header --> LangSelect["Language Selection (lines 155-184)"]
    Header --> UserSection["User Section (lines 186-289)"]
    
    Drawer --> MenuItems["Menu Items (lines 302-468)"]
    
    Dialogs --> AuthDialog["Auth ID Dialog (lines 481-513)"]
    Dialogs --> LoginDialog["Login Dialog (lines 514-642)"]
    Dialogs --> RegisterDialog["Register Dialog (lines 643-729)"]
```

Sources: [templates/src/layouts/MainLayout.vue]()

### Navigation Structure

The navigation menu is organized into functional modules, with each item linking to a specific route in the application.

```mermaid
graph TD
    MainLayout["layouts/MainLayout.vue"] --> DrawerMenu["q-drawer (MainLayout.vue:293-471)"]
    MainLayout --> PageContainer["q-page-container (MainLayout.vue:472-480)"]
    
    DrawerMenu --> Dashboard["outbounddashboard (line 307)"]
    DrawerMenu --> Inbound["asn (line 321)"]
    DrawerMenu --> Outbound["dn (line 334)"]
    DrawerMenu --> Stock["stocklist (line 346)"]
    DrawerMenu --> Finance["capitallist (line 361)"]
    DrawerMenu --> Goods["goodslist (line 375)"]
    DrawerMenu --> BaseInfo["company (line 387)"]
    DrawerMenu --> Warehouse["warehouseset (line 399)"]
    
    PageContainer --> RouterView["router-view (line 479)"]
    RouterView --> CurrentPage["Current Page Component"]
```

Sources: [templates/src/layouts/MainLayout.vue](), [templates/src/router/routes.js]()

The main menu items and their corresponding components are:

| Menu Item | Route Name | Component Path | Description |
|-----------|------------|----------------|-------------|
| Dashboard | outbounddashboard | pages/dashboard/outbound.vue | Reports and statistics |
| Inbound | asn | pages/inbound/asn.vue | Manage incoming goods |
| Outbound | dn | pages/outbound/dn.vue | Manage outgoing goods |
| Stock | stocklist | pages/stock/stocklist.vue | Inventory management |
| Finance | capitallist | pages/finance/capitallist.vue | Financial management |
| Goods | goodslist | pages/goods/goodslist.vue | Product information |
| Base Info | company | pages/baseinfo/company.vue | Company settings |
| Warehouse | warehouseset | pages/warehouse/warehouseset.vue | Warehouse configuration |
| Staff | stafflist | pages/staff/stafflist.vue | User management |
| Driver | driverlist | pages/driver/driverlist.vue | Driver management |
| Upload Center | initializeupload | pages/uploadcenter/initializeupload.vue | Data imports |
| Download Center | downloadinbound | pages/downloadcenter/downloadinbound.vue | Data exports |

Sources: [templates/src/layouts/MainLayout.vue](), [templates/src/router/routes.js]()

## 3. Authentication System

The web interface provides both user and admin authentication methods. The authentication flow is handled primarily in the `MainLayout.vue` component.

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant MainLayout as "MainLayout.vue"
    participant AxiosRequests as "axios_request.js"
    participant Backend
    participant LocalStorage
    
    User->>MainLayout: Enter credentials (line 595-615)
    MainLayout->>AxiosRequests: Login() (line 809-871)
    AxiosRequests->>Backend: getauth() (line 834-839)
    Backend-->>AxiosRequests: Return response
    AxiosRequests-->>MainLayout: Return user data
    MainLayout->>LocalStorage: Store data (line 845-848)
    MainLayout->>User: Display authenticated interface
```

Sources: [templates/src/layouts/MainLayout.vue](), [templates/src/boot/axios_request.js]()

The authentication system uses the following key components:

1. **Login Dialog** (`MainLayout.vue:514-642`) - Provides login form for both users and administrators
2. **Register Dialog** (`MainLayout.vue:643-729`) - Allows new users to register
3. **Login Functions**:
   - `Login()` (`MainLayout.vue:809-871`) - Handles user login
   - `adminLogin()` (`MainLayout.vue:873-932`) - Handles administrator login
   - `Register()` (`MainLayout.vue:954-1001`) - Handles user registration

Authentication state is maintained in LocalStorage with the following keys:
- `openid` - The user's unique identifier
- `auth` - Authentication state flag
- `login_name` - Username
- `login_id` - User ID
- `login_mode` - Login type (user or admin)
- `staff_type` - User role

Sources: [templates/src/layouts/MainLayout.vue:845-848](), [templates/src/layouts/MainLayout.vue:900-903]()

## 4. Internationalization

The web interface supports multiple languages through Vue i18n. Language files are stored in the `templates/src/i18n/` directory.

### Supported Languages

| Language | Code | File |
|----------|------|------|
| English | en-US | i18n/en-US/index.js |
| Chinese (Simplified) | zh-hans | i18n/zh-hans/index.js |
| Chinese (Traditional) | zh-hant | i18n/zh-hant/index.js |
| Japanese | ja | i18n/ja/index.js |
| French | fr | Not shown in provided files |
| Portuguese | pt | Not shown in provided files |
| Spanish | sp | Not shown in provided files |
| German | de | Not shown in provided files |
| Russian | ru | Not shown in provided files |
| Arabic | ar | Not shown in provided files |
| Italian | it | Not shown in provided files |

Sources: [templates/src/layouts/MainLayout.vue:747-759](), [templates/src/i18n/zh-hans/index.js](), [templates/src/i18n/zh-hant/index.js](), [templates/src/i18n/ja/index.js]()

Language selection is implemented in the main layout header, and the selected language is stored in LocalStorage:

```javascript
// Language change implementation
langChange (e) {
  var _this = this
  _this.lang = e
  window.setTimeout(() => {
    location.reload()
  }, 1)
}
```

Sources: [templates/src/layouts/MainLayout.vue:1049-1055]()

## 5. Page Components Structure

Each page in the web interface follows a similar structure, using Vue Single File Components (.vue files). Let's examine the structure of a typical page component using the ASN (Advanced Shipping Notice) page as an example.

### ASN Page Component Structure

```mermaid
graph TD
    ASNPage["pages/inbound/asn.vue"] --> Template["Template (HTML)"]
    ASNPage --> Script["Script (JavaScript)"]
    
    Template --> QTable["q-table (lines 4-134)"]
    Template --> Pagination["Pagination (lines 136-158)"]
    Template --> QDialog["q-dialog (lines 159-730)"]
    
    QTable --> TopSlot["top Slot (lines 20-45)"]
    QTable --> BodySlot["body Slot (lines 45-134)"]
    
    TopSlot --> NewButton["New Button (lines 22-28)"]
    TopSlot --> RefreshButton["Refresh Button (lines 29-36)"]
    TopSlot --> SearchInput["Search Input (lines 39-43)"]
    
    BodySlot --> TableRows["Table Rows (lines 46-132)"]
    TableRows --> ActionButtons["Action Buttons (lines 56-116)"]
    
    Script --> Data["data() (Component State)"]
    Script --> Methods["methods (Component Logic)"]
    Methods --> GetList["getList() (Fetch Data)"]
    Methods --> NewFormOpen["newFormOpen() (Open New Form)"]
    Methods --> EditData["editData() (Edit Data)"]
    Methods --> DeleteData["deleteData() (Delete Data)"]
```

Sources: [templates/src/pages/inbound/asn.vue]()

Common UI Components used across pages:

| Component | Purpose | Example |
|-----------|---------|---------|
| q-table | Display tabular data | [templates/src/pages/inbound/asn.vue:4-134]() |
| q-dialog | Forms and modals | [templates/src/pages/inbound/asn.vue:159-730]() |
| q-btn | Action buttons | [templates/src/pages/inbound/asn.vue:22-28]() |
| q-input | Text input fields | [templates/src/pages/inbound/asn.vue:39-43]() |
| q-select | Dropdown menus | [templates/src/pages/inbound/asn.vue:169-182]() |
| q-pagination | Page navigation | [templates/src/pages/inbound/asn.vue:138-145]() |

## 6. Data Flow

The web interface communicates with the backend API via Axios requests, with request functions defined in `boot/axios_request.js`.

### API Request Flow

```mermaid
sequenceDiagram
    participant Page as "Page Component (e.g., asn.vue)"
    participant Axios as "axios_request.js"
    participant Backend as "Backend API"
    participant DB as "Database"
    
    Page->>Axios: getauth('asn/?asn_status=1')
    Axios->>Backend: HTTP GET /api/asn/?asn_status=1
    Backend->>DB: Query Database
    DB-->>Backend: Return Data
    Backend-->>Axios: Return JSON Response
    Axios-->>Page: Return Processed Data
    Page->>Page: Update Component State
    
    Page->>Axios: postauth('asn/', form_data)
    Axios->>Backend: HTTP POST /api/asn/
    Backend->>DB: Insert New Record
    DB-->>Backend: Return New Record ID
    Backend-->>Axios: Return Success Response
    Axios-->>Page: Return Processed Response
    Page->>Page: Update Component State
```

Sources: [templates/src/boot/axios_request.js](), [templates/src/pages/inbound/asn.vue](), [templates/src/pages/outbound/dn.vue]()

The main API request functions are:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| getauth | Authenticated GET request | [templates/src/boot/axios_request.js:661-669]() |
| postauth | Authenticated POST request | [templates/src/boot/axios_request.js:671-679]() |
| putauth | Authenticated PUT request | [templates/src/boot/axios_request.js:691-699]() |
| deleteauth | Authenticated DELETE request | [templates/src/boot/axios_request.js:701-709]() |
| patch | Authenticated PATCH request | [templates/src/boot/axios_request.js:681-689]() |

Request interceptors handle authentication by adding tokens and handling errors:

```javascript
axiosInstanceAuth.interceptors.request.use(
  function (config) {
    const auth = LocalStorage.getItem('auth')
    const login = SessionStorage.getItem('axios_check')
    if (auth || login) {
      config.headers.post['Content-Type'] = 'application/json, charset="utf-8"'
      config.headers.patch['Content-Type'] = 'application/json, charset="utf-8"'
      config.headers.put['Content-Type'] = 'application/json, charset="utf-8"'
      config.headers.token = LocalStorage.getItem('openid')
      config.headers.operator = LocalStorage.getItem('login_id')
      config.headers.language = lang
      // ...
      return config
    } else {
      // ...
      Bus.$emit('needLogin', true)
    }
  },
  // ...
)
```

Sources: [templates/src/boot/axios_request.js:46-69]()

## 7. Common Page Features

Most pages in the web interface share common features and functionality:

### Data Tables

Data tables display lists of records with filtering, pagination, and row actions:

```vue
<q-table
  class="my-sticky-header-column-table shadow-24"
  :data="table_list"
  row-key="id"
  :separator="separator"
  :loading="loading"
  :filter="filter"
  :columns="columns"
  hide-bottom
  :pagination.sync="pagination"
  no-data-label="No data"
  no-results-label="No data you want"
  :table-style="{ height: height }"
  flat
  bordered
>
```

Sources: [templates/src/pages/inbound/asn.vue:4-19](), [templates/src/pages/outbound/dn.vue:4-19](), [templates/src/pages/goods/goodslist.vue:4-19]()

### CRUD Operations

Standard Create, Read, Update, Delete operations are implemented across all pages:

| Operation | Implementation | Example |
|-----------|----------------|---------|
| Create | Form dialog with submit function | [templates/src/pages/inbound/asn.vue:159-730]() |
| Read | Data table with row details | [templates/src/pages/inbound/asn.vue:4-134]() |
| Update | Edit form with submit function | [templates/src/pages/goods/goodslist.vue:38-52]() |
| Delete | Delete confirmation dialog | [templates/src/pages/inbound/asn.vue:112-115]() |

### Search and Filtering

Search functionality is implemented through filter input fields:

```vue
<q-input outlined rounded dense debounce="300" color="primary" v-model="filter" :placeholder="$t('search')" @input="getSearchList()" @keyup.enter="getSearchList()">
  <template v-slot:append>
    <q-icon name="search" @click="getSearchList()" />
  </template>
</q-input>
```

Sources: [templates/src/pages/inbound/asn.vue:39-43](), [templates/src/pages/outbound/dn.vue:41-45](), [templates/src/pages/goods/goodslist.vue:30-34]()

## 8. Summary

The GreaterWMS web interface provides a comprehensive set of tools for warehouse management through a Vue.js/Quasar-based single page application. The interface follows a consistent structure across all pages, with a main layout containing navigation elements and page-specific content rendered in the main container area. The authentication system, internationalization support, and API communication layer provide a robust foundation for the application's functionality.

Key files:
- Main Layout: [templates/src/layouts/MainLayout.vue]()
- Router Configuration: [templates/src/router/routes.js](), [templates/src/router/index.js]()
- API Communication: [templates/src/boot/axios_request.js]()
- Internationalization: [templates/src/i18n/]()
- Page Components: [templates/src/pages/]()

---

# Page: Mobile App

# Mobile App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/package.json](app/package.json)
- [app/src-cordova/config.xml](app/src-cordova/config.xml)
- [app/src-cordova/package-lock.json](app/src-cordova/package-lock.json)
- [app/src-cordova/package.json](app/src-cordova/package.json)
- [app/src-cordova/plugins/android.json](app/src-cordova/plugins/android.json)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/package.json](app/src-cordova/plugins/cordova-plugin-idatascanner/package.json)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/plugin.xml](app/src-cordova/plugins/cordova-plugin-idatascanner/plugin.xml)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/src/android/iDataScanner.java](app/src-cordova/plugins/cordova-plugin-idatascanner/src/android/iDataScanner.java)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/www/iDataScanner.js](app/src-cordova/plugins/cordova-plugin-idatascanner/www/iDataScanner.js)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src-cordova/res/screen/android/screen-xxhdpi-portrait.png](app/src-cordova/res/screen/android/screen-xxhdpi-portrait.png)
- [app/src-cordova/res/screen/android/screen-xxxhdpi-landscape.png](app/src-cordova/res/screen/android/screen-xxxhdpi-landscape.png)
- [app/src-cordova/res/screen/android/screen-xxxhdpi-portrait.png](app/src-cordova/res/screen/android/screen-xxxhdpi-portrait.png)
- [app/src-cordova/res/screen/ios/Default@2x~universal~anyany.png](app/src-cordova/res/screen/ios/Default@2x~universal~anyany.png)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [app/src/pages/AsnAPP.vue](app/src/pages/AsnAPP.vue)
- [app/src/pages/DNAPP.vue](app/src/pages/DNAPP.vue)
- [app/src/pages/ScanAPP.vue](app/src/pages/ScanAPP.vue)
- [app/src/pages/UserLogin.vue](app/src/pages/UserLogin.vue)
- [app/src/pages/dn/PickingList.vue](app/src/pages/dn/PickingList.vue)
- [customer/apps.py](customer/apps.py)
- [customer/files.py](customer/files.py)
- [customer/views.py](customer/views.py)

</details>



The GreaterWMS mobile app is a cross-platform mobile application designed to enable warehouse operations on handheld devices. Built with Cordova and Quasar Framework, the app provides barcode scanning functionality to facilitate essential warehouse operations including receiving inventory (ASN), shipping orders (DN), inventory management, and cycle counting. For information about the web interface, see [Web Interface](#3.1).

## Architecture Overview

The mobile app is built using the following technology stack:

- **Cordova**: Provides the container for accessing native device functionality
- **Quasar Framework**: Vue.js-based UI framework for building responsive interfaces
- **Vue.js**: Frontend JavaScript framework for building the user interface
- **Barcode Scanner Plugins**: Integration with device cameras and specialized scanner hardware

### Mobile App Architecture Diagram

```mermaid
graph TD
    subgraph "GreaterWMS Mobile App"
        UI["Vue.js/Quasar UI Components"]
        ScanAPP["ScanAPP.vue - Main Scanner Interface"]
        DNAPP["DNAPP.vue - Delivery Note Module"]
        AsnAPP["AsnAPP.vue - ASN Module"]
        UserLogin["UserLogin.vue - Authentication"]
        Store["Vuex Store - State Management"]
    end
    
    subgraph "Device Hardware"
        Camera["Device Camera"]
        PDAScanner["Industrial PDA Scanner"]
        ZebraScanner["Zebra Scanner"]
        SEUICScan["SEUIC Scanner"]
        iDataScan["iData Scanner"]
    end
    
    subgraph "Cordova Plugins"
        BarcodePlugin["phonegap-plugin-barcodescanner"]
        DevicePlugin["cordova-plugin-device"]
        VibrationPlugin["cordova-plugin-vibration"]
        DialogPlugin["cordova-plugin-dialogs"]
        CustomScannerPlugins["Custom Scanner Plugins"]
    end
    
    subgraph "Backend Integration"
        RestAPI["REST API Endpoints"]
        Auth["Authentication Service"]
    end
    
    UI --> ScanAPP
    UI --> DNAPP
    UI --> AsnAPP
    UI --> UserLogin
    
    ScanAPP --> BarcodePlugin
    ScanAPP --> CustomScannerPlugins
    ScanAPP --> Store
    
    BarcodePlugin --> Camera
    CustomScannerPlugins --> PDAScanner
    CustomScannerPlugins --> ZebraScanner
    CustomScannerPlugins --> SEUICScan
    CustomScannerPlugins --> iDataScan
    
    ScanAPP --> RestAPI
    DNAPP --> RestAPI
    AsnAPP --> RestAPI
    UserLogin --> Auth
    Auth --> RestAPI
```

Sources: [app/src/pages/ScanAPP.vue:1-611](), [app/src/pages/DNAPP.vue:1-311](), [app/src/pages/AsnAPP.vue:1-322](), [app/src/pages/UserLogin.vue:1-308](), [app/src-cordova/package.json:1-47]()

## Key Components

### Scanner Interface

The central component of the mobile app is the scanner interface, which provides the ability to scan barcodes using either the device camera or specialized hardware scanners. The scanner interface is implemented primarily in `ScanAPP.vue`.

```mermaid
sequenceDiagram
    participant User
    participant ScanApp as "ScanAPP.vue"
    participant Scanner as "Scanner Hardware"
    participant API as "Backend API"
    participant Store as "Vuex Store"
    
    User->>ScanApp: Initiate scan
    alt Using device camera
        ScanApp->>Scanner: Open device camera
        Scanner-->>ScanApp: Return barcode data
    else Using PDA scanner
        Scanner->>ScanApp: Push barcode data
    end
    ScanApp->>API: Send scan data
    API-->>ScanApp: Return item information
    ScanApp->>Store: Update state
    ScanApp->>User: Display result
```

Sources: [app/src/pages/ScanAPP.vue:52-284](), [app/src/pages/ScanAPP.vue:440-484]()

The scanner interface supports multiple scanner hardware types:

1. **Built-in camera scanner** - Uses the `phonegap-plugin-barcodescanner` for camera-based scanning
2. **Zebra scanner** - Zebra Technologies industrial scanners
3. **SEUIC scanner** - SEUIC industrial scanners
4. **iData scanner** - iData industrial scanners

The code detects the device type and initializes the appropriate scanner interface:

```javascript
if (window.device) {
    if (window.device.manufacturer === "Zebra Technologies") {
        scanner.initialize()
    } else if (window.device.manufacturer === "SEUIC") {
        seuicDevice()
    } else if (window.device.manufacturer === "iData") {
        iDataDevice()
    }
}
```

Sources: [app/src/pages/ScanAPP.vue:526-535](), [app/src-cordova/plugins/fetch.json:1-67]()

### Operational Modules

The mobile app includes several specialized modules for different warehouse operations:

#### ASN Module (Inbound Management)

The ASN (Advanced Shipping Notice) module handles receiving inventory into the warehouse. It allows users to scan incoming goods and verify them against purchase orders or expected shipments.

Key features:
- Scan ASN barcodes
- View ASN details
- Process receipts
- Handle discrepancies

Sources: [app/src/pages/AsnAPP.vue:1-322]()

#### DN Module (Outbound Management)

The DN (Delivery Note) module handles shipment processing. It allows users to scan items for picking, packing, and shipping.

Key features:
- Scan DN barcodes
- Process picking lists
- Confirm shipments
- Handle backordering

Sources: [app/src/pages/DNAPP.vue:1-311](), [app/src/pages/dn/PickingList.vue:1-390]()

#### Stock Management

The stock management module allows users to scan inventory items to check stock levels, perform bin transfers, and conduct cycle counts.

Key features:
- Scan inventory barcodes
- View stock details
- Conduct cycle counts
- Transfer stock between bins

## Authentication System

The mobile app includes a user authentication system that supports both staff login and admin login. Authentication is managed through the `UserLogin.vue` component.

### Authentication Flow

```mermaid
graph TD
    Login["UserLogin.vue"]
    
    subgraph "Authentication Methods"
        StaffLogin["Staff Login"]
        AdminLogin["Admin Login"]
    end
    
    subgraph "Authentication API"
        StaffAPI["Staff API"]
        AdminAPI["Login API"]
    end
    
    Login -->|"Tab selection"| StaffLogin
    Login -->|"Tab selection"| AdminLogin
    
    StaffLogin -->|"staff_name & check_code"| StaffAPI
    AdminLogin -->|"name & password"| AdminAPI
    
    StaffAPI -->|"Success"| StoreTokenS["Store Token & User Info"]
    AdminAPI -->|"Success"| StoreTokenA["Store Token & User Info"]
    
    StoreTokenS --> HomeRedirect["Redirect to Home"]
    StoreTokenA --> HomeRedirect
```

Sources: [app/src/pages/UserLogin.vue:64-302]()

The authentication system stores the user's login state, token, and user information in the Vuex store, which is then used for subsequent API requests.

## Barcode Scanning Implementation

The barcode scanning functionality is central to the mobile app. It supports scanning barcodes for various purposes such as identifying items, bins, ASNs, and DNs.

### Scan Process Flow

```mermaid
flowchart TD
    Start["Start Scan"] --> DeviceCheck{"Check Device Type"}
    
    DeviceCheck -->|"Camera"| Camera["Use Camera Scanner"]
    DeviceCheck -->|"Zebra"| Zebra["Use Zebra Scanner"]
    DeviceCheck -->|"SEUIC"| SEUIC["Use SEUIC Scanner"]
    DeviceCheck -->|"iData"| iData["Use iData Scanner"]
    
    Camera --> ScanComplete["Scan Complete"]
    Zebra --> ScanComplete
    SEUIC --> ScanComplete
    iData --> ScanComplete
    
    ScanComplete --> ProcessCode["Process Barcode"]
    ProcessCode --> DetermineType{"Determine Code Type"}
    
    DetermineType -->|"ASN"| ASN["Process as ASN"]
    DetermineType -->|"DN"| DN["Process as DN"]
    DetermineType -->|"Goods"| Goods["Process as Goods"]
    DetermineType -->|"Bin"| Bin["Process as Bin"]
    
    ASN --> UpdateUI["Update UI"]
    DN --> UpdateUI
    Goods --> UpdateUI
    Bin --> UpdateUI
```

Sources: [app/src/pages/ScanAPP.vue:182-216](), [app/src/pages/ScanAPP.vue:440-484]()

The scanning process involves:

1. Determining the device type
2. Initializing the appropriate scanner
3. Processing the scanned barcode
4. Determining the type of the scanned code (ASN, DN, Goods, Bin)
5. Updating the UI with the retrieved information

## Mobile App Build and Deployment

The app is built using Cordova and can be deployed to both Android and iOS platforms.

### Building the App

To build the app for development:

```shell
npm install cordova -g
cd app
yarn install
quasar d -m cordova -T [android, ios]
```

To build for production:

```shell
cd app
quasar build -m [android, ios]
```

Sources: [README.md:147-157]()

### Installation

The app is available for direct installation:

- **iOS**: Available from the Apple App Store
- **Android**: Available as an APKS file that can be installed using a Split APKs Installer

Sources: [README.md:163-166](), [README.md:169-180]()

## Internationalization

The mobile app supports multiple languages through the Vue I18n plugin. Language options include:

- English (en-US)
- Chinese Simplified (zh-hans)
- Chinese Traditional (zh-hant)
- French (fr)
- Portuguese (pt)
- Spanish (sp)
- German (de)
- Russian (ru)
- Arabic (ar)
- Italian (it)
- Japanese (ja)

The language selection is managed through the main layout and stored in the Vuex store for persistence.

Sources: [app/src/layouts/MainLayout.vue:277-289]()

## Configuration

The app requires configuration of the backend server URL to connect to the GreaterWMS API. This is managed through the settings page and stored in the Vuex store.

```mermaid
graph TD
    subgraph "Configuration Flow"
        Settings["Settings Screen"]
        ServerSetting["Server URL Setting"]
        Store["Vuex Store"]
        API["API Requests"]
    end
    
    Settings --> ServerSetting
    ServerSetting --> Store
    Store --> API
```

The server URL is used as the base for all API requests:

```javascript
axios.get(baseurl.value + '/scanner/list/' + e + '/',
  {
    headers: {
      "Content-Type": 'application/json, charset="utf-8"',
      "token" : openid.value,
      "language" : lang.value,
      "operator" : operator.value
    }
  })
```

Sources: [app/src/pages/ScanAPP.vue:444-451](), [README.md:134-135]()

## Integration with Backend API

The mobile app interacts with the backend through RESTful API endpoints. The key API calls include:

- Scanner API (`/scanner/list/`) - Processes scanned barcodes
- ASN API (`/asn/`) - Manages inbound shipments
- DN API (`/dn/`) - Manages outbound shipments
- Stock API (`/stock/`) - Manages inventory
- Goods API (`/goods/`) - Retrieves product information
- User authentication API (`/login/`) - Handles user login

All API calls include authentication headers with the user's token, language preference, and operator ID.

Sources: [app/src/pages/ScanAPP.vue:444-483](), [app/src/pages/DNAPP.vue:158-181](), [app/src/pages/UserLogin.vue:196-226](), [app/src/pages/UserLogin.vue:248-271]()

## Summary

The GreaterWMS mobile app is a comprehensive tool for warehouse operations, providing barcode scanning capabilities for various warehouse processes. Built with Cordova and Vue.js, it supports multiple device types and scanner hardware, making it versatile for different warehouse environments. The app integrates seamlessly with the GreaterWMS backend, providing a complete solution for mobile warehouse management.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/dist/spa/index.html](templates/dist/spa/index.html)
- [templates/src/boot/axios_request.js](templates/src/boot/axios_request.js)
- [templates/src/i18n/ar/index.js](templates/src/i18n/ar/index.js)
- [templates/src/i18n/de/index.js](templates/src/i18n/de/index.js)
- [templates/src/i18n/en-US/index.js](templates/src/i18n/en-US/index.js)
- [templates/src/i18n/fr/index.js](templates/src/i18n/fr/index.js)
- [templates/src/i18n/it/index.js](templates/src/i18n/it/index.js)
- [templates/src/i18n/ja/index.js](templates/src/i18n/ja/index.js)
- [templates/src/i18n/pt/index.js](templates/src/i18n/pt/index.js)
- [templates/src/i18n/ru/index.js](templates/src/i18n/ru/index.js)
- [templates/src/i18n/sp/index.js](templates/src/i18n/sp/index.js)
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

</details>



This document provides a comprehensive overview of the internationalization (i18n) implementation in GreaterWMS. It covers the supported languages, the translation mechanism in both frontend and backend, and how language preferences are managed throughout the system.

## Overview

GreaterWMS implements a robust internationalization system that enables the application to display content in multiple languages. The system uses Vue I18n for frontend translations and includes language-specific file templates for backend operations like document rendering and exporting.

```mermaid
graph TD
    subgraph "Frontend i18n"
        VueI18n["Vue I18n Plugin"]
        LangStorage["Language Storage<br>(LocalStorage)"]
        LangSelector["Language Selector"]
        
        VueI18n --> TranslationFiles["Translation Files"]
        LangSelector --> LangStorage
        LangStorage --> VueI18n
    end
    
    subgraph "Backend i18n"
        APIHeaders["API Language Headers"]
        FileRenderers["File Renderers<br>(FileRenderCN, FileRenderEN)"]
        TemplateFiles["Template Files<br>(Per Language)"]
        
        APIHeaders --> BackendLogic["Backend Processing"]
        BackendLogic --> FileRenderers
        FileRenderers --> TemplateFiles
    end
    
    LangStorage --> APIHeaders
```

Sources: [templates/src/layouts/MainLayout.vue:155-183](), [templates/src/boot/axios_request.js:33-40]()

## Supported Languages

GreaterWMS currently supports 11 languages:

| Language Code | Language Name |
|---------------|---------------|
| en-US         | English       |
| zh-hans       | Chinese Simplified |
| zh-hant       | Chinese Traditional |
| ja            | Japanese      |
| fr            | French        |
| pt            | Portuguese    |
| sp            | Spanish       |
| de            | German        |
| ru            | Russian       |
| ar            | Arabic        |
| it            | Italian       |

These languages are defined in the `langOptions` array in the MainLayout component.

Sources: [templates/src/layouts/MainLayout.vue:747-759]()

## Frontend Internationalization

### Vue I18n Implementation

The frontend of GreaterWMS uses Vue I18n, a plugin for Vue.js that provides internationalization features. The plugin is initialized in the boot process and made available throughout the application.

```mermaid
flowchart TD
    subgraph "Vue I18n Setup"
        boot["Boot Process<br>i18n.js"]
        langFile["Language Files<br>/src/i18n/"]
        vueI18n["Vue I18n Instance"]
        app["Vue Application"]
        
        boot --> vueI18n
        langFile --> vueI18n
        vueI18n --> app
    end
    
    subgraph "Usage in Components"
        comp1["Component"]
        comp2["Component"]
        comp3["Component"]
        
        app --> comp1
        app --> comp2
        app --> comp3
        
        comp1 -- "$t('key')" --> tr1["Translated Text"]
        comp2 -- "$t('key')" --> tr2["Translated Text"]
        comp3 -- "$t('key')" --> tr3["Translated Text"]
    end
```

Sources: [templates/src/boot/axios_request.js:4](), [templates/src/layouts/MainLayout.vue:13-21]()

### Translation Files Structure

Each supported language has its own translation file in the `templates/src/i18n/` directory. These files export a default object with nested translation keys. The structure is hierarchical, organized by functional areas of the application.

Here's an example of how the translation keys are structured:

```mermaid
graph TD
    Root["Translation Root Object"] --> index["index section<br>(Main UI elements)"]
    Root --> menuItem["menuItem section<br>(Menu items)"]
    Root --> goods["goods section<br>(Products management)"]
    Root --> stock["stock section<br>(Inventory management)"]
    Root --> notice["notice section<br>(Notifications)"]
    
    index --> index_keys["title, login, register, etc."]
    menuItem --> menu_keys["dashboard, inbound, outbound, etc."]
    goods --> goods_keys["goods_list, unit, class, etc."]
    goods --> view_goodslist["view_goodslist section"]
    view_goodslist --> goodslist_keys["goods_code, goods_desc, etc."]
```

Sources: [templates/src/i18n/zh-hans/index.js:4-656](), [templates/src/i18n/ja/index.js:4-654](), [templates/src/i18n/zh-hant/index.js:4-656]()

### Language Switching Mechanism

The language switching mechanism is implemented in the MainLayout component. It allows users to change the application language through a dropdown menu in the header.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Language Dropdown UI"
    participant MainLayout as "MainLayout Component"
    participant LocalStorage as "Browser LocalStorage"
    participant i18n as "Vue I18n Instance"
    participant API as "API Requests"
    
    User->>UI: Click language selector
    UI->>UI: Show language options
    User->>UI: Select new language
    UI->>MainLayout: Trigger langChange()
    MainLayout->>LocalStorage: Store selected language
    MainLayout->>i18n: Update locale
    MainLayout->>API: Future API requests include language header
    MainLayout->>UI: Reload page to apply changes
```

When a user changes the language:

1. The selected language code is stored in LocalStorage
2. The Vue I18n locale is updated
3. The page is reloaded to apply the changes
4. Future API requests include the language preference in the headers

Sources: [templates/src/layouts/MainLayout.vue:155-183](), [templates/src/layouts/MainLayout.vue:1049-1070](), [templates/src/layouts/MainLayout.vue:1104-1117]()

## Backend Internationalization

### API Language Support

The backend receives the user's language preference through HTTP headers. The `axios_request.js` file includes the language code in API requests:

```javascript
config.headers.language = lang
```

This allows the backend to respond with appropriately translated content.

Sources: [templates/src/boot/axios_request.js:56](), [templates/src/boot/axios_request.js:203](), [templates/src/boot/axios_request.js:333]()

### File Templates for Different Languages

The backend includes language-specific templates for documents like reports, exports, and other generated files. These templates are used by the FileRender components to generate documents in the user's preferred language.

```mermaid
graph TD
    subgraph "Backend File Rendering"
        API["API Request with Language Header"]
        Backend["Django Backend"]
        FileRender["File Renderers"]
        FRCN["FileRenderCN"]
        FREN["FileRenderEN"]
        
        API --> Backend
        Backend --> FileRender
        FileRender --> FRCN
        FileRender --> FREN
        
        FRCN --> CN_Templates["Chinese Templates<br>(goodslist_cn.xlsx, etc.)"]
        FREN --> EN_Templates["English Templates<br>(goodslist_en.xlsx, etc.)"]
    end
    
    subgraph "Template Files"
        CN_Templates --> GoodsCN["goodslist_cn.xlsx"]
        CN_Templates --> SupplierCN["supplier_cn.xlsx"]
        CN_Templates --> CustomerCN["customer_cn.xlsx"]
        
        EN_Templates --> GoodsEN["goodslist_en.xlsx"]
        EN_Templates --> SupplierEN["supplier_en.xlsx"]
        EN_Templates --> CustomerEN["customer_en.xlsx"]
    end
```

Sources: System architecture diagram provided in the context

## Using Internationalization in the Application

### Example Usage in Components

Throughout the application, translated text is accessed using the Vue I18n `$t` function. Here are examples from different components:

```vue
<!-- In MainLayout.vue -->
<q-toolbar-title>{{ $t("index.title") }}</q-toolbar-title>

<!-- In asn.vue -->
<q-tooltip>{{ $t('printthisasn') }}</q-tooltip>

<!-- In goodslist.vue -->
<q-input :label="$t('goods.view_goodslist.goods_code')" />
```

This pattern is consistent across the application, ensuring all user-facing text can be translated.

Sources: [templates/src/layouts/MainLayout.vue:20](), [templates/src/pages/inbound/asn.vue:64](), [templates/src/pages/goods/goodslist.vue:45]()

### Internationalization in API Responses

API error messages are also internationalized. The `axios_request.js` file includes handlers for various HTTP status codes that display localized error messages:

```javascript
defaultNotify.message = i18n.t('notice.400')
```

This ensures that even system messages and errors are displayed in the user's preferred language.

Sources: [templates/src/boot/axios_request.js:129](), [templates/src/boot/axios_request.js:133]()

## Language Selection Process

The language selection is part of the user interface in the main layout of the application:

```mermaid
graph TD
    subgraph "Language Selection UI Flow"
        Header["Application Header"]
        LangBtn["Language Button<br>(Translate Icon)"]
        LangMenu["Language Selection Menu"]
        MenuItem["Language Menu Item"]
        
        Header --> LangBtn
        LangBtn -- "Click" --> LangMenu
        LangMenu --> MenuItem1["English"]
        LangMenu --> MenuItem2["中文简体"]
        LangMenu --> MenuItem3["中文繁體"]
        LangMenu --> MenuItem4["日本語"]
        LangMenu --> MenuItem5["Other Languages..."]
        
        MenuItem1 -- "Click" --> langChange["langChange() Method"]
        MenuItem2 -- "Click" --> langChange
        MenuItem3 -- "Click" --> langChange
        MenuItem4 -- "Click" --> langChange
        MenuItem5 -- "Click" --> langChange
        
        langChange --> StoreLang["Store Language in LocalStorage"]
        StoreLang --> SetLocale["Set i18n Locale"]
        SetLocale --> ReloadPage["Reload Page"]
    end
```

Sources: [templates/src/layouts/MainLayout.vue:155-183](), [templates/src/layouts/MainLayout.vue:1049-1070]()

## Default Language Handling

When a user first visits the application, if no language preference is found in LocalStorage, the system defaults to English (en-US):

```javascript
var lang = LocalStorage.getItem('lang')
if (LocalStorage.has('lang')) {
  lang = lang || 'en-US'
} else {
  LocalStorage.set('lang', 'en-US')
  lang = 'en-US'
}
```

This ensures a consistent experience for new users while allowing returning users to maintain their language preference.

Sources: [templates/src/boot/axios_request.js:34-40]()

## Summary

The internationalization system in GreaterWMS provides a comprehensive solution for supporting multiple languages throughout the application. By leveraging Vue I18n on the frontend and language-aware API communications with the backend, the system delivers a seamless multilingual experience for users worldwide.

The modular structure of translation files makes it easy to add or update translations, while the centralized language selection mechanism ensures language preferences are consistently applied across the entire application.

---

# Page: Core Functional Modules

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

# Page: Inbound Management (ASN)

# Inbound Management (ASN)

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
- [templates/src/pages/dashboard/inbound.vue](templates/src/pages/dashboard/inbound.vue)
- [templates/src/pages/dashboard/outbound.vue](templates/src/pages/dashboard/outbound.vue)
- [templates/src/pages/stock/cyclecount.vue](templates/src/pages/stock/cyclecount.vue)
- [templates/src/pages/stock/cyclecountrecorder.vue](templates/src/pages/stock/cyclecountrecorder.vue)
- [templates/src/pages/uploadcenter/addupload.vue](templates/src/pages/uploadcenter/addupload.vue)
- [templates/src/pages/uploadcenter/initializeupload.vue](templates/src/pages/uploadcenter/initializeupload.vue)
- [templates/src/pages/uploadcenter/upload.vue](templates/src/pages/uploadcenter/upload.vue)
- [utils/datasolve.py](utils/datasolve.py)

</details>



This document describes the Inbound Management (ASN) module in GreaterWMS, which handles the receiving process for goods entering the warehouse. ASN (Advanced Shipping Notice) represents notifications from suppliers about upcoming deliveries, enabling warehouse staff to efficiently plan, receive, sort, and store incoming inventory.

For information about outbound operations, see [Outbound Management (DN)](#4.2).

## 1. ASN System Overview

The ASN module manages the complete lifecycle of incoming shipments from initial notification through final storage location assignment. It tracks inventory quantities through various states, calculates transportation costs, and integrates with other warehouse management functions.

```mermaid
graph TD
    subgraph "ASN Module Components"
        AsnList["AsnListModel"] --> AsnDetail["AsnDetailModel"]
        AsnList --> Scanner["Scanner System"]
    end
    
    subgraph "Integrated Systems"
        Stock["StockListModel/StockBinModel"]
        Supplier["Supplier Model"]
        Goods["Goods Model"] 
        Warehouse["Warehouse Model"]
        Bin["BinSet Model"]
        QtyRecord["QTYRecorder"]
    end
    
    AsnList -- "references" --> Supplier
    AsnDetail -- "references" --> Goods
    AsnDetail -- "updates" --> Stock
    Stock -- "stored in" --> Bin
    AsnList -- "calculates transportation to" --> Warehouse
    Stock -- "records changes" --> QtyRecord
```

Sources: [asn/views.py:1-12](), [asn/models.py](), [stock/models.py]()

## 2. ASN Workflow

The ASN process follows a specific sequence of statuses that represent the inbound goods flow through the warehouse.

```mermaid
stateDiagram-v2
    [*] --> Status1: Create ASN
    Status1 --> Status2: Pre-Load
    Status2 --> Status3: Pre-Sort
    Status3 --> Status5: Sorting Finished
    Status1 --> Deleted: Delete (if status=1)
    
    state Status1 {
        [*] --> "Empty ASN"
        "Empty ASN" --> "With Details": Add ASN Details
    }
    
    state Status5 {
        [*] --> "Completed ASN"
        "Completed ASN" --> "With Shortage": Goods Shortage Recorded
        "Completed ASN" --> "With Excess": Goods Excess Recorded
    }
    
    note right of Status1: Status 1: Created
    note right of Status2: Status 2: Pre-Loaded
    note right of Status3: Status 3: Pre-Sorted
    note right of Status5: Status 5: Finished
```

Sources: [asn/views.py:493-610](), [asn/views.py:612-798]()

### 2.1 ASN Status Codes

| Status Code | Description | Allowed Operations |
|-------------|-------------|-------------------|
| 1 | Created | Delete, Add Details, Pre-Load |
| 2 | Pre-Loaded | Pre-Sort |
| 3 | Pre-Sorted | Sort |
| 5 | Finished | None (terminal state) |

Sources: [asn/views.py:530-552](), [asn/views.py:592-610](), [asn/views.py:648-678]()

## 3. Key Data Models

### 3.1 AsnListModel

The main ASN record containing shipment header information:

| Field | Description |
|-------|-------------|
| asn_code | Unique identifier for the ASN |
| asn_status | Current status code (1-5) |
| supplier | Reference to supplier record |
| bar_code | Scan code for mobile operations |
| total_weight | Calculated total weight of shipment |
| total_volume | Calculated total volume of shipment |
| total_cost | Calculated total cost of goods |
| transportation_fee | Calculated shipping cost |

Sources: [asn/serializers.py:5-17](), [asn/views.py:92-115]()

### 3.2 AsnDetailModel

Line items within an ASN representing individual products:

| Field | Description |
|-------|-------------|
| asn_code | Reference to parent ASN |
| supplier | Reference to supplier |
| goods_code | Product code |
| goods_desc | Product description |
| goods_qty | Expected quantity |
| goods_actual_qty | Actually received quantity |
| goods_shortage_qty | Quantity shortage (if any) |
| goods_more_qty | Quantity excess (if any) |
| goods_damage_qty | Damaged quantity (if any) |
| sorted_qty | Quantity that has been sorted |

Sources: [asn/serializers.py:45-62](), [asn/views.py:186-246]()

## 4. ASN Lifecycle

### 4.1 Creating an ASN

ASNs are created with initial status 1. The system automatically generates an ASN code using the pattern "ASN" + current date + sequential number (e.g., ASN2023010100001).

```mermaid
sequenceDiagram
    participant Client
    participant AsnListViewSet
    participant AsnListModel
    participant Scanner
    
    Client->>AsnListViewSet: POST /asn/ (supplier info)
    Note over AsnListViewSet: Generate ASN code<br/>(ASN + YYYYMMDD + seq)
    Note over AsnListViewSet: Generate bar code<br/>(MD5 hash of ASN code)
    AsnListViewSet->>AsnListModel: Create ASN record
    AsnListViewSet->>Scanner: Create scanner record
    AsnListViewSet-->>Client: Return ASN record
```

The creation method in `AsnListViewSet` handles unique code generation:

Sources: [asn/views.py:92-115]()

### 4.2 Adding ASN Details

After creating an ASN, goods details are added to specify which products are expected in the shipment.

```mermaid
sequenceDiagram
    participant Client
    participant AsnDetailViewSet
    participant StockList
    participant AsnDetailModel
    participant AsnListModel
    
    Client->>AsnDetailViewSet: POST /asn/detail/ (goods data)
    AsnDetailViewSet->>AsnDetailViewSet: Validate ASN exists
    AsnDetailViewSet->>AsnDetailViewSet: Validate supplier exists
    AsnDetailViewSet->>StockList: Update asn_stock quantities
    AsnDetailViewSet->>AsnDetailViewSet: Calculate goods weight/volume/cost
    AsnDetailViewSet->>AsnDetailViewSet: Calculate transportation fees
    AsnDetailViewSet->>AsnDetailModel: Create detail records
    AsnDetailViewSet->>AsnListModel: Update totals on ASN
    AsnDetailViewSet-->>Client: Return success response
```

When ASN details are added, the system:
1. Validates that the ASN and supplier exist
2. Updates stock quantities in the `asn_stock` field
3. Calculates weight, volume, and cost based on goods data
4. Calculates transportation fees based on supplier and warehouse locations
5. Updates the ASN header with totals

Sources: [asn/views.py:186-298]()

### 4.3 Pre-Loading an ASN

Pre-loading transitions an ASN from status 1 to status 2, signifying that the warehouse is preparing to receive the goods.

```mermaid
flowchart TD
    A[Start Pre-Load] --> B{ASN Status = 1?}
    B -->|No| C[Error: Invalid Status]
    B -->|Yes| D{ASN Details Exist?}
    D -->|No| E[Error: No Details]
    D -->|Yes| F[Change ASN Status to 2]
    F --> G[Update Stock: asn_stock to pre_load_stock]
    G --> H[Update ASN Detail Status to 2]
    H --> I[End Pre-Load]
```

The pre-loading process adjusts inventory quantities by moving them from `asn_stock` to `pre_load_stock`.

Sources: [asn/views.py:492-552]()

### 4.4 Pre-Sorting an ASN

Pre-sorting transitions an ASN from status 2 to status 3, indicating that goods are ready for sorting.

```mermaid
flowchart TD
    A[Start Pre-Sort] --> B{ASN Status = 2?}
    B -->|No| C[Error: Invalid Status]
    B -->|Yes| D[Change ASN Status to 3]
    D --> E[Update Stock: pre_load_stock to pre_sort_stock]
    E --> F[Update ASN Detail Status to 3]
    F --> G[End Pre-Sort]
```

The pre-sorting process moves quantities from `pre_load_stock` to `pre_sort_stock`.

Sources: [asn/views.py:554-610]()

### 4.5 Sorting and Completing an ASN

Sorting is the process of recording actual received quantities and handling any discrepancies. This transitions the ASN to status 5 (finished).

```mermaid
flowchart TD
    A[Start Sorting] --> B{ASN Status = 3?}
    B -->|No| C[Error: Invalid Status]
    B -->|Yes| D[Record Actual Quantities]
    D --> E{Check for Discrepancies}
    E -->|Shortage| F[Record Shortage]
    E -->|Excess| G[Record Excess]
    E -->|Match| H[No Discrepancy]
    F --> I[Update Stock with Actual Quantities]
    G --> I
    H --> I
    I --> J[Update ASN Status to 5]
    J --> K[End Sorting]
```

During sorting:
1. Actual received quantities are recorded
2. Shortages and excesses are calculated
3. Stock levels are adjusted to reflect actual quantities
4. The ASN status is updated to 5 (finished)

Sources: [asn/views.py:612-798]()

## 5. Stock Impact

The ASN process affects inventory quantities across different states:

```mermaid
flowchart LR
    subgraph "ASN Create & Add Detail"
        A[New ASN] --> B[Add ASN Details]
        B --> C[Update asn_stock]
    end
    
    subgraph "Pre-Load Process"
        D[Pre-Load ASN] --> E[Decrease asn_stock]
        E --> F[Increase pre_load_stock]
    end
    
    subgraph "Pre-Sort Process"
        G[Pre-Sort ASN] --> H[Decrease pre_load_stock]
        H --> I[Increase pre_sort_stock]
    end
    
    subgraph "Sorting Process"
        J[Sort ASN] --> K[Decrease pre_sort_stock]
        K --> L[Record Actual Quantity]
        L --> M[Update Final Stock]
    end
    
    C --> D
    F --> G
    I --> J
```

Sources: [asn/views.py:198-225](), [asn/views.py:536-545](), [asn/views.py:597-603](), [asn/views.py:654-765]()

## 6. Transportation Fee Calculation

The system automatically calculates transportation fees based on:
- Total weight of the shipment
- Total volume of the shipment
- Pre-defined transportation rates between locations
- Minimum payment requirements

```mermaid
flowchart TD
    A[Calculate ASN Totals] --> B[Get Total Weight]
    A --> C[Get Total Volume]
    B --> D[Lookup Transportation Rates]
    C --> D
    D --> E[Calculate Weight-based Cost]
    D --> F[Calculate Volume-based Cost]
    D --> G[Get Minimum Payment]
    E --> H{Determine Maximum Cost}
    F --> H
    G --> H
    H --> I[Return Transportation Fee]
```

The calculation method uses the formula defined in `transportation_calculate()`:

Sources: [asn/views.py:240-273](), [utils/datasolve.py:109-115]()

## 7. API Endpoints

### 7.1 ASN List Management

| API Endpoint | HTTP Method | Description |
|--------------|-------------|-------------|
| `/asn/` | GET | List all ASNs |
| `/asn/` | POST | Create a new ASN |
| `/asn/{id}/` | GET | Get ASN details |
| `/asn/{id}/` | DELETE | Delete an ASN (if status is 1) |

Sources: [asn/views.py:34-138]()

### 7.2 ASN Detail Management

| API Endpoint | HTTP Method | Description |
|--------------|-------------|-------------|
| `/asn/detail/` | GET | List all ASN details |
| `/asn/detail/` | POST | Add details to an ASN |
| `/asn/detail/` | PUT | Update ASN details |

Sources: [asn/views.py:140-429]()

### 7.3 ASN Processing Endpoints

| API Endpoint | HTTP Method | Description |
|--------------|-------------|-------------|
| `/asn/{id}/print/` | GET | Get printable ASN information |
| `/asn/{id}/preload/` | POST | Pre-load an ASN |
| `/asn/{id}/presort/` | POST | Pre-sort an ASN |
| `/asn/{id}/sorted/` | POST | Process sorted ASN |

Sources: [asn/views.py:431-490](), [asn/views.py:492-552](), [asn/views.py:554-610](), [asn/views.py:612-798]()

## 8. Integration with Other Modules

The ASN system interacts with several other modules in the GreaterWMS platform:

### 8.1 Stock Management

The ASN process directly affects stock levels through various stages:
- Creates or updates stock records when goods are received
- Tracks goods through different inventory states
- Records quantity changes in cycle count

Sources: [asn/views.py:198-225](), [stock/views.py:1-50]()

### 8.2 Bin Management

After sorting, goods are assigned to specific storage bins:
- Updates bin capacity and occupancy
- Tracks goods by bin location
- Handles bin property management (Regular, Damage, Inspection, etc.)

Sources: [stock/views.py:85-258]()

### 8.3 Cycle Count

The ASN process triggers inventory adjustments that are recorded for auditing:
- Records quantity changes
- Provides traceability for inventory adjustments
- Supports inventory reconciliation

Sources: [cyclecount/views.py:24-47](), [cyclecount/models.py:3-19]()

### 8.4 Supplier Management

ASNs are linked to supplier records:
- Validates supplier existence when creating ASNs
- Uses supplier location for transportation fee calculations
- Groups ASNs by supplier for reporting

Sources: [asn/views.py:189-191](), [asn/views.py:242-245]()

## 9. Mobile App Support

The ASN module includes support for mobile device operations through the Scanner system:
- Creates scanner records for each ASN
- Generates barcodes for scanning
- Enables mobile-based receiving and sorting

```mermaid
sequenceDiagram
    participant Mobile as "Mobile App"
    participant Scanner as "Scanner System"
    participant ASN as "ASN Module"
    participant Stock as "Stock System"
    
    Mobile->>Scanner: Scan ASN barcode
    Scanner->>ASN: Lookup ASN by barcode
    ASN-->>Mobile: Return ASN data
    Mobile->>Mobile: Confirm received quantities
    Mobile->>ASN: Submit actual quantities
    ASN->>Stock: Update inventory
    ASN-->>Mobile: Confirm completion
```

Sources: [asn/views.py:113](), [asn/serializers.py:77-88]()

## 10. Error Handling

The ASN system implements robust error handling for common issues:

| Error Condition | Response |
|-----------------|----------|
| ASN not found | 404 Response with detail message |
| Invalid ASN status for operation | APIException with status detail |
| Supplier not found | APIException with "Supplier does not exist" |
| Unauthorized operation | APIException with "Cannot update data which not yours" |
| Validation errors | Serializer validation errors |

Sources: [asn/views.py:119-138](), [asn/views.py:297-299](), [asn/views.py:427-429](), [asn/views.py:550-552](), [asn/views.py:610]()

## 11. Conclusion

The Inbound Management (ASN) module provides a comprehensive solution for managing incoming shipments. It integrates with other systems to provide real-time inventory updates, efficient goods receiving processes, and accurate transportation cost calculations.

The workflow design ensures proper tracking of goods from the initial notification through final storage, with appropriate status transitions and inventory adjustments at each step.

For related operations, see:
- [Stock Management](#4.3) for information on inventory management
- [Warehouse Configuration](#4.4) for bin setup and configuration
- [Outbound Management (DN)](#4.2) for shipping processes

Sources: [asn/views.py](), [stock/views.py](), [cyclecount/views.py]()

---

# Page: Outbound Management (DN)

# Outbound Management (DN)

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
- [utils/datasolve.py](utils/datasolve.py)

</details>



## Purpose and Scope

The Outbound Management module, also referred to as Delivery Note (DN), handles all warehouse outbound logistics operations. This document describes the system architecture, data models, workflows, and key functionalities related to processing outbound orders from creation through delivery.

For information about incoming shipments and receiving processes, see [Inbound Management (ASN)](#4.1).

## Overview

Outbound Management in GreaterWMS enables businesses to efficiently process outgoing orders through a series of stages while maintaining accurate inventory records. The DN module supports the entire outbound workflow including creating delivery notes, picking products, confirming shipments, and tracking delivery status.

### DN Workflow

```mermaid
flowchart TD
    Create["Create DN"] --> Confirm["Confirm Order"]
    Confirm --> PickList["Generate Picking List"]
    PickList --> Picking["Picking Process"]
    Picking --> Shipping["Shipping"]
    Shipping --> Delivery["Delivery"]
    PickList -- "Insufficient Stock" --> BackOrder["Create Back Order"]
    BackOrder --> PickList
    Delivery --> StockUpdate["Update Stock Levels"]
```

Sources: [dn/views.py:36-140](), [dn/views.py:523-590](), [dn/views.py:812-849]()

## Data Models

The Outbound Management module uses the following core data models:

```mermaid
erDiagram
    DnListModel {
        string openid
        string dn_code
        int dn_status
        string customer
        string total_weight
        string total_volume
        string total_cost
        string transportation_fee
        string creater
        string bar_code
        boolean is_delete
    }
    DnDetailModel {
        string openid
        string dn_code
        int dn_status
        string customer
        string goods_code
        string goods_desc
        int goods_qty
        int pick_qty
        int picked_qty
        int intransit_qty
        int delivery_actual_qty
        int delivery_shortage_qty
        int delivery_more_qty
        int delivery_damage_qty
        float goods_weight
        float goods_volume
        float goods_cost
        string creater
        boolean back_order_label
        boolean is_delete
    }
    PickingListModel {
        string openid
        string dn_code
        string bin_name
        string goods_code
        int picking_status
        int pick_qty
        int picked_qty
        string creater
        string t_code
    }
    DnListModel ||--o{ DnDetailModel : "contains"
    DnListModel ||--o{ PickingListModel : "generates"
    DnDetailModel ||--o{ PickingListModel : "produces"
```

Sources: [dn/serializers.py:30-41](), [dn/serializers.py:70-94](), [dn/serializers.py:133-147]()

### DN Status Codes

DN status codes track the progress of an outbound order through the system:

| Status Code | Description | 
|-------------|-------------|
| 1 | Created (Initial state) |
| 2 | Confirmed |
| 3 | Picked |
| 4 | Shipped |
| 5 | Delivered |

Sources: [dn/views.py:127-128](), [dn/views.py:566-567](), [dn/views.py:812-813]()

## Key Components and Processes

### DN Creation

The DN creation process establishes a new delivery note with a unique identifier.

```mermaid
sequenceDiagram
    participant Client
    participant DNListViewSet as "DnListViewSet"
    participant Models as "DnListModel"
    participant Scanner as "Scanner"
    
    Client->>DNListViewSet: POST /dn/ (Create Request)
    DNListViewSet->>DNListViewSet: Generate DN Code (DN + date + sequence)
    DNListViewSet->>DNListViewSet: Generate Bar Code (MD5 hash)
    DNListViewSet->>Models: Create DN Record
    DNListViewSet->>Scanner: Create Scanner Record
    DNListViewSet-->>Client: Return DN Data
```

When a DN is created:
1. A unique DN code is generated using the pattern "DN" + date (YYYYMMDD) + sequential number
2. A barcode is generated using MD5 hash of the DN code
3. A DN record is created with status code 1 (Created)
4. A scanner record is created to enable barcode scanning for this DN

Sources: [dn/views.py:95-120]()

### Adding Items to DN

```mermaid
flowchart TD
    AddItem["Add Item to DN"] --> CheckDN["Check DN Exists"]
    CheckDN -- "Yes" --> CheckCustomer["Check Customer Exists"]
    CheckCustomer -- "Yes" --> ValidateItems["Validate Item Data"]
    ValidateItems --> ProcessItems["Process Items"]
    ProcessItems --> CalculateTotals["Calculate Weight/Volume/Cost"]
    CalculateTotals --> CalculateTransportation["Calculate Transportation Fee"]
    CalculateTransportation --> SaveItems["Save DN Detail Records"]
    SaveItems --> MergeDuplicates["Merge Duplicate Items"]
    MergeDuplicates --> UpdateDNList["Update DN List Record"]
    
    CheckDN -- "No" --> ReturnError1["Return Error: DN Not Found"]
    CheckCustomer -- "No" --> ReturnError2["Return Error: Customer Not Found"]
```

Adding items to a DN involves:
1. Validating the DN and customer exist
2. Processing item data (goods code, quantity, etc.)
3. Calculating weight, volume, and cost totals
4. Calculating transportation fees based on weight and volume
5. Saving detail records and updating the DN master record

Sources: [dn/views.py:188-306]()

### Order Confirmation

Confirming an order transitions it from status 1 (Created) to status 2 (Confirmed) and updates stock records accordingly.

```mermaid
sequenceDiagram
    participant Client
    participant DNNewOrderViewSet as "DnNewOrderViewSet"
    participant DNDetail as "DnDetailModel"
    participant StockList as "StockListModel"
    
    Client->>DNNewOrderViewSet: Create Request
    DNNewOrderViewSet->>DNNewOrderViewSet: Check DN Status
    alt Status is 1 (Created)
        DNNewOrderViewSet->>DNDetail: Retrieve DN Details
        loop For each item
            DNNewOrderViewSet->>StockList: Update Stock Quantities
            StockList-->>DNNewOrderViewSet: Update Completed
        end
        DNNewOrderViewSet->>DNDetail: Update to Status 2
        DNNewOrderViewSet->>DNNewOrderViewSet: Update DN Status to 2
        DNNewOrderViewSet-->>Client: Return Success
    else Status not 1
        DNNewOrderViewSet-->>Client: Return Error
    end
```

During confirmation:
1. The system checks if all items are available in stock
2. For each item, it updates the stock records:
   - Decreases `can_order_stock` (available inventory)
   - Increases `ordered_stock` (allocated inventory)
   - Decreases `dn_stock` (reserved for DN but not yet allocated)
3. Updates the status of all detail records to 2 (Confirmed)
4. Updates the main DN record status to 2 (Confirmed)

Sources: [dn/views.py:557-590]()

### Picking Process

The picking process manages the selection of goods from warehouse bins to fulfill orders.

```mermaid
flowchart TD
    GeneratePickingList["Generate Picking List"] --> PickingListCreation["Create Picking List Records"]
    PickingListCreation --> BinSelection["Selection of Optimal Bins"]
    BinSelection --> AllocationItems["Allocate Items to Bins"]
    AllocationItems --> ProcessPicking["Process Picking"]
    ProcessPicking -- "Complete" --> PickingComplete["Mark Picking Complete"]
    ProcessPicking -- "Partial" --> BackOrderCreation["Create Back Order"]
    BackOrderCreation --> GeneratePickingList
```

Key picking functionalities:
1. Generating picking lists based on confirmed orders
2. Optimizing bin selection based on FIFO principles
3. Tracking picked quantities per bin
4. Creating back orders for items with insufficient stock
5. Updating stock levels as items are picked

Sources: [dn/views.py:596-676](), [dn/views.py:682-782]()

### Shipping and Delivery

After picking, orders proceed through shipping and delivery stages:

```mermaid
sequenceDiagram
    participant Client
    participant ShippingAPI as "ShippingViewSet"
    participant DeliveryAPI as "DeliveryViewSet"
    participant DNModel as "DnListModel"
    participant DNDetail as "DnDetailModel"
    participant Stock as "StockListModel"
    
    Client->>ShippingAPI: Shipping Request
    ShippingAPI->>DNModel: Update Status to 4
    ShippingAPI->>DNDetail: Update Status to 4
    ShippingAPI-->>Client: Return Success
    
    Client->>DeliveryAPI: Delivery Request
    DeliveryAPI->>DeliveryAPI: Process Delivery Details
    DeliveryAPI->>DNModel: Update Status to 5
    DeliveryAPI->>DNDetail: Update Status to 5
    DeliveryAPI->>Stock: Update Final Stock Quantities
    DeliveryAPI-->>Client: Return Success
```

The delivery process allows for:
- Recording actual quantities delivered
- Documenting shortages, excess quantities, or damaged items
- Final adjustment of stock quantities
- Completing the outbound process

Sources: [dn/views.py:812-849](), [dn/views.py:872-966]()

## Back Order Handling

When there is insufficient stock to fulfill an order, the system supports back order creation.

```mermaid
flowchart TD
    CheckStock["Check Stock Availability"] -- "Insufficient" --> BackOrderCreation["Create Back Order"]
    BackOrderCreation --> MarkItems["Mark Items for Back Order"]
    MarkItems --> UpdateStockRecords["Update Stock Records"]
    UpdateStockRecords --> TrackBackOrders["Track Back Order Status"]
    TrackBackOrders --> ProcessOnceAvailable["Process When Stock Available"]
```

Back Order Functionality:
1. Automatically identifies items with insufficient stock during the picking process
2. Marks these items with a back_order_label
3. Creates records in stock management to track back-ordered quantities
4. Allows for processing these items when stock becomes available

Sources: [dn/views.py:438-457]()

## Integration with Stock Management

The DN module closely integrates with stock management, affecting various stock categories:

```mermaid
flowchart TD
    DNCreate["DN Creation"] --> DNStock["Increase dn_stock"]
    DNConfirm["DN Confirmation"] --> CanOrderStock["Decrease can_order_stock"]
    DNConfirm --> OrderedStock["Increase ordered_stock"] 
    DNConfirm --> DNStockReduce["Decrease dn_stock"]
    Picking["Picking Process"] --> OrderedStock2["Decrease ordered_stock"]
    Picking --> PickedStock["Increase picked_stock"]
    Delivery["Delivery Process"] --> PickedStock2["Decrease picked_stock"]
    Delivery --> FinalStock["Decrease goods_qty (Final Stock)"]
```

Stock transitions during DN processing:
1. When items are added to a DN: `dn_stock` increases to reserve items
2. On confirmation: `can_order_stock` decreases, `ordered_stock` increases, `dn_stock` decreases
3. During picking: `ordered_stock` decreases, `picked_stock` increases
4. On delivery: `picked_stock` decreases and final `goods_qty` is adjusted

Sources: [dn/views.py:223-231](), [dn/views.py:580-585](), [dn/views.py:658-664](), [dn/views.py:898-903]()

## API Endpoints

The DN module exposes several key API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/dn/` | GET | List all delivery notes |
| `/dn/` | POST | Create a new delivery note |
| `/dn/{id}/` | GET | Retrieve a specific delivery note |
| `/dn/{id}/` | DELETE | Delete a delivery note |
| `/dn/detail/` | GET | List all delivery note details |
| `/dn/detail/` | POST | Add items to a delivery note |
| `/dn/detail/` | PUT | Update delivery note items |
| `/dn/neworder/{id}/` | POST | Confirm a delivery note |
| `/dn/picking/list/` | GET | List picking records |
| `/dn/picking/create/` | POST | Generate picking list |
| `/dn/shipped/{id}/` | POST | Mark DN as shipped |
| `/dn/delivery/{id}/` | POST | Mark DN as delivered |

Sources: [dn/views.py:36-52](), [dn/views.py:142-159](), [dn/views.py:523-555](), [dn/views.py:596-622](), [dn/views.py:812-838](), [dn/views.py:872-897]()

## Advanced Features

### Reporting and Document Generation

The DN module includes functionality for generating printable delivery documents:

```mermaid
flowchart TD
    ViewPrintRequest["View/Print Request"] --> RetrieveDN["Retrieve DN Data"]
    RetrieveDN --> RetrieveDetails["Retrieve DN Details"]
    RetrieveDetails --> GetCustomerInfo["Get Customer Information"]
    GetCustomerInfo --> GetWarehouseInfo["Get Warehouse Information"]
    GetWarehouseInfo --> CompileDocument["Compile Document Data"]
    CompileDocument --> ReturnResponse["Return Formatted Response"]
```

The DN Print functionality aggregates:
1. Detailed line items from the delivery note
2. Customer information (name, address, contact)
3. Warehouse information (origin address, contact)
4. Calculated totals for weight, volume, and value

Sources: [dn/views.py:461-521]()

### Transportation Fee Calculation

The system calculates shipping costs based on weight, volume, and transportation provider rules:

```mermaid
flowchart TD
    GetWeightVolume["Calculate Weight & Volume"] --> GetTransportationRules["Get Transportation Rules"]
    GetTransportationRules --> ComputeWeightCost["Compute Weight-Based Cost"]
    ComputeWeightCost --> ComputeVolumeCost["Compute Volume-Based Cost"]
    ComputeVolumeCost --> DetermineMaximum["Take Maximum of Weight/Volume Cost"]
    DetermineMaximum --> CompareMinPayment["Compare with Minimum Payment"]
    CompareMinPayment --> SetFinalCost["Set Final Transportation Cost"]
```

Transportation fee calculation:
1. Determines total weight and volume for the shipment
2. Retrieves applicable transportation rates based on origin and destination cities
3. Calculates weight-based cost (weight × weight_fee)
4. Calculates volume-based cost (volume × volume_fee)
5. Takes the maximum of the two costs
6. Ensures the fee is at least the minimum payment amount

Sources: [dn/views.py:246-272](), [utils/datasolve.py:109-115]()

## Key Implementation Classes

The core functionality of the DN module is implemented through these key classes:

| Class | Purpose |
|-------|---------|
| `DnListModel` | Main model for DN header information |
| `DnDetailModel` | Model for DN line items |
| `PickingListModel` | Model for tracking picking operations |
| `DnListViewSet` | API controller for DN operations |
| `DnDetailViewSet` | API controller for DN detail operations |
| `DnNewOrderViewSet` | Controller for order confirmation |
| `DnPickingListViewSet` | Controller for picking operations |
| `DnShippedViewSet` | Controller for shipping operations |
| `DnDeliveryViewSet` | Controller for delivery operations |

Sources: [dn/views.py:36-141](), [dn/views.py:142-458](), [dn/views.py:523-590](), [dn/serializers.py:30-41](), [dn/serializers.py:70-94]()

---

# Page: Stock Management

# Stock Management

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
- [templates/src/boot/vueMain.js](templates/src/boot/vueMain.js)
- [templates/src/pages/stock/emptybin.vue](templates/src/pages/stock/emptybin.vue)
- [templates/src/pages/stock/handcount.vue](templates/src/pages/stock/handcount.vue)
- [templates/src/pages/stock/handcountrecorder.vue](templates/src/pages/stock/handcountrecorder.vue)
- [templates/src/pages/stock/occupiedbin.vue](templates/src/pages/stock/occupiedbin.vue)
- [templates/src/pages/stock/stock.vue](templates/src/pages/stock/stock.vue)
- [templates/src/pages/stock/stockbinlist.vue](templates/src/pages/stock/stockbinlist.vue)
- [templates/src/pages/stock/stocklist.vue](templates/src/pages/stock/stocklist.vue)
- [templates/src/pages/warehouse/property.vue](templates/src/pages/warehouse/property.vue)
- [utils/datasolve.py](utils/datasolve.py)

</details>



Stock Management in GreaterWMS is a comprehensive system for tracking, managing, and verifying inventory in the warehouse. This module handles real-time inventory quantities, bin location management, stock transfers, and inventory verification through cycle counting. It serves as the central inventory database that integrates with inbound operations ([ASN Management](#4.1)) and outbound operations ([DN Management](#4.2)).

## Data Models and Structure

The Stock Management system is built around two primary data models that track inventory at different levels:

1. **StockListModel** - Manages overall inventory quantities by product code
2. **StockBinModel** - Tracks inventory quantities in specific bin locations

### Stock Data Model Structure

```mermaid
classDiagram
    class StockListModel {
        +String openid
        +String goods_code
        +String goods_desc
        +Integer goods_qty
        +Integer can_order_stock
        +Integer ordered_stock
        +Integer inspect_stock
        +Integer hold_stock
        +Integer damage_stock
        +Integer asn_stock
        +Integer dn_stock
        +Integer pre_load_stock
        +Integer pre_sort_stock
        +Integer sorted_stock
        +Integer pick_stock
        +Integer picked_stock
        +Integer back_order_stock
        +DateTime create_time
        +DateTime update_time
    }
    
    class StockBinModel {
        +String openid
        +String bin_name
        +String goods_code
        +String goods_desc
        +Integer goods_qty
        +Integer pick_qty
        +Integer picked_qty
        +String bin_size
        +String bin_property
        +String t_code
        +DateTime create_time
        +DateTime update_time
    }

    StockListModel "1" -- "0..*" StockBinModel : "distributes across"
```

Sources: [stock/views.py:18-44](), [stock/views.py:51-77]()

## Inventory Classification System

The Stock Management system uses a sophisticated classification approach that allows for precise inventory control:

### Stock Status Types

Each product in the system has multiple stock status counters that track inventory in different states:

| Status Counter | Description |
|----------------|-------------|
| goods_qty | Total quantity in the system |
| can_order_stock | Available for new orders |
| ordered_stock | Allocated to existing orders |
| inspect_stock | Under quality inspection |
| hold_stock | On hold (not available) |
| damage_stock | Damaged goods |
| asn_stock | Expected in inbound shipments |
| dn_stock | Reserved for outbound shipments |
| pre_load_stock | In pre-loading stage of ASN |
| pre_sort_stock | In pre-sorting stage of ASN |
| sorted_stock | Sorted during ASN process |
| pick_stock | Allocated for picking |
| picked_stock | Already picked |
| back_order_stock | Backordered items |

### Bin Property Types

Bins in the warehouse are classified into types that affect how inventory is categorized:

| Bin Property | Purpose | Affects Stock Status |
|--------------|---------|----------------------|
| Normal | Standard storage | can_order_stock |
| Damage | For damaged items | damage_stock |
| Inspection | For items needing inspection | inspect_stock |
| Holding | For items on hold | hold_stock |

Sources: [templates/src/pages/stock/stocklist.vue:107-127](), [templates/src/pages/warehouse/property.vue:134-144]()

### Stock Classification Flow

```mermaid
flowchart TD
    B1["Bin Property"] -->|determines| SS["Stock Status"]
    
    subgraph "Bin Properties"
        NB["Normal Bin"]
        DB["Damage Bin"] 
        IB["Inspection Bin"]
        HB["Holding Bin"]
    end
    
    subgraph "Stock Statuses"
        COS["can_order_stock"]
        DS["damage_stock"]
        IS["inspect_stock"]
        HS["hold_stock"]
    end
    
    NB -->|contains| COS
    DB -->|contains| DS
    IB -->|contains| IS
    HB -->|contains| HS
    
    subgraph "Processing Statuses"
        OS["ordered_stock"]
        AS["asn_stock"]
        DNS["dn_stock"]
        PS["pick_stock"]
        PSS["picked_stock"]
    end
    
    COS -->|when ordered| OS
    COS -->|expected in ASN| AS
    COS -->|allocated to DN| DNS
    OS -->|picking allocation| PS
    PS -->|picked| PSS
```

Sources: [stock/views.py:106-154](), [dn/views.py:580-585]()

## Stock Operations

### Bin Transfer Process

One of the core operations in Stock Management is transferring stock between bins. This operation is critical as it not only moves physical inventory but also updates stock statuses based on bin properties.

```mermaid
sequenceDiagram
    participant User
    participant StockBinView as "StockBinViewSet"
    participant SourceBin as "Source Bin"
    participant DestBin as "Destination Bin"
    participant StockList as "StockListModel"
    
    User->>StockBinView: Request transfer (bin_name, move_to_bin, goods_code, move_qty)
    StockBinView->>SourceBin: Check available quantity
    SourceBin-->>StockBinView: Return available quantity
    
    alt Sufficient Quantity
        StockBinView->>SourceBin: Decrease goods_qty
        StockBinView->>DestBin: Create or update with move_qty
        StockBinView->>StockList: Update stock statuses based on bin properties
        
        alt Source: Normal, Dest: Damage
            StockBinView->>StockList: Decrease can_order_stock, Increase damage_stock
        else Source: Normal, Dest: Inspection
            StockBinView->>StockList: Decrease can_order_stock, Increase inspect_stock
        else Source: Normal, Dest: Holding
            StockBinView->>StockList: Decrease can_order_stock, Increase hold_stock
        else Source: Damage, Dest: Normal
            StockBinView->>StockList: Decrease damage_stock, Increase can_order_stock
        else Other combinations
            StockBinView->>StockList: Update appropriate counters
        end
        
        StockBinView-->>User: Success response
    else Insufficient Quantity
        StockBinView-->>User: Error: Move Qty must < Bin Goods Qty
    end
```

Sources: [stock/views.py:86-258]()

### Cycle Count System

The Stock Management module includes a cycle count feature for inventory verification. Cycle counting is the process of physically counting inventory and comparing it to system records to detect discrepancies.

The system supports two cycle count modes:
1. **Automated cycle count** - Scheduled inventory verification
2. **Manual cycle count** - Ad-hoc verification for specific products

```mermaid
flowchart TD
    subgraph "Cycle Count Process"
        direction LR
        CC["Initiate Cycle Count"] --> PC["Physical Count"]
        PC --> VC["Verify Count vs System"]
        VC --> RD["Record Difference"]
        RD --> RA["Review and Adjust"]
    end
    
    subgraph "Data Models"
        CC1["CyclecountModeDayModel"] 
        CC2["ManualCyclecountModeModel"]
        QR["QTYRecorder"]
    end
    
    CC1 --- CCD["Automated\nCycle Count"]
    CC2 --- MCC["Manual\nCycle Count"]
    QR --- QTY["Quantity Change\nHistory"]
    
    VC --> CC1
    VC --> CC2
    RA --> QR
```

The cycle count system records:
- The expected quantity in the system (`goods_qty`)
- The actual quantity counted (`physical_inventory`)
- The difference between the two (`difference`)

This information helps maintain inventory accuracy and identify potential issues in the warehouse processes.

Sources: [cyclecount/models.py:21-33](), [cyclecount/models.py:40-57](), [cyclecount/views.py:106-124]()

## Integration with Warehouse Processes

The Stock Management system is tightly integrated with other warehouse operations. Changes in inbound and outbound processes automatically trigger updates to the stock system.

### Integration with Inbound Process (ASN)

```mermaid
flowchart LR
    subgraph "ASN Flow"
        direction LR
        ASN1["ASN Creation"] --> ASN2["Pre-Delivery"]
        ASN2 --> ASN3["Pre-Load"]
        ASN3 --> ASN4["Pre-Sort"]
        ASN4 --> ASN5["Sorting"]
        ASN5 --> ASN6["ASN Finished"]
    end
    
    subgraph "Stock Status Updates"
        direction LR
        S1["asn_stock ↑"] --> S2["pre_load_stock ↑\nasn_stock ↓"]
        S2 --> S3["pre_sort_stock ↑\npre_load_stock ↓"]
        S3 --> S4["sorted_stock ↑\npre_sort_stock ↓"]
        S4 --> S5["can_order_stock ↑\nsorted_stock ↓"]
    end
    
    ASN1 --> S1
    ASN3 --> S2
    ASN4 --> S3
    ASN5 --> S4
    ASN6 --> S5
```

When an ASN is created and processed:
1. `ASN creation` - Increases `asn_stock`
2. `Pre-loading` - Moves stock from `asn_stock` to `pre_load_stock`
3. `Pre-sorting` - Moves stock from `pre_load_stock` to `pre_sort_stock`
4. `Sorting` - Moves stock from `pre_sort_stock` to `sorted_stock`
5. `ASN completion` - Moves stock from `sorted_stock` to `can_order_stock`

Sources: [asn/views.py:214-224](), [asn/views.py:537-603](), [asn/views.py:592-603]()

### Integration with Outbound Process (DN)

```mermaid
flowchart LR
    subgraph "DN Flow"
        direction LR
        DN1["DN Creation"] --> DN2["DN Confirmation"]
        DN2 --> DN3["Picking"]
        DN3 --> DN4["Shipping"]
        DN4 --> DN5["Delivery"]
    end
    
    subgraph "Stock Status Updates"
        direction LR
        DS1["dn_stock ↑"] --> DS2["ordered_stock ↑\ncan_order_stock ↓\ndn_stock ↓"]
        DS2 --> DS3["pick_stock ↑"]
        DS3 --> DS4["picked_stock ↑\npick_stock ↓"]
        DS4 --> DS5["ordered_stock ↓"]
    end
    
    DN1 --> DS1
    DN2 --> DS2
    DN3 --> DS3
    DN4 --> DS4
    DN5 --> DS5
```

When a DN is created and processed:
1. `DN creation` - Increases `dn_stock`
2. `DN confirmation` - Decreases `can_order_stock`, increases `ordered_stock`, decreases `dn_stock`
3. `Picking allocation` - Updates `pick_stock`
4. `Item picked` - Updates `picked_stock`, decreases `pick_stock`
5. `Delivery completion` - Decreases `ordered_stock`

Sources: [dn/views.py:224-231](), [dn/views.py:580-585]()

## User Interface Components

The Stock Management module includes several user interface components for managing and viewing stock:

1. **stocklist.vue** - Displays overall stock quantities by product
2. **stockbinlist.vue** - Displays inventory quantities by bin location
3. **emptybin.vue** - Shows unoccupied bins
4. **occupiedbin.vue** - Shows occupied bins
5. **cyclecount** - Handles inventory verification

The main stock management screen includes tabs for:
- Stock List
- Stock Bin List
- Empty Bins
- Occupied Bins
- Cycle Count
- Cycle Count Recorder
- Hand Count
- Hand Count Recorder

Sources: [templates/src/pages/stock/stock.vue:6-32]()

### Bin Management

Bins are classified as either empty or occupied, which helps with warehouse space management:

| Bin Status | Definition | Use Case |
|------------|------------|----------|
| Empty | No inventory in bin | Available for storage allocation |
| Occupied | Contains inventory | Currently in use |

The system automatically tracks bin status:
- When inventory is moved into an empty bin, its status changes to occupied
- When all inventory is removed from a bin, its status changes to empty

Sources: [stock/views.py:165-167](), [stock/views.py:237-246]()

## Technical Architecture

The Stock Management module is composed of:

```mermaid
graph TB
    subgraph "Data Models"
        SLM["StockListModel"]
        SBM["StockBinModel"]
        CCM["CyclecountModeDayModel"]
        MCCM["ManualCyclecountModeModel"]
        QR["QTYRecorder"]
    end
    
    subgraph "API Endpoints"
        SLV["StockListViewSet"]
        SBV["StockBinViewSet"]
        CCV["CyclecountModeDayViewSet"]
        CCAV["CyclecountModeAllViewSet"]
        MCCV["ManualCyclecountViewSet"]
    end
    
    subgraph "Frontend Components"
        SL["stocklist.vue"]
        SBL["stockbinlist.vue"]
        EB["emptybin.vue"]
        OB["occupiedbin.vue"]
        CC["cyclecount.vue"]
        CCR["cyclecountrecorder.vue"]
    end
    
    SLV --> SLM
    SBV --> SBM
    CCV --> CCM
    MCCV --> MCCM
    
    SL --> SLV
    SBL --> SBV
    EB --> SBV
    OB --> SBV
    CC --> CCV
    CCR --> CCAV
```

The Stock Management module integrates with:
- **ASN Management** - Updates stock during inbound processes
- **DN Management** - Updates stock during outbound processes
- **Binset Management** - Provides bin information for stock storage
- **Goods Management** - Provides product information

Sources: [stock/views.py](), [cyclecount/views.py](), [templates/src/pages/stock/stock.vue]()

## Key API Endpoints

The Stock Management module provides these primary API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/stock/list/` | GET | Retrieve overall stock quantities by product |
| `/stock/bin/` | GET | Retrieve bin-level stock information |
| `/stock/bin/{id}/` | POST | Move stock between bins |
| `/cyclecount/` | GET | Retrieve cycle count tasks |
| `/cyclecount/` | POST | Create/submit cycle count results |
| `/cyclecount/cyclecountrecorder/` | GET | Retrieve completed cycle counts |

Sources: [stock/views.py:18-49](), [stock/views.py:51-258](), [cyclecount/urls.py:5-14]()

## Conclusion

The Stock Management module is a central component of the GreaterWMS system, providing comprehensive inventory control, bin management, and stock verification capabilities. It integrates with inbound and outbound processes to maintain accurate, real-time inventory information throughout the warehouse.

For information about inbound processes that affect stock, see [ASN Management](#4.1). For outbound processes, see [DN Management](#4.2). For bin configuration details, see [Warehouse Configuration](#4.4).

---

# Page: Warehouse Configuration

# Warehouse Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nginx.conf](nginx.conf)
- [supervisord.conf](supervisord.conf)
- [templates/src/pages/baseinfo/company.vue](templates/src/pages/baseinfo/company.vue)
- [templates/src/pages/baseinfo/customer.vue](templates/src/pages/baseinfo/customer.vue)
- [templates/src/pages/baseinfo/supplier.vue](templates/src/pages/baseinfo/supplier.vue)
- [templates/src/pages/goods/goodsbrand.vue](templates/src/pages/goods/goodsbrand.vue)
- [templates/src/pages/goods/goodsclass.vue](templates/src/pages/goods/goodsclass.vue)
- [templates/src/pages/goods/goodscolor.vue](templates/src/pages/goods/goodscolor.vue)
- [templates/src/pages/goods/goodsorigin.vue](templates/src/pages/goods/goodsorigin.vue)
- [templates/src/pages/goods/goodsshape.vue](templates/src/pages/goods/goodsshape.vue)
- [templates/src/pages/goods/goodsspecs.vue](templates/src/pages/goods/goodsspecs.vue)
- [templates/src/pages/goods/goodsunit.vue](templates/src/pages/goods/goodsunit.vue)
- [templates/src/pages/warehouse/binset.vue](templates/src/pages/warehouse/binset.vue)
- [templates/src/pages/warehouse/binsize.vue](templates/src/pages/warehouse/binsize.vue)
- [templates/src/pages/warehouse/warehouseset.vue](templates/src/pages/warehouse/warehouseset.vue)

</details>



## Purpose and Scope

This document describes the warehouse configuration system in GreaterWMS, which is responsible for defining the physical storage structure of a warehouse. It covers the setup and management of warehouses, storage bins, and bin size configurations that form the foundation of inventory management. For information about managing actual inventory within these structures, see [Stock Management](#4.3).

## Warehouse Configuration Overview

The warehouse configuration in GreaterWMS consists of three primary components:

1. **Warehouse Settings** - Define the main warehouse properties
2. **Bin Configuration** - Define storage locations within the warehouse
3. **Bin Size Management** - Standardize dimensions for storage locations

These components establish the physical structure that will contain inventory items and provide the framework for all warehouse operations.

```mermaid
graph TD
    subgraph "Warehouse Configuration Hierarchy"
        A["Warehouse Setup"] --> B["Bin Configuration"]
        B --> C["Stock Management"]
        A -.-> D["Bin Size Definition"]
        D -.-> B
    end
```

Sources: [templates/src/pages/warehouse/warehouseset.vue](), [templates/src/pages/warehouse/binset.vue](), [templates/src/pages/warehouse/binsize.vue]()

## Warehouse Setup

### Warehouse Properties

Each warehouse in GreaterWMS has the following properties:

| Property | Description |
|----------|-------------|
| warehouse_name | Unique name identifier for the warehouse |
| warehouse_city | City where warehouse is located |
| warehouse_address | Full address of the warehouse |
| warehouse_contact | Contact information for the warehouse |
| warehouse_manager | Person responsible for the warehouse |

Note: The system is designed to support only one warehouse configuration by default. This is enforced in the user interface through the `newFormCheck()` method.

Sources: [templates/src/pages/warehouse/warehouseset.vue:298-301](), [templates/src/pages/warehouse/warehouseset.vue:436-446]()

### Creating and Publishing a Warehouse

The warehouse setup process includes:

1. Creating a warehouse with basic properties
2. Publishing the warehouse to make it operational
3. Setting the square measure for warehouse capacity

```mermaid
sequenceDiagram
    participant User
    participant UI as "Warehouse UI"
    participant API as "Warehouse API"
    participant DB as "Database"
    
    User->>UI: Fill warehouse form
    UI->>API: Create warehouse (POST)
    API->>DB: Store warehouse data
    User->>UI: Click "Publish Warehouse"
    UI->>User: Request square measure
    User->>UI: Input square measure
    UI->>API: Publish warehouse
    API->>DB: Update warehouse status
```

The "Publish Warehouse" functionality is a key step that makes the warehouse available for operations. An unpublished warehouse exists in the database but is not usable for inventory management.

Sources: [templates/src/pages/warehouse/warehouseset.vue:272-289](), [templates/src/pages/warehouse/warehouseset.vue:144-152]()

## Bin Configuration

Bins are the individual storage locations within a warehouse. Each bin has specific properties that determine how it can be used in inventory management.

### Bin Properties

| Property | Description |
|----------|-------------|
| bin_name | Unique identifier for the bin |
| bin_size | Reference to a predefined bin size (dimensions) |
| bin_property | Function of the bin (Normal, Damage, Inspection, Holding) |
| empty_label | Boolean indicating if the bin is considered empty |
| bar_code | QR code identifier for scanning operations |

Sources: [templates/src/pages/warehouse/binset.vue:40-67](), [templates/src/pages/warehouse/binset.vue:195-207]()

### Bin Types and Their Functions

```mermaid
graph TD
    subgraph "Bin Properties"
        A["Bin"] --> B["Normal"]
        A --> C["Damage"]
        A --> D["Inspection"]
        A --> E["Holding"]
    end
    
    B["Normal"] --> B1["Regular inventory storage"]
    C["Damage"] --> C1["Storage for damaged goods"]
    D["Inspection"] --> D1["Quality control area"]
    E["Holding"] --> E1["Restricted/locked inventory"]
```

Each bin property serves a specific function:

- **Normal**: Standard storage for available inventory
- **Damage**: Storage for damaged goods that need repair or disposal
- **Inspection**: Areas for quality control processes
- **Holding**: Locations for inventory that is locked or held for specific reasons

Sources: [templates/src/pages/warehouse/binset.vue:299-307](), [templates/src/pages/warehouse/binset.vue:317-328]()

### Bin Size Management

Bin sizes define the physical dimensions of storage locations, allowing for standardization and optimization of warehouse space.

| Property | Description |
|----------|-------------|
| bin_size | Name of the bin size configuration |
| bin_size_w | Width of the bin in standard units |
| bin_size_d | Depth of the bin in standard units |
| bin_size_h | Height of the bin in standard units |

The system allows for creating a library of standard bin sizes that can be referenced when creating bins.

Sources: [templates/src/pages/warehouse/binsize.vue:192-220](), [templates/src/pages/warehouse/binsize.vue:65-113]()

## Bin Identification and Tracking

Each bin in the warehouse has a unique identifier and can generate a barcode label for physical identification and scanning.

```mermaid
graph LR
    subgraph "Bin Identification System"
        A["Bin Creation"] --> B["Bin Record in Database"]
        B --> C["Generate Barcode"]
        C --> D["Print Bin Label"]
        D --> E["Physical Bin Identification"]
        E --> F["Scanning for Operations"]
    end
```

The bin label contains:
- Bin name
- Bin property (function)
- QR code for scanning

This identification system enables efficient inventory operations through scanner integration.

Sources: [templates/src/pages/warehouse/binset.vue:192-211](), [templates/src/pages/warehouse/binset.vue:702-721]()

## Data Model

The warehouse configuration data model consists of three primary entities with the following relationships:

```mermaid
erDiagram
    Warehouse ||--o{ BinSet : "contains"
    BinSet }o--|| BinSize : "references"
    
    Warehouse {
        string warehouse_name
        string warehouse_city
        string warehouse_address
        string warehouse_contact
        string warehouse_manager
        boolean published
        number square_measure
    }
    
    BinSet {
        string bin_name
        string bin_size
        string bin_property
        boolean empty_label
        string bar_code
    }
    
    BinSize {
        string bin_size
        number bin_size_w
        number bin_size_d
        number bin_size_h
    }
```

The relationships enforce that:
1. Bins belong to a specific warehouse
2. Bins reference a standardized bin size
3. A warehouse can contain multiple bins
4. Bin sizes can be used by multiple bins

Sources: [templates/src/pages/warehouse/warehouseset.vue](), [templates/src/pages/warehouse/binset.vue](), [templates/src/pages/warehouse/binsize.vue]()

## Integration with Other System Components

The warehouse configuration provides the foundation for several other key components in the GreaterWMS system.

```mermaid
graph TD
    subgraph "System Integration"
        A["Warehouse Configuration"] --> B["Stock Management"]
        A --> C["Inbound Management (ASN)"]
        A --> D["Outbound Management (DN)"]
        A --> E["Inventory Cycle Count"]
        
        B --> F["Stock Bin Allocation"]
        C --> G["Receiving to Bins"]
        D --> H["Picking from Bins"]
        E --> I["Bin Inventory Verification"]
    end
```

The warehouse configuration creates the structural framework that enables:

1. **Stock Management** - Assigning stock to specific bins
2. **Inbound Process** - Directing received goods to appropriate storage locations
3. **Outbound Process** - Finding and picking goods from their storage locations
4. **Cycle Counting** - Verifying inventory levels at specific bin locations

Sources: [templates/src/pages/warehouse/warehouseset.vue](), [templates/src/pages/warehouse/binset.vue]()

## User Interface Components

The warehouse configuration system includes three main interface screens:

1. **Warehouse Setup** - For creating and managing the warehouse definition
2. **Bin Configuration** - For creating and managing storage locations
3. **Bin Size Management** - For standardizing bin dimensions

Each interface provides standard operations:
- Creating new records
- Editing existing records
- Deleting records
- Searching and filtering
- Pagination for handling large data sets

Warehouse and bin configuration are critical initial steps in setting up the GreaterWMS system, as they establish the physical structure that all inventory operations depend on.

Sources: [templates/src/pages/warehouse/warehouseset.vue:20-200](), [templates/src/pages/warehouse/binset.vue:20-126](), [templates/src/pages/warehouse/binsize.vue:20-181]()

## Deployment Considerations

When deploying the GreaterWMS system with warehouse configuration, the following files are relevant:

1. **nginx.conf** - Contains server configuration for the web interface
2. **supervisord.conf** - Manages the application processes

The system is designed to run as a web application with the warehouse configuration accessible through the main interface. The configuration settings are hosted on the specified server.

Sources: [nginx.conf](), [supervisord.conf]()

## Internationalization Support

The warehouse configuration system supports multiple languages through the internationalization system. Key warehouse terms and bin properties are translated based on the user's language setting.

For Chinese language (zh-hans), bin properties are displayed as:
- Normal → 正常库位
- Damage → 破损
- Inspection → 质检
- Holding → 锁货

This translation occurs in real-time when data is fetched from the API.

Sources: [templates/src/pages/warehouse/binset.vue:298-312](), [templates/src/pages/warehouse/binset.vue:317-328]()

---

# Page: Goods Management

# Goods Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asn/files.py](asn/files.py)
- [goods/files.py](goods/files.py)
- [goods/models.py](goods/models.py)
- [goods/page.py](goods/page.py)
- [goods/serializers.py](goods/serializers.py)
- [goods/views.py](goods/views.py)
- [goodscolor/serializers.py](goodscolor/serializers.py)
- [goodsorigin/serializers.py](goodsorigin/serializers.py)
- [goodsspecs/views.py](goodsspecs/views.py)
- [goodsunit/views.py](goodsunit/views.py)
- [supplier/files.py](supplier/files.py)
- [uploadfile/serializers.py](uploadfile/serializers.py)
- [uploadfile/urls.py](uploadfile/urls.py)
- [uploadfile/views.py](uploadfile/views.py)
- [warehouse/apps.py](warehouse/apps.py)
- [warehouse/serializers.py](warehouse/serializers.py)
- [warehouse/tests.py](warehouse/tests.py)
- [warehouse/urls.py](warehouse/urls.py)
- [warehouse/views.py](warehouse/views.py)

</details>



## Purpose and Scope

This document describes the Goods Management module in GreaterWMS, which provides functionality for creating, updating, and organizing product information within the warehouse management system. Goods Management serves as a foundational component that other modules, such as [Inbound Management (ASN)](#4.1) and [Outbound Management (DN)](#4.2), depend on for product reference data. This module handles product attributes, categorization, and supports bulk import/export operations through file uploads.

## Data Model and Structure

The Goods Management module is built around a core Goods entity, with supporting classification entities that provide organizational and filtering capabilities.

### Goods Entity Structure

The primary goods model contains the following attributes:

| Attribute | Description | Data Type |
|-----------|-------------|-----------|
| goods_code | Unique product identifier | String |
| goods_desc | Product description | String |
| goods_supplier | Associated supplier name | String |
| goods_weight | Product unit weight | Float |
| goods_w | Product width (mm) | Float |
| goods_d | Product depth (mm) | Float |
| goods_h | Product height (mm) | Float |
| unit_volume | Calculated volume (m³) | Float |
| goods_unit | Unit of measurement | String |
| goods_class | Product classification | String |
| goods_brand | Product brand | String |
| goods_color | Product color | String |
| goods_shape | Product shape | String |
| goods_specs | Product specifications | String |
| goods_origin | Country/region of origin | String |
| safety_stock | Minimum stock threshold | Integer |
| goods_cost | Product cost price | Float |
| goods_price | Product selling price | Float |
| bar_code | Generated MD5 barcode | String |

Sources: [goods/models.py:3-33](), [goods/serializers.py:6-32]()

### Classification Entities

The Goods Management module uses several supporting entities to categorize products:

| Entity | Purpose | Model |
|--------|---------|-------|
| Goods Unit | Units of measurement (pcs, box, etc.) | goodsunit.ListModel |
| Goods Class | Product categories | goodsclass.ListModel |
| Goods Brand | Product brands/manufacturers | goodsbrand.ListModel |
| Goods Color | Product colors | goodscolor.ListModel |
| Goods Shape | Product shapes | goodsshape.ListModel |
| Goods Specs | Product specifications | goodsspecs.ListModel |
| Goods Origin | Countries/regions of origin | goodsorigin.ListModel |

Sources: [goods/views.py:10-16](), [goods/page.py:6-13]()

## Module Architecture

The Goods Management module integrates with other GreaterWMS modules through a well-defined architecture.

### Goods Management System Architecture

```mermaid
graph TD
    subgraph "Frontend"
        GoodsList["Goods List View"]
        GoodsCreate["Goods Create View"]
        GoodsUpdate["Goods Update View"]
        FileUpload["File Upload Interface"]
        FileDownload["File Download Interface"]
    end
    
    subgraph "API Layer"
        APIViewSet["APIViewSet"]
        ScannerGoodsTagView["ScannerGoodsTagView"]
        FileDownloadView["FileDownloadView"]
        GoodlistfileViewSet["GoodlistfileViewSet"]
        GoodlistfileAddViewSet["GoodlistfileAddViewSet"]
    end
    
    subgraph "Serialization"
        GoodsGetSerializer["GoodsGetSerializer"]
        GoodsPostSerializer["GoodsPostSerializer"]
        GoodsUpdateSerializer["GoodsUpdateSerializer"]
        GoodsPartialUpdateSerializer["GoodsPartialUpdateSerializer"]
        FileRenderSerializer["FileRenderSerializer"]
    end
    
    subgraph "Data Layer"
        GoodsModel["ListModel (goods)"]
        ClassificationModels["Classification Models"]
        SupplierModel["Supplier Model"]
        ScannerModel["Scanner Model"]
    end
    
    GoodsList --> APIViewSet
    GoodsCreate --> APIViewSet
    GoodsUpdate --> APIViewSet
    FileUpload --> GoodlistfileViewSet
    FileUpload --> GoodlistfileAddViewSet
    FileDownload --> FileDownloadView
    
    APIViewSet --> GoodsGetSerializer
    APIViewSet --> GoodsPostSerializer
    APIViewSet --> GoodsUpdateSerializer
    APIViewSet --> GoodsPartialUpdateSerializer
    FileDownloadView --> FileRenderSerializer
    
    GoodsGetSerializer --> GoodsModel
    GoodsPostSerializer --> GoodsModel
    GoodsUpdateSerializer --> GoodsModel
    GoodsPartialUpdateSerializer --> GoodsModel
    FileRenderSerializer --> GoodsModel
    
    GoodlistfileViewSet --> GoodsModel
    GoodlistfileViewSet --> ClassificationModels
    GoodlistfileViewSet --> ScannerModel
    GoodlistfileViewSet --> SupplierModel
    
    GoodlistfileAddViewSet --> GoodsModel
    ScannerGoodsTagView --> GoodsModel
```

Sources: [goods/views.py:27-369](), [goods/serializers.py:6-148](), [uploadfile/views.py:27-273](), [uploadfile/views.py:550-677]()

### Relationships with Other Modules

```mermaid
erDiagram
    Goods ||--o{ GoodsClassification : "categorized by"
    Goods ||--o{ Supplier : "supplied by"
    Goods ||--o{ Scanner : "scanned with"
    Goods ||--o{ StockList : "tracked in"
    Goods ||--o{ AsnDetail : "received via"
    Goods ||--o{ DnDetail : "shipped via"
    
    Goods {
        string goods_code PK
        string goods_desc
        string goods_supplier FK
        float unit_volume
        string bar_code
        float goods_cost
        float goods_price
    }
    
    GoodsClassification {
        string classification_type
        string classification_value
    }
    
    Supplier {
        string supplier_name PK
        string supplier_city
        string supplier_contact
    }
    
    Scanner {
        string mode
        string code FK
        string bar_code
    }
    
    StockList {
        string goods_code FK
        integer goods_qty
    }
    
    AsnDetail {
        string asn_code FK
        string goods_code FK
        integer goods_qty
    }
    
    DnDetail {
        string dn_code FK
        string goods_code FK
        integer goods_qty
    }
```

Sources: [goods/models.py:3-33](), [goods/views.py:10-16](), [goods/views.py:176-179]()

## Core Functionality

### Single Goods Management

The system provides RESTful API endpoints for managing individual goods records:

1. **Create Goods**: Add new products with validation against classification entities
2. **Retrieve Goods**: Get product details by ID or with filtering
3. **Update Goods**: Modify product information (full or partial updates)
4. **Delete Goods**: Soft-delete products (setting is_delete flag)

The API enforces validation to ensure that all goods reference valid classification entities and suppliers.

Sources: [goods/views.py:82-315]()

### Bulk Operations

#### File Import Process

```mermaid
sequenceDiagram
    participant Client
    participant UploadAPI as "GoodlistfileViewSet"
    participant Validator as "Data Validator"
    participant GoodsDB as "Goods Database"
    participant ClassDB as "Classification DB"
    participant ScannerDB as "Scanner DB"
    
    Client->>UploadAPI: Upload Excel/CSV file
    UploadAPI->>Validator: Validate file format
    Note over UploadAPI,Validator: Checks for .xlsx, .xls, or .csv
    
    alt Full Replace Mode
        UploadAPI->>GoodsDB: Delete existing goods
        UploadAPI->>ClassDB: Delete classification data
        UploadAPI->>ScannerDB: Delete scanner codes
    end
    
    UploadAPI->>Validator: Validate row data
    Validator-->>UploadAPI: Validation results
    
    loop For Each Valid Row
        UploadAPI->>GoodsDB: Create goods record
        UploadAPI->>ScannerDB: Create scanner record
    end
    
    loop For Unique Classification Values
        UploadAPI->>ClassDB: Create missing classification records
    end
    
    UploadAPI-->>Client: Success response
```

Sources: [uploadfile/views.py:27-273](), [uploadfile/views.py:550-677]()

#### File Export Process

The system provides functionality to export goods data to CSV format, with support for different languages (English and Chinese).

Sources: [goods/views.py:317-369](), [goods/files.py:1-82]()

### Barcode Generation

For each goods item, the system automatically generates a unique barcode using MD5 hashing of the goods_code. This barcode is stored in both the goods record and a corresponding scanner record, enabling barcode scanning functionality in the warehouse.

Sources: [goods/views.py:173-174](), [goods/views.py:176-179]()

## API Endpoints

### Goods Management API

| Endpoint | Method | Description | Function |
|----------|--------|-------------|----------|
| `/goods/` | GET | List all goods | APIViewSet.list |
| `/goods/` | POST | Create new goods | APIViewSet.create |
| `/goods/{id}/` | GET | Retrieve specific goods | APIViewSet.retrieve |
| `/goods/{id}/` | PUT | Update goods (full) | APIViewSet.update |
| `/goods/{id}/` | PATCH | Update goods (partial) | APIViewSet.partial_update |
| `/goods/{id}/` | DELETE | Delete goods | APIViewSet.destroy |
| `/goods/download/` | GET | Download goods data as CSV | FileDownloadView.list |
| `/goods/scanner/{barcode}/` | GET | Retrieve goods via barcode | SannerGoodsTagView.retrieve |

Sources: [goods/views.py:27-369]()

### Classification Management APIs

Each classification entity (unit, class, brand, etc.) has its own set of REST endpoints following the standard pattern, for example:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/goodsunit/` | GET/POST | List/Create units |
| `/goodsunit/{id}/` | GET/PUT/PATCH/DELETE | Retrieve/Update/Delete unit |

Sources: [goodsunit/views.py:11-110](), [goodsspecs/views.py:11-110]()

### Bulk Import APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/uploadfile/goodslistfile/` | POST | Upload and replace all goods |
| `/uploadfile/goodslistfileadd/` | POST | Upload and add only new goods |

Sources: [uploadfile/urls.py:5-10](), [uploadfile/views.py:27-273](), [uploadfile/views.py:550-677]()

## Implementation Details

### Goods Creation Process

When creating a goods record, the system performs the following steps:

1. Validates the existence of the supplier
2. Validates all classification attributes against their respective models
3. Calculates the unit volume based on dimensions
4. Generates a unique barcode using MD5 hash of the goods_code
5. Creates the goods record
6. Creates a corresponding scanner record for barcode functionality

Sources: [goods/views.py:147-199]()

### File Import Validation

During file import, the system:

1. Verifies the file format (.xlsx, .xls, or .csv)
2. Validates all data rows
3. Processes each valid row, handling missing or invalid values
4. Creates not only goods records but also:
   - Missing supplier records
   - Missing classification records
   - Corresponding scanner records

Sources: [uploadfile/views.py:60-178](), [uploadfile/views.py:583-694]()

### Internationalization Support

The Goods Management module supports both English and Chinese languages for file imports and exports, determining the appropriate headers based on the client's language setting.

Sources: [goods/files.py:27-73](), [uploadfile/views.py:40-51](), [goods/views.py:346-354]()

## Integration Points

### Supplier Integration

Goods records reference suppliers by name. When creating or updating goods, the system validates that the referenced supplier exists. During bulk imports, the system will automatically create any missing suppliers.

Sources: [goods/views.py:155-156](), [uploadfile/views.py:160-177]()

### Scanner Integration

For each goods record, the system creates a corresponding entry in the scanner system with mode "GOODS", enabling goods to be identified via barcode scanning in warehouse operations.

Sources: [goods/views.py:176-179](), [uploadfile/views.py:157-159]()

### Stock Management Integration

Goods defined in this module are referenced in stock records to track inventory levels and locations.

### ASN and DN Integration

Goods are referenced in ASN (Inbound) and DN (Outbound) modules for receiving and shipping operations.

## Conclusion

The Goods Management module provides a comprehensive system for managing product information in GreaterWMS. By supporting detailed product attributes, flexible categorization, and bulk operations, it serves as an essential foundation for warehouse operations. Through its integration with other modules, it enables efficient product tracking throughout the supply chain process.

---

# Page: User and Staff Management

# User and Staff Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [payment/files.py](payment/files.py)
- [payment/serializers.py](payment/serializers.py)
- [payment/urls.py](payment/urls.py)
- [payment/views.py](payment/views.py)
- [staff/files.py](staff/files.py)
- [staff/views.py](staff/views.py)
- [stock/serializers.py](stock/serializers.py)
- [userlogin/views.py](userlogin/views.py)
- [userregister/views.py](userregister/views.py)

</details>



## 1. Overview

This document details the User and Staff Management system within GreaterWMS. It covers user authentication, registration, login processes, and the management of staff records. This subsystem serves as the foundation for access control and user role management throughout the warehouse management system.

For warehouse configuration, please see [Warehouse Configuration](#4.4). For information about drivers who deliver goods, see [Outbound Management (DN)](#4.2).

Sources: [userregister/views.py](), [userlogin/views.py](), [staff/views.py]()

## 2. System Architecture

The User and Staff Management system consists of two primary components: User Management (authentication and authorization) and Staff Management (role-based personnel management).

### User and Staff Data Model

```mermaid
erDiagram
    User ||--|| Users : "extends"
    Users ||--o{ staff : "has staff record"
    
    User {
        int id
        string username
        string password
        datetime last_login
        boolean is_superuser
    }
    
    Users {
        int user_id
        string name
        string openid
        string appid
        string t_code
        boolean is_delete
        int developer
    }
    
    staff {
        string openid
        string staff_name
        string staff_type
        int check_code
        boolean is_delete
        int error_check_code_counter
        boolean is_lock
    }
```

Staff records are connected to user accounts via the `openid` field and `staff_name` matching the user's name. This design allows each user account to be associated with staff properties such as staff type and security check codes.

Sources: [userregister/views.py:100-114](), [staff/views.py:75-82]()

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant LoginView as "Login View"
    participant Django as "Django Auth"
    participant UserModel as "User Model"
    participant UsersModel as "Users Model"
    participant StaffModel as "Staff Model"
    
    Client->>LoginView: POST login credentials
    LoginView->>UserModel: Check if username exists
    
    alt Username Exists
        LoginView->>Django: authenticate(username, password)
        
        alt Authentication Successful
            Django-->>LoginView: Return user object
            LoginView->>UsersModel: Get user details
            LoginView->>StaffModel: Get staff_id
            LoginView-->>Client: Return {name, openid, user_id}
        else Authentication Failed
            Django-->>LoginView: Return None
            LoginView-->>Client: Return error response
        end
    else Username Does Not Exist
        LoginView-->>Client: Return error response
    end
```

Sources: [userlogin/views.py:9-40]()

## 3. User Management

The User Management component handles user authentication, account creation, and login functionality, providing the security layer for the GreaterWMS system.

### 3.1 User Registration

New users are registered through the registration endpoint, which creates:
1. A Django User account
2. A record in the custom Users table
3. An initial staff record with Admin type
4. Demo data for the new user's environment

The registration process generates unique identifiers for the user:
- `openid` - A unique MD5 hash based on the username
- `appid` - Another unique identifier
- `t_code` - A transaction code based on timestamp

```mermaid
flowchart TD
    A["User Registration Request"] --> B["Validate Username/Password"]
    
    B --> C{"Username Already Exists?"}
    
    C -->|"Yes"| D["Return Error"]
    
    C -->|"No"| E["Create Django User"]
    E --> F["Create Users Record"]
    F --> G["Generate openid/transaction_code"]
    G --> H["Create Admin Staff Record"]
    H --> I["Create File Directories"]
    I --> J["Generate Demo Data"]
    J --> K["Return Success Response"]
```

Sources: [userregister/views.py:53-487]()

### 3.2 User Login

The login process authenticates users against Django's authentication system and retrieves their associated staff record for role-based access control.

Key components of the login response:
- Username
- User's `openid`
- Staff record ID (`user_id`)

Sources: [userlogin/views.py:9-40]()

## 4. Staff Management

The Staff Management component allows for the creation and management of staff records, which define roles and permissions within the warehouse management system.

### 4.1 Staff Types

Staff can have the following types:

| Staff Type | Description |
|------------|-------------|
| Admin      | System administrator with full access |
| Manager    | Warehouse manager with oversight permissions |
| Supervisor | Supervisor role with team management responsibilities |
| Inbound    | Staff handling incoming goods (ASN processing) |
| Outbound   | Staff handling outgoing goods (DN processing) |
| StockControl | Staff managing inventory and stock control |

These staff types are used to control access to different parts of the system and determine which operations a user can perform.

Sources: [userregister/views.py:45-47](), [staff/views.py:153-173]()

### 4.2 Staff API

The Staff API provides CRUD operations for staff records, with the following endpoints:

| Operation | Endpoint | HTTP Method | Description |
|-----------|----------|-------------|-------------|
| List      | `/staff/` | GET | Retrieve all staff records |
| Retrieve  | `/staff/{id}/` | GET | Get a specific staff record |
| Create    | `/staff/` | POST | Create a new staff record |
| Update    | `/staff/{id}/` | PUT | Update a staff record |
| Partial Update | `/staff/{id}/` | PATCH | Partially update a staff record |
| Delete    | `/staff/{id}/` | DELETE | Mark a staff record as deleted |
| Type List | `/stafftype/` | GET | Get list of available staff types |
| File Download | `/stafffile/` | GET | Download staff data as CSV |

Sources: [staff/views.py:16-229]()

### 4.3 Staff Security Features

The staff management system includes security features to prevent unauthorized access:

1. **Check Code Verification**: Staff members can be verified using a numeric check code
2. **Failed Attempt Tracking**: The system tracks failed verification attempts
3. **Account Locking**: After three failed check code attempts, a staff account is locked
4. **Ownership Validation**: API operations validate that users can only modify their own data

```mermaid
flowchart TD
    A["Staff API Request"] --> B{"Check Code Required?"}
    
    B -->|"Yes"| C["Validate Staff Name"]
    B -->|"No"| G["Process Normal Request"]
    
    C --> D{"Staff Locked?"}
    D -->|"Yes"| E["Return Error: Account Locked"]
    D -->|"No"| F{"Check Code Valid?"}
    
    F -->|"Yes"| H["Reset Error Counter"]
    F -->|"No"| I["Increment Error Counter"]
    
    I --> J{"Error Count >= 3?"}
    J -->|"Yes"| K["Lock Account"]
    J -->|"No"| L["Return Error: Invalid Code"]
    
    H --> G
    K --> E
```

Sources: [staff/views.py:41-73]()

## 5. Data Import/Export

### 5.1 Staff Data Export

The system provides functionality to export staff data as CSV files, supporting both Chinese and English headers.

The exported CSV files include the following fields:
- `staff_name`: Staff member's username
- `staff_type`: Type of staff role
- `create_time`: Record creation timestamp
- `update_time`: Record update timestamp

This functionality supports internationalization with language selection determining the CSV header language.

Sources: [staff/files.py:1-34](), [staff/views.py:176-229]()

## 6. Integration with Other Modules

Staff records are referenced in various other modules for accountability and workflow management:

- **Inbound Management (ASN)**: Staff are assigned to handle incoming goods processing
- **Outbound Management (DN)**: Staff manage order fulfillment and outbound operations
- **Stock Management**: Staff perform stock movement and inventory control operations

Various operations throughout the system are tagged with the staff member who performed them, creating an audit trail of warehouse activities.

Sources: [userregister/views.py:173-179]()

## 7. User Registration Demo Data

When a new user registers, the system automatically creates demo data, including:

1. A company profile
2. A warehouse configuration
3. Multiple staff records with different roles
4. Supplier and customer data
5. Bin configurations and goods information

This allows new users to immediately explore system functionality with pre-populated data.

Sources: [userregister/views.py:128-471]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_start.sh](backend_start.sh)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [templates/package.json](templates/package.json)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)
- [web_start.sh](web_start.sh)

</details>



This guide provides comprehensive instructions for developers working with the GreaterWMS codebase. It covers setting up a development environment, building and testing procedures, and guidelines for extending the system. For deployment instructions, see [Deployment Guide](#6), and for details about specific functional modules, see [Core Functional Modules](#4).

## System Overview

Before diving into development, it's essential to understand the architecture of GreaterWMS.

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer Workstation"]
        Dev --> DevServer["Development Server"]
    end
    
    subgraph "Frontend Layer"
        WebUI["Vue.js/Quasar UI"]
        Templates["templates/ Directory"]
        WebUI --> Templates
    end
    
    subgraph "Backend Layer"
        Django["Django Application"]
        DRF["Django REST Framework"]
        Auth["utils/auth.py Authentication"]
        Throttle["utils/throttle.py Rate Limiting"]
        Django --> DRF
        Django --> Auth
        Django --> Throttle
    end
    
    subgraph "Data Layer"
        SQLite["SQLite Database (db.sqlite3)"]
        Media["Media Files"]
    end
    
    DevServer --> WebUI
    DevServer --> Django
    Django --> SQLite
    Django --> Media
```

Sources: [greaterwms/settings.py:102-111](), [utils/auth.py](), [utils/throttle.py]()

## Prerequisites

The following software is required for GreaterWMS development:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.6+ | Backend development |
| Node.js | 10.18.1+ | Frontend development |
| npm | 6.13.4+ | Package management for frontend |
| yarn | 1.21.1+ | Package management for frontend |
| SQLite | Latest | Database (built into Python) |

Sources: [requirements.txt](), [templates/package.json:65-69]()

## Setting Up Development Environment

### 1. Clone the Repository

```bash
git clone https://github.com/GreaterWMS/GreaterWMS.git
cd GreaterWMS
```

### 2. Backend Setup

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

The main dependencies include:
- Django 4.1.2
- Django REST Framework 3.14.0
- Daphne 4.0.0 (ASGI server)
- Other supporting packages for data processing and API documentation

Sources: [requirements.txt]()

#### Initialize the Database

```bash
python manage.py makemigrations
python manage.py migrate
```

Sources: [backend_start.sh:2-3]()

### 3. Frontend Setup

The frontend is a Vue.js/Quasar application located in the `templates/` directory.

```bash
cd templates
yarn install --force
```

This will install all the JavaScript dependencies defined in `package.json`, including:
- Quasar Framework (v1.15.23)
- Vue.js
- Axios for API requests
- ECharts for data visualization
- Vue-i18n for internationalization

Sources: [templates/package.json:12-39](), [web_start.sh:3]()

## Development Workflow

```mermaid
flowchart TD
    subgraph "Backend Development"
        B1["Edit Django Models"]
        B2["Create/Modify API Views"]
        B3["Configure URLs"]
        B4["Run Backend Server"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    subgraph "Frontend Development"
        F1["Edit Vue Components"]
        F2["Manage State/API Calls"]
        F3["Build Frontend"]
        F4["Run Development Server"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
    end
    
    B4 --> F2
```

Sources: [web_start.sh](), [backend_start.sh]()

### Running the Backend

To start the Django development server:

```bash
python manage.py runserver
```

For development with supervisor (as used in production):

```bash
sh backend_start.sh
```

Sources: [backend_start.sh]()

### Running the Frontend

To build and run the frontend development server:

```bash
cd templates
sh ../web_start.sh
```

This script:
1. Installs dependencies with yarn
2. Builds the application with Quasar
3. Starts the development server

Sources: [web_start.sh]()

## System Structure

The GreaterWMS system is organized into multiple Django apps, each handling a specific business function.

```mermaid
graph TD
    subgraph "Core Components"
        Main["greaterwms/ - Main Django Project"]
        Utils["utils/ - Utility Modules"]
        Templates["templates/ - Frontend Code"]
    end
    
    subgraph "Business Modules"
        Goods["goods/ - Product Management"]
        Stock["stock/ - Inventory Management"]
        ASN["asn/ - Inbound Management"]
        DN["dn/ - Outbound Management"]
        Warehouse["warehouse/ - Warehouse Setup"]
        BinSet["binset/ - Storage Location"]
        Supplier["supplier/ - Supplier Management"]
        Customer["customer/ - Customer Management"]
    end
    
    subgraph "Support Modules"
        Auth["userlogin/ - Authentication"]
        Register["userregister/ - User Registration"]
        Profile["userprofile/ - User Profiles"]
        Upload["uploadfile/ - File Uploads"]
        Dashboard["dashboard/ - Reporting"]
    end
    
    Main --> Utils
    Main --> Business["Business Modules"]
    Main --> Support["Support Modules"]
    
    Business --> Goods
    Business --> Stock
    Business --> ASN
    Business --> DN
    Business --> Warehouse
    Business --> BinSet
    Business --> Supplier
    Business --> Customer
    
    Support --> Auth
    Support --> Register
    Support --> Profile
    Support --> Upload
    Support --> Dashboard
```

Sources: [greaterwms/urls.py:15-56](), [greaterwms/settings.py:23-64]()

## Understanding Core Configurations

### Django Settings

Key configurations in `settings.py`:

- Database configuration (SQLite by default)
- REST Framework settings
- Authentication
- File storage
- Rate limiting

Sources: [greaterwms/settings.py]()

### URL Patterns

All API endpoints are registered in the main `urls.py` file and each app's respective `urls.py` file:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('asn/', include('asn.urls')),
    path('dn/', include('dn.urls')),
    path('stock/', include('stock.urls')),
    # ... more endpoints
    path('api/', SpectacularAPIView.as_view(), name='schema'),
    path('api/debug/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/docs/', SpectacularRedocView.as_view(url_name='schema'), name='docs'),
]
```

Sources: [greaterwms/urls.py:15-63]()

### Authentication System

Authentication is handled using token-based authentication with the `utils/auth.py` module:

```python
class Authtication(object):
    def authenticate(self, request):
        if request.path in ['/api/docs/', '/api/debug/', '/api/']:
            return (False, None)
        else:
            token = request.META.get('HTTP_TOKEN')
            if token:
                if Users.objects.filter(openid__exact=str(token)).exists():
                    user = Users.objects.filter(openid__exact=str(token)).first()
                    return (True, user)
                else:
                    raise APIException({"detail": "User Does Not Exists"})
            else:
                raise APIException({"detail": "Please Add Token To Your Request Headers"})
```

Sources: [utils/auth.py:4-20]()

## API Development

### API Documentation

GreaterWMS uses Spectacular for API documentation. You can access the API docs at:

- `/api/` - API Schema
- `/api/docs/` - RedDoc UI
- `/api/debug/` - Swagger UI

Sources: [greaterwms/urls.py:58-62]()

### Adding New API Endpoints

To add a new API endpoint:

1. Create a new Django app or use an existing one
2. Define models in `models.py`
3. Create serializers in `serializers.py`
4. Implement views in `views.py`
5. Configure URLs in `urls.py`
6. Add the app to `INSTALLED_APPS` in `settings.py`
7. Include the app's URLs in the main `urls.py`

## Frontend Development

The frontend is built with Vue.js and Quasar Framework:

```mermaid
graph TB
    subgraph "Frontend Structure"
        Quasar["Quasar Framework"]
        Vue["Vue.js"]
        Components["Vue Components"]
        Routes["Vue Router"]
        State["State Management"]
        I18n["Internationalization"]
        
        Quasar --> Vue
        Vue --> Components
        Vue --> Routes
        Vue --> State
        Vue --> I18n
    end
    
    subgraph "Build Process"
        Yarn["yarn install"]
        Build["quasar build"]
        Dev["quasar d (development)"]
        
        Yarn --> Build
        Build --> Dev
    end
    
    Components --> API["API Calls to Backend"]
    API --> Backend["Django Backend"]
```

Sources: [templates/package.json](), [web_start.sh]()

### Frontend Dev Workflow

1. Navigate to the templates directory
2. Run `yarn install` to install dependencies
3. Make changes to Vue components
4. Run `quasar dev` or use `web_start.sh` to start the development server

Sources: [web_start.sh]()

## Testing

### Backend Testing

Use Django's built-in testing framework for unit and integration tests:

```bash
python manage.py test
```

### Frontend Testing

The Quasar project has a basic testing setup:

```bash
cd templates
yarn test
```

Sources: [templates/package.json:10]()

## Common Development Tasks

### Adding a New Business Module

1. Create a new Django app
   ```bash
   python manage.py startapp mymodule
   ```

2. Define models, serializers, views, and URLs

3. Add to `INSTALLED_APPS` in `settings.py`

4. Include URLs in the main `urls.py`

5. Create corresponding frontend components

### Extending Authentication

Authentication is based on token validation through the `utils/auth.py` module. To extend:

1. Modify `Authtication` class in `utils/auth.py`
2. Update `Users` model in `userprofile/models.py` if needed

Sources: [utils/auth.py:4-20]()

### Modifying Rate Limiting

Rate limiting is implemented in `utils/throttle.py`. To adjust:

1. Modify the `VisitThrottle` class
2. Update throttle settings in `settings.py`:
   ```python
   GET_THROTTLE = 500
   POST_THROTTLE = 500
   PUT_THROTTLE = 500
   PATCH_THROTTLE = 500
   DELETE_THROTTLE = 500
   ```

Sources: [utils/throttle.py](), [greaterwms/settings.py:350-354]()

## Troubleshooting

### Common Backend Issues

- Database migration errors: Run `python manage.py makemigrations` followed by `python manage.py migrate`
- Authentication issues: Check token handling in `utils/auth.py`
- Rate limiting: Adjust throttle settings in `settings.py`

### Common Frontend Issues

- Dependencies issues: Run `yarn install --force` in the templates directory
- Build errors: Check console output and fix component errors
- API connection issues: Verify API endpoints and authentication token

## Best Practices

1. Follow the existing project structure
2. Document API endpoints using docstrings
3. Use Django models for data integrity
4. Implement proper error handling
5. Write unit tests for new functionality
6. Follow Vue.js best practices for frontend components

Sources: [greaterwms/settings.py](), [utils/auth.py](), [utils/throttle.py]()

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [templates/package.json](templates/package.json)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)

</details>



This document provides detailed instructions for setting up a development environment for GreaterWMS, an open-source warehouse management system. GreaterWMS uses a Django backend with a Vue.js/Quasar frontend and supports mobile applications via Cordova.

## System Architecture Overview

The GreaterWMS system consists of several interconnected components that need to be set up for a complete development environment:

```mermaid
graph TD
    subgraph "Frontend Layer"
        Web["Web Interface (Vue.js/Quasar)"]
        Mobile["Mobile App (Cordova)"]
    end
    
    subgraph "API Layer"
        API["Django REST Framework"]
        WS["WebSocket (Daphne)"]
    end
    
    subgraph "Backend Layer"
        Django["Django Application"]
        DB[(SQLite Database)]
    end
    
    Web -->|HTTP/WS Requests| API
    Mobile -->|HTTP Requests| API
    API --> Django
    WS --> Django
    Django --> DB
```

## System Requirements

Before beginning the setup process, ensure your system meets the following requirements:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.8.10 | Required for the backend |
| Node.js | 14.19.3 | Required for the frontend |
| Quasar CLI | 1.2.1 | Required for the frontend |
| Cordova | Latest | Optional, for mobile development |
| Twisted | Latest | Required for Daphne ASGI server |
| Git | Latest | For cloning the repository |

## Setting Up the Development Environment

### 1. Cloning the Repository

First, clone the GreaterWMS repository from GitHub:

```bash
git clone https://github.com/GreaterWMS/GreaterWMS.git
cd GreaterWMS
```

### 2. Setting Up the Backend

#### Installing Python and Dependencies

1. Download and install Python 3.8.10 from the official Python website
2. Install the required Python packages:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-52]()

Note: The Twisted package might be challenging to install on some systems. If you encounter issues, search for OS-specific installation methods.

#### Database Setup

The default database configuration uses SQLite, which will be created automatically when migrations are run:

```bash
cd GreaterWMS
python manage.py migrate
```

The database configuration is defined in [greaterwms/settings.py:103-111]():

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        'OPTIONS': {
            'timeout': 20,
        }
    }
}
```

### 3. Starting the Backend Server

The backend uses Daphne as the ASGI server. To start it:

```bash
cd GreaterWMS
daphne -p 8008 greaterwms.asgi:application
```

For LAN access (allowing connections from other devices on your network):

```bash
daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
```

Sources: [README.md:119-124]()

### 4. Setting Up the Frontend

#### Installing Node.js and Required Packages

1. Download and install Node.js 14.19.3
2. Install Quasar CLI globally:

```bash
npm install -g @quasar/cli@1.2.1
```

3. Install frontend dependencies:

```bash
cd templates
npm install
```

Sources: [templates/package.json:12-69]()

#### Running the Frontend Development Server

Start the Quasar development server:

```bash
cd templates
quasar d
```

This will start the development server on http://localhost:8080 by default.

Sources: [README.md:126-130]()

#### Configuring the API Endpoint

Before the frontend can communicate with the backend, you need to configure the API base URL:

```bash
# Edit this file to point to your backend server (e.g., http://localhost:8008)
templates/public/statics/baseurl.txt
```

Sources: [README.md:132-135]()

### 5. Setting Up the Mobile App Environment (Optional)

If you want to develop the mobile application:

1. Install Cordova globally:

```bash
npm install cordova -g
```

2. Install dependencies for the mobile app:

```bash
cd app
yarn install
```

3. Run the app in development mode:

```bash
# For Android
quasar d -m cordova -T android

# For iOS (requires macOS)
quasar d -m cordova -T ios
```

4. Build the app for production:

```bash
# For Android
quasar build -m android

# For iOS (requires macOS)
quasar build -m ios
```

Sources: [README.md:148-156](), [app/src-cordova/plugins/fetch.json:1-66]()

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Backend as Django Backend
    participant Frontend as Vue.js Frontend
    
    Dev->>Git: Clone repository
    Dev->>Backend: Set up Python environment
    Dev->>Backend: Run migrations
    Dev->>Backend: Start Daphne server
    Dev->>Frontend: Set up Node.js environment
    Dev->>Frontend: Configure API endpoint
    Dev->>Frontend: Start Quasar dev server
    
    loop Development Cycle
        Dev->>Frontend: Make UI changes
        Frontend->>Frontend: Hot reload
        Dev->>Backend: Make API changes
        Dev->>Backend: Restart server
        Dev->>Git: Commit changes
    end
```

### API Documentation

The GreaterWMS API documentation is available at:

```
http://localhost:8008/docs/
```

This documentation is generated using drf-spectacular and provides details on all available endpoints, request parameters, and response formats.

Sources: [greaterwms/urls.py:58-62](), [greaterwms/settings.py:160-169]()

## Internationalization Support

GreaterWMS supports multiple languages through Vue i18n. The language files are located in the frontend project:

```
templates/src/i18n/
```

The supported languages include English, Chinese (Simplified), Chinese (Traditional), French, Portuguese, Spanish, German, Russian, Arabic, and Italian.

Sources: [app/src/layouts/MainLayout.vue:277-288]()

## Docker Deployment (Alternative)

For a simpler setup, you can use Docker to run the entire stack:

```bash
cd GreaterWMS/
docker-compose up -d
# Edit the baseurl file:
# GreaterWMS/templates/public/statics/baseurl.txt
docker-compose restart
```

This will start both the backend and frontend services using Docker containers.

Sources: [README.md:96-103]()

## Troubleshooting

### Common Backend Issues

1. **Twisted Installation Problems**: Some systems may have difficulty installing Twisted. Search for OS-specific installation instructions if you encounter errors.

2. **Database Timeout**: If you encounter database timeout errors, you can increase the timeout value in `settings.py`.

3. **Permission Issues**: Ensure your user has write permissions to the project directory for database creation and file operations.

### Common Frontend Issues

1. **API Connection Errors**: If the frontend cannot connect to the backend API, verify that:
   - The backend server is running
   - The correct URL is configured in `baseurl.txt`
   - There are no network restrictions blocking connections

2. **Node.js Version Compatibility**: The project requires Node.js 14.19.3. Using other versions may cause compatibility issues.

### Mobile App Issues

1. **Cordova Build Errors**: For mobile app development, ensure you have installed all required dependencies:
   - For Android: Android SDK, Gradle
   - For iOS: Xcode, CocoaPods (macOS only)

2. **Plugin Installation Issues**: If you encounter issues with Cordova plugins, try installing them individually:

```bash
cordova plugin add phonegap-plugin-barcodescanner@8.1.0
cordova plugin add cordova-plugin-device
# And other plugins as needed
```

Sources: [app/src-cordova/plugins/fetch.json:2-66]()

## System Architecture Details

The GreaterWMS system follows a standard three-tier architecture:

1. **Presentation Layer**: Vue.js/Quasar frontend for web and Cordova for mobile
2. **Application Layer**: Django REST Framework for API, Daphne for WebSocket
3. **Data Layer**: SQLite database (default)

The authentication system uses token-based authentication, with token verification handled in [utils/auth.py:1-20]().

## Conclusion

This guide provides the necessary steps to set up a complete development environment for GreaterWMS. For additional information, refer to:

- The project README file for basic usage instructions
- The API documentation for understanding available endpoints
- The official website at https://www.56yhz.com/ for general information

For deployment instructions, please refer to the [Deployment Guide](#6) document.

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src-cordova/res/screen/android/screen-xxhdpi-portrait.png](app/src-cordova/res/screen/android/screen-xxhdpi-portrait.png)
- [app/src-cordova/res/screen/android/screen-xxxhdpi-landscape.png](app/src-cordova/res/screen/android/screen-xxxhdpi-landscape.png)
- [app/src-cordova/res/screen/android/screen-xxxhdpi-portrait.png](app/src-cordova/res/screen/android/screen-xxxhdpi-portrait.png)
- [app/src-cordova/res/screen/ios/Default@2x~universal~anyany.png](app/src-cordova/res/screen/ios/Default@2x~universal~anyany.png)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [backend_start.sh](backend_start.sh)
- [web_start.sh](web_start.sh)

</details>



This document provides comprehensive instructions for building and testing the GreaterWMS system, covering environment setup, development builds, testing procedures, and production deployment. For information about extending the system with new functionality, see [Extending the System](#5.3).

## Environment Setup

Before building GreaterWMS, ensure you have the following prerequisites installed:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.8.10 | Required for backend |
| NodeJS | 14.19.3 | Required for frontend and mobile app |
| Twisted | - | Required for Django's asynchronous capabilities |
| Git | - | For repository access |

### Repository Setup

```shell
git clone https://github.com/GreaterWMS/GreaterWMS.git
cd GreaterWMS
```

Sources: [README.md:92-94]()

## Building for Development

### Backend Development

To build and run the backend server:

```shell
cd GreaterWMS
python manage.py makemigrations
python manage.py migrate
daphne -p 8008 greaterwms.asgi:application
```

For LAN access:

```shell
daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
```

Sources: [README.md:118-124](), [backend_start.sh:2-3]()

### Frontend Development

To build and run the frontend development server:

```shell
cd templates
yarn install
quasar d  # or quasar dev
```

Configure the backend API URL by editing:

```
templates/public/statics/baseurl.txt
```

API documentation is accessible at:

```
baseurl + '/docs/'
```

Sources: [README.md:126-141](), [web_start.sh:2-5]()

### Development Build Process Flow

```mermaid
graph TB
    subgraph "Backend Development"
        CloneRepo["Clone Repository"] --> InstallPythonDeps["Install Python Dependencies"]
        InstallPythonDeps --> Migrations["Run Migrations<br>python manage.py makemigrations<br>python manage.py migrate"]
        Migrations --> RunBackend["Run Daphne Server<br>daphne -p 8008 greaterwms.asgi:application"]
    end
    
    subgraph "Frontend Development"
        InstallNodeDeps["Install NodeJS Dependencies<br>cd templates<br>yarn install"] --> ConfigURL["Configure Backend URL<br>templates/public/statics/baseurl.txt"]
        ConfigURL --> RunFrontend["Run Quasar Dev Server<br>quasar d"]
    end
    
    subgraph "Mobile App Development"
        InstallCordova["Install Cordova<br>npm install cordova -g"] --> InstallAppDeps["Install App Dependencies<br>cd app<br>yarn install"]
        InstallAppDeps --> RunMobile["Run Mobile Dev<br>quasar d -m cordova -T [platform]"]
    end
    
    RunBackend --> AccessAPI["Access API<br>baseurl + '/docs/'"]
    RunFrontend --> AccessWeb["Access Web UI<br>http://localhost:8080"]
```

Sources: [README.md:115-142]()

## Mobile App Development

For developing the mobile app:

```shell
npm install cordova -g
cd app
yarn install
quasar d -m cordova -T android  # For Android
quasar d -m cordova -T ios      # For iOS
```

The mobile app uses the following Cordova plugins:

- cordova-plugin-battery-status
- cordova-plugin-device
- phonegap-plugin-barcodescanner
- cordova-plugin-insomnia
- cordova-plugin-vibration
- cordova-plugin-dialogs
- ionic-plugin-keyboard
- cordova-plugin-splashscreen

Sources: [README.md:148-156](), [app/src-cordova/plugins/fetch.json:2-66]()

## Testing

### API Testing

The GreaterWMS system provides API documentation for testing the backend endpoints. Once the backend is running, you can access the API documentation at:

```
baseurl + '/docs/'
```

Use this interface to test API endpoints and verify functionality.

Sources: [README.md:137-141]()

### Component Testing

The testing process involves multiple components:

```mermaid
graph TD
    subgraph "Testing Components"
        API["API Testing"] --> Backend["Backend Functionality"]
        UI["UI Testing"] --> Frontend["Frontend Components"]
        Mobile["Mobile Testing"] --> Scanner["Scanner Functionality"]
        Integration["Integration Testing"] --> End2End["End-to-End Workflows"]
    end
    
    subgraph "Testing Tools"
        APIDoc["API Documentation Interface"] --> APITest["API Test Cases"]
        BrowserTest["Browser Testing"] --> UITest["UI Test Cases"]
        DeviceTest["Device Testing"] --> MobileTest["Mobile Test Cases"]
        WorkflowTest["Workflow Testing"] --> E2ETest["E2E Test Cases"]
    end
    
    Backend --> ASN["ASN Process"]
    Backend --> DN["DN Process"]
    Backend --> Stock["Stock Management"]
    Frontend --> WebUI["Web Interface"]
    Scanner --> Barcode["Barcode Scanning"]
    End2End --> Complete["Complete Business Process"]
```

### Manual Testing

Perform manual testing of:

1. Web interface functionality via browser
2. Mobile app operations on physical devices
3. Integration between components using real-world scenarios
4. Scanner functionality with actual barcodes

Sources: [README.md:137-141](), [app/src/layouts/MainLayout.vue:404-413]()

## Building for Production

### Frontend Production Build

To build the frontend for production:

```shell
cd templates
quasar build
```

This generates production files in `templates/dist/spa`.

Sources: [README.md:186-189](), [web_start.sh:4]()

### Mobile App Production Build

To build the mobile app for production:

```shell
cd app
quasar build -m android  # For Android
quasar build -m ios      # For iOS
```

Sources: [README.md:155-156]()

### Using Automated Build Scripts

The repository includes scripts to automate the build process:

- `backend_start.sh`: Runs migrations and starts the backend via Supervisor
- `web_start.sh`: Installs dependencies, builds and starts the frontend

### Production Build Architecture

```mermaid
graph TB
    subgraph "Build Components"
        BackendBuild["Backend Build"] --> DjangoApp["Django Application"]
        FrontendBuild["Frontend Build<br>quasar build"] --> SPA["Single Page Application<br>/dist/spa"]
        MobileBuild["Mobile Build<br>quasar build -m [platform]"] --> Android["Android App (.apks)"]
        MobileBuild --> iOS["iOS App (.ipa)"]
    end
    
    subgraph "Deployment Options"
        DockerDeploy["Docker Deployment"] --> DockerCompose["docker-compose.yml"]
        DockerCompose --> BackendContainer["Backend Container"]
        DockerCompose --> FrontendContainer["Frontend Container"]
        
        ServerDeploy["Server Deployment"] --> Supervisor["Supervisor Process Manager"]
        Supervisor --> DaphneServer["Daphne ASGI Server"]
        Nginx["Nginx Web Server"] --> StaticFiles["Static Files (SPA)"]
        Nginx --> APIProxy["API Proxy"]
        APIProxy --> DaphneServer
    end
    
    DjangoApp --> BackendContainer
    DjangoApp --> DaphneServer
    SPA --> FrontendContainer
    SPA --> StaticFiles
    Android --> AppDistribution["App Distribution"]
    iOS --> AppDistribution
```

Sources: [README.md:186-203](), [backend_start.sh:1-5](), [web_start.sh:1-6]()

## Deployment Options

### Docker Deployment

For Docker deployment:

```shell
cd GreaterWMS/
docker-compose up -d

# Configure the baseurl
# Edit templates/public/statics/baseurl.txt

docker-compose restart
```

Sources: [README.md:96-103]()

### Server Deployment

For production server deployment:

1. Configure Supervisor to manage the Daphne process
2. Configure Nginx as a reverse proxy
3. Set up SSL if needed (use HTTPS and WSS for secure deployments)

If the server has SSL enabled, use HTTPS and WSS. If SSL is not enabled, use HTTP and WS.

The frontend code needs to be rebuilt after any modification.

Sources: [README.md:192-203]()

## Deployment Environment Configuration

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Build as Build Process
    participant Docker as Docker Environment
    participant Server as Server Environment
    
    Dev->>Build: Prepare Frontend (quasar build)
    Dev->>Build: Prepare Backend (Django)
    Build->>Docker: Deploy with docker-compose.yml
    Docker-->>Dev: Docker containers running
    
    alt Server Deployment
        Build->>Server: Configure Supervisor
        Build->>Server: Configure Nginx
        Build->>Server: Deploy frontend files
        Build->>Server: Deploy backend application
        Server-->>Dev: Server running
    end
    
    Dev->>Docker: Configure baseurl.txt
    Dev->>Server: Configure SSL (if needed)
    Docker-->>Dev: Access system via browser
    Server-->>Dev: Access system via browser
```

Sources: [README.md:192-203](), [backend_start.sh:4]()

## Common Issues and Troubleshooting

- **Twisted Installation**: The Twisted package may be difficult to install in some environments. Research installation methods for your specific operating system if you encounter issues.
- **Baseurl Configuration**: Ensure the baseurl is correctly configured in `templates/public/statics/baseurl.txt` after deployment.
- **Mobile App Building**: Mobile app building requires proper setup of Cordova and related dependencies. Make sure your environment meets all requirements.

Sources: [README.md:88-89](), [README.md:98-102]()

## System Component Relationships

The following diagram shows the relationships between key components during the build and test process:

```mermaid
graph TD
    subgraph "Development Components"
        Backend["Backend (Django)"] -- "API" --> Frontend["Frontend (Vue/Quasar)"]
        Backend -- "API" --> MobileApp["Mobile App (Cordova)"]
        Database[(Database)] --> Backend
    end
    
    subgraph "Build Process"
        BackendSetup["Backend Setup<br>python manage.py migrate"] --> DaphneServer["daphne greaterwms.asgi:application"]
        FrontendSetup["Frontend Setup<br>yarn install"] --> QuasarDev["quasar d / quasar build"]
        MobileSetup["Mobile Setup<br>cordova + yarn"] --> QuasarMobile["quasar d/build -m cordova"]
    end
    
    subgraph "Testing Process"
        APITest["API Testing"] --> APIEndpoints["API Endpoints"]
        UITest["UI Testing"] --> WebInterface["Web Interface"]
        MobileTest["Mobile Testing"] --> ScannerApp["Scanner App"]
        IntegrationTest["Integration Testing"] --> WorkflowTest["Workflow Testing"]
    end
    
    Backend --> BackendSetup
    Frontend --> FrontendSetup
    MobileApp --> MobileSetup
    DaphneServer --> APITest
    QuasarDev --> UITest
    QuasarMobile --> MobileTest
    APIEndpoints --> IntegrationTest
    WebInterface --> IntegrationTest
    ScannerApp --> IntegrationTest
```

Sources: [README.md:21-26](), [README.md:118-124](), [README.md:126-135](), [README.md:148-156]()

This comprehensive guide provides all the necessary information to build and test GreaterWMS for both development and production environments.

Sources: [README.md:1-214](), [README_CN.md:1-218](), [README.en.md:1-215](), [README.zh-CN.md:1-217](), [backend_start.sh:1-5](), [web_start.sh:1-6]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [greaterwms/__init__.py](greaterwms/__init__.py)
- [templates/.gitignore](templates/.gitignore)
- [templates/src/index.template.html](templates/src/index.template.html)
- [templates/src/pages/driverlist/driver.vue](templates/src/pages/driverlist/driver.vue)
- [templates/src/pages/inbound/asnfinish.vue](templates/src/pages/inbound/asnfinish.vue)
- [templates/src/pages/inbound/inbound.vue](templates/src/pages/inbound/inbound.vue)
- [templates/src/pages/inbound/more.vue](templates/src/pages/inbound/more.vue)
- [templates/src/pages/inbound/predeliverystock.vue](templates/src/pages/inbound/predeliverystock.vue)
- [templates/src/pages/inbound/preloadstock.vue](templates/src/pages/inbound/preloadstock.vue)
- [templates/src/pages/inbound/presortstock.vue](templates/src/pages/inbound/presortstock.vue)
- [templates/src/pages/inbound/shortage.vue](templates/src/pages/inbound/shortage.vue)
- [templates/src/pages/inbound/sortstock.vue](templates/src/pages/inbound/sortstock.vue)
- [templates/src/router/index.js](templates/src/router/index.js)

</details>



## Purpose and Scope

This document provides guidelines and best practices for extending and customizing the GreaterWMS system. It covers how to add new functionality, modify existing features, integrate with external systems, and adapt the system to specific business requirements while maintaining compatibility with the core architecture. For deployment-related information, see [Deployment Guide](#6), and for development environment setup, see [Setting Up Development Environment](#5.1).

## Extension Architecture Overview

GreaterWMS is designed with extensibility in mind, following a modular architecture that separates concerns between the backend (Django), frontend (Vue.js/Quasar), and mobile applications (Cordova). The system can be extended at multiple levels, from adding new API endpoints to creating entirely new business modules.

### Extension Points Diagram

```mermaid
graph TB
    subgraph "Extension Points"
        BE["Backend Extensions"]
        FE["Frontend Extensions"]
        MA["Mobile App Extensions"]
        BL["Business Logic Extensions"]
        I18n["Internationalization Extensions"]
        INT["External Integrations"]
    end
    
    subgraph "Backend Layer"
        BE --> BE1["New Django Apps"]
        BE --> BE2["Custom Models"]
        BE --> BE3["API Endpoints"]
        BE --> BE4["Custom Serializers"]
        BE --> BE5["Business Logic"]
    end
    
    subgraph "Frontend Layer"
        FE --> FE1["New Pages"]
        FE --> FE2["Custom Components"]
        FE --> FE3["Route Extensions"]
        FE --> FE4["API Client Extensions"]
    end
    
    subgraph "Mobile Layer"
        MA --> MA1["Cordova Plugins"]
        MA --> MA2["Mobile UI Components"]
        MA --> MA3["Custom Scanner Logic"]
    end
    
    subgraph "Business Layer"
        BL --> BL1["Custom Workflows"]
        BL --> BL2["Business Rules"]
        BL --> BL3["Report Extensions"]
    end
    
    subgraph "Integration Layer"
        INT --> INT1["ERP Integration"]
        INT --> INT2["E-commerce Platforms"]
        INT --> INT3["Custom APIs"]
    end
    
    subgraph "i18n Layer"
        I18n --> I18n1["New Languages"]
        I18n --> I18n2["Custom Translations"]
    end
```

Sources: [templates/src/router/index.js](), [greaterwms/__init__.py]()

## Backend Extensions

The GreaterWMS backend is built on Django and Django REST Framework, making it highly extensible through Django's app-based architecture.

### Creating New Django Apps

To extend the backend with new functionality, you can create new Django apps that follow the existing pattern:

1. Create a new app directory in the project root
2. Implement models, serializers, views, and URLs
3. Register the app in Django settings
4. Create migrations for your models

### Model Extensions

You can extend existing models by:

1. Creating new models that relate to existing ones
2. Using Django's proxy models for behavior modifications
3. Adding custom managers or methods to existing models

### API Extension Pattern

```mermaid
graph LR
    subgraph "API Extension Flow"
        M["Models"] --> S["Serializers"]
        S --> V["ViewSets"]
        V --> U["URL Routing"]
        U --> A["API Endpoint"]
    end
    
    subgraph "Authentication"
        Auth["Authentication"]
        Perm["Permissions"]
        Auth --> V
        Perm --> V
    end
    
    subgraph "Documentation"
        Swagger["Swagger/OpenAPI"]
        A --> Swagger
    end
```

Sources: [templates/src/pages/inbound/sortstock.vue:156-177](), [templates/src/pages/inbound/asnfinish.vue:125-138]()

### REST API Extensions

The system uses Django REST Framework (DRF) for its API. To extend it:

1. Create serializers for your models
2. Implement ViewSets with appropriate methods
3. Register the ViewSets in your app's URLs
4. Link to the main URL configuration

## Frontend Extensions

The frontend uses Vue.js with Quasar Framework, organized in a modular fashion that can be extended with new components and pages.

### Page Structure and Extensions

The frontend follows a consistent pattern for pages and components:

```mermaid
graph TB
    subgraph "Frontend Extension Points"
        Router["Router/Routes"]
        Pages["Page Components"]
        Components["UI Components"]
        API["API Client"]
        Store["State Management"]
        I18n["i18n Translations"]
    end
    
    Router --> Routes["Add New Routes"]
    Pages --> PageExt["Create New Pages"]
    Components --> CompExt["Custom Components"]
    API --> APIExt["Extend API Client"]
    Store --> StoreExt["Add Store Modules"]
    I18n --> I18nExt["Add Translation Keys"]
    
    subgraph "Implementation Path"
        Routes --> PageExt
        PageExt --> CompExt
        PageExt --> APIExt
        PageExt --> StoreExt
        CompExt --> I18nExt
    end
```

Sources: [templates/src/router/index.js](), [templates/src/pages/inbound/inbound.vue]()

### Adding New Pages

To add a new page to the system:

1. Create a new Vue component in the appropriate directory under `templates/src/pages/`
2. Register the component in the router configuration
3. Link to other components as necessary

A typical page component follows this structure, as seen in existing components like `sortstock.vue`:

- Template section with UI definition
- Script section with component logic
- Data properties and methods
- Lifecycle hooks (created, mounted, etc.)
- API calls using the axios_request module

### Component Extension Pattern

For extending or creating new components:

1. Follow the existing pattern of using Quasar components
2. Implement proper i18n support
3. Use the authentication and API request patterns
4. Implement responsive design considerations

## Business Logic Extensions

Business logic in GreaterWMS can be extended at multiple levels, from adding new workflow states to creating entirely new business modules.

### Workflow Extensions

```mermaid
graph LR
    subgraph "Inbound Process Extensions"
        A1["Create ASN"] --> A2["Pre-Delivery"]
        A2 --> A3["Pre-Load"]
        A3 --> A4["Pre-Sort"]
        A4 --> A5["Sorting"]
        A5 --> A6["ASN Finished"]
        
        A3 -.-> AX1["Custom State 1"]
        AX1 -.-> A4
        
        A5 -.-> AX2["Custom State 2"]
        AX2 -.-> A6
    end
    
    subgraph "Outbound Process Extensions"
        B1["Create DN"] --> B2["Confirm Order"]
        B2 --> B3["Generate Picking List"]
        B3 --> B4["Picking"]
        B4 --> B5["Shipping"]
        B5 --> B6["Delivery"]
        
        B3 -.-> BX1["Custom Picking Logic"]
        BX1 -.-> B4
        
        B5 -.-> BX2["Custom Shipping State"]
        BX2 -.-> B6
    end
```

Sources: [templates/src/pages/inbound/sortstock.vue](), [templates/src/pages/inbound/asnfinish.vue](), [templates/src/pages/inbound/predeliverystock.vue](), [templates/src/pages/inbound/preloadstock.vue](), [templates/src/pages/inbound/presortstock.vue]()

### Business Module Integration

To add a new business module:

1. Create the necessary backend models and APIs
2. Implement the frontend pages and components
3. Define the workflow states and transitions
4. Link to existing modules as needed

### Example: Module Structure

| Component Type | Required Files | Purpose |
|----------------|----------------|---------|
| Backend Models | models.py | Data structure definitions |
| Serializers | serializers.py | API data transformation |
| ViewSets | views.py | API endpoints and business logic |
| URL Configuration | urls.py | API routing |
| Frontend Page | modulename.vue | Main module page |
| List Component | list.vue | Data listing component |
| Detail Component | detail.vue | Item detail component |
| Form Component | form.vue | Data entry component |

## Internationalization Extensions

GreaterWMS supports multiple languages, and you can extend this support by adding new languages or customizing existing translations.

### Adding New Languages

To add a new language:

1. Create new translation files in the frontend
2. Add backend translation support if needed
3. Register the language in the i18n configuration

### Frontend Translations Structure

```mermaid
graph TB
    subgraph "i18n Extension Process"
        I18n["i18n Plugin"] --> LangFiles["Language Files"]
        LangFiles --> Components["Component Usage"]
        
        NewLang["New Language File"] -.-> LangFiles
        CustomTrans["Custom Translations"] -.-> LangFiles
    end
    
    subgraph "Implementation Details"
        NewLang --> Step1["Create Language JSON"]
        Step1 --> Step2["Register in i18n Config"]
        Step2 --> Step3["Add Language Selector"]
        
        CustomTrans --> StepA["Identify Translation Keys"]
        StepA --> StepB["Add Custom Translations"]
        StepB --> StepC["Test in Components"]
    end
```

Sources: [greaterwms/__init__.py:25-65]()

## Mobile App Extensions

The mobile app uses Cordova with the Quasar framework and can be extended with custom components and native plugins.

### Mobile Extension Points

```mermaid
graph TB
    subgraph "Mobile Extension Areas"
        UI["Mobile UI"]
        Scanner["Scanner Logic"]
        Plugins["Native Plugins"]
        Offline["Offline Functionality"]
    end
    
    UI --> UIComp["Custom UI Components"]
    UI --> UIScreens["New Screens"]
    
    Scanner --> ScanLogic["Custom Scanning Logic"]
    Scanner --> ScanProcess["Processing Workflows"]
    
    Plugins --> PlugNew["Add New Plugins"]
    Plugins --> PlugCustom["Customize Existing Plugins"]
    
    Offline --> OfflineData["Local Data Storage"]
    Offline --> OfflineSync["Sync Mechanisms"]
```

Sources: [templates/src/pages/driverlist/driver.vue]()

### Mobile UI Extensions

To extend the mobile UI:

1. Create new mobile-specific Vue components
2. Optimize for touch interfaces and mobile screens
3. Use Quasar's mobile components and directives
4. Implement offline-first functionality where appropriate

## Integration with External Systems

GreaterWMS can be integrated with external systems through its API or by implementing custom integration points.

### Integration Patterns

```mermaid
graph TB
    subgraph "GreaterWMS"
        API["REST API"]
        Hook["Extension Hooks"]
        Queue["Message Queue"]
    end
    
    subgraph "External Systems"
        ERP["ERP System"]
        Ecom["E-commerce Platform"]
        CRM["CRM System"]
        Custom["Custom Systems"]
    end
    
    API --> ERP
    API --> Ecom
    Hook --> CRM
    Queue --> Custom
    
    subgraph "Integration Methods"
        Direct["Direct API Calls"]
        Webhook["Webhooks"]
        Batch["Batch Processing"]
        RealTime["Real-time Sync"]
    end
    
    Direct -.-> API
    Webhook -.-> Hook
    Batch -.-> Queue
    RealTime -.-> API
```

### API Integration

For API integration:

1. Use the existing REST API endpoints
2. Implement authentication and authorization
3. Handle pagination and filtering
4. Consider rate limiting and performance

## Best Practices for Extensions

When extending GreaterWMS, follow these best practices:

1. **Maintainability**: Follow the existing code structure and patterns
2. **Backwards Compatibility**: Ensure extensions don't break existing functionality
3. **Performance**: Consider the impact of extensions on system performance
4. **Security**: Implement proper authentication and authorization
5. **Testing**: Write tests for your extensions
6. **Documentation**: Document your extensions thoroughly

### Extension Checklist

| Consideration | Description | Priority |
|---------------|-------------|----------|
| Architecture | Follow the existing architecture patterns | High |
| Code Style | Maintain consistent code style | Medium |
| Performance | Optimize queries and operations | High |
| Security | Implement proper access controls | High |
| Testing | Write unit and integration tests | High |
| Documentation | Document the extension clearly | Medium |
| Versioning | Consider version compatibility | Medium |
| Deployment | Plan for deployment changes | Medium |

## Conclusion

GreaterWMS provides a flexible architecture that can be extended in various ways to meet specific business requirements. By following the patterns and practices outlined in this document, you can extend the system while maintaining compatibility with the core components and future updates.

For more information on specific aspects of the system, refer to the other documentation sections, particularly [Backend System](#2) and [Frontend System](#3).

---

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides comprehensive instructions for deploying the GreaterWMS system in various environments. It covers Docker-based deployment, traditional server deployment with Nginx and Supervisor, and mobile application deployment. For information about development environment setup, refer to [Setting Up Development Environment](#5.1).

## Prerequisites

Before deploying GreaterWMS, ensure you have the following requirements installed:

| Component | Required Version |
|-----------|------------------|
| Python    | 3.8.10           |
| Django    | 4.1.2            |
| Node.js   | 14.19.3          |
| Quasar CLI | 1.2.1           |
| Vue       | 2.6.0            |

Sources: [README.md:21-26]()

## Deployment Options Overview

```mermaid
graph TB
    subgraph "Deployment Methods"
        Docker["Docker Deployment"]
        Server["Server Deployment<br>with Nginx & Supervisor"]
        Mobile["Mobile App Deployment"]
    end
    
    subgraph "System Components"
        Backend["Django Backend<br>Daphne ASGI"]
        Frontend["Vue.js/Quasar<br>Frontend"]
        MobileApp["Cordova Mobile App"]
    end
    
    Docker --> Backend
    Docker --> Frontend
    Server --> Backend
    Server --> Frontend
    Mobile --> MobileApp
    
    MobileApp --> Backend
```

Sources: [README.md:96-103](), [README.md:192-204]()

## Docker Deployment

Docker provides the simplest way to deploy GreaterWMS with minimum configuration. The system uses two containers: one for the backend and one for the frontend.

### Setting Up with Docker Compose

1. Clone the repository:
   ```shell
   git clone https://github.com/GreaterWMS/GreaterWMS.git
   ```

2. Navigate to the project directory:
   ```shell
   cd GreaterWMS/
   ```

3. Launch the containers:
   ```shell
   docker-compose up -d
   ```

4. Update the BaseURL configuration:
   ```shell
   # Edit this file to point to your server
   # templates/public/statics/baseurl.txt
   ```

5. Restart the containers to apply changes:
   ```shell
   docker-compose restart
   ```

Sources: [README.md:96-103](), [docker-compose.yml:1-41]()

### Docker Deployment Architecture

```mermaid
graph TB
    subgraph "Docker Compose Environment"
        FrontContainer["Frontend Container<br>greaterwms_front<br>Port 8080"]
        BackContainer["Backend Container<br>greaterwms_backend<br>Port 8008"]
    end
    
    subgraph "Shared Volumes"
        TemplatesVolume["./templates:/GreaterWMS/templates"]
        RootVolume["./:/GreaterWMS/"]
    end
    
    subgraph "Network"
        BasicNet["basic network"]
    end
    
    Client["Client Browser/App"] --> FrontContainer
    FrontContainer --> BackContainer
    
    FrontContainer --- BasicNet
    BackContainer --- BasicNet
    
    TemplatesVolume --> FrontContainer
    RootVolume --> BackContainer
```

Sources: [docker-compose.yml:1-41](), [Dockerfile:1-42]()

### Docker Compose Configuration Details

The `docker-compose.yml` file defines two services:

1. **Frontend (greaterwms_front)**:
   - Uses the `greaterwms/greaterwms:front` image
   - Exposes port 8080
   - Mounts the templates directory for web content
   - Depends on the backend service

2. **Backend (greaterwms_backend)**:
   - Uses the `greaterwms/greaterwms:backend` image
   - Exposes port 8008
   - Mounts the entire project directory
   - Configured with Supervisor for process management

Sources: [docker-compose.yml:4-40]()

## Server Deployment

For production environments, a traditional server deployment provides more control and better performance.

### Backend Deployment with Supervisor

Supervisor ensures the Daphne ASGI server runs continuously and restarts automatically if it crashes.

1. Install Supervisor:
   ```shell
   apt-get install supervisor
   ```

2. Create a Supervisor configuration file for GreaterWMS:
   ```ini
   [program:greaterwms]
   command=daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
   directory=/path/to/GreaterWMS
   autostart=true
   autorestart=true
   stderr_logfile=/var/log/greaterwms.err.log
   stdout_logfile=/var/log/greaterwms.out.log
   ```

3. Update Supervisor to apply the configuration:
   ```shell
   supervisorctl reread
   supervisorctl update
   ```

Sources: [README.md:195-197]()

### Frontend Deployment

1. Build the frontend for production:
   ```shell
   cd templates
   quasar build
   ```

2. This creates optimized production files in `templates/dist/spa/` directory.

Sources: [README.md:186-189]()

### Nginx Configuration

Nginx serves static frontend files and proxies API requests to the backend:

1. Install Nginx:
   ```shell
   apt-get install nginx
   ```

2. Create a Nginx configuration file for GreaterWMS:

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # Frontend static files
       location / {
           root /path/to/GreaterWMS/templates/dist/spa;
           try_files $uri $uri/ /index.html;
       }
       
       # Backend API proxy
       location /api/ {
           proxy_pass http://localhost:8008;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       # WebSocket proxy
       location /ws/ {
           proxy_pass http://localhost:8008;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

3. Enable and restart Nginx:
   ```shell
   ln -s /etc/nginx/sites-available/greaterwms /etc/nginx/sites-enabled/
   nginx -t
   systemctl restart nginx
   ```

Sources: [README.md:198-200]()

### SSL Configuration

For secure deployments, configure SSL in your Nginx configuration:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;
    
    # Frontend static files
    location / {
        root /path/to/GreaterWMS/templates/dist/spa;
        try_files $uri $uri/ /index.html;
    }
    
    # Backend API proxy
    location /api/ {
        proxy_pass http://localhost:8008;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # WebSocket proxy
    location /ws/ {
        proxy_pass http://localhost:8008;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$host$request_uri;
}
```

**Important**: When using SSL, update the BaseURL in `templates/public/statics/baseurl.txt` to use HTTPS protocol.

Sources: [README.md:201-204]()

### Server Deployment Architecture

```mermaid
graph TB
    subgraph "Server Components"
        Nginx["Nginx Web Server"]
        Supervisor["Supervisor"]
        DaphneServer["Daphne ASGI Server"]
        StaticFiles["Frontend Static Files<br>/templates/dist/spa"]
        MediaFiles["Media Files"]
    end
    
    subgraph "Request Types"
        HTTPRequest["HTTP/HTTPS Requests"]
        WSRequest["WebSocket Requests"]
        APIRequest["API Requests"]
    end
    
    Client["Client"] --> HTTPRequest
    Client --> WSRequest
    Client --> APIRequest
    
    HTTPRequest --> Nginx
    WSRequest --> Nginx
    APIRequest --> Nginx
    
    Nginx --> StaticFiles
    Nginx --> MediaFiles
    Nginx --> DaphneServer
    
    Supervisor --> DaphneServer
```

Sources: [README.md:194-200]()

## Mobile App Deployment

GreaterWMS includes a companion mobile app built with Cordova for both Android and iOS platforms.

### Building the Mobile App from Source

1. Install Cordova globally:
   ```shell
   npm install cordova -g
   ```

2. Navigate to the app directory and install dependencies:
   ```shell
   cd app
   yarn install
   ```

3. For development environment:
   ```shell
   # For Android
   quasar d -m cordova -T android
   
   # For iOS
   quasar d -m cordova -T ios
   ```

4. For production builds:
   ```shell
   # For Android
   quasar build -m android
   
   # For iOS
   quasar build -m ios
   ```

Sources: [README.md:148-157]()

### Using Pre-built Mobile Apps

If you prefer not to build the app yourself, you can use the pre-built versions:

- **iOS**: Available on the [App Store](https://apps.apple.com/gb/app/intelligent-warehousing-gwms/id6444078526)
- **Android**: Download [GWMS.apks](https://production.56yhz.com/media/GWMS.apks)

For Android, you'll need to install the Split APKs Installer (SAI) to install the .apks file.

Sources: [README.md:160-180]()

### Mobile App Architecture

The mobile app is built with Cordova and leverages several plugins for native functionality:

```mermaid
graph TB
    subgraph "Mobile App Architecture"
        Cordova["Cordova Container"]
        Quasar["Quasar Framework"]
        
        subgraph "Native Plugins"
            BarcodeScanner["phonegap-plugin-barcodescanner"]
            Device["cordova-plugin-device"]
            Insomnia["cordova-plugin-insomnia"]
            Battery["cordova-plugin-battery-status"]
            Vibration["cordova-plugin-vibration"]
            Dialogs["cordova-plugin-dialogs"]
            Keyboard["ionic-plugin-keyboard"]
            Splash["cordova-plugin-splashscreen"]
        end
        
        subgraph "UI Components"
            MainLayout["MainLayout.vue"]
            ScanModule["Scanning Module"]
            LoginModule["Authentication Module"]
            SettingsModule["Settings Module"]
        end
    end
    
    Cordova --> Quasar
    Cordova --> BarcodeScanner
    Cordova --> Device
    Cordova --> Insomnia
    Cordova --> Battery
    Cordova --> Vibration
    Cordova --> Dialogs
    Cordova --> Keyboard
    Cordova --> Splash
    
    Quasar --> MainLayout
    MainLayout --> ScanModule
    MainLayout --> LoginModule
    MainLayout --> SettingsModule
    
    BarcodeScanner --> ScanModule
```

Sources: [app/src-cordova/plugins/fetch.json:1-66](), [app/src/layouts/MainLayout.vue:1-500]()

### Mobile App Configuration

After installing the mobile app, you need to configure it to connect to your GreaterWMS server:

1. Launch the app
2. Navigate to Settings
3. Enter your server URL
4. Save the configuration

Sources: [app/src/layouts/MainLayout.vue:235-241]()

## Post-Deployment Configuration

### BaseURL Configuration

The most crucial post-deployment step is configuring the correct BaseURL for API requests:

1. Edit the file at `templates/public/statics/baseurl.txt`
2. Set the URL to your server address (including protocol)
3. If using SSL, use `https://` protocol
4. Restart services to apply changes

Sources: [README.md:134-135]()

### Accessing API Documentation

After deployment, you can access the API documentation at:
```
{baseurl}/docs/
```

Sources: [README.md:137-141]()

### Protocol Considerations

If your server has SSL enabled:
- Use HTTPS for web requests
- Use WSS for WebSocket connections

If SSL is not enabled:
- Use HTTP for web requests
- Use WS for WebSocket connections

Sources: [README.md:201-204]()

## Troubleshooting

### Common Issues

1. **Container Startup Failures**:
   - Check logs with `docker logs greaterwms_backend`
   - Verify volume permissions are correct

2. **Connection Issues**:
   - Ensure ports 8008 and 8080 are open in your firewall
   - Check that the BaseURL is correctly configured

3. **WebSocket Connection Failures**:
   - Verify Nginx is properly configured for WebSocket proxying
   - Ensure protocol matches (WSS with HTTPS, WS with HTTP)

4. **Mobile App Connection Problems**:
   - Confirm the server URL is accessible from the device
   - Check for network restrictions on the mobile device

Sources: [README.md:96-103](), [README.md:201-204]()

## Deployment Checklist

| Step | Description | Status |
|------|-------------|--------|
| 1 | Install prerequisites | □ |
| 2 | Choose deployment method (Docker/Server) | □ |
| 3 | Clone repository | □ |
| 4 | Configure environment | □ |
| 5 | Deploy backend | □ |
| 6 | Deploy frontend | □ |
| 7 | Configure BaseURL | □ |
| 8 | Set up SSL (if needed) | □ |
| 9 | Deploy mobile app (optional) | □ |
| 10 | Verify deployment | □ |

Sources: [README.md:81-90](), [README.md:116-135](), [README.md:192-204]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [backend_start.sh](backend_start.sh)
- [docker-compose.yml](docker-compose.yml)
- [web_start.sh](web_start.sh)

</details>



This page provides instructions for deploying the GreaterWMS system using Docker and Docker Compose. Docker containerization offers a simplified deployment method that ensures consistent environments across different installations.

For information about traditional server deployment, see [Server Configuration](#6.2). For details on deploying the mobile application, see [Mobile App Deployment](#6.3).

## Docker Architecture Overview

The GreaterWMS Docker deployment consists of two primary containers that work together to provide a complete warehouse management solution:

```mermaid
graph TD
    subgraph "Docker Environment"
        DockerCompose["Docker Compose"]
        Network["Docker Network: basic"]
        
        subgraph "Frontend Container: greaterwms_front"
            FrontImage["greaterwms/greaterwms:front"]
            Quasar["Quasar Server"]
            WebStartSh["web_start.sh"]
        end
        
        subgraph "Backend Container: greaterwms_backend"
            BackImage["greaterwms/greaterwms:backend"]
            Supervisor["Supervisor"]
            Daphne["Daphne ASGI Server"]
            Django["Django Application"]
            BackendStartSh["backend_start.sh"]
        end
        
        DockerCompose --> FrontImage
        DockerCompose --> BackImage
        
        WebStartSh --> Quasar
        
        BackendStartSh --> Supervisor
        Supervisor --> Daphne
        Daphne --> Django
        
        FrontImage --> Network
        BackImage --> Network
        
        FrontImage --> |"Port 8080:8080"| ExternalFront["External Port 8080"]
        BackImage --> |"Port 8008:8008"| ExternalBack["External Port 8008"]
    end
    
    Client["Client Browser/App"] --> ExternalFront
    APIRequests["API Requests"] --> ExternalBack
```

Sources: [docker-compose.yml:1-41](), [Dockerfile:1-42]()

## Prerequisites

Before deploying GreaterWMS with Docker, ensure you have:

1. Docker Engine (19.03.0 or higher)
2. Docker Compose (1.27.0 or higher - compatible with Compose file version 3.9)
3. Git (to clone the repository)
4. Minimum 2GB RAM and 10GB disk space

## Deployment Steps

### 1. Clone the Repository

```bash
git clone https://github.com/GreaterWMS/GreaterWMS.git
cd GreaterWMS
```

### 2. Start the Docker Containers

The repository includes a pre-configured `docker-compose.yml` file that pulls official GreaterWMS Docker images:

```bash
docker-compose up -d
```

This command:
- Pulls the required Docker images (`greaterwms/greaterwms:backend` and `greaterwms/greaterwms:front`)
- Creates and configures the necessary containers
- Starts the services in detached mode

Sources: [docker-compose.yml:5-22](), [docker-compose.yml:23-40]()

### 3. Access the Application

Once the containers are running:
- Frontend web interface: `http://localhost:8080`
- Backend API: `http://localhost:8008/docs/`

## Container Details

```mermaid
graph TB
    subgraph "Containers and Initialization"
        subgraph "Frontend Container"
            FrontInit["web_start.sh"]-->|"1. Change directory"| FrontCD["cd /GreaterWMS/templates"]
            FrontCD-->|"2. Install dependencies"| FrontYarn["yarn install --force"]
            FrontYarn-->|"3. Build application"| FrontBuild["quasar build"]
            FrontBuild-->|"4. Start dev server"| FrontServe["quasar d"]
        end
        
        subgraph "Backend Container"
            BackInit["backend_start.sh"]-->|"1. Run migrations"| BackMigrate1["python3 manage.py makemigrations"]
            BackMigrate1-->|"2. Apply migrations"| BackMigrate2["python3 manage.py migrate"]
            BackMigrate2-->|"3. Start process manager"| BackSuper["supervisord -c /etc/supervisor/supervisord.conf"]
        end
    end
```

Sources: [web_start.sh:1-6](), [backend_start.sh:1-5]()

### Backend Container

- Based on Python 3.8.10-slim
- Runs Django with Daphne ASGI server managed by Supervisor
- Performs database migrations during startup
- Exposes port 8008 for API requests
- Mounts the entire project directory for persistence

Sources: [Dockerfile:1-25](), [docker-compose.yml:23-40]()

### Frontend Container

- Based on Node.js 14.19.3
- Uses Yarn and Quasar CLI
- Builds and serves the Vue.js/Quasar frontend
- Exposes port 8080 for web access
- Mounts the templates directory for persistent frontend code

Sources: [Dockerfile:27-42](), [docker-compose.yml:5-22]()

## Volume Configuration

The Docker Compose setup includes several volume mounts to ensure data persistence and proper configuration:

| Container | Host Path | Container Path | Purpose |
|-----------|-----------|----------------|---------|
| frontend | `./templates` | `/GreaterWMS/templates` | Frontend code and assets |
| frontend | `./web_start.sh` | `/GreaterWMS/templates/web_start.sh` | Frontend startup script |
| backend | `./` | `/GreaterWMS/` | Entire project directory |
| backend | `./supervisord.conf` | `/etc/supervisor/supervisord.conf` | Supervisor configuration |

Sources: [docker-compose.yml:18-20](), [docker-compose.yml:32-34]()

## Custom Deployment Options

### Building Custom Images

The default deployment uses pre-built images, but you can build custom images by uncommenting the build sections in `docker-compose.yml`:

```yaml
front:
  build:
    context: ./
    dockerfile: Dockerfile
    target: front
  # rest of configuration...

backend:
  build:
    context: ./
    dockerfile: Dockerfile
    target: backend
  # rest of configuration...
```

After modifying, run:

```bash
docker-compose build
docker-compose up -d
```

Sources: [docker-compose.yml:5-9](), [docker-compose.yml:23-27]()

### Environment Variables

You can customize the backend service behavior by adding environment variables to the `docker-compose.yml` file:

```yaml
backend:
  # other configuration...
  environment:
    PYTHONUNBUFFERED: 1
    # Add custom environment variables here
```

Sources: [docker-compose.yml:37-38]()

## Troubleshooting

### Common Issues

1. **Container fails to start**:
   - Check container logs: `docker-compose logs frontend` or `docker-compose logs backend`
   - Verify port availability (8080 and 8008 must be free)

2. **Database migration errors**:
   - Check backend logs: `docker-compose logs backend`
   - Manually run migrations:
     ```bash
     docker-compose exec backend python manage.py migrate
     ```

3. **Frontend build failures**:
   - Check frontend logs: `docker-compose logs frontend`
   - Rebuild the frontend:
     ```bash
     docker-compose exec frontend yarn install
     docker-compose exec frontend quasar build
     ```

### Docker Commands Reference

| Command | Purpose |
|---------|---------|
| `docker-compose up -d` | Start all containers in detached mode |
| `docker-compose down` | Stop and remove all containers |
| `docker-compose logs -f` | View logs from all containers |
| `docker-compose logs backend` | View backend container logs |
| `docker-compose logs frontend` | View frontend container logs |
| `docker-compose restart` | Restart all containers |
| `docker-compose exec backend bash` | Access backend container shell |
| `docker-compose exec frontend bash` | Access frontend container shell |

## Production Considerations

For production deployment, consider:

1. Using a reverse proxy (like Nginx) in front of the containers
2. Configuring SSL/TLS for secure communication
3. Setting up proper database backups
4. Using Docker volumes for persistent data storage
5. Configuring container restart policies

For more advanced server configuration details, see [Server Configuration](#6.2).

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [greaterwms/asgi.py](greaterwms/asgi.py)
- [nginx.conf](nginx.conf)
- [supervisord.conf](supervisord.conf)

</details>



This document details the process of configuring a production server environment for the GreaterWMS system. It covers Nginx web server setup, process management with Supervisor, and ASGI application configuration. For Docker-based deployment information, see [Docker Deployment](#6.1).

## Server Architecture

The following diagram illustrates the server architecture for a production GreaterWMS deployment:

```mermaid
graph TB
    Client["Client Browser/App"]
    
    subgraph "Server Environment"
        Nginx["Nginx Web Server"]
        Supervisor["Supervisor Process Manager"]
        Daphne["Daphne ASGI Server"]
        Django["Django Application"]
        Static["Static Files (/static/)"]
        Media["Media Files (/media/)"]
    end
    
    Client --> Nginx
    Nginx -->|"HTTP/HTTPS Requests"| Daphne
    Nginx -->|"WebSocket Requests (/websocket/)"| Daphne
    Nginx -->|"Static Content"| Static
    Nginx -->|"Media Content"| Media
    Supervisor -->|"Process Management"| Daphne
    Daphne --> Django
```

Sources: [nginx.conf](), [supervisord.conf](), [greaterwms/asgi.py]()

## Server Requirements

A production server for GreaterWMS should meet the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (Ubuntu/CentOS recommended) |
| Python | 3.8+ |
| Web Server | Nginx |
| Process Manager | Supervisor |
| ASGI Server | Daphne |
| SSL Certificate | Required for HTTPS |
| Memory | Min 2GB RAM (4GB+ recommended) |
| Storage | Min 20GB (depends on data volume) |

## Nginx Configuration

Nginx serves as the front-facing web server and reverse proxy for GreaterWMS, handling client requests, serving static files, and forwarding dynamic requests to the Daphne ASGI server.

### Key Nginx Components

```mermaid
graph TD
    subgraph "Nginx Configuration Structure"
        BaseConfig["Base Configuration"]
        ProxySettings["Proxy Settings"]
        VirtualHosts["Virtual Hosts"]
        LocationBlocks["Location Blocks"]
    end
    
    BaseConfig --> ProxySettings
    BaseConfig --> VirtualHosts
    VirtualHosts --> LocationBlocks
    
    subgraph "Location Blocks"
        Root["/ (Main Application)"]
        WebSocket["/websocket/ (WebSocket)"]
        Static["/static/ (Static Files)"]
        Media["/media/ (Media Files)"]
    end
```

Sources: [nginx.conf]()

### Base Configuration

The base Nginx configuration includes worker processes, connections, and general HTTP settings:

```
user root;
worker_processes auto;

events {
    worker_connections 1024;
}

http {
    include mime.types;
    default_type application/octet-stream;
    sendfile on;
    
    # Additional HTTP settings...
}
```

Sources: [nginx.conf:2-13]()

### Compression and Proxy Settings

Nginx is configured with compression and proxy settings for optimal performance:

```
# Gzip compression settings
gzip on;
gzip_min_length 1k;
gzip_comp_level 4;
gzip_types text/plain application/javascript application/x-javascript text/javascript text/xml text/css;
gzip_disable "MSIE [1-6]\.";
gzip_vary on;

# Proxy settings
proxy_redirect off;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
client_max_body_size 75M;
```

Sources: [nginx.conf:14-24]()

### Upstream Configuration

The upstream block defines the backend Daphne server:

```
upstream GreaterWMS {
    server 127.0.0.1:8008;
}
```

Sources: [nginx.conf:38-40]()

### HTTP to HTTPS Redirection

The HTTP server block redirects all traffic to HTTPS:

```
server {
    listen 80;
    server_name {{ Domain Name }};
    rewrite ^(.*)$ https://{{ Domain Name }}$1;
}
```

Sources: [nginx.conf:41-46]()

### HTTPS Server Configuration

The HTTPS server block includes SSL configuration and location blocks:

```
server {
    listen 443 ssl;
    server_name {{ Domain Name }};
    root /path/to/GreaterWMS;
    
    # SSL configuration
    ssl_certificate /path/to/GreaterWMS.pem;
    ssl_certificate_key /path/to/GreaterWMS.key;
    ssl_session_timeout 5m;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE:ECDH:AES:HIGH:!NULL:!aNULL:!MD5:!ADH:!RC4;
    ssl_protocols TLSv1 TLSv1.1 TLSv1.2;
    ssl_prefer_server_ciphers on;
    
    # Logging
    access_log off;
    error_log /path/to/GreaterWMS/greaterwms-error.log error;
    
    # Location blocks...
}
```

Sources: [nginx.conf:48-68]()

### Location Blocks

Location blocks route different URL paths:

1. **WebSocket Location**:
   ```
   location /websocket/ {
       proxy_pass http://GreaterWMS/;
       proxy_read_timeout 60s;
       proxy_set_header Host $host;
       proxy_set_header X-Real_IP $remote_addr;
       proxy_set_header X-Forwarded-for $remote_addr;
       proxy_http_version 1.1;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection 'Upgrade';
   }
   ```

2. **Main Application Location**:
   ```
   location / {
       proxy_redirect off;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       proxy_pass http://127.0.0.1:8008/;
   }
   ```

3. **Static Files Location**:
   ```
   location /static/ {
       alias /path/to/GreaterWMS/static_new/;
   }
   ```

4. **Media Files Location**:
   ```
   location /media/ {
       alias /path/to/GreaterWMS/media/;
   }
   ```

Sources: [nginx.conf:70-95]()

## Supervisor Configuration

Supervisor manages the Daphne ASGI server process, ensuring it starts automatically and restarts if it crashes.

### Supervisor Process Flow

```mermaid
graph TB
    Supervisord["supervisord (Main Process)"]
    GreaterWMS["greaterwms (Program)"]
    Daphne["Daphne ASGI Server"]
    Django["Django Application"]
    
    Supervisord -->|"manages"| GreaterWMS
    GreaterWMS -->|"runs"| Daphne
    Daphne -->|"serves"| Django
```

Sources: [supervisord.conf]()

### Base Configuration

The basic Supervisor configuration includes socket settings and process management:

```
[unix_http_server]
file=/var/run/supervisor.sock
chmod=0700

[supervisord]
logfile=/var/log/supervisor/supervisord.log
pidfile=/var/run/supervisord.pid
childlogdir=/var/log/supervisor
nodaemon=true

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface

[supervisorctl]
serverurl=unix:///var/run/supervisor.sock
```

Sources: [supervisord.conf:3-20]()

### GreaterWMS Program Configuration

Configure Supervisor to manage the Daphne ASGI server for GreaterWMS:

```
[program:greaterwms]
directory=/GreaterWMS/
user=root
command=daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
autostart=true
autorestart=true
startsecs=0
stopwaitsecs=0
stdout_logfile=/GreaterWMS/greaterwms_server_access.log
stderr_logfile=/GreaterWMS/greaterwms_server_err.log
redirect_stderr=true
```

Sources: [supervisord.conf:28-38]()

## ASGI Application Configuration

The ASGI application is configured in the `greaterwms/asgi.py` file to handle both HTTP and WebSocket requests.

### ASGI Request Flow

```mermaid
graph LR
    Request["Client Request"]
    Router["ASGI application()"]
    HTTP["HTTP Handler"]
    WS["WebSocket Handler"]
    Django["Django Application"]
    WebSocket["WebSocket Application"]
    
    Request --> Router
    Router -->|"scope['type'] in ['http', 'https']"| HTTP
    Router -->|"scope['type'] in ['websocket']"| WS
    HTTP --> Django
    WS --> WebSocket
```

Sources: [greaterwms/asgi.py]()

### ASGI Implementation

The ASGI implementation is defined in `asgi.py`:

```python
import os
from django.core.asgi import get_asgi_application
from utils.websocket import websocket_application
from asgihandler.core import ASGIHandler

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greaterwms.settings')

http_application = get_asgi_application()

async def application(scope, receive, send):
    if scope['type'] in ['http', 'https']:
        ASGIHandler.asgi_get_handler(scope)
        await http_application(scope, receive, send)
    elif scope['type'] in ['websocket']:
        await websocket_application(scope, receive, send)
    else:
        raise Exception('Unknown Type' + scope['type'])
```

Sources: [greaterwms/asgi.py:1-18]()

## Deployment Process

Here's a step-by-step process for configuring a production server:

1. **Install Required Packages**:
   ```bash
   # Ubuntu/Debian
   apt-get update
   apt-get install -y nginx supervisor python3 python3-pip python3-venv
   ```

2. **Configure Nginx**:
   - Create/modify configuration at `/etc/nginx/nginx.conf`
   - Replace placeholder values:
     - `{{ Domain Name }}` with your actual domain
     - `/path/to/GreaterWMS` with your installation path
     - SSL certificate paths
   - Test and reload:
     ```bash
     nginx -t
     systemctl reload nginx
     ```

3. **Configure Supervisor**:
   - Create a configuration file at `/etc/supervisor/conf.d/greaterwms.conf`
   - Update paths to match your installation
   - Load the configuration:
     ```bash
     supervisorctl reread
     supervisorctl update
     ```

4. **Set Up SSL Certificate**:
   - Obtain SSL certificate (e.g., Let's Encrypt)
   - Update certificate paths in Nginx configuration

5. **Configure Application Settings**:
   - Set appropriate environment variables
   - Configure database connection
   - Set debug mode to False for production

6. **Start Services**:
   ```bash
   systemctl start nginx
   systemctl start supervisor
   ```

7. **Verify Deployment**:
   - Check Supervisor process status:
     ```bash
     supervisorctl status greaterwms
     ```
   - Test accessing the application via the domain name

## Troubleshooting

Common server configuration issues and solutions:

| Issue | Solution |
|-------|----------|
| 502 Bad Gateway | Check if Daphne is running: `supervisorctl status greaterwms` |
| Static files not loading | Verify paths in Nginx config and file permissions |
| WebSocket connection fails | Check WebSocket location configuration and headers |
| SSL certificate errors | Validate certificate paths and renewal status |
| Permission denied errors | Check directory/file permissions and user access |

## Security Recommendations

1. **Use a non-root user**: Update the Supervisor configuration to run the application as a dedicated user instead of root

2. **Regular updates**: Keep the system and application dependencies updated

3. **Firewall configuration**: Configure a firewall to allow only necessary ports (80, 443)

4. **Strong SSL settings**: Use modern SSL protocols and ciphers

5. **HTTP security headers**: Add appropriate security headers in Nginx configuration

Sources: [nginx.conf](), [supervisord.conf]()

For Docker-based deployment information, see [Docker Deployment](#6.1). For mobile app deployment details, see [Mobile App Deployment](#6.3).

---

# Page: Mobile App Deployment

# Mobile App Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/package.json](app/package.json)
- [app/src-cordova/config.xml](app/src-cordova/config.xml)
- [app/src-cordova/package-lock.json](app/src-cordova/package-lock.json)
- [app/src-cordova/package.json](app/src-cordova/package.json)
- [app/src-cordova/plugins/android.json](app/src-cordova/plugins/android.json)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/package.json](app/src-cordova/plugins/cordova-plugin-idatascanner/package.json)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/plugin.xml](app/src-cordova/plugins/cordova-plugin-idatascanner/plugin.xml)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/src/android/iDataScanner.java](app/src-cordova/plugins/cordova-plugin-idatascanner/src/android/iDataScanner.java)
- [app/src-cordova/plugins/cordova-plugin-idatascanner/www/iDataScanner.js](app/src-cordova/plugins/cordova-plugin-idatascanner/www/iDataScanner.js)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [app/src/pages/AsnAPP.vue](app/src/pages/AsnAPP.vue)
- [app/src/pages/DNAPP.vue](app/src/pages/DNAPP.vue)
- [app/src/pages/ScanAPP.vue](app/src/pages/ScanAPP.vue)
- [app/src/pages/UserLogin.vue](app/src/pages/UserLogin.vue)
- [app/src/pages/dn/PickingList.vue](app/src/pages/dn/PickingList.vue)
- [customer/apps.py](customer/apps.py)
- [customer/files.py](customer/files.py)
- [customer/views.py](customer/views.py)

</details>



This document provides comprehensive instructions for building, configuring and deploying the GreaterWMS mobile application. The mobile app is an essential component of the GreaterWMS ecosystem, enabling warehouse operators to perform scanning operations directly from mobile devices or dedicated scanner hardware.

For information about the mobile app functionality and features, see [Mobile App Architecture](#3.2).

## Table of Contents

## 1. Mobile App Overview

The GreaterWMS mobile application is built using Cordova, which packages a Quasar/Vue.js application for deployment on mobile platforms. The app is designed to function on both consumer smartphones and dedicated warehouse scanning devices, providing barcode scanning capabilities for inventory management tasks.

```mermaid
flowchart TB
    subgraph "Mobile Application Architecture"
        Cordova["Cordova Container"]
        Quasar["Quasar Framework"]
        Vue["Vue.js"]
        Scanner["Barcode Scanner Plugin"]
        VueRouter["Vue Router"]
        Vuex["Vuex Store"]

        Cordova --> Quasar
        Quasar --> Vue
        Vue --> VueRouter
        Vue --> Vuex
        Cordova --> Scanner
    end

    subgraph "Core App Functionality"
        Login["UserLogin.vue"]
        Scan["ScanAPP.vue"]
        ASN["AsnAPP.vue"]
        DN["DNAPP.vue"]
        Picking["PickingList.vue"]
        
        Login --> Scan
        Scan --> ASN
        Scan --> DN
        DN --> Picking
    end

    subgraph "Backend Connection"
        API["REST API"]
        Auth["Authentication"]
        
        Vuex --> API
        Login --> Auth
        Auth --> API
    end
```

Sources: 
- [app/src/pages/ScanAPP.vue]()
- [app/src/pages/DNAPP.vue]()
- [app/src/pages/AsnAPP.vue]()
- [app/src/pages/UserLogin.vue]()
- [app/src/pages/dn/PickingList.vue]()

## 2. Prerequisites

Before deploying the mobile app, ensure you have the following prerequisites installed:

| Requirement | Version | Description |
|-------------|---------|-------------|
| Node.js | 14.19.3 | JavaScript runtime |
| Cordova | Latest | Mobile app packaging framework |
| Quasar CLI | 1.2.1 | CLI for Quasar framework |
| Android SDK | Latest | For Android builds |
| Xcode | Latest | For iOS builds (macOS only) |
| Vue.js | 2.6.0 | JavaScript framework |

Sources:
- [README.md:21-26]()
- [app/package.json:13-23]()

## 3. Environment Setup

### 3.1 Install Required Tools

1. Install Node.js (version 14.19.3):
   ```
   # Download from https://nodejs.org/download/release/v14.19.3/
   ```

2. Install Cordova globally:
   ```
   npm install -g cordova
   ```

3. Navigate to the app directory and install dependencies:
   ```
   cd app
   yarn install
   ```

Sources:
- [README.md:81-86]()
- [README.md:148-149]()

### 3.2 Configure Backend Connection

Before building the app, you need to configure the connection to your GreaterWMS backend server:

1. Locate the API baseurl configuration file in:
   ```
   templates/public/statics/baseurl.txt
   ```

2. Update this file with your server's URL, which should point to your GreaterWMS backend installation.

Sources:
- [README.md:132-135]()

## 4. Building the Mobile App

### 4.1 Development Mode

To run the app in development mode for testing:

```bash
cd app
quasar d -m cordova -T android  # For Android
quasar d -m cordova -T ios      # For iOS (macOS only)
```

This launches the app in development mode on a connected device or emulator, allowing for rapid testing and debugging.

Sources:
- [README.md:152-154]()

### 4.2 Production Build

To create production builds for distribution:

```bash
cd app
quasar build -m cordova -T android  # For Android
quasar build -m cordova -T ios      # For iOS (macOS only)
```

This creates optimized packages ready for distribution through app stores or direct installation.

Sources:
- [README.md:155-156]()

## 5. Mobile App Architecture

The GreaterWMS mobile app is structured around several key components that work together to provide warehouse management functionality.

```mermaid
flowchart TB
    subgraph "App Components"
        direction LR
        ScanAPP["ScanAPP.vue<br>(Scanner Interface)"]
        DNAPP["DNAPP.vue<br>(Delivery Notes)"]
        AsnAPP["AsnAPP.vue<br>(Advanced Shipping Notices)"]
        UserLogin["UserLogin.vue<br>(Authentication)"]
        PickingList["PickingList.vue<br>(Order Picking)"]
        
        UserLogin --> ScanAPP
        ScanAPP --> DNAPP
        ScanAPP --> AsnAPP
        DNAPP --> PickingList
    end
    
    subgraph "State Management"
        Vuex["Vuex Store"]
        ScanData["scanchanged (Scan Data)"]
        Auth["loginauth (Auth State)"]
        Settings["settings (App Config)"]
        
        Vuex --> ScanData
        Vuex --> Auth
        Vuex --> Settings
    end
    
    subgraph "Device Integration"
        Cordova["Cordova Container"]
        BarcodeScanner["phonegap-plugin-barcodescanner"]
        DeviceInfo["cordova-plugin-device"]
        Vibration["cordova-plugin-vibration"]
        
        Cordova --> BarcodeScanner
        Cordova --> DeviceInfo
        Cordova --> Vibration
    end
    
    ScanAPP -- "Uses" --> BarcodeScanner
    ScanData -- "Stores scan results" --> ScanAPP
    UserLogin -- "Updates" --> Auth
    Settings -- "Contains" --> ApiUrl["Server URL Configuration"]
```

Sources:
- [app/src/pages/ScanAPP.vue:51-560]()
- [app/src/pages/UserLogin.vue:63-303]()
- [app/src-cordova/package.json:15-25]()

## 6. Scanner Device Support

The mobile app is designed to work with various scanner devices, with specialized support for certain manufacturers.

### 6.1 Supported Scanner Types

| Manufacturer | Implementation | Detection Method |
|--------------|----------------|------------------|
| Zebra | Built-in DataWedge | `window.device.manufacturer === "Zebra Technologies"` |
| SEUIC | Custom integration | `window.device.manufacturer === "SEUIC"` |
| iData | Custom integration | `window.device.manufacturer === "iData"` |
| Generic Devices | Camera scanner | Uses `cordova.plugins.barcodeScanner` |

The app automatically detects the device type and uses the appropriate scanning method.

```mermaid
flowchart TB
    Start["Device Detection"]
    Zebra["Zebra Scanner<br>DataWedge API"]
    SEUIC["SEUIC Scanner<br>Custom Plugin"]
    iData["iData Scanner<br>Custom Plugin"]
    Camera["Camera Scanner<br>BarcodeScanner Plugin"]
    
    Start --> IsZebra{"Is Zebra?"}
    IsZebra -- "Yes" --> Zebra
    IsZebra -- "No" --> IsSEUIC{"Is SEUIC?"}
    IsSEUIC -- "Yes" --> SEUIC
    IsSEUIC -- "No" --> IsiData{"Is iData?"}
    IsiData -- "Yes" --> iData
    IsiData -- "No" --> Camera
```

Sources:
- [app/src/pages/ScanAPP.vue:524-534]()
- [app/src-cordova/plugins/cordova-plugin-idatascanner/src/android/iDataScanner.java]()
- [app/src-cordova/plugins/fetch.json:18-25]()

## 7. Deployment Options

### 7.1 Android Deployment

#### 7.1.1 Direct APK Distribution

After building the app, you can distribute the APK file directly to users. The app is provided as an APKS file (Android App Bundle format), which requires a special installer.

Users can install the app using one of the following methods:

1. Install "Split APKs Installer" from the Google Play Store
2. Download the SAI installer directly from: `https://po.56yhz.com/media/sai.apk`
3. Use the installer to install the GWMS.apks file

#### 7.1.2 Google Play Store

For public distribution, you can upload the generated Android App Bundle to the Google Play Console and publish it through the Google Play Store.

### 7.2 iOS Deployment

#### 7.2.1 App Store Distribution

For iOS deployment, the app must be distributed through the Apple App Store:

1. Create an Apple Developer account
2. Register your app's bundle identifier (org.greaterwms.scanner.app)
3. Create certificates and provisioning profiles
4. Upload the built .ipa file to App Store Connect
5. Submit for App Store review

The app is currently available on the App Store at: `https://apps.apple.com/gb/app/intelligent-warehousing-gwms/id6444078526`

Sources:
- [README.md:163-167]()
- [README.md:169-180]()
- [app/src-cordova/config.xml:1-4]()

## 8. App Configuration

### 8.1 Server Connection

The most critical configuration for the mobile app is the backend server URL. This can be set in two ways:

1. **During development**: Modify `templates/public/statics/baseurl.txt`
2. **In the app**: Use the Settings menu (Server Configuration)

The app stores the server URL in its local storage and uses it for all API requests.

### 8.2 Language Configuration

The app supports multiple languages through its internationalization system. Users can change the language through the app interface by clicking the language icon in the header.

Supported languages include:
- English
- Simplified Chinese
- Traditional Chinese
- French
- Portuguese
- Spanish
- German
- Russian
- Arabic
- Italian
- Japanese

Sources:
- [app/src/layouts/MainLayout.vue:277-289]()
- [README.md:132-135]()

## 9. Authentication

The mobile app supports two authentication methods:

1. **Staff Login**: Uses staff name and check code
2. **Admin Login**: Uses admin name and password

Authentication tokens are stored in the Vuex store and used for subsequent API requests.

```mermaid
sequenceDiagram
    participant User
    participant App as "Mobile App"
    participant Vuex as "Vuex Store"
    participant API as "Backend API"
    
    User->>App: Enter credentials
    App->>API: POST /login/ or GET /staff/
    API-->>App: Return token (openid)
    App->>Vuex: Store token & user info
    App->>App: Redirect to Home
    
    Note over App,API: Subsequent requests
    App->>Vuex: Get token
    App->>API: Request with token header
    API-->>App: Authorized response
```

Sources:
- [app/src/pages/UserLogin.vue:140-271]()

## 10. Troubleshooting

### 10.1 Common Issues

| Issue | Solution |
|-------|----------|
| App cannot connect to server | Verify the server URL in settings and ensure network connectivity |
| Scanner not working | Check device compatibility and permissions for camera access |
| Login failures | Ensure the correct server URL and valid credentials |
| Build errors | Ensure correct versions of Node.js, Cordova, and Quasar CLI |

### 10.2 Scanner Debugging

For scanner devices, you can enable debug logging to diagnose issues:

```javascript
// For Zebra devices
console.log('Datawedge version: ' + datawedgeVersion)

// For SEUIC and iData
// See logs via device debugging bridge
```

Sources:
- [app/src/pages/ScanAPP.vue:141-172]()

## 11. Prebuilt App Downloads

If you don't want to build the app yourself, you can download prebuilt versions:

- iOS: [App Store](https://apps.apple.com/gb/app/intelligent-warehousing-gwms/id6444078526)
- Android: [Direct Download](https://production.56yhz.com/media/GWMS.apks)

Sources:
- [README.md:163-166]()

## 12. Conclusion

The GreaterWMS mobile app provides a powerful interface for warehouse operations, combining the flexibility of modern web technologies with native mobile capabilities. With support for various scanner devices and comprehensive warehouse management features, it enables efficient inventory control directly from mobile devices.

For more information about using the mobile app's features, refer to the documentation for specific modules such as [Inbound Management](#4.1), [Outbound Management](#4.2), and [Stock Management](#4.3).