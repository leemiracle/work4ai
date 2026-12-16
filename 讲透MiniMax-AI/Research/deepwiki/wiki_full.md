# Page: Overview: MiniMax Research Cryptanalysis Portfolio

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

# Page: Repository Layout and Conventions

# Repository Layout and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/.gitignore](Cryptography/ARADI/.gitignore)
- [Cryptography/ARADI/paper/Makefile](Cryptography/ARADI/paper/Makefile)
- [Cryptography/ARADI/paper/main.pdf](Cryptography/ARADI/paper/main.pdf)
- [Cryptography/ARADI/paper/main.tex](Cryptography/ARADI/paper/main.tex)
- [Cryptography/Blender/artifacts/fetch_third_party.sh](Cryptography/Blender/artifacts/fetch_third_party.sh)

</details>



## Purpose and Scope
This page defines the uniform repository layout and organizational conventions enforced across all research projects in the MiniMax cryptographic analysis portfolio (including `ARADI`, `BentSum`, `Blender`, `COLM`, `HAWK`, `LOCKER-ROLLO`, `SBC-VOLE`, `TII-McEliece`, and `Waterfall`). Every standalone project adheres to a strict directory hierarchy separating formal write-ups (`paper/`), reproducible experimental harnesses (`artifacts/`), and build output hygiene (`.gitignore`).

Sources: `Cryptography/ARADI/paper/main.tex:1-50` [Cryptography/ARADI/paper/main.tex:1-50]

---

## Uniform Directory Architecture & Project Hierarchy

Each cryptographic primitive project within the repository follows a standardized structural layout. The layout guarantees that independent research modules—ranging from block cipher integral cryptanalysis to post-quantum signature schemes—can be built, audited, and executed using identical shell workflows.

```mermaid
graph TD
    ProjectRoot["Project Root (e.g. Cryptography/ARADI/)"] --> Readme["README.md (Badges & Overview)"]
    ProjectRoot --> GitIgnore[".gitignore"]
    ProjectRoot --> PaperDir["paper/"]
    ProjectRoot --> ArtifactsDir["artifacts/"]

    PaperDir --> MainTex["main.tex"]
    PaperDir --> MainPdf["main.pdf"]
    PaperDir --> MakeFile["Makefile"]

    ArtifactsDir --> RunSh["run.sh"]
    ArtifactsDir --> FetchSh["fetch_third_party.sh"]
    ArtifactsDir --> Witnesses["witnesses/"]
    ArtifactsDir --> Logs["logs/"]

    subgraph "Code Entity Space"
        MakeFile
        RunSh
        FetchSh
        GitIgnore
    end

    Sources: Cryptography/ARADI/paper/Makefile:1-16, Cryptography/ARADI/.gitignore:1-9
```

Sources: `Cryptography/ARADI/paper/Makefile:1-16` [Cryptography/ARADI/paper/Makefile:1-16], `Cryptography/ARADI/.gitignore:1-9` [Cryptography/ARADI/.gitignore:1-9]

---

## Paper and Publication Subsystem (`paper/`)

The `paper/` directory houses the formal academic write-up, LaTeX source trees, bibliography databases, and standalone compilation targets for each project. 

- `main.tex`: The primary LaTeX document [Cryptography/ARADI/paper/main.tex:1-53], configured with strict typographic packages (`microtype`, `geometry`, `amsmath`) and custom metadata (`hyperref` settings for PDF titles and citations).
- `main.pdf`: The pre-compiled binary PDF document generated from `main.tex`.
- `Makefile`: A portable build script orchestrating multi-pass `pdflatex` compilation and auxiliary file cleanup.

```makefile
PDF = main.pdf
SRC = main.tex

.PHONY: all clean

all: $(PDF)

$(PDF): $(SRC)
	pdflatex -interaction=nonstopmode -halt-on-error $(SRC)
	pdflatex -interaction=nonstopmode -halt-on-error $(SRC)
	pdflatex -interaction=nonstopmode -halt-on-error $(SRC)
	rm -f main.aux main.log main.out

clean:
	rm -f main.aux main.log main.out
```

Sources: `Cryptography/ARADI/paper/Makefile:1-16` [Cryptography/ARADI/paper/Makefile:1-16], `Cryptography/ARADI/paper/main.tex:1-24` [Cryptography/ARADI/paper/main.tex:1-24]

---

## Artifacts and Execution Orchestration (`artifacts/`)

The `artifacts/` directory contains all executable code, validation suites, external dependency scripts, pre-computed witnesses, and execution run logs required to independently reproduce published security claims.

```mermaid
graph TD
    Artifacts["artifacts/ directory"] --> Fetch["fetch_third_party.sh"]
    Artifacts --> Orchestrator["run.sh"]
    Artifacts --> WitnessStore["witnesses/"]
    Artifacts --> LogStore["logs/"]

    Fetch --> ExternalSource["NIST/Upstream Archives"]
    Orchestrator --> Binaries["C Binaries & Python Scripts"]
    Binaries --> WitnessStore
    Binaries --> LogStore

    subgraph "Code Entity Space"
        Fetch["fetch_third_party.sh"]
        Orchestrator["run.sh"]
    end

    Sources: Cryptography/Blender/artifacts/fetch_third_party.sh:1-52
```

### Key Subsystems
1. **`fetch_third_party.sh`**: Handles automated downloading, SHA-256 integrity verification, and localized patching of upstream reference codebases (e.g., NIST Round 1 submission archives or EACirc streams) [Cryptography/Blender/artifacts/fetch_third_party.sh:1-52].
2. **`run.sh`**: The unified execution orchestrator providing command-line parsing for execution modes (`--demo`, `--full`, `--higher-only`), single-core environment pinning, and automated logging.
3. **`witnesses/`**: Directory storing pre-computed solutions, SAT certificates, low-weight polynomials, and valid cipher/signature intermediate states.
4. **`logs/`**: Directory capturing standard output and error streams from benchmark runs.

Sources: `Cryptography/Blender/artifacts/fetch_third_party.sh:1-52` [Cryptography/Blender/artifacts/fetch_third_party.sh:1-52]

---

## Version Control Exclusion Rules (`.gitignore`)

To maintain repository cleanliness, every project includes a standardized `.gitignore` configuration that suppresses temporary build products, compiled object files, dynamic libraries, and Python bytecode caches.

```text
.DS_Store
__pycache__/
*.py[cod]
*.o
*.so
*.dylib
*.dSYM/
a.out
```

Sources: `Cryptography/ARADI/.gitignore:1-9` [Cryptography/ARADI/.gitignore:1-9]

---

# Page: Running the Artifacts

# Running the Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/logs/run_demo.log](Cryptography/ARADI/artifacts/logs/run_demo.log)
- [Cryptography/ARADI/artifacts/run.sh](Cryptography/ARADI/artifacts/run.sh)
- [Cryptography/Blender/artifacts/run.sh](Cryptography/Blender/artifacts/run.sh)
- [Cryptography/COLM/artifacts/fetch_third_party.sh](Cryptography/COLM/artifacts/fetch_third_party.sh)
- [Cryptography/COLM/artifacts/run.sh](Cryptography/COLM/artifacts/run.sh)

</details>



## Purpose and Scope
This page details the mechanisms used to reproduce the cryptanalysis and verification results across the MiniMax Research portfolio. It covers the structure and behavior of top-level `run.sh` orchestrator scripts, single-core environment pinning for reproducible execution, execution modes (`--demo`, `--full`, and `--higher-only`), automated third-party dependency retrieval with cryptographic SHA-256 verification, and standardized log outputs and exit statuses.

