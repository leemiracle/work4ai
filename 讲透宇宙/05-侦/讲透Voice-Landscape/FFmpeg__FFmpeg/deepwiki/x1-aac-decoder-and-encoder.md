<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page AAC Decoder and Encoder · fetched 2026-12-09 -->

# AAC Decoder and Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/encoders.texi](doc/encoders.texi)
- [libavcodec/aac.h](libavcodec/aac.h)
- [libavcodec/aac/Makefile](libavcodec/aac/Makefile)
- [libavcodec/aac/aacdec.c](libavcodec/aac/aacdec.c)
- [libavcodec/aac/aacdec.h](libavcodec/aac/aacdec.h)
- [libavcodec/aac/aacdec_latm.h](libavcodec/aac/aacdec_latm.h)
- [libavcodec/aac/aacdec_usac.c](libavcodec/aac/aacdec_usac.c)
- [libavcodec/aac/aacdec_usac_mps212.c](libavcodec/aac/aacdec_usac_mps212.c)
- [libavcodec/aac/aacdec_usac_mps212.h](libavcodec/aac/aacdec_usac_mps212.h)
- [libavcodec/aaccoder.c](libavcodec/aaccoder.c)
- [libavcodec/aaccoder_nmr.h](libavcodec/aaccoder_nmr.h)
- [libavcodec/aaccoder_twoloop.h](libavcodec/aaccoder_twoloop.h)
- [libavcodec/aacenc.c](libavcodec/aacenc.c)
- [libavcodec/aacenc.h](libavcodec/aacenc.h)
- [libavcodec/aacencdsp.c](libavcodec/aacencdsp.c)
- [libavcodec/aacencdsp.h](libavcodec/aacencdsp.h)
- [libavcodec/aacenctab.c](libavcodec/aacenctab.c)
- [libavcodec/aacenctab.h](libavcodec/aacenctab.h)
- [libavcodec/aacpsy.c](libavcodec/aacpsy.c)
- [libavcodec/aacsbr.h](libavcodec/aacsbr.h)
- [libavcodec/aacsbr_template.c](libavcodec/aacsbr_template.c)
- [libavcodec/aactab.c](libavcodec/aactab.c)
- [libavcodec/aactab.h](libavcodec/aactab.h)
- [libavcodec/libfdk-xhe-aacenc.c](libavcodec/libfdk-xhe-aacenc.c)
- [libavcodec/mpeg4audio_sample_rates.h](libavcodec/mpeg4audio_sample_rates.h)
- [libavcodec/psymodel.c](libavcodec/psymodel.c)
- [libavcodec/psymodel.h](libavcodec/psymodel.h)
- [libavcodec/sbr.h](libavcodec/sbr.h)
- [tests/fate/aac.mak](tests/fate/aac.mak)
- [tests/ref/fate/aac-sce-in-stereo](tests/ref/fate/aac-sce-in-stereo)
- [tests/ref/fate/id3v2-reenc-delete-metadata](tests/ref/fate/id3v2-reenc-delete-metadata)
- [tests/ref/fate/id3v2-reenc-delete-metadata-keep](tests/ref/fate/id3v2-reenc-delete-metadata-keep)
- [tests/ref/fate/id3v2-reenc-delete-metadata-keep-format](tests/ref/fate/id3v2-reenc-delete-metadata-keep-format)
- [tests/ref/fate/id3v2-reenc-delete-metadata-keep-stream](tests/ref/fate/id3v2-reenc-delete-metadata-keep-stream)
- [tests/ref/fate/id3v2-reenc-delete-metadata-map-metadata](tests/ref/fate/id3v2-reenc-delete-metadata-map-metadata)
- [tests/ref/fate/id3v2-reenc-remux-keep](tests/ref/fate/id3v2-reenc-remux-keep)

</details>



The AAC (Advanced Audio Coding) implementation in FFmpeg provides a comprehensive, modular framework for decoding and encoding various AAC profiles including Low Complexity (LC), High-Efficiency AAC (HE-AAC v1/v2), and Unified Speech and Audio Coding (USAC/xHE-AAC). It is architected to leverage both floating-point and fixed-point processing paths to optimize performance on diverse platforms ranging from desktop CPUs to embedded systems `[libavcodec/aac/aacdec.c:1-35]()`, `[libavcodec/aacenc.c:1-30]()`.

