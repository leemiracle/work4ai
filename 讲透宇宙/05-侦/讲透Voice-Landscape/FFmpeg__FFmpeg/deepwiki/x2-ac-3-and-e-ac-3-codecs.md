<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page AC-3 and E-AC-3 Codecs · fetched 2026-12-09 -->

# AC-3 and E-AC-3 Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/ac3dec.c](libavcodec/ac3dec.c)
- [libavcodec/ac3dec_data.c](libavcodec/ac3dec_data.c)
- [libavcodec/ac3dec_data.h](libavcodec/ac3dec_data.h)
- [libavcodec/ac3dec_fixed.c](libavcodec/ac3dec_fixed.c)
- [libavcodec/ac3enc.c](libavcodec/ac3enc.c)
- [libavcodec/ac3enc.h](libavcodec/ac3enc.h)
- [libavcodec/ac3enc_fixed.c](libavcodec/ac3enc_fixed.c)
- [libavcodec/ac3enc_float.c](libavcodec/ac3enc_float.c)
- [libavcodec/ac3enc_template.c](libavcodec/ac3enc_template.c)
- [libavcodec/ac3tab.c](libavcodec/ac3tab.c)
- [libavcodec/ac3tab.h](libavcodec/ac3tab.h)
- [libavcodec/eac3enc.c](libavcodec/eac3enc.c)
- [libavcodec/x86/me_cmp.asm](libavcodec/x86/me_cmp.asm)
- [libavcodec/x86/me_cmp_init.c](libavcodec/x86/me_cmp_init.c)
- [tests/fate/ac3.mak](tests/fate/ac3.mak)
- [tests/ref/fate/ac3-fixed-dexp24](tests/ref/fate/ac3-fixed-dexp24)
- [tests/ref/fate/ac3-fixed-encode-2](tests/ref/fate/ac3-fixed-encode-2)
- [tests/ref/fate/ac3-fixed-encode-3](tests/ref/fate/ac3-fixed-encode-3)
- [tests/ref/fate/shortest](tests/ref/fate/shortest)

</details>



The AC-3 (Dolby Digital) and E-AC-3 (Dolby Digital Plus) codecs implement the audio compression and decompression functions adhering to ATSC A/52 and A/52B standards. These codecs support both fixed- and floating-point implementations within FFmpeg to optimally balance performance and accuracy across various platforms.

This page offers an in-depth technical exploration of their implementations, focusing on bit allocation strategies, exponent and mantissa quantization, and the coexistence of fixed- and floating-point processing paths. The E-AC-3 extensions are highlighted with their advanced features and integration.

---

## Encoder Architecture

### AC3EncodeContext Overview

The encoder’s internal state and all runtime data are maintained in the `AC3EncodeContext` structure. This struct encapsulates:

- **Encoding Options:** Parameters configured via `AC3EncOptions` for metadata, bitstream modes, downmix preferences, and Dolby-specific flags.
- **Per-Block Information:** Each audio block’s MDCT coefficients, exponents, masks, quantized mantissas, and coupling status gathered in `AC3Block`.
- **DSP and Transform Contexts:** Includes fixed-point or floating DSP contexts (`fdsp`), audio DSP (`adsp`), and MDCT transform handles (`AVTXContext`, `tx_fn`).
- **Bit Allocation and Quantization State:** Tracks bit usage, exponent groups, mantissa quantization pointers and counters (e.g., through `AC3Mant`).
- **Channel Coupling and Rematrixing:** Structures and flags to manage inter-channel redundancy reduction.
- **Flags:** For example, `fixed_point` distinguishes fixed- vs floating-point encoding execution.

All details for `AC3EncodeContext` and related types are declared in `libavcodec/ac3enc.h` [libavcodec/ac3enc.h:159-278]().

---

### Key Data Structures

| Structure          | Purpose                                                        | Location                            |
|--------------------|----------------------------------------------------------------|-----------------------------------|
| `AC3EncodeContext` | Main encoder context with options, blocks, DSP, and state      | [libavcodec/ac3enc.h:159-278]()   |
| `AC3Block`         | Per audio block data: MDCT coefficients, exponents, mantissas | [libavcodec/ac3enc.h:129-152]()   |
| `AC3Mant`          | Tracks mantissa pointers and counts for bap=1,2,4 quant levels | [libavcodec/ac3enc.c:57-60]()     |
| `AC3EncOptions`    | Encoder metadata and bitstream options                         | [libavcodec/ac3enc.h:94-124]()    |