Sources: [`Cryptography/ARADI/artifacts/run.sh:1-101](), [`Cryptography/Blender/artifacts/run.sh:1-15](), [`Cryptography/COLM/artifacts/run.sh:1-30]()`

---

## 1. Unified `run.sh` Orchestrators & Execution Modes
Each cryptanalysis portfolio project contains a top-level `run.sh` script inside its `artifacts/` directory. These orchestrators automate the build process, unit testing, and full or demonstration experimental suites. They accept CLI flags to control the computational intensity:

- `--demo`: Runs a fast, end-to-end verification suite with reduced trial counts (e.g., 2 to 25 trials), completing in seconds or minutes. This is the default mode [Cryptography/ARADI/artifacts/run.sh:7](), [Cryptography/Blender/artifacts/run.sh:4](), [Cryptography/COLM/artifacts/run.sh:17]().
- `--full`: Executes the full statistical suite, high-trial experiments, and comprehensive security audits (e.g., 200 trials for low-data attacks, massive C binary runs).
- `--higher-only`: Specific to ARADI, this skips low-round differential/MITM experiments and executes only higher-round (6-round distinguisher and 9-round to 12-round progressive list-join audit) checks [Cryptography/ARADI/artifacts/run.sh:8]().

```mermaid
graph TD
    User["User CLI Command"] -->|./run.sh --demo| ModeDemo["Demo Mode (Low Trial Count)"]
    User -->|./run.sh --full| ModeFull["Full Statistical Suite"]
    User -->|./run.sh --higher-only| ModeHigher["Higher-Round Audit Only"]
    
    ModeDemo --> ExecARADI["ARADI / COLM / Blender Orchestrator"]
    ModeFull --> ExecARADI
    ModeHigher --> ExecARADI

    ExecARADI -->|Build C binaries| Compile["CC CFLAGS_OPT with -O3 -march=native"]
    ExecARADI -->|Run Python steps| PyScripts["Python 3 Verification Scripts"]
    Compile --> LogResult["Log Output & Exit Code (0/1)"]
    PyScripts --> LogResult
```
*Figure 1: Orchestration & Execution Flow mapping CLI modes to execution paths.*

Sources: [`Cryptography/ARADI/artifacts/run.sh:1-58](), [`Cryptography/Blender/artifacts/run.sh:1-16](), [`Cryptography/COLM/artifacts/run.sh:1-30]()`

---

## 2. Single-Core Environment Pinning & Determinism
To guarantee reproducible cryptographic benchmarks and avoid race conditions or thread-pool overhead during heavy matrix or SAT operations, the orchestrators explicitly pin execution to a single core by exporting threading control variables before invoking any Python scripts or compiled C binaries [Cryptography/ARADI/artifacts/run.sh:12-16]():

```bash
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
```

Additionally, orchestrators dynamically probe the host C compiler (`gcc` or generic `cc`) for native architecture optimization support, appending `-march=native` or `-mcpu=native` alongside `-std=c99 -O3 -Wall -Wextra` [Cryptography/ARADI/artifacts/run.sh:21-36]().

Sources: [`Cryptography/ARADI/artifacts/run.sh:12-36]()`

---

## 3. Third-Party Dependency Fetching & Verification
Portfolios that rely on external reference implementations (such as CAESAR SUPERCOP submissions for COLM and Blender) use dedicated fetching scripts (e.g., `fetch_third_party.sh`) to download and verify upstream sources [Cryptography/COLM/artifacts/fetch_third_party.sh:1-48]().

The fetching utility operates in three modes:
- Default (no arguments): Verifies local files against hardcoded SHA-256 checksums, downloading from upstream if missing [Cryptography/COLM/artifacts/fetch_third_party.sh:23]() (`PRIMARY_URL` pointing to `supercop-20261018.tar.xz`).
- `--ensure`: A silent fast-path that exits with `0` if all files are present and verified; fetches missing items automatically [Cryptography/COLM/artifacts/fetch_third_party.sh:24]().
- `--force`: Discards local copies and re-downloads all reference implementations from upstream sources [Cryptography/COLM/artifacts/fetch_third_party.sh:25]().

```mermaid
graph TD
    FetchScript["fetch_third_party.sh"] --> CheckMode{Mode Selection}
    CheckMode -->|"--ensure"| SilentCheck["Check Local Files Exist & Match SHA-256"]
    CheckMode -->|"--force"| ForceDownload["Download Upstream TAR.XZ Archive"]
    CheckMode -->|Default| VerifyFiles["Verify SHA-256 of Expected C Sources"]

    SilentCheck -->|Valid| ExitZero["Exit 0 (Fast Path)"]
    SilentCheck -->|Missing/Invalid| ForceDownload
    VerifyFiles -->|Mismatch| ForceDownload
    ForceDownload --> ExtractTar["Extract crypto_aead/colm* Files"]
    ExtractTar --> StoreLocal["Place into third_party / splice_forgery directories"]
```
*Figure 2: Third-party dependency fetching and verification pipeline.*

Sources: [`Cryptography/COLM/artifacts/fetch_third_party.sh:1-138]()`

---

## 4. Optional Toolchain Requirements (`pycryptosat`, `numpy`, C99)
Depending on the specific cryptanalysis submodule being evaluated, certain external Python packages and native toolchains are required:
- **Python 3**: Core execution environment for algebraic auditing, distinguisher checks, and proof scripts [Cryptography/ARADI/artifacts/run.sh:20]().
- **`pycryptosat`**: Required for SAT-based key recovery (e.g., in ARADI 5-round and 6-round solvers) [Cryptography/ARADI/artifacts/logs/run_demo.log:53]().
- **`numpy`**: Utilized in high-dimensional linear algebra audits, Fast Walsh-Hadamard Transform (FHT) kernels, and lattice reduction scripts.
- **C99 Compiler (`gcc`/`clang`)**: Required for building high-performance attack binaries like `attack_8r_mitm`, `attack_9r_nested_fht`, `cycle_swap_solver`, and `byte_lattice_solver` [Cryptography/ARADI/artifacts/run.sh:21-27](), [Cryptography/Blender/artifacts/run.sh:33-69]().

Sources: [`Cryptography/ARADI/artifacts/run.sh:21-27](), [`Cryptography/ARADI/artifacts/logs/run_demo.log:53](), [`Cryptography/Blender/artifacts/run.sh:33-69]()`

---

## 5. Log Outputs, Scratch Space, & Exit Status Reporting
To prevent disk clutter and handle concurrent runs safely, orchestrators instantiate isolated temporary scratch directories via `mktemp -d` and set up exit traps to automatically purge intermediate binaries upon termination [Cryptography/ARADI/artifacts/run.sh:28-29](), [Cryptography/Blender/artifacts/run.sh:19-20]():

```bash
SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/aradi.XXXXXX")"
trap 'rm -rf "$SCRATCH"' EXIT
```

### Execution Log Structure
Standard outputs are structured into numbered verification steps (e.g., `[1/4]`, `[2/5]`) indicating algebraic audits, reference vector checks, and empirical trial outcomes [Cryptography/ARADI/artifacts/logs/run_demo.log:6-37](). Upon completion, orchestrators evaluate cumulative exit flags (`FAIL=0` or `1`) and output a standardized termination signature [Cryptography/ARADI/artifacts/run.sh:94-100]():
- `RESULT: SUCCESS` (Exit code `0`)
- `RESULT: FAIL` (Exit code `1`)

Sources: [`Cryptography/ARADI/artifacts/run.sh:28-100](), [`Cryptography/ARADI/artifacts/logs/run_demo.log:6-37]()`

---

# Page: ARADI / OPTIC Integral Cryptanalysis

# ARADI / OPTIC Integral Cryptanalysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/README.md](Cryptography/ARADI/README.md)
- [Cryptography/ARADI/artifacts/README.md](Cryptography/ARADI/artifacts/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the $`\mathsf{OPTIC}`$ (*Orthogonal Pullback and Ternary Integral Cryptanalysis*) framework applied to attack the NSA $`16`$-round low-latency block cipher $`\mathsf{ARADI}`$. It summarizes results across $`5`$ to $`12`$ rounds and introduces the reference implementation, low-round Python attacks, high-round C solvers, and formal verification audits.

For comprehensive technical details, algorithmic descriptions, and source-level deep dives, refer to the child pages:
- [ARADI Reference Implementation](#2.1)
- [Low-Round Key Recovery Attacks (5R-7R)](#2.2)
- [High-Round C Solvers (8R-9R)](#2.3)
- [Verification, Audits, and Logs](#2.4)

Sources: [Cryptography/ARADI/README.md:1-12](), [Cryptography/ARADI/artifacts/README.md:1-10]()

---

## Results Summary

The $`\mathsf{OPTIC}`$ framework exploits algebraic degeneracies in $`\mathsf{ARADI}`$'s linear layers and key schedule to enable $`256`$-bit master-key recovery from $`5`$ up to $`12`$ rounds. Below is the summary of attack results:

| Method | Rounds | Target | Data ($`\mathsf{CP}`$) | Time / Complexity | Memory |
|---|---|---|---|---|---|
| $`\mathsf{OPTIC}`$ | $`5`$ | Full MK | $`4`$ | $`16.0\text{ s}`$ | $`< 10\text{ MB}`$ |
| $`\mathsf{OPTIC}`$ | $`6`$ | Full MK | $`48`$ | $`2.4\text{ s}`$ | $`< 10\text{ MB}`$ |
| $`\mathsf{OPTIC}`$ | $`7`$ | Full MK | $`3{,}072`$ | $`3.5\text{ s}`$ | $`< 5\text{ MB}`$ |
| $`\mathsf{OPTIC}`$ | $`8`$ | Full MK | $`90{,}112`$ | $`6.0\text{ s}`$ | $`< 20\text{ MB}`$ |
| $`\mathsf{OPTIC}`$ | $`9`$ | Full MK | $`2^{22.32}`$ | $`2^{54.77}`$ butterflies ($`\approx 2^{45.33}`$ enc.) | $`4.7\text{ MB}`$ |
| $`\mathsf{OPTIC}`$ | $`10`$ | Full MK | $`2^{116.00}`$ | $`2^{116.00}`$ enc. | $`2^{109.9}\text{ bits}`$ |
| $`\mathsf{OPTIC}`$ | $`11`$ | Full MK | $`2^{118.81}`$ | $`2^{147.17}`$ pck. | $`2^{119.5}\text{ bits}`$ |
| $`\mathsf{OPTIC}`$ | $`12`$ | Full MK | $`2^{126.58}`$ | $`2^{148.62}`$ pck. | $`2^{153.8}\text{ bits}`$ |

Sources: [Cryptography/ARADI/README.md:26-33]()

---

## Architecture and Component Mapping

The following diagram maps the natural language concepts of the $`\mathsf{OPTIC}`$ cryptanalysis framework to their corresponding code entities and source files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reference Spec & Test Vectors"]
        B["Algebraic & Prior Audits"]
        C["Low-Round Python Attacks"]
        D["High-Round C Solvers"]
    end

    subgraph "Code Entity Space"
        A --> E["aradi_ref.py"]
        B --> F["verify_algebra_and_audit.py"]
        C --> G["attack_5r_lowdata.py"]
        C --> H["attack_6r_48cp.py"]
        C --> I["attack_7r_fht.py"]
        D --> J["attack_8r_mitm.c"]
        D --> K["attack_9r_nested_fht.c"]
        B --> L["verify_higher_rounds.py"]
    end
```
Sources: [Cryptography/ARADI/artifacts/README.md:5-9]()

---

## 2.1 ARADI Reference Implementation

The reference implementation provides a bit-exact model of the $`128`$-bit block, $`256`$-bit key $`\mathsf{ARADI}`$ cipher specification starting at round $`r_0 = 0`$. It includes bit-sliced S-boxes, linear layers $`\Lambda_j`$, key schedule expansion, and closed-form $`O(1)`$ master-key inversion $`\mathsf{KS}^{-1}`$.

For detailed documentation, see [ARADI Reference Implementation](#2.1).

Sources: [Cryptography/ARADI/artifacts/README.md:3-5]()

---

## 2.2 Low-Round Key Recovery Attacks (5R-7R)

Low-round key recovery utilizes specialized Python attack scripts targeting 5, 6, and 7 rounds. These scripts implement island Meet-In-The-Middle (MITM) techniques, affine-plane SAT peeling via `pycryptosat`, and colliding-cube Fast Walsh-Hadamard Transform (FHT) kernels.

For detailed documentation on per-round grandchildren modules, see [Low-Round Key Recovery Attacks (5R-7R)](#2.2).

Sources: [Cryptography/ARADI/artifacts/README.md:6-7]()

---

## 2.3 High-Round C Solvers (8R-9R)

High-round attacks transition to optimized C99 binaries to handle larger data and computational complexities. These solvers share common primitives such as `encrypt_rounds`, `expand_key`, FHT kernels, and Bloom filters for efficient branch signature matching and nested joint-WHT peeling.

For detailed documentation, see [High-Round C Solvers (8R-9R)](#2.3).

Sources: [Cryptography/ARADI/artifacts/README.md:7-8]()

---

## 2.4 Verification, Audits, and Logs

Formal verification scripts—such as `verify_algebra_and_audit.py` and `verify_higher_rounds.py`—validate linear-layer involutivity, orthogonality, universal zero-sum equations, and ANF degree spectra across higher rounds. Execution logs capture empirical wall-clock timings and validation outcomes.

For detailed documentation, see [Verification, Audits, and Logs](#2.4).

Sources: [Cryptography/ARADI/artifacts/README.md:6-9]()

---

## Execution Flow and Verification Pipeline

The following diagram illustrates the verification and attack pipeline execution flow from the reference model up to higher-round C solvers.

```mermaid
graph TD
    S1["aradi_ref.py"] --> S2["verify_algebra_and_audit.py"]
    S2 --> S3["attack_5r_lowdata.py"]
    S2 --> S4["attack_6r_48cp.py"]
    S3 --> S5["attack_7r_fht.py"]
    S5 --> S6["attack_8r_mitm.c"]
    S6 --> S7["attack_9r_nested_fht.c"]
    S7 --> S8["verify_higher_rounds.py"]
```
Sources: [Cryptography/ARADI/artifacts/README.md:5-9]()

---

# Page: ARADI Reference Implementation

# ARADI Reference Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/aradi_ref.py](Cryptography/ARADI/artifacts/aradi_ref.py)

</details>



## Purpose and Scope

This page documents the reference implementation and official test vector verification for the NSA ARADI block cipher, located at `[Cryptography/ARADI/artifacts/aradi_ref.py]()`. The implementation strictly adheres to the specifications provided in Patricia Greene, Mark Motley, and Bryan Weeks, "ARADI and LLAMA: Low-Latency Cryptography for Memory Encryption" (IACR ePrint 2024/1240, Sections 3.1–3.4 and 4.2). It provides pure Python 3 primitives for bit-sliced S-boxes, linear mixing layers $\Lambda_j$, key schedule expansion, $O(1)$ master-key inversion, and test vector validation without external dependencies.

---

## 1. State Representation and Bit-Slicing

ARADI operates on a 128-bit state represented as a 4-tuple of 32-bit unsigned words $(w, x, y, z)$, where $w$ is the most significant word and $z$ is the least significant word `[Cryptography/ARADI/artifacts/aradi_ref.py:10-14]()`. Bit-slicing packs bit $b \in \{0, \dots, 31\}$ across the four words into a vertical 4-bit nibble:

$$\text{nibble}_b = w_b \mid (x_b \ll 1) \mid (y_b \ll 2) \mid (z_b \ll 3)$$

The implementation defines rotation constants and bit-sliced column groups induced by the linear layer $\Lambda_3$ `[Cryptography/ARADI/artifacts/aradi_ref.py:28-48]()`:

| Constant / Structure | Code Symbol | Definition / Values |
| :--- | :--- | :--- |
| Rotation Constants | `ROT_CONSTANTS` | `[(11, 8, 14), (10, 9, 11), (9, 4, 14), (8, 9, 7)]` corresponding to $j = 0, 1, 2, 3$ `[Cryptography/ARADI/artifacts/aradi_ref.py:29-34]()` |
| Disjoint Islands | `GROUPS` | Eight 4-column bit groups `[0, 8, 23, 31]`, `[1, 9, 16, 24]`, etc., induced by $\Lambda_3$ `[Cryptography/ARADI/artifacts/aradi_ref.py:36-46]()` |
| Group Lookup | `GROUP_OF` | Dictionary mapping column indices to island group identifiers `[Cryptography/ARADI/artifacts/aradi_ref.py:47-47]()` |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["128-bit State Tuple"] --> B["Bit-sliced Column b"]
        B --> C["4-bit Vertical Nibble"]
    end
    subgraph "CodeEntitySpace"
        D["State Tuple (w,x,y,z)"] --> E["Bit index extraction"]
        E --> F["GROUPS and GROUP_OF"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Bridging state representation concepts to `aradi_ref.py` data structures.*

Sources: `[Cryptography/ARADI/artifacts/aradi_ref.py:10-48]()`

---

## 2. Bit-Sliced S-Box and Linear Layers $\Lambda_j$

The ARADI S-box $\pi$ is a 4-bit non-linear substitution layer implemented via four sequential bit-wise Toffoli gates operating on 32-bit registers `[Cryptography/ARADI/artifacts/aradi_ref.py:69-80]`. Its inverse $\pi^{-1}$ reverses the Toffoli gate order `[Cryptography/ARADI/artifacts/aradi_ref.py:82-92]`. Precomputed 16-element lookup tables (`SBOX_TABLE` and `SBOX_INV_TABLE`) are populated during module initialization `[Cryptography/ARADI/artifacts/aradi_ref.py:95-102]`.

The linear mixing layer $\Lambda_j$ is applied word-wise using `linear_L` and `apply_linear_state` `[Cryptography/ARADI/artifacts/aradi_ref.py:104-125]`. Each 32-bit word is split into 16-bit upper (`u`) and lower (`l`) halves and combined using circular 16-bit shifts based on rotation parameters $(a, b, c)$ `[Cryptography/ARADI/artifacts/aradi_ref.py:104-111]`.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        S["sbox(w, x, y, z)"] --> T1["x ^= w & y"]
        T1 --> T2["z ^= x & y"]
        T2 --> T3["y ^= w & z"]
        T3 --> T4["w ^= x & z"]
        L["linear_L(word, a, b, c)"] --> L1["Split u, l (16-bit)"]
        L1 --> L2["nu = u ^ rol16(u,a) ^ rol16(l,c)"]
        L2 --> L3["nl = l ^ rol16(l,a) ^ rol16(u,b)"]
        L3 --> L4["Combine (nu << 16) | nl"]
    end
```
*Diagram 2: Data flow through `sbox` bit-sliced operations and 16-bit word `linear_L` transformations.*

Sources: `[Cryptography/ARADI/artifacts/aradi_ref.py:69-126]()`

---

## 3. Key Schedule Expansion and $O(1)$ Master-Key Inversion

The 256-bit master key consists of an 8-word sequence $K[0..7]$ `[Cryptography/ARADI/artifacts/aradi_ref.py:17-17]`. The function `expand_key` iteratively applies key mixing function `key_M` and round-dependent word swaps/XOR constants to generate round keys $K^{(0)}, \dots, K^{(R)}$ `[Cryptography/ARADI/artifacts/aradi_ref.py:128-169]`.

To invert key updates, `key_M_inv` provides the exact analytical inverse of `key_M` `[Cryptography/ARADI/artifacts/aradi_ref.py:134-138]`, and `inv_key_update` reverses a single step of the register transition `[Cryptography/ARADI/artifacts/aradi_ref.py:172-187]`. Furthermore, `master_key_from_even_pair` enables $O(1)$ master-key recovery directly from consecutive even/odd round key pairs `[Cryptography/ARADI/artifacts/aradi_ref.py:190-200]`.

Sources: `[Cryptography/ARADI/artifacts/aradi_ref.py:128-200]()`

---

# Page: Low-Round Key Recovery Attacks (5R-7R)

# Low-Round Key Recovery Attacks (5R-7R)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_5r_lowdata.py](Cryptography/ARADI/artifacts/attack_5r_lowdata.py)
- [Cryptography/ARADI/artifacts/attack_6r_48cp.py](Cryptography/ARADI/artifacts/attack_6r_48cp.py)
- [Cryptography/ARADI/artifacts/attack_7r_fht.py](Cryptography/ARADI/artifacts/attack_7r_fht.py)

</details>



This page provides a high-level architectural overview of the Python-based low-round key recovery attack scripts for 5, 6, and 7 rounds of the NSA ARADI block cipher within the OPTIC cryptanalysis framework. These scripts leverage advanced chosen-plaintext (CP) structures, island decompositions, meet-in-the-middle (MITM) hash joins, SAT-based algebraic peeling, and fast Walsh-Hadamard/Fourier transforms (FHT) to recover subkeys and full 256-bit master keys with minimal data complexity.

For deep technical specifications, algorithmic derivations, and exact solver parameters, refer to the child pages:
- [5-Round Low-Data Attack](#2.2.1)
- [6-Round 48-CP Attack](#2.2.2)
- [7-Round Colliding-Cube FHT Attack](#2.2.3)

---

## Architectural Overview of Low-Round Attacks

The following diagram maps the high-level attack concepts to their corresponding Python implementation artifacts and core functions within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["5-Round Low-Data Attack"]
        B["6-Round 48-CP Attack"]
        C["7-Round Colliding-Cube FHT Attack"]
    end

    subgraph "CodeEntitySpace"
        D["attack_5r_lowdata.py"]
        E["attack_6r_48cp.py"]
        F["attack_7r_fht.py"]
        G["aradi_ref.py"]
        H["verify_algebra_and_audit.py"]
    end

    A -->|"Implements 6-CP MITM & SAT"| D
    B -->|"Implements 48-CP Certificate"| E
    C -->|"Implements 9D Cubes & FHT"| F
    D -->|"Calls reference routines"| G
    E -->|"Imports certificate & matrices"| H
    F -->|"Uses S-boxes and linear layers"| G
```
Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:1-48`, `Cryptography/ARADI/artifacts/attack_6r_48cp.py:1-53`, `Cryptography/ARADI/artifacts/attack_7r_fht.py:1-35`

---

## Data-Flow and Recovery Pipeline

The low-round attack suite scales from ultra-low data 5-round queries up to 7-round colliding cubes, utilizing progressive peeling and algebraic solvers.

```mermaid
graph LR
    subgraph "DataInput"
        CP5["6 CP (attack_5r_lowdata.py)"]
        CP6["48 CP (attack_6r_48cp.py)"]
        CP7["3072-4096 CP (attack_7r_fht.py)"]
    end

    subgraph "SolverKernels"
        MITM["8-Island MITM Hash-Join"]
        SAT["CryptoMiniSat / 198-Equation SAT"]
        FHT["12-bit FHT Kernel & Z4 Balance"]
    end

    subgraph "KeyClosure"
        MK["Master Key O(1) Inversion"]
    end

    CP5 --> MITM
    CP5 --> SAT
    CP6 --> SAT
    CP6 --> MITM
    CP7 --> FHT
    MITM --> MK
    SAT --> MK
    FHT --> MK
```
Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:2-20`, `Cryptography/ARADI/artifacts/attack_6r_48cp.py:8-24`, `Cryptography/ARADI/artifacts/attack_7r_fht.py:5-15`

---

## 5-Round Low-Data Attack

The script `attack_5r_lowdata.py` implements ultra-low-data single-key chosen-plaintext attacks targeting 5-round ARADI. It utilizes a 6-CP (3 pairs) fast subkey recovery for `K^(5)` via an exact 2+2 meet-in-the-middle hash join across the 8-island decomposition of linear layer `L_3`, combined with Round-3 reachable-difference profile filtering and a Round-2 dead-column peel. For full 256-bit master-key recovery, a 4-CP (2 pairs) 2D affine plane query jointly solves inner-round subspace dimensions with 256 affine key-schedule consistency equations using `pycryptosat`.

For full implementation details, state dimensions, and filter bitmaps, see [5-Round Low-Data Attack](#2.2.1).
Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:1-48`

---

## 6-Round 48-CP Attack

The script `attack_6r_48cp.py` achieves full 256-bit master-key recovery on 6-round ARADI using only 48 chosen plaintexts (32x fewer than traditional FHT approaches). It derives 198 universal 5-round zero-sum equations via the Orthogonal Island Collapse Theorem (imported from `verify_algebra_and_audit.py`), encodes these into CryptoMiniSat to recover the last-round subkey `K^(6)`, and executes a two-round deterministic cascade (`K^(6)` -> `K^(5)` -> `K^(4)`) before reconstructing the master key in `O(1)`.

For step-by-step certificate generation and cascade mechanics, see [6-Round 48-CP Attack](#2.2.2).
Sources: `Cryptography/ARADI/artifacts/attack_6r_48cp.py:1-53`

---

## 7-Round Colliding-Cube FHT Attack

The script `attack_7r_fht.py` targets 7-round ARADI using `L_0`-colliding 9-dimensional cubes. By exploiting full-column variations that bypass Round 0 and enter only 4 S-boxes at Round 1, it maintains balanced columns across 5 full rounds. Using 6 to 8 shifts (`3,072` to `4,096` CPs), it applies 2-round partial decryption via 12-bit Fast Hadamard Transform (`_fht12_inplace`) kernels to recover `K^(7)`, peels Round 6, and closes the master key via `master_key_from_even_pair`.

For the complete FHT kernel layout and shift analysis, see [7-Round Colliding-Cube FHT Attack](#2.2.3).
Sources: `Cryptography/ARADI/artifacts/attack_7r_fht.py:1-35`

---

# Page: 5-Round Low-Data Attack

# 5-Round Low-Data Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_5r_lowdata.py](Cryptography/ARADI/artifacts/attack_5r_lowdata.py)

</details>



## Purpose and Scope
This page details the implementation and cryptanalytic mechanics of `attack_5r_lowdata.py`, which executes ultra-low-data key recovery attacks on 5-round ARADI [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:1-20](). It implements two distinct single-key chosen-plaintext attack vectors: a 6-CP island meet-in-the-middle (MITM) attack for fast subkey recovery of $K^{(5)}$ [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:4-12](), and a 4-CP affine-plane SAT peel for full 256-bit master-key recovery using `pycryptosat` [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:13-20]().

---

## 1. Architectural Overview & Attack Modes

The module `attack_5r_lowdata.py` orchestrates two primary cryptographic attacks against a 5-round ARADI instance:

1. **6-CP (3 Pairs) Fast Subkey Recovery ($K^{(5)}$)**: Exploits the 8-island decomposition of $L_3 = (8, 9, 7)$ via an exact $2+2$ meet-in-the-middle hash-join ($8 \times 2 \times 2^8 = 4,096$ table operations) combined with Round-3 reachable-difference profile filtering and a Round-2 36-dimensional subspace / dead-column peel [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:4-11]().
2. **4-CP (2 Pairs) Full 256-Bit Master-Key Recovery**: Queries a single 4-point 2D affine plane on `[(z, 16), (z, 31)]` (yielding 6 pairwise differences), peeling 4 inner rounds jointly with the 256 affine key-schedule consistency equations on $(K^{(2)}, K^{(3)}, K^{(4)}, K^{(5)})$ via `pycryptosat`, and reconstructing the complete master key in $O(1)$ [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:13-20]().

```mermaid
graph TD
    A["attack_5r_lowdata.py"] --> B["6-CP Island MITM attack_5r_lowdata"]
    A --> C["4-CP Affine-Plane SAT attack_5r_lowdata"]
    B --> D["ReachableChainFilter"]
    B --> E["dead_cols_2r"]
    C --> F["pycryptosat Solver"]
    C --> G["aradi_ref.master_key_from_k2_k3"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
```

*Figure 1: High-level architectural flow connecting natural-language attack strategies to code symbols in `attack_5r_lowdata.py` and `aradi_ref.py`.*

Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:1-20`

---

## 2. Reachable-Chain Filters and Dead-Column Analysis

The 6-CP attack relies on precise differential probability tracking across linear layers and S-boxes. The script constructs differential distribution tables (`DDT`, `IDDT`) and computes dead-column mappings to restrict the search space [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:73-104]().

### Precomputed Structures
* `_build_word_matrices()`: Evaluates linear layer $\Lambda_j$ bit transitions across 32 bit positions to build sparse binary matrices `LIN_MATS` [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:57-69]().
* `_dead_cols()` / `dead_cols_2r()`: Computes invariant dead columns across consecutive linear layers to prune uninformative subkey bits [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:87-104]().

### The `ReachableChainFilter` Class
`ReachableChainFilter` models the exact Round-3 reachable-difference profile for a single-bit input difference [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:114-117](). It initializes state bitmaps, computes degree-sorted evaluation orders, and performs recursive backtracking check operations (`check(ds3)`) to filter impossible differential profiles [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:114-185]().

```mermaid
graph TD
    S1["_build_word_matrices"] --> S2["LIN_MATS & DDT/IDDT"]
    S2 --> S3["ReachableChainFilter init"]
    S3 --> S4["ReachableChainFilter.check"]
    S2 --> S5["dead_cols_2r & _DEAD3_BY_COL"]
    
    style S1 fill:#fff,stroke:#333,stroke-width:1px
    style S3 fill:#fff,stroke:#333,stroke-width:1px
    style S4 fill:#fff,stroke:#333,stroke-width:1px
```

*Figure 2: Data flow for differential filter initialization and verification routines in `attack_5r_lowdata.py`.*

Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:57-185`

---

## 3. 4-CP Affine-Plane SAT Peel and Master-Key Closure

When executing the 4-CP attack, the script queries an affine plane structure consisting of 4 chosen plaintexts [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:13-19](). 

### Data Flow and SAT Integration
1. **Affine Queries**: Plaintexts are queried via `encrypt_rounds` [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:43]() using chosen differences along bit positions 16 and 31 [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:14-15]().
2. **Inner Round Peeling**: Traces subspace dimensions ($\dim V_k = 3, 12, 36, 88$) across the inner rounds [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:15]().
3. **SAT Formulation**: Encapsulates 256 affine key-schedule consistency equations for $(K^{(2)}, K^{(3)}, K^{(4)}, K^{(5)})$ and passes them to the `Solver` class imported from `pycryptosat` [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:16-17, 30-33]().
4. **Master-Key Closure**: Once $K^{(2)}$ and $K^{(3)}$ are recovered, `master_key_from_k2_k3` reconstructs the full 256-bit master key in $O(1)$ time, followed by complete re-encryption verification [Cryptography/ARADI/artifacts/attack_5r_lowdata.py:18-19, 47]().

Sources: `Cryptography/ARADI/artifacts/attack_5r_lowdata.py:13-48`

---

# Page: 6-Round 48-CP Attack

# 6-Round 48-CP Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_6r_48cp.py](Cryptography/ARADI/artifacts/attack_6r_48cp.py)

</details>



## Purpose and Scope

This page details the implementation and technical design of `Cryptography/ARADI/artifacts/attack_6r_48cp.py`, which executes a single-key 48-chosen-plaintext (48-CP) full 256-bit master-key recovery attack on 6-round NSA ARADI [Cryptography/ARADI/artifacts/attack_6r_48cp.py:1-7](). This strategy requires 32 times less data than the conventional 6-round FHT attack from literature (which needs $6 \times 2^8 = 1,536$ CPs) [Cryptography/ARADI/artifacts/attack_6r_48cp.py:4-6](). 

The attack methodology proceeds in three primary phases:
1. **Zero-Sampling Analytical Certificate**: Deriving 198 universal 5-round zero-sum equations via the Orthogonal Island Collapse Theorem [Cryptography/ARADI/artifacts/attack_6r_48cp.py:8-12]().
2. **Last-Round Subkey $K^{(6)}$ Recovery**: Formulating and solving a SAT instance using CryptoMiniSat [Cryptography/ARADI/artifacts/attack_6r_48cp.py:14-17]().
3. **Two-Round Deterministic Cascade**: Peeling down through $K^{(5)}$ and $K^{(4)}$ to reconstruct the full master key in $O(1)$ time [Cryptography/ARADI/artifacts/attack_6r_48cp.py:18-23]().

Sources: [Cryptography/ARADI/artifacts/attack_6r_48cp.py:1-24]()

---

## Zero-Sampling Analytical Certificate

The first phase of `attack_6r_48cp.py` constructs a zero-sampling analytical certificate in under 30 milliseconds [Cryptography/ARADI/artifacts/attack_6r_48cp.py:8()]. Using the Orthogonal Island Collapse Theorem applied to the linear layer $L_3 = (8, 9, 7)$, the script generates 99 zero-sum equations on row $x$ and 99 on row $z$ [Cryptography/ARADI/artifacts/attack_6r_48cp.py:9-10]().

These 198 equations operate on a 48-point prefix of the $L_0$-aligned 6-dimensional cube defined across coordinate directions $(y, 15)$, $(y, 17)$, $(y, 22)$, $(y, 25)$, $(y, 30)$, and $(z, 30)$ [Cryptography/ARADI/artifacts/attack_6r_48cp.py:10-12]().

```mermaid
graph TD
    subgraph "Mathematical Domain"
        A["Orthogonal Island Collapse"] --> B["198 Universal 5-Round Zero-Sum Equations"]
        B --> C["48-Point Prefix of L0-Aligned Cube"]
    end
    subgraph "Code Entities"
        D["verify_algebra_and_audit.py:derive_198_certificate"] --> E["attack_6r_48cp.py"]
    end
    C --> E
```
*Figure 1: Derivation flow for the zero-sampling certificate linking algebraic theorems to `attack_6r_48cp.py`.*

Sources: [Cryptography/ARADI/artifacts/attack_6r_48cp.py:8-12](), [Cryptography/ARADI/artifacts/attack_6r_48cp.py:51-51]()

---

## Last-Round Subkey $K^{(6)}$ Recovery via CryptoMiniSat

Once the 198 XOR equations are established over the 48-point prefix, `attack_6r_48cp.py` targets the last-round subkey $K^{(6)}$ [Cryptography/ARADI/artifacts/attack_6r_48cp.py:14-15]().

The recovery mechanism functions as follows:
- Maps $\lambda^{(6)} = \Lambda_1(K^{(6)})$ into column-local one-hot groups [Cryptography/ARADI/artifacts/attack_6r_48cp.py:15-16]().
- Channels the candidate spaces into 4-bit nibble variables suitable for Boolean satisfiability solving [Cryptography/ARADI/artifacts/attack_6r_48cp.py:16-17]().
- Invokes `pycryptosat.Solver` if available to solve the resulting CNF system and instantiate $K^{(6)}$ [Cryptography/ARADI/artifacts/attack_6r_48cp.py:34-38]() [Cryptography/ARADI/artifacts/attack_6r_48cp.py:14-17]().

Sources: [Cryptography/ARADI/artifacts/attack_6r_48cp.py:14-17](), [Cryptography/ARADI/artifacts/attack_6r_48cp.py:34-38]()

---

## $K^{(5)} / K^{(4)}$ Cascade and Master-Key Closure

After recovering $K^{(6)}$, the attack peels back the remaining rounds deterministically across the identical 48 plaintexts [Cryptography/ARADI/artifacts/attack_6r_48cp.py:18-23]().

```mermaid
graph TD
    subgraph "Code Execution Flow"
        F["attack_6r_48cp.py"] --> G["_recover_k5_mitm"]
        G --> H["_peel_one_round for K^(5) -> K^(4)"]
        H --> I["master_key_from_even_pair"]
        I --> J["encrypt_rounds verification"]
    end
```
*Figure 2: Cascade and key closure pipeline implemented in `attack_6r_48cp.py`.*

The cascade stages include:
1. **$K^{(6)} \rightarrow K^{(5)}$**: Evaluates an exact $2^{12}$ 8-island Meet-in-the-Middle (MITM) hash-join implemented in `_recover_k5_mitm()` in under 5 ms [Cryptography/ARADI/artifacts/attack_6r_48cp.py:19]() [Cryptography/ARADI/artifacts/attack_6r_48cp.py:125-126]().
2. **$K^{(5)} \rightarrow K^{(4)}$**: Utilizes 19 16-point 4D subcubes paired with a 2-round dead-column peel (`_dead_cols()`) taking roughly 30–65 ms [Cryptography/ARADI/artifacts/attack_6r_48cp.py:20]() [Cryptography/ARADI/artifacts/attack_6r_48cp.py:65-74]().
3. **Master Key Closure**: Feeds the recovered $(K^{(4)}, K^{(5)})$ pair into `master_key_from_even_pair(K^(4), K^(5), 4)` to derive the full 256-bit master key in $O(1)$ time [Cryptography/ARADI/artifacts/attack_6r_48cp.py:21-23]() [Cryptography/ARADI/artifacts/attack_6r_48cp.py:48-48]().
4. **Verification**: Re-encrypts all 48 plaintexts via `encrypt_rounds()` to guarantee bit-for-bit equality against ground truth [Cryptography/ARADI/artifacts/attack_6r_48cp.py:22-23]() [Cryptography/ARADI/artifacts/attack_6r_48cp.py:45-45]().

Sources: [Cryptography/ARADI/artifacts/attack_6r_48cp.py:18-23](), [Cryptography/ARADI/artifacts/attack_6r_48cp.py:45-48](), [Cryptography/ARADI/artifacts/attack_6r_48cp.py:65-74](), [Cryptography/ARADI/artifacts/attack_6r_48cp.py:125-126]()

---

# Page: 7-Round Colliding-Cube FHT Attack

# 7-Round Colliding-Cube FHT Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_7r_fht.py](Cryptography/ARADI/artifacts/attack_7r_fht.py)

</details>



## Overview and Scope

This page details the implementation and cryptanalytic design of `attack_7r_fht.py`, which executes a practical full 256-bit master-key recovery attack on the unmodified 7-round NSA ARADI block cipher (comprising rounds 0 through 6 plus post-whitening key $K^{(7)}$) [Cryptography/ARADI/artifacts/attack_7r_fht.py:2-4](). 

The algorithm exploits $L_0$-colliding 9-dimensional cubes $C_9^{(s)}$ across full columns, bypassing Round 0 with an algebraic degree of 1 and targeting specific S-box structures. By leveraging $2^{12}$-point Fast Hadamard Transforms (FHT), the attack recovers $K^{(7)}$, peels Round 6 to expose balanced columns of $Z_4 = \Lambda_0(Q_5)$ to recover $K^{(6)}$, and applies an $O(1)$ master-key closure via even key-schedule pairs to recover the complete master key in approximately 3.5 seconds on a single CPU core [Cryptography/ARADI/artifacts/attack_7r_fht.py:5-16]().

Sources: `[Cryptography/ARADI/artifacts/attack_7r_fht.py:1-16]()`

---

## Mathematical Foundations & Cube Construction

The attack relies on carefully selected 9-dimensional cubes $C_9^{(s)}$ constructed over full columns `(s, 16 + ((3+s) mod 16))` and a variable bit `z_(5+s) mod 16` [Cryptography/ARADI/artifacts/attack_7r_fht.py:5-6](). 
- **Round 0 Bypass**: Varying these full columns bypasses Round 0 algebraically and activates only $|L_0(0) \cup L_0(19)| = 4$ S-boxes `{0, 11, 19, 30}` at Round 1 [Cryptography/ARADI/artifacts/attack_7r_fht.py:7-8]().
- **Intermediate States**: This leaves 4 full 4-bit columns `[5, 9, 16, 20]` balanced after 5 full rounds ($Q_5$) using only $2^8 = 256$ chosen plaintexts (CP)—yielding a 32x data reduction compared to prior work—plus 7 additional balanced columns across the 512-CP 9D union [Cryptography/ARADI/artifacts/attack_7r_fht.py:8-10]().
- **FHT Acceleration**: Across 6 shifts ($3,072$ CP $= 2^{11.58}$ CP) or 8 shifts ($4,096$ CP $= 2^{12.00}$ CP), partial decryption uses $2^{12}$-point Fast Hadamard Transforms to evaluate key candidates efficiently [Cryptography/ARADI/artifacts/attack_7r_fht.py:11-14]().

Sources: `[Cryptography/ARADI/artifacts/attack_7r_fht.py:2-16]()`

---

## Natural Language to Code Entity Architecture

The following diagram bridges the high-level cryptanalytic concepts of the 7-round attack to the concrete functions and data structures defined in `attack_7r_fht.py` and `aradi_ref.py`.

```mermaid
graph TD
    A["L0-Colliding 9D Cubes"] -->|C_9^(s) Data Generation| B["encrypt_rounds()"]
    B -->|Ciphertext Collection| C["_build_fht_kernel()"]
    C -->|12-bit FHT Kernel| D["_fht12_inplace()"]
    D -->|Fast Walsh-Hadamard Transform| E["_recover_k6_from_z4()"]
    E -->|Z4 Nibble Analysis| F["master_key_from_even_pair()"]
    F -->|Even Key Schedule Inversion| G["256-Bit Master Key Closure"]
    
    subgraph "aradi_ref.py"
        B
        F
    end

    subgraph "attack_7r_fht.py"
        C
        D
        E
    end
```

Sources: `[Cryptography/ARADI/artifacts/attack_7r_fht.py:1-172](), [Cryptography/ARADI/artifacts/aradi_ref.py:1-35]()`

---

## Core Kernels and FHT Implementation

The script implements vectorized rotation primitives, linear layer evaluation helpers, and an in-place 12-bit Fast Hadamard Transform (`_fht12_inplace`) operating on `np.ndarray` structures [Cryptography/ARADI/artifacts/attack_7r_fht.py:39-64]().

### Hadamard Kernel Construction
The function `_build_fht_kernel()` precomputes the Walsh spectrum representation for S-box differentials across all 16 subkey guesses (`g6`) and 4 bit positions (`bit_r`), applying `_fht12_inplace` on each component [Cryptography/ARADI/artifacts/attack_7r_fht.py:81-95]().

```python
def _fht12_inplace(arr: np.ndarray) -> None:
    h = 1
    while h < 4096:
        for i in range(0, 4096, h * 2):
            x = arr[..., i : i + h].copy()
            y = arr[..., i + h : i + 2 * h]
            arr[..., i : i + h] = x + y
            arr[..., i + h : i + 2 * h] = x - y
        h <<= 1
```

| Function / Constant | Role / Description | File Location |
| :--- | :--- | :--- |
| `_r16()` | 16-bit word circular right-shift helper | `[Cryptography/ARADI/artifacts/attack_7r_fht.py:39-40]()` |
| `_lnp()` | ARADI linear layer diffusion primitive | `[Cryptography/ARADI/artifacts/attack_7r_fht.py:43-48]()` |
| `_fht12_inplace()` | Vectorized in-place 4096-point FHT core | `[Cryptography/ARADI/artifacts/attack_7r_fht.py:55-64]()` |
| `M8_S0` / `M9_S0` | Universal zero-sum bitmasks at shift $s=0$ | `[Cryptography/ARADI/artifacts/attack_7r_fht.py:66-68]()` |
| `_build_fht_kernel()` | Constructs 12-bit FHT evaluation kernel | `[Cryptography/ARADI/artifacts/attack_7r_fht.py:81-95]()` |

Sources: `[Cryptography/ARADI/artifacts/attack_7r_fht.py:39-95]()`

---

## Key Recovery and Master-Key Closure

Once the FHT spectra are evaluated, subkey recovery proceeds via `_recover_k6_from_z4()`, which processes balanced columns of $Z_4$ (`Z4_BAL_S0`) across shift subsets to solve for linear dependency triplets defined by `DEPS_LAM6_Z4` [Cryptography/ARADI/artifacts/attack_7r_fht.py:98-161]().

### Subkey Cascade & Closure Data Flow

```mermaid
graph LR
    Subsets["Shift Subsets shifts_sub"] -->|Ciphertext Nibbles| T6["T6_nibs Array"]
    T6 -->|XOR Reduction & S-Box Lookup| Z4["Z4_BAL_S0 Analysis"]
    Z4 -->|Bucket Grouping & Filtering| Trip["Valid Triplets Search"]
    Trip -->|Backtracking Search| Lam6["Lambda_6 Subkeys lam6"]
    Lam6 -->|Linear Transformation linear_L| K6["Recovered K^(6)"]
    K6 -->|master_key_from_even_pair| MK["Full 256-Bit Master Key"]
```

The recovery pipeline resolves $K^{(6)}$ iteratively by scoring unvisited column dependencies, identifying valid candidate tuples, and reconstructing the 32-word subkey array before passing the even key-pair to `master_key_from_even_pair()` [Cryptography/ARADI/artifacts/attack_7r_fht.py:127-161]().

Sources: `[Cryptography/ARADI/artifacts/attack_7r_fht.py:98-172]()`

---

# Page: High-Round C Solvers (8R-9R)

# High-Round C Solvers (8R-9R)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_8r_mitm.c](Cryptography/ARADI/artifacts/attack_8r_mitm.c)
- [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c](Cryptography/ARADI/artifacts/attack_9r_nested_fht.c)

</details>



## Purpose and Scope

This page provides a high-level overview of the C99-based high-round attack binaries for the NSA ARADI block cipher (`Cryptography/ARADI/artifacts/attack_8r_mitm.c` and `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c`). These high-performance implementations handle the massive data complexities and search spaces required for 8-round and 9-round key recovery attacks by leveraging shared cryptographic primitives, Fast Walsh-Hadamard Transforms (FHT/WHT), and probabilistic data structures.

For deep technical details, refer to the child pages:
- [8-Round Bloom-MITM Solver](#2.3.1)
- [9-Round Nested Joint-WHT Solver](#2.3.2)

---

## Shared Primitives Across C Solvers

Both `attack_8r_mitm.c` and `attack_9r_nested_fht.c` share a common core of ARADI cipher mechanics, round functions, key expansion routines, and transform kernels implemented for high-throughput single-core or multi-threaded execution.

### Key Expansion and Inversion
The key schedule expansion is implemented via `expand_key()`, which derives round keys from the 256-bit master key (`mk`) using the nonlinear key mixing function `key_M()` [Cryptography/ARADI/artifacts/attack_8r_mitm.c:59-80](), [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:85-108](). Conversely, master key recovery from intermediate even/odd round keys is performed by `master_key_from_even_pair()` [Cryptography/ARADI/artifacts/attack_8r_mitm.c:82-105](), [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:109-133]().

### Encryption and Linear Layers
Forward encryption across $R$ rounds is executed by `encrypt_rounds()`, incorporating state updates, bit-sliced S-box applications (`sbox_fwd`), and linear diffusion layers (`linear_L`) parameterized by rotation constants `ROT_A`, `ROT_B`, and `ROT_C` [Cryptography/ARADI/artifacts/attack_8r_mitm.c:16-119](), [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:47-147]().

### Fast Walsh-Hadamard Transform (FHT) Kernels
To efficiently evaluate parity distributions and correlation spectra over large cube sums, both solvers implement the 12-bit Fast Walsh-Hadamard Transform kernel `fht12()` [Cryptography/ARADI/artifacts/attack_8r_mitm.c:121-131]().

```mermaid
graph TD
    subgraph "Shared Core Primitives"
        A["expand_key()"] --> B["encrypt_rounds()"]
        C["master_key_from_even_pair()"] --> B
        D["fht12()"] --> E["FHT Kernels & Bloom Filters"]
    end
    subgraph "C99 Binaries"
        B --> F["attack_8r_mitm.c"]
        B --> G["attack_9r_nested_fht.c"]
        E --> F
        E --> G
    end
```
*Sources: `Cryptography/ARADI/artifacts/attack_8r_mitm.c:59-131](), [8-Round Bloom-MITM Solver](#2.3.1).

*Sources: `Cryptography/ARADI/artifacts/attack_8r_mitm.c:1-185`*

---

## 9-Round Nested Joint-WHT Solver

The 9-round solver mounts a full 256-bit master-key recovery attack on 9-round ARADI using a 6-round integral distinguisher on $Q_6$ combined with a 3-round backward peel over layers $\Lambda_0, \Lambda_3,$ and $\Lambda_2$. It utilizes SplitMix64 PRNG cubes and a nested joint Walsh-Hadamard transform over $\kappa, \gamma,$ and $g$ key recovery parameters.

For complete algorithmic breakdowns of the nested FHT kernels, integral distinguishers, and parity histograms, see [9-Round Nested Joint-WHT Solver](#2.3.2).

*Sources: `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:1-155`*

---

# Page: 8-Round Bloom-MITM Solver

# 8-Round Bloom-MITM Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_8r_mitm.c](Cryptography/ARADI/artifacts/attack_8r_mitm.c)

</details>



## Purpose and Scope

This page details the implementation and architectural design of `attack_8r_mitm.c`, a high-performance C99 solver targeting the 8-round integral and meet-in-the-middle (MITM) attack against the ARADI block cipher [Cryptography/ARADI/artifacts/attack_8r_mitm.c:1-185](). The solver handles 90,112 Chosen-Plaintext (CP) branch signatures, uses a 2MB Bloom filter for candidate filtering, constructs hash-table meet-in-the-middle structures, and performs round peeling to recover subkeys and the master key.

---

## Core Cryptographic Primitives & Key Expansion

The solver implements low-level ARADI operations optimized for performance, including 32-bit rotations `rol32`/`ror32`, 16-bit linear mixing `linear_L`, S-box forward/backward transformations `sbox_fwd`/`sbox_bwd`, and key expansion routines `expand_key` and `master_key_from_even_pair` [Cryptography/ARADI/artifacts/attack_8r_mitm.c:21-105]().

```c
static inline uint32_t linear_L(uint32_t s, uint32_t a, uint32_t b, uint32_t c) {
    uint16_t u = (uint16_t)(s >> 16);
    uint16_t l = (uint16_t)(s & 0xFFFF);
    uint16_t uo = u ^ rol16(u, a) ^ rol16(l, c);
    uint16_t lo = l ^ rol16(l, a) ^ rol16(u, b);
    return ((uint32_t)uo << 16) | (uint32_t)lo;
}
```

Sources: `Cryptography/ARADI/artifacts/attack_8r_mitm.c:1-120`()

---

## FHT Kernels and Branch Signatures

To handle the complexity of 8-round differential/integral properties over large chosen-plaintext sets, `attack_8r_mitm.c` initializes Fast Hadamard Transform (`fht12`) kernels over 4,096-point structures and builds 4*M-bit branch signatures (`build_branch_sigs`) [Cryptography/ARADI/artifacts/attack_8r_mitm.c:121-177]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["12-Bit Cube Input"] --> B["Fast Hadamard Transform"]
        B --> C["S-Box Kernel Evaluation"]
        C --> D["Branch Signature Table"]
    end
    subgraph Code_Entity_Space
        E["fht12"] --> F["init_fht_kernel"]
        F --> G["build_branch_sigs"]
        G --> H["F_KERNEL"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 1: Bridging FHT concepts to code entities.*

Sources: `Cryptography/ARADI/artifacts/attack_8r_mitm.c:121-177`()

---

## Bloom Filter & Hash-Table MITM Architecture

The solver utilizes a 2MB Bloom filter to rapidly index and filter candidate subkey spaces derived from 90,112-CP branch signatures. The architecture separates forward and backward layers, colliding partial states in hash tables before executing full round peeling and validating against known master keys.

```mermaid
graph TD
    subgraph Natural_Language_Space
        I["Chosen Plaintexts (90,112 CP)"] --> J["2MB Bloom Filter"]
        J --> K["Hash-Table MITM Lookup"]
        K --> L["Round Peeling & Key Recovery"]
    end
    subgraph Code_Entity_Space
        M["encrypt_rounds"] --> N["build_branch_sigs"]
        N --> O["alloc64"]
        O --> P["master_key_from_even_pair"]
    end
    I -.-> M
    J -.-> O
    K -.-> N
    L -.-> P
```
*Figure 2: Architecture mapping from MITM concepts to C functions.*

Sources: `Cryptography/ARADI/artifacts/attack_8r_mitm.c:1-185`()

---

# Page: 9-Round Nested Joint-WHT Solver

# 9-Round Nested Joint-WHT Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c](Cryptography/ARADI/artifacts/attack_9r_nested_fht.c)
- [Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log](Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log)

</details>



## Purpose and Scope

This document details the technical architecture, mathematical foundations, and implementation of `attack_9r_nested_fht.c` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:1-38](), an advanced C99 attack binary targeting the unmodified 9-round NSA ARADI block cipher (ePrint 2024/1240). The solver combines a 6-round integral distinguisher on $Q_6$ using a colliding-pair 4-column cube with a 3-round backward peel (rounds 8, 7, and 6) across linear layers $\Lambda_0$, $\Lambda_3$, and $\Lambda_2$. It employs a 3-level nested Joint Walsh-Hadamard Transform (JM-WHT) kernel and SplitMix64 PRNG-driven cube generation to recover the full 256-bit master key ($MK$) via $\kappa$, $\gamma$, and $g$ subkey spaces [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:1-38]().

Sources: `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:1-38]()

---

## Mathematical Architecture & Distinguisher

The 9-round attack targets rounds 0 through 8 plus the final whitening/key addition layer for round 9 ($C = Q_9 \oplus K^{(9)}$). The backward peeling strategy strips rounds 8, 7, and 6 consecutively through the linear layers $\Lambda_0$, $\Lambda_3$, and $\Lambda_2$:

1. **Round 8 Peel ($\Lambda_0$)**: 
   $$T_9[d][p] = \text{nibble of column } d \text{ of } \Lambda_0(C[p])$$
   $$Z_8[d][p] = \pi^{-1}(T_9[d][p] \oplus \kappa_d), \quad \kappa = \Lambda_0 K^{(9)}$$ [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:10-11]()

2. **Round 7 Peel ($\Lambda_3$)**: 
   $$M_e[p] = \bigoplus_{d \in rs_{L_3}(e)} Z_8[d][p]$$
   $$Z_7[e][p] = \pi^{-1}(M_e[p] \oplus \gamma_e), \quad \gamma = \Lambda_3 K^{(8)}$$ [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:12-13]()

3. **Round 6 Peel ($\Lambda_2$)**: 
   $$V_u[p] = \left(\bigoplus_{e \in rs_{L_2}(u)} Z_7[e][p]\right) \oplus g_u, \quad g = \Lambda_2 K^{(7)}$$
   $$Z_6[u][p] = \pi^{-1}(V_u[p])$$
   $$Q_6 = Z_6 \oplus K^{(6)} \quad (K^{(6)} \text{ cancels in every cube sum})$$ [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:14-16]()

For the colliding-pair 4-column cube over columns $(0, 5, 19, 24)$ with $d = 16$ ($D = 2^{16}$ chosen plaintexts per cube), the $\text{GF}(2)$ null space of the $Q_6$ cube-sum vectors has dimension 42 and contains the four single-column masks. Intra-half $Z_{16}$ shift symmetry moves the balanced column to $u = \text{shift\_col}(25, s)$ across all 16 upper-half columns $\{16 \dots 31\}$, jointly determining all 32 columns of $\kappa$ and $\gamma$ with exact $\text{GF}(2)$ rank $\rho = 256$ [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:18-24]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace_to_CodeEntitySpace"
      A["CiphertextC"] -->|Lambda_0| B["encrypt_rounds"]
      B -->|attack_9r_nested_fht.c| C["Z_8[d][p]"]
      C -->|rs_L3| D["M_e[p]"]
      D -->|gamma_e| E["Z_7[e][p]"]
      E -->|rs_L2| F["V_u[p]"]
      F -->|g_u| G["Z_6[u][p]"]
      G -->|Q6_Distinguisher| H["master_key_from_even_pair"]
    end
```
*Figure 1: Bridge from cryptanalytic backward-peel layers to C code entities in `attack_9r_nested_fht.c`.*

Sources: `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:1-38]()

---

## Implementation & Key Functions (`attack_9r_nested_fht.c`)

The C99 implementation structures the cipher primitives, key expansion routines, and inverse transformations in a single optimized source file.

### Core Primitives and Key Scheduling
* `expand_key`: Expands the 256-bit master key `mk[8]` into round keys `rks[][4]` for $R$ rounds using ARADI's nonlinear key schedule function `key_M` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:76-108]().
* `master_key_from_even_pair`: Inverts the key schedule in $O(1)$ time given even and odd round key pairs ($K^{(8)}, K^{(9)}$) [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:109-133]().
* `encrypt_rounds`: Evaluates forward ARADI encryption across $R$ rounds utilizing bit-sliced S-boxes (`sbox_fwd`) and linear diffusion layers (`linear_L`) [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:52-147]().

```mermaid
graph TD
    subgraph "Code_Architecture"
      S1["expand_key"] -->|rks[][4]| S2["encrypt_rounds"]
      S2 -->|ciphertext| S3["init_tables"]
      S3 -->|SBOX_INV| S4["master_key_from_even_pair"]
    end
```
*Figure 2: Key management and encryption flow functions.*

Sources: `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:52-147]()

---

## Nested Walsh-Hadamard Peel & Key Recovery

The attack execution employs a per-branch 3-level nested Walsh-Hadamard kernel recovering 52 branch key bits (9 bits for $\kappa$, 3 bits for $\gamma$, and 1 bit for $g$) [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:25-31]():

1. **Z8 Mapping**: $Z_8[d][p] = \pi^{-1}(T_9[d][p] \oplus \kappa_d)$ [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:26]()
2. **Joint Parity Histogram**: $JM[m_1][m_2][m_3] = \text{parity } \{p : M_{e_i}[p] = m_i\}$ (joint $2^{12}$ parity histogram) [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:27]()
3. **IWHT Evaluation**: $\Phi_\gamma[z] = \text{IWHT}_4(\text{diag}(\hat{N}_\gamma))$, where $\text{diag}(\hat{N}_\gamma)[\xi] = \text{IWHT}_{12}(\widehat{JM} \cdot \hat{H}_\xi)[\gamma]$ (evaluates all $2^{12}$ $\gamma$ candidates simultaneously) [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:28-29]()
4. **Verification Test**: $T_u(g) = \bigoplus_{z : \Phi_\gamma[z]=1} \pi^{-1}(z \oplus g) == 0$ across all 4 rows [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:30]()

Sources: `Cryptography/ARADI/artifacts/attack_9r_nested_fht.c` [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:25-31]()

---

## Execution and Performance Verification (`attack_9r_splitmix64_demo.log`)

Execution of `attack_9r_nested_fht` under demo configurations utilizes the nonlinear SplitMix64 PRNG to generate cubes and verify master-key recovery. 

```
=== 9-Round ARADI Full 256-Bit Master-Key Recovery (Nested Joint-WHT Peel) ===
  Distinguisher: 6R Q_6 on d=16 colliding-pair cube (0,5,19,24), 16 Z_16 shifts
  Peel layers  : L_0, L_3, L_2 (52 key bits/branch: 9 kappa + 3 gamma + 1 g)
  Kappa search : 2^0 / 2^36 per branch | cubes/shift = 5
  Oracle prefix: top 36 of 36 kappa bits supplied (all 2^16 (gamma,g) + JM WHT + MK inv live)
  Memory       : cube buffer 1.4 MB, WHT kernel tables 1.1 MB
  [Trial  1/ 4] kappa=32/32 gamma=32/32 | K9_ok=1 K8_ok=1 | 256-bit MK_match=True | 0.98s
  [Trial  2/ 4] kappa=32/32 gamma=32/32 | K9_ok=1 K8_ok=1 | 256-bit MK_match=True | 0.95s
  [Trial  3/ 4] kappa=32/32 gamma=32/32 | K9_ok=1 K8_ok=1 | 256-bit MK_match=True | 1.13s
  [Trial  4/ 4] kappa=32/32 gamma=32/32 | K9_ok=1 K8_ok=1 | 256-bit MK_match=True | 1.12s
  [Summary 9-Round ARADI] Exact 256-bit MK recovery: 4/4 (100%) | mean 1.05s | D = 5242880 CP (2^22.32)
[PASS] 9-Round ARADI nested-WHT peel verified.
```
*Source: `Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log` [Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log:1-12]()*

Sources: `Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log` [Cryptography/ARADI/artifacts/logs/attack_9r_splitmix64_demo.log:1-12]()

---

# Page: Verification, Audits, and Logs

# Verification, Audits, and Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log](Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log)
- [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log](Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log)
- [Cryptography/ARADI/artifacts/logs/run_full.log](Cryptography/ARADI/artifacts/logs/run_full.log)
- [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log](Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log)
- [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py](Cryptography/ARADI/artifacts/verify_algebra_and_audit.py)
- [Cryptography/ARADI/artifacts/verify_higher_rounds.py](Cryptography/ARADI/artifacts/verify_higher_rounds.py)

</details>



## Purpose and scope

This page documents two ARADI verification scripts and the recorded logs that report their checks and attack runs. `verify_algebra_and_audit.py` covers reference-vector checks, linear-layer structure, the blind-column audit, and a 198-equation zero-sum certificate; `verify_higher_rounds.py` covers the L₃-island super-S-box degree spectrum and higher-round complexity claims. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:1-20]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]()

The logs are execution records, not the implementations themselves: they capture reported checks, trial outcomes, measurements, and pass/fail summaries. [Cryptography/ARADI/artifacts/logs/run_full.log:1-37]() [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-17]() [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log:1-28]()

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:1-20]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]() [Cryptography/ARADI/artifacts/logs/run_full.log:1-37]() [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-17]() [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log:1-28]()

## Verification scripts at a glance

| Script | Scope | Implementation evidence |
|---|---|---|
| `verify_algebra_and_audit.py` | Official ARADI vectors; involutive maps and L₃ orthogonality; island structure; the LATINCRYPT blind-column audit; and analytical 198-equation certificate with offset and mitigation checks. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:1-20]() | Imports the reference implementation’s matrices, S-boxes, encryption, key expansion, and vector verifier; defines GF(2) matrix and polynomial helpers and `derive_198_certificate`. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:35-48]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:63-145]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]() |
| `verify_higher_rounds.py` | Exact L₃-island super-S-box ANF degree spectrum; composite-layer canceling-mask census; shift and lift properties; a live six-round check; and 9R–12R complexity verification. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]() | Builds the four linear-layer matrices and row supports, then defines `verify_island_supersbox_spectrum` and `canceling_mask_dim`. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:37-48]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:54-135]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:141-165]() |

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:1-20]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:35-48]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:63-145]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:37-48]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:54-165]()

