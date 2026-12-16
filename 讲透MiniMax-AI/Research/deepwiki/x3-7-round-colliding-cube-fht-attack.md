<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · extra page 7-Round Colliding-Cube FHT Attack · fetched 2026-12-14 -->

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

