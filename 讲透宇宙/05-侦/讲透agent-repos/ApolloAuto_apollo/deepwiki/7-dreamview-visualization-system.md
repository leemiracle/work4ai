<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 7 Dreamview Visualization System · fetched 2026-11-19 -->

# Dreamview Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/dreamview/backend/BUILD](modules/dreamview/backend/BUILD)
- [modules/dreamview/backend/common/dreamview_gflags.cc](modules/dreamview/backend/common/dreamview_gflags.cc)
- [modules/dreamview/backend/common/dreamview_gflags.h](modules/dreamview/backend/common/dreamview_gflags.h)
- [modules/dreamview/backend/dreamview.cc](modules/dreamview/backend/dreamview.cc)
- [modules/dreamview/backend/dreamview.h](modules/dreamview/backend/dreamview.h)
- [modules/dreamview/backend/hmi/hmi.cc](modules/dreamview/backend/hmi/hmi.cc)
- [modules/dreamview/backend/hmi/hmi.h](modules/dreamview/backend/hmi/hmi.h)
- [modules/dreamview/backend/hmi/hmi_worker.cc](modules/dreamview/backend/hmi/hmi_worker.cc)
- [modules/dreamview/backend/hmi/hmi_worker.h](modules/dreamview/backend/hmi/hmi_worker.h)
- [modules/dreamview/frontend/dist/app.bundle.js](modules/dreamview/frontend/dist/app.bundle.js)
- [modules/dreamview/frontend/dist/app.bundle.js.map](modules/dreamview/frontend/dist/app.bundle.js.map)
- [modules/dreamview/frontend/dist/parameters.bundle.js](modules/dreamview/frontend/dist/parameters.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js](modules/dreamview/frontend/dist/worker.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js.map](modules/dreamview/frontend/dist/worker.bundle.js.map)
- [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json](modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json)
- [modules/dreamview/proto/BUILD](modules/dreamview/proto/BUILD)

</details>



The Dreamview Visualization System is Apollo's web-based human-machine interface that provides real-time visualization of autonomous vehicle data and system control capabilities. It serves as the primary interface for developers and operators to monitor vehicle state, perception data, planning trajectories, and control the autonomous driving system.

