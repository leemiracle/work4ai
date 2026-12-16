# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [iridium.h](iridium.h)
- [test-configurations.sh](test-configurations.sh)

</details>



`iridium-sniffer` is a standalone, high-performance Iridium satellite burst detector and demodulator written in C. It serves as a lightweight alternative to `gr-iridium`, eliminating the dependency on GNU Radio while maintaining full compatibility with the `iridium-toolkit` ecosystem [README.md:3-3]().

The system is designed for both real-time capture via various SDR backends (HackRF, BladeRF, USRP, etc.) and offline processing of IQ recordings [README.md:5-5](). It features a multi-threaded DSP pipeline optimized with SIMD kernels (AVX2, SSE4.2, NEON) and optional GPU acceleration for high-bandwidth burst detection [README.md:23-24]().

### Key Capabilities

*   **Integrated Decoding:** Unlike legacy pipelines that require external Python scripts, `iridium-sniffer` includes built-in decoders for IRA, IBC, and IDA frames, as well as ACARS/SBD extraction [README.md:9-9]().
*   **Visualization:** An embedded web map provides real-time Leaflet.js visualization of decoded ring alert positions and active satellites [README.md:7-7]().
*   **Network Interoperability:** Supports ZMQ PUB/SUB for multi-consumer setups and VITA 49 (VRT) for remote SDR ingestion [README.md:25-26]().
*   **Enhanced Signal Processing:** Employs Gardner timing recovery and Chase soft-decision BCH decoding to improve performance on weak signals [README.md:19-19](), [ARCHITECTURE.md:63-63]().

---

### System Data Flow

The following diagram illustrates the transition from physical signal ingestion to high-level protocol decoding, mapping logical stages to their primary implementation files.

**Signal to Data Pipeline**

```mermaid
graph TD
    subgraph "Ingestion Layer"
        A["SDR Hardware / IQ File"] -- "int8/int16/float IQ" --> B["spewer_thread (main.c)"]
        B -- "sample_buf_t" --> C["burst_detector_thread (burst_detect.c)"]
    end

    subgraph "DSP Layer"
        C -- "burst_queue" --> D["downmix_worker_thread (burst_downmix.c)"]
        D -- "frame_queue" --> E["frame_consumer_thread (qpsk_demod.c)"]
    end

    subgraph "Decoding & Output Layer"
        E -- "demod_frame_t" --> F["frame_decode.c (IRA/IBC)"]
        E -- "demod_frame_t" --> G["ida_decode.c (IDA/SBD)"]
        F --> H["web_map.c / doppler_pos.c"]
        G --> I["sbd_acars.c / gsmtap.c"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [ARCHITECTURE.md:5-86](), [main.c:92-102]()

---

### Major Subsystems

The application is structured into five primary functional blocks that operate concurrently to ensure real-time performance at sample rates up to 12 MHz.

| Subsystem | Primary Code Entities | Role |
| :--- | :--- | :--- |
| **Ingest** | `sdr.h`, `vita49.c`, `sigmf.c` | Abstraction of hardware and network sources into normalized IQ buffers. |
| **Detection** | `burst_detect.c`, `simd_kernels.h` | FFT-based sliding window detection with adaptive noise floor estimation. |
| **Downmix** | `burst_downmix.c`, `fir_filter.c` | CFO correction, decimation, and matched filtering of individual bursts. |
| **Demod** | `qpsk_demod.c`, `rotator.h` | Timing recovery (Gardner), PLL-based phase tracking, and DQPSK demodulation. |
| **Protocol** | `frame_decode.c`, `ida_decode.c` | BCH error correction, de-interleaving, and reassembly of Iridium messages. |

**Sources:** [ARCHITECTURE.md:88-123](), [iridium.h:1-54]()

---

### Component Relationship Diagram

This diagram maps the high-level functional concepts to the specific C files and data structures that manage them within the codebase.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Concept"
        SDR["SDR Input"]
        FFT["Burst Detection"]
        SYNC["Timing/Sync"]
        MSG["Protocol Decoding"]
    end

    subgraph "Code Entity Space"
        SDR_C["sdr.h / soapysdr.c"]
        DET_C["burst_detector_t (burst_detect.h)"]
        DOWN_C["downmix_frame_t (burst_downmix.h)"]
        DEC_C["ida_decode.h / sbd_acars.h"]
    end

    SDR -.-> SDR_C
    FFT -.-> DET_C
    SYNC -.-> DOWN_C
    MSG -.-> DEC_C

    SDR_C -->|"push_samples()"| DET_C
    DET_C -->|"burst_t"| DOWN_C
    DOWN_C -->|"demod_frame_t"| DEC_C
```
**Sources:** [ARCHITECTURE.md:18-31](), [sdr.h:123-123](), [burst_downmix.c:96-96]()

---

### Navigation

This wiki is organized into detailed guides for specific aspects of the system:

