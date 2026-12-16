<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 7 Statistics and Monitoring · fetched 2026-11-16 -->

# Statistics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/analysis/file_type/test/test_plugin_file_type.py](src/plugins/analysis/file_type/test/test_plugin_file_type.py)
- [src/statistic/update.py](src/statistic/update.py)
- [src/storage/db_interface_stats.py](src/storage/db_interface_stats.py)
- [src/web_interface/templates/show_statistic.html](src/web_interface/templates/show_statistic.html)

</details>



## Purpose and Scope

This document covers FACT's statistics generation and system health monitoring capabilities. Statistics provide aggregate insights into the firmware database, including firmware metadata, file types, security properties, and vulnerability information. System health monitoring tracks the operational status of FACT components, including workload metrics and resource utilization.

For information about the database schema and storage, see [Database Schema](#6.1). For details about the analysis plugins that generate the data used in statistics, see [Plugin Framework](#5.3).

## Statistics Generation System

### Overview

The statistics generation system aggregates analysis results from the database into summary statistics that provide insights across the entire firmware collection. The system is built around the `StatsUpdater` class and supports filtering by firmware metadata (vendor, device class) to generate targeted statistics.

### StatsUpdater Architecture

```mermaid
graph TB
    UpdateTrigger["Update Trigger<br/>(periodic or manual)"]
    StatsUpdater["StatsUpdater<br/>src/statistic/update.py"]
    
    subgraph "Statistic Categories"
        General["general<br/>get_general_stats()"]
        FirmwareMeta["firmware_meta<br/>get_firmware_meta_stats()"]
        FileType["file_type<br/>get_file_type_stats()"]
        Crypto["crypto_material<br/>get_crypto_material_stats()"]
        Unpacking["unpacking<br/>get_unpacking_stats()"]
        Arch["architecture<br/>get_architecture_stats()"]
        IP["ips_and_uris<br/>get_ip_stats()"]
        Time["release_date<br/>get_time_stats()"]
        Exploits["exploit_mitigations<br/>get_exploit_mitigations_stats()"]
        Vulns["known_vulnerabilities<br/>get_known_vulnerabilities_stats()"]
        Software["software_components<br/>get_software_components_stats()"]
        ELF["elf_executable<br/>get_executable_stats()"]
    end
    
    StatsUpdateDbInterface["StatsUpdateDbInterface<br/>src/storage/db_interface_stats.py"]
    
    subgraph "Database"
        PostgresRead[("PostgreSQL<br/>(Read-Only Session)<br/>FirmwareEntry, FileObjectEntry,<br/>AnalysisEntry")]
        StatsTable[("StatsEntry Table<br/>(Read-Write Session)")]
    end
    
    UpdateTrigger --> StatsUpdater
    StatsUpdater --> General & FirmwareMeta & FileType & Crypto & Unpacking & Arch & IP & Time & Exploits & Vulns & Software & ELF
    
    General & FirmwareMeta & FileType & Crypto & Unpacking & Arch & IP & Time & Exploits & Vulns & Software & ELF --> StatsUpdateDbInterface
    
    StatsUpdateDbInterface -->|read queries| PostgresRead
    StatsUpdateDbInterface -->|update_statistic()| StatsTable
```

Sources: [src/statistic/update.py:13-42](), [src/storage/db_interface_stats.py:21-38]()

The `StatsUpdater` class coordinates the generation of all statistics through its `update_all_stats()` method, which sequentially computes each statistic category and stores the results in the database.

### Statistic Categories

FACT generates 12 distinct statistic categories, each focusing on a different aspect of the firmware database:

| Category | Method | Purpose | Data Sources |
|----------|--------|---------|--------------|
| **general** | `get_general_stats()` | Overall database metrics (firmware count, sizes) | `FirmwareEntry`, `FileObjectEntry` |
| **firmware_meta** | `get_firmware_meta_stats()` | Vendor and device class distribution | `FirmwareEntry.vendor`, `FirmwareEntry.device_class` |
| **file_type** | `get_file_type_stats()` | MIME type distribution | `AnalysisEntry` (file_type plugin) |
| **crypto_material** | `get_crypto_material_stats()` | Cryptographic artifacts found | `AnalysisEntry` (crypto_material plugin) |
| **unpacking** | `get_unpacking_stats()` | Unpacking success rates, entropy | `AnalysisEntry` (unpacker plugin) |
| **architecture** | `get_architecture_stats()` | CPU architecture distribution | `AnalysisEntry` (cpu_architecture plugin) |
| **ips_and_uris** | `get_ip_stats()` | Network indicators (IPs, URIs) | `AnalysisEntry` (ip_and_uri_finder plugin) |
| **release_date** | `get_time_stats()` | Firmware release date histogram | `FirmwareEntry.release_date` |
| **exploit_mitigations** | `get_exploit_mitigations_stats()` | Security mitigation adoption rates | `AnalysisEntry` (exploit_mitigations plugin) |
| **known_vulnerabilities** | `get_known_vulnerabilities_stats()` | CVE distribution | `AnalysisEntry` (known_vulnerabilities plugin) |
| **software_components** | `get_software_components_stats()` | Software package distribution | `AnalysisEntry` (software_components plugin) |
| **elf_executable** | `get_executable_stats()` | ELF binary properties | `AnalysisEntry` (file_type plugin) |

Sources: [src/statistic/update.py:25-41](), [src/statistic/update.py:45-210]()

#### General Statistics

The `general` statistics provide top-level metrics about the firmware database:

```python
{
    'number_of_firmwares': int,        # Total firmware count
    'total_firmware_size': int,         # Cumulative firmware size in bytes
    'average_firmware_size': float,     # Mean firmware size
    'number_of_unique_files': int,      # Total unique file objects
    'total_file_size': int,             # Cumulative file object size
    'average_file_size': float,         # Mean file object size
    'creation_time': float,             # Unix timestamp of generation
    'benchmark': float                  # Time taken to generate all stats
}
```

Sources: [src/statistic/update.py:45-63]()

#### Exploit Mitigations Statistics

Exploit mitigation statistics are computed as relative frequencies, showing the adoption rate of security features across ELF binaries:

```mermaid
graph LR
    Summary["AnalysisEntry.summary<br/>(exploit_mitigations)"]
    
    subgraph "Mitigation Categories"
        NX["NX (No-Execute)<br/>enabled/disabled"]
        Canary["Stack Canary<br/>enabled/disabled"]
        RELRO["RELRO<br/>fully/partially/disabled"]
        PIE["PIE (Position Independent)<br/>enabled/DSO/disabled"]
        Fortify["FORTIFY_SOURCE<br/>enabled/disabled"]
    end
    
    Summary --> NX & Canary & RELRO & PIE & Fortify
    
    Result["RelativeStats<br/>[(label, count, percentage)]"]
    NX & Canary & RELRO & PIE & Fortify --> Result
```

Sources: [src/statistic/update.py:70-93]()

The `get_relative_stats()` method computes relative frequencies by summing counts for related keywords and calculating percentages.

### Filtering and Match Criteria

Statistics can be filtered using the `set_match()` method, which accepts a query filter dictionary. Common filters include:

- `{'vendor': 'Linksys'}` - Statistics for a specific vendor
- `{'device_class': 'Router'}` - Statistics for a device class
- `{'vendor': 'Linksys', 'device_class': 'Router'}` - Combined filters

The filter is applied to database queries throughout the statistics generation process, allowing for targeted analysis of firmware subsets.

Sources: [src/statistic/update.py:22-24]()

### Update Process

```mermaid
sequenceDiagram
    participant Trigger as "Update Trigger"
    participant Updater as "StatsUpdater"
    participant ReadSession as "Read-Only Session"
    participant WriteSession as "Read-Write Session"
    participant DB as "PostgreSQL"
    
    Trigger->>Updater: update_all_stats()
    Updater->>ReadSession: get_read_only_session()
    
    loop For each statistic category
        Updater->>ReadSession: Query analysis data
        ReadSession->>DB: Execute aggregation queries
        DB-->>ReadSession: Raw statistics
        ReadSession-->>Updater: Processed statistics
        Updater->>WriteSession: update_statistic(name, data)
        WriteSession->>DB: INSERT or UPDATE StatsEntry
    end
    
    Updater->>Updater: Calculate benchmark time
    Updater->>WriteSession: update_statistic('general', ...)
    WriteSession->>DB: Store with benchmark
```

Sources: [src/statistic/update.py:25-42](), [src/storage/db_interface_stats.py:26-37]()

The update process uses a read-only database session for data queries to avoid locking, then uses a read-write session to persist each statistic category to the `StatsEntry` table. The `general` statistics are always updated last to include the benchmark timing for the entire process.

## Database Interfaces

### StatsUpdateDbInterface

The `StatsUpdateDbInterface` class provides methods for aggregating analysis data and storing statistics. It inherits from `ReadWriteDbInterface` and implements specialized query methods.

#### Aggregation Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_count(q_filter, firmware)` | Count firmware or file objects | `int` |
| `get_sum(field, q_filter, firmware)` | Sum numeric field | `int` |
| `get_avg(field, q_filter, firmware)` | Average numeric field | `float` |
| `get_fo_count()` | Total unique file object count | `int` |
| `get_cumulated_fo_size()` | Total file object size | `int` |

Sources: [src/storage/db_interface_stats.py:39-84]()

#### Counting Methods

| Method | Purpose | Example Use Case |
|--------|---------|------------------|
| `count_distinct_values(key, q_filter)` | Count unique values in a column | Vendor distribution |
| `count_distinct_in_analysis(key, plugin, firmware, q_filter)` | Count unique analysis result values | MIME type distribution |
| `count_distinct_values_in_array(key, plugin, q_filter)` | Count unique array elements | IP address frequency |
| `count_values_in_summary(plugin, q_filter, firmware)` | Count all summary values | Crypto material types |

Sources: [src/storage/db_interface_stats.py:86-161]()

#### Specialized Query Methods

The interface provides several specialized methods for complex statistics:

- **`get_arch_stats(q_filter)`**: Returns architecture statistics per firmware, using `unnest()` to expand summary arrays and grouping by firmware UID
- **`get_unpacking_file_types(summary_key, q_filter)`**: Joins unpacker and file_type analysis to find MIME types of packed/unpacked files
- **`get_unpacking_entropy(summary_key, q_filter)`**: Computes average entropy for files with specific unpacking status
- **`get_used_unpackers(q_filter)`**: Counts usage of different unpacking tools
- **`get_regex_mime_match_count(regex, q_filter)`**: Counts files matching a MIME type regex pattern
- **`get_release_date_stats(q_filter)`**: Groups firmware by release year and month
- **`get_software_components(q_filter)`**: Extracts and counts software components from JSONB arrays

Sources: [src/storage/db_interface_stats.py:163-270]()

### Query Construction Patterns

The database interface uses three distinct join patterns depending on whether the query targets firmware objects, included files, or both:

```mermaid
graph TB
    subgraph "Join Pattern Selection"
        Query["Base Query"]
        
        Pattern1["_join_fw_or_fo(firmware=True)<br/>Join FirmwareEntry only"]
        Pattern2["_join_fw_or_fo(firmware=False)<br/>Join via root_firmware relationship"]
        Pattern3["_join_all()<br/>Join all FileObjects"]
    end
    
    Query --> Pattern1 & Pattern2 & Pattern3
    
    Pattern1 --> FW1["Query firmware root objects"]
    Pattern2 --> FW2["Query included files"]
    Pattern3 --> FW3["Query all files (root + included)"]
```

Sources: [src/storage/db_interface_stats.py:272-293]()

### StatsDbViewer

The `StatsDbViewer` class provides read-only access to stored statistics for the frontend:

```python
class StatsDbViewer(ReadOnlyDbInterface):
    def get_statistic(self, identifier: str) -> dict | None:
        """Retrieve a single statistic by name (e.g., 'general', 'file_type')"""
        
    def get_stats_list(self, *identifiers: str) -> list[dict]:
        """Retrieve multiple statistics efficiently"""
```

The viewer returns statistics in dictionary format with an `_id` field for backwards compatibility with the original MongoDB-based implementation.

Sources: [src/storage/db_interface_stats.py:319-341]()

## Statistics Display

### Web Interface

The statistics are displayed through the `/statistic` route, implemented in the `show_statistic.html` template. The interface provides an interactive dashboard with filtering capabilities and visualizations.

```mermaid
graph TB
    Route["/statistic route<br/>StatisticRoutes"]
    
    subgraph "Filtering Controls"
        DeviceClass["Device Class Dropdown<br/>Updates URL parameter"]
        Vendor["Vendor Dropdown<br/>Updates URL parameter"]
    end
    
    subgraph "Statistics Panels"
        General["General Stats<br/>Table format"]
        Crypto["Crypto Material<br/>Table with query links"]
        Vulns["Known Vulnerabilities<br/>Table with query links"]
        Unpacker["Unpacker Stats<br/>Ratios and entropy"]
        Charts["Pie Charts<br/>Chart.js visualizations"]
        ExploitMit["Exploit Mitigations<br/>Horizontal bar chart"]
        ELF["ELF Executables<br/>Horizontal bar chart"]
        IPs["IP Addresses & URIs<br/>Top 10 tables"]
        ReleaseDate["Release Date Histogram<br/>Time-based bar chart"]
    end
    
    Route --> DeviceClass & Vendor
    DeviceClass & Vendor -->|Filter applied| Route
    Route --> General & Crypto & Vulns & Unpacker & Charts & ExploitMit & ELF & IPs & ReleaseDate
```

Sources: [src/web_interface/templates/show_statistic.html:19-290]()

### Filtering Mechanism

The template provides dropdown menus for device class and vendor filtering. When a selection is made, JavaScript updates the URL with query parameters:

- Device class: `?device_class=Router`
- Vendor: `?vendor=Linksys`
- Combined: `?device_class=Router&vendor=Linksys`

The backend receives these parameters, constructs a match filter, and regenerates statistics for the filtered dataset.

Sources: [src/web_interface/templates/show_statistic.html:25-53]()

### Interactive Visualizations

#### Pie Charts

Pie charts are generated using Chart.js for categorical data such as vendors, device classes, file types, architectures, and software components. Each chart slice is clickable and links to a database search with the corresponding filter:

```html
<script>
    createPieChart(
        canvasId="file_types_canvas",
        chartData={{ stats | sort_chart_list_by_value | data_to_chart_limited | safe }},
        link="/database/browse?query={{ query | json_dumps | urlencode }}"
    );
</script>
```

Sources: [src/web_interface/templates/show_statistic.html:134-164]()

#### Horizontal Bar Charts

Horizontal bar charts display exploit mitigations and ELF executable properties with percentage annotations. These charts show both absolute counts and relative frequencies:

```html
<script>
    createHorizontalBarChart(
        canvasId="exploit_mitigations_canvas",
        chartData={{ stats['exploit_mitigations_stats']['exploit_mitigations'] | 
                     data_to_chart_with_value_percentage_pairs(limit=13) | safe }},
        link="{{ query_url + {...} | json_dumps | urlencode }}",
        expl_mit_flag=true
    );
</script>
```

Sources: [src/web_interface/templates/show_statistic.html:169-183]()

#### Time-Based Histogram

The release date histogram displays firmware distribution over time using a bar chart. The chart is clickable, allowing users to browse firmware released in a specific month:

```javascript
document.getElementById("release_date_canvas").onclick = function(evt){
    const points = DateBarChart.getElementsAtEvent(evt);
    const date = DateBarChart.data.labels[points[0]._index];
    if (points[0] !== undefined)
        window.location = "database/browse?date=" + date;
};
```

Sources: [src/web_interface/templates/show_statistic.html:246-270]()

### Statistics Panels

Each statistic category is displayed in a collapsible panel using Bootstrap cards. The template defines a reusable macro for consistent panel rendering:

```jinja
{% call macros.stats_panel("Title", "icon-name") %}
    <table class="table table-responsive-md table-hover">
        {{ macros.stats_table_row("Label", value, link="...") }}
    </table>
{% endcall %}
```

Tables are interactive, with rows linking to database queries that show the underlying firmware/files contributing to each statistic.

Sources: [src/web_interface/templates/show_statistic.html:60-242]()

### Data Transformation Filters

The template uses custom Jinja filters to transform raw statistics into chart-compatible formats:

| Filter | Purpose | Example |
|--------|---------|---------|
| `sort_chart_list_by_value` | Sort statistics by count descending | Display most common first |
| `data_to_chart_limited` | Limit to top N items with "rest" category | Prevent overcrowded charts |
| `data_to_chart_with_value_percentage_pairs` | Format for horizontal bar charts | Include count and percentage |
| `get_canvas_height` | Calculate canvas height based on data points | Responsive chart sizing |
| `nice_number` | Format large numbers (commas) | `1000000` → `1,000,000` |
| `number_format` | Format bytes with units | `1048576` → `1.0 MB` |
| `nice_unix_time` | Format timestamps | Unix → Human-readable |

Sources: [src/web_interface/templates/show_statistic.html:63-279]()

## System Health Monitoring

### Workload Statistics

FACT tracks system workload through queue depth monitoring. The `WorkLoadStatistic` component monitors the depth of various Redis-based task queues to provide insight into system load and processing bottlenecks.

Common workload metrics include:
- Analysis task queue depth
- Unpacking task queue depth
- Comparison task queue depth
- Plugin-specific queue depths

These metrics help administrators identify performance issues and capacity constraints.

### Component Status

System health monitoring tracks the operational status of FACT components:

- **Backend Schedulers**: Monitor the status of `UnpackingScheduler`, `AnalysisScheduler`, and `ComparisonScheduler`
- **Plugin Workers**: Track the number of active worker processes per analysis plugin
- **Database Connections**: Monitor PostgreSQL connection pool utilization
- **Redis Status**: Track Redis memory usage and connection status

### Health Endpoints

The web interface provides health check endpoints that return system status information in JSON format. These endpoints can be used for:
- Automated monitoring and alerting
- Load balancer health checks
- Integration with monitoring systems (Prometheus, Nagios, etc.)

For details on route implementation and API endpoints, see [REST API](#9).

## Performance Considerations

### Statistics Generation Performance

Statistics generation is a resource-intensive operation that queries large portions of the database. Performance optimizations include:

1. **Read-Only Sessions**: Statistics queries use read-only database sessions to avoid locking and minimize transaction overhead
2. **Sequential Processing**: Statistics are generated sequentially rather than in parallel to avoid overwhelming the database
3. **Result Caching**: Generated statistics are persisted in the `StatsEntry` table, eliminating the need for repeated expensive queries
4. **Filtering Early**: Query filters are applied at the database level using `filter_by()` clauses rather than post-processing results

Sources: [src/statistic/update.py:28-41](), [src/storage/db_interface_stats.py:64-72]()

### Benchmark Timing

The statistics generation process includes automatic benchmarking. The time required to generate all statistics is recorded in the `general` statistics:

```python
benchmark = stats['creation_time'] - start_time
stats['benchmark'] = benchmark
logging.info(f'time to create stats: {time_format(benchmark)}')
```

This benchmark is displayed in the web interface footer, providing visibility into statistics generation performance.

Sources: [src/statistic/update.py:60-62](), [src/web_interface/templates/show_statistic.html:276-279]()

### Query Optimization Techniques

The database interface employs several SQL optimization techniques:

- **Aggregation Functions**: Use of `func.count()`, `func.sum()`, `func.avg()` pushes computation to the database
- **Subqueries and CTEs**: Complex statistics use subqueries to pre-filter or transform data
- **Array Operations**: `unnest()` and `jsonb_array_elements()` efficiently process array columns
- **Aliasing**: Table aliases prevent ambiguity in multi-join queries
- **Grouping**: `GROUP BY` clauses aggregate data at the database level

Sources: [src/storage/db_interface_stats.py:163-270]()

## Usage Patterns

### Manual Statistics Update

Statistics can be manually updated using a dedicated update script or management command. This is useful after bulk imports or significant database changes.

### Periodic Updates

For production deployments, statistics should be updated on a regular schedule (e.g., daily or weekly) using cron or a similar scheduler. The update frequency depends on:
- Database size and query performance
- Freshness requirements for statistics
- System load patterns

### Filtered Analysis

Users can generate statistics for specific firmware subsets through the web interface by selecting device class and vendor filters. This enables comparative analysis:
- Security posture by vendor
- Architecture distribution by device class
- Vulnerability prevalence in specific firmware families

Sources: [src/web_interface/templates/show_statistic.html:25-53]()

## Storage Schema

Statistics are stored in the `StatsEntry` table with the following structure:

```
StatsEntry
├── name (TEXT, PRIMARY KEY) - Statistic identifier (e.g., 'general', 'file_type')
└── data (JSONB) - Statistic content as structured JSON
```

The JSONB column allows for flexible storage of nested statistics while maintaining queryability. Each statistic category has its own row identified by the `name` field.

Sources: [src/storage/db_interface_stats.py:26-37]()

---

