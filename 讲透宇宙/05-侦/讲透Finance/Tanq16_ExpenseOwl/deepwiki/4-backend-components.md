<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 4 Backend Components · fetched 2026-11-12 -->

# Backend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/expenseowl/main.go](cmd/expenseowl/main.go)
- [internal/api/handlers.go](internal/api/handlers.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/storage/storage.go](internal/storage/storage.go)

</details>



This page provides technical documentation of the backend architecture and implementation details of ExpenseOwl. It covers the core components responsible for API handling, storage, configuration management, and web content serving. For information about frontend components, see [Frontend Components](#3).

## 1. Backend Architecture Overview

ExpenseOwl's backend follows a modular architecture with clear separation of concerns between API handling, configuration management, and data storage. It uses a simple flat-file storage system with JSON, eliminating the need for external database dependencies.

### Backend Component Architecture Diagram

```mermaid
graph TD
    subgraph "Application Entry"
        Main["main.go"]
    end
    
    subgraph "API Layer"
        APIHandler["Handler struct"]
        Endpoints["HTTP Endpoints"]
        ImportExport["Import/Export Functions"]
    end
    
    subgraph "Configuration"
        Config["Config struct"]
        Expense["Expense struct"]
        FileConfig["FileConfig struct"]
    end
    
    subgraph "Storage"
        StorageInterface["Storage interface"]
        JSONStore["jsonStore implementation"]
    end
    
    subgraph "Persistence"
        JSONFiles["expenses.json"]
        ConfigFile["config.json"]
    end
    
    Main -->|"initializes"| Config
    Main -->|"creates"| StorageInterface
    Main -->|"sets up"| APIHandler
    Main -->|"registers routes to"| Endpoints
    
    APIHandler -->|"uses"| Config
    APIHandler -->|"uses"| StorageInterface
    APIHandler -->|"includes"| ImportExport
    
    Config -->|"reads/writes"| ConfigFile
    
    StorageInterface -->|"implemented by"| JSONStore
    JSONStore -->|"reads/writes"| JSONFiles
```

Sources: [cmd/expenseowl/main.go:15-61](), [internal/config/config.go:15-22](), [internal/storage/storage.go:22-32]()

## 2. Application Entry Point

The application entry point in `cmd/expenseowl/main.go` initializes all backend components and sets up HTTP routes.

```mermaid
flowchart TD
    Start([Start]) -->|"Parse flags"| DataPath["Parse data path flag"]
    DataPath -->|"Initialize"| Config["Initialize configuration"]
    Config -->|"Create"| Storage["Create storage system"]
    Storage -->|"Initialize"| Handler["Create API handler"]
    Handler -->|"Register"| Routes["Register HTTP routes"]
    Routes -->|"Start"| Server["Start HTTP server"]
```

The main function:
1. Parses command-line flags (primarily the data directory path)
2. Initializes the configuration with `config.NewConfig(dataPath)`
3. Creates the storage system with `storage.New(filepath.Join(cfg.StoragePath, "expenses.json"))`
4. Initializes the API handler with `api.NewHandler(storage, cfg)`
5. Registers all HTTP routes
6. Starts the HTTP server on the configured port

Sources: [cmd/expenseowl/main.go:15-67]()

## 3. API Layer

The API layer implements HTTP endpoints for expense management, configuration, and serving web content.

### Handler Structure

The `Handler` struct represents the core of the API layer:

```
type Handler struct {
    storage storage.Storage
    config  *config.Config
}
```

This follows the dependency injection pattern, encapsulating access to both storage and configuration.

Sources: [internal/api/handlers.go:14-17]()

### HTTP Endpoints

```mermaid
graph TD
    subgraph "Configuration Endpoints"
        Categories["/categories (GET)"]
        CategoriesEdit["/categories/edit (PUT)"]
        Currency["/currency (PUT)"]
        StartDate["/startdate (PUT)"]
    end
    
    subgraph "Expense Management"
        AddExpense["/expense (PUT)"]
        GetExpenses["/expenses (GET)"]
        EditExpense["/expense/edit (PUT)"]
        DeleteExpense["/expense/delete (DELETE)"]
    end
    
    subgraph "Import/Export"
        ExportJSON["/export/json (GET)"]
        ImportCSV["/import/csv (POST)"]
        ImportJSON["/import/json (POST)"]
        ExportCSV["/export/csv (GET)"]
    end
    
    subgraph "Views"
        Root["/ (GET) - Dashboard"]
        Table["/table (GET)"]
        Settings["/settings (GET)"]
    end
    
    subgraph "Static Files"
        CSS["/style.css, /fa.min.css"]
        JS["/chart.min.js, /sw.js"]
        PWA["/manifest.json, /pwa/*"]
        Other["/favicon.ico, /webfonts/*"]
    end
```

Sources: [cmd/expenseowl/main.go:23-44](), [internal/api/handlers.go:43-269]()

### Request Handling Pattern

All handlers follow a consistent pattern:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Handler as "API Handler"
    participant Config as "Configuration"
    participant Storage as "Storage"
    
    Client->>Handler: HTTP Request
    
    alt Method Validation
        Handler->>Handler: Check if method is allowed
        Handler-->>Client: 405 Method Not Allowed (if invalid)
    end
    
    alt Request Parsing
        Handler->>Handler: Parse request parameters/body
        Handler-->>Client: 400 Bad Request (if invalid)
    end
    
    alt Operation
        Handler->>Config: Configuration operations
        Handler->>Storage: Storage operations
        Config-->>Handler: Return result
        Storage-->>Handler: Return result
    end
    
    Handler-->>Client: JSON Response
```

Sources: [internal/api/handlers.go:43-269]()

## 4. Configuration System

The configuration system manages application settings and provides the data model for expenses.

### Configuration Structures

The configuration system defines these key structures:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `Config` | Runtime configuration | ServerPort, StoragePath, Categories, Currency, StartDate |
| `FileConfig` | Serializable configuration | Categories, Currency, StartDate |
| `Expense` | Expense data model | ID, Name, Category, Amount, Date |

Sources: [internal/config/config.go:15-93]()

### Configuration Loading Logic

```mermaid
flowchart TD
    Start([Start]) --> DataPath["Process data path"]
    DataPath --> CreateDir["Create data directory"]
    CreateDir --> CheckFile["Check if config.json exists"]
    
    CheckFile -->|Yes| LoadFile["Load from file"]
    CheckFile -->|No| CheckEnv["Check environment variables"]
    
    CheckEnv -->|"EXPENSE_CATEGORIES"| SetCategories["Set custom categories"]
    CheckEnv -->|"CURRENCY"| SetCurrency["Set custom currency"]
    CheckEnv -->|"START_DATE"| SetStartDate["Set custom start date"]
    
    LoadFile --> SaveConfig["Save configuration"]
    SetCategories --> SaveConfig
    SetCurrency --> SaveConfig
    SetStartDate --> SaveConfig
    
    SaveConfig --> Return["Return Config instance"]
```

Configuration can be loaded from:
1. A JSON file (`config.json`) in the data directory
2. Environment variables (`EXPENSE_CATEGORIES`, `CURRENCY`, `START_DATE`)
3. Default values (built into the application)

Sources: [internal/config/config.go:95-147]()

## 5. Storage System

The storage system provides a persistence layer for expense data using JSON files.

### Storage Interface

```mermaid
classDiagram
    class Storage {
        <<interface>>
        +SaveExpense(expense *config.Expense) error
        +GetAllExpenses() ([]*config.Expense, error)
        +DeleteExpense(id string) error
        +EditExpense(expense *config.Expense) error
    }
    
    class jsonStore {
        -filePath string
        -mu sync.RWMutex
        +readFile() (*fileData, error)
        +writeFile(data *fileData) error
    }
    
    Storage <|.. jsonStore : implements
```

The `Storage` interface defines core operations for expense management, allowing for future alternative implementations beyond the default JSON file storage.

Sources: [internal/storage/storage.go:22-32]()

### JSON File Implementation

The `jsonStore` implementation:
- Uses a simple JSON file for storage
- Implements thread-safety with mutex locks
- Provides automatic UUID generation for new expenses
- Includes error handling for common filesystem operations

```mermaid
sequenceDiagram
    participant Handler as "API Handler"
    participant Storage as "jsonStore"
    participant FileSystem as "File System"
    
    Handler->>Storage: SaveExpense(expense)
    Storage->>Storage: Lock mutex
    Storage->>FileSystem: Read current data
    FileSystem-->>Storage: Return file contents
    Storage->>Storage: Parse JSON data
    Storage->>Storage: Add/update expense
    Storage->>FileSystem: Write updated data
    Storage->>Storage: Unlock mutex
    Storage-->>Handler: Return success/error
```

Each storage operation follows this pattern, with appropriate locking to prevent concurrent modifications.

Sources: [internal/storage/storage.go:59-154]()

## 6. Data Models

### Expense Structure

The core data model is the `Expense` structure:

```
type Expense struct {
    ID       string    `json:"id"`
    Name     string    `json:"name"`
    Category string    `json:"category"`
    Amount   float64   `json:"amount"`
    Date     time.Time `json:"date"`
}
```

This structure includes validation methods to ensure data consistency:
- Name must not be empty
- Category must be specified
- Amount must be greater than zero

Sources: [internal/config/config.go:74-93]()

## 7. Integration Between Components

The backend components integrate through a clean dependency chain:

1. Main entry point initializes all components
2. API handlers depend on storage and configuration
3. Storage implementation depends on configuration models
4. Configuration is independent and used by all components

This design allows for modular testing and potential future extensions to the system.

Sources: [cmd/expenseowl/main.go:15-61](), [internal/api/handlers.go:19-24]()

For more detailed information about specific API endpoints and request handling, see [API Handlers](#4.1). For information about the storage implementation details, see [Storage System](#4.3).

---

