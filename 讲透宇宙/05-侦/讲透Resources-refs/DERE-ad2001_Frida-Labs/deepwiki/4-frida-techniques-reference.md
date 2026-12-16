<!-- source: DeepWiki mcp.deepwiki.com · repo DERE-ad2001/Frida-Labs · page 4 Frida Techniques Reference · fetched 2026-11-16 -->

# Frida Techniques Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document serves as a comprehensive technical reference for the Frida instrumentation techniques demonstrated throughout the Frida-Labs challenges. For information about specific challenge solutions, see [Challenge Solutions](#3).

## Purpose and Scope

This reference guide catalogs all Frida techniques covered in the challenges, from basic Java method hooking to advanced native code instrumentation. Each section documents the relevant JavaScript APIs, usage patterns, and practical applications within Android application analysis.

```mermaid
flowchart TD
    root["Frida Techniques"]
    java["Java Instrumentation Techniques"]
    native["Native Instrumentation Techniques"]
    
    root --> java
    root --> native
    
    java --> j1["Method Hooking"]
    java --> j2["Static Method Calling"]
    java --> j3["Variable Modification"]
    java --> j4["Class Instantiation"]
    java --> j5["Method Invocation"]
    java --> j6["Object Arguments"]
    java --> j7["Constructor Hooking"]
    
    native --> n1["Native Function Hooking"]
    native --> n2["Return Value Modification"]
    native --> n3["Native Function Calling"]
    native --> n4["Instruction Patching"]
    
    j1 -.-> c1["Challenge 0x1"]
    j2 -.-> c2["Challenge 0x2"]
    j3 -.-> c3["Challenge 0x3"]
    j4 -.-> c4["Challenge 0x4"]
    j5 -.-> c5["Challenge 0x5"]
    j6 -.-> c6["Challenge 0x6"]
    j7 -.-> c7["Challenge 0x7"]
    
    n1 -.-> c8["Challenge 0x8"]
    n2 -.-> c9["Challenge 0x9"]
    n3 -.-> c10["Challenge 0xA"]
    n4 -.-> c11["Challenge 0xB"]
```

Sources: [README.md:13-23]()

## Frida Architecture Overview

The following diagram illustrates how Frida interacts with Android applications, demonstrating the communication path from instrumentation scripts to application code:

```mermaid
flowchart LR
    script["Frida JavaScript Script"] --> client["Frida Client"]
    client <--> server["Frida Server on Device"]
    server --> process["Target Android Process"]
    
    subgraph "Target Application Runtime"
        process --> jvm["Java Virtual Machine"]
        process --> native["Native Libraries"]
        
        jvm --> javaclasses["Java Classes"]
        jvm --> javainstances["Java Objects"]
        jvm --> javamethods["Java Methods"]
        
        native --> nativefunctions["Native Functions"]
        native --> nativememory["Memory Regions"]
    end
    
    script -..-> jmhook["Java Method Hooks"]
    script -..-> jobjmanip["Java Object Manipulation"]
    script -..-> nhook["Native Function Hooks"]
    script -..-> ninst["Native Instruction Patching"]
    
    jmhook --> javamethods
    jobjmanip --> javainstances
    nhook --> nativefunctions
    ninst --> nativememory
```

Sources: [README.md:1-10]()

## Java Instrumentation Techniques

This section documents Frida techniques for instrumenting Java code in Android applications, organized by increasing complexity.

### Method Hooking

Method hooking intercepts calls to Java methods to inspect parameters, modify behavior, or change return values.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    
    // Hook instance method
    TargetClass.methodName.implementation = function(arg1, arg2) {
        console.log("Method called with arguments:", arg1, arg2);
        
        // Call original method or modify behavior
        var result = this.methodName(arg1, arg2);
        
        // Modify return value
        return result;
    };
});
```

**Applicable challenges:** Challenge 0x1

Sources: [README.md:13]()

### Calling Static Methods

This technique allows invoking static methods directly from your Frida script.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    
    // Call static method
    var result = TargetClass.staticMethodName();
    console.log("Static method result:", result);
});
```

**Applicable challenges:** Challenge 0x2

Sources: [README.md:14]()

### Changing Variable Values

