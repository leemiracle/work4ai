<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 9 Elastic Fleet and Agent Management · fetched 2026-11-19 -->

# Elastic Fleet and Agent Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/artifact_registry.sls](salt/elasticfleet/artifact_registry.sls)
- [salt/elasticfleet/config.sls](salt/elasticfleet/config.sls)
- [salt/elasticfleet/defaults.yaml](salt/elasticfleet/defaults.yaml)
- [salt/elasticfleet/enabled.sls](salt/elasticfleet/enabled.sls)
- [salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json](salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json)
- [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json](salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json)
- [salt/elasticfleet/integration-defaults.map.jinja](salt/elasticfleet/integration-defaults.map.jinja)
- [salt/elasticfleet/soc_elasticfleet.yaml](salt/elasticfleet/soc_elasticfleet.yaml)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-common](salt/elasticfleet/tools/sbin/so-elastic-fleet-common)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update)
- [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy](salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy)
- [salt/elasticsearch/tools/sbin_jinja/so-catrust](salt/elasticsearch/tools/sbin_jinja/so-catrust)
- [salt/kafka/ca.sls](salt/kafka/ca.sls)
- [salt/kafka/tools/sbin_jinja/so-kafka-trust](salt/kafka/tools/sbin_jinja/so-kafka-trust)
- [salt/logstash/defaults.yaml](salt/logstash/defaults.yaml)
- [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja](salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja)
- [salt/logstash/soc_logstash.yaml](salt/logstash/soc_logstash.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset](salt/manager/tools/sbin_jinja/so-elastic-fleet-reset)

</details>



## Purpose and Scope

This document explains the Elastic Fleet and Agent Management components in Security Onion. These components facilitate the deployment, configuration, and management of Elastic Agents across the Security Onion environment. Elastic Fleet enables centralized management of data collection, while Elastic Agents serve as the lightweight data collectors deployed to endpoints.

Sources:
- [salt/elasticfleet/defaults.yaml]()
- [salt/elasticfleet/enabled.sls]()
- [salt/elasticagent/enabled.sls]()

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Fleet Management"
        A["Fleet Server Container<br/>so-elastic-fleet"] --> B["Elasticsearch<br/>so-elasticsearch"]
        C["Package Registry<br/>so-elastic-fleet-package-registry"] --> A
    end
    
    subgraph "Agent Deployment"
        D["Elastic Agent<br/>so-elastic-agent"] --> A
        A --> D
    end
    
    subgraph "Data Flow"
        D --> E["Logstash<br/>so-logstash"]
        E --> B
        B --> F["Kibana<br/>so-kibana"]
    end
    
    subgraph "Configuration Management"
        G["Salt Configuration<br/>elasticfleet/*.sls"] --> A
        G --> D
        H["Integration Packages"] --> C
    end
```

The Elastic Fleet architecture in Security Onion consists of several key components working together to enable effective agent management and data collection.

Sources:
- [salt/elasticfleet/enabled.sls:74-125]()
- [salt/elasticagent/enabled.sls:15-59]()
- [salt/elastic-fleet-package-registry/enabled.sls:15-47]()

## Key Components

### Fleet Server

The Fleet Server is the central management component for Elastic Agents. It handles:
- Agent enrollment and authentication
- Policy distribution to agents
- Agent status monitoring
- Artifact distribution

The Fleet Server runs as a Docker container named `so-elastic-fleet` and communicates with Elasticsearch for storing agent information and configurations.

```mermaid
flowchart LR
    A["Client"] -- "HTTPS:8220" --> B["Fleet Server<br/>so-elastic-fleet"]
    B -- "HTTPS:9200" --> C["Elasticsearch<br/>so-elasticsearch"]
    B -- "Certificate-based auth" --> D["Elastic Agents"]
    E["Salt Configuration"] -- "Configures" --> B
```

Sources:
- [salt/elasticfleet/enabled.sls:74-125]()
- [salt/elasticfleet/config.sls:26-42]()

### Elastic Agent

Elastic Agents are lightweight, unified data collectors deployed across Security Onion nodes. Each agent:
- Collects data from various sources based on its configured integrations
- Securely transmits data to Logstash and Elasticsearch
- Manages its own lifecycle and configuration updates

Agents run in Docker containers and are managed by the Fleet Server.

Sources:
- [salt/elasticagent/enabled.sls:15-59]()
- [salt/elasticagent/files/elastic-agent.yml.jinja]()

### Package Registry

The Package Registry serves as a repository for integration packages that extend agent capabilities. It:
- Stores and serves integration packages
- Enables custom integrations for Security Onion
- Provides a catalog of available data collection methods

```mermaid
flowchart LR
    A["Fleet Server"] -- "Requests packages" --> B["Package Registry<br/>so-elastic-fleet-package-registry"]
    B -- "Provides integration packages" --> A
    A -- "Deploys integrations" --> C["Elastic Agents"]
    D["Custom Integration Files"] -- "Loaded into" --> B
