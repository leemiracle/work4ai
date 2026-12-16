<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page 9-Round Nested Joint-WHT Solver · fetched 2026-12-14 -->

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

