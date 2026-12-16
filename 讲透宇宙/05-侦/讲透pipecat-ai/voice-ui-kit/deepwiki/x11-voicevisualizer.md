<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page VoiceVisualizer · fetched 2026-11-25 -->

# VoiceVisualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [package/package.json](package/package.json)
- [package/src/visualizers/VoiceVisualizer/index.tsx](package/src/visualizers/VoiceVisualizer/index.tsx)

</details>



## Purpose and Scope

The `VoiceVisualizer` component provides real-time audio spectrum visualization for voice AI applications. It analyzes audio frequency data from Pipecat media tracks and renders animated bar graphs on an HTML5 canvas. The visualizer is designed to provide visual feedback during voice conversations, showing the spectral characteristics of either bot or user audio.

For WebGL-based advanced visualizations, see the PlasmaVisualizer component (page [4.6.2](#4.6.2)). For managing audio device input, see UserAudioControl (page [4.3.1](#4.3.1)).

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:1-455](), [CHANGELOG.md:50-56]()

## Component Overview

The `VoiceVisualizer` is a React functional component that combines Web Audio API analysis with canvas rendering. It connects to Pipecat SDK media tracks through the `usePipecatClientMediaTrack` hook and continuously analyzes audio frequencies to produce a smoothed, animated spectrum display.

```mermaid
graph TB
    subgraph "VoiceVisualizer Component"
        Props["Props<br/>(barCount, barColor, etc)"]
        Hook["usePipecatClientMediaTrack<br/>(audio, participantType)"]
        Track["MediaStreamTrack<br/>(audio)"]
        
        subgraph "Audio Analysis Pipeline"
            AudioContext["AudioContext"]
            MediaSource["createMediaStreamSource"]
            Analyser["AnalyserNode<br/>(fftSize: 1024)"]
            FreqData["Uint8Array<br/>frequencyData"]
        end
        
        subgraph "Rendering Pipeline"
            Bands["Frequency Bands<br/>(Mel scale distribution)"]
            Smoothing["Smoothing Logic<br/>(exponential smoothing)"]
            Peaks["Peak Tracking<br/>(optional)"]
            Canvas["Canvas 2D Context<br/>(2x scale factor)"]
        end
    end
    
    Props --> Hook
    Hook --> Track
    Track --> AudioContext
    AudioContext --> MediaSource
    MediaSource --> Analyser
    Analyser --> FreqData
    
    FreqData --> Bands
    Bands --> Smoothing
    Smoothing --> Peaks
    Peaks --> Canvas
    
    Props --> Bands
    Props --> Canvas
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:26-44](), [package/src/visualizers/VoiceVisualizer/index.tsx:72-75]()

## Integration with Pipecat SDK

The visualizer integrates with the Pipecat Client SDK through the `usePipecatClientMediaTrack` hook, which provides access to audio MediaStreamTracks for either the bot or user participant.

```mermaid
graph LR
    subgraph "Pipecat SDK"
        Client["PipecatClient"]
        MediaTracks["Media Tracks<br/>(bot/user audio)"]
    end
    
    subgraph "React Integration"
        Provider["PipecatClientProvider"]
        Hook["usePipecatClientMediaTrack"]
    end
    
    subgraph "VoiceVisualizer"
        Component["VoiceVisualizer"]
        PropParticipant["participantType prop<br/>('bot' | 'user')"]
        Track["MediaStreamTrack | null"]
    end
    
    Client --> MediaTracks
    Client --> Provider
    Provider --> Hook
    
    PropParticipant --> Hook
    Hook --> Track
    Track --> Component
    
    MediaTracks -.-> Hook
```

**Type Definition:**
```typescript
type ParticipantType = Parameters<typeof usePipecatClientMediaTrack>[1];
```

The `participantType` prop accepts values that determine which audio track to visualize. When the track is `null`, the visualizer displays an inactive state with static circles.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:3-5](), [package/src/visualizers/VoiceVisualizer/index.tsx:22](), [package/src/visualizers/VoiceVisualizer/index.tsx:72-75]()

## Frequency Analysis Algorithm

The visualizer uses the Web Audio API's `AnalyserNode` with a Mel scale-inspired frequency distribution to create perceptually uniform frequency bands across the audio spectrum.

```mermaid
graph TB
    subgraph "Frequency Band Creation"
        FFT["FFT Analysis<br/>(fftSize: 1024)"]
        FreqRange["Frequency Range<br/>minFreq: 80-200 Hz<br/>maxFreq: 10,000 Hz"]
        
        subgraph "Mel Scale Distribution"
            MelMin["melMin = 2595 * log10(1 + minFreq/700)"]
            MelMax["melMax = 2595 * log10(1 + maxFreq/700)"]
            MelStep["melStep = (melMax - melMin) / barCount"]
        end
        
        Bands["Frequency Bands<br/>(startFreq, endFreq, smoothValue)"]
    end
    
    subgraph "Per-Frame Analysis"
        GetData["analyser.getByteFrequencyData"]
        SliceData["Slice frequency bins<br/>per band"]
        Average["Average band values"]
        Smooth["Exponential smoothing<br/>(factor: 0.2)"]
        PeakTrack["Peak tracking<br/>(if enabled)"]
    end
    
    FFT --> FreqRange
    FreqRange --> MelMin
    FreqRange --> MelMax
    MelMin --> MelStep
    MelMax --> MelStep
    MelStep --> Bands
    
    Bands --> GetData
    GetData --> SliceData
    SliceData --> Average
    Average --> Smooth
    Smooth --> PeakTrack
```

**Key Implementation Details:**

| Aspect | Value | Location |
|--------|-------|----------|
| FFT Size | 1024 | [package/src/visualizers/VoiceVisualizer/index.tsx:110]() |
| Min Frequency | 80-200 Hz (adaptive) | [package/src/visualizers/VoiceVisualizer/index.tsx:121]() |
| Max Frequency | 10,000 Hz | [package/src/visualizers/VoiceVisualizer/index.tsx:122]() |
| Smoothing Factor | 0.2 | [package/src/visualizers/VoiceVisualizer/index.tsx:195]() |
| Fade Smoothing | 5x base factor | [package/src/visualizers/VoiceVisualizer/index.tsx:200]() |

The Mel scale approach places fewer bars in the very low frequency range and distributes them more uniformly across perceptually important frequencies, making the visualization more useful for voice analysis.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:110-160](), [package/src/visualizers/VoiceVisualizer/index.tsx:188-234]()

## Props Reference

The `VoiceVisualizer` component accepts extensive customization props organized into functional categories:

### Visual Styling Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `backgroundColor` | `string` | `"transparent"` | Canvas background color |
| `barColor` | `string` | `"black"` | Color for frequency bars (supports CSS vars, currentColor) |
| `className` | `string` | `undefined` | CSS class for the canvas element |

### Bar Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `barCount` | `number` | `5` | Number of frequency bars to display |
| `barWidth` | `number` | `30` | Width of each bar in pixels |
| `barGap` | `number` | `12` | Gap between bars in pixels |
| `barMaxHeight` | `number` | `120` | Maximum height of bars in pixels |
| `barLineCap` | `"round" \| "square"` | `"round"` | Cap style for bar ends |
| `barOrigin` | `"top" \| "bottom" \| "center"` | `"center"` | Origin point for bar growth |

### Peak Line Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `noPeaks` | `boolean` | `true` | Disable peak line rendering |
| `peakLineColor` | `string` | `"red"` | Color for peak indicator lines |
| `peakLineThickness` | `number` | `2` | Thickness of peak lines in pixels |
| `peakLineSpeed` | `number` | `0.2` | Speed at which peaks descend |
| `peakOffset` | `number` | `0` | Offset distance from bar tip |
| `peakFadeSpeed` | `number` | `0.02` | Speed at which peaks fade out |

### Required Props

| Prop | Type | Description |
|------|------|-------------|
| `participantType` | `ParticipantType` | Specifies which media track to visualize ("bot" or "user") |

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:7-24](), [package/src/visualizers/VoiceVisualizer/index.tsx:26-44]()

## Color Resolution System

The visualizer implements a flexible color resolution system that handles CSS variables, `currentColor` references, and standard color values.

```mermaid
graph TB
    ColorInput["Color Prop Value"]
    
    CheckType{"Color Type?"}
    
    CurrentColor["currentColor"]
    CSSVar["CSS Variable<br/>(starts with --)"]
    Standard["Standard Color<br/>(hex, rgb, named)"]
    
    ComputedStyle1["getComputedStyle<br/>(canvas element)"]
    ComputedStyle2["getComputedStyle<br/>(documentElement)"]
    
    ResolvedColor["Resolved Color String"]
    Fallback["Fallback: 'black'"]
    
    ColorInput --> CheckType
    CheckType -->|"currentColor"| CurrentColor
    CheckType -->|"starts with --"| CSSVar
    CheckType -->|"other"| Standard
    
    CurrentColor --> ComputedStyle1
    CSSVar --> ComputedStyle2
    Standard --> ResolvedColor
    
    ComputedStyle1 --> ResolvedColor
    ComputedStyle2 --> ResolvedColor
    
    ComputedStyle1 -.->|"if null"| Fallback
    ComputedStyle2 -.->|"if null"| Fallback
```

This system is particularly useful when integrating with themed applications, as colors can inherit from parent elements or CSS custom properties defined in theme files.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:49-70](), [CHANGELOG.md:56]()

## Canvas Rendering Pipeline

The rendering pipeline operates in a continuous `requestAnimationFrame` loop, updating the visualization approximately 60 times per second.

```mermaid
sequenceDiagram
    participant RAF as "requestAnimationFrame"
    participant Draw as "drawSpectrum()"
    participant Analyser as "AnalyserNode"
    participant Bands as "Frequency Bands"
    participant Canvas as "Canvas Context"
    
    RAF->>Draw: Call frame update
    Draw->>Analyser: getByteFrequencyData()
    Analyser-->>Draw: frequencyData array
    
    loop For each band
        Draw->>Bands: Calculate band value
        Bands-->>Draw: Average frequency
        Draw->>Bands: Apply smoothing
        Draw->>Bands: Update peak (if enabled)
    end
    
    Draw->>Canvas: clearRect()
    Draw->>Canvas: fillRect(background)
    
    loop For each band
        alt Band active
            Draw->>Canvas: Draw bar with strokeStyle
        else Band inactive
            Draw->>Canvas: Draw inactive circle
        end
        
        opt Peaks enabled
            Draw->>Canvas: Draw peak line
        end
    end
    
    Draw->>RAF: requestAnimationFrame(drawSpectrum)
```

**Key Rendering Features:**

1. **Retina Display Support**: Canvas uses a 2x scale factor for high-DPI displays [package/src/visualizers/VoiceVisualizer/index.tsx:85-96]()
2. **Inactive State**: Displays static circles when no audio is detected [package/src/visualizers/VoiceVisualizer/index.tsx:354-412]()
3. **Bar Origin Modes**: Supports top, bottom, and center-aligned growth patterns [package/src/visualizers/VoiceVisualizer/index.tsx:247-270]()
4. **Peak Visualization**: Optional animated peak indicators that follow and fade [package/src/visualizers/VoiceVisualizer/index.tsx:283-351]()

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:162-359](), [package/src/visualizers/VoiceVisualizer/index.tsx:361-412]()

## Peak Line System

When `noPeaks` is `false`, the visualizer tracks and renders peak indicator lines that follow the maximum amplitude reached by each frequency band.

```mermaid
stateDiagram-v2
    [*] --> RisingBar: Audio detected
    RisingBar --> PeakAtTop: Bar reaches maximum
    PeakAtTop --> Descending: Bar amplitude decreases
    Descending --> BarMatchesPeak: Peak catches up to bar
    BarMatchesPeak --> Fading: Bar amplitude near zero
    Fading --> [*]: Peak fully faded
    
    note right of PeakAtTop
        peakValue = smoothValue
        peakOpacity = 1
    end note
    
    note right of Descending
        peakValue decreases at
        peakLineSpeed * 5
    end note
    
    note right of Fading
        peakOpacity decreases at
        peakFadeSpeed when
        smoothValue <= 0.5
    end note
```

**Peak Calculation Logic:**

The peak position is calculated based on the `barOrigin` setting and adjusted to maintain a constant `peakOffset` from the visual bar tip, accounting for line cap extensions:

```typescript
// Visual tip offset due to lineCap (round/square extend by barWidth/2)
const capExtension = (barLineCap === "round" || barLineCap === "square") 
  ? barWidth / 2 
  : 0;

// Enforce constant offset from bar tip in outward direction
if (barOrigin === "top") {
  const desiredY = barTipY + peakOffset;
  peakY = Math.max(peakY, desiredY);
} else {
  const desiredY = barTipY - peakOffset;
  peakY = Math.min(peakY, desiredY);
}
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:210-234](), [package/src/visualizers/VoiceVisualizer/index.tsx:283-351](), [CHANGELOG.md:50]()

