<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 5 Watermarking Process · fetched 2026-12-09 -->

# Watermarking Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/wm_add_util.py](src/wavmark/utils/wm_add_util.py)
- [src/wavmark/utils/wm_decode_util.py](src/wavmark/utils/wm_decode_util.py)

</details>



This document provides a comprehensive overview of the watermarking process in WavMark, covering how audio signals are embedded with watermarks and how those watermarks are subsequently extracted. The watermarking process consists of two main phases: encoding (embedding watermarks into audio) and decoding (extracting watermarks from audio).

For detailed information about specific aspects of the watermarking process, see [Watermark Encoding](#5.1), [Watermark Decoding](#5.2), and [Quality Metrics](#5.3). For the underlying neural network architecture that powers this process, see [Core Architecture](#4).

## Overview

WavMark implements a neural network-based audio watermarking system that embeds imperceptible digital signatures into audio signals. The system uses a 32-bit watermark structure consisting of a 16-bit fixed pattern for detection and a 16-bit user payload.

### Watermark Structure

The watermarking process operates on a 32-bit message structure:

| Component | Size | Purpose |
|-----------|------|---------|
| Fixed Pattern | 16 bits | Watermark detection and validation |
| User Payload | 16 bits | User-defined data |

### Processing Pipeline

```mermaid
flowchart TD
    subgraph "Input"
        AudioIn["Audio Signal<br/>(16kHz mono)"]
        PayloadIn["User Payload<br/>(16 bits)"]
    end
    
    subgraph "Watermark Construction"
        FixedPattern["fix_pattern<br/>(96-bit sequence)"]
        Combine["Combine Pattern + Payload<br/>(32-bit watermark)"]
    end
    
    subgraph "Encoding Process"
        ChunkSplit["add_watermark()<br/>Split into chunks"]
        SNRCheck["encode_trunck_with_snr_check()<br/>Quality control"]
        NeuralEncode["encode_trunck()<br/>Neural encoding"]
    end
    
    subgraph "Decoding Process"
        SlidingWindow["extract_watermark_v3_batch()<br/>Sliding window detection"]
        BatchDecode["decode_trunck()<br/>Batch neural decoding"]
        PatternValidation["Pattern validation<br/>BER calculation"]
    end
    
    subgraph "Output"
        WatermarkedAudio["Watermarked Audio"]
        ExtractedPayload["Extracted Payload"]
        QualityMetrics["Quality Metrics<br/>(SNR, BER, similarity)"]
    end
    
    AudioIn --> ChunkSplit
    PayloadIn --> Combine
    FixedPattern --> Combine
    Combine --> SNRCheck
    ChunkSplit --> SNRCheck
    SNRCheck --> NeuralEncode
    NeuralEncode --> WatermarkedAudio
    
    WatermarkedAudio --> SlidingWindow
    SlidingWindow --> BatchDecode
    BatchDecode --> PatternValidation
    PatternValidation --> ExtractedPayload
    PatternValidation --> QualityMetrics
```

**Sources:** [src/wavmark/utils/wm_add_util.py:16-63](), [src/wavmark/utils/wm_decode_util.py:17-72]()

## Watermark Bit Pattern

The system uses a predefined 96-bit sequence as the fixed pattern for watermark detection:

### Fixed Pattern Structure

```mermaid
graph TD
    subgraph "fix_pattern (96 bits)"
        Pattern["[1,1,1,1,0,0,1,0,0,1,1,1,0,1,1,0,...]<br/>Non-periodic sequence<br/>Avoids all-zeros/all-ones"]
    end
    
    subgraph "Watermark Message (32 bits)"
        Start16["Start Pattern<br/>(first 16 bits of fix_pattern)"]
        Payload16["User Payload<br/>(16 bits user data)"]
    end
    
    Pattern --> Start16
    Start16 --> Payload16
```

The fixed pattern is specifically designed to avoid periodic sequences, all-zeros, or all-ones patterns, which would degrade decoding performance.

**Sources:** [src/wavmark/utils/wm_add_util.py:9-13]()

## Encoding Process Flow

The encoding process divides audio into overlapping chunks and embeds watermarks with quality control:

### Chunk-Based Processing

```mermaid
flowchart TD
    subgraph "Audio Segmentation"
        AudioData["Input Audio Data"]
        ChunkSize["chunk_size = num_point + shift_range"]
        Segments["num_segments = len(data) / chunk_size"]
    end
    
    subgraph "Per-Chunk Processing"
        ChunkSplit["current_chunk[0:num_point]<br/>Watermark area"]
        ShiftArea["current_chunk[num_point:]<br/>Shift area (unchanged)"]
        EncodeWithSNR["encode_trunck_with_snr_check()<br/>SNR quality control"]
        Concatenate["Concatenate watermarked + shift areas"]
    end
    
    subgraph "Quality Control Loop"
        InitialEncode["encode_trunck()"]
        SNRMeasure["metric_util.signal_noise_ratio()"]
        SNRDecision{"SNR within<br/>min_snr to max_snr?"}
        IterativeEncode["Re-encode if SNR too high<br/>(max 10 iterations)"]
    end
    
    AudioData --> ChunkSize
    ChunkSize --> Segments
    Segments --> ChunkSplit
    ChunkSplit --> EncodeWithSNR
    EncodeWithSNR --> InitialEncode
    InitialEncode --> SNRMeasure
    SNRMeasure --> SNRDecision
    SNRDecision -->|"SNR too high"| IterativeEncode
    IterativeEncode --> InitialEncode
    SNRDecision -->|"SNR acceptable"| Concatenate
    ChunkSplit --> ShiftArea
    ShiftArea --> Concatenate
```

**Sources:** [src/wavmark/utils/wm_add_util.py:16-84]()

## Decoding Process Flow

The decoding process uses a sliding window approach with batch processing for efficient watermark extraction:

### Sliding Window Detection

```mermaid
flowchart TD
    subgraph "Detection Setup"
        InputAudio["Watermarked Audio"]
        ShiftStep["shift_step = shift_range × num_point × shift_range_p"]
        DetectionPoints["total_detect_points = [0, shift_step, 2×shift_step, ...]"]
    end
    
    subgraph "Batch Processing"
        BatchConstruct["Construct batches<br/>(batch_size = 10)"]
        BatchDecode["model.decode(signal_batch)<br/>Neural decoding"]
        ThresholdApply["(decoded >= 0.5).int()<br/>Binary thresholding"]
    end
    
    subgraph "Pattern Validation"
        PatternExtract["decoded_start_bit = bit_array[0:16]"]
        BERCalculation["ber_start_bit = 1 - mean(start_bit == decoded_start_bit)"]
        ExactMatch{"ber_start_bit == 0<br/>(exact match)?"}
        ResultAccumulate["Accumulate valid results"]
    end
    
    subgraph "Result Aggregation"
        FilterResults["Filter results with sim ≈ 1.0"]
        MeanResult["mean_result = (mean(results) >= 0.5).astype(int)"]
        FinalOutput["Final watermark + confidence info"]
    end
    
    InputAudio --> ShiftStep
    ShiftStep --> DetectionPoints
    DetectionPoints --> BatchConstruct
    BatchConstruct --> BatchDecode
    BatchDecode --> ThresholdApply
    ThresholdApply --> PatternExtract
    PatternExtract --> BERCalculation
    BERCalculation --> ExactMatch
    ExactMatch -->|"Yes"| ResultAccumulate
    ExactMatch -->|"No"| BatchConstruct
    ResultAccumulate --> FilterResults
    FilterResults --> MeanResult
    MeanResult --> FinalOutput
```

**Sources:** [src/wavmark/utils/wm_decode_util.py:17-72]()

## Key Parameters and Configuration

### Encoding Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `num_point` | Watermark segment length | 1000-16000 samples |
| `shift_range` | Overlap ratio | 0.1-0.5 (10%-50%) |
| `min_snr` | Minimum acceptable SNR | 20 dB |
| `max_snr` | Maximum acceptable SNR | 38 dB |
| `chunk_size` | Processing chunk size | `num_point + int(num_point * shift_range)` |

### Decoding Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `shift_range_p` | Detection step ratio | 0.5 (50% of shift_range) |
| `batch_size` | Batch processing size | 10 segments |
| `start_bit` | Fixed pattern for validation | First 16 bits of `fix_pattern` |

**Sources:** [src/wavmark/utils/wm_add_util.py:16-19](), [src/wavmark/utils/wm_decode_util.py:17-22]()

## Processing Statistics and Monitoring

Both encoding and decoding processes provide detailed statistics for monitoring and quality assessment:

### Encoding Statistics

- `time_cost`: Total processing time
- `encoded_sections`: Number of successfully encoded chunks
- `skip_sections`: Number of chunks skipped due to low SNR

### Decoding Statistics

- `time_cost`: Total detection time
- `results`: List of detection candidates with:
  - `sim`: Similarity score (1 - BER)
  - `num_equal_bits`: Number of matching bits
  - `start_position`: Sample position in audio
  - `start_time_position`: Time position in seconds

**Sources:** [src/wavmark/utils/wm_add_util.py:58-63](), [src/wavmark/utils/wm_decode_util.py:62-72]()

---

