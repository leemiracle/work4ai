<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 4 SDR Backends and Input Sources · fetched 2026-11-16 -->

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

