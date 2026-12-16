<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Command/LogShell.php](app/Console/Command/LogShell.php)
- [app/Controller/AccessLogsController.php](app/Controller/AccessLogsController.php)
- [app/Controller/AuditLogsController.php](app/Controller/AuditLogsController.php)
- [app/Controller/LogsController.php](app/Controller/LogsController.php)
- [app/Controller/TemplatesController.php](app/Controller/TemplatesController.php)
- [app/Lib/Tools/ComplexTypeTool.php](app/Lib/Tools/ComplexTypeTool.php)
- [app/Lib/Tools/JsonTool.php](app/Lib/Tools/JsonTool.php)
- [app/Model/AccessLog.php](app/Model/AccessLog.php)
- [app/Model/AuditLog.php](app/Model/AuditLog.php)
- [app/Model/Behavior/AuditLogBehavior.php](app/Model/Behavior/AuditLogBehavior.php)
- [app/Model/Log.php](app/Model/Log.php)
- [app/Model/SystemSetting.php](app/Model/SystemSetting.php)
- [app/Model/Template.php](app/Model/Template.php)
- [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php](app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php)
- [app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php](app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php)
- [app/Test/ComplexTypeToolTest.php](app/Test/ComplexTypeToolTest.php)
- [app/Test/FinancialToolTest.php](app/Test/FinancialToolTest.php)
- [app/View/AccessLogs/admin_index.ctp](app/View/AccessLogs/admin_index.ctp)
- [app/View/AccessLogs/admin_request.ctp](app/View/AccessLogs/admin_request.ctp)
- [app/View/AuditLogs/admin_index.ctp](app/View/AuditLogs/admin_index.ctp)
- [app/View/AuditLogs/event_index.ctp](app/View/AuditLogs/event_index.ctp)
- [app/View/AuditLogs/full_change.ctp](app/View/AuditLogs/full_change.ctp)
- [app/View/Elements/AuditLog/change.ctp](app/View/Elements/AuditLog/change.ctp)
- [app/View/Events/ajax/enrichmentChoice.ctp](app/View/Events/ajax/enrichmentChoice.ctp)
- [app/View/Events/ajax/exportChoice.ctp](app/View/Events/ajax/exportChoice.ctp)
- [app/View/Events/free_text_import.ctp](app/View/Events/free_text_import.ctp)
- [app/View/Events/resolved_attributes.ctp](app/View/Events/resolved_attributes.ctp)
- [app/View/Helper/AclHelper.php](app/View/Helper/AclHelper.php)
- [app/View/Templates/populate_event_from_template.ctp](app/View/Templates/populate_event_from_template.ctp)
- [app/View/Templates/populate_event_from_template_attributes.ctp](app/View/Templates/populate_event_from_template_attributes.ctp)
- [app/View/Users/view_login_history.ctp](app/View/Users/view_login_history.ctp)

</details>



This document covers advanced MISP capabilities including audit logging, IOC detection and parsing, custom templates and galaxies, workflow development, and external system integration.

