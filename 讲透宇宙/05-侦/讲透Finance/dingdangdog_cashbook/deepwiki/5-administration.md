<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 5 Administration · fetched 2026-11-12 -->

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/admin/login.client.vue](pages/admin/login.client.vue)
- [pages/admin/settings/index.client.vue](pages/admin/settings/index.client.vue)
- [pages/analysis/index.client.vue](pages/analysis/index.client.vue)
- [server/api/admin/entry/settings/export.ts](server/api/admin/entry/settings/export.ts)
- [server/api/admin/entry/settings/exportImg.ts](server/api/admin/entry/settings/exportImg.ts)
- [server/api/admin/entry/settings/import.ts](server/api/admin/entry/settings/import.ts)
- [server/api/admin/entry/settings/importImg.ts](server/api/admin/entry/settings/importImg.ts)
- [server/api/entry/analytics/attribution.ts](server/api/entry/analytics/attribution.ts)
- [server/api/entry/analytics/daily.ts](server/api/entry/analytics/daily.ts)
- [server/api/entry/analytics/industryType.ts](server/api/entry/analytics/industryType.ts)
- [server/api/entry/analytics/month.ts](server/api/entry/analytics/month.ts)
- [server/api/entry/analytics/monthAnalysis.ts](server/api/entry/analytics/monthAnalysis.ts)
- [server/api/entry/analytics/payType.ts](server/api/entry/analytics/payType.ts)
- [server/api/entry/flow/all.ts](server/api/entry/flow/all.ts)
- [server/api/entry/flow/getAttributions.ts](server/api/entry/flow/getAttributions.ts)
- [server/api/entry/flow/getNames.ts](server/api/entry/flow/getNames.ts)

</details>



This document covers the administrative features of the Cashbook application, including system management, configuration, and data backup/restore operations. The administration system provides tools for managing system settings, user access controls, and comprehensive data management capabilities.

