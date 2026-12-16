<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page 5-Round Low-Data Attack · fetched 2026-12-14 -->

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