```

Sources:
- [salt/elastic-fleet-package-registry/enabled.sls:15-47]()
- [salt/elasticfleet/config.sls:136-150]()

## Deployment and Configuration

### Fleet Server Configuration

Fleet Server configuration is managed through Salt states and includes:

| Configuration Aspect | Description | Configuration Path |
|---------------------|-------------|-------------------|
| Authentication | Certificate-based authentication with Elasticsearch | `/etc/pki/elasticfleet-server.crt` |
| Network Settings | Host and port bindings for agent communication | Docker port bindings |
| Elasticsearch Connection | Connection parameters for the backend datastore | Environment variables |
| Auto-configuration | Settings for automatic updates of configurations | `config.server.enable_auto_configuration` |

The Fleet Server automatically configures Logstash outputs and server URLs when enabled through the `enable_auto_configuration` setting.

Sources:
- [salt/elasticfleet/enabled.sls:27-45]()
- [salt/elasticfleet/config.sls:1-42]()

### Elastic Agent Configuration

Elastic Agents are configured using a YAML file that defines:

- Data collection inputs (logfile, tcp, udp)
- Output destinations (Elasticsearch)
- Processing pipelines
- Authentication settings

The configuration includes integrations for various data sources such as Zeek logs, Suricata events, and system logs.

Sources:
- [salt/elasticagent/files/elastic-agent.yml.jinja:1-484]()
- [salt/elasticagent/enabled.sls:15-59]()

### Integration Management

Integrations extend agent capabilities for collecting specific types of data. Security Onion includes:

- Base integrations for common data sources (logs, system, network)
- Optional integrations that can be enabled per node
- Custom integrations for Security Onion-specific collectors

Integration configurations are stored in `/opt/so/conf/elastic-fleet/integrations` and are managed through Salt states.

```mermaid
flowchart TB
    A["Integration Configuration<br/>/opt/so/conf/elastic-fleet/integrations"] -- "Applied to" --> B["Fleet Server"]
    B -- "Deploys to" --> C["Elastic Agents"]
    
    D["Optional Integrations<br/>/opt/so/conf/elastic-fleet/integrations-optional"] -- "Selectively enabled" --> B
    
    E["Integration Package Updates<br/>so-elastic-fleet-package-upgrade"] --> F["Package Registry"]
    F -- "Provides packages to" --> B
```

Sources:
- [salt/elasticfleet/config.sls:136-206]()
- [salt/elasticfleet/enabled.sls:127-165]()

## Data Flow

### Data Collection and Processing

```mermaid
flowchart LR
    subgraph "Data Sources"
        A1["Zeek Logs"]
        A2["Suricata Events"]
        A3["System Logs"]
        A4["Windows Events"]
        A5["Custom Sources"]
    end
    
    subgraph "Elastic Agent"
        B["Inputs<br/>(logfile, tcp, udp)"]
        C["Processors<br/>(filter, transform)"]
    end
    
    subgraph "Central Processing"
        D["Logstash<br/>Pipelines"]
        E["Elasticsearch<br/>Ingest Pipelines"]
    end
    
    subgraph "Storage"
        F["Elasticsearch<br/>Indices"]
    end
    
    A1 & A2 & A3 & A4 & A5 --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Elastic Agents collect data from various sources and send it for centralized processing in Logstash and Elasticsearch before storage in appropriate indices.

Sources:
- [salt/elasticagent/files/elastic-agent.yml.jinja:24-483]()
- [salt/logstash/enabled.sls:1-145]()
- [salt/elasticsearch/enabled.sls:1-233]()

### Index Management

Data collected by Elastic Agents is stored in Elasticsearch indices based on data type. Index lifecycle management (ILM) policies automatically handle index rotation, retention, and deletion.

| Index Pattern | Description | ILM Policy |
|---------------|-------------|------------|
| `logs-*-so*` | General logs from agents | so-common-logs |
| `logs-elastic_agent-*` | Agent operational logs | so-logs-elastic_agent-logs |
| `logs-import-so*` | Imported data logs | so-import-logs |
| `logs-kratos-so*` | Authentication logs | so-kratos-logs |