This technique allows modifying Java variables (instance fields, static fields, or local variables) during runtime.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    
    // Modify static field
    TargetClass.staticFieldName.value = newValue;
    
    // Modify instance field within method hook
    TargetClass.methodName.implementation = function() {
        this.instanceFieldName.value = newValue;
        return this.methodName();
    };
});
```

**Applicable challenges:** Challenge 0x3

Sources: [README.md:15]()

### Creating Class Instances

This technique demonstrates how to instantiate Java classes from Frida JavaScript.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    
    // Create new instance using default constructor
    var instance = TargetClass.$new();
    
    // Create new instance using parameterized constructor
    var parametrizedInstance = TargetClass.$new(param1, param2);
    
    // Use the instance
    var result = instance.someMethod();
});
```

**Applicable challenges:** Challenge 0x4

Sources: [README.md:16]()

### Method Invocation on Existing Instances

This technique demonstrates how to find existing Java objects in memory and invoke their methods.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    // Find all instances of a class
    Java.choose("com.example.package.ClassName", {
        onMatch: function(instance) {
            // Called for each instance found
            console.log("Found instance:", instance);
            
            // Call method on the instance
            var result = instance.methodName();
            console.log("Method result:", result);
            
            // You can return true to stop searching
            return false;
        },
        onComplete: function() {
            console.log("Instance search completed");
        }
    });
});
```

**Applicable challenges:** Challenge 0x5

Sources: [README.md:17]()

### Handling Object Arguments

This technique demonstrates how to create complex objects and pass them as arguments to methods.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    var ArgumentClass = Java.use("com.example.package.ArgumentClassName");
    
    // Create the object to use as argument
    var argObject = ArgumentClass.$new();
    
    // Configure object properties if needed
    argObject.someProperty.value = someValue;
    
    // Call method with object argument
    var result = TargetClass.methodName(argObject);
});
```

**Applicable challenges:** Challenge 0x6

Sources: [README.md:18]()

### Constructor Hooking

This technique demonstrates how to intercept object creation by hooking constructors.

**Key API usage pattern:**
```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.package.ClassName");
    
    // Hook default constructor
    TargetClass.$init.implementation = function() {
        console.log("Constructor called");
        
        // Call original constructor
        this.$init();
    };
    
    // Hook parameterized constructor
    TargetClass.$init.overload('int', 'java.lang.String').implementation = function(num, str) {
        console.log("Constructor called with:", num, str);
        
        // Call original constructor or modify parameters
        this.$init(num, str);
    };
});
```

**Applicable challenges:** Challenge 0x7

Sources: [README.md:19]()

## Native Instrumentation Techniques

This section documents Frida techniques for instrumenting native code (C/C++) in Android applications.

### Native Function Hooking

This technique demonstrates how to intercept calls to native functions.

**Key API usage pattern:**
```javascript
// Find the address of the target function
var targetFunction = Module.findExportByName("libnative-lib.so", "functionName");

// Hook the function
Interceptor.attach(targetFunction, {
    onEnter: function(args) {
        // Called when entering the function
        console.log("Function called with first argument:", args[0]);
        
        // Store state for onLeave if needed
        this.arg0 = args[0];
    },
    onLeave: function(retval) {
        // Called when the function returns
        console.log("Function returned:", retval);
    }
});
```

**Applicable challenges:** Challenge 0x8

Sources: [README.md:20]()

### Changing Native Return Values

This technique demonstrates how to modify the return values of native functions.

**Key API usage pattern:**
```javascript
var targetFunction = Module.findExportByName("libnative-lib.so", "functionName");

Interceptor.attach(targetFunction, {
    onLeave: function(retval) {
        console.log("Original return value:", retval);
        
        // Replace the return value
        retval.replace(newValue);
    }
});
```

**Applicable challenges:** Challenge 0x9

Sources: [README.md:21]()

### Calling Native Functions

This technique demonstrates how to directly call native functions from Frida JavaScript.

**Key API usage pattern:**
```javascript
// Find the address of the target function
var functionAddress = Module.findExportByName("libnative-lib.so", "functionName");

// Create a NativeFunction wrapper
var targetFunction = new NativeFunction(
    functionAddress,
    'returnType',  // 'void', 'int', 'pointer', etc.
    ['argType1', 'argType2']  // Argument types array
);

// Call the function
var result = targetFunction(arg1, arg2);
console.log("Function result:", result);
```

**Applicable challenges:** Challenge 0xA

