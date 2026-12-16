<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 1 Overview: MiniMax Research Cryptanalysis Portfolio · fetched 2026-12-14 -->

# Overview: MiniMax Research Cryptanalysis Portfolio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/README.md](Cryptography/ARADI/README.md)
- [Cryptography/Blender/README.md](Cryptography/Blender/README.md)
- [Cryptography/COLM/README.md](Cryptography/COLM/README.md)
- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



The MiniMax Research Cryptanalysis Portfolio is a comprehensive collection of independent cryptographic research projects spanning symmetric block ciphers, hash functions, authenticated encryption schemes, post-quantum cryptography candidates, and mechanized formal verification. The repository houses deep cryptanalytic evaluations—such as the `OPTIC` framework on the NSA `ARADI` block cipher, carry-healing and subspace attacks on `Blender`, nonce-respecting forgeries on `COLM`, improved Module-LIP key recovery on `HAWK`, rank-metric attacks on `LOCKER-ROLLO`, primal-shortened ISD attacks on `TII-McEliece`, and Lean 4 formal proofs for `BentSum`. 

Each research project within the portfolio maintains a self-contained structure comprising formal paper documentation and reproducible software artifacts [Cryptography/ARADI/README.md:1-8] [Cryptography/Blender/README.md:1-8] [Cryptography/COLM/README.md:1-8] [Cryptography/HAWK/README.md:1-8]. To maintain consistency across heterogeneous domains, the repository enforces strict structural and execution conventions.

Sources: [Cryptography/ARADI/README.md:1-8](), [Cryptography/Blender/README.md:1-8](), [Cryptography/COLM/README.md:1-8](), [Cryptography/HAWK/README.md:1-8]()

---

## Portfolio Architecture and Project Organization

The repository organizes cryptanalysis projects into distinct directories under common cryptographic categories. Each project directory is partitioned into a `paper/` directory containing the LaTeX manuscript and compiled PDF, and an `artifacts/` directory housing executable attack scripts, C solvers, test vectors, and execution logs. 

For details on the uniform file hierarchy, ignore patterns, and metadata conventions, see [Repository Layout and Conventions](#1.1).

### Portfolio Structure and Code Entities

```mermaid
graph TD
    Root["Root Repository"] --> ARADI["Cryptography/ARADI/"]
    Root --> Blender["Cryptography/Blender/"]
    Root --> COLM["Cryptography/COLM/"]
    Root --> HAWK["Cryptography/HAWK/"]
    
    ARADI --> ARADIPaper["paper/main.tex"]
    ARADI --> ARADIArtifacts["artifacts/run.sh"]
    
    Blender --> BlenderPaper["paper/main.pdf"]
    Blender --> BlenderArtifacts["artifacts/byte_lattice_solver.c"]
    
    COLM --> COLMPaper["paper/main.tex"]
    COLM --> COLMArtifacts["artifacts/algebra.py"]
    
    HAWK --> HAWKPaper["paper/main.tex"]
    HAWK --> HAWKArtifacts["artifacts/build_lambda.py"]

    subgraph "Natural Language Space"
      N1["ARADI Block Cipher Analysis"]
      N2["Blender Hash Collisions"]
      N3["COLM Forgeries"]
      N4["HAWK Key Recovery"]
    end

    N1 --> ARADI
    N2 --> Blender
    N3 --> COLM
    N4 --> HAWK
```
*Sources: [Cryptography/ARADI/README.md:1-8](), [Cryptography/Blender/README.md:1-8](), [Cryptography/COLM/README.md:1-8](), [Cryptography/HAWK/README.md:1-8]()*

---

## Artifact Execution and Reproduction Workflow

To ensure reproducibility of all published complexity claims and attack runtimes, every project includes automated orchestration scripts. These harnesses handle environment setup, dependency acquisition, single-core CPU pinning, and execution mode selection (`--demo`, `--full`, or `--higher-only`).

For instructions on executing attack binaries, fetching third-party dependencies, managing Python environments (`pycryptosat`, `numpy`), and inspecting log outputs, see [Running the Artifacts](#1.2).

### Execution and Artifact Pipeline

```mermaid
graph TD
    User["User Command"] --> RunScript["artifacts/run.sh"]
    RunScript --> Fetch["artifacts/fetch_third_party.sh"]
    Fetch --> Build["C Compilers & Python Runtime"]
    Build --> Exec["Attack Binaries / Scripts"]
    Exec --> Output["artifacts/logs/ & witnesses/"]

    subgraph "Execution Flow"
      RunScript
      Fetch
      Build
      Exec
    end
```
*Sources: [Cryptography/ARADI/README.md:1-8](), [Cryptography/Blender/README.md:1-8]()*

---

---