Sources: [libavcodec/ac3enc.h:94-278](), [libavcodec/ac3enc.c:57-60]()

---

### Encoding Data Flow

The encoding pipeline transforms time-domain PCM samples to compressed bitstream data via the following stages:

```mermaid
graph TD
    "InputPCM[Input PCM Audio Samples]" --> "apply_mdct()"
    "apply_mdct()" --> "AC3Block.mdct_coef[Frequency Domain Coefficients]"

    subgraph BlockProcessing["Per-Block Processing"]
        "AC3Block.mdct_coef" --> "apply_channel_coupling()"
        "apply_channel_coupling()" --> "compute_exponents()"
        "compute_exponents()" --> "bit_allocation()"
    end

    "bit_allocation()" --> "quantize_mantissas()"
    "quantize_mantissas()" --> "write_bitstream()"
    "write_bitstream()" --> "EncodedBitstream[PutBitContext Bitstream]"

    style "AC3Block.mdct_coef" stroke-dasharray: 5 5
```

- `apply_mdct()`: Applies KBD window and MDCT transform on input samples, producing frequency-domain coefficients [libavcodec/ac3enc_template.c:56-86]().
- `apply_channel_coupling()`: Performs coupling and rematrixing to exploit inter-channel redundancy and reduce bitrate [libavcodec/ac3enc_template.c:92-174]().
- `compute_exponents()`: Calculates scale factors and exponent groups for quantization.
- `bit_allocation()`: Determines bit distribution per frequency band based on psychoacoustic models.
- `quantize_mantissas()`: Converts floating/fixed-point coefficients into quantized integer mantissas using bit allocation pointers (`bap`).
- `write_bitstream()`: Packs quantized data and header info into the output bitstream with `PutBitContext` [libavcodec/eac3enc.c:133-190]().

Sources: [libavcodec/ac3enc.c:56-86](), [libavcodec/ac3enc_template.c:56-174](), [libavcodec/ac3enc.h:129-152](), [libavcodec/eac3enc.c:133-190]()

---

### Fixed-Point and Floating-Point Encoders

FFmpeg employs a dual implementation method via compile-time template expansion with two main variants:

- **Floating-Point Encoder:** Uses `float` types (`SampleType`, `CoefType`) and floating DSP (`AVFloatDSPContext`). Registered as `ff_ac3_encoder` in `libavcodec/ac3enc_float.c` with sample format `AV_SAMPLE_FMT_FLTP` [libavcodec/ac3enc_float.c:41-86]().
- **Fixed-Point Encoder:** Uses 32-bit integer types and fixed DSP (`AVFixedDSPContext`), registered as `ff_ac3_fixed_encoder` with `AV_SAMPLE_FMT_S16P` [libavcodec/ac3enc_fixed.c:50-129]().
- The shared logic, including bit allocation, exponent coding, and quantization, is implemented in `ac3enc_template.c`, which is included with macro renaming to produce both variants [libavcodec/ac3enc_template.c:25-174]().

This architecture ensures high performance on architectures lacking FPUs, while allowing high-fidelity encoding on float-capable platforms.

Sources: [libavcodec/ac3enc_float.c:41-86](), [libavcodec/ac3enc_fixed.c:50-129](), [libavcodec/ac3enc_template.c:25-174]()

---

## Decoder Architecture

### AC3DecodeContext Overview

The decoder maintains the `AC3DecodeContext` struct, containing:

- **Bitstream Parameters:** Frame info, sample rate, bit rate, channel mode, number of blocks, etc.
- **Buffers:** Storage for frequency-domain coefficients, exponents, PSD, masking curves.
- **DSP Contexts:** Fixed-point or floating-point DSP via `fdsp` pointers and IMDCT transforms (`tx_128`, `tx_256`).
- **Downmix and Channel Layout:** Downmix filters and layout descriptors for output channel remapping.
- **Metadata and Flags:** Compression indicators, Dolby surround modes, and bitstream extensions.

