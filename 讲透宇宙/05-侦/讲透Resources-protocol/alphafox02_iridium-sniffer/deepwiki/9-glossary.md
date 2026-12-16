<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [burst_detect.c](burst_detect.c)
- [burst_downmix.c](burst_downmix.c)
- [burst_downmix.h](burst_downmix.h)
- [config.h.in](config.h.in)
- [doppler_pos.c](doppler_pos.c)
- [doppler_pos.h](doppler_pos.h)
- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [gsmtap.h](gsmtap.h)
- [ida_decode.c](ida_decode.c)
- [ida_decode.h](ida_decode.h)
- [iridium.h](iridium.h)
- [main.c](main.c)
- [qpsk_demod.c](qpsk_demod.c)
- [qpsk_demod.h](qpsk_demod.h)
- [sbd_acars.c](sbd_acars.c)
- [simd_generic.c](simd_generic.c)
- [simd_kernels.h](simd_kernels.h)
- [simd_sse42.c](simd_sse42.c)
- [test-configurations.sh](test-configurations.sh)
- [vita49.c](vita49.c)
- [web_map.c](web_map.c)
- [web_map.h](web_map.h)
- [wgs84.h](wgs84.h)

</details>



This glossary defines technical terms, Iridium-specific protocol concepts, and data structures used within the `iridium-sniffer` codebase.

## 1. Core System Concepts

### 1.1 Pipeline Components
The system follows a multi-threaded producer-consumer model using `Blocking_Queue` for inter-thread communication.

| Term | Description | Implementation Pointer |
|:---|:---|:---|
| **Spewer** | The ingestion stage that reads from SDR backends or files and pushes samples into the `samples_queue`. | [main.c:1074-1100]() |
| **Burst Detector** | Monitors the wideband IQ stream for energy transients, estimating noise floors and triggering burst extraction. | [burst_detect.c:64-147]() |
| **Downmix Worker** | A pool of threads that perform per-burst DSP: frequency shifting, decimation, and filtering. | [burst_downmix.c:66-118]() |
| **Frame Consumer** | The final stage that performs QPSK demodulation and protocol-level decoding (IRA/IBC/IDA). | [main.c:755-850]() |

### 1.2 Data Structures
*   **`active_burst_t`**: Tracks a detected signal in the frequency/time domain before extraction. Includes `center_bin`, `magnitude`, and `noise` floor stats. [burst_detect.c:47-56]()
*   **`downmix_frame_t`**: The output of the `burst_downmix` stage, containing decimated complex samples, estimated CFO, and unique word correlation results. [burst_downmix.h:35-55]()
*   **`demod_frame_t`**: Contains the raw bits, soft-decision LLRs, and signal quality metrics after QPSK demodulation. [qpsk_demod.h:25-45]()

## 2. Iridium Protocol Terms

### 2.1 Frame Types
*   **IRA (Iridium Ring Alert)**: Downlink messages used for paging and satellite/beam identification. Parsed in `frame_decode.c`. [frame_decode.c:280-350]()
*   **IBC (Iridium Broadcast)**: Downlink messages containing satellite ephemeris and system time. [frame_decode.c:355-420]()
*   **IDA (Iridium Data)**: The primary data carrier for messaging, SBD, and ACARS. Requires multi-burst reassembly. [ida_decode.c:600-750]()

### 2.2 Protocol Primitives
*   **UW (Unique Word)**: A specific bit pattern used to synchronize the start of a frame and identify direction (Uplink/Downlink). Iridium uses different patterns for DL and UL. [iridium.h:35-50]()
*   **LCW (Link Control Word)**: A 46-bit header in IDA frames that defines the message type (Format Type or FT). [ida_decode.c:196-250]()
*   **TMSI (Temporary Mobile Subscriber Identity)**: A 32-bit identifier found in IRA paging slots. [web_map.c:63-71]()

## 3. DSP and Signal Processing

### 3.1 Timing and Frequency Recovery
*   **Gardner Timing Recovery**: A Non-Data-Aided (NDA) timing error detector (TED) that uses interpolation to find the optimal sampling point. [qpsk_demod.c:114-159]()
*   **CFO (Carrier Frequency Offset)**: The difference between the signal's actual center frequency and the SDR's tuning. Corrected in two stages: Coarse (rotator) and Fine (FFT-based). [burst_downmix.c:450-550]()
*   **RRC (Root-Raised-Cosine)**: The matched filter used to minimize Inter-Symbol Interference (ISI). [burst_downmix.c:77-78]()

