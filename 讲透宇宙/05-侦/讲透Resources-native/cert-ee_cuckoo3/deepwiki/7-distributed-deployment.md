<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 7 Distributed Deployment · fetched 2026-11-16 -->

# Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/cuckoo/config.py](core/cuckoo/config.py)
- [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2](core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2)
- [core/cuckoo/main.py](core/cuckoo/main.py)
- [core/cuckoo/nodeclient.py](core/cuckoo/nodeclient.py)
- [core/cuckoo/retriever.py](core/cuckoo/retriever.py)
- [core/cuckoo/runprocessing.py](core/cuckoo/runprocessing.py)
- [core/cuckoo/scheduler.py](core/cuckoo/scheduler.py)
- [core/cuckoo/startup.py](core/cuckoo/startup.py)
- [node/cuckoo/node/control.py](node/cuckoo/node/control.py)
- [node/cuckoo/node/machinery.py](node/cuckoo/node/machinery.py)
- [node/cuckoo/node/main.py](node/cuckoo/node/main.py)
- [node/cuckoo/node/node.py](node/cuckoo/node/node.py)
- [node/cuckoo/node/resultserver.py](node/cuckoo/node/resultserver.py)
- [node/cuckoo/node/startup.py](node/cuckoo/node/startup.py)
- [node/cuckoo/node/taskflow.py](node/cuckoo/node/taskflow.py)
- [node/cuckoo/node/taskrunner.py](node/cuckoo/node/taskrunner.py)
- [node/cuckoo/node/webapi.py](node/cuckoo/node/webapi.py)

</details>



This document covers Cuckoo3's distributed deployment architecture, which allows analysis workloads to be distributed across multiple nodes. For information about single-node deployment and basic installation, see [Installation and Setup](#3). For details on configuring individual components, see [Configuration](#5).

## Overview

Cuckoo3 supports distributed deployment where a central controller coordinates analysis tasks across multiple remote analysis nodes. This architecture enables horizontal scaling, separation of concerns, and improved resource utilization across different machines or environments.

The distributed architecture consists of:
- **Controller Node**: Central coordination, web interface, task scheduling, and result aggregation
- **Analysis Nodes**: Remote workers that execute malware analysis tasks
- **Result Retrieval System**: Automated downloading and integration of analysis results
- **Node Communication Layer**: HTTP API and event streaming for real-time coordination

**Distributed Architecture Overview**

```mermaid
graph TB
    subgraph "Controller Node"
        WebUI[WebUI<br/>"Web Interface"]
        StateController[StateController<br/>"Analysis State Management"]
        Scheduler[Scheduler<br/>"Task Assignment"]
        ResultRetriever[ResultRetriever<br/>"Result Download"]
    end
    
    subgraph "Analysis Node 1"
        Node1API[Node1API<br/>"WebAPI Server"]
        Node1Core[Node1Core<br/>"Task Execution"]
        Node1Machinery[Node1Machinery<br/>"VM Management"]
    end
    
    subgraph "Analysis Node 2"
        Node2API[Node2API<br/>"WebAPI Server"]
        Node2Core[Node2Core<br/>"Task Execution"]
        Node2Machinery[Node2Machinery<br/>"VM Management"]
    end
    
    WebUI --> StateController
    StateController --> Scheduler
    Scheduler --> Node1API
    Scheduler --> Node2API
    Node1API --> Node1Core
    Node2API --> Node2Core
    Node1Core --> Node1Machinery
    Node2Core --> Node2Machinery
    
    ResultRetriever --> Node1API
    ResultRetriever --> Node2API
    
    Node1API -.->|"Events"| StateController
    Node2API -.->|"Events"| StateController
```

Sources: [core/cuckoo/startup.py:297-352](), [core/cuckoo/main.py:19-101](), [node/cuckoo/node/startup.py:200-259]()

## Controller Node Architecture

The controller node runs the main Cuckoo instance with the `--distributed` flag and coordinates all analysis activities without performing analysis itself.

**Controller Node Components**

