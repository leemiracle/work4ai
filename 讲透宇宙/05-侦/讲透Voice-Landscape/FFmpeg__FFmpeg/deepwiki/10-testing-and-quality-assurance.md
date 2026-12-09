<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 10 Testing and Quality Assurance · fetched 2026-12-09 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffbuild/arch.mak](ffbuild/arch.mak)
- [libavformat/cavsvideodec.c](libavformat/cavsvideodec.c)
- [libavformat/demux.h](libavformat/demux.h)
- [libavformat/demux_utils.c](libavformat/demux_utils.c)
- [libavformat/seek.c](libavformat/seek.c)
- [libavutil/aarch64/asm.S](libavutil/aarch64/asm.S)
- [libavutil/aarch64/cpu.c](libavutil/aarch64/cpu.c)
- [libavutil/aarch64/cpu.h](libavutil/aarch64/cpu.h)
- [libavutil/cpu.c](libavutil/cpu.c)
- [libavutil/cpu.h](libavutil/cpu.h)
- [libavutil/ppc/Makefile](libavutil/ppc/Makefile)
- [libavutil/tests/cpu.c](libavutil/tests/cpu.c)
- [tests/checkasm/Makefile](tests/checkasm/Makefile)
- [tests/checkasm/av_tx.c](tests/checkasm/av_tx.c)
- [tests/checkasm/bitpackeddec.c](tests/checkasm/bitpackeddec.c)
- [tests/checkasm/checkasm.c](tests/checkasm/checkasm.c)
- [tests/checkasm/checkasm.h](tests/checkasm/checkasm.h)
- [tests/checkasm/vf_limiter.c](tests/checkasm/vf_limiter.c)
- [tests/checkasm/vvc_pred.c](tests/checkasm/vvc_pred.c)
- [tests/fate-run.sh](tests/fate-run.sh)
- [tests/fate/checkasm.mak](tests/fate/checkasm.mak)
- [tests/fate/preroll.mak](tests/fate/preroll.mak)
- [tests/fate/probe.mak](tests/fate/probe.mak)
- [tests/preroll.ffconcat](tests/preroll.ffconcat)
- [tests/ref/fate/filter-select-ffprobe](tests/ref/fate/filter-select-ffprobe)
- [tests/ref/fate/preroll-aac-adts-seek-start](tests/ref/fate/preroll-aac-adts-seek-start)
- [tests/ref/fate/preroll-aac-caf-landing-end](tests/ref/fate/preroll-aac-caf-landing-end)
- [tests/ref/fate/preroll-aac-concat-seek](tests/ref/fate/preroll-aac-concat-seek)
- [tests/ref/fate/preroll-aac-mov-seek-staggered](tests/ref/fate/preroll-aac-mov-seek-staggered)
- [tests/ref/fate/preroll-aac-mov-seek-video](tests/ref/fate/preroll-aac-mov-seek-video)
- [tests/ref/fate/preroll-opus-mkv-landing-end](tests/ref/fate/preroll-opus-mkv-landing-end)
- [tests/ref/fate/seek_utils](tests/ref/fate/seek_utils)
- [tests/ref/lavf-fate/adts](tests/ref/lavf-fate/adts)

</details>



FFmpeg's testing infrastructure covers three distinct areas: assembly-level correctness and benchmarking via `checkasm`, regression and conformance testing via the FATE suite, and security-oriented fuzz testing via libFuzzer targets.

## Overview

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **checkasm** | Validate assembly/SIMD DSP functions against C reference; benchmark them | [tests/checkasm/checkasm.c:57-203](), [tests/checkasm/checkasm.h:33-132]() |
| **FATE** | Regression testing suite driven by `make fate`; integrates with checkasm | [tests/fate/checkasm.mak:2-103](), [tests/fate/probe.mak:1-42]() |
| **Fuzzing** | Security/robustness testing of decoders, encoders, demuxers, scalers | `tools/target_*_fuzzer.c` |
| **Governance** | Component ownership and review assignment | [MAINTAINERS:1-163](), [.forgejo/CODEOWNERS:1-242]() |