## Usage Examples

### Basic Usage with Bot Audio

```tsx
import { VoiceVisualizer } from "@pipecat-ai/voice-ui-kit";

function BotVisualization() {
  return (
    <VoiceVisualizer
      participantType="bot"
      barColor="currentColor"
      className="text-blue-500"
    />
  );
}
```

### Custom Styled Visualization with Peaks

```tsx
function StyledVisualizer() {
  return (
    <VoiceVisualizer
      participantType="user"
      barCount={20}
      barWidth={4}
      barGap={3}
      barMaxHeight={100}
      barOrigin="bottom"
      barColor="#3b82f6"
      noPeaks={false}
      peakLineColor="#ef4444"
      peakLineThickness={2}
      peakOffset={5}
      peakLineSpeed={0.3}
      peakFadeSpeed={0.05}
    />
  );
}
```

### Using CSS Variables for Theming

```tsx
function ThemedVisualizer() {
  return (
    <div style={{ 
      "--visualizer-bar": "#10b981",
      "--visualizer-peak": "#f59e0b" 
    }}>
      <VoiceVisualizer
        participantType="bot"
        barColor="--visualizer-bar"
        peakLineColor="--visualizer-peak"
        noPeaks={false}
      />
    </div>
  );
}
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:1-455]()

## Bar Origin Modes

The `barOrigin` prop controls how frequency bars grow on the canvas:

| Mode | Description | Y Coordinate Calculation |
|------|-------------|--------------------------|
| `"center"` | Bars grow from canvas center | `yTop = canvasHeight/2 - barHeight/2`<br/>`yBottom = canvasHeight/2 + barHeight/2` |
| `"top"` | Bars grow downward from top | `yTop = adjustedCircleRadius`<br/>`yBottom = yTop + barHeight` |
| `"bottom"` | Bars grow upward from bottom | `yBottom = canvasHeight - adjustedCircleRadius`<br/>`yTop = yBottom - barHeight` |

```mermaid
graph LR
    subgraph "Center Origin"
        C1["Canvas Center Line"]
        C2["Bar grows up and down"]
    end
    
    subgraph "Top Origin"
        T1["Canvas Top Edge"]
        T2["Bar grows downward"]
    end
    
    subgraph "Bottom Origin"
        B1["Canvas Bottom Edge"]
        B2["Bar grows upward"]
    end