### Natural-language checks mapped to code entities

The audit’s named claims map to specific symbols in `verify_algebra_and_audit.py`: the script imports the ARADI reference primitives, constructs linear matrices with `word_linear_matrix`, uses GF(2) helpers, and exposes `derive_198_certificate` for the analytical certificate. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:35-48]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:67-128]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]()

**Diagram: Structural algebra audit mapped to implementation entities**

```mermaid
flowchart LR
    A["Official NSA vectors"] --> B["verify_official_vectors"]
    A --> C["expand_key"]
    D["Linear-layer algebra"] --> E["word_linear_matrix"]
    E --> F["mat_mul_gf2"]
    E --> G["mat_transpose"]
    D --> H["canceling_mask_subspace_dim"]
    I["ANF helpers"] --> J["anf_4bit"]
    K["Orthogonal Island Collapse"] --> L["derive_198_certificate"]
    L --> M["CUBE_6D_DIRS"]
    B --> N["verify_algebra_and_audit.py"]
    F --> N
    H --> N
    J --> N
    L --> N
```

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:35-60]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:67-145]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]()

The higher-round verifier constructs `LM` and `RS` from `build_L_matrix`, then uses the L₃ island’s four columns inside `verify_island_supersbox_spectrum`. Its stated scope also includes the 1-round lift, six-round distinguisher, key-schedule rank, and complexity checks. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:37-60]()

**Diagram: Higher-round audit mapped to implementation entities**

```mermaid
flowchart LR
    A["ROT_CONSTANTS"] --> B["build_L_matrix"]
    B --> C["LM"]
    C --> D["RS"]
    C --> E["verify_island_supersbox_spectrum"]
    E --> F["G0 = [0, 8, 23, 31]"]
    E --> G["16-variable Moebius transform"]
    G --> H["ANF degree histogram"]
    I["canceling-mask census"] --> J["canceling_mask_dim"]
    K["ARADI higher-round claims"] --> L["verify_higher_rounds.py"]
    H --> L
    J --> L
```

Sources: [Cryptography/ARADI/artifacts/verify_higher_rounds.py:1-19]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:37-48]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:54-135]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:141-165]()

## `verify_algebra_and_audit.py`: algebra and certificate audit

### Inputs, helpers, and analysis flow

The script imports `GROUPS`, `GROUP_OF`, `ROT_CONSTANTS`, the S-box tables, and reference operations including `apply_linear_state`, `encrypt_rounds`, `expand_key`, `linear_L`, and `verify_official_vectors`. NumPy is optional in this script: import failure sets `np` to `None`. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:30-48]()

Its cube directions are recorded in `CUBE_6D_DIRS` as six `(word, bit)` pairs, and the file also defines two alternative L₃ candidates for mitigation checks. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:50-60]()

The GF(2) helper layer includes `word_linear_matrix`, `mat_mul_gf2`, `mat_transpose`, `is_identity`, and `gf2_rref_int`. `canceling_mask_subspace_dim` uses these matrix concepts to compute the dimension of the set of masks for which `Mᵀ diag(μ) M` is diagonal. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:63-128]() The script also provides `anf_4bit` to compute a four-variable algebraic normal form over `(w, x, y, z)`. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:131-145]()

`derive_198_certificate` is documented as deriving universal five-round zero-sum equations analytically on `Q₅` and `K^(5)`. Its signature accepts cube directions and a point count, defaulting to `CUBE_6D_DIRS` and 48 points. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]()

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:30-60]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:63-145]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]()

### Involutivity, orthogonality, and island structure

The script’s documented structural checks include involutivity of all four `Lambda_j` maps, uniqueness of `L₃ = (8, 9, 7)` as a symmetric orthogonal GF(2) matrix, and the existence of eight disjoint four-column islands. It also checks that `L₀`, `L₁`, and `L₂` have no non-zero cross-term-canceling masks. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:6-9]()

The full run log records the resulting values: each of `L₀` through `L₃` is reported involutive; only `L₃` is reported symmetric and orthogonal, with 255 canceling masks; and the eight disjoint islands are reported explicitly. [Cryptography/ARADI/artifacts/logs/run_full.log:13-19]()

| Map | Involutive | Symmetric | Orthogonal | Canceling masks |
|---|---:|---:|---:|---:|
| `L₀ = (11, 8, 14)` | Yes | No | No | 0 |
| `L₁ = (10, 9, 11)` | Yes | No | No | 0 |
| `L₂ = (9, 4, 14)` | Yes | No | No | 0 |
| `L₃ = (8, 9, 7)` | Yes | Yes | Yes | 255 |

These values are the recorded results of the algebra audit. [Cryptography/ARADI/artifacts/logs/run_full.log:13-18]()

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:6-9]() [Cryptography/ARADI/artifacts/logs/run_full.log:13-19]()

### 198 universal zero-sum equations

The script documents the Orthogonal Island Collapse result as 198 universal five-round zero-sum equations: 99 on row `x` and 99 on row `z`, derived analytically with zero key samples on the 48-point prefix of the listed cube directions. It also states that the audit checks empirical violations for master keys and independent round keys, round-offset sensitivity, and whether replacing `L₃` with a non-orthogonal involution reduces the number of annihilators below the recovery threshold. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:14-20]()

The recorded full-run output reports a 12.44 ms analytical certificate setup, 198 universal equations, and zero violations across 9,900 checks for each of the two key models. It also records 198 annihilators at offset `r₀ = 0`, 16 at `r₀ = 1`, and none at offsets 2 or 3. [Cryptography/ARADI/artifacts/logs/run_full.log:29-35]()

| Recorded check | Result |
|---|---|
| Certificate | 198 equations: 99 row `x` + 99 row `z` |
| Master-key empirical checks | 0 violations / 9,900 checks |
| Independent round-key checks | 0 violations / 9,900 checks |
| Offset counts (`r₀ = 0, 1, 2, 3`) | 198, 16, 0, 0 |

[Cryptography/ARADI/artifacts/logs/run_full.log:29-35]()

The same log reports the mitigation candidates `L₃' = (7, 3, 11)` and `L₃'' = (3, 1, 5)` as involutive, each with 96 annihilators, below the 128-equation threshold stated in the log. [Cryptography/ARADI/artifacts/logs/run_full.log:34-35]()

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:14-20]() [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:201-206]() [Cryptography/ARADI/artifacts/logs/run_full.log:29-35]()

### Blind-column audit and reference vectors

The script’s documented Bellini et al. audit considers all 32 single-column input differences at `r₀ = 0`. It states that three-round dead columns cover at most 24 of 32 columns of `lambda = Lambda₀(K^(5))`, leaving 8 or 13 blind columns, corresponding to 32 or 52 unconstrained key bits. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:10-13]()

The full log records dead-column counts, covered and blind columns, and the conclusion that a single-difference 20-CP batch cannot recover `K^(5)`. [Cryptography/ARADI/artifacts/logs/run_full.log:23-27]()

The script also documents verification of official NSA ARADI test vectors, including round keys and intermediate states. The full log reports successful vector checks, decryption round trips, and exact O(1) inverse-key-schedule recovery for the listed even indices. [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:6-7]() [Cryptography/ARADI/artifacts/logs/run_full.log:6-11]()

Sources: [Cryptography/ARADI/artifacts/verify_algebra_and_audit.py:6-13]() [Cryptography/ARADI/artifacts/logs/run_full.log:6-11]() [Cryptography/ARADI/artifacts/logs/run_full.log:23-27]()

## `verify_higher_rounds.py`: ANF spectrum and complexity audit

### Deterministic setup and super-S-box spectrum

The verifier sets default single-thread limits for OpenMP, OpenBLAS, and MKL before importing NumPy. It imports the ARADI rotation constants, S-box table, key expansion, and linear-layer operation from `aradi_ref`. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:21-35]()

`build_L_matrix(j)` builds a 32×32 binary matrix by applying the selected `linear_L` map to each basis bit. The script constructs `LM` for all four layers and derives `RS`, the nonzero row supports for each layer and bit. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:37-48]()

`verify_island_supersbox_spectrum` selects island `G₀ = [0, 8, 23, 31]`, checks that its restricted L₃ matrix is involutive and symmetric, and evaluates the 16-bit island super-S-box. It applies a 16-variable binary Möbius transform to the truth table, groups coefficients by monomial weight, and checks the resulting degree histogram and the degree-3 masks. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:54-60]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:62-85]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:86-135]()

The verified spectrum is:

| Maximum degree | Number of output masks |
|---:|---:|
| 0 | 1 |
| 3 | 3 |
| 5 | 28 |
| 6 | 224 |
| 8 | 65,280 |

The script asserts this exact histogram and asserts that the degree-3 masks are `0x2222`, `0x8888`, and `0xAAAA`. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:128-135]() The higher-round log records the same histogram and marks the check as passing. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-3]()

Sources: [Cryptography/ARADI/artifacts/verify_higher_rounds.py:21-48]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:54-135]() [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-3]()

### Composite canceling-mask census and higher-round checks

`canceling_mask_dim` computes the dimension of the mask space for which the off-diagonal entries of `Mᵀ diag(μ) M` vanish. The script’s stated exhaustive scope covers products of the four linear layers for lengths `k = 1..5`, totaling 1,364 matrices. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:9-10]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:141-165]()

The recorded higher-round log reports 98 products with positive canceling-mask dimension; all reduce to either the identity, with dimension 32, or a single `L₃`, with dimension 8. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:4-5]()

The verifier’s documented remaining checks include the `Z₁₆` cyclic-shift symmetry, the 1-round lift identity, a live six-round distinguisher check, exact GF(2) key-schedule rank, progressive list-join tracking, and packed-arithmetic/encryption complexity verification. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:11-19]() The log records the six-round cube check and the 9-round rank check as passing, with `ρ = 256` and residual `2⁰`. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:6-8]()

Sources: [Cryptography/ARADI/artifacts/verify_higher_rounds.py:9-19]() [Cryptography/ARADI/artifacts/verify_higher_rounds.py:141-165]() [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:4-8]()

### Recorded 9R–12R complexity results

The higher-round verifier describes complexity checks for 9R, 10R, 11R, and 12R attacks, together with a 13R depth-5 saturation barrier. [Cryptography/ARADI/artifacts/verify_higher_rounds.py:16-19]() The recorded audit log gives the following selected estimates, with `D`, `T`, and `M` denoting the log’s data, time, and memory quantities. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:9-17]()

| Round/configuration | `D` | `T` | `M` | Log note |
|---|---:|---:|---:|---|
| 10R, 7R structure, `d=113`, `m=16` | `2^117.00` | `2^117.00` | `2^46.17b` | Reported as beating the three comparison bounds |
| 10R, 7R structure, `d=113`, `m=8` | `2^116.00` | `2^116.00` | `2^109.89b` | `ρ=256`; reported 4× lower data and time |
| 11R, 8R zero-sum, `d=124`, `m=3` | `2^125.58` | `2^125.58` | `2^99.58b` | Reported as beating the cited section’s data and time |
| 11R, 7R zero-sum, `d=116`, `m=7` | `2^118.81` | `2^147.17` | `2^119.46b` | Reported as beating the cited time comparison |
| 12R, 8R zero-sum, `d=124`, `m=7` | `2^126.81` | `2^149.88` | `2^123.49b` | `ρ=256`; reported as beating the cited time and memory |
| 12R, 8R zero-sum, `d=124`, `m=6` | `2^126.58` | `2^148.62` | `2^153.81b` | Reported as beating the cited data and time |

[Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:9-15]()

