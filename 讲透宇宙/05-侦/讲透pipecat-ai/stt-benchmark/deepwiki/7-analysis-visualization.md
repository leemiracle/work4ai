<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 7 Analysis & Visualization · fetched 2026-11-25 -->

# Analysis & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [scripts/README.md](scripts/README.md)

</details>



This page describes the analysis and visualization capabilities of the STT Benchmark system. It covers the `report` command for generating service comparisons, statistical analysis methods used to aggregate TTFS and WER metrics, and the Pareto frontier plotting tools for visualizing latency vs accuracy trade-offs.

For information about running a complete benchmarking workflow that produces data for analysis, see [Complete Benchmarking Workflow](#6.1). For details on interpreting WER quality tiers and semantic evaluation, see [WER Quality Tiers](#5.3).

---

## Understanding Reports

The `report` command generates three types of output: service comparison tables, detailed service reports with validation summaries, and CSV exports for external analysis.

### Service Comparison Tables

The default `report` command generates a formatted comparison table showing all benchmarked services:

```bash
uv run stt-benchmark report
```

**Output structure:**

| Column | Data Source | Description |
|--------|-------------|-------------|
| `Transcripts` | `benchmark_results` table | Percentage of samples with successful transcriptions |
| `Perfect` | `wer_metrics` table | Percentage of samples with 0% semantic WER |
| `WER Mean` | `wer_metrics` table | Average WER across all samples |
| `Pooled WER` | Calculated | Weighted WER (total errors / total reference words) |
| `TTFS Median` | `benchmark_results` table | Median time from speech end to final transcript |
| `TTFS P95` | `benchmark_results` table | 95th percentile TTFS |
| `TTFS P99` | `benchmark_results` table | 99th percentile TTFS |

The comparison table allows quick identification of services that excel in specific metrics. Services are sorted by pooled WER by default.

**Sources:** [README.md:1-50](), [docs/analysis.md:156-174]()

### Detailed Service Reports

The `--service` flag generates a detailed report for a specific service:

```bash
uv run stt-benchmark report --service deepgram
```

This creates two files in `stt_benchmark_data/`:
- `validation_summary.txt` - Statistics, outliers, and sample analysis
- `validation_full.csv` - Per-sample data with all metrics

**Validation summary contents:**
- Service configuration and sample count
- WER distribution statistics (mean, median, percentiles)
- TTFS distribution statistics
- Duration-based breakdowns (short/medium/long utterances)
- Top error samples with audio references

**CSV export columns:**
- `sample_id` - Audio sample identifier
- `duration` - Audio duration in seconds
- `ground_truth` - Reference transcription
- `transcription` - Service output
- `wer` - Semantic WER percentage
- `ttfb_seconds` - TTFS latency
- `error` - Error message if transcription failed

**Sources:** [docs/analysis.md:176-198](), [README.md:202-210]()

### Error Analysis Mode

The `--errors` flag displays the worst-performing samples:

```bash
uv run stt-benchmark report --service deepgram --errors 10
```

This outputs a table showing:
- Sample ID and duration
- Ground truth text
- Service transcription
- WER percentage
- Error breakdown (substitutions, deletions, insertions)

Error analysis helps identify:
- Systematic transcription failures (e.g., specific accents, background noise)
- Potential ground truth errors requiring correction
- Audio quality issues in specific samples

**Sources:** [docs/analysis.md:187-198]()

---

## Report Generation Data Flow

```mermaid
graph TB
    subgraph "Database Tables"
        SamplesTable["samples table<br/>• sample_id<br/>• duration<br/>• audio_path"]
        BenchmarkTable["benchmark_results table<br/>• sample_id<br/>• service_name<br/>• ttfb_seconds<br/>• transcription<br/>• error"]
        GroundTruthTable["ground_truths table<br/>• sample_id<br/>• text"]
        WERTable["wer_metrics table<br/>• sample_id<br/>• service_name<br/>• wer<br/>• substitutions<br/>• deletions<br/>• insertions"]
    end
    
    subgraph "CLI Commands"
        ReportAll["report command<br/>comparison table"]
        ReportService["report --service<br/>detailed analysis"]
        ReportErrors["report --service --errors<br/>worst samples"]
    end
    
    subgraph "Analysis Components"
        StatCalc["Statistical Aggregation<br/>• Mean/Median/Percentiles<br/>• Pooled WER<br/>• Duration buckets"]
        TableGen["Table Generation<br/>rich library formatting"]
        CSVExport["CSV Writer<br/>validation_full.csv"]
        SummaryWriter["Summary Writer<br/>validation_summary.txt"]
    end
    
    BenchmarkTable --> ReportAll
    WERTable --> ReportAll
    SamplesTable --> ReportAll
    
    ReportAll --> StatCalc
    StatCalc --> TableGen
    TableGen --> ComparisonOutput["Console Output<br/>Service Comparison Table"]
    
    BenchmarkTable --> ReportService
    WERTable --> ReportService
    GroundTruthTable --> ReportService
    SamplesTable --> ReportService
    
    ReportService --> StatCalc
    StatCalc --> CSVExport
    StatCalc --> SummaryWriter
    
    CSVExport --> ValidationCSV["stt_benchmark_data/<br/>validation_full.csv"]
    SummaryWriter --> ValidationSummary["stt_benchmark_data/<br/>validation_summary.txt"]
    
    ReportErrors --> StatCalc
    StatCalc --> TableGen
    TableGen --> ErrorOutput["Console Output<br/>Top Error Samples"]
```

**Sources:** [docs/analysis.md:1-20](), [README.md:186-198]()

---

## Statistical Analysis

The system aggregates per-sample metrics into statistical summaries for service evaluation. Key analyses include pooled WER, TTFS percentiles, and duration-based breakdowns.

### Pooled WER Calculation

**Pooled WER** provides a weighted average that accounts for varying utterance lengths. Unlike mean WER (which averages per-sample WER percentages), pooled WER calculates:

```
Pooled WER = (Total Errors Across All Samples) / (Total Reference Words Across All Samples)
```

**Why pooled WER matters:**
- More stable with small sample sizes
- Gives appropriate weight to longer utterances
- Better represents overall accuracy across diverse audio lengths
- Less sensitive to outliers than mean WER

**Example calculation:**

| Sample | Reference Words | Errors | Sample WER |
|--------|----------------|--------|------------|
| 1 | 50 | 2 | 4.0% |
| 2 | 10 | 1 | 10.0% |
| 3 | 40 | 1 | 2.5% |

- **Mean WER:** (4.0 + 10.0 + 2.5) / 3 = 5.5%
- **Pooled WER:** (2 + 1 + 1) / (50 + 10 + 40) = 4.0%

The pooled WER correctly weights the 50-word sample more heavily than the 10-word sample.

**Sources:** [README.md:36-48](), [docs/analysis.md:238-264]()

### TTFS Percentile Statistics

The system calculates three TTFS percentiles for each service:

| Metric | Calculation | Use Case |
|--------|-------------|----------|
| **TTFS Median** | 50th percentile | Typical latency for most interactions |
| **TTFS P95** | 95th percentile | **Most important** - captures worst 5% of latencies |
| **TTFS P99** | 99th percentile | Extreme worst-case scenarios |

**Why P95 matters most for production:**

The P95 metric is highlighted in reports because even 5% of high-latency interactions can break conversational flow in voice agents. A service with excellent median (250ms) but poor P95 (1500ms) will feel inconsistent to users. The P99 value from benchmarking can be used directly in Pipecat's `ttfs_p99_latency` configuration.

**Sources:** [README.md:22-50](), [docs/analysis.md:238-248]()

### Duration-Based Breakdowns

Detailed service reports (`--service`) include analysis by utterance length:

| Duration Bucket | Range | Analysis Purpose |
|----------------|-------|------------------|
| **Short** | < 3 seconds | Quick responses, commands |
| **Medium** | 3-10 seconds | Typical conversational turns |
| **Long** | > 10 seconds | Extended speech, explanations |

Services may show different TTFS/WER characteristics across duration buckets. For example:
- Some services have consistent TTFS regardless of duration
- Others show increased latency on longer utterances
- WER may improve on longer utterances (more context) or degrade (accumulated errors)

**Sources:** [docs/analysis.md:238-264]()

---

## Statistical Analysis Implementation

```mermaid
graph TB
    subgraph "Input Data Queries"
        QueryWER["SELECT sample_id, service_name,<br/>wer, substitutions, deletions,<br/>insertions, reference_words<br/>FROM wer_metrics"]
        QueryTTFS["SELECT sample_id, service_name,<br/>ttfb_seconds, duration<br/>FROM benchmark_results<br/>WHERE error IS NULL"]
        QuerySamples["SELECT sample_id, duration<br/>FROM samples"]
    end
    
    subgraph "Aggregation Functions"
        CalcPooledWER["Pooled WER:<br/>SUM(sub+del+ins) /<br/>SUM(reference_words)"]
        CalcMeanWER["Mean WER:<br/>AVG(wer)"]
        CalcPerfect["Perfect Transcripts:<br/>COUNT(wer = 0) / COUNT(*)"]
        CalcPercentiles["TTFS Percentiles:<br/>numpy.percentile([50, 95, 99])"]
        CalcMedian["TTFS Median:<br/>numpy.median(ttfb_seconds)"]
        DurationBucket["Duration Bucketing:<br/>< 3s, 3-10s, > 10s"]
    end
    
    subgraph "Output Formats"
        CompTable["Comparison Table<br/>rich.table.Table"]
        StatsDict["Statistics Dictionary<br/>Python dict"]
        CSVRows["CSV Row Generator<br/>per-sample data"]
    end
    
    QueryWER --> CalcPooledWER
    QueryWER --> CalcMeanWER
    QueryWER --> CalcPerfect
    QueryTTFS --> CalcPercentiles
    QueryTTFS --> CalcMedian
    QuerySamples --> DurationBucket
    
    CalcPooledWER --> CompTable
    CalcMeanWER --> CompTable
    CalcPerfect --> CompTable
    CalcPercentiles --> CompTable
    CalcMedian --> CompTable
    
    CalcPooledWER --> StatsDict
    CalcMeanWER --> StatsDict
    CalcPercentiles --> StatsDict
    DurationBucket --> StatsDict
    
    QueryWER --> CSVRows
    QueryTTFS --> CSVRows
    QuerySamples --> CSVRows
    
    CompTable --> ConsoleRender["Console Output<br/>formatted table"]
    StatsDict --> SummaryFile["validation_summary.txt"]
    CSVRows --> CSVFile["validation_full.csv"]
```

**Sources:** [docs/analysis.md:305-343]()

---

## Pareto Frontier Plots

Pareto frontier plots visualize the trade-off between TTFS latency (x-axis) and Semantic WER (y-axis). Services on the Pareto frontier represent optimal choices - no other service offers better latency *and* accuracy simultaneously.

### What Pareto Frontiers Show

The frontier identifies services that are **Pareto efficient** - improving one metric (latency or accuracy) requires accepting worse performance on the other metric. Services not on the frontier are **dominated** by frontier services on both metrics.

**Example interpretation:**

```
Low WER (accurate)
        ↑
        │  ● Service A (frontier)
        │     
        │           ○ Service B (dominated by A and C)
        │
        │                    ● Service C (frontier)
        │                                             
        └──────────────────────────────────────────→ Low TTFS (fast)
```

- **Service A:** Best accuracy, slower latency
- **Service C:** Best latency, lower accuracy  
- **Service B:** Worse than A on accuracy, worse than C on latency (dominated)

**Sources:** [README.md:22-34](), [scripts/README.md:1-62]()

### Generating Plots

The `pareto-frontier-plot.py` script generates scatter plots with Pareto frontier overlays:

```bash
# Plot all services with default settings (median and P95)
python scripts/pareto-frontier-plot.py

# Plot specific services
python scripts/pareto-frontier-plot.py -s deepgram assemblyai soniox

# Plot only P95 latency
python scripts/pareto-frontier-plot.py --latency p95

# Plot multiple latency metrics
python scripts/pareto-frontier-plot.py --latency median p95 p99

# Custom output location
python scripts/pareto-frontier-plot.py -o results/pareto_plot.png

# Display plot interactively
python scripts/pareto-frontier-plot.py --show
```

**CLI Arguments:**

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output` | Output file path or directory | `assets/` |
| `-l`, `--latency` | Latency metrics: `median`, `p95`, `p99` (space-separated) | `median p95` |
| `-s`, `--services` | Services to include (space-separated) | All available |
| `-c`, `--config` | Path to JSON config file | None |
| `--show` | Display plot interactively (matplotlib window) | Off |

When multiple latency metrics are specified, the script generates separate plots (e.g., `stt_pareto_frontier.png` for median, `stt_pareto_frontier_p95.png` for P95).

**Sources:** [scripts/README.md:1-35]()

### Plot Output Files

Default output structure when using `-o assets/`:

| Latency Metric | Filename |
|----------------|----------|
| Median | `assets/stt_pareto_frontier.png` |
| P95 | `assets/stt_pareto_frontier_p95.png` |
| P99 | `assets/stt_pareto_frontier_p99.png` |

If `-o` specifies a file path (e.g., `-o my_plot.png`), that exact filename is used for a single plot.

**Sources:** [scripts/README.md:23-35](), [README.md:22-34]()

---

## Plot Configuration

The `plot-config.json` file provides repeatable plot generation with stored settings. CLI arguments always override config file values.

### Configuration File Structure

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

**Configuration Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `services` | List of strings | Service identifiers to include in plots |
| `display_names` | Dictionary | Maps service identifiers to human-readable labels for plot legends |
| `latency` | String or list | Latency metrics to plot: `"p95"` or `["median", "p95", "p99"]` |
| `output` | String | Output file path or directory |
| `show` | Boolean | Display plot interactively (matplotlib window) |

All keys are optional. Omitted keys fall back to script defaults (all services, median+P95 latency, `assets/` output, no interactive display).

**Sources:** [scripts/README.md:36-62]()

### Using Config Files with CLI Overrides

Config files enable consistent plot generation while allowing ad-hoc customization:

```bash
# Use config file defaults
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json

# Override latency metric from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json --latency p99

# Override output location from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json -o custom_plots/

# Override services from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json -s deepgram openai
```

**Precedence order:**
1. CLI arguments (highest priority)
2. Config file values
3. Script defaults (lowest priority)

This design supports version-controlled plot configurations while maintaining CLI flexibility for one-off variations.

**Sources:** [scripts/README.md:20-35]()

---

## Pareto Plot Generation Pipeline

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLIArgs["CLI Arguments<br/>-s, -l, -o, --show"]
        ConfigFile["plot-config.json<br/>services, latency,<br/>display_names"]
        Defaults["Script Defaults<br/>median+p95,<br/>all services"]
    end
    
    subgraph "Database Queries"
        QueryPooledWER["Query Pooled WER:<br/>SELECT service_name,<br/>SUM(errors)/SUM(ref_words)<br/>FROM wer_metrics<br/>GROUP BY service_name"]
        QueryTTFS["Query TTFS Percentiles:<br/>SELECT service_name,<br/>PERCENTILE(ttfb_seconds)<br/>FROM benchmark_results<br/>WHERE error IS NULL"]
    end
    
    subgraph "Plot Generation"
        DataPoints["Create Scatter Points:<br/>(TTFS, WER) tuples<br/>per service"]
        ParetoCalc["Calculate Pareto Frontier:<br/>Find non-dominated services"]
        ParetoLine["Draw Frontier Line:<br/>Connect frontier services<br/>in sorted order"]
        Labels["Add Service Labels:<br/>Use display_names from config"]
    end
    
    subgraph "Output Files"
        MedianPlot["stt_pareto_frontier.png<br/>Median TTFS vs WER"]
        P95Plot["stt_pareto_frontier_p95.png<br/>P95 TTFS vs WER"]
        P99Plot["stt_pareto_frontier_p99.png<br/>P99 TTFS vs WER"]
    end
    
    CLIArgs -->|Highest priority| MergeConfig["Merge Configuration<br/>CLI > Config > Defaults"]
    ConfigFile -->|Medium priority| MergeConfig
    Defaults -->|Lowest priority| MergeConfig
    
    MergeConfig --> QueryPooledWER
    MergeConfig --> QueryTTFS
    
    QueryPooledWER --> DataPoints
    QueryTTFS --> DataPoints
    
    DataPoints --> ParetoCalc
    ParetoCalc --> ParetoLine
    MergeConfig --> Labels
    
    ParetoLine --> PlotRender["Render Plot<br/>matplotlib"]
    Labels --> PlotRender
    
    PlotRender -->|If 'median' in latency| MedianPlot
    PlotRender -->|If 'p95' in latency| P95Plot
    PlotRender -->|If 'p99' in latency| P99Plot
    
    PlotRender -.->|If --show| Interactive["Interactive Display<br/>matplotlib.pyplot.show()"]
```

**Sources:** [scripts/README.md:1-62]()

---

## Interpreting Analysis Results

### Key Interpretation Guidelines

**TTFS Latency Ranges:**

| TTFS Range | Assessment | Use Case |
|------------|------------|----------|
| < 300ms | Excellent | Real-time conversational agents |
| 300-500ms | Good | Most voice applications |
| 500-800ms | Fair | Acceptable for non-real-time use |
| > 800ms | Poor | May disrupt conversational flow |

**Semantic WER Ranges:**

| WER Range | Assessment | Implications |
|-----------|------------|--------------|
| < 3% | Excellent | Minimal impact on downstream LLM |
| 3-5% | Good | Occasional errors, usually recoverable |
| 5-10% | Fair | Noticeable accuracy issues |
| > 10% | Poor | Significant transcription problems |

**Comparing Mean vs Pooled WER:**
- **High mean, low pooled:** Outlier samples with very high WER skew the average
- **Low mean, high pooled:** Errors concentrated in long utterances (weighted heavily)
- **Similar values:** Consistent accuracy across utterance lengths

**Sample Count Requirements:**
- **< 50 samples:** Insufficient for statistical significance
- **100+ samples:** Adequate for service comparison
- **500+ samples:** Recommended for production decision-making
- **1000+ samples:** High confidence in percentile metrics

**Sources:** [docs/analysis.md:238-264]()

---

