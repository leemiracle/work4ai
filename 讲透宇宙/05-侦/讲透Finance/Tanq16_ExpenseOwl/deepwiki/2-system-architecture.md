<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/expenseowl/main.go](cmd/expenseowl/main.go)
- [internal/api/handlers.go](internal/api/handlers.go)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/storage/storage.go](internal/storage/storage.go)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This document describes the overall architecture of ExpenseOwl, including the relationship between major components, data flows, and system design decisions. The architecture documentation focuses on the technical structure of the application without addressing implementation details of specific features. For information about frontend components and user interfaces, see [Frontend Components](#3).

## 1. Architectural Overview

ExpenseOwl follows a simple client-server architecture with a JSON file-based persistence model. The system is designed to be self-contained and deployable as a single binary or container.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"]
        Browser["Web Browser"]
    end

    subgraph "Frontend Layer"
        WebUI["Web UI"]
        Dashboard["Dashboard View"]
        TableView["Table View"]
        SettingsView["Settings View"]
    end

    subgraph "Backend Layer"
        Handlers["api.Handler"]
        Config["config.Config"]
        StorageInterface["storage.Storage Interface"]
        JsonStorage["jsonStore Implementation"]
    end

    subgraph "Persistence Layer"
        ExpensesJson["expenses.json"]
        ConfigJson["config.json"]
    end

    User --> Browser
    Browser --> WebUI
    
    WebUI --> Dashboard
    WebUI --> TableView
    WebUI --> SettingsView
    
    WebUI --> Handlers
    
    Handlers --> Config
    Handlers --> StorageInterface
    
    StorageInterface --> JsonStorage
    
    JsonStorage --> ExpensesJson
    Config --> ConfigJson
```

Sources: [cmd/expenseowl/main.go:15-61](), [internal/api/handlers.go:14-17](), [internal/storage/storage.go:22-27](), [internal/config/config.go:15-22]()

The architecture of ExpenseOwl consists of several key layers:

1. **Frontend Layer**: HTML templates with vanilla JavaScript and CSS that provide the user interface.
2. **Backend Layer**: Go-based server that handles API requests, manages configuration, and interacts with storage.
3. **Persistence Layer**: JSON files (`expenses.json` and `config.json`) that store application data.

## 2. Core Components

### 2.1 Backend Components

The backend of ExpenseOwl is written in Go and is organized into several packages:

```mermaid
classDiagram
    class Main {
        +runServer(dataPath string)
        +main()
    }
    
    class Handler {
        -storage: Storage
        -config: *Config
        +NewHandler(s Storage, cfg *Config) *Handler
        +GetCategories(w http.ResponseWriter, r *http.Request)
        +EditCategories(w http.ResponseWriter, r *http.Request)
        +EditCurrency(w http.ResponseWriter, r *http.Request)
        +EditStartDate(w http.ResponseWriter, r *http.Request)
        +AddExpense(w http.ResponseWriter, r *http.Request)
        +GetExpenses(w http.ResponseWriter, r *http.Request)
        +DeleteExpense(w http.ResponseWriter, r *http.Request)
        +ExportCSV(w http.ResponseWriter, r *http.Request)
        +ExportJSON(w http.ResponseWriter, r *http.Request)
        +ImportCSV(w http.ResponseWriter, r *http.Request)
        +ImportJSON(w http.ResponseWriter, r *http.Request)
    }
    
    class Storage {
        <<interface>>
        +SaveExpense(expense *Expense) error
        +GetAllExpenses() ([]*Expense, error)
        +DeleteExpense(id string) error
        +EditExpense(expense *Expense) error
    }
    
    class jsonStore {
        -filePath: string
        -mu: sync.RWMutex
        +New(filePath string) (*jsonStore, error)
        +SaveExpense(expense *Expense) error
        +GetAllExpenses() ([]*Expense, error)
        +DeleteExpense(id string) error
        +EditExpense(expense *Expense) error
    }
    
    class Config {
        +ServerPort: string
        +StoragePath: string
        +Categories: []string
        +Currency: string
        +StartDate: int
        -mu: sync.RWMutex
        +NewConfig(dataPath string) *Config
        +SaveConfig() error
        +UpdateCategories(categories []string) error
        +UpdateCurrency(currencyCode string) error
        +UpdateStartDate(startDate int) error
    }
    
    class Expense {
        +ID: string
        +Name: string
        +Category: string
        +Amount: float64
        +Date: time.Time
        +Validate() error
    }
    
    Main --> Handler : creates
    Main --> Config : creates
    Main --> jsonStore : creates
    
    Handler --> Storage : uses
    Handler --> Config : uses
    
    Storage <|.. jsonStore : implements
    
    jsonStore --> Expense : manages
    Config --> Expense : defines
```

Sources: [cmd/expenseowl/main.go:15-67](), [internal/api/handlers.go:14-275](), [internal/storage/storage.go:22-154](), [internal/config/config.go:15-201]()

#### 2.1.1 Main Application Entry Point

The `main.go` file serves as the entry point for the application. It initializes the configuration, storage layer, and API handlers, and sets up HTTP routes for the application.

The server setup process:
1. Initialize configuration with `config.NewConfig()`
2. Create storage instance with `storage.New()`
3. Set up API handler with `api.NewHandler()`
4. Register HTTP routes for API endpoints and static content
5. Start HTTP server on port 8080 (default)

Sources: [cmd/expenseowl/main.go:15-67]()

#### 2.1.2 API Handler Component

The `api.Handler` struct is responsible for handling API requests and connecting them to the appropriate storage and configuration operations. It provides methods for all the API endpoints supported by the application.

Key API endpoint categories:
- Expense management (add, edit, delete, get)
- Configuration management (categories, currency, start date)
- Data import/export (CSV, JSON)
- Web UI serving (HTML templates)

Sources: [internal/api/handlers.go:14-275](), [internal/api/import-export.go:18-334]()

#### 2.1.3 Storage Component

The storage component defines an interface `storage.Storage` and provides a JSON file implementation `jsonStore`. This design allows for potential alternative storage backends in the future.

Key operations:
- Save expense
- Get all expenses
- Delete expense by ID
- Edit existing expense

The storage implementation uses a simple file-based approach, reading and writing to a JSON file on disk. It employs mutex locks to ensure thread safety during concurrent operations.

Sources: [internal/storage/storage.go:22-154]()

#### 2.1.4 Configuration Component

The `config.Config` struct manages application configuration, including expense categories, currency symbol, and custom start date. Configuration is persisted to a JSON file.

Configuration aspects:
- Server port
- Storage path
- Expense categories
- Currency symbol
- Start date for monthly periods

The configuration system supports initialization from environment variables and persistent storage in `config.json`.

Sources: [internal/config/config.go:15-201]()

### 2.2 Data Model

The core data model of ExpenseOwl is centered around the `Expense` struct:

```mermaid
classDiagram
    class Expense {
        +ID: string
        +Name: string
        +Category: string
        +Amount: float64
        +Date: time.Time
        +Validate() error
    }
    
    class FileConfig {
        +Categories: []string
        +Currency: string
        +StartDate: int
    }
```

Sources: [internal/config/config.go:15-22](), [internal/config/config.go:74-80](), [internal/config/config.go:24-28]()

The `Expense` struct represents a single expense record with:
- A unique ID (generated using UUID)
- A name describing the expense
- A category classification
- An amount value
- A timestamp

## 3. Data Flow

The following diagram illustrates how data flows through the ExpenseOwl system:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant APIHandler as "api.Handler"
    participant Config as "config.Config"
    participant Storage as "storage.Storage"
    participant JSONFile as "JSON File"
    
    note over User,JSONFile: Expense Addition Flow
    
    User->>WebUI: Add expense (name, category, amount, date)
    WebUI->>APIHandler: PUT /expense
    APIHandler->>Config: Get categories (validate category)
    APIHandler->>Storage: SaveExpense(expense)
    Storage->>JSONFile: Write to expenses.json
    Storage->>APIHandler: Return success
    APIHandler->>WebUI: Return expense with ID
    WebUI->>User: Display success
    
    note over User,JSONFile: Data Retrieval Flow
    
    User->>WebUI: View dashboard or table
    WebUI->>APIHandler: GET /expenses
    APIHandler->>Storage: GetAllExpenses()
    Storage->>JSONFile: Read from expenses.json
    Storage->>APIHandler: Return expenses
    APIHandler->>WebUI: Return expenses as JSON
    WebUI->>User: Display expenses (chart or table)
    
    note over User,JSONFile: Configuration Flow
    
    User->>WebUI: Update settings
    WebUI->>APIHandler: PUT /categories/edit or /currency or /startdate
    APIHandler->>Config: UpdateX()
    Config->>JSONFile: Write to config.json
    Config->>APIHandler: Return success
    APIHandler->>WebUI: Return success
    WebUI->>User: Display updated settings
```

Sources: [internal/api/handlers.go:108-140](), [internal/api/handlers.go:188-201](), [internal/storage/storage.go:59-75](), [internal/storage/storage.go:125-134](), [internal/config/config.go:161-175]()

### 3.1 API Endpoints

ExpenseOwl exposes a RESTful API that the web UI uses to interact with the backend. The key API endpoints are:

| Endpoint | Method | Description | Handler Function |
|----------|--------|-------------|-----------------|
| `/expense` | PUT | Add a new expense | `AddExpense` |
| `/expenses` | GET | Retrieve all expenses | `GetExpenses` |
| `/expense/delete` | DELETE | Delete an expense by ID | `DeleteExpense` |
| `/expense/edit` | PUT | Edit an existing expense | `EditExpense` |
| `/categories` | GET | Get configuration (categories, currency, start date) | `GetCategories` |
| `/categories/edit` | PUT | Update expense categories | `EditCategories` |
| `/currency` | PUT | Update currency symbol | `EditCurrency` |
| `/startdate` | PUT | Update custom start date | `EditStartDate` |
| `/export/json` | GET | Export expenses as JSON | `ExportJSON` |
| `/export/csv` | GET | Export expenses as CSV | `ExportCSV` |
| `/import/json` | POST | Import expenses from JSON | `ImportJSON` |
| `/import/csv` | POST | Import expenses from CSV | `ImportCSV` |

Sources: [cmd/expenseowl/main.go:23-36](), [internal/api/handlers.go:43-275](), [internal/api/import-export.go:18-334]()

## 4. Persistence Model

ExpenseOwl uses a simple file-based persistence model with two primary JSON files:

1. **expenses.json**: Stores all expense records
2. **config.json**: Stores application configuration

```mermaid
graph TD
    subgraph "Storage System"
        Storage["storage.Storage Interface"]
        JsonStore["jsonStore Implementation"]
        ReadFile["readFile()"]
        WriteFile["writeFile()"]
    end
    
    subgraph "JSON Files"
        ExpensesJson["expenses.json"]
        ConfigJson["config.json"]
    end
    
    subgraph "Data Structures"
        ExpenseArr["Expense Array"]
        FileConfig["FileConfig"]
    end
    
    Storage --> JsonStore
    JsonStore --> ReadFile
    JsonStore --> WriteFile
    
    ReadFile --> ExpensesJson
    WriteFile --> ExpensesJson
    
    Config["config.Config"] --> ConfigJson
    
    ExpensesJson --> ExpenseArr
    ConfigJson --> FileConfig
```

Sources: [internal/storage/storage.go:29-36](), [internal/storage/storage.go:136-154](), [internal/config/config.go:161-175]()

### 4.1 Storage Implementation

The storage system is implemented by the `jsonStore` struct, which:
1. Creates the expense file if it doesn't exist
2. Reads the entire file into memory when retrieving expenses
3. Writes the entire file back to disk when saving changes
4. Uses mutex locks to ensure thread safety during concurrent operations

The storage structure in `expenses.json` follows this format:
```json
{
    "expenses": [
        {
            "id": "<uuid>",
            "name": "Expense name",
            "category": "Category",
            "amount": 123.45,
            "date": "2023-01-01T12:00:00Z"
        },
        ...
    ]
}
```

Sources: [internal/storage/storage.go:34-36](), [internal/storage/storage.go:59-75](), [internal/storage/storage.go:136-154]()

### 4.2 Configuration Storage

The configuration system stores settings in `config.json` with this structure:
```json
{
    "categories": ["Food", "Rent", ...],
    "currency": "$",
    "startDate": 1
}
```

Sources: [internal/config/config.go:24-28](), [internal/config/config.go:161-175]()

## 5. Deployment Options

ExpenseOwl supports multiple deployment options to accommodate different usage scenarios.

```mermaid
graph TD
    subgraph "Source Code"
        Source["GitHub Repository"]
    end
    
    subgraph "Build Methods"
        GoBuild["go build ./cmd/expenseowl"]
        GoInstall["go install github.com/tanq16/expenseowl/cmd/expenseowl@latest"]
        DockerBuild["docker build"]
    end
    
    subgraph "Deployment Options"
        BinaryExec["Binary Executable"]
        Docker["Docker Container"]
        K8s["Kubernetes Deployment"]
    end
    
    subgraph "Kubernetes Resources"
        Namespace["_namespace.yml"]
        Deployment["Expenseowl-Deployment.yml"]
        ConfigMap["Expenseowl-configmap.yml"]
        Service["Expenseowl-svc.yml"]
        PVC["Expenseowl-pvc.yml"]
        Ingress["Expenseowl-ingress.yml"]
    end
    
    Source --> GoBuild
    Source --> GoInstall
    Source --> DockerBuild
    
    GoBuild --> BinaryExec
    GoInstall --> BinaryExec
    DockerBuild --> Docker
    
    Docker --> K8s
    
    K8s --> Namespace
    K8s --> Deployment
    K8s --> ConfigMap
    K8s --> Service
    K8s --> PVC
    K8s --> Ingress
```

Sources: [README.md:93-146](), [kubernetes/README.md:1-17]()

### 5.1 Binary Deployment

The simplest deployment method is running the binary directly:
1. Download the appropriate binary from GitHub releases
2. Run the binary directly, optionally specifying a custom data directory
3. Access the web UI at http://localhost:8080

Sources: [README.md:125-135]()

### 5.2 Docker Deployment

ExpenseOwl can be deployed as a Docker container:
1. Create a volume or directory for persistent storage
2. Run the container with the volume mounted to `/app/data`
3. Map port 8080 to access the web UI

Example Docker command:
```
docker run --rm -d \
--name expenseowl \
-p 8080:8080 \
-v $HOME/expenseowl:/app/data \
tanq16/expenseowl:main
```

Sources: [README.md:95-122]()

### 5.3 Kubernetes Deployment

For more complex environments, ExpenseOwl provides Kubernetes deployment specifications:
1. Apply the Kubernetes YAML files
2. Access the service through configured ingress or port-forwarding

Sources: [kubernetes/README.md:1-17]()

## 6. Technical Decisions and Constraints

### 6.1 Simplicity-First Design

ExpenseOwl intentionally favors simplicity over complex features:
- Uses file-based storage rather than a database
- Focuses on essential visualizations and core functionality
- Follows a monolithic design pattern for easier deployment

Sources: [README.md:23-27]()

### 6.2 Self-Contained Application

The application is designed to be completely self-contained:
- Static assets are embedded in the binary
- No external dependencies during runtime
- No internet connectivity required

Sources: [README.md:32-42]()

### 6.3 Single-User Focus

ExpenseOwl is designed primarily for personal use:
- No authentication system
- Intended for home lab deployment
- Best used behind a reverse proxy for security

Sources: [README.md:155-157]()

## 7. Future Architecture Considerations

The current architecture has several extensibility points:

1. **Storage Interface**: The `storage.Storage` interface allows for alternative implementations beyond file-based storage.

2. **Configuration System**: The configuration mechanism could be extended to support additional settings.

3. **Deployment Options**: The containerized approach allows for easy deployment in various environments.

4. **API Design**: The RESTful API design provides a foundation for potential mobile apps or third-party integrations.

Sources: [internal/storage/storage.go:22-27](), [internal/config/config.go:15-22]()

---

