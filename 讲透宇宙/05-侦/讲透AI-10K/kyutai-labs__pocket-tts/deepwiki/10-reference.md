<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 10 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This page serves as the high-level reference hub for Pocket TTS, compiling system constants, quick-reference lookups, performance summaries, community ports, and troubleshooting guides. As a parent page, it provides concise overviews of key operational metrics and ecosystem integrations, deferring detailed benchmarking, third-party ports, and in-depth diagnostics to its specialized child pages:
- For latency, speed, and resource optimization, see [Performance Characteristics](#10.1).
- For WebAssembly, ONNX, MLX, and Rust ports, see [Community Implementations](#10.2).
- For error resolution, cloning limits, and debugging utilities, see [Troubleshooting](#10.3).

Sources: [README.md:1-38](), [pocket_tts/default_parameters.py:1-65]()

---

## System Constants & Quick Reference

Pocket TTS operates on standardized parameters designed for CPU efficiency, lightweight footprint, and low-latency audio generation. The core architectural and operational constants are summarized below.

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `DEFAULT_VARIANT` | `"0.1.0"` | [README.md:8]() | Default model version identifier |
| Sample Rate | `24000` Hz | [README.md:8]() | Audio output sample rate (24kHz mono) |
| First Chunk Latency | `~200` ms | [README.md:28]() | Time to first audio chunk on CPU |
| Generation Speed | `~6x` real-time | [README.md:29]() | Execution speed on M4 MacBook Air CPU |
| CPU Cores Used | `2` cores | [README.md:30]() | Parallel threads utilized by default |
| Model Parameters | `100M` (down to `1.9M`) | [README.md:18-26]() | Total trainable parameters across variants |
| Default Temperature | `0.3` | [pocket_tts/default_parameters.py:4]() | Latent generation randomness |

Sources: [README.md:24-34](), [pocket_tts/default_parameters.py:1-12]()

---

## 10.1 Performance Characteristics

Pocket TTS is engineered specifically to run efficiently on commodity CPUs without requiring GPU acceleration or web APIs [README.md:5-30]. The system achieves sub-200ms time-to-first-audio latency and operates roughly 6x faster than real-time on standard hardware like an M4 MacBook Air while consuming only two CPU threads [README.md:28-30]. Recent releases introduce ultra-compact English variants down to 1.9M parameters that can reach up to 25x real-time speed on a single CPU thread [README.md:18].

For detailed benchmarks across hardware profiles, memory footprints, CPU utilization analysis, and optimization strategies (such as int8 quantization and thread pinning), see [Performance Characteristics](#10.1).

Sources: [README.md:5-30]()

---

## 10.2 Community Implementations

The Pocket TTS ecosystem extends well beyond the core Python repository. Community contributors and downstream developers have created various ports and bindings to run the model in diverse runtime environments, including browser-based WebAssembly, ONNX Runtime, Apple MLX, and standalone Rust binaries.

For comprehensive details on community ports, downstream projects, web deployments, and integration guides, see [Community Implementations](#10.2).

Sources: [README.md:35](), [README.md:52-60]()

---

## 10.3 Troubleshooting

While Pocket TTS is designed for seamless out-of-the-box usage via `pip` or `uv` [README.md:46-48], users may occasionally encounter issues related to voice cloning audio quality, model weight downloads behind firewalls, or CPU resource contention. Cleaning reference audio samples (e.g., using enhancement tools) significantly improves voice cloning fidelity, and ensuring correct environment variables (`HF_HOME`, `POCKET_TTS_CACHE`) resolves weight caching issues.

For common error messages, model loading failures, voice cloning limitations, performance tuning tips, and debugging utilities, see [Troubleshooting](#10.3).

Sources: [README.md:93-95](), [pocket_tts/utils/download.py:15-40]()

---