---

## Architecture and Data Flow

The core decoding state and functionality are managed by the `AACDecContext` structure, which encapsulates bitstream parsing, spectral data management, application of AAC tools such as Temporal Noise Shaping (TNS), Spectral Band Replication (SBR), Parametric Stereo (PS), and final PCM synthesis `[libavcodec/aac/aacdec.h:48-220]()`.

### Decoder Implementation Diagram

```mermaid
graph TD
    subgraph "Bitstream_Parsing"
        A["AVPacket_Input"] --> B["aac_decode_frame"]
        B --> C["decode_audio_specific_config"]
        B --> D["aac_decode_er_frame"]
    end

    subgraph "Spectral_Processing"
        D --> E["IndividualChannelStream"]
        E --> F["dequant_scalefactors"]
        F --> G["apply_mid_side_stereo"]
        G --> H["apply_intensity_stereo"]
        H --> I["apply_tns"]
        I --> J["apply_ltp"]
    end

    subgraph "Synthesis_and_Extensions"
        J --> K["IMDCT_Transform"]
        K --> L["ff_aac_sbr_apply"]
        L --> M["ff_ps_apply"]
        M --> N["AVFrame_Output"]
    end

    B --> CTX["AACDecContext"]
    CTX --> CHE["ChannelElement"]
    CHE --> SCE["SingleChannelElement"]
```

Sources: `[libavcodec/aac/aacdec.c:118-170]()`, `[libavcodec/aac/aacdec.h:48-220]()`, `[libavcodec/aac/aacdec_usac.c:38-126]()`

---

## Dual-Path Architecture: Floating-Point vs. Fixed-Point

FFmpeg’s AAC decoder implements two parallel decoding paths to accommodate systems with or without hardware floating-point units:

| Aspect               | Floating-point path                                   | Fixed-point path                            |
|----------------------|------------------------------------------------------|---------------------------------------------|
| Initialization       | `ff_aac_decode_init_float`                            | `ff_aac_decode_init_fixed`                   |
| Sample Format        | `AV_SAMPLE_FMT_FLTP` (floating point planar)          | `AV_SAMPLE_FMT_S32P` (32-bit integer planar)|
| DSP Functions        | `aac_dsp_init`                                        | `aac_dsp_init_fixed`                         |
| SBR Context Init     | `ff_aac_sbr_ctx_alloc_init`                           | `ff_aac_sbr_ctx_alloc_init_fixed`            |
| Source Files         | `aacdec_float.c`                                       | `aacdec_fixed.c`                             |
| Macro Usage          | `AAC_RENAME()` manages function renaming              | `RENAME_FIXED()` macro controls fixed naming |

The `USE_FIXED` macro ensures consistent fixed-point quantization behavior `[libavcodec/aac/aacdec.c:32-35]()`. Unified handling of the coefficients utilizes a union (`INTFLOAT_UNION`) to store either fixed or floating-point data transparently `[libavcodec/aac/aacdec.h:110-120]()`.

Sources: `[libavcodec/aac/aacdec.c:32-35]()`, `[libavcodec/aac/aacdec.h:107-120]()`, `[libavcodec/aacsbr_template.c:52-117]()`

---

## USAC and xHE-AAC Support

Unified Speech and Audio Coding (USAC) is supported extensively in FFmpeg to decode profiles including xHE-AAC `[libavcodec/aac/aacdec_usac.c:1-176]()`.

### USAC Key Features
- **USAC Element Types:** Element IDs like `ID_USAC_SCE`, `ID_USAC_CPE`, and `ID_USAC_LFE` identify channel elements specific to USAC `[libavcodec/aac/aacdec.h:75-81]()`.
- **Arithmetic Coding:** USAC replaces Huffman coding with arithmetic entropy coding for improved compression, managed by `AACArithState` `[libavcodec/aac/aacdec.h:163-163]()`.
- **Linear Prediction Domain (LPD):** Speech coding core implemented in `aacdec_lpd.c` `[libavcodec/aac/aacdec_usac.c:23-25]()`.
- **MPEG Surround 2-1-2 (MPS212):** Spatial audio decoding handled in `aacdec_usac_mps212.c`, decoding coupling data (CLD/ICC/IPD) `[libavcodec/aac/aacdec_usac_mps212.c:28-89]()`.
- **Loudness and DRC Metadata:** Extended metadata parsed for loudness handling (`decode_loudness_info`, `decode_loudness_set_v1`) and dynamic range control `[libavcodec/aac/aacdec_usac.c:98-155]()`.

