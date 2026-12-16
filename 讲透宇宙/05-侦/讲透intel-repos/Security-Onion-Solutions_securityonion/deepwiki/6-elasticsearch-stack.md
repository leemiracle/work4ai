<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 6 Elasticsearch Stack · fetched 2026-11-19 -->

# Elasticsearch Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)
- [salt/redis/init.sls](salt/redis/init.sls)

</details>



The Elasticsearch Stack in Security Onion provides centralized storage, analysis, and visualization of security data. This document covers the architecture, configuration, and management of the Elasticsearch, Logstash, and Kibana (ELK) components that form the core data platform of Security Onion.

## Overview

The Elasticsearch Stack provides centralized storage, indexing, and search capabilities for Security Onion. It consists of three primary components: Elasticsearch (storage and search engine), Logstash (data processing pipeline), and Kibana (visualization interface). Data flows from collection sources through Logstash pipelines into Elasticsearch indices, where it is made available for search, analysis, and visualization.

The stack operates as Docker containers managed by Salt states, with configuration controlled through a hierarchical merge of defaults, global settings, and node-specific overrides.

```mermaid
flowchart TB
    subgraph DataPipeline["Data Pipeline Layer"]
        Redis["Redis Queue"]
        Kafka["Kafka Queue"]
        Logstash["so-logstash container"]
    end
    
    subgraph Storage["Storage & Search Layer"]
        ES["so-elasticsearch container"]
        ILM["Index Lifecycle Management"]
        Templates["Index Templates"]
    end
    
    subgraph Presentation["Presentation Layer"]
        Kibana["so-kibana container"]
        SOC["SOC Console"]
    end
    
    subgraph Detection["Detection Layer"]
        ElastAlert["so-elastalert container"]
    end
    
    Redis --> Logstash
    Kafka --> Logstash
    Logstash -->|"Ingest Pipelines"| ES
    ES --> ILM
    Templates --> ES
    ES --> Kibana
    ES --> SOC
    ES --> ElastAlert
```

Sources: [salt/elasticsearch/defaults.yaml:1-3](), [salt/elasticsearch/init.sls:23-27](), [salt/logstash/init.sls:28-32](), [salt/kibana/init.sls:9-16]()

## Component Architecture

The Elasticsearch Stack is deployed as Docker containers managed by Salt states. Each component has specific roles and configurations.

```mermaid
flowchart TB
    subgraph "Salt Configuration"
        SC["Salt States"]
    end
    
    subgraph "Elasticsearch"
        ES["Elasticsearch Container"]
        IDX["Index Management"]
        ILM["Index Lifecycle Management"]
        SEARCH["Search"]
        INGEST["Ingest Pipelines"]
    end
    
    subgraph "Logstash"
        LS["Logstash Container"]
        INPUTS["Input Plugins"]
        FILTERS["Filter Plugins"]
        OUTPUTS["Output Plugins"]
    end
    
    subgraph "Kibana"
        KB["Kibana Container"]
        DASH["Dashboards"]
        VIZ["Visualizations"]
        DISC["Discover"]
        SEC["Security Solution"]
    end
    
    SC --> ES
    SC --> LS
    SC --> KB
    
    INPUTS --> FILTERS
    FILTERS --> OUTPUTS
    OUTPUTS --> ES
    
    ES --> KB
    IDX --> ILM
    ES --> INGEST
    
    KB --> DASH
    KB --> VIZ
    KB --> DISC
    KB --> SEC
```

Sources: `salt/elasticsearch/init.sls`, `salt/logstash/init.sls`, `salt/kibana/init.sls`

## Elasticsearch Configuration

Elasticsearch is the core data storage and search component. It manages indices, handles data retention, and processes queries from other components.

### Basic Configuration

Elasticsearch configuration flows through a multi-stage merge process defined in [salt/elasticsearch/config.map.jinja](). The process combines:

1. **Base defaults** from [salt/elasticsearch/defaults.yaml]()
2. **Global overrides** from pillar data
3. **Node-specific configuration** based on node role
4. **Runtime discovery** settings for cluster formation

Key configuration settings:

| Setting | Description | Default | Reference |
|---------|-------------|---------|-----------|
| `enabled` | Enables/disables Elasticsearch | `false` | [salt/elasticsearch/defaults.yaml:2]() |
| `version` | Elasticsearch version | `9.0.8` | [salt/elasticsearch/defaults.yaml:3]() |
| `index_clean` | Enable disk-based index cleanup | `true` | [salt/elasticsearch/defaults.yaml:4]() |
| `esheap` | JVM heap size allocation | Calculated from node resources | [salt/elasticsearch/enabled.sls:47]() |
| `config.network.host` | Network binding address | `0.0.0.0` | [salt/elasticsearch/defaults.yaml:27]() |
| `config.transport.publish_port` | Transport layer port | `9300` | [salt/elasticsearch/defaults.yaml:35]() |

The `ELASTICSEARCHMERGED` variable in [salt/elasticsearch/config.map.jinja:52]() represents the final merged configuration used for container deployment.

Sources: [salt/elasticsearch/defaults.yaml:1-36](), [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/enabled.sls:23-101]()

### Index Management

Index management in Security Onion uses a template system defined in [salt/elasticsearch/defaults.yaml:62-1456](). Each index configuration consists of:

- **index_template**: Defines index patterns, component templates, and base settings
- **policy**: Defines ILM phases (hot, warm, cold, delete)
- **index_sorting**: Optional field-based index sorting

The [salt/elasticsearch/template.map.jinja]() file processes these configurations to generate final index templates and ILM policies loaded via [so-elasticsearch-templates-load]() and [so-elasticsearch-ilm-policy-load]().