**Testing architecture and data flow:**

```mermaid
graph TB
    subgraph "Assembly Testing (checkasm)"
        CHECKASM["tests/checkasm/checkasm.c<br/>tests[]"]
        CHECK_FUNC["checkasm_check_func()"]
        BENCH_FUNC["checkasm_bench_func()"]
    end

    subgraph "FATE Regression Suite"
        FATE_MAK["tests/fate/checkasm.mak<br/>FATE_CHECKASM"]
        FATE_PROBE["tests/fate/probe.mak<br/>FATE_PROBE_FORMAT"]
        FATE_MAIN["Makefile<br/>make fate"]
        FATE_RUN["tests/fate-run.sh<br/>fate-run.sh"]
    end

    subgraph "Fuzzing Infrastructure"
        TARGET_DEC["tools/target_dec_fuzzer.c<br/>LLVMFuzzerTestOneInput"]
        OSS_FUZZ["OSS-Fuzz Integration"]
    end

    FATE_MAK --> CHECKASM
    FATE_MAIN --> FATE_MAK
    FATE_MAIN --> FATE_PROBE
    FATE_MAIN --> FATE_RUN
    CHECKASM --> CHECK_FUNC
    CHECKASM --> BENCH_FUNC
    TARGET_DEC --> OSS_FUZZ
```
Sources: [tests/checkasm/checkasm.c:57-203](), [tests/checkasm/checkasm.h:33-132](), [tests/fate/checkasm.mak:1-103](), [tests/fate/probe.mak:1-42](), [tests/fate-run.sh:1-235]()

## Assembly Testing with checkasm

The `checkasm` tool ([tests/checkasm/checkasm.c]()) validates that optimized SIMD/assembly implementations of DSP functions produce outputs identical to their C reference implementations, and optionally benchmarks them.

Each DSP subsystem provides a `checkasm_check_*()` function (declared in [tests/checkasm/checkasm.h:33-132]()) that registers its functions for testing. The `tests` array in [tests/checkasm/checkasm.c:57-203]() maps test names to check functions, conditioned on compile-time `CONFIG_*` flags. Architecture-specific objects are managed via `EXT_CHECKASMOBJS` in [tests/checkasm/Makefile:116-137](), supporting x86, ARM, AArch64, RISC-V, and LoongArch.