### USAC Decoder Data Flow Diagram

```mermaid
graph LR
    subgraph "USAC_Decoder"
        U["decode_usac_frame"] --> E["USAC_Element_Parsing"]
        E --> S["ID_USAC_SCE"]
        E --> C["ID_USAC_CPE"]
        E --> L["ID_USAC_LFE"]

        S --> AR["AACArithState"]
        C --> MPS["MPS212_Parser"]
        U --> LPD["LPD_Decoder"]
    end
```

Sources: `[libavcodec/aac/aacdec_usac.c:98-176]()`, `[libavcodec/aac/aacdec_usac_mps212.c:28-89]()`, `[libavcodec/aac/aacdec.h:75-81]()`

---

## Spectral Band Replication (SBR) and Parametric Stereo (PS)

These coding tools enhance efficiency for HE-AAC profiles.

### Spectral Band Replication (SBR)
- **Function:** Restores high-frequency spectral components from the decoded low-frequency core `[libavcodec/aac/aacdec.c:102-102]()`.
- **Context:** Each channel element has a `SpectralBandReplication` struct managing SBR data `[libavcodec/aacsbr_template.c:41-50]()`.
- **Implementation Details:** Employs Quadrature Mirror Filtering (QMF) using MDCT from `libavutil/tx` `[libavcodec/aacsbr_template.c:92-106]()`.
- **Modes:** Supports standard and pure upsampling modes (bypassing SBR data) `[libavcodec/aacsbr_template.c:57-68]()`.
- **Lifecycle:** Initialized by `ff_aac_sbr_ctx_alloc_init` `[libavcodec/aacsbr_template.c:70-117]()`.

### Parametric Stereo (PS)
- **Function:** Synthesizes stereo image from mono core with discrete parameters `[libavcodec/aac/aacdec.c:107-107]()`.
- **Context:** Embedded inside SBR context in a `PSContext` `[libavcodec/aacsbr_template.c:107-107]()`.
- **Initialization:** Managed by `ff_ps_ctx_init` `[libavcodec/aacsbr_template.c:107-107]()`.

Sources: `[libavcodec/aacsbr_template.c:41-117]()`, `[libavcodec/aac/aacdec.c:150-166]()`, `[libavcodec/aac/aacdec_usac.c:26-34]()`

---

## AAC Encoder

FFmpeg’s AAC encoder supports LC profile encoding with sophisticated psychoacoustic modeling and multiple coder strategies `[libavcodec/aacenc.c:1-60]()`, `[libavcodec/aacpsy.c:1-40]()`.

### Encoder Pipeline Overview
1. **Psychoacoustic Modeling:** `aacpsy.c` implements masking threshold estimation and bit budgeting `[libavcodec/aacpsy.c:1-120]()`.
2. **Band Coding Selection:** Multiple coders available — `AAC_CODER_TWOLOOP` (default), `AAC_CODER_FAST`, and `AAC_CODER_NMR`. Managed via `ff_aac_coders` array `[libavcodec/aacenc.h:44-50](), [libavcodec/aacenc.h:161-161]()`.
3. **Quantization:** Performed with rate-distortion optimized trellis and noise substitution coding `[libavcodec/aaccoder.c:84-178]()`.
4. **Bitstream Assembly:** Frame bits packed using `PutBitContext` `[libavcodec/aacenc.c:43-43]()`.
5. **Program Configuration & Channel Layouts:** `AACPCEInfo` structures specify mappings of FFmpeg channel layouts to AAC codec elements `[libavcodec/aacenc.c:57-195]()`.

### Encoder Implementation Diagram