#### Index Template Generation Workflow

```mermaid
flowchart TD
    Defaults["salt/elasticsearch/defaults.yaml<br/>index_settings section"]
    GlobalOverrides["Pillar: elasticsearch.index_settings<br/>global_overrides"]
    IndexOverrides["Pillar: index-specific<br/>overrides"]
    
    TemplateJinja["salt/elasticsearch/template.map.jinja<br/>ES_INDEX_SETTINGS variable"]
    
    ComponentTemplates["salt/elasticsearch/templates/component/<br/>ECS mappings"]
    BaseTemplate["salt/elasticsearch/base-template.json.jinja"]
    
    GeneratedTemplates["/opt/so/conf/elasticsearch/templates/index/<br/>*-template.json"]
    
    LoadScript["so-elasticsearch-templates-load"]
    ESCluster["Elasticsearch Cluster<br/>Index Templates API"]
    
    Defaults --> TemplateJinja
    GlobalOverrides --> TemplateJinja
    IndexOverrides --> TemplateJinja
    
    TemplateJinja --> GeneratedTemplates
    BaseTemplate --> GeneratedTemplates
    ComponentTemplates --> ESCluster
    GeneratedTemplates --> LoadScript
    LoadScript --> ESCluster
```

#### Key Index Types

| Index Name | Pattern | Purpose | Reference |
|------------|---------|---------|-----------|
| `so-common` | `logs-*-so*` | General log data from Elastic Agents | [salt/elasticsearch/defaults.yaml:149-265]() |
| `so-logs` | `logs-*-*` | Fleet-managed log streams | [salt/elasticsearch/defaults.yaml:1070-1149]() |
| `so-case` | `so-case*` | Case management data | [salt/elasticsearch/defaults.yaml:111-148]() |
| `so-detection` | `so-detection*` | Detection rule metadata | [salt/elasticsearch/defaults.yaml:266-303]() |
| `so-endgame` | `endgame*` | Endpoint security data | [salt/elasticsearch/defaults.yaml:397-509]() |
| `so-import` | `logs-import-so*` | Imported PCAP/log data | [salt/elasticsearch/defaults.yaml:617-730]() |

Sources: [salt/elasticsearch/defaults.yaml:62-1456](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/enabled.sls:108-133]()

### Index Lifecycle Management (ILM)

ILM policies control index lifecycle phases and are defined in the `policy` section of each index configuration. The [salt/elasticsearch/template.map.jinja:66-112]() file processes these policies, applying advanced actions like shrink and forcemerge based on configuration.

#### Default ILM Configuration (global_overrides)

The `global_overrides` policy in [salt/elasticsearch/defaults.yaml:71-110]() defines default phase timings applied to all indices unless overridden:

| Phase | Min Age | Actions | Reference |
|-------|---------|---------|-----------|
| **Hot** | `0ms` | `set_priority: 100`, `rollover` (30d or 50GB) | [salt/elasticsearch/defaults.yaml:84-96]() |
| **Warm** | `30d` | `set_priority: 50` | [salt/elasticsearch/defaults.yaml:98-110]() |
| **Cold** | `60d` | `set_priority: 0`, `allocate` | [salt/elasticsearch/defaults.yaml:73-79]() |
| **Delete** | `365d` | `delete` | [salt/elasticsearch/defaults.yaml:80-83]() |

#### Advanced ILM Actions

The template processor in [salt/elasticsearch/template.map.jinja:66-112]() enables advanced actions:

**Shrink Action** (reduce shard count):
- **Method**: `COUNT` or `SIZE` (configured via `shrink.method`)
- **COUNT mode**: Shrinks to specified `number_of_shards`
- **SIZE mode**: Shrinks shards to `max_primary_shard_size`
- Processing logic: [salt/elasticsearch/template.map.jinja:78-95]()

**Forcemerge Action** (segment optimization):
- **max_num_segments**: Target segment count per shard
- **index_codec**: Optional `best_compression` for higher compression ratio
- Processing logic: [salt/elasticsearch/template.map.jinja:98-108]()

#### ILM Policy Loading

ILM policies are loaded via [salt/elasticsearch/enabled.sls:166-174]():

```yaml
so-elasticsearch-ilm-policy-load:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-ilm-policy-load
    - require:
      - docker_container: so-elasticsearch
```

The script reads policy definitions from [/opt/so/conf/elasticsearch/templates/index/]() and loads them using the Elasticsearch ILM API.

Sources: [salt/elasticsearch/defaults.yaml:62-110](), [salt/elasticsearch/template.map.jinja:66-112](), [salt/elasticsearch/enabled.sls:166-174](), [salt/elasticsearch/soc_elasticsearch.yaml:115-260]()

### Security Configuration

Elasticsearch implements comprehensive security through X-Pack Security features configured in [salt/elasticsearch/defaults.yaml:36-61](). Security is enforced at both transport and HTTP layers.

#### TLS/SSL Configuration

```mermaid
flowchart TD
    CA["/etc/pki/ca.crt<br/>Internal CA"]
    
    ESCert["/etc/pki/elasticsearch.crt"]
    ESKey["/etc/pki/elasticsearch.key"]
    ESP12["/etc/pki/elasticsearch.p12<br/>PKCS#12 keystore"]
    
    TransportSSL["xpack.security.transport.ssl<br/>Node-to-node encryption"]
    HTTPSSL["xpack.security.http.ssl<br/>Client API encryption"]
    
    ESContainer["so-elasticsearch container"]
    
    CA --> ESCert
    CA --> TransportSSL
    CA --> HTTPSSL
    
    ESCert --> TransportSSL
    ESKey --> TransportSSL
    ESCert --> HTTPSSL
    ESKey --> HTTPSSL
    ESP12 --> ESContainer
    
    TransportSSL --> ESContainer
    HTTPSSL --> ESContainer
```

