<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Anti-Patching Techniques Task · fetched 2026-11-16 -->

# Anti-Patching Techniques Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/license_check_anti_patching/samples/license_check_crc.armv7](tasks/license_check_anti_patching/samples/license_check_crc.armv7)
- [tasks/license_check_anti_patching/task.md](tasks/license_check_anti_patching/task.md)

</details>



## Purpose and Scope

This document describes the anti-patching techniques task located in [tasks/license_check_anti_patching/](). The task demonstrates how software can protect itself against binary modification using code checksumming (specifically CRC32). Students learn to identify, analyze, and bypass integrity checks that defend license validation logic from simple patching attacks.

For basic license checking without anti-patching protections, see [License Check Task](#4.2.1). For advanced obfuscation techniques, see [Obfuscation Analysis Task](#4.4.3).

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

## Overview of Code Checksumming

Code checksumming is a runtime self-protection technique where a program computes a cryptographic or non-cryptographic hash over a protected code region and verifies it matches an expected constant value. The general pattern is:

```
if compute_checksum(code_start, size) != EXPECTED_CHECKSUM {
    exit()
}
```

This prevents attackers from simply patching conditional jumps or NOPing out security checks, as any modification to the protected region will cause the checksum mismatch and program termination.

The `license_check_crc` binary implements this using CRC32 to protect the `check_license` function, making it resistant to naive patching attempts.

**Sources:** [tasks/license_check_anti_patching/task.md:3-6]()

---

## Binary Structure and Components

### File Information

| Property | Value |
|----------|-------|
| Binary Name | `license_check_crc` |
| Architecture | ARMv7 (32-bit ARM) |
| Format | ELF |
| Compiler | GCC 14.3.0 (Debian) |
| Libc | GLIBC 2.4/2.7/2.34 |

### Key Functions

```mermaid
graph TB
    main["main()"]
    check_license["check_license()"]
    crc_verify["CRC Verification Logic"]
    
    main -->|"calls"| crc_verify
    crc_verify -->|"verifies"| check_license
    crc_verify -->|"on mismatch"| abort["abort()"]
    main -->|"calls"| check_license
    check_license -->|"uses"| strcmp["strcmp()"]
    check_license -->|"on success"| puts_success["puts(success_msg)"]
    check_license -->|"on failure"| puts_failure["puts(failure_msg)"]
```

**Sources:** [tasks/license_check_anti_patching/samples/license_check_crc.armv7:1-17]()

### String Constants

The binary contains several identifiable strings that reveal its behavior:

| String | Purpose |
|--------|---------|
| `"--print-crc"` | Debug flag to display CRC value |
| `"CRC32(check_license) = 0x%08X (len=%zu bytes)\n"` | CRC debug output format |
| `"Integrity check failed (got 0x%08X, expected 0x%08X)\n"` | CRC mismatch error message |
| `"Enter your license key: "` | License prompt |
| `"%63s"` | scanf format string (63 char limit) |
| `"Access granted! The premium feature is now unlocked."` | Success message |
| `"Invalid license key. Access denied."` | Failure message |
| `"ABC123-XYZ789"` | Hardcoded correct license key |

**Sources:** [tasks/license_check_anti_patching/samples/license_check_crc.armv7:1-17]()

---

## License Validation Logic

### Program Flow

```mermaid
flowchart TD
    start["Program Start"]
    check_flag{"argc == 2 &&<br/>strcmp(argv[1], '--print-crc') == 0"}
    print_crc["Print CRC value<br/>and exit"]
    run_crc["Run CRC verification<br/>on check_license()"]
    crc_ok{"CRC matches<br/>expected value?"}
    abort_call["fprintf(stderr, 'Integrity check failed...')<br/>abort()"]
    prompt["puts('Enter your license key: ')<br/>scanf('%63s', user_input)"]
    call_check["check_license(user_input)"]
    
    start --> check_flag
    check_flag -->|"Yes"| print_crc
    check_flag -->|"No"| run_crc
    run_crc --> crc_ok
    crc_ok -->|"No"| abort_call
    crc_ok -->|"Yes"| prompt
    prompt --> call_check
```

### check_license Function

The `check_license` function performs the actual license validation:

```mermaid
flowchart LR
    input["User Input"]
    compare["strcmp(input,<br/>'ABC123-XYZ789')"]
    success["puts('Access granted!...')"]
    failure["puts('Invalid license key...')"]
    
    input --> compare
    compare -->|"== 0"| success
    compare -->|"!= 0"| failure
```

This is the target that an attacker would want to patch - making it always take the success branch regardless of input. However, the CRC check protects against this.

**Sources:** [tasks/license_check_anti_patching/task.md:9-12]()

---

## CRC Integrity Check Mechanism

### CRC Calculation Process

The binary implements a CRC32 checksum over the `check_license` function code. The verification happens in `main()` before calling `check_license()`.

```mermaid
sequenceDiagram
    participant M as main()
    participant C as CRC32 Algorithm
    participant CL as check_license
    participant A as abort()
    
    M->>M: Get address of check_license
    M->>M: Calculate function size
    M->>C: compute_crc32(check_license, size)
    C->>CL: Read bytes from function
    C-->>M: computed_crc
    M->>M: Compare with EXPECTED_CRC
    alt CRC mismatch
        M->>A: fprintf(stderr, "Integrity check failed...")<br/>abort()
    else CRC matches
        M->>CL: Proceed to call check_license()
    end
```

### Protected Region

The CRC calculation covers:
- **Start Address**: Beginning of `check_license` function
- **End Address**: End of `check_license` function  
- **Size**: Total bytes of the `check_license` function code
- **Algorithm**: CRC32 (standard polynomial)
- **Expected Value**: Hardcoded constant embedded in binary

This means any modification to the `check_license` function - including patching conditional branches, NOPing instructions, or changing string references - will invalidate the CRC.

**Sources:** [tasks/license_check_anti_patching/task.md:13-14]()

---

## Analysis Workflow

### Step 1: Initial Binary Analysis

```mermaid
flowchart TD
    binary["license_check_crc.armv7"]
    file_cmd["file command"]
    strings_cmd["strings command"]
    readelf_cmd["readelf -a"]
    objdump_cmd["objdump -d"]
    
    binary --> file_cmd
    binary --> strings_cmd
    binary --> readelf_cmd
    binary --> objdump_cmd
    
    file_cmd --> arch["Architecture: ARMv7"]
    strings_cmd --> str_info["Key strings:<br/>- License messages<br/>- CRC debug output<br/>- Correct key"]
    readelf_cmd --> symbols["Symbol table:<br/>- main<br/>- check_license<br/>- correct_license"]
    objdump_cmd --> disasm["Disassembly:<br/>Function boundaries<br/>CRC calculation code"]
```

### Step 2: Disassembly in Ghidra/Binary Ninja

Use Ghidra or Binary Ninja to:
1. Load `license_check_crc.armv7` (use ARMv7 variant for Binary Ninja Free)
2. Auto-analyze the binary
3. Locate `main` function
4. Locate `check_license` function
5. Identify CRC verification code in `main`
6. Identify the license comparison in `check_license`

**Sources:** [tasks/license_check_anti_patching/task.md:9]()

### Step 3: Attempted Patch and Observation

```mermaid
flowchart LR
    identify["Identify branch in<br/>check_license"]
    patch["Patch to always<br/>jump to success"]
    run["Execute patched<br/>binary"]
    observe["Observe:<br/>'Integrity check failed'<br/>abort()"]
    
    identify --> patch
    patch --> run
    run --> observe
```

The binary will detect the modification and abort before reaching the patched code.

**Sources:** [tasks/license_check_anti_patching/task.md:11-12]()

### Step 4: CRC Verification Analysis

Analyze the CRC calculation in `main()`:

1. **Locate CRC function**: Find the CRC32 implementation or library call
2. **Find protected region**: Identify start address (usually `check_license` function address) and size
3. **Find expected value**: Locate the hardcoded expected CRC constant
4. **Understand comparison**: See where computed vs expected CRC are compared
5. **Find abort path**: Identify what happens on mismatch (typically `fprintf` + `abort`)

**Sources:** [tasks/license_check_anti_patching/task.md:13-14]()

---

## Bypass Strategies

### Strategy 1: Patch Outside Protected Region

```mermaid
graph TB
    subgraph "Protected by CRC"
        check_license["check_license()<br/>function code"]
    end
    
    subgraph "Unprotected"
        main["main() function"]
        crc_check["CRC verification code"]
    end
    
    main -->|"calls"| crc_check
    crc_check -->|"verifies"| check_license
    
    patch1["Patch Option 1:<br/>NOP out CRC check in main()"]
    patch2["Patch Option 2:<br/>Force CRC comparison<br/>to always succeed"]
    
    patch1 -.->|"modifies"| crc_check
    patch2 -.->|"modifies"| crc_check
```

**Approach**: Instead of patching `check_license`, patch the CRC verification logic in `main()`:
- NOP out the CRC calculation and comparison
- Force the comparison result to always indicate success
- Patch the conditional branch after CRC check to always skip `abort()`

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 2: Update Expected CRC Value

```mermaid
flowchart LR
    patch_func["1. Patch check_license<br/>function"]
    calc_new["2. Calculate new CRC<br/>using --print-crc"]
    find_const["3. Find hardcoded<br/>expected CRC in binary"]
    update_const["4. Update expected CRC<br/>to new value"]
    
    patch_func --> calc_new
    calc_new --> find_const
    find_const --> update_const
```

**Approach**: 
1. Patch `check_license` as desired
2. Use the `--print-crc` debug flag to calculate the new CRC of modified function
3. Locate the expected CRC constant in the binary
4. Update it to match the new CRC value

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 3: Relocate Patch

```mermaid
graph TB
    orig_check["Original check_license<br/>(protected by CRC)"]
    new_func["New patched function<br/>(at different address)"]
    main_call["Call site in main()"]
    
    main_call -->|"original target"| orig_check
    main_call -.->|"redirect to"| new_func
    
    patch["Patch: Modify call target<br/>in main() to point to<br/>new function"]
    
    patch -.-> main_call
```

**Approach**: 
1. Leave `check_license` unmodified (CRC remains valid)
2. Create a new function with desired behavior elsewhere in binary
3. Patch the call to `check_license` in `main()` to call the new function instead
4. The CRC check passes, but execution flows to modified code

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 4: Runtime Memory Patching

**Approach**: Use a debugger or runtime instrumentation to:
1. Let the binary pass CRC verification
2. After CRC check completes, patch `check_license` in memory
3. Binary continues with modified code

This works because the CRC is only checked once at startup, not continuously.

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

---

## Key Learning Outcomes

Upon completing this task, students should understand:

1. **Self-Protection Mechanisms**: How binaries can defend themselves against modification
2. **CRC32 Algorithm**: Practical application of checksums for integrity verification
3. **Attack Surface Analysis**: Identifying which parts of code are protected vs vulnerable
4. **Bypass Methodology**: Multiple approaches to defeating integrity checks
5. **Defense-in-Depth**: Why single protection mechanisms can be circumvented

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

## Related Tasks

- **Prerequisites**: [License Check Task](#4.2.1) - Basic binary patching without protections
- **Advanced Topics**: [Obfuscation Analysis Task](#4.4.3) - More sophisticated anti-analysis techniques
- **Complementary**: [Cryptography Detection Task](#4.4.1) - Identifying and bypassing cryptographic validation

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