```mermaid
graph TD
    subgraph "AAC_Encoder"
        A["AVFrame_Input"] --> B["aac_encode_frame"]
        B --> C["ff_psy_preprocess"]
        C --> D["ff_aac_encode_main"]
        D --> E["search_for_quantizers"]
        E --> F["quantize_and_encode_band"]
        F --> G["PutBitContext"]
        G --> H["AVPacket_Output"]
    end

    B --> CTX["AACEncContext"]
    CTX --> CHE["ChannelElement"]
    CHE --> SCE["SingleChannelElement"]
    CTX --> PCE["AACPCEInfo"]
```

Sources: `[libavcodec/aacenc.c:57-195]()`, `[libavcodec/aacenc.h:142-161]()`, `[libavcodec/aaccoder.c:84-178]()`

---

## Key Data Structures

### AACDecContext

Primary context for AAC decoding, includes:
- `che[TYPE_END][MAX_ELEM_ID]`: Matrix of pointers to `ChannelElement` instances `[libavcodec/aac/aacdec.c:149-155]()`.
- `oc[2]`: Output configuration from global/in-band data `[libavcodec/aac/aacdec.c:157-163]()`.
- `proc`: Function pointers for DSP and decoding operations including SBR support `[libavcodec/aac/aacdec.c:150-155]()`.
- `output_element[]`: Pointers to output channels for mapping decoded samples `[libavcodec/aac/aacdec.c:161-165]()`.

Defined and implemented in `aacdec.c` and `aacdec.h` `[libavcodec/aac/aacdec.c:1-50](), [libavcodec/aac/aacdec.h:48-60]()`.

### ChannelElement and SingleChannelElement

- `ChannelElement` holds paired and complex channel data, manages windowing, mid/side flags, and inter-channel tools `[libavcodec/aacenc.h:131-140]()`.
- `SingleChannelElement` represents single audio channels (SCE or LFE) and includes windowing info, TNS, pulse data, spectral coefficients stored in aligned unions (`INTFLOAT_ALIGNED_UNION`), and PCM output buffer `[libavcodec/aacenc.h:111-126](), [libavcodec/aac/aacdec.h:215-225]()`.

Both types are heavily used in decoding and encoding pipelines.

Sources: `[libavcodec/aac/aacdec.c:140-170]()`, `[libavcodec/aac/aacdec.h:215-235]()`, `[libavcodec/aacenc.h:111-140]()`

---

## Summary Diagram: Core Code Entities and System Relations

```mermaid
graph TD
    AACDecContext["AACDecContext"]
    ChannelElement["ChannelElement"]
    SingleChannelElement["SingleChannelElement"]
    SpectralBandReplication["SpectralBandReplication"]
    PSContext["PSContext"]

    AACDecContext -->|Manages| ChannelElement
    ChannelElement -->|Contains| SingleChannelElement
    ChannelElement -->|Includes| SpectralBandReplication
    SpectralBandReplication -->|Includes| PSContext
    SingleChannelElement -->|Holds| CoefficientData["CoefficientUnion"]
```

Sources: `[libavcodec/aac/aacdec.c:140-170]()`, `[libavcodec/aac/aacdec.h:215-235]()`, `[libavcodec/aacsbr_template.c:41-50]()`

---

## Conclusion

FFmpeg’s AAC codec implementation offers a robust, modular framework for decoding and encoding a wide array of AAC profiles. It supports both floating-point and fixed-point paths, enabling broad platform compatibility. With advanced features like USAC (xHE-AAC) support, spectral band replication, parametric stereo, and a high-quality psychoacoustic model, it ensures compliant, efficient, and high-fidelity audio processing `[libavcodec/aac/aacdec.c:68-114](), [libavcodec/aacenc.c:1-30]()`.

---

# References and Sources

- `[libavcodec/aac/aacdec.c:1-2735]()`
- `[libavcodec/aac/aacdec.h:1-620]()`
- `[libavcodec/aac/aacdec_usac.c:1-2234]()`
- `[libavcodec/aac/aacdec_usac_mps212.c:1-917]()`
- `[libavcodec/aacsbr_template.c:1-1804]()`
- `[libavcodec/aacenc.c:1-2066]()`
- `[libavcodec/aacenc.h:1-338]()`
- `[libavcodec/aaccoder.c:1-876]()`
- `[libavcodec/aacpsy.c:1-1445]()`
- `[doc/encoders.texi:1-153]()`
- `[tests/fate/aac.mak:1-150]()`

---