This document covers the core visualization and HMI components. For information about the underlying communication framework, see [Core Runtime Framework (Cyber RT)](#3). For planning system details that Dreamview visualizes, see [Planning System](#5).

## System Architecture

The Dreamview system follows a client-server architecture with WebSocket-based real-time communication between a C++ backend and a React-based frontend.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Apollo System Modules"
        PERCEPTION["Perception Module"]
        PREDICTION["Prediction Module"] 
        PLANNING["Planning Module"]
        CONTROL["Control Module"]
        LOCALIZATION["Localization Module"]
        CHASSIS["Chassis Module"]
    end
    
    subgraph "Dreamview Backend"
        DREAMVIEW["Dreamview::Init()"]
        SIM_WORLD_UPDATER["SimulationWorldUpdater"]
        SIM_WORLD_SERVICE["SimulationWorldService"]
        HMI_WORKER["HMIWorker"]
        WEBSOCKET_HANDLER["WebSocketHandler"]
    end
    
    subgraph "Frontend"
        REACT_APP["React Application"]
        PROTO_BUNDLE["sim_world_proto_bundle.json"]
        WEBSOCKET_CLIENT["WebSocket Client"]
    end
    
    subgraph "User Interface"
        BROWSER["Web Browser"]
        USER["User"]
    end
    
    PERCEPTION --> SIM_WORLD_UPDATER
    PREDICTION --> SIM_WORLD_UPDATER
    PLANNING --> SIM_WORLD_UPDATER
    CONTROL --> SIM_WORLD_UPDATER
    LOCALIZATION --> SIM_WORLD_UPDATER
    CHASSIS --> HMI_WORKER
    
    SIM_WORLD_UPDATER --> SIM_WORLD_SERVICE
    SIM_WORLD_SERVICE --> WEBSOCKET_HANDLER
    HMI_WORKER --> WEBSOCKET_HANDLER
    
    WEBSOCKET_HANDLER --> WEBSOCKET_CLIENT
    WEBSOCKET_CLIENT --> REACT_APP
    REACT_APP --> PROTO_BUNDLE
    
    REACT_APP --> BROWSER
    BROWSER --> USER
    USER --> BROWSER
    BROWSER --> WEBSOCKET_CLIENT
```

Sources: [modules/dreamview/backend/dreamview.h:46-85](), [modules/dreamview/backend/dreamview.cc:40-157]()

### Core Backend Components

The backend is organized around several key components that handle data aggregation, processing, and communication:

```mermaid
graph TB
    subgraph "Dreamview Backend Architecture"
        DREAMVIEW_MAIN["Dreamview"]
        
        subgraph "Data Processing"
            SIM_WORLD_UPDATER["SimulationWorldUpdater"]
            SIM_WORLD_SERVICE["SimulationWorldService"]
            POINT_CLOUD_UPDATER["PointCloudUpdater"]
            PERCEPTION_CAMERA_UPDATER["PerceptionCameraUpdater"]
        end
        
        subgraph "Communication Layer"
            WEBSOCKET_HANDLER["WebSocketHandler"]
            MAP_WS["map_ws_"]
            POINT_CLOUD_WS["point_cloud_ws_"]
            CAMERA_WS["camera_ws_"]
            PLUGIN_WS["plugin_ws_"]
        end
        
        subgraph "Human Machine Interface"
            HMI["HMI"]
            HMI_WORKER["HMIWorker"]
        end
        
        subgraph "Services"
            MAP_SERVICE["MapService"]
            IMAGE_HANDLER["ImageHandler"]
            PLUGIN_MANAGER["PluginManager"]
        end
    end
    
    DREAMVIEW_MAIN --> SIM_WORLD_UPDATER
    DREAMVIEW_MAIN --> HMI
    DREAMVIEW_MAIN --> MAP_SERVICE
    
    SIM_WORLD_UPDATER --> SIM_WORLD_SERVICE
    SIM_WORLD_UPDATER --> WEBSOCKET_HANDLER
    
    HMI --> HMI_WORKER
    HMI_WORKER --> WEBSOCKET_HANDLER
    
    WEBSOCKET_HANDLER --> MAP_WS
    WEBSOCKET_HANDLER --> POINT_CLOUD_WS
    WEBSOCKET_HANDLER --> CAMERA_WS
    WEBSOCKET_HANDLER --> PLUGIN_WS
```

Sources: [modules/dreamview/backend/dreamview.h:64-81](), [modules/dreamview/backend/BUILD:24-44]()

## Frontend Architecture

The frontend is a React-based web application that communicates with the backend via WebSocket connections and renders real-time autonomous driving data.

### Frontend Component Structure

```mermaid
graph TB
    subgraph "Frontend Application Bundle"
        APP_BUNDLE["app.bundle.js"]
        WORKER_BUNDLE["worker.bundle.js"]
        PROTO_BUNDLE["sim_world_proto_bundle.json"]
    end
    
    subgraph "WebSocket Connections"
        SIMWORLD_WS["SimWorld WebSocket"]
        MAP_WS["Map WebSocket"]
        POINTCLOUD_WS["PointCloud WebSocket"]
        CAMERA_WS["Camera WebSocket"]
        PLUGIN_WS["Plugin WebSocket"]
    end
    
    subgraph "Data Processing"
        PROTO_PARSER["Protocol Buffer Parser"]
        DATA_TRANSFORMER["Data Transformer"]
        REAL_TIME_UPDATER["Real-time Data Updater"]
    end
    
    subgraph "Visualization Components"
        MAP_RENDERER["Map Renderer"]
        OBJECT_RENDERER["Object Renderer"]
        TRAJECTORY_RENDERER["Trajectory Renderer"]
        POINTCLOUD_RENDERER["Point Cloud Renderer"]
        HMI_CONTROLS["HMI Controls"]
    end
    
    APP_BUNDLE --> SIMWORLD_WS
    APP_BUNDLE --> MAP_WS
    APP_BUNDLE --> POINTCLOUD_WS
    APP_BUNDLE --> CAMERA_WS
    APP_BUNDLE --> PLUGIN_WS
    
    PROTO_BUNDLE --> PROTO_PARSER
    SIMWORLD_WS --> PROTO_PARSER
    PROTO_PARSER --> DATA_TRANSFORMER
    DATA_TRANSFORMER --> REAL_TIME_UPDATER
    
    REAL_TIME_UPDATER --> MAP_RENDERER
    REAL_TIME_UPDATER --> OBJECT_RENDERER
    REAL_TIME_UPDATER --> TRAJECTORY_RENDERER
    REAL_TIME_UPDATER --> POINTCLOUD_RENDERER
    REAL_TIME_UPDATER --> HMI_CONTROLS
```

Sources: [modules/dreamview/frontend/dist/app.bundle.js:1-10](), [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json:1-50]()

## HMI System

The Human Machine Interface (HMI) system provides comprehensive control capabilities for the autonomous driving system, handling mode changes, module control, and system configuration.

### HMI Architecture

```mermaid
graph TB
    subgraph "HMI Frontend"
        WEB_UI["Web UI Controls"]
        ACTION_HANDLER["HMI Action Handler"]
        STATUS_DISPLAY["Status Display"]
    end
    
    subgraph "HMI Backend"
        HMI_CLASS["HMI"]
        HMI_WORKER["HMIWorker"]
        STATUS_UPDATE_HANDLER["StatusUpdateHandler"]
    end
    
    subgraph "HMI Worker Functions"
        TRIGGER_ACTION["Trigger(HMIAction)"]
        CHANGE_MODE["ChangeMode()"]
        START_MODULE["StartModule()"]
        STOP_MODULE["StopModule()"]
        CHANGE_MAP["ChangeMap()"]
        CHANGE_VEHICLE["ChangeVehicle()"]
    end
    
    subgraph "System Integration"
        CYBER_NODES["Cyber RT Nodes"]
        MODULE_MANAGERS["Module Managers"]
        SYSTEM_STATUS["SystemStatus Reader"]
    end
    
    WEB_UI --> ACTION_HANDLER
    ACTION_HANDLER --> HMI_CLASS
    HMI_CLASS --> HMI_WORKER
    
    HMI_WORKER --> TRIGGER_ACTION
    TRIGGER_ACTION --> CHANGE_MODE
    TRIGGER_ACTION --> START_MODULE
    TRIGGER_ACTION --> STOP_MODULE
    TRIGGER_ACTION --> CHANGE_MAP
    TRIGGER_ACTION --> CHANGE_VEHICLE
    
    HMI_WORKER --> STATUS_UPDATE_HANDLER
    STATUS_UPDATE_HANDLER --> STATUS_DISPLAY
    
    HMI_WORKER --> SYSTEM_STATUS
    SYSTEM_STATUS --> CYBER_NODES
    START_MODULE --> MODULE_MANAGERS
    STOP_MODULE --> MODULE_MANAGERS
```

Sources: [modules/dreamview/backend/hmi/hmi_worker.h:56-185](), [modules/dreamview/backend/hmi/hmi_worker.cc:94-118]()

### HMI Action Processing

The HMI system supports various actions for system control. The key action types and their processing are:

| HMI Action | Purpose | Handler Method |
|------------|---------|----------------|
| `CHANGE_MODE` | Switch between different driving modes | `HMIWorker::ChangeMode()` |
| `START_MODULE` | Start a specific Apollo module | `HMIWorker::StartModule()` |
| `STOP_MODULE` | Stop a specific Apollo module | `HMIWorker::StopModule()` |
| `CHANGE_MAP` | Load a different HD map | `HMIWorker::ChangeMap()` |
| `CHANGE_VEHICLE` | Switch vehicle configuration | `HMIWorker::ChangeVehicle()` |
| `SETUP_MODE` | Initialize current mode | `HMIWorker::SetupMode()` |
| `RESET_MODE` | Reset current mode | `HMIWorker::ResetMode()` |

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:276-356]()

## Simulation World Service

The Simulation World Service is the core component that aggregates data from various Apollo modules and provides a unified view of the autonomous vehicle's world model.

### Data Aggregation Flow

```mermaid
graph LR
    subgraph "Input Data Sources"
        CHASSIS_DATA["Chassis Data"]
        LOCALIZATION_DATA["Localization Data"]
        PERCEPTION_DATA["Perception Data"]
        PREDICTION_DATA["Prediction Data"]
        PLANNING_DATA["Planning Data"]
        CONTROL_DATA["Control Data"]
        ROUTING_DATA["Routing Data"]
    end
    
    subgraph "Simulation World Service"
        SIM_WORLD_SERVICE["SimulationWorldService"]
        DATA_AGGREGATOR["Data Aggregator"]
        OBJECT_PROCESSOR["Object Processor"]
        TRAJECTORY_PROCESSOR["Trajectory Processor"]
    end
    
    subgraph "Output Data"
        SIM_WORLD_PROTO["SimWorld Proto"]
        WEBSOCKET_DATA["WebSocket Data"]
        JSON_OUTPUT["JSON Output"]
    end
    
    CHASSIS_DATA --> SIM_WORLD_SERVICE
    LOCALIZATION_DATA --> SIM_WORLD_SERVICE
    PERCEPTION_DATA --> SIM_WORLD_SERVICE
    PREDICTION_DATA --> SIM_WORLD_SERVICE
    PLANNING_DATA --> SIM_WORLD_SERVICE
    CONTROL_DATA --> SIM_WORLD_SERVICE
    ROUTING_DATA --> SIM_WORLD_SERVICE
    
    SIM_WORLD_SERVICE --> DATA_AGGREGATOR
    DATA_AGGREGATOR --> OBJECT_PROCESSOR
    DATA_AGGREGATOR --> TRAJECTORY_PROCESSOR
    
    OBJECT_PROCESSOR --> SIM_WORLD_PROTO
    TRAJECTORY_PROCESSOR --> SIM_WORLD_PROTO
    SIM_WORLD_PROTO --> WEBSOCKET_DATA
    WEBSOCKET_DATA --> JSON_OUTPUT
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.h:1-50](), [modules/dreamview/backend/simulation_world/simulation_world_updater.h:1-50]()