Certificate paths are mounted into the container in [salt/elasticsearch/enabled.sls:66-70]():

```yaml
binds:
  - /etc/pki/tls/certs/intca.crt:/usr/share/elasticsearch/config/ca.crt:ro
  - /etc/pki/elasticsearch.crt:/usr/share/elasticsearch/config/elasticsearch.crt:ro
  - /etc/pki/elasticsearch.key:/usr/share/elasticsearch/config/elasticsearch.key:ro
  - /etc/pki/elasticsearch.p12:/usr/share/elasticsearch/config/elasticsearch.p12:ro
```

#### X-Pack Security Settings

| Setting | Value | Purpose | Reference |
|---------|-------|---------|-----------|
| `xpack.security.enabled` | `true` | Enable X-Pack Security | [salt/elasticsearch/defaults.yaml:45]() |
| `xpack.security.http.ssl.enabled` | `true` | Require HTTPS for API | [salt/elasticsearch/defaults.yaml:52]() |
| `xpack.security.http.ssl.client_authentication` | `none` | Optional client cert auth | [salt/elasticsearch/defaults.yaml:51]() |
| `xpack.security.transport.ssl.enabled` | `true` | Encrypt inter-node traffic | [salt/elasticsearch/defaults.yaml:59]() |
| `xpack.security.transport.ssl.verification_mode` | `none` | Trust all cluster certs | [salt/elasticsearch/defaults.yaml:61]() |

#### Authentication and Authorization

User authentication is managed through file-based realms configured in:
- `/usr/share/elasticsearch/config/users` - User definitions
- `/usr/share/elasticsearch/config/users_roles` - Role mappings

These files are mounted as read-only volumes in [salt/elasticsearch/enabled.sls:71-72]().

Sources: [salt/elasticsearch/defaults.yaml:36-61](), [salt/elasticsearch/enabled.sls:66-72](), [salt/ssl/init.sls]()

## Logstash Configuration

Logstash provides the data processing pipeline layer, transforming raw security data into structured, enriched events before indexing. The pipeline architecture varies based on deployment role and configured queue system (Redis vs Kafka).

### Pipeline Architecture

The [salt/logstash/map.jinja]() file determines which pipelines are assigned to each node role. Pipeline assignment is controlled by `LOGSTASH_MERGED.assigned_pipelines.roles[GLOBALS.role]` and pipeline definitions are stored in `LOGSTASH_MERGED.defined_pipelines[pipeline_name]`.

#### Pipeline Assignment by Role

```mermaid
flowchart TD
    subgraph Manager["Manager/Standalone Node"]
        ManagerPipelines["Assigned Pipelines:<br/>- manager"]
        ManagerConfigs["so/9998_output_elasticsearch.conf.jinja<br/>so/9999_output_redis.conf.jinja<br/>OR so/0800_input_kafka.conf.jinja"]
    end
    
    subgraph Search["Search Node"]
        SearchPipelines["Assigned Pipelines:<br/>- search"]
        SearchConfigs["so/0900_input_redis.conf.jinja<br/>OR so/0800_input_kafka.conf.jinja<br/>so/9998_output_elasticsearch.conf.jinja"]
    end
    
    subgraph Fleet["Fleet/Receiver Node"]
        FleetPipelines["Assigned Pipelines:<br/>- receiver"]
        FleetConfigs["so/0010_input_beats.conf.jinja<br/>so/0011_input_elasticagent.conf.jinja<br/>so/9998_output_elasticsearch.conf.jinja"]
    end
    
    RedisKafka["Redis or Kafka?"]
    
    RedisKafka -->|Redis| ManagerConfigs
    RedisKafka -->|Kafka| ManagerConfigs
    RedisKafka -->|Redis| SearchConfigs
    RedisKafka -->|Kafka| SearchConfigs
```

#### Pipeline Configuration Files

Logstash pipeline files are synchronized from Salt to [/opt/so/conf/logstash/pipelines/]() and loaded based on role. Key pipeline types:

| Pipeline Type | File Pattern | Purpose | Reference |
|--------------|--------------|---------|-----------|
| Input (Beats) | `so/0010_input_beats.conf.jinja` | Receive data from Filebeat | Deployed on manager/receiver |
| Input (Elastic Agent) | `so/0011_input_elasticagent.conf.jinja` | Receive data from Elastic Agents | Deployed on manager/fleet/receiver |
| Input (Redis) | `so/0900_input_redis.conf.jinja` | Pull from Redis queue | Deployed on search nodes |
| Input (Kafka) | `so/0800_input_kafka.conf.jinja` | Pull from Kafka topics | Added when `GLOBALS.pipeline == 'KAFKA'` |
| Output (Elasticsearch) | `so/9998_output_elasticsearch.conf.jinja` | Send to Elasticsearch | All nodes with Logstash |
| Output (Redis) | `so/9999_output_redis.conf.jinja` | Push to Redis queue | Manager nodes (Redis mode) |

#### Redis vs Kafka Pipeline Selection

The [salt/logstash/map.jinja:34-54]() logic dynamically adjusts pipelines based on `GLOBALS.pipeline`:

