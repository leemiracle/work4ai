<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 4 Sources · fetched 2026-11-19 -->

# Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/27199_journald_version_error.enhancement.md](changelog.d/27199_journald_version_error.enhancement.md)
- [src/internal_events/docker_logs.rs](src/internal_events/docker_logs.rs)
- [src/internal_events/gcp_pubsub.rs](src/internal_events/gcp_pubsub.rs)
- [src/internal_events/kubernetes_logs.rs](src/internal_events/kubernetes_logs.rs)
- [src/internal_events/mongodb_metrics.rs](src/internal_events/mongodb_metrics.rs)
- [src/internal_events/nginx_metrics.rs](src/internal_events/nginx_metrics.rs)
- [src/sources/aws_sqs/source.rs](src/sources/aws_sqs/source.rs)
- [src/sources/file.rs](src/sources/file.rs)
- [src/sources/gcp_pubsub.rs](src/sources/gcp_pubsub.rs)
- [src/sources/journald.rs](src/sources/journald.rs)
- [src/sources/kafka.rs](src/sources/kafka.rs)
- [src/sources/kubernetes_logs/mod.rs](src/sources/kubernetes_logs/mod.rs)
- [src/sources/splunk_hec/acknowledgements.rs](src/sources/splunk_hec/acknowledgements.rs)
- [website/content/en/docs/setup/installation/platforms/docker.md](website/content/en/docs/setup/installation/platforms/docker.md)
- [website/cue/reference/components/sources/gcp_pubsub.cue](website/cue/reference/components/sources/gcp_pubsub.cue)
- [website/cue/reference/components/sources/generated/journald.cue](website/cue/reference/components/sources/generated/journald.cue)
- [website/cue/reference/components/sources/journald.cue](website/cue/reference/components/sources/journald.cue)

</details>



## Purpose and Scope

Sources are Vector components that ingest data and emit events into a Vector pipeline. They cover a range of input patterns, including reading files, collecting system and Kubernetes logs, consuming message queues, and receiving data through network protocols. This parent page introduces those patterns and links to the child pages for implementation details. [src/sources/file.rs:59-64]()

For how ingested events continue through the pipeline, see [Transforms](#5). For details about delivering events to destinations, see [Sinks](#6).

Sources: [src/sources/file.rs:59-64](), [src/sources/kafka.rs:98-104](), [src/sources/kubernetes_logs/mod.rs:91-96]()

---

## Source Categories

The child pages group sources by where data originates and how Vector collects it. The examples below illustrate some of the patterns: file sources read from paths, system-log sources collect journal entries, message-queue sources consume broker messages, and Kubernetes log collection combines file ingestion with cluster metadata. For details, see the relevant child page. [src/sources/file.rs:59-67](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/kubernetes_logs/mod.rs:1-4]()

| Category | Examples | Details |
|---|---|---|
| File-based | `file`, `kubernetes_logs` | [File-Based Sources](#4.2) |
| System logs | `journald`, `docker_logs`, and other system-oriented sources | [System Log Sources](#4.3) |
| Message queues | `kafka`, `gcp_pubsub`, and cloud queue sources | [Message Queue Sources](#4.4) |
| Network protocols | HTTP, syslog, socket, and other protocol sources | [Network Protocol Sources](#4.5) |
| Metrics and monitoring | Host, service, and database metrics sources | [Metrics and Monitoring Sources](#4.6) |

Sources: [src/sources/file.rs:59-67](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

### Ingestion Patterns and Code Entities

The source type names configured in Vector map to component implementations in the source code. For example, `file` is represented by `FileConfig`, while `kafka` is represented by `KafkaSourceConfig`. [src/sources/file.rs:59-64](), [src/sources/kafka.rs:98-104]()

**Diagram: Source type names and configuration entities**

```mermaid
flowchart LR
    File["file"] --> FileConfig["FileConfig"]
    KubernetesLogs["kubernetes_logs"] --> KubernetesLogsConfig["Config"]
    Journald["journald"] --> JournaldConfig["JournaldConfig"]
    Kafka["kafka"] --> KafkaSourceConfig["KafkaSourceConfig"]
    GcpPubsub["gcp_pubsub"] --> PubsubConfig["PubsubConfig"]
```

Sources: [src/sources/file.rs:59-64](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

Sources differ in how they locate and receive input. `file` is configured with file patterns; `journald` reads journal entries through the `journalctl` interface; `kubernetes_logs` targets pod log files on a node; and `kafka` and `gcp_pubsub` consume messages from their respective queue services. See [File-Based Sources](#4.2), [System Log Sources](#4.3), and [Message Queue Sources](#4.4) for details. [src/sources/file.rs:59-76](), [src/sources/journald.rs:76-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kafka.rs:98-122](), [src/sources/gcp_pubsub.rs:117-147]()

**Diagram: Input patterns mapped to source implementation entities**

```mermaid
flowchart TD
    FilePaths["File patterns"] --> FileConfig["FileConfig"]
    JournalEntries["System journal"] --> Journalctl["journalctl"]
    Journalctl --> JournaldConfig["JournaldConfig"]
    PodLogFiles["Kubernetes pod log files"] --> KubernetesLogsConfig["Config"]
    KafkaMessages["Kafka topics"] --> KafkaSourceConfig["KafkaSourceConfig"]
    PubsubMessages["Pub/Sub subscription"] --> PubsubConfig["PubsubConfig"]
```

Sources: [src/sources/file.rs:59-76](), [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/kafka.rs:98-122](), [src/sources/gcp_pubsub.rs:117-147]()

---

## Child Pages

### Source Architecture and Patterns

This page covers shared source architecture and patterns, including configuration, output, and ingestion infrastructure. For details, see [Source Architecture and Patterns](#4.1).

Sources: [src/sources/file.rs:30-37]()

### File-Based Sources

File-based ingestion includes the `file` source and `kubernetes_logs`. The former is configured with include and exclude path patterns; the latter collects pod log files from Kubernetes nodes. For details on file watching, checkpoints, rotation, and metadata annotation, see [File-Based Sources](#4.2). [src/sources/file.rs:59-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96]()

Sources: [src/sources/file.rs:59-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96]()

### System Log Sources

System-oriented sources include `journald` and `docker_logs`, along with other sources detailed on the child page. The `journald` source uses the `journalctl` command to interact with the system journal. For details, see [System Log Sources](#4.3). [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116]()

Sources: [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116]()

### Message Queue Sources

Message-queue sources ingest data from brokers and cloud messaging services. The codebase includes `kafka` and `gcp_pubsub` sources; the child page covers these and the other supported queue integrations. For details, see [Message Queue Sources](#4.4). [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

Sources: [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

### Network Protocol Sources

Network protocol sources receive data through network-facing interfaces. This category includes sources such as HTTP, syslog, socket, and OpenTelemetry. For the supported protocols and their implementation patterns, see [Network Protocol Sources](#4.5).

Sources: [src/sources/gcp_pubsub.rs:23-24]()

### Metrics and Monitoring Sources

Metrics and monitoring sources collect telemetry from the host and external services. The child page covers host and service metrics sources, as well as related examples. For details, see [Metrics and Monitoring Sources](#4.6).

Sources: [src/internal_events/kubernetes_logs.rs:20-28](), [src/internal_events/kubernetes_logs.rs:47-61]()

---

