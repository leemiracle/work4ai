<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 6 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smalivm/src/main/java/org/cf/smalivm/opcode/CmpOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/CmpOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/UnaryMathOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/UnaryMathOp.java)
- [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java](smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java)
- [smalivm/src/test/resources/smali/ops/invoke_direct_test.smali](smalivm/src/test/resources/smali/ops/invoke_direct_test.smali)
- [smalivm/src/test/resources/smali/ops/invoke_static_test.smali](smalivm/src/test/resources/smali/ops/invoke_static_test.smali)

</details>



## Purpose and Scope

The Testing Framework in Simplify provides a structured approach for verifying the correctness of SmaliVM's execution of Dalvik bytecode operations. This framework enables developers to test how the virtual machine handles various bytecode instructions, manages state, processes exceptions, and evaluates side effects. This document explains the core components, design patterns, and utilities that make up the testing infrastructure.

This page focuses specifically on the testing mechanisms for SmaliVM. For information about SmaliVM's core functionality, refer to [SmaliVM Core](#2).

## Core Testing Components

The testing system is built around several key components that work together to facilitate comprehensive testing of the virtual machine.

```mermaid
graph TD
    subgraph "Testing Framework Core"
        VMTester["VMTester"]
        VMState["VMState"]
        ExecutionGraph["ExecutionGraph"]
    end
    
    subgraph "Test Categories"
        OpcodeTests["Opcode Tests"]
        SideEffectTests["Side Effect Tests"]
        ExceptionTests["Exception Tests"]
    end
    
    subgraph "Test Resources"
        SmaliFiles["Smali Test Files"]
    end
    
    VMTester --> |"spawns"| VirtualMachine["VirtualMachine"]
    VMTester --> |"uses"| VMState
    VMTester --> |"analyzes"| ExecutionGraph
    
    OpcodeTests --> |"use"| VMTester
    SideEffectTests --> |"use"| VMTester
    ExceptionTests --> |"use"| VMTester
    
    VMTester --> |"executes methods in"| SmaliFiles
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:1-557](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:1-342](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:1-136]()

### VMTester

The `VMTester` class is the central utility for testing SmaliVM. It provides methods to:

1. Create virtual machine instances for testing
2. Execute specific methods in the virtual environment
3. Compare execution results against expected states
4. Verify execution paths and register values

Key methods include:

| Method | Description |
|--------|-------------|
| `spawnVM()` | Creates a new virtual machine instance configured for testing |
| `execute(className, methodName)` | Executes the specified method and returns an execution graph |
| `test(className, methodName, initialState, expectedState)` | Tests method execution against expected VM state |
| `testVisitation(graph, expectedAddresses)` | Verifies that execution visited the expected instruction addresses |
| `testState(graph, expectedState)` | Verifies VM state after execution against expectations |

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:9-10](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:10-11]()

### VMState

The `VMState` class represents the state of the virtual machine at a point in time, capturing:

- Register values and types
- Field values and types

It's used to:
- Set up the initial state before execution
- Define expected state after execution
- Compare actual results against expectations

```mermaid
classDiagram
    class VMState {
        +setRegisters(register, value, type)
        +setFields(className, fieldDescriptor, value)
        +compareWith(otherState)
    }
    
    class HeapItem {
        -value: Object
        -type: String
        +getValue()
        +getType()
        +isUnknown()
    }
    
    VMState --> "many" HeapItem: contains
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:7-8](), [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:31-33]()

### ExecutionGraph

The `ExecutionGraph` represents the execution path(s) of a method, containing nodes for each instruction and tracking state changes:

- Captures all possible execution paths
- Records register values at each instruction
- Tracks exceptions thrown during execution
- Provides methods to analyze execution results

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:11](), [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:42-44]()

## Test Structure and Design Patterns

Tests in the Simplify framework follow consistent patterns to ensure thorough verification of VM behavior.

```mermaid
flowchart TD
    A["Setup Initial VMState"] --> B["Set initial registers/fields"]
    B --> C["Define Expected VMState"]
    C --> D["Set expected registers/fields"]
    D --> E["Execute Method with VMTester"]
    E --> F["Verify Results"]
    F --> G["Success: Continues to next test"]
    F --> H["Failure: Test error with explanation"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:36-45](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:36-44]()

### Typical Test Structure

Most tests follow this structure:

```java
// 1. Set up initial state
VMState initial = new VMState();
initial.setRegisters(0, someValue, "SomeType");

// 2. Define expected state
VMState expected = new VMState();
expected.setRegisters(0, expectedValue, "SomeType");

