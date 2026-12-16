<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Cryptography Detection Task · fetched 2026-11-16 -->

# Cryptography Detection Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/crypto_detection/samples/aes_detect](tasks/crypto_detection/samples/aes_detect)
- [tasks/crypto_detection/samples/aes_detect.armv7](tasks/crypto_detection/samples/aes_detect.armv7)
- [tasks/crypto_detection/samples/aes_detect.c](tasks/crypto_detection/samples/aes_detect.c)
- [tasks/crypto_detection/samples/secret.bin](tasks/crypto_detection/samples/secret.bin)
- [tasks/crypto_detection/task.md](tasks/crypto_detection/task.md)
- [tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7](tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7)

</details>



## Purpose and Scope

This page documents the **Cryptography Detection Task** (`tasks/crypto_detection/`), an advanced reverse engineering exercise focused on identifying and extracting hardcoded cryptographic keys from compiled binaries. Students learn to locate OpenSSL EVP API calls, backtrack function parameters to their origins in `.rodata`, and reconstruct obfuscated key material.

For other advanced reverse engineering topics, see [Anti-Patching Techniques Task](#4.4.2) and [Obfuscation Analysis Task](#4.4.3). For introductory reverse engineering concepts, see [ELF Basics](#4.1).

**Sources:** [tasks/crypto_detection/task.md:1-14]()

---

## Task Overview

The task provides a dynamically-linked Linux binary that performs AES-128-CBC decryption on an input file using hardcoded cryptographic parameters. Students must reverse engineer the binary to extract the 16-byte encryption key and 16-byte initialization vector (IV), then verify their findings using OpenSSL command-line tools.

### Available Binaries

| Binary Variant | Architecture | Purpose |
|---|---|---|
| `aes_detect` | AArch64 | Default target for Ghidra and Binary Ninja Licensed |
| `aes_detect.armv7` | ARMv7 (32-bit) | Compatible with Binary Ninja Free |
| `secret.bin` | N/A (data) | Encrypted test input |

**Sources:** [tasks/crypto_detection/task.md:1-14](), [tasks/crypto_detection/samples/]()

---

## Program Architecture

### High-Level Component Flow

```mermaid
graph TD
    Main["main()<br/>(CLI argument parsing)"]
    OpenFiles["File I/O<br/>fopen() calls"]
    DoDecrypt["do_decrypt()<br/>(AES orchestration)"]
    EVPInit["EVP_DecryptInit_ex()<br/>(Setup cipher context)"]
    EVPUpdate["EVP_DecryptUpdate()<br/>(Process ciphertext)"]
    EVPFinal["EVP_DecryptFinal_ex()<br/>(Finalize & padding)"]
    KeyIV["Key/IV Data<br/>(.rodata section)"]
    
    Main --> OpenFiles
    Main --> DoDecrypt
    DoDecrypt --> EVPInit
    DoDecrypt --> EVPUpdate
    DoDecrypt --> EVPFinal
    EVPInit --> KeyIV
    
    KeyIV -.->|"XOR obfuscated"| EVPInit
```

**Diagram: Program execution flow from command-line parsing through EVP API decryption**

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:83-167]()

### Command-Line Interface

The binary expects two mandatory arguments:

```
./aes_detect --in <ciphertext_file> --out <plaintext_file>
```

Argument parsing occurs in `main()` via `strcmp()` calls on `argv[]` elements. Missing or incorrect arguments trigger a usage message and call to `abort()`.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:140-167]()

---

## Cryptographic Implementation Details

### OpenSSL EVP API Call Chain

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant DD as "do_decrypt()"
    participant CTX as "EVP_CIPHER_CTX"
    participant EVP as "OpenSSL EVP API"
    participant RO as ".rodata<br/>(key_xor[], iv_xor[])"
    
    Main->>DD: Call do_decrypt(in_fp, out_fp)
    DD->>EVP: EVP_CIPHER_CTX_new()
    EVP-->>DD: Return ctx pointer
    DD->>RO: Load key_xor[16]
    DD->>RO: Load iv_xor[16]
    DD->>DD: XOR deobfuscation loop
    DD->>EVP: EVP_DecryptInit_ex(ctx, EVP_aes_128_cbc(), NULL, key, iv)
    DD->>EVP: EVP_DecryptUpdate(ctx, out_buf, &out_len, in_buf, in_len)
    DD->>EVP: EVP_DecryptFinal_ex(ctx, out_buf+out_len, &final_len)
    EVP-->>DD: Return decryption status
    DD->>EVP: EVP_CIPHER_CTX_free(ctx)