```

The `adjustedCircleRadius` (calculated as `barWidth / 2`) ensures that bars and inactive circles maintain consistent visual alignment regardless of the origin mode.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:247-270](), [package/src/visualizers/VoiceVisualizer/index.tsx:394-406]()

## Performance Characteristics

The `VoiceVisualizer` component is optimized for real-time performance with several key implementation details:

### Resource Management

```mermaid
graph TB
    Mount["Component Mount"]
    Track["MediaStreamTrack available"]
    
    subgraph "Created Resources"
        AudioCtx["AudioContext"]
        Source["MediaStreamSource"]
        Analyser["AnalyserNode"]
        FreqArray["Uint8Array<br/>(frequency data)"]
        RAF["requestAnimationFrame loop"]
    end
    
    Unmount["Component Unmount"]
    Cleanup["Cleanup function"]
    
    Mount --> Track
    Track --> AudioCtx
    AudioCtx --> Source
    Source --> Analyser
    Analyser --> FreqArray
    FreqArray --> RAF
    
    Unmount --> Cleanup
    Cleanup --> CloseCtx["audioContext.close()"]
    Cleanup --> RemoveListener["window.removeEventListener"]
```

The component automatically cleans up all Web Audio API resources and event listeners when unmounted or when the track changes.

### Memory and CPU Considerations

| Aspect | Impact | Mitigation |
|--------|--------|-----------|
| Canvas Size | Higher `barMaxHeight` increases pixel count | Uses 2x scale factor only, CSS sizing handles display |
| Bar Count | More bars = more frequency analysis | Mel scale optimizes distribution for 5-20 bars |
| Animation Loop | Continuous RAF updates | Uses optimized canvas operations, minimal state updates |
| Smoothing | Reduces jitter but adds computation | Simple exponential moving average (O(1)) |

### React Optimization

The component is wrapped in `React.memo()` to prevent unnecessary re-renders, and uses `useRef` for color resolution to avoid prop dependency recalculation on every frame.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:26](), [package/src/visualizers/VoiceVisualizer/index.tsx:419-422](), [package/src/visualizers/VoiceVisualizer/index.tsx:45-47]()

## Component Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Mounted: Component renders
    Mounted --> ResolveColors: Color resolution effect
    ResolveColors --> WaitForTrack: Track not available
    ResolveColors --> SetupAudio: Track available
    
    WaitForTrack --> SetupAudio: Track becomes available
    
    SetupAudio --> CreateContext: new AudioContext()
    CreateContext --> CreateSource: createMediaStreamSource()
    CreateSource --> CreateAnalyser: createAnalyser()
    CreateAnalyser --> ConnectNodes: source.connect(analyser)
    ConnectNodes --> StartLoop: requestAnimationFrame()
    
    StartLoop --> Rendering: drawSpectrum loop
    Rendering --> Rendering: Continuous updates
    
    Rendering --> Cleanup: Unmount or track change
    Cleanup --> CloseContext: audioContext.close()
    CloseContext --> [*]
```

**Effect Dependencies:**

The main rendering effect depends on all visual props to ensure updates when customization changes:
- `backgroundColor`, `barCount`, `barGap`, `barLineCap`, `barMaxHeight`, `barOrigin`, `barWidth`
- `track`, `barColor`, `noPeaks`, `peakLineSpeed`, `peakLineThickness`, `peakOffset`, `peakFadeSpeed`

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:77-438](), [package/src/visualizers/VoiceVisualizer/index.tsx:423-438]()

---

