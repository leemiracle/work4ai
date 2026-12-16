<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 9 Telemetry System · fetched 2026-11-19 -->

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

The Telemetry System provides privacy-preserving usage analytics for `pyannote.audio`, allowing the development team to understand how the library is used while protecting user privacy. This document covers the telemetry architecture, what data is collected, privacy preservation mechanisms, and configuration options.

For information about model loading, see [Loading from Multiple Sources](#7.1). For Hugging Face Hub integration details, see [Hugging Face Hub Integration](#7.2).

---

## Overview

The telemetry system was introduced in version 4.0.0 as an optional feature that collects anonymous usage metrics. It operates on an opt-in/opt-out basis and is designed to be non-intrusive, collecting only aggregated, anonymized data about pipeline and model usage patterns.

**Key Characteristics:**
- **Privacy-preserving**: No user-identifying information is collected
- **Optional**: Can be disabled at any time
- **Anonymous**: All tracked data is aggregated and anonymized
- **Transparent**: Clear documentation of what is tracked
- **Configurable**: Multiple configuration methods available

**Sources:** [CHANGELOG.md:82-85](), [README.md:112-182]()

---

## Data Collection

### Tracked Information

The telemetry system collects two categories of information: pipeline/model loading events and pipeline execution metrics.

#### Model and Pipeline Loading

When `Pipeline.from_pretrained({origin})` or `Model.from_pretrained({origin})` is called, the system tracks:

| Data Point | Description | Privacy Approach |
|------------|-------------|------------------|
| **Origin** | Source of the pipeline/model | Privacy-preserving categorization (see below) |
| **Pipeline Class** | Python class name | Example: `pyannote.audio.pipelines.SpeakerDiarization` |

**Origin Privacy Preservation:**
- **Official pyannote/pyannoteAI models**: Tracked as exact origin (e.g., `pyannote/speaker-diarization-community-1`)
- **Third-party Hugging Face models**: Tracked as `huggingface` (anonymous)
- **Local files/directories**: Tracked as `local` (anonymous)

#### Pipeline Execution

For each file processed through a pipeline, the system tracks:

| Metric | Description | Applicability |
|--------|-------------|---------------|
| **File duration** | Duration in seconds | All pipelines |
| **num_speakers** | Specified number of speakers | Speaker diarization pipelines |
| **min_speakers** | Minimum speaker count | Speaker diarization pipelines |
| **max_speakers** | Maximum speaker count | Speaker diarization pipelines |

**Sources:** [README.md:116-131]()

---

## Architecture

```mermaid
graph TB
    subgraph UserCode["User Code"]
        UserApp["User Application"]
    end
    
    subgraph PyannoteCore["pyannote.audio Core"]
        PipelineFromPretrained["Pipeline.from_pretrained()"]
        ModelFromPretrained["Model.from_pretrained()"]
        PipelineCall["Pipeline.__call__()"]
    end
    
    subgraph TelemetryModule["pyannote.audio.telemetry"]
        SetTelemetryMetrics["set_telemetry_metrics()"]
        ConfigManager["Configuration Manager"]
        MetricsCollector["Metrics Collector<br/>(src/pyannote/audio/telemetry/metrics.py)"]
        PrivacyFilter["Privacy Filter"]
    end
    
    subgraph ConfigSources["Configuration Sources"]
        EnvVar["PYANNOTE_METRICS_ENABLED<br/>environment variable"]
        ConfigFile["Telemetry Config File<br/>(persistent storage)"]
        SessionState["Session State<br/>(runtime)"]
    end
    
    subgraph ExternalServices["External Services"]
        OpenTelemetry["OpenTelemetry<br/>OTLP Exporter"]
    end
    
    UserApp --> PipelineFromPretrained
    UserApp --> ModelFromPretrained
    UserApp --> PipelineCall
    
    PipelineFromPretrained --> MetricsCollector
    ModelFromPretrained --> MetricsCollector
    PipelineCall --> MetricsCollector
    
    MetricsCollector --> PrivacyFilter
    PrivacyFilter --> OpenTelemetry
    
    ConfigManager --> EnvVar
    ConfigManager --> ConfigFile
    ConfigManager --> SessionState
    
    SetTelemetryMetrics --> ConfigManager
    MetricsCollector --> ConfigManager
    
    UserApp -.->|"configure"| SetTelemetryMetrics
```

**Telemetry System Architecture**

The telemetry system integrates at key entry points where pipelines and models are loaded or executed via `Pipeline.from_pretrained()`, `Model.from_pretrained()`, and `Pipeline.__call__()`. The Configuration Manager determines whether telemetry is enabled by checking the hierarchy of configuration sources. The Privacy Filter (implemented in `src/pyannote/audio/telemetry/metrics.py`) ensures all collected data meets privacy-preserving requirements before transmission via OpenTelemetry.

**Sources:** [README.md:112-182](), [CHANGELOG.md:82-85](), [README.md:130]()

---

## Configuration System

### Configuration Hierarchy

Telemetry configuration follows a three-tier hierarchy:

```mermaid
graph LR
    Check1{"Environment Variable<br/>PYANNOTE_METRICS_ENABLED<br/>set?"}
    Check2{"Session State<br/>set via<br/>set_telemetry_metrics()?"}
    Check3{"Global Config File<br/>exists?"}
    Default["Default Value<br/>(from code)"]
    
    Check1 -->|Yes| UseEnv["Use Environment Variable"]
    Check1 -->|No| Check2
    Check2 -->|Yes| UseSession["Use Session State"]
    Check2 -->|No| Check3
    Check3 -->|Yes| UseConfig["Use Config File"]
    Check3 -->|No| Default
```

**Configuration Resolution Order**

### Configuration Methods

#### 1. Environment Variable (Highest Priority)

The `PYANNOTE_METRICS_ENABLED` environment variable provides immediate, session-level control:

```bash
# Enable telemetry
export PYANNOTE_METRICS_ENABLED=1

# Disable telemetry
export PYANNOTE_METRICS_ENABLED=0
```

This method is ideal for:
- CI/CD pipelines
- Docker containers
- Temporary testing scenarios
- System-wide defaults

#### 2. Session Configuration

The `set_telemetry_metrics()` function controls telemetry for the current Python process:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable for current session only
set_telemetry_metrics(True)

# Disable for current session only
set_telemetry_metrics(False)
```

**Behavior:**
- Modifies the environment variable for consistency
- Persists only for the duration of the Python process
- Useful for notebooks and interactive development

#### 3. Global Configuration (Persistent)

The `save_choice_as_default` parameter creates a persistent configuration:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable globally across all sessions
set_telemetry_metrics(True, save_choice_as_default=True)

# Disable globally across all sessions
set_telemetry_metrics(False, save_choice_as_default=True)
```

**Behavior:**
- Writes configuration to disk
- Persists across Python sessions
- Can be overridden by environment variable or session configuration

**Sources:** [README.md:133-182]()

---

## Privacy Preservation

### Privacy-Preserving Origin Tracking

The telemetry system implements a multi-level privacy filter for pipeline and model origins:

```mermaid
graph TD
    Origin["Pipeline/Model Origin"]
    
    CheckOfficial{"Is origin from<br/>pyannote/* or<br/>pyannoteAI/*?"}
    CheckHF{"Is origin from<br/>Hugging Face Hub?"}
    CheckLocal{"Is origin a<br/>local path?"}
    
    TrackExact["Track Exact Origin<br/>(e.g., pyannote/speaker-diarization-community-1)"]
    TrackHF["Track as 'huggingface'<br/>(anonymous)"]
    TrackLocal["Track as 'local'<br/>(anonymous)"]
    
    Origin --> CheckOfficial
    CheckOfficial -->|Yes| TrackExact
    CheckOfficial -->|No| CheckHF
    CheckHF -->|Yes| TrackHF
    CheckHF -->|No| CheckLocal
    CheckLocal -->|Yes| TrackLocal
```

**Origin Privacy Filter Logic**

### Data Anonymization Principles

The telemetry system adheres to strict anonymization principles:

| Principle | Implementation |
|-----------|----------------|
| **No User Identification** | No IP addresses, usernames, hostnames, or system identifiers |
| **No File Identification** | File paths are never transmitted; only duration is tracked |
| **No Audio Content** | Audio data itself is never transmitted |
| **Aggregation Only** | All metrics are designed for aggregate analysis |
| **Categorization** | Origins are categorized rather than tracked individually |

### Verifiable Privacy

The implementation can be inspected at `pyannote/audio/telemetry/metrics.py` to verify that no identifying information is collected.

**Sources:** [README.md:116-131]()

---

## Implementation Details

### Integration Points

The telemetry system hooks into three primary entry points within the core `pyannote.audio` classes:

```mermaid
graph LR
    subgraph CoreClasses["Core Classes"]
        Pipeline["Pipeline<br/>(pyannote.audio.core.pipeline)"]
        Model["Model<br/>(pyannote.audio.core.model)"]
    end
    
    subgraph TelemetryHooks["Telemetry Hooks"]
        LoadPipelineHook["from_pretrained() hook<br/>tracks origin + class"]
        LoadModelHook["from_pretrained() hook<br/>tracks origin + class"]
        ExecutionHook["__call__() hook<br/>tracks duration + params"]
    end
    
    subgraph MetricsModule["Metrics Module"]
        MetricsImpl["src/pyannote/audio/telemetry/metrics.py"]
    end
    
    Pipeline --> LoadPipelineHook
    Model --> LoadModelHook
    Pipeline --> ExecutionHook
    
    LoadPipelineHook --> MetricsImpl
    LoadModelHook --> MetricsImpl
    ExecutionHook --> MetricsImpl
```

**Telemetry Integration Points in Code**

#### 1. Pipeline Loading Hook

**Location:** `Pipeline.from_pretrained()` class method

**Tracked Data:**
- Origin (privacy-filtered): See [Privacy Preservation](#privacy-preservation)
- Pipeline class name: Full Python class path (e.g., `pyannote.audio.pipelines.SpeakerDiarization`)

**Example Tracked Event:**
```python
{
    "event": "pipeline_load",
    "origin": "pyannote/speaker-diarization-community-1",  # for official pipelines
    "class": "pyannote.audio.pipelines.SpeakerDiarization"
}
```

#### 2. Model Loading Hook

**Location:** `Model.from_pretrained()` class method

**Tracked Data:**
- Origin (privacy-filtered): Categorized as `official`, `huggingface`, or `local`
- Model class name: Full Python class path

**Example Tracked Event:**
```python
{
    "event": "model_load",
    "origin": "huggingface",  # anonymized for third-party models
    "class": "pyannote.audio.models.segmentation.PyanNet"
}
```

#### 3. Pipeline Execution Hook

**Location:** `Pipeline.__call__()` method

**Tracked Data:**
- File duration in seconds
- Speaker constraints for `SpeakerDiarization` pipeline: `num_speakers`, `min_speakers`, `max_speakers`

**Example Tracked Event:**
```python
{
    "event": "pipeline_execution",
    "duration_seconds": 182.5,
    "num_speakers": None,
    "min_speakers": 2,
    "max_speakers": None
}
```

**Sources:** [README.md:116-131](), [README.md:124]()

### OpenTelemetry Integration

The telemetry system leverages the OpenTelemetry framework for metrics collection and transmission. As of version 4.0.1, OpenTelemetry dependencies have relaxed version constraints to improve compatibility.

```mermaid
graph LR
    subgraph PyannoteAudio["pyannote.audio"]
        MetricsCollector["src/pyannote/audio/<br/>telemetry/metrics.py"]
    end
    
    subgraph OpenTelemetrySDK["OpenTelemetry SDK"]
        MeterProvider["MeterProvider"]
        Instruments["Instruments<br/>(Counter, Histogram)"]
        Processors["Metric Processors"]
    end
    
    subgraph ExportLayer["Export Layer"]
        OTLPExporter["OTLP Exporter"]
    end
    
    subgraph Backend["Backend"]
        Collector["OpenTelemetry Collector"]
        Storage["Metrics Storage"]
    end
    
    MetricsCollector --> MeterProvider
    MeterProvider --> Instruments
    Instruments --> Processors
    Processors --> OTLPExporter
    OTLPExporter --> Collector
    Collector --> Storage
```

**OpenTelemetry Integration Flow**

The integration uses standard OpenTelemetry patterns:
- **MeterProvider**: Creates and manages metric instruments
- **Instruments**: Counter for events (e.g., pipeline loads), Histogram for values (e.g., durations)
- **OTLP Exporter**: Transmits metrics using OpenTelemetry Protocol
- **Asynchronous Transmission**: Metrics are sent without blocking pipeline execution

**Dependencies:**
- `opentelemetry-api`
- `opentelemetry-sdk`
- `opentelemetry-exporter-otlp` (for OTLP protocol)

**Version History:**
- v4.0.0: Initial OpenTelemetry integration
- v4.0.1: Relaxed version constraints on OpenTelemetry dependencies

**Sources:** [CHANGELOG.md:24](), [CHANGELOG.md:89]()

---

## Data Flow

### End-to-End Telemetry Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant TelemetryModule as "Telemetry Module"
    participant ConfigManager as "Config Manager"
    participant PrivacyFilter as "Privacy Filter"
    participant OpenTelemetry as "OpenTelemetry"
    
    User->>Pipeline: Pipeline.from_pretrained("origin")
    Pipeline->>TelemetryModule: Trigger load event
    TelemetryModule->>ConfigManager: Is telemetry enabled?
    
    alt Telemetry Enabled
        ConfigManager-->>TelemetryModule: Yes
        TelemetryModule->>PrivacyFilter: Filter origin
        PrivacyFilter-->>TelemetryModule: Filtered origin
        TelemetryModule->>OpenTelemetry: Record load event
    else Telemetry Disabled
        ConfigManager-->>TelemetryModule: No
        TelemetryModule-->>Pipeline: Skip tracking
    end
    
    Pipeline-->>User: Return pipeline
    
    User->>Pipeline: pipeline("audio.wav")
    Pipeline->>TelemetryModule: Trigger execution event
    TelemetryModule->>ConfigManager: Is telemetry enabled?
    
    alt Telemetry Enabled
        ConfigManager-->>TelemetryModule: Yes
        TelemetryModule->>OpenTelemetry: Record execution metrics
    else Telemetry Disabled
        ConfigManager-->>TelemetryModule: No
        TelemetryModule-->>Pipeline: Skip tracking
    end
    
    Pipeline-->>User: Return diarization results
```

**Telemetry Data Flow Sequence**

**Sources:** [README.md:116-131]()

---

## Configuration API Reference

### `set_telemetry_metrics()`

The primary API for configuring telemetry settings, available in `pyannote.audio.telemetry` module.

**Function Signature:**
```python
from pyannote.audio.telemetry import set_telemetry_metrics

def set_telemetry_metrics(
    enabled: bool,
    save_choice_as_default: bool = False
) -> None
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | `bool` | Required | `True` to enable telemetry, `False` to disable |
| `save_choice_as_default` | `bool` | `False` | If `True`, persist the choice across sessions in config file |

**Behavior:**
- **Always**: Sets `PYANNOTE_METRICS_ENABLED` environment variable for current process
- **If `save_choice_as_default=True`**: Writes configuration to persistent storage
- **Thread-safe**: Can be called from any thread

**Usage Examples:**

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Temporary session-only disable
set_telemetry_metrics(False)

# Permanent global disable (persists across sessions)
set_telemetry_metrics(False, save_choice_as_default=True)

# Re-enable after testing
set_telemetry_metrics(True)

# Enable globally for development
set_telemetry_metrics(True, save_choice_as_default=True)
```

**Sources:** [README.md:157-181]()

---

## Version History

### Telemetry Introduction (v4.0.0)

Telemetry was introduced in version 4.0.0 (released 2025-09-29) as part of a major release. According to the changelog, this introduced:

> "With the optional telemetry feature in `pyannote.audio`, you can choose to send anonymous usage metrics to help the `pyannote` team improve the library."

The initial implementation focused on:
- **Privacy-preserving origin tracking**: Categorizes sources as official, third-party, or local
- **Pipeline execution metrics**: Duration and speaker constraints
- **OpenTelemetry integration**: Standard observability framework
- **Multiple configuration methods**: Environment variable, session, and persistent config

### Configuration Improvements (v4.0.1)

Version 4.0.1 (released 2025-10-10) made the following improvement:

> "fix: relax version constraint on `OpenTelemetry` dependencies"

This change improved compatibility with different environments and dependency versions, making it easier to integrate `pyannote.audio` into existing projects with their own OpenTelemetry configurations.

**Sources:** [CHANGELOG.md:24](), [CHANGELOG.md:89-91]()

---

## Common Use Cases

### Disabling Telemetry in Production

For production deployments where telemetry should be disabled:

```bash
# Set environment variable in deployment config
export PYANNOTE_METRICS_ENABLED=0
```

### Enabling Telemetry for Development

To contribute usage data during development:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Enable globally on development machine
set_telemetry_metrics(True, save_choice_as_default=True)
```

### Temporary Disable for Testing

To temporarily disable telemetry for a specific test run:

```python
from pyannote.audio.telemetry import set_telemetry_metrics

# Disable for this session only
set_telemetry_metrics(False)

# Run tests...

# Re-enable after tests
set_telemetry_metrics(True)
```

### CI/CD Pipeline Configuration

In continuous integration environments:

```yaml
# GitHub Actions example
env:
  PYANNOTE_METRICS_ENABLED: 0  # Disable telemetry in CI
```

**Sources:** [README.md:133-182]()

---

## Technical Considerations

### Performance Impact

The telemetry system is designed to have minimal performance impact:
- **Asynchronous Collection**: Metrics are collected asynchronously to avoid blocking pipeline execution
- **Lightweight Events**: Only minimal metadata is collected
- **Conditional Execution**: When disabled, telemetry code paths are skipped entirely

### Network Requirements

- **Optional Connectivity**: Telemetry failures do not affect pipeline operation
- **Graceful Degradation**: Network errors are handled silently
- **No Blocking**: Telemetry never blocks the main execution thread

### Data Retention

Telemetry data is:
- Aggregated for statistical analysis
- Not linked to individual users
- Used solely for improving `pyannote.audio`

**Sources:** [README.md:112-131]()

---