### Protocol Buffer Data Schema

The frontend uses a comprehensive Protocol Buffer schema to handle real-time data from the backend:

```mermaid
graph TB
    subgraph "Core Data Types"
        POLYGON_POINT["PolygonPoint"]
        OBJECT["Object"]
        PREDICTION["Prediction"]
        DECISION["Decision"]
    end
    
    subgraph "Object Properties"
        ID["id: string"]
        POSITION["positionX, positionY"]
        HEADING["heading: double"]
        SPEED["speed: double"]
        DIMENSIONS["length, width, height"]
        TYPE["type: Type"]
        SUBTYPE["subType: SubType"]
    end
    
    subgraph "Prediction Data"
        PROBABILITY["probability: double"]
        TRAJECTORY["predictedTrajectory[]"]
    end
    
    subgraph "Decision Data"
        DECISION_TYPE["type: IGNORE|STOP|NUDGE|YIELD|OVERTAKE|FOLLOW|SIDEPASS"]
        STOP_REASON["stopReason: StopReasonCode"]
        POLYGON_POINTS["polygonPoint[]"]
    end
    
    OBJECT --> ID
    OBJECT --> POSITION
    OBJECT --> HEADING
    OBJECT --> SPEED
    OBJECT --> DIMENSIONS
    OBJECT --> TYPE
    OBJECT --> SUBTYPE
    
    PREDICTION --> PROBABILITY
    PREDICTION --> TRAJECTORY
    TRAJECTORY --> POLYGON_POINT
    
    DECISION --> DECISION_TYPE
    DECISION --> STOP_REASON
    DECISION --> POLYGON_POINTS
    POLYGON_POINTS --> POLYGON_POINT
```