```jinja
{% if GLOBALS.pipeline == 'KAFKA' %}
{%   if 'so/0900_input_redis.conf.jinja' in LOGSTASH_MERGED.defined_pipelines.search %}
{%     do LOGSTASH_MERGED.defined_pipelines.search.remove('so/0900_input_redis.conf.jinja') %}
{%   endif %}
{%   if 'so/0800_input_kafka.conf.jinja' not in LOGSTASH_MERGED.defined_pipelines.search %}
{%     do LOGSTASH_MERGED.defined_pipelines.search.append('so/0800_input_kafka.conf.jinja') %}
{%   endif %}
```

When Kafka is enabled:
- Manager nodes may have Logstash disabled unless explicitly configured
- Search nodes consume from Kafka topics instead of Redis
- Kafka client certificates are required ([salt/logstash/enabled.sls:84-86]())

Sources: [salt/logstash/map.jinja:1-55](), [salt/logstash/init.sls:1-14](), [salt/logstash/enabled.sls:1-157]()

### Container Deployment

The Logstash container is deployed via [salt/logstash/enabled.sls:28-99]() with role-specific configurations:

```yaml
so-logstash:
  docker_container.running:
    - image: {{ GLOBALS.registry_host }}:5000/{{ GLOBALS.image_repo }}/so-logstash:{{ GLOBALS.so_version }}
    - hostname: so-logstash
    - networks:
      - sobridge:
        - ipv4_address: {{ DOCKER.containers['so-logstash'].ip }}
    - environment:
      - LS_JAVA_OPTS=-Xms{{ lsheap }} -Xmx{{ lsheap }}
    - binds:
      - /opt/so/conf/logstash/pipelines:/usr/share/logstash/pipelines:ro
      - /opt/so/conf/elasticsearch/templates/:/templates/:ro
```

#### Volume Mounts by Role

| Volume | Purpose | Mounted On |
|--------|---------|------------|
| `/opt/so/conf/logstash/pipelines` | Pipeline configuration files | All nodes |
| `/opt/so/conf/elasticsearch/templates/` | Index templates for output | All nodes |
| `/etc/pki/filebeat.crt`, `/etc/pki/filebeat.p8` | Beats input SSL | Manager/receiver nodes |
| `/etc/pki/elasticfleet-logstash.crt/key` | Elastic Agent input SSL | Manager/fleet/receiver nodes |
| `/etc/pki/kafka-logstash.p12` | Kafka client auth | Kafka-enabled nodes |
| `/opt/so/conf/ca/cacerts` | Java truststore | Non-receiver/fleet nodes |

See [salt/logstash/enabled.sls:59-98]() for complete mount configuration.

### Security Configuration

Logstash secures communications using multiple certificates based on input/output types:

#### Beats Input Certificates

For receiving data from Filebeat, Logstash uses certificates generated with the `filebeat` signing policy. The private key is converted to PKCS#8 format for use with the Beats input plugin:

```yaml
# Certificate mounted as:
- /etc/pki/filebeat.crt:/usr/share/logstash/filebeat.crt:ro
- /etc/pki/filebeat.p8:/usr/share/logstash/filebeat.key:ro
```

Reference: [salt/logstash/enabled.sls:76-77]()

#### Elastic Agent Input Certificates

For Elastic Agent connections, separate certificates are used:
- `elasticfleet-logstash.crt/key` - Main Elastic Agent input
- `elasticfleet-lumberjack.crt/key` - Lumberjack protocol input

Reference: [salt/logstash/enabled.sls:71-74]()

#### Kafka Authentication (when enabled)

When using Kafka as the pipeline queue:
```yaml
- /etc/pki/kafka-logstash.p12:/usr/share/logstash/kafka-logstash.p12:ro
- /opt/so/conf/kafka/kafka-truststore.jks:/etc/pki/kafka-truststore.jks:ro
```

The PKCS#12 keystore contains client certificate and key for mutual TLS authentication with Kafka brokers.

Reference: [salt/logstash/enabled.sls:84-86]()

Sources: [salt/logstash/enabled.sls:28-99](), [salt/logstash/enabled.sls:59-98]()

## Kibana Configuration

Kibana provides the web-based interface for querying and visualizing Elasticsearch data. In Security Onion, Kibana is primarily accessed through the SOC Console, but it also provides backend services for Fleet Server and Security Solution features.

### Deployment Architecture

Kibana is deployed as the `so-kibana` container via [salt/kibana/init.sls:8-16]():

```sls
include:
{% if KIBANAMERGED.enabled %}
  - kibana.enabled
  - kibana.so_config_load
  - kibana.so_securitySolution_load
  - kibana.so_dashboard_load
{% else %}
  - kibana.disabled
{% endif %}
```

The deployment includes:
- **kibana.enabled**: Core Kibana container deployment
- **kibana.so_config_load**: Security Onion-specific configuration
- **kibana.so_securitySolution_load**: Security Solution feature enablement
- **kibana.so_dashboard_load**: Pre-built dashboard installation

### Integration with SOC Console

While Kibana provides visualization capabilities, Security Onion uses the SOC Console as the primary user interface. The relationship is:

```mermaid
flowchart TD
    Users["Security Analysts"]
    
    SOC["SOC Web Console<br/>so-soc container<br/>Port 443"]
    Kibana["Kibana<br/>so-kibana container<br/>Port 5601"]
    FleetAPI["Fleet Server API<br/>Agent Management"]
    
    ES["Elasticsearch<br/>so-elasticsearch<br/>Port 9200"]
    
    Users -->|"HTTPS"| SOC
    SOC -->|"API Proxy"| Kibana
    SOC -->|"Direct Queries"| ES
    Kibana -->|"Fleet API"| FleetAPI
    Kibana -->|"Search/Aggregate"| ES
    FleetAPI -.->|"Stored in"| ES
```