```

**Diagram: Cryptographic API interaction sequence showing key/IV flow from .rodata**

The critical reverse engineering target is `EVP_DecryptInit_ex()`, which receives pointers to the deobfuscated key and IV buffers as its 4th and 5th arguments.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:83-138]()

### Key and IV Obfuscation Scheme

The actual cryptographic parameters stored in `.rodata` are XOR-obfuscated with a single-byte mask (`MASK = 0x56`):

| Parameter | Cleartext (hex) | Obfuscated Storage (hex) |
|---|---|---|
| **AES-128 Key** | `2b7e151628aed2a6abf7158809cf4f3c` | Each byte XOR 0x56 |
| **IV** | `000102030405060708090a0b0c0d0e0f` | Each byte XOR 0x56 |

```mermaid
graph LR
    RO[".rodata Arrays<br/>key_xor[16]<br/>iv_xor[16]"]
    Loop["Deobfuscation Loop<br/>for(i=0; i<16; i++)<br/>key[i] = key_xor[i] ^ 0x56"]
    Stack["Stack Buffers<br/>unsigned char key[16]<br/>unsigned char iv[16]"]
    EVP["EVP_DecryptInit_ex()<br/>Parameter 4: key*<br/>Parameter 5: iv*"]
    
    RO --> Loop
    Loop --> Stack
    Stack --> EVP
```

**Diagram: Key material transformation from .rodata through XOR deobfuscation to EVP API**

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:37-45](), [tasks/crypto_detection/samples/aes_detect.c:96-106]()

---

## Analysis Workflow

### Step 1: Binary Execution and Behavior Observation

```bash
# Inside Docker container
cd /work/tasks/crypto_detection/samples
./aes_detect --in secret.bin --out plain.txt
cat plain.txt
```

Expected output: `ok: wrote plain.txt` followed by readable plaintext content.

**Sources:** [tasks/crypto_detection/task.md:5-6]()

### Step 2: Disassembly and Function Identification

Open `aes_detect` (or `aes_detect.armv7` for Binary Ninja Free) in your reverse engineering tool:

**Key functions to locate:**
- `main` - Entry point, argument parsing
- `do_decrypt` - Contains EVP API calls
- Imported functions: `EVP_aes_128_cbc`, `EVP_DecryptInit_ex`, `EVP_DecryptUpdate`, `EVP_DecryptFinal_ex`

```mermaid
graph TD
    Import["Imports Section<br/>(PLT/GOT references)"]
    EVP_aes["EVP_aes_128_cbc@plt"]
    EVP_Init["EVP_DecryptInit_ex@plt"]
    EVP_Update["EVP_DecryptUpdate@plt"]
    EVP_Final["EVP_DecryptFinal_ex@plt"]
    
    DoDecrypt["do_decrypt() function<br/>(xrefs to EVP functions)"]
    
    Import --> EVP_aes
    Import --> EVP_Init
    Import --> EVP_Update
    Import --> EVP_Final
    
    DoDecrypt --> EVP_aes
    DoDecrypt --> EVP_Init
    DoDecrypt --> EVP_Update
    DoDecrypt --> EVP_Final