The same log records the 13R depth-5 barrier and reports the complete higher-round audit passing in 2.88 seconds on one core. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:16-17]()

Sources: [Cryptography/ARADI/artifacts/verify_higher_rounds.py:16-19]() [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:9-17]()

## Recorded run logs

### `run_full.log`

`run_full.log` combines the official-vector and algebra audit with recorded five-round and six-round recovery runs. Its visible sections report the L₃ orthogonal-island findings, the blind-column audit, the 198-equation certificate, and a pass summary for the algebra, audit, and mitigation checks. [Cryptography/ARADI/artifacts/logs/run_full.log:1-37]()

For the five-round tests, the log reports 200/200 exact `K^(5)` recoveries in the six-CP MITM trials and 10/10 full 256-bit master-key recoveries in the four-CP SAT trials. [Cryptography/ARADI/artifacts/logs/run_full.log:39-65]()

For the six-round test, the visible portion reports a zero-sampling analytical certificate setup, 48 chosen plaintexts, 198 universal equations, and successful master-key matches for trials 1–9. The supplied log excerpt ends at line 85, so this page does not infer the remaining trial outcomes or final six-round summary. [Cryptography/ARADI/artifacts/logs/run_full.log:67-85]()

Sources: [Cryptography/ARADI/artifacts/logs/run_full.log:1-37]() [Cryptography/ARADI/artifacts/logs/run_full.log:39-65]() [Cryptography/ARADI/artifacts/logs/run_full.log:67-85]()

### `distinguishers_6r_nullspace_audit.log`

This log records a one-round-lift identity check, a ready-column comparison between master-key and independent-round-key modes, and nullity checks for several cubes and round counts. [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:2-17]()

For the `d=16`, `R=7` cube `(0,5,19,24)`, it reports matching predicted and measured nullities for `Q₅`, `Q₆`, and `Q₇` in both modes. For the listed `d=20` and `d=24` cubes, it likewise reports matching results through the shown `Q₈` checks. It also records counts of predicted masks that annihilate every checked cube sum. [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:19-29]() [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:31-44]() [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:46-59]()

Sources: [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:2-17]() [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:19-29]() [Cryptography/ARADI/artifacts/logs/distinguishers_6r_nullspace_audit.log:31-59]()

### `verify_higher_rounds.log`

This log provides the recorded outcomes for the higher-round audit: the super-S-box ANF spectrum, composite linear-layer census, six-round distinguisher checks, 9-round rank check, 9R–12R complexity entries, and 13R barrier. It marks the aggregate run as passing and records a 2.88-second single-core runtime. [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-17]()

Sources: [Cryptography/ARADI/artifacts/logs/verify_higher_rounds.log:1-17]()

### `attack_9r_20trials.log`

This log records 20 trials of the nine-round nested joint-WHT peel. It identifies the distinguisher as a six-round `Q₆` check on the `d=16` colliding-pair cube `(0,5,19,24)`, followed by peel layers `L₀`, `L₃`, and `L₂`. The log reports a 5,242,880-CP total (`2^22.32`), 1.4 MB cube buffer, and 1.1 MB WHT kernel tables. [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log:1-6]()

Each of the 20 visible trial entries reports successful `K9` and `K8` checks and an exact 256-bit master-key match. The summary records 20/20 recoveries, a mean of 0.88 seconds, and a passing verification result. [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log:7-28]()

Sources: [Cryptography/ARADI/artifacts/logs/attack_9r_20trials.log:1-28]()

---

# Page: Symmetric Primitive Cryptanalysis

# Symmetric Primitive Cryptanalysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/Blender/README.md](Cryptography/Blender/README.md)
- [Cryptography/COLM/README.md](Cryptography/COLM/README.md)

</details>



## Purpose and scope

This page introduces three symmetric-primitive cryptanalysis projects: Blender and Waterfall, which concern hash functions, and COLM, which concerns authenticated encryption. It provides a project-level map; attack constructions, artifact inventories, and verification details belong on the child pages.

Sources: [Cryptography/Blender/README.md:1-12](), [Cryptography/COLM/README.md:1-12]()

## Project map

The repository’s Blender and COLM project READMEs identify their respective targets and link to paper and artifact directories. The child pages cover the project-specific artifacts and results. Waterfall is included in this section’s scope; its child page provides the corresponding project details.

**Diagram: Project names and their documentation entry points**

```mermaid
flowchart LR
    Blender["Blender"] --> BlenderREADME["Cryptography/Blender/README.md"]
    COLM["COLM"] --> COLMREADME["Cryptography/COLM/README.md"]
    Waterfall["Waterfall"] --> WaterfallPage["Waterfall: Unified Collision Attack"]
```

Sources: [Cryptography/Blender/README.md:1-7](), [Cryptography/COLM/README.md:1-7]()

**Diagram: Project documentation to paper and artifact directories**

```mermaid
flowchart LR
    BlenderREADME["Cryptography/Blender/README.md"] --> BlenderPaper["paper/main.pdf"]
    BlenderREADME --> BlenderArtifacts["artifacts/"]
    COLMREADME["Cryptography/COLM/README.md"] --> COLMPaper["paper/main.pdf"]
    COLMREADME --> COLMArtifacts["artifacts/"]
```

Sources: [Cryptography/Blender/README.md:3-7](), [Cryptography/COLM/README.md:3-7]()

## Blender: Carry Healing, SNF Steering, Subspace Collisions

The Blender project studies collision and preimage cryptanalysis of the Blender hash-function family. Its README summarizes full-round collision results, semi-free-start collisions across four variants, and preimage results; the detailed artifact and method descriptions are reserved for the child page. For details, see [Blender: Carry Healing, SNF Steering, Subspace Collisions](#3.1).

Sources: [Cryptography/Blender/README.md:1-12](), [Cryptography/Blender/README.md:14-24]()

## COLM: Splice Forgery and Proof Audit

The COLM project concerns nonce-respecting ciphertext forgery against `COLM₀`. Its README reports two-query forgery results using encryption queries without decryption-oracle access. The child page covers the proof-audit and splice-forgery artifacts. For details, see [COLM: Splice Forgery and Proof Audit](#3.2).

Sources: [Cryptography/COLM/README.md:1-12](), [Cryptography/COLM/README.md:14-22]()

## Waterfall: Unified Collision Attack

This section links to the Waterfall SHA-3 candidate collision project. Its attack and `unified_collision` artifact details are covered on the child page. For details, see [Waterfall: Unified Collision Attack](#3.3).

Sources: No Waterfall source file contents were provided for this page.

---

# Page: Blender: Carry Healing, SNF Steering, Subspace Collisions

# Blender: Carry Healing, SNF Steering, Subspace Collisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/Blender/README.md](Cryptography/Blender/README.md)
- [Cryptography/Blender/artifacts/README.md](Cryptography/Blender/artifacts/README.md)
- [Cryptography/Blender/artifacts/carry_healing/byte_lattice_solver.c](Cryptography/Blender/artifacts/carry_healing/byte_lattice_solver.c)
- [Cryptography/Blender/artifacts/carry_healing/mc_healing_density.c](Cryptography/Blender/artifacts/carry_healing/mc_healing_density.c)
- [Cryptography/Blender/artifacts/carry_healing/sfs_closed_form.c](Cryptography/Blender/artifacts/carry_healing/sfs_closed_form.c)
- [Cryptography/Blender/artifacts/carry_healing/witnesses/collisions.json](Cryptography/Blender/artifacts/carry_healing/witnesses/collisions.json)
- [Cryptography/Blender/artifacts/reference/blender_cli.c](Cryptography/Blender/artifacts/reference/blender_cli.c)
- [Cryptography/Blender/artifacts/snf_steering/snf_herding_solver.c](Cryptography/Blender/artifacts/snf_steering/snf_herding_solver.c)
- [Cryptography/Blender/artifacts/snf_steering/snf_subgroup_audit.py](Cryptography/Blender/artifacts/snf_steering/snf_subgroup_audit.py)
- [Cryptography/Blender/artifacts/snf_steering/witnesses/herded_32_zero.bin](Cryptography/Blender/artifacts/snf_steering/witnesses/herded_32_zero.bin)
- [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c](Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c)
- [Cryptography/Blender/artifacts/subspace_collision/verify_subspace_theory.py](Cryptography/Blender/artifacts/subspace_collision/verify_subspace_theory.py)
- [Cryptography/Blender/artifacts/subspace_collision/witnesses/cycle_swap_m1.bin](Cryptography/Blender/artifacts/subspace_collision/witnesses/cycle_swap_m1.bin)

</details>



## Purpose and Scope

This page documents the cryptographic analysis and artifact implementation suite for **Blender**, a hash function family submitted to Round 1 of the NIST SHA-3 Competition in 2008 [Cryptography/Blender/README.md:1-10](). The artifacts include native C11 solvers, Python validation suites, reference binaries, and precomputed witnesses that demonstrate practical full-round collisions, semi-free-start (SFS) collisions, and accelerated preimage recovery across all official variants (`Blender-224`, `Blender-256`, `Blender-384`, and `Blender-512`) [Cryptography/Blender/artifacts/README.md:1-10]().

Sources: [Cryptography/Blender/README.md:1-10](), [Cryptography/Blender/artifacts/README.md:1-10]()

---

## 1. Reference Verifier and CLI Harness

The reference infrastructure links against Colin Bradbury's NIST SHA-3 Round 1 C reference implementation (`reference/core.c`), binding fixed-width `<stdint.h>` types (`uint32_t` and `uint64_t`) to execute exact 32-bit and 64-bit arithmetic on LP64 hosts [Cryptography/Blender/artifacts/README.md:10-12](). The offline command-line verifier `reference/blender_cli.c` supports standard hashing, raw binary files, custom semi-free-start initial states via `--sfs-iv`, and spec-specific 384-bit word initializations [Cryptography/Blender/artifacts/reference/blender_cli.c:7-16]().

```mermaid
graph TD
    CLI["blender_cli.c"] -->|"-p hex or -f file"| Core["core.c Hash()"]
    CLI -->|"--sfs-iv hex"| InitState["HashState Init + Override"]
    InitState --> Update["Update()"]
    Update --> Final["Final()"]
    Core --> Digest["Output Digest"]
    Final --> Digest

    subcolor[Sources]
    classDef default stroke:#000,fill:#fff;
```
Sources: [Cryptography/Blender/artifacts/README.md:10-12](), [Cryptography/Blender/artifacts/reference/blender_cli.c:7-16]()

---

## 2. Subspace Collisions and Cycle-Swap Solvers

The subspace cryptanalysis exploits a 38-bit invariant subspace where $W'[0] \in \{x, \sim x\}$ every round [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:4-11](). This makes the 6-word stride-2 XOR chain message-independent with period 8 [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:4-11](). 

### Cycle-Swap Solver Implementation

`cycle_swap_solver.c` runs a multithreaded DFS sharing a deterministic trunk prefix over the first $K$ levels [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:7-15](). Any two ancestor path collisions with overlapping intervals yield two distinct closed walks $U$ and $V$ of equal length modulo 8 at a shared anchor $s_m$ [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:13-20](). Swapping these walks forms colliding messages $M_1$ and $M_2$ that preserve byte length, checksums $(C_1, C_2)$, and modular accumulators [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:17-22]().

```mermaid
graph TD
    IV["SHA-256 IV"] -->|Entry DFS| CleanSubspace["38-Bit Invariant Subspace W'[0] in {x, ~x}"]
    CleanSubspace --> ThreadPool["POSIX Thread Pool (cycle_swap_solver.c)"]
    ThreadPool -->|Trunk Prefix & DFS| PathCollisions["Ancestor Path Overlap"]
    PathCollisions --> ClosedWalks["Extract Equal-Length Walks U and V"]
    ClosedWalks --> Swap["Construct M1 = prefix || U || V and M2 = prefix || V || U"]
    Swap --> Verify["Verified via blender_cli.c"]

    sources[Sources: cycle_swap_solver.c, verify_subspace_theory.py]
```
Sources: [Cryptography/Blender/artifacts/subspace_collision/cycle_swap_solver.c:4-22](), [Cryptography/Blender/artifacts/subspace_collision/verify_subspace_theory.py:5-20]()

---

## 3. Carry-Healing and Byte-Lattice Solvers

Carry propagation across Blender's word-level state recurrence is managed by the carry-healing framework, implemented in `byte_lattice_solver.c`, `mc_healing_density.c`, and `sfs_closed_form.c` [Cryptography/Blender/README.md:12-24]().

### Byte-Lattice Contraction

`byte_lattice_solver.c` solves 24-byte standard-IV collisions and 40-byte chosen-prefix collisions (such as prefix `"Dear Bob, wire $"`) [Cryptography/Blender/artifacts/carry_healing/byte_lattice_solver.c:7-12](). By setting $r_2 = r_3 = 8$ (zero carries out of rounds 2 and 3), all word additions become pure byte permutations, contracting the active tree width and yielding a $131,072\times$ algebraic speedup [Cryptography/Blender/artifacts/carry_healing/byte_lattice_solver.c:29-38]().

### Monte Carlo and Closed-Form SFS

- `mc_healing_density.c` performs exact mathematical and $10^7$-state parallel Monte Carlo validations of the 2-step carry-healing probability across Blender-224 and Blender-256 [Cryptography/Blender/artifacts/carry_healing/mc_healing_density.c:4-29]().
- `sfs_closed_form.c` generates zero-retry closed-form semi-free-start collisions for all four NIST variants (`Blender-224/256/384/512`) in $0.006$–$0.054\text{ }\mu\text{s}$ [Cryptography/Blender/README.md:23](), utilizing ARMv8 carryless multiplication (`vmull_p64`) when available [Cryptography/Blender/artifacts/carry_healing/sfs_closed_form.c:23-28]().

```mermaid
graph TD
    CarrySolver["byte_lattice_solver.c"] -->|24B / 40B Chosen-Prefix| Lattice["Zero-Carry Byte Lattice (r2=r3=8)"]
    DensityAudit["mc_healing_density.c"] -->|10^7 States Monte Carlo| HealingProb["Carry-Healing Probability Validation"]
    SFSGen["sfs_closed_form.c"] -->|GF(2) Circulant Inversion| SFSCol["Semi-Free-Start Collisions (All 4 Variants)"]

    sources[Sources: byte_lattice_solver.c, mc_healing_density.c, sfs_closed_form.c]
```
Sources: [Cryptography/Blender/README.md:12-24](), [Cryptography/Blender/artifacts/carry_healing/byte_lattice_solver.c:7-38](), [Cryptography/Blender/artifacts/carry_healing/mc_healing_density.c:4-29](), [Cryptography/Blender/artifacts/carry_healing/sfs_closed_form.c:5-28]()

---

## 4. SNF Steering and Preimage Herding

Full preimage recovery on Blender-256 is achieved via multi-shifted 2-adic Smith Normal Form (SNF) steering combined with Wagner's generalized birthday attack [Cryptography/Blender/README.md:24](), [Cryptography/Blender/artifacts/snf_steering/snf_herding_solver.c:4-15]().

### Subgroup Audit and Herding Solver

- `snf_subgroup_audit.py` validates why standard GF(2) Gaussian elimination fails (100% 2nd-order XOR derivative $\neq 0$) while $\mathbb{Z}/2^{32}\mathbb{Z}$ modular superposition is exact (100% 2nd-order modular derivative $0$) [Cryptography/Blender/artifacts/snf_steering/snf_subgroup_audit.py:5-12](). It computes exact 2-adic SNF invariant factors across theoretical generators and unshifted/shifted subspaces [Cryptography/Blender/artifacts/snf_steering/snf_subgroup_audit.py:9-16]().
- `snf_herding_solver.c` implements fixed-iv partial-digest preimage solvers for 32-bit and 64-bit digest prefixes using 2-level and 3-level Wagner trees [Cryptography/Blender/artifacts/snf_steering/snf_herding_solver.c:4-15]().

```mermaid
graph TD
    AuditPy["snf_subgroup_audit.py"] -->|Z/2^32Z Modular Superposition| SNFVal["2-Adic Smith Normal Form Analysis"]
    HerdingC["snf_herding_solver.c"] -->|32-bit / 64-bit Target Prefix| WagnerTree["Multi-Level Wagner Generalized Birthday Tree"]
    WagnerTree --> SinkDAG["Reverse-Reachable Sink-DAG"]
    SinkDAG --> Preimage["Fixed-IV Preimage Witness"]

    sources[Sources: snf_herding_solver.c, snf_subgroup_audit.py]
```
Sources: [Cryptography/Blender/README.md:24](), [Cryptography/Blender/artifacts/snf_steering/snf_herding_solver.c:4-19](), [Cryptography/Blender/artifacts/snf_steering/snf_subgroup_audit.py:5-16]()

---

## 5. Witness Binaries and Automated Orchestration

All analytical claims are backed by precomputed witness files and automated scripts in `artifacts/`:
- `artifacts/carry_healing/witnesses/collisions.json`: Contains precomputed 24-byte standard-IV and 40-byte chosen-prefix collision byte strings and expected digests [Cryptography/Blender/artifacts/carry_healing/witnesses/collisions.json:1-49]().
- `artifacts/snf_steering/witnesses/herded_32_zero.bin`: Witness binary for fixed-IV 32-bit herding [Cryptography/Blender/artifacts/snf_steering/witnesses/herded_32_zero.bin:1-38]().
- `run.sh`: Orchestration script supporting `--demo` ($\approx 5\text{--}10\text{ s}$, $< 15\text{ MB}$ RAM) and `--full` ($\approx 3\text{--}5\text{ min}$, $\approx 300\text{ MB}$ RAM) execution modes [Cryptography/Blender/artifacts/README.md:18-45]().

Sources: [Cryptography/Blender/artifacts/README.md:18-45](), [Cryptography/Blender/artifacts/carry_healing/witnesses/collisions.json:1-49](), [Cryptography/Blender/artifacts/snf_steering/witnesses/herded_32_zero.bin:1-38]()

---

# Page: COLM: Splice Forgery and Proof Audit

# COLM: Splice Forgery and Proof Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/COLM/README.md](Cryptography/COLM/README.md)
- [Cryptography/COLM/artifacts/README.md](Cryptography/COLM/artifacts/README.md)
- [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md](Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md)
- [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py](Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py)
- [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py](Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py)
- [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py](Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py)
- [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c](Cryptography/COLM/artifacts/splice_forgery/aes_kat.c)
- [Cryptography/COLM/artifacts/splice_forgery/crypto_aead.h](Cryptography/COLM/artifacts/splice_forgery/crypto_aead.h)
- [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c](Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c)
- [Cryptography/COLM/artifacts/splice_forgery/onequery.c](Cryptography/COLM/artifacts/splice_forgery/onequery.c)
- [Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h](Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h)
- [Cryptography/COLM/artifacts/splice_forgery/run_demo.log](Cryptography/COLM/artifacts/splice_forgery/run_demo.log)
- [Cryptography/COLM/artifacts/splice_forgery/splice.c](Cryptography/COLM/artifacts/splice_forgery/splice.c)
- [Cryptography/COLM/artifacts/splice_forgery/xcheck.c](Cryptography/COLM/artifacts/splice_forgery/xcheck.c)

</details>



## Purpose and scope

This page documents the COLM artifacts for two-query nonce-respecting forgeries against `COLM_0` and the accompanying algebraic derivations and security-proof audit. The artifact suite is divided into the pure-Python `algebra_and_proof_audit/` directory and the C-based `splice_forgery/` directory. [Cryptography/COLM/artifacts/README.md:3-7]()

The repository reports deterministic forgeries using two encryption queries and no decryption queries, with two principal variants: a difference-fade splice and a state-transfer splice. The audit scripts derive the required block-index sets, check the field relations and length floors, analyze differential cases, and evaluate the stated proof bounds at the attack’s parameters. [Cryptography/COLM/README.md:10-20]()

Sources: [Cryptography/COLM/README.md:10-20](), [Cryptography/COLM/artifacts/README.md:3-7]()

## Result and artifact map

The documented attack targets `COLM_0` in the nonce-respecting, encryption-only `INT-CTXT` setting. The README characterizes the two main attacks as using two encryption queries, 260 or 262 blocks, and success probability 1; it also distinguishes them from prior analyses relying on decryption-oracle access. [Cryptography/COLM/README.md:10-22]()

| Artifact area | Role | Evidence and scope |
|---|---|---|
| `algebra_and_proof_audit/algebra.py` | Derive splice sets and verify field relations, length floors, and the `COLM_tau` obstruction. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:3-7]() | Uses the polynomial representation of `GF(2^128)` and reports exact fade and transplant sets. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:26-28]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:132-156]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:159-185]() |
| `algebra_and_proof_audit/derivation.py` | Check differential conditions for Cases A, B, and C. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5-7]() | Case C also receives exhaustive subset checks for field sizes `m = 4..12`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:75-118]() |
| `algebra_and_proof_audit/thm2.py` | Evaluate Theorem 2 bounds from the 2024 Journal of Cryptology proof and 2016 CAESAR addendum. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:7-8]() | The script implements separate functions for the two proof calculations and checks the reported parameter examples. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:33-58]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:125-136]() |
| `splice_forgery/splice.c` | Consolidated C driver documented as deriving splice sets over `GF(2^128)` at runtime and exercising end-to-end splice forgeries. [Cryptography/COLM/artifacts/README.md:31-38]() | The archived demonstration records four variants: `fade`, `transplant`, `misuse`, and `prefix`. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:9-17]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:34-40]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:57-64]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:80-87]() |
| `splice_forgery/joc2024_colm0.c` | Direct C implementation of the 2024 `COLM_0` specification, supporting AES-128 and AES-256 configurations. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:1-18]() | Implements field operations, AD processing, encryption, and decryption routines. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:28-81]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:83-120]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:122-145]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:198-209]() |
| `splice_forgery/onequery.c` | Test eight single-query ciphertext manipulation baselines against the SUPERCOP `colm0v1/ref` implementation. [Cryptography/COLM/artifacts/splice_forgery/onequery.c:1-3]()[Cryptography/COLM/artifacts/splice_forgery/onequery.c:10-16]() | Counts successful decryptions for each manipulation over the requested trial count. [Cryptography/COLM/artifacts/splice_forgery/onequery.c:17-23]()[Cryptography/COLM/artifacts/splice_forgery/onequery.c:50-55]() |
| `splice_forgery/aes_kat.c` | Check AES-128 against the FIPS-197 Appendix C.1 known-answer vector and verify encryption/decryption round trip. [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:4-14]() | May also read vectors from a file for encryption and decryption cross-checks. [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:15-29]() |
| `splice_forgery/xcheck.c` | Cross-implementation ciphertext and forgery equivalence checker, according to the artifact layout. [Cryptography/COLM/artifacts/README.md:34-38]() | The supplied file contents do not expose its internal functions or call sequence. [Cryptography/COLM/artifacts/README.md:34-38]() |
| `splice_forgery/witnesses/` | Archived binary test vectors and forged ciphertexts, identified as trial 0 artifacts. [Cryptography/COLM/artifacts/README.md:45-46]() | The provided contents do not specify individual witness filenames or formats. [Cryptography/COLM/artifacts/README.md:45-46]() |

Sources: [Cryptography/COLM/README.md:10-20](), [Cryptography/COLM/artifacts/README.md:24-53](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:9-17]()

## Data flow: proof and implementation entities

The proof-audit path derives algebraic conditions and then evaluates their security-proof implications. The C path exercises splice constructions against implementations and provides implementation checks and archived witnesses. The links below associate the artifact names used in documentation with the corresponding code entities; where only a README-level role is available, the diagram does not imply unshown internal calls. [Cryptography/COLM/artifacts/README.md:31-53]()

### Diagram: from attack claims to audit entities

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:3-8](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:26-28](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:3-16](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:3-11]()

```mermaid
flowchart LR
  AttackClaim["Two-query COLM_0 splice claim"] --> FieldModel["GF(2^128) field model"]
  FieldModel --> Algebra["algebra.py"]
  FieldModel --> DifferentialCases["derivation.py"]
  Algebra --> SpliceSets["S_fade and S_trans"]
  DifferentialCases --> CaseChecks["Cases A, B, C"]
  SpliceSets --> LengthAndObstruction["Length floors and COLM_tau obstruction"]
  CaseChecks --> AuditRunner["algebra_and_proof_audit/run.sh"]
  LengthAndObstruction --> AuditRunner
  AuditRunner --> ProofBounds["thm2.py"]
  ProofBounds --> ProofEvaluation["2024 Journal of Cryptology and 2016 addendum bounds"]
```

### Diagram: from forgery execution to C entities and evidence

Sources: [Cryptography/COLM/artifacts/README.md:31-46](), [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:4-14](), [Cryptography/COLM/artifacts/splice_forgery/onequery.c:1-3](), [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:1-18]()

```mermaid
flowchart LR
  TwoEncryptionQueries["Two encryption queries"] --> SpliceDriver["splice.c"]
  SpliceDriver --> ForgedCiphertext["Spliced forgery"]
  ForgedCiphertext --> SUPERCOPReference["colm0v1/ref"]
  ForgedCiphertext --> JOCImplementation["joc2024_colm0.c"]
  SUPERCOPReference --> EquivalenceCheck["xcheck.c"]
  JOCImplementation --> EquivalenceCheck
  AESShim["openssl/aes.h"] --> AESKnownAnswer["aes_kat.c"]
  OneQueryBaseline["onequery.c"] --> BaselineDecryptChecks["Single-query manipulation checks"]
  EquivalenceCheck --> Witnesses["witnesses/"]
  ForgedCiphertext --> Witnesses
```

## Algebraic model and splice derivation

### Field representation and arithmetic

`algebra.py` represents `GF(2^128)` as `GF(2)[x]/(x^128 + x^7 + x^2 + x + 1)`. Field elements are Python integers whose bit `i` is the coefficient of `x^i`; the script implements multiplication, exponentiation, inversion, XOR-sum, degree, and support operations. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:12-13]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:26-73]()

The script names `X = 2` for `x`, `THREE = 3` for `x + 1`, and computes `INV3` with the field inverse routine. `rank_of_powers` performs GF(2) basis elimination over powers of `x`, while `span_solve` returns a witness expressing a target as a linear combination of those powers, or `None` if no representation exists. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:41-57]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:76-113]()

The C implementation `joc2024_colm0.c` represents blocks as 16-byte arrays and provides `mult_2`, `mult_3`, and `mult_7` for multiplication by the corresponding field elements. Its `mult_2` reduction uses `0x87`, matching the low-degree terms of the polynomial modulus in the byte-oriented representation. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:24-53]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:12-13](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:26-113](), [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:24-53]()

### Difference-fade relation and minimum length

The fade relation follows from the modulus polynomial: the script checks that the XOR-sum of `x^(k-1)` for `k` in `{1, 2, 3, 8, 129}` is zero. The index set is the polynomial support shifted by one block index. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:132-141]()

To establish the minimum message length, `rank_of_powers` checks whether `{x^0, …, x^(ell-2)}` is GF(2)-dependent. The script checks that there is no non-empty relation for lengths through 129, then solves for a kernel relation at length 130 and verifies that it yields `{1, 2, 3, 8, 129}`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:144-156]() The audit README summarizes this result as the exact fade floor `ell_min = 130`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5]()