Key integration points:
- SOC proxies specific Kibana API endpoints for dashboards and saved objects
- Fleet Server agent management APIs are exposed through Kibana
- Kibana Security Solution features are used for detection rules
- Direct Elasticsearch queries bypass Kibana for performance

Sources: [salt/kibana/init.sls:1-17]()

## Ingest Pipelines

Elasticsearch ingest pipelines provide document-level processing before indexing. Security Onion uses ingest pipelines for field normalization, enrichment, and data transformation.

### Pipeline Management

Ingest pipelines are managed through [salt/elasticsearch/enabled.sls:189-194]():

```sls
so-elasticsearch-pipelines:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-pipelines {{ GLOBALS.hostname }}
    - require:
      - docker_container: so-elasticsearch
```

Pipeline definitions are stored in [salt/elasticsearch/files/ingest/]() and loaded into Elasticsearch using the Ingest API.

### Custom Pipeline Support

Custom ingest pipelines can be defined in pillar data under `elasticsearch.pipelines`. Each pipeline consists of:

```yaml
elasticsearch:
  pipelines:
    custom001:
      description: "Custom pipeline description"
      processors: |
        [
          { "set": { "field": "custom.field", "value": "custom_value" } }
        ]
```

Configuration options are documented in [salt/elasticsearch/soc_elasticsearch.yaml:66-86]().

### Example: Agent Monitor Pipeline

The `elasticagent.monitor` pipeline processes agent health monitoring logs:

**Pipeline definition** ([salt/elasticsearch/files/ingest/elasticagent.monitor]()):
```json
{
  "processors": [
    { "set": { "field": "event.dataset", "value": "gridmetrics.agents" } },
    { "set": { "field": "event.module", "value": "gridmetrics" } },
    { "remove": { "field": ["host", "elastic_agent", "agent"] } },
    { "json": { "field": "message", "add_to_root": true } }
  ]
}
```

**Associated component template** ([salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json]()):
```json
{
  "template": {
    "mappings": {
      "properties": {
        "agent": {
          "properties": {
            "hostname": { "type": "keyword" },
            "status": { "type": "keyword" },
            "offline_duration_hours": { "type": "integer" }
          }
        }
      }
    }
  }
}
```

This pipeline is used by the agent monitoring system configured in [salt/manager/defaults.yaml:8-16]().

Sources: [salt/elasticsearch/enabled.sls:189-194](), [salt/elasticsearch/files/ingest/elasticagent.monitor](), [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](), [salt/elasticsearch/soc_elasticsearch.yaml:66-86]()

## Cluster Configuration

Elasticsearch operates as a distributed cluster, with node discovery and role assignment managed through Salt configuration.

### Node Discovery

The [salt/elasticsearch/config.map.jinja:11-43]() logic builds a list of seed hosts for cluster formation:

```jinja
{% set ELASTICSEARCH_SEED_HOSTS = [] %}
{% set node_data = salt['pillar.get']('elasticsearch:nodes', {}) %}
{% for node_type, node_details in node_data.items() | sort %}
{%   if node_type != 'heavynode' %}
{%     for hostname in node_data[node_type].keys() %}
{%       do ELASTICSEARCH_SEED_HOSTS.append({hostname:node_details[hostname].ip}) %}
{%     endfor %}
{%   endif %}
{% endfor %}
```

Heavy nodes are excluded from the seed host list as they run single-node clusters. For multi-node deployments, the seed hosts are added to the `discovery.seed_hosts` configuration.

### Node Roles

Elasticsearch node roles are defined in [salt/elasticsearch/defaults.yaml:656-676]() under the `so_roles` section and applied per node type:

```yaml
so_roles:
  so-manager:
    config:
      node:
        roles: ["data", "ingest", "master", "ml", "remote_cluster_client", "transform"]
  so-searchnode:
    config:
      node:
        roles: ["data", "ingest", "remote_cluster_client"]
```

The final role assignment happens in [salt/elasticsearch/config.map.jinja:63]():
```jinja
{% do ELASTICSEARCHMERGED.config.node.update({'roles': ELASTICSEARCHMERGED.so_roles[GLOBALS.role].config.node.roles}) %}
```

#### Node Role Definitions

| Node Type | Roles | Purpose | Reference |
|-----------|-------|---------|-----------|
| `so-manager` | `data, ingest, master, ml, remote_cluster_client, transform` | Full-featured master node | [salt/elasticsearch/defaults.yaml:657-660]() |
| `so-searchnode` | `data, ingest, remote_cluster_client` | Data storage and search | [salt/elasticsearch/defaults.yaml:668-671]() |
| `so-standalone` | `data, ingest, master, ml, remote_cluster_client, transform` | Single-node deployment | [salt/elasticsearch/defaults.yaml:661-664]() |
| `so-heavynode` | `data, ingest, master, ml, remote_cluster_client, transform` | Combined sensor+search | [salt/elasticsearch/defaults.yaml:665-667]() |

### Cluster Name and Hostname

Each node's cluster name and hostname are dynamically set in [salt/elasticsearch/config.map.jinja:48-50]():

```jinja
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.node.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.cluster.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.transport.update({'publish_host': GLOBALS.hostname}) %}
```

This ensures proper node identification in distributed deployments with multiple Elasticsearch instances.

Sources: [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/defaults.yaml:656-676]()

## Data Retention and Storage Management

### Disk Space Management

Elasticsearch monitors disk usage and takes protective actions based on configurable thresholds defined in [salt/elasticsearch/defaults.yaml:10-18]():

