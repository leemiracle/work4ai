<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 1 ExpenseOwl Overview · fetched 2026-11-12 -->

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