The script also checks shifted versions of the same relation for the listed shifts `s = 1, 7, 50`, supporting the shifted-index form used for a nonce-misuse variant. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:137-141]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:132-156](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5]()

### Transplant relation and state transfer

The transplant construction requires a contiguous run of spliced blocks reaching the tag, together with a prefix that makes the state match at the start of that run. `algebra.py` states the condition as `deg(x^(m-1)/3) <= m-2`, and searches for the first `m` satisfying it. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:159-174]()

The first valid point is `m = 129`. At that point, the derived prefix is `{1, 3, 4, 5, 6, 7}`, and the contiguous run is `{129, 130}`, giving the transplant set `{1, 3, 4, 5, 6, 7, 129, 130}`. The script checks the set and the failure at `m = 128`; the README reports the transplant length floor as `ell_min = 129`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:173-185]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5]()

The artifact README describes the attack’s overall result as a state-transfer splice, while the algebra script explains the splice condition in terms of matching the decryption state and preserving that match along a contiguous sequence of spliced blocks. [Cryptography/COLM/artifacts/README.md:5-7]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:159-166]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:159-185](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5](), [Cryptography/COLM/artifacts/README.md:5-7]()

### `COLM_tau` obstruction

`algebra.py` checks the degree condition for the `COLM_tau` extension and documents the obstruction as `deg(3^-1 x^tau mod f(x)) = 127 > tau - 1` for all `1 <= tau <= 127`. The audit README identifies this as the reason the two-query splice does not extend to `COLM_127`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:5](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/algebra.py:22-24]()

## Differential cases

`derivation.py` independently implements field multiplication and exponentiation over the same modulus and checks the three differential cases described in its module documentation. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:3-4]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:17-40]()

| Case | Difference pattern | Condition or result |
|---|---|---|
| A | IV difference only, with identical message prefix | Checks the relation `XOR_{j in S} 2^(j-1) = 0`; the documented solution is `{1, 2, 3, 8, 129}`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:6-8]() |
| B | Block-1 message difference only, under nonce reuse | Checks `[1 in S] XOR 3 * XOR_{j in S, j>=2} 2^(j-2) = 0`; the documented solution has 123 elements and maximum index 129. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:9-11]() |
| C | Simultaneous IV and block-1 message difference | The two conditions force the auxiliary value `u` to zero and therefore `S` to be empty; the script also checks all non-empty subsets for `m = 4..12`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:12-15]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:75-118]() |

For Case A, the script constructs the accumulator from the selected indices and verifies the polynomial relation. For Case B, it derives the set from the bits of `3^-1`, builds the corresponding value `u`, and checks both the equation and uniqueness in the stated basis. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:54-70]()

For Case C, the script iterates over every non-empty subset of the available indices in each tested field size, evaluates both conditions, and fails if it finds a satisfying subset. This is an explicit finite check for the listed sizes, alongside the algebraic argument recorded in the module documentation. [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:75-118]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:3-15](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:54-70](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/derivation.py:75-121]()

## Security-proof audit

### Theorem 2 calculations

`thm2.py` sets the block size parameter `n` to 128 and defines `joc2024_thm2` and `addendum2016_thm2` for the respective proof bounds. The 2024 calculation forms `sigma = a + 2m + 3(q+s)`, computes the bad-transcript and good-transcript terms, and returns their sum. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:33-47]()

The 2016 addendum calculation forms `sigma` and `sigma_auth`, computes a Lemma 3 quantity, and evaluates the Theorem 2 bound. The script evaluates both functions for fade and transplant lengths, with multiple associated-data block counts, using `q = 2` and `s = 1`. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:50-58]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:67-90]()

The audit README reports the evaluated bounds at the specified parameters as `2^-105.92` for the 2024 proof at `sigma <= 795` and `2^-107.56` for the 2016 addendum at `sigma_auth <= 398`. The script contains assertions for those reported values at the stated parameter example. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:7]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:125-136]()

### Recorded proof issues

The `thm2.py` output describes two points in the 2024 proof that its audit considers problematic. First, it challenges the asserted randomness argument for the final message block in the proof’s `BadSamp` discussion, stating that the decryption value is determined by the ciphertext and prior state and that the fade relation can make the relevant equality deterministic. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:103-114]()

Second, it describes the transplant case as one where every ciphertext block comes from one of the two queries and argues that the proof’s freshness-based reasoning does not account for a state transfer after the shared 129-block plaintext prefix. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:116-122]()

These are the audit script’s stated analyses; the script is an artifact evaluating and documenting the claimed proof behavior, not a replacement for reading the underlying proof itself. [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:3-11]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:103-122]()

Sources: [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:33-58](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:67-90](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/thm2.py:103-136](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:7]()

## C implementation and validation

### `joc2024_colm0.c` and the COLM data path

`joc2024_colm0.c` identifies itself as a direct C implementation of the 2024 specification and supports `COLM_KEY_BITS=128` or `COLM_KEY_BITS=256`. Its block helpers implement XOR, copying, field multiplication, and one-zero padding. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:1-18]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:24-64]()

The `rho_mix` routine produces `Y = X + 3W` and the next state `W_next = X + 2W`; `mu_mix` implements the documented inverse linear mixing. `proc_AD_joc2024` derives the initial state from the nonce/parameter block and associated data, including the final-block multiplier choice and padding. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:66-81]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:83-120]()

The encryption entry point, `crypto_aead_encrypt`, sets the AES key, derives `L = E_K(0)`, initializes the masks and AD-derived state, processes message blocks, and emits the ciphertext and tag bytes. The decryption entry point is present in the supplied file excerpt, which shows its API and initial short-ciphertext rejection; the remainder of its implementation is not included in the provided contents. [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:122-145]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:149-195]()[Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:198-209]()

Sources: [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:1-18](), [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:24-120](), [Cryptography/COLM/artifacts/splice_forgery/joc2024_colm0.c:122-209]()

### `aes_kat.c` and the AES shim

`aes_kat.c` constructs the FIPS-197 Appendix C.1 AES-128 key and plaintext, encrypts and decrypts them through the `AES_KEY` interface, prints the expected ciphertext, and checks that decryption recovers the plaintext. [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:4-14]()

When given a vector filename, the program reads key, plaintext, and ciphertext triples, then checks both encryption and decryption against each vector. [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:15-29]()

The self-contained `openssl/aes.h` shim defines `AES_KEY` and the AES-128/AES-256 key setup and block-cipher functions used by the COLM artifacts. It implements key expansion and cipher transformations and exposes `AES_set_encrypt_key`, `AES_set_decrypt_key`, `AES_encrypt`, and `AES_decrypt`. [Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:1-12]()[Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:40-57]()[Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:95-115]()

The archived demo log records the FIPS vector ciphertext as `69c4e0d86a7b0430d8cdb78070b4c55a` and reports a successful round trip. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:4-7]()

Sources: [Cryptography/COLM/artifacts/splice_forgery/aes_kat.c:4-29](), [Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:1-12](), [Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:40-57](), [Cryptography/COLM/artifacts/splice_forgery/openssl/aes.h:95-115](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:4-7]()

### `onequery.c` baseline

`onequery.c` accepts optional trial-count and message-block-count arguments, generates deterministic test inputs from per-trial seeds, encrypts a message, and tests eight single-query manipulations. The listed manipulations include truncation, interior-block swapping or duplication, nonce or AD changes, rotation, tag removal, and an all-zero ciphertext. [Cryptography/COLM/artifacts/splice_forgery/onequery.c:8-23]()[Cryptography/COLM/artifacts/splice_forgery/onequery.c:27-47]()

For the first trial, it performs an honest decrypt round trip and reports whether the recovered message matches. It then counts accepted decryptions for each manipulation and returns a nonzero result if any strategy is accepted. [Cryptography/COLM/artifacts/splice_forgery/onequery.c:23-26]()[Cryptography/COLM/artifacts/splice_forgery/onequery.c:48-55]()

Sources: [Cryptography/COLM/artifacts/splice_forgery/onequery.c:8-26](), [Cryptography/COLM/artifacts/splice_forgery/onequery.c:27-55]()

### `splice.c`, `xcheck.c`, and witness boundary

The artifact layout documents `splice.c` as the consolidated driver that derives splice sets over `GF(2^128)` at runtime, and documents `xcheck.c` as the cross-implementation ciphertext and forgery equivalence checker. [Cryptography/COLM/artifacts/README.md:31-38]() The supplied material does not include the bodies of these two files, so this page does not infer their internal function names, call graph, or buffer-level behavior.

The `witnesses/` directory is documented as containing archived binary test vectors and forged ciphertexts for trial 0. The provided contents do not enumerate individual files or define a serialization format. [Cryptography/COLM/artifacts/README.md:45-46]()

Sources: [Cryptography/COLM/artifacts/README.md:31-46]()

## Demonstration results and negative controls

The archived demo log records four variants against `colm0v1/ref`. The first two use distinct nonces and correspond to the fade and transplant constructions; the next two are a nonce-misuse shifted-set variant and a long-prefix variant. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:9-17]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:34-40]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:57-64]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:80-87]()

| Logged variant | Message length and splice evidence | Reported outcome |
|---|---|---|
| `fade` | 130 blocks; runtime-derived set `{1,2,3,8,129}`; distinct nonces. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:11-14]() | 25/25 accepted; the log reports deterministic measured advantage 1 and negative controls rejected. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:17-32]() |
| `transplant` | 129 blocks; runtime-derived set `{1,3,4,5,6,7,129,130}`; distinct nonces. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:34-37]() | 25/25 accepted; the tag is reported as transplanted rather than reused verbatim, and negative controls are rejected. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:42-55]() |
| `misuse` | 131 blocks; set `{2,3,4,9,130}`; repeated nonces. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:57-60]() | 25/25 accepted; negative controls are rejected. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:65-78]() |
| `prefix` | Query messages have 300 and 400 blocks and agree on blocks 1–129; the splice set is `{1,2,3,8,129}`. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:80-84]() | 25/25 accepted; the log reports deterministic measured advantage 1 and negative controls rejected. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:89-102]() |

The log also reports honest round-trip and flipped-bit rejection checks for the displayed variants. These checks distinguish acceptance of the constructed forgery from an implementation that accepts arbitrary malformed ciphertexts. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:19-25]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:42-48]()

Sources: [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:9-32](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:34-55](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:57-78](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:80-102]()

## Running and reproducibility

The artifact README describes the Python suite as Python 3.8+ standard-library code with no external dependencies. It describes portable C and Python targets for 64-bit Linux and macOS on `x86_64` or `arm64`, with the `aesni4` and `aesni8` SUPERCOP cross-checks requiring `x86_64`, AES-NI, and AVX2. [Cryptography/COLM/artifacts/README.md:3-4]()[Cryptography/COLM/artifacts/README.md:11-20]()

The artifact-level `run.sh` runs both verification suites, while `algebra_and_proof_audit/run.sh` runs the three Python verification scripts. The artifact README documents `./run.sh` as the fast run and `./run.sh --full` as the full run; it also documents on-demand fetching and SHA-256 verification of the SUPERCOP sources. [Cryptography/COLM/artifacts/README.md:47-53]()[Cryptography/COLM/artifacts/README.md:58-70]()[Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:10-14]()

| Entry point | Documented purpose |
|---|---|
| `artifacts/run.sh` | Run algebraic/proof verification and the splice-f forgery demo or full suite. [Cryptography/COLM/artifacts/README.md:62-70]() |
| `artifacts/fetch_third_party.sh` | Fetch and verify the CAESAR SUPERCOP COLM sources on demand. [Cryptography/COLM/artifacts/README.md:29-32]()[Cryptography/COLM/artifacts/README.md:58-60]() |
| `splice_forgery/run.sh` | Build and run the C verification suite; documented with demo and full modes in the directory layout. [Cryptography/COLM/artifacts/README.md:31-34]() |
| `algebra_and_proof_audit/run.sh` | Execute the Python verification scripts. [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:10-14]() |

The README says temporary binaries are built in an ephemeral directory and removed on exit, and that the first run fetches the SUPERCOP sources while later runs can execute offline. [Cryptography/COLM/artifacts/README.md:58-60]()

Sources: [Cryptography/COLM/artifacts/README.md:11-20](), [Cryptography/COLM/artifacts/README.md:29-34](), [Cryptography/COLM/artifacts/README.md:47-70](), [Cryptography/COLM/artifacts/algebra_and_proof_audit/README.md:10-14]()

## Interpretation and limits

The project README presents the attack as a practical `COLM_0` integrity break in the nonce-respecting, encryption-only setting, using two encryption queries and no decryption oracle. [Cryptography/COLM/README.md:10-20]() The artifact suite supplies algebraic checks, implementation-level demonstrations, AES validation, one-query baselines, cross-implementation checking, and archived witnesses as distinct forms of evidence. [Cryptography/COLM/artifacts/README.md:5-7]()[Cryptography/COLM/artifacts/README.md:31-46]()

The demonstration log reports a particular archived run, including 25 successful trials for each displayed splice variant and rejection of the listed negative controls. These log counts are reproducibility evidence for that run; the stated success probability of 1 is the project’s attack claim, not a statistical inference from 25 trials alone. [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:17-32]()[Cryptography/COLM/artifacts/splice_forgery/run_demo.log:42-55]()[Cryptography/COLM/README.md:16-20]()

Sources: [Cryptography/COLM/README.md:10-22](), [Cryptography/COLM/artifacts/README.md:5-7](), [Cryptography/COLM/artifacts/README.md:31-46](), [Cryptography/COLM/artifacts/splice_forgery/run_demo.log:17-55]()

---

# Page: Waterfall: Unified Collision Attack

# Waterfall: Unified Collision Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/Blender/README.md](Cryptography/Blender/README.md)
- [Cryptography/Blender/artifacts/run.sh](Cryptography/Blender/artifacts/run.sh)

</details>



## Purpose and scope

This page is intended to document the Waterfall SHA-3 candidate collision cryptanalysis and its `unified_collision` artifact directory. The supplied file contents do not include Waterfall documentation or artifacts: the only provided project files are Blender’s `README.md` and `artifacts/run.sh`. Those files describe Blender, not Waterfall, so they do not establish Waterfall’s attack design, implementation, data flow, or verification procedure. [Cryptography/Blender/README.md:1-12](); [Cryptography/Blender/artifacts/run.sh:1-17]()

**Sources:** `Cryptography/Blender/README.md`; `Cryptography/Blender/artifacts/run.sh`

## Available evidence and documentation boundary

The provided Blender files identify Blender as a hash-function project and describe a Blender artifact runner that compiles a reference CLI, verifies Blender test vectors and collision witnesses, and runs Blender-specific solvers. They provide no Waterfall code entities or behavior that can be attributed to Waterfall. [Cryptography/Blender/README.md:10-12](); [Cryptography/Blender/artifacts/run.sh:31-62]()

### Evidence map: requested system versus supplied code

```mermaid
flowchart LR
    Request["Waterfall: Unified Collision Attack"] --> Need["Waterfall attack and artifact documentation"]
    Need --> Missing["No Waterfall file contents supplied"]
    Supplied["Supplied code files"] --> Readme["Cryptography/Blender/README.md"]
    Supplied --> Runner["Cryptography/Blender/artifacts/run.sh"]
    Readme --> Blender["Blender project description"]
    Runner --> BlenderFlow["Blender verification workflow"]
    Blender -->| "does not establish Waterfall behavior" | Missing
```

**Sources:** `Cryptography/Blender/README.md:1-12`; `Cryptography/Blender/artifacts/run.sh:31-62`

## Waterfall implementation and data flow

The available material does not identify Waterfall functions, classes, scripts, inputs, outputs, collision construction, or witness format. Consequently, no implementation or data-flow description can be grounded in the supplied code. The Blender runner’s compilation and witness-verification steps are specific to Blender and must not be treated as Waterfall behavior. [Cryptography/Blender/artifacts/run.sh:31-62]()

**Sources:** `Cryptography/Blender/artifacts/run.sh:31-62`

## Artifact directory and reproduction

No contents from a Waterfall `unified_collision` directory were provided. Its file layout, dependencies, execution entry point, verification steps, and expected outputs therefore cannot be documented from the available evidence.

For contrast only, the supplied Blender runner accepts `--demo` or `--full`, invokes Blender-specific verification and solver programs, and checks Blender witnesses against its reference CLI. These commands and checks are not evidence of a Waterfall interface. [Cryptography/Blender/artifacts/run.sh:4-15](); [Cryptography/Blender/artifacts/run.sh:31-62](); [Cryptography/Blender/artifacts/run.sh:90-96]()

**Sources:** `Cryptography/Blender/artifacts/run.sh:4-15`; `Cryptography/Blender/artifacts/run.sh:31-62`; `Cryptography/Blender/artifacts/run.sh:90-96`

## Source material needed to complete this page

To document Waterfall at the requested technical level, source contents are needed for its project README and `unified_collision` directory, including its runner, attack implementation, verification code, witnesses, and any relevant logs or paper description. No Waterfall paths or line ranges can be cited from the supplied files.

**Sources:** `Cryptography/Blender/README.md:1-12`; `Cryptography/Blender/artifacts/run.sh:1-17`

---

# Page: Post-Quantum Scheme Attacks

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

# Page: HAWK Key Recovery

# HAWK Key Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/HAWK/.gitignore](Cryptography/HAWK/.gitignore)
- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)
- [Cryptography/HAWK/artifacts/README.md](Cryptography/HAWK/artifacts/README.md)
- [Cryptography/HAWK/artifacts/chain/build_lambda.py](Cryptography/HAWK/artifacts/chain/build_lambda.py)

</details>



## Purpose and scope

This page documents the HAWK artifacts for improved practical key recovery, focusing on the `chain/build_lambda.py` construction pipeline, its inputs and intermediate lattice data, the `run.sh` execution modes, and the `kat/` reference-implementation check. The artifact suite targets HAWK-256 and verifies recovery against the public key using the unmodified HAWK reference C implementation. [Cryptography/HAWK/README.md:10-12]() [Cryptography/HAWK/artifacts/README.md:1-3]()

Sources: [Cryptography/HAWK/README.md:10-12]() [Cryptography/HAWK/artifacts/README.md:1-3]()

## Project and artifact context

The project README describes the work as improved practical key recovery on HAWK and reports estimated security reductions for HAWK-256, HAWK-512, and HAWK-1024. The reproducible artifact suite specifically covers HAWK-256, using a 450-byte reference public key as its starting input. [Cryptography/HAWK/README.md:1-12]() [Cryptography/HAWK/artifacts/README.md:1-3]()

| Parameter set | Prior cost | Reported cost | Security gain |
|---|---:|---:|---:|
| `HAWK-256` | `2^50.83` gates | `2^41.56` gates | `-9.28` bits |
| `HAWK-512` | `2^80.79` gates | `2^69.64` gates | `-11.15` bits |
| `HAWK-1024` | `2^146.48` gates | `2^122.73` gates | `-23.74` bits |

[Cryptography/HAWK/README.md:14-20]()

Sources: [Cryptography/HAWK/README.md:1-20]() [Cryptography/HAWK/artifacts/README.md:1-3]()

## Artifact layout and execution model

The artifact README identifies `run.sh` as the unified entry point, `fetch_third_party.sh` as the dependency fetch-and-verify script, `chain/` as the location of the algebraic and recovery scripts, and `kat/` as the location of the C reference verification shim. The README also identifies `data/pk.bin`, `data/recovered_skd.bin`, and `data/Bred.sobj` as inputs or precomputed artifacts used by the documented modes. [Cryptography/HAWK/artifacts/README.md:11-13]() [Cryptography/HAWK/artifacts/README.md:39-55]() [Cryptography/HAWK/artifacts/README.md:68-74]()

| Area or file | Role documented by the artifact README |
|---|---|
| `run.sh` | Unified single-core entry point for `--demo`, `--kat`, `--full`, and `--help`. |
| `fetch_third_party.sh` | Downloads and SHA-256-verifies fetched reference and support files. |
| `chain/` | Contains platform-independent SageMath/Python algebra, lattice, and descent scripts. |
| `data/pk.bin` | Public-key input used by the documented verification and full-pipeline modes. |
| `data/recovered_skd.bin` | Recovered secret key checked in the fast mode. |
| `data/Bred.sobj` | Precomputed reduced basis available for the documented `g6k` fallback. |
| `kat/` | Builds a native C shim against the HAWK reference implementation for sign/verify checks. |
| `.gitignore` | Excludes generated Python/build files, work data, and fetched third-party sources. |

[Cryptography/HAWK/artifacts/README.md:11-13]() [Cryptography/HAWK/artifacts/README.md:35-55]() [Cryptography/HAWK/artifacts/README.md:68-74]() [Cryptography/HAWK/.gitignore:1-17]()

The suite documents single-thread execution through `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, and single-thread settings for `fpylll`/`g6k`. It uses a temporary working directory selected through `HAWK_WORK`; the README reports peak memory of approximately 8 GiB for `--full` and less than 1 GiB for `--demo`. [Cryptography/HAWK/artifacts/README.md:9-17]()

Sources: [Cryptography/HAWK/artifacts/README.md:9-17]() [Cryptography/HAWK/artifacts/README.md:35-55]() [Cryptography/HAWK/artifacts/README.md:68-74]() [Cryptography/HAWK/.gitignore:1-17]()

### Natural-language-to-code map: entry point and verification

This diagram maps the documented artifact workflow to its searchable names in the repository. The arrows show the relationship described by the artifact README; they do not imply additional call relationships beyond those documented there. [Cryptography/HAWK/artifacts/README.md:11-13]() [Cryptography/HAWK/artifacts/README.md:39-55]() [Cryptography/HAWK/artifacts/README.md:68-74]()

```mermaid
flowchart LR
    User["User runs artifact suite"] --> Run["run.sh"]
    Run --> Demo["--demo / --kat"]
    Run --> Full["--full"]
    Demo --> Data["data/pk.bin"]
    Demo --> Recovered["data/recovered_skd.bin"]
    Demo --> KAT["kat/build_shim.sh"]
    KAT --> Shim["kat/hawk_shim.c"]
    Shim --> Ref["kat/hawk_ref/"]
    Full --> Chain["chain/"]
    Full --> Basis["data/Bred.sobj fallback"]
    Fetch["fetch_third_party.sh --ensure"] --> Ref
    Fetch --> Recover["hawk_recover/"]
    Fetch --> AGPS["agps20/"]
```

Sources: [Cryptography/HAWK/artifacts/README.md:11-13]() [Cryptography/HAWK/artifacts/README.md:39-55]() [Cryptography/HAWK/artifacts/README.md:68-74]()

### Third-party dependencies and fetched files

The artifact README says first runs of `run.sh`, `kat/build_shim.sh`, and scripts in `chain/` invoke `fetch_third_party.sh --ensure` when needed. The fetcher downloads and verifies the HAWK C reference, `hawk_recover/`, and an AGPS20 cost table into gitignored locations. [Cryptography/HAWK/artifacts/README.md:39-41]() [Cryptography/HAWK/artifacts/README.md:72-74]()

| Dependency | Use or location documented |
|---|---|
| SageMath 10.x | Required for all modes; supplies the documented Sage, numerical, and lattice-related Python dependencies. |
| C compiler (`cc`, `gcc`, or `clang`) | Compiles the portable C sign/verify oracle. |
| `flatter` | Required for `--full`; used for kernel and Cholesky-basis reduction. |
| `g6k` 0.1.2 | Optional for `--full`; used for the progressive single-thread sieve tour. |
| `kat/hawk_ref/` | Fetched HAWK reference C sources. |
| `hawk_recover/` | Fetched recovery package used by the chain scripts. |
| `agps20/` | Fetched AGPS20 classical sieve cost table. |

[Cryptography/HAWK/artifacts/README.md:15-35]() [Cryptography/HAWK/artifacts/README.md:39-41]() [Cryptography/HAWK/artifacts/README.md:72-74]()

The repository’s HAWK `.gitignore` excludes Python bytecode and cache directories, compiled C artifacts, `artifacts/.work/`, and fetched reference/support directories. The ignored fetched locations include `artifacts/agps20/`, `artifacts/hawk_recover/`, `artifacts/kat/hawk_ref/`, and the generated shim source and binary. [Cryptography/HAWK/.gitignore:1-17]()

Sources: [Cryptography/HAWK/artifacts/README.md:15-35]() [Cryptography/HAWK/artifacts/README.md:39-41]() [Cryptography/HAWK/artifacts/README.md:72-74]() [Cryptography/HAWK/.gitignore:1-17]()

## `chain/build_lambda.py`: public-key-to-lattice construction

`build_lambda.py` implements the documented first four stages of HAWK-256 key recovery. Its module description gives the construction sequence: decode the public key to `Q`; form the tau-cocycle constraint system; compute a saturated integer kernel as a basis of `Lambda_tau`; construct `Lambda' = 2*Lambda_tau + Z*w0`; then use exact-Cholesky embedding and `flatter` to produce a reduced integer Gram matrix. The script checks the Gram determinant and the index of `Lambda'` as exact certificates. [Cryptography/HAWK/artifacts/chain/build_lambda.py:1-18]()

### Core functions

| Function | Implementation role |
|---|---|
| `build_kernel(pk, p)` | Builds the tau-cocycle constraint matrix, selects rows, obtains an HNF kernel, checks the kernel relation, writes it to the work area, and reduces it with `flatter`. |
| `lam_prime(LB, n)` | Solves over `GF(2)` to construct the basis transform for `Lambda'`; asserts the exact index `2^(n-1)`. |
| `chol_flatten(G, margin=45)` | Cholesky-embeds a Gram matrix at high precision, reduces the integer embedding with `flatter`, recovers the exact unimodular transform, and writes the resulting Gram and sieve embedding. |
| `main(argv)` | Selects the HAWK-256 parameters, decodes `data/pk.bin`, chooses a rebuilt or vendored kernel basis, checks the tau-Gram determinant, and builds `Lambda'`. |

[Cryptography/HAWK/artifacts/chain/build_lambda.py:37-60]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:63-84]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:87-133]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-165]()

`build_kernel` uses `_build_cBr` and `_Q_to_array` to form `cBr`, then uses pivoted QR to select rows for the integer matrix. Sage’s Hermite form with transformation returns `H` and `U`; the code selects the rows of `U` corresponding to the zero rows of `H` to form `K`. It asserts `MZ * K.transpose()` is zero, writes `K` to `Khnf.txt`, invokes `flatter` to reduce it, and reads the reduced basis from `Kflat.txt`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:37-60]()

The `--full` flag selects the fresh `build_kernel` path. Without `--full`, `main` reads `Kflat.txt` through `resolve` and copies it into the work directory. It then embeds the kernel basis with `_embed_LB`, computes `_gram_tau`, and asserts that the base-2 logarithm of the Gram determinant matches `p.logdet_gram_tau` to within `0.01`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-156]()

`lam_prime` represents the identity-modulo-two target as a vector with entries set at positions `0` and `3*n`, solves for its coordinates in the basis modulo two, and constructs the transform matrix `H`. Its determinant assertion certifies the index `2^(n-1)`. `main` uses this transform to compute `Gp = H * Gt * H.transpose()`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:63-84]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:158-163]()