Sources: [README.md:22]()

### Instruction Patching

This technique demonstrates how to modify native code at the assembly level using Frida's memory patching capabilities.

**Key API usage pattern:**
```javascript
// Get the base address of the module
var baseAddress = Module.findBaseAddress("libnative-lib.so");

// Calculate the target address to patch
var targetAddress = baseAddress.add(offset);

// Patch the code
Memory.patchCode(targetAddress, size, function(code) {
    var writer = null;
    
    // Choose appropriate writer based on architecture
    if (Process.arch === "arm64") {
        writer = new Arm64Writer(code);
        writer.putInstruction(/* ARM64 instruction */);
    } else if (Process.arch === "x64") {
        writer = new X86Writer(code);
        writer.putInstruction(/* x86 instruction */);
    }
    
    writer.flush();
});
```

**Applicable challenges:** Challenge 0xB

Sources: [README.md:23]()

## Common Frida API Reference

The following table provides a quick reference for the most frequently used Frida APIs in the challenges:

| API | Description | Example Usage |
|-----|-------------|--------------|
| `Java.perform()` | Execute code in Java context | `Java.perform(function() { /* Java operations */ });` |
| `Java.use()` | Create JavaScript wrapper for Java class | `var MyClass = Java.use("com.example.MyClass");` |
| `Java.choose()` | Find instances of a class in memory | `Java.choose("com.example.MyClass", { onMatch: function(instance) { } });` |
| `Class.$new()` | Create a new instance of a Java class | `var instance = MyClass.$new();` |
| `Interceptor.attach()` | Hook native functions | `Interceptor.attach(address, { onEnter: function(args) { } });` |
| `Module.findExportByName()` | Find address of exported function | `var addr = Module.findExportByName("libname.so", "funcName");` |
| `NativeFunction` | Create callable function wrapper | `var func = new NativeFunction(addr, 'int', ['pointer']);` |
| `Memory.patchCode()` | Modify machine code | `Memory.patchCode(addr, size, function(code) { });` |

Sources: [README.md:25-28]()

## Frida Instrumentation Workflow

This diagram illustrates the typical workflow for using Frida in Android application analysis, showing how different techniques are applied depending on the target code:

```mermaid
flowchart TD
    start["Start Analysis"] --> identify["Identify Target Components"]
    identify --> decidetype{"Java or Native?"}
    
    decidetype -->|"Java"| javaanalysis["Java Analysis"]
    decidetype -->|"Native"| nativeanalysis["Native Analysis"]
    
    javaanalysis --> javaclass["Identify Target Class"]
    javaclass --> javadecide{"What to manipulate?"}
    
    javadecide -->|"Method Behavior"| hookmethods["Hook Methods"]
    javadecide -->|"Object State"| modifyfields["Modify Fields"]
    javadecide -->|"Object Creation"| hookconstructors["Hook Constructors"]
    javadecide -->|"Call Methods"| callmethods["Call Methods"]
    
    nativeanalysis --> findlib["Identify Native Library"]
    findlib --> findfunc["Find Target Functions"]
    findfunc --> nativedecide{"What to manipulate?"}
    
    nativedecide -->|"Function Behavior"| hookfunc["Hook Function"]
    nativedecide -->|"Return Values"| modifyret["Modify Return Value"]
    nativedecide -->|"Call Function"| callfunc["Call Native Function"]
    nativedecide -->|"Machine Code"| patchcode["Patch Instructions"]
    
    hookmethods --> deploy["Deploy Frida Script"]
    modifyfields --> deploy
    hookconstructors --> deploy
    callmethods --> deploy
    
    hookfunc --> deploy
    modifyret --> deploy
    callfunc --> deploy
    patchcode --> deploy
    
    deploy --> test["Test & Observe Results"]
    test --> refine["Refine Script"]
    refine --> test
```

Sources: [README.md:4-10]()

## Related Resources

For further exploration of Frida techniques beyond those covered in the challenges, refer to:

- [Advanced Frida Usage](https://learnfrida.info/advanced_usage/)
- [Frida Code Share](https://codeshare.frida.re/)

For details on specific challenge solutions, refer to:
- [Basic Frida Techniques](#2.1)
- [Java Object Manipulation](#2.2)
- [Native Code Instrumentation](#2.3)

Sources: [README.md:25-28]()

---