```yaml
cluster:
  routing:
    allocation:
      disk:
        threshold_enabled: true
        watermark:
          flood_stage: 90%
          high: 85%
          low: 80%
```

| Threshold | Default | Action | Configuration Key |
|-----------|---------|--------|-------------------|
| Low Watermark | 80% | Warning, no action | `cluster.routing.allocation.disk.watermark.low` |
| High Watermark | 85% | No new shards allocated to node | `cluster.routing.allocation.disk.watermark.high` |
| Flood Stage | 90% | Block writes to indices on node | `cluster.routing.allocation.disk.watermark.flood_stage` |

These settings are configurable via SOC UI under Elasticsearch cluster configuration ([salt/elasticsearch/soc_elasticsearch.yaml:37-52]()).

Sources: [salt/elasticsearch/defaults.yaml:10-18](), [salt/elasticsearch/soc_elasticsearch.yaml:37-52]()

### Index Cleanup

The `index_clean` setting ([salt/elasticsearch/defaults.yaml:4]()) enables disk-based index cleanup in addition to ILM-based deletion. This is particularly important for standalone, evaluation, and heavy node deployments where disk space is limited.

#### Cleanup Process

The cleanup runs via cron on applicable nodes ([salt/elasticsearch/enabled.sls:208-226]()):

```sls
{% if grains.role in ['so-eval', 'so-standalone', 'so-heavynode'] %}
{%   if ELASTICSEARCHMERGED.index_clean %}
so-elasticsearch-indices-delete:
  cron.present:
    - name: /usr/sbin/so-elasticsearch-indices-delete > /opt/so/log/elasticsearch/cron-elasticsearch-indices-delete.log 2>&1
    - identifier: so-elasticsearch-indices-delete
    - minute: '*/5'
```

The `so-elasticsearch-indices-delete` script runs every 5 minutes and:
1. Checks cluster disk usage against configured retention percentage
2. Identifies indices eligible for deletion based on age
3. Deletes oldest indices first when disk usage exceeds retention threshold
4. Respects ILM delete phase settings as minimum retention

#### Configuration

Cleanup behavior is controlled by:

| Setting | Purpose | Reference |
|---------|---------|-----------|
| `elasticsearch.index_clean` | Enable/disable disk-based cleanup | [salt/elasticsearch/defaults.yaml:4]() |
| `elasticsearch.retention.retention_pct` | Target disk usage percentage for multi-node | [salt/elasticsearch/soc_elasticsearch.yaml:18-22]() |
| ILM `delete.min_age` | Minimum retention period per index | [salt/elasticsearch/defaults.yaml:80-83]() |

**Note**: Managed clusters (manager + search nodes) use only ILM policies. Index cleanup by disk is disabled ([salt/elasticsearch/enabled.sls:205-207]()).

Sources: [salt/elasticsearch/defaults.yaml:4](), [salt/elasticsearch/enabled.sls:205-226](), [salt/elasticsearch/soc_elasticsearch.yaml:14-22]()

## Integration with Fleet and Managed Integrations

Security Onion dynamically extends Elasticsearch configuration based on Fleet-managed integrations. This allows the system to automatically adapt index templates and ILM policies for newly installed integration packages.

### Dynamic Integration Index Generation

The [salt/elasticfleet/integration-defaults.map.jinja]() file (referenced by [salt/elasticsearch/template.map.jinja:18-26]()) generates index configurations for Fleet integrations:

```jinja
{% if salt['file.file_exists']('/opt/so/state/esfleet_package_components.json') %}
{%   from 'elasticfleet/integration-defaults.map.jinja' import ADDON_INTEGRATION_DEFAULTS %}
{%   for index, settings in ADDON_INTEGRATION_DEFAULTS.items() %}
{%     do ES_INDEX_SETTINGS_ORIG.update({index: settings}) %}
{%   endfor %}
{% endif %}
```

This process reads metadata from:
- `/opt/so/state/esfleet_package_components.json` - Component template mappings
- `/opt/so/state/esfleet_component_templates.json` - Template definitions

These files are populated by the Fleet package registry when integrations are installed.

### Managed Integration UI Configuration

The `manager.managed_integrations` pillar setting ([salt/manager/soc_manager.yaml:81-87]()) controls which integrations appear in the SOC configuration interface:

```yaml
manager:
  managed_integrations:
    description: List of integrations to add into SOC config UI. Enter the full or partial integration name.
    forcedType: "[]string"
    multiline: True
    global: True
```

The [salt/manager/managed_soc_annotations.sls]() state dynamically updates:
1. `salt/elasticsearch/soc_elasticsearch.yaml` - Adds UI metadata for matched integrations
2. `salt/elasticsearch/defaults.yaml` - Adds default configuration for "Revert to default" functionality

This allows administrators to configure index settings and ILM policies for custom integrations through the SOC interface without manually editing configuration files.

### Example: Endpoint Metrics Index

Fleet-managed Elastic Defend endpoints generate metrics stored in the `so-metrics-endpoint.metadata` index:

**Index Configuration** ([salt/elasticsearch/defaults.yaml]() - dynamically added):
```yaml
so-metrics-endpoint_x_metadata:
  index_template:
    index_patterns:
    - metrics-endpoint.metadata-*
    composed_of:
    - endpoint-metadata-mappings
    - common-settings
```

**UI Configuration** ([salt/elasticsearch/soc_elasticsearch.yaml:582-584]()):
```yaml
so-metrics-endpoint_x_metadata: *indexSettings
```

This configuration is generated when the Elastic Defend integration is installed and `endpoint` is listed in `manager.managed_integrations`.

