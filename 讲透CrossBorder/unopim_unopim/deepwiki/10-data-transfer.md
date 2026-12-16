<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 10 Data Transfer · fetched 2026-11-17 -->

# Data Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lang/en_US/validation.php](lang/en_US/validation.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php)
- [packages/Webkul/Admin/src/Routes/settings-routes.php](packages/Webkul/Admin/src/Routes/settings-routes.php)
- [packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php](packages/Webkul/Admin/tests/Feature/DataTransfer/ImportTest.php)
- [packages/Webkul/DataTransfer/src/Config/quick_exporters.php](packages/Webkul/DataTransfer/src/Config/quick_exporters.php)
- [packages/Webkul/DataTransfer/src/Helpers/Export.php](packages/Webkul/DataTransfer/src/Helpers/Export.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php](packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php)
- [packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php](packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php)
- [packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php](packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php)
- [packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php](packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php)
- [packages/Webkul/MagicAI/src/Config/default_prompts.php](packages/Webkul/MagicAI/src/Config/default_prompts.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Notification/src/Listeners/SendNotificationListener.php](packages/Webkul/Notification/src/Listeners/SendNotificationListener.php)
- [packages/Webkul/Notification/src/Repositories/NotificationRepository.php](packages/Webkul/Notification/src/Repositories/NotificationRepository.php)

</details>



The Data Transfer module in UnoPim provides robust functionality for importing and exporting product and category data. This system enables administrators to transfer product information between UnoPim and external systems through structured files, with comprehensive validation, processing, tracking, and error reporting capabilities.

