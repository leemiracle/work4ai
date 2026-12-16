<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of EMBArk, the web-based enterprise interface for the EMBA firmware security scanner. This page introduces the system architecture, core components, and primary functionality of EMBArk as a centralized firmware analysis platform.

For detailed installation instructions, see [Getting Started](#2). For information about specific subsystems like the analysis engine or worker management, see [Core Systems](#3). For user interface components and frontend development, see [User Interface](#4).

## What is EMBArk

EMBArk is a Django-based web application that serves as an enterprise interface for the EMBA (Embedded Analyzer) firmware security scanner. The system enables centralized firmware analysis with the motto "Scan, Identify, Track, Report." 

**Key Capabilities:**
- **Centralized Analysis**: Web-based interface for uploading and analyzing firmware images
- **Distributed Processing**: SSH-managed worker nodes for scalable analysis across multiple systems  
- **Real-time Monitoring**: WebSocket-based progress tracking during analysis execution
- **Enterprise Dashboard**: Aggregated reporting and visualization of security findings
- **Multi-user Support**: Role-based access control with team management
- **Data Management**: Import/export capabilities for analysis results and device tracking

Sources: [README.md:16-22]()

## System Architecture Overview

EMBArk follows a layered architecture with distinct separation between the web interface, core processing services, and data storage layers.

```mermaid
graph TB
    subgraph "Web Layer"
        WebUI["Web Interface<br/>Django Templates + JavaScript"]
        RestAPI["REST API<br/>Django REST Framework"]
        WebSockets["WebSocket Handler<br/>Daphne ASGI"]
    end
    
    subgraph "Django Applications"
        UploaderApp["uploader<br/>File management & validation"]
        DashboardApp["dashboard<br/>Analysis visualization"]
        UsersApp["users<br/>Authentication & permissions"] 
        PorterApp["porter<br/>Data import/export"]
        TrackerApp["tracker<br/>Device & version tracking"]
    end
    
    subgraph "Core Services"
        BoundedExecutor["BoundedExecutor<br/>Analysis task management"]
        WorkerOrchestrator["Worker Orchestrator<br/>Distributed execution"]
        LogReader["Log Reader<br/>Real-time progress monitoring"]
        ReportGenerator["Report Generator<br/>HTML report serving"]
    end
    
    subgraph "External Integration"
        EMBAScanner["EMBA Scanner<br/>Git submodule integration"]
        SSHWorkers["Remote Worker Nodes<br/>SSH-managed execution"]
    end
    
    subgraph "Data Storage"
        MySQLDB["MySQL Database<br/>Analysis results & metadata"]
        RedisCache["Redis<br/>Task queue & session cache"]
        FileSystem["File System<br/>Firmware files & logs"]
    end
    
    WebUI --> UploaderApp
    WebUI --> DashboardApp
    WebUI --> UsersApp
    RestAPI --> UploaderApp
    RestAPI --> PorterApp
    
    UploaderApp --> BoundedExecutor
    DashboardApp --> ReportGenerator
    PorterApp --> MySQLDB
    TrackerApp --> MySQLDB
    
    BoundedExecutor --> EMBAScanner
    BoundedExecutor --> WorkerOrchestrator
    WorkerOrchestrator --> SSHWorkers
    
    LogReader --> WebSockets
    BoundedExecutor --> LogReader
    
    UploaderApp --> FileSystem
    BoundedExecutor --> MySQLDB
    BoundedExecutor --> RedisCache
```

Sources: [README.md:18-22]()

## Core Component Relationships

This diagram shows the primary classes and modules that implement EMBArk's core functionality, mapping natural language concepts to specific code entities.

```mermaid
graph LR
    subgraph "Django Project Structure"
        EmbarkProject["embark/<br/>Django project root"]
        SettingsModule["embark.settings<br/>Configuration management"]
        UrlsModule["embark.urls<br/>URL routing"]
    end
    
    subgraph "Application Modules"
        UploaderViews["uploader.views<br/>FirmwareUploadView"]
        UploaderModels["uploader.models<br/>FirmwareAnalysis"]
        DashboardViews["dashboard.views<br/>MainDashboardView"]
        UsersViews["users.views<br/>UserManagementView"]
        PorterViews["porter.views<br/>ImportExportView"]
    end
    
    subgraph "Business Logic Classes"
        BoundedExecutorClass["BoundedExecutor<br/>Analysis execution controller"]
        WorkerManagerClass["WorkerManager<br/>SSH worker coordination"]
        LogReaderClass["LogReader<br/>Real-time log processing"]
        ReportServerClass["ReportServer<br/>HTML report serving"]
    end
    
    subgraph "Data Models"
        FirmwareModel["FirmwareAnalysis<br/>Core analysis entity"]
        UserModel["User<br/>Django auth integration"]
        WorkerModel["Worker<br/>Remote node configuration"]
        ResultModel["Result<br/>Analysis findings storage"]
    end
    
    subgraph "Infrastructure"
        DockerCompose["docker-compose.yml<br/>Service orchestration"]
        InstallerScript["installer.sh<br/>System setup automation"]
        RunServerScript["run-server.sh<br/>Server startup management"]
    end
    
    EmbarkProject --> UploaderViews
    EmbarkProject --> DashboardViews
    SettingsModule --> DockerCompose
    
    UploaderViews --> BoundedExecutorClass
    UploaderModels --> FirmwareModel
    DashboardViews --> ReportServerClass
    
    BoundedExecutorClass --> WorkerManagerClass
    BoundedExecutorClass --> LogReaderClass
    WorkerManagerClass --> WorkerModel
    
    FirmwareModel --> ResultModel
    UsersViews --> UserModel
    
    InstallerScript --> DockerCompose
    RunServerScript --> EmbarkProject
```

Sources: [README.md:32-68]()

## Technology Stack

EMBArk is built on a modern web technology stack optimized for enterprise firmware security analysis:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Web Framework** | Django 3.x+ | Primary web application framework |
| **Database** | MySQL 8.0 | Primary data persistence |
| **Cache/Queue** | Redis 5+ | Task queuing and session caching |
| **Frontend** | Bootstrap + Chart.js | Responsive UI and data visualization |
| **WebSockets** | Daphne ASGI | Real-time progress updates |
| **Containerization** | Docker Compose | Service orchestration |
| **Analysis Backend** | EMBA Scanner | Firmware security analysis engine |
| **Worker Communication** | SSH | Remote worker node management |

Sources: [README.md:9](), [README.md:44-68]()

## Key Features

### Enterprise Web Interface
- Role-based access control with granular permissions
- Multi-user team management and collaboration
- Responsive web design for desktop and mobile access
- RESTful API with Swagger documentation

### Distributed Analysis
- Local and remote worker node support via SSH
- Automatic load balancing across available workers  
- Real-time progress monitoring with WebSocket updates
- Fault-tolerant execution with automatic retry mechanisms

### Comprehensive Reporting
- Interactive dashboards with Chart.js visualizations
- HTML report generation and serving
- Data export capabilities for integration with external tools
- Device and vendor tracking for asset management

### EMBA Integration
- Git submodule integration with EMBA scanner
- Seamless firmware analysis workflow
- Support for various firmware formats and architectures
- Automated result parsing and database storage

Sources: [README.md:18-23]()

## Deployment Architecture

EMBArk supports multiple deployment scenarios from single-node development to distributed enterprise deployments:

```mermaid
graph TB
    subgraph "Single Node Deployment"
        SingleHost["EMBArk Host Server"]
        SingleDocker["Docker Services<br/>MySQL + Redis"]
        SingleEMBA["Local EMBA Analysis"]
    end
    
    subgraph "Distributed Deployment"
        MasterNode["EMBArk Master Node<br/>Web interface + coordination"]
        WorkerNode1["Worker Node 1<br/>SSH + EMBA"]
        WorkerNode2["Worker Node 2<br/>SSH + EMBA"]
        WorkerNodeN["Worker Node N<br/>SSH + EMBA"]
        SharedStorage["Shared Storage<br/>NFS or similar"]
    end
    
    subgraph "External Access"
        WebBrowser["Web Browser<br/>HTTPS access"]
        APIClient["API Clients<br/>REST API access"]
        MobileDevice["Mobile Device<br/>Responsive UI"]
    end
    
    SingleHost --> SingleDocker
    SingleHost --> SingleEMBA
    
    MasterNode --> WorkerNode1
    MasterNode --> WorkerNode2  
    MasterNode --> WorkerNodeN
    MasterNode --> SharedStorage
    
    WebBrowser --> MasterNode
    APIClient --> MasterNode
    MobileDevice --> MasterNode
    
    WebBrowser --> SingleHost
    APIClient --> SingleHost
```

Sources: [README.md:32-68]()

---

