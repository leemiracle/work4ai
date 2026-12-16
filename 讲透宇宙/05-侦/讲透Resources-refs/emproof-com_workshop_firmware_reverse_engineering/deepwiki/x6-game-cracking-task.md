<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Game Cracking Task · fetched 2026-11-16 -->

# Game Cracking Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/game/samples/game.armv7](tasks/game/samples/game.armv7)
- [tasks/game/task.md](tasks/game/task.md)

</details>



## Purpose and Scope

This page documents the Game Cracking Task, a basic reverse engineering exercise focused on analyzing and modifying a simple number-guessing game binary. The task teaches fundamental concepts of game logic analysis, license key extraction, and binary patching through hands-on manipulation of a trial/full mode system.

For higher-level context on the Basic Reverse Engineering category, see [4.2](#4.2). For more advanced license validation bypass techniques involving anti-patching mechanisms, see [4.4.2](#4.4.2).

**Sources:** [tasks/game/task.md:1-14]()

## Task Objectives

The Game Cracking Task consists of five sequential learning objectives:

| Step | Objective | Skill Focus |
|------|-----------|-------------|
| 1 | Play the game and understand its behavior | Runtime analysis, UI/UX comprehension |
| 2 | Reverse engineer game logic in disassembler | Static analysis, control flow understanding |
| 3 | Extract the full game serial key | String analysis, comparison logic identification |
| 4 | Patch trial mode to increase attempts (3→10) | Binary patching, immediate value modification |
| 5 | Crack the game to always start in full mode | Control flow modification, conditional bypass |

**Sources:** [tasks/game/task.md:3-13]()

## Game Binary Overview

### Binary Architecture

```mermaid
graph TD
    Binary["game.armv7<br/>ARMv7 ELF Binary"]
    
    Binary --> Sections["Binary Sections"]
    Binary --> Imports["External Dependencies"]
    Binary --> Strings["Embedded Strings"]
    
    Sections --> text[".text<br/>Code Segment"]
    Sections --> rodata[".rodata<br/>Read-only Data"]
    Sections --> data[".data<br/>Initialized Data"]
    Sections --> bss[".bss<br/>Uninitialized Data"]
    
    Imports --> libc["libc.so.6"]
    libc --> puts["puts()"]
    libc --> printf["printf()"]
    libc --> scanf["__isoc99_scanf()"]
    libc --> strcmp["strcmp()"]
    libc --> time["__time64()"]
    libc --> srand["srand()"]
    
    Strings --> GameStrings["Game Messages"]
    Strings --> LicenseStrings["License Strings"]
    
    GameStrings --> welcome["Welcome to the number guessing game!"]
    GameStrings --> guess_prompt["Enter your guess: "]
    GameStrings --> too_low["Too low!"]
    GameStrings --> too_high["Too high!"]
    GameStrings --> congrats["Congratulations! You've guessed..."]
    GameStrings --> game_over["Sorry, you've used all your attempts..."]
    
    LicenseStrings --> license_prompt["Enter your license key..."]
    LicenseStrings --> trial_key["TRIAL"]
    LicenseStrings --> full_key["GAMEUNLOCK-2024"]
    LicenseStrings --> full_granted["Full access granted!"]
    LicenseStrings --> trial_mode["Trial mode: You have only..."]
    LicenseStrings --> invalid["Invalid license key. Access denied."]
```

**Title:** Game Binary Structure and Dependencies

The `game.armv7` binary is a 32-bit ARM ELF executable compiled for the ARMv7 architecture, compatible with Binary Ninja Free edition. The binary contains standard ELF sections and depends on standard C library functions for I/O, string comparison, and random number generation.

**Sources:** [tasks/game/samples/game.armv7:1-17](), [tasks/game/task.md:7]()

## Game Execution Flow

```mermaid
flowchart TD
    Start([Program Start]) --> Init["Initialize RNG<br/>srand(__time64())"]
    Init --> LicensePrompt["Display License Prompt<br/>printf(license_prompt)"]
    LicensePrompt --> ReadLicense["Read User Input<br/>scanf('%49s', buffer)"]
    
    ReadLicense --> CheckLicense{"strcmp(buffer,<br/>'GAMEUNLOCK-2024')"}
    
    CheckLicense -->|"== 0"| FullMode["Full Mode Activated<br/>printf(full_granted)<br/>max_attempts = -1"]
    CheckLicense -->|"!= 0"| CheckTrial{"strcmp(buffer,<br/>'TRIAL')"}
    
    CheckTrial -->|"== 0"| TrialMode["Trial Mode Activated<br/>printf(trial_mode)<br/>max_attempts = 3"]
    CheckTrial -->|"!= 0"| InvalidKey["Invalid License<br/>printf(invalid)<br/>abort()"]
    
    FullMode --> GameInit["Generate Random Number<br/>target = rand() % 100 + 1<br/>attempt_count = 0"]
    TrialMode --> GameInit
    
    GameInit --> GameLoop["Game Loop Start"]
    
    GameLoop --> CheckAttempts{"Full Mode OR<br/>attempt_count < max_attempts"}
    CheckAttempts -->|False| GameOver["Game Over<br/>printf(game_over, target)"]
    CheckAttempts -->|True| GetGuess["Prompt for Guess<br/>printf(guess_prompt)<br/>scanf('%d', &guess)"]
    
    GetGuess --> IncAttempt["attempt_count++"]
    
    IncAttempt --> Compare{"Compare guess<br/>to target"}
    Compare -->|"< target"| TooLow["printf(too_low)"]
    Compare -->|"> target"| TooHigh["printf(too_high)"]
    Compare -->|"== target"| Win["printf(congrats,<br/>attempt_count)"]
    
    TooLow --> GameLoop
    TooHigh --> GameLoop
    Win --> End([Program End])
    GameOver --> End
    InvalidKey --> End
```

**Title:** Game Execution Flow with License Validation

This diagram illustrates the complete execution path from program start through license validation to game completion. The critical bifurcation occurs at license validation, where the comparison against hardcoded strings determines the game mode and attempt limit.

**Sources:** [tasks/game/samples/game.armv7:13-17](), [tasks/game/task.md:3-5]()

## License Validation Mechanism

### String Comparison Logic

The game uses a simple but effective license validation system based on `strcmp()` comparisons:

```mermaid
graph LR
    UserInput["User Input Buffer<br/>(49 bytes max)"]
    
    UserInput --> FirstCheck["strcmp() #1"]
    FirstCheck --> Serial["Hardcoded Serial:<br/>'GAMEUNLOCK-2024'"]
    
    FirstCheck -->|"Return 0<br/>(Match)"| FullAccess["Full Mode:<br/>Unlimited attempts"]
    FirstCheck -->|"Return != 0<br/>(No Match)"| SecondCheck["strcmp() #2"]
    
    SecondCheck --> TrialStr["Hardcoded String:<br/>'TRIAL'"]
    SecondCheck -->|"Return 0<br/>(Match)"| TrialAccess["Trial Mode:<br/>Limited to 3 attempts"]
    SecondCheck -->|"Return != 0<br/>(No Match)"| Denied["Access Denied:<br/>abort() called"]
```

**Title:** License Key Validation Decision Tree

The validation logic uses cascading string comparisons to determine access level. The full game serial `GAMEUNLOCK-2024` is embedded in the binary's read-only data section and can be extracted through static string analysis.

**Sources:** [tasks/game/samples/game.armv7:15-16]()

## Reverse Engineering Workflow

### Analysis Tool Selection

Per the task instructions, students should use the ARMv7 variant for Binary Ninja Free compatibility:

| Tool | Architecture Support | Recommendation |
|------|---------------------|----------------|
| Ghidra | AArch64 + ARMv7 | Recommended (supports all variants) |
| Binary Ninja Free | ARMv7 only | Use `game.armv7` binary |
| Binary Ninja Licensed | AArch64 + ARMv7 | Supports all variants |

**Sources:** [tasks/game/task.md:7]()

### Static Analysis Approach

To identify the license validation mechanism:

1. **String Location**: Search for the string `"GAMEUNLOCK-2024"` in the `.rodata` section
2. **Cross-Reference Analysis**: Identify all code references to this string
3. **Function Tracing**: Navigate to the function containing the `strcmp()` call
4. **Control Flow Mapping**: Document the conditional branches following the comparison
5. **Attempt Counter Location**: Find the immediate value `3` used to initialize trial mode attempts

The serial key is hardcoded at a fixed offset in the binary and can be directly read from the `.rodata` section without needing to execute the program.

**Sources:** [tasks/game/task.md:9](), [tasks/game/samples/game.armv7:16]()

## Trial Mode Patching

### Increasing Attempt Limit

```mermaid
graph TD
    Original["Original Binary:<br/>Trial mode sets<br/>max_attempts = 3"]
    
    Original --> Identify["Locate MOV/LDR instruction<br/>loading immediate value 3"]
    
    Identify --> Before["Assembly (Before):<br/>MOV r0, #3<br/>or<br/>LDR r0, [pc, #offset]"]
    
    Before --> Modify["Modify immediate value<br/>or data constant"]
    
    Modify --> After["Assembly (After):<br/>MOV r0, #10<br/>or<br/>Update data value to 10"]
    
    After --> Save["Export patched binary"]
    
    Save --> Test["Execute in Docker container<br/>Verify 10 attempts available"]
```

**Title:** Trial Mode Patch Workflow

The trial attempt limit can be modified by:

1. Identifying the instruction that loads the value `3` into a register
2. Changing the immediate value from `3` to `10` 
3. Recalculating any checksums if present (not applicable in this basic task)
4. Saving the modified binary
5. Testing with `TRIAL` mode to confirm 10 attempts are granted

**Note**: Unlike the anti-patching task ([4.4.2](#4.4.2)), this binary does not implement integrity checks, making direct value modification straightforward.

**Sources:** [tasks/game/task.md:11]()

## Full Mode Crack

### Bypassing License Validation

There are multiple approaches to force full mode activation:

**Approach 1: NOP the abort() call**
- Locate the `abort()` call after invalid license detection
- Replace with NOP instructions
- Fall through to full mode initialization

**Approach 2: Modify comparison result**
- Find the conditional branch after `strcmp()` comparison
- Change the branch condition (e.g., BEQ → B, BNE → B)
- Force execution to the full mode path

**Approach 3: Patch the comparison**
- Modify the `strcmp()` call to always return 0
- Replace with `MOV r0, #0` followed by appropriate branch

```mermaid
graph LR
    Original["Original:<br/>CMP r0, #0<br/>BNE invalid_label"]
    
    Original --> Patched1["Patch Option 1:<br/>CMP r0, #0<br/>B full_mode_label"]
    
    Original --> Patched2["Patch Option 2:<br/>MOV r0, #0<br/>BEQ full_mode_label"]
    
    Original --> Patched3["Patch Option 3:<br/>NOP<br/>NOP<br/>(fall through)"]
```

**Title:** Full Mode Crack Strategies

All approaches achieve the same result: ensuring the full mode code path executes regardless of user input. Students should verify the crack by entering an arbitrary license key and confirming unlimited attempts are granted.

**Sources:** [tasks/game/task.md:13]()

## Verification Steps

After completing each modification:

| Modification | Verification Command | Expected Output |
|--------------|---------------------|-----------------|
| Trial patch (3→10) | Run binary, enter `TRIAL` | "Trial mode" message, 10 guess attempts available |
| Full mode crack | Run binary, enter random string (e.g., `INVALID`) | "Full access granted!" message, unlimited attempts |

Execute the patched binaries within the Docker container environment for ARM emulation:

```bash
# Inside Docker container
./game.armv7_patched
```

**Sources:** [tasks/game/task.md:11-13]()

## Key Learning Outcomes

This task introduces fundamental reverse engineering concepts:

1. **String Analysis**: Locating and extracting embedded strings to discover secrets
2. **Control Flow Understanding**: Mapping conditional branches and execution paths
3. **Binary Patching**: Modifying immediate values and instruction opcodes
4. **Validation Bypass**: Circumventing license checks through multiple techniques
5. **Verification**: Testing modifications to confirm intended behavior

These skills form the foundation for more complex tasks involving obfuscation ([4.4.3](#4.4.3)), anti-patching ([4.4.2](#4.4.2)), and cryptographic validation ([4.4.1](#4.4.1)).

**Sources:** [tasks/game/task.md:1-14]()

---