The structure is defined in `libavcodec/ac3dec.h` [libavcodec/ac3dec.h:72-200]().

Sources: [libavcodec/ac3dec.h:72-200]()

---

### Decoding Data Flow

Decoding progresses through these main stages:

```mermaid
graph LR
    subgraph BitstreamParsing["Bitstream Parsing"]
        "Bitstream" --> "parse_frame_header()"
        "parse_frame_header()" --> "AC3HeaderInfo"
    end

    subgraph SpectralReconstruction["Spectral Reconstruction"]
        "AC3HeaderInfo" --> "decode_exponents()"
        "decode_exponents()" --> "PowerSpectralDensity[Buffers psd]"
        "PowerSpectralDensity" --> "ff_ac3_bit_alloc_calc_mask()"
    end

    subgraph Synthesis["Synthesis and Output"]
        "ff_ac3_bit_alloc_calc_mask()" --> "dequantize_mantissas()"
        "dequantize_mantissas()" --> "IMDCT[IMDCT Transform]"
        "IMDCT" --> "OutputAudio[Decoded PCM Samples]"
    end
```

- `parse_frame_header()`: Extracts bitstream parameters using `ff_ac3_parse_header()` [libavcodec/ac3dec.c:170-200]().
- `decode_exponents()`: Recovers scale factor exponents, grouped for compact representation.
- `ff_ac3_bit_alloc_calc_mask()`: Computes masking curves for psychoacoustic masking.
- `dequantize_mantissas()`: Converts quantized mantissas back to spectral coefficients.
- `IMDCT`: Converts frequency domain data back to time domain PCM samples using `av_tx_init()` handles [libavcodec/ac3dec.c:114-118]().
- Output samples and channel layouts are prepared in `AVFrame`.

Sources: [libavcodec/ac3dec.c:98-200](), [libavcodec/ac3dec.h:49-100]()

---

### Fixed-Point and Floating-Point Decoders

- The **floating-point decoder** is registered as `ff_ac3_decoder` in `ac3dec_float.c` [libavcodec/ac3dec_float.c:67-101](), supporting high dynamic range precision.
- The **fixed-point decoder**, optimized for non-FPU environments and some architectures like MIPS, is implemented in `ac3dec_fixed.c` [libavcodec/ac3dec_fixed.c:50-179]().
- Both variants use static tables and mantissa ungrouping in `ac3dec_data.c`/`ac3dec_data.h` [libavcodec/ac3dec_data.c:30-187](), [libavcodec/ac3dec_data.h:30-54]().

Sources: [libavcodec/ac3dec_float.c:67-101](), [libavcodec/ac3dec_fixed.c:50-179](), [libavcodec/ac3dec_data.c:30-187]()

---

### Mantissa Quantization and Exponent Coding

- **Bit Allocation Pointer (BAP):** Indicates bits per mantissa, controlling quantizer resolution, stored in tables like `ff_ac3_quantization_tab` [libavcodec/ac3dec_data.c:144-147]().
- **Mantissa Grouping:** Some quantization levels group multiple mantissas to optimize bit usage; decoded using lookup tables such as `ff_ac3_ungroup_3_in_5_bits_tab` and `ff_ac3_ungroup_3_in_7_bits_tab` [libavcodec/ac3dec_data.c:31-50]().
- **Symmetric Dequantization:** Precomputed tables for mantissas at various bit depths, e.g. `ff_ac3_bap3_mantissas` and `ff_ac3_bap5_mantissas`, speed up inverse quantization [libavcodec/ac3dec_data.c:62-147]().
- **Fixed-Point Scaling:** Fixed decoder uses `scale_coefs()` and `scale_coefs_q2()` to apply dynamic range adjustments [libavcodec/ac3dec_fixed.c:74-179]().
- **Exponent Grouping:** To reduce overhead, exponents are often grouped compactly, as described in `ac3dec.h` comments [libavcodec/ac3dec.h:25-48]().

