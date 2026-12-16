<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 1 Overview · fetched 2026-11-17 -->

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

