<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Keygenning 2 Task · fetched 2026-11-16 -->

# Keygenning 2 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/keygenning_2/samples/keygenning.armv7](tasks/keygenning_2/samples/keygenning.armv7)
- [tasks/keygenning_2/task.md](tasks/keygenning_2/task.md)

</details>



## Purpose and Scope

This document describes the **Keygenning 2** task, an intermediate-level reverse engineering exercise that teaches advanced serial key generation techniques. Unlike the simpler keygenning exercises (see [4.3.1](#4.3.1)), this task requires understanding a more complex license validation algorithm that incorporates user-specific input, salts, keys, and hexadecimal encoding.

The document covers the binary analysis process, algorithm reconstruction, and keygen implementation strategies. For basic reverse engineering concepts, see [4.1](#4.1). For other intermediate techniques, see [4.3](#4.3).

**Sources:** [tasks/keygenning_2/task.md:1-13]()

## Task Objectives

The Keygenning 2 task presents a license validation binary that validates username/serial pairs using a cryptographic-style algorithm with the following characteristics:

| Objective | Description |
|-----------|-------------|
| **Behavioral Analysis** | Run the program with test username/serial pairs to understand input/output behavior |
| **Binary Reverse Engineering** | Disassemble and decompile the validation logic using Ghidra or Binary Ninja |
| **Algorithm Reconstruction** | Identify the mathematical operations, salt values, and key material used in validation |
| **Serial Discovery** | Find a valid serial for the specific username `procracker` |
| **Keygen Development** | Implement a working keygen (typically in Python) that generates valid serials for any username |
| **Validation** | Verify the keygen produces serials accepted by the original binary |

**Sources:** [tasks/keygenning_2/task.md:3-12]()

## Task Workflow

```mermaid
flowchart TD
    Start["Start Task"] --> Run["Run Binary with<br/>Test Inputs"]
    Run --> Observe["Observe Behavior:<br/>- Usage format<br/>- Accept/reject messages"]
    Observe --> Load["Load in Disassembler:<br/>Ghidra or Binary Ninja"]
    Load --> Analyze["Static Analysis:<br/>- Locate main()<br/>- Find validation function<br/>- Identify hardcoded data"]
    Analyze --> Extract["Extract Algorithm:<br/>- Salt values<br/>- Key material<br/>- Hash/encoding operations"]
    Extract --> Solve["Find Serial for<br/>'procracker'"]
    Solve --> Implement["Write Keygen:<br/>Python implementation"]
    Implement --> Test["Test with Binary"]
    Test --> Complete["Task Complete"]
```

**Sources:** [tasks/keygenning_2/task.md:5-12]()

## Binary Format and Architecture

The task provides an ARMv7 binary specifically for compatibility with Binary Ninja Free edition:

| Property | Value |
|----------|-------|
| **File Path** | `tasks/keygenning_2/samples/keygenning.armv7` |
| **Architecture** | ARMv7 (32-bit ARM) |
| **Format** | ELF executable |
| **Toolchain** | GCC (Debian 14.3.0-8) |
| **ABI** | `aeabi` ARM EABI |
| **Dynamic Linker** | `/lib/ld-linux-armhf.so.3` |

The binary is compiled for the ARMv7 architecture, which is supported by:
- Binary Ninja Free (ARMv7 only, no AArch64)
- Ghidra (full ARM support)
- QEMU user-mode emulation (via Docker container)

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:1-9](), [tasks/keygenning_2/task.md:7]()

## Program Structure

```mermaid
flowchart LR
    subgraph "Binary Components"
        main["main()"]
        usage["print_usage()"]
        validate["validate_license()"]
        compute["compute_serial()"]
        compare["compare_result()"]
    end
    
    subgraph "Data Section"
        salt["Salt Values"]
        key["Key Material"]
        fmt_str["Format Strings:<br/>- usage: %s<br/>- %2x<br/>- License accepted!<br/>- License invalid!"]
    end
    
    main --> usage
    main --> validate
    validate --> compute
    compute --> salt
    compute --> key
    validate --> compare
    compare --> fmt_str
```

The binary follows a standard crackme structure with argument parsing, validation logic, and success/failure messages embedded in the `.rodata` section.

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

## License Validation Flow

The validation mechanism implements a multi-stage algorithm that combines the username with hardcoded secrets:

```mermaid
flowchart TD
    Start["User Input:<br/>username + serial"] --> Parse["Parse Arguments<br/>argc == 3"]
    Parse -->|Invalid| Usage["Print Usage Message"]
    Parse -->|Valid| Extract["Extract Username<br/>Extract Serial"]
    Extract --> Decode["Decode Serial<br/>from Hex String"]
    Decode --> Salt1["Apply Salt #1<br/>to Username"]
    Salt1 --> Transform["Mathematical Transform:<br/>- XOR operations<br/>- Rotations<br/>- Additions"]
    Transform --> Salt2["Apply Salt #2"]
    Salt2 --> Key["Mix with Key Material"]
    Key --> Compute["Compute Expected Hash"]
    Compute --> Compare["Compare with<br/>Provided Serial"]
    Compare -->|Match| Accept["Print:<br/>'License accepted!'"]
    Compare -->|Mismatch| Reject["Print:<br/>'License invalid!'"]
    Usage --> Exit["Exit"]
    Accept --> Exit
    Reject --> Exit
```

**Key characteristics of the validation algorithm:**
- The username string directly participates in the computation
- At least two distinct salt values are applied
- The serial is expected in hexadecimal format (indicated by `%2x` format string)
- The algorithm is deterministic: same username always produces same valid serial
- Multiple cryptographic-style operations (XOR, rotation, addition) are combined

**Sources:** [tasks/keygenning_2/task.md:3](), [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

## Reverse Engineering Process

### Step 1: Runtime Behavior Analysis

Execute the binary in the Docker container to understand its behavior:

```bash
# Test with invalid arguments
./keygenning.armv7
# Expected: usage message

# Test with sample username/serial
./keygenning.armv7 testuser 1234567890abcdef
# Expected: "License invalid!" (unless serial is correct)

# Test with different username lengths
./keygenning.armv7 a 0000000000000000
./keygenning.armv7 longusername 1234567890abcdef
```

Observations to document:
- Expected serial format (length, hex encoding)
- Whether serial length is fixed or variable
- Error messages and their conditions

**Sources:** [tasks/keygenning_2/task.md:5]()

### Step 2: Static Analysis Setup

Load the binary in a disassembler:

| Tool | Configuration |
|------|---------------|
| **Binary Ninja Free** | Use `keygenning.armv7` file<br/>Architecture: ARMv7<br/>Platform: linux-armv7 |
| **Ghidra** | Use `keygenning.armv7` or `.aarch64` variant<br/>Auto-analyze with default settings |

**Sources:** [tasks/keygenning_2/task.md:7]()

### Step 3: Function Identification

```mermaid
flowchart LR
    subgraph "Entry Points"
        entry["_start"]
        libc["__libc_start_main"]
    end
    
    subgraph "Main Logic"
        main["main()<br/>- Argument parsing<br/>- Call validation"]
        validation["License validation<br/>function"]
    end
    
    subgraph "String References"
        usage_str["'usage: %s &lt;username&gt;<br/>&lt;serial&gt;'"]
        accept_str["'License accepted!'"]
        invalid_str["'License invalid!'"]
    end
    
    entry --> libc
    libc --> main
    main --> validation
    main --> usage_str
    validation --> accept_str
    validation --> invalid_str
```

**Analysis strategy:**
1. Start at `main()` function (referenced by `__libc_start_main`)
2. Locate string references to find validation logic
3. Follow cross-references from "License accepted!" message
4. Identify the comparison operation that determines success
5. Trace backwards from comparison to understand serial computation

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

### Step 4: Algorithm Extraction

The validation function typically contains:

| Component | Purpose | Identification Method |
|-----------|---------|----------------------|
| **Username processing** | Iterate over username characters | Loop with `strlen()` or pointer arithmetic |
| **Salt values** | Hardcoded constants in code or data section | Immediate values or data references |
| **Key material** | Symmetric key used in computation | Array or multi-byte constant in `.rodata` |
| **Hash operations** | Mathematical transformations | XOR, ADD, ROL/ROR instructions |
| **Hex encoding** | Convert binary to hex string | `sprintf()` with `"%2x"` or manual conversion |
| **Comparison** | Match computed vs provided serial | `strcmp()`, `memcmp()`, or manual loop |

**Sources:** [tasks/keygenning_2/task.md:3]()

## Serial Generation Algorithm

Once the validation algorithm is reversed, the serial generation follows this general structure:

```mermaid
flowchart TD
    Username["Input: Username String"] --> Init["Initialize State<br/>with Salt #1"]
    Init --> Loop["For each character<br/>in username"]
    Loop --> Mix1["Mix character value<br/>with current state"]
    Mix1 --> Transform1["Apply Transform:<br/>XOR with key bytes"]
    Transform1 --> Transform2["Apply Transform:<br/>Rotation"]
    Transform2 --> Transform3["Apply Transform:<br/>Addition with Salt #2"]
    Transform3 --> LoopCheck{More chars?}
    LoopCheck -->|Yes| Loop
    LoopCheck -->|No| Finalize["Finalize Hash State"]
    Finalize --> Encode["Encode to Hex String"]
    Encode --> Output["Output: Serial"]
```

**Common patterns to look for:**
- Initial state is derived from salt or constant
- Username bytes are processed sequentially or with specific indexing
- Multiple rounds of mixing may occur per character
- Final state may undergo additional transformation before encoding
- Hex encoding typically produces 16-32 character strings

**Sources:** [tasks/keygenning_2/task.md:3-4]()

## Keygen Implementation

### Python Keygen Template

A typical keygen implementation structure:

```python
# Pseudo-code structure (actual values must be extracted from binary)

def compute_serial(username):
    # Constants extracted from binary
    SALT_1 = 0x????????  # Extract from disassembly
    SALT_2 = 0x????????  # Extract from disassembly
    KEY = [0x??, 0x??, ...]  # Extract from .rodata
    
    # Initialize state
    state = SALT_1
    
    # Process username
    for i, char in enumerate(username):
        # Apply transformations (order matters!)
        state = state ^ KEY[i % len(KEY)]
        state = rotate_left(state, n_bits)
        state = (state + ord(char)) & 0xFFFFFFFF
        state = state ^ SALT_2
    
    # Encode to hex
    serial = format(state, '08x')  # Adjust format as needed
    return serial

def rotate_left(value, shift):
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF
```

**Implementation checklist:**
- [ ] Extract all salt/key constants with correct byte order
- [ ] Identify correct operation order (XOR before rotation vs after)
- [ ] Handle username length variations correctly
- [ ] Match hex encoding format (uppercase/lowercase, leading zeros)
- [ ] Test with known username if validation passes with any test input

**Sources:** [tasks/keygenning_2/task.md:11]()

### Verification Strategy

Test the keygen systematically:

| Test Case | Purpose |
|-----------|---------|
| **Target username** | `procracker` - required for task completion |
| **Short username** | Single character: `a` |
| **Long username** | Extended string: `verylongusername123` |
| **Special characters** | Usernames with `_`, `-`, numbers |
| **Known valid pair** | If discovered during analysis |

Verification commands:
```bash
# Generate serial with keygen
python3 keygen.py procracker

# Test with binary
./keygenning.armv7 procracker <generated_serial>

# Expected output: "License accepted!"
```

**Sources:** [tasks/keygenning_2/task.md:12]()

## Common Pitfalls and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Endianness mismatch** | Serial works in disassembler but not at runtime | ARM is typically little-endian; adjust byte order in keygen |
| **Integer overflow** | Results differ from binary's computation | Use proper bit masking (`& 0xFFFFFFFF`) for 32-bit values |
| **Incorrect hex format** | Serial length wrong or contains non-hex chars | Match the `"%2x"` format string pattern from binary |
| **Salt extraction error** | All generated serials invalid | Re-verify salt values in disassembler with correct data types |
| **Username length dependency** | Serial valid for some usernames, invalid for others | Check if algorithm has username length limit or special handling |

**Sources:** [tasks/keygenning_2/task.md:3-12]()

## Key Learning Outcomes

This task teaches:

1. **Advanced algorithm reverse engineering** - Multi-stage transformations with multiple secrets
2. **Cryptographic operation identification** - Recognizing XOR, rotation, mixing operations
3. **Data extraction** - Locating and interpreting hardcoded constants
4. **Keygen programming** - Implementing exact binary algorithm in high-level language
5. **Hex encoding handling** - Understanding binary-to-text encoding schemes
6. **Testing methodology** - Systematic verification of keygen correctness

The complexity level is significantly higher than [Keygenning 1 Task](#4.3.1) due to:
- Multiple salt values increasing search space
- User-specific computation preventing simple serial discovery
- Hex encoding requiring format matching
- More complex mathematical transformations

**Sources:** [tasks/keygenning_2/task.md:1-13]()

---

