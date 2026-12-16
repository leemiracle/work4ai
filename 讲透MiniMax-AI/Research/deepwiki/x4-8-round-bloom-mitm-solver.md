<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page 8-Round Bloom-MITM Solver · fetched 2026-12-14 -->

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

