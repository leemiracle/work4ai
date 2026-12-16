<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 5 Cryptographic Implementations · fetched 2026-11-16 -->

# Cryptographic Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/targets.rst](docs/source/api_reference/targets.rst)
- [scared/aes/base.py](scared/aes/base.py)
- [scared/des/base.py](scared/des/base.py)
- [scared/preprocesses/high_order/_base.py](scared/preprocesses/high_order/_base.py)

</details>



This page provides detailed information about the cryptographic cipher implementations available in the `scared` framework. The focus is on the structure, functionality, and integration of these implementations with the side-channel analysis capabilities of the framework.

## Purpose and Scope

The cryptographic implementations in `scared` serve two main purposes:

1. Providing complete, reference implementations of common cryptographic algorithms
2. Enabling access to intermediate computation states for side-channel analysis

These implementations are specifically designed to facilitate side-channel analysis by exposing internal operations that would typically be hidden in production cryptographic libraries. For information about how these implementations integrate with the analysis framework, see [Analysis Framework](#4.5).

## Supported Algorithms

The framework currently implements:

- **Advanced Encryption Standard (AES)** - Supporting key sizes of 128, 192, and 256 bits
- **Data Encryption Standard (DES)** - Including Triple DES (TDES) with 2-key and 3-key variants

Sources: [scared/aes/base.py:1-4](), [scared/des/base.py:1-4]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Cryptographic Implementations"
        AES["AES Module"]
        DES["DES Module"]
        
        subgraph "AES Components"
            AES_Enc["encrypt()"]
            AES_Dec["decrypt()"]
            AES_Keys["key_schedule()"]
            AES_Round["Round Operations"]
        end
        
        subgraph "DES Components"
            DES_Enc["encrypt()"]
            DES_Dec["decrypt()"]
            DES_Keys["key_schedule()"]
            DES_Round["Round Operations"]
        end
        
        AES --> AES_Enc
        AES --> AES_Dec
        AES --> AES_Keys
        AES --> AES_Round
        
        DES --> DES_Enc
        DES --> DES_Dec
        DES --> DES_Keys
        DES --> DES_Round
    end
    
    subgraph "Selection Functions"
        SF_AES["AES Selection Functions"]
        SF_DES["DES Selection Functions"]
    end
    
    subgraph "Analysis Framework"
        Attack["Attack Classes"]
    end
    
    AES --> SF_AES
    DES --> SF_DES
    SF_AES --> Attack
    SF_DES --> Attack
```

Sources: [scared/aes/base.py](), [scared/des/base.py]()

## Common Design Principles

Both implementations share these key characteristics:

1. **Parametric Execution** - All operations support parameterized execution allowing:
   - Multiple inputs with one key
   - One input with multiple keys
   - Multiple inputs with multiple keys
   - Batch processing for efficiency

2. **Interruptible Operations** - Encryption/decryption can be stopped at:
   - Any specific round
   - Any operation within a round
   - Any internal step (for TDES)

3. **Numpy Implementation** - Optimized for vectorized operations using NumPy arrays

4. **Clear API Structure** - Consistent function naming and parameter conventions

Sources: [scared/aes/base.py:520-535](), [scared/des/base.py:696-713]()

## AES Implementation

The AES module implements all variants of the Advanced Encryption Standard algorithm (AES-128, AES-192, and AES-256).

### AES Structure and Operations

```mermaid
graph TD
    Input["Plaintext/Ciphertext"] --> |"encrypt()/decrypt()"| FirstRound
    
    subgraph "Round Operations"
        FirstRound["First Round"] --> MainRounds["Main Rounds"]
        MainRounds --> FinalRound["Final Round"]
    end
    
    subgraph "Individual Operations"
        SB["sub_bytes()"]
        SR["shift_rows()"]
        MC["mix_columns()"]
        ARK["add_round_key()"]
    end
    
    Key["Key Input"] --> KS["key_schedule()"]
    KS --> RoundKeys["Round Keys"]
    RoundKeys --> ARK
    
    FirstRound --> SB
    FirstRound --> SR
    FirstRound --> MC
    FirstRound --> ARK
    
    FinalRound --> Output["Ciphertext/Plaintext"]
```

Sources: [scared/aes/base.py:195-210](), [scared/aes/base.py:511-517]()

### Key Operations

The AES implementation provides these key functions:

| Function | Description | File Reference |
|----------|-------------|----------------|
| `key_schedule()` | Computes all round keys for AES-128/192/256 | [scared/aes/base.py:219-242]() |
| `key_expansion()` | Forward or backward key expansion | [scared/aes/base.py:251-281]() |
| `sub_bytes()` | S-box substitution | [scared/aes/base.py:331-342]() |
| `shift_rows()` | Byte shifting for diffusion | [scared/aes/base.py:359-371]() |
| `mix_columns()` | Column mixing for diffusion | [scared/aes/base.py:416-431]() |
| `add_round_key()` | XOR with round key | [scared/aes/base.py:479-501]() |
| `encrypt()` | Full encryption with parameterization | [scared/aes/base.py:520-556]() |
| `decrypt()` | Full decryption with parameterization | [scared/aes/base.py:559-595]() |

### Round Steps

AES operations are organized into steps that can be individually accessed:

```python
class Steps(enum.IntEnum):
    """Enumeration for the four AES round steps."""
    SUB_BYTES = 0
    SHIFT_ROWS = 1
    MIX_COLUMNS = 2
    ADD_ROUND_KEY = 3
```

This allows interrupting encryption/decryption at specific operations for analysis.

Sources: [scared/aes/base.py:194-201]()

## DES Implementation

The DES module implements the Data Encryption Standard and Triple DES (TDES) variants.

### DES Structure and Operations

```mermaid
graph TD
    Input["Plaintext/Ciphertext"] --> |"encrypt()/decrypt()"| IP["initial_permutation()"]
    
    subgraph "Round Operations"
        IP --> Rounds["16 Rounds"]
        Rounds --> FP["final_permutation()"]
    end
    
    subgraph "Round Structure"
        EP["expansive_permutation()"]
        ARK["add_round_key()"]
        SB["sboxes()"]
        PP["permutation_p()"]
        XOR["XOR with Left Half"]
    end
    
    Key["Key Input"] --> KS["key_schedule()"]
    KS --> RoundKeys["Round Keys"]
    RoundKeys --> ARK
    
    EP --> ARK --> SB --> PP --> XOR
    
    FP --> Output["Ciphertext/Plaintext"]
```

Sources: [scared/des/base.py:782-836](), [scared/des/base.py:275-288]()

### Key Operations

The DES implementation provides these key functions:

| Function | Description | File Reference |
|----------|-------------|----------------|
| `key_schedule()` | Generates round keys from master key | [scared/des/base.py:297-354]() |
| `get_master_key()` | Retrieves master key from round key | [scared/des/base.py:357-388]() |
| `initial_permutation()` | Initial bit permutation | [scared/des/base.py:442-475]() |
| `expansive_permutation()` | Expands right half | [scared/des/base.py:478-498]() |
| `add_round_key()` | XOR with round key | [scared/des/base.py:501-523]() |
| `sboxes()` | S-box substitution | [scared/des/base.py:526-543]() |
| `permutation_p()` | Post-S-box permutation | [scared/des/base.py:546-598]() |
| `final_permutation()` | Final bit permutation | [scared/des/base.py:659-693]() |
| `encrypt()` | Full encryption with parameterization | [scared/des/base.py:696-736]() |
| `decrypt()` | Full decryption with parameterization | [scared/des/base.py:739-779]() |

### Round Steps

DES operations are organized into steps that can be individually accessed:

```python
class Steps(enum.IntEnum):
    """Enumeration for the DES round steps."""
    INITIAL_PERMUTATION = 0
    EXPANSIVE_PERMUTATION = 1
    ADD_ROUND_KEY = 2
    SBOXES = 3
    PERMUTATION_P = 4
    XOR_WITH_SAVED_LEFT_RIGHT = 5
    PERMUTE_RIGHT_LEFT = 6
    INV_PERMUTATION_P_RIGHT = 7
    INV_PERMUTATION_P_DELTA_RIGHT = 8
    FINAL_PERMUTATION = 9
```

This allows precise control over the execution for side-channel analysis.

Sources: [scared/des/base.py:275-288]()

## Integration with Side-Channel Analysis

The cryptographic implementations are designed to work seamlessly with the side-channel analysis framework through selection functions.

```mermaid
graph LR
    subgraph "Crypto Implementations"
        Impl["AES/DES Implementations"]
        Ops["Intermediate Operations"]
    end
    
    subgraph "Side-Channel Analysis"
        SF["Selection Functions"]
        Attack["Attack Classes"]
        Distinguisher["Distinguishers<br>(CPA, DPA, etc.)"]
    end
    
    Impl --> Ops
    Ops --> SF
    SF --> Attack
    Attack --> Distinguisher
    
    subgraph "Data Processing"
        Preprocess["Preprocesses"]
        HO["High-Order Combinations"]
    end
    
    Preprocess --> Attack
    HO --> Attack
```

### Parameterized Execution for Analysis

Both cipher implementations provide features specifically designed for side-channel analysis:

1. **Intermediate Value Access** - Each internal operation can be accessed separately
2. **Batch Processing** - Multiple inputs/keys can be processed efficiently
3. **Interruptible Execution** - Operations can be stopped at any stage
4. **Vectorized Operations** - Optimized for large datasets using NumPy

Sources: [scared/aes/base.py:598-655](), [scared/des/base.py:782-897]()

### Selection Functions Integration

The selection functions (documented in [Selection Functions](#4.3)) use these cryptographic implementations to extract specific intermediate values for analysis. The APIs are designed to easily allow:

1. Targeting specific round operations
2. Computing values for different key hypotheses 
3. Accessing intermediate states that leak information

Sources: [docs/source/api_reference/targets.rst:15-52]()

## High-Order Analysis Support

The framework also supports high-order side-channel analysis through the combination of intermediate values. This is implemented in the high-order preprocesses module:

```python
def _combination(operation, frame_1, frame_2=None, mode='full', distance=None, precision='float32'):
    # Creates different types of combinations between frames
```

These combinations allow analyzing higher-order leakages that may appear when multiple operations are considered together.

Sources: [scared/preprocesses/high_order/_base.py:100-115]()

## Summary

The cryptographic implementations in the `scared` framework provide:

1. Complete implementations of AES and DES algorithms
2. Granular access to intermediate operations
3. Parameterized execution for flexible analysis
4. Efficient batch processing for large datasets
5. Seamless integration with the side-channel analysis framework

These features make them specifically suited for side-channel analysis research and security evaluation of cryptographic implementations.

---

