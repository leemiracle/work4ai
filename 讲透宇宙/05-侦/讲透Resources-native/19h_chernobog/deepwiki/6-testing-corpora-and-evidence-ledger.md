<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 6 Testing, Corpora and Evidence Ledger · fetched 2026-11-16 -->

# Testing, Corpora and Evidence Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [tests/IDA_RUN_REPORT.md](tests/IDA_RUN_REPORT.md)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_native_ownership_smoke.py](tests/ida_native_ownership_smoke.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/ida_stack_ownership_smoke.py](tests/ida_stack_ownership_smoke.py)
- [tests/run_ida_smoke.py](tests/run_ida_smoke.py)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/test_run_ida_smoke.py](tests/test_run_ida_smoke.py)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This section provides an overview of the testing methodology, the use of sample corpora, and the evidence ledger within the Chernobog project. It outlines how the correctness and robustness of the analysis and deobfuscation techniques are verified, and how findings are documented. The goal is to bridge the gap between theoretical analysis and practical implementation, ensuring that every claim made about the system's capabilities is backed by verifiable evidence.

This page serves as a parent for more detailed discussions on specific aspects of testing and evidence. For in-depth information, please refer to the linked child pages.

## Native Fixtures and IDA Probes

The Chernobog project employs a rigorous testing framework that includes native assembly fixtures and IDA Probes. Native fixtures, such as those found in `tests/vmp_native/` [tests/vmp_native/dataflow.S:1-382](), are hand-crafted assembly code snippets designed to test specific behaviors and edge cases of the x86 abstract interpretation and native analysis engine. These fixtures are compiled and executed independently to establish ground truth.

IDA Probes, implemented as Python scripts following patterns like `ida_*_probe.py` [tests/ida_ownerless_dataflow_probe.py:1-199](), interact with IDA Pro to extract and verify the analysis results produced by the Chernobog plugin. These probes use `run_*/verify_*` harnesses [tests/run_native_dataflow.py:1-164]() to automate the execution of IDA Pro with the plugin, load the compiled fixtures, and then query the plugin's internal state and generated proofs. This allows for systematic validation of the plugin's behavior against the known ground truth established by the native fixtures. Smoke tests, often part of these harnesses, provide quick sanity checks for basic functionality.

