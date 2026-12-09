<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 5 User Interface · fetched 2026-11-28 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ui/v1beta1/Dockerfile](cmd/ui/v1beta1/Dockerfile)
- [pkg/ui/v1beta1/README.md](pkg/ui/v1beta1/README.md)
- [pkg/ui/v1beta1/frontend/COMMIT](pkg/ui/v1beta1/frontend/COMMIT)
- [pkg/ui/v1beta1/frontend/README.md](pkg/ui/v1beta1/frontend/README.md)
- [pkg/ui/v1beta1/frontend/angular.json](pkg/ui/v1beta1/frontend/angular.json)
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts](pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts)
- [pkg/ui/v1beta1/frontend/package-lock.json](pkg/ui/v1beta1/frontend/package-lock.json)
- [pkg/ui/v1beta1/frontend/package.json](pkg/ui/v1beta1/frontend/package.json)
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts](pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts)
- [pkg/ui/v1beta1/frontend/src/styles.scss](pkg/ui/v1beta1/frontend/src/styles.scss)

</details>



This document describes the web-based user interface (UI) for Katib, which allows users to create, monitor, and manage hyperparameter tuning and neural architecture search experiments visually. The Katib UI provides a convenient alternative to command-line and programmatic interfaces for interacting with the Katib system.

## Overview

The Katib UI is a web application built with Angular framework on the frontend and Go on the backend. It is designed to provide a graphical interface for managing Katib experiments, visualizing trial results, and analyzing the optimization process of hyperparameter tuning.

```mermaid
graph TD
    User["User Browser"] --> |"HTTP/HTTPS"| KatibUI["Katib UI Service"]
    KatibUI --> |"gRPC"| DBManager["DB Manager"]
    DBManager --> |"SQL"| MySQL["MySQL Database"]
    
    subgraph "Katib UI"
        Frontend["Angular Frontend"]
        Backend["Go Backend"]
    end
    
    KatibUI --> Frontend
    KatibUI --> Backend
    Backend --> |"API Requests"| DBManager
```

Sources:
- [cmd/ui/v1beta1/Dockerfile]()
- [pkg/ui/v1beta1/README.md]()

## Architecture

The Katib UI follows a typical web application architecture with a clear separation between frontend and backend components:

```mermaid
graph TD
    subgraph "UI Container"
        subgraph "Frontend"
            AngularApp["Angular Application"] --> Components["UI Components"]
            AngularApp --> Services["UI Services"]
            Components --> ExperimentsList["Experiments List"]
            Components --> ExperimentDetails["Experiment Details"]
            Components --> TrialDetails["Trial Details"]
            Components --> MetricsVisualization["Metrics Visualization"]
        end
        
        subgraph "Backend"
            GoServer["Go HTTP Server"] --> APIHandlers["API Handlers"]
            APIHandlers --> DBManagerClient["DB Manager Client"]
        end
        
        AngularApp --> |"HTTP API Calls"| GoServer
    end
    
    GoServer --> |"gRPC"| ExternalDBManager["External DB Manager"]
```

Sources:
- [cmd/ui/v1beta1/Dockerfile]()
- [pkg/ui/v1beta1/README.md]()
- [pkg/ui/v1beta1/frontend/package.json]()

### Frontend

The frontend is built with Angular 14 and uses Angular Material for UI components. It's structured as a single-page application with different views for experiments and trials.

Key technologies used in the frontend:
- Angular framework (v14.3.0)
- Angular Material design components
- ECharts for visualization and graphs
- Monaco Editor for YAML/JSON editing
- RxJS for reactive programming

Sources:
- [pkg/ui/v1beta1/frontend/package.json]()
- [pkg/ui/v1beta1/frontend/package-lock.json:10-52]()

### Backend

The backend is written in Go and serves two main purposes:
1. Serving the compiled Angular frontend assets
2. Providing an API bridge between the frontend and the Katib DB Manager

The backend is responsible for:
- HTTP request handling
- Communication with Katib DB Manager via gRPC
- Authentication and authorization (when enabled)

Sources:
- [cmd/ui/v1beta1/Dockerfile:49-66]()
- [pkg/ui/v1beta1/README.md:85-99]()

## UI Features and Components

The Katib UI provides various features to help users manage and analyze their experiments:

### 1. Experiments List View

The main view displays a table of all experiments with key information:

| Column | Description |
|--------|-------------|
| Status | Current status of the experiment (e.g., running, completed, failed) |
| Name | Name of the experiment (clickable to view details) |
| Created at | When the experiment was created |
| Successful trials | Number of successful trials |
| Running trials | Number of currently running trials |
| Failed trials | Number of failed trials |
| Optimal trial | Best performing trial based on the objective metrics |
| Actions | Delete button for removing experiments |

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts:20-100]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts:4-86]()

### 2. Experiment Detail View

This view shows detailed information about a specific experiment, including:
- Experiment configuration
- Parameters and their ranges
- Objective metrics
- List of trials with their status and results
- Visualization of trial results

### 3. Trial Detail View

When a specific trial is selected, this view shows:
- Parameter values used in the trial
- Resulting metric values
- Logs and status information
- Visualization of metrics over time

### 4. Visualization Tools

