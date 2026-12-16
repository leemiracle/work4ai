<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 6 Output and Reporting · fetched 2026-11-19 -->

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/output/multi_writer.go](pkg/output/multi_writer.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/output/output_stats.go](pkg/output/output_stats.go)
- [pkg/output/stats/stats.go](pkg/output/stats/stats.go)
- [pkg/output/stats/stats_test.go](pkg/output/stats/stats_test.go)
- [pkg/output/stats/waf/regexes.json](pkg/output/stats/waf/regexes.json)
- [pkg/output/stats/waf/waf.go](pkg/output/stats/waf/waf.go)
- [pkg/output/stats/waf/waf_test.go](pkg/output/stats/waf/waf_test.go)
- [pkg/progress/progress.go](pkg/progress/progress.go)
- [pkg/progress/progress_test.go](pkg/progress/progress_test.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This page describes the output and reporting system of Nuclei, which handles how scan results are processed, formatted, and exported to various destinations. This includes standard output formats like JSON and Markdown, as well as integrations with issue tracking systems and cloud dashboards.

## Overview of Output System

The output and reporting system in Nuclei is responsible for processing scan results from template executions and delivering them through multiple channels. It provides flexible output options, from simple console output to structured formats like JSON or SARIF, and can forward findings to issue trackers like GitHub, GitLab, and Jira.

The system is architected around the `Writer` interface for local output and the `ReportingClient` for external destinations. It also includes a statistics tracking sub-system for monitoring status codes, errors, and WAF detections.

### System Architecture Diagram
The following diagram illustrates the flow from a `ResultEvent` to various output destinations.

```mermaid
flowchart TD
    subgraph "InternalEngine[pkg/core]"
        RE["output.ResultEvent"]
        IWE["output.InternalWrappedEvent"]
    end

    subgraph "OutputSystem[pkg/output]"
        MW["output.MultiWriter"]
        SW["output.StandardWriter"]
        STW["output.StatsOutputWriter"]
    end

    subgraph "ReportingSystem[pkg/reporting]"
        RC["reporting.Client"]
        T["reporting.Tracker"]
        E["reporting.Exporter"]
    end

    RE --> MW
    MW --> SW
    MW --> STW
    
    RE --> RC
    RC --> T
    RC --> E

    SW --> Console["Stdout / Console"]
    SW --> File["Local File (txt/json/sarif)"]
    
    STW --> Tracker["stats.Tracker"]
    Tracker --> WAF["waf.WafDetector"]

    T --> GitHub["GitHub Issues"]
    T --> Jira["Jira Tickets"]

    E --> ES["Elasticsearch"]
    E --> PDF["PDF Report"]
```

Sources: [pkg/output/output.go:48-65](), [pkg/output/multi_writer.go:7-9](), [pkg/output/output_stats.go:9-12](), [internal/runner/runner.go:83-111]()

## Output Writers

The `Writer` interface [pkg/output/output.go:48-65]() is the core component for result delivery. The `StandardWriter` [pkg/output/output.go:68-95]() handles the majority of CLI-based output tasks, including colorization via the `aurora` library and file-based logging.

### Writer Interface and Implementations

| Entity | Path | Responsibility |
| :--- | :--- | :--- |
| `Writer` | [pkg/output/output.go:48-65]() | Interface defining `Write`, `WriteFailure`, and `RequestStatsLog` methods. |
| `StandardWriter` | [pkg/output/output.go:68-95]() | Primary implementation for console and file output. Supports JSON, JSONL, and SARIF. |
| `MultiWriter` | [pkg/output/multi_writer.go:7-9]() | Wraps multiple writers to broadcast events to several destinations simultaneously. |
| `StatsOutputWriter` | [pkg/output/output_stats.go:9-12]() | Specialized writer that updates a `stats.Tracker` with status codes and WAF hits. |

For details on configuration and specific formats, see [Output Formats and Writers](#6.1).

Sources: [pkg/output/output.go:48-95](), [pkg/output/multi_writer.go:7-40](), [pkg/output/output_stats.go:9-54]()

## Statistics and WAF Detection

Nuclei includes a dedicated `stats` package to track the health and impact of a scan. This system monitors:
- **Status Codes**: Distribution of HTTP response codes [pkg/output/stats/stats.go:41-43]().
- **Error Kinds**: Classification of request failures [pkg/output/stats/stats.go:46-48]().
- **WAF Detection**: Identifying Web Application Firewalls using a regex-based `WafDetector` [pkg/output/stats/waf/waf.go:10-13]().

The `WafDetector` utilizes an embedded JSON of signatures [pkg/output/stats/waf/waf.go:27-28]() to identify providers like Cloudflare, Akamai, or ModSecurity during the scan [pkg/output/stats/waf/waf_test.go:14-50]().

Sources: [pkg/output/stats/stats.go:20-38](), [pkg/output/stats/waf/waf.go:10-71](), [pkg/output/output_stats.go:48-51]()

## Reporting System

The reporting system (found in `pkg/reporting`) allows Nuclei to integrate with SDLC workflows by automatically managing tickets or exporting data to centralized databases.

### Issue Tracker Integration
Nuclei interacts with platforms like GitHub, GitLab, Jira, and Linear. It supports:
- **Automatic Creation**: Opening new issues when a vulnerability is found.
- **Deduplication**: Checking if an issue already exists before creating a duplicate.
- **State Management**: Closing issues if a subsequent scan shows the vulnerability is resolved.

For details, see [Issue Tracker Integration](#6.2).

### Data Exporters
Exporters are designed for high-volume data storage or document generation. Supported destinations include:
- **Databases**: Elasticsearch, MongoDB, Splunk.
- **Documents**: PDF, Markdown.
- **Cloud**: ProjectDiscovery Cloud Platform (PDCP).

For details, see [Data Exporters](#6.3).

Sources: [internal/runner/runner.go:91-91](), [pkg/types/types.go:115-124]()

## Result Event Transformation

Every finding is encapsulated in an `output.ResultEvent`. This struct contains metadata about the template, the target, and the specific match found.

### ResultEvent Code Entity Map
This diagram maps the `ResultEvent` fields to the logical concepts used during reporting.

```mermaid
classDiagram
    class ResultEvent {
        +String TemplateID
        +model.Info Info
        +String Type
        +String Host
        +String Matched
        +String Request
        +String Response
        +List ExtractedResults
        +Map Metadata
    }
    note for ResultEvent "Defined in pkg/output/output.go"

    ResultEvent --> Info : Contains Metadata
    class Info {
        +String Name
        +severity.Severity Severity
        +List Tags
        +model.Classification Classification
    }
```

Sources: [pkg/output/output.go:160-210](), [pkg/output/output.go:173-173]()

## ProjectDiscovery Cloud Platform (PDCP)

Nuclei features native integration with the ProjectDiscovery Cloud Platform. This allows users to stream results directly to a cloud dashboard for team collaboration and historical tracking using the `--cloud` flag or the `UploadResultsToCloud` function [cmd/nuclei/main.go:170-175]().

For details, see [ProjectDiscovery Cloud Platform (PDCP)](#6.4).

## Configuration and Options

The reporting and output behavior is controlled via `types.Options`. Key configurations include:
- **Output Files**: `Output`, `SarifExport`, and `MarkdownExportDirectory` [pkg/types/types.go:97-124]().
- **Reporting Config**: `ReportingConfig` path for issue tracker credentials [pkg/types/types.go:117-118]().
- **Redaction**: `KeysToRedact` to mask sensitive data in output [pkg/output/output.go:88]().
- **JSON Control**: `JSON` and `JSONRequests` for structured logging [pkg/output/output.go:69-70]().

Sources: [pkg/types/types.go:97-124](), [pkg/output/output.go:68-95](), [cmd/nuclei/main.go:168-175]()

---

