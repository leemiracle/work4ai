<!-- source: DeepWiki mcp.deepwiki.com · repo viruscamp/luadec · page 6 Testing & Verification · fetched 2026-11-16 -->

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)

</details>



This document details the testing infrastructure and verification methods used in the LuaDec project to ensure decompilation accuracy across different Lua versions. It covers the test suite organization, function comparison methodology, opcode coverage testing, and result analysis processes.

For information about building the project, see [Build System](#5).

## 1. Overview of Testing Approach

LuaDec employs a comprehensive testing strategy to verify its decompilation accuracy across Lua versions 5.1, 5.2, and 5.3. The testing approach focuses on ensuring that decompiled code maintains functional equivalence with original bytecode through several key methods:

1. **Function Comparison Testing**: Validates that decompiled functions produce the same bytecode when recompiled
2. **Disassembly Verification**: Ensures accurate bytecode disassembly across various test cases
3. **Opcode Coverage Testing**: Verifies handling of all Lua opcodes through specialized test files

The core philosophy is to test both source-to-source and bytecode-to-source decompilation paths to ensure robust operation in all scenarios.

Sources: [ReadMe.md:30-56](), [bin/test-long.bat:1-42]()

## 2. Test Infrastructure

The LuaDec testing infrastructure consists of automated test scripts, test file directories, and specialized test cases designed to exercise all aspects of the decompiler.

```mermaid
graph TD
    subgraph "Test Script"
        A["test-long.bat"] -->|"Executes"| B["Function Tests"]
        A -->|"Executes"| C["Disassembly Tests"]
    end
    
    subgraph "Test Organization"
        D["test/ Directory"] -->|"Contains"| E["Source Lua Files"]
        F["test-compiled/ Directory"] -->|"Contains"| G["Compiled Lua Files"]
    end
    
    subgraph "Test Types"
        B -->|"Includes"| H["Full Function Comparison (-fc)"]
        B -->|"Includes"| I["No Subfunction Processing (-ns)"]
        B -->|"Includes"| J["Specific Function Testing (-f)"]
        C -->|"Includes"| K["Standard Disassembly"]
        C -->|"Includes"| L["Nested Function Disassembly"]
    end
    
    subgraph "Result Generation"
        H --> M["Summary Files"]
        H --> N["Error Logs"]
        C --> O["Disassembly Error Log"]
    end
```

The test infrastructure uses the following key components:

- **Test Directories**: Source files in `/test` and compiled bytecode in `/test-compiled`
- **Test Script**: `test-long.bat` automates the execution of all test types
- **Result Analysis**: Script `fun_check_count.lua` processes test summaries

Sources: [bin/test-long.bat:1-42]()

## 3. Function Comparison Testing

The function comparison test (`-fc` option) is the primary method for verifying decompilation accuracy. This test performs an instruction-by-instruction comparison between the original function and its decompiled version.

```mermaid
flowchart TD
    A["Original Lua Code"] -->|"Compile to Bytecode"| B["Original Bytecode"]
    B -->|"Decompile"| C["Decompiled Lua Code"]
    C -->|"Recompile"| D["Recompiled Bytecode"]
    
    B --> E["Instruction Comparison"]
    D --> E
    
    E -->|"Match"| F["Function Check Pass"]
    E -->|"Mismatch"| G["Function Check Fail"]
    
    G -->|"Records"| H["Differences:\n- Code Size\n- Instruction Count\n- Matching Instructions"]
```

The function comparison process works as follows:

1. The original Lua code is processed through LuaDec's decompiler
2. The resulting decompiled code is recompiled to bytecode
3. Both original and recompiled bytecode are compared instruction by instruction
4. Results are reported as either "pass" (exact match) or "fail" (with discrepancies noted)

Sample output from a function comparison test:
```
-- function check pass 0  
-- function check fail 0_0 : cannot compile  
-- function check fail 0_1 : different code size; sizecode org: 66, decompiled: 67, same: 47;
```

This output indicates that the main function (0) passed, a nested function (0_0) failed because it couldn't be compiled, and another nested function (0_1) had a size mismatch with 47 matching instructions.

Sources: [ReadMe.md:49-54](), [bin/test-long.bat:8-12]()

## 4. Test Execution Process

The test execution in LuaDec follows a structured process to verify functionality across different scenarios:

```mermaid
graph TD
    A["test-long.bat"] -->|"Executes 4 Test Types"| B["Standard Function Comparison"]
    A -->|"Executes 4 Test Types"| C["No Subfunction Processing"]
    A -->|"Executes 4 Test Types"| D["Specific Function Testing"]
    A -->|"Executes 4 Test Types"| E["Disassembly Testing"]
    
    subgraph "Test Files"
        F["Source Files\n(test/)"]
        G["Compiled Files\n(test-compiled/)"]
    end
    
    B --> F & G
    C --> F & G
    D --> F & G
    E --> F & G
    
    subgraph "Result Processing"
        H["fun_check_count.lua"] -->|"Processes"| I["Summary Files"]
    end
    
    B & C & D --> I
```

The execution process involves:

1. Running each test type against both source Lua files and compiled bytecode files
2. Generating summary files that capture "function check" results
3. Generating error logs with detailed information about test failures
4. Processing summaries to count pass/fail rates with `fun_check_count.lua`

The test script automatically deletes previous test outputs before generating new ones to ensure clean results.

Sources: [bin/test-long.bat:1-42]()

## 5. Testing with Nested Functions

Testing nested functions is a crucial aspect of LuaDec verification due to the complexity of handling function scopes and closure relationships.

The testing infrastructure provides several approaches for testing nested functions:

1. **Printing Nested Function Structure** (`-pn`): Displays the hierarchical structure of nested functions
   ```
   luadec -pn test.lua
   0
     0_0
       0_0_0
     0_1
   ```

2. **Testing Specific Functions** (`-f`): Targets tests at individual nested functions
   ```
   luadec -f 0_1 test.lua
   ```

3. **No Subfunction Processing** (`-ns`): Tests only the specified function without processing subfunctions
   ```
   luadec -ns -f 0_1 test.lua
   ```

The nested function testing validates LuaDec's ability to correctly handle lexical scoping, upvalues, and closure relationships in decompiled code.

Sources: [ReadMe.md:37-48](), [bin/test-long.bat:14-15]()

## 6. Opcode Coverage Testing

Complete opcode coverage is essential for ensuring LuaDec can properly handle all Lua instructions. The project includes specialized test files that exercise all opcodes for each supported Lua version.

```mermaid
graph LR
    subgraph "Opcode Test Files"
        A["allopcodes-5.1.lua"] -->|"Covers"| D["Lua 5.1 Opcodes"]
        B["allopcodes-5.2.lua"] -->|"Covers"| E["Lua 5.2 Opcodes"]
        C["allopcodes-5.3.lua"] -->|"Covers"| F["Lua 5.3 Opcodes"]
    end
    
    subgraph "Processing"
        G["gen-allopcodes-h.cmd"] -->|"Generates"| H["Header Files for Testing"]
    end
    
    A & B & C -->|"Used By"| G
    
    subgraph "Test Approach"
        I["Direct Decompilation"] -->|"Tests"| J["Opcode Handling"]
        K["Function Comparison"] -->|"Verifies"| L["Functional Equivalence"]
    end
```

The opcode coverage files include:

1. **[bin/allopcodes-5.1.lua]()**:
   - Covers Lua 5.1-specific opcodes: GETUPVAL, GETGLOBAL, etc.
   - Contains 37 lines targeting all Lua 5.1 instructions

2. **[bin/allopcodes-5.2.lua]()**:
   - Covers Lua 5.2-specific opcodes and changed behavior
   - Contains 54 lines with additional test cases for 5.2 features

3. **[bin/allopcodes-5.3.lua]()**:
   - Covers Lua 5.3-specific opcodes: IDIV, BAND, BOR, etc.
   - Contains extended testing for bitwise operations and numeric types

Each test file meticulously exercises every opcode supported by its respective Lua version, ensuring complete instruction coverage. A script (`gen-allopcodes-h.cmd`) converts these test files into header files used in the testing process.

Sources: [bin/allopcodes-5.1.lua:1-38](), [bin/allopcodes-5.2.lua:1-54](), [bin/allopcodes-5.3.lua:1-55](), [luadec/gen-allopcodes-h.cmd:1-13]()

## 7. Test Result Analysis

Test results are captured in several output files that provide different levels of information for analysis:

| File Type | Purpose | Content |
|-----------|---------|---------|
| Summary files | Quick overview of test results | Function check pass/fail status |
| Error logs | Detailed error information | Compilation errors and warnings |
| Disassembly error logs | Bytecode analysis issues | Problems during disassembly |

The result files follow a naming convention:
- `test_fc_summary.txt`: Standard function comparison summary
- `test_fc_error.txt`: Standard function comparison errors
- `test_fc_ns_summary.txt`: No-subfunction mode summary
- `test_fc_f_summary.txt`: Specific function testing summary
- `test_dis_error.txt`: Disassembly test errors

A helper script (`fun_check_count.lua`) analyzes the summary files to provide statistics on test pass/fail rates, facilitating quick evaluation of test results.

Sources: [bin/test-long.bat:3-6](), [bin/test-long.bat:38-41]()

## 8. Troubleshooting Failed Tests

When tests fail, LuaDec provides detailed diagnostics to help identify the root cause. Common failure patterns and their interpretations include:

1. **"cannot compile"**: Indicates the decompiled code couldn't be recompiled, often due to syntax errors in the decompiled output

2. **"different code size"**: Shows a mismatch between original and recompiled bytecode size, with details on how many instructions matched:
   ```
   different code size; sizecode org: 66, decompiled: 67, same: 47
   ```

3. **Disassembly errors**: Indicate problems in the bytecode parsing or instruction decoding process

When investigating test failures, developers should:

1. Examine the specific function that failed using the `-f` option
2. Check the disassembly of both original and decompiled versions
3. Look for differences in control flow or register usage
4. Review the error logs for compilation errors

The combination of different test types (standard, no-subfunction, specific function) helps isolate where problems occur in the decompilation process.

Sources: [ReadMe.md:49-57](), [bin/test-long.bat:20-35]()

## 9. Adding New Tests

To extend the test suite with new test cases, developers should follow these guidelines:

1. Place new Lua source files in the `/test` directory
2. Consider adding compiled versions in the `/test-compiled` directory
3. Ensure tests focus on specific decompilation challenges:
   - Complex control structures
   - Nested functions with closures
   - Edge cases in opcode handling
   - Version-specific Lua features

New tests should ideally be accompanied by documentation explaining what aspect of decompilation they're designed to verify. The test-long.bat script will automatically include new test files in its execution.

For version-specific tests, consider extending the relevant allopcodes file to include new opcodes or language features.

Sources: [bin/test-long.bat:8-25]()

---