For information about AI-powered content generation, see [Magic AI](#9).

## Purpose and Scope

The Data Transfer system handles:
- Importing product and category data from CSV, XLS, and XLSX files
- Exporting data in various formats (CSV, XLS, XLSX)
- Validating data against business rules
- Batch processing for efficient handling of large datasets
- Progress tracking and status monitoring
- Error handling and reporting
- Notifications upon job completion or failure

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`

## System Architecture

### Data Transfer in UnoPim

```mermaid
graph TD
    subgraph "Admin UI"
        ImportUI["Import Interface"]
        ExportUI["Export Interface"]
        TrackerUI["Job Tracker Interface"]
    end

    subgraph "Controllers"
        ImportC["ImportController"]
        ExportC["ExportController"]
        TrackerC["TrackerController"]
    end

    subgraph "Core Services"
        ImportH["Import Helper"]
        ExportH["Export Helper"]
        ErrorH["Error Helper"]
    end

    subgraph "Implementation"
        PImp["Product Importer"]
        CImp["Category Importer"]
        PExp["Product Exporter"]
        CExp["Category Exporter"]
    end

    subgraph "Job Processing"
        Queue["Queue System"]
        Batches["Batch Processing"]
    end

    subgraph "Storage"
        DB[(Database)]
        FileS["File Storage"]
    end

    subgraph "Notification"
        NotifS["Notification System"]
    end

    ImportUI --> ImportC
    ExportUI --> ExportC
    TrackerUI --> TrackerC
    
    ImportC --> ImportH
    ExportC --> ExportH
    
    ImportH --> ErrorH
    ExportH --> ErrorH
    
    ImportH --> PImp
    ImportH --> CImp
    ExportH --> PExp
    ExportH --> CExp
    
    PImp & CImp & PExp & CExp --> Queue
    Queue --> Batches
    
    Batches --> DB
    Batches --> FileS
    
    ImportH & ExportH --> NotifS
```

Sources: `packages/Webkul/DataTransfer/src/Providers/DataTransferServiceProvider.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ExportController.php`

### Core Domain Model

```mermaid
classDiagram
    class JobInstances {
        +id: integer
        +code: string
        +entity_type: string
        +type: string
        +action: string
        +validation_strategy: string
        +allowed_errors: integer
        +field_separator: string
        +file_path: string
        +images_directory_path: string
        +filters: json
    }

    class JobTrack {
        +id: integer
        +job_instances_id: integer
        +user_id: integer
        +state: string
        +validation_strategy: string
        +allowed_errors: integer
        +field_separator: string
        +file_path: string
        +error_file_path: string
        +processed_rows_count: integer
        +invalid_rows_count: integer
        +errors_count: integer
        +errors: json
        +meta: json
        +summary: json
        +started_at: datetime
        +completed_at: datetime
    }

    class JobTrackBatch {
        +id: integer
        +job_track_id: integer
        +data: json
        +state: string
        +summary: json
    }

    JobInstances "1" -- "many" JobTrack: tracks
    JobTrack "1" -- "many" JobTrackBatch: processes
```

Sources: `packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php`, `packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php`

## Import System

The import system processes external data files and loads them into the PIM database, with validation, error checking, and comprehensive tracking.

### Import Process Flow

```mermaid
flowchart TD
    A["Start"] --> B["File Upload"]
    B --> C["Validate Configuration"]
    C --> D["Create JobTrack"]
    D --> E["Queue ImportTrackBatch"]
    E --> F["Validate File Data"]
    
    F --> G{"Validation\nSuccessful?"}
    G -->|No| H["Show Errors"]
    G -->|Yes| I["Process Data"]
    
    I --> J["Batch Processing"]
    J --> K{"Linking\nRequired?"}
    
    K -->|Yes| L["Link Entities"]
    K -->|No| M{"Indexing\nRequired?"}
    
    L --> M
    
    M -->|Yes| N["Update Search Index"]
    M -->|No| O["Complete Job"]
    
    N --> O
    O --> P["Send Notification"]
    H --> Q["End"]
    P --> Q
```

Sources: `packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Helpers/Import.php`

### Job States and Transitions

```mermaid
stateDiagram-v2
    [*] --> pending: Create job
    pending --> validating: Start validation
    validating --> validated: Validation passed
    validating --> failed: Validation failed
    
    validated --> processing: Start processing
    processing --> processed: Processing complete
    processing --> failed: Processing error
    
    processed --> linking: Start linking
    linking --> linked: Linking complete
    linking --> failed: Linking error
    
    linked --> indexing: Start indexing
    indexing --> indexed: Indexing complete
    indexing --> failed: Indexing error
    
    indexed --> completed: All steps completed
    processed --> completed: No linking/indexing needed
    
    completed --> [*]
    failed --> [*]
```

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php`

### Validation Process

The import process performs two levels of validation:

1. **Job Configuration Validation**: Validates the import job settings like entity type, field separator, and file format
   - Uses `ProductJobValidator` and `CategoryJobValidator` classes
   - Checks for required fields and proper values

2. **Data Validation**: Validates the actual content of the import file
   - Checks for required columns
   - Validates column headers and data types
   - Verifies referential integrity
   - Generates a detailed error report for invalid data

Sources: `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php`, `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php`

## Export System

The export system retrieves data from the PIM database and generates structured files in various formats.

### Export Process Flow

```mermaid
flowchart TD
    A["Start"] --> B["Configure Export Job"]
    B --> C["Validate Configuration"]
    C --> D["Create JobTrack"]
    D --> E["Queue ExportTrackBatch"]
    E --> F["Initialize Export"]
    
    F --> G["Retrieve Data"]
    G --> H["Create Batches"]
    
    H --> I["Process Batches"]
    I --> J["Generate File"]
    
    J --> K{"Include\nMedia?"}
    K -->|Yes| L["Package Media Files"]
    K -->|No| M["Complete Job"]
    
    L --> M
    M --> N["Send Notification"]
    N --> O["End"]
```

Sources: `packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`

### Export Formats

The system supports exporting data in multiple formats:

| Format | Description | Implementation |
|--------|-------------|----------------|
| CSV | Comma-Separated Values | Field separator can be configured (comma, tab, semicolon) |
| XLS | Excel 97-2003 Spreadsheet | Uses Spout library for file generation |
| XLSX | Excel 2007+ Spreadsheet | Uses Spout library for file generation |

Sources: `packages/Webkul/DataTransfer/src/Config/quick_exporters.php`, `packages/Webkul/Admin/src/Resources/views/components/datagrid/export/index.blade.php`

## Job Tracking and Monitoring

The tracking system provides visibility into the progress and status of import/export jobs.

### Tracker Interface

The tracker UI displays:
- Current job state with visual indicators
- Progress percentage and batch statistics
- Detailed counts of created, updated, and skipped records
- Error messages and links to download error reports
- Options to download generated files

Sources: `packages/Webkul/Admin/src/Resources/views/settings/data-transfer/tracker/import.blade.php`

### Batch Processing

Jobs are processed in batches to efficiently handle large datasets:

```mermaid
graph TD
    subgraph "Job Tracking"
        JobTrack["JobTrack Record"]
    end
    
    subgraph "Batch Processing"
        B1["Batch 1"]
        B2["Batch 2"]
        B3["..."]
        Bn["Batch n"]
    end
    
    subgraph "Batch States"
        BS1["pending"]
        BS2["processing"]
        BS3["processed"]
        BS4["linked"]
        BS5["indexed"]
    end
    
    JobTrack --> B1 & B2 & B3 & Bn
    B1 & B2 & B3 & Bn --> BS1 --> BS2 --> BS3 --> BS4 --> BS5
```

Each batch tracks its own state and statistics, which are aggregated to provide overall job progress.

Sources: `packages/Webkul/DataTransfer/src/Helpers/Importers/AbstractImporter.php:69`, `packages/Webkul/DataTransfer/src/Helpers/Exporters/AbstractExporter.php:68`

## Error Handling

The system provides comprehensive error handling for import and export processes.

### Error Reporting

When validation or processing errors occur, the system:
1. Records error messages in the `JobTrack` model
2. Generates an error report file containing problematic rows and error details
3. Provides a download link for the error report
4. Displays error messages in the tracker UI

### Validation Strategies

Two validation strategies are supported:
- **stop-on-errors**: Stops the import if the number of errors exceeds the allowed limit
- **skip-errors**: Continues the import, skipping rows with errors

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php:78-85`

## Notification System

When import or export jobs complete or fail, the system sends notifications to users.

### Notification Integration

```mermaid
sequenceDiagram
    participant JT as Job Track
    participant JL as SendNotificationListener
    participant NE as NotificationEvent
    participant NS as Notification System
    participant US as User

    JT->>JL: Send completion event
    JL->>NE: Dispatch notification event
    NE->>NS: Create notification
    NS->>US: Deliver notification
```

The notification includes:
- Job type (import/export)
- Entity type (products/categories)
- Job state (completed/failed)
- Link to the tracker interface

Sources: `packages/Webkul/Notification/src/Listeners/SendNotificationListener.php`

## Integration with Other Systems

The Data Transfer module integrates with several other components of UnoPim.

### Product and Category Management

The import system updates products and categories in the core catalog management system.

### ElasticSearch Integration

For products and categories, the import process includes an indexing step to update ElasticSearch indices for search functionality.

### Queue System

The system uses Laravel's queue for background processing, with custom job classes:
- `ImportTrackBatch`
- `ExportTrackBatch`
- `ImportBatch`
- `ExportBatch`
- `LinkBatch`
- `IndexBatch`

Sources: `packages/Webkul/DataTransfer/src/Jobs/Import/ImportTrackBatch.php`, `packages/Webkul/DataTransfer/src/Jobs/Export/ExportTrackBatch.php`

## API and Routes

The Data Transfer module exposes several routes for managing imports and exports.

### Main Routes

| Route | Description | Controller |
|-------|-------------|------------|
| `admin.settings.data_transfer.imports.index` | List import jobs | ImportController@index |
| `admin.settings.data_transfer.imports.create` | Create import job | ImportController@create |
| `admin.settings.data_transfer.imports.validate` | Validate import | ImportController@validateImport |
| `admin.settings.data_transfer.exports.index` | List export jobs | ExportController@index |
| `admin.settings.data_transfer.tracker.view` | View job status | TrackerController@view |
| `admin.settings.data_transfer.tracker.download` | Download export file | TrackerController@download |

Sources: `packages/Webkul/Admin/src/Routes/settings-routes.php:115-201`

## Implementation Details

### File Handling

The system uses Laravel's Storage facade to manage file uploads, downloads, and temporary storage:
- Import files are stored in the `imports` directory
- Export files are stored in the `exports` directory
- Error reports are stored with timestamp prefixes

### Validators

Job validators ensure that imported data meets business requirements:
- `ProductJobValidator`: Validates product import configurations
- `CategoryJobValidator`: Validates category import configurations

Sources: `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/ProductJobValidator.php`, `packages/Webkul/DataTransfer/src/Validators/JobInstances/Import/CategoryJobValidator.php`

### Logging

The system provides detailed logging for each import/export job to aid troubleshooting:
- Standard application logs
- Job-specific logs accessible via the tracker interface
- Detailed validation error messages

Sources: `packages/Webkul/DataTransfer/src/Services/JobLogger.php`

## Conclusion

The Data Transfer system in UnoPim provides a powerful and flexible mechanism for importing and exporting product and category data. With its robust validation, efficient batch processing, comprehensive tracking, and detailed error reporting, it ensures data integrity while providing visibility and control throughout the transfer process.

Sources: `packages/Webkul/DataTransfer/src/Helpers/Import.php`, `packages/Webkul/DataTransfer/src/Helpers/Export.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php`, `packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ExportController.php`

---

