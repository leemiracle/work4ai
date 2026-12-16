# Page: ExpenseOwl Overview

# ExpenseOwl Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/expenseowl/main.go](cmd/expenseowl/main.go)
- [internal/api/import-export.go](internal/api/import-export.go)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This document provides a comprehensive overview of ExpenseOwl, a simple self-hosted expense tracking system. It covers the system's purpose, key features, architecture, and component structure. For detailed information about deployment options, see [Deployment Options](#5), and for development guides, see [Development Guide](#6).

## Purpose and Scope

ExpenseOwl is designed to be an extremely simple expense tracking system focused on providing monthly visualizations of expenses through pie charts and a tabular representation. Unlike more complex expense tracking solutions, ExpenseOwl prioritizes simplicity and speed for expense entry and visualization without unnecessary features. The system is intended for personal use in home lab environments.

Sources: [README.md:17-19](), [README.md:23-27]()

## Key Features

ExpenseOwl offers the following core features:

| Feature Category | Details |
|------------------|---------|
| Core Functionality | • Expense tracking with essential details (name, date, amount, category)<br>• Flat file storage system<br>• REST API for expense management<br>• Single-user focused<br>• CSV and JSON export/import<br>• Custom categories, currency symbol, start date |
| Visualization | • Monthly pie chart for category breakdowns<br>• Cashflow indicator<br>• Tabular view of expenses<br>• Month-by-month navigation |
| User Interface | • Modern, responsive interface<br>• Automatic light/dark theme adaptation<br>• Progressive Web App capabilities |
| Deployment | • Self-contained binary<br>• Docker container support<br>• Kubernetes deployment option |

Sources: [README.md:31-43](), [README.md:44-63](), [README.md:64-71]()

## System Architecture

The architecture of ExpenseOwl follows a simple client-server model with three main layers.

### Component Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        WebUI["Web UI"]
        WebUI --> Dashboard["Dashboard View"]
        WebUI --> TableView["Table View"]
        WebUI --> SettingsView["Settings View"]
    end
    
    subgraph "API Layer"
        Handlers["api/handlers.go"]
        ImportExport["api/import-export.go"]
    end
    
    subgraph "Core Components"
        Config["config/config.go"]
        Storage["storage/storage.go"]
        JsonFile["storage/jsonfile/storage.go"]
    end
    
    WebUI --> Handlers
    Handlers --> ImportExport
    Handlers --> Config
    Handlers --> Storage
    Storage --> JsonFile
    JsonFile --> JsonData[("JSON File\n(expenses.json)")]
```

Sources: [cmd/expenseowl/main.go:15-61](), [README.md:31-43]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "API Handlers"
    participant Storage as "Storage Interface"
    participant JSON as "JSON File"
    
    %% Expense Addition Flow
    User->>WebUI: Add/Edit Expense
    WebUI->>API: PUT/DELETE Request
    API->>Storage: Save/Update Data
    Storage->>JSON: Write to File
    
    %% Data Retrieval Flow
    User->>WebUI: View Dashboard/Table
    WebUI->>API: GET Request
    API->>Storage: Fetch Data
    Storage->>JSON: Read Data
    JSON-->>Storage: Return Data
    Storage-->>API: Return Expenses
    API-->>WebUI: JSON Response
    WebUI-->>User: Display Visualization
    
    %% Import/Export Flow
    User->>WebUI: Import/Export Request
    WebUI->>API: POST/GET Request
    API->>Storage: Process Data
    Storage->>JSON: Read/Write File
    API-->>WebUI: Response
    WebUI-->>User: Confirmation
```

Sources: [internal/api/import-export.go:18-70](), [cmd/expenseowl/main.go:30-43]()

## Core Components

### Frontend Components

The frontend of ExpenseOwl consists of three main views:

1. **Dashboard View**: Displays a pie chart of expenses by category and cashflow indicators
2. **Table View**: Shows expenses in a tabular format with sorting and filtering options
3. **Settings View**: Provides configuration options for categories, currency, and date settings

The frontend is built using vanilla web technologies (HTML, JavaScript, CSS) with Chart.js for visualizations. It functions as a Progressive Web App, allowing installation on desktop and mobile devices.

```mermaid
graph TD
    subgraph "Frontend Components"
        index["index.html\n(Dashboard)"]
        table["table.html\n(Table View)"]
        settings["settings.html\n(Settings)"]
        
        index --> chartJS["Chart.js\nVisualization"]
        index --> expenseForm["Expense Form"]
        table --> expenseTable["Expense Table"]
        settings --> categoryMgmt["Category Management"]
        settings --> importExport["Import/Export"]
        
        chartJS --> monthNav["Month Navigation"]
        expenseTable --> monthNav
    end
```

Sources: [cmd/expenseowl/main.go:45-56](), [README.md:44-63]()

### Backend Components

The backend is written in Go and organized into several key packages:

1. **API Handlers**: Process HTTP requests and route them to appropriate functions
2. **Configuration**: Manage system settings like categories, currency, and start date
3. **Storage**: Interface for data persistence with JSON file implementation
4. **Web Server**: Serves static content and API endpoints

```mermaid
graph TD
    subgraph "Backend Components"
        main["cmd/expenseowl/main.go"]
        
        main --> handlers["api/handlers.go"]
        main --> storage["storage/storage.go"]
        main --> config["config/config.go"]
        
        handlers --> expenses["Expense Management"]
        handlers --> categories["Category Management"]
        handlers --> importExport["Import/Export Handling"]
        
        storage --> jsonStorage["storage/jsonfile/storage.go"]
        jsonStorage --> jsonFile[("expenses.json")]
        
        config --> configFile[("config.json")]
    end
```

Sources: [cmd/expenseowl/main.go:15-61](), [internal/api/import-export.go:18-334]()

### API Endpoints

ExpenseOwl exposes several API endpoints for interacting with the system:

| Endpoint | HTTP Method | Description |
|----------|-------------|-------------|
| `/expense` | PUT | Add a new expense |
| `/expenses` | GET | Get all expenses |
| `/expense/edit` | POST | Edit an existing expense |
| `/expense/delete` | DELETE | Delete an expense |
| `/categories` | GET | Get all categories |
| `/categories/edit` | POST | Edit categories |
| `/currency` | POST | Change currency symbol |
| `/startdate` | POST | Change start date |
| `/export/json` | GET | Export expenses as JSON |
| `/export/csv` | GET | Export expenses as CSV |
| `/import/json` | POST | Import expenses from JSON |
| `/import/csv` | POST | Import expenses from CSV |

Sources: [cmd/expenseowl/main.go:23-44]()

### Storage System

ExpenseOwl uses a simple flat file storage system with JSON format for data persistence:

1. **Expense Data**: Stored in `data/expenses.json`
2. **Configuration**: Stored in `data/config.json`

The storage system implements a simple interface that allows for potential alternative implementations.

Sources: [cmd/expenseowl/main.go:17-20](), [README.md:34]()

## Deployment Options

ExpenseOwl can be deployed in several ways:

1. **Docker Container**: The recommended deployment method using the official Docker image
2. **Standalone Binary**: Direct execution of the compiled binary
3. **Kubernetes**: Deployment in a Kubernetes cluster using provided manifests

For detailed deployment instructions, see the [Docker Deployment](#5.1), [Kubernetes Deployment](#5.2), and [Binary Deployment](#5.3) pages.

Sources: [README.md:95-146](), [kubernetes/README.md:1-17]()

## Technical Specifications

- **Backend Language**: Go
- **Frontend**: HTML, JavaScript, CSS, and Chart.js
- **Storage**: JSON file system
- **API**: RESTful HTTP endpoints
- **Authentication**: None (designed for home lab use behind authentication)
- **System Requirements**: Minimal (runs on low-resource environments)

Sources: [README.md:249-254]()

## Architectural Considerations

ExpenseOwl follows several architectural principles:

1. **Simplicity First**: Focuses on core functionality without feature bloat
2. **Self-Contained**: All assets are embedded in the binary for easy deployment
3. **Stateless Backend**: Simple REST API endpoints for all operations
4. **Flexible Configuration**: Customizable through UI settings and environment variables
5. **Progressive Enhancement**: Works as both a web application and installable PWA

The primary architectural constraint is the lack of built-in authentication, making it suitable for home lab deployments behind an authentication proxy rather than public-facing installations.

Sources: [README.md:23-27](), [README.md:155-157]()

---

# Page: System Architecture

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

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notifications.yml](.github/workflows/notifications.yml)
- [internal/web/templates/index.html](internal/web/templates/index.html)
- [internal/web/templates/settings.html](internal/web/templates/settings.html)
- [internal/web/templates/style.css](internal/web/templates/style.css)
- [internal/web/templates/table.html](internal/web/templates/table.html)
- [scripts/mock-data-populate.sh](scripts/mock-data-populate.sh)

</details>