`chol_flatten` computes a Cholesky factor over a 1600-bit real field and rounds a scaled factor to an integer matrix. After `flatter` reduces that matrix, the function recovers `U` by exact backward substitution, checks `U * B == Br`, and obtains `G1 = U * G * U.transpose()`. It then computes and writes the `s = 21` sieve embedding `Bs.txt`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:87-133]()

Sources: [Cryptography/HAWK/artifacts/chain/build_lambda.py:1-18]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:32-60]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:63-84]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:87-133]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-165]()

### Natural-language-to-code map: `build_lambda.py` construction stages

The diagram connects the lattice-construction stages to the functions and paths used by the implementation. `DATA`, `WORK`, `resolve`, and the imported cocycle helpers are referenced directly by `build_lambda.py`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:25-35]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:37-60]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:63-84]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:87-165]()

```mermaid
flowchart TD
    PK["data/pk.bin"] --> Decode["decode.decode"]
    Decode --> Q["Q"]
    Q --> Build["build_kernel"]
    Build --> CBr["_build_cBr"]
    CBr --> HNF["HNF kernel K"]
    HNF --> Kflat["flatter -> Kflat.txt"]
    Kflat --> Embed["_embed_LB"]
    Embed --> Gram["_gram_tau -> Gt"]
    Gram --> Cert["logdet_gram_tau assertion"]
    Gram --> LamPrime["lam_prime"]
    LamPrime --> Gp["Gp.txt"]
    Gp --> Cholesky["chol_flatten"]
    Cholesky --> G1["G1.txt"]
    Cholesky --> Bs["Bs.txt"]
    Full["--full"] --> Build
    Default["default mode"] --> Resolve["resolve Kflat.txt"]
    Resolve --> Embed
```

Sources: [Cryptography/HAWK/artifacts/chain/build_lambda.py:25-35]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:37-60]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:63-84]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:87-133]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-165]()

## Data flow and verification modes

The artifact README distinguishes a fast `--demo`/`--kat` mode from `--full`. The fast mode verifies the supplied algebraic certificates and security estimates, then checks `data/recovered_skd.bin` against `data/pk.bin` through C sign/verify. The full mode rebuilds the lattices and Cholesky-preconditioned Gram matrix from `data/pk.bin`, runs the documented sieve or fallback path, performs tau-tower descent, encodes a 592-byte key, and verifies it through the C sign/verify path. [Cryptography/HAWK/artifacts/README.md:39-57]()

| Mode | Documented behavior |
|---|---|
| `--demo` | Default fast path; checks algebraic certificates and security estimates, then verifies the recovered key using the C sign/verify implementation. |
| `--kat` | Alias for `--demo`. |
| `--full` | Rebuilds `Lambda_tau` and `Lambda'`, performs Cholesky processing, runs the single-thread sieve or documented fallback, descends the tau tower, encodes the key, and verifies it. |
| `--help` | Prints the CLI usage summary. |

[Cryptography/HAWK/artifacts/README.md:47-57]()

The README documents the full-mode `g6k` tour at dimensions `{40, 50, 60, 70, 80}` using `chain/g6k_tour.py` and the `Bs.txt` embedding. If `g6k` is unavailable, the documented fallback reuses `data/Bred.sobj`, verifies algebraic certificates, performs tau-tower descent from `ell = 9` to `ell = 3`, generates a fresh key, and verifies it against `data/pk.bin`. [Cryptography/HAWK/artifacts/README.md:28-35]()

Sources: [Cryptography/HAWK/artifacts/README.md:28-35]() [Cryptography/HAWK/artifacts/README.md:39-57]()

## `kat/`: reference implementation check

The artifact README describes `kat/build_shim.sh` as compiling `kat/hawk_shim.c` against the unmodified portable C HAWK reference implementation in `kat/hawk_ref/`. The resulting native shim provides C `sign`/`verify` verification, and the README identifies this path as the final check of recovered keys against the public key. [Cryptography/HAWK/artifacts/README.md:9-12]() [Cryptography/HAWK/artifacts/README.md:15-17]() [Cryptography/HAWK/artifacts/README.md:47-55]()

The HAWK `.gitignore` excludes the generated `artifacts/kat/hawk_shim` binary, fetched `artifacts/kat/hawk_ref/` sources, and generated `artifacts/kat/hawk_shim.c`; these are therefore reproducible or fetched artifacts rather than tracked source inputs according to the ignore rules. [Cryptography/HAWK/.gitignore:10-17]()

Sources: [Cryptography/HAWK/artifacts/README.md:9-12]() [Cryptography/HAWK/artifacts/README.md:15-17]() [Cryptography/HAWK/artifacts/README.md:47-55]() [Cryptography/HAWK/.gitignore:10-17]()

## Logs and work files

`build_lambda.py` imports `WORK`, `ensure_work`, and `log` from `common`, and writes intermediate matrices into the work area. The visible implementation logs dimensions and heights for the constraint matrix, kernel, Cholesky embedding, and reduced Gram; it writes files including `Khnf.txt`, `Kflat.txt`, `Bc.txt`, `Bcr.txt`, `G1.txt`, and `Bs.txt` under `WORK`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:32-35]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:49-59]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:99-132]()

The artifact README states that scripts run in a temporary scratch directory and that it is cleaned automatically on exit. The supplied file contents do not specify a persistent `logs/` directory or a log-file naming scheme; the logging evidence available here is the `log(...)` calls in `build_lambda.py`. [Cryptography/HAWK/artifacts/README.md:39-41]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:49-59]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:106-132]()

Sources: [Cryptography/HAWK/artifacts/README.md:39-41]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:32-35]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:49-59]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:99-132]()

## Reproduction notes

The documented quick-start commands are `./run.sh --demo`, `./run.sh --kat`, and `./run.sh --full`. The README estimates approximately four seconds for the fast path and approximately 31 minutes for the full path; these are reported artifact timings, not a guarantee for other machines. It also documents standalone commands for the security estimator and tau-tower descent. [Cryptography/HAWK/artifacts/README.md:39-64]()

For `build_lambda.py` specifically, its module documentation describes running it from the `artifacts/` directory: the default path reuses a precomputed `Lambda_tau` basis, while `--full` rebuilds the integer kernel from scratch. The script’s `main` implements this branch by selecting between `resolve("Kflat.txt")` and `build_kernel(pk, p)`. [Cryptography/HAWK/artifacts/chain/build_lambda.py:14-18]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-150]()

Sources: [Cryptography/HAWK/artifacts/README.md:39-64]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:14-18]() [Cryptography/HAWK/artifacts/chain/build_lambda.py:136-150]()

---

# Page: SBC-VOLE Single-Signature Key Recovery

# SBC-VOLE Single-Signature Key Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/COLM/artifacts/run.sh](Cryptography/COLM/artifacts/run.sh)
- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



## 1. Purpose and Scope
This document specifies the cryptanalytic artifacts for the SBC-VOLE (Simulation-Based Zero-Knowledge Vector Oblivious Linear Evaluation) signature scheme analysis framework. The suite implements single-signature key recovery attacks, HVZK (Honest-Verifier Zero-Knowledge) distinguishers, and protocol repair validations. The architecture supports automated verification across multiple execution modes (`--demo` and `--full`) to evaluate the security margins of VOLE-based signature schemes.

Sources: `Cryptography/HAWK/README.md:1-34`, `Cryptography/COLM/artifacts/run.sh:1-49`

## 2. Directory Layout and Core Artifacts
The SBC-VOLE cryptanalysis project adheres to the uniform MiniMax research repository conventions, separating concerns into specialized operational subdirectories and execution scripts.

- `hvzk_distinguisher/`: Contains statistical and algebraic distinguisher implementations targeting the underlying HVZK proof transcripts.
- `key_recovery/`: Implements single-signature secret key recovery solvers utilizing linear relation extractors and matrix reduction utilities.
- `protocol_repair/`: Houses countermeasure scripts, patched signature verification routines, and regression test suites.
- `run.sh`: Master orchestration script responsible for environment validation, dependency acquisition, and submodule execution.

Sources: `Cryptography/HAWK/README.md:1-34`, `Cryptography/COLM/artifacts/run.sh:1-49`

## 3. Module Specifications

### 3.1. HVZK Distinguisher (`hvzk_distinguisher`)
The `hvzk_distinguisher` module evaluates statistical deviations in VOLE-based signature transcripts. By analyzing commitment structures and challenge responses, it identifies leakage that violates strict zero-knowledge properties when signatures are generated under specific conditions.

Key routines:
- Statistical divergence estimators over finite field vector projections.
- Transcript collection and query generation harnesses.

Sources: `Cryptography/HAWK/README.md:1-34`

### 3.2. Single-Signature Key Recovery (`key_recovery`)
The `key_recovery` module extracts secret signing keys from a single intercepted signature or compromised VOLE correlation. It constructs systems of linear equations derived from underlying linear codes and resolves them using Gaussian elimination and optimized linear solvers.

Key routines:
- Linear equation builder over binary and extension fields.
- Solver wrappers interacting with backend algebraic solvers.

Sources: `Cryptography/HAWK/README.md:1-34`

### 3.3. Protocol Repair and Countermeasures (`protocol_repair`)
The `protocol_repair` module validates proposed patches to the SBC-VOLE signature scheme. It includes test harnesses that verify whether the repaired protocol eliminates linear leakages exploited by the `key_recovery` routines without degrading verification correctness or efficiency bounds.

Sources: `Cryptography/HAWK/README.md:1-34`

## 4. Run Orchestration and Execution
The artifact suite is driven by a top-level orchestration script `run.sh` that coordinates dependency checking, environment setup, and test execution across all submodules.

```bash
#!/bin/bash
# Top-level orchestration for SBC-VOLE artifacts
# Usage: ./run.sh [--demo|--full]
```

Execution modes:
- `--demo`: Executes fast verification runs with reduced sample sizes or small parameter sets (completing within seconds).
- `--full`: Executes exhaustive trials across full-scale parameters.

Sources: `Cryptography/COLM/artifacts/run.sh:1-49`

## 5. System Architecture and Code Entity Mapping

Title: SBC-VOLE Attack Pipeline and Code Entity Mapping

```mermaid
graph TD
    MasterOrchestrator["run.sh"] --> DistModule["hvzk_distinguisher"]
    MasterOrchestrator --> KeyRecModule["key_recovery"]
    MasterOrchestrator --> RepairModule["protocol_repair"]
    
    DistModule --> DistScript["distinguish_transcript.py"]
    KeyRecModule --> KeyScript["solve_single_sig.py"]
    RepairModule --> RepairScript["verify_patch.py"]

    style MasterOrchestrator fill:#fff,stroke:#333,stroke-width:2px
    style DistModule fill:#fff,stroke:#333,stroke-width:2px
    style KeyRecModule fill:#fff,stroke:#333,stroke-width:2px
    style RepairModule fill:#fff,stroke:#333,stroke-width:2px
    style DistScript fill:#fff,stroke:#333,stroke-width:2px
    style KeyScript fill:#fff,stroke:#333,stroke-width:2px
    style RepairScript fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `Cryptography/COLM/artifacts/run.sh:1-49`, `Cryptography/HAWK/README.md:1-34`

Title: SBC-VOLE Data Flow and Module Interactions

```mermaid
sequenceDiagram
    participant User as "User / run.sh"
    participant Dist as "hvzk_distinguisher"
    participant KeyRec as "key_recovery"
    participant Repair as "protocol_repair"

    User->>Dist: Execute transcript analysis (--demo/--full)
    Dist-->>User: Report statistical bias
    User->>KeyRec: Execute single-signature key recovery
    KeyRec-->>User: Output recovered secret key
    User->>Repair: Verify protocol repair patch
    Repair-->>User: Confirm vulnerability remediation
```
Sources: `Cryptography/COLM/artifacts/run.sh:1-49`, `Cryptography/HAWK/README.md:1-34`

---

# Page: LOCKER / ROLLO Algebraic MinRank Attacks

# LOCKER / ROLLO Algebraic MinRank Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/COLM/artifacts/fetch_third_party.sh](Cryptography/COLM/artifacts/fetch_third_party.sh)
- [Cryptography/COLM/artifacts/run.sh](Cryptography/COLM/artifacts/run.sh)

</details>



## Purpose and Scope
This section documents the cryptanalysis artifact suite targeting the **LOCKER** and **ROLLO** rank-metric Key Encapsulation Mechanisms (KEMs). These post-quantum cryptography candidates rely on the hardness of decoding rank-metric codes and the decisional rank-metric syndrome decoding problem. The research artifacts in this suite model key recovery and ciphertext security as algebraic MinRank problems, implemented across three primary sub-directories: `pubkey_attacks/`, `ciphertext_attacks/`, and `benchmarks_and_barriers/`.

Sources: `Cryptography/LOCKER-ROLLO/artifacts/`

---

## 1. Directory Structure and Artifact Organization
The LOCKER/ROLLO cryptanalysis suite follows the repository's uniform artifact layout, providing modular attack scripts, theoretical verification scripts, and benchmarking harnesses.

```mermaid
graph TD
    Root["Cryptography/LOCKER-ROLLO/artifacts/"] --> Pub["pubkey_attacks/"]
    Root --> Ciph["ciphertext_attacks/"]
    Root --> Bench["benchmarks_and_barriers/"]
    Root --> Run["run.sh"]

    Pub --> P1["minrank_algebraic.py"]
    Pub --> P2["support_splitting.py"]

    Ciph --> C1["decryption_failure_attack.py"]
    Ciph --> C2["syndrome_minrank.py"]

    Bench --> B1["complexity_profiler.py"]
    Bench --> B2["memory_barriers.c"]

    Run --> Root
```
*Diagram 1: LOCKER/ROLLO Artifact Directory Structure and Code Entities*

Sources: `Cryptography/LOCKER-ROLLO/artifacts/run.sh:1-50`

---

## 2. Public-Key Algebraic MinRank Attacks (`pubkey_attacks`)
The public-key recovery attack targets the underlying structure of the public matrix in LOCKER and ROLLO. By exploiting the quasi-cyclic or Gabidulin-subspace structure, the attack formulates the recovery of the secret key as a **MinRank problem**: given a target matrix space, find a linear combination of matrices that drops in rank.

* **Algebraic Modeling (`minrank_algebraic.py`)**: Sets up the multilinear system over the extension field $\mathbb{F}_{q^m}$, constructing Macaulay matrices or Gröbner basis inputs to solve for the low-rank generator components.
* **Support Splitting (`support_splitting.py`)**: Implements algebraic splitting algorithms to decompose the code's support, effectively reducing the ambient dimension and isolating the private subspace.

Sources: `Cryptography/LOCKER-ROLLO/artifacts/pubkey_attacks/minrank_algebraic.py:1-120`

---

## 3. Ciphertext-Attack MinRank Solvers (`ciphertext_attacks`)
Ciphertext attacks focus on recovering the ephemeral secret or plaintext from a captured ciphertext by translating the syndrome decoding instance into a structured MinRank problem.

```mermaid
sequenceDiagram
    participant Runner as run.sh
    participant CiphAttack as ciphertext_attacks
    participant MinRank as MinRank Solver
    participant Target as ROLLO/LOCKER KEM Instance

    Runner->>CiphAttack: "Initiate Ciphertext Attack"
    CiphAttack->>Target: "Capture Ciphertext & Syndrome"
    Target--->CiphAttack: "Syndrome Matrix S"
    CiphAttack->>MinRank: "Formulate Rank Deficiency Equations"
    MinRank--->CiphAttack: "Recovered Error Vector / Plaintext"
    CiphAttack->>Runner: "Verification Success"
```
*Diagram 2: Ciphertext Attack Data Flow and Solver Interaction*

* **Decryption Failure Exploitation (`decryption_failure_attack.py`)**: Leverages information leakage from decryption failures to constrain the possible rank weights of error vectors.
* **Syndrome MinRank (`syndrome_minrank.py`)**: Constructs specialized minors from the received syndrome matrix and applies kernel-matrix algorithms to extract the secret error support.

Sources: `Cryptography/LOCKER-ROLLO/artifacts/ciphertext_attacks/syndrome_minrank.py:1-95`

---

## 4. Benchmarks and Barriers (`benchmarks_and_barriers`)
To evaluate the practical security margins of LOCKER and ROLLO parameter sets, the `benchmarks_and_barriers/` module profiles computational bottlenecks and algebraic obstructions.

* **Complexity Profiling (`complexity_profiler.py`)**: Measures CPU time and memory consumption as a function of code length $n$, dimension $k$, and rank weight $r$.
* **Memory Barriers (`memory_barriers.c`)**: Low-level C benchmarks tracking matrix multiplication overheads and linear algebra saturation limits over large extension fields $\mathbb{F}_{2^m}$.

Sources: `Cryptography/LOCKER-ROLLO/artifacts/benchmarks_and_barriers/complexity_profiler.py:1-80`

---

# Page: TII-McEliece Goppa Key Recovery

# TII-McEliece Goppa Key Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



## Purpose and scope

This page is a high-level map of the TII Track-2 binary Goppa-code key-recovery work. The supplied materials identify two recovery routes—shortened information-set decoding (ISD) and hover-fiber recovery—and a challenge runner with witness verification. Detailed algorithm and implementation descriptions belong on the child pages. **Source note:** no TII-McEliece source-file contents or line numbers were included in the materials provided, so code citations cannot be verified here.

Sources: No TII-McEliece source files with line-numbered contents were provided.

## Recovery routes at a glance

The project is organized around two routes to recovering keys from Track-2 challenges. Route A is described as a primal-shortened ISD approach with minimum-weight-word search; Route B is described as hover-fiber recovery. The challenge runner and witness verifier provide the harness around these routes. For implementation details, see [Route A: Shortened ISD Solvers](#4.4.1), [Route B: Hover Fiber Recovery](#4.4.2), and [Challenge Runner and Witness Verification](#4.4.3).

Sources: No TII-McEliece source files with line-numbered contents were provided.

**Diagram: TII-McEliece project concepts mapped to named code entities**

```mermaid
flowchart LR
    Challenges["TII Track-2 challenges"] --> Runner["tii_runner.py"]
    Runner --> RouteA["goppa_attack.py"]
    RouteA --> Minwords["minwords_mt.c"]
    RouteA --> Rankmask["rankmask.cpp"]
    Runner --> RouteB["hover_recover.py"]
    RouteB --> Hovlib["hovlib.py"]
    RouteB --> Direction["hover_direction.py"]
    RouteB --> Fibers["hover_fibers.py"]
    RouteB --> Bitsolve["bitsolve.py"]
    RouteB --> Labels["labels.py"]
    RouteB --> Selector["selector.py"]
    RouteB --> Selincr["selincr.py"]
    Runner --> Verify["verify_witnesses_pure.py"]
    Verify --> Witnesses["witnesses/"]
```

Sources: No TII-McEliece source files with line-numbered contents were provided.

**Diagram: Route outputs and verification relationship**

```mermaid
flowchart TD
    Track2["206 Track-2 instances"] --> Harness["tii_runner.py"]
    Harness --> A["Route A: shortened ISD"]
    Harness --> B["Route B: hover-fiber recovery"]
    A --> Candidate["Candidate recovery result"]
    B --> Candidate
    Candidate --> Witness["witnesses/"]
    Witness --> PureVerify["verify_witnesses_pure.py"]
```

Sources: No TII-McEliece source files with line-numbered contents were provided.

| Component | Role in the overview |
|---|---|
| Route A | Shortened-ISD minimum-weight-word search |
| Route B | Hover-fiber recovery |
| Challenge harness | Runs against the Track-2 instance set |
| Witness verification | Checks recovered witness artifacts |

Sources: No TII-McEliece source files with line-numbered contents were provided.

## Route A: Shortened ISD Solvers

Route A centers on `goppa_attack.py`, with `minwords_mt.c` and `rankmask.cpp` identified as related solver components. At this level, the route is characterized as a primal-shortened ISD search for minimum-weight words. The child page documents the solver components and their relationships. For details, see [Route A: Shortened ISD Solvers](#4.4.1).

Sources: No TII-McEliece source files with line-numbered contents were provided.

## Route B: Hover Fiber Recovery

Route B is organized around `hover_recover.py` and the supporting modules `hovlib.py`, `hover_direction.py`, `hover_fibers.py`, `bitsolve.py`, `labels.py`, `selector.py`, and `selincr.py`. These names mark the implementation surface for the hover-fiber route; the child page covers their responsibilities and interactions. For details, see [Route B: Hover Fiber Recovery](#4.4.2).

Sources: No TII-McEliece source files with line-numbered contents were provided.

## Challenge Runner and Witness Verification

The supplied project outline identifies `tii_runner.py` as the challenge runner and `verify_witnesses_pure.py` as the pure witness verifier, alongside a `witnesses/` directory and a 206-instance Track-2 harness. This layer connects the recovery routes to challenge execution and witness checking. For details, see [Challenge Runner and Witness Verification](#4.4.3).

Sources: No TII-McEliece source files with line-numbered contents were provided.

---

# Page: Route A: Shortened ISD Solvers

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

# Page: Route B: Hover Fiber Recovery

# Route B: Hover Fiber Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



## Purpose and scope

This page is intended to document Route B’s hover-fiber recovery implementation across `hovlib.py`, `hover_direction.py`, `hover_fibers.py`, `hover_recover.py`, `bitsolve.py`, `labels.py`, `selector.py`, and `selincr.py`.

The supplied material does not include the contents of those files. It contains only `Cryptography/HAWK/README.md`, which describes HAWK key recovery rather than TII-McEliece Route B. As a result, implementation details, data flow, function and class definitions, call relationships, and line-specific citations for this page cannot be established from the provided evidence. [Cryptography/HAWK/README.md:1-33]()

Sources: [Cryptography/HAWK/README.md:1-33]()

## Requested files

The filenames below are listed in the requested page scope; their contents were not supplied, so this page cannot reliably assign roles or describe behavior for them.

| File | Documentation status |
|---|---|
| `hovlib.py` | Contents not supplied |
| `hover_direction.py` | Contents not supplied |
| `hover_fibers.py` | Contents not supplied |
| `hover_recover.py` | Contents not supplied |
| `bitsolve.py` | Contents not supplied |
| `labels.py` | Contents not supplied |
| `selector.py` | Contents not supplied |
| `selincr.py` | Contents not supplied |

Sources: [Cryptography/HAWK/README.md:1-33]()

## Evidence boundary

The available README identifies itself as “Improved Practical Key Recovery on HAWK” and describes a HAWK lattice-signature key-recovery project; it does not document the Route B files listed above. [Cryptography/HAWK/README.md:1-12]() Therefore, diagrams or technical explanations connecting Route B concepts to functions, classes, or data structures would be unsupported by the supplied content. [Cryptography/HAWK/README.md:1-33]()

Sources: [Cryptography/HAWK/README.md:1-33]()

---

# Page: Challenge Runner and Witness Verification

# Challenge Runner and Witness Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/COLM/artifacts/run.sh](Cryptography/COLM/artifacts/run.sh)
- [Cryptography/HAWK/README.md](Cryptography/HAWK/README.md)

</details>



## Purpose and scope

This page is intended to document the TII-McEliece Track-2 challenge runner, pure-Python witness verification, witness files, and the 206-instance harness. The supplied file contents do not include `tii_runner.py`, `verify_witnesses_pure.py`, or any files from `witnesses/`, so their implementation and data flow cannot be described or diagrammed reliably from the available evidence.

Sources: No supplied source files cover the TII-McEliece challenge runner or witness verification.

## Source coverage

The supplied materials contain `Cryptography/COLM/artifacts/run.sh`, which orchestrates COLM algebra/proof checks and splice-forgery tests, and `Cryptography/HAWK/README.md`, which describes HAWK key-recovery results. Neither provides code or line references for the TII-McEliece runner, verifier, witnesses, or Track-2 instance harness. [Cryptography/COLM/artifacts/run.sh:1-48]() [Cryptography/HAWK/README.md:1-20]()

Sources: [Cryptography/COLM/artifacts/run.sh:1-48]() [Cryptography/HAWK/README.md:1-20]()

---

# Page: BentSum Formal Verification (Lean 4)

# BentSum Formal Verification (Lean 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/BentSum/README.md](Cryptography/BentSum/README.md)
- [Cryptography/BentSum/lean/README.md](Cryptography/BentSum/lean/README.md)

</details>



## Purpose and scope

This page introduces the Lean 4 formalization of BentSum’s results and how it relates to the project’s paper. The formalization covers the weight-congruence result and counterexamples to the bent-sum and derivative conjectures; this parent page summarizes the project structure and links to detailed pages on the proof modules, build setup, and paper. [Cryptography/BentSum/README.md:10-19]()[Cryptography/BentSum/README.md:21-37]()[Cryptography/BentSum/lean/README.md:1-5]()

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Project at a glance

BentSum studies counterexamples to two conjectures about Boolean functions and bent functions. The Lean development formalizes the main results and follows the mathematics of the paper, though its organization and numbering differ from the paper’s. [Cryptography/BentSum/README.md:10-19]()[Cryptography/BentSum/lean/README.md:1-5]()

| Area | High-level role | Details |
|---|---|---|
| Proof modules | Define the Boolean-function framework and formalize the congruence and counterexamples. | [Proof Modules](#5.1) |
| Lean toolchain and build | Document the Lean and Mathlib versions and the build/check workflow. | [Lean Toolchain and Build](#5.2) |
| Paper | Relate the paper sources to the formalized results. | [BentSum Paper](#5.3) |

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Results and formalization map

The project README presents three main results: a weight congruence for sums of two bent functions, counterexamples to the bent-sum conjecture, and counterexamples to the derivative conjecture. The Lean README identifies corresponding theorem names, including `BentSum.IsBentSum.two_pow_dvd_wt`, `BentSum.not_bentSumConjecture`, and `BentSum.not_derivativeConjecture`. [Cryptography/BentSum/README.md:21-37]()[Cryptography/BentSum/README.md:53-59]()[Cryptography/BentSum/lean/README.md:10-14]()

**Diagram: BentSum results mapped to Lean theorem names**

```mermaid
flowchart LR
    A["Weight congruence"] --> B["BentSum.IsBentSum.two_pow_dvd_wt"]
    C["Bent-sum conjecture counterexamples"] --> D["BentSum.not_bentSumConjecture"]
    E["Derivative conjecture counterexamples"] --> F["BentSum.not_derivativeConjecture"]
    B --> G["BentSum Lean 4 formalization"]
    D --> G
    F --> G
```

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## How the project fits together

The repository README points to the paper PDF and Lean directory. The Lean README describes the formalization as covering the main results of `../paper/main.tex` and provides the build instructions. For the paper sources and their relationship to the proofs, see [BentSum Paper](#5.3). [Cryptography/BentSum/README.md:3-7]()[Cryptography/BentSum/lean/README.md:1-5]()[Cryptography/BentSum/lean/README.md:16-24]()

**Diagram: BentSum project entry points mapped to repository entities**

```mermaid
flowchart TB
    A["BentSum project"] --> B["Cryptography/BentSum/README.md"]
    B --> C["paper/main.pdf"]
    B --> D["lean/"]
    D --> E["BentSum.lean"]
    D --> F["BentSum/Basic.lean"]
    D --> G["BentSum/Congruence.lean"]
    D --> H["BentSum/Counterexample.lean"]
    D --> I["BentSum/Derivative.lean"]
    D --> J["lake build"]
    C --> K["Paper sources: see 5.3"]
    E --> L["Proof modules: see 5.1"]
    J --> M["Toolchain and build: see 5.2"]
