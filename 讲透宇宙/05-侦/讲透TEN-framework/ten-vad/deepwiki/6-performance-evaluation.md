<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 6 Performance & Evaluation · fetched 2026-11-25 -->

# Performance & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This page documents the performance characteristics of TEN VAD, the benchmarking methodology used to evaluate the system, and comparative results against industry-standard VAD solutions (WebRTC VAD and Silero VAD). Performance metrics include Real-Time Factor (RTF), memory footprint, latency characteristics, and accuracy measurements via Precision-Recall analysis.

For detailed comparison results with specific PR curves and threshold analysis, see [Performance Comparison Results](#6.1). For information on using the benchmarking tools, see [Benchmarking Tools](#6.2). For details about the test datasets, see [Test Datasets](#6.3).

## Performance Overview

TEN VAD is designed to deliver high-performance voice activity detection suitable for real-time conversational AI applications. The system achieves superior accuracy compared to WebRTC VAD and Silero VAD while maintaining significantly lower computational complexity and memory usage than Silero VAD.

```mermaid
graph TB
    subgraph "Performance Dimensions"
        Accuracy["Accuracy Metrics<br/>Precision-Recall curves<br/>Frame-level detection"]
        Compute["Computational Efficiency<br/>RTF measurements<br/>Cross-platform"]
        Memory["Memory Footprint<br/>Library sizes<br/>Runtime memory"]
        Latency["Latency Characteristics<br/>Speech-to-silence detection<br/>Agent-friendly response"]
    end
    
    subgraph "Evaluation Tools"
        PRScript["plot_pr_curves.py<br/>Generates PR curves<br/>Compares with Silero VAD"]
        TestSet["TEN-VAD-TestSet<br/>Manually annotated<br/>librispeech, gigaspeech, DNS"]
        Examples["examples/main.c<br/>examples/test.py<br/>RTF measurement code"]
    end
    
    Accuracy --> PRScript
    PRScript --> TestSet
    Compute --> Examples
    Memory --> Examples
    Latency --> TestSet
    
    subgraph "Outputs"
        PRCurves["PR_Curves.png<br/>Visual comparison"]
        PRData["PR_data_TEN_VAD.txt<br/>Numerical results"]
        RTFData["Console output<br/>RTF values"]
    end
    
    PRScript --> PRCurves
    PRScript --> PRData
    Examples --> RTFData
```

**Sources:** [README.md:110-143](), [examples/plot_pr_curves.py:1-216](), [examples/main.c:76-107]()

## Key Performance Metrics

TEN VAD evaluation focuses on four primary performance dimensions:

### 1. Real-Time Factor (RTF)

RTF measures the ratio of processing time to audio duration. Lower values indicate faster processing. TEN VAD achieves RTF values ranging from 0.0050 to 0.0570 across tested platforms, demonstrating real-time capability with significant headroom.

```mermaid
graph LR
    subgraph "RTF Measurement Process"
        AudioInput["Audio Input<br/>sample_array or WAV file"]
        FrameExtract["Frame Extraction<br/>hop_size samples"]
        TimingStart["get_timestamp_ms()<br/>Start timing"]
        VADProcess["ten_vad_process()<br/>Frame-by-frame"]
        TimingEnd["get_timestamp_ms()<br/>End timing"]
        RTFCalc["RTF Calculation<br/>use_time / total_audio_time"]
    end
    
    AudioInput --> FrameExtract
    FrameExtract --> TimingStart
    TimingStart --> VADProcess
    VADProcess --> TimingEnd
    TimingEnd --> RTFCalc
```

**Sources:** [examples/main.c:76-107](), [examples/main.c:28-43](), [README.md:143-215]()

### Platform-Specific RTF Results

The following table presents RTF measurements across different platforms and CPUs, comparing TEN VAD with Silero VAD:

| Platform | CPU | TEN VAD RTF | Silero VAD RTF | TEN VAD Lib Size | Silero VAD Lib Size |
|----------|-----|-------------|----------------|------------------|---------------------|
| Linux | AMD Ryzen 9 5900X | 0.0150 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Linux | Intel Xeon Platinum 8253 | 0.0136 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Linux | Intel Xeon Gold 6348 @ 2.60GHz | 0.0086 | 0.0127 | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Windows | Intel i7-10710U | 0.0150 | / | 464KB (x86) / 508KB (x64) | 2.16MB (JIT) / 2.22MB (ONNX) |
| macOS | M1 | 0.0160 | / | 731KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Web | macOS (M1) | 0.010 | / | 277KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Android | Galaxy J6+ (32bit, 425) | 0.0570 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| Android | Oppo A3s (450) | 0.0490 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| iOS | iPhone6 (A8) | 0.0210 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| iOS | iPhone8 (A11) | 0.0050 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |

**Key Observations:**
- TEN VAD consistently achieves RTF < 0.06 across all platforms
- Library size is 7-8× smaller than Silero VAD
- Where comparable data exists (Linux/Intel Xeon Gold 6348), TEN VAD shows 32% lower RTF than Silero VAD

**Sources:** [README.md:143-215]()

### 2. Memory Footprint

Memory efficiency is measured by:
- **Static library size**: Binary footprint on disk
- **Runtime memory**: Memory allocated during `ten_vad_create()` and processing

TEN VAD library sizes range from 277KB (Web WASM) to 731KB (macOS), compared to Silero VAD's 2.16-2.22MB, representing an 85-87% reduction.

**Sources:** [README.md:143-215]()

### 3. Latency Characteristics

TEN VAD is optimized for "agent-friendly" response times, specifically in detecting speech-to-non-speech transitions. This is critical for conversational AI systems where rapid turn detection enables lower end-to-end latency.

The system processes audio in configurable hop sizes (typically 256 samples = 16ms at 16kHz), providing frame-level decisions with minimal algorithmic delay.

**Sources:** [README.md:134-139]()

### 4. Accuracy Metrics

Accuracy is evaluated using Precision-Recall analysis on the TEN-VAD-TestSet, which contains manually annotated audio from librispeech, gigaspeech, and DNS Challenge datasets.

**Sources:** [README.md:114-131]()

## Benchmarking Methodology

### Evaluation Pipeline

```mermaid
graph TD
    subgraph "Input Data"
        TestSetWAV["testset/*.wav<br/>Test audio files"]
        TestSetSCV["testset/*.scv<br/>Manual annotations"]
    end
    
    subgraph "Processing - TEN VAD"
        TenVadInit["TenVad(hop_size=256, threshold=0.5)<br/>Initialize instance"]
        TenVadProcess["ten_vad_instance.process()<br/>Frame-by-frame inference"]
        TenVadOutput["voice_prob, voice_flag<br/>Per-frame outputs"]
    end
    
    subgraph "Processing - Silero VAD"
        SileroInit["init_jit_model()<br/>VADIterator(model)"]
        SileroProcess["model(chunk, sr)<br/>window_size=512"]
        SileroOutput["speech_probs<br/>Per-frame probabilities"]
    end
    
    subgraph "Label Conversion"
        LabelConvert["convert_label_to_framewise()<br/>hop_size alignment"]
    end
    
    subgraph "Metrics Computation"
        ThresholdSweep["threshold_arr = np.arange(0, 1.01, 0.01)<br/>101 thresholds"]
        PRCalc["get_precision_recall()<br/>confusion_matrix, TP/FP/TN/FN"]
        PRData["pr_data_arr, pr_data_silero_vad_arr<br/>Precision/Recall pairs"]
    end
    
    subgraph "Visualization"
        PlotPR["plt.plot(recall, precision)<br/>PR_Curves.png"]
        SaveData["PR_data_TEN_VAD.txt<br/>Numerical results"]
    end
    
    TestSetWAV --> TenVadInit
    TestSetWAV --> SileroInit
    TestSetSCV --> LabelConvert
    
    TenVadInit --> TenVadProcess
    TenVadProcess --> TenVadOutput
    
    SileroInit --> SileroProcess
    SileroProcess --> SileroOutput
    
    LabelConvert --> PRCalc
    TenVadOutput --> ThresholdSweep
    SileroOutput --> ThresholdSweep
    ThresholdSweep --> PRCalc
    PRCalc --> PRData
    PRData --> PlotPR
    PRData --> SaveData
```

**Sources:** [examples/plot_pr_curves.py:114-216]()

### Core Evaluation Functions

The benchmarking system in `plot_pr_curves.py` implements the following key functions:

#### Label Processing
- **`convert_label_to_framewise(label_file, hop_size)`** [examples/plot_pr_curves.py:20-58](): Converts segment-based manual annotations into frame-level labels aligned with the VAD hop size. Handles variable-length segments and computes frame counts based on `frame_duration = hop_size / 16000`.

#### VAD Inference
- **`ten_vad_process_wav(ten_vad_instance, wav_path, hop_size=256)`** [examples/plot_pr_curves.py:103-112](): Processes an entire WAV file frame-by-frame using the TenVad instance, returning an array of voice probabilities.

- **`silero_vad_inference_single_file(wav_path)`** [examples/plot_pr_curves.py:84-101](): Runs Silero VAD inference with `window_size_samples = 512` and `init_jit_model()`, resetting model states after each audio file.

#### Metrics Computation
- **`get_precision_recall(VAD_result, label, threshold)`** [examples/plot_pr_curves.py:70-82](): Computes precision, recall, FPR (False Positive Rate), and FNR (False Negative Rate) for a given threshold using `confusion_matrix()` from scikit-learn.

**Sources:** [examples/plot_pr_curves.py:20-112]()

### Threshold Sweep Analysis

The benchmarking script evaluates 101 threshold values from 0.0 to 1.0 in increments of 0.01:

```python
threshold_arr = np.arange(0, 1.01, 0.01)
```

For each threshold, it computes precision and recall values, generating complete Precision-Recall curves for both TEN VAD and Silero VAD.

**Default Threshold:** The system uses 0.5 as the default threshold for binary classification, though this should be tuned for domain-specific applications.

**Sources:** [examples/plot_pr_curves.py:157-166](), [README.md:120]()

## Performance Comparison Results

### Precision-Recall Curves

The primary accuracy comparison is visualized through PR curves generated by `plot_pr_curves.py`. The script produces:

1. **PR_Curves.png**: Visual comparison showing TEN VAD (red) vs. Silero VAD (blue) [examples/plot_pr_curves.py:168-201]()
2. **PR_data_TEN_VAD.txt**: Numerical data with format `threshold precision recall` [examples/plot_pr_curves.py:204-213]()

The curves are plotted with:
- X-axis: Recall (0.65 to 1.0)
- Y-axis: Precision (0.7 to 1.0)
- Grid enabled for readability

**Sources:** [examples/plot_pr_curves.py:168-201](), [README.md:114-119]()

### Agent-Friendly Latency Analysis

TEN VAD demonstrates superior performance in detecting speech-to-non-speech transitions compared to Silero VAD. As documented in the README:

> "TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD suffers from a delay of several hundred milliseconds, resulting in increased end-to-end latency in human-agent interaction systems."

Additionally, TEN VAD successfully identifies short silent durations between adjacent speech segments that Silero VAD fails to detect.

**Sources:** [README.md:134-139]()

## RTF Measurement Implementation

The C example implementation provides detailed RTF measurement:

```mermaid
graph TB
    subgraph "C Implementation - main.c"
        ReadWAV["read_wav_file(fp, &info)<br/>Parse WAV header"]
        AllocBuffer["malloc(byte_num)<br/>Load audio data"]
        CalcFrames["frame_num = sample_num / hop_size<br/>total_audio_time = sample_num / 16.0"]
        AllocOutput["malloc(frame_num * sizeof(float))<br/>out_probs, out_flags"]
    end
    
    subgraph "vad_process() Function"
        CreateVAD["ten_vad_create(&handle, hop_size, threshold)"]
        StartTimer["start = get_timestamp_ms()"]
        ProcessLoop["for i in range(frame_num):<br/>ten_vad_process(handle, audio_data, ...)"]
        EndTimer["end = get_timestamp_ms()"]
        CalcRTF["rtf = use_time / total_audio_time"]
        DestroyVAD["ten_vad_destroy(&handle)"]
    end
    
    subgraph "Output"
        PrintRTF["printf('RTF: %0.6f', rtf)"]
        WriteResults["fprintf(fout, '[%d] %0.6f, %d', ...)"]
    end
    
    ReadWAV --> AllocBuffer
    AllocBuffer --> CalcFrames
    CalcFrames --> AllocOutput
    AllocOutput --> CreateVAD
    CreateVAD --> StartTimer
    StartTimer --> ProcessLoop
    ProcessLoop --> EndTimer
    EndTimer --> CalcRTF
    CalcRTF --> DestroyVAD
    DestroyVAD --> PrintRTF
    PrintRTF --> WriteResults
```

The RTF calculation is implemented as:
```c
float rtf = use_time / total_audio_time;
```

Where:
- `use_time`: Total processing time in milliseconds [examples/main.c:101-102]()
- `total_audio_time`: Audio duration computed as `sample_num / 16.0` (ms) [examples/main.c:143]()

**Timing Functions:**
- **Windows**: Uses `QueryPerformanceFrequency()` and `QueryPerformanceCounter()` [examples/main.c:30-35]()
- **Unix/Linux/macOS**: Uses `clock_gettime(CLOCK_MONOTONIC, &ts)` [examples/main.c:37-41]()

**Sources:** [examples/main.c:28-107](), [examples/main.c:143-155]()

## Python Performance Testing

The Python test script `test.py` provides basic streaming inference without explicit timing measurement, focusing on functional correctness:

```python
for i in range(num_frames):
    audio_data = data[i * hop_size: (i + 1) * hop_size]
    out_probability, out_flag = ten_vad_instance.process(audio_data)
```

The output format matches the C implementation: `[frame_idx] probability, flag`

**Sources:** [examples/test.py:14-28]()

## Java Performance Testing

The Java implementation in `TestTenVad.java` demonstrates frame-by-frame processing with WAV file parsing using javax.sound.sampled:

```mermaid
graph LR
    subgraph "Java Audio Processing"
        LoadWAV["AudioSystem.getAudioInputStream()<br/>Verify 16kHz, 16-bit, mono"]
        ReadBuffer["ByteArrayOutputStream<br/>Read all audio data"]
        ConvertShorts["bytesToShorts()<br/>ByteBuffer conversion"]
        ProcessFrames["for i in range(numFrames):<br/>vad.process(frame)"]
        WriteOutput["PrintWriter<br/>Write results to file"]
    end
    
    LoadWAV --> ReadBuffer
    ReadBuffer --> ConvertShorts
    ConvertShorts --> ProcessFrames
    ProcessFrames --> WriteOutput
```

The Java implementation validates audio format requirements:
- Sample rate: 16000 Hz [examples/TestTenVad.java:72-74]()
- Sample size: 16 bits [examples/TestTenVad.java:77-80]()
- Channels: 1 (mono) [examples/TestTenVad.java:82-85]()

**Sources:** [examples/TestTenVad.java:64-125]()

## Cross-Language Consistency

All language bindings (C, Python, Java, Go, JavaScript) implement identical performance measurement approaches:

1. Load audio file in 16kHz, 16-bit, mono format
2. Extract frames of `hop_size` samples
3. Process each frame via `ten_vad_process()` or equivalent
4. Output probability and binary flag for each frame

This consistency enables direct performance comparison across platforms and languages.

**Sources:** [examples/main.c:76-107](), [examples/test.py:14-28](), [examples/TestTenVad.java:109-124]()

## Reproducing Performance Results

To reproduce the PR curve comparison:

```bash
cd ./examples
python plot_pr_curves.py
```

This script:
1. Clones Silero VAD V5 (commit: bbf22a00) [examples/plot_pr_curves.py:13]()
2. Processes all WAV files in `testset/` directory [examples/plot_pr_curves.py:126]()
3. Runs both TEN VAD and Silero VAD inference [examples/plot_pr_curves.py:131-154]()
4. Generates `PR_Curves.png` and `PR_data_TEN_VAD.txt` in the examples directory [examples/plot_pr_curves.py:199-213]()

**Requirements:**
- Python 3.8.19/3.10.14
- numpy, scipy, scikit-learn, matplotlib, torchaudio
- git (for cloning Silero VAD)

**Sources:** [README.md:123-130](), [examples/plot_pr_curves.py:7-18]()

## Performance Considerations

### Hop Size Impact

The hop size parameter directly affects:
- **Temporal resolution**: Smaller hop sizes provide finer-grained detection
- **Computational load**: Larger hop sizes reduce processing frequency
- **Latency**: Smaller hop sizes enable faster response times

Supported configurations: 160 samples (10ms) or 256 samples (16ms) at 16kHz.

**Sources:** [README.md:224-228]()

### Threshold Tuning

The default threshold of 0.5 balances precision and recall but should be tuned for specific applications:
- **Higher thresholds** (>0.5): Increase precision, reduce false positives
- **Lower thresholds** (<0.5): Increase recall, reduce false negatives

Domain-specific tuning is critical for optimal performance.

**Sources:** [README.md:120]()

### Platform-Specific Optimizations

The prebuilt libraries contain platform-specific optimizations resulting in the library size variations:
- Web WASM: 277KB (optimized for browser loading)
- iOS: 320KB (mobile-optimized)
- Linux: 306KB (server-optimized)
- macOS: 731KB (universal binary with multiple architectures)
- Windows: 464-508KB (x86/x64 variants)
- Android: 373-532KB (armeabi-v7a/arm64-v8a)

**Sources:** [README.md:159-211]()

---