This page documents the frontend architecture of ExpenseOwl, explaining the organization and interaction of its web-based user interface components. For information about backend components, see [Backend Components](#4).

## Overview

ExpenseOwl's frontend is a simple yet complete web interface that allows users to track, visualize, and manage their expenses. The frontend is built with vanilla JavaScript (no framework), HTML templates, and CSS, following a progressive web app approach.

```mermaid
graph TD
    User(("User"))
    
    subgraph "Views"
        Dashboard["Dashboard View"]
        TableView["Table View"]
        SettingsView["Settings View"]
    end
    
    subgraph "Core Components"
        ChartViz["Chart Visualization"]
        ExpForm["Expense Form"]
        TableComp["Expense Table"]
        MonthNav["Month Navigation"]
        CatMgmt["Category Management"]
        ImportExport["Import/Export"]
        ThemeSystem["Theme System"]
    end
    
    User --> Dashboard
    User --> TableView
    User --> SettingsView
    
    Dashboard --> ChartViz
    Dashboard --> ExpForm
    Dashboard --> MonthNav
    
    TableView --> TableComp
    TableView --> ExpForm
    TableView --> MonthNav
    
    SettingsView --> CatMgmt
    SettingsView --> ImportExport
    
    ChartViz --> API("API Requests")
    ExpForm --> API
    TableComp --> API
    MonthNav --> API
    CatMgmt --> API
    ImportExport --> API
```

Sources: [internal/web/templates/index.html](), [internal/web/templates/table.html](), [internal/web/templates/settings.html]()

## HTML Templates

ExpenseOwl uses three main HTML templates that correspond to the primary views of the application:

| Template | Purpose | Key Components |
|----------|---------|----------------|
| index.html | Dashboard with chart visualization | Pie chart, expense form, month navigation |
| table.html | Tabular view of expenses | Sortable table, editing/deletion controls |
| settings.html | Configuration interface | Category management, currency settings, import/export |

Each template includes a common header with navigation links to switch between views, and they share styling from a single CSS file.

```mermaid
classDiagram
    class "index.html" {
        +chartPieChart
        +expenseForm
        +monthNavigation
        +formMessage
    }
    
    class "table.html" {
        +tableContainer
        +expenseForm
        +monthNavigation
        +deleteModal
    }
    
    class "settings.html" {
        +categoriesManager
        +currencySelect
        +startDateInput
        +importExportTools
    }
    
    class "style.css" {
        +darkTheme
        +lightTheme
        +responsiveStyles
        +componentStyles
    }
    
    "index.html" --> "style.css"
    "table.html" --> "style.css"
    "settings.html" --> "style.css"
```

Sources: [internal/web/templates/index.html](), [internal/web/templates/table.html](), [internal/web/templates/settings.html](), [internal/web/templates/style.css]()

## Key Frontend Components

### Navigation System

The navigation system includes:

1. **View Navigation Bar** - Allows switching between dashboard, table, and settings views
2. **Month Navigation** - Enables browsing expenses by month with previous/next buttons

The month navigation component is present in both the dashboard and table views, providing a consistent way to filter expenses by time period.

```javascript
// Month navigation example from index.html
document.getElementById('prevMonth').addEventListener('click', () => {
    currentDate = new Date(
        currentDate.getFullYear(),
        currentDate.getMonth() - 1,
        1
    );
    updateMonthDisplay();
    updateChartAndLegend();
});
```

Sources: [internal/web/templates/index.html:426-447](), [internal/web/templates/table.html:30-34]()

### Expense Form

The expense form component appears in both the dashboard and table views. It allows users to:

1. Add new expenses
2. Edit existing expenses (when accessed from the table view)

The form includes fields for name, category, amount, and date, and submits data via API requests to the backend.

```mermaid
flowchart TD
    UserInput["User Input"] --> ExpenseForm["Expense Form"]
    ExpenseForm --> FormValidation["Validate Form Data"]
    FormValidation --> |"Valid"| APIRequest["PUT /expense API Request"]
    FormValidation --> |"Invalid"| ShowError["Show Error Message"]
    APIRequest --> |"Success"| RefreshData["Refresh Data Display"]
    APIRequest --> |"Error"| ShowAPIError["Show API Error Message"]
```

Sources: [internal/web/templates/index.html:73-110](), [internal/web/templates/table.html:36-72]()

### Chart Visualization

The dashboard view includes a pie chart visualization powered by Chart.js. The chart:

1. Displays expenses grouped by category
2. Updates dynamically when navigating between months
3. Features interactive custom legend with toggle functionality

The chart component relies on several helper functions to process and format data:

| Function | Purpose |
|----------|---------|
| `calculateCategoryBreakdown()` | Groups expenses by category and calculates percentages |
| `createPieChart()` | Renders the Chart.js pie chart with configuration |
| `updateLegend()` | Creates and updates the interactive legend elements |
| `toggleCategory()` | Enables showing/hiding categories in the visualization |

Sources: [internal/web/templates/index.html:49-56](), [internal/web/templates/index.html:143-301]()

### Table Component

The table view provides a detailed list of expenses with the following features:

1. Tabular presentation of all expenses for the selected month
2. Edit and delete functions for each expense entry
3. Sorting capability (by date by default)
4. Confirmation modal for delete operations

```javascript
// Table creation from table.html
function createTable(expenses) {
    if (expenses.length === 0) {
        return `<div class="no-data">No expenses recorded for this month</div>`;
    }
    return `
        <table class="expense-table">
            <thead>...</thead>
            <tbody>
                ${expenses.map(expense => `
                    <tr>
                        <td>${expense.name}</td>
                        <td>${expense.category}</td>
                        <td class="amount">${formatCurrency(expense.amount)}</td>
                        <td class="date-column">${formatDateFromUTC(expense.date)}</td>
                        <td>
                            <button class="delete-button" onclick="editExpense('${expense.id}', ...)">
                                <i class="fa-solid fa-pen-to-square"></i>
                            </button>
                            <button class="delete-button" onclick="showDeleteModal('${expense.id}')">
                                <i class="fa-solid fa-trash-can"></i>
                            </button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}
```

Sources: [internal/web/templates/table.html:75-77](), [internal/web/templates/table.html:195-230]()

### Category Management

The settings view includes a category management system that allows users to:

1. Add new expense categories
2. Remove existing categories
3. Reorder categories using drag and drop
4. Save category changes to the configuration

The component uses modern browser drag-and-drop APIs for intuitive reordering.

```mermaid
flowchart TD
    User --> |"Add"| AddCategory["addCategory()"]
    User --> |"Remove"| RemoveCategory["removeCategory()"]
    User --> |"Reorder"| DragDrop["Drag & Drop Handlers"]
    User --> |"Save"| SaveCategories["saveCategories()"]
    
    AddCategory --> RenderCategories["renderCategories()"]
    RemoveCategory --> RenderCategories
    DragDrop --> RenderCategories
    
    SaveCategories --> API["PUT /categories/edit API"]
```

Sources: [internal/web/templates/settings.html:30-44](), [internal/web/templates/settings.html:142-292]()

### Import/Export System

The settings view provides an import/export system that allows users to:

1. Export expenses as CSV or JSON
2. Import expenses from CSV or JSON files
3. View summaries of import results

The frontend handles file selection and uploads, while the backend processes the files and returns results.

Sources: [internal/web/templates/settings.html:70-92](), [internal/web/templates/settings.html:386-442]()

### Currency and Start Date Settings

The settings view includes configuration options for:

1. Currency symbol selection
2. Start date selection for custom monthly periods

These settings affect how expenses are displayed and how the month navigation works.

Sources: [internal/web/templates/settings.html:46-68](), [internal/web/templates/settings.html:294-356]()

## Styling and Theme System

ExpenseOwl uses a CSS-based theme system with the following features:

1. Dark mode by default
2. Light mode based on system preferences
3. Responsive design that adapts to different screen sizes

### Theme Variables

The application uses CSS variables for theming:

```css
:root {
    /* Dark mode - modern dark blue theme */
    --bg-primary: #081528;
    --bg-secondary: #101f3b;
    --text-primary: #f4f4f4;
    --text-secondary: #b3b3b3;
    --border: #1a365d;
    --accent: #69afde;
}

@media (prefers-color-scheme: light) {
    :root {
        --bg-primary: #f2e5d7;
        --bg-secondary: #faecdd;
        --text-primary: #2e2e2e;
        --text-secondary: #3e3e3e;
        --border: #e6ddd4;
        --accent: #69afde;
    }
}
```

### Responsive Design

The application uses media queries to adapt the UI for different screen sizes:

```mermaid
flowchart TD
    CSS["style.css"] --> BaseStyles["Base Styles"]
    CSS --> ThemeSystem["Theme Variables"]
    CSS --> MediaQueries["Media Queries"]
    
    ThemeSystem --> DarkTheme["Dark Theme (Default)"]
    ThemeSystem --> LightTheme["Light Theme (prefers-color-scheme)"]
    
    MediaQueries --> Desktop["Desktop Styles"]
    MediaQueries --> Tablet["Tablet Styles"]
    MediaQueries --> Mobile["Mobile Styles (max-width: 768px)"]
```

For mobile devices (screens narrower than 768px), the application makes several adjustments:
- Chart container switches to vertical layout
- Date column is hidden in the expense table
- Navigation buttons use more compact spacing
- Currency and import/export sections use vertical layout

Sources: [internal/web/templates/style.css:1-20](), [internal/web/templates/style.css:555-641]()

## Progressive Web App Features

ExpenseOwl implements Progressive Web App (PWA) features to enable offline access and app-like installation:

1. **Service Worker** - Enables offline functionality and caching
2. **Web App Manifest** - Provides metadata for installation

The service worker is registered in the index.html file:

```javascript
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js');
    });
}
```

Sources: [internal/web/templates/index.html:13-19]()

## Data Flow and Component Interaction

The frontend components interact with each other and the backend through a series of JavaScript functions and API calls.

```mermaid
sequenceDiagram
    participant User
    participant DashboardView
    participant TableView
    participant SettingsView
    participant API
    participant Storage

    User->>DashboardView: View expenses chart
    DashboardView->>API: GET /expenses
    API->>Storage: Read expenses
    Storage-->>API: Return expense data
    API-->>DashboardView: JSON response
    DashboardView->>DashboardView: Render chart

    User->>DashboardView: Add expense
    DashboardView->>API: PUT /expense
    API->>Storage: Store expense
    Storage-->>API: Confirm storage
    API-->>DashboardView: Success response
    DashboardView->>DashboardView: Update chart

    User->>TableView: View expense list
    TableView->>API: GET /expenses
    API->>Storage: Read expenses
    Storage-->>API: Return expense data
    API-->>TableView: JSON response
    TableView->>TableView: Render table

    User->>TableView: Edit/Delete expense
    TableView->>API: PUT /expense/edit or DELETE /expense
    API->>Storage: Update storage
    Storage-->>API: Confirm update
    API-->>TableView: Success response
    TableView->>TableView: Update table

    User->>SettingsView: Manage categories
    SettingsView->>API: GET /categories
    API->>Storage: Read configuration
    Storage-->>API: Return configuration
    API-->>SettingsView: JSON response
    SettingsView->>SettingsView: Render categories
```

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/table.html:253-269](), [internal/web/templates/settings.html:358-383]()

## Initialization Process

Each frontend view follows a similar initialization process:

1. Load the HTML template
2. Register event listeners
3. Fetch configuration from the backend
4. Fetch expense data from the backend
5. Render the appropriate components

For example, the dashboard initialization:

```javascript
async function initialize() {
    try {
        // Fetch config response
        const configResponse = await fetch('/categories');
        if (!configResponse.ok) throw new Error('Failed to fetch configuration');
        const config = await configResponse.json();
        const categorySelect = document.getElementById('category');
        categorySelect.innerHTML = config.categories.map(cat => 
            `<option value="${cat}">${cat}</option>`
        ).join('');
        currencySymbol = config.currency;
        startDate = config.startDate;
        // Fetch expenses
        const response = await fetch('/expenses');
        if (!response.ok) throw new Error('Failed to fetch data');
        allExpenses = await response.json();
        // Get unique categories and assign colors
        const uniqueCategories = [...new Set(allExpenses.map(exp => exp.category))];
        assignCategoryColors(uniqueCategories);
        updateMonthDisplay();
        updateChartAndLegend();
    } catch (error) {
        console.error('Failed to initialize dashboard:', error);
    }
}
```

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/table.html:253-269](), [internal/web/templates/settings.html:358-383]()

## Error Handling

The frontend implements error handling for API requests and user interactions:

1. Form validation with error messages
2. API error handling and user feedback
3. Fallback displays for when data is unavailable

For example, in the expense form submission:

```javascript
try {
    const response = await fetch('/expense', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
    });
    const messageDiv = document.getElementById('formMessage');
    if (response.ok) {
        messageDiv.textContent = 'Expense added successfully!';
        messageDiv.className = 'form-message success';
        // Reset form and refresh data...
    } else {
        const error = await response.json();
        messageDiv.textContent = `Error: ${error.error || 'Failed to add expense'}`;
        messageDiv.className = 'form-message error';
    }
} catch (error) {
    console.error('Error adding expense:', error);
    const messageDiv = document.getElementById('formMessage');
    messageDiv.textContent = 'Error: Failed to add expense';
    messageDiv.className = 'form-message error';
}
```

Sources: [internal/web/templates/index.html:456-491](), [internal/web/templates/table.html:346-383]()

---

# Page: Dashboard View

# Dashboard View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/web/templates/index.html](internal/web/templates/index.html)

</details>



## Purpose and Scope

This document describes the Dashboard View component of ExpenseOwl, which serves as the main interface for users to visualize their expense data and add new expenses. The Dashboard View combines a pie chart visualization of expenses by category, a custom interactive legend, cashflow summary, and an expense entry form into a unified interface.

For information about the Table View which provides an alternative tabular visualization of expenses, see [Table View](#3.2). For details about the Settings View which allows configuration of categories and other system options, see [Settings View](#3.3).

## Component Overview

The Dashboard View is the default landing page of ExpenseOwl, providing an intuitive visualization of expenses broken down by category, along with controls for adding new expenses.

```mermaid
flowchart TD
    subgraph "Dashboard View Components"
        NavBar["Navigation Bar"]
        MonthNav["Month Navigation"]
        ChartContainer["Chart Container"]
        CashflowSection["Cashflow Section"]
        ExpenseForm["Expense Form"]
        
        ChartContainer --> PieChart["categoryPieChart"]
        ChartContainer --> Legend["customLegend"]
    end
    
    User --> NavBar
    User --> MonthNav
    User --> ChartContainer
    User --> ExpenseForm
    
    MonthNav --> |"prevMonth/nextMonth"| UpdateDisplay["updateMonthDisplay()"]
    UpdateDisplay --> GetExpenses["getMonthExpenses()"]
    GetExpenses --> UpdateChart["updateChartAndLegend()"]
    
    Legend --> |"Click Category"| ToggleCategory["toggleCategory()"]
    ToggleCategory --> UpdateChart
    
    ExpenseForm --> |"Submit"| SaveExpense["PUT /expense"]
    SaveExpense --> |"Success"| Initialize["initialize()"]
```

Sources: [internal/web/templates/index.html:24-110]()

## HTML Structure

The Dashboard View is organized into several key containers within the main HTML structure:

1. **Navigation Bar** - Contains links to Dashboard, Table View, and Settings
2. **Month Navigation** - Provides controls to navigate between months
3. **Chart Container** - Holds the pie chart and custom legend
4. **Cashflow Section** - Displays income, expenses, and balance (conditional)
5. **Expense Form** - Form for adding new expenses

```mermaid
graph TD
    subgraph "HTML Structure"
        Container["container"]
        Header["header"]
        MonthNav["month-navigation"]
        ChartCont["chart-container"]
        CashflowCont["cashflow-container"]
        FormCont["form-container"]
        
        Container --> Header
        Container --> MonthNav
        Container --> ChartCont
        Container --> CashflowCont
        Container --> FormCont
        
        ChartCont --> ChartBox["chart-box (canvas)"]
        ChartCont --> LegendBox["legend-box"]
        
        CashflowCont --> Income["cashflow-income"]
        CashflowCont --> Expenses["cashflow-expenses"] 
        CashflowCont --> Balance["cashflow-balance"]
        
        FormCont --> Form["expenseForm"]
        Form --> FormControls["form-group controls"]
    end
```

Sources: [internal/web/templates/index.html:24-110]()

## Visualization Components

### Pie Chart Implementation

The dashboard uses Chart.js to create a doughnut chart visualization of expense categories. The chart is instantiated and updated through the `createPieChart()` function.

Key features of the pie chart implementation:

- Uses the Chart.js library for rendering
- Displays categories by their proportion of total expenses
- Uses consistent color coding for categories
- Shows detailed tooltips with amounts and percentages
- Updates dynamically when categories are toggled or month changes

The chart is created with the following configuration:

```
Chart Type: doughnut
Data Structure: Categories and their total amounts 
Colors: Assigned from a predefined color palette
Tooltips: Show category, amount and percentage
Legend: Disabled (custom legend implementation)
```

Sources: [internal/web/templates/index.html:204-237]()

### Custom Legend

Rather than using the built-in Chart.js legend, ExpenseOwl implements a custom interactive legend that:

1. Shows categories sorted by amount (highest first)
2. Displays the amount and percentage for each category
3. Allows toggling categories on/off in the visualization with a click
4. Shows a sum total of all active categories
5. Uses consistent color coding matching the chart

The legend is generated by the `updateLegend()` function which creates HTML elements for each category and adds event listeners for toggling.

Sources: [internal/web/templates/index.html:239-292](), [internal/web/templates/index.html:294-301]()

### Cashflow Summary

The dashboard includes a conditional cashflow summary section that appears only when income entries are present. This section provides a quick overview of:

- Total income
- Total expenses
- Balance (income minus expenses)

The balance is color-coded depending on whether it's positive or negative. The cashflow section is updated by the `updateCashflow()` function.

Sources: [internal/web/templates/index.html:58-71](), [internal/web/templates/index.html:161-202]()

## Navigation and Time Filtering

### Month Navigation

The dashboard features month navigation controls that allow users to move between different months. The current month is displayed between left/right navigation buttons.

Key functions related to month navigation:

- `updateMonthDisplay()`: Updates the month text and disables the next month button if viewing the current month
- `getMonthBounds()`: Determines the date range for the selected month 
- `getMonthExpenses()`: Filters expenses that fall within the selected month range

Sources: [internal/web/templates/index.html:43-47](), [internal/web/templates/index.html:354-360](), [internal/web/templates/index.html:406-412]()

### Custom Monthly Periods

A unique feature of ExpenseOwl is its support for custom monthly periods that don't necessarily start on the 1st of each month. This is controlled by the `startDate` configuration parameter and implemented in the `getMonthBounds()` function.

For example, if `startDate` is set to 15, the "month" period runs from the 15th of one month to the 14th of the next. The implementation handles variations in month lengths and boundary conditions appropriately.

```mermaid
flowchart TD
    Start["getMonthBounds()"] --> CheckStartDate{"startDate == 1?"}
    CheckStartDate -->|"Yes"| StandardMonth["Return standard calendar month"]
    CheckStartDate -->|"No"| CheckDate{"Current date < startDate?"}
    
    CheckDate -->|"Yes"| PrevPeriod["Return period from
    previous month's startDate to
    current month's (startDate-1)"]
    
    CheckDate -->|"No"| CurrentPeriod["Return period from
    current month's startDate to
    next month's (startDate-1)"]
```

Sources: [internal/web/templates/index.html:362-404]()

## Expense Form Implementation

The dashboard includes an embedded form for adding new expenses. The form includes fields for:

- Name of the expense
- Category (dropdown populated from configuration)
- Amount (numeric field)
- Date (defaults to current date)

The form submission is handled by an event listener that:
1. Collects form data and formats it appropriately
2. Submits the data to the `/expense` endpoint via PUT request
3. Displays success/error messages
4. Resets the form on successful submission
5. Reinitializes the dashboard to reflect the new data

Sources: [internal/web/templates/index.html:73-110](), [internal/web/templates/index.html:448-491]()

## Data Flow and State Management

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Dashboard UI"
    participant API as "API Endpoints"
    participant State as "JavaScript State"
    
    Note over State: Key State Variables:
    Note over State: allExpenses, currentDate, categoryColors, disabledCategories
    
    User->>UI: Load Dashboard
    UI->>API: GET /categories
    API-->>UI: Return categories and config
    UI->>API: GET /expenses
    API-->>UI: Return all expenses
    UI->>State: Store expenses and config
    State->>UI: Update visualization
    
    User->>UI: Navigate months
    UI->>State: Update currentDate
    State->>UI: Filter expenses by date
    UI->>UI: Update chart and legend
    
    User->>UI: Toggle category
    UI->>State: Update disabledCategories
    State->>UI: Update chart and legend
    
    User->>UI: Submit expense form
    UI->>API: PUT /expense
    API-->>UI: Confirm success
    UI->>API: GET /expenses (refresh)
    API-->>UI: Return updated expenses
    UI->>State: Update expense data
    State->>UI: Update visualization
```

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/index.html:448-491]()

## Key Functionality Implementation

### Category Coloring

The dashboard assigns consistent colors to expense categories using a predefined color palette. This ensures that categories maintain the same color across different visualizations and when navigating between months.

Key aspects:
- Colors are assigned to categories when the dashboard initializes
- A fixed color palette provides a visually appealing set of colors
- The color assignment is stored in the `categoryColors` object

Sources: [internal/web/templates/index.html:119-131]()

### Currency Formatting

ExpenseOwl supports different currency symbols and formats amounts appropriately based on the configuration. The `formatCurrency()` function handles this formatting, including special cases for currencies that appear after the amount (like "kr" or "zł").

Sources: [internal/web/templates/index.html:133-141]()

### Category Management and Filtering

The dashboard allows interactive filtering of the expense visualization through the custom legend:
- Clicking a category in the legend toggles its visibility in the chart
- The `toggleCategory()` function manages the `disabledCategories` set
- Disabled categories are visually distinguished in the legend
- The chart and totals update dynamically when categories are toggled

Sources: [internal/web/templates/index.html:143-159](), [internal/web/templates/index.html:294-301]()

## Initialization and Startup

When the dashboard loads, the `initialize()` function:
1. Fetches category configuration from the `/categories` endpoint
2. Populates the category dropdown in the expense form
3. Sets the currency symbol and start date from configuration
4. Fetches all expenses from the `/expenses` endpoint
5. Assigns colors to categories
6. Updates the month display
7. Renders the initial chart and legend

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/index.html:492]()

## Browser and Display Compatibility

The Dashboard View includes:
- Responsive design for different screen sizes
- Support for dark/light mode (handled by system CSS)
- PWA support through service worker registration
- Chart.js configuration with theme-appropriate colors

Sources: [internal/web/templates/index.html:3-22](), [internal/web/templates/index.html:329-331]()

---

# Page: Table View

# Table View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/web/templates/table.html](internal/web/templates/table.html)
- [scripts/mock-data-populate.sh](scripts/mock-data-populate.sh)

</details>



## Purpose
This document details the Table View component of ExpenseOwl, which provides users with a tabular display of expense records and functionality to manage those expenses. The Table View complements the Dashboard View (see [Dashboard View](#3.1)) by offering a more detailed and interactive listing of expenses with edit and delete capabilities.

## Overview

The Table View serves as a detailed expense management interface where users can:
- View expenses in a tabular format filtered by month
- Navigate between different months
- Add new expenses
- Edit existing expenses
- Delete expenses

## Structure and Components

The Table View consists of four main components:

1. Month Navigation Bar
2. Expense Entry Form
3. Expense Table
4. Delete Confirmation Modal

### Component Architecture Diagram

```mermaid
graph TD
    TV["Table View"] --> MN["monthNavigation"]
    TV --> EF["expenseForm"]
    TV --> ET["tableContainer"]
    TV --> DM["deleteModal"]
    
    MN --> PB["prevMonth button"]
    MN --> CM["currentMonth display"]
    MN --> NB["nextMonth button"]
    
    EF --> NI["name input"]
    EF --> CI["category select"]
    EF --> AI["amount input"]
    EF --> DI["date input"]
    EF --> SB["submit button"]
    EF --> FM["formMessage"]
    
    ET --> TH["Table Headers"]
    ET --> TR["Expense Rows"]
    TR --> EB["Edit Button"]
    TR --> DB["Delete Button"]
    
    DM --> DC["Delete Confirmation"]
    DM --> CB["Cancel Button"]
    DM --> COB["Confirm Button"]
```

Sources: [internal/web/templates/table.html:11-89]()

## User Interface and Functionality

### Month Navigation
The month navigation component allows users to browse expenses by month, with buttons to navigate to previous or next months. The next month button is disabled when viewing the current month.

```mermaid
sequenceDiagram
    participant User
    participant Nav as "monthNavigation"
    participant Table as "tableContainer"
    
    User->>Nav: Click prevMonth
    activate Nav
    Nav->>Nav: Update currentDate
    Nav->>Nav: Call updateMonthDisplay()
    Nav->>Table: Call updateTable()
    Table-->>User: Display filtered expenses
    deactivate Nav
    
    User->>Nav: Click nextMonth
    activate Nav
    Nav->>Nav: Update currentDate
    Nav->>Nav: Call updateMonthDisplay()
    Nav->>Table: Call updateTable()
    Table-->>User: Display filtered expenses
    deactivate Nav
```

Sources: [internal/web/templates/table.html:30-34](), [internal/web/templates/table.html:277-298]()

### Expense Form
The expense form allows users to add new expenses or edit existing ones. It includes fields for name, category, amount, and date.

Sources: [internal/web/templates/table.html:36-73]()

### Expense Table
The expense table displays the filtered expenses for the selected month in a tabular format. Each row includes:
- Expense name
- Category
- Amount (with currency symbol)
- Date
- Action buttons (edit and delete)

If no expenses exist for the selected month, a message is displayed indicating this.

Sources: [internal/web/templates/table.html:75-77](), [internal/web/templates/table.html:195-230]()

### Delete Modal
The delete modal is a confirmation dialog that appears when a user attempts to delete an expense, requiring explicit confirmation before proceeding.

Sources: [internal/web/templates/table.html:80-89](), [internal/web/templates/table.html:300-334]()

## Data Flow and Processing

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client as "Browser"
    participant TV as "Table View"
    participant API as "API Handlers"
    participant Storage as "Storage System"
    
    Client->>TV: Load page
    activate TV
    TV->>API: GET /categories
    API->>Storage: Fetch configuration
    Storage-->>API: Return config data
    API-->>TV: Return categories, currency, startDate
    TV->>API: GET /expenses
    API->>Storage: Fetch all expenses
    Storage-->>API: Return expense data
    API-->>TV: Return all expenses
    TV->>TV: Call getMonthBounds()
    TV->>TV: Call getMonthExpenses()
    TV->>TV: Call createTable()
    TV->>TV: Call updateTable()
    TV-->>Client: Display populated table
    deactivate TV
```

Sources: [internal/web/templates/table.html:253-275]()

### Add/Edit Expense Flow

```mermaid
sequenceDiagram
    participant User
    participant Form as "expenseForm"
    participant TV as "Table View"
    participant API as "API Handlers"
    
    User->>Form: Fill expense form
    User->>Form: Click submit
    activate Form
    Form->>Form: Prevent default form submission
    Form->>Form: Collect form data
    alt editing existing expense
        Form->>API: PUT /expense/edit?id={editId}
    else adding new expense
        Form->>API: PUT /expense
    end
    API-->>Form: Return response
    alt success
        Form->>Form: Display success message
        Form->>Form: Reset form
        Form->>TV: Call initialize()
        TV->>TV: Refresh data and update table
    else error
        Form->>Form: Display error message
    end
    Form-->>User: Show status message
    deactivate Form
```

Sources: [internal/web/templates/table.html:336-384]()

### Delete Expense Flow

```mermaid
sequenceDiagram
    participant User
    participant TV as "Table View"
    participant Modal as "deleteModal"
    participant API as "API Handlers"
    
    User->>TV: Click delete button
    TV->>Modal: Call showDeleteModal(id)
    Modal-->>User: Display confirmation dialog
    User->>Modal: Click confirm delete
    activate Modal
    Modal->>API: DELETE /expense/delete?id={id}
    API-->>Modal: Return response
    alt success
        Modal->>TV: Call initialize()
        TV->>TV: Refresh data and update table
    else error
        Modal->>User: Show error alert
    end
    Modal->>Modal: Call closeDeleteModal()
    Modal-->>User: Hide dialog
    deactivate Modal
```

Sources: [internal/web/templates/table.html:300-334]()

## Key JavaScript Functions

The Table View implements several key JavaScript functions to handle its functionality:

| Function | Purpose |
|----------|---------|
| `initialize()` | Fetches categories and expenses data, initializes the table |
| `updateMonthDisplay()` | Updates the month navigation display |
| `getMonthBounds()` | Calculates date boundaries for the selected month |
| `getMonthExpenses()` | Filters expenses for the selected month period |
| `createTable()` | Generates HTML for the expense table |
| `updateTable()` | Updates the table with filtered expenses |
| `editExpense()` | Populates the form with data for editing |
| `showDeleteModal()` | Displays the delete confirmation dialog |
| `confirmDelete()` | Handles expense deletion after confirmation |
| `formatCurrency()` | Formats amounts with appropriate currency symbol |
| `formatDateFromUTC()` | Formats dates for display in the table |

Sources: [internal/web/templates/table.html:91-386]()

## Custom Monthly Periods

The Table View supports custom monthly periods through the `startDate` configuration parameter. This allows expense periods to be defined based on a specific start date (e.g., 15th of each month) rather than strict calendar months.

The `getMonthBounds()` function handles the complexity of determining the correct date ranges for these custom periods:

```mermaid
flowchart TD
    A["getMonthBounds(date)"] --> B{"startDate === 1?"}
    B -->|"Yes"| C["Return standard calendar month bounds"]
    B -->|"No"| D["Calculate custom monthly period"]
    D --> E{"date.getDate() < startDate?"}
    E -->|"Yes"| F["Return previous period: prevMonth/startDate to currentMonth/startDate-1"]
    E -->|"No"| G["Return current period: currentMonth/startDate to nextMonth/startDate-1"]
```

Sources: [internal/web/templates/table.html:144-186]()

## Error Handling

The Table View includes several error handling mechanisms:

1. Failed data fetching - Displays a "Failed to load expenses" message
2. Failed expense operations - Shows appropriate error messages in the form
3. Confirmation for destructive actions - Requires confirmation before deleting expenses

Sources: [internal/web/templates/table.html:269-273](), [internal/web/templates/table.html:369-383](), [internal/web/templates/table.html:313-327]()

## Integration with Other Components

The Table View integrates with:

1. API Handlers - For fetching and manipulating expense data
2. Configuration System - For currency symbol and category options
3. Storage System - Indirectly through API handlers for data persistence

The component shares expense data with the Dashboard View, but offers more detailed interactions focused on data management rather than visualization.

## Sample Data Structure

Based on the mock data script, the expense data structure handled by the table includes:

```javascript
{
  name: "Monthly Rent",
  category: "Rent",
  amount: 2000,
  date: "2023-05-14T14:00:00Z"
}
```

Sources: [scripts/mock-data-populate.sh:17-24]()

---

# Page: Settings View

# Settings View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/web/templates/settings.html](internal/web/templates/settings.html)

</details>



The Settings View in ExpenseOwl provides users with configuration options for customizing the expense tracking application. This page handles category management, currency selection, period start date configuration, and data import/export functionality.

This document details the structure, functionality, and implementation of the Settings View. For information about the Dashboard page, see [Dashboard View](#3.1), and for the Table View, see [Table View](#3.2).

## Components Overview

The Settings View consists of four main functional components:

```mermaid
flowchart TD
    subgraph "Settings View"
        Nav["Navigation Bar"]
        CatMgmt["Category Management"]
        CurrencySet["Currency Settings"]
        StartDateSet["Start Date Settings"]
        ImportExport["Import/Export Data"]
    end
    
    Nav --> CatMgmt
    Nav --> CurrencySet
    Nav --> StartDateSet
    Nav --> ImportExport
    
    CatMgmt --> Backend["Backend API"]
    CurrencySet --> Backend
    StartDateSet --> Backend
    ImportExport --> Backend
```

Sources: [internal/web/templates/settings.html:30-91]()

## User Interface Structure

The Settings View is organized into distinct sections, each handling a specific configuration aspect:

```mermaid
flowchart TD
    SettingsPage["settings.html"] --> Header["Navigation Header"]
    SettingsPage --> CategorySection["Category Settings Section"]
    SettingsPage --> SettingsContainer["Settings Container"]
    SettingsPage --> ImportExportSection["Import/Export Section"]
    
    CategorySection --> CategoriesList["categories-list div"]
    CategorySection --> CategoryInput["Category Input Field"]
    CategorySection --> SaveButton["Save Categories Button"]
    
    SettingsContainer --> CurrencySection["Currency Settings"]
    SettingsContainer --> StartDateSection["Start Date Settings"]
    
    CurrencySection --> CurrencySelect["Currency Dropdown"]
    CurrencySection --> SaveCurrencyBtn["Save Currency Button"]
    
    StartDateSection --> StartDateInput["Start Date Input"]
    StartDateSection --> SaveStartDateBtn["Save Start Date Button"]
    
    ImportExportSection --> ExportCSV["Export CSV Link"]
    ImportExportSection --> ExportJSON["Export JSON Link"]
    ImportExportSection --> ImportCSV["Import CSV Button"]
    ImportExportSection --> ImportJSON["Import JSON Button"]
    ImportExportSection --> ImportSummary["Import Summary Display"]
```

Sources: [internal/web/templates/settings.html:11-92]()

## Category Management

The Category Management section allows users to create, delete, and reorder expense categories. These categories are used throughout the application for classifying expenses.

### Features

- Add new custom categories
- Remove existing categories
- Reorder categories using drag-and-drop
- Save category configurations to the backend

### Implementation

The category management functionality is implemented using a combination of HTML structure and JavaScript functions:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Category UI"
    participant JS as "JavaScript Functions"
    participant API as "Backend API"
    
    User->>UI: Add new category
    UI->>JS: Call addCategory()
    JS->>JS: Add to categories array
    JS->>UI: Update displayed categories
    
    User->>UI: Remove category
    UI->>JS: Call removeCategory(index)
    JS->>JS: Remove from categories array
    JS->>UI: Update displayed categories
    
    User->>UI: Drag and drop category
    UI->>JS: Call drag event handlers
    JS->>JS: Reorder categories array
    JS->>UI: Update displayed categories
    
    User->>UI: Click "Save Categories"
    UI->>JS: Call saveCategories()
    JS->>API: PUT /categories/edit
    API->>JS: Response status
    JS->>UI: Show success/error message
```

The JavaScript implementation includes:

1. **Category Handling Functions**:
   - `renderCategories()` - Renders the list of categories with drag handles and delete buttons
   - `addCategory()` - Adds a new category to the list
   - `removeCategory(index)` - Removes a category at the specified index
   - `saveCategories()` - Saves the category list to the backend via API call

2. **Drag-and-Drop Functionality**:
   - `handleDragStart(e)` - Handles the start of a drag operation
   - `handleDragOver(e)` - Handles when an element is dragged over another element
   - `handleDragLeave(e)` - Handles when a dragged element leaves another element
   - `handleDragEnd(e)` - Handles the end of a drag operation
   - `handleDrop(e)` - Handles when a dragged element is dropped
   - `removePlaceholders()` - Removes visual placeholders used during drag operations

Sources: [internal/web/templates/settings.html:33-42](), [internal/web/templates/settings.html:143-292]()

## Currency Settings

The Currency Settings section allows users to select their preferred currency symbol, which is used throughout the application when displaying monetary values.

### Features

- Select from a predefined list of currency symbols
- Save currency preference to the backend

### Implementation

```mermaid
sequenceDiagram
    participant User
    participant UI as "Currency UI"
    participant JS as "JavaScript Functions"
    participant API as "Backend API"
    
    User->>UI: Select currency from dropdown
    User->>UI: Click "Save" button
    UI->>JS: Call saveCurrency()
    JS->>API: PUT /currency
    API->>JS: Response status
    JS->>UI: Show success/error message
```

The currency functionality is implemented with:

1. **Currency Selection**:
   - A dropdown populated with currency codes and symbols from `currencySymbols` object
   - The `populateCurrencySelect()` function renders available currencies
   
2. **Currency Saving**:
   - The `saveCurrency()` function makes a PUT request to `/currency` endpoint
   - Success/error messages are displayed to the user

Sources: [internal/web/templates/settings.html:48-57](), [internal/web/templates/settings.html:95-124](), [internal/web/templates/settings.html:295-329]()

## Start Date Settings

The Start Date Settings section allows users to configure the start date for expense periods. This affects how expenses are grouped by month.

### Features

- Set the day of the month (1-31) when a new expense period begins
- Save start date preference to the backend

### Implementation

```mermaid
sequenceDiagram
    participant User
    participant UI as "Start Date UI"
    participant JS as "JavaScript Functions"
    participant API as "Backend API"
    
    User->>UI: Enter start date value
    User->>UI: Click "Save" button
    UI->>JS: Call saveStartDate()
    JS->>API: PUT /startdate
    API->>JS: Response status
    JS->>UI: Show success/error message
```

The start date functionality is implemented with:

1. **Start Date Input**:
   - A numeric input field constrained to values between 1 and 31
   - The `populateStartDateInput()` function sets the initial value
   
2. **Start Date Saving**:
   - The `saveStartDate()` function makes a PUT request to `/startdate` endpoint
   - Success/error messages are displayed to the user

Sources: [internal/web/templates/settings.html:60-67](), [internal/web/templates/settings.html:332-356]()

## Import/Export Data

The Import/Export section allows users to backup their expense data and restore it from external files.

### Features

- Export expense data as CSV or JSON files
- Import expense data from CSV or JSON files
- View import summary with statistics (processed, imported, skipped)
- Support for adding new categories from imported data

### Implementation

```mermaid
sequenceDiagram
    participant User
    participant UI as "Import/Export UI"
    participant JS as "JavaScript Functions"
    participant API as "Backend API"
    
    %% Export flow
    User->>UI: Click "Export CSV" or "Export JSON"
    UI->>API: GET /export/csv or /export/json
    API->>User: Download file
    
    %% Import flow
    User->>UI: Select file to import
    UI->>JS: Call handleFileUpload()
    JS->>API: POST /import/csv or /import/json
    API->>JS: Import results (JSON)
    JS->>UI: Display import summary
    alt New categories added
        JS->>UI: Reload page after delay
    end
```

The import/export functionality is implemented with:

1. **Export Links**:
   - Direct links to `/export/csv` and `/export/json` endpoints with download attributes
   
2. **Import Handling**:
   - File input elements for CSV and JSON files
   - The `handleFileUpload()` function processes the selected file
   - FormData is used to send the file to the appropriate import endpoint
   - Import summary is displayed with statistics
   - Page is automatically refreshed if new categories are added

Sources: [internal/web/templates/settings.html:71-91](), [internal/web/templates/settings.html:386-442]()

## Backend API Integration

The Settings View communicates with several backend API endpoints:

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/categories` | GET | Fetch categories, currency, and start date | None | JSON with categories array, currency symbol, and start date |
| `/categories/edit` | PUT | Update categories | JSON array of category strings | Success/error status |
| `/currency` | PUT | Update currency | Currency code string | Success/error status |
| `/startdate` | PUT | Update start date | Start date value (1-31) | Success/error status |
| `/export/csv` | GET | Export expenses as CSV | None | CSV file download |
| `/export/json` | GET | Export expenses as JSON | None | JSON file download |
| `/import/csv` | POST | Import expenses from CSV | FormData with file | Import results JSON |
| `/import/json` | POST | Import expenses from JSON | FormData with file | Import results JSON |

Sources: [internal/web/templates/settings.html:276-282](), [internal/web/templates/settings.html:312-318](), [internal/web/templates/settings.html:340-346](), [internal/web/templates/settings.html:399-402]()

## Page Initialization

The Settings View is initialized when the DOM content is loaded:

```mermaid
sequenceDiagram
    participant DOM as "DOM"
    participant JS as "initialize() Function"
    participant API as "Backend API"
    participant UI as "Settings UI"
    
    DOM->>JS: DOMContentLoaded event
    JS->>API: GET /categories
    API->>JS: Configuration data
    JS->>JS: Set categories, currency, and start date
    JS->>UI: Render categories
    JS->>UI: Populate currency select
    JS->>UI: Set start date input
```

The initialization process:

1. Fetches configuration data from the `/categories` endpoint
2. Sets local variables for categories, currency, and start date
3. Renders the UI components with the fetched data
4. Attaches event listeners to UI elements

Sources: [internal/web/templates/settings.html:359-383](), [internal/web/templates/settings.html:445-459]()

## Event Handling

The Settings View uses several event listeners to handle user interactions:

1. Click events for buttons:
   - Add category button
   - Save categories button
   - Save currency button
   - Save start date button

2. Change events for file inputs:
   - CSV file input
   - JSON file input

3. Keypress event for the new category input:
   - Enter key to add a category

4. Drag events for category items:
   - dragstart, dragover, dragleave, dragend, drop

Sources: [internal/web/templates/settings.html:445-459]()

## Error Handling

The Settings View includes error handling for various operations:

1. **Form Validation**:
   - Checks for empty category fields
   - Validates for duplicate categories
   - Ensures at least one category exists before saving

2. **API Error Handling**:
   - Try-catch blocks for all API calls
   - Error messages displayed to users
   - Appropriate UI feedback for failed operations

3. **Import Error Handling**:
   - Validation of file types
   - Display of detailed error messages from the backend
   - Clear feedback on import success or failure

Sources: [internal/web/templates/settings.html:132-140](), [internal/web/templates/settings.html:270-291](), [internal/web/templates/settings.html:436-440]()

---

# Page: Styling and Themes

# Styling and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notifications.yml](.github/workflows/notifications.yml)
- [internal/web/templates/style.css](internal/web/templates/style.css)

</details>



This document details the styling and theming system used in ExpenseOwl. It covers the CSS structure, theme implementation, component styling, and responsive design approach. For information about Progressive Web App features, see [Progressive Web App Features](#3.5).

## Overview

ExpenseOwl implements a modern, responsive design system with support for both dark and light themes. The styling architecture is built around CSS variables (custom properties) that enable dynamic theme switching based on user preference.

```mermaid
flowchart TD
    subgraph "Styling Architecture"
        cssVars["CSS Variables"]
        darkTheme["Dark Theme Variables"]
        lightTheme["Light Theme Variables"]
        mediaQuery["Media Query Logic"]
        components["UI Components"]
        
        cssVars --> darkTheme
        cssVars --> lightTheme
        mediaQuery --> |"Switches between"| darkTheme
        mediaQuery --> |"Switches between"| lightTheme
        darkTheme --> |"Applied to"| components
        lightTheme --> |"Applied to"| components
    end
```

Sources: [internal/web/templates/style.css:1-20]()

## Theme Architecture

The theming system is built on CSS custom properties (variables) defined in the root scope and overridden based on color scheme preference.

### CSS Variables Approach

ExpenseOwl uses a set of core variables that control colors throughout the application:

| Variable | Purpose | Dark Theme | Light Theme |
|----------|---------|------------|-------------|
| `--bg-primary` | Primary background | #081528 | #f2e5d7 |
| `--bg-secondary` | Secondary background | #101f3b | #faecdd |
| `--text-primary` | Primary text | #f4f4f4 | #2e2e2e |
| `--text-secondary` | Secondary text | #b3b3b3 | #3e3e3e |
| `--border` | Borders | #1a365d | #e6ddd4 |
| `--accent` | Accent elements | #69afde | #69afde |

This approach allows consistent theming across all UI components while requiring minimal code changes to support both themes.

```mermaid
graph TD
    subgraph "Theme Implementation"
        root["Root CSS Variables"]
        dark["Dark Theme Definitions"]
        light["Light Theme Definitions"]
        mediaQuery["@media (prefers-color-scheme: light)"]
        components["UI Components"]
        
        root --> dark
        mediaQuery --> light
        dark --> |"Default theme"| components
        light --> |"Overrides when light preferred"| components
    end
```

Sources: [internal/web/templates/style.css:1-20]()

### Dark/Light Theme Implementation

The dark theme is defined as the default in the `:root` selector, while the light theme is implemented through a media query that targets the user's system preference:

```
:root {
    /* Dark mode - modern dark blue theme */
    --bg-primary: #081528;
    --bg-secondary: #101f3b;
    --text-primary: #f4f4f4;
    ...
}

@media (prefers-color-scheme: light) {
    :root {
        --bg-primary: #f2e5d7;
        --bg-secondary: #faecdd;
        --text-primary: #2e2e2e;
        ...
    }
}
```

Components automatically adapt their appearance based on these variables without requiring separate light/dark stylesheets.

Sources: [internal/web/templates/style.css:1-20](), [internal/web/templates/style.css:61-65]()

## Component Styling

ExpenseOwl's UI components use consistent styling patterns to maintain visual coherence throughout the application.

### Navigation and Controls

Buttons and navigation elements share a common visual language with rounded corners, subtle borders, and hover effects:

```mermaid
classDiagram
    class "NavButton" {
        border-radius: 9999px
        padding: 0.5rem 1.25rem
        transition effects
        hover states
    }
    
    class "ViewButton" {
        border-radius: 9999px
        padding: 0.5rem 1rem
        active state
        hover states
    }
    
    class "ModalButton" {
        border-radius: 9999px
        padding: 0.5rem 1.25rem
        variant: confirm
    }
    
    "NavButton" <|-- "ViewButton" : shares-styling
    "NavButton" <|-- "ModalButton" : shares-styling
```

Sources: [internal/web/templates/style.css:50-87](), [internal/web/templates/style.css:188-208](), [internal/web/templates/style.css:323-352]()

### Content Containers

Content areas use consistent styling with the secondary background color, rounded corners, and appropriate padding:

- Chart container: [internal/web/templates/style.css:96-105]()
- Form container: [internal/web/templates/style.css:643-648]()
- Expense table: [internal/web/templates/style.css:241-263]()

### Interactive Elements

Form controls and interactive elements maintain consistency through:
- Unified input styling: [internal/web/templates/style.css:668-682]()
- Consistent focus states: [internal/web/templates/style.css:678-682]()
- Standardized hover effects: [internal/web/templates/style.css:75-82]()

Sources: [internal/web/templates/style.css:643-712]()

## Responsive Design

ExpenseOwl implements a responsive design approach that adapts the UI for different screen sizes, focusing on mobile compatibility.

### Breakpoint Strategy

The application uses a main breakpoint at 768px to switch between desktop and mobile layouts:

```mermaid
flowchart LR
    subgraph "Responsive Layout Flow"
        desktop["Desktop Layout"]
        mobile["Mobile Layout"]
        mediaQuery["@media (max-width: 768px)"]
        
        desktop --> |"Adapts via"| mediaQuery
        mediaQuery --> mobile
    end
```

Sources: [internal/web/templates/style.css:555-641]()

### Key Responsive Adaptations

When the viewport width is below 768px, the following changes occur:

| Component | Desktop Behavior | Mobile Adaptation |
|-----------|------------------|-------------------|
| Chart container | Horizontal layout | Vertical layout |
| Chart size | 380px height | 300px max height |
| Date column in tables | Visible | Hidden |
| Navigation buttons | Normal padding | Reduced padding & font size |
| Cashflow display | Horizontal row | Vertical stack |
| Settings container | Two-column layout | Single column |
| Export buttons | Horizontal row | Vertical stack |

The responsive approach ensures usability across devices while maintaining visual consistency.

Sources: [internal/web/templates/style.css:556-641]()

## Component-Specific Styling

### Chart and Visualization

The chart component uses a flexible container with specific styling for the chart itself and the accompanying legend:

```mermaid
flowchart TD
    subgraph "Chart Component Styling"
        chartContainer["chart-container"]
        chartBox["chart-box"]
        legendBox["legend-box"]
        legendItem["legend-item"]
        colorBox["color-box"]
        
        chartContainer --> chartBox
        chartContainer --> legendBox
        legendBox --> legendItem
        legendItem --> colorBox
    end
```

The chart legend implements interactive styling for disabled categories, adjusting opacity and adding a visual indicator.

Sources: [internal/web/templates/style.css:96-176]()

### Form Elements

Forms use a grid-based layout with consistent styling for inputs, selects, and feedback messages:

```mermaid
flowchart TD
    subgraph "Form Component Hierarchy"
        formContainer["form-container"]
        expenseForm["expense-form"] 
        formGroup["form-group"]
        inputs["input/select elements"]
        formMessage["form-message"]
        
        formContainer --> expenseForm
        expenseForm --> formGroup
        formGroup --> inputs
        expenseForm --> formMessage
    end
```

Form feedback messages use CSS transitions for smooth appearance/disappearance and have specific styling for success and error states.

Sources: [internal/web/templates/style.css:643-712]()

### Modal Dialogs

Modals implement a fixed-position overlay with centered content and a semi-transparent background. The system uses CSS transitions and display properties to control modal visibility.

Sources: [internal/web/templates/style.css:290-352]()

### Category Management

Category items use a pill-style appearance with drag-and-drop support, including visual indicators for the dragging state:

```mermaid
flowchart LR
    subgraph "Category Item States"
        normal["Normal State"]
        dragging["Dragging State (opacity: 0.5)"]
        dragOver["Drag-Over State (dashed border)"]
        
        normal --> dragging
        normal --> dragOver
    end
```

Sources: [internal/web/templates/style.css:354-397]()

## Typography and Base Styling

ExpenseOwl uses a system font stack for optimal performance and native appearance:

```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
```

The base styling establishes:
- Zero margin/padding on the body
- A line height of 1.6 for readability
- Font colors based on theme variables

Sources: [internal/web/templates/style.css:22-29]()

## Special Visual Effects

The styling system includes several special visual effects:

1. Tooltips for view buttons with animation: [internal/web/templates/style.css:214-238]()
2. Progress indicators for import operations: [internal/web/templates/style.css:510-523]()
3. Color-coded cashflow indicators: [internal/web/templates/style.css:450-479]()

These effects enhance the user experience without compromising the clean interface design.

Sources: [internal/web/templates/style.css:214-238](), [internal/web/templates/style.css:510-523](), [internal/web/templates/style.css:450-479]()

## Conclusion

The styling and theme system in ExpenseOwl demonstrates a modern approach to web application design with:

1. CSS variables for flexible theming
2. Responsive design principles for cross-device compatibility
3. Consistent component styling for visual coherence
4. Support for both light and dark themes based on user preference

This approach ensures a consistent user experience while adapting to different devices and user preferences.

---

# Page: Progressive Web App Features

# Progressive Web App Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/web/templates/chart.min.js](internal/web/templates/chart.min.js)
- [internal/web/templates/fa.min.css](internal/web/templates/fa.min.css)
- [internal/web/templates/pwa/icon-192.png](internal/web/templates/pwa/icon-192.png)
- [internal/web/templates/pwa/icon-512.png](internal/web/templates/pwa/icon-512.png)
- [internal/web/templates/sw.js](internal/web/templates/sw.js)
- [internal/web/templates/webfonts/fa-brands-400.woff2](internal/web/templates/webfonts/fa-brands-400.woff2)
- [internal/web/templates/webfonts/fa-regular-400.woff2](internal/web/templates/webfonts/fa-regular-400.woff2)

</details>



## Introduction

This document outlines the Progressive Web App (PWA) features implemented in ExpenseOwl. PWAs combine the best of web and mobile apps, allowing users to install the application on their devices and use it in a manner similar to native apps while being delivered through the web.

For information about other frontend components such as the Dashboard or Table View, see [Frontend Components](#3).

## PWA Components Architecture

ExpenseOwl implements its Progressive Web App capabilities through two primary components:

```mermaid
graph TD
    swjs["sw.js Service Worker"]
    manifest["manifest.json"]
    initialize["initialize Function"]
    pwaIcons["PWA Icons"]
    
    initialize -->|"registers"| swjs
    manifest -->|"references"| pwaIcons
    swjs -->|"handles network requests"| fetchEvents["fetch events"]
    manifest -->|"enables"| installCap["Installation Capability"]
```

The service worker (`sw.js`) handles network requests, while the manifest file provides metadata that enables installation on user devices.

Sources:
- `internal/web/templates/sw.js`
- System Architecture Diagram (Frontend Component Architecture)

## Service Worker Implementation

The service worker in ExpenseOwl is implemented in the `sw.js` file. The current implementation is minimal and focused on establishing the foundation for PWA capabilities:

```javascript
self.addEventListener('fetch', (event) => {
    // Pass through all requests directly to network
    event.respondWith(fetch(event.request));
});
```

This implementation:
- Registers a listener for `fetch` events that occur when the application makes network requests
- Uses `event.respondWith()` to handle these requests
- Simply passes requests through to the network with `fetch(event.request)` without caching

Sources:
- `internal/web/templates/sw.js`

## Service Worker Registration

The service worker is registered during the application initialization process. Based on the Frontend Component Architecture diagram, this is handled by the `initialize` function:

```mermaid
sequenceDiagram
    participant initFunc["initialize Function"]
    participant browser["Browser API"]
    participant swjs["sw.js"]
    
    initFunc->>browser: "navigator.serviceWorker.register('sw.js')"
    browser->>swjs: "Install service worker"
    swjs->>browser: "Installation complete"
    browser->>swjs: "Activate service worker"
    swjs->>browser: "Activation complete"
    Note over swjs: "Now handling fetch events"
```

This registration makes the service worker active for the application, enabling it to intercept network requests as shown in the implementation.

Sources:
- System Architecture Diagram (Frontend Component Architecture)
- `internal/web/templates/sw.js`

## Web App Manifest

The web app manifest (`manifest.json`) file contains metadata that enables the installation of ExpenseOwl as a PWA. Though the specific content is not visible in the provided code snippets, the manifest typically includes:

| Property | Description | Typical Value |
|----------|-------------|---------------|
| `name` | Full application name | "ExpenseOwl" |
| `short_name` | Name for home screen | "ExpenseOwl" |
| `icons` | Array of app icons | Various size icons |
| `start_url` | URL to load on launch | "./" or "/index.html" |
| `display` | Display mode | "standalone" |
| `background_color` | Splash screen color | Application background color |
| `theme_color` | Browser UI color | Application primary color |

The manifest file is referenced in the HTML documents, enabling browsers to detect that ExpenseOwl can be installed as a PWA.

Sources:
- System Architecture Diagram (Frontend Component Architecture)

## Integration with ExpenseOwl UI Components

The PWA features integrate with ExpenseOwl's broader UI architecture as follows:

```mermaid
graph TD
    indexHTML["index.html - Dashboard"]
    tableHTML["table.html - Table View"]
    settingsHTML["settings.html - Settings"]
    
    indexHTML -->|"references"| initializeJS["initialize Function"]
    tableHTML -->|"references"| initializeJS
    settingsHTML -->|"references"| initializeJS
    
    initializeJS -->|"registers"| serviceWorker["sw.js"]
    
    indexHTML -->|"links to"| manifest["manifest.json"]
    tableHTML -->|"links to"| manifest
    settingsHTML -->|"links to"| manifest
    
    serviceWorker -->|"intercepts requests from"| allViews["All Views"]
```

This diagram illustrates how the PWA components interact with the main application views. The `initialize` function registers the service worker, and all HTML templates link to the manifest file.

Sources:
- System Architecture Diagram (Frontend Component Architecture)
- `internal/web/templates/sw.js`

## Current PWA Capabilities and Limitations

Based on the implementation in `sw.js`, ExpenseOwl's current PWA capabilities include:

| Capability | Status | Description |
|------------|--------|-------------|
| Installation | ✅ Supported | Users can install ExpenseOwl on their devices |
| App-like Experience | ✅ Supported | Runs as standalone app without browser UI |
| Custom App Icon | ✅ Supported | Uses icons defined in manifest |
| Offline Support | ❌ Not implemented | Current service worker doesn't cache resources |
| Background Sync | ❌ Not implemented | No support for syncing offline changes |
| Push Notifications | ❌ Not implemented | No notification capabilities |

The simple pass-through service worker implementation establishes the PWA infrastructure but doesn't yet provide advanced capabilities like offline access.

Sources:
- `internal/web/templates/sw.js`

## User Installation Experience

When users visit ExpenseOwl in a PWA-compatible browser, they can install the application on their device:

```mermaid
flowchart TD
    userVisit["User visits ExpenseOwl"]
    browserDetect["Browser detects PWA capabilities"]
    installPrompt["Installation prompt appears"]
    userConfirm["User confirms installation"]
    appInstalled["ExpenseOwl installed on device"]
    appLaunch["User launches from home screen"]
    
    userVisit --> browserDetect
    browserDetect --> installPrompt
    installPrompt --> userConfirm
    userConfirm --> appInstalled
    appInstalled --> appLaunch
```

Once installed, users can launch ExpenseOwl directly from their device's home screen or app drawer, with the application running in a standalone window that resembles a native app.

Sources:
- System Architecture Diagram (Frontend Component Architecture)

## Enhancement Opportunities

The current PWA implementation could be enhanced to provide a more robust user experience:

| Enhancement | Implementation Approach | Benefit |
|------------|-------------------------|---------|
| Offline Support | Add caching in service worker | App works without internet connection |
| Offline Data | Use IndexedDB for local storage | Users can view/add expenses offline |
| Background Sync | Implement Background Sync API | Changes made offline sync when online |
| Push Notifications | Implement Web Push API | Send reminders and budget alerts |

An enhanced service worker implementation might include resource caching:

```javascript
// Example of enhanced service worker (not current implementation)
self.addEventListener('fetch', (event) => {
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                // Return cached response if available
                if (response) {
                    return response;
                }
                
                // Otherwise fetch from network and cache
                return fetch(event.request)
                    .then(response => {
                        // Cache the response
                        const responseToCache = response.clone();
                        caches.open('expenseowl-cache')
                            .then(cache => {
                                cache.put(event.request, responseToCache);
                            });
                        
                        return response;
                    });
            })
    );
});
```

This would enable ExpenseOwl to function even when the user's device is offline, providing a more resilient user experience.

Sources:
- `internal/web/templates/sw.js`
- System Architecture Diagram (Frontend Component Architecture)

---

# Page: Backend Components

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

# Page: API Handlers

# API Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/handlers.go](internal/api/handlers.go)

</details>



## Purpose and Scope

This document provides detailed information about the API handlers in ExpenseOwl, which serve as the interface between the frontend and backend components. These handlers process HTTP requests, manage expense data, and handle configuration operations. This page focuses on the implementation of API endpoints, request processing, and response formatting.

For information about the import/export functionality, see [Import/Export System](#4.2). For details on the storage implementation used by these handlers, see [Storage System](#4.3).

## Handler Structure and Initialization

The API handlers are implemented as methods on the `Handler` struct, which encapsulates access to both the storage system and application configuration.

```mermaid
classDiagram
    class Handler {
        +storage: Storage
        +config: *Config
        +NewHandler(s Storage, cfg *Config) *Handler
        +GetCategories(w http.ResponseWriter, r *http.Request)
        +EditCategories(w http.ResponseWriter, r *http.Request)
        +EditCurrency(w http.ResponseWriter, r *http.Request)
        +EditStartDate(w http.ResponseWriter, r *http.Request)
        +AddExpense(w http.ResponseWriter, r *http.Request)
        +EditExpense(w http.ResponseWriter, r *http.Request)
        +GetExpenses(w http.ResponseWriter, r *http.Request)
        +DeleteExpense(w http.ResponseWriter, r *http.Request)
        +ServeTableView(w http.ResponseWriter, r *http.Request)
        +ServeSettingsPage(w http.ResponseWriter, r *http.Request)
        +ServeStaticFile(w http.ResponseWriter, r *http.Request)
    }
```

The handler is initialized with a storage implementation and configuration object:

Sources: [internal/api/handlers.go:14-23]()

## Request and Response Types

The API handlers use several defined structures for processing requests and formatting responses:

| Type | Purpose | Fields |
|------|---------|--------|
| `ErrorResponse` | Standard error response format | `Error` (string) |
| `ExpenseRequest` | Format for incoming expense data | `Name` (string), `Category` (string), `Amount` (float64), `Date` (time.Time) |
| `ConfigResponse` | Format for configuration data | `Categories` ([]string), `Currency` (string), `StartDate` (int) |

Sources: [internal/api/handlers.go:26-41]()

## API Endpoints

The API handlers can be grouped into three main categories:

```mermaid
flowchart TD
    Client["Frontend Client"]
    
    subgraph "Configuration Endpoints"
        Config1["GetCategories (GET)"]
        Config2["EditCategories (PUT)"]
        Config3["EditCurrency (PUT)"]
        Config4["EditStartDate (PUT)"]
    end
    
    subgraph "Expense Management Endpoints"
        Expense1["AddExpense (PUT)"]
        Expense2["EditExpense (PUT)"]
        Expense3["GetExpenses (GET)"]
        Expense4["DeleteExpense (DELETE)"]
    end
    
    subgraph "View Serving Endpoints"
        View1["ServeTableView (GET)"]
        View2["ServeSettingsPage (GET)"]
        View3["ServeStaticFile (GET)"]
    end
    
    Client --> Config1
    Client --> Config2
    Client --> Config3
    Client --> Config4
    
    Client --> Expense1
    Client --> Expense2
    Client --> Expense3
    Client --> Expense4
    
    Client --> View1
    Client --> View2
    Client --> View3
```

Sources: [internal/api/handlers.go:43-269]()

### Configuration Endpoints

#### GetCategories

Returns the current configuration including categories, currency, and start date.

- **Method**: GET
- **Path**: Not explicitly defined in the code (must be registered elsewhere)
- **Response**: JSON object containing categories, currency, and start date

Sources: [internal/api/handlers.go:43-55]()

#### EditCategories

Updates the expense categories.

- **Method**: PUT
- **Path**: Not explicitly defined in the code
- **Request Body**: JSON array of strings (category names)
- **Response**: Success status or error

Sources: [internal/api/handlers.go:57-72]()

#### EditCurrency

Updates the currency symbol.

- **Method**: PUT
- **Path**: Not explicitly defined in the code
- **Request Body**: JSON string (currency symbol)
- **Response**: Success status or error

Sources: [internal/api/handlers.go:74-89]()

#### EditStartDate

Updates the monthly start date.

- **Method**: PUT
- **Path**: Not explicitly defined in the code
- **Request Body**: JSON integer (day of month)
- **Response**: Success status or error

Sources: [internal/api/handlers.go:91-106]()

### Expense Management Endpoints

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant Handler as "API Handler"
    participant Storage as "Storage Interface"
    participant Config as "Configuration"
    
    Client->>Handler: AddExpense (PUT)
    Handler->>Handler: Decode and validate request
    Handler->>Config: Validate expense data
    Handler->>Storage: SaveExpense()
    Storage-->>Handler: Success/Error
    Handler-->>Client: JSON Response
    
    Client->>Handler: EditExpense (PUT with ID)
    Handler->>Handler: Decode and validate request
    Handler->>Config: Validate expense data
    Handler->>Storage: EditExpense()
    Storage-->>Handler: Success/Error
    Handler-->>Client: JSON Response
    
    Client->>Handler: GetExpenses (GET)
    Handler->>Storage: GetAllExpenses()
    Storage-->>Handler: All expenses
    Handler-->>Client: JSON array of expenses
    
    Client->>Handler: DeleteExpense (DELETE with ID)
    Handler->>Storage: DeleteExpense(id)
    Storage-->>Handler: Success/Error
    Handler-->>Client: JSON Response
```

#### AddExpense

Adds a new expense to the system.

- **Method**: PUT
- **Path**: Not explicitly defined in the code
- **Request Body**: JSON object with expense details (name, category, amount, date)
- **Response**: The saved expense or error

Sources: [internal/api/handlers.go:108-140]()

#### EditExpense

Edits an existing expense.

- **Method**: PUT
- **Path**: With query parameter `id`
- **Request Body**: JSON object with updated expense details
- **Response**: The updated expense or error

Sources: [internal/api/handlers.go:142-186]()

#### GetExpenses

Retrieves all expenses.

- **Method**: GET
- **Path**: Not explicitly defined in the code
- **Response**: JSON array of all expenses or error

Sources: [internal/api/handlers.go:188-201]()

#### DeleteExpense

Deletes an expense.

- **Method**: DELETE
- **Path**: With query parameter `id`
- **Response**: Success status or error

Sources: [internal/api/handlers.go:231-255]()

### View Serving Endpoints

These endpoints deliver HTML templates for the different views in the application.

#### ServeTableView

Serves the HTML for the table view.

- **Method**: GET
- **Path**: Not explicitly defined in the code
- **Response**: HTML content for the table view

Sources: [internal/api/handlers.go:203-215]()

#### ServeSettingsPage

Serves the HTML for the settings page.

- **Method**: GET
- **Path**: Not explicitly defined in the code
- **Response**: HTML content for the settings page

Sources: [internal/api/handlers.go:217-229]()

#### ServeStaticFile

Serves static files (CSS, JavaScript, images).

- **Method**: GET
- **Path**: Path to the static file
- **Response**: The requested static file

Sources: [internal/api/handlers.go:258-269]()

## Error Handling

All API handlers follow a consistent error handling pattern:

1. Check for the correct HTTP method
2. Validate request parameters and body
3. Process the request through the storage or configuration system
4. Return appropriate HTTP status codes and error messages for any failures

Common error response scenarios include:
- Method not allowed (405)
- Bad request for invalid input (400)
- Not found for missing resources (404)
- Internal server error for storage failures (500)

Sources: [internal/api/handlers.go:44-47](), [internal/api/handlers.go:130-138](), [internal/api/handlers.go:176-183]()

## Helper Functions

### writeJSON

A utility function used by all handlers to send JSON responses with the correct headers.

```go
func writeJSON(w http.ResponseWriter, status int, v interface{}) {
    w.Header().Set("Content-Type", "application/json")
    w.WriteHeader(status)
    json.NewEncoder(w).Encode(v)
}
```

Sources: [internal/api/handlers.go:271-275]()

## API Handlers in System Context

```mermaid
flowchart TD
    subgraph "Frontend"
        WebUI["Web UI"]
        Dashboard["Dashboard View"]
        TableView["Table View"]
        SettingsView["Settings View"]
    end
    
    subgraph "API Handlers"
        direction TB
        ConfigHandlers["Configuration Handlers
        - GetCategories
        - EditCategories
        - EditCurrency
        - EditStartDate"]
        
        ExpenseHandlers["Expense Handlers
        - AddExpense
        - EditExpense
        - GetExpenses
        - DeleteExpense"]
        
        ViewHandlers["View Handlers
        - ServeTableView
        - ServeSettingsPage
        - ServeStaticFile"]
    end
    
    subgraph "Backend Components"
        Storage["Storage Interface"]
        Config["Configuration"]
    end
    
    WebUI --> ConfigHandlers
    WebUI --> ExpenseHandlers
    WebUI --> ViewHandlers
    
    ConfigHandlers --> Config
    ExpenseHandlers --> Storage
    ExpenseHandlers --> Config
    ViewHandlers --> WebEmbed["Web Templates"]
    
    Dashboard --> WebUI
    TableView --> WebUI
    SettingsView --> WebUI
```

Sources: [internal/api/handlers.go:14-17](), [internal/api/handlers.go:43-269]()

The API handlers form the bridge between the frontend components and the backend services. They validate requests, process data, and ensure proper error handling throughout the application.

---

# Page: Import/Export System

# Import/Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/api/import-export.go](internal/api/import-export.go)
- [kubernetes/README.md](kubernetes/README.md)

</details>



## Purpose and Scope

This document describes the Import/Export System in ExpenseOwl, a critical backend component that enables users to transfer expense data into and out of the application. The system supports both CSV and JSON formats for seamless data migration, backup, and restoration. For information about the user interface aspects of import/export operations, see [Settings View](#3.3).

The Import/Export System provides four primary functions:
- Exporting all expense data to CSV format
- Exporting all expense data to JSON format
- Importing expense data from CSV files
- Importing expense data from JSON files

Sources: [internal/api/import-export.go:1-335](), [README.md:219-236]()

## System Architecture

The Import/Export System is implemented as part of the API handler layer in ExpenseOwl. It processes file uploads for imports and generates file downloads for exports, acting as a bridge between the storage system and the user interface.

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        UI["Settings UI"]
        ExportBtn["Export Buttons"]
        ImportForm["Import Form"]
    end

    subgraph "Backend Layer"
        API["API Layer"]
        subgraph "Import/Export System"
            direction LR
            ExportCSV["ExportCSV"]
            ExportJSON["ExportJSON"]
            ImportCSV["ImportCSV"]
            ImportJSON["ImportJSON"]
        end
        Config["Configuration System"]
        Storage["Storage System"]
    end

    UI --> ExportBtn
    UI --> ImportForm
    ExportBtn --> |"GET /export/csv or\nGET /export/json"| API
    ImportForm --> |"POST /import/csv or\nPOST /import/json"| API
    
    API --> ExportCSV
    API --> ExportJSON
    API --> ImportCSV
    API --> ImportJSON
    
    ImportCSV --> Config
    ImportJSON --> Config
    ExportCSV --> Storage
    ExportJSON --> Storage
    ImportCSV --> Storage
    ImportJSON --> Storage
```

Sources: [internal/api/import-export.go:18-334]()

## Data Flow

The Import/Export System handles data movement in two directions - extracting data for export and processing incoming data for import. Each operation follows distinct steps to ensure data integrity.

```mermaid
flowchart TB
    User["User"]
    UI["Web UI"]
    
    subgraph "Export Process"
        direction TB
        ExportReq["Export Request"]
        GetData["Retrieve All Expenses"]
        Format["Format Data (CSV/JSON)"]
        SetHeaders["Set Response Headers"]
        Download["File Download"]
    end
    
    subgraph "Import Process"
        direction TB
        ImportReq["Import Request"]
        ParseFile["Parse Multipart Form"]
        ProcessFile["Parse File (CSV/JSON)"]
        ValidateData["Validate Data"]
        ProcessRows["Process Each Record"]
        MapCategories["Map Categories"]
        SaveRecords["Save Valid Records"]
        UpdateCategories["Update Categories"]
        Response["Return Import Summary"]
    end
    
    User --> |"Requests Export"| UI
    User --> |"Uploads File"| UI
    UI --> ExportReq
    UI --> ImportReq
    
    ExportReq --> GetData --> Format --> SetHeaders --> Download --> User
    ImportReq --> ParseFile --> ProcessFile --> ValidateData --> ProcessRows --> MapCategories --> SaveRecords --> UpdateCategories --> Response --> UI
```

Sources: [internal/api/import-export.go:18-334]()

## Export Functionality

The Export system provides two formats for exporting expense data: CSV and JSON. Both endpoints retrieve all expense records from storage and format them appropriately for download.

### CSV Export

The CSV export function (`ExportCSV`) retrieves all expenses and writes them to a CSV file with the following columns:
- ID (expense identifier)
- Name (expense description)
- Category
- Amount
- Date

Special characters like commas in expense names are handled by replacing them with semicolons to maintain CSV format integrity.

Source code: [internal/api/import-export.go:18-45]()

### JSON Export

The JSON export function (`ExportJSON`) retrieves all expenses and formats them as a pretty-printed JSON array. This format preserves all expense attributes and is ideal for backups as it maintains the original data structure used internally by ExpenseOwl.

Source code: [internal/api/import-export.go:47-70]()

## Import Functionality

The Import system supports ingesting expense data from both CSV and JSON files. Both methods follow similar processing logic but with format-specific parsing.

### CSV Import

The CSV import process handles files with flexible column ordering but requires specific columns to be present:

1. **File Processing**:
   - Parses the uploaded multipart form (10MB max file size)
   - Validates CSV structure and identifies required columns (name, category, amount, date)
   - Column identification is case-insensitive

2. **Data Validation**:
   - Ensures each row has the required fields
   - Validates amount values as positive numbers
   - Attempts to parse dates using multiple common formats
   - Sanitizes text fields to prevent invalid characters

3. **Category Handling**:
   - Maps incoming category names to existing categories (case-insensitive matching)
   - Tracks new categories encountered during import
   - Updates the system's category list to include new categories

4. **Record Throttling**:
   - Implements a 10ms delay between saving records to reduce disk overhead
   - This limits import speed to approximately 100 records per second

Source code: [internal/api/import-export.go:72-230]()

### JSON Import

The JSON import function follows similar processing logic to CSV but expects data in a specific JSON format:

1. **File Processing**:
   - Parses the uploaded multipart form (10MB max file size)
   - Decodes the JSON data into expense objects

2. **Data Validation and Processing**:
   - Validates each expense record for required fields
   - Sanitizes text fields and converts timestamps to UTC
   - Handles missing or invalid fields with appropriate logging

3. **Category Handling**:
   - Performs the same category mapping and tracking as the CSV import
   - Updates the system configuration with new categories

Source code: [internal/api/import-export.go:232-334]()

## Date Format Support

A notable feature of the import system is its robust date parsing capability, especially for CSV imports. The system attempts to parse dates using multiple common formats:

| Format | Example |
|--------|---------|
| RFC3339 | 2006-01-02T15:04:05Z07:00 |
| SQL Timestamp | 2006-01-02 15:04:05 |
| ISO Date | 2006-01-02 |
| US Date | 01/02/2006 |
| European Date | 02/01/2006 |
| Month name formats | Jan 2, 2006 or 2 Jan 2006 |
| Full month name | January 2, 2006 |
| ISO without timezone | 2006-01-02T15:04:05 |

All imported dates are converted to UTC for consistency in the storage system.

Sources: [internal/api/import-export.go:174-184]()

## API Endpoints

The Import/Export System exposes four HTTP endpoints:

| Endpoint | Method | Description | Response |
|----------|--------|-------------|----------|
| `/export/csv` | GET | Exports all expenses as CSV | CSV file download |
| `/export/json` | GET | Exports all expenses as JSON | JSON file download |
| `/import/csv` | POST | Imports expenses from CSV | JSON summary response |
| `/import/json` | POST | Imports expenses from JSON | JSON summary response |

The import endpoints require file uploads using multipart/form-data with a form field named "file".

Sources: [internal/api/import-export.go:18-334]()

## Import Response Format

Both import endpoints return a JSON response with a summary of the import operation:

```json
{
  "status": "success",
  "imported": 42,         // Number of successfully imported records
  "new_categories": [],    // Array of new categories added
  "skipped": 3,            // Number of records skipped due to validation errors
  "total_processed": 45    // Total number of records processed
}
```

This response allows the UI to display meaningful feedback about the import process.

Sources: [internal/api/import-export.go:222-228](), [internal/api/import-export.go:326-332]()

## Limitations and Error Handling

The Import/Export System includes several safeguards and limitations:

1. **File Size Limit**: 10MB maximum file size for uploads
2. **Throttling**: 10ms delay between record saves (max ~100 records/second)
3. **Validation**: Strict validation for required fields and data types
4. **Error Handling**: Detailed error logging and appropriate HTTP status codes
5. **Security**: Text sanitization to prevent invalid characters

The system gracefully handles partial imports, continuing to process valid records even if some records fail validation.

Sources: [internal/api/import-export.go:78-79](), [internal/api/import-export.go:211-212](), [internal/api/import-export.go:315-316]()

## Integration with UI

The Import/Export System integrates with the Settings view in the frontend, which provides user-friendly controls for these operations. The frontend handles file selection, upload progress, and displaying operation results.

```mermaid
sequenceDiagram
    participant User
    participant Settings as "Settings UI"
    participant API as "API Endpoints"
    participant Storage as "Storage System"
    
    %% Export Flow
    User->>Settings: Click "Export CSV"
    Settings->>API: GET /export/csv
    API->>Storage: GetAllExpenses()
    Storage-->>API: Return expense data
    API-->>Settings: CSV file download
    Settings-->>User: File saved to device
    
    %% Import Flow
    User->>Settings: Select file & click "Import"
    Settings->>API: POST /import/csv or /import/json
    API->>API: Parse and validate data
    API->>Storage: SaveExpense() for each valid record
    API->>API: Update categories if needed
    API-->>Settings: Return import summary
    Settings-->>User: Display import results
```

Sources: [README.md:219-236]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/storage/storage.go](internal/storage/storage.go)

</details>



## Purpose and Scope

This document describes the storage subsystem of ExpenseOwl, which is responsible for persisting expense data and providing operations to manipulate this data. The storage system implements a simple file-based approach using JSON as the storage format. For information about the configuration system that defines the expense data structure, see [Configuration System](#4.4).

Sources: [internal/storage/storage.go:1-27]()

## Storage Interface Design

The storage system is designed around a clean interface that abstracts the underlying storage implementation. This allows for potential future expansion to other storage backends while maintaining the same API.

```mermaid
classDiagram
    class Storage {
        <<interface>>
        +SaveExpense(expense *config.Expense) error
        +GetAllExpenses() []*config.Expense, error
        +DeleteExpense(id string) error
        +EditExpense(expense *config.Expense) error
    }
    class jsonStore {
        -filePath string
        -mu sync.RWMutex
        +SaveExpense(expense *config.Expense) error
        +GetAllExpenses() []*config.Expense, error
        +DeleteExpense(id string) error
        +EditExpense(expense *config.Expense) error
        -readFile() *fileData, error
        -writeFile(data *fileData) error
    }
    class fileData {
        +Expenses []*config.Expense
    }
    
    Storage <|.. jsonStore : implements
    jsonStore --> fileData : uses
```

The `Storage` interface defines four primary operations:

1. **SaveExpense**: Creates a new expense entry in the storage
2. **GetAllExpenses**: Retrieves all stored expenses
3. **DeleteExpense**: Removes an expense by its ID
4. **EditExpense**: Updates an existing expense

The system also defines specific error types for common error cases:
- `ErrExpenseNotFound`: Returned when attempting to operate on a non-existent expense
- `ErrInvalidExpense`: Returned when provided with invalid expense data

Sources: [internal/storage/storage.go:17-27]()

## JSON File Storage Implementation

### Data Structure

The JSON file implementation uses a simple structure to store expenses:

```mermaid
erDiagram
    fileData ||--o{ config.Expense : contains
    
    fileData {
        array expenses
    }
    
    config.Expense {
        string ID
        string Category
        string Description
        float Amount
        time Date
    }
```

The storage subsystem maintains a single JSON file with an array of expense objects. Each expense contains an ID, category, description, amount, and date.

Sources: [internal/storage/storage.go:29-36]()

### Initialization

The storage is initialized with a file path where expense data will be stored. If the file doesn't exist, the system creates it with an empty expense array.

```mermaid
flowchart TD
    Start(["New(filePath)"]) --> CreateDir["Create directory if needed"]
    CreateDir --> CheckFile{"File exists?"}
    CheckFile -- "No" --> InitData["Initialize empty data structure"]
    InitData --> WriteFile["Write empty data to file"]
    CheckFile -- "Yes" --> ReturnStore["Return jsonStore instance"]
    WriteFile --> ReturnStore
    ReturnStore --> End(["Return storage interface"])
```

Sources: [internal/storage/storage.go:38-57]()

### Thread Safety

The storage implementation uses a mutex (`sync.RWMutex`) to ensure thread-safe access to the expense data file. Each operation acquires the appropriate lock (read or write) before accessing the file and releases it after the operation completes.

Sources: [internal/storage/storage.go:31]()

## Storage Operations

### Saving an Expense

When saving a new expense, the storage system:
1. Locks the mutex to prevent concurrent writes
2. Reads the current data from the file
3. Assigns a new UUID if the expense doesn't have an ID
4. Sets the current time if the expense doesn't have a date
5. Appends the expense to the expense array
6. Writes the updated data back to the file

Sources: [internal/storage/storage.go:59-75]()

### Retrieving All Expenses

The retrieval operation:
1. Acquires a read lock
2. Reads the data from the file
3. Returns the array of expense objects

Sources: [internal/storage/storage.go:125-134]()

### Deleting an Expense

The delete operation:
1. Locks the mutex
2. Reads the current data
3. Creates a new array without the expense to be deleted
4. Returns an error if the expense wasn't found
5. Writes the updated array back to the file

Sources: [internal/storage/storage.go:77-100]()

### Editing an Expense

Editing an expense:
1. Locks the mutex
2. Reads the current data
3. Finds the expense by ID
4. Preserves the original date while updating other fields
5. Returns an error if the expense wasn't found
6. Writes the updated data back to the file

Sources: [internal/storage/storage.go:102-123]()

## File Operations

The JSON storage implementation includes two private helper methods for file operations:

1. `readFile()`: Reads the JSON file and unmarshals it into the `fileData` structure
2. `writeFile()`: Marshals the `fileData` structure with indentation and writes it to the file

These methods encapsulate the file I/O operations and JSON serialization/deserialization.

Sources: [internal/storage/storage.go:136-154]()

## Data Flow Through Storage System

The following diagram illustrates how data flows through the storage system:

```mermaid
sequenceDiagram
    participant A as "API Handler"
    participant S as "Storage Interface"
    participant J as "jsonStore"
    participant F as "JSON File"

    note over A,F: Save Expense Flow
    A->>S: SaveExpense(expense)
    S->>J: SaveExpense(expense)
    J->>J: Lock mutex
    J->>F: Read file
    J->>J: Append expense
    J->>F: Write file
    J->>J: Unlock mutex
    J->>S: Return result
    S->>A: Return result

    note over A,F: Get All Expenses Flow
    A->>S: GetAllExpenses()
    S->>J: GetAllExpenses()
    J->>J: Read lock mutex
    J->>F: Read file
    J->>J: Unlock mutex
    J->>S: Return expenses
    S->>A: Return expenses

    note over A,F: Delete Expense Flow
    A->>S: DeleteExpense(id)
    S->>J: DeleteExpense(id)
    J->>J: Lock mutex
    J->>F: Read file
    J->>J: Filter out expense
    J->>F: Write file
    J->>J: Unlock mutex
    J->>S: Return result
    S->>A: Return result

    note over A,F: Edit Expense Flow
    A->>S: EditExpense(expense)
    S->>J: EditExpense(expense)
    J->>J: Lock mutex
    J->>F: Read file
    J->>J: Update expense
    J->>F: Write file
    J->>J: Unlock mutex
    J->>S: Return result
    S->>A: Return result
```

Sources: [internal/storage/storage.go:59-154]()

## Storage System Integration

The following diagram shows how the storage system integrates with the rest of ExpenseOwl:

```mermaid
flowchart TD
    subgraph "API Layer"
        APIHandlers["api/handlers.go"]
    end

    subgraph "Storage System"
        StorageInterface["storage.Storage Interface"]
        JSONStore["jsonStore Implementation"]
        FileOps["File Operations"]
    end

    subgraph "Persistence"
        JSONFile[("expenses.json File")]
    end

    subgraph "Config"
        ExpenseStruct["config.Expense Struct"]
    end

    APIHandlers -->|"Uses"| StorageInterface
    StorageInterface -->|"Implemented by"| JSONStore
    JSONStore -->|"Reads/Writes"| FileOps
    FileOps -->|"Persists to"| JSONFile
    JSONStore -->|"Manages"| ExpenseStruct
```

The storage system serves as a bridge between the API layer and the persistent data stored in the JSON file. It abstracts away the details of file operations and provides a clean interface for CRUD operations on expenses.

Sources: [internal/storage/storage.go:1-154]()

## Error Handling

The storage system defines and handles several types of errors:

| Error | Description | Usage |
|-------|-------------|-------|
| `ErrExpenseNotFound` | Returned when an expense with the specified ID does not exist | Used in DeleteExpense and EditExpense |
| `ErrInvalidExpense` | Returned when provided expense data is invalid | Defined but not explicitly used in the implementation |
| File operation errors | Wrapped with contextual information | Returned when file read/write operations fail |

Error messages are designed to be descriptive and include the context of the error, making debugging easier.

Sources: [internal/storage/storage.go:17-20](), [internal/storage/storage.go:94-96](), [internal/storage/storage.go:118-120]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/config.go](internal/config/config.go)
- [kubernetes/Expenseowl-configmap.yml](kubernetes/Expenseowl-configmap.yml)

</details>



This document details ExpenseOwl's configuration system, which manages application settings like expense categories, currency symbols, and billing period start dates. The configuration system provides flexibility through multiple configuration sources and maintains persistent settings across application restarts.

For information about storage of expense data, see [Storage System](#4.3).

## Overview

The configuration system in ExpenseOwl is responsible for initializing, loading, storing, and providing access to application configuration settings. It provides a unified interface for accessing configuration from multiple sources with a defined precedence order.

```mermaid
flowchart TD
    subgraph "Configuration System"
        direction TB
        configStruct["Config Struct"]
        defaultValues["Default Values"]
        envVars["Environment Variables"]
        configFile["config.json File"]
        
        defaultValues -->|"Initial load"| configStruct
        envVars -->|"Override defaults"| configStruct
        configFile -->|"Override if exists"| configStruct
        
        configStruct -->|"Save"| configFile
        
        APIHandlers["API Handlers"] -->|"Request config"| configStruct
        WebUI["Web UI"] -->|"Display/edit settings"| APIHandlers
    end
```

Sources: [internal/config/config.go:15-22](), [internal/config/config.go:95-147]()

## Configuration Parameters

The configuration system manages the following parameters:

| Parameter | Description | Default | Environment Variable |
|-----------|-------------|---------|---------------------|
| ServerPort | HTTP server port | 8080 | - |
| StoragePath | Directory for data storage | "./data" | - |
| Categories | List of expense categories | [10 default categories] | EXPENSE_CATEGORIES |
| Currency | Currency symbol for display | $ (USD) | CURRENCY |
| StartDate | Day of month to start monthly periods | 1 | START_DATE |

The system supports numerous currency symbols through currency code mapping:

```mermaid
graph TD
    subgraph "Currency Code Mapping"
        direction LR
        Code["Currency Code"] -->|"Maps to"| Symbol["Currency Symbol"]
        
        usd["usd"] -->|"$"| Symbols
        eur["eur"] -->|"€"| Symbols
        gbp["gbp"] -->|"£"| Symbols
        jpy["jpy"] -->|"¥"| Symbols
        inr["inr"] -->|"₹"| Symbols
        subgraph Symbols
        end
    end
```

Sources: [internal/config/config.go:15-22](), [internal/config/config.go:30-41](), [internal/config/config.go:43-72]()

## Configuration Implementation

### Data Structures

The configuration system uses two primary structs:

1. `Config` - Internal runtime configuration structure:
   ```go
   type Config struct {
       ServerPort  string
       StoragePath string
       Categories  []string
       Currency    string
       StartDate   int
       mu          sync.RWMutex
   }
   ```

2. `FileConfig` - Structure for persisting configuration to JSON:
   ```go
   type FileConfig struct {
       Categories []string `json:"categories"`
       Currency   string   `json:"currency"`
       StartDate  int      `json:"startDate"`
   }
   ```

Sources: [internal/config/config.go:15-22](), [internal/config/config.go:24-28]()

### Configuration Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Config System"
    participant EnvVars as "Environment Variables"
    participant File as "config.json"
    
    App->>Config: Initialize (NewConfig)
    Config->>Config: Set default values
    Config->>EnvVars: Check for environment variables
    alt Environment variables exist
        EnvVars->>Config: Override defaults
    end
    Config->>File: Check if config file exists
    alt Config file exists
        File->>Config: Load settings from file
    end
    Config->>File: Save configuration
    App->>Config: Request configuration values
    Config->>App: Return current settings
    App->>Config: Update settings
    Config->>File: Save updated settings
```

Sources: [internal/config/config.go:95-147](), [internal/config/config.go:161-175]()

## Configuration Sources and Precedence

ExpenseOwl loads configuration from multiple sources with the following precedence (highest to lowest):

1. **Configuration File** (`config.json`) - Persisted user settings
2. **Environment Variables** - Deployment-specific settings
3. **Default Values** - Hardcoded application defaults

### Environment Variables

The following environment variables can customize configuration:

| Variable | Format | Example |
|----------|--------|---------|
| EXPENSE_CATEGORIES | Comma-separated list | "Food,Travel,Rent,Utilities" |
| CURRENCY | Currency code (lowercase) | "eur", "jpy", "inr" |
| START_DATE | Integer (1-31) | "15" |

Sources: [internal/config/config.go:116-138](), [kubernetes/Expenseowl-configmap.yml:1-9]()

## Configuration Storage

The configuration is persistently stored in a JSON file named `config.json` within the data directory. This ensures that user-defined settings are preserved between application restarts.

Example `config.json` content:

```json
{
    "categories": [
        "Food",
        "Groceries",
        "Travel",
        "Rent",
        "Utilities",
        "Entertainment",
        "Healthcare",
        "Shopping",
        "Miscellaneous",
        "Income"
    ],
    "currency": "¥",
    "startDate": 15
}
```

Sources: [internal/config/config.go:161-175](), [internal/config/config.go:149-159]()

## Configuration Update Mechanisms

The configuration system provides methods to update specific settings:

1. `UpdateCategories(categories []string)` - Updates the expense categories list
2. `UpdateCurrency(currencyCode string)` - Updates the currency symbol based on the provided currency code
3. `UpdateStartDate(startDate int)` - Updates the monthly period start date (limited to 1-31)

Each update method automatically persists the changes to the configuration file.

```mermaid
flowchart LR
    subgraph "Configuration Update Flow"
        direction TB
        APIRequest["API Request"] -->|"Update Request"| UpdateMethod
        
        subgraph UpdateMethod["Update Methods"]
            UpdateCategories["UpdateCategories()"]
            UpdateCurrency["UpdateCurrency()"]
            UpdateStartDate["UpdateStartDate()"]
        end
        
        UpdateMethod -->|"Acquire lock"| MutexLock["RWMutex Lock"]
        MutexLock -->|"Update internal state"| InternalState["Config struct"]
        InternalState -->|"Release lock"| MutexUnlock["RWMutex Unlock"]
        MutexUnlock -->|"Persist changes"| SaveConfig["SaveConfig()"]
        SaveConfig -->|"Write to disk"| ConfigFile["config.json"]
    end
```

Sources: [internal/config/config.go:177-201]()

## Thread Safety

The configuration system uses a read-write mutex (`sync.RWMutex`) to ensure thread safety when accessing or modifying configuration values from multiple goroutines. All update operations properly acquire locks before modifying the configuration and release them afterward.

Sources: [internal/config/config.go:21](), [internal/config/config.go:161-175](), [internal/config/config.go:177-201]()

## Kubernetes Integration

When deploying ExpenseOwl in Kubernetes, configuration can be provided using a ConfigMap that defines environment variables:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: expenseowl-config
  namespace: expenseowl
data:
  EXPENSE_CATEGORIES: "Food,Groceries,Travel,Rent,Utilities,Money Transfer,Entertainment,Healthcare,Shopping,Other"
  CURRENCY: jpy
```

This ConfigMap would be mounted or provided as environment variables to the ExpenseOwl container, allowing configuration without modifying the application.

Sources: [kubernetes/Expenseowl-configmap.yml:1-9]()

## Usage in the Application

The configuration system is initialized at application startup and provides configuration values to other components, particularly the API handlers. The web UI interacts with the configuration through API endpoints to display and modify settings.

Sources: [internal/config/config.go:95-147]()

---

# Page: Embedded Web Content

# Embedded Web Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/web/embed.go](internal/web/embed.go)

</details>



## Purpose and Scope

This document describes the web content embedding system in ExpenseOwl. This subsystem is responsible for bundling HTML templates and static assets (JavaScript, CSS, images, etc.) directly into the application binary, creating a self-contained executable that requires no external web resources. The implementation uses Go's `embed` package to include web content at compile time.

For information about the API endpoints that use these embedded resources, see [API Handlers](#4.1). For details on the frontend components served through this system, see [Frontend Components](#3).

## Embedding Implementation

The web content embedding system is implemented in the `web` package, specifically in `internal/web/embed.go`. This file defines how frontend assets are embedded into the binary and served to clients.

### Core Embedding Architecture

```mermaid
graph TD
    EmbedDirective["//go:embed templates"] --> ContentVar["var content embed.FS"]
    
    ContentVar --> GetTemplatesFunc["GetTemplates() *embed.FS"]
    ContentVar --> ServeTemplateFunc["ServeTemplate(w http.ResponseWriter, templateName string) error"]
    ContentVar --> ServeStaticFunc["ServeStatic(w http.ResponseWriter, staticPath string) error"]
    
    GetTemplatesFunc --> ReturnPointer["return &content"]
    
    ServeTemplateFunc --> ReadTemplateFile["content.ReadFile(\"templates/\" + templateName)"]
    ReadTemplateFile --> WriteTemplateContent["w.Write(templateContent)"]
    
    ServeStaticFunc --> ReadStaticFile["content.ReadFile(\"templates\" + staticPath)"]
    ReadStaticFile --> DetermineType["filepath.Ext(staticPath)"]
    DetermineType --> SetHeader["w.Header().Set(\"Content-Type\", ...)"]
    SetHeader --> WriteStaticContent["w.Write(staticContent)"]
```

Sources: [internal/web/embed.go:9-10](), [internal/web/embed.go:12-14](), [internal/web/embed.go:16-23](), [internal/web/embed.go:25-53]()

The system uses the Go compiler directive `//go:embed templates` to include all files from the `templates` directory into the `content` variable of type `embed.FS`.

## Function Details

The web package exports three main functions for working with embedded content:

### GetTemplates

```go
func GetTemplates() *embed.FS {
    return &content
}
```

This function returns a pointer to the embedded filesystem, allowing other components to access the embedded content directly if needed.

Sources: [internal/web/embed.go:12-14]()

### ServeTemplate

```go
func ServeTemplate(w http.ResponseWriter, templateName string) error {
    templateContent, err := content.ReadFile("templates/" + templateName)
    if err != nil {
        return err
    }
    _, err = w.Write(templateContent)
    return err
}
```

This function serves HTML templates to HTTP clients by:
1. Reading the requested template from the embedded filesystem
2. Writing the template content directly to the HTTP response
3. Returning any errors encountered during this process

Sources: [internal/web/embed.go:16-23]()

### ServeStatic

```go
func ServeStatic(w http.ResponseWriter, staticPath string) error {
    staticContent, err := content.ReadFile("templates" + staticPath)
    if err != nil {
        return err
    }
    ext := filepath.Ext(staticPath)
    switch ext {
    case ".js":
        w.Header().Set("Content-Type", "application/javascript")
    // Other content types...
    }
    _, err = w.Write(staticContent)
    return err
}
```

This function serves static assets with proper MIME types by:
1. Reading the requested static file from the embedded filesystem
2. Determining the file's MIME type based on its extension
3. Setting the appropriate Content-Type header
4. Writing the file content to the HTTP response

Sources: [internal/web/embed.go:25-53]()

## Integration with Application Architecture

The embedded web content system integrates with the ExpenseOwl application as follows:

```mermaid
graph TD
    HTTPRequest["HTTP Request"] --> APIHandler["API Handler"]
    APIHandler --> ContentType["Determine Content Type"]
    
    ContentType --> TemplateRequest["Template Request"]
    ContentType --> StaticRequest["Static File Request"]
    
    TemplateRequest --> ServeTemplateFunc["web.ServeTemplate()"]
    StaticRequest --> ServeStaticFunc["web.ServeStatic()"]
    
    ServeTemplateFunc --> ContentFS["content (embed.FS)"]
    ServeStaticFunc --> ContentFS
    
    ContentFS --> HTMLFiles["HTML Templates 
                          (index.html, table.html, settings.html)"]
    ContentFS --> StaticFiles["Static Assets
                            (JS, CSS, Images, Fonts)"]
    
    ServeTemplateFunc --> ClientResponse1["HTTP Response (HTML)"]
    ServeStaticFunc --> ClientResponse2["HTTP Response with MIME Type"]
```

Sources: [internal/web/embed.go:9-53]()

When the application receives an HTTP request, the appropriate API handler determines whether it's for an HTML template or a static asset. It then calls either `ServeTemplate` or `ServeStatic` to retrieve the content from the embedded filesystem and send it to the client with the correct headers.

## Content Type Mapping

The `ServeStatic` function supports various file types by setting the appropriate Content-Type header based on file extension:

| File Extension | MIME Type |
|----------------|-----------|
| .js            | application/javascript |
| .css           | text/css |
| .woff, .woff2  | font/woff, font/woff2 |
| .ttf           | font/ttf |
| .eot           | application/vnd.ms-fontobject |
| .svg           | image/svg+xml |
| .png           | image/png |
| .ico           | image/x-icon |
| .json          | application/json |

Sources: [internal/web/embed.go:32-49]()

This mapping ensures browsers correctly interpret and render the various static assets.

## Path Handling

An important implementation detail is how paths are handled:

- `ServeTemplate` expects just the template filename (e.g., "index.html") and prepends "templates/" internally
- `ServeStatic` expects a path that starts with a slash (e.g., "/js/main.js") and prepends "templates" without the trailing slash

This distinction is based on the typical URL patterns used to request these resources.

Sources: [internal/web/embed.go:17](), [internal/web/embed.go:26]()

## Embedded Content Structure

The embedded content follows a standard web application structure:

```
templates/
├── index.html         # Dashboard view
├── table.html         # Table view
├── settings.html      # Settings view
├── js/
│   ├── main.js
│   ├── chart.js
│   └── ...
├── css/
│   ├── style.css
│   └── ...
├── images/
│   └── ...
└── manifest.json      # PWA manifest
```

## Error Handling

Both `ServeTemplate` and `ServeStatic` use consistent error handling:

1. They return any errors encountered when reading from the embedded filesystem
2. They return any errors encountered when writing to the HTTP response
3. The caller (typically an API handler) is responsible for handling these errors and returning an appropriate HTTP status code

Sources: [internal/web/embed.go:18-19](), [internal/web/embed.go:27-29](), [internal/web/embed.go:51-52]()

## Technical Benefits

The embedded web content approach provides several key advantages:

1. **Self-contained binary**: All application components are packaged in a single executable
2. **Simplified deployment**: No need to manage separate web files
3. **Path independence**: Eliminates path-related issues when accessing web resources
4. **Deployment flexibility**: Works seamlessly with binary, Docker, and Kubernetes deployments

The use of Go's `embed` package ensures that:
- Content is embedded at compile time, not runtime
- The embedded filesystem is read-only
- Accessing embedded content has minimal performance impact
- The binary size increases by approximately the size of the embedded content

This approach allows ExpenseOwl to deliver a streamlined user experience without sacrificing deployment simplicity.

Sources: [internal/web/embed.go:3-6](), [internal/web/embed.go:9-10]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)
- [kubernetes/Expenseowl-configmap.yml](kubernetes/Expenseowl-configmap.yml)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This page documents the various methods for deploying ExpenseOwl in different environments. ExpenseOwl is designed to be flexible and can be deployed as a standalone binary, Docker container, or in a Kubernetes cluster. Each deployment option has specific advantages depending on your infrastructure needs and technical requirements.

For information about the general system architecture, see [System Architecture](#2).

## Deployment Architecture Overview

ExpenseOwl's deployment architecture follows a self-contained design pattern where all components (frontend, backend, and configuration) are packaged into a single deployable unit. This simplifies the deployment process and eliminates the need for complex infrastructure setups.

```mermaid
flowchart TB
    subgraph "Build Process"
        source["Source Code"] --> |"go build"| binary["Binary Executable"]
        source --> |"Docker build"| container["Docker Container"]
    end

    subgraph "Deployment Options"
        binary --> standalone["Standalone Binary"]
        container --> dockerRun["Docker Run"]
        container --> dockerCompose["Docker Compose"]
        container --> k8s["Kubernetes Deployment"]
    end

    subgraph "Storage Persistence"
        volume["Volume Mount"]
        pvc["Persistent Volume Claim"]
        localDir["Local Directory"]
    end

    dockerRun --> volume
    dockerCompose --> volume
    k8s --> pvc
    standalone --> localDir

    style source fill:#f5f5f5,stroke:#333
    style binary fill:#f5f5f5,stroke:#333
    style container fill:#f5f5f5,stroke:#333
```

Sources: [README.md:94-146](), [.github/workflows/release.yml:55-76](), [Dockerfile:1-26]()

## Binary Deployment

The simplest deployment method is running ExpenseOwl as a standalone binary. This option requires minimal setup and is ideal for personal use or testing.

### Binary Installation

ExpenseOwl binaries are automatically built for multiple operating systems and architectures through GitHub Actions. You can download the appropriate binary from the project's releases page.

```mermaid
sequenceDiagram
    participant User
    participant GitHub as "GitHub Releases"
    participant Binary as "ExpenseOwl Binary"
    participant DataDir as "Data Directory"

    User->>GitHub: Download appropriate binary
    User->>Binary: Execute binary
    Binary->>DataDir: Create data directory if not exists
    Binary-->>User: HTTP server listening on port 8080
    User->>Binary: Access web interface
```

Sources: [README.md:123-131](), [.github/workflows/release.yml:55-76]()

### Running the Binary

Once downloaded, you can run the binary directly:

```
./expenseowl
```

By default, ExpenseOwl creates a `data` directory in the current working directory. You can specify a custom data directory:

```
./expenseowl -data /custom/path
```

Sources: [README.md:159-168]()

### Configuration Options

When running as a binary, ExpenseOwl can be configured through environment variables:

- `CURRENCY`: Set the default currency symbol (e.g., `usd`, `eur`, `jpy`)
- `EXPENSE_CATEGORIES`: A comma-separated list of expense categories
- `START_DATE`: The custom monthly start date (1-28)

Example:

```
CURRENCY=eur EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" ./expenseowl
```

Sources: [README.md:193-216]()

## Docker Deployment

Docker deployment is the recommended method for running ExpenseOwl as it provides better isolation and simplified management.

### Docker Container Architecture

```mermaid
flowchart TB
    user["User Browser"] --> |"HTTP port 8080"| container["ExpenseOwl Container"]
    
    subgraph "Docker Container"
        container --> |"Access/Store"| volume["Volume Mount /app/data"]
    end

    subgraph "Host System"
        volume --> hostDir["Host Directory"]
    end

    style user fill:#f5f5f5,stroke:#333
    style container fill:#f5f5f5,stroke:#333
    style volume fill:#f5f5f5,stroke:#333
    style hostDir fill:#f5f5f5,stroke:#333
```

Sources: [README.md:94-109](), [Dockerfile:1-26]()

### Running with Docker Command

The simplest way to run ExpenseOwl with Docker is using the `docker run` command:

```
docker run --rm -d \
--name expenseowl \
-p 8080:8080 \
-v $HOME/expenseowl:/app/data \
tanq16/expenseowl:main
```

This command:
- Creates a container named "expenseowl"
- Maps port 8080 from the container to port 8080 on the host
- Mounts a volume from your home directory to the container's data directory
- Uses the latest image from Docker Hub

Sources: [README.md:98-109](), [Dockerfile:10-26]()

### Docker Compose Setup

For easier management, you can use Docker Compose:

```yaml
services:
  budgetlord:
    image: tanq16/expenseowl:main
    restart: unless-stopped
    ports:
      - 5006:8080
    volumes:
      - /home/user/expenseowl:/app/data
```

Save this to a `docker-compose.yml` file and run:

```
docker-compose up -d
```

This approach is more maintainable for long-term deployment and works well with container management systems like Portainer or Dockge.

Sources: [README.md:111-122]()

### Docker Configuration

The Docker container can be configured using environment variables. Add them to your `docker run` command or Docker Compose file:

```
docker run --rm -d \
--name expenseowl \
-p 8080:8080 \
-v $HOME/expenseowl:/app/data \
-e CURRENCY=eur \
-e EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" \
tanq16/expenseowl:main
```

For Docker Compose, add an `environment` section:

```yaml
services:
  budgetlord:
    image: tanq16/expenseowl:main
    restart: unless-stopped
    ports:
      - 5006:8080
    volumes:
      - /home/user/expenseowl:/app/data
    environment:
      - CURRENCY=eur
      - EXPENSE_CATEGORIES=Rent,Food,Transport,Fun,Bills
```

Sources: [README.md:193-216]()

## Kubernetes Deployment

For users with Kubernetes clusters, ExpenseOwl can be deployed using the provided Kubernetes manifests.

### Kubernetes Architecture

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        subgraph "ExpenseOwl Namespace"
            ingress["Ingress"]
            service["Service"]
            deployment["Deployment"]
            configMap["ConfigMap"]
            pvc["PVC"]
            
            pod1["Pod 1"]
            pod2["Pod 2 (Optional)"]
        end
    end
    
    ingress --> service
    service --> pod1
    service --> pod2
    deployment --> pod1
    deployment --> pod2
    configMap --> pod1
    configMap --> pod2
    pvc --> pod1
    pvc --> pod2
    
    user["External User"] --> ingress
    
    style ingress fill:#f5f5f5,stroke:#333
    style service fill:#f5f5f5,stroke:#333
    style deployment fill:#f5f5f5,stroke:#333
    style configMap fill:#f5f5f5,stroke:#333
    style pvc fill:#f5f5f5,stroke:#333
    style pod1 fill:#f5f5f5,stroke:#333
    style pod2 fill:#f5f5f5,stroke:#333
    style user fill:#f5f5f5,stroke:#333
```

Sources: [kubernetes/README.md:1-18](), [kubernetes/Expenseowl-configmap.yml:1-9]()

### Kubernetes Resource Components

ExpenseOwl's Kubernetes deployment consists of several key resources:

1. **Namespace**: Isolates ExpenseOwl resources
2. **Deployment**: Manages ExpenseOwl pod lifecycle
3. **Service**: Exposes the application within the cluster
4. **ConfigMap**: Stores configuration data like expense categories and currency
5. **PersistentVolumeClaim (PVC)**: Provides persistent storage for expense data
6. **Ingress**: Exposes the application outside the cluster

### Deployment Instructions

To deploy ExpenseOwl on Kubernetes, apply the provided manifests:

```bash
kubectl apply -f kubernetes/_namespace.yml
kubectl apply -f kubernetes/Expenseowl-Deployment.yml
kubectl apply -f kubernetes/Expenseowl-configmap.yml
kubectl apply -f kubernetes/Expenseowl-svc.yml
kubectl apply -f kubernetes/Expenseowl-pvc.yml
kubectl apply -f kubernetes/Expenseowl-ingress.yml
```

For testing or debugging, you can port-forward directly to a pod:

```bash
kubectl port-forward pod/<pod-name> 8080:8080
```

After deployment, the application should be available at `http://expenseowl.localhost/` (depending on your ingress configuration).

Sources: [kubernetes/README.md:5-17]()

### Kubernetes Configuration

The ConfigMap provided in the Kubernetes manifests configures ExpenseOwl with default expense categories and currency:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: expenseowl-config
  namespace: expenseowl
data:
  EXPENSE_CATEGORIES: "Food,Groceries,Travel,Rent,Utilities,Money Transfer,Entertainment,Healthcare,Shopping,Other"
  CURRENCY: jpy
```

You can modify this ConfigMap to customize the default configuration.

Sources: [kubernetes/Expenseowl-configmap.yml:1-9]()

## Continuous Deployment with GitHub Actions

ExpenseOwl uses GitHub Actions to automate the build and release process for binaries and Docker images.

```mermaid
flowchart TB
    push["Git Push to main"]
    release["Create GitHub Release"]
    build["Build Binaries"]
    docker["Build Docker Images"]
    publish["Publish Release"]
    
    push --> release
    release --> build
    build --> publish
    release --> docker
    build --> docker
    
    subgraph "Binary Outputs"
        linuxAmd64["Linux AMD64"]
        linuxArm64["Linux ARM64"]
        windowsAmd64["Windows AMD64"] 
        windowsArm64["Windows ARM64"]
        macAmd64["macOS AMD64"]
        macArm64["macOS ARM64"]
    end
    
    build --> linuxAmd64
    build --> linuxArm64
    build --> windowsAmd64
    build --> windowsArm64
    build --> macAmd64
    build --> macArm64
    
    subgraph "Docker Images"
        mainTag["tanq16/expenseowl:main"]
        versionTag["tanq16/expenseowl:v{version}"]
    end
    
    docker --> mainTag
    docker --> versionTag
    
    style push fill:#f5f5f5,stroke:#333
    style release fill:#f5f5f5,stroke:#333
    style build fill:#f5f5f5,stroke:#333
    style docker fill:#f5f5f5,stroke:#333
    style publish fill:#f5f5f5,stroke:#333
```

Sources: [.github/workflows/release.yml:1-113]()

The GitHub Actions workflow:

1. Triggers on push to the main branch
2. Creates a new release with an incremented version number
3. Builds binaries for multiple platforms (Linux, Windows, macOS) and architectures (AMD64, ARM64)
4. Builds multi-architecture Docker images (AMD64, ARM64)
5. Publishes the binaries to GitHub Releases
6. Pushes Docker images to Docker Hub with both latest (`main`) and version-specific tags

This automated process ensures that the latest version of ExpenseOwl is always available for all deployment methods.

Sources: [.github/workflows/release.yml:1-113]()

## Importing/Exporting Data Between Deployments

When migrating between deployment options or upgrading your deployment, you may need to transfer expense data. ExpenseOwl provides import/export functionality through the web interface and API.

### Export Options

From the Settings page, you can export all expense data as:
- CSV format
- JSON format

### Import Options

Similarly, on the Settings page, you can import data from:
- CSV files (must contain name, category, amount, and date columns)
- JSON files (must match ExpenseOwl's data format)

This functionality makes it easy to migrate between deployment options or perform backups.

Sources: [internal/api/import-export.go:18-334]()

## Considerations for Production Deployment

While ExpenseOwl is primarily designed for personal or homelab use, there are some important considerations for production-like environments:

1. **Security**: ExpenseOwl has no built-in authentication. For public-facing deployments, use a reverse proxy with authentication (like Nginx Proxy Manager).

2. **Data Backups**: Regardless of deployment method, implement a backup strategy for the data directory to prevent data loss.

3. **Updates**: Regular updates ensure you have the latest features and security fixes. Docker deployment makes this process simpler with image tagging.

4. **Resource Requirements**: ExpenseOwl has minimal resource requirements:
   - CPU: Very low usage
   - Memory: ~20-50MB
   - Storage: Depends on number of expenses, but typically < 10MB for years of data

Sources: [README.md:154-157]()

## Summary of Deployment Options

| Deployment Method | Best For | Configuration | Data Storage | Update Method |
|-------------------|----------|--------------|--------------|---------------|
| Binary | Personal use, testing | Environment variables | Local directory | Replace binary |
| Docker | Recommended for most users | Environment variables, volume mounts | Docker volume | Update image |
| Kubernetes | Multi-user environments, high availability | ConfigMap, PVC | Persistent Volume | Update deployment |

Choose the deployment option that best suits your environment and technical requirements.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This document provides technical instructions for deploying ExpenseOwl using Docker. It covers deployment methods, container configuration, data persistence, and recommended practices. For binary deployment, see [Binary Deployment](#5.3), and for Kubernetes deployment, see [Kubernetes Deployment](#5.2).

## 1. Overview

ExpenseOwl Docker deployment provides a containerized, isolated environment with all necessary dependencies bundled together. The official Docker image is built for multiple architectures and published to Docker Hub under the `tanq16/expenseowl` repository.

```mermaid
flowchart TD
    subgraph "Docker Host"
        Container["Docker Container"]
        Volume["Docker Volume
        /app/data"]
        
        Container --> Volume
    end

    User["User Browser"] <-- "HTTP (Port 8080)" --> Container
    
    subgraph "Container Components"
        Binary["expenseowl binary"]
        DataDir["data directory"]
        
        Binary --> DataDir
    end
```

Sources: [Dockerfile:1-26](), [README.md:93-122]()

## 2. Prerequisites

- Docker installed on your host system
- Basic understanding of Docker commands
- Port 8080 available on your host (or a different port to map to)
- Directory on the host system for persistent data storage (optional but recommended)

## 3. Deployment Methods

### 3.1 Using Docker CLI

The simplest way to deploy ExpenseOwl is with the Docker command line interface:

```bash
mkdir $HOME/expenseowl
docker run --rm -d \
  --name expenseowl \
  -p 8080:8080 \
  -v $HOME/expenseowl:/app/data \
  tanq16/expenseowl:main
```

This command:
- Creates a directory on the host for data persistence
- Starts a detached container named "expenseowl"
- Maps port 8080 from the container to the host
- Mounts the host directory to the container's data directory
- Uses the latest version of the image (main tag)

Sources: [README.md:93-109]()

### 3.2 Using Docker Compose

For easier management, especially with other container services, Docker Compose is recommended:

```yaml
services:
  expenseowl:
    image: tanq16/expenseowl:main
    restart: unless-stopped
    ports:
      - 5006:8080
    volumes:
      - /home/user/expenseowl:/app/data
```

Save this to a `docker-compose.yml` file and run with `docker-compose up -d`.

Sources: [README.md:110-122]()

## 4. Container Architecture

The ExpenseOwl Docker container follows a multi-stage build process to create a minimal production image:

```mermaid
flowchart LR
    subgraph "Build Stage"
        GolangAlpine["golang:alpine"]
        SourceCode["ExpenseOwl Source Code"]
        GoBuild["go build -o expenseowl"]
        
        GolangAlpine --> SourceCode
        SourceCode --> GoBuild
    end
    
    subgraph "Runtime Stage"
        AlpineImage["alpine:latest"]
        Binary["expenseowl binary"]
        DataDir["data directory"]
        
        AlpineImage --> Binary
        AlpineImage --> DataDir
    end
    
    GoBuild --> Binary
```

The container is structured to:

1. Build the application from source using Go in an Alpine container
2. Copy only the necessary binary to a minimal Alpine runtime image
3. Create a data directory for persistence
4. Expose port 8080 for HTTP access
5. Run the ExpenseOwl binary as the entrypoint

Sources: [Dockerfile:1-26]()

## 5. Data Persistence

ExpenseOwl stores all data in the `/app/data` directory within the container. This includes:

- `expenses.json` - Contains all expense records
- `config.json` - Contains application configuration

To achieve data persistence across container restarts and updates, mount a host directory or a Docker volume to this location.

### 5.1 Using a Host Directory

```bash
mkdir -p /path/to/host/directory
docker run -v /path/to/host/directory:/app/data tanq16/expenseowl:main
```

### 5.2 Using Docker Volumes

```bash
docker volume create expenseowl-data
docker run -v expenseowl-data:/app/data tanq16/expenseowl:main
```

Sources: [README.md:93-122](), [Dockerfile:16]()

## 6. Configuration

ExpenseOwl can be configured through environment variables when starting the container:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `CURRENCY` | Currency symbol to use | USD ($) |
| `EXPENSE_CATEGORIES` | Comma-separated list of expense categories | Predefined set |
| `START_DATE` | Custom start date for monthly periods | First day of month |

Example with environment variables:

```bash
docker run -d \
  -e CURRENCY=eur \
  -e EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" \
  -e START_DATE=15 \
  -p 8080:8080 \
  -v $HOME/expenseowl:/app/data \
  tanq16/expenseowl:main
```

Sources: [README.md:193-216]()

## 7. Updating the Container

To update to a new version of ExpenseOwl:

1. Pull the latest image:
   ```bash
   docker pull tanq16/expenseowl:main
   ```

2. Stop and remove the current container:
   ```bash
   docker stop expenseowl
   docker rm expenseowl
   ```

3. Start a new container with the same configuration:
   ```bash
   docker run -d --name expenseowl -p 8080:8080 -v $HOME/expenseowl:/app/data tanq16/expenseowl:main
   ```

If using Docker Compose:
```bash
docker-compose pull
docker-compose up -d
```

## 8. Version Tagging

ExpenseOwl Docker images use the following tagging scheme:

- `main` - Points to the latest stable release
- `vX.Y` - Specific version (e.g., `v1.2`)

To use a specific version rather than the latest:

```bash
docker run -d -p 8080:8080 -v $HOME/expenseowl:/app/data tanq16/expenseowl:v1.2
```

Sources: [.github/workflows/release.yml:90-112]()

## 9. Access and Usage

After deployment, ExpenseOwl is accessible at:

- Dashboard: `http://localhost:8080/`
- Table View: `http://localhost:8080/table`
- Settings: `http://localhost:8080/settings`

For security, consider placing ExpenseOwl behind a reverse proxy with authentication, as the application itself doesn't include built-in authentication mechanisms.

Sources: [README.md:150-156]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubernetes/Expenseowl-Deployment.yml](kubernetes/Expenseowl-Deployment.yml)
- [kubernetes/Expenseowl-configmap.yml](kubernetes/Expenseowl-configmap.yml)
- [kubernetes/Expenseowl-ingress.yml](kubernetes/Expenseowl-ingress.yml)
- [kubernetes/Expenseowl-pvc.yml](kubernetes/Expenseowl-pvc.yml)
- [kubernetes/Expenseowl-svc.yml](kubernetes/Expenseowl-svc.yml)
- [kubernetes/_namespace.yml](kubernetes/_namespace.yml)

</details>



This page provides detailed instructions for deploying ExpenseOwl on Kubernetes. It covers the Kubernetes resources required, their relationships, and step-by-step deployment instructions. For other deployment options, see [Docker Deployment](#5.1) or [Binary Deployment](#5.3).

## Overview

ExpenseOwl can be deployed on Kubernetes using the provided manifest files. The deployment uses a StatefulSet to ensure persistent storage for expense data, along with supporting Kubernetes resources such as ConfigMap, PersistentVolumeClaim, Service, and Ingress.

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        namespace["Namespace: expenseowl"]
        
        subgraph "Core Resources"
            statefulset["StatefulSet: expenseowl"]
            configmap["ConfigMap: expenseowl-config"]
            pvc["PVC: expenseowl-pvc"]
        end
        
        subgraph "Networking"
            service["Service: expenseowl-svc"]
            ingress["Ingress: expenseowl-ingress"]
        end
        
        namespace --> statefulset
        namespace --> configmap
        namespace --> pvc
        namespace --> service
        namespace --> ingress
        
        statefulset --> configmap
        statefulset --> pvc
        service --> statefulset
        ingress --> service
    end
    
    user["User"] --> ingress
```

Sources: [kubernetes/_namespace.yml](), [kubernetes/Expenseowl-Deployment.yml](), [kubernetes/Expenseowl-configmap.yml](), [kubernetes/Expenseowl-pvc.yml](), [kubernetes/Expenseowl-svc.yml](), [kubernetes/Expenseowl-ingress.yml]()

## Kubernetes Resources

ExpenseOwl's Kubernetes deployment consists of the following resources:

| Resource | Name | Purpose |
|----------|------|---------|
| Namespace | `expenseowl` | Isolates ExpenseOwl resources |
| StatefulSet | `expenseowl` | Manages the application pod with stable storage |
| ConfigMap | `expenseowl-config` | Stores configuration like expense categories and currency |
| PersistentVolumeClaim | `expenseowl-pvc` | Requests persistent storage for expense data |
| Service | `expenseowl-svc` | Exposes the application internally |
| Ingress | `expenseowl-ingress` | Routes external traffic to the service |

### Component Architecture

```mermaid
flowchart LR
    client["Client Browser"] --> ingress["Ingress: expenseowl-ingress"]
    
    ingress --> service["Service: expenseowl-svc"]
    service --> pod["Pod: expenseowl-0"]
    
    subgraph "Pod Details"
        container["Container: expenseowl\ntanq16/expenseowl:main"]
        configVolume["ConfigMap: expenseowl-config\n- EXPENSE_CATEGORIES\n- CURRENCY"]
        dataVolume["PVC: expenseowl-pvc\nMounted at: /app/data"]
    end
    
    pod --> container
    container --> configVolume
    container --> dataVolume
```

Sources: [kubernetes/Expenseowl-Deployment.yml](), [kubernetes/Expenseowl-configmap.yml](), [kubernetes/Expenseowl-pvc.yml](), [kubernetes/Expenseowl-svc.yml](), [kubernetes/Expenseowl-ingress.yml]()

## Deployment Instructions

### Prerequisites

- A running Kubernetes cluster
- `kubectl` installed and configured to communicate with your cluster
- Storage class `local-path` available (or modify the PVC to use your cluster's storage class)

### Step 1: Clone the Repository

First, obtain the Kubernetes manifest files by cloning the ExpenseOwl repository:

```bash
git clone https://github.com/Tanq16/ExpenseOwl
cd ExpenseOwl
```

### Step 2: Create the Namespace

Create the `expenseowl` namespace first:

```bash
kubectl apply -f kubernetes/_namespace.yml
```

Sources: [kubernetes/_namespace.yml]()

### Step 3: Apply the ConfigMap

Apply the ConfigMap to set up the default expense categories and currency:

```bash
kubectl apply -f kubernetes/Expenseowl-configmap.yml
```

You can customize the expense categories and currency by editing the ConfigMap before applying it.

Sources: [kubernetes/Expenseowl-configmap.yml]()

### Step 4: Create the PersistentVolumeClaim

Set up the persistent storage for expense data:

```bash
kubectl apply -f kubernetes/Expenseowl-pvc.yml
```

The default configuration requests 1GB of storage using the `local-path` storage class. Modify this file if you need to use a different storage class available in your cluster.

Sources: [kubernetes/Expenseowl-pvc.yml]()

### Step 5: Deploy the Service

Create the Kubernetes Service to expose the application internally:

```bash
kubectl apply -f kubernetes/Expenseowl-svc.yml
```

This creates a service that will route traffic to pods with the label `app: expenseowl` on port 8080.

Sources: [kubernetes/Expenseowl-svc.yml]()

### Step 6: Deploy the Application

Deploy the application using the StatefulSet:

```bash
kubectl apply -f kubernetes/Expenseowl-Deployment.yml
```

Despite the filename suggesting a Deployment, this actually creates a StatefulSet named `expenseowl` with one replica. The StatefulSet ensures stable storage and network identity.

Sources: [kubernetes/Expenseowl-Deployment.yml]()

### Step 7: Set Up Ingress (Optional)

If your cluster has an Ingress controller, apply the Ingress resource:

```bash
kubectl apply -f kubernetes/Expenseowl-ingress.yml
```

The default configuration exposes ExpenseOwl at `expenseowl.localhost`. You may need to modify the host in the Ingress manifest to match your domain setup.

Sources: [kubernetes/Expenseowl-ingress.yml]()

## Configuration Options

### Environment Variables

The ExpenseOwl application can be configured using the following environment variables in the ConfigMap:

| Variable | Description | Default |
|----------|-------------|---------|
| `EXPENSE_CATEGORIES` | Comma-separated list of expense categories | `"Food,Groceries,Travel,Rent,Utilities,Money Transfer,Entertainment,Healthcare,Shopping,Other"` |
| `CURRENCY` | Currency symbol to use | `jpy` |

To modify these settings after deployment, update the ConfigMap and restart the pod:

```bash
kubectl edit configmap expenseowl-config -n expenseowl
kubectl rollout restart statefulset expenseowl -n expenseowl
```

Sources: [kubernetes/Expenseowl-configmap.yml]()

### Storage Configuration

By default, ExpenseOwl uses a PersistentVolumeClaim with 1GB of storage. The data is stored at `/app/data` within the container. If you need to modify the storage size or class, edit the PVC manifest before deployment.

Sources: [kubernetes/Expenseowl-pvc.yml](), [kubernetes/Expenseowl-Deployment.yml]()

## Verifying the Deployment

After deploying, you can verify that all components are running properly:

```bash
# Check the namespace
kubectl get all -n expenseowl

# Check the StatefulSet and Pod
kubectl get statefulset -n expenseowl
kubectl get pods -n expenseowl

# Check the Service and Ingress
kubectl get svc -n expenseowl
kubectl get ingress -n expenseowl

# View logs
kubectl logs -n expenseowl statefulset/expenseowl
```

## Accessing the Application

Depending on your cluster configuration, you can access ExpenseOwl through:

1. **Ingress** (if configured): Visit `http://expenseowl.localhost` or the domain you configured in the Ingress
2. **Port forwarding**: Run `kubectl port-forward -n expenseowl svc/expenseowl-svc 8080:8080` and then visit `http://localhost:8080`

## Troubleshooting

If you encounter issues with the deployment, check the following:

1. Ensure all pods are running: `kubectl get pods -n expenseowl`
2. Check pod logs: `kubectl logs -n expenseowl pod/expenseowl-0`
3. Verify the PVC is bound: `kubectl get pvc -n expenseowl`
4. Check the Ingress configuration: `kubectl describe ingress -n expenseowl`

Common issues include:
- Storage class not available (modify the PVC to use an available storage class)
- Ingress controller not installed (skip the Ingress step and use port forwarding)
- Image pull errors (ensure your cluster can access the Docker Hub registry)

## Upgrading

To upgrade ExpenseOwl to a newer version:

```bash
# Update the image tag if needed
kubectl set image statefulset/expenseowl -n expenseowl expenseowl=tanq16/expenseowl:new-tag

# Or apply all manifests again after updating them
kubectl apply -f kubernetes/
```

---

# Page: Binary Deployment

# Binary Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/expenseowl/main.go](cmd/expenseowl/main.go)
- [internal/api/import-export.go](internal/api/import-export.go)
- [kubernetes/README.md](kubernetes/README.md)

</details>



## Purpose and Scope

This document provides detailed instructions for deploying ExpenseOwl as a standalone binary executable. It covers obtaining the binary (through downloads or building from source), running it with various configuration options, and managing the associated data storage. For container-based deployment alternatives, see [Docker Deployment](#5.1) or [Kubernetes Deployment](#5.2).

## Overview

Binary deployment is the simplest method to run ExpenseOwl, requiring minimal setup. The application is distributed as a self-contained executable that embeds all necessary web assets and templates, making it ideal for personal use or simple environments without containerization.

```mermaid
flowchart TB
    subgraph "Binary Deployment"
        ExpenseOwlBinary["ExpenseOwl Binary"]
        DataDirectory["Data Directory"]
        HTTP["HTTP Server :8080"]
    end

    ExpenseOwlBinary -->|"reads/writes"| DataDirectory
    ExpenseOwlBinary -->|"starts"| HTTP
    User -->|"http://localhost:8080"| HTTP

    subgraph "Data Files"
        DataDirectory -->|"contains"| ConfigFile["config.json"]
        DataDirectory -->|"contains"| ExpensesFile["expenses.json"]
    end
```

Sources: [cmd/expenseowl/main.go:14-61]()

## Obtaining the Binary

### Pre-built Binaries

ExpenseOwl distributes pre-compiled binaries for various operating systems and architectures through its GitHub releases page.

1. Navigate to the [ExpenseOwl Releases](https://github.com/Tanq16/ExpenseOwl/releases) page
2. Download the appropriate binary for your operating system and architecture
3. For Linux/macOS users, make the binary executable with `chmod +x expenseowl`

### Building from Source

If you prefer to build from source, you have two options:

#### Option 1: Direct Installation via Go

```bash
go install github.com/tanq16/expenseowl/cmd/expenseowl@latest
```

This command installs the binary directly into your `$GOBIN` directory.

#### Option 2: Manual Build

```bash
git clone https://github.com/tanq16/expenseowl.git
cd expenseowl
go build ./cmd/expenseowl
```

Sources: [README.md:125-142]()

## Running the Binary

### Basic Usage

Once you have the binary, you can run it directly:

```bash
./expenseowl
```

By default, this will:
- Create a `data` directory in the current working directory
- Start the HTTP server on port 8080
- Make the web interface available at `http://localhost:8080`

```mermaid
sequenceDiagram
    participant User
    participant Binary as "ExpenseOwl Binary"
    participant FileSystem as "File System"
    participant WebBrowser as "Web Browser"
    
    User->>Binary: "./expenseowl"
    Binary->>FileSystem: Check for "data" directory
    alt Directory doesn't exist
        Binary->>FileSystem: Create "data" directory
        Binary->>FileSystem: Initialize config.json with defaults
    end
    Binary->>FileSystem: Check for expenses.json
    alt File doesn't exist
        Binary->>FileSystem: Create empty expenses.json
    end
    Binary->>User: "Starting server on port 8080..."
    User->>WebBrowser: Navigate to http://localhost:8080
    WebBrowser->>Binary: HTTP Request
    Binary->>WebBrowser: Serve ExpenseOwl UI
```

Sources: [cmd/expenseowl/main.go:63-67](), [README.md:164-168]()

### Configuration Options

#### Data Directory Location

You can specify a custom location for the data directory using the `-data` flag:

```bash
./expenseowl -data /path/to/custom/directory
```

This is useful when:
- You want to store data in a specific location
- You need to use a shared or mounted volume
- You're running multiple instances with separate data stores

Sources: [cmd/expenseowl/main.go:64](), [README.md:166-168]()

#### Initial Configuration via Environment Variables

When setting up ExpenseOwl for the first time, you can configure initial settings through environment variables:

##### Currency Configuration

```bash
CURRENCY=eur ./expenseowl
```

This sets the initial currency symbol to Euro (€). If not specified, ExpenseOwl defaults to USD ($).

##### Category Configuration

```bash
EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" ./expenseowl
```

This customizes the initial expense categories. Without this setting, ExpenseOwl loads a default set of categories.

##### Start Date Configuration

```bash
START_DATE="15" ./expenseowl
```

This sets the monthly period to begin on the 15th of each month.

**Note:** These environment variables only affect first-time initialization. Once the configuration file is created, use the settings UI to make changes.

Sources: [README.md:199-216]()

## Data Management

### Data Storage Structure

ExpenseOwl's binary deployment stores all data in the specified data directory with two main files:

| File | Purpose | Format |
|------|---------|--------|
| `config.json` | Stores application settings | JSON |
| `expenses.json` | Stores all expense records | JSON |

### Backup and Migration

To backup or migrate your ExpenseOwl data:

1. **Backup:** Simply copy the entire data directory
2. **Restore/Migrate:** Copy the backed-up data directory to the new location
3. **Run with restored data:** Point ExpenseOwl to the restored data directory
   ```bash
   ./expenseowl -data /path/to/restored/data
   ```

### Importing and Exporting Data

ExpenseOwl provides built-in functionality to import/export data through the web UI:

1. Navigate to `http://localhost:8080/settings`
2. Use the Import/Export section to:
   - Export all expenses as JSON or CSV
   - Import expenses from JSON or CSV files

This feature facilitates data migration from other expense tracking systems.

Sources: [internal/api/import-export.go:18-334](), [README.md:218-239]()

## Integration with System Services

### Running as a Systemd Service (Linux)

For Linux systems using systemd, you can create a service to run ExpenseOwl automatically:

1. Create a systemd service file:
   ```bash
   sudo nano /etc/systemd/system/expenseowl.service
   ```

2. Add the following content:
   ```
   [Unit]
   Description=ExpenseOwl Expense Tracking System
   After=network.target

   [Service]
   Type=simple
   User=your_username
   ExecStart=/path/to/expenseowl -data /path/to/data
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   ```

3. Enable and start the service:
   ```bash
   sudo systemctl enable expenseowl
   sudo systemctl start expenseowl
   ```

## Binary Architecture

The following diagram shows how the ExpenseOwl binary is structured internally:

```mermaid
graph TD
    subgraph "ExpenseOwl Binary Structure"
        main["main.go - Entry Point"]
        handler["api.Handler"]
        config["config.Config"]
        storage["storage.Storage Interface"]
        jsonStorage["jsonfile.Storage Implementation"]
        webEmbed["web.Embedded Assets"]
    end
    
    main -->|"initializes"| config
    main -->|"creates"| storage
    main -->|"creates"| handler
    main -->|"registers routes with"| handler
    
    handler -->|"uses"| config
    handler -->|"uses"| storage
    handler -->|"serves"| webEmbed
    
    storage -->|"implemented by"| jsonStorage
    jsonStorage -->|"reads/writes"| fileSystem["File System (data directory)"]
    
    user["User"] -->|"HTTP requests"| handler
```

Sources: [cmd/expenseowl/main.go:15-61]()

## Binary Deployment vs. Other Options

The following table compares the different deployment options available for ExpenseOwl:

| Feature | Binary | Docker | Kubernetes |
|---------|--------|--------|------------|
| Setup Complexity | Low | Medium | High |
| Resource Usage | Low | Medium | Medium-High |
| Process Isolation | None | Container-level | Pod-level |
| System Requirements | None | Docker Engine | Kubernetes Cluster |
| Update Process | Replace binary | Pull new image | Update deployment |
| Data Persistence | Local directory | Docker volume | Persistent Volume Claim |
| Best For | Personal use, simple deployments | Home lab, single-server deployments | Multi-node deployments, high availability |

Sources: [README.md:94-146]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This guide provides a comprehensive overview for developers who want to contribute to or modify ExpenseOwl. It covers setting up a development environment, understanding the codebase structure, and following proper contribution practices. For information about deploying ExpenseOwl in various environments, please refer to the [Deployment Options](#5) page.

## Setting Up the Development Environment

### Prerequisites

To develop ExpenseOwl, you'll need:

- Go 1.23 or later
- Git
- A code editor (VSCode recommended)
- Docker (optional, for container-based development)

### Getting the Source Code

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/Tanq16/ExpenseOwl.git
cd ExpenseOwl
```

### Building from Source

To build the application locally:

```bash
go build ./cmd/expenseowl
```

This will create an executable in your current directory. Run it with:

```bash
./expenseowl
```

For development, you can also use:

```bash
go run ./cmd/expenseowl
```

Sources: [README.md:129-142](), [go.mod:1-5]()

## Project Structure

The ExpenseOwl codebase follows a standard Go project layout:

```mermaid
graph TD
    subgraph "Project Structure"
        root["ExpenseOwl Repository"]
        cmd["cmd/expenseowl - Main application entry points"]
        internal["internal/ - Internal packages"]
        kubernetes["kubernetes/ - Kubernetes deployment files"]
        assets["assets/ - Static assets like logos"]
        
        root --> cmd
        root --> internal
        root --> kubernetes
        root --> assets
        
        subgraph "Internal Packages"
            api["api/ - API handlers"]
            config["config/ - Configuration management"]
            storage["storage/ - Storage interface"]
            web["web/ - Web UI templates and static files"]
        end
        
        internal --> api
        internal --> config
        internal --> storage
        internal --> web
    end
```

Sources: [README.md:249-255]()

## Development Workflow

### Key Architecture Components

Before diving into development, it's important to understand how the components interact:

```mermaid
flowchart TD
    subgraph "Development Architecture"
        main["cmd/expenseowl/main.go\nApplication Entry Point"]
        handlers["internal/api/handlers.go\nAPI Endpoints"]
        storage["internal/storage/storage.go\nStorage Interface"]
        jsonStorage["internal/storage/jsonfile/storage.go\nJSON Implementation"]
        config["internal/config/config.go\nConfiguration"]
        webUI["internal/web/\nFrontend Assets"]
        
        main --> handlers
        main --> config
        main --> storage
        main --> webUI
        
        handlers --> config
        handlers --> storage
        storage --> jsonStorage
        
        subgraph "Frontend Components"
            dashboard["index.html\nDashboard View"]
            tableView["table.html\nTable View"]
            settings["settings.html\nSettings View"]
            js["JavaScript Files"]
            css["CSS Styles"]
        end
        
        webUI --> dashboard
        webUI --> tableView
        webUI --> settings
        webUI --> js
        webUI --> css
    end
```

Sources: [README.md:29-37](), [README.md:249-255]()

### Making Changes

When developing new features or fixing bugs, follow these guidelines:

1. **Frontend Changes**:
   - Modify files in the `internal/web/templates/` directory
   - Test changes by viewing the UI at `http://localhost:8080`

2. **Backend Changes**:
   - Modify the relevant Go files in the `internal/` directory
   - Follow Go's code conventions
   - Test your changes with appropriate test cases

3. **Configuration Changes**:
   - Update the configuration system in `internal/config/`
   - Consider backward compatibility

### Testing

ExpenseOwl doesn't have automated tests yet, but you should manually test:

1. UI responsiveness across different screen sizes
2. Dark and light theme appearance
3. Core functionality (adding, viewing, deleting expenses)
4. Import/export functionality

## Building and Packaging

### Building for Different Platforms

ExpenseOwl supports cross-compilation for various platforms:

```bash
# Build for Linux (amd64)
GOOS=linux GOARCH=amd64 go build -o expenseowl-linux-amd64 ./cmd/expenseowl

# Build for Windows (amd64)
GOOS=windows GOARCH=amd64 go build -o expenseowl-windows-amd64.exe ./cmd/expenseowl

# Build for macOS (arm64)
GOOS=darwin GOARCH=arm64 go build -o expenseowl-darwin-arm64 ./cmd/expenseowl
```

### Building Docker Images

To build a Docker image locally:

```bash
docker build -t expenseowl:local .
```

To run the image:

```bash
docker run -p 8080:8080 -v $HOME/expenseowl:/app/data expenseowl:local
```

Sources: [Dockerfile:1-26](), [README.md:95-109]()

## Continuous Integration and Deployment

ExpenseOwl uses GitHub Actions for CI/CD:

```mermaid
flowchart TD
    push["Push to main branch"] --> workflow["GitHub Actions Workflow\n.github/workflows/release.yml"]
    workflow --> version["Determine New Version"]
    version --> release["Create GitHub Release"]
    release --> build["Build Binaries\n(Linux, Windows, macOS)"]
    build --> upload["Upload Release Assets"]
    upload --> publish["Publish Release"]
    publish --> docker["Build & Push Docker Images"]
    
    subgraph "Docker Images"
        tag1["tanq16/expenseowl:main"]
        tag2["tanq16/expenseowl:vX.Y"]
    end
    
    docker --> tag1
    docker --> tag2
```

The workflow:

1. When code is pushed to the `main` branch, the workflow automatically triggers
2. It determines the new version number based on previous releases
3. Creates a new GitHub release
4. Builds binaries for multiple platforms and architectures
5. Uploads the binaries to the GitHub release
6. Builds and pushes Docker images to Docker Hub

Sources: [.github/workflows/release.yml:1-113]()

## Progressive Web App Development

ExpenseOwl includes PWA capabilities:

```mermaid
flowchart LR
    subgraph "PWA Components"
        manifest["manifest.json\nPWA Configuration"]
        serviceWorker["Service Worker\nOffline Capabilities"]
        icons["PWA Icons\nFor App Installation"]
    end
    
    manifest --> installable["Installable App Experience"]
    serviceWorker --> offline["Offline Functionality"]
    icons --> branding["App Branding on Devices"]
```

The manifest.json file contains the PWA configuration:
- App name and shortname
- Icons in different sizes
- Display type (standalone)
- Theme and background colors

Sources: [internal/web/templates/manifest.json:1-23](), [README.md:64-71]()

## Import/Export System Development

When working with the import/export functionality:

```mermaid
flowchart TD
    subgraph "Import/Export Flow"
        exportReq["Export Request"] --> getAll["Get All Expenses"]
        getAll --> format["Format as CSV/JSON"]
        format --> send["Send as Attachment"]
        
        importReq["Import Request"] --> parse["Parse File"]
        parse --> validate["Validate Data"]
        validate --> transform["Transform to Internal Format"]
        transform --> save["Save to Storage"]
        save --> updateCats["Update Categories if Needed"]
    end
```

The system supports multiple date formats and handles category mapping intelligently:
- New categories from imports are added to the configuration
- Import processes are throttled to avoid overwhelming storage
- Data is sanitized to ensure integrity

Sources: [internal/api/import-export.go:1-335]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Wait for review and address feedback

### Code Style

Follow these guidelines:
- Use Go's standard formatting (`go fmt`)
- Keep code simple and focused
- Maintain the project's philosophy of simplicity
- Ensure sensible defaults for new features
- Use environment variables for configuration when appropriate

Sources: [README.md:242-248]()

## Kubernetes Development

For Kubernetes development:

```mermaid
flowchart TD
    subgraph "Kubernetes Resources"
        namespace["_namespace.yml\nExpenseOwl Namespace"]
        deployment["Expenseowl-Deployment.yml\nDeployment Configuration"]
        configmap["Expenseowl-configmap.yml\nConfiguration"]
        service["Expenseowl-svc.yml\nService Definition"]
        pvc["Expenseowl-pvc.yml\nPersistent Volume Claim"]
        ingress["Expenseowl-ingress.yml\nIngress Configuration"]
    end
    
    namespace --> deployment
    configmap --> deployment
    deployment --> service
    pvc --> deployment
    service --> ingress
```

The Kubernetes deployment files are community-supported and provide a sample implementation for running ExpenseOwl in a Kubernetes environment.

Sources: [kubernetes/README.md:1-18]()

## Testing with Mock Data

When testing ExpenseOwl during development, you can:

1. Use the import functionality to load test data
2. Create a sample CSV file with test expenses
3. Import it through the UI at Settings > Import Data
4. Alternatively, use the API to add test expenses programmatically

This allows you to quickly populate the application with data for testing visualizations and functionality.

## Troubleshooting Common Development Issues

### Frontend Issues
- If changes don't appear, clear your browser cache
- For PWA issues, uninstall and reinstall the app

### Backend Issues
- Check the console logs for error messages
- Ensure the data directory is writable
- Verify JSON file integrity if experiencing data issues

### Building Issues
- Ensure you have the correct Go version (1.23+)
- Check for dependency issues with `go mod tidy`

## Conclusion

ExpenseOwl follows a philosophy of simplicity and practicality. When contributing, maintain this approach by keeping features focused and ensuring the application remains easy to deploy and use. For questions or issues not covered in this guide, please open an issue on the GitHub repository.

---

# Page: Setting Up the Development Environment

# Setting Up the Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [internal/api/import-export.go](internal/api/import-export.go)
- [kubernetes/README.md](kubernetes/README.md)

</details>



## Purpose and Scope

This document provides comprehensive instructions for setting up a development environment for the ExpenseOwl repository. It covers prerequisites, repository cloning, building, running, and testing the application. For information about generating test data, see [Testing with Mock Data](#6.2). For deployment options, refer to the [Deployment Options](#5) section.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Go programming language** (1.16 or higher required for embed package support)
- **Git** for repository management
- **Web browser** for testing the UI
- **Docker** (optional) for containerized development

Sources: [README.md:129-142]()

## Repository Structure

The ExpenseOwl codebase is organized with a clear separation of concerns between frontend and backend components.

```mermaid
graph TD
    subgraph "ExpenseOwl Repository Structure"
        root["Root"]
        cmd["cmd/expenseowl/"]
        internal["internal/"]
        web["web/"]
        assets["assets/"]
        kubernetes["kubernetes/"]
        
        root --> cmd
        root --> internal
        root --> web
        root --> assets
        root --> kubernetes
        
        cmd --> main["main.go"]
        
        internal --> api["api/"]
        internal --> config["config/"]
        internal --> storage["storage/"]
        
        api --> handlers["handlers.go"]
        api --> importexport["import-export.go"]
        
        config --> config_file["config.go"]
        
        storage --> interface["storage.go"]
        storage --> jsonfile["jsonfile/"]
        jsonfile --> jsonstorage["storage.go"]
        
        web --> templates["templates/"]
        web --> static["static/"]
        web --> embed["embed.go"]
        
        templates --> html["HTML files"]
        static --> js["JavaScript files"]
        static --> css["CSS files"]
    end
```

Key components for development:
- **Entry point**: `cmd/expenseowl/main.go` - Application initialization and server setup
- **API handlers**: `internal/api/handlers.go` - REST API endpoints for expense management
- **Import/Export**: `internal/api/import-export.go` - Data import/export functionality
- **Configuration**: `internal/config/config.go` - Application configuration management
- **Storage**: `internal/storage/storage.go` - Storage interface definition
- **JSON storage**: `internal/storage/jsonfile/storage.go` - JSON file implementation
- **Web assets**: `web/static/` - Static assets (CSS, JS)
- **Templates**: `web/templates/` - HTML templates for the UI

Sources: [README.md:23-27](), [internal/api/import-export.go:1-10]()

## Setting Up the Local Development Environment

### Cloning the Repository

```bash
git clone https://github.com/Tanq16/ExpenseOwl.git
cd ExpenseOwl
```

### Building the Application

ExpenseOwl can be built from source using Go:

```bash
go build ./cmd/expenseowl
```

This creates an executable named `expenseowl` in the current directory. Alternatively, you can install it directly to your GOBIN:

```bash
go install github.com/tanq16/expenseowl/cmd/expenseowl@latest
```

### Running the Application Locally

```bash
./expenseowl
```

By default, this will:
- Create a `data` directory in the current working directory
- Start an HTTP server on port 8080
- Make the application accessible at `http://localhost:8080`

You can specify a custom data directory:

```bash
./expenseowl -data /custom/path
```

Sources: [README.md:129-142](), [README.md:164-168]()

## Development Workflow

The development workflow for ExpenseOwl follows this pattern:

```mermaid
flowchart TD
    clone["Clone Repository"]
    setup["Setup Environment"]
    develop["Make Code Changes"]
    build["Build Application"]
    test["Test Changes"]
    commit["Commit Changes"]
    
    clone --> setup
    setup --> develop
    develop --> build
    build --> test
    test -->|Issues Found| develop
    test -->|No Issues| commit
    commit --> develop
```

### Frontend Development

The frontend uses vanilla web technologies:
- HTML templates in `web/templates/`
- CSS in `web/static/css/`
- JavaScript in `web/static/js/`

All web assets are embedded in the binary using Go's embed package via `web/embed.go`. After making changes to frontend files, you must rebuild the application to see the changes.

### Backend Development

The backend is written in Go with these key components:

1. **API Handlers**: Process HTTP requests and responses
2. **Storage System**: Manages expense data persistence
3. **Configuration**: Handles application settings

After modifying backend code, rebuild and restart the application to apply changes.

Sources: [README.md:249-250]()

## Testing Your Changes

### API Testing

You can test the API endpoints using curl or any HTTP client:

```bash
# Get all expenses
curl http://localhost:8080/expenses

# Add a new expense
curl -X PUT http://localhost:8080/expense \
-H "Content-Type: application/json" \
-d '{
 "name": "Groceries",
 "category": "Food",
 "amount": 75.50,
 "date": "2024-03-15T14:30:00Z"
}'
```

### Data Structure

Understanding the data structures is important for development:

1. **Expense Object**:
   ```json
   {
     "id": "uuid-string",
     "name": "Expense name",
     "category": "Category name",
     "amount": 99.99,
     "date": "2023-01-01T12:00:00Z"
   }
   ```

2. **Configuration Object**:
   ```json
   {
     "currency": "USD",
     "categories": ["Rent", "Food", "Transport", "Fun", "Bills", "Income"],
     "startDate": "15"
   }
   ```

Sources: [internal/api/import-export.go:17-45](), [README.md:173-186]()

## Development Environment Configuration

ExpenseOwl supports several configuration options through environment variables:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `CURRENCY` | Currency symbol to use | USD ($) |
| `EXPENSE_CATEGORIES` | Comma-separated list of expense categories | Rent,Food,Transport,Fun,Bills,Income |
| `START_DATE` | Day of month to start the monthly period | 1 |
| `DATA_DIR` | Directory for storing data files | ./data |

Example:

```bash
CURRENCY=eur EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" ./expenseowl
```

The configuration is stored in the data directory as `config.json` and can also be modified through the settings UI.

Sources: [README.md:193-216]()

## Docker-Based Development

For Docker-based development:

1. Build a development Docker image:
   ```bash
   docker build -t expenseowl:dev .
   ```

2. Run the container with mounted volumes for persistent data:
   ```bash
   docker run --rm -d \
   --name expenseowl-dev \
   -p 8080:8080 \
   -v $(pwd)/data:/app/data \
   expenseowl:dev
   ```

This approach allows you to test the application in an environment similar to production.

Sources: [README.md:95-122]()

## Component Interaction During Development

The following diagram illustrates how components interact during development:

```mermaid
graph TD
    subgraph "Development Environment"
        dev["Developer"]
        sourceCode["Source Code"]
        buildProcess["Go Build Process"]
        binary["ExpenseOwl Binary"]
        webServer["Web Server (localhost:8080)"]
        storage["Storage Files"]
        browser["Web Browser"]
        
        dev -->|"Modifies"| sourceCode
        sourceCode -->|"Compiled via"| buildProcess
        buildProcess -->|"Produces"| binary
        binary -->|"Starts"| webServer
        binary -->|"Reads/Writes"| storage
        webServer -->|"Serves UI to"| browser
        browser -->|"Used by"| dev
        
        subgraph "Source Code"
            backend["Go Backend"]
            frontend["Web Frontend"]
        end
        
        subgraph "Storage Files"
            expensesJson["expenses.json"]
            configJson["config.json"]
        end
    end
```

This diagram shows the flow from code modification to testing in the browser, highlighting how the different components connect during the development process.

Sources: [README.md:31-43]()

## Import/Export Feature for Development

ExpenseOwl includes a robust import/export system that can be useful during development:

```mermaid
flowchart TD
    developer["Developer"]
    createData["Create Test Data"]
    importFeature["Import Feature"]
    app["ExpenseOwl Application"]
    exportFeature["Export Feature"]
    testData["Test Data Files"]
    
    developer -->|"Creates"| createData
    createData -->|"Produces"| testData
    testData -->|"Used in"| importFeature
    importFeature -->|"Loads into"| app
    app -->|"Saves via"| exportFeature
    exportFeature -->|"Generates"| testData
```

### CSV Import Format
The application accepts CSV files with these columns (case-insensitive):
- name
- category
- amount
- date

### JSON Import Format
JSON files should contain an array of expense objects with the structure shown in the Data Structure section.

This feature allows you to quickly set up test scenarios by preparing and importing test data.

Sources: [internal/api/import-export.go:72-230](), [internal/api/import-export.go:232-334](), [README.md:219-239]()

## Debugging Tips

### Backend Debugging
- Use Go's `log` package for output logging
- Run with verbose logging to see API requests and responses
- Directly inspect the JSON files in the data directory

### Frontend Debugging
- Use browser developer tools to debug JavaScript issues
- Check the Network tab to monitor API requests
- Use console.log statements for debugging JavaScript code

## Contributing Guidelines

When developing for ExpenseOwl, follow these guidelines:

1. Maintain the project's simplicity-first philosophy
2. Use the existing technology stack:
   - Backend: Go
   - Storage: JSON files
   - Frontend: Chart.js and vanilla web technologies (HTML, JS, CSS)
3. Ensure additions have sensible defaults
4. For minor issues like typos, open an issue rather than a PR

For information about the CI/CD pipeline, see [CI/CD Pipeline](#6.3).

Sources: [README.md:241-248]()

---

# Page: Testing with Mock Data

# Testing with Mock Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.sum](go.sum)

</details>



This document explains how to generate and utilize mock data for testing ExpenseOwl components and functionality. Mock data enables controlled testing environments that simulate real-world usage without requiring actual user data. For information about setting up the development environment, see [Setting Up the Development Environment](#6.1), and for details on the CI/CD pipeline integration, see [CI/CD Pipeline](#6.3).

## Purpose of Mock Data Testing

Mock data testing serves several essential functions in ExpenseOwl development:

1. Providing consistent test data for UI and API testing
2. Enabling repeatable test scenarios for different expense patterns
3. Validating data handling across storage, API, and visualization components
4. Supporting continuous integration testing without real user data

## Mock Data Generation

ExpenseOwl offers multiple approaches for generating test data that simulates real expense records.

### Mock Data Structure

The mock expense data follows the same structure as production data, ensuring tests accurately represent real application behavior.

```mermaid
classDiagram
    class "Expense" {
        +string ID
        +string Title
        +float Amount
        +string Category
        +string Date
        +string Notes
        +bool Recurring
    }
    
    class "Category" {
        +string Name
        +string Color
    }
    
    class "MockDataGenerator" {
        +GenerateExpenses(count int, startDate string, endDate string) []Expense
        +GenerateCategories(count int) []Category
        +GenerateRandomAmount(min float, max float) float
    }
    
    "MockDataGenerator" --> "Expense" : creates
    "MockDataGenerator" --> "Category" : creates
```

Sources: The structure is inferred from the system architecture diagrams and the knowledge that the system tracks expenses with categories.

### Random Data Generation Methods

The system uses the Google UUID library for generating unique identifiers for mock expenses. This ensures each test expense has a valid, unique ID just like in production.

```mermaid
flowchart TD
    subgraph "Mock Data Generation"
        start["Start Generation"]
        configParams["Configure Parameters\n(count, date range, categories)"]
        generateUUIDs["Generate UUIDs\n(github.com/google/uuid)"]
        createExpenses["Create Expense Objects"]
        randomizeValues["Randomize Values\n(amounts, categories, dates)"]
        returnData["Return Mock Dataset"]
    end
    
    start --> configParams
    configParams --> generateUUIDs
    generateUUIDs --> createExpenses
    createExpenses --> randomizeValues
    randomizeValues --> returnData
```

Sources: The UUID dependency is confirmed from [go.sum:1-2]().

## Using Mock Data for Testing

### Frontend Component Testing

Testing frontend components with mock data allows verification of visualization accuracy, form handling, and UI state management.

#### Dashboard Testing with Mock Data

```mermaid
flowchart LR
    subgraph "Mock Data Flow for Dashboard Testing"
        mockData["Mock Expense\nData Set"]
        apiMock["API Mock/Stub"]
        chartJS["Chart.js\nVisualization"]
        expenseForm["Expense Form"]
        validation["Validation Logic"]
    end
    
    mockData --> apiMock
    apiMock --> chartJS
    apiMock --> expenseForm
    expenseForm --> validation
```

Sources: Based on system architecture diagrams showing dashboard components.

### Backend API Testing

Mock data enables comprehensive testing of API handlers, ensuring proper data validation, storage operations, and response formatting.

#### API Handler Testing Flow

```mermaid
flowchart TD
    subgraph "API Handler Testing"
        mockRequest["Mock HTTP Request"]
        apiHandler["API Handler"]
        mockStorage["Mock Storage Implementation"]
        responseValidation["Response Validation"]
    end
    
    mockRequest -->|"PUT/DELETE/GET"| apiHandler
    apiHandler -->|"Store/Retrieve"| mockStorage
    mockStorage -->|"Data"| apiHandler
    apiHandler -->|"JSON Response"| responseValidation
```

Sources: Based on backend architecture diagrams in system overview.

### Storage System Testing

Testing storage operations with mock data ensures proper persistence, retrieval, and data integrity maintenance.

## Setting Up Test Data

### Creating a Test Dataset

To use mock data for testing ExpenseOwl, follow these steps:

1. Generate a standard test dataset
2. Set up the test environment with the dataset
3. Run tests against the mock data
4. Validate results against expected outcomes

### Example Test Dataset Structure

| Field      | Example Mock Values                                     | Purpose                             |
|------------|--------------------------------------------------------|-------------------------------------|
| ID         | Random UUIDs using google/uuid                         | Unique identifiers for expenses     |
| Title      | "Grocery Shopping", "Rent Payment", "Utility Bill"     | Descriptive expense names           |
| Amount     | Random values between 5.00 and 2000.00                 | Expense amounts in configured currency |
| Category   | "Food", "Housing", "Transportation", "Entertainment"   | Standard expense categories         |
| Date       | Dates within test period (e.g., last 3 months)         | Chronological expense distribution  |
| Notes      | Optional text descriptions                             | Additional expense details          |
| Recurring  | Boolean flags (true/false)                             | Identify recurring expenses         |

## Testing Scenarios

### Scenario-Based Test Data Generation

Different testing scenarios require specialized mock data. The following table outlines common test scenarios and their mock data requirements:

| Test Scenario | Mock Data Requirements | Purpose |
|---------------|------------------------|---------|
| Monthly Budget Overview | Expenses spread across full month with various categories | Test dashboard visualization and monthly calculations |
| Category Analysis | Multiple expenses in each category with varying amounts | Test category-based filtering and calculations |
| Date Range Filtering | Expenses spanning multiple months | Test date range selection functionality |
| Import/Export | Structured data compatible with CSV/JSON formats | Test data migration features |
| Edge Cases | Very large/small amounts, long text fields, special characters | Test system robustness |

### End-to-End Testing

For comprehensive testing, create mock datasets that exercise all application features:

```mermaid
flowchart TD
    subgraph "End-to-End Testing Flow"
        mockData["Complete Mock\nTest Dataset"]
        importData["Import Test Data"]
        viewDashboard["View Dashboard"]
        checkViz["Verify Visualizations"]
        addExpense["Add New Expense"]
        editExpense["Edit Existing Expense"]
        deleteExpense["Delete Expense"]
        exportData["Export Data"]
        validateExport["Validate Export"]
    end
    
    mockData --> importData
    importData --> viewDashboard
    viewDashboard --> checkViz
    checkViz --> addExpense
    addExpense --> editExpense
    editExpense --> deleteExpense
    deleteExpense --> exportData
    exportData --> validateExport
```

## Best Practices for Mock Data Testing

### Creating Realistic Test Data

- Generate expenses that follow realistic patterns (e.g., recurring monthly bills)
- Include a variety of categories that match typical user behavior
- Create data spanning multiple time periods to test time-based features
- Include edge cases (very large expenses, expenses with special characters)

### Automating Mock Data Generation

For efficient testing, automate the creation of mock data:

```mermaid
flowchart LR
    subgraph "Automated Mock Data Pipeline"
        config["Test Configuration"]
        generator["Mock Data Generator"]
        testDB["Test Storage"]
        testSuite["Test Suite Execution"]
        results["Test Results"]
    end
    
    config --> generator
    generator --> testDB
    testDB --> testSuite
    testSuite --> results
```

## Integration with CI/CD Pipeline

Mock data testing can be integrated into the CI/CD pipeline to ensure consistent testing on every code change. For more details on CI/CD integration, see [CI/CD Pipeline](#6.3).

## Conclusion

Effective testing with mock data enables comprehensive validation of ExpenseOwl functionality without requiring real user data. By following the approaches outlined in this document, developers can ensure the application handles expense data consistently and correctly under various scenarios.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [go.mod](go.mod)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for ExpenseOwl. The pipeline automates the building, testing, versioning, and deployment processes of the application. It covers the GitHub Actions workflow, version management strategy, build matrix, and Docker image publishing.

## Pipeline Overview

The CI/CD pipeline for ExpenseOwl is implemented using GitHub Actions and consists of several sequential jobs that handle different aspects of the release process. The pipeline is designed to automatically create versioned releases, build cross-platform binaries, and publish Docker images.

```mermaid
flowchart TD
    PR["Push to main branch"] --> Trigger["Trigger CI/CD Pipeline"]
    Manual["Manual workflow dispatch"] --> Trigger
    
    subgraph "Pipeline Jobs"
        Trigger --> CreateRelease["create-release: Version management & draft release"]
        CreateRelease --> Build["build: Cross-platform binary compilation"]
        Build --> Publish["publish: Release finalization"]
        Publish --> Docker["docker: Container image building"]
    end
    
    CreateRelease -- "version output" --> Build
    CreateRelease -- "version output" --> Docker
    
    Build --> GHRelease["GitHub Release with binaries"]
    Docker --> DockerHub["Docker Hub Repository"]
```

The pipeline is triggered either by pushing code to the main branch or through manual workflow dispatch. It consists of four main jobs that execute sequentially:

1. **create-release**: Determines the new version number and creates a draft GitHub release
2. **build**: Builds binaries for multiple platforms and uploads them to the GitHub release
3. **publish**: Finalizes the GitHub release by removing its draft status
4. **docker**: Builds and pushes Docker images to Docker Hub

Sources: [.github/workflows/release.yml:3-6](), [.github/workflows/release.yml:12-113]()

## Triggering Mechanisms

The CI/CD pipeline can be triggered in two ways:

1. **Automatic**: When code is pushed to the main branch
2. **Manual**: Through the GitHub Actions workflow dispatch feature

```mermaid
flowchart LR
    subgraph "Trigger Methods"
        A["Push to main branch"] --> Workflow["GitHub Actions Workflow"]
        B["Manual workflow dispatch"] --> Workflow
    end
    
    Workflow --> Pipeline["ExpenseOwl CI/CD Pipeline"]
```

Sources: [.github/workflows/release.yml:3-6]()

## Version Management

The pipeline implements an automated versioning strategy using semantic versioning (SemVer). It increments the version number based on the latest GitHub release tag.

```mermaid
flowchart TD
    Start["Start Version Management"] --> GetLatest["Get latest release tag"]
    GetLatest --> CheckDefault["Default to v0.0 if none exists"]
    CheckDefault --> Extract["Extract major.minor numbers"]
    Extract --> CheckCommit["Check commit message"]
    
    CheckCommit --> IsVersionBump{"Contains 'version bump'?"}
    IsVersionBump -- "Yes" --> BumpMajor["Increment major version\n Set minor to 0"]
    IsVersionBump -- "No" --> BumpMinor["Increment minor version"]
    
    BumpMajor --> NewVersion["Output new version"]
    BumpMinor --> NewVersion
```

Version increments follow these rules:
- If the most recent commit message contains "version bump", a major version increase occurs (e.g., v1.3 → v2.0)
- Otherwise, only the minor version increases (e.g., v1.3 → v1.4)

Sources: [.github/workflows/release.yml:21-43]()

## Build Matrix

ExpenseOwl uses a build matrix strategy to compile binaries for multiple operating systems and architectures simultaneously.

| Operating System | Architectures | Output Format |
|-----------------|---------------|---------------|
| Linux           | amd64, arm64  | Binary executable |
| Windows         | amd64, arm64  | .exe file |
| macOS (darwin)  | amd64, arm64  | Binary executable |

The build matrix generates a total of 6 different binary combinations that are attached to each GitHub release.

```mermaid
flowchart TD
    BuildJob["Build Job"] --> Matrix["Build Matrix Strategy"]
    
    Matrix --> OS["Operating Systems: \nlinux, windows, darwin"]
    Matrix --> Arch["Architectures: \namd64, arm64"]
    
    OS --> Combinations["6 OS-Architecture combinations"]
    Arch --> Combinations
    
    Combinations --> GoBuild["Go build for each combination"]
    GoBuild --> Upload["Upload to GitHub Release"]
```

Sources: [.github/workflows/release.yml:55-76]()

## Release Process

The release process is divided into three distinct jobs:

1. **Draft Creation**: A draft GitHub release is created with the new version number
2. **Binary Upload**: Cross-platform binaries are built and attached to the release
3. **Publication**: The release is finalized by removing the draft status

```mermaid
flowchart LR
    subgraph "create-release job"
        Version["Determine Version"] --> CreateDraft["Create Draft Release"]
    end
    
    subgraph "build job"
        Matrix["Build Matrix"] --> BuildBinaries["Build Binaries"]
        BuildBinaries --> UploadAssets["Upload Release Assets"]
    end
    
    subgraph "publish job"
        FinishRelease["Publish Release"]
    end
    
    CreateDraft -- "version output" --> BuildBinaries
    UploadAssets --> FinishRelease
```

Sources: [.github/workflows/release.yml:13-87]()

## Docker Image Building

As the final step in the pipeline, Docker images are built and pushed to Docker Hub.

```mermaid
flowchart TD
    DockerJob["Docker Job"] --> Setup["Setup Docker Buildx"]
    Setup --> Login["Login to Docker Hub"]
    Login --> BuildPush["Build and Push Images"]
    
    BuildPush --> Platforms["Supported Platforms:\nlinux/amd64, linux/arm64"]
    BuildPush --> Tags["Image Tags:\n- tanq16/expenseowl:main\n- tanq16/expenseowl:vX.Y"]
```

Key features of the Docker build process:
- Multi-platform image building using Docker Buildx
- Support for both amd64 and arm64 architectures
- Two tags are created for each release:
  - A version-specific tag (e.g., `tanq16/expenseowl:v1.2`)
  - The `main` tag which always points to the latest version

Sources: [.github/workflows/release.yml:89-112](), [Dockerfile:1-25]()

## Permissions and Environment

The GitHub Actions workflow requires specific permissions to function properly:

| Permission | Purpose |
|------------|---------|
| contents: write | Create and manage GitHub releases |
| packages: write | Push to GitHub Packages (if used) |

The workflow uses GitHub's built-in `GITHUB_TOKEN` for authentication with GitHub's API and requires a Docker Hub access token stored in secrets for publishing Docker images.

Sources: [.github/workflows/release.yml:8-10](), [.github/workflows/release.yml:99-103]()

## Dockerfile

The Dockerfile uses a multi-stage build approach to minimize the final image size:

1. First stage: Uses `golang:alpine` to build the application
2. Second stage: Uses `alpine:latest` as a minimal runtime container

```mermaid
flowchart TD
    subgraph "First Stage (Builder)"
        GolangImage["golang:alpine image"] --> WorkDir["Set working directory"]
        WorkDir --> Copy["Copy source code"]
        Copy --> Build["Build application"]
    end
    
    subgraph "Second Stage (Runtime)"
        AlpineImage["alpine:latest image"] --> DataDir["Create data directory"]
        DataDir --> CopyBinary["Copy binary from builder"]
        CopyBinary --> Expose["Expose port 8080"]
        Expose --> CMD["Set CMD to run the server"]
    end
    
    Build --> CopyBinary
```

This approach ensures that the final Docker image only contains the compiled binary and necessary runtime dependencies, without including the full Go development environment or source code.

Sources: [Dockerfile:1-25]()

## Relationship to Deployment Options

The CI/CD pipeline produces artifacts that support all the deployment options described in the Deployment Options section ([Deployment Options](#5)). The binaries can be used for standalone binary deployment ([Binary Deployment](#5.3)), while the Docker images support both Docker ([Docker Deployment](#5.1)) and Kubernetes ([Kubernetes Deployment](#5.2)) deployment methods.