```mermaid
graph TB
    subgraph "startup.start_cuckoo_controller"
        LoadConfig[LoadConfig<br/>"load_configurations()"]
        MakeAPIClients[MakeAPIClients<br/>"make_node_api_clients()"]
        StartRetriever[StartRetriever<br/>"start_resultretriever()"]
        MakeRemoteClients[MakeRemoteClients<br/>"make_remote_node_clients()"]
        StartStateController[StartStateController<br/>"start_statecontroller()"]
        StartScheduler[StartScheduler<br/>"scheduler.start()"]
    end
    
    subgraph "Core Components"
        NodeAPIClient[NodeAPIClient<br/>"HTTP client per node"]
        RemoteNodeClient[RemoteNodeClient<br/>"Node state management"]
        NodesTracker[NodesTracker<br/>"Available nodes tracking"]
        TaskQueue[TaskQueue<br/>"Pending analysis queue"]
    end
    
    LoadConfig --> MakeAPIClients
    MakeAPIClients --> NodeAPIClient
    StartRetriever --> ResultRetriever
    MakeRemoteClients --> RemoteNodeClient
    RemoteNodeClient --> NodesTracker
    StartStateController --> StateController
    StartScheduler --> Scheduler
    
    NodesTracker --> TaskQueue
    Scheduler --> NodesTracker
```

Sources: [core/cuckoo/startup.py:297-352](), [core/cuckoo/nodeclient.py:251-297](), [core/cuckoo/scheduler.py:22-84]()

### Key Controller Components

#### RemoteNodeClient
The `RemoteNodeClient` class manages communication with individual analysis nodes, handling task assignment, status monitoring, and error recovery.

Key responsibilities:
- Maintains HTTP connections to node APIs
- Tracks machine availability and capabilities
- Handles node disconnection and reconnection
- Manages task state synchronization

#### NodesTracker  
The `NodesTracker` coordinates multiple nodes and provides machine allocation services to the scheduler.

Key methods:
- `find_available()`: Locates nodes with suitable machines for tasks
- `machines_available()`: Checks overall machine availability
- `ready_cb()`/`notready_cb()`: Handles node state changes

#### Result Retriever
The `ResultRetriever` automatically downloads completed analysis results from remote nodes in a separate process.

**Result Retrieval Flow**

```mermaid
sequenceDiagram
    participant SC as StateController
    participant RR as ResultRetriever
    participant NC as NodeClient
    participant NA as NodeAPI
    
    SC->>RR: Task completed notification
    RR->>NC: Request result download
    NC->>NA: GET /task/{task_id}
    NA->>NC: Zipped result file
    NC->>RR: Downloaded zip
    RR->>RR: unpack_noderesult()
    RR->>SC: Results available
```

Sources: [core/cuckoo/retriever.py:151-289](), [core/cuckoo/startup.py:193-227]()

## Analysis Node Architecture

Analysis nodes are independent Cuckoo instances that execute malware analysis tasks and expose results via HTTP API.

**Analysis Node Components**

```mermaid
graph TB
    subgraph "startup.start_remote"
        InitNode[InitNode<br/>"Node initialization"]
        StartResultServer[StartResultServer<br/>"start_resultserver()"]
        StartMachinery[StartMachinery<br/>"start_machinerymanager()"]
        StartTaskRunner[StartTaskRunner<br/>"start_taskrunner()"]
        StartAPI[StartAPI<br/>"make_api_runner()"]
        StartStateControl[StartStateControl<br/>"start_nodestatecontrol()"]
    end
    
    subgraph "Core Node Services"
        WebAPI[WebAPI<br/>"HTTP API Server"]
        Node[Node<br/>"Task Coordination"]
        TaskRunner[TaskRunner<br/>"Analysis Execution"]
        MachineryManager[MachineryManager<br/>"VM Lifecycle"]
        ResultServer[ResultServer<br/>"File Upload Handler"]
    end
    
    InitNode --> StartResultServer
    StartResultServer --> ResultServer
    StartMachinery --> MachineryManager
    StartTaskRunner --> TaskRunner
    StartAPI --> WebAPI
    StartStateControl --> NodeTaskController
    
    WebAPI --> Node
    Node --> TaskRunner
    TaskRunner --> MachineryManager
    TaskRunner --> ResultServer
```

Sources: [node/cuckoo/node/startup.py:217-259](), [node/cuckoo/node/node.py:261-394]()

### Node Web API

