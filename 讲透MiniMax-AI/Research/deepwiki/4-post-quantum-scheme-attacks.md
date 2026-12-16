<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 4 Post-Quantum Scheme Attacks · fetched 2026-12-14 -->

# Post-Quantum Scheme Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)
- [Cryptography/HAWK/artifacts/README.md](Cryptography/HAWK/artifacts/README.md)

</details>



This page provides a high-level overview of cryptanalysis research projects targeting post-quantum cryptographic candidates within the MiniMax Research repository. These projects investigate the security margins of post-quantum signature schemes, zero-knowledge proofs, rank-metric public key encryption, and code-based McEliece challenges. 

As a parent page, this document outlines the core methodologies and high-level architecture of each attack suite. For comprehensive technical breakdowns, code walkthroughs, and execution instructions, please refer to the dedicated child pages.

Sources: `Cryptography/HAWK/README.md:1-34` [Cryptography/HAWK/README.md:1-33]()

---

## 4.1 HAWK Key Recovery

**HAWK** (*ASIACRYPT 2022*) is a post-quantum lattice signature scheme based on the Module Lattice Isomorphism Problem ($\mathsf{Module\text{-}LIP}$) and was a Round-3 candidate in the NIST PQC Additional Digital Signature Standardization Process. Our cryptanalysis introduces an algebraic sublattice refinement and exact Cholesky preconditioning pipeline that reduces the estimated security across all HAWK parameter sets (`HAWK-256`, `HAWK-512`, and `HAWK-1024`). By enforcing the public parity congruence $V_\tau \equiv I_2 \pmod 2$ prior to lattice reduction, we isolate an index-$2^{n-1}$ sublattice $\Lambda' \subset \Lambda_\tau$ containing $\pm V_\tau$ as the unique shortest vector pair, significantly dropping the required BKZ block sizes and gate complexities.

For details, see [HAWK Key Recovery](#4.1).

```mermaid
title "HAWK Key Recovery Pipeline Architecture"
graph TD
    subgraph "NaturalLanguageSpace"
        A["Public Key Parser"] --> B["Sublattice Constructor"]
        B --> C["Cholesky Preconditioner"]
        C --> D["Sieve Tour Solver"]
        D --> E["Tau-Tower Descent"]
    end
    subgraph "CodeEntitySpace"
        F["data/pk.bin"] --> G["chain/common.py"]
        G --> H["chain/estimate_security.py"]
        H --> I["chain/g6k_tour.py"]
        I --> J["chain/recover.py"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: `Cryptography/HAWK/README.md:10-21` [Cryptography/HAWK/README.md:10-21](), `Cryptography/HAWK/artifacts/README.md:1-36` [Cryptography/HAWK/artifacts/README.md:1-36]()

---

## 4.2 SBC-VOLE Single-Signature Key Recovery

The **SBC-VOLE** cryptanalysis suite targets zero-knowledge-based signature schemes instantiated with Vector Oblivious Linear Evaluation (VOLE) primitives. The research artifacts investigate single-signature key recovery vulnerabilities through a combination of heuristic code-word distinguishers, algebraic key recovery loops, and protocol repair verification modules. 

The framework evaluates the leakage profile of single execution transcripts, examining how algebraic constraints on VOLE correlation checks can be exploited to partially or fully recover secret signing keys.

For details, see [SBC-VOLE Single-Signature Key Recovery](#4.2).

Sources: `Cryptography/HAWK/README.md:1-12` [Cryptography/HAWK/README.md:1-12]()

---

## 4.3 LOCKER / ROLLO Algebraic MinRank Attacks

The **LOCKER** and **ROLLO** KEM cryptanalysis project focuses on rank-metric cryptography, specifically targeting code-based schemes relying on the hardness of the MinRank problem and rank-metric syndrome decoding. The attack artifacts explore structural weaknesses in quasi-cyclic and rank-metric public keys through specialized algebraic solvers, ciphertext attack vectors, and systematic complexity barrier benchmarks.

The tooling evaluates the feasibility of algebraic system solvers and rank-support recovery algorithms against recommended parameter sets.

For details, see [LOCKER / ROLLO Algebraic MinRank Attacks](#4.3).

Sources: `Cryptography/HAWK/README.md:1-15` [Cryptography/HAWK/README.md:1-15]()

---

## 4.4 TII-McEliece Goppa Key Recovery

The **TII-McEliece** challenge project targets binary Goppa code-based public-key cryptosystems submitted to the Technology Innovation Institute (TII) Track-2 challenges. The cryptanalytic strategy employs primal-shortened Information Set Decoding (ISD) and hover fiber recovery techniques to extract secret Goppa polynomials and support structures from public generator matrices.

```mermaid
title "TII-McEliece Challenge Resolution Flow"
graph TD
    subgraph "NaturalLanguageSpace"
        K["Challenge Instance"] --> L["Route A: Shortened ISD"]
        K --> M["Route B: Hover Fiber Recovery"]
        L --> N["Witness Verification"]
        M --> N
    end
    subgraph "CodeEntitySpace"
        O["tii_runner.py"] --> P["goppa_attack.py"]
        O --> Q["hovlib.py"]
        P --> R["verify_witnesses_pure.py"]
        Q --> R
    end
    K -.-> O
    L -.-> P
    M -.-> Q
    N -.-> R
```

The evaluation pipeline is divided into distinct computational routes and automated challenge harnesses:
- **Route A: Shortened ISD Solvers** — Leverages `goppa_attack.py`, `minwords_mt.c`, and `rankmask.cpp` for minimum-weight-word search and shortened ISD optimization. [Route A: Shortened ISD Solvers](#4.4.1)
- **Route B: Hover Fiber Recovery** — Employs `hovlib.py`, `hover_direction.py`, `hover_fibers.py`, and `bitsolve.py` for structural fiber analysis. [Route B: Hover Fiber Recovery](#4.4.2)
- **Challenge Runner and Witness Verification** — Orchestrated via `tii_runner.py` and validated through `verify_witnesses_pure.py` against 206 Track-2 challenge instances. [Challenge Runner and Witness Verification](#4.4.3)

For details, see [TII-McEliece Goppa Key Recovery](#4.4).

Sources: `Cryptography/HAWK/README.md:1-15` [Cryptography/HAWK/README.md:1-15]()

---