For user authentication and session management details, see [Authentication System](#6.2). For general system backup strategies beyond administrative tools, see [Backup and Restore](#5.2).

## Administrative System Overview

The Cashbook administration system provides a secure interface for system-level operations, separate from regular user functionality. The admin interface uses a dedicated layout and authentication system with specialized middleware protection.

### Admin Authentication Flow

```mermaid
graph TD
    LOGIN["/admin/login"]
    MIDDLEWARE["admin middleware"]
    ADMIN_LAYOUT["admin layout"]
    ADMIN_PAGES["Admin Pages"]
    COOKIE["Admin Cookie"]
    
    LOGIN --> MIDDLEWARE
    MIDDLEWARE --> ADMIN_LAYOUT
    ADMIN_LAYOUT --> ADMIN_PAGES
    LOGIN --> COOKIE
    COOKIE --> MIDDLEWARE
    
    ADMIN_PAGES --> SETTINGS["/admin/settings"]
    ADMIN_PAGES --> OTHER["Other Admin Routes"]
```

Sources: [pages/admin/login.client.vue:1-126](), [pages/admin/settings/index.client.vue:1-267]()

The admin system uses a cookie-based session mechanism where successful login sets an `Admin` cookie that grants access to protected administrative routes. The `admin` middleware validates this cookie before allowing access to administrative functionality.

### Administrative Interface Structure

```mermaid
graph TB
    subgraph "Admin Routes"
        LOGIN_PAGE["/admin/login<br/>AdminLogin component"]
        SETTINGS_PAGE["/admin/settings<br/>Settings Management"]
    end
    
    subgraph "Admin API Endpoints"
        LOGIN_API["api/admin/login<br/>Authentication"]
        SETTINGS_GET["api/admin/entry/settings/get<br/>Get Config"]
        SETTINGS_UPDATE["api/admin/entry/settings/update<br/>Update Config"]
        EXPORT_DATA["api/admin/entry/settings/export<br/>Data Export"]
        IMPORT_DATA["api/admin/entry/settings/import<br/>Data Import"]
        EXPORT_IMG["api/admin/entry/settings/exportImg<br/>Image Export"]
        IMPORT_IMG["api/admin/entry/settings/importImg<br/>Image Import"]
    end
    
    LOGIN_PAGE --> LOGIN_API
    SETTINGS_PAGE --> SETTINGS_GET
    SETTINGS_PAGE --> SETTINGS_UPDATE
    SETTINGS_PAGE --> EXPORT_DATA
    SETTINGS_PAGE --> IMPORT_DATA
    SETTINGS_PAGE --> EXPORT_IMG
    SETTINGS_PAGE --> IMPORT_IMG
```

Sources: [pages/admin/login.client.vue:75-86](), [pages/admin/settings/index.client.vue:14-25](), [server/api/admin/entry/settings/export.ts:1-37](), [server/api/admin/entry/settings/import.ts:1-159]()

## System Settings Management

The system settings interface provides configuration management for core application parameters stored in the `SystemSetting` database table.

### Configuration Parameters

| Setting | Type | Description |
|---------|------|-------------|
| `title` | string | Site name displayed in UI |
| `description` | string | Site description for metadata |
| `keywords` | string | Site keywords for SEO |
| `openRegister` | boolean | Controls user registration availability |
| `version` | string | System version (auto-managed) |
| `updateBy` | timestamp | Last modification time |

Sources: [pages/admin/settings/index.client.vue:149-188]()

### Settings Management Workflow

```mermaid
sequenceDiagram
    participant UI as "Admin UI"
    participant API as "Settings API"
    participant DB as "SystemSetting Table"
    
    UI->>API: GET api/admin/entry/settings/get
    API->>DB: prisma.systemSetting.findFirst()
    DB-->>API: Current settings
    API-->>UI: Settings object
    
    UI->>UI: User modifies settings
    UI->>API: POST api/admin/entry/settings/update
    API->>DB: prisma.systemSetting.update()
    DB-->>API: Updated settings
    API-->>UI: Success response
```

Sources: [pages/admin/settings/index.client.vue:14-25]()

The settings management uses reactive Vue components with two-way data binding to the `settings` ref object, allowing real-time form updates before submission.

## Backup and Restore System  

The administration interface provides comprehensive backup and restore capabilities for both application data and associated images.

### Data Backup Architecture

```mermaid
graph TD
    subgraph "Export Operations"
        EXPORT_BTN["Export Button"]
        EXPORT_API["api/admin/entry/settings/export"]
        TABLE_QUERY["Table Data Queries"]
        JSON_FILE["JSON Backup File"]
    end
    
    subgraph "Import Operations"  
        IMPORT_BTN["Import Button"]
        FILE_SELECT["File Selection Dialog"]
        IMPORT_API["api/admin/entry/settings/import"]
        TRUNCATE_TABLES["TRUNCATE Operations"]
        INSERT_DATA["Batch INSERT Operations"]
    end
    
    subgraph "Database Tables"
        MIGRATIONS["_prisma_migrations"]
        SYSTEM["SystemSetting"]
        USER["User"]
        BOOK["Book"]
        FLOW["Flow"]
        BUDGET["Budget"]
        FIXED["FixedFlow"]
        TYPE_REL["TypeRelation"]
    end
    
    EXPORT_BTN --> EXPORT_API
    EXPORT_API --> TABLE_QUERY
    TABLE_QUERY --> MIGRATIONS
    TABLE_QUERY --> SYSTEM
    TABLE_QUERY --> USER
    TABLE_QUERY --> BOOK
    TABLE_QUERY --> FLOW
    TABLE_QUERY --> BUDGET
    TABLE_QUERY --> FIXED
    TABLE_QUERY --> TYPE_REL
    TABLE_QUERY --> JSON_FILE
    
    IMPORT_BTN --> FILE_SELECT
    FILE_SELECT --> IMPORT_API
    IMPORT_API --> TRUNCATE_TABLES
    TRUNCATE_TABLES --> INSERT_DATA
```

Sources: [server/api/admin/entry/settings/export.ts:5-14](), [server/api/admin/entry/settings/import.ts:40-52]()

### Data Export Process

The export functionality queries all system tables and packages the results into a JSON backup file:

```mermaid
sequenceDiagram
    participant UI as "Admin Interface"
    participant API as "Export API"
    participant DB as "Database"
    participant FILE as "JSON File"
    
    UI->>API: GET api/admin/entry/settings/export
    loop For each table
        API->>DB: SELECT * FROM "tableName"
        DB-->>API: Table data
    end
    API->>API: Aggregate all table data
    API-->>UI: Complete data object
    UI->>FILE: Download JSON file
```

Sources: [server/api/admin/entry/settings/export.ts:25-32](), [pages/admin/settings/index.client.vue:30-43]()

The export creates a timestamped filename using the pattern `Cashbook-backup-{timestamp}.json` and triggers a browser download.

### Data Import Process

The import process performs a complete database restoration from a JSON backup file:

```mermaid
sequenceDiagram
    participant UI as "Admin Interface"
    participant API as "Import API"
    participant DB as "Database"
    
    UI->>UI: File selection dialog
    UI->>API: POST multipart file to api/admin/entry/settings/import
    API->>API: Parse JSON content
    API->>DB: BEGIN TRANSACTION
    loop For each table
        API->>DB: TRUNCATE TABLE "tableName" RESTART IDENTITY CASCADE
        loop For each record
            API->>DB: INSERT INTO "tableName" VALUES (...)
        end
        API->>DB: UPDATE sequence if exists
    end
    API->>DB: COMMIT TRANSACTION
    API-->>UI: Import statistics
```

Sources: [server/api/admin/entry/settings/import.ts:39-125](), [pages/admin/settings/index.client.vue:46-74]()

Critical import features include:
- **Transaction Safety**: All operations wrapped in Prisma transaction
- **Identity Preservation**: Uses `RESTART IDENTITY CASCADE` to maintain primary key sequences
- **Version Protection**: Preserves current system version during import
- **Error Handling**: Comprehensive error tracking with detailed statistics

### Image Backup System

The image backup system handles receipt and invoice images stored in the file system:

```mermaid
graph LR
    subgraph "Image Export"
        EXPORT_IMG_BTN["Export Images"]
        READ_DIR["fs.readdir(invoicePath)"]
        ZIP_CREATE["JSZip.create()"]
        ZIP_FILE["images.zip download"]
    end
    
    subgraph "Image Import"
        IMPORT_IMG_BTN["Import Images"]
        ZIP_UPLOAD["ZIP file upload"]
        ZIP_EXTRACT["JSZip.loadAsync()"]
        FILE_WRITE["fs.writeFile()"]
    end
    
    subgraph "File System"
        IMG_DIR["dataPath/images/"]
        IMG_FILES["Image Files"]
        IMG_INFO["image_info.json"]
    end
    
    EXPORT_IMG_BTN --> READ_DIR
    READ_DIR --> IMG_DIR
    IMG_DIR --> ZIP_CREATE
    ZIP_CREATE --> IMG_INFO
    ZIP_CREATE --> ZIP_FILE
    
    IMPORT_IMG_BTN --> ZIP_UPLOAD
    ZIP_UPLOAD --> ZIP_EXTRACT
    ZIP_EXTRACT --> FILE_WRITE
    FILE_WRITE --> IMG_DIR
```

Sources: [server/api/admin/entry/settings/exportImg.ts:20-52](), [server/api/admin/entry/settings/importImg.ts:35-81]()

Image operations use the `JSZip` library for compression and include metadata tracking through `image_info.json` containing file statistics and modification dates.

## Administrative API Reference

### Settings Management Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `api/admin/entry/settings/get` | GET | Retrieve current system settings | None |
| `api/admin/entry/settings/update` | POST | Update system configuration | Settings object |
| `api/admin/entry/settings/export` | GET | Export all system data | None |
| `api/admin/entry/settings/import` | POST | Import system data from backup | Multipart file |
| `api/admin/entry/settings/exportImg` | GET | Export image archive | None |
| `api/admin/entry/settings/importImg` | POST | Import image archive | ZIP file |

### Data Structure Definitions

The backup/restore system operates on these core database tables:

```mermaid
erDiagram
    SystemSetting {
        int id PK
        text title
        text description  
        text keywords
        text version
        boolean openRegister
        timestamp updateBy
    }
    
    User {
        int id PK
        text username
        text password
        text name
        text email
        timestamp createDate
    }
    
    Book {
        int id PK
        text bookId UK
        text bookName
        int userId FK
        timestamp createDate
    }
    
    Flow {
        int id PK
        int userId FK
        text bookId FK
        text day
        text flowType
        text industryType
        text payType
        double money
        text name
        text description
        text invoice
        int eliminate
    }
```

Sources: [server/api/admin/entry/settings/export.ts:5-14](), [server/api/admin/entry/settings/import.ts:62-64]()

The administrative system ensures data integrity through transaction-based operations and maintains referential consistency across related tables during backup and restore operations.

---

