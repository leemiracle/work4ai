<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 3 Alignment Algorithm · fetched 2026-12-09 -->

# Alignment Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)

</details>



This page describes the core alignment algorithm used in aeneas, the automatic audio-text synchronization system. The alignment algorithm is responsible for matching text fragments with their corresponding positions in an audio file, producing an accurate synchronization map. For details about specific audio processing techniques, see [Audio Processing](#3.2), and for text synthesis details, see [Text-to-Speech Integration](#4).

## Overview of the Alignment Process

The aeneas alignment algorithm employs a multi-step process to match text fragments with audio:

1. Extract acoustic features (MFCCs) from the original audio
2. Synthesize speech from the text using a TTS engine
3. Extract acoustic features from the synthesized speech
4. Align the two feature sets using Dynamic Time Warping (DTW)
5. Adjust the boundaries between text fragments using configurable algorithms

This approach allows aeneas to synchronize text with audio without requiring a full speech recognition system.

```mermaid
flowchart TD
    realAudio["Original Audio"] --> extractReal["Extract MFCCs"]
    text["Text Content"] --> tts["TTS Engine"]
    tts --> synthAudio["Synthesized Audio"]
    synthAudio --> extractSynth["Extract MFCCs"]
    extractReal --> dtw["DTW Alignment"]
    extractSynth --> dtw
    dtw --> boundaries["Raw Boundaries"]
    boundaries --> adjust["Boundary Adjustment"]
    adjust --> syncMap["Final Sync Map"]
```

Sources: [aeneas/executetask.py:135-183](), [aeneas/executetask.py:360-403]()

## Key Components of the Alignment Process

### MFCC Feature Extraction

The alignment process starts by extracting Mel-frequency cepstral coefficients (MFCCs) from both the original audio and the synthesized speech. MFCCs capture the perceptually relevant aspects of speech in a compact representation.

```mermaid
flowchart LR
    subgraph "MFCC Extraction"
        audio["Audio File"] --> af["AudioFile"]
        af --> afm["AudioFileMFCC"]
        afm --> spectrum["Spectrum Analysis"]
        spectrum --> melFilter["Mel Filter Bank"]
        melFilter --> dct["Discrete Cosine Transform"]
        dct --> mfcc["MFCC Matrix"]
    end
```

Sources: [aeneas/executetask.py:436-458]()

### Dynamic Time Warping Alignment

The core of the alignment algorithm is Dynamic Time Warping (DTW), which finds the optimal alignment between the two MFCC sequences. DTW handles variations in speech rate between the original audio and synthesized speech.

```mermaid
flowchart TD
    realMFCC["Real Audio MFCCs"] --> dtw["DTWAligner"]
    synthMFCC["Synthesized Audio MFCCs"] --> dtw
    synthAnchors["TTS Fragment Anchors"] --> boundaries
    dtw --> path["Compute Path Matrix"]
    path --> boundaries["Compute Boundaries"]
    boundaries --> indices["Boundary Indices"]
```

Sources: [aeneas/executetask.py:541-559]()

### Boundary Adjustment Algorithms

After obtaining the initial boundary points from DTW, aeneas offers several algorithms to refine these boundaries. These adjustments help improve the alignment quality by considering factors like speech rate, non-speech regions, and ensuring fragments have minimum durations.

```mermaid
flowchart TD
    indices["Boundary Indices"] --> aba["AdjustBoundaryAlgorithm"]
    aba --> algorithms["Adjustment Algorithms"]
    algorithms --> auto["AUTO: No adjustment"]
    algorithms --> percent["PERCENT: Set boundary at percent of nonspeech"]
    algorithms --> aftercurrent["AFTERCURRENT: Delay after current fragment"]
    algorithms --> beforenext["BEFORENEXT: Position before next fragment"]
    algorithms --> offset["OFFSET: Shift all boundaries"]
    algorithms --> rate["RATE: Adjust to meet rate constraint"]
    algorithms --> rateaggressive["RATEAGGRESSIVE: More aggressive rate adjustment"]
    aba --> syncFragments["SyncMapFragmentList"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:62-226](), [aeneas/adjustboundaryalgorithm.py:236-310]()

## Detailed Execution Flow

The alignment process is executed by the `ExecuteTask` class, which orchestrates the workflow from loading the input files to producing the final sync map. Below is the detailed execution flow:

```mermaid
sequenceDiagram
    participant ET as ExecuteTask
    participant AFMFCC as AudioFileMFCC
    participant S as Synthesizer
    participant DTW as DTWAligner
    participant ABA as AdjustBoundaryAlgorithm
    
    ET->>AFMFCC: extract_mfcc(audio_file)
    Note over ET,AFMFCC: Extract MFCCs from real audio
    ET->>AFMFCC: set_head_middle_tail()
    Note over ET,AFMFCC: Set processing boundaries
    ET->>S: synthesize(text_file)
    Note over ET,S: Generate synthesized speech with anchors
    ET->>AFMFCC: extract_mfcc(synthesized_audio)
    Note over ET,AFMFCC: Extract MFCCs from synthetic audio
    ET->>DTW: compute_boundaries(synth_anchors)
    Note over ET,DTW: Align using DTW and compute boundaries
    ET->>ABA: adjust(boundary_indices, parameters)
    Note over ET,ABA: Apply boundary adjustment algorithm
    ABA->>ET: return SyncMapFragmentList
    ET->>ET: create_sync_map(sync_root)
```

Sources: [aeneas/executetask.py:185-225](), [aeneas/executetask.py:360-403]()

## Multilevel Alignment

Aeneas supports hierarchical alignment for structured text (e.g., paragraphs containing sentences containing words). This is performed through a multi-level process, where each level is aligned with appropriate parameters:

```mermaid
flowchart TD
    task["Task"] --> isMulti{"Is Multilevel?"}
    isMulti -- "No" --> singleLevel["Single Level Task"]
    isMulti -- "Yes" --> multiLevel["Multi Level Task"]
    
    multiLevel --> level1["Level 1 (e.g., Paragraphs)"]
    level1 --> level2["Level 2 (e.g., Sentences)"]
    level2 --> level3["Level 3 (e.g., Words)"]
    
    level1 --> align1["Align with coarse parameters"]
    level2 --> align2["Align with medium parameters"]
    level3 --> align3["Align with fine parameters"]
    
    align1 --> constraint1["Constrains Level 2"]
    align2 --> constraint2["Constrains Level 3"]
    align3 --> syncMap["Final Hierarchical Sync Map"]
```

Sources: [aeneas/executetask.py:185-302](), [aeneas/executetask.py:303-358]()

## Boundary Adjustment Algorithms in Detail

The `AdjustBoundaryAlgorithm` class provides several methods to adjust the boundaries between text fragments:

1. **AUTO**: No adjustment, uses boundaries directly from DTW
2. **PERCENT**: Sets the boundary at a specified percentage within nonspeech intervals
3. **AFTERCURRENT**: Places the boundary a specified time after the current fragment ends
4. **BEFORENEXT**: Places the boundary a specified time before the next fragment begins
5. **OFFSET**: Applies a global offset to all boundaries
6. **RATE**: Adjusts boundaries to ensure fragments don't exceed a specified characters/second rate
7. **RATEAGGRESSIVE**: Similar to RATE but more aggressive in modifying boundaries

Each algorithm addresses different alignment challenges:

| Algorithm | Purpose | Best Used When |
|-----------|---------|----------------|
| AUTO | Default behavior, no special adjustment | DTW produces good results |
| PERCENT | Position boundaries within silence | Audio has clear pauses between fragments |
| AFTERCURRENT | Ensure fragments end cleanly | Need clear separation after fragments |
| BEFORENEXT | Ensure fragments start cleanly | Need clear introduction to fragments |
| OFFSET | Global timing adjustment | Systematic shift needed in timestamps |
| RATE | Prevent fragments from being too fast | Text reading speed is important |
| RATEAGGRESSIVE | Strongly enforce reading rate | Maximum reading speed is critical |

Sources: [aeneas/adjustboundaryalgorithm.py:64-225](), [aeneas/adjustboundaryalgorithm.py:294-310](), [aeneas/adjustboundaryalgorithm.py:474-632]()

## Special Processing for Edge Cases

The algorithm includes special processing for challenging cases:

### Zero-Length Fragment Handling

When adjacent fragments have the same boundary time (creating a zero-length fragment), the system can expand these fragments to ensure a minimum duration:

```mermaid
flowchart TD
    detect["Detect Zero-Length Fragments"] --> hasZero{"Has Zero Length?"}
    hasZero -- "Yes" --> expand["Expand to Minimum Duration"]
    hasZero -- "No" --> keep["Keep Original Boundaries"]
    expand --> redistribute["Redistribute Neighboring Fragments"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:407-435](), [aeneas/syncmap/fragmentlist.py:552-650]()

### Nonspeech Region Processing

The system can identify long nonspeech regions (silence) and adjust boundaries accordingly:

```mermaid
flowchart TD
    detect["Detect Nonspeech Intervals"] --> process{"Process Nonspeech?"}
    process -- "Yes" --> identify["Identify Long Silence"]
    identify --> adjust["Adjust Boundaries at Silence"]
    adjust --> option{"Nonspeech Option"}
    option -- "Keep" --> tag["Tag as NONSPEECH"]
    option -- "Remove" --> remove["Remove NONSPEECH Fragments"]
    process -- "No" --> keep["Keep Original Boundaries"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:437-454](), [aeneas/adjustboundaryalgorithm.py:455-469]()

## Key Classes and Implementation

The alignment algorithm is implemented through several key classes that work together:

```mermaid
classDiagram
    class ExecuteTask {
        +execute()
        -_execute_single_level_task()
        -_execute_multi_level_task()
        -_execute_level()
        -_execute_inner()
    }
    
    class DTWAligner {
        +compute_path()
        +compute_boundaries()
    }
    
    class AudioFileMFCC {
        +compute_mfcc()
        +set_head_middle_tail()
        +run_vad()
        +intervals()
    }
    
    class AdjustBoundaryAlgorithm {
        +adjust()
        +intervals_to_fragment_list()
        +append_fragment_list_to_sync_root()
        -_process_zero_length()
        -_process_long_nonspeech()
    }
    
    class SyncMapFragmentList {
        +add()
        +sort()
        +offset()
        +fix_zero_length_fragments()
        +has_zero_length_fragments()
    }
    
    class TimeInterval {
        +begin
        +end
        +length
        +has_zero_length
        +contains()
        +overlaps()
        +offset()
    }
    
    ExecuteTask -- DTWAligner: creates
    ExecuteTask -- AudioFileMFCC: creates
    ExecuteTask -- AdjustBoundaryAlgorithm: creates
    AdjustBoundaryAlgorithm -- SyncMapFragmentList: creates
    SyncMapFragmentList -- TimeInterval: contains
```

Sources: [aeneas/executetask.py:72-85](), [aeneas/adjustboundaryalgorithm.py:52-63](), [aeneas/exacttiming.py:153-170](), [aeneas/syncmap/fragmentlist.py:37-78]()

## Performance Considerations

The alignment algorithm has several parameters that affect performance and accuracy:

- **MFCC parameters**: Window size and filter count affect feature precision
- **DTW implementation**: C extension provides significant speed improvements
- **Boundary adjustment algorithms**: Different algorithms have different computational costs
- **Multi-level processing**: Hierarchical alignment adds processing time but improves accuracy for complex documents

For optimal performance on large documents, consider using:
- The C extensions for MFCC extraction and DTW
- Single-level alignment for simple documents
- Appropriate boundary adjustment algorithms (AUTO being fastest)

Sources: [aeneas/executetask.py:185-225](), [aeneas/executetask.py:436-458]()

---

