<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 3 Configuration Management (Salt) · fetched 2026-11-19 -->

# Configuration Management (Salt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [files/salt/master/master](files/salt/master/master)
- [files/salt/master/salt-master.service](files/salt/master/salt-master.service)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/libvirt/bridge.sls](salt/libvirt/bridge.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/salt/map.jinja](salt/salt/map.jinja)
- [salt/salt/mine_functions.sls](salt/salt/mine_functions.sls)
- [salt/salt/minion/init.sls](salt/salt/minion/init.sls)
- [salt/salt/minion/service_file.sls](salt/salt/minion/service_file.sls)
- [salt/salt/service/salt-minion.service.jinja](salt/salt/service/salt-minion.service.jinja)
- [salt/systemd/reload.sls](salt/systemd/reload.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



Security Onion uses SaltStack as its configuration management system to orchestrate all services and configurations across distributed deployments. Salt provides a declarative infrastructure-as-code approach, where desired system states are defined in Salt states (`.sls` files) and pillar data, then applied consistently across all nodes. For information about how Salt is initially configured during installation, see [Installation Process (so-setup)](#2.1).

## Purpose and Role

Salt serves as the central orchestration engine for Security Onion, responsible for:

- **State Application**: Applying declarative configurations to all nodes via Salt states
- **Pillar Management**: Distributing node-specific and global configuration data
- **Service Orchestration**: Managing Docker containers and system services
- **Update Coordination**: Coordinating system updates through the `soup` utility (see [Update Process](#2.3))
- **Certificate Distribution**: Managing the internal PKI infrastructure (see [Certificate Authority](#4.1))
- **Configuration Synchronization**: Ensuring consistent configuration across the entire grid

Sources: [setup/so-functions:752-828](), [salt/manager/tools/sbin/soup:1-20](), [files/salt/master/master:1-69]()

## Salt Architecture in Security Onion

Salt operates in a master-minion architecture where the Salt Master (running on manager nodes) distributes configuration to Salt Minions (running on all nodes, including the manager itself).

### Salt Master-Minion Architecture

```mermaid
graph TB
    subgraph "Manager Node"
        SM["Salt Master<br/>/etc/salt/master"]
        SMN["Salt Minion<br/>/etc/salt/minion"]
    end
    
    subgraph "File Server"
        FR_Local["/opt/so/saltstack/local"]
        FR_Default["/opt/so/saltstack/default"]
    end
    
    subgraph "Pillar Server"
        PR_Local["/opt/so/saltstack/local/pillar"]
        PR_Default["/opt/so/saltstack/default/pillar"]
    end
    
    subgraph "State Execution"
        TopSLS["top.sls<br/>State Mapping"]
        States["Salt States<br/>.sls Files"]
    end
    
    subgraph "Grid Nodes"
        Sensor["Sensor Minion"]
        Search["Search Node Minion"]
        Heavy["Heavy Node Minion"]
    end
    
    SM --> FR_Local
    SM --> FR_Default
    SM --> PR_Local
    SM --> PR_Default
    SM --> TopSLS
    TopSLS --> States
    
    SM --> SMN
    SM --> Sensor
    SM --> Search
    SM --> Heavy
    
    States -.Applies To.-> SMN
    States -.Applies To.-> Sensor
    States -.Applies To.-> Search
    States -.Applies To.-> Heavy
```

The Salt Master orchestrates configuration by:

1. Serving files from `/opt/so/saltstack/local` (user customizations) and `/opt/so/saltstack/default` (default configurations)
2. Merging pillar data from both local and default directories
3. Matching minions to states via `top.sls`
4. Applying states to minions based on their role grains

Sources: [files/salt/master/master:40-62](), [salt/top.sls:1-304](), [pillar/top.sls:1-332]()

### State and Pillar Directory Structure

```mermaid
graph TD
    subgraph "/opt/so/saltstack"
        Default["default/<br/>Base Configurations"]
        Local["local/<br/>User Overrides"]
    end
    
    subgraph "default/"
        D_Salt["salt/<br/>State Files"]
        D_Pillar["pillar/<br/>Pillar Data"]
    end
    
    subgraph "local/"
        L_Salt["salt/<br/>Custom States"]
        L_Pillar["pillar/<br/>Custom Pillars"]
    end
    
    Default --> D_Salt
    Default --> D_Pillar
    Local --> L_Salt
    Local --> L_Pillar
    
    D_Salt --> D_Common["common/"]
    D_Salt --> D_Manager["manager/"]
    D_Salt --> D_Sensor["sensor/"]
    D_Salt --> D_ES["elasticsearch/"]
    
    L_Pillar --> L_Global["global/soc_global.sls"]
    L_Pillar --> L_Minions["minions/<minion_id>.sls"]
    L_Pillar --> L_Service["<service>/soc_<service>.sls"]
```

Salt uses a two-tier directory structure where `/opt/so/saltstack/default` contains base configurations shipped with Security Onion, and `/opt/so/saltstack/local` contains user customizations that override defaults. This pattern allows updates to refresh default configurations without overwriting user customizations.

Sources: [setup/so-functions:242-255](), [files/salt/master/master:40-62](), [setup/so-variables:60-83]()

## State Orchestration

Salt states define the desired configuration of the system in a declarative manner. States are organized by service and role, and are applied to minions based on pattern matching in `top.sls`.

### The top.sls Pattern

The `top.sls` file maps minions to the states that should be applied to them based on grains (node properties) and compound matching logic.

```mermaid
graph TD
    subgraph "top.sls State Mapping"
        TopSLS["salt/top.sls"]
        
        TopSLS --> Base["base:<br/>Environment"]
        
        Base --> AllNodes["'*':<br/>All Nodes"]
        Base --> Managers["'*_manager or *_eval':<br/>Manager Nodes"]
        Base --> Sensors["'*_sensor':<br/>Sensor Nodes"]
        Base --> Search["'*_searchnode':<br/>Search Nodes"]
    end
    
    subgraph "State Application"
        AllNodes --> CommonStates["- common<br/>- docker<br/>- firewall<br/>- telegraf"]
        Managers --> ManagerStates["- salt.master<br/>- elasticsearch<br/>- kibana<br/>- soc"]
        Sensors --> SensorStates["- zeek<br/>- suricata<br/>- pcap<br/>- strelka"]
        Search --> SearchStates["- elasticsearch<br/>- logstash"]
    end
    
    subgraph "Version Gating"
        VersionCheck["G@saltversion:3007.1"]
        VersionCheck --> ApplyStates["Apply Full States"]
        VersionMismatch["Version Mismatch"] --> UpgradeOnly["salt.minion<br/>Upgrade Only"]
    end
```

The `top.sls` uses compound matching with several criteria:

| Match Type | Example | Purpose |
|------------|---------|---------|
| Glob | `*_manager` | Match node IDs ending in `_manager` |
| Grain | `G@saltversion:3007.1` | Match specific Salt version |
| Pillar | `I@node_data:False` | Match pillar values |
| Compound | `*_manager and G@saltversion:3007.1` | Combine multiple criteria |

States are only applied to minions running the correct Salt version. Mismatched versions trigger a Salt upgrade state first.

Sources: [salt/top.sls:1-304](), [salt/salt/map.jinja:1-39]()

### State Application Order

During initial setup and highstate runs, states are applied in dependency order:

```mermaid
graph TD
    CommonPkg["common.packages<br/>Base System Packages"]
    Common["common<br/>System Configuration"]
    SaltMaster["salt.master<br/>Master Service"]
    CA["ca<br/>Certificate Authority"]
    Docker["docker<br/>Container Engine"]
    Registry["registry<br/>Docker Registry"]
    Services["Service States<br/>elasticsearch, kibana, etc."]
    
    CommonPkg --> Common
    Common --> SaltMaster
    SaltMaster --> CA
    CA --> Docker
    Docker --> Registry
    Registry --> Services
```

Key states are applied in this order during setup:

1. `common.packages`: Install base system packages
2. `common`: Configure system directories, users, and base settings
3. `salt.master`: Configure Salt Master (manager nodes only)
4. `ca`: Generate and distribute certificates
5. `docker`: Configure Docker daemon
6. `registry`: Start local Docker registry
7. Service-specific states: Deploy and configure services

Sources: [setup/so-setup:768-829](), [setup/so-functions:752-828]()

### Conditional State Application

States can be applied conditionally based on node role and configuration:

```mermaid
graph TD
    subgraph "Conditional State Logic"
        Role["Node Role Grain"]
        Pillar["Pillar Configuration"]
        
        Role --> IsManager{"Manager Node?"}
        Role --> IsSensor{"Sensor Node?"}
        
        IsManager -->|Yes| ManagerStates["Apply Manager States"]
        IsSensor -->|Yes| SensorStates["Apply Sensor States"]
        
        Pillar --> KafkaEnabled{"Kafka Enabled?"}
        KafkaEnabled -->|Yes| KafkaState["Apply kafka State"]
        KafkaEnabled -->|No| SkipKafka["Skip kafka"]
    end
```

Example from `top.sls`:

- `'*_eval and G@saltversion:{{saltversion}} and not I@node_data:False'` applies states only to eval nodes with correct Salt version and initialized node data
- States like `kafka` are included based on node role requirements

Sources: [salt/top.sls:62-121](), [salt/allowed_states.map.jinja:1-162]()

## Pillar Data Management

Pillar data provides node-specific and global configuration values to Salt states. Pillars are organized in a hierarchy that allows for defaults, global overrides, and node-specific customizations.

### Pillar Hierarchy

```mermaid
graph TB
    subgraph "Pillar Merge Order"
        Defaults["defaults.yaml<br/>Service Defaults"]
        SocYaml["soc_*.yaml<br/>UI Metadata"]
        Global["global/soc_global.sls<br/>Grid-Wide Settings"]
        Minion["minions/<id>.sls<br/>Node-Specific Config"]
    end
    
    subgraph "Pillar Compilation"
        Defaults --> Merge["Pillar Merge<br/>Process"]
        SocYaml --> Merge
        Global --> Merge
        Minion --> Merge
        
        Merge --> FinalPillar["Final Pillar Data<br/>for Minion"]
    end
    
    subgraph "Usage in States"
        FinalPillar --> StateTemplate["State Template<br/>Jinja Rendering"]
        StateTemplate --> ConfigFile["Generated<br/>Configuration File"]
    end
```

Pillars are merged in this priority order (highest priority last):

1. **Service defaults** (`salt/<service>/defaults.yaml`): Base configuration shipped with Security Onion
2. **SOC metadata** (`salt/<service>/soc_*.yaml`): UI configuration metadata
3. **Global pillars** (`pillar/global/soc_global.sls`): Grid-wide settings like airgap mode, proxy settings
4. **Node-specific pillars** (`pillar/minions/<minion_id>.sls`): Per-node configuration

Sources: [pillar/top.sls:1-332](), [setup/so-functions:809-828](), [setup/so-variables:79-193]()

### Pillar Top File

The `pillar/top.sls` defines which pillar data is available to which minions:

```mermaid
graph TD
    subgraph "pillar/top.sls Mapping"
        PillarTop["pillar/top.sls"]
        
        PillarTop --> AllPillars["'*':<br/>All Minions"]
        PillarTop --> ManagerPillars["'*_manager':<br/>Manager Nodes"]
        PillarTop --> SensorPillars["'*_sensor':<br/>Sensor Nodes"]
    end
    
    subgraph "Pillar Assignment"
        AllPillars --> GlobalPillars["- global.soc_global<br/>- docker.soc_docker<br/>- telegraf.soc_telegraf"]
        ManagerPillars --> MgrPillars["- secrets<br/>- elasticsearch.auth<br/>- manager.soc_manager"]
        SensorPillars --> SenPillars["- zeek.soc_zeek<br/>- suricata.soc_suricata<br/>- pcap.soc_pcap"]
    end
```

Key pillar assignments:

| Node Type | Key Pillars | Purpose |
|-----------|-------------|---------|
| All nodes | `global.soc_global`, `docker.soc_docker` | Grid-wide settings, Docker configuration |
| Manager nodes | `secrets`, `elasticsearch.auth`, `kibana.secrets` | Sensitive data, authentication credentials |
| Sensor nodes | `zeek.soc_zeek`, `suricata.soc_suricata` | NSM tool configuration |

Pillar data includes sensitive information (passwords, keys) and is only distributed to authorized minions.

Sources: [pillar/top.sls:1-332](), [setup/so-functions:702-828]()

### Pillar Creation During Setup

During initial setup, the `so-setup` script creates initial pillar files for the manager node:

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant Functions as so-functions
    participant Pillars as Pillar Files
    
    Setup->>Functions: generate_passwords()
    Functions->>Functions: Generate random secrets
    
    Setup->>Functions: create_manager_pillars()
    Functions->>Pillars: elasticsearch_pillar()
    Functions->>Pillars: manager_pillar()
    Functions->>Pillars: create_global()
    Functions->>Pillars: secrets_pillar()
    Functions->>Pillars: soc_pillar()
    Functions->>Pillars: kratos_pillar()
    Functions->>Pillars: hydra_pillar()
    
    Note over Pillars: Pillars created in<br/>/opt/so/saltstack/local/pillar
```

The setup process creates pillars for:

- **Global settings**: Airgap mode, proxy settings, NTP servers
- **Secrets**: Random passwords and keys for services
- **Service configuration**: Elasticsearch, Kibana, Logstash, etc.
- **Node data**: IP addresses, interface names, core counts

Sources: [setup/so-functions:809-828](), [setup/so-functions:1009-1390](), [setup/so-setup:702-734]()

### Configuration Merging with Jinja

Salt states use Jinja templates to merge pillar data with defaults and generate final configuration files:

```mermaid
graph LR
    subgraph "Configuration Merge Process"
        MapJinja["map.jinja<br/>Merge Logic"]
        Defaults["defaults.yaml"]
        Pillars["Pillar Data"]
        
        Defaults --> MapJinja
        Pillars --> MapJinja
        
        MapJinja --> MergedConfig["Merged<br/>Configuration"]
        
        MergedConfig --> StateTemplate["State Template<br/>.sls File"]
        StateTemplate --> ServiceConfig["Service Config<br/>File"]
    end
```

Example from `salt/elasticsearch/map.jinja`:

The map.jinja file loads defaults, merges with pillars, and provides the final configuration to states. This pattern is used across all services to enable customization without modifying base states.

Sources: [salt/salt/map.jinja:1-39](), [salt/allowed_states.map.jinja:1-162]()

## Salt Master

The Salt Master runs on manager nodes (manager, standalone, eval, managersearch, import) and orchestrates configuration across all minions in the grid.

### Master Configuration

```mermaid
graph TB
    subgraph "Salt Master Configuration Files"
        MasterConfig["/etc/salt/master"]
        MasterD["/etc/salt/master.d/*.conf"]
        EnginesConf["/etc/salt/master.d/engines.conf"]
    end
    
    subgraph "File Server Configuration"
        FileRoots["file_roots:<br/>- /opt/so/saltstack/local/salt<br/>- /opt/so/saltstack/default/salt"]
    end
    
    subgraph "Pillar Server Configuration"
        PillarRoots["pillar_roots:<br/>- /opt/so/saltstack/local/pillar<br/>- /opt/so/saltstack/default/pillar"]
    end
    
    subgraph "Peer Configuration"
        Peer["peer:<br/>- x509.sign_remote_certificate"]
    end
    
    MasterConfig --> FileRoots
    MasterConfig --> PillarRoots
    MasterConfig --> Peer
    MasterD --> EnginesConf
```

The Salt Master configuration defines:

| Setting | Value | Purpose |
|---------|-------|---------|
| `file_roots` | `/opt/so/saltstack/local/salt`, `/opt/so/saltstack/default/salt` | State file locations (local overrides default) |
| `pillar_roots` | `/opt/so/saltstack/local/pillar`, `/opt/so/saltstack/default/pillar` | Pillar data locations |
| `peer` | `x509.sign_remote_certificate` | Allow minions to request certificate signing |
| `log_file` | `/opt/so/log/salt/master` | Master log location |

Sources: [files/salt/master/master:1-69]()

## Salt Minion

The Salt Minion runs on all Security Onion nodes (including the manager itself) and executes configuration instructions received from the Salt Master.

### Minion Configuration

```mermaid
graph TB
    subgraph "Minion Configuration Files"
        MinionConfig["/etc/salt/minion"]
        MinionD["/etc/salt/minion.d/*.conf"]
        Grains["/etc/salt/grains"]
    end
    
    subgraph "Key Configuration"
        Master["master: <manager_hostname>"]
        ID["id: <minion_id>"]
        LogLevel["log_level: info"]
        Startup["startup_states: highstate"]
    end
    
    subgraph "Service Unit"
        SystemdUnit["/lib/systemd/system/<br/>salt-minion.service"]
        StartDelay["ExecStartPre:<br/>Wait for network interface"]
    end
    
    MinionConfig --> Master
    MinionConfig --> ID
    MinionConfig --> LogLevel
    MinionConfig --> Startup
    
    SystemdUnit --> StartDelay
```

The Salt Minion is configured via:

| File | Purpose |
|------|---------|
| `/etc/salt/minion` | Main minion configuration (master, ID, logging) |
| `/etc/salt/minion.d/*.conf` | Additional configuration (mine functions, signing policies) |
| `/etc/salt/grains` | Node-specific grain data (role, sosmodel) |
| systemd unit file | Service startup configuration with network dependency |

During setup, the minion configuration is created by the `configure_minion()` function:

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant ConfigMinion as configure_minion()
    participant Files as Config Files
    
    Setup->>ConfigMinion: configure_minion(minion_type)
    ConfigMinion->>Files: Create /etc/salt/grains
    Note over Files: role: so-<minion_type>
    
    ConfigMinion->>Files: Create /etc/salt/minion
    Note over Files: id: <MINION_ID><br/>master: <hostname or manager>
    
    alt Manager Node
        ConfigMinion->>Files: Add signing_policies.conf
        ConfigMinion->>Files: Add MySQL connection config
    end
    
    ConfigMinion->>Files: Add log settings
    ConfigMinion->>Files: Add x509_v2 feature flag
```

Key minion settings:

| Setting | Purpose | Value |
|---------|---------|-------|
| `id` | Unique minion identifier | `<hostname>_<role>` (e.g., `manager_manager`) |
| `master` | Salt Master hostname | Manager hostname (or self for manager nodes) |
| `log_file` | Minion log location | `/opt/so/log/salt/minion` |
| `startup_states` | Run highstate on boot | `highstate` (enabled post-setup) |
| `features.x509_v2` | Enable new x509 module | `true` |

Sources: [setup/so-functions:499-545](), [salt/salt/minion/init.sls:1-108](), [salt/salt/service/salt-minion.service.jinja:1-19]()

### Mine Functions

The Salt Mine allows minions to publish data that other minions or the master can query. Security Onion uses the mine to share IP addresses and certificate information:

```mermaid
graph LR
    subgraph "Mine Configuration"
        MineConf["/etc/salt/minion.d/<br/>mine_functions.conf"]
        
        MineConf --> Interval["mine_interval: 25"]
        MineConf --> Functions["mine_functions:"]
        
        Functions --> NetworkIP["network.ip_addrs:<br/>interface: <mainint>"]
    end
    
    subgraph "Mine Data Usage"
        MineData["Published Mine Data"]
        
        MineData --> IPDiscovery["Node IP Discovery"]
        MineData --> FirewallRules["Firewall Rule Generation"]
        MineData --> ESCluster["Elasticsearch Cluster Formation"]
    end
```

The mine configuration publishes:

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `network.ip_addrs` | Publish node's management IP | Filtered to main interface (e.g., `ens192`, `br0`) |
| `mine_interval` | How often to update mine data | 25 seconds |

Mine data is used by:
- Firewall states to allow communication between nodes
- Elasticsearch states to configure cluster discovery
- Other services needing to discover node IPs

Sources: [salt/salt/mine_functions.sls:1-32](), [setup/so-functions:499-545]()

## Salt Engines

Salt engines are long-running processes that execute on the Salt Master to monitor system state and automate responses to changes.

### checkmine Engine

The `checkmine` engine validates Salt mine data integrity and ensures consistent node discovery:

```mermaid
flowchart TD
    Engine["checkmine Engine<br/>/etc/salt/engines/checkmine.py"]
    
    Engine --> Check1["Check Alive Minions<br/>salt-run manage.alived"]
    Check1 --> Check2["Validate Mine File<br/>/var/cache/salt/master/minions/.../mine.p"]
    Check2 --> Check3["Check CA Certificate<br/>Manager Nodes Only"]
    Check3 --> Check4["Validate IP Addresses<br/>Match Interface"]
    Check4 --> Sleep["Sleep 60 seconds"]
    Sleep --> Check1
    
    Check2 -.File Corrupt.-> Action1["Mine Flush<br/>salt '<minion>' mine.flush"]
    Check3 -.Invalid Cert.-> Action2["Delete Mine Function<br/>salt '<minion>' mine.delete"]
    Check4 -.IP Mismatch.-> Action3["Update Mine<br/>salt '<minion>' mine.update"]
```

The engine performs these validations on a 60-second interval:

| Check | Purpose | Action on Failure |
|-------|---------|-------------------|
| Alive minions | Identify responsive nodes | Skip validation for offline nodes |
| Mine file size | Detect corrupted mine data | Flush mine data |
| CA certificate | Validate manager's CA cert in mine | Delete invalid mine function |
| IP addresses | Ensure mine IP matches interface | Update mine data |

The checkmine engine prevents issues with:
- Stale mine data causing service discovery failures
- Invalid certificates blocking PKI operations
- IP address mismatches breaking firewall rules

Sources: [salt/salt/engines/master/checkmine.py:1-90](), [salt/salt/files/engines.conf:4-7]()

### pillarWatch Engine

The `pillarWatch` engine detects pillar changes and triggers automated responses:

```mermaid
flowchart TD
    Engine["pillarWatch Engine<br/>/etc/salt/engines/pillarWatch.py"]
    
    Engine --> Load["Load Previous Values<br/>/opt/so/conf/pillarWatch/saved_vals.db"]
    Load --> GetPillars["Get Current Pillar Values<br/>salt-call pillar.items"]
    GetPillars --> Compare["Compare Previous vs Current"]
    Compare --> Detect["Detect Changed Pillars"]
    Detect --> Execute["Execute Configured Actions"]
    Execute --> Save["Save Current Values"]
    Save --> Sleep["Sleep 30 seconds"]
    Sleep --> Load
    
    subgraph "Example Actions"
        Detect -.global.pipeline changed.-> KafkaSetup["Run Kafka Setup<br/>salt-call state.apply kafka"]
        Detect -.idstools.config.ruleset changed.-> RuleUpdate["Run so-rule-update"]
    end
```

Monitored pillars and their actions:

| Pillar | Action on Change | Purpose |
|--------|------------------|---------|
| `global.pipeline` | Run kafka setup if switching to Kafka | Reconfigure data pipeline |
| `kafka.controllers` | Reconfigure Kafka cluster | Update Kafka cluster topology |
| `kafka.reset` | Reset Kafka topic | Clear Kafka data |
| `idstools.config.ruleset` | Update IDS rules | Change active rule set |
| `idstools.config.oinkcode` | Update IDS rules | Apply Oinkcode for rules |

The engine enables reactive configuration where pillar changes automatically trigger necessary state applications without requiring manual intervention.

Sources: [salt/salt/engines/master/pillarWatch.py:1-153](), [salt/salt/files/engines.conf:8-94]()

## Salt Version Management

Security Onion pins Salt to a specific version across all nodes to ensure compatibility and prevent breaking changes from automatic upgrades.

### Version Pinning and Upgrades

```mermaid
flowchart TD
    subgraph "Version Check Process"
        Highstate["Highstate Run"]
        Highstate --> CheckVersion["Compare Installed vs Target<br/>INSTALLEDSALTVERSION vs SALTVERSION"]
        
        CheckVersion -->|Match| HoldPackages["Hold Salt Packages<br/>pkg.held"]
        CheckVersion -->|Mismatch| UnholdPackages["Unhold Packages<br/>pkg.unheld"]
        
        UnholdPackages --> RunBootstrap["Run bootstrap-salt.sh<br/>Install Target Version"]
        RunBootstrap --> StartMinion["Restart Minion<br/>30 Second Delay"]
        StartMinion --> NextHighstate["Next Highstate<br/>Re-check Version"]
        NextHighstate --> HoldPackages
    end
```

Version management process:

1. **Target version** defined in `salt/minion.defaults.yaml`:
   ```yaml
   salt:
     minion:
       version: 3007.1
   ```

2. **Version check** in `top.sls` gates state application:
   - Minions with wrong version only apply `salt.minion-state-apply-test` and `salt.minion` states
   - After upgrade completes, full states are applied on next highstate

3. **Package holding** prevents accidental upgrades:
   ```yaml
   hold_salt-minion_package:
     pkg.held:
       - name: salt-minion
       - version: 3007.1-0.*
   ```

Salt packages managed by version:

| OS Family | Packages | Upgrade Command |
|-----------|----------|-----------------|
| RedHat/Oracle | `salt`, `salt-master`, `salt-minion`, `salt-cloud` | `bootstrap-salt.sh -X -r -F stable <version>` |
| Debian/Ubuntu | `salt-common`, `salt-master`, `salt-minion`, `salt-cloud` | `bootstrap-salt.sh -X -F stable <version>` |

Sources: [salt/salt/map.jinja:16-38](), [salt/salt/minion/init.sls:24-62](), [salt/top.sls:31-34]()

## Update Process Integration

Salt orchestrates system updates through the `soup` utility, which coordinates updates across the entire grid. See [Update Process (soup)](#2.3) for detailed information.

### Update Workflow with Salt

```mermaid
sequenceDiagram
    participant User
    participant Soup as soup<br/>/usr/sbin/soup
    participant Salt as Salt Master
    participant Minions as Grid Minions
    participant States as Salt States
    
    User->>Soup: soup
    Soup->>Soup: Clone latest code to /tmp/sogh
    Soup->>Soup: Backup pillars/states
    Soup->>Salt: Apply common.soup_scripts
    Note over Salt: Update soup, so-common,<br/>so-image-common in place
    
    Soup->>Soup: Run preupgrade_changes()
    Note over Soup: Migrate pillars/configs<br/>for version-specific changes
    
    Soup->>Soup: copy_new_files()
    Note over Soup: Rsync new states/pillars<br/>to /opt/so/saltstack/default
    
    Soup->>Salt: salt '*' state.apply patch.os
    Note over Minions: Update OS packages
    
    Soup->>Soup: Update Docker containers
    Soup->>Salt: salt-call state.highstate
    Note over Minions: Apply all states with new code
    
    Soup->>Soup: Run postupgrade_changes()
    Note over Soup: Post-upgrade migrations<br/>(e.g., index rollovers)
```

Key integration points between Salt and soup:

| Phase | Salt Usage | Purpose |
|-------|------------|---------|
| Pre-upgrade | `state.apply common.soup_scripts` | Update soup script itself |
| OS updates | `salt '*' -b 5 state.apply patch.os` | Update packages on all nodes |
| State sync | Copy to `/opt/so/saltstack/default` | Deploy new Salt states |
| Configuration | `salt-call state.highstate` | Apply new configurations |

Sources: [salt/manager/tools/sbin/soup:1-20](), [salt/common/soup_scripts.sls:1-141]()

## Service Orchestration

Salt manages the entire service lifecycle across Security Onion:

```mermaid
graph TB
    subgraph "Service Management via Salt"
        States["Salt States"]
        
        States --> CommonState["common state<br/>System preparation"]
        States --> DockerState["docker state<br/>Container engine"]
        States --> ServiceStates["Service states<br/>elasticsearch, kibana, etc."]
        
        CommonState --> Directories["Create /opt/so directories"]
        CommonState --> SocoreUser["Create socore user"]
        CommonState --> BasePackages["Install base packages"]
        
        DockerState --> DockerConfig["Configure Docker daemon"]
        DockerState --> DockerService["Start Docker service"]
        
        ServiceStates --> ServiceConfig["Generate service configs<br/>from pillars/templates"]
        ServiceStates --> Containers["Start Docker containers"]
        ServiceStates --> ServiceWatch["Monitor service health"]
    end
```

Each service state follows this pattern:

1. **Initialize**: Create directories, set permissions
2. **Configure**: Generate config files from Jinja templates using pillar data
3. **Deploy**: Start Docker containers or systemd services
4. **Watch**: Monitor for configuration changes and restart as needed

Example service state execution for Elasticsearch:

```mermaid
sequenceDiagram
    participant Salt
    participant ESState as elasticsearch state
    participant Docker
    participant ES as Elasticsearch Container
    
    Salt->>ESState: Apply elasticsearch state
    ESState->>ESState: Create /opt/so/conf/elasticsearch
    ESState->>ESState: Render elasticsearch.yml from template
    ESState->>ESState: Create /opt/so/state/es*.txt markers
    ESState->>Docker: docker run so-elasticsearch
    Docker->>ES: Start container
    ES->>ES: Load config from /opt/so/conf/elasticsearch
    ESState->>Salt: Report state success
```

Sources: [salt/top.sls:45-88](), [setup/so-setup:768-829]()

## Salt Service Management

The Salt minion and master services are managed via systemd:

```mermaid
flowchart TD
    subgraph "Salt Service Management"
        config["Configuration Changes"] --> reload["Systemd Reload"]
        reload --> restart["Service Restart"]
        restart --> verify["Verify Running"]
    end
    
    subgraph "Service Dependencies"
        network["Network Target"] --> saltMinion["Salt Minion"]
        saltMaster["Salt Master"] --> saltMinion
    end
```

Key service management aspects:

- The Salt master service is configured to run on manager nodes
- The Salt minion service runs on all nodes
- Services are managed via systemd
- Configuration changes trigger service restarts
- The minion service is configured with a delay to ensure proper startup

Sources: [salt/salt/service/salt-minion.service.jinja:1-16](), [salt/systemd/reload.sls:1-3](), [salt/salt/master.sls:37-45](), [salt/salt/minion.sls:100-113]()

## Troubleshooting

Common issues with Salt configuration include:

| Issue | Possible Cause | Resolution |
|-------|---------------|------------|
| Minion not connecting to master | Network issues or incorrect configuration | Check firewall rules, verify master configuration |
| Salt state failures | Dependency issues or configuration errors | Check Salt logs, verify state definitions |
| Mine data inconsistency | Corrupted mine data | The checkmine engine will automatically fix most issues |
| Pillar changes not applied | PillarWatch engine not detecting changes | Verify pillar files and engine configuration |

For persistent issues, consult the Salt logs in `/var/log/salt/` on the affected node.

Sources: [salt/salt/engines/master/checkmine.py:12-90](), [salt/salt/engines/master/pillarWatch.py:70-147]()

---