Sources: [libavcodec/ac3dec_data.c:31-147](), [libavcodec/ac3dec_fixed.c:74-179](), [libavcodec/ac3dec.h:25-48]()

---

### Downmix and Metadata Handling

- The decoder supports downmixing multi-channel input to stereo or mono layouts in `ac3_downmix()` to fit user-requested output layouts or for compatibility [libavcodec/ac3dec.c:85-101]().
- Metadata such as dialog normalization, compression, Dolby surround flags, and downmix modes are parsed and applied, influencing output levels and channel layouts.

Sources: [libavcodec/ac3dec.c:85-101]()

---

## E-AC-3 Extensions

E-AC-3 enhances AC-3 with features including:

- Variable number of audio blocks per frame (1, 2, 3, or 6).
- Multiple exponent strategies per frame to optimize coding.
- Extended coupling channel coding.
- Advanced metadata such as mixing parameters and downmix modes.

These improvements are handled within `eac3enc.c` and `eac3dec.c`, sharing parts of the AC-3 codebase:

- `ff_eac3_get_frame_exp_strategy()` manages exponent strategy selection [libavcodec/eac3enc.c:71-94]().
- `ff_eac3_set_cpl_states()` controls coupling state and channel relationships [libavcodec/eac3enc.c:98-128]().
- `eac3_output_frame_header()` assembles E-AC-3 bitstream headers with extended parameters [libavcodec/eac3enc.c:133-174]().

The `eac3` flag in both `AC3EncodeContext` and `AC3DecodeContext` toggles behavior between AC-3 and E-AC-3 modes.

Sources: [libavcodec/eac3enc.c:70-180](), [libavcodec/ac3enc.c](), [libavcodec/ac3dec.c]()

---

## Bit Allocation and Mantissa Quantization Details

### Bit Allocation Pointer (BAP)

- The BAP indicates the quantizer step size and consequently the bits used for mantissas per frequency bin.
- BAP values map to bit depths and quantization modes via `ff_ac3_quantization_tab` [libavcodec/ac3dec_data.c:144-147]().

### Mantissa Grouping Strategies

- Mantissas corresponding to certain BAP values (especially `bap=1,2,4`) are grouped in coded bitstreams for efficiency.
- `AC3Mant` struct in the encoder tracks mantissa pointers and counts for these groups [libavcodec/ac3enc.c:57-60]().

### Coefficient Scaling

- Floating-point decoding uses `dynamic_range_tab` and related tables for dequantization and dynamic range control [libavcodec/ac3dec.c:50-82]().
- Fixed-point decoding applies scaling with rounding and shifting via `scale_coefs()` as a speed-optimized alternative [libavcodec/ac3dec_fixed.c:74-179]().

### Coupling Coordinates Calculation

- The encoder evaluates coupling channel coefficients and coupling coordinates per block and frequency band to optimally compress correlated channel content [libavcodec/ac3enc_template.c:90-170]().

Sources: [libavcodec/ac3dec_data.c:144-147](), [libavcodec/ac3enc.c:57-60](), [libavcodec/ac3dec.c:50-82](), [libavcodec/ac3dec_fixed.c:74-179](), [libavcodec/ac3enc_template.c:90-170]()

---

## SIMD Optimization and DSP

Although primarily relating to video motion estimation, SIMD-optimized routines (in `libavcodec/x86/me_cmp.asm` and `me_cmp_init.c`) illustrate FFmpeg's general approach to accelerating transform-domain similarity calculations. Similar DSP optimization principles underpin audio codec DSP routines.

- The SIMD assembly module provides SSE2/SSSE3 accelerated Hadamard transforms and sum-of-squares computations.
- These contribute indirectly to codec efficiency and serve as inspiration for optimized audio DSP routines.

Sources: [libavcodec/x86/me_cmp.asm:30-180](), [libavcodec/x86/me_cmp_init.c:110-150]()

---

## Testing and Quality Assurance

The AC-3 and E-AC-3 codecs are thoroughly tested with the FATE audio testing framework:

- Tests exercise multiple channel layouts, fixed- and float-based decoders, downmix options, and phase accuracy.
- Reference PCM outputs are compared on real sample streams placed under `tests/fate/ac3.mak` [tests/fate/ac3.mak:1-126]().

