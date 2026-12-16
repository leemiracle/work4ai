<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 6 Glossary · fetched 2026-12-14 -->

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