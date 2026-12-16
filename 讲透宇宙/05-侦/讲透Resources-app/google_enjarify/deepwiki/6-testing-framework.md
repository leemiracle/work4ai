<!-- source: DeepWiki mcp.deepwiki.com · repo google/enjarify · page 6 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enjarify/hashtests.py](enjarify/hashtests.py)
- [enjarify/runtests.py](enjarify/runtests.py)
- [tests/test6/classes.dex](tests/test6/classes.dex)
- [tests/test6/expected.txt](tests/test6/expected.txt)
- [tests/test6/patch.py](tests/test6/patch.py)
- [tests/test6/smali/a/a.smali](tests/test6/smali/a/a.smali)

</details>



This document describes the testing infrastructure used to verify Enjarify's functionality. The testing framework consists of two main components: hash-based testing and functional testing, which work together to ensure the correctness and consistency of the DEX to JAR translation process.

For detailed information about specific test implementations, see [Hash-based Testing](#6.1) and [Functional Testing](#6.2).

## Overview of the Testing Approach

Enjarify employs a two-pronged testing strategy:

1. **Hash-based regression testing**: Ensures that changes to the codebase don't unexpectedly alter the output of the translation process.
2. **Functional testing**: Verifies that the translated Java bytecode behaves as expected when executed.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction LR
        
        subgraph "Hash-based Testing"
            hashtests["hashtests.py
            SHA-256 hash verification"]
        end
        
        subgraph "Functional Testing"
            runtests["runtests.py
            Execution-based verification"]
            testcases["Test Cases (test1-7)
            DEX files with expected outputs"]
            stubs["Stub Files
            Supporting classes"]
        end
        
        hashtests --> testcases
        runtests --> testcases
        runtests --> stubs
    end
    
    subgraph "Core System"
        main["main.py
        Translation entry point"]
        options["options.py
        Translation options"]
    end
    
    hashtests --> main
    hashtests --> options
    runtests --> main
    runtests --> options
```

Sources: [enjarify/hashtests.py:15-38](), [enjarify/runtests.py:15-46]()

## Hash-based Testing

The hash-based testing system verifies that the translation process produces consistent output across code changes. This is implemented in `hashtests.py`, which:

1. Processes a set of test DEX files
2. Translates each file with various optimization option combinations
3. Computes SHA-256 hashes of the resulting class files
4. Aggregates these hashes into a final hash value

This approach allows developers to quickly detect if changes to the codebase affect the translation output, even in subtle ways.

```mermaid
flowchart TD
    start([Start]) --> loadTests["Load test DEX files"]
    loadTests --> loopTests{"For each test case"}
    
    loopTests --> loopOptions{"For each option combination (256 combinations)"}
    loopOptions --> translate["Translate DEX with current options"]
    translate --> hashClasses["Hash each generated class file"]
    hashClasses --> aggregateHash["Aggregate into running hash"]
    aggregateHash --> loopOptions
    
    loopOptions --> |"All options tested"| loopTests
    loopTests --> |"All tests processed"| finalHash["Compute final hash"]
    finalHash --> end([End])
```

Sources: [enjarify/hashtests.py:20-38]()

### Test Option Combinations

The hash-based testing system tests all possible combinations of optimization options (2^8 = 256 combinations) for each test case:

```python
for bits in range(256):
    opts = options.Options(*[bool(bits & (1 << b)) for b in range(8)])
    classes, errors = translate(rawdex, opts=opts, allowErrors=False)
```

This ensures that all optimization paths are tested and remain consistent across code changes.

Sources: [enjarify/hashtests.py:29-31]()

## Functional Testing

The functional testing system verifies that the translated Java bytecode behaves correctly when executed. This is implemented in `runtests.py`, which:

1. Translates test DEX files to JAR files
2. Executes the resulting JAR files with the Java VM
3. Compares the output with expected results

This approach ensures that the translation preserves the semantics of the original Dalvik bytecode.

```mermaid
sequenceDiagram
    participant RT as "runtests.py"
    participant Main as "main.py"
    participant JVM as "Java VM"
    participant Files as "Test Files"
    
    RT->>Files: Read test DEX file
    RT->>Files: Load stub files
    RT->>Main: Call translate()
    Main-->>RT: Return translated classes
    RT->>RT: Combine with stub files
    RT->>RT: Write to JAR file
    RT->>JVM: Execute JAR file
    JVM-->>RT: Return execution output
    RT->>Files: Read expected output
    RT->>RT: Compare actual vs expected
```

Sources: [enjarify/runtests.py:26-39]()

### Test Execution Process

The functional testing process executes each test case with different optimization option sets:

```python
for opts in [options.NONE, options.PRETTY, options.ALL]:
    for i in range(1, 7):
        executeTest('test{}'.format(i), opts)
```

This ensures that the translation works correctly with different optimization levels.

Sources: [enjarify/runtests.py:42-45]()

## Test Cases

Enjarify includes several test cases (test1 through test7) that exercise different aspects of the translation process. Each test case consists of:

1. A DEX file containing Dalvik bytecode
2. An expected output file containing the expected execution results

```mermaid
classDiagram
    class TestCase {
        +classes.dex: DEX file
        +expected.txt: Expected output
        +smali/: Source files
        +patch.py: Test generation helper
    }
    
    class TestRunner {
        +executeTest(name, opts)
        +compareOutput(actual, expected)
    }
    
    class HashTester {
        +testAllCombinations()
        +computeHash(classes)
    }
    
    TestCase <-- TestRunner: uses
    TestCase <-- HashTester: uses
```

Sources: [enjarify/runtests.py:26-39](), [enjarify/hashtests.py:23-35](), [tests/test6/classes.dex:1-47](), [tests/test6/expected.txt:1-48]()

### Test Case Example: Test6

Test6 is a complex test case that exercises various aspects of the translation process, including:

- Unicode handling with various character sets
- Virtual class handling
- Class constants and type references
- Control flow and exception handling

The test includes a DEX file with specially crafted content and a patch script that generates test data with various Unicode character ranges.

Sources: [tests/test6/classes.dex:1-47](), [tests/test6/patch.py:14-132](), [tests/test6/smali/a/a.smali:14-186]()

## Stub Files

The functional testing system uses stub files to provide supporting classes needed for test execution. These stubs are packaged with the test cases and included in the generated JAR files:

```python
def getStubs():
    with zipfile.ZipFile('tests/stubs/stubs.zip', 'r') as stubs:
        for name in stubs.namelist():
            yield (name, stubs.read(name))
STUB_FILES = dict(getStubs())
```

The stubs are combined with the translated classes before execution:

```python
classes.update(STUB_FILES)
writeToJar('out.jar', classes)
```

Sources: [enjarify/runtests.py:20-33]()

## Integration with the Translation System

Both testing systems integrate with Enjarify's core translation process through the `main.py` module:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        hashtests["hashtests.py"]
        runtests["runtests.py"]
    end
    
    subgraph "Core Translation"
        main["main.py"]
        translate["translate()"]
        options["options.Options"]
    end
    
    hashtests --> |"calls"| translate
    hashtests --> |"uses"| options
    runtests --> |"calls"| translate
    runtests --> |"uses"| options
    translate --> |"part of"| main
```

Both testing systems use the same translation function and option system as the main application, ensuring that the tests accurately reflect the behavior of the actual translation process.

Sources: [enjarify/hashtests.py:17-18](), [enjarify/runtests.py:17-18]()

## Test Execution Environment

The functional tests are executed in a controlled Java environment with specific parameters:

```python
result = subprocess.check_output("java -Xss515m -jar out.jar a.a".split(),
    stderr=subprocess.STDOUT,
    universal_newlines=True)
```

The large stack size (`-Xss515m`) ensures that complex test cases can execute without stack overflow errors.

Sources: [enjarify/runtests.py:35-37]()

## Summary

Enjarify's testing framework provides comprehensive verification of the translation process through:

1. **Hash-based testing**: Ensures consistency across code changes by verifying that the translation output remains the same.
2. **Functional testing**: Ensures correctness by executing the translated code and verifying its behavior.

Together, these testing approaches help maintain the reliability and correctness of the Enjarify translation system.

---