Sources: [salt/elasticsearch/template.map.jinja:18-26](), [salt/manager/managed_soc_annotations.sls:1-55](), [salt/manager/soc_manager.yaml:81-87](), [salt/manager/defaults.yaml:1-17]()

## Complete Data Flow Architecture

This diagram shows the complete flow of security data through the Elasticsearch Stack, including all processing stages and component interactions:

```mermaid
flowchart TD
    subgraph Sources["Data Collection Sources"]
        Zeek["Zeek NSM<br/>zeek.log"]
        Suricata["Suricata IDS<br/>eve.json"]
        Filebeat["Filebeat<br/>System Logs"]
        Agents["Elastic Agents<br/>Endpoint Data"]
    end
    
    subgraph Queue["Queue Layer - Redis or Kafka"]
        Redis["so-redis container<br/>Lists: suricata, zeek"]
        Kafka["Kafka Brokers<br/>Topics: suricata, zeek"]
    end
    
    subgraph Pipeline["Logstash Processing"]
        LSInput["Input Plugins<br/>0010_input_beats.conf<br/>0800_input_kafka.conf<br/>0900_input_redis.conf"]
        LSFilter["Filter Plugins<br/>Grok, Mutate, GeoIP"]
        LSOutput["Output Plugin<br/>9998_output_elasticsearch.conf"]
    end
    
    subgraph Ingest["Elasticsearch Ingest"]
        IngestPipelines["Ingest Pipelines<br/>common, logscan.alert<br/>elasticagent.monitor"]
        Templates["Index Templates<br/>so-common-template.json<br/>so-zeek-template.json"]
    end
    
    subgraph Storage["Elasticsearch Storage"]
        HotIndices["Hot Indices<br/>logs-*-so-YYYY.MM.DD-000001"]
        WarmIndices["Warm Indices<br/>After 30d rollover"]
        ColdIndices["Cold Indices<br/>After 60d from rollover"]
    end
    
    subgraph Lifecycle["ILM Management"]
        Rollover["Rollover Action<br/>30d or 50GB"]
        Shrink["Shrink Action<br/>Reduce shard count"]
        Delete["Delete Action<br/>After 365d"]
    end
    
    subgraph Access["Query & Visualization"]
        Kibana["so-kibana container<br/>Port 5601"]
        SOC["SOC Console<br/>so-soc container<br/>Port 443"]
        ElastAlert["so-elastalert<br/>Sigma Rules"]
    end
    
    Zeek --> Filebeat
    Suricata --> Filebeat
    Filebeat --> Redis
    Filebeat --> Kafka
    Agents --> LSInput
    
    Redis --> LSInput
    Kafka --> LSInput
    
    LSInput --> LSFilter
    LSFilter --> LSOutput
    LSOutput --> IngestPipelines
    
    IngestPipelines --> Templates
    Templates --> HotIndices
    
    HotIndices --> Rollover
    Rollover --> WarmIndices
    WarmIndices --> ColdIndices
    ColdIndices --> Delete
    
    Shrink -.->|"Applied during<br/>warm/cold"| WarmIndices
    
    HotIndices --> Kibana
    HotIndices --> SOC
    HotIndices --> ElastAlert
```

### Key Components and File References

| Component | Container Name | Configuration | Port |
|-----------|----------------|---------------|------|
| Elasticsearch | `so-elasticsearch` | [salt/elasticsearch/enabled.sls:23-101]() | 9200, 9300 |
| Logstash | `so-logstash` | [salt/logstash/enabled.sls:28-99]() | 5044, 9600 |
| Kibana | `so-kibana` | [salt/kibana/init.sls:8-16]() | 5601 |
| Redis | `so-redis` | [salt/redis/init.sls:9-14]() | 6379 |
| ElastAlert | `so-elastalert` | [salt/elastalert/init.sls:8-13]() | N/A |

Sources: [salt/elasticsearch/enabled.sls:23-101](), [salt/logstash/enabled.sls:28-99](), [salt/logstash/map.jinja:34-54](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/kibana/init.sls:8-16]()

## Configuration Management via Salt

The Elasticsearch Stack configuration uses a hierarchical merge system that combines defaults, global settings, and node-specific overrides. This section describes the Salt-based configuration management flow.

### Configuration Merge Hierarchy

```mermaid
flowchart TD
    Defaults["salt/elasticsearch/defaults.yaml<br/>Base configuration"]
    SOCAnnotations["salt/elasticsearch/soc_elasticsearch.yaml<br/>UI metadata"]
    GlobalPillar["Pillar: elasticsearch (global)<br/>System-wide overrides"]
    NodePillar["Pillar: minion-specific<br/>Node customizations"]
    
    ConfigMap["salt/elasticsearch/config.map.jinja<br/>ELASTICSEARCHMERGED variable"]
    TemplateMap["salt/elasticsearch/template.map.jinja<br/>ES_INDEX_SETTINGS variable"]
    
    ConfigYAML["/opt/so/conf/elasticsearch/elasticsearch.yml"]
    IndexTemplates["/opt/so/conf/elasticsearch/templates/index/"]
    ILMPolicies["Elasticsearch ILM API"]
    
    Container["so-elasticsearch container<br/>Docker deployment"]
    
    Defaults --> ConfigMap
    GlobalPillar --> ConfigMap
    NodePillar --> ConfigMap
    
    Defaults --> TemplateMap
    GlobalPillar --> TemplateMap
    NodePillar --> TemplateMap
    
    ConfigMap --> ConfigYAML
    TemplateMap --> IndexTemplates
    TemplateMap --> ILMPolicies
    
    ConfigYAML --> Container
    SOCAnnotations -.->|"Defines UI"| GlobalPillar
```

