<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page License Check Task · fetched 2026-11-16 -->

# License Check Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/license_check/samples/license_check.armv7](tasks/license_check/samples/license_check.armv7)
- [tasks/license_check/task.md](tasks/license_check/task.md)

</details>



## Purpose and Scope

This document provides technical documentation for the `license_check` task, a basic reverse engineering exercise focused on understanding and bypassing software license validation mechanisms. The task demonstrates fundamental techniques for analyzing hardcoded secrets and modifying binary behavior through patching.

For information about more advanced anti-patching techniques, see [Anti-Patching Techniques Task](#4.4.2). For exercises involving algorithmic serial validation, see [Keygenning 1 Task](#4.3.1) and [Keygenning 2 Task](#4.3.2).

**Sources:** [tasks/license_check/task.md:1-22]()

## Task Overview

The `license_check` task presents a simple program that validates a license key to unlock premium functionality. Students are expected to either recover the valid serial or bypass the validation check entirely using static analysis and/or binary patching techniques.

### Learning Objectives

| Objective | Description |
|-----------|-------------|
| String analysis | Using tools like `strings` to extract embedded data |
| Cross-reference navigation | Following string references to locate validation code |
| Control flow analysis | Understanding conditional branching in license checks |
| Binary patching | Modifying executable code to alter program behavior |
| Tool proficiency | Hands-on experience with Ghidra and Binary Ninja |

**Sources:** [tasks/license_check/task.md:1-5]()

## Binary Architecture and Files

The task provides ARM binaries for analysis:

```mermaid
graph TD
    task["license_check Task"]
    aarch64["license_check (AArch64)"]
    armv7["license_check.armv7 (ARMv7)"]
    
    task --> aarch64
    task --> armv7
    
    aarch64 --> ghidra["Analyzable in Ghidra"]
    aarch64 --> binja_paid["Analyzable in Binary Ninja (Paid)"]
    
    armv7 --> ghidra
    armv7 --> binja_free["Analyzable in Binary Ninja (Free)"]
    
    note1["ARMv7 variant provided for<br/>Binary Ninja Free compatibility"]
    armv7 -.-> note1
```

**Architecture Compatibility**

| File | Architecture | Ghidra Support | Binary Ninja Free | Binary Ninja Paid |
|------|-------------|----------------|-------------------|-------------------|
| `license_check` | AArch64 | ✓ | ✗ | ✓ |
| `license_check.armv7` | ARMv7 | ✓ | ✓ | ✓ |

**Sources:** [tasks/license_check/task.md:13-22](), [tasks/license_check/samples/license_check.armv7:1-8]()

## Program Behavior and Embedded Strings

### Execution Flow

```mermaid
flowchart TD
    start(["Program Start"]) --> prompt["printf('Enter your license key: ')"]
    prompt --> read["scanf('%49s', user_input)"]
    read --> compare["strcmp(user_input, 'ABC123-XYZ789')"]
    compare -->|"result == 0"| success["puts('Access granted! The premium feature is now unlocked.')"]
    compare -->|"result != 0"| failure["puts('Invalid license key. Access denied.')"]
    success --> exit1(["Exit"])
    failure --> abort["abort()"]
    abort --> exit2(["Exit"])
```

### Embedded String Constants

The binary contains the following critical strings that can be identified using `strings` or through disassembly:

| String | Purpose | Location Context |
|--------|---------|------------------|
| `"ABC123-XYZ789"` | Hardcoded valid license key | Used in `strcmp` comparison |
| `"Enter your license key: "` | User prompt | Passed to `printf` |
| `"%49s"` | Format specifier for `scanf` | Limits input to 49 characters |
| `"Access granted! The premium feature is now unlocked."` | Success message | Passed to `puts` on valid key |
| `"Invalid license key. Access denied."` | Failure message | Passed to `puts` on invalid key |

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

## Solution Approaches

### Approach 1: String Extraction

The simplest solution involves using the `strings` utility to extract printable strings from the binary:

```mermaid
flowchart LR
    binary["license_check.armv7"] --> strings_cmd["strings command"]
    strings_cmd --> output["String output"]
    output --> identify["Identify 'ABC123-XYZ789'"]
    identify --> test["Test key against program"]
    test --> verify["Verify access granted"]
```

**Process:**
1. Run `strings license_check.armv7`
2. Locate the string `ABC123-XYZ789` in output
3. Execute the program and enter the discovered key
4. Observe "Access granted!" message

**Sources:** [tasks/license_check/task.md:5-6]()

### Approach 2: Static Analysis with Ghidra

```mermaid
graph TD
    subgraph "Ghidra Analysis Workflow"
        load["Load license_check into Ghidra"]
        analyze["Auto-analyze binary"]
        strings["Navigate to Defined Strings window"]
        xref["Find 'Access granted!' string"]
        follow["Follow cross-references (XREF)"]
        function["Navigate to validation function"]
        decompile["Review decompiled C code"]
        identify["Identify strcmp call"]
        trace["Trace hardcoded key argument"]
    end
    
    load --> analyze
    analyze --> strings
    strings --> xref
    xref --> follow
    follow --> function
    function --> decompile
    decompile --> identify
    identify --> trace
```

**Analysis Steps:**

1. **Import Binary**: Load binary into Ghidra and allow auto-analysis to complete
2. **Locate Success String**: Search for `"Access granted!"` in the Defined Strings window
3. **Cross-Reference Navigation**: Right-click the string and select "Show References to Address"
4. **Examine Code Context**: Navigate to the function containing the string reference
5. **Identify Comparison**: Locate the `strcmp` function call
6. **Extract Key**: Identify the second argument to `strcmp` which contains `"ABC123-XYZ789"`

**Sources:** [tasks/license_check/task.md:8-11]()

### Approach 3: Static Analysis with Binary Ninja

```mermaid
graph TD
    subgraph "Binary Ninja Analysis Workflow"
        load["Load license_check.armv7 into Binary Ninja"]
        analyze["Wait for analysis completion"]
        strings["View Strings tab"]
        xref_bn["Find 'Access granted!' and view XREF"]
        navigate["Navigate to referencing function"]
        graph["Examine Medium Level IL or High Level IL"]
        strcmp_bn["Locate comparison operation"]
        extract["Extract hardcoded comparison value"]
    end
    
    load --> analyze
    analyze --> strings
    strings --> xref_bn
    xref_bn --> navigate
    navigate --> graph
    graph --> strcmp_bn
    strcmp_bn --> extract
    
    note["Note: Use .armv7 variant for<br/>Binary Ninja Free"]
    load -.-> note
```

**Key Differences from Ghidra:**
- Binary Ninja Free only supports ARMv7, requiring use of `license_check.armv7`
- Multiple IL (Intermediate Language) levels available for analysis
- String cross-references integrated into main view

**Sources:** [tasks/license_check/task.md:13-14]()

### Approach 4: Binary Patching

Binary patching modifies the executable to bypass the license check entirely, eliminating the need to know the valid key.

```mermaid
graph TD
    subgraph "Patching Strategy"
        locate["Locate conditional branch after strcmp"]
        analyze_branch["Analyze branch conditions"]
        
        subgraph "Patch Options"
            nop["NOP out comparison"]
            flip["Flip branch condition"]
            force["Force unconditional jump to success path"]
        end
        
        apply["Apply patch using tool"]
        export["Export patched binary"]
        test["Test execution"]
        verify["Verify bypass works"]
    end
    
    locate --> analyze_branch
    analyze_branch --> nop
    analyze_branch --> flip
    analyze_branch --> force
    nop --> apply
    flip --> apply
    force --> apply
    apply --> export
    export --> test
    test --> verify
```

#### Patching Techniques

**Common Patch Points:**

1. **Conditional Branch Modification**: After the `strcmp` call, a conditional branch determines program flow. Inverting this condition or replacing it with an unconditional branch bypasses validation.

2. **Comparison Result Forcing**: Modify instructions to force the comparison result to always indicate equality.

3. **NOP Injection**: Replace validation code with NOP (No Operation) instructions and jump directly to success path.

**Implementation in Ghidra:**
1. Navigate to the validation function
2. Locate the conditional branch instruction following `strcmp`
3. Right-click instruction → Patch Instruction
4. Modify opcode to change branch behavior
5. File → Export Program → Binary format

**Implementation in Binary Ninja:**
1. Navigate to validation function
2. Right-click on branch instruction
3. Select "Patch" → "Never" (or equivalent for your target)
4. Tools → Save Binary
5. Export modified binary

**Sources:** [tasks/license_check/task.md:16-22]()

## Technical Implementation Details

### Library Dependencies

The binary links against the following shared libraries:

| Library | Version Requirement | Used Functions |
|---------|---------------------|----------------|
| `libc.so.6` | GLIBC_2.4 | `puts`, `printf`, `__isoc99_scanf` |
| `libc.so.6` | GLIBC_2.7 | `strcmp` |
| `libc.so.6` | GLIBC_2.34 | `__libc_start_main`, `__cxa_finalize` |
| `/lib/ld-linux-armhf.so.3` | - | Dynamic linker |

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

### Function Call Chain

```mermaid
sequenceDiagram
    participant Loader as "ld-linux-armhf"
    participant Main as "main()"
    participant Printf as "printf()"
    participant Scanf as "scanf()"
    participant Strcmp as "strcmp()"
    participant Puts as "puts()"
    participant Abort as "abort()"
    
    Loader->>Main: __libc_start_main()
    Main->>Printf: "Enter your license key: "
    Printf-->>Main: return
    Main->>Scanf: "%49s", &buffer
    Scanf-->>Main: return
    Main->>Strcmp: buffer, "ABC123-XYZ789"
    Strcmp-->>Main: comparison result
    
    alt strcmp returns 0
        Main->>Puts: "Access granted!..."
        Puts-->>Main: return
        Main->>Loader: exit
    else strcmp returns non-zero
        Main->>Puts: "Invalid license key..."
        Puts-->>Main: return
        Main->>Abort: terminate
        Abort->>Loader: exit
    end
```

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

### Build Information

The binary contains metadata indicating its build environment:

```
Compiler: GCC 14.3.0 (Debian 14.3.0-8)
Build Package: cross-toolchain-base version 77 (amd64)
Target ABI: ARM EABI (aeabi)
Architecture: ARMv7-A
```

**Sources:** [tasks/license_check/samples/license_check.armv7:9]()

## Verification and Testing

After recovering the license key or applying a patch, verify the solution:

1. **Execute the binary** in the Docker container environment
2. **For key recovery**: Enter `ABC123-XYZ789` when prompted
3. **For patching**: Enter any arbitrary string
4. **Expected output**: `"Access granted! The premium feature is now unlocked."`

```mermaid
graph LR
    exec["./license_check.armv7"] --> prompt["Prompt displayed"]
    prompt --> input["Enter key"]
    
    subgraph "Success Criteria"
        input --> valid_key["Input: ABC123-XYZ789"]
        input --> any_key["Input: (anything) with patch"]
        
        valid_key --> success1["Output: Access granted!"]
        any_key --> success2["Output: Access granted!"]
    end
    
    style success1 fill:#90EE90
    style success2 fill:#90EE90
```

**Sources:** [tasks/license_check/task.md:18-19]()

## Related Tasks

This task serves as a foundation for more advanced exercises:

- **[Keygenning 1 Task](#4.3.1)**: Algorithmic license validation requiring keygen development
- **[Keygenning 2 Task](#4.3.2)**: Advanced keygen with salts, keys, and hex encoding
- **[Anti-Patching Techniques Task](#4.4.2)**: Code checksumming and CRC guards that detect patches
- **[Game Cracking Task](#4.2.2)**: Similar workflow applied to game trial/full mode bypass

**Sources:** [tasks/license_check/task.md:1-22]()

---

