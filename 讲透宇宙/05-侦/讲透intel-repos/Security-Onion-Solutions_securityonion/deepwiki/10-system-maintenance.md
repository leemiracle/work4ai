<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 10 System Maintenance · fetched 2026-11-19 -->

# System Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/data/addtotab.sh](pillar/data/addtotab.sh)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/firewall/init.sls](salt/firewall/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)

</details>



## Purpose and Scope

This document describes the operational maintenance subsystems of Security Onion, including automated health monitoring, periodic cleanup tasks, system status reporting, and dynamic configuration management. System Maintenance encompasses the cron-based automation, health check mechanisms, monitoring integrations, and operational utilities that keep a Security Onion deployment running smoothly.

For information about system updates and version migrations, see [Update Process (soup)](#2.3). For firewall configuration specifics, see [Firewall Management](#10.1). For detailed monitoring configuration, see [Monitoring and Telegraf](#10.2). For health check implementation details, see [System Health and Status](#10.3).

## Maintenance Architecture Overview

Security Onion implements a distributed maintenance architecture where Salt orchestrates system-wide tasks while local cron jobs handle node-specific maintenance operations. The system maintains comprehensive logging, automated health checks, and dynamic configuration updates across all node types.

```mermaid
graph TB
    subgraph "Salt Orchestration Layer"
        SaltMaster["Salt Master<br/>/opt/so/saltstack"]
        CommonStates["common.sls<br/>Base Maintenance"]
        ManagerStates["manager.sls<br/>Manager Tasks"]
    end
    
    subgraph "Automated Tasks"
        StatusCron["so-status_check_cron<br/>*/1 * * * *"]
        CommonCheck["common_status_check_cron<br/>*/10 * * * *"]
        SensorClean["so-sensor-clean<br/>* * * * *"]
        RaidCheck["so-raid-status<br/>*/15 * * * *"]
        RepoSync["so-repo-sync<br/>configurable"]
        AgentStatus["so_fleetagent_status<br/>*/5 * * * *"]
        AgentMonitor["so_fleetagent_monitor<br/>configurable"]
    end
    
    subgraph "Directory Structure"
        OptSo["/opt/so<br/>Base Directory"]
        ConfDir["/opt/so/conf<br/>Configuration"]
        LogDir["/opt/so/log<br/>Logs"]
        StateDir["/opt/so/state<br/>State Files"]
        StatusLog["/opt/so/log/sostatus/status.log"]
        AgentLog["/opt/so/log/agents/agentstatus.log"]
    end
    
    subgraph "Utilities"
        SoStatus["/usr/sbin/so-status<br/>Status Reporter"]
        SoCommonCheck["/usr/sbin/so-common-status-check<br/>Health Validator"]
        SoSensorClean["/usr/sbin/so-sensor-clean<br/>Sensor Cleanup"]
        SoRaidStatus["/usr/sbin/so-raid-status<br/>RAID Monitor"]
        SoRepoSync["/usr/sbin/so-repo-sync<br/>Repository Sync"]
        SoAgentStatus["/usr/sbin/so-elasticagent-status<br/>Agent Status"]
    end
    
    subgraph "Dynamic Updates"
        AddToTab["addtotab.sh<br/>Pillar Updates"]
        LocalPillars["/opt/so/saltstack/local/pillar/data"]
        NodeTabs["*tab.sls files<br/>Node Registry"]
    end
    
    SaltMaster --> CommonStates
    SaltMaster --> ManagerStates
    
    CommonStates --> StatusCron
    CommonStates --> CommonCheck
    CommonStates --> SensorClean
    CommonStates --> RaidCheck
    
    ManagerStates --> RepoSync
    ManagerStates --> AgentStatus
    ManagerStates --> AgentMonitor
    
    StatusCron --> SoStatus
    CommonCheck --> SoCommonCheck
    SensorClean --> SoSensorClean
    RaidCheck --> SoRaidStatus
    RepoSync --> SoRepoSync
    AgentStatus --> SoAgentStatus
    
    SoStatus --> StatusLog
    SoAgentStatus --> AgentLog
    
    CommonStates --> OptSo
    OptSo --> ConfDir
    OptSo --> LogDir
    OptSo --> StateDir
    
    AddToTab --> LocalPillars
    LocalPillars --> NodeTabs
    NodeTabs --> SaltMaster
```

**Sources:** [salt/common/init.sls:1-275](), [salt/manager/init.sls:1-243]()

## Core Directory Structure

Security Onion maintains a standardized directory hierarchy under `/opt/so` for configuration, logs, and state management. The `socore` user (UID/GID 939) owns most operational directories to enforce consistent permissions across services.

### Primary Directories

| Directory Path | Purpose | Owner | Permissions | Created By |
|---------------|---------|-------|-------------|------------|
| `/opt/so` | Base directory for all SO components | socore:socore | 755 | [common/init.sls:62-66]() |
| `/opt/so/conf` | Service configuration files | socore:socore | 770 | [common/init.sls:43-48]() |
| `/opt/so/conf/so-status` | Status check configuration | socore:socore | 770 | [common/init.sls:50-60]() |
| `/opt/so/log` | Service log files | root:root | 755 | [common/init.sls:68-71]() |
| `/opt/so/log/sostatus` | Status check logs | root:root | 755 | [common/init.sls:195-206]() |
| `/opt/so/state` | State tracking files | socore:socore | - | [common/init.sls:74-79]() |
| `/opt/so/tmp` | Temporary files | socore:socore | - | [common/init.sls:81-86]() |
| `/opt/so/saltstack/default` | Default Salt pillar data | socore:socore | - | [manager/init.sls:165-172]() |
| `/opt/so/saltstack/local` | Local Salt pillar overrides | socore:socore | 750/640 | [manager/init.sls:174-185]() |

### Manager-Specific Directories

Manager nodes maintain additional directories for repository management, agent monitoring, and rule storage:

| Directory Path | Purpose | Owner | Created By |
|---------------|---------|-------|------------|
| `/opt/so/log/reposync` | Repository sync logs | socore:socore | [manager/init.sls:19-26]() |
| `/opt/so/log/agents` | Fleet agent status logs | root:root | [manager/init.sls:28-35]() |
| `/opt/so/conf/agents` | Agent monitoring configuration | root:root | [manager/init.sls:37-44]() |
| `/opt/so/log/yarasync` | YARA rule sync logs | socore:socore | [manager/init.sls:57-64]() |
| `/opt/so/conf/reposync` | Repository sync configuration | socore:socore | [manager/init.sls:72-79]() |
| `/nsm/repo` | Local package repository | socore:socore | [manager/init.sls:81-89]() |
| `/nsm/rules/yara` | YARA rules directory | socore:socore | [manager/init.sls:187-192]() |
| `/nsm/rules/suricata/etopen` | Suricata ET Open rules | 939:939 | [manager/init.sls:215-220]() |

**Sources:** [salt/common/init.sls:43-86](), [salt/manager/init.sls:19-220]()

## Automated Maintenance Tasks

```mermaid
graph TD
    subgraph "Every Minute"
        StatusCheck["so-status_check_cron<br/>Identifier: so-status_check_cron<br/>Command: /usr/sbin/so-status -j"]
        SensorClean["so-sensor-clean<br/>Identifier: so-sensor-clean<br/>Command: /usr/sbin/so-sensor-clean<br/>(Sensors Only)"]
    end
    
    subgraph "Every 5 Minutes"
        AgentStatus["so_fleetagent_status<br/>Identifier: so_fleetagent_status<br/>Command: /usr/sbin/so-elasticagent-status<br/>(Manager Only)"]
    end
    
    subgraph "Every 10 Minutes"
        CommonCheck["common_status_check_cron<br/>Identifier: common_status_check<br/>Command: /usr/sbin/so-common-status-check"]
    end
    
    subgraph "Every 15 Minutes"
        RaidStatus["so-raid-status<br/>Identifier: so-raid-status<br/>Command: /usr/sbin/so-raid-status<br/>(Hardware Nodes Only)"]
    end
    
    subgraph "Configurable Schedule"
        RepoSync["so-repo-sync<br/>Identifier: so-repo-sync<br/>Hour: MANAGERMERGED.reposync.hour<br/>Minute: MANAGERMERGED.reposync.minute"]
        AgentMonitor["so_fleetagent_monitor<br/>Identifier: so_fleetagent_monitor<br/>Interval: MANAGERMERGED.agent_monitoring.config.run_interval<br/>Uses flock for mutual exclusion"]
    end
    
    StatusCheck -->|"Output"| StatusLog["/opt/so/log/sostatus/status.log"]
    AgentStatus -->|"Output"| AgentLog["/opt/so/log/agents/agentstatus.log"]
```

### Status Check Cron Job

The `so-status_check_cron` runs every minute on all nodes, executing `/usr/sbin/so-status -j` and writing JSON output to `/opt/so/log/sostatus/status.log`. This log file is consumed by the Grid interface to display node health status.

```yaml
# Configuration in common/init.sls
so-status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1'
    - identifier: so-status_check_cron
    - user: root
    - minute: '*/1'
```

**Sources:** [salt/common/init.sls:209-218]()

### Common Status Check

The `common_status_check_cron` runs every 10 minutes on all nodes to perform general health validation, including checks for pending system restarts. This utility ensures the system is in a healthy operational state.

**Sources:** [salt/common/init.sls:221-226]()

### Sensor Cleanup

On sensor nodes (eval, standalone, sensor, heavynode roles), the `so-sensor-clean` cron job runs every minute to perform automatic cleanup of temporary files and manage disk space on `/nsm` partitions.

**Sources:** [salt/common/init.sls:180-192]()

### RAID Status Monitoring

On hardware nodes (excluding cloud instances SO2AMI01, SO2AZI01, SO2GCI01), the `so-raid-status` cron job monitors RAID array health every 15 minutes. This requires the `securityonion-raidtools` and `securityonion-megactl` packages on Oracle Enterprise Linux systems.

```yaml
# RAID monitoring configuration
so-raid-status:
  cron.present:
    - name: '/usr/sbin/so-raid-status > /dev/null 2>&1'
    - identifier: so-raid-status
    - user: root
    - minute: '*/15'
```

**Sources:** [salt/common/init.sls:244-266]()

### Repository Synchronization

Manager nodes can enable automatic repository synchronization via the `so-repo-sync` cron job. This task downloads Security Onion package updates from configured mirrors to the local repository at `/nsm/repo`. The schedule is controlled by pillar values:

- `MANAGERMERGED.reposync.enabled` - Boolean flag to enable/disable
- `MANAGERMERGED.reposync.hour` - Hour to run (0-23)
- `MANAGERMERGED.reposync.minute` - Minute to run (0-59)

Configuration files:
- `/opt/so/conf/reposync/repodownload.conf` - Repository sources
- `/opt/so/conf/reposync/mirror.txt` - Mirror URLs

**Sources:** [salt/manager/init.sls:112-137]()

### Fleet Agent Monitoring

Manager nodes run two agent monitoring tasks:

1. **Agent Status Collection** (`so_fleetagent_status`): Runs every 5 minutes, collects status from all Fleet-managed agents and writes to `/opt/so/log/agents/agentstatus.log`

2. **Agent Health Monitor** (`so_fleetagent_monitor`): Runs at configurable intervals (via `MANAGERMERGED.agent_monitoring.config.run_interval`), actively monitors critical agents and can trigger alerts. Uses `flock` for mutual exclusion to prevent concurrent runs:

```bash
/bin/flock -n /opt/so/log/agents/agent-monitor.lock /usr/sbin/so-elastic-agent-monitor
```

Critical agent patterns are configured in `/opt/so/conf/agents/critical-agents.txt` when `MANAGERMERGED.agent_monitoring.config.critical_agents` is defined.

**Sources:** [salt/manager/init.sls:139-163](), [salt/manager/init.sls:46-55]()

## System Utilities

Security Onion deploys maintenance utilities to `/usr/sbin` via Salt file recursion states. These scripts are owned by the `socore` user and have 755 permissions.

### Common Utilities Deployment

```mermaid
graph LR
    subgraph "Salt States"
        CommonSbin["common_sbin<br/>salt://common/tools/sbin"]
        CommonSbinJinja["common_sbin_jinja<br/>salt://common/tools/sbin_jinja<br/>(templated)"]
    end
    
    subgraph "Deployed Scripts"
        SoStatus["/usr/sbin/so-status"]
        SoCommonCheck["/usr/sbin/so-common-status-check"]
        SoSensorClean["/usr/sbin/so-sensor-clean"]
        SoRaidStatus["/usr/sbin/so-raid-status"]
        OtherUtils["Other maintenance scripts"]
    end
    
    subgraph "Manager-Only Scripts"
        ManagerSbin["manager_sbin<br/>salt://manager/tools/sbin"]
        ManagerSbinJinja["manager_sbin_jinja<br/>salt://manager/tools/sbin_jinja"]
        SoRepoSync["/usr/sbin/so-repo-sync"]
        SoAgentStatus["/usr/sbin/so-elasticagent-status"]
        SoAgentMonitor["/usr/sbin/so-elastic-agent-monitor"]
    end
    
    CommonSbin --> SoStatus
    CommonSbin --> SoSensorClean
    CommonSbin --> SoRaidStatus
    CommonSbinJinja --> SoCommonCheck
    CommonSbinJinja --> OtherUtils
    
    ManagerSbin --> SoRepoSync
    ManagerSbin --> SoAgentStatus
    ManagerSbin --> SoAgentMonitor
```

The `common_sbin` state excludes certain scripts on Heavy Nodes:
- `so-pcap-import` is excluded via pattern matching
- `so-import-pcap` is excluded and explicitly removed

Non-manager nodes have `soup` and `so-firewall` scripts explicitly removed as these are manager-only utilities.

**Sources:** [salt/common/init.sls:125-172](), [salt/manager/init.sls:91-110]()

### Status Configuration

The `/opt/so/conf/so-status/so-status.conf` file lists Docker containers that should be monitored by the `so-status` utility. Each service's Salt state appends its container name to this file using the `append` state type. For example:

```yaml
append_so-strelka-backend_so-status.conf:
  file.append:
    - name: /opt/so/conf/so-status/so-status.conf
    - text: so-strelka-backend
    - unless: grep -q so-strelka-backend /opt/so/conf/so-status/so-status.conf
```

When a service is disabled, its entry is commented out using `file.comment`.

**Sources:** [salt/common/init.sls:57-60](), [salt/strelka/backend/sostatus.sls:9-13]()

## Dynamic Configuration Updates

The `addtotab.sh` script enables dynamic updates to Salt pillar data without manual editing of YAML files. This is primarily used during node addition and configuration changes.

```mermaid
graph TD
    Setup["so-setup or<br/>node join process"]
    
    AddToTab["addtotab.sh<br/>TYPE NAME IPADDRESS CPUS<br/>GUID MANINT ROOTFS NSM MONINT"]
    
    subgraph "Pillar File Updates"
        CheckExisting["Check if node exists<br/>grep $NAME in $TYPE.sls"]
        RemoveOld["Remove old entry<br/>awk pattern matching"]
        AppendNew["Append new node data:<br/>- ip<br/>- manint<br/>- totalcpus<br/>- guid<br/>- rootfs<br/>- nsmfs<br/>- monint (sensors)"]
    end
    
    subgraph "Pillar Files"
        SensorsTab["/opt/so/saltstack/local/pillar/data/sensorstab.sls"]
        NodesTab["/opt/so/saltstack/local/pillar/data/nodestab.sls"]
        EvalTab["/opt/so/saltstack/local/pillar/data/evaltab.sls"]
        StandaloneTab["/opt/so/saltstack/local/pillar/data/standalonetab.sls"]
    end
    
    subgraph "Post-Update Actions"
        ApplyUtility["salt-call state.apply utility<br/>(eval/standalone)"]
        ApplyES["salt-call state.apply elasticsearch<br/>(nodestab)"]
    end
    
    Setup --> AddToTab
    AddToTab --> CheckExisting
    CheckExisting -->|"Exists"| RemoveOld
    CheckExisting -->|"New"| AppendNew
    RemoveOld --> AppendNew
    
    AppendNew --> SensorsTab
    AppendNew --> NodesTab
    AppendNew --> EvalTab
    AppendNew --> StandaloneTab
    
    SensorsTab --> ApplyUtility
    EvalTab --> ApplyUtility
    StandaloneTab --> ApplyUtility
    NodesTab --> ApplyES
```

### Script Parameters

The `addtotab.sh` script accepts the following positional parameters:

1. `$TYPE` - Tab file type: `sensorstab`, `nodestab`, `evaltab`, or `standalonetab`
2. `$NAME` - Node hostname
3. `$IPADDRESS` - Node management IP address
4. `$CPUS` - Total CPU count
5. `$GUID` - Unique node identifier
6. `$MANINT` - Management interface name
7. `$ROOTFS` - Root filesystem size
8. `$NSM` - NSM filesystem size
9. `$MONINT` - Monitoring interface name

### Entry Format

Each node entry follows this YAML structure:

```yaml
  nodename:
    ip: 192.168.1.100
    manint: ens160
    totalcpus: 8
    guid: 550e8400-e29b-41d4-a716-446655440000
    rootfs: 200G
    nsmfs: 2T
    monint: bond0  # For sensors, eval, standalone nodes
```

### Automatic State Application

After updating pillar data, the script automatically applies relevant Salt states:
- `state.apply utility` for eval/standalone nodes (unless $10 parameter is set)
- `state.apply elasticsearch` for nodes in nodestab

**Sources:** [pillar/data/addtotab.sh:1-60]()

## Monitoring Integration

Security Onion integrates with Telegraf for metrics collection and InfluxDB for storage. The `telegraf` Salt module provides a `send()` function for submitting custom metrics via UDP.

```mermaid
graph LR
    Services["Docker Containers<br/>Service Metrics"]
    
    CustomScripts["Maintenance Scripts<br/>Custom Metrics"]
    
    TelegrafModule["telegraf.send data<br/>salt/_modules/telegraf.py"]
    
    subgraph "Transmission"
        MainInt["Main Interface IP<br/>from pillar sensor:mainint<br/>or manager:mainint"]
        Port8094["UDP Port 8094"]
    end
    
    TelegrafContainer["so-telegraf<br/>Container"]
    
    InfluxDB["so-influxdb<br/>Metrics Storage"]
    
    Services --> TelegrafModule
    CustomScripts --> TelegrafModule
    
    TelegrafModule --> MainInt
    MainInt --> Port8094
    Port8094 --> TelegrafContainer
    TelegrafContainer --> InfluxDB
```

### Telegraf Module Implementation

The `telegraf.send()` function sends UDP datagrams to port 8094 on the management interface:

```python
def send(data):
    mainint = __salt__['pillar.get']('sensor:mainint', 
                                     __salt__['pillar.get']('manager:mainint'))
    mainip = __salt__['grains.get']('ip_interfaces').get(mainint)[0]
    dstport = 8094
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sent = sock.sendto(data.encode('utf-8'), (mainip, dstport))
    
    return sent
```

This allows maintenance scripts and health checks to submit operational metrics to the monitoring system without direct Telegraf configuration.

**Sources:** [salt/_modules/telegraf.py:1-17]()

## System Configuration Management

### Package Updates

Security Onion ensures critical system packages remain up-to-date through the `alwaysupdated` state, which uses `pkg.latest` to maintain current versions of:

- `openssl` - SSL/TLS library
- `openssh-server` - SSH daemon
- `bash` - Shell interpreter

These packages are updated on every Salt highstate application with `skip_suggestions: True` to avoid interactive prompts.

**Sources:** [salt/common/init.sls:97-103]()

### System Configuration

Common system settings applied to all nodes:

| Setting | Value | Purpose |
|---------|-------|---------|
| `net.core.wmem_default` | 26214400 | Network buffer size |
| `kernel.printk` | "3 4 1 3" | Suppress console messages |
| `timezone` | Etc/UTC | Standardize timestamps |

**Sources:** [salt/common/init.sls:14-107]()

### Elasticsearch Authentication Configuration

On Manager, Search, and Heavy nodes, the `elastic_curl_config` state synchronizes a curl configuration file for Elasticsearch authentication:

- Path: `/opt/so/conf/elasticsearch/curl.config`
- Permissions: 600 (read/write for owner only)
- Source: `salt://elasticsearch/curl.config`
- Template: Jinja-rendered with credentials

This configuration enables administrative scripts to authenticate to Elasticsearch without embedding credentials.

**Sources:** [salt/common/init.sls:110-122]()

### Git Configuration for Rule Repositories

Manager nodes configure Git safe directories to allow the `socore` user to interact with multiple rule repositories without ownership warnings:

```yaml
git_config_set_safe_dirs:
  git.config_set:
    - name: safe.directory
    - global: True
    - user: socore
    - multivar:
      - /nsm/rules/custom-local-repos/local-sigma
      - /nsm/rules/custom-local-repos/local-yara
      - /nsm/rules/custom-local-repos/local-suricata
      - /nsm/securityonion-resources
      - /opt/so/conf/soc/ai_summary_repos/securityonion-resources
      - /nsm/airgap-resources/playbooks
      - /opt/so/conf/soc/playbooks
```

This enables automated rule synchronization and backup operations.

**Sources:** [salt/manager/init.sls:201-213]()

## Legacy Cleanup

Security Onion maintenance includes removal of obsolete states and files from previous versions to prevent conflicts:

### Post-Setup Cron Removal

The `post_setup_cron` job, which ran `salt-call state.highstate` after initial setup, is explicitly removed to prevent unnecessary highstate applications:

```yaml
remove_post_setup_cron:
  cron.absent:
    - name: 'PATH=$PATH:/usr/sbin salt-call state.highstate'
    - identifier: post_setup_cron
```

**Sources:** [salt/common/init.sls:228-231]()

### Non-Manager Script Removal

Scripts that should only exist on Manager nodes are removed from other node types:
- `/usr/sbin/soup` (update utility)
- `/usr/sbin/so-firewall` (firewall management)

These were distributed to all nodes prior to version 2.4.50 but are now manager-only.

**Sources:** [salt/common/init.sls:162-172]()

### Heavy Node Script Exclusions

Heavy Nodes exclude PCAP import scripts as they don't perform import operations:
- `so-pcap-import` excluded during file recursion
- `so-import-pcap` explicitly removed if present

**Sources:** [salt/common/init.sls:133-160]()

## Role-Specific Maintenance

Different node roles have specialized maintenance requirements based on their function in the deployment.

### Manager Node Maintenance

```mermaid
graph TB
    subgraph "Repository Management"
        RepoSync["so-repo-sync cron<br/>Configurable schedule"]
        RepoLog["/opt/so/log/reposync/reposync.log"]
        RepoConf["/opt/so/conf/reposync/repodownload.conf"]
        MirrorList["/opt/so/conf/reposync/mirror.txt"]
        RepoDir["/nsm/repo<br/>Local package cache"]
    end
    
    subgraph "Agent Management"
        AgentStatus["so_fleetagent_status<br/>Every 5 minutes"]
        AgentMonitor["so_fleetagent_monitor<br/>Configurable interval"]
        CriticalAgents["/opt/so/conf/agents/critical-agents.txt"]
        AgentLogs["/opt/so/log/agents"]
    end
    
    subgraph "Rule Management"
        YaraSync["YARA rule sync"]
        SuricataRules["/nsm/rules/suricata"]
        YaraRules["/nsm/rules/yara"]
        CustomRepos["/nsm/rules/custom-local-repos"]
    end
    
    RepoSync --> RepoLog
    RepoSync --> RepoDir
    RepoConf --> RepoSync
    MirrorList --> RepoSync
    
    AgentStatus --> AgentLogs
    AgentMonitor --> AgentLogs
    CriticalAgents --> AgentMonitor
    
    YaraSync --> YaraRules
```

**Sources:** [salt/manager/init.sls:1-243]()

### Sensor Node Maintenance

Sensor nodes (including eval, standalone, sensor, and heavynode roles) perform continuous cleanup operations:

- **so-sensor-clean**: Runs every minute to manage disk space
  - Monitors `/nsm` filesystem usage
  - Removes old PCAP files based on retention policies
  - Cleans temporary extraction directories

- **Bond Interface Assignment**: Sensor nodes automatically set `monint: bond0` in their pillar data for standardized interface configuration

**Sources:** [salt/common/init.sls:180-192](), [pillar/data/addtotab.sh:46-54]()

### Hardware Node Maintenance

Physical hardware deployments (excluding cloud instances) include RAID monitoring:

- **Required Packages**: `securityonion-raidtools`, `securityonion-megactl`
- **Monitoring Frequency**: Every 15 minutes
- **Detection**: Automatic based on `so_model` grain (excludes SO2AMI01, SO2AZI01, SO2GCI01)

**Sources:** [salt/common/init.sls:244-267]()

## Version Management

Non-manager nodes maintain a local version file for tracking installed Security Onion version:

- Path: `/etc/soversion`
- Source: `salt://common/files/soversion`
- Templated: Yes (Jinja)
- Roles: All except eval, manager, managersearch, standalone

This file is used by maintenance scripts to verify version compatibility and track deployment versions across distributed nodes.

**Sources:** [salt/common/init.sls:233-242]()

---