*   **[Getting Started](#1.1)**: Instructions for building the project on x86 and ARM (Pi 5), handling FFTW wisdom, and managing dependencies like `libacars-2`.
*   **[Command-Line Reference](#1.2)**: Detailed documentation of all CLI flags, including tuning parameters for the `burst_detector` and `qpsk_demod` stages.
*   **[Hardware Setup Examples](#1.3)**: Specific configurations and gain settings for HackRF, BladeRF, USRP, and other supported devices.

For a deep dive into the internal logic, see the **Core Architecture** section, which details the threading model and DSP implementation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [test-configurations.sh](test-configurations.sh)

</details>



This page provides technical instructions for installing, building, and performing the first-run configuration of `iridium-sniffer`. It covers dependency management for various platforms, CMake build options, and critical performance tuning for ARM-based systems.

## Installation and Build Prerequisites

`iridium-sniffer` is designed to be a lightweight, standalone alternative to GNU Radio-based solutions [README.md:1-3](). It supports a wide range of SDR hardware and optional acceleration backends.

### Core Dependencies
The following packages are required for a basic build:
*   **build-essential / cmake**: Build system and compiler [README.md:56]().
*   **libfftw3-dev**: Fast Fourier Transform library used for burst detection and synchronization [README.md:56]().
*   **Threads**: POSIX threads are required for the multi-threaded pipeline [CMakeLists.txt:46-47]().

### Optional Hardware Backends
The build system automatically detects installed SDR libraries [README.md:47](). To enable specific hardware support, install the corresponding development headers before running CMake:
*   **libhackrf-dev**: Support for HackRF One [README.md:59]().
*   **libbladerf-dev**: Support for BladeRF [README.md:60]().
*   **libuhd-dev**: Support for USRP (B2x0, N2x0, X3x0) [README.md:61]().
*   **libsoapysdr-dev**: Support for RTL-SDR, Airspy, and LimeSDR via SoapySDR [README.md:62]().
*   **SDRplay API**: Native support for RSP devices (requires manual installation from SDRplay website) [README.md:63]().

### Optional Feature Dependencies
*   **libacars-2**: Enables advanced ARINC-622/ADS-C/CPDLC decoding [README.md:65-66]().
*   **libzmq3-dev**: Enables ZeroMQ PUB/SUB output for multi-consumer compatibility [README.md:68-69]().
*   **OpenCL / Vulkan**: Required for GPU-accelerated burst detection [README.md:71-72]().

### Implementation Space: Dependency Mapping
The following diagram maps the relationship between system libraries and the internal SDR abstraction layer defined in `sdr.h` [ARCHITECTURE.md:123]().

**SDR Backend Integration**
```mermaid
graph TD
    subgraph "External Libraries"
        H[libhackrf]
        B[libbladerf]
        U[libuhd]
        S[libsoapysdr]
    end

    subgraph "Code Entities"
        SDR_H["sdr.h (Abstraction)"]
        H_C["hackrf.c"]
        B_C["bladerf.c"]
        U_C["usrp.c"]
        S_C["soapysdr.c"]
    end

    H --> H_C
    B --> B_C
    U --> U_C
    S --> S_C

    H_C --> SDR_H
    B_C --> SDR_H
    U_C --> SDR_H
    S_C --> SDR_H
    
    SDR_H --> PS["push_samples()"]
```
Sources: [CMakeLists.txt:50-56](), [CMakeLists.txt:181-196](), [ARCHITECTURE.md:123]()

---

## Build Configuration

`iridium-sniffer` uses CMake for configuration. The build system handles SIMD tiering and GPU plugin generation.

### Standard Build
```bash
mkdir build && cd build
cmake ..
make -j$(nproc)
```
[README.md:42-44]()

### CMake Options
| Option | Default | Description |
| :--- | :--- | :--- |
| `-DUSE_OPENCL=ON/OFF` | ON (if found) | Enable OpenCL GPU acceleration [CMakeLists.txt:122](). |
| `-DUSE_VULKAN=ON/OFF` | OFF | Enable Vulkan GPU acceleration (mutually exclusive with OpenCL) [CMakeLists.txt:123-127](). |
| `-DCMAKE_BUILD_TYPE` | RelWithDebInfo | Build type (Debug, Release, RelWithDebInfo) [CMakeLists.txt:40-43](). |

### SIMD Support
The build system detects the host architecture and enables relevant SIMD kernels:
*   **x86_64**: Enables SSE4.2 and AVX2+FMA tiers. The binary selects the best tier at runtime via `simd_init()` [CMakeLists.txt:159-169]().
*   **AArch64 (ARM)**: Enables NEON kernels, which are part of the base ISA [CMakeLists.txt:170-175]().

Sources: [CMakeLists.txt:1-43](), [CMakeLists.txt:122-127](), [CMakeLists.txt:159-175]()

---

## First-Run and Performance Tuning

### FFTW Wisdom (Crucial for ARM/Pi 5)
FFTW uses `FFTW_MEASURE` to benchmark algorithms at runtime. On ARM devices, this can cause a 30-60 second delay during the first run, leading to sample buffer overflows (`q_max` climbing) [README.md:107]().

`iridium-sniffer` manages wisdom in `~/.iridium-sniffer-fftw-wisdom` [README.md:109](). It is highly recommended to pre-generate this file:

| Sample Rate | Burst FFT Size | Wisdom Generation Command |
| :--- | :--- | :--- |
| 2.0 - 2.4 MHz | 2048 | `fftwf-wisdom -v -o ~/.iridium-sniffer-fftw-wisdom cof2048 cof4096 cob2048` |
| 10 MHz (Default) | 8192 | `fftwf-wisdom -v -o ~/.iridium-sniffer-fftw-wisdom cof8192 cof4096 cof2048 cob2048` |

[README.md:113-118]()

### GPU Plugin Setup
GPU acceleration is implemented as a runtime-loadable plugin named `libiridium-sniffer-gpu.so` [CMakeLists.txt:8](). If built with GPU support, `main.c` attempts to `dlopen` this library to offload the burst detection sliding FFT [ARCHITECTURE.md:16, 92]().

### Implementation Space: Startup Sequence
The following diagram illustrates the initialization flow from `main.c` through the various subsystems.

**System Initialization Flow**
```mermaid
graph TD
    START["main() [main.c:1]"] --> OPT["options_parse() [options.c]"]
    OPT --> SIMD["simd_init() [simd_generic.c]"]
    SIMD --> WISDOM["load_fftw_wisdom() [main.c]"]
    WISDOM --> GPU{"GPU Enabled?"}
    
    GPU -- YES --> DLOPEN["dlopen(libiridium-sniffer-gpu.so)"]
    GPU -- NO --> DETECTOR["burst_detector_create() [burst_detect.c]"]
    DLOPEN --> DETECTOR
    
    DETECTOR --> SDR["sdr_init() [hackrf.c/bladerf.c/etc]"]
    SDR --> THREADS["Spawn Pipeline Threads"]
    
    subgraph "Pipeline Threads"
        T1["spewer_thread"]
        T2["burst_detector_thread"]
        T3["downmix_worker_thread (N)"]
        T4["output_thread"]
    end
    
    THREADS --> T1
    THREADS --> T2
    THREADS --> T3
    THREADS --> T4
```
Sources: [main.c:92](), [ARCHITECTURE.md:92-95](), [README.md:109](), [CMakeLists.txt:8]()

---

## Validation with Test Suite

After building, you can verify the installation using the provided `test-configurations.sh` script. This script runs the sniffer against an IQ file and compares the output across different SIMD and GPU configurations to ensure bit-identical results [test-configurations.sh:2-4]().

```bash
# Run tests against a sample IQ file
./test-configurations.sh my_capture.cf32
```
The script checks:
1.  **Default mode**: AVX2 + GPU (if available) [test-configurations.sh:160]().
2.  **No GPU mode**: Forces CPU-only detection [test-configurations.sh:164]().
3.  **No SIMD mode**: Forces scalar fallback [test-configurations.sh:168]().
4.  **Parsed mode**: Validates internal IDA decoding [test-configurations.sh:178]().

Sources: [test-configurations.sh:1-178]()

---

# Page: Command-Line Reference

# Command-Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [options.c](options.c)

</details>



The `iridium-sniffer` utility uses a command-line interface to configure the DSP pipeline, hardware interfaces, and output sinks. Options are parsed in `options.c` using `getopt_long` [options.c:204-450](). This page provides a technical reference for these flags and their impact on the system architecture.

## Input Sources

The sniffer supports four primary methods for sample ingestion. One input source is required for operation.

| Flag | Description | Implementation |
|:---|:---|:---|
| `-f`, `--file` | Read IQ samples from a file. | Handled by `spewer_thread` [main.c:248-261](). |
| `-i`, `--interface` | Capture from hardware SDR. | Initializes backends in `sdr.c` [sdr.c:42-120](). |
| `--zmq-sub` | Subscribe to a ZMQ SUB socket for IQ. | Managed by `zmq_sub_thread` [main.c:278-292](). |
| `--vita49` | Listen for VITA 49 (VRT) UDP packets. | Handled in `vita49.c` [vita49.c:215-280](). |

### File Input and Formats
When using `--file`, the sniffer supports three formats via the `--format` flag: `ci8` (complex 8-bit integer), `ci16` (complex 16-bit integer), and `cf32` (complex 32-bit float) [options.c:45-48](). If a `.sigmf-meta` file is present, the sniffer automatically parses the sample rate and format using `sigmf_parse` [sigmf.c:54-135]().

### Network IQ Input Data Flow
The following diagram illustrates how network-based IQ samples (ZMQ/VITA49) are normalized before entering the `samples_queue`.

**Network IQ Ingestion Flow**
```mermaid
graph TD
    subgraph "Network Layer"
        ZMQ["zmq_sub_thread"]
        V49["vita49_thread"]
    end

    subgraph "Normalization [simd_kernels.h]"
        CI8["simd_convert_i8_cf"]
        CI16["simd_convert_i16_cf"]
    end

    ZMQ -- "Raw ZMQ Frames" --> CI16
    V49 -- "VRT Data Packets" --> CI16
    CI16 -- "float complex" --> SQ["samples_queue"]
    CI8 -- "float complex" --> SQ
    
    SQ -- "1024 sample blocks" --> BD["burst_detector_thread"]
```
Sources: [main.c:278-300](), [vita49.c:215-280](), [simd_kernels.h:45-50]()

---

## Signal Processing Tuning

These flags control the sensitivity and performance of the `burst_detector` and `burst_downmix` stages.

### Detection and SIMD
*   **`-d`, `--threshold`**: Sets the burst detection threshold in dB (default: 16.0) [options.c:177](). This value is used by `burst_detector_feed` to identify energy spikes above the estimated noise floor [burst_detect.c:240-260]().
*   **`--simd`**: Manually selects the SIMD instruction set (`avx2`, `sse42`, `neon`, or `scalar`). By default, `simd_init` performs runtime CPUID detection [simd_generic.c:25-60]().
*   **`--no-gpu`**: Disables the loading of `libiridium-sniffer-gpu.so`. When disabled, the system falls back to `fftwf_plan_dft_1d` for burst detection FFTs [burst_detect.c:110-130]().

### Demodulation Refinement
*   **`--gardner`**: Enables Gardner timing recovery in the downmix stage (enabled by default) [options.c:104](). It allows the receiver to track symbol timing offsets within the `burst_downmix_thread` [burst_downmix.c:450-480]().
*   **`--chase[=N]`**: Enables an experimental Chase soft-decision BCH decoder [options.c:182-188](). It uses Log-Likelihood Ratios (LLR) from `qpsk_demod.c` to flip the $N$ least-reliable bits when a BCH check fails in `ida_decode.c` [ida_decode.c:310-345]().

---

## Output Modes

The sniffer can simultaneously drive multiple output sinks.

| Flag | Role | Implementation |
|:---|:---|:---|
| `--parsed` | Outputs human-readable IDA/IRA/IBC lines. | `parsed_output` in `frame_output.c` [frame_output.c:110-150](). |
| `--web` | Starts the Leaflet-based web server. | `web_map_init` in `web_map.c` [web_map.c:500-540](). |
| `--gsmtap` | Encapsulates IDA frames in GSMTAP/UDP. | `gsmtap_send` in `gsmtap.c` [gsmtap.c:60-95](). |
| `--zmq` | Publishes RAW frames to a ZMQ PUB socket. | `frame_output_zmq_init` [frame_output.c:45-70](). |
| `--acars` | Decodes ACARS/SBD payloads. | `acars_decode_frame` in `sbd_acars.c` [sbd_acars.c:120-200](). |
| `--feed` | Streams ACARS/SBD to a remote TCP/UDP IP. | `feed_send` in `sbd_acars.c` [sbd_acars.c:850-880](). |

### Output Data Flow Diagram
This diagram maps the CLI flags to the internal output functions and data structures.

**Output Routing Logic**
```mermaid
graph LR
    FC["frame_consumer_thread"] -- "demod_frame_t" --> FO["frame_output_dispatch"]
    
    FO -- "--parsed" --> PO["parsed_output()"]
    FO -- "--gsmtap" --> GS["gsmtap_send()"]
    FO -- "--zmq" --> ZQ["frame_output_zmq_send()"]
    FO -- "--acars" --> AC["acars_decode_frame()"]
    
    AC -- "--feed" --> FS["feed_send()"]
    AC -- "--web" --> WM["web_map_update_aircraft()"]
    
    subgraph "frame_output.c"
        PO
        ZQ
    end
    subgraph "sbd_acars.c"
        AC
        FS
    end
```
Sources: [frame_output.c:80-160](), [sbd_acars.c:120-200](), [main.c:380-410]()

---

## Hardware-Specific Options

Hardware backends are initialized in `sdr.c` [sdr.c:42-120](). Each supported device has specific gain and configuration flags parsed in `options.c`.

### HackRF
*   **`--hackrf-lna`**: IF gain (0-40 dB, 8 dB steps).
*   **`--hackrf-vga`**: Baseband gain (0-62 dB, 2 dB steps).
*   **`--hackrf-amp`**: Enable 14 dB RF pre-amp [options.c:161-163]().

### BladeRF / USRP
*   **`--bladerf-gain`**: Global gain in dB [options.c:164]().
*   **`--usrp-gain`**: Global gain in dB [options.c:165]().
*   **`--clock-source` / `--time-source`**: Configures `internal`, `external`, or `gpsdo` for UHD/BladeRF devices [options.c:157-158]().

### SoapySDR (RTL-SDR, Airspy, etc.)
*   **`--soapy-gain`**: Aggregate gain [options.c:166]().
*   **`--soapy-gain-element`**: Sets specific gain stages (e.g., `LNA:10,MIX:9`). This is highly recommended for Airspy R2 users to avoid saturation [options.c:169-172]().
*   **`--soapy-setting`**: Pass arbitrary key-value strings to the Soapy driver (e.g., `bitpack:true`) [options.c:173-175]().

### SDRplay
*   **`--sdrplay-gain`**: IF gain reduction (20-59). Note: Setting this value disables the hardware AGC [options.c:167]().

Sources: [options.c:160-175](), [sdr.c:42-120](), [hackrf.c:50-80](), [soapysdr.c:100-150]()

---

# Page: Hardware Setup Examples

# Hardware Setup Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/airspy-r2.sh](examples/airspy-r2.sh)
- [examples/bladerf.sh](examples/bladerf.sh)
- [examples/hackrf.sh](examples/hackrf.sh)
- [examples/rtl-sdr.sh](examples/rtl-sdr.sh)
- [examples/usrp-b2x0.sh](examples/usrp-b2x0.sh)

</details>



This page provides technical guidance and quick-start configurations for various Software Defined Radio (SDR) hardware supported by `iridium-sniffer`. Each device has unique characteristics regarding bit depth, bandwidth limitations, and gain staging that affect the performance of the burst detection and demodulation pipeline.

## Hardware Data Flow and Implementation

The `iridium-sniffer` architecture utilizes a unified SDR abstraction layer defined in `sdr.h`. Each hardware backend implements a specific set of functions to initialize the radio, configure gain/sample rates, and stream samples into the `samples_queue`.

### SDR Abstraction to Code Entity Mapping

The following diagram illustrates how natural language hardware concepts map to the internal C structures and backend implementations.

**SDR Backend Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        H_HACKRF["HackRF One"]
        H_BLADERF["BladeRF 2.0"]
        H_USRP["USRP B2x0"]
        H_SOAPY["RTL-SDR / Airspy"]
    end

    subgraph "Code Entity Space (Backends)"
        B_HACKRF["hackrf.c"]
        B_BLADERF["bladerf.c"]
        B_USRP["usrp.c"]
        B_SOAPY["soapysdr.c"]
    end

    subgraph "Common Interface"
        SDR_H["sdr.h: sdr_t"]
        PUSH["sdr.h: push_samples()"]
        QUEUE["main.c: samples_queue"]
    end

    H_HACKRF --> B_HACKRF
    H_BLADERF --> B_BLADERF
    H_USRP --> B_USRP
    H_SOAPY --> B_SOAPY

    B_HACKRF --> SDR_H
    B_BLADERF --> SDR_H
    B_USRP --> SDR_H
    B_SOAPY --> SDR_H

    SDR_H --> PUSH
    PUSH --> QUEUE
```
Sources: [README.md:29-30](), [README.md:127-135]()

## Device Specific Configurations

### HackRF One
The HackRF One utilizes an 8-bit ADC and supports sample rates up to 20 MHz. It features three distinct gain stages: LNA (IF), VGA (Baseband), and a switchable 14 dB RF amplifier.

*   **LNA Gain:** 0-40 dB (8 dB steps)
*   **VGA Gain:** 0-62 dB (2 dB steps)
*   **RF Amp:** +14 dB fixed
*   **Implementation:** Handled via `hackrf_sample_callback` in `hackrf.c`.

**Recommended Settings:**
```bash
# With external LNA (Bias-T enabled)
iridium-sniffer -l -i hackrf-0 -B --hackrf-lna=40 --hackrf-vga=20

# Without external LNA (RF amp enabled)
iridium-sniffer -l -i hackrf-0 --hackrf-lna=40 --hackrf-vga=20 --hackrf-amp
```
Sources: [examples/hackrf.sh:1-15]()

### BladeRF 2.0 micro
The BladeRF uses the AD9361 transceiver (12-bit ADC). While capable of 40 MHz bandwidth, it is typically used at 10 MHz for Iridium.

*   **Gain Range:** -15 to 60 dB.
*   **Sensitivity Note:** The BladeRF 2.0 often requires an external filtered LNA for L-band performance comparable to USRP devices.
*   **Implementation:** Uses `bladerf_stream` and `bladerf_sync_config` in `bladerf.c`.

**Recommended Settings:**
```bash
iridium-sniffer -l -i bladerf0 --bladerf-gain=40
```
Sources: [examples/bladerf.sh:1-17]()

### USRP B2x0 / B205mini
Ettus USRP devices provide high dynamic range via a 12-bit ADC and the UHD driver. 

*   **Gain Range:** 0-76 dB.
*   **Performance:** Generally considered the gold standard for Iridium capture due to the AD9361 integration and stable UHD clocking.
*   **Implementation:** Managed by `usrp_make_receive_stream` in `usrp.c`.

**Recommended Settings:**
```bash
iridium-sniffer -l --usrp-gain=50
```
Sources: [examples/usrp-b2x0.sh:1-14]()

### Airspy R2
The Airspy R2 is supported via `soapysdr.c`. It provides a 12-bit ADC and 10 MHz bandwidth.

*   **Gain Staging:** LNA (0-15), MIX (0-15), VGA (0-15).
*   **Tuning Guidance:** High gains (45 dB) often overload the ADC, significantly reducing the burst detection rate. A "sweet spot" of 30 dB total gain typically yields the best Unique Word (UW) pass rate.

**Recommended Settings:**
```bash
# Aggregate gain distribution
iridium-sniffer -l -i soapy-0 --soapy-gain=30

# Per-element manual control
iridium-sniffer -l -i soapy-0 --soapy-gain-element=LNA:10 --soapy-gain-element=MIX:9 --soapy-gain-element=VGA:10
```
Sources: [examples/airspy-r2.sh:1-25]()

### RTL-SDR (via SoapySDR)
RTL-SDR devices are limited to ~2.4 MHz bandwidth, which is insufficient to cover the full 10.5 MHz Iridium band.

*   **Frequency Shift:** Because of the narrow bandwidth, the center frequency should be shifted to `1625.5 MHz` to capture the most active Ring Alert and Broadcast channels.
*   **Sample Rate:** Must be explicitly lowered using `-r 2400000`.
*   **Implementation:** Leverages the `soapysdr.c` wrapper.

**Recommended Settings:**
```bash
iridium-sniffer -l -i soapy-0 -r 2400000 -c 1625500000 --soapy-gain=40
```
Sources: [examples/rtl-sdr.sh:1-24]()

## Gain Tuning and Bandwidth Summary

The following table summarizes the hardware limitations and recommended starting points for gain tuning.

| Device | ADC Bits | Max Bandwidth | Recommended Gain | Key CLI Flag |
| :--- | :--- | :--- | :--- | :--- |
| **HackRF** | 8-bit | 20 MHz | LNA: 40, VGA: 20 | `--hackrf-lna`, `--hackrf-vga` |
| **BladeRF** | 12-bit | 40 MHz | 40 dB | `--bladerf-gain` |
| **USRP B2x0** | 12-bit | 56 MHz | 50 dB | `--usrp-gain` |
| **Airspy R2** | 12-bit | 10 MHz | 30 dB | `--soapy-gain` |
| **RTL-SDR** | 8-bit | 2.4 MHz | 40 dB | `--soapy-gain`, `-r 2400000` |

### Gain vs. Burst Detection Relationship

The relationship between hardware gain and the software's `burst_detector.c` is critical. If gain is too high, the noise floor rises, and ADC clipping occurs, causing the `simd_relative_mag` check to fail or produce distorted signals that cannot be downmixed.

**Hardware to Software Gain Interaction**
```mermaid
graph TD
    subgraph "SDR Hardware"
        ADC["ADC Sampling"]
        AMP["Gain Stages (LNA/VGA)"]
    end

    subgraph "Ingest Thread (spewer_thread)"
        SDR_READ["sdr_read()"]
        BUF["sample_buf_t"]
    end

    subgraph "Detection Thread (burst_detector_thread)"
        FFT["Burst FFT"]
        MAG["simd_relative_mag()"]
        THRESH["Threshold Logic"]
    end

    AMP --> ADC
    ADC --> SDR_READ
    SDR_READ --> BUF
    BUF --> FFT
    FFT --> MAG
    MAG --> THRESH

    style THRESH stroke-width:2px
```
Sources: [README.md:107-118](), [examples/airspy-r2.sh:5-10]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [iridium.h](iridium.h)
- [main.c](main.c)
- [test-configurations.sh](test-configurations.sh)

</details>



The `iridium-sniffer` architecture is designed as a high-performance, multi-threaded DSP pipeline. It replaces the heavy GNU Radio dependency of `gr-iridium` with a streamlined C implementation utilizing a producer-consumer model. The system is optimized for real-time processing of 10 MHz bandwidths on modern CPUs and GPUs, employing SIMD kernels and plugin-based acceleration.

### High-Level Pipeline Overview

The pipeline consists of five primary stages, each decoupled by blocking queues to maximize throughput and minimize latency. Samples are ingested from various sources (SDR hardware, IQ files, or network streams) and flow through detection, downmixing, and demodulation before being serialized to the output.

High-Level Data Flow:
```mermaid
graph LR
    subgraph Ingestion ["Ingestion (SDR/File/Net)"]
        A["spewer_thread / sdr_callback"]
    end

    subgraph Detection ["Burst Detection"]
        B["burst_detector_thread"]
    end

    subgraph Downmix ["Downmix Workers (N Threads)"]
        C["burst_downmix_thread"]
    end

    subgraph Demod ["Demod & Decode"]
        D["frame_consumer_thread"]
    end

    subgraph Output ["Output & Stats"]
        E["output_thread"]
        F["stats_thread"]
    end

    A -- "samples_queue" --> B
    B -- "burst_queue" --> C
    C -- "frame_queue" --> D
    D -- "Internal Call" --> E
    D -.-> F
    
    Sources: [ARCHITECTURE.md:5-86](), [main.c:1220-1350]()
```

---

### Threading and Queue Model
The system utilizes three primary `blocking_queue_t` structures to manage data flow between threads. This design allows the "Downmix Workers" to scale across multiple CPU cores, which is necessary because downmixing and matched filtering are the most computationally expensive stages.

*   **samples_queue**: Transfers raw IQ buffers from the ingestion thread to the burst detector.
*   **burst_queue**: Contains extracted bursts (time, frequency, and raw samples) for the worker pool.
*   **frame_queue**: Holds demodulated symbols and metadata ready for serialization or protocol decoding.

For details, see [Threading and Queue Model](#2.1).

Sources: [main.c:90-95](), [ARCHITECTURE.md:18-31]()

---

### Pipeline Stages

#### 1. Burst Detection
The `burst_detector_thread` performs a sliding FFT on the incoming 10 MHz stream. It maintains an adaptive noise floor using a circular history of FFT frames and identifies bursts using a threshold/hysteresis state machine. When a burst is detected, a slice of the IQ ring buffer is extracted and pushed to the `burst_queue`. This stage can be accelerated via GPU plugins (OpenCL/Vulkan).

For details, see [Burst Detection](#2.2).

Sources: [burst_detect.c:1-50](), [ARCHITECTURE.md:11-16]()

#### 2. Burst Downmixing and Matched Filtering
A pool of worker threads (defaulting to 4) pulls individual bursts from the `burst_queue`. Each worker performs:
*   **Coarse CFO Correction**: Shifting the burst to baseband.
*   **Decimation**: Reducing the sample rate to 250 kHz (10 symbols per sample).
*   **Sync Correlation**: Identifying the Unique Word (UW) for Uplink or Downlink.
*   **Matched Filtering**: Applying a Root-Raised Cosine (RRC) filter.

For details, see [Burst Downmixing and Matched Filtering](#2.3).

Sources: [burst_downmix.c:1-100](), [ARCHITECTURE.md:20-29]()

#### 3. QPSK Demodulation and Frame Output
The `frame_consumer_thread` takes the filtered symbols and performs fine timing recovery (Gardner), phase synchronization (PLL), and DQPSK demodulation. The resulting bits are then passed to the output stage. If enabled, the system performs inline protocol decoding (IRA/IBC/IDA) to feed the web map or ACARS decoders.

For details, see [QPSK Demodulation and Frame Output](#2.4).

Sources: [qpsk_demod.c:1-40](), [ARCHITECTURE.md:33-40]()

---

### Code Entity Mapping

The following diagram maps the logical pipeline stages to the specific C files and data structures that implement them.

Entity Association Diagram:
```mermaid
graph TD
    subgraph "Input Space"
        SDR["SDR Backends (hackrf.c, usrp.c, etc.)"]
        V49["vita49.c (VITA 49 UDP)"]
    end

    subgraph "Processing Space"
        BD["burst_detect.c"]
        BM["burst_downmix.c"]
        QD["qpsk_demod.c"]
    end

    subgraph "Data Structures"
        BQ["burst_t (Burst metadata)"]
        DF["downmix_frame_t (Symbols)"]
        RF["demod_frame_t (Bits)"]
    end

    SDR --> BD
    V49 --> BD
    BD -- "Creates" --> BQ
    BQ -- "Processed by" --> BM
    BM -- "Creates" --> DF
    DF -- "Processed by" --> QD
    QD -- "Creates" --> RF
    
    Sources: [main.c:46-60](), [ARCHITECTURE.md:90-115]()
```

### System Component Interactions

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **FFTW Locking** | [fftw_lock.h:34-34]() | Manages `fftw_planner_mutex` for thread-safe FFT plan creation. |
| **SIMD Dispatch** | [simd_kernels.h:110-110]() | Runtime selection of AVX2, SSE4.2, or NEON kernels. |
| **SDR Abstraction** | [sdr.h:1-20]() | Provides `sample_buf_t` and `push_samples` interface for all inputs. |
| **Protocol Logic** | [iridium.h:1-54]() | Defines constants like `IR_SYMBOLS_PER_SECOND` (25k) and `IR_UW_DL`. |

Sources: [main.c:66-68](), [ARCHITECTURE.md:110-123]()

---

# Page: Threading and Queue Model

# Threading and Queue Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [LICENSE](LICENSE)
- [bladerf.h](bladerf.h)
- [blocking_queue.h](blocking_queue.h)
- [cmake/Modules/FindBladeRF.cmake](cmake/Modules/FindBladeRF.cmake)
- [cmake/Modules/FindFFTW.cmake](cmake/Modules/FindFFTW.cmake)
- [cmake/Modules/FindHackRF.cmake](cmake/Modules/FindHackRF.cmake)
- [main.c](main.c)
- [test-configurations.sh](test-configurations.sh)

</details>



The `iridium-sniffer` architecture is built around a multi-threaded producer-consumer pipeline designed to handle high-bandwidth IQ data (up to 10 MHz) in real-time. It utilizes fixed-capacity blocking queues to manage data flow between specialized threads, ensuring that burst detection and demodulation can scale across multiple CPU cores.

## Pipeline Overview

The pipeline consists of five primary thread types connected by three thread-safe blocking queues. This model allows the computationally intensive burst detection and downmixing stages to operate in parallel.

### Data Flow Diagram

The following diagram illustrates the relationship between the thread entities and the queues they inhabit.

**Pipeline Entity Relationship**
```mermaid
graph TD
    subgraph "Ingest Layer"
        A["spewer_thread / SDR_thread"]
    end

    subgraph "Detection Layer"
        B["burst_detector_thread"]
    end

    subgraph "Worker Layer"
        C1["burst_downmix_worker 1"]
        C2["burst_downmix_worker 2"]
        C3["burst_downmix_worker N"]
    end

    subgraph "Output Layer"
        D["frame_consumer_thread"]
        E["output_thread"]
    end

    A -- "sample_buf_t*" --> Q1["samples_queue (Blocking_Queue)"]
    Q1 --> B
    B -- "burst_t*" --> Q2["burst_queue (Blocking_Queue)"]
    Q2 --> C1 & C2 & C3
    C1 & C2 & C3 -- "downmix_frame_t*" --> Q3["frame_queue (Blocking_Queue)"]
    Q3 --> D
    D --> E
```
Sources: [ARCHITECTURE.md:5-86](), [main.c:1220-1250]() (implied by file map and logic).

## Thread Roles and Implementation

### 1. Ingest Threads (Spewer / SDR)
Depending on the input source, a specific ingest thread is spawned to feed raw samples into the pipeline.
*   **`spewer_thread`**: Used for file playback. It reads raw IQ data from disk and pushes it into the `samples_queue`.
*   **SDR Backends**: Hardware-specific threads (e.g., `hackrf_stream_thread`, `bladerf_stream_thread`) receive samples from the hardware driver and enqueue them.
*   **`zmq_sub_thread`**: Receives samples over the network via ZMQ.
*   **`vita49_thread`**: Handles VITA 49 UDP streams, including context packet parsing.

### 2. Burst Detector Thread
The `burst_detector_thread` is the single-threaded bottleneck of the detection phase. It performs:
*   Continuous sliding FFTs (typically 8192-point).
*   Adaptive noise floor estimation.
*   State machine management for burst triggers.
*   **Memory Ownership**: It consumes `sample_buf_t` from `samples_queue`, extracts bursts into `burst_t` structures, and frees the original sample buffers once processed.

### 3. Burst Downmix Workers
These are a pool of worker threads (defaulting to 4) that perform the bulk of the DSP work.
*   **Function**: They pull `burst_t` from the `burst_queue`.
*   **Processing**: CFO correction, decimation, RRC filtering, and sync word correlation.
*   **Parallelism**: Since bursts are independent, this stage scales linearly with the number of workers.

### 4. Frame Consumer & Output Threads
*   **`frame_consumer_thread`**: Collects `downmix_frame_t` from the `frame_queue`. It performs QPSK demodulation and protocol decoding (IRA/IBC/IDA).
*   **`output_thread`**: Ensures that the final data is written to `stdout` or network sinks in a strictly serial fashion to maintain chronological integrity for the `iridium-toolkit`.

### 5. Stats Thread
A background thread that wakes up every 1 second to print pipeline health metrics (queue depths, burst counts, CPU usage) to `stderr`.

Sources: [ARCHITECTURE.md:8-86](), [main.c:104-201](), [main.c:1220-1250]()

## Blocking Queues

The system uses the `Blocking_Queue` implementation defined in `blocking_queue.h`. These queues use a circular buffer and fair locks to prevent thread starvation.

| Queue Name | Capacity | Data Type | Producer | Consumer |
| :--- | :--- | :--- | :--- | :--- |
| `samples_queue` | 128 | `sample_buf_t*` | Ingest Threads | `burst_detector_thread` |
| `burst_queue` | 2048 | `burst_t*` | `burst_detector_thread` | `burst_downmix_worker` |
| `frame_queue` | 512 | `downmix_frame_t*` | `burst_downmix_worker` | `frame_consumer_thread` |

Sources: [blocking_queue.h:129-165](), [ARCHITECTURE.md:18-31]()

## Synchronization Primitives

### FFTW Planner Mutex
FFTW planning is not thread-safe. The system uses a global mutex to protect calls to `fftwf_plan_dft_1d` and similar functions during the initialization of worker threads.
*   **Identifier**: `fftw_planner_mutex` [main.c:67-67]()
*   **Header**: `fftw_lock.h` [fftw_lock.h:1-34]()

### VITA 49 Context Synchronization
When using VITA 49 input, the pipeline must often wait for a "Context Packet" to define the sample rate and frequency before processing can begin.
*   **Primitive**: `pthread_cond_t vita49_ctx_cond` and `pthread_mutex_t vita49_ctx_mutex` [main.c:208-209]()
*   **Flag**: `vita49_ctx_ready` [main.c:210-210]()

### Atomic Counters
Atomic variables are used for high-frequency statistics tracking (e.g., total samples processed, bursts dropped) to avoid mutex overhead in the hot path.
*   **Header**: `<stdatomic.h>` [main.c:19-19]()

## Memory Ownership Rules

To avoid race conditions and expensive copies, `iridium-sniffer` follows a strict ownership transfer model:

1.  **Ingest**: Allocates a buffer, fills it with IQ data, and passes the pointer to `samples_queue`.
2.  **Detector**: Owns the buffer while scanning. It creates `burst_t` objects which contain *copies* of the relevant IQ segments from the ring buffer. It frees the ingest buffer when the sliding window moves past it.
3.  **Workers**: Own the `burst_t` object. Once downmixing is complete, they allocate a `downmix_frame_t`, transfer relevant metadata, and free the `burst_t`.
4.  **Consumer**: Owns the `downmix_frame_t`. After demodulation and output, it frees the frame structure.

**Thread-Queue Implementation Mapping**
```mermaid
classDiagram
    class Blocking_Queue {
        +Fair_Lock get_lock
        +Fair_Lock add_lock
        +pthread_mutex_t mutex
        +void** queue
        +unsigned int queue_size
        +blocking_queue_put()
        +blocking_queue_take()
    }

    class Main_State {
        +pthread_mutex_t fftw_planner_mutex
        +pthread_cond_t vita49_ctx_cond
        +atomic_int bursts_detected
    }

    Blocking_Queue <|-- samples_queue
    Blocking_Queue <|-- burst_queue
    Blocking_Queue <|-- frame_queue
    Main_State --> Blocking_Queue : Manages
```
Sources: [blocking_queue.h:129-184](), [main.c:67-210]()

---

# Page: Burst Detection

# Burst Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burst_detect.c](burst_detect.c)
- [burst_detect.h](burst_detect.h)
- [config.h.in](config.h.in)
- [frame_output.c](frame_output.c)
- [frame_output.h](frame_output.h)
- [opencl/burst_fft.c](opencl/burst_fft.c)
- [opencl/burst_fft.h](opencl/burst_fft.h)
- [simd_neon.c](simd_neon.c)
- [vulkan/burst_fft.c](vulkan/burst_fft.c)

</details>



The burst detection subsystem is responsible for identifying Iridium transmissions within a wideband spectrum. It implements a sliding FFT-based energy detector with adaptive noise floor estimation, a hysteresis-driven state machine for burst tracking, and a ring buffer for extracting precise IQ segments. This stage bridges the gap between raw continuous sample streams and discrete burst objects.

## Overview and Data Flow

The `burst_detector_t` [burst_detect.c:64-147]() operates as a consumer of wideband samples (typically 2 MHz or 10 MHz) and a producer of `burst_data_t` [burst_detect.h:40-48]() objects. It supports both CPU-based processing via FFTW and GPU-accelerated processing via a plugin architecture.

### Signal Processing Pipeline

1.  **Windowing**: Incoming samples are multiplied by a Blackman window [burst_detect.c:381-383]() to reduce spectral leakage.
2.  **FFT**: A forward FFT converts time-domain samples to the frequency domain.
3.  **Magnitude & Shift**: The magnitude squared is computed, and the spectrum is DC-shifted [burst_detect.c:420-425]() to place the center frequency at the center of the array.
4.  **Adaptive Baseline**: A circular history of previous FFT frames is maintained to estimate the per-bin noise floor [burst_detect.c:431-443]().
5.  **Detection**: Bins exceeding a relative magnitude threshold [burst_detect.c:446-451]() are identified as potential burst peaks.
6.  **State Machine**: Peaks are associated with active burst tracks or used to instantiate new ones [burst_detect.c:460-475]().

### Code Entity Relationship
The following diagram illustrates the relationship between the primary data structures and the functional units in the detection pipeline.

Title: Burst Detection Entity Map
```mermaid
graph TD
    subgraph "Input Processing"
        A["burst_detector_feed"] --> B["simd_convert_i8_cf"]
        B --> C["Ring Buffer (ringbuf)"]
    end

    subgraph "Spectral Analysis"
        C --> D["burst_detector_process_frame"]
        D --> E["simd_window_cf"]
        E --> F["FFT (FFTW or GPU)"]
        F --> G["simd_fftshift_mag"]
    end

    subgraph "Detection Logic"
        G --> H["simd_baseline_update"]
        H --> I["simd_relative_mag"]
        I --> J["Peak Search & Sort"]
        J --> K["Burst State Machine"]
    end

    subgraph "Output"
        K --> L["active_burst_t"]
        L --> M["burst_data_t"]
        M --> N["burst_queue"]
    end

    style A fill:none
    style N fill:none
```
Sources: [burst_detect.c:335-360](), [burst_detect.c:373-500](), [burst_detect.h:29-48]()

## Implementation Details

### Adaptive Noise Floor Estimation
To handle varying noise environments and hardware gains, the detector maintains a `baseline_history` [burst_detect.c:86-88]().
*   **History Size**: Typically 512 frames [burst_detect.h:61]().
*   **Squelch Logic**: If a bin is currently part of a detected burst, it is masked (using `burst_mask`) [burst_detect.c:433-435]() and not added to the baseline history to prevent the signal from raising the noise floor estimate.
*   **SIMD Acceleration**: The baseline update is performed using `simd_baseline_update` [simd_kernels.h:58](), which subtracts the oldest frame and adds the newest frame to a running sum.

### Burst State Machine
Bursts are tracked using the `active_burst_t` [burst_detect.c:47-55]() structure. The detector manages three lists: `bursts` (active), `new_bursts`, and `gone_bursts`.

| State Action | Description |
| :--- | :--- |
| **Creation** | When a peak exceeds `threshold`, a new `active_burst_t` is created with a unique `burst_id` [burst_detect.c:472-475](). |
| **Update** | If a new peak falls within `burst_width` bins of an existing burst, the burst's `last_active` index is updated [burst_detect.c:460-464](). |
| **Hysteresis** | A burst remains active until no peaks are detected within its width for `burst_post_len` samples [burst_detect.c:484-486](). |
| **Extraction** | Once a burst is marked "gone", the detector extracts the IQ samples from the `ringbuf` [burst_detect.c:505-515]() and pushes a `burst_data_t` to the next stage. |

Sources: [burst_detect.c:45-118](), [burst_detect.c:453-530]()

## GPU Plugin Architecture

The detector can offload FFT and magnitude computations to a GPU via a dynamic library (`libiridium-sniffer-gpu.so`). This is managed by `gpu_plugin_load` [burst_detect.c:186-250]().

### Backend Support
*   **OpenCL**: Uses standard OpenCL kernels for windowing and magnitude [opencl/burst_fft.c:50-78]().
*   **Vulkan**: Uses the `VkFFT` library. On platforms like the Raspberry Pi 5, it utilizes host-visible coherent memory for zero-copy transfers between the CPU and VideoCore VII GPU [vulkan/burst_fft.c:24-26]().

### Batching Logic
To minimize API overhead, frames are accumulated into a `gpu_batch_input` buffer [burst_detect.c:141](). When the batch reaches `gpu_batch_size` (default 16), `gpu_process` is called [burst_detect.c:404-415]().

Sources: [burst_detect.c:136-147](), [opencl/burst_fft.h:35-47](), [vulkan/burst_fft.c:118-125]()

## Key Functions

### `burst_detector_create`
Initializes the detector state, allocates buffers, plans FFTW (if not using GPU), and attempts to load the GPU plugin [burst_detect.c:561-710](). It calculates the detection threshold based on the desired dB level and FFT bin processing gain.

### `burst_detector_feed`
The primary entry point for samples. It:
1.  Converts `int8_t` samples to `float complex` using `simd_convert_i8_cf` [burst_detect.c:343]().
2.  Writes samples into the internal `ringbuf` [burst_detect.c:351]().
3.  Triggers `burst_detector_process_frame` every `fft_size` samples [burst_detect.c:356]().

### `burst_detector_thread`
The execution loop for the `burst_detector` thread [burst_detect.c:833-875](). It dequeues wideband sample blocks from `samples_queue`, feeds them to the detector, and provides a callback that pushes completed `burst_data_t` objects into `burst_queue`.

Title: Threaded Data Flow (Queue Integration)
```mermaid
sequenceDiagram
    participant S as Spewer/SDR Thread
    participant Q1 as samples_queue
    participant B as burst_detector_thread
    participant Q2 as burst_queue

    S->>Q1: push(sample_buf_t)
    B->>Q1: pop()
    B->>B: burst_detector_feed()
    Note over B: FFT & Detection State Machine
    B->>Q2: push(burst_data_t)
```
Sources: [burst_detect.c:335-360](), [burst_detect.c:833-875](), [burst_detect.h:97]()

---

# Page: Burst Downmixing and Matched Filtering

# Burst Downmixing and Matched Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [burst_downmix.c](burst_downmix.c)
- [burst_downmix.h](burst_downmix.h)
- [fftw_lock.h](fftw_lock.h)
- [fir_filter.c](fir_filter.c)
- [fir_filter.h](fir_filter.h)
- [qpsk_demod.c](qpsk_demod.c)
- [qpsk_demod.h](qpsk_demod.h)
- [rotator.h](rotator.h)
- [simd_avx2.c](simd_avx2.c)
- [window_func.c](window_func.c)
- [window_func.h](window_func.h)

</details>



The burst downmixing stage is a multi-step DSP pipeline responsible for transforming raw candidate bursts identified by the detector into synchronized, filtered, and frequency-corrected IQ frames ready for demodulation. This stage operates as a pool of worker threads consuming from the `burst_queue` and producing `downmix_frame_t` structures.

## Downmix Pipeline Overview

The pipeline implements a series of transformations to compensate for the high Doppler shifts (Carrier Frequency Offset - CFO) and timing uncertainties inherent in Iridium satellite communications.

### 1. Coarse CFO Correction and Decimation
Bursts are initially shifted in frequency using a complex rotator to center the signal based on the coarse frequency estimate from the detector [burst_downmix.c:13-20](). The signal is then decimated to a standard processing rate (typically 250 kHz, providing 10 samples per symbol) using a decimating FIR low-pass filter [burst_downmix.c:4-5]().

### 2. Burst Start Detection
A magnitude-based thresholding algorithm locates the precise start of the burst within the extracted window. It uses a smoothing FIR filter on the signal magnitude to avoid false triggers from noise spikes [burst_downmix.c:73-76]().

### 3. Fine CFO Estimation
Fine frequency correction is achieved by squaring the signal (to remove BPSK/QPSK modulation) and performing an FFT [burst_downmix.c:80-87](). The peak in the squared FFT spectrum, refined via quadratic interpolation, provides a high-precision CFO estimate that is then applied to the burst [burst_downmix.c:16-19]().

### 4. Matched Filtering (RRC)
The signal is passed through a Root-Raised Cosine (RRC) filter [burst_downmix.c:77](). This matched filter maximizes the Signal-to-Noise Ratio (SNR) at the sampling instants and minimizes Inter-Symbol Interference (ISI) when combined with the transmitter's pulse shaping [fir_filter.c:72-111]().

### 5. Sync Word Correlation and Phase Alignment
The pipeline performs FFT-based cross-correlation against known Iridium Unique Word (UW) patterns for both Uplink and Downlink [burst_downmix.c:88-108](). This identifies the burst direction and the exact sample index of the frame start. Finally, the phase is rotated to align the first symbols with the ideal QPSK constellation [burst_downmix.c:19-20]().

### 6. Gardner Timing Recovery
If enabled, a Gardner Timing Error Detector (TED) with cubic interpolation is used to track symbol timing drifts across the duration of the burst, ensuring the decimation to 1 sample-per-symbol (sps) occurs at the optimal eye-opening [qpsk_demod.c:114-159]().

---

## Data Flow and Code Entities

The following diagram maps the logical DSP stages to the specific code structures and functions in `burst_downmix.c`.

### DSP Pipeline to Code Mapping
```mermaid
graph TD
    subgraph "Ingestion"
        BQ["burst_queue (Blocking_Queue)"]
        BDW["burst_downmix_thread"]
    end

    subgraph "Coarse Processing"
        ROT["rotator_rotate_n"]
        LPF["fir_filter_ccf_dec (input_fir)"]
    end

    subgraph "Fine Correction"
        SQ["Squared FFT (cfo_fft_plan)"]
        QI["Quadratic Interpolation"]
        RRC["fir_filter_ccf (rrc_fir)"]
    end

    subgraph "Synchronization"
        COR["FFT Correlation (corr_fwd_plan)"]
        UWS["Unique Word Templates (dl_sync_fft/ul_sync_fft)"]
        PHS["Phase Alignment"]
    end

    subgraph "Output"
        DFT["downmix_frame_t"]
        FQ["frame_queue (Blocking_Queue)"]
    end

    BQ --> BDW
    BDW --> ROT
    ROT --> LPF
    LPF --> SQ
    SQ --> QI
    QI --> RRC
    RRC --> COR
    UWS -.-> COR
    COR --> PHS
    PHS --> DFT
    DFT --> FQ
```
**Sources:** [burst_downmix.c:15-20](), [burst_downmix.h:39-51](), [rotator.h:36-46](), [fir_filter.c:54-57]()

---

## Key Structures and Functions

### downmix_frame_t
This structure represents the output of the downmix pipeline. It contains the refined IQ samples and metadata required for the final demodulation stage.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `uint64_t` | Unique burst identifier |
| `center_frequency` | `double` | Final frequency after coarse and fine CFO correction |
| `direction` | `ir_direction_t` | Detected direction: `DIR_UPLINK` or `DIR_DOWNLINK` |
| `uw_start` | `float` | Sub-sample timing offset for fine synchronization |
| `samples` | `float complex*` | Filtered IQ data starting at the first symbol of the UW |

**Sources:** [burst_downmix.h:39-51]()

### Core Functions

*   **`burst_downmix_create`**: Initializes the context, pre-calculating FIR taps for the RRC and LPF filters, and allocating FFTW plans for CFO and correlation [burst_downmix.c:64]().
*   **`generate_sync_word`**: Constructs the expected complex IQ pattern for Iridium preambles and unique words, applying a Raised Cosine (RC) filter to create a correlation template [burst_downmix.c:140-210]().
*   **`burst_downmix_process`**: The primary entry point for processing a single `burst_data_t`. It orchestrates the filters, FFTs, and rotators [burst_downmix.c:69-70]().
*   **`decimate_gardner`**: (In `qpsk_demod.c`) Uses a PI loop filter and Catmull-Rom cubic interpolation to maintain symbol timing lock [qpsk_demod.c:114-159]().

**Sources:** [burst_downmix.c:140-210](), [qpsk_demod.c:114-159](), [fir_filter.c:72-111]()

---

## Filter Implementation

The system utilizes SIMD-accelerated FIR filters for high-throughput processing. Taps are generated at runtime based on the detected sample rate.

### Filter Generation Logic
```mermaid
graph LR
    subgraph "fir_filter.c"
        LPF["lpf_taps"] -- "Blackman-Harris Windowed Sinc" --> TAPS["float* taps"]
        RRC["rrc_taps"] -- "Root Raised Cosine" --> TAPS
        RC["rc_taps"] -- "Raised Cosine (Sync Templates)" --> TAPS
    end

    subgraph "simd_kernels.h"
        AVX["avx2_fir_ccf"]
        SSE["sse42_fir_ccf"]
        NEON["neon_fir_ccf"]
    end

    TAPS --> AVX
    TAPS --> SSE
    TAPS --> NEON
```
**Sources:** [fir_filter.c:72-182](), [simd_avx2.c:28-55](), [fir_filter.h:41-52]()

### Fine CFO Estimation Logic
The fine CFO estimation uses the "squaring method." By squaring the complex samples ($y = x^2$), the BPSK/QPSK phase transitions are effectively collapsed, creating a strong spectral line at twice the carrier offset.
1.  **Windowing**: Apply Blackman window to the squared samples [burst_downmix.c:86]().
2.  **FFT**: Perform oversampled FFT (default 16x) [burst_downmix.c:57]().
3.  **Peak Search**: Find the maximum magnitude in the spectrum [simd_avx2.c:177-195]().
4.  **Interpolation**: Use quadratic interpolation around the peak bin to achieve sub-bin frequency resolution [burst_downmix.c:6-7]().

**Sources:** [burst_downmix.c:57-87](), [simd_avx2.c:177-195]()

---

# Page: QPSK Demodulation and Frame Output

# QPSK Demodulation and Frame Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burst_detect.h](burst_detect.h)
- [burst_downmix.c](burst_downmix.c)
- [burst_downmix.h](burst_downmix.h)
- [frame_output.c](frame_output.c)
- [frame_output.h](frame_output.h)
- [qpsk_demod.c](qpsk_demod.c)
- [qpsk_demod.h](qpsk_demod.h)

</details>



The QPSK Demodulation and Frame Output stage is the final phase of the digital signal processing (DSP) pipeline. It transforms synchronized, matched-filtered IQ samples into raw bits and formatted data strings. This stage is responsible for phase tracking via a Phase-Locked Loop (PLL), symbol timing refinement using a Gardner detector, and the serialization of frames into formats compatible with the `iridium-toolkit` ecosystem.

## QPSK Demodulation Logic

The demodulator, implemented in `qpsk_demod.c`, processes `downmix_frame_t` structures received from the downmix workers. It performs fine-grained recovery of the symbol stream through several sub-stages.

### Timing and Phase Recovery
1.  **Symbol Decimation**: The input samples (typically at 10 samples per symbol) are decimated to 1 sample per symbol (sps) [qpsk_demod.c:4-6]().
2.  **Gardner Timing Recovery**: If enabled via `--gardner`, the system uses a Gardner Timing Error Detector (TED) with cubic interpolation to adjust the sampling instance [qpsk_demod.c:114-159]().
3.  **First-Order PLL**: A first-order PLL with a default $\alpha$ of 0.2 tracks and corrects residual phase offsets [qpsk_demod.c:174-213](). It uses the nearest QPSK constellation point to generate an error signal [qpsk_demod.c:184-196]().

### Unique Word (UW) Verification and Rescue
The demodulator verifies the frame by checking the Unique Word (UW) against known patterns for Uplink and Downlink [qpsk_demod.c:266-310]().
*   **Hard-Decision Check**: Initially, a Hamming distance check is performed. A frame is accepted if the distance is $\le 2$ [qpsk_demod.c:43]().
*   **Soft-Decision Rescue**: If the hard check fails, a "rescue" mechanism evaluates the soft-decision confidence. It calculates the average distance of symbols from the ideal constellation boundaries; if this exceeds `UW_SOFT_THRESHOLD` (3.0), the frame is preserved despite bit errors in the UW [qpsk_demod.c:44, 313-324]().

### Symbol Mapping
Iridium uses Differential QPSK (DQPSK). The transition between consecutive QPSK symbols is mapped to bits using a transition table [qpsk_demod.c:47, 335-345]().

| Phase Transition | Decoded Symbol | Bits |
| :--- | :--- | :--- |
| 0° | 0 | 00 |
| 90° | 2 | 10 |
| 180° | 3 | 11 |
| 270° | 1 | 01 |

Sources: [qpsk_demod.c:4-47](), [qpsk_demod.h:24-38]()

## Data Structures: Demodulation to Output

The following diagram illustrates the transition from the synchronized samples produced by the downmixer to the bitstream and metadata used by the output stage.

### Demodulation Data Flow
```mermaid
graph TD
    subgraph "qpsk_demod.c"
        A["downmix_frame_t (Input)"] --> B["decimate_gardner()"]
        B --> C["qpsk_pll()"]
        C --> D["verify_uw()"]
        D --> E["dqpsk_map[]"]
        E --> F["demod_frame_t (Output)"]
    end

    subgraph "frame_output.c"
        F --> G["frame_output_print()"]
        G --> H["RAW Serialization"]
        H --> I["ZMQ_PUB / stdout"]
    end
```
Sources: [qpsk_demod.c:42, 114, 174, 266, 335](), [frame_output.c:160, 182]()

## Frame Output and Serialization

The `frame_output.c` module handles the formatting of demodulated data for consumption by downstream tools like `iridium-toolkit` or the internal `ida_decode.c` logic.

### RAW Format (iridium-toolkit)
The primary output is the `RAW` line format. This format is standardized to allow the `iridium-parser.py` tool to process the sniffer's output [frame_output.c:5-8]().

**Format String:**
`RAW: {file_info} {timestamp_ms} {freq_hz} N:{mag}{noise} I:{id} {conf}% {level} {payload_symbols} {bits}`

*   **file_info**: A string identifying the source (e.g., `i-1715000-t1`) [frame_output.c:151-157]().
*   **timestamp_ms**: Relative timestamp from the start of the capture [frame_output.c:171]().
*   **confidence**: A metric (0-100%) based on the phase error and signal quality [qpsk_demod.c:355-364]().
*   **bits**: The serialized bitstream (0s and 1s) [frame_output.c:194-195]().

### Parsed IDA Output
When the sniffer is in parsed mode (`--parsed`), it outputs `IDA` lines which contain higher-level protocol information already extracted from the bitstream [frame_output.c:203-242](). This includes the Logical Channel Word (LCW) and direction (UL/DL) [frame_output.c:230-245]().

### ZeroMQ Publishing
If compiled with `HAVE_ZMQ`, the sniffer can publish frames over a ZMQ PUB socket.
*   **Initialization**: `frame_output_zmq_init(endpoint)` binds the socket [frame_output.c:107-129]().
*   **Transmission**: `buf_flush()` sends the formatted line to all connected subscribers [frame_output.c:80-97]().

## Code Entity Mapping

| System Concept | Code Entity | Description |
| :--- | :--- | :--- |
| **Demodulator Context** | `demod_frame_t` | Structure containing bits, LLRs, and signal metadata [qpsk_demod.h:24-38](). |
| **Timing Recovery** | `decimate_gardner` | Function implementing the Gardner TED loop [qpsk_demod.c:114](). |
| **Phase Recovery** | `qpsk_pll` | First-order PLL implementation [qpsk_demod.c:174](). |
| **Bit Serializer** | `frame_output_print` | Formats `demod_frame_t` into a RAW string [frame_output.c:160](). |
| **Network Output** | `zmq_pub_socket` | The ZMQ socket used for multi-consumer distribution [frame_output.c:74](). |

### Output Serialization Diagram
```mermaid
graph LR
    subgraph "frame_output.c"
        direction LR
        P["frame_output_print()"] --> B["buf_printf()"]
        B --> BF["buf_flush()"]
        BF --> ST["stdout"]
        BF --> ZQ["zmq_send()"]
    end

    subgraph "qpsk_demod.c"
        DM["qpsk_demod()"] --> P
    end
```
Sources: [frame_output.c:53, 80, 160](), [qpsk_demod.c:42]()

## Threading and Performance
The demodulation and output process typically runs within the `output_thread` or the `frame_consumer` context, depending on the configuration. To minimize memory allocation overhead, `qpsk_demod.c` utilizes thread-local reusable buffers (`__thread`) for decimation and PLL processing [qpsk_demod.c:51-56](). These buffers grow on demand but are never shrunk, ensuring high-throughput processing during dense burst periods [qpsk_demod.c:58-75]().

Sources: [qpsk_demod.c:51-75](), [qpsk_demod.h:45]()

---

# Page: Protocol Decoding

# Protocol Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [gsmtap.h](gsmtap.h)
- [ida_decode.c](ida_decode.c)
- [ida_decode.h](ida_decode.h)
- [iridium.h](iridium.h)

</details>



The Protocol Decoding stage transforms raw demodulated bitstreams and Log-Likelihood Ratio (LLR) soft-information into structured protocol frames. This subsystem handles the complexities of the Iridium air interface, including de-interleaving, Forward Error Correction (FEC) via BCH codes, frame classification, and multi-burst message reassembly.

### Decoding Hierarchy

The decoding process is organized into layers, starting from bit-level manipulation and moving toward application-layer message extraction.

```mermaid
graph TD
    subgraph "Demodulation Layer"
        DEMOD["qpsk_demod.c"]
    end

    subgraph "Frame Layer (L1/L2)"
        FD["frame_decode.c"]
        IDA["ida_decode.c"]
        RE["ida_reassemble"]
    end

    subgraph "Application Layer (L3+)"
        SBD["sbd_acars.c"]
        WEB["web_map.c"]
        GS["gsmtap.c"]
    end

    DEMOD -->|demod_frame_t| FD
    DEMOD -->|demod_frame_t| IDA
    FD -->|"ira_data_t / ibc_data_t"| WEB
    IDA -->|ida_burst_t| RE
    RE -->|"reassembled IDA"| GS
    RE -->|"reassembled IDA"| SBD
    SBD -->|"JSON / SBS / ACARS"| WEB
```
Sources: [frame_decode.h:20-56](), [ida_decode.h:21-54](), [qpsk_demod.h:1-30]()

---

### 3.1 Frame Decoder (IRA and IBC)

The `frame_decode.c` module is responsible for parsing Iridium Simplex and Broadcast channels. It identifies **IRA (Iridium Ring Alert)** and **IBC (Iridium Broadcast)** frames.

- **Access Code Verification**: Validates the 24-bit access code following the Unique Word (UW) to distinguish between downlink and uplink [frame_decode.c:51-57]().
- **FEC and De-interleaving**: Implements 2-way and 3-way de-interleaving to recover data blocks [frame_decode.c:157-200](). It uses `BCH(31,21)` with a $t=2$ error correction capability to fix up to 2 bit errors per block [frame_decode.c:36-44]().
- **IRA Parsing**: Extracts satellite ID, beam ID, and geocentric XYZ coordinates (converted to Lat/Lon/Alt). It also parses up to 12 paging TMSIs per frame [frame_decode.h:26-37]().
- **IBC Parsing**: Extracts Iridium system time (LBFC) and beam information used for network synchronization [frame_decode.h:39-46]().

For details, see [Frame Decoder (IRA and IBC)](#3.1).

Sources: [frame_decode.c:1-22](), [frame_decode.h:10-12]()

---

### 3.2 IDA Decoder and Multi-Burst Reassembly

The `ida_decode.c` module handles **IDA (Iridium Data)** frames, which carry the bulk of user and signaling traffic.

- **LCW Extraction**: The Link Control Word (LCW) is extracted via a 46-bit permutation and decoded using three distinct BCH components to determine the frame type (FT) [ida_decode.c:196-230]().
- **Payload Descrambling**: Payloads are organized in 124-bit blocks, de-interleaved, and decoded using `BCH(31,20)` [ida_decode.c:33-37]().
- **Chase Decoding**: To improve sensitivity, a Chase soft-decision decoder uses LLR values from the demodulator to flip the least-reliable bits and retry BCH decoding when standard syndrome checks fail [ida_decode.c:104-176]().
- **Reassembly**: Since Iridium messages can span multiple bursts, the reassembly engine matches frequency, time, and sequence counters (DA_CTR) across a 16-slot buffer to reconstruct complete L3 messages [ida_decode.h:56-72]().
- **GSMTAP Output**: Reassembled IDA frames can be encapsulated in GSMTAP headers and sent to Wireshark for protocol analysis [gsmtap.h:18-26]().

For details, see [IDA Decoder and Multi-Burst Reassembly](#3.2).

Sources: [ida_decode.c:1-24](), [ida_decode.h:1-12]()

---

### 3.3 SBD and ACARS Decoding

The highest layer of the protocol stack is handled by `sbd_acars.c`, which interprets the reassembled IDA payloads.

- **SBD Extraction**: Extracts Short Burst Data (SBD) packets, which often contain tracking information or telemetry.
- **ACARS/ADS-C**: Parses Aircraft Communications Addressing and Reporting System (ACARS) messages. If `libacars-2` is present, it performs deep inspection of ARINC-622, ADS-C, and CPDLC payloads.
- **Position Extraction**: Implements a 4-tier hierarchy for determining aircraft or terminal locations:
    1. Precise ADS-C coordinates.
    2. Textual coordinates within ACARS messages.
    3. Waypoint lookup from flight plans.
    4. Coarse beam-center estimation from the `ira_data_t` or `ibc_data_t`.
- **Output Streams**: Formats data into JSON for the web map, BaseStation SBS for flight trackers, or raw UDP/TCP streams for external aggregators.

For details, see [SBD and ACARS Decoding](#3.3).

Sources: [sbd_acars.c:1-50](), [web_map.h:1-20]()

---

### Code Entity Mapping

The following diagram maps protocol concepts to the specific C structures and functions that implement them.

```mermaid
classDiagram
    class demod_frame_t {
        +float[] llr
        +uint8_t[] bits
        +double frequency
    }

    class frame_decode {
        +frame_decode_init()
        +frame_decode(demod_frame_t, decoded_frame_t)
        +bch_31_21_correct()
    }

    class ida_decode {
        +ida_decode_init()
        +ida_decode(demod_frame_t, ida_burst_t)
        +chase_bch_da()
    }

    class ida_context_t {
        +ida_reassembly_t[] slots
        +ida_reassemble()
    }

    demod_frame_t --> frame_decode : Input
    demod_frame_t --> ida_decode : Input
    ida_decode --> ida_context_t : ida_burst_t
    ida_context_t --> gsmtap_send : "Reassembled Payload"
```
Sources: [frame_decode.h:59-71](), [ida_decode.h:70-93](), [gsmtap.h:32-38]()

---

# Page: Frame Decoder (IRA and IBC)

# Frame Decoder (IRA and IBC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [iridium.h](iridium.h)

</details>



The Frame Decoder stage is responsible for transforming raw demodulated bits into structured protocol frames for Iridium Ring Alert (IRA) and Iridium Broadcast (IBC) messages. It implements the lower-level physical layer requirements of the Iridium air interface, including access code verification, de-interleaving, and forward error correction (FEC) using BCH codes.

## Overview and Data Flow

The decoder processes `demod_frame_t` structures produced by the QPSK demodulator. It first identifies the frame type by inspecting the access code and header, then applies specific de-interleaving and BCH decoding logic to extract the payload fields.

### Frame Processing Pipeline

1.  **Access Code Verification**: Checks for Downlink (DL) or Uplink (UL) access codes [frame_decode.c:51-57]().
2.  **BCH(7,3) Header Check**: For IBC frames, the 7-bit header is checked to confirm the broadcast type [frame_decode.c:37]().
3.  **De-interleaving**: Reverses the symbol-level shuffling. Supports 2-way (IRA) and 3-way (IBC) stride-based de-interleaving [frame_decode.c:157-200]().
4.  **BCH(31,21) FEC**: Corrects up to 2 bit errors per 31-bit block using syndrome lookup tables [frame_decode.c:36, 138-146]().
5.  **Field Extraction**: Parses satellite IDs, beam IDs, geocentric coordinates, and paging TMSIs [frame_decode.h:26-46]().

### Decoder Data Flow
The following diagram illustrates the transformation from raw bits to the `decoded_frame_t` structure.

"Logic Flow: Bits to Decoded Frame"
```mermaid
graph TD
    A["demod_frame_t (Input)"] --> B{"Check Access Code"}
    B -- "access_dl" --> C["IRA/IBC Path"]
    B -- "access_ul" --> D["Uplink Path (Skip)"]
    
    C --> E{"Check BCH(7,3)"}
    E -- "Valid IBC Hdr" --> F["IBC Processing"]
    E -- "Invalid" --> G["IRA Processing"]
    
    F --> H["de_interleave3"]
    G --> I["de_interleave"]
    
    H --> J["BCH(31,21) Decode"]
    I --> J
    
    J --> K["Parse Fields"]
    K --> L["decoded_frame_t (Output)"]
```
Sources: [frame_decode.c:236-242](), [frame_decode.c:316-335](), [frame_decode.h:48-56]()

---

## Error Correction and De-interleaving

Iridium utilizes BCH codes for error detection and correction. The `iridium-sniffer` implementation uses pre-computed syndrome lookup tables to maximize performance.

### BCH Code Implementation
The decoder supports two primary BCH polynomials:
*   **BCH(7,3)**: Used for the IBC header (`BCH_POLY_HDR = 29`). It provides 3 data bits and 4 parity bits, correcting 1 error [frame_decode.c:37, 45]().
*   **BCH(31,21)**: Used for the main data blocks in both IRA and IBC frames (`BCH_POLY_RA = 1207`). It provides 21 data bits and 10 parity bits, correcting up to 2 errors [frame_decode.c:36, 44]().

Syndrome tables are initialized via `frame_decode_init()` [frame_decode.c:132-136](), which calls `build_syndrome_table()` to map syndromes to error locator masks [frame_decode.c:96-130]().

### De-interleaving Schemes
Interleaving is used to spread burst errors across multiple BCH blocks. The decoder reverses this by mapping input bits to output streams using specific strides and reverse order.

| Scheme | Input Bits | Output Streams | Stride | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `de_interleave` | 64 | 2 x 32 bits | 2 | IRA Frames [frame_decode.c:157-177]() |
| `de_interleave3` | 96 | 3 x 32 bits | 3 | IBC Frames [frame_decode.c:179-200]() |

Sources: [frame_decode.c:35-46](), [frame_decode.c:132-136](), [frame_decode.c:157-200]()

---

## IRA Frame Parsing

IRA (Iridium Ring Alert) frames are used for paging and broadcasting satellite ephemeris data.

### Coordinate Conversion
IRA frames contain a 36-bit geocentric position (12 bits each for X, Y, Z). These are converted to Latitude, Longitude, and Altitude using the `mtpos_xyz_to_lla` logic (often shared with the web map subsystem). The raw values are stored in `ira_data_t.pos_xyz` [frame_decode.h:31]().

### Paging Blocks
A single IRA frame can contain up to 12 paging blocks. Each block typically contains a Temporary Mobile Subscriber Identity (TMSI) and an MSC ID [frame_decode.h:33-37]().

"IRA Parsing Entities"
```mermaid
classDiagram
    class ira_data_t {
        +int sat_id
        +int beam_id
        +double lat
        +double lon
        +int alt
        +int pos_xyz[3]
        +int n_pages
        +pages[12]
    }
    class pages {
        +uint32_t tmsi
        +int msc_id
    }
    ira_data_t *-- pages
```
Sources: [frame_decode.h:26-37](), [frame_decode.c:316-360]()

---

## IBC Frame Parsing

IBC (Iridium Broadcast) frames provide system information, including the current Iridium time and frequency access parameters.

### Key Fields
*   **Satellite/Beam ID**: Identifies the transmitting source [frame_decode.h:40-41]().
*   **Iridium Time**: Extracted from the L-Band Frame Count (LBFC) field when the `bc_type` is 1 [frame_decode.h:45]().
*   **SV Blocking**: Indicates satellite visibility or handover status [frame_decode.h:43]().

### Logic Summary
The function `frame_decode` identifies an IBC frame if the BCH(7,3) check on the first 7 bits of the payload (after the access code) succeeds [frame_decode.c:244-249](). It then applies `de_interleave3` and decodes three BCH(31,21) blocks to populate the `ibc_data_t` structure [frame_decode.c:251-270]().

Sources: [frame_decode.h:39-46](), [frame_decode.c:244-270]()

---

## Key Functions and Structures

### Primary Data Structures
*   **`decoded_frame_t`**: A union-based structure containing either `ira_data_t` or `ibc_data_t`, along with common metadata like `timestamp` and `frequency` [frame_decode.h:48-56]().
*   **`syn_ra` / `syn_hdr`**: Static lookup tables for BCH syndromes [frame_decode.c:61-63]().

### Core Functions
*   **`frame_decode_init()`**: Initializes the syndrome tables for FEC [frame_decode.c:132-136]().
*   **`frame_decode()`**: The main entry point. It takes a `demod_frame_t` and attempts to populate a `decoded_frame_t`. Returns `1` on success, `0` if the frame is not IRA/IBC [frame_decode.c:223-225]().
*   **`gf2_remainder()`**: Performs GF(2) polynomial division to calculate syndromes [frame_decode.c:83-92]().
*   **`bch_31_21_correct()`**: Performs the actual bit correction using the pre-computed `syn_ra` table [frame_decode.c:138-146]().

Sources: [frame_decode.c:61-63](), [frame_decode.c:83-92](), [frame_decode.c:132-146](), [frame_decode.h:48-62]()

---

# Page: IDA Decoder and Multi-Burst Reassembly

# IDA Decoder and Multi-Burst Reassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [gsmtap.c](gsmtap.c)
- [gsmtap.h](gsmtap.h)
- [ida_decode.c](ida_decode.c)
- [ida_decode.h](ida_decode.h)
- [net_util.h](net_util.h)

</details>



The IDA (Iridium Data) decoder is responsible for processing complex, multi-layered data frames used in the Iridium system for messaging and signaling. Unlike the simpler IRA/IBC frames, IDA frames utilize sophisticated forward error correction (FEC), scrambling, and multi-burst fragmentation. This stage transforms raw demodulated bits into reassembled application-layer messages, such as SBD (Short Burst Data) or ACARS.

## Overview of IDA Decoding Pipeline

The IDA decoding process in `ida_decode.c` involves three primary layers: Link Control Word (LCW) extraction, payload descrambling/BCH decoding, and multi-slot reassembly.

### IDA Decoding Data Flow
Title: IDA Decoding and Reassembly Pipeline
```mermaid
graph TD
    A["demod_frame_t (qpsk_demod.c)"] --> B["ida_decode()"]
    subgraph "ida_decode.c"
        B --> C["decode_lcw()"]
        C --> D{"LCW OK?"}
        D -- "Yes" --> E["Descramble & De-interleave"]
        E --> F["Chase BCH(31,20) Decoder"]
        F --> G["CRC-CCITT Check"]
    end
    G -- "CRC OK" --> H["ida_reassemble()"]
    subgraph "Reassembly Engine"
        H --> I["Match Frequency/Time/Direction"]
        I --> J["Store in ida_reassembly_t slot"]
        J --> K{"Message Complete?"}
    end
    K -- "Yes" --> L["ida_message_cb"]
    L --> M["gsmtap_send() (gsmtap.c)"]
    L --> N["SBD/ACARS Processing"]
```
Sources: [ida_decode.c:84-93](), [ida_decode.h:84-90]()

## Link Control Word (LCW) Extraction

The LCW is a 46-bit header within the IDA frame that contains critical metadata, including the Frame Type (`ft`). The extraction process involves a specific bit permutation and three independent BCH components.

1.  **Bit Permutation**: The 46 bits are first pair-swapped (symbol reversed) and then reordered according to the `lcw_perm` table [ida_decode.c:54-60]().
2.  **Component Decoding**:
    *   **LCW1**: Bits 0-6. Uses `BCH_POLY_LCW1` (29). Contains the 2-bit `lcw_ft` [ida_decode.c:40, 216-225]().
    *   **LCW2**: Bits 7-20. Uses `BCH_POLY_LCW2` (465). Contains the 4-bit `lcw_code` [ida_decode.c:41, 227-236]().
    *   **LCW3**: Bits 21-45. Uses `BCH_POLY_LCW3` (41). Contains 21 data bits [ida_decode.c:42, 238-248]().

The `ft` field classifies the burst direction:
*   **Downlink**: `ft == 2` [ida_decode.c:266]().
*   **Uplink**: `ft == 6` or `ft == 7` [ida_decode.c:269]().

Sources: [ida_decode.c:54-60](), [ida_decode.c:196-260]()

## Payload Descrambling and BCH Decoding

Once identified as an IDA frame, the payload (typically 124-bit blocks) is processed to recover the original data.

### Chase Soft-Decision Decoding
If standard BCH decoding fails, the decoder employs a **Chase algorithm** [ida_decode.c:108-176](). It uses Log-Likelihood Ratio (LLR) values from the demodulator to identify the least-reliable bits.
1.  The decoder sorts bits by LLR magnitude [ida_decode.c:135-147]().
2.  It generates bit-flip masks for the $N$ least-reliable positions (where $N$ is set by `--chase`) [ida_decode.c:149-152]().
3.  It exhaustively retries BCH decoding with these masks until a valid syndrome is found or all combinations are exhausted [ida_decode.c:154-173]().

### Payload Structure
| Feature | Implementation |
| :--- | :--- |
| **BCH Polynomial** | `BCH_POLY_DA` (3545) for BCH(31,20) [ida_decode.c:34]() |
| **De-interleaving** | `de_interleave_llr_n` (stride-based reverse distribution) [ida_decode.c:179-192]() |
| **Integrity** | CRC-CCITT verification of the reassembled payload [ida_decode.h:45-47]() |

Sources: [ida_decode.c:34-48](), [ida_decode.c:108-176](), [frame_decode.c:157-200]()

## Multi-Burst Reassembly

Iridium IDA messages often span multiple bursts. The `ida_context_t` manages up to 16 concurrent reassembly slots [ida_decode.h:67-72]().

### Reassembly Logic (`ida_reassemble`)
The reassembly engine matches incoming `ida_burst_t` objects to existing `ida_reassembly_t` slots based on:
1.  **Direction**: Uplink and downlink are tracked separately [ida_decode.h:59]().
2.  **Frequency**: Bursts must occur on the same L-band channel [ida_decode.h:60]().
3.  **Timing**: Slots expire if no subsequent burst arrives within a timeout window [ida_decode.h:93]().
4.  **Sequence**: The `da_ctr` (0-7) must follow the expected progression [ida_decode.h:41, 62]().

When the `cont` (continuation) bit is zero, the message is considered complete and passed to the `ida_message_cb` [ida_decode.h:42, 75-78]().

Sources: [ida_decode.h:56-72](), [ida_decode.h:89-93]()

## GSMTAP Output

Reassembled IDA messages can be encapsulated in **GSMTAP** (GSM Test Access Port) headers for analysis in Wireshark. This is handled by `gsmtap.c`.

### GSMTAP Encapsulation
The `gsmtap_send` function wraps the LAPDm-like Iridium payload in a 16-byte `gsmtap_hdr_t` [gsmtap.c:23-36, 59]().
*   **Channel Mapping**: The Iridium frequency is mapped to a pseudo-ARFCN [gsmtap.c:66-67]().
*   **Uplink Flag**: The `GSMTAP_ARFCN_F_UPLINK` bit is set if the direction is `DIR_UPLINK` [gsmtap.c:68-69]().
*   **Transport**: Packets are sent via UDP to the default port 4729 [gsmtap.h:26, gsmtap.c:90-94]().

Title: GSMTAP Header and Data Mapping
```mermaid
classDiagram
    class gsmtap_hdr_t {
        +uint8_t version (2)
        +uint8_t type (GSMTAP_TYPE_ABIS)
        +uint16_t arfcn (mapped from frequency)
        +int8_t signal_dbm
        +uint32_t frame_number
    }
    class ida_reassembly_t {
        +uint8_t data[256]
        +double frequency
        +ir_direction_t direction
    }
    gsmtap_hdr_t <.. gsmtap_send : "constructs"
    ida_reassembly_t <.. gsmtap_send : "source data"
```
Sources: [gsmtap.c:23-36](), [gsmtap.c:59-95](), [gsmtap.h:18-31]()

---

# Page: SBD and ACARS Decoding

# SBD and ACARS Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aircraft_db.c](aircraft_db.c)
- [aircraft_db.h](aircraft_db.h)
- [basestation.c](basestation.c)
- [basestation.h](basestation.h)
- [data/waypoints.csv](data/waypoints.csv)
- [sbd_acars.c](sbd_acars.c)
- [sbd_acars.h](sbd_acars.h)
- [waypoint_db.c](waypoint_db.c)
- [waypoint_db.h](waypoint_db.h)

</details>



The SBD and ACARS decoding subsystem is responsible for transforming reassembled IDA (Iridium Data) payloads into structured application-layer messages. It handles the extraction of Short Burst Data (SBD) packets, multi-packet reassembly, and the parsing of ACARS (Aircraft Communications Addressing and Reporting System) messages. This layer bridges the gap between raw satellite data bursts and actionable aviation data, including ADS-C position reports and CPDLC messages.

## Overview and Data Flow

Data enters this subsystem via the `acars_ida_cb` callback [sbd_acars.c:29-32](), which is invoked by the IDA reassembler after a complete IDA frame has been verified. The subsystem performs multi-tier processing to extract positions and message content, eventually dispatching the results to JSON streams, TCP/UDP feeds, or the BaseStation SBS interface.

### SBD and ACARS Processing Pipeline

The following diagram illustrates the flow from an IDA payload to various output formats.

**IDA to Application Message Flow**
```mermaid
graph TD
    subgraph "Input Space"
        IDA["ida_reassemble() Payload"]
    end

    subgraph "Code Entity Space (sbd_acars.c)"
        CB["acars_ida_cb()"]
        SBD_RE["SBD Reassembly Logic"]
        ACARS_P["ACARS Parser"]
        POS_EXT["Position Extraction Tier"]
    end

    subgraph "External Libraries"
        LIBACARS["libacars-2"]
    end

    subgraph "Output Sinks"
        JSON["JSON UDP/Stdout"]
        FEED["Aggregator Feed (TCP/UDP)"]
        SBS["BaseStation SBS (MSG,3)"]
    end

    IDA --> CB
    CB --> SBD_RE
    SBD_RE --> ACARS_P
    ACARS_P --> LIBACARS
    LIBACARS --> POS_EXT
    POS_EXT --> JSON
    POS_EXT --> FEED
    POS_EXT --> SBS
```
Sources: [sbd_acars.c:29-124](), [sbd_acars.h:22-32]()

## SBD Extraction and Reassembly

Short Burst Data (SBD) packets are extracted from IDA payloads. Because SBD messages can span multiple Iridium bursts, the system implements a reassembly mechanism based on sequence numbers and session identifiers [sbd_acars.c:1-14]().

- **Protocol Derivation**: The implementation is derived from the `iridium-toolkit` reassembler logic [sbd_acars.c:10]().
- **Handover Handling**: The system tracks sessions across different satellite beams to ensure message integrity during handovers.

Sources: [sbd_acars.c:1-14](), [sbd_acars.h:1-9]()

## ACARS and ARINC-622 Decoding

When compiled with `HAVE_LIBACARS`, the system utilizes `libacars-2` to decode complex ARINC-622 application payloads [sbd_acars.c:7-9]().

### Supported Message Types
1. **ADS-C (Automatic Dependent Surveillance-Contract)**: Direct extraction of aircraft coordinates, altitude, and intent.
2. **CPDLC (Controller-Pilot Data Link Communications)**: Decoding of air traffic control instructions and pilot responses.
3. **Media Reports**: System status and engine health data.

Sources: [sbd_acars.c:38-44](), [sbd_acars.h:34-35]()

## 4-Tier Position Extraction

A primary goal of the ACARS subsystem is to identify aircraft locations. Since not all messages contain explicit GPS coordinates, the system employs a 4-tier fallback strategy:

| Tier | Source | Logic |
|:---|:---|:---|
| 1 | **ADS-C** | Direct decoding of binary position reports via `libacars`. |
| 2 | **Text Coordinates** | Regex-based extraction of LAT/LON from human-readable ACARS text. |
| 3 | **Waypoint Lookup** | Cross-referencing 5-letter ICAO identifiers against a binary-searched CSV database. |
| 4 | **Beam Estimate** | Correlating the message timestamp with the most recent IRA ground beam position. |

### Waypoint Database
The `waypoint_db.c` module loads a CSV (format: `IDENT,LAT,LON`) into memory and performs a `bsearch` for fast identification [waypoint_db.c:22-35](). This allows messages like "POS RPT TO GOMER" to be mapped to a coordinate [waypoint_db.c:98-114]().

Sources: [waypoint_db.c:37-96](), [waypoint_db.h:11-28](), [sbd_acars.c:55-59]()

## Output Interfaces

The subsystem supports multiple concurrent output methods for integration with external tools.

### JSON Streaming
- **Stdout**: Enabled via `--acars-json` [sbd_acars.c:107-111]().
- **UDP Dispatch**: Streams JSON (dumpvdl2 compatible format) to up to 4 endpoints [sbd_acars.c:63-67]().

### Aggregator Feeds
Supports the `iridium-toolkit` format over both UDP and TCP. The TCP implementation includes automatic reconnection logic and Nagle-algorithm disabling (`TCP_NODELAY`) for low latency [sbd_acars.c:179-182]().

### BaseStation (SBS) Output
The `basestation.c` module provides a TCP server (default port 30003) or client that emits `MSG,3` lines [basestation.c:4-10]().

- **ICAO Hex Lookup**: Since ACARS often uses registrations (e.g., `N712TW`), the system uses `aircraft_db.c` to perform a binary search on a normalized `tar1090-db` dataset to find the corresponding 24-bit ICAO hex address [aircraft_db.c:4-9](), [aircraft_db.c:130-146]().
- **Speed/Heading Derivation**: If multiple positions are received for the same hex, the system calculates ground speed and heading [basestation.c:37-45]().

**Position Dispatch Logic**
```mermaid
graph LR
    subgraph "Position Sources"
        ADSC["ADS-C Decode"]
        WPT["Waypoint DB"]
        BEAM["Beam Cache"]
    end

    subgraph "Processing (basestation.c)"
        REG["Registration"]
        DB["aircraft_db_lookup()"]
        SBS_GEN["basestation_send_position()"]
    end

    subgraph "Clients"
        VRS["Virtual Radar Server"]
        TAR["tar1090"]
    end

    ADSC --> REG
    WPT --> REG
    BEAM --> REG
    REG --> DB
    DB --> SBS_GEN
    SBS_GEN --> VRS
    SBS_GEN --> TAR
```
Sources: [basestation.c:187-214](), [aircraft_db.c:130-146](), [sbd_acars.c:185-222]()

## Key Functions

| Function | File | Description |
|:---|:---|:---|
| `acars_init` | [sbd_acars.h:22-25]() | Initializes sockets, feed endpoints, and libacars state. |
| `acars_ida_cb` | [sbd_acars.c:29-32]() | Main entry point for IDA payloads; triggers reassembly. |
| `waypoint_db_load` | [waypoint_db.c:37-38]() | Parses `waypoints.csv` and sorts for binary search. |
| `basestation_init` | [basestation.c:187]() | Starts the SBS server thread or connects to a remote sink. |
| `aircraft_db_update` | [aircraft_db.c:166]() | Downloads the latest `aircraft.csv` from GitHub via `curl`. |

Sources: [sbd_acars.c:29-32](), [waypoint_db.c:37-38](), [basestation.c:187](), [aircraft_db.c:166]()

---

# Page: SDR Backends and Input Sources

# SDR Backends and Input Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bladerf.c](bladerf.c)
- [cmake/Modules/FindSDRplay.cmake](cmake/Modules/FindSDRplay.cmake)
- [cmake/Modules/FindSidekiq.cmake](cmake/Modules/FindSidekiq.cmake)
- [hackrf.c](hackrf.c)
- [sdr.h](sdr.h)
- [sdrplay.c](sdrplay.c)
- [sdrplay.h](sdrplay.h)
- [sidekiq.c](sidekiq.c)
- [sidekiq.h](sidekiq.h)
- [soapysdr.c](soapysdr.c)
- [soapysdr.h](soapysdr.h)
- [usrp.c](usrp.c)

</details>



The `iridium-sniffer` architecture employs a unified abstraction layer for sample ingestion, allowing it to process data from hardware SDRs, network streams, and local files. This abstraction is centered around the `sample_buf_t` structure and the `push_samples` entry point, which decouples the high-speed DSP pipeline from the specificities of various input backends.

### SDR Abstraction Layer

The abstraction layer defines a common format for IQ data regardless of the source's native bit depth or sample format. Backends are responsible for normalizing samples into one of two supported formats: 8-bit signed integers (`SAMPLE_FMT_INT8`) or 32-bit floating point (`SAMPLE_FMT_FLOAT`) [sdr.h:10-11]().

#### Core Data Structures
The primary vehicle for data transfer is the `sample_buf_t` structure [sdr.h:18-23]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `num` | `unsigned` | Number of IQ samples in the buffer. |
| `format` | `int` | `SAMPLE_FMT_INT8` (0) or `SAMPLE_FMT_FLOAT` (1). |
| `hw_timestamp_ns` | `uint64_t` | Hardware-provided timestamp in nanoseconds (0 if unavailable). |
| `samples[]` | `int8_t` | Flexible array containing interleaved I/Q data. |

#### Sample Ingestion Flow
Backends typically run in a dedicated thread (e.g., `bladerf_stream_thread`, `soapy_stream_thread`) or use asynchronous callbacks (e.g., `hackrf_rx_cb`). Once a block of samples is received and normalized, it is passed to the pipeline via `push_samples(sample_buf_t *buf)` [sdr.h:25]().

### Hardware SDR Backends

Hardware backends provide native support for various SDR platforms, often bypassing generic wrappers like SoapySDR to access device-specific features such as Bias-T control, internal clock taming, and low-latency streaming.

#### Supported Hardware
*   **HackRF**: Uses `libhackrf` for 8-bit ingestion. Supports LNA/VGA gain and Bias-T [hackrf.c:42-73]().
*   **BladeRF**: Uses `libbladeRF` with support for VCTCXO tamer modes (10 MHz / 1 PPS) and Bias-T [bladerf.c:88-105]().
*   **USRP/UHD**: Supports external and GPSDO clock/time sources via the UHD C API [usrp.c:151-174]().
*   **SDRplay**: Native API v3 implementation providing granular control over RSP-series gain tables and power overload handling [sdrplay.c:98-122]().
*   **Sidekiq**: Native `libsidekiq` backend for AD9361-based cards (m.2, Z2, etc.), featuring RF timestamp gap detection [sidekiq.c:7-11]().
*   **SoapySDR**: A generic wrapper for devices like RTL-SDR and Airspy, supporting automated format selection (CS8, CF32, or CS16) [soapysdr.c:115-126]().

For implementation details on device initialization and gain control, see **[Hardware SDR Backends](#4.1)**.

### Network and File Input Sources

Beyond physical hardware, `iridium-sniffer` supports high-performance network ingestion and offline analysis.

*   **VITA 49 (VRT)**: Ingests UDP streams containing VITA 49.0 Radio Transport packets. It handles VRL stripping and uses context packets to auto-configure the receiver's sample rate and frequency.
*   **ZMQ SUB**: Subscribes to ZeroMQ PUB streams, allowing for distributed architectures where a frontend ingestor is separated from the DSP pipeline.
*   **File Playback**: Supports various IQ formats including `.cf32`, `.ci16`, `.ci8`, and `.sigmf-data`. SigMF metadata parsing is supported via `cJSON` to automatically extract sample rates and timestamps.

For details on protocol stripping and file format normalization, see **[Network and File Input Sources](#4.2)**.

### Ingestion Architecture

The following diagram illustrates how disparate input sources are normalized into the `sample_buf_t` format before being pushed into the `samples_queue`.

**Input Normalization and Dispatch**
```mermaid
graph TD
    subgraph "Hardware_Space"
        HACKRF["hackrf.c: hackrf_rx_cb"]
        BLADERF["bladerf.c: bladerf_rx_cb"]
        USRP["usrp.c: usrp_stream_thread"]
        SIDEKIQ["sidekiq.c: sidekiq_stream_thread"]
    end

    subgraph "Network_File_Space"
        VITA49["vita49.c: vita49_thread"]
        ZMQ["zmq_sub_thread"]
        FILE["spewer_thread"]
    end

    subgraph "Normalization_Layer"
        NORM["push_samples()"]
        SBUF["sample_buf_t"]
    end

    HACKRF -->|INT8| NORM
    BLADERF -->|FLOAT| NORM
    USRP -->|INT8| NORM
    SIDEKIQ -->|INT16 -> FLOAT| NORM
    VITA49 -->|Normalize| NORM
    ZMQ -->|Normalize| NORM
    FILE -->|Normalize| NORM

    NORM --> SBUF
    SBUF --> Q["samples_queue"]
```
**Sources:** [sdr.h:10-25](), [hackrf.c:75-88](), [bladerf.c:110-132](), [usrp.c:221-228](), [sidekiq.c:223-235]().

### Component Association

This table maps the conceptual input methods to their respective code entities and configuration constants.

| Input Source | Code Entity | Relevant Header | Config Constant |
| :--- | :--- | :--- | :--- |
| **HackRF** | `hackrf_setup` | `hackrf.h` | `HACKRF_SUCCESS` |
| **BladeRF** | `bladerf_setup` | `libbladeRF.h` | `BLADERF_FORMAT_SC16_Q11` |
| **USRP** | `usrp_setup` | `uhd.h` | `UHD_STREAM_MODE_START_CONTINUOUS` |
| **SDRplay** | `sdrplay_setup` | `sdrplay.h` | `sdrplay_api_Success` |
| **Sidekiq** | `sidekiq_setup` | `sidekiq.h` | `skiq_xport_init_level_full` |
| **SoapySDR** | `soapy_setup` | `soapysdr.h` | `SOAPY_SDR_CF32` |

**Sources:** [hackrf.c:42](), [bladerf.c:56](), [usrp.c:133](), [sdrplay.c:206](), [sidekiq.c:153](), [soapysdr.c:85]().

---

# Page: Hardware SDR Backends

# Hardware SDR Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bladerf.c](bladerf.c)
- [cmake/Modules/FindSDRplay.cmake](cmake/Modules/FindSDRplay.cmake)
- [cmake/Modules/FindSidekiq.cmake](cmake/Modules/FindSidekiq.cmake)
- [hackrf.c](hackrf.c)
- [hackrf.h](hackrf.h)
- [sdr.h](sdr.h)
- [sdrplay.c](sdrplay.c)
- [sdrplay.h](sdrplay.h)
- [sidekiq.c](sidekiq.c)
- [sidekiq.h](sidekiq.h)
- [soapysdr.c](soapysdr.c)
- [soapysdr.h](soapysdr.h)
- [usrp.c](usrp.c)
- [usrp.h](usrp.h)

</details>



`iridium-sniffer` provides a unified interface for multiple Software Defined Radio (SDR) hardware platforms. The architecture utilizes a common `sample_buf_t` structure [sdr.h:18-23]() to pass IQ data from hardware-specific ingest threads to the core DSP pipeline via `push_samples()` [sdr.h:25-25]().

## SDR Backend Overview

The system abstracts hardware differences such as sample formats (int8, int16, float32), gain stages, and clocking configurations. Each backend is conditionally compiled based on the presence of its respective SDK during the CMake build process.

### Common Data Contract
All backends must populate the `sample_buf_t` structure:
*   `num`: Number of complex samples in the buffer [sdr.h:19-19]().
*   `format`: Either `SAMPLE_FMT_INT8` (0) or `SAMPLE_FMT_FLOAT` (1) [sdr.h:10-11]().
*   `hw_timestamp_ns`: Hardware-sourced nanosecond timestamp, if supported [sdr.h:21-21]().

### Hardware to Code Entity Mapping
The following diagram maps physical hardware types to their corresponding implementation files and primary entry points.

"Hardware Backend Entity Map"
```mermaid
graph TD
    subgraph "Hardware Devices"
        H1["HackRF One"]
        H2["BladeRF x40/x115/Micro"]
        H3["USRP (B2x0/N2x0)"]
        H4["SDRplay (RSP1A/dx/duo)"]
        H5["Epiq Sidekiq (Stretch/Z2)"]
        H6["Generic (RTL-SDR/Airspy)"]
    end

    subgraph "Source Implementation"
        S1["hackrf.c"]
        S2["bladerf.c"]
        S3["usrp.c"]
        S4["sdrplay.c"]
        S5["sidekiq.c"]
        S6["soapysdr.c"]
    end

    subgraph "Initialization Logic"
        I1["hackrf_setup()"]
        I2["bladerf_setup()"]
        I3["usrp_setup()"]
        I4["sdrplay_setup()"]
        I5["sidekiq_setup()"]
        I6["soapy_setup()"]
    end

    H1 --> S1 --> I1
    H2 --> S2 --> I2
    H3 --> S3 --> I3
    H4 --> S4 --> I4
    H5 --> S5 --> I5
    H6 --> S6 --> I6
```
**Sources:** [hackrf.c:42-42](), [bladerf.c:56-56](), [usrp.c:133-133](), [sdrplay.c:206-206](), [sidekiq.c:153-153](), [soapysdr.c:85-85]()

---

## Supported Backends

### 1. HackRF (`hackrf.c`)
Uses `libhackrf` to interface with HackRF One hardware.
*   **Sample Format**: `SAMPLE_FMT_INT8` [hackrf.c:78-78]().
*   **Gain Control**: Supports three stages: LNA, VGA, and a 14dB Amp [hackrf.c:59-66]().
*   **Bias Tee**: Controlled via `hackrf_set_antenna_enable()` [hackrf.c:68-69]().
*   **Implementation**: Uses an asynchronous callback `hackrf_rx_cb` to receive transfers and push them to the queue [hackrf.c:75-88]().

**Sources:** [hackrf.c:1-89]()

### 2. BladeRF (`bladerf.c`)
Interfaces via `libbladeRF`.
*   **Sample Format**: Converts `SC16_Q11` (int16) to `SAMPLE_FMT_FLOAT` normalized by `1.0/2048.0f` [bladerf.c:123-124]().
*   **Clocking**: Supports `CLOCK_SRC_EXTERNAL` (10 MHz) and `CLOCK_SRC_GPSDO` (1 PPS) via the VCTCXO tamer [bladerf.c:88-105]().
*   **Threading**: Implements a dedicated `bladerf_stream_thread` using the synchronous `bladerf_stream` API with a timeout mechanism [bladerf.c:134-174]().

**Sources:** [bladerf.c:1-175]()

### 3. USRP / UHD (`usrp.c`)
Uses the Ettus Research UHD (USRP Hardware Driver) C API.
*   **Sample Format**: `SAMPLE_FMT_INT8` (mapped to UHD `sc8`) [usrp.c:195-222]().
*   **Clock/Time Source**: Explicitly handles both `set_clock_source` and `set_time_source` for External or GPSDO references [usrp.c:151-174]().
*   **Streaming**: Configures `num_recv_frames=1024` for high-throughput stability [usrp.c:144-144]().

**Sources:** [usrp.c:1-230]()

### 4. SDRplay (`sdrplay.c`)
A native implementation using SDRplay API v3, bypassing SoapySDR to avoid RSP1A bias tee issues.
*   **Bandwidth Selection**: Automatically picks the best hardware filter bandwidth based on the requested sample rate (e.g., 0.3MHz to 8.0MHz) [sdrplay.c:44-53]().
*   **Overload Handling**: The `event_callback` acknowledges `PowerOverloadChange` to allow the API to adjust gains [sdrplay.c:108-122]().
*   **Sample Normalization**: Interleaves separate I/Q `int16` arrays and normalizes to float [sdrplay.c:81-84]().

**Sources:** [sdrplay.c:1-232]()

### 5. Epiq Sidekiq (`sidekiq.c`)
Native backend for AD9361-based Epiq Solutions cards (Stretch, Z2, etc.).
*   **Card Management**: Handles process-wide SDK initialization via `skiq_init_without_cards()` [sidekiq.c:47-55]().
*   **Sample Rate Negotiation**: Reads back actual hardware rate and warns if it drifts more than 0.1% from requested `samp_rate`, which could degrade burst timing [sidekiq.c:194-207]().
*   **Data Flow**: Extracts 12-bit samples from `skiq_rx_block_t` and pushes them as floats [sidekiq.c:71-75]().

**Sources:** [sidekiq.c:1-210](), [sidekiq.h:1-20]()

### 6. SoapySDR (`soapysdr.c`)
A generic wrapper for any device supported by the SoapySDR ecosystem (RTL-SDR, Airspy, LimeSDR).
*   **Format Negotiation**: Attempts to use `CS8`, falling back to `CF32` or `CS16` based on device capabilities [soapysdr.c:115-126]().
*   **Manual Gain**: Disables AGC by default to ensure manual gain settings are applied [soapysdr.c:159-163]().
*   **Gain Elements**: Supports setting individual gain stages (e.g., `LNA`, `MIX`, `VGA`) via the `--soapy-gain` CLI parameters [soapysdr.c:165-176]().

**Sources:** [soapysdr.c:1-193]()

---

## Implementation Details

### Data Flow Diagram
The following diagram illustrates how samples flow from the hardware SDKs into the `iridium-sniffer` queue system.

"SDR Sample Ingestion Flow"
```mermaid
sequenceDiagram
    participant HW as Hardware (SDR)
    participant SDK as Vendor SDK (libusb/UHD/etc)
    participant BE as Backend (e.g., usrp.c)
    participant Q as samples_queue

    HW->>SDK: Raw Analog Signal
    SDK->>BE: Raw IQ Buffers (int8/int16)
    Note over BE: Format Conversion<br/>(Normalize to float or keep int8)
    BE->>BE: malloc(sample_buf_t)
    BE->>Q: push_samples(sample_buf_t)
    Note over Q: Consumer: burst_detector_thread
```
**Sources:** [sdr.h:25-25](), [hackrf.c:86-86](), [bladerf.c:127-127](), [sdrplay.c:86-86]()

### Clock and Time Source Configuration
Backends that support external synchronization (USRP, BladeRF, SoapySDR) utilize a standard set of source definitions:

| Source Type | Value | Description |
| :--- | :--- | :--- |
| `CLOCK_SRC_INTERNAL` | 0 | Use the onboard TCXO/Oscillator |
| `CLOCK_SRC_EXTERNAL` | 1 | Use 10 MHz Ref In / External Clock |
| `CLOCK_SRC_GPSDO` | 2 | Use internal GPSDO for clock and 1 PPS |

**Sources:** [sdr.h:14-16](), [usrp.c:151-174](), [bladerf.c:88-105]()

---

## Build System Integration

The backends are included via CMake `Find` modules that locate the required headers and libraries.

*   **FindSidekiq.cmake**: Searches for arch-specific static archives (e.g., `libsidekiq__x86_64.gcc.a`) and links required dependencies like `libusb-1.0` and `librt` [cmake/Modules/FindSidekiq.cmake:26-54]().
*   **FindSDRplay.cmake**: Locates `sdrplay_api.h` and `libsdrplay_api.so` [cmake/Modules/FindSDRplay.cmake:10-30]().

**Sources:** [cmake/Modules/FindSidekiq.cmake:1-67](), [cmake/Modules/FindSDRplay.cmake:1-59]()

---

# Page: Network and File Input Sources

# Network and File Input Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cJSON.c](cJSON.c)
- [cJSON.h](cJSON.h)
- [main.c](main.c)
- [sigmf.c](sigmf.c)
- [sigmf.h](sigmf.h)
- [vita49.c](vita49.c)
- [vita49.h](vita49.h)

</details>



The `iridium-sniffer` pipeline supports diverse input methods ranging from live network streams to historical IQ file playback. Ingestion is handled by the `spewer_thread` for files and dedicated network threads for ZMQ and VITA 49 sources. These inputs normalize various sample formats into a consistent internal representation for the burst detection engine.

### Data Flow Overview

The following diagram illustrates how raw data from network and file sources enters the `samples_queue`.

**Input Ingestion to Pipeline Entry**
```mermaid
graph TD
    subgraph "Input Sources"
        File[".cf32 / .ci16 / .ci8 / .sigmf-data"]
        ZMQ["ZMQ SUB Socket"]
        VITA49["VITA 49 UDP Stream"]
    end

    subgraph "Ingest Logic"
        ST["spewer_thread (main.c)"]
        ZT["zmq_sub_thread (main.c)"]
        VT["vita49_thread (vita49.c)"]
    end

    subgraph "Normalization"
        S_PARSE["sigmf_read_meta (sigmf.c)"]
        V_PARSE["vrt_handle_context (vita49.c)"]
        SIMD["simd_convert_i8_cf (simd_kernels.h)"]
    end

    File --> ST
    File -.-> S_PARSE
    ZMQ --> ZT
    VITA49 --> VT
    VT --> V_PARSE
    
    ST --> SIMD
    ZT --> SIMD
    VT --> SIMD
    
    SIMD --> SQ["samples_queue (blocking_queue.h)"]
```
**Sources:** `main.c` [97-101](), `vita49.c` [25-38](), `sigmf.c` [18-22]().

---

### VITA 49 (VRT) UDP Input

The VITA 49 implementation (`vita49.c`) provides a robust mechanism for receiving IQ data over UDP. It supports the VITA Radio Transport (VRT) standard, including VRL (VITA Radio Link) wrapping and context-based auto-configuration.

#### Key Features
*   **VRL Stripping**: Automatically detects and removes the 8-byte `VRLP` header and 4-byte trailer if present via `vrl_strip` [vita49.c:52-62]().
*   **Context Auto-Configuration**: The `vrt_handle_context` function parses Type 0x4 (IF Context) packets to automatically set the `samp_rate`, `center_freq`, and `iq_format` if they were not explicitly defined on the command line [vita49.c:148-208]().
*   **Sequence Gap Detection**: Monitors the 4-bit packet count in the VRT header to identify dropped UDP packets [vita49.c:266-271]().
*   **Sample Normalization**: Supports Complex Signed Int 8 (`FMT_CI8`), Complex Signed Int 16 (`FMT_CI16`), and Complex Float 32 (`FMT_CF32`) [vita49.c:120-140]().

#### VITA 49 Context Parsing Flow
```mermaid
graph LR
    P["vrt_handle_context"] --> CIF["Read CIF0 Field"]
    CIF --> SR["CIF_SAMPLE_RATE"]
    CIF --> RF["CIF_RF_REF_FREQ"]
    CIF --> DF["CIF_DATA_FORMAT"]
    
    SR -->|Auto-Config| G_SR["samp_rate"]
    RF -->|Auto-Config| G_CF["center_freq"]
    DF -->|vrt_parse_data_format| G_FMT["iq_format"]
    
    G_SR -.-> SYNC["Signal vita49_ctx_cond"]
```
**Sources:** `vita49.c` [75-108](), `vita49.c` [209-214](), `main.c` [208-210]().

---

### SigMF Metadata Parsing

For file-based input, `iridium-sniffer` supports the SigMF standard to automate ingest configuration. The `sigmf.c` module uses `cJSON` to parse `.sigmf-meta` files associated with IQ data.

*   **Implementation**: The function `sigmf_read_meta` [sigmf.c:60-139]() reads the JSON metadata and extracts:
    *   `global.core:datatype`: Mapped to internal `iq_format_t` via `sigmf_parse_datatype` [sigmf.c:35-58]().
    *   `global.core:sample_rate`: Sets the system `samp_rate`.
    *   `captures[0].core:frequency`: Sets the system `center_freq`.
*   **Supported Datatypes**: `cf32_le`, `ci16_le`, `ci8`, and `cu8` (treated as `ci8`) [sigmf.c:40-55]().

**Sources:** `sigmf.c` [1-17](), `sigmf.h` [1-22]().

---

### File Playback and ZMQ Ingest

#### File Playback (`spewer_thread`)
The `spewer_thread` in `main.c` handles reading raw IQ files. It supports:
*   **Raw Formats**: `.cf32` (float), `.ci16` (int16), and `.ci8` (int8).
*   **Throttling**: If the `--live` flag is not set, the thread reads files as fast as the CPU allows; otherwise, it simulates real-time ingest.
*   **Format Normalization**: Data is read into temporary buffers and converted to the internal complex float format using SIMD kernels before being pushed to `samples_queue`.

#### ZMQ SUB Input (`zmq_sub_thread`)
When enabled via `--zmq-sub`, the `zmq_sub_thread` connects to a ZMQ publisher (default `tcp://127.0.0.1:5555`) [main.c:188-190](). 
*   It receives multipart messages where the payload contains raw IQ samples.
*   It utilizes the same normalization logic as the file ingest to ensure compatibility with the `burst_detector`.

**Sources:** `main.c` [97-101](), `main.c` [188-190]().

---

### Implementation Details: Data Normalization

All input sources eventually produce samples in a format defined by `iq_format_t` [main.c:97-101](). The pipeline requires complex float data for DSP operations.

| Format | Source Type | Implementation |
| :--- | :--- | :--- |
| `FMT_CI8` | RTL-SDR, HackRF, VITA 49 | Interleaved signed 8-bit integers. Converted via `simd_convert_i8_cf`. |
| `FMT_CI16` | BladeRF, USRP, VITA 49 | Interleaved signed 16-bit integers. |
| `FMT_CF32` | SigMF, ZMQ, VITA 49 | Interleaved 32-bit IEEE floats. |

**Sources:** `main.c` [97-101](), `simd_kernels.h` [60-62]().

---

# Page: Output Interfaces and Visualization

# Output Interfaces and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basestation.c](basestation.c)
- [burst_detect.h](burst_detect.h)
- [frame_output.c](frame_output.c)
- [frame_output.h](frame_output.h)
- [gsmtap.c](gsmtap.c)
- [net_util.h](net_util.h)
- [web_map.c](web_map.c)
- [web_map.h](web_map.h)

</details>



The `iridium-sniffer` pipeline produces a variety of data products, ranging from raw demodulated bitstreams to high-level application layer messages like ACARS and aircraft positions. This page provides a high-level overview of the available output sinks and visualization tools.

Beyond the standard `stdout` RAW format used for compatibility with the `iridium-toolkit`, the system supports real-time web-based mapping, network-based protocol feeds, and industry-standard aircraft tracking interfaces.

## Output Architecture Overview

The `frame_output.c` module serves as the primary dispatcher for demodulated frames [frame_output.c:160-161](). It handles the serialization of frames into the `iridium-toolkit` RAW format [frame_output.c:182-192]() and optionally broadcasts them over a ZMQ PUB socket [frame_output.c:89-96]().

### Data Flow Diagram: Output Dispatching

This diagram illustrates how data flows from the `frame_consumer` thread into various output interfaces.

"Output Dispatch Architecture"
```mermaid
graph TD
    subgraph "Code Entity Space"
        FC["frame_consumer_thread"]
        FO["frame_output_print"]
        FOI["frame_output_print_ida"]
        ZMQ["zmq_send (PUB)"]
        WM["web_map_add_*"]
        GS["gsmtap_send"]
        BS["basestation_send"]
    end

    subgraph "Natural Language Space"
        FC -->|demod_frame_t| FO
        FO -->|RAW String| STDOUT["stdout (RAW)"]
        FO -->|RAW String| ZMQ
        
        FC -->|ida_burst_t| FOI
        FOI -->|IDA String| STDOUT
        
        FC -->|ira_data_t| WM
        FC -->|ibc_data_t| WM
        FC -->|aircraft_pos| WM
        
        FC -->|LAPDm Payload| GS
        FC -->|SBS MSG,3| BS
    end
```
Sources: [frame_output.c:160-199](), [frame_output.c:203-242](), [web_map.c:207-240](), [gsmtap.c:59-62](), [basestation.c:286-300]()

## Web Map Server

The `iridium-sniffer` includes an embedded HTTP server [web_map.c:11-20]() that provides a real-time visualization of the Iridium constellation and captured traffic. It uses a Leaflet.js single-page application (SPA) to render satellites, beam centers, and aircraft positions on an OpenStreetMap base.

Key features of the Web Map:
* **Real-time Updates**: Uses Server-Sent Events (SSE) via the `/api/events` endpoint to push JSON updates at 1 Hz [web_map.c:19]().
* **State Management**: Maintains circular buffers for Ring Alerts (IRA), Beam centers, Mobile Terminal (MT) positions, and Aircraft tracks [web_map.c:126-155]().
* **Coordinate Conversion**: Handles the conversion of Iridium geocentric XYZ coordinates into Latitude/Longitude for mapping [web_map.h:46-48]().

For implementation details on the HTTP server, JSON serialization, and aircraft tracking logic, see [Web Map Server](#5.1).

Sources: [web_map.c:11-20](), [web_map.c:126-155](), [web_map.h:11-13]()

## Auxiliary Output Interfaces

Several auxiliary interfaces allow `iridium-sniffer` to integrate with external protocol analyzers and aggregators.

### GSMTAP (Wireshark Integration)
The system can encapsulate reassembled Iridium LAPDm frames into GSMTAP headers [gsmtap.c:23-36](). These are sent via UDP to port 4729, allowing real-time protocol analysis in Wireshark [gsmtap.c:5-6](). The ARFCN field is mapped from the Iridium L-band frequency [gsmtap.c:66-69]().

### BaseStation SBS
For aircraft tracking, the system implements the BaseStation SBS-1 format [basestation.c:4-6](). It can act as a TCP server or a push client [basestation.c:52-53](), sending `MSG,3` lines containing aircraft hex codes, positions, altitudes, and headings [basestation.c:286-310]().

### ZMQ Publishing
If compiled with `HAVE_ZMQ`, the sniffer can publish RAW format lines over a ZMQ PUB socket [frame_output.c:107-129](). This enables multi-consumer architectures where multiple `iridium-toolkit` scripts can process the same stream simultaneously.

For details on configuring these feeds and their packet formats, see [Auxiliary Output Interfaces](#5.2).

Sources: [gsmtap.c:23-36](), [basestation.c:286-310](), [frame_output.c:107-129]()

## Interface Comparison

| Interface | Protocol | Data Type | Primary Use Case |
|-----------|----------|-----------|------------------|
| **stdout** | Pipe/Text | RAW / IDA | CLI logging, `iridium-toolkit` |
| **Web Map** | HTTP/SSE | JSON | Real-time visual monitoring |
| **GSMTAP** | UDP | LAPDm | Wireshark protocol analysis |
| **SBS** | TCP | MSG,3 | Virtual Radar Server (VRS) |
| **ZMQ** | ZMQ PUB | RAW | Distributed processing |

Sources: [frame_output.c:182-192](), [web_map.c:19](), [gsmtap.c:5-6](), [basestation.c:4-6](), [frame_output.c:31-35]()

## System Entity Mapping

This diagram maps the high-level output concepts to the specific C functions and structures responsible for generating them.

"Output Entity Mapping"
```mermaid
graph LR
    subgraph "Visualization"
        WM["web_map.c"]
        WM_INIT["web_map_init()"]
        WM_JSON["build_json()"]
    end

    subgraph "Network Feeds"
        GS["gsmtap.c"]
        GS_SEND["gsmtap_send()"]
        BS["basestation.c"]
        BS_SEND["basestation_send_pos()"]
    end

    subgraph "Core Output"
        FO["frame_output.c"]
        FO_RAW["frame_output_print()"]
        FO_IDA["frame_output_print_ida()"]
    end

    FO_RAW -.->|calls| WM
    FO_IDA -.->|calls| GS
    FO_IDA -.->|calls| BS
```
Sources: [frame_output.c:160](), [frame_output.c:203](), [web_map.c:24](), [gsmtap.c:59](), [basestation.c:286]()

---

# Page: Web Map Server

# Web Map Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_map.c](web_map.c)
- [web_map.h](web_map.h)

</details>



The **Web Map Server** is an integrated visualization suite for `iridium-sniffer`. It provides a real-time geographical view of the Iridium constellation, terrestrial beam footprints, Mobile Terminal (MT) locations, and aircraft tracking via ACARS/ADS-C. The system consists of a lightweight C-based HTTP server, a JSON serialization pipeline, and a Leaflet.js-based Single Page Application (SPA) embedded directly into the binary.

### Architecture Overview

The server operates on a dedicated background thread, managing a shared state protected by a mutex. It serves static assets (HTML/JS/CSS) and provides a Server-Sent Events (SSE) endpoint for 1 Hz real-time updates.

#### System Data Flow

The following diagram illustrates how data flows from various decoders into the `state` structure and out to the web client.

**Web Map Data Pipeline**
```mermaid
graph TD
    subgraph "Decoders"
        A["frame_decode.c (IRA)"] -- "web_map_add_ra()" --> E["state.ra / state.beams"]
        B["frame_decode.c (IBC)"] -- "web_map_add_sat()" --> F["state.sats"]
        C["ida_decode.c (MT Pos)"] -- "mtpos_ida_cb()" --> G["state.mt"]
        D["sbd_acars.c (ACARS)"] -- "web_map_add_aircraft()" --> H["state.aircraft"]
    end

    subgraph "Web Server Thread"
        E & F & G & H --> I["build_json()"]
        I --> J["SSE Stream (/api/events)"]
        K["Embedded Assets"] --> L["HTTP Server (port 8888)"]
    end

    J & L --> M["Browser (Leaflet.js SPA)"]
```
Sources: [web_map.c:126-156](), [web_map.c:159-161](), [web_map.h:22-72]()

---

### State Management and Circular Buffers

To maintain performance and bound memory usage, the server uses fixed-size circular buffers for historical data. The `state` struct [web_map.c:126-156]() tracks the following:

| Buffer Name | Max Capacity | Description |
|:---|:---|:---|
| `ra` | 2000 | Satellite orbital positions (alt 700-900 km). |
| `beams` | 2000 | Ground beam center positions (alt < 100 km). |
| `mt` | 500 | Mobile Terminal positions from reassembled IDA frames. |
| `aircraft` | 32 | Tracked aircraft with up to 8 historical fixes each. |
| `acars` | 100 | Recent ACARS message text for the feed tab. |
| `sats` | 100 | Active satellite IDs and their last seen beam. |

#### Deduplication and Filtering
The `add_beam_locked` function [web_map.c:165-205]() implements spatial deduplication. It searches the last 20 beam entries; if a beam from the same `sat_id` appears within 0.001 degrees of a previous entry, it updates the timestamp and page count instead of creating a new entry [web_map.c:169-186]().

Sources: [web_map.c:46-55](), [web_map.c:126-156](), [web_map.c:165-205]()

---

### Aircraft Tracking and LRS Eviction

The aircraft tracker [web_map.c:101-114]() manages a list of unique airframes identified by registration (tail number). 

1.  **Fix Storage**: Each aircraft stores a history of `MAX_AIRCRAFT_FIXES` (8) to render flight paths [web_map.c:51]().
2.  **Plausibility Checks**: When a new position is added via `web_map_add_aircraft`, the system calculates the speed between the new fix and the previous fix [web_map.c:380-388]().
3.  **Track Splitting**: If the calculated speed exceeds 1200 knots or the time gap is > 30 minutes, the previous track is cleared to prevent "teleportation" lines across the map [web_map.c:389-393]().
4.  **LRS Eviction**: If the `aircraft` array is full, the Least Recently Seen (LRS) entry is evicted to make room for new targets [web_map.c:363-372]().

**Aircraft State Logic**
```mermaid
graph TD
    node_start["web_map_add_aircraft()"] --> node_search{"Reg exists?"}
    node_search -- "No" --> node_full{"Array Full?"}
    node_full -- "Yes" --> node_evict["Evict Least Recently Seen"]
    node_full -- "No" --> node_new["Create New Entry"]
    node_search -- "Yes" --> node_speed{"Check Speed/Time Gap"}
    node_speed -- "Plausible" --> node_push["Push to fix_lat/lon Buffer"]
    node_speed -- "Outlier/Gap" --> node_reset["Clear History, Start New Track"]
```
Sources: [web_map.c:101-114](), [web_map.c:346-418]()

---

### Coordinate Conversion (`mtpos_xyz`)

Iridium IDA messages often transmit MT positions in geocentric XYZ coordinates (Earth-Centered, Earth-Fixed). The `mtpos_ida_cb` callback [web_map.c:538-577]() utilizes `mtpos_xyz_to_latlon` to convert these to WGS-84 decimal degrees for mapping.

*   **Logic**: The conversion handles the Iridium-specific bit-packing where X, Y, and Z are derived from 14-bit or 16-bit fields.
*   **Validation**: Positions are only added to the map if they pass basic coordinate bounds checks [web_map.c:211-212]().

Sources: [web_map.c:538-577](), [web_map.h:46-48]()

---

### HTTP Server and JSON Pipeline

The server is implemented using standard POSIX sockets [web_map.c:858-944](). It supports two primary routes:
1.  **`GET /`**: Returns the embedded HTML/Javascript. The file is stored as a large string literal or byte array in `web_map.c` to ensure zero external dependencies.
2.  **`GET /api/events`**: An SSE (Server-Sent Events) endpoint. It keeps the connection open and pushes a JSON blob every 1 second [web_map.c:812-835]().

#### `build_json` Function
The `build_json` function [web_map.c:600-770]() is the core serialization routine. It manually constructs a JSON object containing:
*   Constellation statistics (total IRAs, IBCs, etc.).
*   Receiver location (from `doppler_pos.c`).
*   The current state of all circular buffers (Sats, Beams, MTs, Aircraft).

To maximize performance, it uses a large pre-allocated buffer (`JSON_BUF_SIZE = 128KB`) and `snprintf` to avoid frequent heap allocations [web_map.c:55]().

Sources: [web_map.c:55](), [web_map.c:600-770](), [web_map.c:812-835](), [web_map.c:858-944]()

---

### UI Features

The frontend SPA (Leaflet.js) provides several interactive features:
*   **Tile Providers**: Support for OpenStreetMap and CartoDB Dark/Light themes [web_map.c:1000-1100]().
*   **Live Feed**: A chronological tab showing ACARS messages as they arrive.
*   **CSV Export**: A client-side function to export the current session's captured positions to a CSV file.
*   **Visual Distinction**: Satellites are rendered as icons, while beam footprints are rendered as semi-transparent circles scaled by their estimated radius.

Sources: [web_map.c:7-20](), [web_map.c:1100-1200]()

---

# Page: Auxiliary Output Interfaces

# Auxiliary Output Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basestation.c](basestation.c)
- [burst_detect.h](burst_detect.h)
- [frame_output.c](frame_output.c)
- [frame_output.h](frame_output.h)
- [gsmtap.c](gsmtap.c)
- [net_util.h](net_util.h)
- [sbd_acars.c](sbd_acars.c)

</details>



The `iridium-sniffer` codebase provides several auxiliary interfaces beyond the standard `stdout` RAW format. these interfaces enable integration with industry-standard tools like Wireshark (via GSMTAP), aircraft tracking aggregators (via BaseStation SBS), and real-time data consumers (via ZMQ). These outputs are primarily driven by the `frame_output.c` and `sbd_acars.c` modules after protocol reassembly and decoding.

## GSMTAP UDP Output

The GSMTAP interface allows reassembled Iridium IDA frames to be sent to Wireshark for protocol analysis. It wraps Iridium LAPDm frames in a standard 16-byte GSMTAP header and transmits them via UDP to port 4729 [gsmtap.c:1-7]().

### Implementation Details
The system maps Iridium L-band frequencies to GSM ARFCN (Absolute Radio Frequency Channel Number) values to satisfy the GSMTAP header requirements [gsmtap.c:66-70]().

*   **Header Structure**: Uses `gsmtap_hdr_t`, a packed 16-byte structure [gsmtap.c:23-36]().
*   **Channel Mapping**: The ARFCN is derived from the offset between the burst frequency and `IR_BASE_FREQ` divided by `IR_CHANNEL_WIDTH` [gsmtap.c:66-67]().
*   **Directionality**: Sets the `GSMTAP_ARFCN_F_UPLINK` flag if the burst direction is `DIR_UPLINK` [gsmtap.c:68-69]().
*   **Payload**: Iridium LAPDm data is appended immediately after the 16-byte header [gsmtap.c:88]().

### GSMTAP Data Flow
The `gsmtap_send` function is typically called after IDA frame reassembly in `ida_decode.c`.

| Field | Value / Source |
| :--- | :--- |
| **Type** | `GSMTAP_TYPE_ABIS` [gsmtap.c:77]() |
| **Sub-type** | `GSMTAP_SUB_BCCH` [gsmtap.c:83]() |
| **Frame Number** | Encoded as the burst frequency [gsmtap.c:82]() |
| **Signal Level** | Passed as `signal_dbm` from the burst detector [gsmtap.c:80]() |

**Sources:** [gsmtap.c:22-36](), [gsmtap.c:59-95](), [gsmtap.h:1-20]()

## ZMQ PUB Interface

The ZeroMQ (ZMQ) interface provides a high-performance PUB/SUB mechanism for distributing raw and parsed frames to multiple local or network consumers. This is used for compatibility with `iridium-toolkit` tools that expect a ZMQ stream.

### Key Functions
*   `frame_output_zmq_init(const char *endpoint)`: Initializes the `ZMQ_PUB` socket and binds it to the specified endpoint [frame_output.c:107-129]().
*   `buf_flush(int to_stdout)`: Dispatches the contents of `line_buf` to the ZMQ socket. It strips trailing newlines as ZMQ messages are inherently framed [frame_output.c:80-97]().

### Message Formats
ZMQ carries the same formats as stdout:
1.  **RAW**: Formatted in `frame_output_print` [frame_output.c:160-199]().
2.  **IDA**: Formatted in `frame_output_print_ida` for `iridium-parser.py` compatibility [frame_output.c:203-242]().

**Sources:** [frame_output.c:70-78](), [frame_output.c:107-142](), [frame_output.h:31-35]()

## BaseStation SBS MSG,3 Feed

The BaseStation interface outputs aircraft position reports in the SBS-1 `MSG,3` format. This allows `iridium-sniffer` to act as a data source for tools like Virtual Radar Server (VRS), `tar1090`, and PlanePlotter [basestation.c:1-10]().

### Operating Modes
The interface supports two modes configured via `basestation_init`:
1.  **Server Mode**: Listens on a TCP port (default 30003) for incoming connections from tracking clients [basestation.c:189-208]().
2.  **Client (Push) Mode**: Connects to a remote host and port to push data [basestation.c:220-238]().

### Data Derivation
Since Iridium messages may not contain heading or speed in every packet, the `basestation.c` module maintains a cache of previous positions to calculate these values.

*   **Cache**: Uses `bs_track_t` to store `lat`, `lon`, and `timestamp_ns` per aircraft `hex` ID [basestation.c:38-42]().
*   **Calculations**: When a new position arrives, `basestation_send_pos` calculates the distance and time delta from the cached position to derive speed and heading [basestation.c:37-45]().

### SBS Output Flow
```mermaid
graph TD
    subgraph "SBD/ACARS Decoding"
        A["sbd_acars.c"] -- "Position/Hex" --> B["basestation_send_pos()"]
    end
    subgraph "BaseStation Module"
        B --> C{"Check Cache"}
        C -- "Found" --> D["Derive Speed/Heading"]
        C -- "New" --> E["Store in bs_track"]
        D --> F["Format MSG,3 Line"]
        E --> F
        F --> G["pthread_mutex_lock(clients_lock)"]
        G --> H["Write to all clients[]"]
        H --> I["pthread_mutex_unlock()"]
    end
```
**Sources:** [basestation.c:38-57](), [basestation.c:70-115](), [basestation.c:187-242]()

## ACARS and Aggregator Feeds

The `sbd_acars.c` module manages complex output requirements for ACARS messages and Iridium-specific data feeds. It supports streaming JSON over UDP and providing a mixed TCP/UDP feed for aggregators like `acarshub` [sbd_acars.c:61-80]().

### UDP JSON Streaming (`--acars-udp`)
The system can stream ACARS JSON objects to up to four UDP endpoints [sbd_acars.c:63-66]().
*   **Buffering**: Messages are built in `json_buf` using `json_buf_append` [sbd_acars.c:83-100]().
*   **Dispatch**: `json_buf_emit` sends the buffer to all configured `udp_fds` [sbd_acars.c:102-124]().

### Aggregator Feeds (`--feed`)
This interface provides a specialized feed compatible with the `iridium-toolkit` format. It supports both UDP and persistent TCP connections with automatic reconnection logic [sbd_acars.c:68-80]().

*   **TCP Reconnection**: The `feed_tcp_connect` function handles hostname resolution and socket setup [sbd_acars.c:155-183]().
*   **Nagle Disabling**: `TCP_NODELAY` is set on all feed sockets to ensure low-latency delivery of ACARS messages [sbd_acars.c:179-181]().

### Output Entity Mapping
```mermaid
graph LR
    subgraph "Code Entities (sbd_acars.c)"
        FEEDS["feed_ep_t feeds[FEED_MAX]"]
        UDP_FDS["udp_fds[UDP_MAX]"]
        HUB_BUF["hub_buf (Aggregator Format)"]
        JSON_BUF["json_buf (Standard JSON)"]
    end

    subgraph "Network Sinks"
        TCP_EP["TCP Aggregator (e.g., acarshub)"]
        UDP_EP["UDP Aggregator"]
        UDP_JSON["UDP JSON Consumers"]
    end

    FEEDS -- "send() / sendto()" --> TCP_EP
    FEEDS -- "sendto()" --> UDP_EP
    UDP_FDS -- "sendto()" --> UDP_JSON
    HUB_BUF -.-> FEEDS
    JSON_BUF -.-> UDP_FDS
```
**Sources:** [sbd_acars.c:61-84](), [sbd_acars.c:102-124](), [sbd_acars.c:155-183](), [sbd_acars.c:185-222]()

---

# Page: Signal Processing Internals

# Signal Processing Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [doppler_pos.c](doppler_pos.c)
- [doppler_pos.h](doppler_pos.h)
- [fftw_lock.h](fftw_lock.h)
- [fir_filter.c](fir_filter.c)
- [fir_filter.h](fir_filter.h)
- [rotator.h](rotator.h)
- [simd_avx2.c](simd_avx2.c)
- [simd_generic.c](simd_generic.c)
- [simd_kernels.h](simd_kernels.h)
- [simd_sse42.c](simd_sse42.c)
- [wgs84.h](wgs84.h)
- [window_func.c](window_func.c)
- [window_func.h](window_func.h)

</details>



The signal processing layer provides the low-level mathematical primitives and specialized solvers required for high-performance Iridium burst processing. This subsystem handles SIMD-accelerated DSP kernels, FIR filter design, windowing functions, and the Doppler-based geolocation engine.

### DSP Utility Mapping

The following diagram bridges the high-level DSP concepts to the specific code entities and files responsible for their implementation.

**DSP System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SIMD Acceleration"]
        B["FIR Filtering"]
        C["Windowing"]
        D["Geolocation"]
    end

    subgraph "Code Entity Space"
        A1["simd_init()"]
        A2["simd_kernels.h"]
        
        B1["fir_filter_t"]
        B2["lpf_taps()"]
        B3["rrc_taps()"]
        
        C1["window_func.c"]
        C2["simd_window_cf()"]
        
        D1["doppler_pos_solve()"]
        D2["wgs84.h"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    B --- B3
    C --- C1
    C --- C2
    D --- D1
    D --- D2

    style A1 font-family:monospace
    style A2 font-family:monospace
    style B1 font-family:monospace
    style B2 font-family:monospace
    style B3 font-family:monospace
    style C1 font-family:monospace
    style C2 font-family:monospace
    style D1 font-family:monospace
    style D2 font-family:monospace
```
**Sources:** [simd_kernels.h:1-105](), [fir_filter.h:1-57](), [doppler_pos.h:1-47]().

---

## SIMD Optimization Layer

To handle high-bandwidth SDR streams (typically 10 Msps), `iridium-sniffer` utilizes a multi-tier SIMD dispatch system. At startup, `simd_init()` performs runtime CPU feature detection using `__builtin_cpu_supports` to select the most efficient kernel implementation for the host architecture [simd_generic.c:96-143]().

### Supported Architectures
*   **AVX2 + FMA**: 256-bit vectors, processing 8 floats or 4 complex values per instruction [simd_avx2.c:7-9]().
*   **SSE4.2**: 128-bit vectors, processing 4 floats or 2 complex values per instruction [simd_sse42.c:7-9]().
*   **NEON**: Mandatory for AArch64, providing 128-bit vectorization on ARM platforms [simd_generic.c:130-138]().
*   **Scalar**: Generic C fallback for unsupported architectures [simd_generic.c:33-46]().

Key kernels include `simd_fir_ccf` (complex FIR), `simd_fftshift_mag` (FFT output processing), and `simd_convert_i8_cf` (fast IQ normalization) [simd_kernels.h:45-105]().

For details, see [SIMD Optimization Layer](#6.1).

---

## FIR Filtering and Windowing

The codebase implements a flexible FIR filtering framework (`fir_filter_t`) that supports real, complex, and decimating filter operations [fir_filter.h:18-40](). Filters are optimized by aligning tap arrays to 32-byte boundaries and zero-padding to multiples of 8 to ensure efficient SIMD loop execution without complex tail handling [fir_filter.c:25-37]().

### Filter Generation Utilities
The system includes several tap generation functions:
*   `lpf_taps()`: Windowed sinc low-pass filters with Blackman-Harris windowing [fir_filter.c:143-182]().
*   `rrc_taps()`: Root Raised Cosine filters for matched filtering [fir_filter.c:74-111]().
*   `rc_taps()`: Standard Raised Cosine filters [fir_filter.c:115-139]().

Window functions (Blackman, Hamming, etc.) are applied via `simd_window_cf` to reduce spectral leakage during burst detection [simd_kernels.h:61-63]().

**Sources:** [fir_filter.c:1-194](), [simd_kernels.h:21-41]().

---

## Doppler Positioning Solver

The positioning engine estimates the receiver's geographic coordinates by analyzing the Doppler frequency shifts of received IRA/IBC frames [doppler_pos.h:7-12](). Because Iridium satellites move at ~7.5 km/s, the observed frequency shift provides a strong constraint on the receiver's location relative to the satellite's known orbital path [doppler_pos.c:200-215]().

### Solver Workflow
1.  **Measurement Ingestion**: `doppler_pos_add_measurement` buffers satellite ECEF positions and frequency offsets [doppler_pos.c:136-149]().
2.  **Channel Estimation**: A voting algorithm determines the true carrier frequency to resolve Doppler shifts that exceed half the channel width [doppler_pos.c:168-198]().
3.  **IWLS Solver**: The `doppler_pos_solve` function uses Iterated Weighted Least Squares (IWLS) to converge on a `doppler_solution_t` containing Latitude, Longitude, and HDOP [doppler_pos.c:355-400]().

**Positioning Engine Components**
```mermaid
graph LR
    subgraph "Input"
        M["ira_data_t"]
        F["Frequency Offset"]
    end

    subgraph "doppler_pos.c"
        SB["sat_buffer_t"]
        CE["estimate_channel_freq()"]
        IWLS["Iterated Least Squares"]
    end

    subgraph "wgs84.h"
        GEO["geodetic_to_ecef()"]
        ECEF["ecef_to_geodetic()"]
    end

    M --> SB
    F --> SB
    SB --> CE
    CE --> IWLS
    IWLS <--> GEO
    IWLS <--> ECEF
    IWLS --> SOL["doppler_solution_t"]

    style SB font-family:monospace
    style CE font-family:monospace
    style IWLS font-family:monospace
    style GEO font-family:monospace
    style ECEF font-family:monospace
    style SOL font-family:monospace
```

For details, see [Doppler Positioning Solver](#6.2).

**Sources:** [doppler_pos.c:1-400](), [doppler_pos.h:21-46](), [wgs84.h:1-90]().

---

# Page: SIMD Optimization Layer

# SIMD Optimization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fir_filter.c](fir_filter.c)
- [simd_avx2.c](simd_avx2.c)
- [simd_generic.c](simd_generic.c)
- [simd_kernels.h](simd_kernels.h)
- [simd_neon.c](simd_neon.c)
- [simd_sse42.c](simd_sse42.c)
- [vulkan/burst_fft.c](vulkan/burst_fft.c)

</details>



The SIMD (Single Instruction, Multiple Data) Optimization Layer provides a high-performance signal processing foundation for `iridium-sniffer`. It utilizes a four-tier dispatch system to execute hand-optimized kernels tailored to the host CPU's architecture, significantly reducing the computational overhead of the multi-threaded DSP pipeline.

## SIMD Dispatch System

The system employs a runtime dispatch mechanism defined in [simd_generic.c:32-143](). Upon initialization via `simd_init`, the system detects CPU features and assigns global function pointers to the most efficient implementation available.

### Architecture Support Tiers
1.  **AVX2 + FMA**: Target for modern x86_64 CPUs. Uses 256-bit registers (8 floats) and Fused Multiply-Add instructions [simd_avx2.c:1-12]().
2.  **SSE4.2**: Fallback for older x86_64 CPUs. Uses 128-bit registers (4 floats) [simd_sse42.c:1-9]().
3.  **NEON**: Native optimization for AArch64 (ARMv8/v9). NEON is mandatory on AArch64 and provides 128-bit vectorization with native FMA [simd_neon.c:4-11]().
4.  **Scalar Fallback**: Generic C implementation used when no SIMD extensions are detected or when forced via CLI [simd_generic.c:33-46]().

### Runtime Detection Logic
On x86 platforms, detection is performed using `__builtin_cpu_supports` [simd_generic.c:96-103](). On AArch64, NEON is assumed present as it is part of the base ISA [simd_generic.c:131-138]().

| Feature | x86 Flag | ARM Status |
| :--- | :--- | :--- |
| **AVX2** | `avx2` | N/A |
| **FMA** | `fma` | Always (AArch64) |
| **SSE4.2** | `sse4.2` | N/A |
| **NEON** | N/A | Always (AArch64) |

**Sources:** [simd_kernels.h:163-170](), [simd_generic.c:105-143]()

---

## Data Flow and Alignment

To maximize SIMD throughput, the system enforces strict memory alignment requirements. SIMD instructions (especially AVX2) perform significantly better, or in some cases require, that data addresses be aligned to 32-byte boundaries.

### Alignment Helpers
The system provides `aligned_alloc_32` and `aligned_calloc_32` in [simd_kernels.h:22-36]() to ensure memory blocks start on 32-byte boundaries. Additionally, filter taps are zero-padded to multiples of 8 to eliminate the need for complex "tail handling" loops within the inner SIMD kernels [simd_kernels.h:38-41](), [fir_filter.c:28-35]().

### SIMD Data Processing Flow
The following diagram illustrates how the `simd_init` dispatch links the high-level DSP functions to the low-level hardware-specific kernels.

**SIMD Kernel Dispatch Flow**
```mermaid
graph TD
    subgraph "High-Level API"
        A["fir_filter_ccf"] 
        B["burst_detector_feed"]
    end

    subgraph "Dispatch Layer (simd_generic.c)"
        C{{"simd_init(mode)"}}
        D["simd_fir_ccf (Function Pointer)"]
        E["simd_fftshift_mag (Function Pointer)"]
    end

    subgraph "Implementation Tiers"
        F["avx2_fir_ccf (simd_avx2.c)"]
        G["sse42_fir_ccf (simd_sse42.c)"]
        H["neon_fir_ccf (simd_neon.c)"]
        I["generic_fir_ccf (simd_generic.c)"]
    end

    A --> D
    B --> E
    C -->|Detect AVX2+FMA| D & E
    D -.-> F
    D -.-> G
    D -.-> H
    D -.-> I
```
**Sources:** [simd_kernels.h:93-105](), [simd_generic.c:17-30](), [fir_filter.c:47-50]()

---

## Key SIMD Kernels

The kernels are designed to handle interleaved complex float data (`[re0, im0, re1, im1, ...]`).

### Signal Transformation Kernels
*   **`simd_convert_i8_cf`**: Converts raw 8-bit signed integer IQ pairs from SDR hardware into normalized `float complex` samples.
*   **`simd_window_cf`**: Multiplies a complex signal by a real-valued window function (e.g., Blackman-Harris). Optimized by duplicating window coefficients across SIMD lanes to match the interleaved IQ layout [simd_avx2.c:140-165](), [simd_neon.c:163-185]().
*   **`simd_fftshift_mag`**: Performs a frequency-domain shift (moving DC to center) while simultaneously calculating the magnitude squared ($re^2 + im^2$). This avoids multiple passes over large FFT buffers [simd_avx2.c:177-196]().

### Filter Kernels
*   **`simd_fir_ccf`**: Complex FIR filter with real taps. Processes multiple complex outputs per iteration by broadcasting a single tap to all lanes and performing a vector FMA [simd_avx2.c:28-43]().
*   **`simd_fir_ccf_dec`**: Decimating version of the complex FIR. Vectorizes the inner tap loop rather than the output loop to handle large decimation strides efficiently [simd_avx2.c:62-109]().

### Burst Detection Kernels
*   **`simd_baseline_update`**: Updates the noise floor estimate. Implements $sum[i] = sum[i] - old\_hist[i] + new\_mag[i]$ [simd_generic.c:200-205]().
*   **`simd_relative_mag`**: Calculates signal-to-noise ratio per bin: $out[i] = mag[i] / baseline[i]$. Includes safety checks for zero-division [simd_kernels.h:73-75]().

**Sources:** [simd_kernels.h:43-91](), [simd_avx2.c:22-55](), [simd_neon.c:35-68]()

---

## Implementation Mapping

The following diagram maps the logical DSP operations to the specific SIMD kernel functions used in the codebase.

**DSP Operation to SIMD Entity Mapping**
```mermaid
graph LR
    subgraph "DSP Operations"
        OP1["Input Normalization"]
        OP2["Windowing"]
        OP3["Power Estimation"]
        OP4["Filtering"]
        OP5["Noise Tracking"]
    end

    subgraph "SIMD Kernel Entities"
        K1["simd_convert_i8_cf"]
        K2["simd_window_cf"]
        K3["simd_fftshift_mag"]
        K4["simd_fir_ccf"]
        K5["simd_baseline_update"]
    end

    OP1 --- K1
    OP2 --- K2
    OP3 --- K3
    OP4 --- K4
    OP5 --- K5

    K1 -.->|"i8 IQ -> cf32"| S1["simd_generic.c:215"]
    K2 -.->|"Complex * Real"| S2["simd_avx2.c:140"]
    K3 -.->|"|FFT|^2 + Shift"| S3["simd_neon.c:187"]
    K4 -.->|"FMA Taps"| S4["simd_sse42.c:29"]
```
**Sources:** [simd_kernels.h:43-91](), [simd_generic.c:17-30](), [simd_avx2.c:140-165](), [simd_neon.c:187-210](), [simd_sse42.c:29-56]()

---

## Performance Considerations

### Fused Multiply-Add (FMA)
The AVX2 and NEON tiers utilize hardware FMA instructions (`_mm256_fmadd_ps` and `vfmaq_f32`). This allows calculating $a \times b + c$ in a single clock cycle with a single rounding step, improving both speed and numerical precision compared to separate multiply and add operations used in the SSE4.2 tier [simd_avx2.c:40](), [simd_neon.c:39-41]().

### Loop Unrolling and Latency Hiding
In the NEON implementation, the `neon_fir_ccf_dec` kernel uses 8-tap unrolling with 4 independent accumulator chains. This strategy hides the FMA pipeline latency (typically 4 cycles on modern ARM cores like Apple M-series), ensuring the steady-state throughput is limited by memory bandwidth rather than instruction latency [simd_neon.c:70-79]().

**Sources:** [simd_neon.c:1-21](), [simd_avx2.c:1-12](), [simd_sse42.c:1-12]()

---

# Page: Doppler Positioning Solver

# Doppler Positioning Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doppler_pos.c](doppler_pos.c)
- [doppler_pos.h](doppler_pos.h)
- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [wgs84.h](wgs84.h)

</details>



The Doppler Positioning Solver implements a navigation engine that estimates the receiver's geographic location using frequency-of-arrival (FOA) measurements from Iridium Ring Alert (IRA) and Broadcast (IBC) frames. By correlating the observed Doppler shift with known satellite positions broadcast in the frames, the system performs iterated weighted least-squares (IWLS) to solve for the receiver's coordinates and local oscillator (LO) clock drift.

## Overview and Mathematical Foundation

The solver is based on the methodology described in *"New Method for Positioning Using IRIDIUM Satellite Signals of Opportunity"* (Tan et al., 2019). Because Iridium satellites are in Low Earth Orbit (LEO) with high relative velocities (~7.5 km/s), they exhibit significant Doppler shifts (up to ±40 kHz). 

The fundamental observation model relates the measured frequency $f_{meas}$ to the range rate $\dot{\rho}$:
$$f_{meas} = f_{tx} \left(1 - \frac{\dot{\rho}}{c}\right) + \delta f_{LO}$$
Where:
* $f_{tx}$ is the nominal channel frequency.
* $\dot{\rho}$ is the relative velocity between satellite and receiver.
* $\delta f_{LO}$ is the receiver's clock frequency offset.

### Coordinate Systems
The solver operates in the **WGS-84** Earth-Centered, Earth-Fixed (ECEF) coordinate system [wgs84.h:13-22](). It uses the `geodetic_to_ecef` and `ecef_to_geodetic` functions to transition between latitude/longitude/altitude and Cartesian meters [wgs84.h:28-66]().

## Data Flow and Measurement Management

Measurements are ingested from the `frame_decode` subsystem and stored in per-satellite circular buffers.

### Measurement Ingestion
When an IRA frame is decoded, its geocentric 12-bit signed XYZ position is extracted [frame_decode.h:31](). The `doppler_pos_add_measurement` function converts these units (~4km per unit) to ECEF meters and stores them alongside the burst frequency and timestamp [doppler_pos.c:111-149]().

### Satellite Velocity Estimation
Since Iridium frames only provide position, the solver must estimate satellite velocity. To avoid high noise from 4km-quantized position differencing, the solver uses orbital mechanics:
1. It calculates the orbital plane normal $\vec{h}$ from the cross product of two well-separated position vectors [doppler_pos.c:215-225]().
2. It derives velocity $\vec{v}$ as a vector perpendicular to both the position vector and the orbital plane normal [doppler_pos.c:230-240]().

### Channel Frequency Estimation
Iridium Doppler shifts can exceed half the channel width (41.667 kHz). To determine the true carrier $f_{tx}$, `estimate_channel_freq` implements a voting mechanism where each measurement "votes" for its nearest 41.667 kHz grid center. The most frequent grid center is selected as the baseline [doppler_pos.c:168-198]().

### Data Flow Diagram
Title: Doppler Measurement Pipeline
```mermaid
graph TD
    subgraph "Protocol Space"
        A["ira_data_t"] -->|"pos_xyz[3]"| B["ira_xyz_to_ecef"]
        A -->|"frequency"| C["doppler_pos_add_measurement"]
    end

    subgraph "Storage Space (doppler_pos.c)"
        C --> D["sat_buffer_t"]
        D -->|"Circular Buffer"| E["sat_meas_t"]
    end

    subgraph "Solver Space (doppler_pos.c)"
        E --> F["estimate_channel_freq"]
        E --> G["estimate_sat_vel"]
        F --> H["solver_meas_t"]
        G --> H
        H --> I["doppler_pos_solve"]
    end
    
    I --> J["doppler_solution_t"]
```
Sources: [doppler_pos.h:22-40](), [doppler_pos.c:121-160](), [doppler_pos.c:200-240]()

## Iterated Weighted Least-Squares (IWLS)

The core solver `doppler_pos_solve` implements an iterative algorithm to minimize the residual between measured and predicted range rates.

### The Algorithm
1. **Initialization**: If no previous solution exists, the solver initializes at the center of the satellite cluster [doppler_pos.c:450-465]().
2. **Linearization**: For each iteration, a geometry matrix $\mathbf{H}$ (Jacobian) is constructed containing the partial derivatives of the range rate with respect to $x, y, z$ and clock drift [doppler_pos.c:510-530]().
3. **Weighting**: Measurements are weighted based on their age and geometry.
4. **Update**: The position update $\Delta \mathbf{x}$ is calculated: $\Delta \mathbf{x} = (\mathbf{H}^T \mathbf{W} \mathbf{H})^{-1} \mathbf{H}^T \mathbf{W} \Delta \mathbf{y}$.
5. **Convergence**: Iteration continues until the position update is less than `CONVERGENCE_M` (100m) [doppler_pos.c:29]().

### Robustness and Filtering
* **3-Sigma Outlier Rejection**: After an initial solution, measurements with residuals exceeding 3.0 standard deviations are discarded to prevent multipath or bad satellite data from skewing the result [doppler_pos.c:30, 560-575]().
* **Height Aiding**: If `doppler_pos_set_height` is called, the solver constrains the vertical component to the specified altitude, significantly improving horizontal accuracy when satellite geometry is poor [doppler_pos.c:535-550]().
* **Motion Validation**: Solutions that "jump" more than 500 km from the previous known state are rejected [doppler_pos.c:35, 600-610]().

### Solution Structure
The result is returned in a `doppler_solution_t` structure [doppler_pos.h:22-29]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `lat`, `lon` | `double` | Estimated geodetic coordinates in degrees. |
| `alt` | `double` | Estimated altitude in meters. |
| `hdop` | `double` | Horizontal Dilution of Precision (geometric quality). |
| `n_measurements` | `int` | Count of FOA measurements used in the final IWLS pass. |
| `n_satellites` | `int` | Number of unique satellites contributing to the solution. |
| `converged` | `int` | Boolean indicating if the solver reached the 100m threshold. |

Sources: [doppler_pos.c:420-630](), [doppler_pos.h:21-45]()

## Logic Flow of `doppler_pos_solve`

Title: Solver Logic and Constraint Handling
```mermaid
flowchart TD
    START["doppler_pos_solve()"] --> CLUSTER["Validate Sat Cluster Distance"]
    CLUSTER --> PREP["Flatten sat_buffer_t to solver_meas_t"]
    PREP --> VEL["Estimate Sat Velocities"]
    VEL --> LOOP["Start IWLS Iteration (max 200)"]
    
    subgraph "IWLS Core"
        LOOP --> JACOBIAN["Build H Matrix (Jacobian)"]
        JACOBIAN --> HEIGHT{"Height Aiding Enabled?"}
        HEIGHT -->|Yes| CONST["Add Virtual Vertical Measurement"]
        HEIGHT -->|No| SOLVE["Compute (H'WH)^-1 H'Wy"]
        CONST --> SOLVE
    end
    
    SOLVE --> CONV{"Delta < 100m?"}
    CONV -->|No| LOOP
    CONV -->|Yes| OUTLIER["3-Sigma Residual Rejection"]
    
    OUTLIER --> JUMP{"Jump > 500km?"}
    JUMP -->|No| FINAL["Update prev_ecef & Return Solution"]
    JUMP -->|Yes| REJECT["Reject Solution"]
```
Sources: [doppler_pos.c:420-630](), [doppler_pos.c:30-35]()

## Precision and Dilution of Precision (DOP)

The solver calculates the **HDOP** (Horizontal Dilution of Precision) to provide a confidence metric for the solution. This is derived from the covariance matrix $\mathbf{C} = (\mathbf{H}^T \mathbf{H})^{-1}$.

1. The ECEF covariance is rotated into the Local Tangent Plane (ENU - East, North, Up) using a rotation matrix generated by `ecef_to_enu_matrix` [wgs84.h:70-90]().
2. `hdop` is calculated as $\sqrt{\sigma_{East}^2 + \sigma_{North}^2}$ [doppler_pos.c:585-595]().

A lower HDOP indicates better satellite geometry (e.g., satellites spread across the sky rather than clustered in a line).

Sources: [doppler_pos.c:580-598](), [wgs84.h:70-90]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [burst_detect.c](burst_detect.c)
- [config.h.in](config.h.in)
- [opencl/burst_fft.c](opencl/burst_fft.c)
- [opencl/burst_fft.h](opencl/burst_fft.h)
- [simd_neon.c](simd_neon.c)
- [vkfft/fft.h](vkfft/fft.h)
- [vkfft/vkFFT.h](vkfft/vkFFT.h)
- [vulkan/burst_fft.c](vulkan/burst_fft.c)

</details>



The `iridium-sniffer` GPU acceleration architecture is designed to offload the computationally intensive sliding FFT operations required for burst detection. It utilizes a plugin-based system that dynamically loads a shared library (`libiridium-sniffer-gpu.so` or `.dylib`) to interface with either **OpenCL** or **Vulkan** backends [CMakeLists.txt:8-28](). The primary goal is to perform windowing, FFT, and magnitude calculation in parallel across multiple signal frames (batching) to maximize throughput on high-sample-rate streams.

## Plugin Architecture

The GPU acceleration is decoupled from the main binary. At runtime, the `burst_detector` attempts to load the GPU plugin using `dlopen` [burst_detect.c:186-225](). This allows the same `iridium-sniffer` binary to run on systems with or without GPU drivers.

### Dynamic Loading
The `gpu_plugin_load` function probes for the plugin in the executable's directory, the standard library path, and the current directory [burst_detect.c:215-220](). Once loaded, it resolves three mandatory symbols via `dlsym`:
*   `gpu_burst_fft_create`: Initializes the GPU context, allocates buffers, and compiles kernels [burst_detect.c:230]().
*   `gpu_burst_fft_destroy`: Tears down the GPU environment [burst_detect.c:231]().
*   `gpu_burst_fft_process`: Executes the batched processing pipeline [burst_detect.c:232]().

### Batching Logic
To minimize the overhead of CPU-GPU synchronization and PCIe/Bus transfers, the system batches multiple FFT frames.
*   **Batch Size**: Controlled by `gpu_batch_size` (defaulting to 16) [burst_detect.c:139]().
*   **Flow**: The `burst_detector_feed` function accumulates samples until a full FFT frame is ready. If the GPU plugin is active, it copies the complex samples into `gpu_batch_input` [burst_detect.c:543-550](). When `gpu_batch_count` reaches `gpu_batch_size`, `gpu_process` is invoked to transform the entire batch in one call [burst_detect.c:552-561]().

**Sources:** [burst_detect.c:136-147](), [burst_detect.c:186-235](), [burst_detect.c:543-565]()

---

## Data Flow and Execution Pipeline

The GPU pipeline follows a fixed sequence to transform raw time-domain IQ samples into frequency-domain magnitude squares used by the detection state machine.

### Pipeline Diagram: GPU FFT Processing
```mermaid
graph TD
    subgraph "Host (CPU)"
        A["Input Samples (complex)"] --> B["Batching Buffer (gpu_batch_input)"]
        B --> C{"gpu_process()"}
    end

    subgraph "GPU Execution"
        C --> D["Window Multiply Kernel"]
        D --> E["Forward FFT (VkFFT)"]
        E --> F["FFTShift + Magnitude Kernel"]
    end

    subgraph "Host (CPU)"
        F --> G["Magnitude Buffer (gpu_batch_output)"]
        G --> H["Burst State Machine"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [opencl/burst_fft.c:4-10](), [vulkan/burst_fft.c:4-10](), [opencl/burst_fft.h:18-21]()

---

## OpenCL Backend

The OpenCL backend uses custom kernels for pre- and post-processing, with **VkFFT** (running in OpenCL mode) handling the core transform [opencl/burst_fft.c:43-46]().

### Implementation Details
*   **Kernels**: Defined in `burst_kernels_source` [opencl/burst_fft.c:50-78]().
    *   `window_multiply`: Applies a Blackman window to the complex input [opencl/burst_fft.c:51-62]().
    *   `fftshift_magnitude`: Performs a circular shift to move DC to the center and calculates $I^2 + Q^2$ [opencl/burst_fft.c:64-78]().
*   **Memory Management**: Allocates four distinct `cl_mem` buffers: `cl_input` (upload), `cl_window` (static), `cl_fft` (in-place transform), and `cl_magnitude` (download) [opencl/burst_fft.c:94-98]().
*   **Device Selection**: Prefers `CL_DEVICE_TYPE_GPU` and falls back to any available OpenCL device [opencl/burst_fft.c:118-141]().

**Sources:** [opencl/burst_fft.c:50-78](), [opencl/burst_fft.c:94-103](), [opencl/burst_fft.c:118-141]()

---

## Vulkan Backend

The Vulkan backend is optimized for low-overhead execution and is specifically tuned for shared-memory architectures like the **Raspberry Pi 5 (VideoCore VII)** [vulkan/burst_fft.c:4-10]().

### Host-Visible Coherent Memory
Unlike the OpenCL backend which uses explicit `clEnqueueWriteBuffer` calls, the Vulkan implementation uses **host-visible, coherent memory** [vulkan/burst_fft.c:57-60](). 
*   The GPU buffer is permanently mapped to a CPU pointer `g->mapped` [vulkan/burst_fft.c:60]().
*   The CPU writes windowed samples directly into this memory, and the GPU processes them in-place. This "zero-copy" approach is critical for performance on SoC-based SDR platforms [vulkan/burst_fft.c:24-26]().

### Key Entities and Functions
| Entity | Role | Location |
| :--- | :--- | :--- |
| `gpu_burst_fft_t` | Context holding `VkInstance`, `VkDevice`, and `VkFFTApplication`. | [vulkan/burst_fft.c:42-65]() |
| `find_compute_queue_family` | Probes for a dedicated compute queue to avoid graphics contention. | [vulkan/burst_fft.c:84-114]() |
| `VkFFTApplication` | The VkFFT plan configuration for batched 1D forward FFTs. | [vulkan/burst_fft.c:64]() |
| `gpu_burst_fft_process` | Orchestrates the CPU windowing and GPU FFT execution. | [opencl/burst_fft.h:41-47]() |

**Sources:** [vulkan/burst_fft.c:24-26](), [vulkan/burst_fft.c:42-65](), [vulkan/burst_fft.c:84-114]()

---

## Build Configuration

The GPU backends are mutually exclusive and are controlled via CMake options [CMakeLists.txt:122-127]().

### CMake Logic
*   `USE_OPENCL`: Enables the OpenCL backend. It is disabled by default on macOS due to deprecation and high dispatch overhead compared to the NEON SIMD path [CMakeLists.txt:114-122]().
*   `USE_VULKAN`: Enables the Vulkan backend. This requires the Vulkan SDK and `glslang` for shader compilation [CMakeLists.txt:123]().
*   **Plugin Compilation**: The selected backend is compiled into a separate shared library target named `iridium-sniffer-gpu` [CMakeLists.txt:8]().

### Cross-Platform SIMD Fallback
If no GPU is available or the plugin fails to load, the system falls back to SIMD-optimized CPU kernels:
*   **x86_64**: SSE4.2 and AVX2+FMA tiers [CMakeLists.txt:162-168]().
*   **AArch64**: NEON kernels (mandatory for ARMv8) [simd_neon.c:4-6](), [CMakeLists.txt:170-175]().

**Sources:** [CMakeLists.txt:104-127](), [CMakeLists.txt:158-178](), [simd_neon.c:4-6]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CMakeLists.txt](CMakeLists.txt)
- [test-configurations.sh](test-configurations.sh)

</details>



The `iridium-sniffer` project utilizes a modular CMake-based build system designed for high-performance cross-platform compilation. It supports multiple SDR hardware backends, SIMD instruction set dispatching, and optional GPU acceleration via a plugin architecture. The testing infrastructure provides a shell-based regression suite to ensure bit-identical DSP results across different hardware acceleration tiers.

## Build System Overview

The build system is managed by `CMakeLists.txt` and is designed to handle complex dependency trees across Linux and macOS (including Apple Silicon). It performs feature detection for CPU capabilities and available libraries to generate a `config.h` file that controls conditional compilation throughout the codebase [CMakeLists.txt:129-130]().

### Dependency Management

The project requires `Threads` and `FFTW` [CMakeLists.txt:46-48](). It also supports several optional components:

| Component | Detection Method | Feature Flag |
|:---|:---|:---|
| **ZMQ** | PkgConfig / find_library | `HAVE_ZMQ` |
| **libacars-2** | PkgConfig / find_path | `HAVE_LIBACARS` |
| **SDR Backends** | Custom Find Modules | `HAVE_ANY_SDR` |
| **GPU (OpenCL)** | find_package(OpenCL) | `USE_OPENCL` |
| **GPU (Vulkan)** | find_package(Vulkan) | `USE_VULKAN` |

### SIMD and Architecture Handling

The build system configures specific compiler flags for different CPU architectures to support the runtime-detected SIMD dispatch system [simd_kernels.h:1-10](). On x86_64, it explicitly compiles `simd_sse42.c` with `-msse4.2` and `simd_avx2.c` with `-mavx2 -mfma` [CMakeLists.txt:162-165](). For AArch64, NEON support is enabled as part of the base ISA [CMakeLists.txt:170-175]().

For details on source organization and SDR backend detection, see [CMake Build Configuration](#8.1).

**Sources:** [CMakeLists.txt:1-178](), [ARCHITECTURE.md:110-114]()

## Testing Infrastructure

Testing is centered around `test-configurations.sh`, a comprehensive regression suite that validates the DSP pipeline's integrity. The suite focuses on ensuring that optimizing the pipeline (via SIMD or GPU) does not introduce mathematical regressions.

### Validation Methodology

The test suite runs a single IQ file through multiple configurations and compares the resulting `RAW` and `IDA` output lines [test-configurations.sh:117-153]().

1.  **Bit-Identical Verification**: Uses MD5 hashing of normalized output (stripping timestamps) to ensure that `--no-simd`, `--no-gpu`, and default (accelerated) modes produce the same results [test-configurations.sh:149-152]().
2.  **Performance Benchmarking**: Records wall-clock time for each tier to measure the speedup provided by AVX2 or GPU plugins [test-configurations.sh:135-147]().
3.  **External Comparison**: If `iridium-toolkit` is found, the suite compares the internal `--parsed` output against the legacy `iridium-parser.py` to calculate recovery improvements [test-configurations.sh:180-205]().

For details on running the suite and interpreting results, see [Testing and Validation](#8.2).

**Sources:** [test-configurations.sh:1-210](), [ARCHITECTURE.md:68-70]()

## Code Entity Mapping

The following diagrams illustrate how the build system and testing tools interact with the core code entities.

### Build Configuration Flow
This diagram shows how `CMakeLists.txt` transforms environment and hardware detection into the `config.h` used by the C preprocessor.

```mermaid
graph TD
    subgraph "Build Environment"
        ENV["Environment Variables"]
        MODS["cmake/Modules/Find*.cmake"]
    end

    subgraph "CMake Logic"
        CML["CMakeLists.txt"]
        CFG_IN["config.h.in"]
    end

    subgraph "Code Entities"
        CFG_H["config.h"]
        OPTS["options.c"]
        MAIN["main.c"]
    end

    ENV --> CML
    MODS --> CML
    CML --> CFG_IN
    CFG_IN --> CFG_H
    CFG_H --> MAIN
    CFG_H --> OPTS
    
    style CFG_H stroke-dasharray: 5 5
```
**Sources:** [CMakeLists.txt:4-129](), [main.c:1-50](), [options.c:1-30]()

### Regression Testing Pipeline
This diagram maps the `test-configurations.sh` logic to the specific command-line flags and output formats it validates.

```mermaid
graph LR
    IQ["IQ File (.cf32/.ci16)"] --> SNIF["iridium-sniffer"]
    
    subgraph "Test Tiers"
        T1["Default (AVX2/GPU)"]
        T2["--no-gpu"]
        T3["--no-simd"]
        T4["--parsed"]
    end

    SNIF --> T1
    SNIF --> T2
    SNIF --> T3
    SNIF --> T4

    T1 --> OUT["test-results/"]
    T2 --> OUT
    T3 --> OUT
    T4 --> OUT

    OUT --> MD5["md5sum comparison"]
    OUT --> EXT["iridium-parser.py (External)"]
```
**Sources:** [test-configurations.sh:117-205](), [ARCHITECTURE.md:3-4]()

***

**Child Pages:**
- [CMake Build Configuration](#8.1)
- [Testing and Validation](#8.2)

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [bladerf.h](bladerf.h)
- [blocking_queue.h](blocking_queue.h)
- [cmake/Modules/FindBladeRF.cmake](cmake/Modules/FindBladeRF.cmake)
- [cmake/Modules/FindFFTW.cmake](cmake/Modules/FindFFTW.cmake)
- [cmake/Modules/FindHackRF.cmake](cmake/Modules/FindHackRF.cmake)
- [cmake/Modules/FindLiquid.cmake](cmake/Modules/FindLiquid.cmake)
- [cmake/Modules/FindSoapySDR.cmake](cmake/Modules/FindSoapySDR.cmake)
- [cmake/Modules/FindUHD.cmake](cmake/Modules/FindUHD.cmake)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)

</details>



The `iridium-sniffer` build system is managed via CMake, providing a flexible configuration layer for cross-platform support (x86_64, AArch64, macOS), SIMD optimization tiers, and a modular SDR backend architecture. It handles dependency detection for signal processing libraries (FFTW), networking (ZMQ), and protocol decoding (libacars-2), while generating feature flags into a `config.h` header.

## Build Flow and Logic

The build process follows a standard CMake pattern but includes complex logic for runtime SIMD dispatch and optional GPU plugin compilation.

### Build Configuration Overview
The project defaults to `RelWithDebInfo` to ensure high performance while maintaining debug symbols for crash analysis [CMakeLists.txt:39-43](). It enforces the C99 standard and strict function declarations [CMakeLists.txt:6-6]().

### Dependency Resolution
The build system categorizes dependencies into three tiers:
1.  **Mandatory**: `Threads` (pthreads) and `FFTW` (v3) [CMakeLists.txt:46-48]().
2.  **Optional SDR Backends**: HackRF, BladeRF, UHD, SoapySDR, SDRplay, and Sidekiq [CMakeLists.txt:51-56]().
3.  **Optional Features**: `libzmq` for toolkit-compatible output and `libacars-2` for aviation message decoding [CMakeLists.txt:75-102]().

The following diagram illustrates how CMake maps system-level libraries to internal source file compilation:

**Dependency to Source Mapping**
```mermaid
graph TD
    subgraph "System Libraries"
        LIBHACKRF["libhackrf"]
        LIBBLADERF["libbladeRF"]
        LIBUHD["UHD"]
        LIBSOAPY["SoapySDR"]
        LIBZMQ["libzmq"]
        LIBACARS["libacars-2"]
    end

    subgraph "CMake Detection Logic"
        FIND_H["FindHackRF.cmake"]
        FIND_B["FindBladeRF.cmake"]
        FIND_U["FindUHD.cmake"]
        FIND_S["FindSoapySDR.cmake"]
    end

    subgraph "Code Entities"
        H_C["hackrf.c"]
        B_C["bladerf.c"]
        U_C["usrp.c"]
        S_C["soapysdr.c"]
        Z_H["HAVE_ZMQ"]
        A_H["HAVE_LIBACARS"]
    end

    LIBHACKRF --> FIND_H --> H_C
    LIBBLADERF --> FIND_B --> B_C
    LIBUHD --> FIND_U --> U_C
    LIBSOAPY --> FIND_S --> S_C
    LIBZMQ --> Z_H
    LIBACARS --> A_H
```
Sources: [CMakeLists.txt:50-102](), [cmake/Modules/FindHackRF.cmake:1-68](), [cmake/Modules/FindUHD.cmake:1-66]()

## SIMD and Architecture Optimization

The build system employs a tiered SIMD strategy. Instead of a single "lowest common denominator" binary, it compiles multiple versions of performance-critical kernels (defined in `simd_kernels.h`) and selects them at runtime.

### Compiler Flag Dispatch
*   **x86_64/AMD64**: The system compiles `simd_sse42.c` with `-msse4.2` and `simd_avx2.c` with `-mavx2 -mfma` [CMakeLists.txt:162-165]().
*   **AArch64/ARM**: NEON is treated as part of the base ISA; `simd_neon.c` is included without special flags as `<arm_neon.h>` is unconditionally available [CMakeLists.txt:170-175]().
*   **Generic**: `simd_generic.c` provides scalar fallbacks for all platforms [CMakeLists.txt:149-149]().

Sources: [CMakeLists.txt:158-178]()

## GPU Plugin Architecture

To keep the core binary free of heavy GPU driver dependencies, acceleration for the burst detector's FFTs is built as a separate shared library: `libiridium-sniffer-gpu.so` (or `.dylib` on macOS) [CMakeLists.txt:8-20]().

### Plugin Selection Logic
The build system supports two mutually exclusive GPU backends:
1.  **OpenCL**: Detected via `FindOpenCL`. On macOS, it is disabled by default due to deprecation and performance regressions on Apple Silicon [CMakeLists.txt:105-122]().
2.  **Vulkan**: Targeted at modern embedded platforms like the Raspberry Pi 5 [CMakeLists.txt:123-123]().

**GPU Build Pipeline**
```mermaid
graph LR
    subgraph "Build Options"
        CL_OPT["USE_OPENCL"]
        VK_OPT["USE_VULKAN"]
    end

    subgraph "GPU Source Files"
        CL_SRC["opencl/burst_fft.c"]
        VK_SRC["vulkan/burst_fft.c"]
    end

    subgraph "Output Target"
        PLUGIN["libiridium-sniffer-gpu.so"]
    end

    CL_OPT -- "TRUE" --> CL_SRC --> PLUGIN
    VK_OPT -- "TRUE" --> VK_SRC --> PLUGIN
```
Sources: [CMakeLists.txt:104-128](), [CMakeLists.txt:206-235]()

## Feature Flag Generation (`config.h`)

CMake uses `configure_file` to transform `config.h.in` into `config.h` [CMakeLists.txt:129-129](). This allows the C code to use `#ifdef` guards to enable or disable features based on what was found during the `cmake ..` step.

| Macro | Source Variable | Purpose |
| :--- | :--- | :--- |
| `HAVE_ZMQ` | `LIBZMQ_FOUND` | Enables ZeroMQ PUB/SUB output [CMakeLists.txt:75-88]() |
| `HAVE_LIBACARS` | `LIBACARS_FOUND` | Enables advanced ACARS/ADS-C parsing [CMakeLists.txt:90-102]() |
| `GPU_PLUGIN_NAME` | `GPU_PLUGIN_NAME` | String literal for `dlopen()` in `burst_detect.c` [CMakeLists.txt:8-20]() |
| `HAVE_HACKRF` | `LIBHACKRF_FOUND` | Compiles HackRF SDR support [CMakeLists.txt:181-184]() |
| `HAVE_UHD` | `UHD_FOUND` | Compiles USRP/UHD SDR support [CMakeLists.txt:189-192]() |

Sources: [CMakeLists.txt:129-204]()

## Source File Organization

The `SOURCES` list in `CMakeLists.txt` defines the core pipeline components. 

*   **Core Logic**: `main.c`, `options.c`, `burst_detect.c`, `burst_downmix.c`, `qpsk_demod.c` [CMakeLists.txt:135-139]().
*   **Decoders**: `frame_decode.c`, `ida_decode.c`, `sbd_acars.c` [CMakeLists.txt:142-147]().
*   **Infrastructure**: `web_map.c`, `gsmtap.c`, `vita49.c`, `cJSON.c` [CMakeLists.txt:144-152]().

### SDR Backend Inclusion
SDR-specific source files are appended to the `SOURCES` list only if their respective libraries are found:
*   `hackrf.c` [CMakeLists.txt:182]()
*   `bladerf.c` [CMakeLists.txt:186]()
*   `usrp.c` [CMakeLists.txt:190]()
*   `soapysdr.c` [CMakeLists.txt:194]()
*   `sdrplay.c` [CMakeLists.txt:198]()
*   `sidekiq.c` [CMakeLists.txt:202]()

Sources: [CMakeLists.txt:134-204]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CMakeLists.txt](CMakeLists.txt)
- [test-configurations.sh](test-configurations.sh)

</details>



Testing `iridium-sniffer` involves verifying the integrity of the DSP pipeline across various hardware acceleration tiers. Because the system supports multiple SIMD implementations (Scalar, SSE4.2, AVX2, NEON) and GPU offloading (OpenCL, Vulkan), it is critical to ensure that mathematical optimizations do not introduce regressions or bit-level discrepancies in the demodulated output.

## Regression Suite: `test-configurations.sh`

The primary tool for validation is the `test-configurations.sh` shell script [test-configurations.sh:1-228](). This script automates the execution of the sniffer against a known IQ file using different execution paths and compares the resulting data.

### Comparison Methodology

The suite validates the pipeline using two primary metrics:
1.  **Bit-Identical Consistency**: It verifies that the `RAW` output remains consistent regardless of whether SIMD or GPU acceleration is used [test-configurations.sh:149-152]().
2.  **Decoder Parity**: It compares the built-in `--parsed` IDA output against the legacy `iridium-toolkit` reference parser [test-configurations.sh:181-205]().

### Test IQ Requirements
To run the suite, a recorded IQ file is required. The script auto-detects formats based on file extensions:
*   `.cf32`, `.fc32`, `.cfile`: Complex Float 32-bit [test-configurations.sh:39-39]().
*   `.ci16`, `.cs16`, `.sc16`: Complex Integer 16-bit [test-configurations.sh:40-40]().
*   `.ci8`, `.cs8`, `.sc8`: Complex Integer 8-bit [test-configurations.sh:41-41]().

### Execution Flow

The script follows a structured execution path to build a comparison matrix:

1.  **Environment Detection**: Probes for CPU features (AVX2) and GPU plugin availability [test-configurations.sh:82-97]().
2.  **Execution Tiers**:
    *   **Default**: Uses the best available hardware acceleration (e.g., AVX2 + GPU) [test-configurations.sh:159-160]().
    *   **No-GPU**: Forces the FFTs to run on the CPU while keeping SIMD active [test-configurations.sh:163-165]().
    *   **No-SIMD**: Forces the use of the `simd_generic.c` scalar fallback [test-configurations.sh:168-170]().
    *   **Baseline**: Disables all acceleration to provide a pure reference output [test-configurations.sh:173-175]().
3.  **Data Normalization**: Before hashing, the script strips timestamps from the output to ensure that minor timing variations in the `output_thread` do not invalidate the comparison [test-configurations.sh:149-150]().

**Data Flow for Validation**

```mermaid
graph TD
    subgraph "Input Space"
        IQ["IQ File (.cf32/.ci16/.ci8)"]
    end

    subgraph "Execution Tiers"
        T1["Default (AVX2/NEON + GPU)"]
        T2["CPU Only (--no-gpu)"]
        T3["Scalar Only (--no-simd)"]
    end

    subgraph "Processing Logic"
        SIMD["simd_generic.c"]
        GPU["libiridium-sniffer-gpu.so"]
    end

    IQ --> T1
    IQ --> T2
    IQ --> T3

    T1 --> GPU
    T2 --> SIMD
    T3 --> SIMD

    subgraph "Validation Space"
        MD5["MD5 Hash (Stripped)"]
        Toolkit["iridium-parser.py Comparison"]
        Stats["ok_avg Accuracy Check"]
    end

    T1 & T2 & T3 --> MD5
    T1 --> Toolkit
    T1 & T2 & T3 --> Stats
```
*Sources: [test-configurations.sh:117-153](), [ARCHITECTURE.md:88-114]()*

## SIMD Tier Verification

The sniffer uses a runtime dispatch system in `simd_generic.c` [simd_generic.c:149-152](). Testing ensures that the specific kernels implemented in `simd_sse42.c`, `simd_avx2.c`, and `simd_neon.c` produce results equivalent to the generic C implementation.

### Key SIMD Kernels Validated
*   `simd_convert_i8_cf`: Integer to Float conversion [simd_kernels.h:110-220]().
*   `simd_window_cf`: Blackman window application [simd_kernels.h:110-220]().
*   `simd_fftshift_mag`: FFT output reordering and magnitude calculation [simd_kernels.h:110-220]().
*   `simd_baseline_update`: Adaptive noise floor maintenance [simd_kernels.h:110-220]().

**Code Entity Association: SIMD Dispatch**

```mermaid
graph LR
    subgraph "Natural Language"
        A["Feature Detection"]
        B["Kernel Execution"]
        C["Fallback"]
    end

    subgraph "Code Entities"
        D["simd_init()"]
        E["simd_dispatch_t"]
        F["simd_generic.c"]
        G["simd_avx2.c"]
        H["simd_sse42.c"]
        I["simd_neon.c"]
    end

    A --- D
    B --- E
    C --- F

    D --> E
    E --> G
    E --> H
    E --> I
    E --> F
```
*Sources: [CMakeLists.txt:158-178](), [simd_generic.c:149-152](), [ARCHITECTURE.md:110-114]()*

## Internal vs. External Parsing

A critical part of validation is the `--parsed` mode [options.c:1-839](). This mode activates the internal `ida_decode.c` and `frame_decode.c` logic.

The test suite compares the sniffer's internal IDA reassembly against the external `iridium-toolkit`. The sniffer typically shows a higher success rate (IDA count) because it utilizes:
1.  **Chase Decoding**: Soft-decision BCH error correction [ida_decode.c:63-63]().
2.  **Gardner Timing Recovery**: Superior symbol synchronization compared to simple sampling [qpsk_demod.c:97-97]().

### Success Metrics
The `test-configurations.sh` script reports the `ok_avg` rate [test-configurations.sh:142-143](), which is the percentage of bursts that successfully passed Unique Word (UW) verification and CRC checks. This is extracted from the `stats_thread` output in `main.c` [main.c:85-86]().

| Metric | Source | Description |
| :--- | :--- | :--- |
| **RAW Count** | `frame_output.c` | Total raw frames demodulated. |
| **IDA Count** | `ida_decode.c` | Successfully reassembled IDA L-Band frames. |
| **ok_avg** | `stats_thread` | Percentage of bursts with valid UW/CRC. |
| **MD5** | `test-configurations.sh` | Checksum of output (excluding timestamps). |

*Sources: [test-configurations.sh:137-152](), [ARCHITECTURE.md:98-100](), [main.c:85-86]()*

## Running the Suite

To validate a build, execute the following from the root directory:

```bash
# Set parameters for the specific IQ recording
export SAMPLE_RATE=10000000
export CENTER_FREQ=1622000000

# Run the test suite
./test-configurations.sh path/to/capture.ci8
```

The script will create a directory named `test-results-YYYYMMDD-HHMMSS/` containing the logs and MD5 hashes for every configuration tier [test-configurations.sh:60-62]().

*Sources: [test-configurations.sh:5-26](), [test-configurations.sh:60-62]()*

---

# Page: Glossary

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