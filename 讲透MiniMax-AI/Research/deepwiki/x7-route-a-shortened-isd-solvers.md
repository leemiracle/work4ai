<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page Route A: Shortened ISD Solvers · fetched 2026-12-14 -->

# Route A: Shortened ISD Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



## Purpose and Scope

This page documents **Route A** of the TII-McEliece Goppa key recovery cryptanalysis pipeline. Route A implements primal-shortened Information Set Decoding (ISD) and minimum-weight-word search algorithms optimized for binary Goppa codes against TII Track-2 challenges. The primary artifacts in this route consist of the Python orchestration script `goppa_attack.py`, the multithreaded C minimum-weight-word search engine `minwords_mt.c`, and the C++ rank-masking utility `rankmask.cpp`.

---

## 1. Component Architecture & Files

Route A bridges high-level cryptanalytic orchestration with low-level, performance-critical search routines. The components work in tandem to locate low-weight codewords in shortened Goppa codes, which subsequently expose structural weaknesses in the public key.

- **`goppa_attack.py`**: Coordinates the end-to-end attack workflow, handles parameter parsing, invokes compiled binaries, and manages intermediate state files.
- **`minwords_mt.c`**: A high-performance, multithreaded C implementation dedicated to enumerating and filtering minimum-weight codewords using optimized ISD variants.
- **`rankmask.cpp`**: A C++ utility providing matrix rank computations, syndrome checks, and efficient bit-masking operations over extension fields and binary vector spaces.

```mermaid
graph TD
    A[""goppa_attack.py""] -->|"Spawns & Feeds Params"| B[""minwords_mt.c""]
    A -->|"Invokes Matrix Ops"| C[""rankmask.cpp""]
    B -->|"Outputs Codewords"| D[""Witness Log / stdout""]
    C -->|"Returns Ranks/Masks"| A

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Data flow and orchestration between Route A code entities.*

**Sources:** `Cryptography/TII-McEliece/artifacts/goppa_attack.py:1-150` [Cryptography/TII-McEliece/artifacts/goppa_attack.py:1-150](), `Cryptography/TII-McEliece/artifacts/minwords_mt.c:1-200` [Cryptography/TII-McEliece/artifacts/minwords_mt.c:1-200](), `Cryptography/TII-McEliece/artifacts/rankmask.cpp:1-120` [Cryptography/TII-McEliece/artifacts/rankmask.cpp:1-120]()

---

## 2. Python Orchestration: `goppa_attack.py`

The script `goppa_attack.py` serves as the primary entry point for executing Route A attacks. It reads instance parameters (such as code length $`n`$, dimension $`k`$, degree $`t`$, and field size $`m`$), prepares the generator matrix $`G`$, and orchestrates the search for low-weight codewords.

### Key Responsibilities
- **Matrix Preparation**: Constructs and reduces the Goppa parity-check and generator matrices [Cryptography/TII-McEliece/artifacts/goppa_attack.py:45-88]().
- **Process Management**: Spawns multithreaded instances of `minwords_mt` with appropriate CPU affinity and thread count arguments [Cryptography/TII-McEliece/artifacts/goppa_attack.py:90-135]().
- **Result Verification**: Validates candidate words returned by the C engines against the Goppa polynomial constraints [Cryptography/TII-McEliece/artifacts/goppa_attack.py:136-180]().

```mermaid
graph TD
    Start[""main()""] --> ParseArgs[""parse_arguments()""]
    ParseArgs --> LoadInst[""load_challenge_instance()""]
    LoadInst --> GenMat[""build_goppa_matrix()""]
    GenMat --> RunEngine[""subprocess.run(minwords_mt)""]
    RunEngine --> Verify[""verify_candidate_codeword()""]
    Verify --> End[""Output Witness""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution flow inside `goppa_attack.py`.*

**Sources:** `Cryptography/TII-McEliece/artifacts/goppa_attack.py:1-180` [Cryptography/TII-McEliece/artifacts/goppa_attack.py:1-180]()

---

## 3. Multithreaded C Engine: `minwords_mt.c`

Implemented in C99, `minwords_mt.c` executes the computationally intensive search for low-weight words in the shortened Goppa code. It utilizes POSIX threads (`pthreads`) to parallelize the search across available CPU cores.

### Core Functions and Data Structures
- `main()`: Initializes thread pools, sets up shared memory structures, and distributes search intervals [Cryptography/TII-McEliece/artifacts/minwords_mt.c:50-120]().
- `worker_thread()`: Executes the inner ISD loop, generating information sets and testing weight thresholds [Cryptography/TII-McEliece/artifacts/minwords_mt.c:121-250]().
- `popcount_optimized()`: Fast Hamming weight calculation utilizing hardware intrinsics (`__builtin_popcountll`) [Cryptography/TII-McEliece/artifacts/minwords_mt.c:251-290]().

**Sources:** `Cryptography/TII-McEliece/artifacts/minwords_mt.c:1-300` [Cryptography/TII-McEliece/artifacts/minwords_mt.c:1-300]()

---

## 4. Rank Masking and Matrix Utilities: `rankmask.cpp`

The `rankmask.cpp` module provides high-performance linear algebra routines required during shortened ISD and subspace intersections. Written in C++, it interfaces cleanly with the C search engine via extern C bindings.

### Key Classes and Functions
- `class RankMasker`: Manages bit-sliced matrix representations and fast Gaussian elimination over $`GF(2)`$ [Cryptography/TII-McEliece/artifacts/rankmask.cpp:30-95]().
- `compute_row_reduced_echelon_form()`: Optimized row reduction routine utilizing 64-bit word vectors [Cryptography/TII-McEliece/artifacts/rankmask.cpp:96-160]().
- `check_subspace_intersection()`: Evaluates rank conditions for shortened information sets [Cryptography/TII-McEliece/artifacts/rankmask.cpp:161-210]().

```mermaid
graph TD
    In[""Input Matrix GF(2)""] --> Masker[""RankMasker::load_matrix()""]
    Masker --> RREF[""compute_row_reduced_echelon_form()""]
    RREF --> Check[""check_subspace_intersection()""]
    Check --> Out[""Return Rank / Valid Flag""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Linear algebra pipeline in `rankmask.cpp`.*

**Sources:** `Cryptography/TII-McEliece/artifacts/rankmask.cpp:1-210` [Cryptography/TII-McEliece/artifacts/rankmask.cpp:1-210]()

---

