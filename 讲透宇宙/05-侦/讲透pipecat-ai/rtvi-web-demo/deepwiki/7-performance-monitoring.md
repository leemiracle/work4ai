<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 7 Performance Monitoring · fetched 2026-11-25 -->

# Performance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Latency/index.tsx](src/components/Latency/index.tsx)
- [src/components/Latency/styles.module.css](src/components/Latency/styles.module.css)
- [src/components/Session/Agent/styles.module.css](src/components/Session/Agent/styles.module.css)
- [src/components/Stats/index.tsx](src/components/Stats/index.tsx)

</details>



This document details the performance monitoring systems in the RTVI Web Demo, which track, analyze, and display real-time metrics related to conversation latency and system responsiveness. The monitoring system provides both immediate feedback through UI indicators and comprehensive statistical tracking for analysis.

For information about the specific metrics collected, see [Statistics and Metrics](#7.1).

## Overview of Performance Monitoring System

The RTVI Web Demo includes built-in performance monitoring capabilities that track various aspects of the conversation flow, including:

1. **User-to-Bot Latency** - The time between when a user stops speaking and when the bot begins responding
2. **Service Response Times** - Time to First Byte (TTFB) for various system components
3. **Speaking Status** - Real-time indicators showing whether the user or bot is currently speaking
4. **Statistical Aggregation** - Accumulation of metrics over time with statistical analysis

```mermaid
flowchart TD
    subgraph "Performance Monitoring Components"
        latency["Latency Component"]
        stats["Stats Component"]
        statsAgg["StatsAggregator"]
    end

    subgraph "Data Sources"
        vadEvents["VAD Events"]
        rtviEvents["RTVI Client Events"]
        audioLevels["Audio Level Events"]
    end

    subgraph "Metrics Displayed"
        currentLatency["Current Latency"]
        avgLatency["Average Latency"]
        ttfbMetrics["Service TTFB Metrics"]
        speakingStatus["Speaking Status Indicators"]
    end

    vadEvents --> latency
    rtviEvents --> latency
    audioLevels --> latency
    
    latency --> statsAgg
    statsAgg --> stats
    
    latency --> currentLatency
    latency --> avgLatency
    latency --> speakingStatus
    
    stats --> ttfbMetrics
```

Sources: [src/components/Latency/index.tsx:1-260](), [src/components/Stats/index.tsx:1-162]()

## Latency Monitoring System

The latency monitoring system measures the time between user speech ending and bot response beginning. This is implemented in the `Latency` component, which integrates with Voice Activity Detection (VAD) and RTVI client events.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "VAD" as vad
    participant "LatencyComponent" as latency
    participant "RTVIClient" as rtvi
    participant "StatsAggregator" as stats

    user->>vad: Speech Input
    vad->>latency: onSpeechEnd()
    Note over latency: Start Timer
    latency->>+latency: startTimer()
    rtvi->>latency: RemoteAudioLevel Event
    latency->>-latency: stopTimer()
    Note over latency: Calculate Latency
    latency->>latency: Update UI
    latency->>stats: Report Metrics
```

The latency component uses:

1. **Voice Activity Detection (VAD)** to detect when the user starts and stops speaking
2. **Timer mechanisms** to measure elapsed time
3. **RTVI Client events** to detect when the bot starts speaking
4. **Statistical calculations** to determine median latency over time

Key timing logic is implemented in the `startTimer` and `stopTimer` functions:

Sources: [src/components/Latency/index.tsx:52-80]()

### Latency Component UI

The Latency component displays:

1. **User status** - Shows whether the user is speaking or silent
2. **Bot status** - Shows whether the bot is speaking, silent, initializing, or disconnected
3. **Latest latency** - The most recent measured latency in milliseconds
4. **Average latency** - The median of all measured latencies in the current session

The UI includes visual indicators that change color based on speaking status:

Sources: [src/components/Latency/index.tsx:192-254](), [src/components/Latency/styles.module.css:1-110]()

## Detailed Statistics Tracking

The Stats component provides more comprehensive performance metrics through the `StatsAggregator` system. It displays:

1. **Session information** - Number of conversation turns
2. **Service performance** - Time to First Byte (TTFB) for each service
3. **Statistical breakdowns** - High, median, and low values for each metric
4. **Time series visualization** - Sparkline charts showing performance trends

```mermaid
classDiagram
    class StatsAggregator {
        +turns: number
        +statsMap: StatsMap
        +recordMetric(service, metricType, value)
        +getStats(): StatsMap
    }
    
    class StatsMap {
        +[serviceName]: ServiceStats
    }
    
    class ServiceStats {
        +ttfb: TTFBStats
    }
    
    class TTFBStats {
        +timeseries: number[]
        +latest: number
        +median: number
        +high: number
        +low: number
    }
    
    StatsAggregator --> StatsMap
    StatsMap --> ServiceStats
    ServiceStats --> TTFBStats
```

Sources: [src/components/Stats/index.tsx:1-162]()

### Statistics Component UI

The Stats component UI is organized into sections:

1. **Session Statistics** - Shows overall conversation metrics including number of turns
2. **Service Statistics** - Shows detailed metrics for each service including:
   - Latest TTFB value
   - Sparkline chart of recent values
   - High, median, and low values

The component automatically refreshes at regular intervals (every 2.5 seconds) to show the latest metrics.

Sources: [src/components/Stats/index.tsx:25-158]()

## Integration with RTVI Client Events

The performance monitoring system integrates with RTVI client events to track conversation flow and timing:

```mermaid
flowchart TD
    subgraph "RTVI Client Events"
        remoteAudio["RTVIEvent.RemoteAudioLevel"]
        botStarted["RTVIEvent.BotStartedSpeaking"]
        botStopped["RTVIEvent.BotStoppedSpeaking"]
        userStarted["RTVIEvent.UserStartedSpeaking"]
    end

    subgraph "Latency Component"
        timer["Timer Management"]
        state["State Management"]
        ui["UI Updates"]
    end

    remoteAudio --> timer
    botStarted --> state
    botStopped --> state
    userStarted --> state
    
    timer --> ui
    state --> ui
```

Key event handlers include:

1. **RemoteAudioLevel** - Used to detect when the bot starts producing audio and stop the latency timer
2. **BotStartedSpeaking/BotStoppedSpeaking** - Updates UI indicators for bot speaking status
3. **UserStartedSpeaking** - Tracks when the user first speaks in a session

Sources: [src/components/Latency/index.tsx:82-116]()

## Voice Activity Detection Integration

The Latency component integrates with the Voice Activity Detection (VAD) system to accurately detect when a user starts and stops speaking:

```mermaid
flowchart TD
    subgraph "VAD System"
        vadInit["VAD Initialization"]
        vadEvents["VAD Events"]
    end

    subgraph "Latency Component"
        loadVad["loadVad()"]
        stateManagement["State Management"]
        timerControl["Timer Control"]
    end

    loadVad --> vadInit
    vadInit --> vadEvents
    
    vadEvents -->|"onSpeechStart"| stateManagement
    vadEvents -->|"onSpeechEnd"| stateManagement
    vadEvents -->|"onVADMisfire"| stateManagement
    
    stateManagement -->|"State.SILENT"| timerControl
```

The VAD is configured with specific parameters to balance accuracy and responsiveness:

- **Positive/Negative Speech Thresholds** - Determine sensitivity of speech detection
- **Minimum Speech Frames** - Prevent false positives from brief sounds
- **Redemption Frames** - Allow for brief pauses without ending speech detection
- **Pre-speech Pad Frames** - Include frames before speech is detected to capture full utterances

Sources: [src/components/Latency/index.tsx:143-178]()

## Data Flow in Performance Monitoring

The overall data flow in the performance monitoring system can be visualized as:

```mermaid
flowchart LR
    subgraph "Input Sources"
        mic["User Microphone"]
        rtviEvents["RTVI Client Events"]
    end
    
    subgraph "Processing"
        vad["Voice Activity Detection"]
        timer["Latency Timer"]
        aggregator["StatsAggregator"]
    end
    
    subgraph "Output Displays"
        latencyUI["Latency Component UI"]
        statsUI["Stats Component UI"]
    end
    
    mic --> vad
    vad -->|"Speech State"| timer
    rtviEvents -->|"Bot Events"| timer
    
    timer -->|"Latency Measurements"| aggregator
    timer -->|"Latest Values"| latencyUI
    
    aggregator -->|"Statistical Data"| statsUI
    aggregator -->|"Median Values"| latencyUI
```

Sources: [src/components/Latency/index.tsx:1-260](), [src/components/Stats/index.tsx:1-162]()

## Using the Performance Monitoring System

The performance monitoring components are automatically integrated into the RTVI Web Demo interface:

1. **Latency Display** - Always visible during an active session, showing real-time latency and speaking status
2. **Detailed Stats** - Available as an expandable panel showing comprehensive metrics

These tools help developers and users:

1. **Identify bottlenecks** in the conversation flow
2. **Monitor system health** in real-time
3. **Track performance trends** over time
4. **Compare configurations** to optimize performance

Sources: [src/components/Latency/index.tsx:215-254](), [src/components/Stats/index.tsx:71-156]()

## Summary

The Performance Monitoring system in the RTVI Web Demo provides comprehensive tracking of conversation latency and system responsiveness. Through the integration of Voice Activity Detection, RTVI client events, and statistical aggregation, the system offers both real-time feedback and detailed performance analytics to help optimize the user experience.

---

