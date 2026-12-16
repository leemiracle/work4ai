<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page 6-Round 48-CP Attack · fetched 2026-12-14 -->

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