This ensures continued decoder correctness, encoder compliance, and interoperability.

Sources: [tests/fate/ac3.mak:1-126]()

---

## System Entity and Code Module Diagram

```mermaid
graph LR
    subgraph Decoder ["AC-3 Decoder"]
        DC["AC3DecodeContext"]
        BP["parse_frame_header()"]
        EX["decode_exponents()"]
        DSP["AVFixedDSPContext / AVFloatDSPContext"]
        IMDCT["av_tx_fn (tx_128/tx_256)"]
        Out["Decoded PCM Output (AVFrame)"]
        
        BP --> DC
        EX --> DC
        DC --> DSP
        DC --> IMDCT
        IMDCT --> Out
    end

    subgraph Encoder ["AC-3 Encoder"]
        EC["AC3EncodeContext"]
        MDCT["apply_mdct()"]
        Coupling["apply_channel_coupling()"]
        Exponent["compute_exponents()"]
        BitAlloc["bit_allocation()"]
        Quantize["quantize_mantissas() (AC3Mant)"]
        BitStream["write_bitstream() (PutBitContext)"]
        DSPenc["AVFixedDSPContext / AVFloatDSPContext"]

        EC --> MDCT
        MDCT --> Coupling
        Coupling --> Exponent
        Exponent --> BitAlloc
        BitAlloc --> Quantize
        Quantize --> BitStream
        EC --> DSPenc
    end

    EC -. Dual Implementation .-> EFloat["ac3enc_float.c"]
    EC -. Dual Implementation .-> EFixed["ac3enc_fixed.c"]

    DC -. Dual Implementation .-> DFloat["ac3dec_float.c"]
    DC -. Dual Implementation .-> DFixed["ac3dec_fixed.c"]

    EFloat -. Uses Template .-> Template["ac3enc_template.c"]
    EFixed -. Uses Template .-> Template

    DFloat -. Uses Tables .-> Tables["ac3dec_data.c / ac3dec_data.h"]
    DFixed -. Uses Tables .-> Tables    
```

Sources: [libavcodec/ac3enc.h:159-278](), [libavcodec/ac3dec.h:72-200](), [libavcodec/ac3enc_float.c:41-86](), [libavcodec/ac3enc_fixed.c:50-129](), [libavcodec/ac3dec_float.c:67-101](), [libavcodec/ac3dec_fixed.c:50-179](), [libavcodec/ac3enc_template.c:25-174](), [libavcodec/ac3dec_data.c:30-187](), [libavcodec/ac3dec_data.h:30-54]()

---

# References & Sources

- `libavcodec/ac3enc.h:159-278` — Encoder structures `AC3EncodeContext`, `AC3Block`, and options.
- `libavcodec/ac3enc.c:56-86` — Mantissa, coefficient handling, and encoding workflows.
- `libavcodec/ac3enc_template.c:25-174` — Encoder template for fixed/float implementations.
- `libavcodec/ac3enc_float.c:41-86` — Floating-point encoder registration.
- `libavcodec/ac3enc_fixed.c:50-179` — Fixed-point encoder registration and wrappers.
- `libavcodec/ac3dec.h:72-200` — Decoder context and data structures.
- `libavcodec/ac3dec.c:50-155` — Decoder initialization, dynamic range tables, and parsing.
- `libavcodec/ac3dec_float.c:67-101` — Floating-point decoder implementation and registration.
- `libavcodec/ac3dec_fixed.c:50-179` — Fixed-point decoder implementation.
- `libavcodec/ac3dec_data.c:30-188` — Static mantissa and ungrouping tables.
- `libavcodec/ac3dec_data.h:30-55` — Headers for mantissa lookup tables.
- `libavcodec/eac3enc.c:70-180` — E-AC-3 encoder advanced features and exponent strategy.
- `libavcodec/x86/me_cmp.asm:30-180` — SIMD motion estimation kernels.
- `libavcodec/x86/me_cmp_init.c:110-150` — SIMD routine registration.
- `tests/fate/ac3.mak:1-126` — Automated FATE test definitions for AC-3/E-AC-3.

---