For information about the MISP REST API, see [REST API](#4.4). For basic user management and access control, see [User Management and Access Control](#3).

## Overview

MISP provides several advanced features for monitoring, automation, and extensibility:

| Feature Category | Capabilities | Primary Components |
|-----------------|--------------|-------------------|
| Audit & Monitoring | Activity tracking, access logging, change history | `Log`, `AuditLog`, `AccessLog` |
| IOC Parsing | Automatic indicator extraction from text and CSV | `ComplexTypeTool` |
| Custom Data Structures | Define object templates and galaxy clusters | Object Templates, Galaxies |
| Workflow Automation | Build custom processing pipelines | Workflow System, Custom Modules |
| External Integration | Connect to SIEMs, notification systems, APIs | ZMQ, Webhooks, MISP Modules |
| Indicator Scoring | Aging and scoring of indicators over time | `DecayingModel`, `Sighting` |

## Audit Logging and Monitoring

MISP provides three complementary logging systems for tracking activities, changes, and access patterns. For details, see [Audit Logging and Monitoring](#7.1).

### Logging System Architecture

```mermaid
flowchart TB
    subgraph "UserSpace [Natural Language]"
        WebUI["Web Interface"]
        RestAPI["REST API"]
        CLI["CLI Commands"]
    end
    
    subgraph "CodeSpace [Code Entities]"
        LogModel["class Log (Legacy)"]
        AuditLogModel["class AuditLog (New)"]
        AccessLogModel["class AccessLog (Paranoid)"]
        AuditBehavior["AuditLogBehavior"]
    end
    
    subgraph "StorageSpace"
        DB[(MySQL/MariaDB)]
        Syslog["SyslogEngine"]
        ZMQ["PubSubTool (ZMQ)"]
        ECS["EcsLog (JSONL)"]
    end
    
    WebUI --> AuditLogModel
    RestAPI --> AccessLogModel
    CLI --> LogModel
    
    AuditBehavior -- "tracks" --> AuditLogModel
    
    LogModel --> DB
    AuditLogModel --> ZMQ
    AccessLogModel --> DB
    LogModel --> ECS
```

**Diagram: MISP Logging Architecture (Natural Language to Code Entity Space)**

Sources: [app/Model/Log.php:4-160](), [app/Model/AuditLog.php:9-79](), [app/Model/AccessLog.php:1-50](), [app/Model/Behavior/AuditLogBehavior.php:4-56](), [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:8-33]()

### Logging Components
- **AuditLog**: The modern audit trail system. It uses `AuditLogBehavior` to automatically track model changes [app/Model/Behavior/AuditLogBehavior.php:131-155](). It supports Brotli compression for change data [app/Model/AuditLog.php:153-162]().
- **Log**: The legacy application logging system used for system-level actions like database updates and authentication failures [app/Model/Log.php:18-28]().
- **AccessLog**: Enabled via `MISP.log_paranoid`, it captures full HTTP request details, including memory usage and SQL query counts [app/Model/AccessLog.php:112-147]().
- **EcsLog**: An engine for sending logs in Elastic Common Schema (ECS) format to UNIX sockets [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:40-61]().

Sources: [app/Model/AuditLog.php](), [app/Model/Log.php](), [app/Model/AccessLog.php](), [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php]()

## IOC Detection and Parsing

MISP provides automatic indicator of compromise (IOC) detection and parsing through the `ComplexTypeTool`. For details, see [IOC Detection and Parsing](#7.2).

### Parsing Flow

```mermaid
flowchart TD
    subgraph "InputSpace"
        Text["Unstructured Text"]
        CSV["CSV File"]
    end

    subgraph "LogicSpace [ComplexTypeTool]"
        Router["checkComplexRouter()"]
        Refang["refangValue()"]
        Resolve["__resolveType()"]
    end

    subgraph "EntitySpace [Attributes]"
        IP["ip-dst"]
        Hash["md5/sha256"]
        Domain["domain"]
    end

    Text --> Router
    CSV --> Router
    Router --> Refang
    Refang --> Resolve
    Resolve --> IP
    Resolve --> Hash
    Resolve --> Domain
```

**Diagram: IOC Parsing Logic (Natural Language to Code Entity Space)**

Sources: [app/Lib/Tools/ComplexTypeTool.php:77-92](), [app/Lib/Tools/ComplexTypeTool.php:51-59](), [app/Lib/Tools/ComplexTypeTool.php:325-373]()

### Key Features
- **Refanging**: Automatically converts obfuscated indicators (e.g., `hxxp[:]//evil[.]com`) back to valid formats [app/Lib/Tools/ComplexTypeTool.php:6-32]().
- **Type Resolution**: Uses regex and logic to distinguish between IPs, domains, hashes, and filenames [app/Lib/Tools/ComplexTypeTool.php:325-373]().
- **Freetext Import**: Integrated into the UI via `resolved_attributes.ctp` to allow analysts to review and confirm detected IOCs [app/View/Events/resolved_attributes.ctp:34-46]().

Sources: [app/Lib/Tools/ComplexTypeTool.php](), [app/View/Events/resolved_attributes.ctp]()

## Creating Custom Templates and Galaxies

MISP's data model is extensible through JSON-based definitions. For details, see [Creating Custom Templates and Galaxies](#7.3).

- **Object Templates**: Define structured groupings of attributes (e.g., a `file` object containing a filename and multiple hashes) [app/Model/Template.php:1-50]().
- **Galaxies**: Large taxonomies for threat actors, tools, and techniques. They consist of `Galaxy` definitions and `GalaxyCluster` elements [app/Model/Log.php:132-134]().
- **Event Templates**: Allow users to populate events quickly using pre-defined forms [app/Controller/TemplatesController.php:159-175]().

Sources: [app/Controller/TemplatesController.php](), [app/Model/Template.php]()

## Developing Custom Workflows and Modules

The workflow system allows for automated processing of intelligence. For details, see [Developing Custom Workflows and Modules](#7.4).

- **WorkflowBaseModule**: The interface for creating custom logic, trigger, and action blocks [app/Model/WorkflowModules/WorkflowBaseModule.php:1-50]().
- **Execution**: Workflows are executed by traversing a graph of nodes, passing data via `WorkflowRoamingData`.
- **Integration**: External Python modules can be wrapped and called within a workflow using the `Module_misp_module` bridge.

Sources: [app/Model/Log.php:135](), [app/Controller/LogsController.php:7-14]()

## Integration with External Tools

MISP integrates with SIEMs, SOARs, and other security tools. For details, see [Integration with External Tools](#7.5).

- **PubSub**: Real-time notification via ZeroMQ or Kafka using `PubSubTool`.
- **Cerebrate**: Integration for orchestration and fleet management of MISP instances [app/Controller/AuditLogsController.php:24]().
- **Enrichment**: External services can be queried to enrich MISP attributes with additional context.

Sources: [app/Model/AuditLog.php:86](), [app/Controller/AuditLogsController.php:24]()

## Decaying Models and Indicator Scoring

The decaying model system allows for the scoring and aging of indicators. For details, see [Decaying Models and Indicator Scoring](#7.6).

- **Scoring**: Indicators are assigned a score that decreases over time based on mathematical formulas (e.g., Polynomial).
- **Sightings**: New sightings of an indicator can reset or boost its score, keeping it relevant in detection systems.
- **Models**: The `DecayingModel` and `DecayingModelMapping` define how different types of attributes decay [app/Model/Log.php:115]().

Sources: [app/Model/Log.php:115](), [app/Controller/AuditLogsController.php:32]()

---

