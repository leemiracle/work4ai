<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 4 Signal Processing Details · fetched 2026-11-16 -->

# Signal Processing Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/test-results/short_hackrf.md](docs/test-results/short_hackrf.md)
- [docs/test-results/short_rtl-sdr.md](docs/test-results/short_rtl-sdr.md)
- [include/lora/utilities.h](include/lora/utilities.h)
- [lib/decoder_impl.cc](lib/decoder_impl.cc)
- [lib/decoder_impl.h](lib/decoder_impl.h)
- [lib/tables.h](lib/tables.h)

</details>



## Purpose and Scope

This page provides technical documentation of the signal processing algorithms and data structures used in gr-lora for LoRa PHY decoding. It covers the mathematical foundations, chirp generation, core processing algorithms, and optimization techniques employed in the decoder implementation.

For information about the complete demodulation state machine and synchronization stages, see [Demodulation Pipeline](#4.1). For details on the error correction and data transformation stages, see [Whitening and Forward Error Correction](#4.2). For parameter configuration and system tuning, see [LoRa Parameters and Configuration](#4.3).

## LoRa Chirp Fundamentals

### Chirp Generation

LoRa modulation uses linear frequency-modulated chirps spanning the configured bandwidth. The `decoder_impl` generates ideal reference chirps during initialization for correlation and demodulation operations.

**Chirp Generation Flow**

```mermaid
graph LR
    PARAMS["Parameters<br/>d_bw, d_sf, d_samples_per_symbol"]
    BUILD["build_ideal_chirps()"]
    UP["d_upchirp<br/>vector&lt;gr_complex&gt;"]
    DOWN["d_downchirp<br/>vector&lt;gr_complex&gt;"]
    IFREQ_UP["d_upchirp_ifreq<br/>Instantaneous Frequency"]
    IFREQ_DOWN["d_downchirp_ifreq<br/>Instantaneous Frequency"]
    
    PARAMS --> BUILD
    BUILD --> UP
    BUILD --> DOWN
    BUILD --> IFREQ_UP
    BUILD --> IFREQ_DOWN
```

The chirp generation follows the standard linear chirp formula:

$$s(t) = e^{j2\pi(f_0 t + \frac{T}{2} t^2)}$$

where:
- `T = -0.5 * d_bw * d_symbols_per_second` (chirp rate)
- `f0 = d_bw / 2.0` (starting frequency offset)
- `t = d_dt * i` (time at sample i)

Sources: [lib/decoder_impl.cc:141-175]()

### Key Chirp Data Structures

| Variable | Type | Description | Size |
|----------|------|-------------|------|
| `d_upchirp` | `std::vector<gr_complex>` | Ideal upward chirp samples | `d_samples_per_symbol` |
| `d_downchirp` | `std::vector<gr_complex>` | Ideal downward chirp samples | `d_samples_per_symbol` |
| `d_upchirp_ifreq` | `std::vector<float>` | Instantaneous frequency of upchirp | `d_samples_per_symbol` |
| `d_downchirp_ifreq` | `std::vector<float>` | Instantaneous frequency of downchirp | `d_samples_per_symbol` |
| `d_upchirp_ifreq_v` | `std::vector<float>` | Extended upchirp ifreq for fine sync | `d_samples_per_symbol * 3` |

Sources: [lib/decoder_impl.h:73-78]()

### Instantaneous Frequency Calculation

The `instantaneous_frequency()` method computes the phase derivative between consecutive samples:

```mermaid
graph LR
    IN["Input<br/>gr_complex samples[N]"]
    PHASE["Calculate phase<br/>std::arg(sample)"]
    UNWRAP["Phase unwrapping<br/>±2π correction"]
    DIFF["Phase difference<br/>iphase[i] - iphase[i-1]"]
    OUT["Output<br/>float ifreq[N-1]"]
    
    IN --> PHASE
    PHASE --> UNWRAP
    UNWRAP --> DIFF
    DIFF --> OUT
```

The phase unwrapping prevents discontinuities at the ±π boundaries:

```
while ((iphase_2 - iphase_1) >  M_PI) iphase_2 -= 2.0f*M_PI;
while ((iphase_2 - iphase_1) < -M_PI) iphase_2 += 2.0f*M_PI;
```

Sources: [lib/decoder_impl.cc:224-244]()

## Signal Processing Pipeline Overview

### Core Processing Stages

```mermaid
graph TB
    INPUT["Complex IQ Samples<br/>d_samples_per_symbol"]
    
    subgraph DETECT["Detection Stage"]
        AUTOCORR["detect_preamble_autocorr()"]
        ENERGY["Power calculation<br/>d_pwr_queue"]
    end
    
    subgraph SYNC["Synchronization"]
        UPCHIRP["detect_upchirp()<br/>sliding correlation"]
        FINE["fine_sync()<br/>drift correction"]
    end
    
    subgraph DEMOD["Demodulation"]
        IFREQ["instantaneous_frequency()"]
        GRADIENT["max_frequency_gradient_idx()"]
        GRAY["Gray decode<br/>bin_idx ^ (bin_idx >> 1)"]
    end
    
    subgraph DECODE["Decoding"]
        DEINT["deinterleave()"]
        DESHUFFLE["deshuffle()"]
        DEWHITEN["dewhiten()"]
        FEC["hamming_decode()"]
    end
    
    INPUT --> DETECT
    DETECT --> SYNC
    SYNC --> DEMOD
    DEMOD --> DECODE
    DECODE --> OUTPUT["Decoded Bytes<br/>d_decoded"]
```

Sources: [lib/decoder_impl.cc:740-891](), [lib/decoder_impl.h:40-48]()

### Symbol-Level Processing Parameters

The decoder operates on fixed-size symbol windows derived from the spreading factor:

| Parameter | Formula | Description |
|-----------|---------|-------------|
| `d_samples_per_symbol` | `d_samples_per_second / d_symbols_per_second` | Samples in one chirp symbol |
| `d_number_of_bins` | `1 << d_sf` | FFT bins / symbol value range |
| `d_number_of_bins_hdr` | `1 << (d_sf - 2)` | Header bins (reduced rate) |
| `d_decim_factor` | `d_samples_per_symbol / d_number_of_bins` | Decimation for frequency averaging |
| `d_bits_per_symbol` | `d_sf` (nominal) | Information bits per symbol |

Sources: [lib/decoder_impl.cc:79-87]()

## Correlation Algorithms

### Cross-Correlation Methods

The decoder implements multiple correlation techniques optimized for different stages:

**Correlation Method Mapping**

```mermaid
graph TB
    METHODS["Correlation Methods"]
    
    METHODS --> AUTOCORR["detect_preamble_autocorr()<br/>Schmidl-Cox autocorrelation<br/>Used: DETECT state"]
    METHODS --> IFREQ_NORM["cross_correlate_ifreq()<br/>Normalized ifreq correlation<br/>Used: downchirp detection"]
    METHODS --> IFREQ_FAST["cross_correlate_ifreq_fast()<br/>VOLK dot product<br/>Used: fine sync, upchirp"]
    METHODS --> COMPLEX["cross_correlate_fast()<br/>Complex conjugate dot<br/>Used: general correlation"]
    
    AUTOCORR --> VOLK1["volk_32fc_x2_conjugate_dot_prod_32fc"]
    IFREQ_FAST --> VOLK2["volk_32f_x2_dot_prod_32f"]
    COMPLEX --> VOLK3["volk_32fc_x2_conjugate_dot_prod_32fc"]
```

Sources: [lib/decoder_impl.cc:259-298](), [lib/decoder_impl.h:128-253]()

### Preamble Detection Algorithm

The `detect_preamble_autocorr()` method uses Schmidl-Cox autocorrelation to detect repeated preamble chirps:

```
autocorr = |dot_product(chirp1, chirp2)| / sqrt(energy1 * energy2)
```

The method returns a correlation coefficient in [0, 1]. Detection occurs when `autocorr >= 0.90`.

Key implementation details:
- Uses VOLK for vectorized magnitude-squared and dot product calculations
- Maintains a circular buffer `d_pwr_queue` for SNR estimation
- Sets energy threshold `d_energy_threshold` for implicit header mode termination

Sources: [lib/decoder_impl.cc:340-366]()

### Fine Synchronization

The `fine_sync()` method performs sub-sample timing correction by searching for the best correlation lag:

```mermaid
graph LR
    INPUT["Symbol samples<br/>bin_idx from coarse demod"]
    SEARCH["Search space<br/>±search_space samples"]
    CORRELATE["Cross-correlate<br/>with d_upchirp_ifreq_v"]
    MAX["Find max correlation<br/>lag value"]
    APPLY["Set d_fine_sync<br/>correction offset"]
    
    INPUT --> SEARCH
    SEARCH --> CORRELATE
    CORRELATE --> MAX
    MAX --> APPLY
```

The correction is applied by consuming `d_samples_per_symbol + d_fine_sync` samples instead of just `d_samples_per_symbol`.

Sources: [lib/decoder_impl.cc:300-338]()

## Symbol Demodulation Techniques

### Frequency Gradient Method

The primary demodulation method is `max_frequency_gradient_idx()`, which analyzes the instantaneous frequency to locate symbol boundaries:

**Frequency Gradient Demodulation Process**

```mermaid
graph TB
    SAMPLES["Input symbol<br/>gr_complex[d_samples_per_symbol]"]
    IFREQ["instantaneous_frequency()<br/>float ifreq[d_samples_per_symbol]"]
    DECIM["Average into bins<br/>ifreq_avg[d_number_of_bins]"]
    GRADIENT["Find max gradient<br/>gradient = ifreq_avg[i-1] - ifreq_avg[i]"]
    WRAP["Wrap to bin index<br/>(d_number_of_bins - max_index) % d_number_of_bins"]
    OUTPUT["Symbol value<br/>bin_idx"]
    
    SAMPLES --> IFREQ
    IFREQ --> DECIM
    DECIM --> GRADIENT
    GRADIENT --> WRAP
    WRAP --> OUTPUT
```

The algorithm averages `d_decim_factor` frequency samples per bin, then identifies the bin with the steepest negative frequency transition, which corresponds to the symbol's frequency offset.

Sources: [lib/decoder_impl.cc:466-491]()

### Alternative FFT Method

The `get_shift_fft()` method provides an FFT-based demodulation approach:

1. Multiply received symbol with ideal downchirp: `d_mult_hf[i] = samples[i] * d_downchirp[i]`
2. Perform FFT: `fft_execute(d_q)`
3. Decimate FFT output to `d_number_of_bins`
4. Find argmax of magnitude spectrum

This method is currently unused due to CFO sensitivity issues noted in the code comments.

Sources: [lib/decoder_impl.cc:430-464]()

### Gray Decoding

After obtaining the bin index, the symbol is Gray-decoded:

```c++
const uint32_t word = bin_idx ^ (bin_idx >> 1u);
```

For header symbols (reduced rate), the bin index is first downscaled:

```c++
bin_idx = std::lround(bin_idx / 4.0f) % d_number_of_bins_hdr;
```

Sources: [lib/decoder_impl.cc:493-517]()

## Deinterleaving Algorithm

### Diagonal Deinterleaving

The `deinterleave()` method reverses the transmitter's diagonal interleaving by rotating each word and extracting column bits:

**Deinterleave Matrix Operation**

```mermaid
graph TB
    INPUT["d_words<br/>vector&lt;uint32_t&gt;<br/>4+CR symbols"]
    ROTATE["Rotate left by position<br/>rotl(d_words[i], i, ppm)"]
    EXTRACT["Extract bit columns<br/>bits -> bytes"]
    OUTPUT["d_demodulated<br/>vector&lt;uint8_t&gt;<br/>ppm bytes"]
    
    INPUT --> ROTATE
    ROTATE --> EXTRACT
    EXTRACT --> OUTPUT
    
    note["ppm = SF or SF-2<br/>(header vs payload)"]
```

The rotation aligns diagonal bits into vertical columns, which are then extracted as bytes:

```c++
for (uint32_t i = 0u; i < bits_per_word; i++) {
    const uint32_t word = gr::lora::rotl(d_words[i], i, ppm);
    for (uint32_t j = (1u << offset_start), x = offset_start; j; j >>= 1u, x--) {
        words_deinterleaved[x] |= !!(word & j) << i;
    }
}
```

Sources: [lib/decoder_impl.cc:535-565]()

## Data Transformation Pipeline

### Processing Stage Data Structures

```mermaid
graph LR
    WORDS["d_words<br/>vector&lt;uint32_t&gt;<br/>Demodulated symbols"]
    DEMOD["d_demodulated<br/>vector&lt;uint8_t&gt;<br/>Deinterleaved bytes"]
    DESHUFFLE["d_words_deshuffled<br/>vector&lt;uint8_t&gt;<br/>Deshuffled bytes"]
    DEWHITEN["d_words_dewhitened<br/>vector&lt;uint8_t&gt;<br/>Dewhitened bytes"]
    DECODED["d_decoded<br/>vector&lt;uint8_t&gt;<br/>FEC decoded bytes"]
    
    WORDS -->|"deinterleave()"| DEMOD
    DEMOD -->|"deshuffle()"| DESHUFFLE
    DESHUFFLE -->|"dewhiten()"| DEWHITEN
    DEWHITEN -->|"hamming_decode()"| DECODED
```

Sources: [lib/decoder_impl.h:106-110]()

### Deshuffling Pattern

The `deshuffle()` method applies a fixed bit permutation pattern:

```c++
static const uint8_t shuffle_pattern[] = {5, 0, 1, 2, 4, 3, 6, 7};
```

This reorders bits within each byte according to the LoRa specification.

Sources: [lib/decoder_impl.cc:567-637]()

### Whitening Sequences

The `dewhiten()` method XORs data with pseudo-random sequences from `tables.h`:

| Sequence | Usage | Length |
|----------|-------|--------|
| `prng_header` | Header dewhitening | 13 bytes (all zeros) |
| `prng_payload_cr56` | CR 4/5, 4/6 payload | 512 bytes |
| `prng_payload_cr78` | CR 4/7, 4/8 payload | 512 bytes |

Sources: [lib/decoder_impl.cc:639-652](), [lib/tables.h:30-44]()

## Forward Error Correction

### Hamming Decoder Selection

The `hamming_decode()` method selects the appropriate FEC decoder based on coding rate:

```mermaid
graph TB
    CR["d_phdr.cr<br/>Coding Rate"]
    
    CR -->|"CR = 3 or 4"| HAMMING84["Hamming(8,4) / Hamming(7,4)<br/>fec_decode(d_h48_fec)<br/>liquid-dsp FEC"]
    CR -->|"CR = 1 or 2"| EXTRACT["Hamming(5,4) / Hamming(6,4)<br/>extract_data_only()<br/>No error correction"]
    
    HAMMING84 --> SWAP["swap_nibbles()<br/>Reorder nibbles"]
    EXTRACT --> DIRECT["Direct output"]
    
    SWAP --> OUT["d_decoded"]
    DIRECT --> OUT
```

Sources: [lib/decoder_impl.cc:654-676]()

### Liquid-DSP FEC Integration

For CR 4/7 and CR 4/8, the decoder uses liquid-dsp's Hamming(8,4) FEC:

- FEC object: `d_h48_fec` created with `fec_create(LIQUID_FEC_HAMMING84, NULL)`
- Decoding: `fec_decode(d_h48_fec, n, &d_words_dewhitened[0], decoded)`
- Post-processing: `swap_nibbles()` to correct nibble ordering

Sources: [lib/decoder_impl.cc:116-118](), [lib/decoder_impl.cc:656-665]()

### Data-Only Extraction

For CR 4/5 and CR 4/6, the `extract_data_only()` method extracts data bits without error correction:

```c++
static const uint8_t data_indices[4] = {1, 2, 3, 5};
```

This selects bits at positions 1, 2, 3, and 5 from each byte, discarding parity bits. Parity errors are detected but not corrected.

Sources: [lib/decoder_impl.cc:693-706](), [include/lora/utilities.h:209-216]()

## Optimization Techniques

### VOLK Vectorization

The decoder extensively uses VOLK (Vector-Optimized Library of Kernels) for SIMD acceleration:

| VOLK Function | Usage | Location |
|--------------|-------|----------|
| `volk_32fc_x2_conjugate_dot_prod_32fc` | Complex dot product for correlation | `detect_preamble_autocorr()`, `cross_correlate_fast()` |
| `volk_32fc_magnitude_squared_32f` | Energy calculation | `detect_preamble_autocorr()`, `determine_energy()` |
| `volk_32f_accumulator_s32f` | Sum of float arrays | Energy accumulation, ifreq averaging |
| `volk_32f_x2_dot_prod_32f` | Real-valued dot product | `cross_correlate_ifreq_fast()` |
| `volk_32fc_x2_multiply_32fc` | Complex multiplication | `experimental_determine_cfo()` |

Sources: [lib/decoder_impl.cc:261-262](), [lib/decoder_impl.cc:350-354](), [lib/decoder_impl.cc:371-372](), [lib/decoder_impl.cc:475](), [lib/decoder_impl.cc:734]()

### Liquid-DSP FFT Plans

FFT operations use liquid-dsp's optimized FFT plans:

```c++
d_q  = fft_create_plan(d_samples_per_symbol, &d_mult_hf[0], &d_fft[0], LIQUID_FFT_FORWARD, 0);
d_qr = fft_create_plan(d_number_of_bins, &d_tmp[0], &d_mult_hf[0], LIQUID_FFT_BACKWARD, 0);
```

Plans are created once during initialization and reused for all FFT operations.

Sources: [lib/decoder_impl.cc:109-113]()

### Memory Pre-allocation

All major data structures are pre-allocated to avoid runtime allocations:

```c++
d_fft.resize(d_samples_per_symbol);
d_mult_hf.resize(d_samples_per_symbol);
d_tmp.resize(d_number_of_bins);
```

This ensures deterministic memory usage and eliminates allocation overhead during processing.

Sources: [lib/decoder_impl.cc:109-111]()

## Utility Functions

### Bit Manipulation Helpers

The `utilities.h` header provides essential bit manipulation functions:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `rotl(bits, count, size)` | Rotate bits left | Deinterleaving |
| `select_bits(data, indices, n)` | Extract specific bit positions | FEC data extraction |
| `swap_nibbles(array, length)` | Swap high/low nibbles | Post-FEC processing |
| `pack_nibble(a,b,c,d)` | Pack 4 bits into nibble | Parity calculation |
| `to_bin(v, bitwidth)` | Binary string representation | Debug output |

Sources: [include/lora/utilities.h:96-278]()

### Gray Code Operations

The Gray code conversion is handled inline:

```c++
// Gray decode
const uint32_t word = bin_idx ^ (bin_idx >> 1u);
```

This converts the bin index from Gray code to binary representation, which is the actual symbol value.

Sources: [lib/decoder_impl.cc:512]()

### Debug Output Functions

When compiled with `GRLORA_DEBUG`, the decoder provides extensive debug output:

- `samples_to_file()`: Writes complex samples to binary files
- `samples_debug()`: Writes to debug stream with markers
- `values_to_file()`: Writes binary representations to text files
- `print_vector_bin()`, `print_vector_hex()`: Formatted vector output

Sources: [lib/decoder_impl.cc:177-222](), [include/lora/utilities.h:154-368]()

---