For details, see [Native Fixtures and IDA Probes](#6.1).

Sources:
- [tests/vmp_native/dataflow.S:1-382]()
- [tests/ida_ownerless_dataflow_probe.py:1-199]()
- [tests/run_native_dataflow.py:1-164]()
- [tests/run_ida_smoke.py:1-197]()

## Protected Sample Corpora

A crucial aspect of validating Chernobog's deobfuscation capabilities is the use of protected sample corpora. These corpora consist of binaries protected by various obfuscators, including VMP, Hikari, and Morok. The samples are carefully selected to cover a range of obfuscation techniques and architectural variations (e.g., x64 Mach-O, x86 ELF).

The project includes supplied VMP/Hikari/Morok samples, alongside deterministically generated variants, to ensure a broad and reproducible testing base. For instance, `VMP_PAIRED_CORPUS.md` and `VMP_ELF32_CORPUS.md` document the generation and characteristics of these paired corpora [docs/VMP_IMPLEMENTATION.md:15](). Keygen behavior and syscall censuses are often collected from these samples to understand their runtime characteristics, which can then be compared against the plugin's static analysis results. Corpus runners automate the processing of these samples, collecting data and generating reports on the plugin's performance.

For details, see [Protected Sample Corpora](#6.2).

Sources:
- [docs/VMP_IMPLEMENTATION.md:15]()

## Evidence Documents and Implementation Ledger

The `docs/` directory houses the evidence documents and the implementation ledger, which are central to the project's verification methodology. `docs/VMP_*.md` files, such as `VMP_IMPLEMENTATION.md` [docs/VMP_IMPLEMENTATION.md:1-18](), detail the implementation status of various features and link them directly to specific requirements from `VMP_REVIEW.md`.

Accompanying these markdown documents are `*_EVIDENCE.json` files, which store structured, machine-readable evidence collected during testing. These JSON files often contain "capture archives" – snapshots of IDA's state and the plugin's output at critical points during analysis. The `VMP_IMPLEMENTATION` ledger tracks the progress of implementing features outlined in `VMP_REVIEW.md`, highlighting `VMP_REVIEW` gaps where further work or verification is needed. This systematic approach ensures that every claim about the plugin's functionality is traceable and verifiable.

For details, see [Evidence Documents and Implementation Ledger](#6.3).

Sources:
- [docs/VMP_IMPLEMENTATION.md:1-18]()

### Testing Workflow Diagram

```mermaid
graph TD
    A[Native Assembly Fixtures] --> B{Compile & Execute};
    B -- "Ground Truth" --> C[Native Runtime Oracle];
    C --> D[IDA Probes (Python Scripts)];
    D -- "Query Plugin" --> E[Chernobog IDA Plugin];
    E -- "Analysis Results" --> D;
    D -- "Verification" --> F[Test Reports & Evidence JSON];
    F --> G[VMP_IMPLEMENTATION Ledger];
    G --> H[VMP_REVIEW Gaps];

    subgraph "Code Entity Space"
        A -- "tests/vmp_native/dataflow.S" --> B;
        D -- "tests/ida_dataflow_probe.py" --> E;
        D -- "tests/ida_ownerless_dataflow_probe.py" --> E;
        F -- "docs/*_EVIDENCE.json" --> G;
        G -- "docs/VMP_IMPLEMENTATION.md" --> H;
    end

    subgraph "Natural Language Space"
        A_NL[Hand-crafted assembly for specific behaviors]
        C_NL[Independent execution to establish ground truth]
        D_NL[Automated scripts to interact with IDA Pro]
        E_NL[Chernobog plugin's analysis engine]
        F_NL[Structured documentation of test outcomes]
        G_NL[Tracking implementation progress against requirements]
        H_NL[Identified areas needing further work]
    end

    A_NL --> A;
    C_NL --> C;
    D_NL --> D;
    E_NL --> E;
    F_NL --> F;
    G_NL --> G;
    H_NL --> H;
```
Title: Testing Workflow Overview
Sources:
- [tests/vmp_native/dataflow.S]()
- [tests/ida_dataflow_probe.py]()
- [tests/ida_ownerless_dataflow_probe.py]()
- [docs/VMP_IMPLEMENTATION.md]()

### Dataflow Testing Components

```mermaid
graph TD
    A[tests/vmp_native/dataflow.S] --> B(tests/vmp_native/dataflow_main.c);
    B --> C{Native Binary};
    C -- "Execution Output (JSON)" --> D[run_native_dataflow.py];
    D -- "IDA Pro Execution" --> E[IDA Pro + Chernobog Plugin];
    E -- "IDC API Calls" --> F[ida_dataflow_probe.py];
    F -- "Collected Evidence (JSON)" --> D;
    D -- "Report Generation" --> G[Test Report];

    subgraph "Native Fixture Generation"
        A; B; C;
    end

    subgraph "IDA Probe & Verification"
        D; E; F; G;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px

    linkStyle 0 stroke-width:2px,fill:none,stroke:black;
    linkStyle 1 stroke-width:2px,fill:none,stroke:black;
    linkStyle 2 stroke-width:2px,fill:none,stroke:black;
    linkStyle 3 stroke-width:2px,fill:none,stroke:black;
    linkStyle 4 stroke-width:2px,fill:none,stroke:black;
    linkStyle 5 stroke-width:2px,fill:none,stroke:black;
    linkStyle 6 stroke-width:2px,fill:none,stroke:black;
```
Title: Dataflow Testing Component Interaction
Sources:
- [tests/vmp_native/dataflow.S]()
- [tests/vmp_native/dataflow_main.c]()
- [tests/run_native_dataflow.py]()
- [tests/ida_dataflow_probe.py]()

---