### Configuration Variables

| Variable | Defined In | Purpose |
|----------|------------|---------|
| `ELASTICSEARCHDEFAULTS` | [salt/elasticsearch/config.map.jinja:7]() | Imported base defaults |
| `ELASTICSEARCHMERGED` | [salt/elasticsearch/config.map.jinja:52]() | Final merged configuration for deployment |
| `ES_INDEX_SETTINGS` | [salt/elasticsearch/template.map.jinja:34]() | Processed index templates and ILM policies |
| `ELASTICSEARCH_SEED_HOSTS` | [salt/elasticsearch/config.map.jinja:12]() | Cluster discovery seed hosts |
| `ELASTICSEARCH_NODES` | [salt/elasticsearch/config.map.jinja:23]() | All nodes running Elasticsearch |

### Salt State Application Flow

1. **State Execution**: `salt-call state.apply elasticsearch` triggers [salt/elasticsearch/init.sls:8-13]()
2. **Configuration Merge**: [salt/elasticsearch/config.map.jinja]() produces `ELASTICSEARCHMERGED`
3. **Template Processing**: [salt/elasticsearch/template.map.jinja]() produces `ES_INDEX_SETTINGS`
4. **File Generation**: Salt states render configuration files from templates
5. **Container Deployment**: [salt/elasticsearch/enabled.sls:23-101]() creates Docker container
6. **Post-Deployment**: Scripts load templates, ILM policies, and roles

### Template Generation Example

The [salt/elasticsearch/enabled.sls:120-133]() loop generates index templates:

```sls
{% for index, settings in ES_INDEX_SETTINGS.items() %}
{%  if settings.index_template is defined %}
es_index_template_{{index}}:
  file.managed:
    - name: /opt/so/conf/elasticsearch/templates/index/{{ index }}-template.json
    - source: salt://elasticsearch/base-template.json.jinja
    - defaults:
      TEMPLATE_CONFIG: {{ settings.index_template }}
    - template: jinja
{%  endif %}
{% endfor %}
```

This creates files like:
- `/opt/so/conf/elasticsearch/templates/index/so-common-template.json`
- `/opt/so/conf/elasticsearch/templates/index/so-zeek-template.json`

Each template file is then loaded by `so-elasticsearch-templates-load` ([salt/elasticsearch/enabled.sls:180-187]()).

Sources: [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/init.sls:6-13](), [salt/elasticsearch/enabled.sls:1-237]()

## Advanced Configuration Topics

### Elasticsearch Cluster Settings

Global cluster settings can be managed via the `so-elasticsearch-cluster-settings` script ([salt/elasticsearch/enabled.sls:156-164]()):

```sls
so-es-cluster-settings:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-cluster-settings
    - require:
      - docker_container: so-elasticsearch
```

This script applies cluster-wide settings like:
- Default replica counts
- Cluster routing allocation
- Search and indexing performance tuning

### Custom Ingest Pipelines

Define custom ingest pipelines in pillar data ([salt/elasticsearch/soc_elasticsearch.yaml:66-86]()):

```yaml
elasticsearch:
  pipelines:
    custom001:
      description: "Custom pipeline for special processing"
      processors: |
        [
          { "set": { "field": "custom.category", "value": "security" } },
          { "uppercase": { "field": "custom.category" } }
        ]
```

Up to 10 custom pipelines can be configured (custom001 through custom010).

### Heap Size Tuning

Elasticsearch heap size is configured in the container environment ([salt/elasticsearch/enabled.sls:47]()):

```yaml
- ES_JAVA_OPTS=-Xms{{ GLOBALS.elasticsearch.es_heap }} -Xmx{{ GLOBALS.elasticsearch.es_heap }}
```

The `GLOBALS.elasticsearch.es_heap` value is calculated based on node resources and can be overridden via pillar. Logstash heap is similarly configured in [salt/logstash/enabled.sls:49]().

### Index Sorting Optimization

Index sorting can improve query performance for time-series data. Enable via [salt/elasticsearch/defaults.yaml:142-143]():

```yaml
index_sorting: true
index_template:
  template:
    settings:
      index:
        sort:
          field: '@timestamp'
          order: desc
```

When enabled, documents are sorted at index time. The [salt/elasticsearch/template.map.jinja:60-62]() logic removes sort configuration when `index_sorting: false`.

### Repository Snapshots

Snapshot repositories can be configured for backup purposes. Add repository paths in pillar:

```yaml
elasticsearch:
  config:
    path:
      repo:
        - /nsm/elasticsearch/backup
```

The [salt/elasticsearch/config.map.jinja:54-61]() logic verifies directory existence before mounting. Repositories are mounted in the container ([salt/elasticsearch/enabled.sls:73-76]()):

```yaml
{% if ELASTICSEARCHMERGED.config.path.get('repo', False) %}
  {% for repo in ELASTICSEARCHMERGED.config.path.repo %}
- {{ repo }}:{{ repo }}:rw
  {% endfor %}
{% endif %}
```

Sources: [salt/elasticsearch/enabled.sls:47-99](), [salt/elasticsearch/soc_elasticsearch.yaml:66-86](), [salt/elasticsearch/template.map.jinja:59-63](), [salt/elasticsearch/config.map.jinja:54-61]()

## Related Wiki Pages

For information about the Security Onion Console (SOC) web interface, see [SOC Web Interface](#7).

For information about Elastic Fleet and agent management, see [Elastic Fleet and Agent Management](#8).

---