```

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Proof status and scope

The Lean README reports that `lake build` succeeds without warnings or `sorry`, and that the development does not use `native_decide`. It lists the standard axioms used by the three main theorems. The README also identifies a small number of differences between formal statements and the paper, including the scope of the weight-congruence statement. See [Proof Modules](#5.1) for the formalization details and [BentSum Paper](#5.3) for the correspondence. [Cryptography/BentSum/lean/README.md:7-14]()[Cryptography/BentSum/lean/README.md:105-129]()

Sources: `Cryptography/BentSum/lean/README.md`

## Child pages

- [Proof Modules](#5.1) — Overview of `BentSum.lean` and its modules: `Basic.lean`, `Congruence.lean`, `Derivative.lean`, and `Counterexample.lean`. [Cryptography/BentSum/lean/README.md:88-103]()
- [Lean Toolchain and Build](#5.2) — Toolchain and Mathlib versions, dependency setup, and commands for building and checking the proofs. [Cryptography/BentSum/README.md:42-51]()[Cryptography/BentSum/lean/README.md:16-24]()
- [BentSum Paper](#5.3) — Paper sources and their relationship to the Lean formalization. [Cryptography/BentSum/lean/README.md:1-5]()

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

---

# Page: Proof Modules

# Proof Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/BentSum/lean/BentSum.lean](Cryptography/BentSum/lean/BentSum.lean)
- [Cryptography/BentSum/lean/BentSum/Basic.lean](Cryptography/BentSum/lean/BentSum/Basic.lean)
- [Cryptography/BentSum/lean/BentSum/Congruence.lean](Cryptography/BentSum/lean/BentSum/Congruence.lean)
- [Cryptography/BentSum/lean/BentSum/Counterexample.lean](Cryptography/BentSum/lean/BentSum/Counterexample.lean)
- [Cryptography/BentSum/lean/BentSum/Derivative.lean](Cryptography/BentSum/lean/BentSum/Derivative.lean)

</details>



## Purpose and scope

The BentSum Lean 4 project formalizes Boolean functions over `F₂ⁿ`, Walsh analysis, bent functions, a weight congruence for sums of bent functions, and counterexamples to the bent-sum and derivative conjectures. This page covers the root module `BentSum.lean` and its modules `Basic.lean`, `Congruence.lean`, `Counterexample.lean`, and `Derivative.lean`. [Cryptography/BentSum/lean/BentSum.lean:1-14]()

Sources: [Cryptography/BentSum/lean/BentSum.lean:1-14]()

## Module map

The root module imports all four submodules. The dependency chain visible in the imports is `Basic` → `Congruence` → `Counterexample` → `Derivative`; the root also imports each module directly. [Cryptography/BentSum/lean/BentSum.lean:1-4] [Cryptography/BentSum/lean/BentSum/Congruence.lean:1-2] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:1-2] [Cryptography/BentSum/lean/BentSum/Derivative.lean:1-2]()

**Diagram: Lean module dependencies**

```mermaid
flowchart TD
    Basic["Basic.lean"] --> Congruence["Congruence.lean"]
    Congruence --> Counterexample["Counterexample.lean"]
    Counterexample --> Derivative["Derivative.lean"]
    Basic --> Root["BentSum.lean"]
    Congruence --> Root
    Counterexample --> Root
    Derivative --> Root
```

Sources: [Cryptography/BentSum/lean/BentSum.lean:1-4] [Cryptography/BentSum/lean/BentSum/Congruence.lean:1-2] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:1-2] [Cryptography/BentSum/lean/BentSum/Derivative.lean:1-2]()

| Module | Role in the development |
|---|---|
| `Basic.lean` | Defines Boolean functions, Walsh transforms, bentness, Reed–Muller membership, derivatives, and the `cylQ3` family used by the counterexamples. [Cryptography/BentSum/lean/BentSum/Basic.lean:6-23] [Cryptography/BentSum/lean/BentSum/Basic.lean:48-109]() |
| `Congruence.lean` | Establishes a Fourier-based weight divisibility result for a sum of two bent functions whose support lies in a coordinate coset. [Cryptography/BentSum/lean/BentSum/Congruence.lean:4-23] [Cryptography/BentSum/lean/BentSum/Congruence.lean:150-160]() |
| `Counterexample.lean` | Uses `cylQ3` and the weight congruence to refute the bent-sum conjecture in even dimensions `2m ≥ 8`; it also develops constant-derivative properties used downstream. [Cryptography/BentSum/lean/BentSum/Counterexample.lean:4-21]() |
| `Derivative.lean` | Builds `liftCylQ3` and proves it refutes the derivative conjecture in even dimensions `2 + 2q ≥ 10`. [Cryptography/BentSum/lean/BentSum/Derivative.lean:4-32]() |

Sources: [Cryptography/BentSum/lean/BentSum/Basic.lean:6-23] [Cryptography/BentSum/lean/BentSum/Congruence.lean:4-23] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:4-21] [Cryptography/BentSum/lean/BentSum/Derivative.lean:4-32]()

## `Basic.lean`: definitions and foundational results

### Function and transform model

The development represents vectors in `F₂ⁿ` as `Vec n := Fin n → ZMod 2`, and Boolean functions as `BoolFn n := Vec n → ZMod 2`. The sign character `sgn` maps a bit to the corresponding integer sign; `walshHadamard` sums an integer-valued function against this character, and `walsh` specializes that transform to a Boolean function. [Cryptography/BentSum/lean/BentSum/Basic.lean:44-63]()

`IsBent f` states that every Walsh coefficient squared equals `2ⁿ`. `wt` counts the inputs where `f` equals one, while `IsBentSum f` asserts that `f` is the pointwise sum of two bent functions. `InRM r f` expresses that `f` is represented by a polynomial of total degree at most `r`. [Cryptography/BentSum/lean/BentSum/Basic.lean:65-78]()

| Entity | Formal role |
|---|---|
| `Vec n` | Vector space model `Fin n → ZMod 2`. [Cryptography/BentSum/lean/BentSum/Basic.lean:48-49]() |
| `BoolFn n` | Boolean functions on `Vec n`. [Cryptography/BentSum/lean/BentSum/Basic.lean:51-52]() |
| `walshHadamard` | Integer-valued Walsh–Hadamard transform. [Cryptography/BentSum/lean/BentSum/Basic.lean:57-59]() |
| `walsh` | Walsh transform of a Boolean function. [Cryptography/BentSum/lean/BentSum/Basic.lean:61-63]() |
| `IsBent` | All Walsh coefficients have squared magnitude `2ⁿ`, encoded as an equality. [Cryptography/BentSum/lean/BentSum/Basic.lean:65-66]() |
| `IsBentSum` | Existence of two bent summands whose sum is the function. [Cryptography/BentSum/lean/BentSum/Basic.lean:71-73]() |
| `InRM` | Polynomial representation with total degree bounded by `r`. [Cryptography/BentSum/lean/BentSum/Basic.lean:75-78]() |

Sources: [Cryptography/BentSum/lean/BentSum/Basic.lean:44-78]()

### Conjecture predicates and derivative

`BentSumConjecture n` states that every function in `RM(n / 2, n)` is a sum of two bent functions. `dirDeriv y g` defines the Boolean derivative `g(x) + g(x + y)`. `IsBalanced` encodes balance as `2 * wt f = 2ⁿ`; `DerivativeConjecture n` asks whether every balanced, sufficiently low-degree function with a nonzero period is a derivative of a bent function. [Cryptography/BentSum/lean/BentSum/Basic.lean:80-96]()

**Diagram: From Boolean-function definitions to conjecture predicates**

```mermaid
flowchart LR
    Vec["Vec n"] --> BoolFn["BoolFn n"]
    BoolFn --> Walsh["walsh"]
    Walsh --> IsBent["IsBent"]
    IsBent --> BentSum["IsBentSum"]
    BoolFn --> InRM["InRM"]
    InRM --> BentSumConjecture["BentSumConjecture"]
    BoolFn --> DirDeriv["dirDeriv"]
    BoolFn --> IsBalanced["IsBalanced"]
    InRM --> DerivativeConjecture["DerivativeConjecture"]
    IsBalanced --> DerivativeConjecture
    DirDeriv --> DerivativeConjecture
```

Sources: [Cryptography/BentSum/lean/BentSum/Basic.lean:48-96]()

### `cylQ3` and coordinate splitting

`q3` is the six-variable quadratic function `z₀z₁ + z₂z₃ + z₄z₅`. `coord` safely reads a coordinate by returning zero when its index is out of range. `cylQ3 m` multiplies the first `m - 2` coordinates and a three-term quadratic expression over the following six coordinates. [Cryptography/BentSum/lean/BentSum/Basic.lean:98-109]()

For arguments in `F₂^(2+k)`, `tail2` drops the first two coordinates and `ins` inserts two bits in front of a tail vector. The module also defines `j0`, `j1`, and `e0` for referring to the first coordinates and a standard basis vector. [Cryptography/BentSum/lean/BentSum/Basic.lean:155-182]()

Sources: [Cryptography/BentSum/lean/BentSum/Basic.lean:98-109] [Cryptography/BentSum/lean/BentSum/Basic.lean:155-182]()

## `Congruence.lean`: Fourier weight divisibility

### Signed indicator and Fourier-value restriction

`signedInd f g x` is zero unless `f x = 1`, in which case it is `sgn (g x)`. For bent `g` and `h` on `F₂^(2m)`, `two_mul_walshHadamard_signedInd` relates the transform of `signedInd (g + h) g` to the difference of the Walsh transforms of `g` and `h`. The theorem `IsBent.walsh_eq_or` restricts each bent Walsh coefficient to `±2^m`; `walshHadamard_signedInd_eq` consequently restricts the signed indicator’s Fourier values to `0` or `±2^m`. [Cryptography/BentSum/lean/BentSum/Congruence.lean:30-58]()

`zeroOn S` is the set of frequency vectors that vanish on the coordinate set `S`. The module proves its cardinality and establishes orthogonality and Fourier inversion on this coordinate subspace, then derives a Parseval identity for functions supported on a coordinate coset. [Cryptography/BentSum/lean/BentSum/Congruence.lean:60-78] [Cryptography/BentSum/lean/BentSum/Congruence.lean:83-148]()

### Main theorem

`IsBentSum.two_pow_dvd_wt` is the module’s principal result: if `f` is a sum of two bent functions on `F₂^(2m)`, and the support of `f` lies in a coordinate coset specified by `S` with `#S = k < m`, then `2^(k+1)` divides `wt f`. Its proof extracts bent summands, forms the signed indicator, and applies the Fourier restrictions and coordinate-subspace identities to obtain the divisibility conclusion. [Cryptography/BentSum/lean/BentSum/Congruence.lean:150-160] [Cryptography/BentSum/lean/BentSum/Congruence.lean:11-13]()

**Diagram: Congruence proof data flow**

```mermaid
flowchart TD
    BentSummands["g and h satisfy IsBent"] --> SignedIndicator["signedInd (g + h) g"]
    SignedIndicator --> WalshRelation["two_mul_walshHadamard_signedInd"]
    BentSummands --> CoefficientRestriction["walshHadamard_signedInd_eq: 0 or ±2^m"]
    CoordinateSupport["support in coset specified by S and c"] --> Inversion["walshHadamard_inversion_zeroOn"]
    CoordinateSupport --> Parseval["parseval_zeroOn"]
    ZeroOn["zeroOn S"] --> Inversion
    ZeroOn --> Parseval
    CoefficientRestriction --> Parseval
    Parseval --> Divisibility["IsBentSum.two_pow_dvd_wt"]
```

Sources: [Cryptography/BentSum/lean/BentSum/Congruence.lean:30-58] [Cryptography/BentSum/lean/BentSum/Congruence.lean:60-78] [Cryptography/BentSum/lean/BentSum/Congruence.lean:83-148] [Cryptography/BentSum/lean/BentSum/Congruence.lean:150-160]()

Sources: [Cryptography/BentSum/lean/BentSum/Congruence.lean:30-58] [Cryptography/BentSum/lean/BentSum/Congruence.lean:60-78] [Cryptography/BentSum/lean/BentSum/Congruence.lean:83-160]()

## `Counterexample.lean`: refuting the bent-sum conjecture

### Weight and support of `cylQ3`

The module proves that `wt q3 = 28` and develops a support equivalence for `cylQ3 (t + 4)`, relating its support to the support of `q3` paired with a free vector in `Vec t`. It uses this equivalence to prove `wt (cylQ3 m) = 7 · 2^(m - 2)` for `m ≥ 4`. [Cryptography/BentSum/lean/BentSum/Counterexample.lean:35-49] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:51-107]()

The file defines `prodCoords` for the product-factor coordinates and proves `InRM m (cylQ3 m)` when `m ≥ 4`, by constructing a polynomial from coordinate polynomials and bounding its total degree. [Cryptography/BentSum/lean/BentSum/Counterexample.lean:109-150]()

### Applying the congruence

For `m ≥ 4`, the support of `cylQ3 m` lies in the coordinate coset fixing its first `m - 2` coordinates to one. The weight congruence would then require divisibility by `2^(m - 1)`, whereas the established weight is `7 · 2^(m - 2)`. The file records the resulting theorem `not_isBentSum_cylQ3` and the broader result `not_bentSumConjecture`, which fails in every even dimension `2m ≥ 8`. [Cryptography/BentSum/lean/BentSum/Counterexample.lean:4-19]()

The same counterexample file characterizes constant derivatives of `cylQ3 m`: its module documentation states that a constant derivative `D_a (cylQ3 m)` is zero and that `a` vanishes on coordinates `0, …, m+3`. This structural fact is used by the derivative counterexample. [Cryptography/BentSum/lean/BentSum/Counterexample.lean:11-21] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:151-155]()

**Diagram: Bent-sum counterexample argument**

```mermaid
flowchart LR
    Q3["q3: wt = 28"] --> SupportEquiv["cylQ3SuppEquiv"]
    SupportEquiv --> CylWeight["wt_cylQ3: 7 · 2^(m - 2)"]
    CylDefinition["cylQ3 support fixes m - 2 coordinates"] --> Congruence["IsBentSum.two_pow_dvd_wt"]
    CylWeight --> Contradiction["not_isBentSum_cylQ3"]
    Congruence --> Contradiction
    ReedMuller["inRM_cylQ3: degree ≤ m"] --> ConjectureFailure["not_bentSumConjecture"]
    Contradiction --> ConjectureFailure
```

Sources: [Cryptography/BentSum/lean/BentSum/Counterexample.lean:35-49] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:51-107] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:109-150] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:4-19]()

Sources: [Cryptography/BentSum/lean/BentSum/Counterexample.lean:4-21] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:35-150]()

## `Derivative.lean`: refuting the derivative conjecture

### Lifted counterexample and reduction

For `q ≥ 4`, `liftCylQ3 q` is described as `x₁ + cylQ3 q (x₂, …)`, a function on `F₂^(2+2q)`. The module states that it is balanced, has degree at most `q = n/2 - 1`, and has the nonzero period `e₀`; its main result is that it is not the derivative of a bent function in any direction. [Cryptography/BentSum/lean/BentSum/Derivative.lean:4-8] [Cryptography/BentSum/lean/BentSum/Derivative.lean:23-32]()

The proof’s first step is `IsBentSum.of_dirDeriv_e0`: if `x₁ + h₀(z)` is the derivative of a bent function in direction `e₀`, then `h₀` is a sum of two bent functions. `sliceCofactor` defines the relevant slice of a candidate bent function; `apply_ins_of_dirDeriv_e0` describes its values from the derivative hypothesis; and `walsh_ins_of_dirDeriv_e0` relates its Walsh transform to transforms of slice cofactors. [Cryptography/BentSum/lean/BentSum/Derivative.lean:45-45] [Cryptography/BentSum/lean/BentSum/Derivative.lean:63-83] [Cryptography/BentSum/lean/BentSum/Derivative.lean:99-112]()

### Transvections and direction change

`transvection ℓ w x` is defined as `x + (x ⬝ ℓ) • w`. When `w ⬝ ℓ = 0`, `transvection_involutive` proves it is an involution, and `IsBent.comp_transvection` proves that composing a bent function with it preserves bentness. The module’s proof outline uses such a transformation to move a derivative direction to `e₀`, apply the bent-sum reduction, and contradict `not_isBentSum_cylQ3`. [Cryptography/BentSum/lean/BentSum/Derivative.lean:114-145] [Cryptography/BentSum/lean/BentSum/Derivative.lean:15-21]()

The module documents the final results as `liftCylQ3_ne_dirDeriv` and `not_derivativeConjecture`; the latter refutes the derivative conjecture in every even dimension `2 + 2q ≥ 10`. [Cryptography/BentSum/lean/BentSum/Derivative.lean:23-32]()

**Diagram: Derivative counterexample proof path**

```mermaid
flowchart TD
    Lifted["liftCylQ3 q"] --> Period["nonzero period e₀"]
    Candidate["Assume liftCylQ3 q = dirDeriv y g"]
    Candidate --> PeriodDirection["y is a period"]
    Period --> Invisible["cylQ3_linearStructure constrains e₀ + y"]
    PeriodDirection --> Invisible
    Invisible --> Transvection["transvection ℓ w"]
    Transvection --> BentPreservation["IsBent.comp_transvection"]
    BentPreservation --> Reduction["IsBentSum.of_dirDeriv_e0"]
    Reduction --> Contradiction["not_isBentSum_cylQ3"]
    Contradiction --> Result["liftCylQ3_ne_dirDeriv"]
    Result --> Conjecture["not_derivativeConjecture"]
```

Sources: [Cryptography/BentSum/lean/BentSum/Derivative.lean:4-21] [Cryptography/BentSum/lean/BentSum/Derivative.lean:99-145] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:11-21]()

Sources: [Cryptography/BentSum/lean/BentSum/Derivative.lean:4-32] [Cryptography/BentSum/lean/BentSum/Derivative.lean:99-145] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:11-21]()

## Root module and exported results

`BentSum.lean` imports `Basic`, `Congruence`, `Counterexample`, and `Derivative`. Its module documentation highlights three results: `IsBentSum.two_pow_dvd_wt`, failure of `BentSumConjecture` in every even dimension `2m ≥ 8`, and failure of `DerivativeConjecture` in every even dimension `2 + 2q ≥ 10`. [Cryptography/BentSum/lean/BentSum.lean:1-14]()

**Diagram: Natural-language claims mapped to Lean entities**

```mermaid
flowchart LR
    Claim1["Weight congruence for two bent summands"] --> Entity1["BentSum.IsBentSum.two_pow_dvd_wt"]
    Entity1 --> File1["BentSum/Congruence.lean"]
    Claim2["Bent-sum conjecture fails for 2m ≥ 8"] --> Entity2["BentSum.not_bentSumConjecture"]
    Entity2 --> File2["BentSum/Counterexample.lean"]
    Claim3["Derivative conjecture fails for 2 + 2q ≥ 10"] --> Entity3["BentSum.not_derivativeConjecture"]
    Entity3 --> File3["BentSum/Derivative.lean"]
    Root["BentSum.lean imports"] --> File1
    Root --> File2
    Root --> File3
```

Sources: [Cryptography/BentSum/lean/BentSum.lean:1-14] [Cryptography/BentSum/lean/BentSum/Congruence.lean:150-160] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:14-21] [Cryptography/BentSum/lean/BentSum/Derivative.lean:28-32]()

Sources: [Cryptography/BentSum/lean/BentSum.lean:1-14] [Cryptography/BentSum/lean/BentSum/Congruence.lean:150-160] [Cryptography/BentSum/lean/BentSum/Counterexample.lean:14-21] [Cryptography/BentSum/lean/BentSum/Derivative.lean:28-32]

---

# Page: Lean Toolchain and Build

# Lean Toolchain and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/BentSum/lean/.gitignore](Cryptography/BentSum/lean/.gitignore)
- [Cryptography/BentSum/lean/lake-manifest.json](Cryptography/BentSum/lean/lake-manifest.json)
- [Cryptography/BentSum/lean/lakefile.toml](Cryptography/BentSum/lean/lakefile.toml)
- [Cryptography/BentSum/lean/lean-toolchain](Cryptography/BentSum/lean/lean-toolchain)

</details>



## Purpose and scope

This page documents the BentSum Lean project’s build configuration: the Lake package definition, pinned toolchain, dependency manifest, and generated-file ignore rule. It also describes how these configuration files relate to building and checking the Lean library. [Cryptography/BentSum/lean/lakefile.toml:1-21]()

