<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 6 Distributed Cuckoo · fetched 2026-11-16 -->

# Distributed Cuckoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/distributed/src/.nvmrc](cuckoo/distributed/src/.nvmrc)
- [cuckoo/distributed/src/README.md](cuckoo/distributed/src/README.md)
- [cuckoo/distributed/src/gulpfile.js](cuckoo/distributed/src/gulpfile.js)
- [cuckoo/distributed/src/package.json](cuckoo/distributed/src/package.json)
- [cuckoo/distributed/src/scripts/config.babel](cuckoo/distributed/src/scripts/config.babel)
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel](cuckoo/distributed/src/scripts/lib/DraggableZ.babel)
- [cuckoo/distributed/src/scripts/lib/SVGLoader.babel](cuckoo/distributed/src/scripts/lib/SVGLoader.babel)
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel](cuckoo/distributed/src/scripts/lib/StatsApi.babel)
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel](cuckoo/distributed/src/scripts/lib/WidgetLoader.babel)
- [cuckoo/distributed/src/scripts/main.babel](cuckoo/distributed/src/scripts/main.babel)
- [cuckoo/distributed/src/scripts/sample-data/example-reply.json](cuckoo/distributed/src/scripts/sample-data/example-reply.json)
- [cuckoo/distributed/src/scripts/widgets/activeProcesses.babel](cuckoo/distributed/src/scripts/widgets/activeProcesses.babel)
- [cuckoo/distributed/src/scripts/widgets/cpu.babel](cuckoo/distributed/src/scripts/widgets/cpu.babel)
- [cuckoo/distributed/src/scripts/widgets/disk.babel](cuckoo/distributed/src/scripts/widgets/disk.babel)
- [cuckoo/distributed/src/scripts/widgets/index.babel](cuckoo/distributed/src/scripts/widgets/index.babel)
- [cuckoo/distributed/src/scripts/widgets/memory.babel](cuckoo/distributed/src/scripts/widgets/memory.babel)
- [cuckoo/distributed/src/scripts/widgets/queue.babel](cuckoo/distributed/src/scripts/widgets/queue.babel)
- [cuckoo/distributed/src/scripts/widgets/runningVM.babel](cuckoo/distributed/src/scripts/widgets/runningVM.babel)
- [cuckoo/distributed/src/scripts/widgets/tasks.babel](cuckoo/distributed/src/scripts/widgets/tasks.babel)
- [cuckoo/distributed/src/scss/lib/_ext.scss](cuckoo/distributed/src/scss/lib/_ext.scss)
- [cuckoo/distributed/src/scss/lib/_header.scss](cuckoo/distributed/src/scss/lib/_header.scss)
- [cuckoo/distributed/src/scss/lib/_loader.scss](cuckoo/distributed/src/scss/lib/_loader.scss)
- [cuckoo/distributed/src/scss/lib/_widget.scss](cuckoo/distributed/src/scss/lib/_widget.scss)
- [cuckoo/distributed/src/scss/main.scss](cuckoo/distributed/src/scss/main.scss)
- [cuckoo/distributed/static/css/main.css](cuckoo/distributed/static/css/main.css)
- [cuckoo/distributed/static/js/lib.js](cuckoo/distributed/static/js/lib.js)
- [cuckoo/distributed/static/js/main.js](cuckoo/distributed/static/js/main.js)
- [cuckoo/distributed/templates/index.html](cuckoo/distributed/templates/index.html)
- [cuckoo/distributed/templates/partials/widget-loader.html](cuckoo/distributed/templates/partials/widget-loader.html)
- [cuckoo/distributed/templates/partials/widget-toolbar.html](cuckoo/distributed/templates/partials/widget-toolbar.html)
- [cuckoo/distributed/templates/widgets/active-processes.html](cuckoo/distributed/templates/widgets/active-processes.html)
- [cuckoo/distributed/templates/widgets/amount-prio-queued.html](cuckoo/distributed/templates/widgets/amount-prio-queued.html)
- [cuckoo/distributed/templates/widgets/memory-usage.html](cuckoo/distributed/templates/widgets/memory-usage.html)
- [cuckoo/distributed/templates/widgets/tasks.html](cuckoo/distributed/templates/widgets/tasks.html)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



Distributed Cuckoo is a scalable architecture for Cuckoo Sandbox that enables distributing malware analysis tasks across multiple Cuckoo nodes. This system is designed to handle large-scale analysis requirements by efficiently distributing work and providing centralized management of the analysis workflow.

