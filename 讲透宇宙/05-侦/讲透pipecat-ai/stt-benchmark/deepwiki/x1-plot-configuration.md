<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · extra page Plot Configuration · fetched 2026-11-25 -->

# Plot Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/README.md](scripts/README.md)
- [scripts/pareto-frontier-plot.py](scripts/pareto-frontier-plot.py)
- [scripts/plot-config.json](scripts/plot-config.json)

</details>



This page documents how to configure the Pareto frontier plot generation using `plot-config.json` and command-line arguments. It covers all available configuration options, precedence rules, and common customization scenarios.

For understanding the plots themselves, see [Pareto Frontier Plots](#7.3). For interpreting the metrics displayed, see [Statistical Analysis](#7.2).

---

## Overview

The `pareto-frontier-plot.py` script supports two configuration methods:

1. **Command-line arguments** — Direct flags for one-off customization
2. **JSON configuration file** — Reusable configuration for consistent plot generation

CLI arguments always take precedence over config file values, which in turn override built-in defaults. This allows maintaining a baseline configuration in a file while making targeted adjustments via CLI flags.

**Sources:** [scripts/pareto-frontier-plot.py:297-334](), [scripts/README.md:1-62]()

---

## Configuration Resolution Flow

```mermaid
flowchart TD
    CLI["CLI Arguments<br/>(argparse)"]
    File["Config File<br/>(JSON)"]
    Defaults["Built-in Defaults"]
    
    Parse["parse_args()"]
    LoadConfig["load_config_file()"]
    
    Resolve["Configuration Resolution"]
    
    OutputFinal["output: Path"]
    LatencyFinal["latency: list[str]"]
    ServicesFinal["services: list[str] | None"]
    DisplayFinal["display_names: dict[str, str]"]
    ShowFinal["show: bool"]
    
    CLI --> Parse
    File --> LoadConfig
    
    Parse --> Resolve
    LoadConfig --> Resolve
    Defaults --> Resolve
    
    Resolve -->|"args.output or file_config.get('output', 'assets/')"| OutputFinal
    Resolve -->|"args.latency or file_config.get('latency', ['median', 'p95'])"| LatencyFinal
    Resolve -->|"args.services or file_config.get('services', None)"| ServicesFinal
    Resolve -->|"file_config.get('display_names', {})"| DisplayFinal
    Resolve -->|"args.show if not None else file_config.get('show', False)"| ShowFinal
    
    OutputFinal --> Execute["plot_pareto_frontier()"]
    LatencyFinal --> Execute
    ServicesFinal --> Execute
    DisplayFinal --> Execute
    ShowFinal --> Execute
```

**Configuration Priority (highest to lowest):**
1. CLI arguments (if provided)
2. Config file values (if file specified and key present)
3. Default values

**Sources:** [scripts/pareto-frontier-plot.py:336-348]()

---

## Configuration File Format

The config file uses JSON format and supports five optional keys. All keys can be omitted to use defaults.

### JSON Schema

```mermaid
graph TB
    ConfigFile["plot-config.json"]
    
    Services["services<br/>list of strings"]
    DisplayNames["display_names<br/>object (dict)"]
    Latency["latency<br/>string or array"]
    Output["output<br/>string (path)"]
    Show["show<br/>boolean"]
    
    ConfigFile --> Services
    ConfigFile --> DisplayNames
    ConfigFile --> Latency
    ConfigFile --> Output
    ConfigFile --> Show
    
    Services -->|"filter_services()"| FilteredData["Filtered service data"]
    DisplayNames -->|"apply_display_names()"| RemappedData["Remapped service keys"]
    Latency -->|Controls| MetricLoop["Metric iteration loop"]
    Output -->|Determines| PathLogic["Output path logic"]
    Show -->|"plt.show()"| Interactive["Interactive display"]
    
    FilteredData --> PlotGeneration["plot_pareto_frontier()"]
    RemappedData --> PlotGeneration
    MetricLoop --> PlotGeneration
    PathLogic --> PlotGeneration
    Interactive --> PlotGeneration
```

**Sources:** [scripts/pareto-frontier-plot.py:236-258](), [scripts/plot-config.json:1-29]()

### Configuration Keys

| Key | Type | Description | Default |
|-----|------|-------------|---------|
| `services` | `list[str]` | Service names to include in plot | All available services |
| `display_names` | `dict[str, str]` | Maps service keys to display labels | No remapping (use service keys) |
| `latency` | `str` or `list[str]` | Latency metrics to plot: `"median"`, `"p95"`, `"p99"`, or array | `["median", "p95"]` |
| `output` | `str` | Output file path or directory | `"assets/"` |
| `show` | `bool` | Display plot interactively after generation | `false` |

**Sources:** [scripts/README.md:53-61]()

### Example Configuration

```json
{
  "services": ["deepgram", "assemblyai", "soniox"],
  "display_names": {
    "deepgram": "Deepgram",
    "assemblyai": "AssemblyAI",
    "soniox": "Soniox"
  },
  "latency": ["median", "p95"],
  "output": "assets/",
  "show": false
}
```

**Sources:** [scripts/README.md:39-51](), [scripts/plot-config.json:1-29]()

---

## CLI Arguments

### Argument Reference Table

| Flag | Description | Type | Default |
|------|-------------|------|---------|
| `-o`, `--output` | Output file path or directory | `str` | `"assets/"` |
| `-l`, `--latency` | Latency metrics to plot (space-separated) | `list[str]` | `["median", "p95"]` |
| `-s`, `--services` | Services to include (space-separated) | `list[str]` | All available |
| `-c`, `--config` | Path to JSON config file | `str` | None |
| `--show` | Display plot interactively | `flag` | `false` |

**Sources:** [scripts/pareto-frontier-plot.py:297-334](), [scripts/README.md:23-32]()

### Usage Examples

```bash
# Plot all services using defaults
python scripts/pareto-frontier-plot.py

# Plot specific services
python scripts/pareto-frontier-plot.py -s deepgram assemblyai soniox

# Use config file
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json

# Config file with CLI override
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json --latency p95

# Plot only P99 latency to custom path
python scripts/pareto-frontier-plot.py -l p99 -o results/p99_plot.png

# Interactive mode with specific services
python scripts/pareto-frontier-plot.py -s deepgram openai_realtime --show
```

**Sources:** [scripts/README.md:9-21]()

---

## Configuration Options Detail

### Services Filtering

The `services` option controls which STT services appear in the plot.

**Behavior:**
- Matching is case-insensitive
- Services must exist in database with both benchmark and WER results
- Missing services trigger a warning listing available services

**Code Flow:**

```mermaid
flowchart LR
    Input["services config<br/>['deepgram', 'assemblyai']"]
    
    GetData["get_data_from_db()"]
    AllData["data: dict<br/>{service: metrics}"]
    
    Filter["filter_services(data, services)"]
    
    Lowercase["Build case-insensitive lookup<br/>available = {k.lower(): k}"]
    Match["Match each requested service"]
    
    Found["Add to filtered dict"]
    Missing["Add to missing list"]
    
    Warn["Print warning if missing"]
    Return["Return filtered data"]
    
    Input --> Filter
    GetData --> AllData
    AllData --> Filter
    
    Filter --> Lowercase
    Lowercase --> Match
    Match -->|Found| Found
    Match -->|Not found| Missing
    
    Missing --> Warn
    Found --> Return
    Warn --> Return
```

**Implementation:** [scripts/pareto-frontier-plot.py:271-294]()

**Sources:** [scripts/pareto-frontier-plot.py:271-294](), [scripts/pareto-frontier-plot.py:356-361]()

### Display Names Remapping

The `display_names` option remaps service keys to human-friendly labels for plot rendering.

**Behavior:**
- Matching is case-insensitive on service keys
- Only affects plot labels, not database queries
- Services without a mapping retain their original key

**Example:**
```json
{
  "display_names": {
    "openai_realtime": "OpenAI",
    "deepgram": "Deepgram",
    "assemblyai": "AssemblyAI"
  }
}
```

The service stored as `"openai_realtime"` in the database will appear as `"OpenAI"` on the plot.

**Implementation:** [scripts/pareto-frontier-plot.py:261-268]()

**Sources:** [scripts/pareto-frontier-plot.py:261-268](), [scripts/pareto-frontier-plot.py:363-365]()

### Latency Metrics

The `latency` option determines which TTFS percentiles to plot. Each metric generates a separate plot file.

**Available Metrics:**

```mermaid
graph LR
    LatencyConfig["latency config"]
    
    Median["median<br/>ttfb_median<br/>TTFS Median"]
    P95["p95<br/>ttfb_p95<br/>TTFS P95"]
    P99["p99<br/>ttfb_p99<br/>TTFS P99"]
    
    MedianPlot["stt_pareto_frontier.png"]
    P95Plot["stt_pareto_frontier_p95.png"]
    P99Plot["stt_pareto_frontier_p99.png"]
    
    LatencyConfig -->|"'median'"| Median
    LatencyConfig -->|"'p95'"| P95
    LatencyConfig -->|"'p99'"| P99
    
    Median -->|"suffix: ''"| MedianPlot
    P95 -->|"suffix: '_p95'"| P95Plot
    P99 -->|"suffix: '_p99'"| P99Plot
```

**Metric Definitions:** [scripts/pareto-frontier-plot.py:13-17]()

| Metric | Database Key | Plot Label | Filename Suffix |
|--------|--------------|------------|-----------------|
| `median` | `ttfb_median` | "TTFS Median" | `` (empty) |
| `p95` | `ttfb_p95` | "TTFS P95" | `_p95` |
| `p99` | `ttfb_p99` | "TTFS P99" | `_p99` |

**Sources:** [scripts/pareto-frontier-plot.py:13-17](), [scripts/pareto-frontier-plot.py:376-409]()

### Output Path Handling

The `output` option supports both file paths and directories with intelligent naming logic.

**Output Logic Flow:**

```mermaid
flowchart TD
    Output["output config"]
    
    CheckType{"Is directory or<br/>ends with '/'?"}
    
    Directory["Directory mode"]
    FilePath["File path mode"]
    
    CreateDir["output_path.mkdir()"]
    UseDir["Use as-is"]
    
    SingleMetric{"len(metrics) == 1?"}
    MultipleMetrics{"len(metrics) > 1?"}
    
    DirectFile["Use output path directly"]
    AppendSuffix["Append metric suffix<br/>to stem"]
    
    BuildName["default_basename + suffix + .png"]
    
    Output --> CheckType
    CheckType -->|Yes| Directory
    CheckType -->|No| FilePath
    
    Directory --> CreateDir
    CreateDir --> BuildName
    
    FilePath --> SingleMetric
    SingleMetric -->|Yes| DirectFile
    SingleMetric -->|No| MultipleMetrics
    
    MultipleMetrics --> AppendSuffix
```

**Examples:**

| Config | Metrics | Result |
|--------|---------|--------|
| `"assets/"` | `["median"]` | `assets/stt_pareto_frontier.png` |
| `"assets/"` | `["median", "p95"]` | `assets/stt_pareto_frontier.png`<br/>`assets/stt_pareto_frontier_p95.png` |
| `"results/plot.png"` | `["p95"]` | `results/plot.png` |
| `"results/plot.png"` | `["median", "p99"]` | `results/plot.png`<br/>`results/plot_p99.png` |

**Implementation:** [scripts/pareto-frontier-plot.py:390-409]()

**Sources:** [scripts/pareto-frontier-plot.py:390-409]()

### Interactive Display

The `show` option controls whether plots are displayed interactively using `matplotlib`'s display backend.

**Behavior:**
- When `true`, calls `plt.show()` after saving each plot
- Blocks execution until plot window is closed
- Useful for immediate visual feedback during development
- Does not affect plot file generation

**Implementation:** [scripts/pareto-frontier-plot.py:230-231]()

**Sources:** [scripts/pareto-frontier-plot.py:230-231]()

---

## Common Configuration Scenarios

### Production Report Generation

Consistent plot generation for documentation with specific branding:

```json
{
  "services": [
    "assemblyai",
    "deepgram",
    "google",
    "openai_realtime",
    "soniox"
  ],
  "display_names": {
    "openai_realtime": "OpenAI",
    "assemblyai": "AssemblyAI",
    "deepgram": "Deepgram",
    "google": "Google",
    "soniox": "Soniox"
  },
  "latency": ["p95"],
  "output": "docs/assets/",
  "show": false
}
```

**Sources:** [scripts/plot-config.json:1-29]()

### Quick Service Comparison

Ad-hoc comparison of two services with immediate visual feedback:

```bash
python scripts/pareto-frontier-plot.py \
  -s deepgram openai_realtime \
  -l median p95 p99 \
  --show
```

### Testing New Services

Generate plots with test database results:

```bash
# First, ensure test database has data (see section 6.3)
# Then generate plots from test results
export DB_PATH="stt_benchmark_data/test_results.db"
python scripts/pareto-frontier-plot.py -o test_plots/ --show
```

---

## Data Source Integration

The plot script reads metrics directly from the database using the `Database` class:

```mermaid
flowchart TB
    Script["pareto-frontier-plot.py"]
    
    GetData["get_data_from_db()"]
    DB["Database()<br/>storage/database.py"]
    
    Initialize["db.initialize()"]
    GetServices["db.get_services_with_results()"]
    GetTranscript["db.get_service_transcript_stats()"]
    GetWER["db.get_service_summary()"]
    
    ResultsDB[("results.db<br/>or test_results.db")]
    
    BenchmarkTable["benchmark_results table<br/>(TTFS data)"]
    WERTable["wer_metrics table<br/>(WER data)"]
    
    Combine["Combine metrics<br/>into data dict"]
    
    Script --> GetData
    GetData --> DB
    DB --> Initialize
    Initialize --> ResultsDB
    
    GetData --> GetServices
    GetServices --> ResultsDB
    
    GetData --> GetTranscript
    GetTranscript --> BenchmarkTable
    
    GetData --> GetWER
    GetWER --> WERTable
    
    GetTranscript --> Combine
    GetWER --> Combine
    
    Combine -->|"Convert to ms/percentage"| DataDict["data: dict[str, dict]<br/>{service: {ttfb_*, pooled_wer}}"]
```

**Key Database Queries:**
- `get_services_with_results()` — Returns list of (service_name, model_name) tuples
- `get_service_transcript_stats()` — Returns TTFS percentiles (median, P95, P99) in seconds
- `get_service_summary()` — Returns pooled WER as decimal (0.0-1.0)

**Unit Conversions:** [scripts/pareto-frontier-plot.py:36-41]()
- TTFS: seconds → milliseconds (`* 1000`)
- WER: decimal → percentage (`* 100`)

**Sources:** [scripts/pareto-frontier-plot.py:20-46]()

---

## Error Handling

### Missing Services

When requested services don't exist in the database:

```
Warning: services not found in data: groq, whisper
Available services: assemblyai, aws, azure, deepgram, google, openai_realtime
```

The script continues with available services rather than failing.

**Sources:** [scripts/pareto-frontier-plot.py:290-292]()

### Invalid Latency Metrics

```bash
python scripts/pareto-frontier-plot.py -l average p50
# Output:
# Invalid latency metrics: average, p50
# Valid options: median, p95, p99
```

**Sources:** [scripts/pareto-frontier-plot.py:383-387]()

### Missing Config File

```bash
python scripts/pareto-frontier-plot.py -c nonexistent.json
# Output:
# Config file not found: nonexistent.json
```

**Sources:** [scripts/pareto-frontier-plot.py:247-249]()

### Invalid JSON

```bash
python scripts/pareto-frontier-plot.py -c malformed.json
# Output:
# Invalid JSON in config file: Expecting ',' delimiter: line 5 column 3 (char 89)
```

**Sources:** [scripts/pareto-frontier-plot.py:254-256]()

### No Data Available

When database has no services with both benchmark and WER results:

```
No data found. Run benchmarks and WER calculation first.
```

**Sources:** [scripts/pareto-frontier-plot.py:352-354]()

---

## Dependencies

The plotting script requires additional Python packages not included in the core benchmark dependencies:

| Package | Purpose | Install Command |
|---------|---------|-----------------|
| `matplotlib` | Plot rendering | `uv add matplotlib` |
| `adjustText` | Label positioning to avoid overlaps | `uv add adjustText` |

These are optional dependencies—only needed if generating plots.

**Import Error Handling:** [scripts/pareto-frontier-plot.py:56-65]()

**Sources:** [scripts/pareto-frontier-plot.py:56-65]()

---