For detailed documentation of the checkasm API and platform-specific test files, see [Assembly Testing with checkasm](#10.1).

**Covered DSP subsystems include** (partial list from [tests/checkasm/Makefile:5-67]):

| Library | Examples |
|---------|---------|
| libavcodec | `h264dsp`, `hevc_add_res`, `vvc_alf`, `ac3dsp`, `flacdsp` |
| libavfilter | `vf_blend`, `vf_bwdif`, `vf_nlmeans`, `af_afir` |
| libswscale | `sw_scale`, `sw_yuv2rgb`, `sw_rgb`, `sw_ops` |
| libavutil | `float_dsp`, `fixed_dsp`, `av_tx`, `aes` |

Sources: [tests/checkasm/checkasm.c:57-203](), [tests/checkasm/checkasm.h:33-185](), [tests/checkasm/Makefile:1-137]()

## FATE Testing Framework

FATE is FFmpeg's primary regression test system, invoked via `make fate`. It encompasses output-comparison tests, unit tests for `libavutil`, and `checkasm` assembly tests.

The file [tests/fate/checkasm.mak:2-103]() defines the `FATE_CHECKASM` variable listing one `fate-checkasm-*` target per registered test, invoking the `checkasm` binary. Similarly, [tests/fate/probe.mak:1-42]() defines container and demuxer probing tests like `fate-probe-format-png-concat` [tests/fate/probe.mak:28-30]() using `probefmt`. The script `tests/fate-run.sh` ([tests/fate-run.sh:1-235]()) coordinates test execution, file comparisons, and reporting via helper functions such as `ffmpeg`, `ffprobe_demux`, and `do_tiny_psnr`.

For details on reference output comparison and CI/CD integration, see [FATE Testing Framework](#10.2).

Sources: [tests/fate/checkasm.mak:1-103](), [tests/fate/probe.mak:1-42](), [tests/fate-run.sh:1-235]()

## Fuzzing and Security Testing

FFmpeg provides libFuzzer-compatible fuzz targets in the `tools/` directory to ensure robustness against malformed or malicious media streams.

**Fuzz target architecture:**

```mermaid
graph TB
    subgraph "Fuzzing Execution"
        LLVM_IN["LLVMFuzzerTestOneInput()"]
        INIT["avcodec_register_all()"]
        DECODE["avcodec_receive_frame()"]
    end

    subgraph "Fuzzer Entities"
        DEC_FUZ["tools/target_dec_fuzzer.c"]
        ENC_FUZ["tools/target_enc_fuzzer.c"]
        SWS_FUZ["tools/target_sws_fuzzer.c"]
    end

    DEC_FUZ --> LLVM_IN
    LLVM_IN --> INIT
    LLVM_IN --> DECODE
```
Sources: [.forgejo/CODEOWNERS:1-242]()

Specialized targets test decoders (`tools/target_dec_fuzzer.c`), encoders (`tools/target_enc_fuzzer.c`), and image scaling (`tools/target_sws_fuzzer.c`). FFmpeg integrates continuously with OSS-Fuzz to automate regression testing against memory corruptions and buffer overflows.

For detailed documentation on integration with OSS-Fuzz and specific fuzzer targets, see [Fuzzing and Security Testing](#10.3).

Sources: [.forgejo/CODEOWNERS:1-242]()

## Project Governance and Maintenance

The project maintains quality through a strict maintainer-led review process and automated feature detection.

**Maintainer Roles:**
The `MAINTAINERS` file ([MAINTAINERS:1-163]()) lists individuals responsible for specific components and libraries. Review assignments are further automated via `.forgejo/CODEOWNERS` ([.forgejo/CODEOWNERS:1-242]()), which maps file patterns to designated code owners.

**Governance Mapping:**

```mermaid
graph LR
    subgraph "Governance Entities"
        MAINT["MAINTAINERS"]
        COWN[".forgejo/CODEOWNERS"]
    end

    subgraph "Code Components"
        AVC["libavcodec/"]
        AVF["libavfilter/"]
        AVU["libavutil/"]
    end

    MAINT --> AVC
    COWN --> AVC
    COWN --> AVF
    COWN --> AVU
```
Sources: [MAINTAINERS:1-163](), [.forgejo/CODEOWNERS:1-242]()

CPU feature detection via `av_get_cpu_flags()` ([libavutil/cpu.h:116]()) ensures optimized routines are only executed when supported by the host processor. Platform-specific detectors like `detect_flags()` in [libavutil/aarch64/cpu.c:38-70]() query system auxiliary vectors or control registers to enable features safely.

For documentation on maintainer roles and the patch submission process, see [Project Governance and Maintenance](#10.4).

Sources: [MAINTAINERS:1-163](), [.forgejo/CODEOWNERS:1-242](), [libavutil/aarch64/cpu.c:38-70](), [libavutil/cpu.h:116]()

## Assembly Correctness Utilities

`checkasm` provides helper macros and test utilities to simplify writing rigorous SIMD checks across varying bit depths and alignments.

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `checkasm_check_pixel2` | Test pixel-processing functions across bit depths | [tests/checkasm/checkasm.h:161-168]() |
| `checkasm_check_pixel` | Wrapper for pixel checks | [tests/checkasm/checkasm.h:169-170]() |
| `PIXEL_RECT` | Declare and manage test buffers with strides | [tests/checkasm/checkasm.h:149-154]() |

These utilities handle `uint8_t` and `uint16_t` buffer switching dynamically based on local configuration variables.

Sources: [tests/checkasm/checkasm.h:149-185]()

---