For information about the core Cuckoo system, see [Core System](#2). For details on the REST API that Distributed Cuckoo interacts with, see [API Server](#5).

## System Overview

Distributed Cuckoo addresses the challenge of scaling malware analysis by implementing a client-server architecture. A central distributed server manages the distribution of tasks to multiple Cuckoo nodes, each running their own complete Cuckoo instance. The system provides a unified interface for submitting samples, monitoring analysis progress, and retrieving results across the entire deployment.

### Key Features

- Distribution of analysis tasks across multiple Cuckoo nodes
- Centralized task submission and management
- Load balancing of analysis tasks
- Real-time monitoring and statistics
- Graphical dashboard for system monitoring
- REST API for programmatic interaction

## Architecture

The Distributed Cuckoo architecture follows a hub and spoke model, with a central server coordinating multiple nodes.

```mermaid
flowchart TB
    subgraph "Distributed Cuckoo System"
        Server["Distributed Server"]
        Dashboard["Distributed Dashboard"]
        API["REST API"]
        
        Server --- Dashboard
        Server --- API
    end
    
    subgraph "Cuckoo Node 1"
        API1["REST API"]
        Instance1["Cuckoo Instance"]
    end
    
    subgraph "Cuckoo Node 2"
        API2["REST API"]
        Instance2["Cuckoo Instance"]
    end
    
    subgraph "Cuckoo Node N"
        API3["REST API"]
        Instance3["Cuckoo Instance"]
    end
    
    Client["Client"]
    
    Client --> API
    Server --> API1
    Server --> API2
    Server --> API3
    
    API1 --> Instance1
    API2 --> Instance2
    API3 --> Instance3
```

Sources: [cuckoo/main.py:753-805](), [cuckoo/distributed/static/js/main.js:1-244]()

## Components

### Distributed Server

The Distributed Server is the central component that manages the distribution of analysis tasks. It maintains a queue of pending tasks and distributes them to available Cuckoo nodes based on their current workload and capabilities.

```mermaid
sequenceDiagram
    participant Client
    participant DistServer as "Distributed Server"
    participant Node as "Cuckoo Node"
    
    Client->>DistServer: Submit Sample
    DistServer->>DistServer: Queue Task
    DistServer->>Node: Check Availability
    Node-->>DistServer: Report Status
    DistServer->>Node: Submit Task
    Node->>Node: Process Task
    Node-->>DistServer: Report Results
    DistServer-->>Client: Return Results
```

Sources: [cuckoo/main.py:756-794]()

### Distributed Dashboard

The Distributed Dashboard provides a real-time view of the entire distributed system, including:

- Node status and availability
- Task queue and processing statistics
- System resource utilization across all nodes
- Historical performance data

The dashboard is built on a custom framework called DraggableZ, which enables creating interactive, draggable widgets for monitoring different aspects of the system.

Sources: [cuckoo/distributed/static/js/main.js:1-244](), [cuckoo/distributed/src/scripts/main.babel:1-151](), [cuckoo/distributed/templates/index.html:1-40]()

### Database Schema

Distributed Cuckoo uses a separate database schema to manage its operations. The database schema includes tables for tracking tasks, nodes, and system statistics.

```mermaid
erDiagram
    TASK {
        int id
        string category
        string target
        string package
        string custom
        string node_id
        datetime created_on
        string status
    }
    
    NODE {
        string name
        string url
        int enabled
        datetime last_check
        string status
    }
    
    TASK_NODE {
        int task_id
        string node_id
        string status
        datetime submitted_on
        datetime completed_on
    }
    
    TASK ||--o{ TASK_NODE : assigned
    NODE ||--o{ TASK_NODE : processes
```

Sources: [cuckoo/main.py:796-819]()

## Installation and Setup

### Prerequisites

Distributed Cuckoo requires:

- PostgreSQL database
- Multiple Cuckoo installations (one for the server, one for each node)
- Network connectivity between server and nodes

### Server Installation

To install the Distributed Cuckoo server component, you need to:

1. Install the Cuckoo package with the "distributed" extra:

```
pip install -U cuckoo[distributed]
```

2. Initialize the Distributed Cuckoo database:

```
cuckoo distributed migrate
```

3. Run the Distributed Cuckoo server:

```
cuckoo distributed server
```

Sources: [setup.py:233-235](), [cuckoo/main.py:796-819]()

### Node Configuration

Each Cuckoo node must:

1. Have the Cuckoo API server running:

```
cuckoo api
```

2. Be accessible from the Distributed Cuckoo server

3. Be registered with the Distributed Cuckoo server via the dashboard or API

Sources: [cuckoo/main.py:492-537]()

## Usage

### Running the Server

The Distributed Cuckoo server can be run using the following command:

```
cuckoo distributed server [--host HOST] [--port PORT]
```

By default, it binds to `localhost:9003`.

For production deployments, you can generate uWSGI or nginx configurations:

```
cuckoo distributed server --uwsgi
cuckoo distributed server --nginx
```

Sources: [cuckoo/main.py:756-794]()

### Running a Distributed Instance

To run a Distributed Cuckoo instance that processes tasks for a specific node:

```
cuckoo distributed instance <name>
```

This command continuously fetches tasks from the Distributed server for the node with the specified name and processes them.

Sources: [cuckoo/main.py:796-804]()

### Database Migration

To create or update the Distributed Cuckoo database schema:

```
cuckoo distributed migrate
```

This runs Alembic migrations to initialize or update the database schema.

Sources: [cuckoo/main.py:806-819]()

## Dashboard

The Distributed Cuckoo dashboard provides real-time monitoring of the distributed system. It features a responsive, widget-based interface that allows users to track various metrics.

### Dashboard Components

```mermaid
graph TD
    Dashboard["Distributed Dashboard"]
    TasksWidget["Tasks Widget"]
    NodesWidget["Nodes Widget"]
    CPUWidget["CPU Usage Widget"]
    MemoryWidget["Memory Usage Widget"]
    DiskWidget["Disk Usage Widget"]
    
    Dashboard --> TasksWidget
    Dashboard --> NodesWidget
    Dashboard --> CPUWidget
    Dashboard --> MemoryWidget
    Dashboard --> DiskWidget
    
    StatsAPI["Stats API"] --> TasksWidget
    StatsAPI --> NodesWidget
    StatsAPI --> CPUWidget
    StatsAPI --> MemoryWidget
    StatsAPI --> DiskWidget
```

Sources: [cuckoo/distributed/src/scripts/widgets/tasks.babel:1-8](), [cuckoo/distributed/src/scripts/widgets/memory.babel:1-2](), [cuckoo/distributed/src/scripts/widgets/cpu.babel:1]()

### Widget System

The dashboard uses a custom framework called DraggableZ that provides:

- Draggable and resizable widgets
- Real-time data updates
- Customizable layouts
- Time-based filtering
- Synchronized widget views

Each widget can operate independently or in sync with others, providing flexibility in monitoring the system.

Sources: [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:1-79](), [cuckoo/distributed/src/scss/lib/_widget.scss:1-207]()

### Stats API

The dashboard interacts with a Stats API that provides data for the various widgets. The API supports:

- Task statistics (completed, failed, pending)
- Node status
- System resources (CPU, memory, disk usage)
- Historical data with different time periods (hour, day, week)

Sources: [cuckoo/distributed/src/scripts/lib/StatsApi.babel:1-36]()

## Implementation Details

### Main Components

Here's a code-level view of the main Distributed Cuckoo components:

```mermaid
classDiagram
    class DistributedServer {
        +run(host, port, debug)
        -init_db()
        -route_tasks()
        -handle_nodes()
    }
    
    class DistributedInstance {
        +run(name)
        -fetch_tasks()
        -process_task()
        -report_results()
    }
    
    class DistributedMigration {
        +run()
        -upgrade_schema()
    }
    
    class DraggableZ {
        +widgets[]
        +initialise()
        +widget(name, options)
        +draw()
        +toggleSync()
    }
    
    class StatsAPI {
        +fetch()
        +date(date)
        +period(period)
        +time(time)
        +node(node)
    }
    
    DistributedServer -- StatsAPI
    DraggableZ -- StatsAPI
```

Sources: [cuckoo/main.py:753-819](), [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:20-450](), [cuckoo/distributed/src/scripts/lib/StatsApi.babel:11-21]()

### Database Access

Distributed Cuckoo uses Alembic for database migrations and SQLAlchemy for database access. The database schema is defined in migration files and includes tables for tasks, nodes, and their relationships.

```mermaid
graph LR
    App["Distributed App"] --> SQLAlchemy["SQLAlchemy ORM"]
    SQLAlchemy --> Database[(PostgreSQL)]
    Alembic["Alembic Migrations"] --> Database
```

Sources: [cuckoo/main.py:806-819](), [setup.py:233-235]()

## Technical Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 2.7 (same as Cuckoo) |
| Database | PostgreSQL |
| Web Server | nginx + uWSGI (recommended for production) |
| Network | All nodes must be accessible from the server |
| Dependencies | psycopg2 for PostgreSQL connectivity |

Sources: [setup.py:233-235](), [cuckoo/main.py:756-794]()

## Conclusion

Distributed Cuckoo provides a scalable solution for running large-scale malware analysis operations. By distributing tasks across multiple nodes, it enables higher throughput and better resource utilization than a single Cuckoo instance could achieve. The centralized management and monitoring capabilities make it easier to maintain and operate a large-scale deployment, while the API allows for integration with other security tools and workflows.

---