The UI includes various visualization tools to help understand experiment results:
- Line charts for metric progression
- Parallel coordinates plots for parameter correlation
- Bar charts for comparing trial performance
- Scatter plots for parameter space exploration

## Data Flow and Communication

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Katib UI"
    participant Backend as "UI Backend"
    participant DBMgr as "DB Manager"
    participant DB as "MySQL Database"
    
    User->>UI: Access UI in browser
    UI->>Backend: Request experiments list
    Backend->>DBMgr: GetExperimentList()
    DBMgr->>DB: SQL Query
    DB->>DBMgr: Return experiments data
    DBMgr->>Backend: Return experiments
    Backend->>UI: Return JSON data
    UI->>User: Display experiments table
    
    User->>UI: Click experiment name
    UI->>Backend: Get experiment details
    Backend->>DBMgr: GetExperiment()
    DBMgr->>DB: SQL Query for exp & trials
    DB->>DBMgr: Return experiment data
    DBMgr->>Backend: Return experiment details
    Backend->>UI: Return JSON data
    UI->>User: Display experiment details page
```

Sources:
- [pkg/ui/v1beta1/README.md]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()

## UI Implementation Details

### Angular Components Structure

The UI is organized into Angular components that correspond to different views and functionalities:

```mermaid
graph TD
    AppModule["AppModule"] --> AppRoutingModule["AppRoutingModule"]
    AppModule --> AppComponent["AppComponent"]
    
    AppRoutingModule --> ExperimentsModule["ExperimentsModule"]
    ExperimentsModule --> ExperimentsListComponent["ExperimentsListComponent"]
    ExperimentsModule --> ExperimentDetailsComponent["ExperimentDetailsComponent"]
    
    ExperimentsListComponent --> TableComponent["TableComponent"]
    ExperimentDetailsComponent --> TrialsListComponent["TrialsListComponent"]
    ExperimentDetailsComponent --> MetricsComponent["MetricsComponent"]
    
    TrialsListComponent --> TrialDetailsComponent["TrialDetailsComponent"]
    MetricsComponent --> ChartsComponent["ChartsComponent"]
```

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts]()
- [pkg/ui/v1beta1/frontend/angular.json]()

### Backend API Endpoints

The backend provides several API endpoints to serve the UI needs:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/katib/api/v1beta1/experiments` | GET | List all experiments |
| `/katib/api/v1beta1/experiments/{name}` | GET | Get specific experiment details |
| `/katib/api/v1beta1/experiments/{name}` | DELETE | Delete an experiment |
| `/katib/api/v1beta1/experiments/{name}/trials` | GET | Get trials for an experiment |
| `/katib/api/v1beta1/experiments/{name}/suggestions` | GET | Get suggestions for an experiment |
| `/katib/api/v1beta1/experiments` | POST | Create a new experiment |

## Building and Deployment

The Katib UI is built using a multi-stage Docker build process:

1. Clone the Kubeflow common library from a specific commit
2. Build the Kubeflow common library
3. Build the Katib UI frontend using the common library
4. Build the Go backend
5. Combine frontend and backend into a single container

```mermaid
flowchart TD
    A["1. Clone kubeflow/kubeflow repo"] --> B["2. Build common library"]
    B --> C["3. Build Katib UI frontend"]
    D["4. Build Go backend"] --> E["5. Combine frontend/backend into container"]
    C --> E
```

Sources:
- [cmd/ui/v1beta1/Dockerfile:1-73]()
- [pkg/ui/v1beta1/README.md:101-107]()

## Development Environment

For local development, there are two main approaches:

1. **Frontend-only development**: 
   - Build and serve only the Angular frontend
   - Use a proxy to redirect API calls to a real backend

2. **Full-stack development**:
   - Build the frontend
   - Run the Go backend locally
   - Connect to a Katib DB Manager instance (via port-forwarding)

Required tools for development:
- Node.js v16.20.2
- npm v8.19.4
- Go
- Docker (for building container images)

Sources:
- [pkg/ui/v1beta1/README.md:21-99]()
- [pkg/ui/v1beta1/frontend/README.md:1-40]()

## Testing

The UI includes both unit tests and end-to-end tests:

1. **Unit Tests**: Angular components and services are tested using Jasmine and Karma

2. **UI Tests**: End-to-end tests using Cypress to test the UI functionality in a browser

Sources:
- [pkg/ui/v1beta1/frontend/README.md:17-37]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()

## Code Style and Conventions

The UI codebase follows specific code style conventions enforced by:

1. **Prettier**: For code formatting
2. **ESLint**: For code quality and style rules

Developers should run `npm run format:check` and `npm run lint-check` before submitting code changes.

Sources:
- [pkg/ui/v1beta1/README.md:109-134]()
- [pkg/ui/v1beta1/frontend/package.json:12-15]()

## Integration with Kubeflow

The Katib UI integrates with the broader Kubeflow ecosystem by using the Kubeflow frontend common library, which provides:

- Consistent styling and UI components
- Common functionality for Kubernetes resource management
- Shared authentication and authorization mechanisms

When deployed as part of Kubeflow, the Katib UI is available at the path `/katib/`.

Sources:
- [cmd/ui/v1beta1/Dockerfile:1-28]()
- [pkg/ui/v1beta1/frontend/package.json:9]()

---