Each analysis node exposes a REST API for task management and result retrieval:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/ping` | GET | Health check |
| `/machines` | GET | Available machines list |
| `/routes` | GET | Network routing capabilities |
| `/uploadwork` | POST | Upload analysis work package |
| `/task/{task_id}/start` | POST | Start specific task |
| `/task/{task_id}` | GET | Download task results |
| `/reset` | POST | Cancel all work and reset |
| `/events` | GET | Server-sent events stream |

Sources: [node/cuckoo/node/webapi.py:364-383]()

### Task Execution Flow

**Node Task Processing**

```mermaid
sequenceDiagram
    participant RC as RemoteNodeClient
    participant API as NodeAPI
    participant Node as Node
    participant TR as TaskRunner
    participant MM as MachineryManager
    
    RC->>API: POST /uploadwork (task package)
    API->>API: unzip_noderesult()
    RC->>API: POST /task/{task_id}/start
    API->>Node: add_work()
    Node->>MM: acquire_available()
    MM->>Node: Machine acquired
    Node->>TR: start_task()
    TR->>TR: StandardTask execution
    TR->>Node: Task completed
    Node->>API: Task state update
    API->>RC: SSE event stream
```

Sources: [node/cuckoo/node/webapi.py:254-282](), [node/cuckoo/node/node.py:272-298](), [node/cuckoo/node/taskrunner.py:289-341]()

## Configuration

### Controller Configuration

The controller node requires a `distributed.yaml` configuration file specifying remote nodes:

```yaml
remote_nodes:
  node1:
    api_url: "http://192.168.1.10:8090"
    api_key: "secretkey123"
  node2:
    api_url: "http://192.168.1.11:8090" 
    api_key: "secretkey456"

node_settings:
  api_key: "randomly-generated-key"
```

Sources: [core/cuckoo/config.py:66-77]()

### Node Configuration

Each analysis node needs the distributed configuration with its API key:

```yaml
node_settings:
  api_key: "randomly-generated-key"
```

The node also requires standard Cuckoo configuration files for machinery, processing, etc.

Sources: [node/cuckoo/node/webapi.py:53-56]()

## Startup and Operation

### Starting the Controller

```bash
cuckoo --distributed
```

This invokes `start_cuckoo_controller()` which:
1. Loads distributed configuration
2. Creates HTTP clients for each remote node
3. Starts the result retriever process
4. Initializes remote node clients with event streaming
5. Starts the scheduler and state controller

Sources: [core/cuckoo/main.py:80-83](), [core/cuckoo/startup.py:297-352]()

### Starting Analysis Nodes

```bash
cuckoo-node --host 0.0.0.0 --port 8090
```

This starts a node in remote mode which:
1. Initializes machinery and task execution components
2. Starts the HTTP API server
3. Begins accepting work from the controller

Sources: [node/cuckoo/node/main.py:77-82](), [node/cuckoo/node/startup.py:217-259]()

### Node Communication Protocol

**Event Streaming and State Synchronization**

```mermaid
graph LR
    subgraph "Controller"
        RC[RemoteNodeClient]
        NSC[NodeEventReader]
    end
    
    subgraph "Node"
        SSE[StateSSE]
        API[WebAPI]
    end
    
    RC -->|"HTTP Long Poll"| API
    API -->|"Server-Sent Events"| NSC
    SSE -->|"JSON Events"| NSC
    NSC -->|"State Updates"| RC
```

Event types transmitted:
- `TASK_STATE`: Task status changes (running, completed, failed)
- `MACHINE_DISABLED`: Machine availability changes

Sources: [node/cuckoo/node/webapi.py:61-127](), [core/cuckoo/nodeclient.py:329-348]()

## Error Handling and Recovery

The distributed system includes several recovery mechanisms:

### Node Disconnection Recovery
When a node becomes unavailable, the `RemoteNodeClient` automatically:
1. Requeues assigned tasks to other nodes
2. Attempts to reconnect periodically
3. Requests node reset upon reconnection
4. Deletes stale analysis work

### Node Reset Process
The reset process (`_nodereset_and_reopen()`) ensures clean recovery:
1. Requeue all assigned tasks
2. Request remote node to cancel all work
3. Delete analysis directories for cancelled tasks
4. Re-establish event stream connection
5. Mark node as ready for new work

Sources: [core/cuckoo/nodeclient.py:350-411]()

### Task Failure Handling
Failed tasks are handled through:
- Error tracking and reporting via `ErrorTracker`
- Automatic machine cleanup and release
- State propagation to the controller
- Optional task rescheduling

Sources: [node/cuckoo/node/node.py:238-254]()

This distributed architecture enables Cuckoo3 to scale horizontally while maintaining centralized coordination and result aggregation, providing robust malware analysis capabilities across multiple machines or environments.

---

