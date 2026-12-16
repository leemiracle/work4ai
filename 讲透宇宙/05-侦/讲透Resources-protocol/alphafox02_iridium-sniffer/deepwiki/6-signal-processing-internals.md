<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 6 Signal Processing Internals · fetched 2026-11-16 -->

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