```

**Diagram: Symbol resolution strategy - locate EVP imports, find cross-references**

**Sources:** [tasks/crypto_detection/task.md:7-9]()

### Step 3: Parameter Backtracking

At the `EVP_DecryptInit_ex()` call site, identify the registers/stack locations holding the key and IV pointers (typically 4th and 5th parameters in the calling convention). Trace these pointers backward to:

1. **Stack buffer allocations** (local variables in `do_decrypt`)
2. **Loop operations** performing XOR with constant `0x56`
3. **Memory loads** from `.rodata` section (obfuscated key/IV arrays)

**Sources:** [tasks/crypto_detection/task.md:9-10](), [tasks/crypto_detection/samples/aes_detect.c:96-106]()

### Step 4: Data Extraction from .rodata

Navigate to the `.rodata` section addresses referenced by the XOR deobfuscation loop. Extract 16 bytes for the key and 16 bytes for the IV. Apply XOR with `0x56` to each byte:

```
deobfuscated_byte = obfuscated_byte XOR 0x56
```

**Expected results:**
- **Key**: `2b 7e 15 16 28 ae d2 a6 ab f7 15 88 09 cf 4f 3c`
- **IV**: `00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f`

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:37-45]()

---

## Verification with OpenSSL

### Command-Line Decryption

Use the extracted key and IV to decrypt `secret.bin` manually:

```bash
openssl enc -aes-128-cbc -d \
  -K 2b7e151628aed2a6abf7158809cf4f3c \
  -iv 000102030405060708090a0b0c0d0e0f \
  -in secret.bin \
  -out plain_decrypted.txt
```

Compare `plain_decrypted.txt` with the output from running `./aes_detect`. They should be identical.

**Sources:** [tasks/crypto_detection/task.md:11-14](), [tasks/crypto_detection/samples/aes_detect.c:14-24]()

### Verification Test Vector

The source code documents the test vector for reference:

```c
// Plaintext (16 bytes): "The quick brown "
// AES-128-CBC key:      2b7e151628aed2a6abf7158809cf4f3c
// IV:                   000102030405060708090a0b0c0d0e0f
```

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:14-24]()

---

## Technical Implementation Notes

### Static vs Dynamic Linking

The build instructions in the source file show both static and dynamic linking options:

**Static build** (all dependencies embedded):
```bash
gcc -O2 -static aes_detect.c -o aes_detect \
  -Wl,--start-group -lcrypto -lzstd -lz -ldl -lpthread -Wl,--end-group
```

**Dynamic build** (links against system OpenSSL):
```bash
gcc -O2 aes_detect.c -o aes_detect $(pkg-config --cflags --libs openssl)
```

The provided binaries use dynamic linking, visible via imported symbols in the PLT/GOT.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:6-12]()

### XOR Obfuscation Pattern

The deobfuscation code in `do_decrypt()` follows a simple pattern easily recognizable in disassembly:

```c
unsigned char key[16], iv[16];
for (int i = 0; i < 16; i++) {
    key[i] = key_xor[i] ^ MASK;  // MASK = 0x56
    iv[i]  = iv_xor[i]  ^ MASK;
}
```

In ARM64 disassembly, look for:
- Loop counter from 0 to 15
- Load byte from `.rodata` + offset
- XOR with immediate value `0x56`
- Store byte to stack buffer

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:96-106]()

---

## Learning Objectives

Upon completing this task, students should be able to:

1. **Identify cryptographic library usage** by recognizing EVP API function calls in import tables
2. **Trace function parameters** through ARM calling conventions (registers X0-X7 for AArch64, R0-R3 for ARMv7)
3. **Locate hardcoded secrets** in read-only data sections
4. **Reverse simple obfuscation schemes** such as XOR masking
5. **Validate findings** using external tools (OpenSSL CLI)
6. **Understand the security implications** of hardcoded cryptographic keys in binaries

**Sources:** [tasks/crypto_detection/task.md:1-14]()

---

## Related Source Files

| File Path | Description |
|---|---|
| `tasks/crypto_detection/task.md` | Student-facing task instructions |
| `tasks/crypto_detection/samples/aes_detect` | AArch64 binary (default) |
| `tasks/crypto_detection/samples/aes_detect.armv7` | ARMv7 binary (Binary Ninja Free compatible) |
| `tasks/crypto_detection/samples/aes_detect.c` | Full source code implementation |
| `tasks/crypto_detection/samples/secret.bin` | Encrypted test data (16 bytes) |

**Sources:** [tasks/crypto_detection/]()

---