Sources:
- [salt/elasticsearch/defaults.yaml:131-1301]()
- [salt/elasticsearch/soc_elasticsearch.yaml]()

## Management Operations

### Agent Registration and Enrollment

New agents are enrolled with the Fleet Server through a token-based authentication process. The Fleet Server validates the agent identity and assigns appropriate policies.

```mermaid
sequenceDiagram
    participant A as "New Elastic Agent"
    participant B as "Fleet Server"
    participant C as "Elasticsearch"
    
    A->>B: Enrollment Request (with token)
    B->>C: Validate Token
    C->>B: Token Valid
    B->>A: Enrollment Successful
    B->>A: Send Agent Policy
    A->>B: Send Status & Data
```

Sources:
- [salt/elasticfleet/enabled.sls:73-125]()
- [salt/elasticfleet/enabled.sls:143-146]()

### Agent Updates and Upgrades

The system includes mechanisms for keeping Elastic Agents up to date:

1. `so-elastic-agent-grid-upgrade` - Upgrades all agents in the grid
2. `so-elastic-fleet-package-upgrade` - Updates integration packages
3. Automatic artifact synchronization to Fleet Nodes

Sources:
- [salt/elasticfleet/enabled.sls:143-157]()
- [salt/elasticfleet/enabled.sls:65-71]()

### Fleet Server URL Management

The system automatically configures Fleet Server URLs based on node settings. The `so-elastic-fleet-artifacts-url-update` script ensures that agent artifact URLs are properly configured.

This includes:
- Default URLs for the local Fleet Server
- URLs for additional Fleet Servers in the environment
- URLs for Elastic artifact downloads

Sources:
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-artifacts-url-update:1-91]()

## Integration with Security Onion Components

Elastic Fleet and Agent Management integrates with other Security Onion components:

```mermaid
flowchart TB
    A["Elastic Fleet<br/>Management"] --- B["Elasticsearch<br/>Data Storage"]
    A --- C["Kibana<br/>Visualization"]
    A --- D["Logstash<br/>Data Processing"]
    
    E["Elastic Agents"] --- F["Zeek<br/>Network Monitoring"]
    E --- G["Suricata<br/>Intrusion Detection"]
    E --- H["System Logs"]
    E --- I["Strelka<br/>File Analysis"]
    
    E --- A
```

The integration enables comprehensive data collection from Security Onion's various security tools and centralizes management of the collection process.

Sources:
- [salt/elasticsearch/enabled.sls:1-233]()
- [salt/logstash/enabled.sls:1-145]()
- [salt/kibana/enabled.sls:1-68]()
- [salt/elasticagent/files/elastic-agent.yml.jinja:24-483]()

## Configuring Optional Integrations

Security Onion supports optional integrations that can be enabled selectively per node. These include specialized data collectors like Kismet and Sublime Platform.

```mermaid
flowchart LR
    A["elasticfleet.optional_integrations<br/>Configuration"] --> B["Integration Loader<br/>so-elastic-fleet-optional-integrations-load"]
    B --> C["Node-specific<br/>Integration Files"]
    C --> D["Fleet Server<br/>Integration Deployment"]
    D --> E["Elastic Agents"]
```

To enable optional integrations:

1. Configure enabled nodes in the `elasticfleet.optional_integrations` settings
2. Provide necessary API keys and connection parameters
3. Run or wait for the integration loader to apply changes

Sources:
- [salt/elasticfleet/defaults.yaml:50-61]()
- [salt/elasticfleet/config.sls:160-199]()
- [salt/elasticfleet/enabled.sls:154-156]()

## Advanced Configuration: Defend Filters

Security Onion includes capabilities for managing Elastic Defend filters through the Elastic Fleet system. This feature allows for:

- Automated management of event filters
- Custom filter definitions
- Scheduled updates of filters

When enabled, the system automatically synchronizes filter configurations with Elastic Defend policies.

Sources:
- [salt/elasticfleet/config.sls:120-134]()
- [salt/elasticfleet/enabled.sls:158-165]()

## Conclusion

Elastic Fleet and Agent Management provides a robust framework for deploying, configuring, and managing data collection across Security Onion deployments. The system integrates directly with Security Onion's monitoring capabilities and enables efficient centralized management of the entire data collection infrastructure.

For more information about specific components:
- For Elasticsearch configuration, see [Elasticsearch Stack](#5)
- For agent deployment details, see [Agent Deployment](#8.2)

---