// 3. Run the test
VMTester.test(className, "methodName()V", initial, expected);
```

This pattern enables clear verification of how register values and types change during method execution.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java:37-42](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:69-75]()

## Testing VM Execution

The framework provides robust mechanisms for testing various aspects of VM execution.

### Testing Method Execution and Register Values

To test how a method affects register values:

```java
// Example: Testing integer addition
initial.setRegisters(0, -3, "I", 1, 7, "I");
expected.setRegisters(0, 4, "I"); // -3 + 7 = 4

VMTester.test(CLASS_NAME, "addInt()V", initial, expected);
```

This verifies that after executing `addInt()`, register 0 contains the value 4 of type `I` (integer).

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java:252-257]()

### Testing Field Access and Modification

To test field operations:

```java
// Example: Testing static field access
initial.setFields(CLASS_NAME, "myInt:I", 0x42);
expected.setRegisters(0, 0x42, "I");

VMTester.test(CLASS_NAME, "getStaticInt()V", initial, expected);
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java:114-119]()

### Testing Execution Paths

To verify that execution follows expected paths:

```java
// Execute method
ExecutionGraph graph = VMTester.execute(CLASS_NAME, methodName, initial);

// Verify which instruction addresses were visited
int[] expectedAddresses = new int[] { 0, 2, 5 };
VMTester.testVisitation(graph, expectedAddresses);
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:289-290]()

## Testing Exceptions

The framework supports thorough testing of exception handling in the VM.

```mermaid
flowchart TD
    A["Setup VMState with inputs\nthat will cause exception"] --> B["Execute method"]
    B --> C["Verify exception type\nand message"]
    B --> D["Verify execution path\ndidn't continue past exception"]
    B --> E["Verify registers were\nnot modified"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:29-40](), [smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java:77-89]()

### Exception Testing Pattern

A common pattern for exception testing:

```java
// Execute method expected to throw exception
ExecutionGraph graph = VMTester.execute(CLASS_NAME, methodDescriptor, initial);

// Verify exception type and value in register 0
HeapItem item = graph.getTerminatingRegisterConsensus(0);
assertEquals(exceptionClass, item.getValue().getClass());
assertEquals(ClassNameUtils.toInternal(exceptionClass), item.getType());

// Verify execution didn't continue past the exception
assertFalse(graph.wasAddressReached(nextInstructionAddress));

// Verify no registers were modified
MethodState mState = graph.getNodePile(0).get(0).getContext().getMethodState();
assertEquals(0, mState.getRegistersAssigned().length);
```

This pattern ensures that exceptions are properly generated, contain the expected message, and don't allow execution to continue improperly.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:284-285](), [smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java:62-66]()

## Testing Side Effects

The framework provides mechanisms to test method side effects - modifications that persist outside the method's scope.

```mermaid
graph TD
    A["Execute method"] --> B["Analyze ExecutionGraph"]
    B --> C["Check side effect level"]
    C --> D["None: No persistent changes"]
    C --> E["Weak: Changes to class fields"]
    C --> F["Strong: External system changes\n(IO, network, etc)"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:24-29]()

### Side Effect Testing

Side effects are tested by executing a method and checking its impact:

```java
String methodName = "invokeWhitelistedMethods()V";
ExecutionGraph graph = vm.execute(CLASS_NAME, methodName);

assertEquals(SideEffect.Level.NONE, graph.getHighestSideEffectLevel());
```

Side effects are categorized into different levels:
- `NONE`: Method has no persistent side effects
- `WEAK`: Method modifies class member fields
- `STRONG`: Method affects external systems (files, networks, etc.)

Sources: [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:63-69](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:72-77](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:55-61]()

## Test Resources

The framework relies on Smali test files that contain bytecode for testing different VM operations.

### Smali Test Files

These files contain Dalvik bytecode assembly that test methods manipulate and execute:

- `invoke_static_test.smali`: Methods for testing static method invocation
- `invoke_direct_test.smali`: Methods for testing direct method invocation
- Many other files for specific operation testing

These files define the methods that tests execute and provide the actual bytecode instructions to test.

Sources: [smalivm/src/test/resources/smali/ops/invoke_static_test.smali:1-342](), [smalivm/src/test/resources/smali/ops/invoke_direct_test.smali:1-27]()

## Writing New Tests

To write new tests for SmaliVM operations, follow these steps:

1. Create a Smali file with the method(s) you want to test
2. Create a Java test class that uses VMTester
3. Set up initial state with expected inputs
4. Define expected state after execution 
5. Use VMTester to execute the method and verify results

```mermaid
flowchart LR
    A["Create Smali\nTest File"] --> B["Define method in\nSmali bytecode"]
    B --> C["Create Java\nTest Class"]
    C --> D["Setup VMState with\ninputs and expectations"]
    D --> E["Use VMTester to\nrun and verify"]
```

For testing a new opcode or feature, follow the pattern demonstrated in existing test classes like `InvokeOpTest`, `APutOpTest`, etc.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:24-58](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:69-75]()

---