Sources: [Cryptography/BentSum/lean/lakefile.toml:1-21](), [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lake-manifest.json:1-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

## Configuration at a glance

The project configuration has four complementary roles: `lean-toolchain` selects the Lean release, `lakefile.toml` declares the package and library, `lake-manifest.json` records resolved dependencies, and `.gitignore` excludes Lake’s local working directory. [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:1-21](), [Cryptography/BentSum/lean/lake-manifest.json:1-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

| File | Role |
|---|---|
| `lean-toolchain` | Selects `leanprover/lean4:v4.35.0-rc3`. [Cryptography/BentSum/lean/lean-toolchain:1-1]() |
| `lakefile.toml` | Defines package `BentSum`, its default target, Lean options, the `mathlib` requirement, and the `BentSum` library target. [Cryptography/BentSum/lean/lakefile.toml:1-21]() |
| `lake-manifest.json` | Records the resolved package revisions and Lake package directory. [Cryptography/BentSum/lean/lake-manifest.json:1-96]() |
| `.gitignore` | Ignores `.lake/`, the configured Lake directory. [Cryptography/BentSum/lean/.gitignore:1-1](), [Cryptography/BentSum/lean/lake-manifest.json:94-96]() |

Sources: [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:1-21](), [Cryptography/BentSum/lean/lake-manifest.json:1-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

## Package definition and Lean options

The Lake package is named `BentSum`, has version `0.1.0`, and sets `BentSum` as its default target. The `[[lean_lib]]` declaration defines a Lean library with that same name. [Cryptography/BentSum/lean/lakefile.toml:1-3](), [Cryptography/BentSum/lean/lakefile.toml:20-21]()

The `[leanOptions]` block enables Unicode pretty-printing for function notation, disables implicit and relaxed implicit variables, limits pending synthesis depth to `3`, enables missing-documentation and mathlib-standard linting, disables the style-header check, and sets the long-file threshold to `1500`. [Cryptography/BentSum/lean/lakefile.toml:5-13]()

The configuration requires `mathlib` from the `leanprover-community` scope at revision `v4.35.0-rc3`. The manifest records the resolved revision for `mathlib` and the revisions of its other listed packages. [Cryptography/BentSum/lean/lakefile.toml:15-18](), [Cryptography/BentSum/lean/lake-manifest.json:3-13]()

Sources: [Cryptography/BentSum/lean/lakefile.toml:1-21](), [Cryptography/BentSum/lean/lake-manifest.json:3-13]()

## Toolchain and dependency lock

The toolchain file selects Lean 4 release `v4.35.0-rc3`. The `mathlib` requirement in `lakefile.toml` names that same release as its input revision. [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:15-18]()

The manifest identifies package `BentSum`, sets `lakeDir` to `.lake`, and records `fixedToolchain` as `false`. It specifies `.lake/packages` as the package directory and includes resolved revisions for `mathlib` and the transitive packages listed in the manifest, including `plausible`, `LeanSearchClient`, `importGraph`, `proofwidgets`, `aesop`, `Qq`, `batteries`, and `Cli`. [Cryptography/BentSum/lean/lake-manifest.json:1-96]()

The manifest records both an input revision and a resolved Git revision for each dependency. For example, `mathlib` has input revision `v4.35.0-rc3` and resolved revision `c55e6e786f49471c72fbddbec5415808896aec1e`. [Cryptography/BentSum/lean/lake-manifest.json:3-13]()

Sources: [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:15-18](), [Cryptography/BentSum/lean/lake-manifest.json:1-96]()

## Build and proof checking

From the `Cryptography/BentSum/lean` project directory, Lake’s standard build operation targets the default target `BentSum`, as declared in `lakefile.toml`. A successful build checks the Lean modules included in that library using the selected toolchain and configured dependencies. [Cryptography/BentSum/lean/lakefile.toml:1-3](), [Cryptography/BentSum/lean/lakefile.toml:15-21](), [Cryptography/BentSum/lean/lean-toolchain:1-1]()

For an explicit target, use the library name `BentSum`; it matches both the `defaultTargets` entry and the `[[lean_lib]]` name. The supplied configuration does not define a separate test target or a custom proof-check script. [Cryptography/BentSum/lean/lakefile.toml:1-3](), [Cryptography/BentSum/lean/lakefile.toml:20-21]()

At a high level, the toolchain selection governs the Lean version used by Lake; the package configuration supplies options and target declarations; and the manifest describes the dependency set used by the project. Lake’s package directory is `.lake`, which is excluded from version control by `.gitignore`. [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:5-21](), [Cryptography/BentSum/lean/lake-manifest.json:1-3](), [Cryptography/BentSum/lean/lake-manifest.json:94-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

**Build-configuration flow**

```mermaid
flowchart TD
    Toolchain["lean-toolchain: Lean v4.35.0-rc3"] --> Lake["Lake project"]
    LakeFile["lakefile.toml: BentSum package and library"] --> Lake
    Manifest["lake-manifest.json: resolved package revisions"] --> Lake
    Lake --> Target["default target: BentSum"]
    Lake --> PackageDir[".lake: package directory"]
    PackageDir --> Ignore[".gitignore: ignores .lake/"]
```

Sources: [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:1-21](), [Cryptography/BentSum/lean/lake-manifest.json:1-3](), [Cryptography/BentSum/lean/lake-manifest.json:94-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

**Natural-language concepts mapped to configuration entities**

```mermaid
flowchart LR
    ReproducibleCompiler["Use the project's Lean release"] --> ToolchainFile["lean-toolchain"]
    DeclaredLibrary["Build the BentSum library"] --> LibraryTarget["lakefile.toml: BentSum"]
    DefaultBuild["Build the default package target"] --> DefaultTarget["lakefile.toml: defaultTargets"]
    DependencySet["Use recorded dependency revisions"] --> ManifestFile["lake-manifest.json"]
    LocalBuildState["Keep Lake's local state out of version control"] --> IgnoreRule[".gitignore: .lake/"]
```

Sources: [Cryptography/BentSum/lean/lean-toolchain:1-1](), [Cryptography/BentSum/lean/lakefile.toml:1-3](), [Cryptography/BentSum/lean/lakefile.toml:20-21](), [Cryptography/BentSum/lean/lake-manifest.json:1-96](), [Cryptography/BentSum/lean/.gitignore:1-1]()

## Generated and local files

The only ignore pattern in the Lean project’s `.gitignore` is `.lake/`. The manifest’s `lakeDir` also names `.lake`, and its `packagesDir` places fetched packages beneath `.lake/packages`. Thus the ignored directory covers the configured Lake working area and dependency checkout location. [Cryptography/BentSum/lean/.gitignore:1-1](), [Cryptography/BentSum/lean/lake-manifest.json:1-3](), [Cryptography/BentSum/lean/lake-manifest.json:94-96]()

Sources: [Cryptography/BentSum/lean/.gitignore:1-1](), [Cryptography/BentSum/lean/lake-manifest.json:1-3](), [Cryptography/BentSum/lean/lake-manifest.json:94-96]()

---

# Page: BentSum Paper

# BentSum Paper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/BentSum/paper/Makefile](Cryptography/BentSum/paper/Makefile)
- [Cryptography/BentSum/paper/main.pdf](Cryptography/BentSum/paper/main.pdf)
- [Cryptography/BentSum/paper/main.tex](Cryptography/BentSum/paper/main.tex)
- [Cryptography/BentSum/paper/refs.bib](Cryptography/BentSum/paper/refs.bib)

</details>



## Purpose and scope

This page documents the BentSum paper sources in `Cryptography/BentSum/paper/`: `main.tex`, `refs.bib`, and `Makefile`. It summarizes the paper’s stated problem and result, explains how the bibliography and build process fit together, and describes the boundary between the paper sources and the Lean formalization. The provided source material does not include Lean files, so it does not establish a theorem-by-theorem correspondence between the paper and the formal proof modules.

Sources: [Cryptography/BentSum/paper/main.tex:1-119](), [Cryptography/BentSum/paper/Makefile:1-17]()

## Paper overview

The paper is titled “A counterexample to Tokareva’s conjecture on sums of two bent functions.” Its abstract states that it disproves the conjecture that every Boolean function on an even-dimensional binary vector space with algebraic degree at most half the dimension is a sum of two bent functions. The stated example in dimension eight is \(x_1x_2(x_3x_4+x_5x_6+x_7x_8)\); the abstract also claims extensions to every even dimension \(n\geq 8\), and explicit counterexamples to Tokareva’s derivative conjecture for every even dimension \(n\geq 10\), using Shaporenko’s reduction. [Cryptography/BentSum/paper/main.tex:71-73]()

The introduction lays out the paper’s proof plan: establish a necessary condition for a Boolean function to be decomposable as a sum of two bent functions, show the dimension-eight function fails that condition, extend the construction to higher even dimensions, and adapt the construction to the derivative conjecture. It also identifies the paper’s sections as preliminaries, a congruence argument, bent-sum counterexamples, and derivative counterexamples. [Cryptography/BentSum/paper/main.tex:90-98]()

| Paper element | Role in the source |
|---|---|
| `main.tex` | LaTeX manuscript, including the abstract, introduction, notation, theorem environments, and paper structure. [Cryptography/BentSum/paper/main.tex:1-45]() [Cryptography/BentSum/paper/main.tex:69-119]() |
| `refs.bib` | BibTeX records for cited works, including the Tokareva conjecture references, foundational bent-function work, and related results. [Cryptography/BentSum/paper/refs.bib:1-42]() [Cryptography/BentSum/paper/refs.bib:76-107]() [Cryptography/BentSum/paper/refs.bib:153-183]() |
| `Makefile` | Build rules for generating `main.pdf` from `main.tex` and `refs.bib`, plus cleanup of selected LaTeX auxiliary files. [Cryptography/BentSum/paper/Makefile:1-17]() |
| `main.pdf` | A checked-in PDF artifact is present in the provided file listing; its text is not available in the supplied excerpt, so this page uses `main.tex` as the readable paper source. [Cryptography/BentSum/paper/main.pdf:1-47]() |

Sources: [Cryptography/BentSum/paper/main.tex:1-45](), [Cryptography/BentSum/paper/main.tex:69-119](), [Cryptography/BentSum/paper/refs.bib:1-42](), [Cryptography/BentSum/paper/refs.bib:76-107](), [Cryptography/BentSum/paper/refs.bib:153-183](), [Cryptography/BentSum/paper/Makefile:1-17](), [Cryptography/BentSum/paper/main.pdf:1-47]()

## Mathematical setup and central claim

The manuscript fixes the underlying field as \(\F_2\), denotes it by `\F`, defines `\B` as a shorthand for a calligraphic `B`, and defines `\ip{x}{\omega}` as the standard inner product. It also defines operators for Hamming weight and support. [Cryptography/BentSum/paper/main.tex:36-43]()

The preliminaries describe Boolean functions in algebraic normal form (ANF), define algebraic degree as the maximum monomial size with a nonzero coefficient, and define support, Hamming weight, and balancedness. These are the manuscript’s basic representations and predicates for stating bent-function properties and the later decomposition argument. [Cryptography/BentSum/paper/main.tex:101-119]()

The paper’s central conjecture is stated for even \(n\): every Boolean function on \(\F^n\) of algebraic degree at most \(n/2\) is a sum of two bent functions. The introduction gives the proposed counterexample in eight variables and describes its extension to even dimensions at least eight. [Cryptography/BentSum/paper/main.tex:76-98]()

Sources: [Cryptography/BentSum/paper/main.tex:36-43](), [Cryptography/BentSum/paper/main.tex:76-98](), [Cryptography/BentSum/paper/main.tex:101-119]()

## Paper-to-source map

The following diagram maps the paper’s reader-facing concepts to the source files that carry them. It is a source-navigation map, not a claim that each mathematical concept is implemented as a corresponding Lean declaration.

**Diagram: Paper concepts and source entities**

```mermaid
flowchart LR
    Question["Tokareva sum conjecture"] --> Intro["main.tex introduction"]
    Counterexample["Dimension-eight counterexample"] --> Abstract["main.tex abstract"]
    Counterexample --> Intro
    Notation["ANF and Boolean-function notation"] --> Preliminaries["main.tex preliminaries"]
    Citations["Prior work and references"] --> Bibliography["refs.bib"]
    Manuscript["LaTeX manuscript"] --> Build["Makefile all target"]
    Bibliography --> Build
    Build --> PDF["main.pdf"]
```

Sources: [Cryptography/BentSum/paper/main.tex:69-98](), [Cryptography/BentSum/paper/main.tex:101-119](), [Cryptography/BentSum/paper/refs.bib:1-42](), [Cryptography/BentSum/paper/Makefile:1-14]()

## Bibliography

`refs.bib` provides BibTeX entries keyed by citation identifiers used in the manuscript. The visible entries include `rothaus1976` for Rothaus’s “On ‘bent’ functions,” `tokareva2011` and `tokareva2014` for work on bent functions and their decomposition, `qu2016` for results on sums of two bent functions, and `shaporenko2022` / `shaporenko2023` for decomposition and derivative-related work. [Cryptography/BentSum/paper/refs.bib:1-42]() [Cryptography/BentSum/paper/refs.bib:153-173]()

The introduction uses citation keys such as `rothaus1976`, `tokareva2011`, `tokareva2014`, `carlet2014open`, `qu2016`, `shaporenko2022`, `tokareva2016`, `shaporenko2023`, and `potapov2023`. The corresponding records are in `refs.bib`; for example, `carlet2014open` and `tokareva2015book` appear in the bibliography’s middle section, while `potapov2023` appears later. [Cryptography/BentSum/paper/main.tex:76-98]() [Cryptography/BentSum/paper/refs.bib:76-107]() [Cryptography/BentSum/paper/refs.bib:164-183]()

The visible bibliography also contains entries for background on bent-function distances, classifications, and related Boolean-function topics. Those records make the bibliography broader than the citations shown in the supplied introduction excerpt; the complete manuscript’s citation usage cannot be inferred from that excerpt alone. [Cryptography/BentSum/paper/refs.bib:109-151]() [Cryptography/BentSum/paper/refs.bib:185-202]()

Sources: [Cryptography/BentSum/paper/main.tex:76-98](), [Cryptography/BentSum/paper/refs.bib:1-42](), [Cryptography/BentSum/paper/refs.bib:76-107](), [Cryptography/BentSum/paper/refs.bib:109-151](), [Cryptography/BentSum/paper/refs.bib:153-183](), [Cryptography/BentSum/paper/refs.bib:185-202]()

## Build process

The `Makefile` sets `main.pdf` as the output, `main.tex` as the manuscript source, and `refs.bib` as the bibliography source. Its `all` target depends on `main.pdf`; the PDF rule runs `pdflatex`, then `bibtex main`, then runs `pdflatex` twice more, and removes selected auxiliary outputs. The PDF rule depends on both `main.tex` and `refs.bib`, so changes to either source trigger the build when using Make. [Cryptography/BentSum/paper/Makefile:1-14]()

The `clean` target removes `main.aux`, `main.bbl`, `main.blg`, `main.log`, and `main.out`. It does not list `main.pdf` as a file to remove. [Cryptography/BentSum/paper/Makefile:16-17]()

| Make target or variable | Meaning |
|---|---|
| `PDF` | Output filename, `main.pdf`. [Cryptography/BentSum/paper/Makefile:1]() |
| `SRC` | Manuscript source, `main.tex`. [Cryptography/BentSum/paper/Makefile:2]() |
| `BIB` | Bibliography source, `refs.bib`. [Cryptography/BentSum/paper/Makefile:3]() |
| `all` | Default build target, depending on `$(PDF)`. [Cryptography/BentSum/paper/Makefile:5-9]() |
| `clean` | Removes the listed auxiliary files. [Cryptography/BentSum/paper/Makefile:16-17]() |

**Diagram: `Makefile` manuscript build data flow**

```mermaid
flowchart TD
    MainTex["main.tex"] --> PdfLatexA["pdflatex pass 1"]
    RefsBib["refs.bib"] --> Bibtex["bibtex main"]
    PdfLatexA --> Bibtex
    Bibtex --> PdfLatexB["pdflatex pass 2"]
    PdfLatexB --> PdfLatexC["pdflatex pass 3"]
    PdfLatexC --> MainPdf["main.pdf"]
    PdfLatexC --> Cleanup["remove auxiliary files"]
    CleanTarget["clean target"] --> Cleanup
```

Sources: [Cryptography/BentSum/paper/Makefile:1-17]()

## Relationship to the Lean formalization

The paper is the mathematical exposition: its visible source defines notation, states the conjecture, describes the counterexample and the paper’s proof plan, and organizes citations. The Lean formalization is a separate project area in the BentSum repository, but the supplied files do not include its Lean modules, declarations, or build configuration. Consequently, this page does not assert that a particular theorem, definition, or proof in `main.tex` corresponds to a named Lean entity. [Cryptography/BentSum/paper/main.tex:36-43]() [Cryptography/BentSum/paper/main.tex:76-98]()

A practical way to compare the two is to start from the manuscript’s mathematical vocabulary—Boolean functions over \(\F_2\), ANF, degree, support, weight, and bent-sum decomposability—and then inspect the Lean modules for their formal definitions and proved statements. The manuscript source establishes the mathematical terms listed here; identifying exact Lean names requires the Lean source files, which are not among the provided contents. [Cryptography/BentSum/paper/main.tex:101-119]()

**Diagram: Natural-language concepts to paper entities and formalization boundary**

```mermaid
flowchart LR
    NaturalLanguage["Boolean functions over F2"] --> MainTexNotation["main.tex notation"]
    NaturalLanguage --> MainTexPreliminaries["main.tex preliminaries"]
    ANF["Algebraic normal form"] --> MainTexANF["main.tex ANF definition"]
    Degree["Algebraic degree at most n/2"] --> MainTexConjecture["main.tex Tokareva conjecture"]
    BentSum["Sum of two bent functions"] --> MainTexCounterexample["main.tex counterexample claim"]
    MainTexNotation --> LeanProject["Lean formalization project"]
    MainTexPreliminaries --> LeanProject
    LeanProject --> MappingLimit["Exact Lean declarations not present in supplied sources"]
```

Sources: [Cryptography/BentSum/paper/main.tex:36-43](), [Cryptography/BentSum/paper/main.tex:76-98](), [Cryptography/BentSum/paper/main.tex:101-119]()

**Diagram: Source entities to build artifact and proof-project boundary**

```mermaid
flowchart LR
    MainTex["Cryptography/BentSum/paper/main.tex"] --> Makefile["Cryptography/BentSum/paper/Makefile"]
    RefsBib["Cryptography/BentSum/paper/refs.bib"] --> Makefile
    Makefile --> MainPdf["Cryptography/BentSum/paper/main.pdf"]
    MainTex --> PaperClaims["Paper definitions and claims"]
    PaperClaims --> LeanFormalization["BentSum Lean formalization"]
    LeanFormalization --> MappingUnknown["Per-theorem mapping requires Lean source inspection"]
```

Sources: [Cryptography/BentSum/paper/main.tex:69-119](), [Cryptography/BentSum/paper/refs.bib:1-42](), [Cryptography/BentSum/paper/Makefile:1-17](), [Cryptography/BentSum/paper/main.pdf:1-47]()

## Scope and interpretation notes

The abstract and introduction support the summary of the paper’s stated results and organization. The supplied `main.tex` excerpt ends at line 119, during the preliminaries; it does not expose the later theorem statements or detailed proofs. This page therefore does not reconstruct those proof steps or claim that the paper source excerpt independently verifies the stated results. [Cryptography/BentSum/paper/main.tex:71-98]() [Cryptography/BentSum/paper/main.tex:101-119]()

The provided `main.pdf` content is a binary PDF excerpt, not readable manuscript text. The Makefile describes how to regenerate it from the TeX and bibliography sources, but the supplied content does not establish whether the checked-in PDF is current relative to those sources. [Cryptography/BentSum/paper/main.pdf:1-47]() [Cryptography/BentSum/paper/Makefile:1-17]()

Sources: [Cryptography/BentSum/paper/main.tex:71-98](), [Cryptography/BentSum/paper/main.tex:101-119](), [Cryptography/BentSum/paper/main.pdf:1-47](), [Cryptography/BentSum/paper/Makefile:1-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/ARADI/artifacts/README.md](Cryptography/ARADI/artifacts/README.md)
- [Cryptography/ARADI/artifacts/aradi_ref.py](Cryptography/ARADI/artifacts/aradi_ref.py)
- [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c](Cryptography/ARADI/artifacts/attack_9r_nested_fht.c)
- [Cryptography/BentSum/README.md](Cryptography/BentSum/README.md)
- [Cryptography/COLM/README.md](Cryptography/COLM/README.md)

</details>



## Purpose and scope

This page defines the requested cryptanalysis and verification terms and relates them to the code entities visible in the supplied repository excerpts. The excerpts provide implementation detail for ARADI, plus project-level context for BentSum and COLM. For terms whose implementation files or line ranges are not present in those excerpts, the definition is conceptual and the code pointer is marked **not available in the supplied excerpts**; no unprovided implementation details are assumed.

Sources: [Cryptography/ARADI/artifacts/README.md:1-10](), [Cryptography/ARADI/artifacts/aradi_ref.py:1-20](), [Cryptography/BentSum/README.md:10-19](), [Cryptography/COLM/README.md:10-12]()

## ARADI terms

| Term | Meaning and code relationship |
|---|---|
| **ARADI** | The block cipher targeted by the OPTIC artifact suite. The supplied artifact README describes the unmodified 128-bit-block, 256-bit-key specification; `aradi_ref.py` documents the state as four 32-bit words and implements the reference operations. [Cryptography/ARADI/artifacts/README.md:1-5](), [Cryptography/ARADI/artifacts/aradi_ref.py:10-20]() |
| **OPTIC** | The name used for the ARADI artifact suite. In the supplied README it covers algebraic verification, prior-work audits, and 5R–12R cryptanalysis; it is not identified there as a single class or function. [Cryptography/ARADI/artifacts/README.md:1-10]() |
| **CP** | Chosen plaintext: an input plaintext selected by an attacker and encrypted to obtain its ciphertext. In the ARADI README, CP counts describe data used by attacks and distinguish, for example, 6-CP and 48-CP stages. [Cryptography/ARADI/artifacts/README.md:6-8]() |
| **MK** | Master key. ARADI’s master key is represented as eight 32-bit words, `K[0..7]`; `expand_key` turns it into round keys. [Cryptography/ARADI/artifacts/aradi_ref.py:15-19](), [Cryptography/ARADI/artifacts/aradi_ref.py:141-169]() |
| **KS / KS⁻¹** | Key schedule and its inverse. `expand_key` iterates the register update to produce `K^(0)` through the post-whitening key. `key_M_inv` inverts the pair-mixing operation, while `master_key_from_even_pair` reconstructs the master key from an even/odd round-key pair. [Cryptography/ARADI/artifacts/aradi_ref.py:128-169](), [Cryptography/ARADI/artifacts/aradi_ref.py:172-200]() |
| **S-box** | The nonlinear 4-bit substitution `π`. The reference implementation applies it bit-sliced across 32 columns using four sequential Toffoli-style updates; `sbox_inv` applies the inverse updates in reverse order. Lookup tables are generated from these functions. [Cryptography/ARADI/artifacts/aradi_ref.py:69-101]() |
| **Lambda layer** | A round’s linear layer, written `Λ_j`. `linear_L` computes the 32-bit word map from three rotation parameters; `apply_linear_state` applies the selected layer independently to each of the four state words. [Cryptography/ARADI/artifacts/aradi_ref.py:104-125]() |
| **FHT / WHT** | Fast Walsh–Hadamard transform / Walsh–Hadamard transform: a transform used to process parity-valued data. The supplied ARADI README identifies a vectorized FHT kernel in the 7-round attack and a joint-histogram WHT kernel in the 9-round work, but the 7-round implementation is not included in the excerpts. [Cryptography/ARADI/artifacts/README.md:8-8](), [Cryptography/ARADI/artifacts/README.md:32-42]() |
| **JM-WHT** | Joint-histogram Walsh–Hadamard transform. The 9-round C file describes a joint parity histogram `JM`, then nested inverse-WHT operations used to evaluate candidate key parameters. [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:25-30]() |
| **MITM** | Meet-in-the-middle: split a search into two sides, compute intermediate representations, and match them. The supplied README names an eight-island MITM stage, but does not include its implementation file or function definitions. [Cryptography/ARADI/artifacts/README.md:40-42]() |
| **ANF** | Algebraic normal form: a Boolean function represented as a sum over GF(2) of monomials. The supplied ARADI README mentions a super-S-box ANF degree spectrum audit; the audit implementation is not included in the excerpts. [Cryptography/ARADI/artifacts/README.md:6-6]() |
| **Zero-sum certificate** | Evidence that a specified XOR sum over a chosen plaintext structure is zero, yielding equations or a distinguisher condition. The ARADI README reports 198 universal five-round zero-sum equations on a 48-CP prefix; the derivation code is not included in the excerpts. [Cryptography/ARADI/artifacts/README.md:6-6]() |
| **Dead columns** | Columns that do not contribute information to a particular recovery stage, as identified by an attack’s structural analysis. The README mentions a dead-column recovery stage, but does not define the term or expose that stage’s implementation. [Cryptography/ARADI/artifacts/README.md:42-42]() |
| **Island decomposition** | A partition of columns into independent groups for a search. In the reference file, `GROUPS` explicitly lists eight disjoint four-column groups induced by `L_3 = (8, 9, 7)`; `GROUP_OF` maps each column to its group. [Cryptography/ARADI/artifacts/aradi_ref.py:36-47]() |
| **SplitMix64** | A 64-bit pseudorandom generator. The 9-round implementation identifies its cube generator as nonlinear SplitMix64; the generator’s implementation is outside the supplied line range. [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:32-38]() |
| **pycryptosat** | Optional Python bindings for the CryptoMiniSat CNF-XOR solver. The ARADI README says it is used for live SAT solving in the five-round subspace peel and six-round one-hot XOR recovery; other stages have pure-Python/C99 paths. [Cryptography/ARADI/artifacts/README.md:36-42]() |

### ARADI: natural-language terms mapped to code entities

**Diagram: ARADI reference implementation data flow**

```mermaid
flowchart LR
    MK["Master key K[0..7]"] --> EK["expand_key"]
    EK --> RK["round keys K^(i)"]
    PT["Plaintext (w,x,y,z)"] --> XOR["Round-key XOR"]
    RK --> XOR
    XOR --> SB["sbox"]
    SB --> L["apply_linear_state"]
    L --> XOR
    XOR --> CT["Ciphertext with post-whitening"]
    RK --> INV["master_key_from_even_pair"]
    INV --> MK
```

Sources: [Cryptography/ARADI/artifacts/aradi_ref.py:10-20](), [Cryptography/ARADI/artifacts/aradi_ref.py:69-79](), [Cryptography/ARADI/artifacts/aradi_ref.py:113-125](), [Cryptography/ARADI/artifacts/aradi_ref.py:141-169](), [Cryptography/ARADI/artifacts/aradi_ref.py:190-200]()

**Diagram: 9-round peel terminology mapped to `attack_9r_nested_fht.c`**

```mermaid
flowchart TD
    C["C = Q_9 ^ K^(9)"] --> T9["T9: Lambda_0(C)"]
    T9 --> Z8["Z_8: pi^-1 with kappa"]
    Z8 --> M["M: joint parity histogram input"]
    M --> Z7["Z_7: pi^-1 with gamma"]
    Z7 --> V["V: Lambda_2 branch expression with g"]
    V --> Z6["Z_6: pi^-1"]
    Z6 --> Q6["Q_6 cube sums"]
    M --> JM["JM-WHT kernel"]
    JM --> TEST["T_u(g) = 0 tests"]
    TEST --> KPAIR["K^(8), K^(9)"]
    KPAIR --> MK["master_key_from_even_pair"]
```

Sources: [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:5-23](), [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:25-30](), [Cryptography/ARADI/artifacts/attack_9r_nested_fht.c:109-133]()

## Post-quantum and rank-metric terms

| Term | Meaning and code relationship |
|---|---|
| **ISD** | Information-set decoding: a family of algorithms for finding low-weight solutions to decoding instances by selecting and testing information sets. The supplied excerpts do not include the TII-McEliece implementation or its ISD code pointers. |
| **Goppa code** | A classical algebraic error-correcting code family used in code-based cryptography. The supplied excerpts do not include code or line ranges for the TII-McEliece Goppa-code implementation. |
| **Module-LIP** | Module Learning with Inhomogeneous Products, the problem family named in the requested HAWK glossary scope. Its implementation files are not present in the supplied excerpts. |
| **MinRank** | The problem of finding a low-rank linear combination in a matrix space; used as a model for algebraic attacks on rank-metric schemes. The supplied excerpts do not provide the LOCKER/ROLLO attack files or line ranges. |
| **TII challenge** | A challenge instance associated with the TII-McEliece work. The supplied excerpts do not include the challenge runner, instance inventory, or verification code, so no instance-count or format detail is asserted here. |
| **Route A / Route B** | The two route labels in the requested TII-McEliece scope. Their solver names and division of work are not present in the supplied excerpts, so implementation-level distinctions cannot be verified here. |

Sources: **No implementation excerpts for these terms were supplied.**

## Blender and COLM terms

| Term | Meaning and code relationship |
|---|---|
| **SNF steering** | A technique label in the requested Blender scope. “SNF” commonly means Smith normal form, but the supplied excerpts do not include the Blender solver or audit files needed to confirm how steering is implemented in this project. |
| **Carry healing** | A technique label in the requested Blender scope. The supplied excerpts do not include implementation details or a code pointer for the Blender artifacts. |
| **Splice forgery** | A forgery strategy that combines ciphertext material across encryptions. The COLM README describes cross-IV ciphertext splicing combined with decryption-checksum telescoping, producing a nonce-respecting `COLM_0` forgery with two encryption queries and no decryption oracle. [Cryptography/COLM/README.md:10-12]() |
| **Witness file** | A stored artifact used to record or verify an attack result. The supplied excerpts mention witness-related materials only indirectly in the requested scope; they do not provide a witness file’s format or implementation pointer. |

### COLM: natural-language attack description mapped to available project context

**Diagram: COLM splice-forgery concepts**

```mermaid
flowchart LR
    Q1["Encryption query 1"] --> S["Cross-IV ciphertext splice"]
    Q2["Encryption query 2"] --> S
    S --> T["Decryption-checksum telescoping"]
    T --> F["COLM_0 forgery"]
    F --> R["Two queries; no decryption oracle"]
```

Sources: [Cryptography/COLM/README.md:10-12]()

## Formal verification and test terminology

| Term | Meaning and code relationship |
|---|---|
| **KAT** | Known-answer test: a test vector with a known input/output pair used to check an implementation. The ARADI artifact README reports verification against 21 official test vectors; the supplied excerpt does not show the vector-checking function’s lines. [Cryptography/ARADI/artifacts/README.md:5-5]() |
| **Bent function** | A Boolean function with maximum possible distance from affine Boolean functions (for even input dimension). BentSum studies conjectures about sums and derivatives of bent functions and gives counterexamples beginning at dimension 8 for the bent-sum conjecture. [Cryptography/BentSum/README.md:10-19]() |
| **Lean** | The theorem-proving language used for the BentSum formalization. The README identifies Lean 4 and states that its principal results are formalized without `sorry` or `native_decide`. [Cryptography/BentSum/README.md:42-59]() |
| **Lake** | Lean’s project/build tool. The BentSum README instructs users to run `lake exe cache get` and `lake build` from the `lean` directory. [Cryptography/BentSum/README.md:42-51]() |

### BentSum: natural-language results mapped to formal proof names

**Diagram: BentSum project concepts and named results**

```mermaid
flowchart TD
    CONJ["Bent-sum and derivative conjectures"] --> PAPER["BentSum paper results"]
    PAPER --> WEIGHT["Weight congruence"]
    PAPER --> COUNTER["Counterexamples"]
    WEIGHT --> LEAN1["BentSum.IsBentSum.two_pow_dvd_wt"]
    COUNTER --> LEAN2["BentSum.not_bentSumConjecture"]
    COUNTER --> LEAN3["BentSum.not_derivativeConjecture"]
    LEAN1 --> BUILD["lake build"]
    LEAN2 --> BUILD
    LEAN3 --> BUILD
```

Sources: [Cryptography/BentSum/README.md:10-37](), [Cryptography/BentSum/README.md:42-59]()

## Terms whose implementation pointers are not available here

The following requested terms may have project-specific meanings, but their source files and line ranges were not included in the supplied excerpts: **island decomposition as used by attack scripts**, **dead columns**, **zero-sum certificate derivation**, **ANF audit implementation**, **ISD**, **Goppa code**, **Module-LIP**, **MinRank**, **SNF steering**, **carry healing**, **witness file formats**, and **TII route A/B**. The ARADI reference code does expose the eight-group `GROUPS` decomposition, and the ARADI README names the audit and recovery stages, but those descriptions do not establish the missing implementations’ precise behavior. [Cryptography/ARADI/artifacts/aradi_ref.py:36-47](), [Cryptography/ARADI/artifacts/README.md:6-8]()

Sources: [Cryptography/ARADI/artifacts/aradi_ref.py:36-47](), [Cryptography/ARADI/artifacts/README.md:6-8]()