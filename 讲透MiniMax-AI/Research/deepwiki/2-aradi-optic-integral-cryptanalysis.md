<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 2 ARADI / OPTIC Integral Cryptanalysis · fetched 2026-12-14 -->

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