### 3.2 Error Correction
*   **BCH (Bose-Chaudhuri-Hocquenghem)**: The primary Forward Error Correction (FEC) used in Iridium. The sniffer supports BCH(31,21) for IRA/IBC and BCH(31,20) for IDA. [frame_decode.c:36-46]()
*   **Chase Decoding**: A soft-decision decoding algorithm that uses Log-Likelihood Ratios (LLRs) to flip the least reliable bits and retry BCH decoding. [ida_decode.c:108-176]()

### 3.3 SIMD Dispatch
The `simd_kernels.h` layer abstracts architecture-specific optimizations (AVX2, SSE4.2, NEON).
*   **`simd_baseline_update`**: Updates the adaptive noise floor history. [simd_generic.c:180-200]()
*   **`simd_fir_ccf`**: High-performance complex-float FIR filtering. [simd_avx2.c:300-350]()

## 4. System Mapping Diagrams

### 4.1 Natural Language to Code Entity Space: Pipeline Flow
This diagram maps the logical stages of signal processing to the specific code functions and structures that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IQ Ingestion"]
        B["Signal Detection"]
        C["Channelization"]
        D["Symbol Recovery"]
        E["Message Parsing"]
    end

    subgraph "Code Entity Space"
        A1["sdr_thread / spewer_thread"]
        B1["burst_detector_feed()"]
        C1["burst_downmix_process()"]
        D1["qpsk_demod_process()"]
        E1["ida_reassemble() / sbd_process()"]
    end

    A -- "raw IQ" --> A1
    B -- "energy peak" --> B1
    C -- "decimated samples" --> C1
    D -- "soft bits (LLR)" --> D1
    E -- "ACARS/SBD JSON" --> E1

    A1 -.-> B1
    B1 -.-> C1
    C1 -.-> D1
    D1 -.-> E1
```
**Sources:** [main.c:755-1100](), [burst_detect.c:64-147](), [burst_downmix.c:450-550](), [qpsk_demod.c:31-75](), [sbd_acars.c:76-124]()

### 4.2 Code Entity Space: Data Structure Relationships
This diagram shows how data is encapsulated as it moves through the system's internal queues.

```mermaid
classDiagram
    class samples_queue {
        +sample_buf_t* buffers
    }
    class burst_queue {
        +downmix_frame_t* frames
    }
    class frame_queue {
        +demod_frame_t* packets
    }

    class sample_buf_t {
        +void* data
        +uint64_t timestamp_ns
        +iq_format_t format
    }

    class downmix_frame_t {
        +float_complex* samples
        +double center_freq
        +float magnitude
    }

    class demod_frame_t {
        +uint8_t* bits
        +float* llr
        +ir_direction_t direction
    }

    samples_queue "1" *-- "many" sample_buf_t : contains
    burst_queue "1" *-- "many" downmix_frame_t : contains
    frame_queue "1" *-- "many" demod_frame_t : contains

    sample_buf_t --|> downmix_frame_t : "Processed by burst_downmix"
    downmix_frame_t --|> demod_frame_t : "Processed by qpsk_demod"
```
**Sources:** [sdr.h:40-60](), [burst_downmix.h:35-55](), [qpsk_demod.h:25-45](), [main.c:90-95]()

## 5. Network and Integration Terms

*   **GSMTAP**: A protocol for encapsulating cellular air interface frames over UDP. The sniffer uses this to pipe IDA frames to Wireshark. [gsmtap.c:10-50]()
*   **VITA 49 (VRT)**: A standard for transporting digitized RF data. The `vita49.c` module handles parsing VRT signal and context packets for network-based IQ input. [vita49.c:43-108]()
*   **ZMQ PUB/SUB**: Used for high-throughput distribution of raw demodulated bits to external toolkits like `iridium-toolkit`. [main.c:182-192]()
*   **SSE (Server-Sent Events)**: The mechanism used by the `web_map.c` server to push 1Hz updates to the Leaflet.js frontend. [web_map.c:17-20]()

**Sources:**
- Pipeline Flow: [main.c:755-1100](), [burst_detect.c:64-147](), [burst_downmix.c:450-550](), [qpsk_demod.c:31-75](), [sbd_acars.c:76-124]()
- Data Structures: [sdr.h:40-60](), [burst_downmix.h:35-55](), [qpsk_demod.h:25-45](), [main.c:90-95]()
- Iridium Protocol: [iridium.h:35-50](), [frame_decode.c:280-420](), [ida_decode.c:600-750]()
- Network: [gsmtap.c:10-50](), [vita49.c:43-108](), [web_map.c:17-20]()