Sources: [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json:137-346]()

## WebSocket Communication

Dreamview uses multiple WebSocket connections for real-time data streaming between backend and frontend components.

### WebSocket Handler Architecture

```mermaid
graph TB
    subgraph "WebSocket Handlers"
        MAIN_WS["WebSocketHandler('SimWorld')"]
        MAP_WS["WebSocketHandler('Map')"]
        POINT_CLOUD_WS["WebSocketHandler('PointCloud')"]
        CAMERA_WS["WebSocketHandler('Camera')"]
        PLUGIN_WS["WebSocketHandler('Plugin')"]
    end
    
    subgraph "Backend Services"
        SIM_WORLD_UPDATER["SimulationWorldUpdater"]
        MAP_SERVICE["MapService"]
        POINT_CLOUD_UPDATER["PointCloudUpdater"]
        PERCEPTION_CAMERA_UPDATER["PerceptionCameraUpdater"]
        PLUGIN_MANAGER["PluginManager"]
        HMI["HMI"]
    end
    
    subgraph "CivetServer"
        SERVER["CivetServer"]
        WEBSOCKET_ENDPOINTS["/websocket<br/>/map<br/>/pointcloud<br/>/camera<br/>/plugin"]
    end
    
    SIM_WORLD_UPDATER --> MAIN_WS
    MAP_SERVICE --> MAP_WS
    POINT_CLOUD_UPDATER --> POINT_CLOUD_WS
    PERCEPTION_CAMERA_UPDATER --> CAMERA_WS
    PLUGIN_MANAGER --> PLUGIN_WS
    HMI --> MAIN_WS
    
    MAIN_WS --> SERVER
    MAP_WS --> SERVER
    POINT_CLOUD_WS --> SERVER
    CAMERA_WS --> SERVER
    PLUGIN_WS --> SERVER
    
    SERVER --> WEBSOCKET_ENDPOINTS
```

