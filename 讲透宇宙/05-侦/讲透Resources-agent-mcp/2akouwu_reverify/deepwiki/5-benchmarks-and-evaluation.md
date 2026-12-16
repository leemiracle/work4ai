<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 5 Benchmarks and Evaluation · fetched 2026-11-16 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARK.md](BENCHMARK.md)
- [benchmarks/Dockerfile](benchmarks/Dockerfile)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/hallucination_probes.py](benchmarks/hallucination_probes.py)
- [benchmarks/model_loop.py](benchmarks/model_loop.py)
- [benchmarks/results/matrix-windows-x86_64-2026-09-04.json](benchmarks/results/matrix-windows-x86_64-2026-09-04.json)
- [benchmarks/verifier_matrix.py](benchmarks/verifier_matrix.py)
- [reverify/tests/test_probes.py](reverify/tests/test_probes.py)

</details>



## Purpose and Scope

The `reverify` benchmarking and evaluation suite measures the safety, soundness, and hallucination-catching capabilities of the deterministic verification engine. Because language models frequently hallucinate low-level binary properties (such as textbook prologues, imports, sections, or structure offsets), the benchmark suite runs both blind prior probes and balanced true/false claim matrices against real system binaries and compiled test corpora. 

The primary security invariant enforced across all benchmarks and CI platforms is that **false VERIFIED claims must equal zero** [BENCHMARK.md:28-28](). This page provides a high-level overview of the evaluation architecture, test corpora, and recorded metrics. For comprehensive technical details, see the child pages:
- [Hallucination Probes and Prologue Prior](#5.1)
- [Corpus Construction and Reconstruction Datasets](#5.2)
- [Recorded Benchmark Results](#5.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP["LLM Hallucination Priors\n(e.g. push rbp; mov rbp, rsp)"]
        GC["Ground Truth Claims\n(Known True / Known False)"]
    end

    subgraph "Code Entity Space"
        HP["benchmarks/hallucination_probes.py"]
        VM["benchmarks/verifier_matrix.py"]
        ML["benchmarks/model_loop.py"]
        V["reverify.verifier.Verifier"]
        RA["reverify.agent.ReconstructionAgent"]
    end

    NLP -->|Probed Blind| HP
    GC -->|Evaluated| VM
    HP -->|Delegates to| V
    VM -->|Delegates to| V
    RA -->|Closed Loop| ML
    ML -->|Verifies via| V

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [BENCHMARK.md:1-122](), [benchmarks/hallucination_probes.py:1-50](), [benchmarks/verifier_matrix.py:1-48](), [benchmarks/model_loop.py:1-40]()*

---

## Hallucination Probes and Prologue Prior

To test whether the verification engine safely rejects LLM hallucinations without flagging incorrect claims, the benchmark harness implements blind prior injection and structured probe factories [benchmarks/hallucination_probes.py:1-86](). Probes like `probe_prologue`, `probe_md5_const`, `probe_import_gets`, `probe_section_rodata`, and `probe_elf_shoff` apply textbook assumptions blindly to binaries and pass them to the verification engine [benchmarks/hallucination_probes.py:88-170](). 

Each probe includes an independent guard function that re-checks VERIFIED verdicts against raw binary bytes or parsed structures, ensuring zero false accepts [benchmarks/hallucination_probes.py:83-86](). For balanced classifier evaluation, `verifier_matrix.py` constructs explicit pairs of known-true and known-false claims across every supported claim kind [benchmarks/verifier_matrix.py:1-25]().

For deep technical details on probe factories, guard inversion checks, corpus sampling strategies, false-VERIFIED metrics, and confusion matrices, see [Hallucination Probes and Prologue Prior](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Textbook Prologue Claim"]
        P2["MD5 Constant Claim"]
        P3["Deprecated Import Claim"]
    end

    subgraph "Code Entity Space"
        HP_PROBE["hallucination_probes.py:probe_prologue()"]
        HP_GUARD["hallucination_probes.py:guard()"]
        VM_MAT["verifier_matrix.py:claims_for()"]
        V_CORE["reverify.verifier.Verifier.verify()"]
    end

    P1 --> HP_PROBE
    P2 --> HP_PROBE
    P3 --> HP_PROBE
    HP_PROBE --> V_CORE
    V_CORE --> HP_GUARD
    VM_MAT --> V_CORE

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [benchmarks/hallucination_probes.py:88-170](), [benchmarks/verifier_matrix.py:57-130](), [reverify/tests/test_probes.py:69-79]()*

---

## Corpus Construction and Reconstruction Datasets

To ensure evaluations are not limited to pre-compiled system binaries, the project maintains automated build mechanisms and dataset generators under `benchmarks/corpus/` [BENCHMARK.md:72-79](). These routines compile small C reference libraries across multiple toolchains (`gcc`, `clang`, `MSVC`) with varying optimization levels (`-O0`, `-O2`) to verify behavior under both frame-pointer-preserving and frame-pointer-omitted conditions [BENCHMARK.md:81-89]().

Additionally, datasets such as `reconstructions.jsonl` and `reexec_sample.jsonl` store serialized interaction histories and execution traces used by evaluation harnesses and regression suites [BENCHMARK.md:38-44]().

For details on the compiler matrix, build manifests, dataset schemas, and their corresponding runners and tests, see [Corpus Construction and Reconstruction Datasets](#5.2).

*Sources: [BENCHMARK.md:72-94](), [benchmarks/README.md:1-37]()*

---

## Recorded Benchmark Results

Benchmark records are captured as structured JSON artifacts under `benchmarks/results/` and committed to the repository [BENCHMARK.md:13-16](). These files record environment metadata (Python version, platform, LIEF/Capstone/Unicorn/Z3 engine versions), SHA-256 hashes of every tested binary, per-kind confusion matrices, and Wilson 95% upper bounds for the false-VERIFIED rate [BENCHMARK.md:11-16](), [benchmarks/results/matrix-windows-x86_64-2026-09-04.json:1-42]().

Continuous integration workflows automatically run these benchmark suites across Linux, Windows, and macOS runners on every push, treating any non-zero false-VERIFIED count as a fatal build failure [BENCHMARK.md:13-16]().

For layout definitions, artifact interpretations across CI platforms, and historical reference records, see [Recorded Benchmark Results](#5.3).

*Sources: [BENCHMARK.md:32-71](), [benchmarks/results/matrix-windows-x86_64-2026-09-04.json:1-42]()*

---