Sources: [modules/dreamview/backend/dreamview.cc:87-114](), [modules/dreamview/backend/common/dreamview_gflags.h:27-37]()

### Message Flow and Data Types

The WebSocket communication handles various types of real-time data:

| WebSocket Channel | Data Type | Update Frequency | Purpose |
|------------------|-----------|------------------|---------|
| `/websocket` | SimWorld JSON | High (10-30 Hz) | Main simulation data, objects, trajectories |
| `/map` | Map data | On-demand | HD map tiles and routing information |
| `/pointcloud` | Point cloud data | Medium (5-10 Hz) | LiDAR point cloud visualization |
| `/camera` | Camera images | Medium (5-15 Hz) | Camera feed and perception results |
| `/plugin` | Plugin data | Variable | Extension data from plugins |

Sources: [modules/dreamview/backend/common/dreamview_gflags.cc:49-51](), [modules/dreamview/backend/dreamview.cc:110-114]()

## Configuration and Deployment

### Static File Serving

Dreamview serves static frontend assets through CivetServer configuration:

```mermaid
graph LR
    subgraph "Static Assets"
        FRONTEND_DIST["modules/dreamview/frontend/dist/"]
        APP_BUNDLE["app.bundle.js"]
        WORKER_BUNDLE["worker.bundle.js"]
        PARAMETERS_BUNDLE["parameters.bundle.js"]
        HTML_FILES["HTML files"]
        CSS_FILES["CSS files"]
    end
    
    subgraph "CivetServer Configuration"
        DOCUMENT_ROOT["document_root: FLAGS_static_file_dir"]
        LISTENING_PORTS["listening_ports: FLAGS_server_ports"]
        SSL_CERT["ssl_certificate: FLAGS_ssl_certificate"]
        TIMEOUT_CONFIG["websocket_timeout_ms<br/>request_timeout_ms"]
    end
    
    subgraph "Server Options"
        KEEP_ALIVE["enable_keep_alive: yes"]
        TCP_NODELAY["tcp_nodelay: 1"]
        KEEP_ALIVE_TIMEOUT["keep_alive_timeout_ms: 500"]
    end
    
    FRONTEND_DIST --> DOCUMENT_ROOT
    APP_BUNDLE --> FRONTEND_DIST
    WORKER_BUNDLE --> FRONTEND_DIST
    PARAMETERS_BUNDLE --> FRONTEND_DIST
    HTML_FILES --> FRONTEND_DIST
    CSS_FILES --> FRONTEND_DIST
    
    DOCUMENT_ROOT --> LISTENING_PORTS
    LISTENING_PORTS --> SSL_CERT
    SSL_CERT --> TIMEOUT_CONFIG
    TIMEOUT_CONFIG --> KEEP_ALIVE
    KEEP_ALIVE --> TCP_NODELAY
    TCP_NODELAY --> KEEP_ALIVE_TIMEOUT
```

Sources: [modules/dreamview/backend/dreamview.cc:72-87](), [modules/dreamview/backend/common/dreamview_gflags.cc:28-30]()

### Key Configuration Flags

The system behavior is controlled by various configuration flags:

| Flag | Default Value | Purpose |
|------|---------------|---------|
| `FLAGS_static_file_dir` | `"modules/dreamview/frontend/dist"` | Frontend asset directory |
| `FLAGS_server_ports` | `"8899"` | HTTP/WebSocket server ports |
| `FLAGS_websocket_timeout_ms` | `"36000000"` | WebSocket connection timeout |
| `FLAGS_sim_map_radius` | Various | Simulation map loading radius |
| `FLAGS_dreamview_worker_num` | Various | Number of worker threads |

Sources: [modules/dreamview/backend/common/dreamview_gflags.cc:28-98](), [modules/dreamview/backend/common/dreamview_gflags.h:27-58]()

---

