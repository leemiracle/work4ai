# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

Frida-Labs is a comprehensive learning resource designed to teach dynamic instrumentation of Android applications using the Frida toolkit. This repository provides a structured series of increasingly complex challenges that guide users from basic Frida concepts to advanced native code manipulation techniques. Unlike traditional capture-the-flag (CTF) exercises, these challenges prioritize learning Frida's capabilities and practical usage over puzzle-solving.

This overview introduces the repository's structure, learning progression, and technical scope. For detailed information about Frida itself, see [What is Frida?](#1.1). For more details on the repository organization, see [Repository Structure](#1.2).

Sources: [README.md:4-8]()

## Repository Concept

Frida-Labs takes a hands-on approach to learning Frida through 11 progressive challenges, each focusing on specific Frida techniques. While the challenges contain flags (hidden success tokens), the primary educational value comes from mastering various Frida APIs and understanding how to dynamically instrument Android applications.

The repository is designed for:
- Complete beginners to Frida wanting to learn from scratch
- Intermediate users seeking to expand their knowledge
- Security researchers wanting to practice Android app instrumentation
- Developers interested in dynamic analysis techniques

Users are encouraged to explore multiple solutions for each challenge to gain deeper insights into Frida's capabilities.

Sources: [README.md:4-10]()

## Challenge Progression

The challenges follow a deliberate learning path from basic to advanced techniques:

```mermaid
flowchart LR
    subgraph "Basic Java Hooking"
        C1["Challenge 0x1
        Frida Setup
        Method Hooking"]
        C2["Challenge 0x2
        Static Method
        Calling"]
        C3["Challenge 0x3
        Variable Value
        Modification"]
    end
    
    subgraph "Java Object Manipulation"
        C4["Challenge 0x4
        Class Instance
        Creation"]
        C5["Challenge 0x5
        Existing Instance
        Method Invocation"]
        C6["Challenge 0x6
        Object Argument
        Handling"]
        C7["Challenge 0x7
        Constructor
        Hooking"]
    end
    
    subgraph "Native Instrumentation"
        C8["Challenge 0x8
        Native Hooking
        Basics"]
        C9["Challenge 0x9
        Native Return Value
        Manipulation"]
        C10["Challenge 0xA
        Native Function
        Calling"]
        C11["Challenge 0xB
        Instruction
        Patching"]
    end
    
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10 --> C11
```

This progression strategically builds skills upon previous knowledge, ensuring a smooth learning curve from basic Java method hooking to advanced native code manipulation.

Sources: [README.md:12-23]()

## Frida-Labs Technical Architecture

The following diagram illustrates how Frida-Labs challenges connect to specific Frida APIs and technical capabilities:

```mermaid
graph TD
    subgraph "Frida-Labs Challenge Series"
        ChallengeSet["Frida-Labs Challenge APKs"]
    end
    
    subgraph "Frida Technical Stack"
        JS["JavaScript API"]
        Java["Java Instrumentation"]
        Native["Native Instrumentation"]
        
        JS --> Java
        JS --> Native
    end
    
    subgraph "Java Instrumentation APIs"
        JavaHook["Java.perform()"]
        JavaUse["Java.use()"]
        JavaFind["Java.choose()"]
        JavaCall["$new() and method calls"]
        JavaConstructor["$init overrides"]
        
        JavaHook --> JavaUse
        JavaUse --> JavaCall
        JavaUse --> JavaConstructor
        JavaHook --> JavaFind
    end
    
    subgraph "Native Instrumentation APIs"
        NativeHook["Interceptor.attach()"]
        NativeAddr["Module.findExportByName()"]
        NativeCall["NativeFunction()"]
        NativeMemory["Memory.patchCode()"]
        NativeWriter["ARM64Writer/X86Writer"]
        
        NativeHook --> NativeAddr
        NativeAddr --> NativeCall
        NativeMemory --> NativeWriter
    end
    
    ChallengeSet --> JS
    
    C1["Challenge 0x1-0x3"] --> JavaHook
    C2["Challenge 0x4-0x7"] --> JavaUse
    C2 --> JavaFind
    C2 --> JavaCall
    C2 --> JavaConstructor
    C3["Challenge 0x8-0xB"] --> NativeHook
    C3 --> NativeAddr
    C3 --> NativeCall
    C3 --> NativeMemory
    C3 --> NativeWriter
```

The diagram shows how each challenge group maps to specific Frida APIs and capabilities, illustrating the technical progression from Java to native instrumentation.

Sources: [README.md:12-23]()

## Challenge Implementation Architecture

The following diagram illustrates how the Frida instrumentation process works across the challenge series:

```mermaid
flowchart TD
    User["User/Researcher"] -- "1. Writes" --> FridaScript["Frida JavaScript\nSolution Script"]
    
    FridaScript -- "2. Injected via" --> FridaClient["Frida Client\n(frida-cli/frida-tools)"]
    
    FridaClient -- "3. Communicates with" --> FridaServer["Frida Server\non Android Device"]
    
    FridaServer -- "4. Injects into" --> TargetApp["Target Challenge APK"]
    
    subgraph "Android Application Process"
        TargetApp --> JavaLayer["Java Layer\n(.class files)"]
        TargetApp --> NativeLayer["Native Layer\n(.so libraries)"]
        
        JavaLayer --> J1["Java Methods"]
        JavaLayer --> J2["Java Fields"]
        JavaLayer --> J3["Java Constructors"]
        
        NativeLayer --> N1["Native Functions"]
        NativeLayer --> N2["Native Memory"]
    end
    
    FridaScript -- "5a. Hooks" --> J1
    FridaScript -- "5b. Modifies" --> J2
    FridaScript -- "5c. Intercepts" --> J3
    FridaScript -- "5d. Hooks" --> N1
    FridaScript -- "5e. Patches" --> N2
    
    J1 -- "6. Returns modified data" --> FridaScript
    N1 -- "6. Returns modified data" --> FridaScript
    
    FridaScript -- "7. Displays results" --> User
```

This diagram illustrates the full Frida instrumentation process from writing a script to seeing the results, showing both Java and native code interaction capabilities that are practiced throughout the challenge series.

Sources: [README.md:4-8]()

## Repository Contents

The Frida-Labs repository includes:

| Component | Description |
|-----------|-------------|
| Challenge APKs | 11 Android applications with increasing complexity |
| Solution scripts | JavaScript files demonstrating Frida techniques |
| Solution documentation | Detailed explanations of solution approaches |
| Solution images | Screenshots showing successful challenge completion |

Each challenge is contained in its own directory with the corresponding solution materials.

Sources: [README.md:8-10]()

## Learning Approach

The repository encourages a multi-faceted learning approach:

1. **Guided Progression**: Challenges build upon previously acquired knowledge
2. **Multiple Solutions**: Users are encouraged to solve challenges multiple ways
3. **Hands-on Practice**: Direct application of Frida APIs to real Android apps
4. **Reference Solutions**: Detailed solutions are provided when needed

This approach ensures that users gain practical experience with Frida while developing problem-solving skills for dynamic instrumentation challenges.

Sources: [README.md:6-8]()

## Additional Resources

For users looking to expand their knowledge beyond the challenges, the repository recommends:

- Advanced Frida usage: [learnfrida.info](https://learnfrida.info/advanced_usage/)
- Community scripts: [codeshare.frida.re](https://codeshare.frida.re/)

For challenge-specific details, see [Challenge Progression](#2) and individual challenge solution pages in the [Challenge Solutions](#3) section.

Sources: [README.md:25-28]()

## License

Frida-Labs is released under the MIT License, permitting free use, modification, and distribution with proper attribution.

Sources: [LICENSE:1-21]()

---

# Page: What is Frida?

# What is Frida?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x1/Solution/Solution.md](Frida 0x1/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of Frida, a dynamic instrumentation toolkit used throughout the Frida-Labs repository. It explains what Frida is, how it works, its core components, and its application in Android application analysis. For specific information about the Frida-Labs challenge progression, see [Challenge Progression](#2).

Sources: [README.md:4-10](), [Frida 0x1/Solution/Solution.md:11-22]()

## Definition and Capabilities

Frida is a dynamic instrumentation toolkit that enables developers, security researchers, and reverse engineers to inject code into black-box processes. It allows for analysis and modification of running applications without requiring access to the source code or modifying the binary itself.

Key capabilities of Frida include:

- **Function Interception**: Intercept specific functions or methods within a program to modify their behavior or monitor their execution
- **Runtime Inspection**: Observe internal application state, variable values, and execution flow in real-time
- **Code Injection**: Insert custom code into running processes
- **Cross-Platform Support**: Works on multiple platforms including Android, iOS, Windows, macOS, and Linux
- **Multi-Language API**: Provides interfaces for JavaScript and Python scripting

Sources: [Frida 0x1/Solution/Solution.md:11-22]()

## Frida Architecture

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Host Machine"
        FridaTools["frida-tools"]
        FridaCore["Frida Core Library"]
        Script["JavaScript/Python Script"]
    end
    
    subgraph "Target Device"
        FridaServer["frida-server"]
        subgraph "Target Application"
            JavaLayer["Java Layer"]
            NativeLayer["Native Layer"]
        end
    end
    
    FridaTools <--> FridaCore
    Script --> FridaCore
    FridaCore <--> FridaServer
    FridaServer --> JavaLayer
    FridaServer --> NativeLayer
```

Frida operates using a client-server model:

1. **Frida Core Library**: The core component that handles the instrumentation logic
2. **frida-tools**: Command-line utilities for interacting with Frida
3. **frida-server**: A daemon running on the target device that performs the actual instrumentation
4. **Scripting Interface**: JavaScript or Python API for creating custom instrumentation scripts

Sources: [Frida 0x1/Solution/Solution.md:25-90]()

## Frida Hooking Mechanism

### Hooking Process Flow

```mermaid
sequenceDiagram
    participant Developer
    participant FridaClient as "Frida Client"
    participant FridaServer as "Frida Server"
    participant TargetApp as "Target Application"
    
    Developer->>FridaClient: Write hooking script
    Developer->>FridaClient: Execute script with target app
    FridaClient->>FridaServer: Send instrumentation instructions
    FridaServer->>TargetApp: Inject code into process
    FridaServer->>TargetApp: Hook target methods/functions
    TargetApp->>FridaServer: Execute hooked methods, trigger callbacks
    FridaServer->>FridaClient: Return execution results
    FridaClient->>Developer: Display output
```

Hooking refers to the process of intercepting function calls, method invocations, or instruction executions, allowing for:

1. **Interception**: Capture when a specific function is called
2. **Inspection**: Examine arguments and return values
3. **Modification**: Change function parameters, return values, or completely replace the function's implementation

Sources: [Frida 0x1/Solution/Solution.md:134-142]()

## Basic Frida Usage

### Setup and Installation

To use Frida for Android application analysis:

1. Install Frida tools on the host machine:
   ```
   pip install frida-tools
   ```

2. Download the appropriate frida-server binary for your device's architecture:
   ```
   adb shell getprop ro.product.cpu.abi  # Check device architecture
   ```

3. Push the frida-server to the device and run it with root permissions:
   ```
   adb push frida-server /data/local/tmp/
   adb shell "chmod +x /data/local/tmp/frida-server"
   adb shell "/data/local/tmp/frida-server &"
   ```

Sources: [Frida 0x1/Solution/Solution.md:25-90]()

### Common Commands

| Command | Description |
|---------|-------------|
| `frida-ps -Uai` | List all processes and applications on a USB-connected device |
| `frida-ps -Uai \| grep '<app_name>'` | Find a specific application's package name |
| `frida -U -f <package_name>` | Attach to and spawn an application |
| `frida -U -l script.js -f <package_name>` | Load a script when launching an application |

Sources: [Frida 0x1/Solution/Solution.md:92-129]()

## JavaScript API for Hooking

### Basic Hooking Template

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.example.package.ClassName");
  ClassRef.methodName.implementation = function(arg1, arg2) {
    console.log("Method called with args:", arg1, arg2);
    
    // Call original method
    var result = this.methodName(arg1, arg2);
    
    console.log("Original return value:", result);
    return result;  // or return a modified value
  }
});
```

### Hooking Techniques Diagram

```mermaid
graph TD
    JavaPerform["Java.perform(function(){...})"] --> JavaUse["Java.use('package.Class')"]
    JavaUse --> Hooking["method.implementation = function(){...}"]
    
    Hooking --> OriginalCall["this.method() - Call original"]
    Hooking --> Arguments["Access/modify arguments"]
    Hooking --> ReturnValue["Modify return value"]
    
    JavaPerform --> NativeHook["Interceptor.attach()"]
    NativeHook --> OnEnter["onEnter: function(args){...}"]
    NativeHook --> OnLeave["onLeave: function(retval){...}"]
```

Key JavaScript API concepts:

1. **Java.perform()**: Creates a Java VM binding to interact with Java code
2. **Java.use()**: Creates a JavaScript wrapper for Java classes
3. **implementation**: Property used to replace a method's implementation
4. **this.method()**: Calls the original method implementation
5. **Interceptor.attach()**: Used for hooking native functions

Sources: [Frida 0x1/Solution/Solution.md:213-399]()

## Applications in Frida-Labs

### Use Cases in Challenges

In the Frida-Labs repository, Frida is used to solve various Android application challenges:

1. **Method Hooking**: Intercept method calls to observe or modify their behavior
   - Example: Hooking the `get_random()` method in Challenge 0x1

2. **Argument and Return Value Inspection**: Examine and modify function parameters and return values
   - Example: Capturing arguments passed to the `check()` method in Challenge 0x1

3. **Object Manipulation**: Create and manipulate Java objects
   - Used in Challenges 0x4-0x7

4. **Native Code Instrumentation**: Hook into and manipulate native C/C++ libraries
   - Used in Challenges 0x8-0xB

Sources: [README.md:12-23](), [Frida 0x1/Solution/Solution.md:400-528]()

### Frida in Android Application Analysis

```mermaid
graph TD
    Frida["Frida Toolkit"] --> Analysis["Android App Analysis"]
    
    Analysis --> JavaAnalysis["Java Layer Analysis"]
    Analysis --> NativeAnalysis["Native Layer Analysis"]
    
    JavaAnalysis --> HookMethod["Hook Methods"]
    JavaAnalysis --> ModifyValue["Modify Variables"]
    JavaAnalysis --> CallStatic["Call Static Methods"]
    JavaAnalysis --> ManipulateObj["Manipulate Objects"]
    
    NativeAnalysis --> HookNative["Hook Native Functions"]
    NativeAnalysis --> ModifyReturn["Modify Return Values"]
    NativeAnalysis --> CallNative["Call Native Functions"]
    NativeAnalysis --> PatchInstr["Patch Instructions"]
    
    HookMethod --> C1["Challenge 0x1"]
    CallStatic --> C2["Challenge 0x2"]
    ModifyValue --> C3["Challenge 0x3"]
    ManipulateObj --> C4["Challenges 0x4-0x7"]
    HookNative --> C8["Challenge 0x8"]
    ModifyReturn --> C9["Challenge 0x9"]
    CallNative --> C10["Challenge 0xA"]
    PatchInstr --> C11["Challenge 0xB"]
```

The progression of Frida techniques in Frida-Labs follows a logical learning path:

1. **Basic Java Hooking** (Challenges 0x1-0x3): Introduction to Frida setup and basic Java hooking techniques
2. **Java Object Manipulation** (Challenges 0x4-0x7): Advanced Java layer manipulation using Frida
3. **Native Instrumentation** (Challenges 0x8-0xB): Working with native code components using Frida's native hooking capabilities

Sources: [README.md:12-23]()

## Conclusion

Frida is a powerful dynamic instrumentation toolkit that enables runtime analysis and modification of applications without source code access. It provides extensive capabilities for both Java and native code manipulation, making it an essential tool for reverse engineering, security research, and application testing.

The Frida-Labs repository leverages Frida's capabilities to create a structured learning path, progressing from basic Java method hooking to advanced native code instrumentation techniques. Through these challenges, users can gain practical experience with Frida's JavaScript API and develop skills in dynamic application analysis.

Sources: [README.md:4-10](), [Frida 0x1/Solution/Solution.md:11-22]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document explains the organization and structure of the Frida-Labs repository. It provides an overview of how the repository is arranged, including the challenge directories, file organization, and the logical progression of learning materials. For information about what Frida is and how it works, see [What is Frida?](#1.1). For details on the challenge progression and learning path, see [Challenge Progression](#2).

## Overview

The Frida-Labs repository is designed as a structured learning resource for Android application instrumentation using the Frida framework. The repository consists of a series of incremental challenges that build upon each other, allowing users to progressively develop their skills from basic Frida usage to advanced native code instrumentation.

```mermaid
graph TD
    Root["Frida-Labs Repository"] --> README["README.md"]
    Root --> License["LICENSE"]
    Root --> Challenges["Android Challenges"]
    
    Challenges --> C1["Challenge 0x1"]
    Challenges --> C2["Challenge 0x2"]
    Challenges --> C3["Challenge 0x3"]
    Challenges --> C4["Challenge 0x4"]
    Challenges --> C5["Challenge 0x5"]
    Challenges --> C6["Challenge 0x6"]
    Challenges --> C7["Challenge 0x7"]
    Challenges --> C8["Challenge 0x8"]
    Challenges --> C9["Challenge 0x9"]
    Challenges --> C10["Challenge 0xA"]
    Challenges --> C11["Challenge 0xB"]
```

Sources: [README.md:1-11]()

## Root Directory Contents

The root directory of the repository contains the following primary components:

| Component | Description |
|-----------|-------------|
| README.md | Main documentation file with challenge overview and repository information |
| LICENSE | MIT License file defining the terms of use |
| Challenge directories | Individual directories for each challenge (0x1 through 0xB) |

Sources: [README.md:1-11](), [LICENSE:1-22]()

## Challenge Directory Structure

Each challenge is contained within its own directory, following a consistent structure:

```mermaid
graph TD
    Challenge["Challenge Directory (e.g., Challenge 0x1)"] --> APK["Challenge APK File"]
    Challenge --> Solution["Solution Directory"]
    
    Solution --> ScriptJS["Frida Script (.js)"]
    Solution --> README["Solution README.md"]
    Solution --> Images["Solution Images (Screenshots)"]
```

### Standard Challenge Components

Each challenge directory typically contains:

1. **APK File**: The Android application package for the challenge
2. **Solution Directory**: Contains the following:
   - Frida JavaScript solution script(s)
   - README.md with step-by-step explanation
   - Images/screenshots demonstrating the solution process

Sources: [README.md:8-9]()

## Challenge Categorization and Progression

The challenges are organized into three main categories based on the skills and techniques they teach:

```mermaid
graph LR
    subgraph "Repository Organization"
        Root["Frida-Labs Repository"]
        
        Root --> Basic["Basic Java Hooking<br>(0x1-0x3)"]
        Root --> Intermediate["Java Object Manipulation<br>(0x4-0x7)"]
        Root --> Advanced["Native Instrumentation<br>(0x8-0xB)"]
        
        Basic --> C1["0x1: Frida Setup & Method Hooking"]
        Basic --> C2["0x2: Calling Static Methods"]
        Basic --> C3["0x3: Changing Variable Values"]
        
        Intermediate --> C4["0x4: Creating Class Instances"]
        Intermediate --> C5["0x5: Method Invocation on Existing Instances"]
        Intermediate --> C6["0x6: Method with Object Argument"]
        Intermediate --> C7["0x7: Constructor Hooking"]
        
        Advanced --> C8["0x8: Native Hooking Introduction"]
        Advanced --> C9["0x9: Changing Native Return Values"]
        Advanced --> C10["0xA: Calling Native Functions"]
        Advanced --> C11["0xB: Instruction Patching"]
    end
```

Sources: [README.md:12-23]()

### Challenge Categories

1. **Basic Java Hooking (Challenges 0x1-0x3)**
   - Focus: Introduction to Frida setup and basic Java method instrumentation
   - Topics: Method hooking, static method invocation, variable manipulation

2. **Java Object Manipulation (Challenges 0x4-0x7)**
   - Focus: Advanced Java object interaction techniques
   - Topics: Class instantiation, method invocation, passing object arguments, constructor hooking

3. **Native Instrumentation (Challenges 0x8-0xB)**
   - Focus: Working with native code (C/C++ libraries)
   - Topics: Native function hooking, modifying return values, calling native functions, instruction patching

Sources: [README.md:12-23]()

## Challenge Progression Map

The challenges follow a deliberate progression path, with each challenge building upon skills developed in previous ones:

```mermaid
flowchart TD
    C1["Challenge 0x1<br>Frida Setup & Method Hooking"] --> C2["Challenge 0x2<br>Calling Static Methods"]
    C2 --> C3["Challenge 0x3<br>Changing Variable Values"]
    C3 --> C4["Challenge 0x4<br>Creating Class Instances"]
    C4 --> C5["Challenge 0x5<br>Method Invocation on Existing Instances"]
    C5 --> C6["Challenge 0x6<br>Method with Object Argument"]
    C6 --> C7["Challenge 0x7<br>Constructor Hooking"]
    C7 --> C8["Challenge 0x8<br>Native Hooking Introduction"]
    C8 --> C9["Challenge 0x9<br>Changing Native Return Values"]
    C9 --> C10["Challenge 0xA<br>Calling Native Functions"]
    C10 --> C11["Challenge 0xB<br>Instruction Patching"]
```

Sources: [README.md:12-23]()

## Learning Resources and References

The repository also includes links to additional learning resources:

| Resource | Description |
|----------|-------------|
| Learn Frida Info | Advanced usage documentation |
| Frida CodeShare | Community-contributed Frida scripts |

Sources: [README.md:25-28]()

## Repository Navigation Tips

To effectively use this repository:

1. **Start sequentially**: Begin with Challenge 0x1 and progress in order.
2. **Review solutions**: Each challenge has a solution directory with detailed explanations.
3. **Multiple approaches**: Try solving challenges in different ways using Frida, beyond just finding the flag.
4. **Refer to documentation**: Use the provided external resources for additional Frida documentation.

Sources: [README.md:4-10]()

## Challenge Technical Scope

The following diagram illustrates the technical scope of the challenges within the repository, showing how they relate to different instrumentation techniques:

```mermaid
graph TD
    Frida["Frida Instrumentation in Repository"] --> Java["Java Layer Instrumentation"]
    Frida --> Native["Native Layer Instrumentation"]
    
    Java --> Methods["Method Hooking<br>(Challenge 0x1)"]
    Java --> StaticMethods["Static Method Calling<br>(Challenge 0x2)"]
    Java --> Variables["Variable Modification<br>(Challenge 0x3)"]
    Java --> ClassInst["Class Instantiation<br>(Challenge 0x4)"]
    Java --> MethodInvoc["Method Invocation<br>(Challenge 0x5)"]
    Java --> ObjArgs["Object Arguments<br>(Challenge 0x6)"]
    Java --> Constructors["Constructor Hooking<br>(Challenge 0x7)"]
    
    Native --> NativeHook["Basic Native Hooking<br>(Challenge 0x8)"]
    Native --> ReturnVals["Modifying Return Values<br>(Challenge 0x9)"]
    Native --> NativeCalls["Calling Native Functions<br>(Challenge 0xA)"]
    Native --> Patching["Instruction Patching<br>(Challenge 0xB)"]
```

Sources: [README.md:12-23]()

---

# Page: Challenge Progression

# Challenge Progression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the structured learning path of Frida-Labs and details how each challenge builds upon knowledge gained from previous challenges. The repository is designed with a deliberate progression that takes users from basic Frida instrumentation concepts to advanced native code manipulation techniques.

For detailed information on the repository structure, see [Repository Structure](#1.2). For specific challenge solutions, see [Challenge Solutions](#3).

## Challenge Series Overview

Frida-Labs consists of eleven challenges (0x1 through 0xB) organized into three distinct skill levels:

```mermaid
flowchart LR
    subgraph "Basic Frida Techniques"
        C1["Challenge 0x1<br>Frida Setup & Method Hooking"]
        C2["Challenge 0x2<br>Calling Static Methods"]
        C3["Challenge 0x3<br>Changing Variable Values"]
    end
    
    subgraph "Java Object Manipulation"
        C4["Challenge 0x4<br>Creating Class Instances"]
        C5["Challenge 0x5<br>Method Invocation on Existing Instances"]
        C6["Challenge 0x6<br>Method with Object Argument"]
        C7["Challenge 0x7<br>Constructor Hooking"]
    end
    
    subgraph "Native Code Instrumentation"
        C8["Challenge 0x8<br>Native Hooking Introduction"]
        C9["Challenge 0x9<br>Changing Native Return Values"]
        C10["Challenge 0xA<br>Calling Native Functions"]
        C11["Challenge 0xB<br>Instruction Patching"]
    end
    
    C1 --> C2 --> C3 --> C4
    C4 --> C5 --> C6 --> C7
    C7 --> C8 --> C9 --> C10 --> C11
```

Sources: [README.md:13-23]()

## Learning Path Progression

The challenge sequence is carefully crafted to build skills systematically, moving from foundational knowledge to advanced techniques:

```mermaid
graph TD
    A["Entry Point<br>No Frida Experience"] --> B["Basic Frida Techniques<br>Challenges 0x1-0x3"]
    B --> C["Java Object Manipulation<br>Challenges 0x4-0x7"]
    C --> D["Native Code Instrumentation<br>Challenges 0x8-0xB"]
    
    B --> B1["Method Hooking"]
    B --> B2["Static Method Calls"]
    B --> B3["Variable Modification"]
    
    C --> C1["Object Creation"]
    C --> C2["Method Invocation"]
    C --> C3["Object Arguments"]
    C --> C4["Constructor Interception"]
    
    D --> D1["Native Function Hooking"]
    D --> D2["Return Value Modification"]
    D --> D3["Native Function Calling"]
    D --> D4["Assembly Instruction Patching"]
```

Sources: [README.md:4-8]()

## Skill Development by Challenge Tier

Each tier of challenges focuses on developing specific capabilities with Frida:

### Basic Frida Techniques (Challenges 0x1-0x3)

These introductory challenges establish the groundwork for using Frida with Android applications:

| Challenge | Focus | Key Skills Developed |
|-----------|-------|----------------------|
| 0x1 | Frida Setup & Method Hooking | Environment configuration, basic Java method interception |
| 0x2 | Calling Static Methods | Invoking static methods in target application |
| 0x3 | Changing Variable Values | Modifying variables and internal application state |

Upon completing these challenges, users will be able to set up Frida, intercept function calls, and manipulate application data.

Sources: [README.md:13-15]()

### Java Object Manipulation (Challenges 0x4-0x7)

The intermediate challenges focus on more complex interactions with Java objects:

| Challenge | Focus | Key Skills Developed |
|-----------|-------|----------------------|
| 0x4 | Creating Class Instances | Dynamically instantiating application classes |
| 0x5 | Method Invocation on Existing Instances | Finding and manipulating existing objects |
| 0x6 | Method with Object Argument | Creating and passing complex objects to methods |
| 0x7 | Constructor Hooking | Intercepting object creation and initialization |

This tier builds proficiency in manipulating the object-oriented aspects of Android applications at runtime.

Sources: [README.md:16-19]()

### Native Code Instrumentation (Challenges 0x8-0xB)

The advanced challenges introduce techniques for working with native code:

| Challenge | Focus | Key Skills Developed |
|-----------|-------|----------------------|
| 0x8 | Native Hooking Introduction | Intercepting native C/C++ functions |
| 0x9 | Changing Native Return Values | Modifying the behavior of native methods |
| 0xA | Calling Native Functions | Directly invoking functions in native libraries |
| 0xB | Instruction Patching | Low-level binary code modification |

These challenges extend Frida skills beyond Java into the native layer of Android applications.

Sources: [README.md:20-23]()

## Frida Capabilities Mapped to Challenges

The following diagram maps specific Frida capabilities to the challenges where they are introduced and applied:

```mermaid
flowchart TD
    subgraph "Frida Capabilities"
        Java["Java Layer<br>Instrumentation"]
        Native["Native Layer<br>Instrumentation"]
    end
    
    subgraph "Java Capabilities"
        J1["Method Interception<br>Challenge 0x1"]
        J2["Static Method Invocation<br>Challenge 0x2"]
        J3["Variable Modification<br>Challenge 0x3"]
        J4["Instance Creation<br>Challenge 0x4"]
        J5["Object Method Invocation<br>Challenge 0x5"]
        J6["Complex Object Handling<br>Challenge 0x6"]
        J7["Constructor Interception<br>Challenge 0x7"]
    end
    
    subgraph "Native Capabilities"
        N1["Native Function Hooking<br>Challenge 0x8"]
        N2["Native Return Manipulation<br>Challenge 0x9"]
        N3["Native Function Calling<br>Challenge 0xA"]
        N4["Memory/Instruction Patching<br>Challenge 0xB"]
    end
    
    Java --> J1 --> J2 --> J3 --> J4 --> J5 --> J6 --> J7
    Native --> N1 --> N2 --> N3 --> N4
```

Sources: [README.md:13-23]()

## Challenge Completion Process

Each challenge follows a consistent structure to facilitate learning:

```mermaid
flowchart LR
    A["Understanding<br>Challenge Objective"] --> B["Analysis of<br>Target Application"]
    B --> C["Script Development<br>with Frida API"]
    C --> D["Script Execution<br>and Testing"]
    D --> E["Flag Acquisition"]
    E --> F["Review of<br>Solution Approaches"]
    
    subgraph "Progressive Skill Application"
        G1["Basic<br>Skills"]
        G2["Intermediate<br>Skills"]
        G3["Advanced<br>Skills"]
        
        G1 --> G2 --> G3
    end
    
    A -.-> G1
    B -.-> G1
    C -.-> G2
    D -.-> G2
    E -.-> G3
    F -.-> G3
```

Sources: [README.md:6-8]()

## Recommended Learning Approach

For optimal skill development with Frida-Labs:

1. **Sequential Progression**: Complete challenges in the numbered order from 0x1 to 0xB.

2. **Multiple Solutions**: For each challenge, attempt to solve it using different approaches with Frida.

3. **Skill Reinforcement**: After completing a challenge, review the provided solution and ensure you understand the Frida techniques demonstrated.

4. **Building on Knowledge**: Each challenge incorporates skills from previous challenges while introducing new concepts.

For detailed instructions on individual challenges, refer to the respective solution pages under [Challenge Solutions](#3).

Sources: [README.md:4-10]()

## Further Learning Resources

After completing the Frida-Labs challenges, users can expand their knowledge with:

| Resource | Focus |
|----------|-------|
| [Learn Frida Advanced Usage](#) | Advanced techniques beyond those covered in the challenges |
| [Frida CodeShare](#) | Community-contributed Frida scripts for various applications |

Sources: [README.md:25-28]()

---

# Page: Basic Frida Techniques (0x1-0x3)

# Basic Frida Techniques (0x1-0x3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x1/Solution/Solution.md](Frida 0x1/Solution/Solution.md)
- [Frida 0x2/Solution/Solution.md](Frida 0x2/Solution/Solution.md)
- [Frida 0x3/Solution/Solution.md](Frida 0x3/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the fundamental Frida techniques covered in the first three challenges of Frida-Labs. These challenges focus on setting up Frida and mastering basic Java hooking operations that form the foundation for more advanced instrumentation techniques covered in subsequent challenges. For information about more advanced Java object manipulation techniques, see [Java Object Manipulation (0x4-0x7)](#2.2), and for native code instrumentation, see [Native Code Instrumentation (0x8-0xB)](#2.3).

## What is Frida?

Frida is a dynamic instrumentation toolkit that allows security researchers and developers to inject JavaScript code into running processes. It enables monitoring and modifying the behavior of applications without needing source code access or modifying the binary. In the context of Android applications, Frida provides powerful capabilities for:

- Intercepting function calls
- Observing and modifying application behavior in real-time
- Debugging and reverse engineering closed-source applications
- Performing dynamic analysis of application security

Sources: [Frida 0x1/Solution/Solution.md:9-23]()

## Basic Frida Workflow

The diagram below illustrates the fundamental architecture of Frida when instrumenting Android applications:

```mermaid
flowchart TD
    RE["Reverse Engineer"] --> Script["Frida JavaScript"]
    Script --> Server["Frida Server on Device"]
    Server --> App["Target Android Application"]
    
    subgraph "Application Internals"
        App --> Java["Java Methods"]
        App --> Variables["Variables"]
        App --> Static["Static Methods"]
    end
    
    Script --> Hook["Hook Methods"]
    Hook --> Java
    
    Script --> Call["Call Static Methods"]
    Call --> Static
    
    Script --> Modify["Modify Values"]
    Modify --> Variables
```

Sources: [Frida 0x1/Solution/Solution.md:9-23](), [README.md:12-15]()

## Setting Up Frida

Before you can use Frida for Android application analysis, you need to set up both the client-side tools and the Frida server on your target device.

### Client-Side Setup

1. Install Frida tools using pip:
   ```
   pip install frida-tools
   ```

### Device-Side Setup

1. Download the appropriate Frida server binary for your device architecture from the [Frida releases page](https://github.com/frida/frida/releases)
2. Determine your device architecture using:
   ```
   adb shell getprop ro.product.cpu.abi
   ```
3. Push the Frida server to the device:
   ```
   adb push frida-server-<version>-<architecture> /data/local/tmp
   ```
4. Grant executable permissions:
   ```
   adb shell chmod +x /data/local/tmp/frida-server-<version>-<architecture>
   ```
5. Run the Frida server on the device:
   ```
   adb shell "/data/local/tmp/frida-server-<version>-<architecture> &"
   ```

### Basic Frida Commands

- List processes: `frida-ps -Uai`
- Filter for specific applications: `frida-ps -Uai | grep '<app_name>'`
- Attach to an application: `frida -U -f <package_name>`
- Load script at application launch: `frida -U -f <package_name> -l <script_path>`

Sources: [Frida 0x1/Solution/Solution.md:25-106]()

## Technique 1: Method Hooking (Challenge 0x1)

Method hooking is the foundation of Frida instrumentation, allowing you to intercept method calls, inspect arguments, modify return values, and even completely replace the original implementation.

### Basic Method Hooking Pattern

```mermaid
sequenceDiagram
    participant Application as "Android Application"
    participant Original as "Original Method"
    participant Hook as "Frida Hook"
    
    Note over Application,Hook: Without Hooking
    Application->>Original: Method Call
    Original->>Application: Return Value
    
    Note over Application,Hook: With Hooking
    Application->>Hook: Method Call Intercepted
    Hook->>Original: Call Original (Optional)
    Original->>Hook: Original Return
    Hook->>Application: Modified Return
```

### Method Hooking Template

```javascript
Java.perform(function() {
  var classReference = Java.use("package_name.class_name");
  classReference.methodName.implementation = function(args) {
    console.log("Method hooked!");
    
    // Access original method with this
    var originalResult = this.methodName(args);
    
    // Return original or modified result
    return originalResult;
  }
});
```

Method hooking is useful for:
- Bypassing security checks
- Inspecting values passed to or returned from methods
- Understanding application flow
- Altering application behavior

#### Method Hooking with Arguments

For methods with arguments, you may need to specify argument types using `overload()`:

```javascript
classReference.methodName.overload('int', 'int').implementation = function(arg1, arg2) {
  console.log("First argument: " + arg1);
  console.log("Second argument: " + arg2);
  
  // Call original method with same or modified arguments
  return this.methodName(arg1, arg2);
}
```

Sources: [Frida 0x1/Solution/Solution.md:135-528]()

## Technique 2: Calling Static Methods (Challenge 0x2)

Frida allows you to invoke static methods in a target application, which is particularly useful when methods contain functionality not normally triggered by the application's UI.

### Static Method Invocation Pattern

```mermaid
flowchart LR
    FridaScript["Frida Script"] --> JavaPerform["Java.perform()"]
    JavaPerform --> JavaUse["Java.use()"]
    JavaUse --> ClassRef["Class Reference"]
    ClassRef --> StaticMethod["staticMethod(arguments)"]
    StaticMethod --> Result["Method Execution/Result"]
```

### Static Method Invocation Template

```javascript
Java.perform(function() {
  var classReference = Java.use("package_name.class_name");
  classReference.staticMethodName(arg1, arg2);
});
```

This technique enables:
- Accessing hidden functionality
- Bypassing UI constraints
- Executing methods that would otherwise require specific conditions
- Testing application components in isolation

Sources: [Frida 0x2/Solution/Solution.md:1-90]()

## Technique 3: Changing Variable Values (Challenge 0x3)

Modifying variable values is a powerful technique for influencing application behavior, especially for bypassing validation checks or unlocking features.

### Variable Modification Pattern

```mermaid
flowchart LR
    FridaScript["Frida Script"] --> JavaPerform["Java.perform()"]
    JavaPerform --> JavaUse["Java.use()"]
    JavaUse --> ClassRef["Class Reference"]
    ClassRef --> Variable["variable.value = newValue"]
    Variable --> Result["Variable Modified"]
```

### Variable Modification Template

```javascript
Java.perform(function() {
  var classReference = Java.use("package_name.class_name");
  classReference.variableName.value = newValue;
});
```

This approach is particularly useful for:
- Bypassing numeric or boolean checks
- Changing application state variables
- Modifying counters or timers
- Enabling disabled features

### Alternative Approach: Indirect Modification

Sometimes variables can be modified indirectly by calling methods that update them:

```javascript
Java.perform(function() {
  var classReference = Java.use("package_name.class_name");
  
  // Call a method multiple times to change a variable's value
  for (var i = 0; i < numberOfCalls; i++) {
    classReference.methodName();
  }
});
```

Sources: [Frida 0x3/Solution/Solution.md:1-149]()

## Basic Frida Techniques Summary

The following table summarizes the three fundamental Frida techniques covered in challenges 0x1-0x3:

| Technique | Description | Common Use Cases | Challenge |
|-----------|-------------|------------------|-----------|
| Method Hooking | Intercept method calls to inspect arguments, modify return values, or replace implementation | Bypass security checks, observe method behavior | 0x1 |
| Calling Static Methods | Invoke static methods within the target application | Access hidden functionality, trigger specific methods | 0x2 |
| Changing Variable Values | Directly modify variable values within classes | Bypass validation checks, change application state | 0x3 |

These basic techniques form the foundation for more advanced Frida usage. As you progress through the Frida-Labs challenges, you'll build upon these fundamentals to work with Java objects, manipulate more complex data structures, and eventually interact with native code.

Sources: [README.md:12-15]()

---

# Page: Java Object Manipulation (0x4-0x7)

# Java Object Manipulation (0x4-0x7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x4/Challenge 0x4.apk](Frida 0x4/Challenge 0x4.apk)
- [Frida 0x4/Solution/images/1.png](Frida 0x4/Solution/images/1.png)
- [Frida 0x4/Solution/images/2.png](Frida 0x4/Solution/images/2.png)
- [Frida 0x4/Solution/images/3.png](Frida 0x4/Solution/images/3.png)
- [Frida 0x4/Solution/images/4.png](Frida 0x4/Solution/images/4.png)
- [Frida 0x5/Solution/Solution.md](Frida 0x5/Solution/Solution.md)
- [Frida 0x6/Solution/Solution.md](Frida 0x6/Solution/Solution.md)
- [Frida 0x7/Solution/Solution.md](Frida 0x7/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the intermediate section of the Frida-Labs learning progression focused on Java object manipulation in Android applications. These challenges build upon basic Frida techniques from challenges 0x1-0x3 (see [Basic Frida Techniques](#2.1)) and serve as a foundation for the more advanced native code instrumentation covered in challenges 0x8-0xB (see [Native Code Instrumentation](#2.3)).

## Overview

The Java Object Manipulation section consists of four progressive challenges that teach key techniques for creating, finding, manipulating, and hooking Java objects in Android applications using Frida. These techniques are essential for dynamic analysis and instrumentation of Android apps.

### Challenge Progression

```mermaid
graph LR
    C4["Challenge 0x4<br>Creating Class<br>Instances"] --> C5["Challenge 0x5<br>Method Invocation on<br>Existing Instances"]
    C5 --> C6["Challenge 0x6<br>Method with<br>Object Argument"]
    C6 --> C7["Challenge 0x7<br>Constructor<br>Hooking"]
    
    style C4 stroke-width:2px
    style C5 stroke-width:2px
    style C6 stroke-width:2px
    style C7 stroke-width:2px
```

Sources: [README.md:13-19]()

## Core Frida Java Object Techniques

Frida provides powerful capabilities for manipulating Java objects in Android applications through several key APIs:

```mermaid
graph TD
    Frida["Frida Java APIs"] --> ClassAPI["Class Manipulation<br>(Java.use)"]
    Frida --> InstanceAPI["Instance Manipulation<br>(Java.choose)"]
    Frida --> ConstructorAPI["Constructor Manipulation<br>($init.implementation)"]
    
    ClassAPI --> Create["Create instances<br>($new)"]
    ClassAPI --> Methods["Call static methods"]
    InstanceAPI --> Find["Find existing instances"]
    InstanceAPI --> Modify["Modify properties"]
    InstanceAPI --> Call["Call methods"]
    ConstructorAPI --> Hook["Hook constructors"]
    ConstructorAPI --> Modify2["Modify parameters"]
    
    style Frida stroke-width:2px
    style ClassAPI stroke-width:2px
    style InstanceAPI stroke-width:2px
    style ConstructorAPI stroke-width:2px
```

Sources: [Frida 0x5/Solution/Solution.md:63-93](), [Frida 0x7/Solution/Solution.md:64-80]()

## Challenge 0x4: Creating Class Instances

The first challenge in this section introduces the fundamental skill of creating Java object instances from a Frida script. 

### Technical Approach

Creating Java class instances in Frida involves two key steps:
1. Using `Java.use()` to obtain a reference to a Java class
2. Calling `$new()` on the class reference to instantiate the object

```mermaid
sequenceDiagram
    participant Script as "Frida Script"
    participant Java as "Java Runtime"
    participant Check as "Check Class"
    
    Script->>Java: "Java.use(\"com.ad2001.frida0x4.Check\")"
    Java-->>Script: "Class wrapper"
    Script->>Java: "$new()"
    Java-->>Check: "Creates instance"
    Script->>Check: "Manipulate instance"
```

### Key APIs
- `Java.use()`: Gets a JavaScript wrapper for a Java class
- `$new()`: Creates a new instance of the class
- `Java.perform()`: Ensures Java code runs on the correct thread

Sources: [Frida 0x4/Solution/images/3.png]()

## Challenge 0x5: Method Invocation on Existing Instances

Challenge 0x5 focuses on finding and manipulating existing instances of classes created by the application, rather than creating new ones.

### Technical Approach

This challenge introduces two important APIs:
1. `Java.performNow()`: For immediate execution of Java operations
2. `Java.choose()`: For finding existing instances of a specific class

```mermaid
sequenceDiagram
    participant Script as "Frida Script"
    participant Runtime as "Java Runtime"
    participant MainActivity as "MainActivity Instance"
    
    Script->>Runtime: "Java.performNow()"
    Script->>Runtime: "Java.choose('com.ad2001.frida0x5.MainActivity')"
    Runtime-->>Script: "onMatch callback with instance"
    Script->>MainActivity: "instance.flag(1337)"
    MainActivity-->>Script: "Method executes, flag revealed"
```

### Key APIs
- `Java.choose()`: Enumerates instances of a specified class
- `onMatch`: Callback function for each instance found
- `onComplete`: Callback function executed after search completion

Sources: [Frida 0x5/Solution/Solution.md:63-93](), [Frida 0x5/Solution/Solution.md:100-154]()

## Challenge 0x6: Method with Object Argument

Challenge 0x6 builds upon previous skills by requiring the creation of objects to pass as arguments to method calls.

### Technical Approach

This challenge combines techniques from Challenges 0x4 and 0x5:
1. Create an instance of a class (Checker)
2. Set properties on that instance
3. Find an existing instance of another class (MainActivity)
4. Call a method on that instance, passing the created object as an argument

```mermaid
sequenceDiagram
    participant Script as "Frida Script"
    participant Checker as "Checker Class"
    participant MainActivity as "MainActivity Instance"
    
    Script->>Checker: "Java.use(\"com.ad2001.frida0x6.Checker\")"
    Script->>Checker: "$new() creates instance"
    Script->>Checker: "Set num1=1234, num2=4321"
    Script->>Script: "Java.choose finds MainActivity"
    Script->>MainActivity: "instance.get_flag(checker_obj)"
    MainActivity-->>Script: "Method executes, flag revealed"
```

### Key Techniques
- Creating helper objects to pass as arguments
- Setting properties on objects using the `.value` syntax
- Combining creation of new objects with finding existing instances

Sources: [Frida 0x6/Solution/Solution.md:39-122]()

## Challenge 0x7: Constructor Hooking

The final challenge in this section demonstrates how to intercept and modify constructor calls using Frida.

### Technical Approach

Constructor hooking involves:
1. Using `Java.use()` to get a reference to the target class
2. Replacing the `$init` implementation to intercept constructor calls
3. Optionally calling the original constructor with modified parameters

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Frida as "Frida Script"
    participant Checker as "Checker Class"
    
    App->>Checker: "new Checker(param1, param2)"
    Frida->>Checker: "Intercept with $init.implementation"
    Frida->>Checker: "Call original with modified params"
    Checker-->>App: "Return modified instance"
```

### Alternative Approach

The solution demonstrates two approaches:
1. Constructor hooking: Intercepting the constructor call to modify parameters
2. Instance creation: Creating a new instance with correct parameters and using it

### Limitations
Constructor hooking may not work on ARM64 devices due to a known limitation in Frida.

Sources: [Frida 0x7/Solution/Solution.md:64-114]()

## Comparison of Techniques

| Technique | API | Use Case | Challenge |
|-----------|-----|----------|-----------|
| Creating instances | `Java.use()` & `$new()` | When you need to create a new object | 0x4 |
| Finding instances | `Java.choose()` | When you need to find existing objects | 0x5 |
| Passing objects | Create & pass | When a method requires an object argument | 0x6 |
| Hooking constructors | `$init.implementation` | When you need to modify how objects are initialized | 0x7 |

## Best Practices

1. **Thread Management**: Use `Java.performNow()` for immediate execution or `Java.perform()` for deferred execution
2. **Error Handling**: Always provide both `onMatch` and `onComplete` callbacks with `Java.choose()`
3. **Object Checking**: Handle potential errors when objects aren't found
4. **Device Compatibility**: Be cautious with constructor hooking on ARM64 devices
5. **Memory Management**: Remove large object references when no longer needed

Sources: [Frida 0x5/Solution/Solution.md:123-136](), [Frida 0x7/Solution/Solution.md:65-66]()

---

# Page: Native Code Instrumentation (0x8-0xB)

# Native Code Instrumentation (0x8-0xB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x8/Solution/Solution.md](Frida 0x8/Solution/Solution.md)
- [Frida 0x9/Solution/Solution.md](Frida 0x9/Solution/Solution.md)
- [Frida 0xA/Solution/Solution.md](Frida 0xA/Solution/Solution.md)
- [Frida 0xB/Solution/Solution.md](Frida 0xB/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the advanced challenges in the Frida-Labs repository that focus on native code instrumentation. These challenges (0x8-0xB) introduce techniques for manipulating native libraries (`.so` files) in Android applications using Frida. While the previous sections covered Java instrumentation (see [Java Object Manipulation](#2.2)), this section explores lower-level operations including hooking native functions, modifying return values, calling native functions directly, and patching assembly instructions.

## Native Instrumentation Overview

Native instrumentation involves interacting with compiled code in shared libraries rather than Java bytecode. In Android applications, native code is compiled into architecture-specific shared object (`.so`) files that are loaded at runtime.

```mermaid
flowchart TD
    subgraph "Native Instrumentation Progression"
        direction LR
        C8["Challenge 0x8<br>Native Hooking<br>Introduction"]
        C9["Challenge 0x9<br>Changing Native<br>Return Values"]
        C10["Challenge 0xA<br>Calling Native<br>Functions"]
        C11["Challenge 0xB<br>Instruction<br>Patching"]
        
        C8 --> C9 --> C10 --> C11
    end
    
    subgraph "Frida APIs Used"
        direction TB
        A1["Interceptor.attach()"]
        A2["Memory.readUtf8String()"]
        A3["Module.findExportByName()"]
        A4["Module.enumerateExports()"]
        A5["retval.replace()"]
        A6["NativeFunction"]
        A7["NativePointer"]
        A8["X86Writer/Arm64Writer"]
        A9["Memory.protect()"]
    end
    
    C8 --> A1
    C8 --> A2
    C8 --> A3
    C8 --> A4
    C9 --> A1
    C9 --> A5
    C10 --> A6
    C10 --> A7
    C11 --> A8
    C11 --> A9
```

Sources: [Frida 0x8/Solution/Solution.md:1-438](), [Frida 0x9/Solution/Solution.md:1-99](), [Frida 0xA/Solution/Solution.md:1-180](), [Frida 0xB/Solution/Solution.md:1-344]()

## Java-Native Interface (JNI) Architecture

The challenges in this section focus on the interaction between Java and native code in Android applications. Understanding the JNI (Java Native Interface) architecture is essential for effective native instrumentation.

```mermaid
flowchart TD
    subgraph "Android Application"
        Java["Java Code Layer"]
        Native["Native Code (.so libraries)"]
        JNI["JNI Interface"]
        
        Java <--> JNI <--> Native
    end
    
    subgraph "Frida Instrumentation"
        Frida["Frida Client"]
        JS["JavaScript API"]
        
        Frida --> JS
    end
    
    JS --> |"Interceptor.attach()"| Native
    JS --> |"NativeFunction()"| Native
    JS --> |"X86Writer/Arm64Writer"| Native
    JS --> |"Java.use()"| Java
    
    subgraph "Native Components"
        Symbols["Exported Symbols"]
        Functions["Native Functions"]
        Instructions["Assembly Instructions"]
        
        Native --- Symbols
        Native --- Functions
        Native --- Instructions
    end
```

Sources: [Frida 0x8/Solution/Solution.md:12-22](), [README.md:20-23]()

## Native Function Hooking (Challenge 0x8)

Challenge 0x8 introduces the fundamental concept of hooking native functions. This allows for intercepting calls to functions in shared libraries, examining their arguments, and observing their return values.

### Finding Native Function Addresses

Before hooking a native function, you need to find its memory address. Frida provides several APIs for this purpose:

| API | Description | Example Usage |
|-----|-------------|---------------|
| `Module.enumerateExports()` | Lists all exported symbols from a module | `Module.enumerateExports("libfrida0x8.so")` |
| `Module.findExportByName()` | Finds an exported symbol by name | `Module.findExportByName("libc.so", "strcmp")` |
| `Module.getExportByName()` | Gets an exported symbol (throws exception if not found) | `Module.getExportByName("libc.so", "strcmp")` |
| `Module.getBaseAddress()` | Gets the base address of a loaded module | `Module.getBaseAddress("libfrida0x8.so")` |
| `Module.enumerateImports()` | Lists all imported symbols for a module | `Module.enumerateImports("libfrida0x8.so")` |

Sources: [Frida 0x8/Solution/Solution.md:217-284]()

### Using Interceptor.attach()

The `Interceptor.attach()` API is the primary method for hooking native functions. It allows you to specify callbacks for when a function is entered and when it returns.

```javascript
Interceptor.attach(targetAddress, {
    onEnter: function (args) {
        console.log('Entering function');
        // Access arguments
    },
    onLeave: function (retval) {
        console.log('Leaving function');
        // Access or modify return value
    }
});
```

In Challenge 0x8, the goal is to hook the `strcmp` function to read its arguments and identify the flag. The script uses `Memory.readUtf8String()` to read string arguments from memory.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Native as "Native Library (libfrida0x8.so)"
    participant Libc as "libc.so (strcmp)"
    participant Frida as "Frida Script"
    
    App->>Native: Call cmpstr(input)
    Native->>Libc: strcmp(input, password)
    
    Frida->>Libc: Interceptor.attach()
    activate Frida
    
    Libc->>Frida: onEnter(args)
    Frida->>Frida: Read arguments<br>Memory.readUtf8String(args[0])<br>Memory.readUtf8String(args[1])
    Frida-->>Libc: Continue execution
    
    Libc->>Frida: onLeave(retval)
    Frida-->>Libc: Continue with original return value
    deactivate Frida
    
    Libc-->>Native: Return comparison result
    Native-->>App: Return flag verification result
```

Sources: [Frida 0x8/Solution/Solution.md:185-427]()

## Modifying Native Return Values (Challenge 0x9)

Challenge 0x9 builds on native hooking by demonstrating how to modify the return value of a native function. This technique is useful when you need to bypass security checks or alter the behavior of an application.

### Using retval.replace()

The `onLeave` callback in `Interceptor.attach()` provides a `retval` object that represents the function's return value. You can use `retval.replace()` to change this value.

```javascript
Interceptor.attach(targetAddress, {
    onEnter: function (args) {
        // Pre-processing
    },
    onLeave: function (retval) {
        console.log("Original return value: " + retval);
        retval.replace(1337);  // Change return value to 1337
    }
});
```

In Challenge 0x9, the goal is to make the `check_flag` function return 1337 instead of its original value (1) to unlock the flag.

```mermaid
flowchart TD
    subgraph "Challenge 0x9"
        App["MainActivity"]
        Native["liba0x9.so"]
        Button["Button Click Event"]
        Check["check_flag() Native Method"]
        Compare["if (result == 1337)"]
        Flag["Display Flag"]
        Fail["Show 'Try Again'"]
        
        App --> Button
        Button --> Check
        Check --> Compare
        Compare -->|"result == 1337"| Flag
        Compare -->|"result != 1337"| Fail
    end
    
    subgraph "Frida Instrumentation"
        FindAddr["Find check_flag address"]
        Hook["Interceptor.attach()"]
        ChangeRet["retval.replace(1337)"]
        
        FindAddr --> Hook
        Hook --> ChangeRet
    end
    
    ChangeRet -.->|"Modified return value"| Check
```

Sources: [Frida 0x9/Solution/Solution.md:10-98]()

## Calling Native Functions (Challenge 0xA)

Challenge 0xA demonstrates how to directly call native functions from Frida. This allows for executing hidden or unused functionality in the application.

### Using NativeFunction and NativePointer

To call a native function, you need to:
1. Get the address of the function
2. Create a `NativePointer` to that address
3. Create a `NativeFunction` object with the appropriate signature
4. Call the function with the required arguments

```javascript
// Get the address and create NativePointer
var functionAddress = Module.getBaseAddress("libfrida0xa.so").add(offset);
var functionPointer = new NativePointer(functionAddress);

// Create NativeFunction with appropriate signature
const nativeFunction = new NativeFunction(functionPointer, 'returnType', ['argType1', 'argType2']);

// Call the function
var result = nativeFunction(arg1, arg2);
```

In Challenge 0xA, the goal is to call the unused `get_flag()` function with specific arguments to reveal the flag.

| Component | Description |
|-----------|-------------|
| `NativePointer` | Represents a pointer to a memory address |
| `NativeFunction` | Creates a JavaScript wrapper around a native function |
| Return type | The data type returned by the function (e.g., 'void', 'int') |
| Argument types | Array of data types for the function arguments |

Sources: [Frida 0xA/Solution/Solution.md:67-180]()

## Instruction Patching (Challenge 0xB)

Challenge 0xB introduces the most advanced technique: patching assembly instructions at runtime. This allows for temporarily modifying the application's behavior at the assembly level.

### Using Architecture-Specific Writers

Frida provides architecture-specific writers for patching instructions:
- `X86Writer` for x86 architectures
- `Arm64Writer` for ARM64 architectures

The general process for instruction patching is:

1. Find the address of the instruction to patch
2. Change memory protection to allow writing (using `Memory.protect()`)
3. Create an architecture-specific writer
4. Write new instructions
5. Flush and dispose the writer

```javascript
// Find instruction address
var instructionAddress = Module.getBaseAddress("libmodule.so").add(offset);

// Change memory protection
Memory.protect(instructionAddress, size, "rwx");

// Create writer and patch instructions
var writer = new X86Writer(instructionAddress);
try {
    writer.putNop();  // Or other instructions
    writer.flush();
} finally {
    writer.dispose();
}
```

In Challenge 0xB, the goal is to bypass a condition check by replacing a conditional jump instruction with NOPs (x86) or an unconditional branch (ARM64).

```mermaid
flowchart TD
    subgraph "Instruction Patching Process"
        FindInstr["Find Instruction Address"]
        SetProtect["Set Memory Protection<br>Memory.protect(address, size, 'rwx')"]
        CreateWriter["Create Writer<br>X86Writer or Arm64Writer"]
        ReplaceInstr["Replace Instructions"]
        FlushChanges["Flush Changes"]
        DisposeWriter["Dispose Writer"]
        
        FindInstr --> SetProtect --> CreateWriter --> ReplaceInstr --> FlushChanges --> DisposeWriter
    end
    
    subgraph "Original Assembly"
        OldInstr["if (value != expected)<br>jump to end"]
    end
    
    subgraph "Patched Assembly"
        NewInstr1["NOP (x86)<br>or<br>Unconditional branch (ARM64)"]
        NewInstr2["Continue execution<br>to decode flag"]
    end
    
    OldInstr -.->|"Patching"| NewInstr1 --> NewInstr2
```

Sources: [Frida 0xB/Solution/Solution.md:74-344]()

## Key Frida APIs for Native Instrumentation

This table summarizes the main Frida APIs used for native code instrumentation:

| API | Purpose | Challenges |
|-----|---------|------------|
| `Interceptor.attach()` | Hook native functions | 0x8, 0x9 |
| `Memory.readUtf8String()` | Read strings from memory | 0x8 |
| `Module.findExportByName()` | Find address of exported function | 0x8, 0x9 |
| `Module.enumerateExports()` | List all exports from a module | 0x8 |
| `Module.getBaseAddress()` | Get base address of a module | 0x8, 0xA, 0xB |
| `retval.replace()` | Modify function return value | 0x9 |
| `NativePointer` | Represent a memory address | 0xA |
| `NativeFunction` | Create wrapper for native function | 0xA |
| `X86Writer`/`Arm64Writer` | Patch assembly instructions | 0xB |
| `Memory.protect()` | Change memory protection | 0xB |

Sources: [Frida 0x8/Solution/Solution.md:185-210](), [Frida 0x9/Solution/Solution.md:58-86](), [Frida 0xA/Solution/Solution.md:72-86](), [Frida 0xB/Solution/Solution.md:74-110]()

## Conclusion

Native code instrumentation represents the most advanced challenges in the Frida-Labs repository. These techniques allow for powerful manipulation of Android applications at the binary level, enabling researchers to analyze and modify the behavior of closed-source applications and their native components.

The progression from basic native hooking to instruction patching provides a comprehensive introduction to Frida's capabilities for native code instrumentation, equipping users with the knowledge to tackle complex Android application analysis tasks.

Sources: [README.md:20-23]()

---

# Page: Challenge Solutions

# Challenge Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the solutions for all challenges in the Frida-Labs repository. The challenges are designed to progressively build your skills with Frida, the dynamic instrumentation toolkit for Android and other platforms. Each challenge focuses on specific Frida techniques, from basic method hooking to advanced native code manipulation.

For a high-level overview of the challenge progression, see [Challenge Progression](#2). For detailed references on specific Frida techniques, see [Frida Techniques Reference](#4).

Sources: [README.md:4-10]()

## Solution Approach and Methodology

The solutions in this repository follow a consistent approach to solving Android application security challenges using Frida. Each solution demonstrates how to:

1. Analyze the target application
2. Identify the security mechanism or challenge
3. Craft a Frida script to bypass or manipulate the application
4. Execute the script to obtain the flag

### Typical Solution Workflow

```mermaid
flowchart TD
    A["1. Analyze Target APK"]
    B["2. Identify Key Functions/Methods"]
    C["3. Develop Frida Script"]
    D["4. Deploy & Execute Script"]
    E["5. Observe Results & Obtain Flag"]
    
    A --> B --> C --> D --> E
    
    subgraph "Analysis Tools"
        F["Jadx/Jadx-GUI"]
        G["APKTool"]
        H["Objection"]
    end
    
    subgraph "Execution Environment"
        I["Frida Server on Device"]
        J["Frida Client on Host"]
        K["Android Device/Emulator"]
    end
    
    A -.-> F
    A -.-> G
    A -.-> H
    D -.-> I
    D -.-> J
    D -.-> K
```

Sources: [README.md:8-10]()

## Solution Categories

The challenge solutions are organized into three main categories that progressively build upon each other:

### 1. Basic Java Hooking (Challenges 0x1-0x3)

These solutions focus on fundamental Frida operations:
- Setting up Frida and connecting to Android applications
- Hooking Java methods
- Calling static methods
- Modifying variable values

### 2. Java Object Manipulation (Challenges 0x4-0x7)

These solutions cover more advanced Java interactions:
- Creating new instances of Java classes
- Invoking methods on existing instances
- Working with object arguments
- Hooking constructors

### 3. Native Code Instrumentation (Challenges 0x8-0xB)

These solutions demonstrate lower-level operations:
- Hooking native functions
- Modifying native function return values
- Calling native functions directly
- Patching assembly instructions

Sources: [README.md:12-23]()

## Solution Component Architecture

The following diagram illustrates the components involved in a typical Frida challenge solution:

```mermaid
flowchart TD
    A["Frida Client (Host Computer)"]
    B["Frida Server (Android Device)"]
    C["Target Android Application"]
    D["Frida JavaScript"]
    
    A <--> B
    B <--> C
    A -- "Sends/Controls" --> D
    D -- "Injected into" --> C
    
    subgraph "Target Application Components"
        E["Java Classes"]
        F["Native Libraries (.so)"]
        G["Resources"]
        
        C --> E
        C --> F
        C --> G
    end
    
    subgraph "Frida Script Components"
        H["Java Hooks"]
        I["Native Hooks"]
        J["Helper Functions"]
        K["Callbacks"]
        
        D --> H
        D --> I
        D --> J
        D --> K
    end
    
    H --> E
    I --> F
```

Sources: [README.md:13-23]()

## Solution Techniques by Challenge

The following table outlines the key Frida techniques demonstrated in each challenge solution:

| Challenge | Main Technique                    | Target Layer | Key APIs/Methods                         |
|-----------|-----------------------------------|--------------|------------------------------------------|
| 0x1       | Method Hooking                    | Java         | `Java.perform()`, `Java.use()`           |
| 0x2       | Calling Static Methods            | Java         | Static method invocation                  |
| 0x3       | Changing Variable Values          | Java         | Field modification                        |
| 0x4       | Creating Class Instances          | Java         | `$new()`, object instantiation           |
| 0x5       | Method Invocation                 | Java         | Calling methods on instances             |
| 0x6       | Object Argument Handling          | Java         | Creating and passing object arguments    |
| 0x7       | Constructor Hooking               | Java         | `$init` overloading                      |
| 0x8       | Native Function Hooking           | Native       | `Process.findModuleByName()`, `Interceptor.attach()` |
| 0x9       | Modifying Native Return Values    | Native       | Manipulating return values               |
| 0xA       | Calling Native Functions          | Native       | `NativeFunction`, function pointers      |
| 0xB       | Instruction Patching              | Native       | `X86Writer`, `ARM64Writer`               |

Sources: [README.md:12-23]()

## Frida Script Structure Used in Solutions

The solutions generally follow this structure for their Frida scripts:

```mermaid
flowchart TD
    A["Java.perform() Entry Point"]
    B["Target Class Definition"]
    C["Method/Function Hooks"]
    D["Hook Implementation/Logic"]
    E["Helper Functions"]
    
    A --> B --> C --> D
    D --> E
    
    subgraph "Hook Implementation"
        F["onEnter Handler"]
        G["onLeave Handler"]
        H["Replacement Implementation"]
        
        D --> F
        D --> G
        D --> H
    end
    
    subgraph "Common Helper Functions"
        I["Class Instance Creation"]
        J["Log/Print Functions"]
        K["Memory Operations"]
        
        E --> I
        E --> J
        E --> K
    end
```

Sources: [README.md:13-23]()

## Challenge Solution Map

The following map shows the relationship between challenges and their primary solution techniques:

```mermaid
graph LR
    subgraph "Frida-Labs Challenge Solutions"
        A["Challenge 0x1<br>Method Hooking"]
        B["Challenge 0x2<br>Static Method Calling"]
        C["Challenge 0x3<br>Variable Modification"]
        D["Challenge 0x4<br>Class Instantiation"]
        E["Challenge 0x5<br>Method Invocation"]
        F["Challenge 0x6<br>Object Arguments"]
        G["Challenge 0x7<br>Constructor Hooking"]
        H["Challenge 0x8<br>Native Hooking"]
        I["Challenge 0x9<br>Native Return Values"]
        J["Challenge 0xA<br>Calling Native Functions"]
        K["Challenge 0xB<br>Instruction Patching"]
    end
    
    subgraph "Java Layer Solutions"
        A --> B --> C --> D --> E --> F --> G
    end
    
    subgraph "Native Layer Solutions"
        G --> H --> I --> J --> K
    end
```

Sources: [README.md:12-23]()

## Navigation to Detailed Solutions

Each challenge has its own dedicated solution page with detailed explanations, code snippets, and step-by-step instructions. You can access these detailed solutions through the following links:

- [Challenge 0x1: Frida Setup & Method Hooking](#3.1)
- [Challenge 0x2: Calling Static Methods](#3.2)
- [Challenge 0x3: Changing Variable Values](#3.3)
- [Challenge 0x4: Creating Class Instances](#3.4)
- [Challenge 0x5: Method Invocation on Existing Instances](#3.5)
- [Challenge 0x6: Method with Object Argument](#3.6)
- [Challenge 0x7: Constructor Hooking](#3.7)
- [Challenge 0x8: Native Hooking Introduction](#3.8)
- [Challenge 0x9: Changing Native Return Values](#3.9)
- [Challenge 0xA: Calling Native Functions](#3.10)
- [Challenge 0xB: Instruction Patching](#3.11)

Sources: [README.md:12-23]()

## Getting Started with Solutions

To effectively use the solutions provided in this repository:

1. Set up Frida on your host machine and target Android device
2. Install the challenge APK on your Android device
3. Start the Frida server on your Android device
4. Review the solution script and understand its components
5. Run the script against the target application
6. Observe the changes in application behavior

The first challenge solution [Challenge 0x1: Frida Setup & Method Hooking](#3.1) provides detailed instructions for setting up your environment if you're new to Frida.

Sources: [README.md:8-10]()

---

# Page: Challenge 0x1: Frida Setup & Method Hooking

# Challenge 0x1: Frida Setup & Method Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x1/Solution/Solution.md](Frida 0x1/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the first challenge in the Frida-Labs series, focusing on setting up Frida for Android application analysis and implementing basic method hooking. The challenge introduces fundamental concepts of dynamic instrumentation using Frida, including environment setup, connecting to target applications, and intercepting Java methods to observe or modify their behavior.

For information about subsequent challenges that build upon these concepts, such as calling static methods, see [Challenge 0x2: Calling Static Methods](#3.2).

Sources: [README.md:12-14](), [Frida 0x1/Solution/Solution.md:1-21]()

## Prerequisites

Before beginning this challenge, you should have:

- Basic knowledge of reverse engineering using tools like jadx
- Ability to understand Java code
- Capability to write simple JavaScript snippets
- Familiarity with Android Debug Bridge (adb)
- A rooted Android device or emulator

Sources: [Frida 0x1/Solution/Solution.md:1-7]()

## What is Frida?

Frida is a dynamic instrumentation toolkit that allows you to inject custom scripts into running processes on various platforms, including Android. It enables you to:

- Intercept function calls and inspect their arguments and return values
- Observe and modify runtime behavior without access to source code
- Execute dynamic analysis on compiled applications
- Debug and reverse engineer closed-source applications

For this challenge series, we'll focus primarily on Frida's capabilities for Android application analysis.

Sources: [Frida 0x1/Solution/Solution.md:9-23]()

## Frida Architecture for Android

```mermaid
flowchart TD
    subgraph "Computer"
        FT["frida-tools"]
        FJS["Frida JavaScript"]
    end
    
    subgraph "Android Device"
        FS["frida-server"]
        APP["Target Application<br>(com.ad2001.frida0x1)"]
        
        subgraph "Application Internals"
            MA["MainActivity"]
            GR["get_random()"]
            CH["check()"]
        end
    end
    
    FT -->|"Control via USB<br>(frida -U)"| FS
    FJS -->|"Injection"| FS
    FS -->|"Hooks"| APP
    APP --- MA
    MA --- GR
    MA --- CH
    CH -->|"Flag verification"| FLAG["Flag Display"]
```

Sources: [Frida 0x1/Solution/Solution.md:25-90](), [README.md:12-13]()

## Frida Setup

Setting up Frida involves two main components:

1. **Client-side**: Install the Frida tools package on your computer
2. **Device-side**: Install and run the Frida server on your Android device

### Client-side Setup

Install Frida tools using pip:

```
pip install frida-tools
```

### Device-side Setup

1. Download the appropriate Frida server binary for your device architecture from the [Frida releases page](https://github.com/frida/frida/releases)
   - Determine your device architecture using: `adb shell getprop ro.product.cpu.abi`
   - Common architectures: arm64, armeabi, x86, x86_64

2. Push the server to the device:
   ```
   adb push frida-server-<version>-android-<arch> /data/local/tmp
   ```

3. Make the server executable:
   ```
   adb shell chmod +x /data/local/tmp/frida-server-<version>-android-<arch>
   ```

4. Run the server:
   ```
   adb shell "/data/local/tmp/frida-server-<version>-android-<arch> &"
   ```

Sources: [Frida 0x1/Solution/Solution.md:25-90]()

## Basic Frida Usage

### Listing Installed Applications

To list all installed packages on the device:

```
frida-ps -Uai
```

Where:
- `-U`: Connect to USB device
- `-a`: Show all processes
- `-i`: Include package information

To find a specific application, use grep:

```
frida-ps -Uai | grep '<application_name>'
```

### Attaching to an Application

Once you have the package name, you can attach Frida to the application:

```
frida -U -f <package_name>
```

This command will:
1. Launch the application on the device
2. Attach Frida to the process
3. Provide an interactive JavaScript console for instrumentation

Sources: [Frida 0x1/Solution/Solution.md:92-133]()

## Challenge Overview

The challenge application (`com.ad2001.frida0x1`) presents a simple interface where users must enter a specific number to reveal a flag. The application logic works as follows:

```mermaid
flowchart TD
    START["App Launch"] --> GR["get_random():<br>Generates random number (0-100)"]
    GR --> STORE["Store in variable 'i'"]
    
    UI["User Interface"] --> INPUT["User enters a number"]
    INPUT --> CHECK["check(i, userInput):<br>Verifies if (i*2+4) == userInput"]
    
    CHECK -->|"Condition met"| FLAG["Display Flag"]
    CHECK -->|"Condition not met"| FAIL["Display 'Try again'"]
```

The goal is to use Frida to understand the application's logic and bypass the check to reveal the flag.

Sources: [Frida 0x1/Solution/Solution.md:134-208]()

## Method Hooking Basics

Method hooking in Frida allows you to intercept and modify the behavior of Java methods in an Android application. The basic structure of a Frida script for hooking is:

```javascript
Java.perform(function() {
  var ClassRef = Java.use("package.name.ClassName");
  ClassRef.methodName.implementation = function(args) {
    // Custom implementation
    // Original method can be called using this.methodName(args)
    return value; // If method has return value
  }
});
```

Key components:
- `Java.perform()`: Creates a context for interaction with Java code
- `Java.use()`: Creates a reference to a Java class
- `.implementation`: Replaces the original method implementation with custom code

Sources: [Frida 0x1/Solution/Solution.md:135-230]()

## Solution Approaches

There are two main approaches to solving this challenge using Frida:

### Approach 1: Hooking get_random()

The `get_random()` method generates the random number that's used in the check condition. By hooking this method, we can:

1. Observe the generated random number
2. Calculate the expected input value: `randomNumber * 2 + 4`
3. Optionally modify the return value

#### Script for Observing Random Value:

```javascript
Java.perform(function() {
  var MainActivity = Java.use("com.ad2001.frida0x1.MainActivity");
  MainActivity.get_random.implementation = function() {
    var originalValue = this.get_random();
    console.log("Random number: " + originalValue);
    console.log("Value to pass check: " + (originalValue * 2 + 4));
    return originalValue;
  }
});
```

**Note:** Since `get_random()` is called when the application starts, this script must be loaded at application launch using the `-l` option:

```
frida -U -f com.ad2001.frida0x1 -l script.js
```

Sources: [Frida 0x1/Solution/Solution.md:210-429]()

### Approach 2: Hooking check()

The `check(int i, int i2)` method compares the random number with the user input. By hooking this method, we can:

1. Capture the random number from the first argument
2. Observe or modify the check logic

#### Script for Capturing Arguments:

```javascript
Java.perform(function() {
  var MainActivity = Java.use("com.ad2001.frida0x1.MainActivity");
  MainActivity.check.overload('int', 'int').implementation = function(random, input) {
    console.log("Random number: " + random);
    console.log("Required input: " + (random * 2 + 4));
    this.check(random, input); // Call original method
  }
});
```

When dealing with methods that have arguments, the `overload()` function is used to specify parameter types.

Sources: [Frida 0x1/Solution/Solution.md:430-528]()

### Approach 3: Direct Bypass

A more direct approach is to completely bypass the check by calling the original `check()` method with values that satisfy the condition:

```javascript
Java.perform(function() {
  var MainActivity = Java.use("com.ad2001.frida0x1.MainActivity");
  MainActivity.check.overload('int', 'int').implementation = function(a, b) {
    // Use any number that satisfies (x*2+4) == y
    this.check(4, 12);
  }
});
```

This will bypass the check regardless of the original random number or user input.

Sources: [Frida 0x1/Solution/Solution.md:506-528]()

## Method Hooking Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frida
    participant App as "Android App"
    participant Method as "Target Method"
    
    User->>Frida: Load hooking script
    Frida->>App: Inject instrumentation
    
    alt Hooking get_random()
        App->>Method: Call get_random()
        Method->>Frida: Intercept call
        Frida->>User: Log random value
        Frida->>Method: Call original method
        Method->>Frida: Return original or modified value
        Frida->>App: Return value to app
    else Hooking check()
        User->>App: Enter any number
        App->>Method: Call check(random, input)
        Method->>Frida: Intercept call with arguments
        Frida->>User: Log arguments
        alt Call original method
            Frida->>Method: Forward to original method
            Method->>App: Return result
        else Bypass check
            Frida->>Method: Call with forced valid values
            Method->>App: Display flag
        end
    end
```

Sources: [Frida 0x1/Solution/Solution.md:210-528]()

## Key Takeaways

This challenge demonstrates the fundamental capabilities of Frida for Android application analysis:

| Technique | Description | Application |
|-----------|-------------|-------------|
| Method Hooking | Intercepting method calls to observe or modify behavior | Hooking `get_random()` and `check()` |
| Argument Inspection | Examining parameters passed to methods | Retrieving the random number from `check()` arguments |
| Return Value Modification | Changing what a method returns | Replacing the random number with a known value |
| Original Method Invocation | Calling the original implementation | Using `this.methodName()` to execute original code |
| Method Overloads | Specifying which method implementation to hook | Using `overload('int', 'int')` to target specific method signature |

These basic techniques form the foundation for more advanced Frida usage in subsequent challenges.

Sources: [Frida 0x1/Solution/Solution.md:1-528](), [README.md:12-13]()

---

# Page: Challenge 0x2: Calling Static Methods

# Challenge 0x2: Calling Static Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x2/Challenge 0x2.apk](Frida 0x2/Challenge 0x2.apk)
- [Frida 0x2/Solution/Solution.md](Frida 0x2/Solution/Solution.md)
- [Frida 0x2/Solution/images/1.png](Frida 0x2/Solution/images/1.png)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Overview

This document explains the second challenge in the Frida-Labs series, which focuses on calling static methods in Android applications using Frida. This challenge builds upon the basic Frida setup and method hooking concepts introduced in [Challenge 0x1](#3.1) and prepares you for manipulating variable values in [Challenge 0x3](#3.3).

The ability to call static methods is a fundamental Frida skill that allows security researchers to execute functionality that may not be normally accessible through the application's user interface or may be protected by various conditions.

Sources: [README.md:13-14](). [Frida 0x2/Solution/Solution.md:11-29]()

## Prerequisites

Before attempting this challenge, you should have:

- Basic reverse engineering knowledge using tools like jadx
- Familiarity with reading and understanding Java code
- Ability to write simple JavaScript snippets
- A working Frida setup with a rooted Android device
- Completion of [Challenge 0x1](#3.1)

Sources: [Frida 0x2/Solution/Solution.md:3-9]()

## Challenge Description

Challenge 0x2 presents a simple Android application with a TextView displaying "HOOK ME!" on the screen. However, the application's functionality is limited, and there are no interactive elements like buttons. The goal is to find and execute a hidden method to reveal a flag that is not accessible through normal application usage.

This challenge teaches how to:
1. Identify static methods in an Android application using reverse engineering
2. Call these methods with the correct parameters using Frida
3. Understand how Frida interacts with the Java layer of Android applications

Sources: [Frida 0x2/Solution/Solution.md:11-29]()

## Understanding Static Methods

### What Are Static Methods?

In Java/Android, static methods belong to the class itself rather than to instances of the class. They can be called without creating an object of the class and are typically used for operations that don't require access to instance variables.

```mermaid
flowchart TD
    subgraph "Java Class Anatomy"
        Class["Android Class"]
        StaticMethods["Static Methods\n(belong to class)"]
        InstanceMethods["Instance Methods\n(belong to objects)"]
        StaticVars["Static Variables\n(shared across all instances)"]
        InstanceVars["Instance Variables\n(unique to each object)"]
        
        Class --> StaticMethods
        Class --> InstanceMethods
        Class --> StaticVars
        Class --> InstanceVars
    end
```

Sources: [Frida 0x2/Solution/Solution.md:27-29]()

### How Frida Interacts with Static Methods

Frida allows us to call static methods directly by obtaining a reference to the class and then invoking the method, even if it's not called from within the application itself.

```mermaid
sequenceDiagram
    participant "Frida Script" as Script
    participant "Java.use()" as JavaUse
    participant "Class Reference" as ClassRef
    participant "Android Application" as App
    
    Script->>JavaUse: "Request class reference"
    JavaUse->>ClassRef: "Create wrapper for class"
    Script->>ClassRef: "Call static method"
    ClassRef->>App: "Execute method in target app"
    App-->>Script: "Return result (if any)"
```

Sources: [Frida 0x2/Solution/Solution.md:41-48](), [Frida 0x2/Solution/Solution.md:66-71]()

## Reverse Engineering the Application

Let's examine how to approach this challenge step by step.

### Analyzing the Application

After installing and running the application, we see a simple UI with a TextView displaying "HOOK ME!" with no other interactive elements. Our first step is to reverse engineer the application using jadx to understand its structure and identify potential entry points.

Sources: [Frida 0x2/Solution/Solution.md:15-19]()

### Identifying the Target Method

Upon examining the decompiled code, we discover a static method named `get_flag()` that is responsible for decrypting a flag and setting it into the TextView. This method:

1. Takes an integer parameter
2. Contains a condition that checks if the parameter equals `4919`
3. Uses AES encryption for the flag
4. Is not called from anywhere in the normal application flow

This method is our target since it contains the functionality to reveal the flag.

```mermaid
flowchart TD
    subgraph "MainActivity Structure"
        Activity["MainActivity"]
        OnCreate["onCreate()"]
        GetFlag["get_flag(int a)"]
        TextView["TextView"]
        
        Activity --> OnCreate
        Activity --> GetFlag
        OnCreate --> TextView
        GetFlag --> TextView
    end
    
    subgraph "get_flag() Logic"
        Input["Input Parameter a"]
        Condition{"a == 4919?"}
        Decrypt["Decrypt Flag"]
        SetText["Set Text to TextView"]
        NoOp["Do Nothing"]
        
        Input --> Condition
        Condition -- "Yes" --> Decrypt
        Decrypt --> SetText
        Condition -- "No" --> NoOp
    end
```

Sources: [Frida 0x2/Solution/Solution.md:21-27]()

## Writing the Frida Script

To call the static method, we need to:

1. Find the package name of the application
2. Use Frida to get a reference to the MainActivity class
3. Call the static `get_flag()` method with the correct parameter (4919)

### Finding the Package Name

The package name can be found using the `adb shell pm list packages` command or through jadx. In this case, the package name is `com.ad2001.frida0x2`.

Sources: [Frida 0x2/Solution/Solution.md:31-38]()

### Creating the Frida Script

The script for calling a static method follows this template:

```javascript
Java.perform(function() {
    var <class_reference> = Java.use("<package_name>.<class>");
    <class_reference>.<static_method>();
})
```

For our specific challenge, we create a script that:
1. Gets a reference to the MainActivity class
2. Calls the `get_flag()` method with the parameter 4919

The complete script looks like this:

```javascript
Java.perform(function() {
    var a = Java.use("com.ad2001.frida0x2.MainActivity");
    a.get_flag(4919);
})
```

Sources: [Frida 0x2/Solution/Solution.md:41-71]()

## Executing the Script

To run the script, we use the Frida CLI:

```
frida -U -f com.ad2001.frida0x2
```

After executing this command, we can paste our script and press Enter to run it. The application will then execute the `get_flag()` method with the parameter 4919, which will decrypt and display the flag in the TextView.

```mermaid
sequenceDiagram
    participant User
    participant "Frida CLI" as Frida
    participant "Frida Script" as Script
    participant "Android App" as App
    
    User->>Frida: "frida -U -f com.ad2001.frida0x2"
    User->>Frida: "Paste script and press Enter"
    Frida->>Script: "Execute script"
    Script->>App: "Get reference to MainActivity"
    Script->>App: "Call get_flag(4919)"
    App->>App: "Decrypt flag using AES"
    App->>App: "Update TextView with flag"
    App-->>User: "Display flag on screen"
```

Sources: [Frida 0x2/Solution/Solution.md:73-87]()

## Key Concepts

### Frida's Java.use() API

The `Java.use()` function is a core part of Frida that allows you to get a JavaScript wrapper for a Java class. This wrapper provides access to all the class's static methods and fields.

```javascript
var className = Java.use("com.example.ClassName");
```

Once you have this wrapper, you can:
- Call static methods: `className.staticMethod()`
- Access static fields: `className.staticField.value`
- Create new instances: `var instance = className.$new()`
- Modify behavior: `className.method.implementation = function() {...}`

Sources: [Frida 0x2/Solution/Solution.md:54-62]()

### Static Method Calling Pattern

The pattern for calling static methods in Frida is consistent:

1. Use `Java.perform()` to ensure the Java VM is ready for interaction
2. Get a reference to the class using `Java.use()`
3. Call the static method directly on the class reference
4. Pass any required parameters

This pattern applies to all static methods in Android applications, making it a fundamental technique in Frida-based security research.

Sources: [Frida 0x2/Solution/Solution.md:41-48](), [Frida 0x2/Solution/Solution.md:64-71]()

## Conclusion

Challenge 0x2 introduces the essential Frida technique of calling static methods in Android applications. By learning this technique, you gain the ability to:

1. Execute methods that aren't normally called during application runtime
2. Access hidden functionality
3. Bypass conditions that would normally prevent a method from being called

This skill forms the foundation for more advanced Frida techniques covered in subsequent challenges, such as changing variable values in [Challenge 0x3](#3.3) and creating class instances in [Challenge 0x4](#3.4).

Sources: [README.md:13-16](), [Frida 0x2/Solution/Solution.md:86-88]()

---

# Page: Challenge 0x3: Changing Variable Values

# Challenge 0x3: Changing Variable Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x3/Solution/Solution.md](Frida 0x3/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains Challenge 0x3 from the Frida-Labs repository, which focuses on using Frida to modify the values of variables in a target Android application. This challenge builds upon the foundational techniques covered in [Challenge 0x1: Frida Setup & Method Hooking](#3.1) and [Challenge 0x2: Calling Static Methods](#3.2), further expanding your Frida manipulation skills by introducing variable value modification.

Sources: [README.md:14-15](), [Frida 0x3/Solution/Solution.md:9-15]()

## Challenge Overview

Challenge 0x3 presents an application with a button and a TextView. When the button is clicked, the application checks if a specific variable equals a target value. If the condition is met, a flag is displayed; otherwise, a "TRY AGAIN" message appears. The objective is to use Frida to manipulate the application's variables to obtain the flag.

```mermaid
flowchart TB
    subgraph "Challenge 0x3 Application"
        Button["Button\n(User Interface)"]
        TextView["TextView\n(Displays Result)"]
        ButtonClick["onClick()\nHandler"]
        Condition["Conditional Check\nChecker.code == 512"]
        Success["Display Flag"]
        Failure["Display 'TRY AGAIN'"]
    end
    
    Button --> ButtonClick
    ButtonClick --> Condition
    Condition -->|True| Success
    Condition -->|False| Failure
    Success --> TextView
    Failure --> TextView
```

Sources: [Frida 0x3/Solution/Solution.md:11-15](), [Frida 0x3/Solution/Solution.md:29-41]()

## Technical Analysis

The application contains two primary classes:

1. `MainActivity` - Handles the UI elements and button click events
2. `Checker` - Contains a static variable and method that are central to the challenge

In the `Checker` class, there is a static integer variable named `code` initialized to 0, and a static method `increase()` that adds 2 to the `code` variable each time it's called. The application checks if `code` equals 512 when the button is clicked.

```mermaid
classDiagram
    class MainActivity {
        +onCreate(Bundle)
        +onClick(View) : void
    }
    
    class Checker {
        +static int code = 0
        +static increase() : void
    }
    
    MainActivity ..> Checker : references
    
    note for Checker "code must equal 512\nto unlock the flag"
```

Sources: [Frida 0x3/Solution/Solution.md:21-26](), [Frida 0x3/Solution/Solution.md:29-43](), [Frida 0x3/Solution/Solution.md:54-62]()

## Solution Approaches

There are two effective approaches to solve this challenge using Frida:

### Approach 1: Directly Modifying the Variable

This approach involves directly changing the value of the `code` variable to 512 using Frida.

### Approach 2: Calling the increase() Method

This approach involves calling the `increase()` method 256 times, as each call adds 2 to the `code` variable (2 × 256 = 512).

```mermaid
flowchart LR
    subgraph "Solution Approaches"
        Frida["Frida Script"]
        
        subgraph "Approach 1"
            DirectModification["Directly Set\nChecker.code = 512"]
        end
        
        subgraph "Approach 2"
            MethodCall["Call Checker.increase()\n256 times"]
        end
    end
    
    Frida --> DirectModification
    Frida --> MethodCall
    DirectModification -->|"Sets"| Target["Checker.code = 512"]
    MethodCall -->|"Increments by 2\n256 times"| Target
```

Sources: [Frida 0x3/Solution/Solution.md:45-49]()

## Implementation

### Approach 1: Directly Modifying the Variable

To directly modify the `code` variable, we use Frida to reference the `Checker` class and change the variable's value.

The Frida script template for changing variable values follows this pattern:

```javascript
Java.perform(function (){
    var <class_reference> = Java.use("<package_name>.<class>");
    <class_reference>.<variable>.value = <value>;
})
```

For Challenge 0x3, the implementation is:

```javascript
Java.perform(function (){
    var a = Java.use("com.ad2001.frida0x3.Checker");
    a.code.value = 512;
})
```

When this script is injected using Frida, clicking the button will trigger the success condition and display the flag.

Sources: [Frida 0x3/Solution/Solution.md:50-88]()

### Approach 2: Calling the increase() Method

Alternatively, we can call the `increase()` method 256 times to increment the `code` variable to 512.

```javascript
Java.perform(function () {
    var a = Java.use("com.ad2001.frida0x3.Checker");
    
    for (var i = 1; i <= 256; i++) {
        console.log("Calling increase() method " + i + " times");
        a.increase();
    }
});
```

This script achieves the same result by repeatedly calling the `increase()` method until the `code` variable reaches 512.

Sources: [Frida 0x3/Solution/Solution.md:109-128]()

## Frida Runtime Interaction

The following diagram illustrates how Frida interacts with the application's memory space to modify variables:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Frida as "Frida Script"
    participant App as "Android Application"
    participant Checker as "Checker Class"
    
    User->>Frida: Run Frida script
    Frida->>App: Attach to process
    
    alt Approach 1: Direct Modification
        Frida->>Checker: Get reference (Java.use)
        Frida->>Checker: Modify code.value = 512
    else Approach 2: Call increase() Method
        Frida->>Checker: Get reference (Java.use)
        loop 256 times
            Frida->>Checker: Call increase()
            Checker->>Checker: code += 2
        end
    end
    
    User->>App: Click button
    App->>Checker: Check if code == 512
    Checker-->>App: Return true
    App->>User: Display flag
```

Sources: [Frida 0x3/Solution/Solution.md:79-149]()

## Key Technical Concepts

This challenge teaches several important concepts for Frida instrumentation:

| Concept | Description | Usage in Challenge |
|---------|-------------|-------------------|
| Variable Manipulation | Changing the values of variables in memory at runtime | Setting `Checker.code = 512` |
| Static Field Access | Accessing and modifying static class fields | Accessing and modifying the static `code` variable |
| Method Invocation | Calling methods of a class | Calling the `increase()` method repeatedly |
| Class Referencing | Getting a reference to a Java class | Using `Java.use()` to get a reference to the `Checker` class |
| Runtime Manipulation | Modifying application behavior while it's running | Changing the outcome of the conditional check |

Sources: [Frida 0x3/Solution/Solution.md:45-149]()

## Summary

Challenge 0x3 demonstrates how to use Frida to manipulate variables in a running Android application. The challenge can be solved in two ways:

1. Directly changing the value of a static variable
2. Repeatedly calling a method that incrementally updates the variable

Both approaches demonstrate fundamental Frida capabilities for runtime manipulation of Java variables, which is a crucial skill for dynamic application analysis and modification. These techniques provide the foundation for more advanced Frida operations covered in subsequent challenges, such as [Challenge 0x4: Creating Class Instances](#3.4).

Sources: [README.md:15-16](), [Frida 0x3/Solution/Solution.md:45-149]()

---

# Page: Challenge 0x4: Creating Class Instances

# Challenge 0x4: Creating Class Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x4/Challenge 0x4.apk](Frida 0x4/Challenge 0x4.apk)
- [Frida 0x4/Solution/Solution.md](Frida 0x4/Solution/Solution.md)
- [Frida 0x4/Solution/images/1.png](Frida 0x4/Solution/images/1.png)
- [Frida 0x4/Solution/images/2.png](Frida 0x4/Solution/images/2.png)
- [Frida 0x4/Solution/images/3.png](Frida 0x4/Solution/images/3.png)
- [Frida 0x4/Solution/images/4.png](Frida 0x4/Solution/images/4.png)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains Challenge 0x4 of the Frida-Labs repository, which focuses on creating Java class instances using Frida. This challenge builds upon previous challenges by introducing object-oriented programming concepts and demonstrates how to instantiate Java classes and invoke non-static methods using Frida instrumentation.

For basic method hooking, see [Challenge 0x1: Frida Setup & Method Hooking](#3.1), and for calling static methods, refer to [Challenge 0x2: Calling Static Methods](#3.2).

## Challenge Overview

Challenge 0x4 introduces a fundamental concept in dynamic instrumentation: creating instances of Java classes at runtime. Unlike previous challenges that dealt with static methods or variable modification, this challenge requires creating a new object instance to call a non-static method.

```mermaid
flowchart TD
    subgraph "Challenge 0x4 Objective"
        A["Analyze APK"] --> B["Identify target class"]
        B --> C["Create class instance with Frida"]
        C --> D["Call method on instance"]
        D --> E["Retrieve flag"]
    end
```

Sources: `Frida 0x4/Solution/Solution.md`, `README.md`

## Application Analysis

When examining the Challenge 0x4 APK, we find a simple application with minimal UI. The important components are:

1. `MainActivity` - The main activity of the application
2. `Check` - A class containing a method called `get_flag` that returns the challenge flag

The `get_flag` method is not called anywhere in the application's normal execution flow, requiring us to use Frida to create a `Check` instance and call this method manually.

```mermaid
classDiagram
    class MainActivity {
        +onCreate(Bundle savedInstanceState)
    }
    
    class Check {
        +get_flag(int i) String
    }
    
    MainActivity ..> Check
```

Sources: `Frida 0x4/Solution/Solution.md:21-23`

## Java Class Instantiation

In Java, creating an instance of a class typically looks like:

```
ClassName objectName = new ClassName();
```

When working with Frida, this process is different because we need to:
1. Get a reference to the class
2. Create an instance of that class
3. Call methods on that instance

```mermaid
sequenceDiagram
    participant F as "Frida Script"
    participant JR as "Java Runtime"
    participant C as "Check Class"
    participant I as "Check Instance"
    
    F->>JR: Java.perform()
    F->>JR: Java.use("com.ad2001.frida0x4.Check")
    JR-->>F: Return class reference
    F->>C: $new()
    C-->>F: Return new instance
    F->>I: get_flag(1337)
    I-->>F: Return flag string
    F->>F: console.log(flag)
```

Sources: `Frida 0x4/Solution/Solution.md:38-46`, `Frida 0x4/Solution/Solution.md:67-87`

## Frida Implementation

To create a class instance in Frida, we follow these steps:

1. Get a reference to the target class using `Java.use()`
2. Create a new instance using the `$new()` method
3. Call methods on this instance

### Key Frida Methods

| Method | Description |
|--------|-------------|
| `Java.use(className)` | Gets a reference to a Java class by its fully qualified name |
| `classRef.$new()` | Creates a new instance of the specified class |
| `instance.methodName()` | Calls a method on the instance |

Sources: `Frida 0x4/Solution/Solution.md:38-46`

## Challenge Solution

The solution involves creating a script that:
1. Gets a reference to the `Check` class
2. Creates a new instance of the class
3. Calls the `get_flag` method with parameter `1337`
4. Logs the returned flag

```mermaid
flowchart LR
    subgraph "Frida Script Solution"
        A["Java.perform()"] --> B["Java.use('com.ad2001.frida0x4.Check')"]
        B --> C["check.$new()"]
        C --> D["check_obj.get_flag(1337)"]
        D --> E["console.log(flag)"]
    end
```

Sources: `Frida 0x4/Solution/Solution.md:78-87`

## Technical Details

When we examine the `Check` class, we find the `get_flag` method which expects an integer parameter. The method implements a basic XOR decryption using the key `15` to decode a string, but only if the provided parameter equals `1337`.

The method signature is:
```
String get_flag(int i)
```

Since this is a non-static method, we must first create an instance of the `Check` class before we can call it.

Sources: `Frida 0x4/Solution/Solution.md:21-23`, `Frida 0x4/Solution/Solution.md:29-34`

## Challenge in Learning Context

Challenge 0x4 represents a significant step in the Frida learning progression, moving from basic hooking and static method calls to object instantiation and method invocation.

```mermaid
flowchart LR
    subgraph "Frida Learning Progression"
        A["Basic Hooking<br>(Challenge 0x1-0x3)"] --> B["Object Manipulation<br>(Challenge 0x4-0x7)"] --> C["Native Instrumentation<br>(Challenge 0x8-0xB)"]
        
        subgraph "Object Manipulation"
            B1["Challenge 0x4<br>Creating Class Instances"] --> B2["Challenge 0x5<br>Method Invocation"]
            B2 --> B3["Challenge 0x6<br>Object Arguments"]
            B3 --> B4["Challenge 0x7<br>Constructor Hooking"]
        end
        
        style B1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    end
```

Sources: `README.md:12-23`

## Conclusion

Challenge 0x4 teaches how to:
1. Analyze an Android application to find relevant classes
2. Create instances of Java classes using Frida
3. Call non-static methods on those instances
4. Retrieve and use the return values from these methods

This knowledge forms the foundation for more advanced Java object manipulation in subsequent challenges.

Sources: `README.md`, `Frida 0x4/Solution/Solution.md`

---

# Page: Challenge 0x5: Method Invocation on Existing Instances

# Challenge 0x5: Method Invocation on Existing Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x5/Challenge 0x5.apk](Frida 0x5/Challenge 0x5.apk)
- [Frida 0x5/Solution/Solution.md](Frida 0x5/Solution/Solution.md)
- [Frida 0x5/Solution/images/1.png](Frida 0x5/Solution/images/1.png)
- [Frida 0x5/Solution/images/2.png](Frida 0x5/Solution/images/2.png)
- [Frida 0x5/Solution/images/3.png](Frida 0x5/Solution/images/3.png)
- [Frida 0x5/Solution/images/4.png](Frida 0x5/Solution/images/4.png)
- [Frida 0x5/Solution/images/5.png](Frida 0x5/Solution/images/5.png)
- [Frida 0x5/Solution/images/6.png](Frida 0x5/Solution/images/6.png)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Overview

This document explains Challenge 0x5 of the Frida-Labs repository, which focuses on invoking methods on existing Java object instances in Android applications using Frida. Unlike previous challenges where we created new instances, this challenge demonstrates how to locate and interact with objects that are already instantiated in the application's memory.

This challenge builds upon knowledge from previous challenges, particularly [Challenge 0x4: Creating Class Instances](#3.4), but shifts focus to working with existing objects rather than creating new ones.

## Challenge Description

In Challenge 0x5, we need to:

1. Locate an existing instance of the `MainActivity` class in the running Android application
2. Invoke a specific method (`flag`) on this instance, passing the required parameter
3. Understand why creating a new instance of an Android component like `MainActivity` directly is problematic

The goal is to obtain a flag by calling the `flag()` method with the correct parameter on an existing instance of `MainActivity`.

```mermaid
graph TD
    subgraph "Challenge Objective"
        A["Find existing MainActivity instance"] --> B["Call flag() method with parameter 1337"]
        B --> C["Get flag displayed in TextView"]
    end
```

Sources: `Frida 0x5/Solution/Solution.md`

## The Problem with Creating New Activity Instances

In Challenge 0x4, we created new instances of Java classes directly. However, Android components like Activities have special requirements:

```mermaid
flowchart LR
    subgraph "Android Component Instantiation"
        direction TB
        A["Android System"] -->|"Creates and manages"| B["Activity Instances"]
        C["Activity Context"] -->|"Required by"| B
        D["UI Thread / Looper"] -->|"Required by"| B
        E["Application Lifecycle"] -->|"Controls"| B
    end
    
    subgraph "Frida Script"
        F["Direct $new() creation"] -->|"Missing context and lifecycle"| G["Crashes Application"]
    end
```

When we try to create a new instance of `MainActivity` and call its methods directly, the application crashes because:

1. Android components (Activities, Services, etc.) depend on the application context
2. UI components require a specific thread with an associated Looper
3. Activities are part of the larger Android application lifecycle
4. Creating a new Activity instance bypasses the proper initialization process

Instead, we need to find the already existing instance of `MainActivity` that was properly initialized by the Android system.

Sources: `Frida 0x5/Solution/Solution.md:53-61`

## The Solution: Java.choose API

Frida provides the `Java.choose` API to enumerate instances of a specified Java class at runtime. This is the perfect solution for our challenge.

```mermaid
flowchart TD
    A["Java.performNow()"] -->|"Execute in Java VM context"| B
    B["Java.choose('ClassName')"] -->|"Searches memory"| C["Finds all instances of specified class"]
    C --> D["onMatch callback"]
    C --> E["onComplete callback"]
    D -->|"For each instance found"| F["Process instance"]
    E -->|"When search completes"| G["Cleanup tasks"]
```

The key components of this API are:

1. `Java.performNow()`: Executes JavaScript code within the Java runtime context immediately
2. `Java.choose(className, callbacks)`: Enumerates through instances of the specified Java class
3. `onMatch` callback: Executed for each matching instance found
4. `onComplete` callback: Executed when the search is complete

Sources: `Frida 0x5/Solution/Solution.md:65-93`

## Implementation

To solve this challenge, we need to:

1. Find the package name, class name, and method to call
2. Use `Java.choose` to find the existing `MainActivity` instance
3. Call the `flag()` method with the parameter 1337

### Identifying Target Information

From reverse engineering the application, we determine:

- Package name: `com.ad2001.frida0x5`
- Class name: `MainActivity`
- Method name: `flag`
- Required parameter: `1337` (integer)

The method needs this specific parameter to bypass an if-check in the code.

Sources: `Frida 0x5/Solution/Solution.md:15-24`

### Frida Script Solution

Here's the complete solution script:

```javascript
Java.performNow(function() {
  Java.choose('com.ad2001.frida0x5.MainActivity', {
    onMatch: function(instance) {
      console.log("Instance found");
      instance.flag(1337);
    },
    onComplete: function() {}
  });
});
```

This script:
1. Uses `Java.performNow()` to execute our code in the Java runtime context
2. Uses `Java.choose()` to find instances of the `MainActivity` class
3. When an instance is found, the `onMatch` callback is triggered
4. Inside `onMatch`, we call the `flag()` method on the instance, passing 1337 as the parameter
5. The `onComplete` callback is left empty as we don't need any cleanup

Sources: `Frida 0x5/Solution/Solution.md:142-151`

## Java.choose API Deep Dive

### Understanding the Callbacks

The `Java.choose` API uses two important callbacks:

| Callback | Purpose | Parameters |
|----------|---------|------------|
| `onMatch` | Called for each instance of the specified class found in memory | The instance as its parameter |
| `onComplete` | Called after the search is complete | None |

The `onMatch` callback is where we interact with the found instances. It receives the current instance as its parameter, which we can use to call methods, access properties, etc.

### Syntax Pattern

```javascript
Java.performNow(function() {
  Java.choose('package.name.ClassName', {
    onMatch: function(instance) {
      // Do something with the instance
    },
    onComplete: function() {
      // Perform cleanup or final operations
    }
  });
});
```

Sources: `Frida 0x5/Solution/Solution.md:73-92`

## Troubleshooting

When working with `Java.choose`, you might encounter these common issues:

1. **Application crashes**: This might happen on some emulators or older Frida versions. Try using a physical device or newer emulator.

2. **No instances found**: Make sure the application is fully loaded and the class you're targeting has been instantiated. Activities might not be instantiated until they're shown on screen.

3. **Method access errors**: Ensure you're calling public methods or use Java reflection for accessing private methods.

Sources: `Frida 0x5/Solution/Solution.md:126-135`

## Comparison with Previous Approaches

To illustrate the difference between directly creating instances (Challenge 0x4) and finding existing instances (Challenge 0x5):

| Approach | Use Case | Code Pattern | Limitations |
|----------|----------|--------------|-------------|
| Create New Instance<br>(Challenge 0x4) | Regular Java classes | `var class = Java.use("package.ClassName")` <br> `var instance = class.$new()` | Cannot reliably create Android components |
| Find Existing Instance<br>(Challenge 0x5) | System components<br>Singletons<br>UI elements | `Java.choose("package.ClassName", {...})` | Only works with instances that already exist |

## Key Takeaways

1. **Android Component Lifecycle**: Android components like Activities have a complex lifecycle and shouldn't be instantiated directly via Frida.

2. **Finding Existing Instances**: `Java.choose` allows us to find and interact with instances that already exist in memory.

3. **Method Invocation**: Once we have a reference to an instance, we can invoke methods on it just like we would on instances we create.

4. **Callback Pattern**: Frida often uses JavaScript callbacks to handle asynchronous operations and iterate through results.

## Conclusion

Challenge 0x5 teaches a crucial Frida skill: interacting with existing instances rather than creating new ones. This is particularly important when working with Android components that are managed by the system.

This knowledge builds upon previous challenges and prepares for [Challenge 0x6: Method with Object Argument](#3.6), where we'll learn to pass object arguments to methods.

Sources: `README.md:13-19`, `Frida 0x5/Solution/Solution.md`

---

# Page: Challenge 0x6: Method with Object Argument

# Challenge 0x6: Method with Object Argument

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x6/Challenge 0x6.apk](Frida 0x6/Challenge 0x6.apk)
- [Frida 0x6/Solution/Solution.md](Frida 0x6/Solution/Solution.md)
- [Frida 0x6/Solution/images/1.png](Frida 0x6/Solution/images/1.png)
- [Frida 0x6/Solution/images/2.png](Frida 0x6/Solution/images/2.png)
- [Frida 0x6/Solution/images/3.png](Frida 0x6/Solution/images/3.png)
- [Frida 0x6/Solution/images/4.png](Frida 0x6/Solution/images/4.png)
- [Frida 0x6/Solution/images/5.jpg](Frida 0x6/Solution/images/5.jpg)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page covers the sixth challenge in the Frida-Labs series, which focuses on invoking a method with an object argument using Frida. This challenge builds upon concepts from previous challenges and introduces techniques for creating and passing objects as arguments to methods. For basic method invocation on existing instances, see [Challenge 0x5](#3.5).

## Challenge Overview

Challenge 0x6 presents an Android application where the goal is to decrypt and display a flag that is hidden behind a method requiring an object parameter. The challenge demonstrates how Frida can be used to not only create and configure Java objects but also pass them as arguments to method calls.

The application appears blank when launched, and the flag-revealing functionality is inaccessible through normal user interaction, requiring dynamic instrumentation to extract the flag.

Sources: [README.md:16-18](), [Frida 0x6/Solution/Solution.md:9-15]()

## Understanding the Target Application

When analyzing the application using a tool like jadx, we find that the application has a `get_flag()` method in the `MainActivity` class that is not called anywhere in the application flow. This method takes a parameter of type `Checker`, and the flag is revealed only when specific conditions are met:

- The method accepts a `Checker` object as its argument
- The flag is decrypted only if the `Checker` object has `num1` equal to 1234 and `num2` equal to 4321

The `Checker` class is a simple class with two instance variables: `num1` and `num2`.

```mermaid
classDiagram
    class "MainActivity" {
        +get_flag(Checker A)
    }
    
    class "Checker" {
        +int num1
        +int num2
    }
    
    "MainActivity" ..> "Checker" : uses
```

Sources: [Frida 0x6/Solution/Solution.md:16-36]()

## Challenge Requirements

To solve this challenge, we need to:

1. Obtain an instance of the `MainActivity` class
2. Create a new instance of the `Checker` class
3. Set the required values (`num1` = 1234, `num2` = 4321) on the `Checker` instance
4. Invoke the `get_flag()` method on the `MainActivity` instance, passing our configured `Checker` object as an argument

```mermaid
sequenceDiagram
    participant "Frida Script" as FS
    participant "MainActivity" as MA
    participant "Checker" as CH
    
    FS->>CH: Create new instance
    FS->>CH: Set num1 = 1234
    FS->>CH: Set num2 = 4321
    FS->>MA: Find running instance
    FS->>MA: Call get_flag(Checker)
    MA->>MA: Check if Checker.num1 == 1234 && Checker.num2 == 4321
    MA->>MA: Decrypt flag and display
```

Sources: [Frida 0x6/Solution/Solution.md:38-46]()

## Solving the Challenge with Frida

### Creating the Checker Object

First, we need to create an instance of the `Checker` class and set the required field values:

```javascript
var checker = Java.use("com.ad2001.frida0x6.Checker");
var checker_obj = checker.$new();  // Create a new Checker instance
checker_obj.num1.value = 1234;     // Set num1 to 1234
checker_obj.num2.value = 4321;     // Set num2 to 4321
```

The `Java.use()` function is used to get a reference to the Java class, and `$new()` is used to create a new instance of that class. The field values are set using the `.value` property.

Sources: [Frida 0x6/Solution/Solution.md:49-69]()

### Finding the MainActivity Instance

To call a method on the `MainActivity`, we need to get a reference to the existing instance. We can use `Java.choose()` for this purpose:

```javascript
Java.performNow(function() {
  Java.choose('com.ad2001.frida0x6.MainActivity', {
    onMatch: function(instance) {
      console.log("Instance found");
      // Use the instance here
    },
    onComplete: function() {}
  });
});
```

The `Java.choose()` function scans the Java heap for instances of the specified class and allows us to operate on them.

Sources: [Frida 0x6/Solution/Solution.md:71-83]()

### Putting It All Together

Finally, we can combine these steps to create a complete solution:

```javascript
Java.performNow(function() {
  Java.choose('com.ad2001.frida0x6.MainActivity', {
    onMatch: function(instance) {
      console.log("Instance found");
      
      var checker = Java.use("com.ad2001.frida0x6.Checker");
      var checker_obj = checker.$new();  // Create a new Checker instance
      checker_obj.num1.value = 1234;     // Set num1 to 1234
      checker_obj.num2.value = 4321;     // Set num2 to 4321
      
      instance.get_flag(checker_obj);    // Call the method with our object
    },
    onComplete: function() {}
  });
});
```

When this script is executed, Frida will:
1. Find an instance of `MainActivity`
2. Create and configure a `Checker` object
3. Call the `get_flag()` method with our `Checker` object
4. The method will verify the conditions and reveal the flag

Sources: [Frida 0x6/Solution/Solution.md:104-122]()

## Frida Execution Flow

The diagram below illustrates how Frida interacts with the Android application to solve this challenge:

```mermaid
flowchart TD
    subgraph "Frida Runtime"
        A["Java.performNow()"] --> B["Java.choose('MainActivity')"]
        B --> C["onMatch callback"]
        C --> D["Java.use('Checker')"]
        D --> E["Create checker_obj"]
        E --> F["Set num1=1234, num2=4321"]
        F --> G["Call instance.get_flag(checker_obj)"]
    end
    
    subgraph "Android Application"
        H["MainActivity instance"] --> I["get_flag() method"]
        J["New Checker instance"] --> K["num1 = 1234"]
        J --> L["num2 = 4321"]
        I --> M{"Check values"}
        M -->|"Values match"| N["Decrypt flag"]
        N --> O["Display flag"]
    end
    
    G -.-> I
    F -.-> J
    J -.-> I
```

Sources: [Frida 0x6/Solution/Solution.md:104-134]()

## Key Technical Concepts

### Object Creation in Frida

When working with Java objects in Frida, several key functions are used:

| Function | Description |
|----------|-------------|
| `Java.use(className)` | Gets a reference to a Java class that can be used to call static methods or create new instances |
| `$new()` | Creates a new instance of a Java class |
| `instance.fieldName.value` | Gets or sets the value of a field on a Java object |
| `Java.choose(className, callbacks)` | Searches for instances of a specified class in the Java heap |
| `Java.performNow(callback)` | Ensures that the JavaScript function is executed on the main thread |

### Object Arguments

When passing objects as arguments to methods using Frida:
1. The object must be of the correct type expected by the method
2. Any required fields or properties must be properly configured
3. The object must exist in the same Java context (to avoid type mismatches)

Sources: [Frida 0x6/Solution/Solution.md:49-122]()

## Comparison with Previous Challenges

Challenge 0x6 builds upon techniques learned in previous challenges:

```mermaid
flowchart LR
    A["Challenge 0x1\nBasic Method Hooking"] --> B["Challenge 0x2\nCalling Static Methods"]
    B --> C["Challenge 0x3\nChanging Variable Values"]
    C --> D["Challenge 0x4\nCreating Class Instances"]
    D --> E["Challenge 0x5\nMethod Invocation\non Existing Instances"]
    E --> F["Challenge 0x6\nMethod with\nObject Argument"]
    
    style F fill:#f5f5f5,stroke:#333,stroke-width:2px
```

This challenge extends our knowledge of Frida by teaching us how to:
- Create instances of specific Java classes
- Configure object properties
- Pass custom objects as arguments to methods
- Chain these operations in a single Frida script

Sources: [README.md:13-19]()

## Summary

Challenge 0x6 demonstrates Frida's powerful capability to create, configure, and use Java objects as parameters to method calls. This is particularly useful in scenarios where you need to bypass checks that depend on specific object configurations or when you need to simulate complex interactions that require structured data.

Key takeaways from this challenge:
1. Frida can create new instances of Java classes using `Java.use()` and `$new()`
2. Object properties can be set using the `.value` property
3. Objects created by Frida can be passed as arguments to methods
4. This technique can be used to bypass security checks that depend on object state

This approach is widely applicable for analyzing Android applications that use object-oriented design patterns and implement security checks based on object state or configuration.

Sources: [Frida 0x6/Solution/Solution.md:38-134]()

---

# Page: Challenge 0x7: Constructor Hooking

# Challenge 0x7: Constructor Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x7/Challenge 0x7.apk](Frida 0x7/Challenge 0x7.apk)
- [Frida 0x7/Solution/Solution.md](Frida 0x7/Solution/Solution.md)
- [Frida 0x7/Solution/images/1.png](Frida 0x7/Solution/images/1.png)
- [Frida 0x7/Solution/images/2.png](Frida 0x7/Solution/images/2.png)
- [Frida 0x7/Solution/images/3.png](Frida 0x7/Solution/images/3.png)
- [Frida 0x7/Solution/images/4.jpg](Frida 0x7/Solution/images/4.jpg)
- [Frida 0x7/Solution/images/5.jpg](Frida 0x7/Solution/images/5.jpg)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents Challenge 0x7 of the Frida-Labs repository, which focuses on hooking Java constructors using Frida. This challenge builds upon the techniques learned in previous challenges, specifically extending the Java object manipulation skills from Challenge 0x5 (Method Invocation on Existing Instances) by introducing constructor hooking. For information about method invocation on existing instances, see [Challenge 0x5: Method Invocation on Existing Instances](#3.5).

## Purpose and Scope

Challenge 0x7 serves to:
- Introduce the concept of hooking Java constructors using Frida
- Demonstrate how to intercept and modify constructor parameters at runtime
- Provide practical experience with the `$init` implementation method in Frida
- Present multiple approaches to solve constructor-related challenges

Sources: [Frida 0x7/Solution/Solution.md:9-11](), [README.md:19]()

## Challenge Overview

The challenge presents an Android application with a flag that is protected by a condition check inside a method. To obtain the flag, we need to satisfy a condition that requires two integer values to be greater than 512. These values are set in a constructor of a `Checker` class, but the default values don't satisfy the condition. The task is to manipulate these values using Frida.

```mermaid
flowchart TD
    subgraph "Challenge 0x7 Structure"
        A["MainActivity"] --> B["Checker Class"]
        B --> C["Constructor sets num1, num2 values"]
        A --> D["flag() method"]
        D --> E["Condition check: if (num1 > 512 && num2 > 512)"]
        E -- "false" --> F["No Flag"]
        E -- "true" --> G["Flag Revealed"]
    end
```

Sources: [Frida 0x7/Solution/Solution.md:15-19](), [Frida 0x7/Solution/Solution.md:21-24]()

## Application Analysis

When analyzing the application using a tool like JADX, we can observe the following key components:

1. **MainActivity**: Contains the main application logic and a method called `flag()`
2. **Checker Class**: A class with a constructor that takes two integer parameters and assigns them to instance variables `num1` and `num2`
3. **Flag Logic**: The `flag()` method checks if both `num1` and `num2` values are greater than 512 to reveal the flag

The crucial code in this challenge is the `flag()` method, which contains the condition check:

```
public void flag(Checker A) throws NoSuchPaddingException, NoSuchAlgorithmException, InvalidKeyException, IllegalBlockSizeException, BadPaddingException {
    if (A.num1 > 512 && 512 < A.num2) {
        // Code that reveals the flag
    }
}
```

The `Checker` class constructor initializes the instance with values that don't satisfy this condition.

Sources: [Frida 0x7/Solution/Solution.md:19-33]()

## Constructor Hooking Concepts

Constructor hooking in Frida allows you to intercept the creation of an object and modify its initialization process.

```mermaid
flowchart LR
    subgraph "Constructor Hooking Process"
        A["Application creates object\nwith 'new' keyword"] --> B["Frida intercepts\nconstructor call"]
        B --> C["Hook implementation\nexecutes custom code"]
        C --> D["Original constructor called\nwith modified parameters"]
        D --> E["Modified object\nreturned to application"]
    end
```

In Frida, constructor hooking uses the special `$init` implementation method to intercept constructor calls. Unlike regular method hooking, which uses the method name, constructor hooks target the special method name `$init`.

Key concepts about constructor hooking:
- The `$init` keyword refers to the constructor in Frida
- You can modify parameters before passing them to the original constructor
- You can call the original constructor using `this.$init()`
- You must properly handle all constructor arguments

Sources: [Frida 0x7/Solution/Solution.md:69-80](), [Frida 0x7/Solution/Solution.md:64-68]()

## Solution Approaches

There are two main approaches to solve this challenge:

### Approach 1: Creating a New Instance

This approach involves:
1. Finding an instance of `MainActivity`
2. Creating a new `Checker` object with values > 512
3. Calling the `flag()` method with this new object

```mermaid
flowchart TD
    subgraph "Approach 1: Creating New Instance"
        A1["Use Java.choose to find\nMainActivity instance"] --> B1["Create new Checker instance\nwith values > 512"]
        B1 --> C1["Call flag() method with\nnew Checker object"]
        C1 --> D1["Flag revealed"]
    end
```

### Approach 2: Hooking the Constructor

This approach involves:
1. Hooking the `Checker` class constructor (`$init`)
2. Modifying the parameters passed to the constructor to be > 512
3. Allowing the original application flow to continue with modified values

```mermaid
flowchart TD
    subgraph "Approach 2: Constructor Hooking"
        A2["Hook Checker.$init\nimplementation"] --> B2["Intercept constructor call"]
        B2 --> C2["Call original constructor\nwith values > 512"]
        C2 --> D2["Application continues\nwith modified object"]
        D2 --> E2["flag() method called\nautomatically by app"]
        E2 --> F2["Flag revealed"]
    end
```

Sources: [Frida 0x7/Solution/Solution.md:35-56](), [Frida 0x7/Solution/Solution.md:84-112]()

## Implementation Details

### Approach 1: Creating a New Instance Implementation

The script for creating a new instance looks like this:

```javascript
Java.performNow(function() {
  Java.choose('com.ad2001.frida0x7.MainActivity', {
    onMatch: function(instance) {
      console.log("Instance found");
      
      var checker = Java.use("com.ad2001.frida0x7.Checker");
      var checker_obj = checker.$new(600, 600); // Class Object with values > 512
      instance.flag(checker_obj); // invoking the flag method
    },
    onComplete: function() {}
  });
});
```

Key points:
- Uses `Java.choose()` to find a `MainActivity` instance
- Uses `Java.use()` to get a reference to the `Checker` class
- Creates a new instance with `$new(600, 600)` where both values > 512
- Calls the `flag()` method with the new instance

### Approach 2: Constructor Hooking Implementation

The script for hooking the constructor looks like this:

```javascript
Java.perform(function() {
  var a = Java.use("com.ad2001.frida0x7.Checker");
  a.$init.implementation = function(param1, param2) {
    // Call original constructor with modified values
    this.$init(600, 600);
  }
});
```

Key points:
- Uses `Java.use()` to get a reference to the `Checker` class
- Overrides the `$init` implementation to intercept constructor calls
- Calls the original constructor (`this.$init()`) with modified values
- Must use `-l` option when launching Frida to load the script before the constructor is called

Sources: [Frida 0x7/Solution/Solution.md:41-55](), [Frida 0x7/Solution/Solution.md:98-103]()

## Technical Limitations

It's important to note that Constructor Hooking has a limitation on ARM64 devices. According to the Frida GitHub issue #1575, constructor hooking doesn't work properly on ARM64 architecture. This is a known limitation that should be considered when applying this technique.

The explanation and issue reference are provided in the solution:

```
Note: This doesn't work for ARM64 devices - https://github.com/frida/frida/issues/1575
```

Sources: [Frida 0x7/Solution/Solution.md:65-66]()

## Constructor Hooking Template

For reference, here's a general template for hooking a constructor with Frida:

```javascript
Java.perform(function() {
  var classReference = Java.use("package_name.class");
  classReference.$init.implementation = function(args){
    // Custom code here
    
    // Call original constructor (optional)
    this.$init(modified_args);
    
    // Additional custom code here
  }
});
```

This template can be adapted for various constructor hooking scenarios beyond this specific challenge.

Sources: [Frida 0x7/Solution/Solution.md:69-79]()

## Comparison of Approaches

| Approach | Advantages | Disadvantages |
|----------|------------|---------------|
| Creating New Instance | • Works on all architectures including ARM64<br>• More direct control over object creation<br>• Can be used after application has started | • Requires finding existing instances<br>• More code required<br>• May not work if flag method has side effects |
| Constructor Hooking | • Integrates with normal application flow<br>• Simpler script<br>• Affects all future instances created by app | • Doesn't work on ARM64 devices<br>• Must be loaded before constructor is called<br>• Less flexible for one-time operations |

Sources: [Frida 0x7/Solution/Solution.md:35-112]()

## Conclusion

Challenge 0x7 introduces an important Frida technique: constructor hooking. This technique allows for modifying object initialization at runtime, which is a powerful capability for mobile application testing and security research.

By learning both approaches (creating new instances and hooking constructors), you gain versatility in how you can modify application behavior. Understanding when to use each approach is key to effective mobile application analysis and manipulation.

This challenge builds on previous skills while introducing new concepts that will be essential for more advanced challenges in the Frida-Labs progression.

Sources: [Frida 0x7/Solution/Solution.md:1-114](), [README.md:12-23]()

---

# Page: Challenge 0x8: Native Hooking Introduction

# Challenge 0x8: Native Hooking Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x8/Solution/Solution.md](Frida 0x8/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains Challenge 0x8 in the Frida-Labs series, which introduces the concept of native hooking in Android applications. It marks the transition from Java-based hooking (covered in Challenges 0x1-0x7) to native code instrumentation. This challenge specifically focuses on hooking functions within native libraries (.so files) using Frida's Interceptor API.

For information about Java-based hooking techniques, see [Challenge Progression](#2.2). For more advanced native hooking techniques, see [Native Code Instrumentation](#2.3).

Sources: [README.md:19-20](), [Frida 0x8/Solution/Solution.md:1-9]()

## Prerequisites

Before attempting this challenge, you should have:

- Basic knowledge of reverse engineering using tools like jadx
- Understanding of Java code
- Ability to write simple JavaScript
- Familiarity with Android Debug Bridge (adb)
- A rooted Android device or emulator
- Basic understanding of x86/ARM64 assembly language and reverse engineering concepts

Sources: [Frida 0x8/Solution/Solution.md:1-9]()

## Native Code in Android Applications

### What are Native Libraries

In Android applications, native code refers to code written in languages like C and C++ that runs directly on the device's processor. These native components are compiled into shared object files (.so) and are typically used for:

- Performance-critical components
- Leveraging existing C/C++ codebases
- Hardware-specific optimizations
- Low-level system interactions

Native libraries are loaded at runtime using `System.loadLibrary()` and interact with Java code through the Java Native Interface (JNI).

```mermaid
flowchart TD
    subgraph "Android Application"
        JVM["JVM (Java Layer)"] -- "JNI" --> NativeLib["Native Libraries (.so)"]
        
        subgraph "Java Components"
            JavaClass["Java Classes"]
            NativeDecl["Native Method Declarations"]
        end
        
        subgraph "Native Components"
            Functions["C/C++ Functions"]
            JNIFunctions["JNI Function Implementations"]
        end
        
        JavaClass --> NativeDecl
        NativeDecl -- "Maps to" --> JNIFunctions
        JNIFunctions --> Functions
    end
```

Sources: [Frida 0x8/Solution/Solution.md:12-14](), [Frida 0x8/Solution/Solution.md:27-33]()

## Challenge Overview

Challenge 0x8 involves an Android application that uses a native library to verify user input. The application's UI consists of an EditText field and a button. When the user enters text and clicks the button, the application passes this input to a native function called `cmpstr` in the `libfrida0x8.so` library.

### Application Flow

```mermaid
sequenceDiagram
    participant UI as "Application UI"
    participant Java as "MainActivity.java"
    participant Native as "libfrida0x8.so"
    participant Libc as "libc.so"
    
    UI->>Java: User enters input text
    UI->>Java: User clicks button
    Java->>Native: cmpstr(inputText)
    Native->>Libc: strcmp(inputText, password)
    Libc-->>Native: Return comparison result
    Native-->>Java: Return 1 if strings match, 0 otherwise
    Java->>UI: Display success or failure message
```

### Application Structure

The application consists of two main components:

1. **Java Component**: Contains the UI elements and calls the native function
2. **Native Component**: Implements the `cmpstr` function that performs string comparison

Sources: [Frida 0x8/Solution/Solution.md:14-60]()

## Native Hooking with Frida

### The Interceptor API

To hook native functions with Frida, we use the `Interceptor.attach()` API, which allows us to intercept function calls at the native level. The basic structure of this API is:

```javascript
Interceptor.attach(targetAddress, {
    onEnter: function (args) {
        // Executed when entering the function
        // 'args' contains the function arguments
    },
    onLeave: function (retval) {
        // Executed when leaving the function
        // 'retval' contains the return value
    }
});
```

Sources: [Frida 0x8/Solution/Solution.md:190-204]()

### Finding Function Addresses

Before hooking a native function, we need to find its memory address. Frida provides several APIs for this purpose:

1. **Module.enumerateExports()**: Lists all exported functions from a module
2. **Module.getExportByName()**: Gets the address of a specific exported function
3. **Module.findExportByName()**: Similar to getExportByName() but returns null if not found
4. **Module.getBaseAddress()**: Gets the base address of a module, which can be used with an offset
5. **Module.enumerateImports()**: Lists all imported functions used by a module

```mermaid
flowchart TD
    subgraph "Finding Function Addresses"
        ModuleName["Module Name (e.g., 'libc.so')"]
        FunctionName["Function Name (e.g., 'strcmp')"]
        
        ModuleName --> Exports["Module.enumerateExports()"]
        ModuleName --> Imports["Module.enumerateImports()"]
        ModuleName --> Base["Module.getBaseAddress()"]
        
        ModuleName -- "+" --> GetExport["Module.getExportByName()"]
        FunctionName -- "+" --> GetExport
        
        ModuleName -- "+" --> FindExport["Module.findExportByName()"]
        FunctionName -- "+" --> FindExport
        
        Exports --> Address["Function Address"]
        Imports --> Address
        GetExport --> Address
        FindExport --> Address
        
        Base -- "+" --> ManualOffset["Manual Offset Calculation"]
        ManualOffset --> Address
    end
```

Sources: [Frida 0x8/Solution/Solution.md:209-215](), [Frida 0x8/Solution/Solution.md:225-286]()

### Reading Memory in Frida

Frida provides the `Memory.readUtf8String()` API to read null-terminated UTF-8 strings from memory. This is particularly useful for accessing string arguments passed to functions like `strcmp`.

```javascript
var stringValue = Memory.readUtf8String(addressPointer);
```

Sources: [Frida 0x8/Solution/Solution.md:356-369]()

## Solution Approach

### Understanding the Target Application

The challenge application:

1. Takes user input from an EditText field
2. Passes this input to the native function `cmpstr`
3. Displays a success message with the flag if the input is correct

In the native library (`libfrida0x8.so`), the `cmpstr` function:

1. Takes the input string and converts it from a Java string to a C string
2. Has a hardcoded string that is transformed character by character
3. Compares the input with the transformed string using `strcmp`
4. Returns 1 if the strings match, 0 otherwise

Sources: [Frida 0x8/Solution/Solution.md:108-134]()

### Hooking Strategy

To solve this challenge, we need to:

1. Find the address of the `strcmp` function used by the native library
2. Hook this function to intercept its calls
3. Read both string arguments to discover the expected input (flag)
4. Filter the hook to target only the relevant `strcmp` call

```mermaid
flowchart TD
    subgraph "Solution Strategy"
        FindAddress["Find strcmp address with<br>Module.findExportByName()"]
        HookFunction["Hook function with<br>Interceptor.attach()"]
        OnEnter["onEnter: Read both string arguments"]
        Filter["Filter to target specific strcmp call"]
        ExtractFlag["Extract flag from second argument"]
        
        FindAddress --> HookFunction
        HookFunction --> OnEnter
        OnEnter --> Filter
        Filter --> ExtractFlag
    end
```

Sources: [Frida 0x8/Solution/Solution.md:287-302]()

### Implementation

The implementation involves the following steps:

1. Find the address of the `strcmp` function in the `libc.so` library:
   ```javascript
   var strcmp_adr = Module.findExportByName("libc.so", "strcmp");
   ```

2. Attach the Interceptor to this address:
   ```javascript
   Interceptor.attach(strcmp_adr, {
       onEnter: function (args) {
           // Code to handle function entry
       },
       onLeave: function (retval) {
           // Code to handle function exit
       }
   });
   ```

3. In the `onEnter` callback, read both string arguments:
   ```javascript
   var arg0 = Memory.readUtf8String(args[0]); // First argument
   var flag = Memory.readUtf8String(args[1]); // Second argument
   ```

4. Filter the hook to target the specific `strcmp` call related to our input:
   ```javascript
   if (arg0.includes("Hello")) {
       console.log("Input: " + arg0);
       console.log("The flag is: " + flag);
   }
   ```

Sources: [Frida 0x8/Solution/Solution.md:403-437]()

## Architecture-Specific Considerations

When hooking native functions, it's important to understand that different CPU architectures use different calling conventions:

| Architecture | Parameter Passing | Return Value |
|--------------|-------------------|-------------|
| ARM          | r0, r1, r2, r3, stack | r0 |
| ARM64        | x0, x1, x2, x3, ..., x7, stack | x0 |
| x86          | stack (reverse order) | eax |
| x86_64       | rdi, rsi, rdx, rcx, r8, r9, stack | rax |

Sources: [Frida 0x8/Solution/Solution.md:291-293]()

## Key Takeaways

1. Native hooking allows for the interception of functions at the native level, which is useful for understanding and modifying the behavior of compiled code.

2. Frida provides powerful APIs (`Interceptor.attach()`, `Memory.readUtf8String()`) for working with native code.

3. Finding function addresses can be done through various methods, including:
   - `Module.enumerateExports()`
   - `Module.getExportByName()`
   - `Module.findExportByName()`
   - `Module.getBaseAddress()` + offset calculation
   - `Module.enumerateImports()`

4. When hooking native functions, it's important to consider architecture-specific calling conventions to correctly access arguments and return values.

5. Filtering hook callbacks is essential for targeting specific function calls when the function is used multiple times in the application.

This challenge serves as a foundation for the more advanced native hooking techniques covered in subsequent challenges ([Challenge 0x9](#3.9), [Challenge 0xA](#3.10), and [Challenge 0xB](#3.11)).

Sources: [Frida 0x8/Solution/Solution.md:437-438](), [README.md:20-23]()

---

# Page: Challenge 0x9: Changing Native Return Values

# Challenge 0x9: Changing Native Return Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x9/Solution/Images/1.png](Frida 0x9/Solution/Images/1.png)
- [Frida 0x9/Solution/Images/10.png](Frida 0x9/Solution/Images/10.png)
- [Frida 0x9/Solution/Solution.md](Frida 0x9/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to solve Challenge 0x9 of the Frida-Labs repository, which focuses on modifying the return values of native functions using Frida's Interceptor API. This challenge builds upon the basic native hooking concepts introduced in [Challenge 0x8: Native Hooking Introduction](#3.8) and serves as a foundation for more advanced native manipulation techniques covered in subsequent challenges.

Sources: [README.md:20-21](), [Frida 0x9/Solution/Solution.md:10-11]()

## Challenge Overview

Challenge 0x9 presents an Android application with a single button. When clicked, the app calls a native function `check_flag` from a library named `liba0x9.so`. This function returns an integer value that's compared with 1337. If they match, the app decrypts and displays the flag; otherwise, it shows "Try again". The goal is to use Frida to intercept the native function call and modify its return value to 1337.

```mermaid
flowchart TD
    subgraph "Challenge App Structure"
        A["MainActivity"] -->|"calls"| B["check_flag()"]
        B -->|"implemented in"| C["liba0x9.so"]
        B -->|"returns"| D[1]
        D -->|"compared with"| E[1337]
        E -->|"if equal"| F["Show Flag"]
        E -->|"if not equal"| G["Show 'Try again'"]
    end
```

Sources: [Frida 0x9/Solution/Solution.md:16-24]()

## Prerequisites

To successfully complete this challenge, you should have:

- Basic knowledge of reverse engineering with jadx
- Understanding of Java and native code interaction in Android
- Familiarity with basic x86/ARM64 assembly concepts
- Experience with previous Frida challenges
- A rooted Android device or emulator with Frida server running

Sources: [Frida 0x9/Solution/Solution.md:1-8]()

## Challenge Analysis

### Java Code Analysis

When analyzing the application with jadx, we can observe:

- A native function declaration for `check_flag` that takes no arguments and returns an integer
- The function is defined in the `a0x9` native library
- In the button click handler, the return value from `check_flag` is compared with 1337
- If the return value equals 1337, the app decrypts and displays the flag

```mermaid
sequenceDiagram
    participant User
    participant Button
    participant MainActivity
    participant "a0x9 Library"
    
    User->>Button: "Click"
    Button->>MainActivity: "onClick()"
    MainActivity->>+"a0x9 Library": "check_flag()"
    "a0x9 Library"-->>-MainActivity: "return 1"
    MainActivity->>MainActivity: "Compare return value with 1337"
    Note over MainActivity: Return value (1) != 1337
    MainActivity->>User: "Display 'Try again'"
```

Sources: [Frida 0x9/Solution/Solution.md:20-24]()

### Native Library Analysis

Using Ghidra to analyze the `liba0x9.so` library reveals:

- The `check_flag` function has a simple implementation
- It just returns 1 (not 1337 as required)
- The function's full symbol name in the native library is `Java_com_ad2001_a0x9_MainActivity_check_1flag`

This simple implementation makes our task clear - we need to intercept the function call and modify its return value from 1 to 1337.

Sources: [Frida 0x9/Solution/Solution.md:30-36]()

## Frida Interception Technique

To change the return value of a native function with Frida, we use the `Interceptor.attach()` API with an `onLeave` callback function. This allows us to modify the value that the function returns to its caller.

```mermaid
flowchart TD
    subgraph "Frida Interception Process"
        A["Android App"] -->|"calls"| B["Native Function"]
        B -->|"executes"| C["Function Logic"]
        C -->|"prepares to return"| D["Return Value (1)"]
        
        E["Frida Interceptor"] -->|"attaches to"| B
        E -->|"captures via onLeave"| D
        E -->|"modifies"| F["Modified Return Value (1337)"]
        F -->|"returned to"| A
    end
```

The interception process involves:

1. Finding the function's memory address using `Module.enumerateExports`
2. Attaching an Interceptor to this address
3. Implementing an `onLeave` callback to modify the return value

Sources: [Frida 0x9/Solution/Solution.md:40-51](), [Frida 0x9/Solution/Solution.md:71-75]()

## Solution Implementation

### Finding the Function Address

First, we need to locate the memory address of the native `check_flag` function:

```javascript
var check_flag = Module.enumerateExports("liba0x9.so")[0]['address']
```

This code retrieves the exports from the `liba0x9.so` library and gets the address of the first export, which is our target function.

Sources: [Frida 0x9/Solution/Solution.md:59]()

### Setting Up the Interceptor

Next, we attach the Interceptor to the function address:

```javascript
Interceptor.attach(check_flag, {
    onEnter: function () {
        // Function is being entered, nothing to do here
    },
    onLeave: function (retval) {
        console.log("Original return value: " + retval);
        retval.replace(1337)  // changing the return value to 1337
    }
});
```

The key components of this script are:

- `Interceptor.attach()` - Hooks the function at the specified address
- `onEnter` - Callback executed when the function is called (empty in this case)
- `onLeave` - Callback executed when the function is about to return
- `retval.replace(1337)` - Modifies the return value to 1337 instead of the original 1

Sources: [Frida 0x9/Solution/Solution.md:76-85]()

## Complete Solution Flow

The complete process for solving the challenge is:

1. Analyze the app using jadx to understand the check mechanism
2. Analyze the native library using Ghidra to understand the `check_flag` function
3. Create a Frida script to intercept the function and modify its return value
4. Run the script using Frida
5. Click the button in the app to trigger the check and display the flag

```mermaid
flowchart TD
    A["Start"] --> B["Analyze Java code\nwith jadx"]
    B --> C["Analyze native library\nwith Ghidra"]
    C --> D["Identify target function:\ncheck_flag returns 1"]
    D --> E["Create Frida script to\nintercept function and\nchange return value to 1337"]
    E --> F["Launch app and\ninject Frida script"]
    F --> G["Click button\nin app"]
    G --> H["Frida intercepts native call\nand changes return value"]
    H --> I["App compares modified\nreturn value (1337) with 1337"]
    I --> J["Flag is decrypted\nand displayed"]
    J --> K["Challenge completed"]
```

Sources: [Frida 0x9/Solution/Solution.md:88-98]()

## Key Technical Concepts

### Native Function Interception

When working with native code in Frida:

- Native functions are referenced by their memory address, not by name
- `Module.enumerateExports()` is used to find exported symbols in a native library
- Native function names follow a specific pattern: `Java_packagename_classname_methodname`
- Underscores in method names are replaced with `_1` in the native function name

### Return Value Modification

The `retval` object passed to the `onLeave` callback provides:

- The original return value of the function
- A `replace()` method to substitute a different value
- Type conversion is handled automatically by Frida

## Summary

Challenge 0x9 introduces a crucial technique in Frida's native hooking capabilities - the ability to modify return values from native functions. This skill is essential for many reverse engineering and application security testing scenarios where you need to bypass security checks or modify native code behavior without changing the application code.

This technique forms the foundation for more advanced native code manipulation covered in subsequent challenges, such as [Challenge 0xA: Calling Native Functions](#3.10).

Sources: [README.md:20-22](), [Frida 0x9/Solution/Solution.md:95-98]()

---

# Page: Challenge 0xA: Calling Native Functions

# Challenge 0xA: Calling Native Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0xA/Challenge 0xA.apk](Frida 0xA/Challenge 0xA.apk)
- [Frida 0xA/Solution/Solution.md](Frida 0xA/Solution/Solution.md)
- [Frida 0xA/Solution/images/1.png](Frida 0xA/Solution/images/1.png)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This documentation explains how to call native functions in Android applications using Frida. This challenge builds upon the knowledge from [Challenge 0x8: Native Hooking Introduction](#3.8) and [Challenge 0x9: Changing Native Return Values](#3.9), progressing from intercepting native functions to actively invoking them. For information about patching native code instructions, see [Challenge 0xB: Instruction Patching](#3.11).

## What are Native Functions?

Native functions in Android applications are implemented in C/C++ and compiled into shared libraries (`.so` files). Applications can access these functions through the Java Native Interface (JNI). Native code is commonly used for:

- Performance-critical operations
- Hardware access and low-level operations
- Implementing security-sensitive functionality 
- Leveraging existing C/C++ codebases

In Java/Kotlin code, native methods are declared with the `native` keyword, while the implementation resides in the native library.

Sources: [Frida 0xA/Solution/Solution.md:1-9](), [README.md:1-24]()

## Challenge Overview

In this challenge, we encounter an Android application that loads a native library `libfrida0xa.so` which contains:

1. A visible function that returns a string to the UI
2. A hidden function `get_flag()` that contains the flag but is never called by the application

The goal is to use Frida to locate and call this hidden native function.

### Challenge Architecture

```mermaid
graph TD
    app["Android App"] --> lib["libfrida0xa.so"]
    lib --> visibleFunc["stringFromJNI()"]
    lib --> hiddenFunc["get_flag()"]
    app --> visibleFunc
    fridaScript["Frida Script"] --> hiddenFunc
    
    subgraph "Application Layer"
        app
    end
    
    subgraph "Native Library"
        lib
        visibleFunc
        hiddenFunc
    end
```

Sources: [Frida 0xA/Solution/Solution.md:10-21](), [Frida 0xA/Solution/Solution.md:32-44]()

## Finding the Hidden Native Function

The first step in calling a native function is locating it within the application's native libraries:

1. Decompile the APK using tools like jadx
2. Identify the native library (`libfrida0xa.so`)
3. Analyze the library using Ghidra or similar tools
4. Look for functions that aren't directly called by the Java/Kotlin code

In this challenge, analysis reveals two key functions:
- `Java_com_ad2001_frida0xa_MainActivity_stringFromJNI()` - Called by the app to display "Hello Hackers"
- `get_flag()` - The hidden function containing the flag logic

Sources: [Frida 0xA/Solution/Solution.md:14-32](), [Frida 0xA/Solution/Solution.md:45-48]()

## Understanding the Native Function

After identifying the hidden function, we need to understand its signature and behavior:

1. Examine the decompiled code to determine:
   - The return type (`void` in this case)
   - Parameter types (two integers)
   - Function logic (checks if the sum of parameters equals 3)

```
if (param_1 + param_2 == 3) {
  local_30 = 0;
  while( true ) {
    uVar1 = __strlen_chk("FPE>9q8A>BK-)20A-#Y",0xffffffff);
    if (uVar1 <= local_30) break;
    local_20[local_30] = "FPE>9q8A>BK-)20A-#Y"[local_30] + (char)(local_30 << 1);
    local_30 = local_30 + 1;
  }
  local_d = 0;
  __android_log_print(3,&DAT_0001bf62,"Decrypted Flag: %s",local_20);
}
```

The function:
- Takes two integer parameters
- Checks if their sum equals 3
- If true, decodes a hardcoded string and logs it as the flag

Sources: [Frida 0xA/Solution/Solution.md:49-63]()

## Calling Native Functions with Frida

Frida provides a powerful API for calling native functions through three key steps:

### Step 1: Determining Function Memory Address

```javascript
var adr = Module.findBaseAddress("libfrida0xa.so").add(0x18BB0)
```

The memory address is calculated by:
1. Getting the base address of the library
2. Adding the offset of the function (determined from Ghidra)

### Step 2: Creating a Function Wrapper

```javascript
var get_flag_ptr = new NativePointer(adr);
const get_flag = new NativeFunction(get_flag_ptr, 'void', ['int', 'int']);
```

This creates:
1. A `NativePointer` pointing to the function's memory location
2. A `NativeFunction` wrapper that specifies:
   - The function pointer
   - Return type ('void')
   - Parameter types (['int', 'int'])

### Step 3: Calling the Function

```javascript
get_flag(1, 2);
```

The function is called with parameters that satisfy the condition (1 + 2 = 3), revealing the flag.

### Frida Native Function Calling Process

```mermaid
sequenceDiagram
    participant FridaScript as "Frida Script"
    participant Memory as "Process Memory"
    participant NativeLib as "libfrida0xa.so"
    participant Function as "get_flag()"
    
    FridaScript->>Memory: "Get base address of libfrida0xa.so"
    Memory-->>FridaScript: "Return base address"
    FridaScript->>FridaScript: "Calculate function address (base + 0x18BB0)"
    FridaScript->>FridaScript: "Create NativePointer to function"
    FridaScript->>FridaScript: "Create NativeFunction wrapper with signature"
    FridaScript->>NativeLib: "Call get_flag(1, 2)"
    NativeLib->>Function: "Execute function"
    Function->>Function: "Check if 1+2=3"
    Function->>Function: "Decode encrypted flag"
    Function->>NativeLib: "Log decrypted flag"
    NativeLib-->>FridaScript: "Function completes"
```

Sources: [Frida 0xA/Solution/Solution.md:64-179]()

## Complete Solution Script

Here's the complete Frida script needed to solve this challenge:

```javascript
// Get the address of the get_flag() function
var adr = Module.findBaseAddress("libfrida0xa.so").add(0x18BB0)
var get_flag_ptr = new NativePointer(adr);

// Create wrapper with correct signature (void function taking two integers)
const get_flag = new NativeFunction(get_flag_ptr, 'void', ['int', 'int']);

// Call function with parameters that sum to 3
get_flag(1, 2);
```

When executed, this script calls the `get_flag()` function, which decodes and logs the flag in the application's log output.

Sources: [Frida 0xA/Solution/Solution.md:163-168]()

## Technical Implementation Details

The following diagram shows how Frida connects JavaScript to native functions:

```mermaid
graph TD
    script["Frida JavaScript"] --> np["NativePointer"]
    script --> nf["NativeFunction"]
    
    subgraph "Frida Mechanism"
        np --> memAccess["Memory Access API"]
        nf --> callHandler["Native Call Handler"]
    end
    
    memAccess --> libMemory["libfrida0xa.so Memory Space"]
    callHandler --> funcMemory["get_flag() Function Memory"]
    
    libMemory --> funcMemory
    
    funcMemory --> execution["Native Function Execution"]
    execution --> result["Function Result/Side Effects"]
    
    result -.-> callHandler
    callHandler -.-> script
```

This demonstrates how Frida:
1. Uses `NativePointer` to reference memory locations in the target process
2. Wraps native functions with `NativeFunction` to create callable JavaScript objects
3. Handles parameter marshalling and return value conversion
4. Executes the native function in the target process's memory space

Sources: [Frida 0xA/Solution/Solution.md:70-93]()

## Common Challenges and Troubleshooting

When calling native functions, you may encounter these issues:

| Issue | Cause | Solution |
|-------|-------|----------|
| Incorrect address | Wrong offset calculation | Double-check with reverse engineering tools |
| Crash when calling | Wrong function signature | Verify parameter types and return type |
| Function not found | Library not loaded | Ensure the process has loaded the library |
| No visible results | Function doesn't return value | Check logs for side effects |

The most critical aspects when calling native functions are:
1. Correctly determining the function's memory address
2. Properly specifying the function's signature
3. Providing the right parameters to satisfy any internal conditions

Sources: [Frida 0xA/Solution/Solution.md:95-180]()

## Conclusion

Calling native functions with Frida is a powerful capability that lets you access functionality not exposed by an application's UI. This technique is especially valuable when:

- Accessing hidden features in applications
- Testing security mechanisms implemented in native code
- Understanding an application's internal operations
- Bypassing restrictions or validations

With the knowledge gained from this challenge, you can now identify and call any native function in Android applications using Frida.

Sources: [README.md:20-23](), [Frida 0xA/Solution/Solution.md:169-180]()

---

# Page: Challenge 0xB: Instruction Patching

# Challenge 0xB: Instruction Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0xB/Solution/Solution.md](Frida 0xB/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical documentation for Challenge 0xB in the Frida-Labs repository, focusing on instruction patching using Frida. This challenge represents the final stage in the Native Instrumentation series, building upon concepts introduced in previous challenges. The primary objective is to demonstrate how to bypass security checks in native code by directly patching assembly instructions using Frida's architecture-specific writers (X86Writer and ARM64Writer).

For information about calling native functions without patching instructions, see [Challenge 0xA: Calling Native Functions](#3.10).

Sources: [README.md:22-23](), [Frida 0xB/Solution/Solution.md:10-12]()

## Challenge Overview

Challenge 0xB introduces a native library that contains a flag-revealing function with an intentionally unreachable code section controlled by a conditional branch. The goal is to use Frida's instruction patching capabilities to modify the native code at runtime, bypassing the condition check to access the hidden flag.

```mermaid
flowchart TD
    subgraph "Challenge 0xB"
        A["MainActivity"] --> B["getFlag()
        Native Method"]
        B --> C["libfrida0xb.so"]
        C --> D["Unreachable Code Block
        with Flag"]
        E["Button Click Event"] --> B
    end
    
    subgraph "Solution Approach"
        F["Identify Jump Instruction"] --> G["Memory.protect()
        Make Region Writable"]
        G --> H["Use Architecture-Specific Writer
        (X86Writer/ARM64Writer)"]
        H --> I["Replace Jump with
        NOP or Alternative Branch"]
        I --> J["Flag Decoded and Logged"]
    end
```

Sources: [Frida 0xB/Solution/Solution.md:10-26]()

## Native Code Analysis

The challenge requires understanding the native function's control flow to identify which instruction needs patching. Upon decompiling the APK and examining the native library with Ghidra, we can identify critical patterns:

1. The native function `getFlag()` contains a hardcoded value comparison that always fails
2. The branch instruction following this comparison prevents execution of code that would reveal the flag
3. The flag is encoded and would be decoded and logged if the branch were not taken

```mermaid
flowchart TD
    A["Native getFlag() Function"] --> B["Set local_14 = 0xdeadbeef"]
    B --> C["Compare local_14 with 0x539"]
    C --> D{"Equal?"}
    D -->|"No (Always the case)"| E["Jump to End of Function"]
    D -->|"Yes (Never happens)"| F["Decode Flag
    XOR j~ehmWbmxezisdmogi~Q with 0x2c"]
    F --> G["Log Decoded Flag"]
    E --> H["Return from Function"]
    G --> H
    
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
```

Sources: [Frida 0xB/Solution/Solution.md:28-63]()

## Architecture-Specific Instruction Patching

### X86 Patching

In x86 architecture, the critical sequence of instructions is:

```
00020e1c MOV dword ptr [EBP + local_14], 0xdeadbeef
00020e23 CMP dword ptr [EBP + local_14], 0x539
00020e2a JNZ LAB_00020f08
```

The `JNZ` (Jump if Not Zero) instruction prevents execution of the flag-revealing code since the comparison always results in the zero flag not being set. To bypass this restriction, we can replace the `JNZ` instruction with multiple `NOP` instructions.

Sources: [Frida 0xB/Solution/Solution.md:112-126]()

### ARM64 Patching

In ARM64 architecture, the equivalent sequence is:

```
00115244 subs w8, w8, #0x539
00115248 b.ne LAB_0011532c
0011524c b LAB_00115250
```

The `b.ne` (branch if not equal) instruction functions similarly to the x86 `JNZ`. For ARM64, we can replace this conditional branch with an unconditional branch to the next instruction.

Sources: [Frida 0xB/Solution/Solution.md:288-294]()

## Technical Considerations

### Memory Protection

A critical technical aspect of instruction patching is memory protection. By default, the `.text` section of binaries where code resides is marked as read-only and executable but not writable. Attempting to modify instructions without changing these protections results in memory access violations.

Frida provides the `Memory.protect()` function to modify memory region protections:

```javascript
Memory.protect(address, size, protection);
```

Parameters:
- `address`: Starting address of the memory region
- `size`: Size of the region in bytes
- `protection`: Protection attributes (e.g., "rwx" for read-write-execute)

Sources: [Frida 0xB/Solution/Solution.md:214-234]()

### Instruction Size and Alignment

When patching instructions, it's essential to maintain proper code alignment and replacement size:

1. **X86 Architecture**: Instructions have variable lengths. The `JNZ` instruction in this challenge is 6 bytes, requiring replacement with six 1-byte `NOP` instructions.

2. **ARM64 Architecture**: All instructions are fixed at 4 bytes, making replacements more straightforward.

Sources: [Frida 0xB/Solution/Solution.md:172-183](), [Frida 0xB/Solution/Solution.md:333-334]()

## Implementation Workflow

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Frida as "Frida Script"
    participant Memory as "Memory Management"
    participant Native as "Native Library"
    
    App->>Native: Load libfrida0xb.so
    App->>Native: Call getFlag()
    Native->>Native: Compare 0xdeadbeef with 0x539
    Native->>Native: Branch if not equal (always branches)
    Frida->>Native: Find target instruction address
    Frida->>Memory: Memory.protect(address, size, "rwx")
    Memory-->>Frida: Memory region now writable
    Frida->>Native: Create X86Writer/ARM64Writer
    Frida->>Native: Write replacement instructions
    Frida->>Native: Flush changes
    App->>Native: Call getFlag() again
    Native->>Native: Execute patched code path
    Native->>App: Log decoded flag
```

Sources: [Frida 0xB/Solution/Solution.md:150-272](), [Frida 0xB/Solution/Solution.md:314-344]()

## X86 Solution Implementation

The implementation for x86 architecture involves:

1. Locating the address of the `JNZ` instruction
2. Making the memory region writable with `Memory.protect()`
3. Using `X86Writer` to replace the instruction with `NOP` instructions

```javascript
var jnz = Module.getBaseAddress("libfrida0xb.so").add(0x20e2a - 0x00010000);
Memory.protect(jnz, 0x1000, "rwx");
var writer = new X86Writer(jnz);

try {
  writer.putNop()
  writer.putNop()
  writer.putNop()
  writer.putNop()
  writer.putNop()
  writer.putNop()
  
  writer.flush();
} finally {
  writer.dispose();
}
```

Sources: [Frida 0xB/Solution/Solution.md:238-258]()

## ARM64 Solution Implementation

The ARM64 solution follows a similar approach but uses `Arm64Writer` and replaces the conditional branch with an unconditional branch to the next instruction:

```javascript
var adr = Module.findBaseAddress("libfrida0xb.so").add(0x15248);
Memory.protect(adr, 0x1000, "rwx");
var writer = new Arm64Writer(adr);
var target = Module.findBaseAddress("libfrida0xb.so").add(0x1524c);

try {
  writer.putBImm(target);
  writer.flush();
} finally {
  writer.dispose();
}
```

Sources: [Frida 0xB/Solution/Solution.md:314-332]()

## Key API Reference

| API | Description | Example Usage |
|-----|-------------|--------------|
| `X86Writer` | Class for generating x86 machine code | `new X86Writer(address)` |
| `Arm64Writer` | Class for generating ARM64 machine code | `new Arm64Writer(address)` |
| `Memory.protect()` | Changes memory protection attributes | `Memory.protect(addr, size, "rwx")` |
| `Module.getBaseAddress()` | Gets base address of a loaded module | `Module.getBaseAddress("libname.so")` |
| `writer.putNop()` | Writes a NOP instruction (x86) | `writer.putNop()` |
| `writer.putBImm()` | Writes an unconditional branch (ARM64) | `writer.putBImm(targetAddress)` |
| `writer.flush()` | Commits the written instructions to memory | `writer.flush()` |
| `writer.dispose()` | Frees resources used by the writer | `writer.dispose()` |

Sources: [Frida 0xB/Solution/Solution.md:74-109](), [Frida 0xB/Solution/Solution.md:302-310]()

## Conclusion

Challenge 0xB demonstrates advanced Frida capabilities for modifying native code execution at runtime through direct instruction patching. This technique is particularly valuable for security researchers when analyzing obfuscated binaries, bypassing integrity checks, or modifying application behavior at the lowest level.

The key takeaways from this challenge include:
1. Understanding architecture-specific assembly instructions and control flow
2. Managing memory protections for code modification
3. Using appropriate writer classes based on target architecture
4. Maintaining proper instruction alignment and size when patching

This challenge represents the culmination of the Frida-Labs progression, combining all previously learned techniques with low-level binary manipulation.

Sources: [README.md:12-23](), [Frida 0xB/Solution/Solution.md:343-344]()

---

# Page: Frida Techniques Reference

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

# Page: Java Instrumentation Techniques

# Java Instrumentation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x1/Solution/Solution.md](Frida 0x1/Solution/Solution.md)
- [Frida 0x4/Challenge 0x4.apk](Frida 0x4/Challenge 0x4.apk)
- [Frida 0x4/Solution/images/1.png](Frida 0x4/Solution/images/1.png)
- [Frida 0x4/Solution/images/2.png](Frida 0x4/Solution/images/2.png)
- [Frida 0x4/Solution/images/3.png](Frida 0x4/Solution/images/3.png)
- [Frida 0x4/Solution/images/4.png](Frida 0x4/Solution/images/4.png)
- [Frida 0x5/Solution/Solution.md](Frida 0x5/Solution/Solution.md)
- [Frida 0x7/Solution/Solution.md](Frida 0x7/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a comprehensive reference for Java instrumentation techniques using Frida in the context of Android application analysis. It covers essential methods for hooking, modifying, and interacting with Java code at runtime as demonstrated through the Frida-Labs challenges 0x1 to 0x7. For details about native code instrumentation techniques, see [Native Instrumentation Techniques](#4.2).

## Overview of Java Instrumentation

Java instrumentation in Frida allows dynamic analysis and modification of Android applications by intercepting method calls, creating and manipulating objects, and altering application behavior at runtime without modifying the original code.

### Frida's Java API Structure

```mermaid
graph TD
    FridaJS["Frida JavaScript Engine"] --> JavaAPI["Java API"]
    JavaAPI --> JP["Java.perform()"]
    JavaAPI --> JPN["Java.performNow()"]
    
    JP --> JU["Java.use()"]
    JP --> JC["Java.choose()"]
    
    JU --> CR["Class Reference"]
    CR --> MH["Method Hooking"]
    CR --> CH["Constructor Hooking"]
    CR --> CI["Class Instantiation"]
    
    JC --> EI["Existing Instances"]
    EI --> MI["Method Invocation"]
    
    style FridaJS fill:#f9f9f9,stroke:#333,stroke-width:1px
    style JavaAPI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Title: Frida Java API Structure and Relationships

Sources: [README.md:12-23](), [Frida 0x1/Solution/Solution.md:10-22]()

### Java Instrumentation Workflow

```mermaid
sequenceDiagram
    participant User as "Reverse Engineer"
    participant Frida as "Frida CLI"
    participant Script as "JavaScript Script"
    participant App as "Android Application"
    participant Java as "Java Runtime"
    
    User->>Frida: frida -U -f com.package.name
    Frida->>App: Inject Frida agent
    User->>Script: Load instrumentation script
    
    Script->>Java: Java.perform()
    
    alt Method Hooking (Challenge 0x1)
        Script->>Java: Java.use("package.Class")
        Script->>Java: method.implementation = function(){}
        App->>Java: Call method
        Java-->>Script: Intercept call
        Script-->>Java: Execute custom code
        Java-->>App: Return modified result
    else Class Instantiation (Challenge 0x4)
        Script->>Java: Java.use("package.Class")
        Script->>Java: $new()
        Java-->>App: Create new object
    else Access Existing Instances (Challenge 0x5)
        Script->>Java: Java.choose("package.Class")
        Java->>App: Scan memory for instances
        App-->>Java: Return matching instances
        Java-->>Script: Execute onMatch callback
        Script->>Java: Call method on instance
    else Constructor Hooking (Challenge 0x7)
        Script->>Java: Java.use("package.Class")
        Script->>Java: $init.implementation = function(){}
        App->>Java: Create new object
        Java-->>Script: Intercept constructor
        Script-->>Java: Execute custom code
    end
```

Title: Java Instrumentation Workflow in Frida

Sources: [README.md:12-23](), [Frida 0x1/Solution/Solution.md:132-134](), [Frida 0x5/Solution/Solution.md:61-62](), [Frida 0x7/Solution/Solution.md:108-111]()

## Method Hooking

Method hooking is the fundamental technique in Frida that allows you to intercept method calls and execute custom code.

### Basic Method Hooking

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.package.ClassName");
  ClassRef.methodName.implementation = function(arg1, arg2) {
    console.log("Method called with args:", arg1, arg2);
    
    // Call original method
    var result = this.methodName(arg1, arg2);
    
    // Optionally modify return value
    return result;
  };
});
```

This template demonstrates how to hook a method, log its arguments, call the original implementation, and potentially modify the return value.

### Example from Challenge 0x1

```javascript
Java.perform(function() {
  var mainAct = Java.use("com.ad2001.frida0x1.MainActivity");
  mainAct.check.implementation = function(x, y) {
    console.log("value of x: " + x);
    console.log("value of y: " + y);
    
    // Call the original method, but with modified arguments
    this.check(x, (x * 2) + 4);
  };
});
```

This example hooks the `check` method in `MainActivity` from Challenge 0x1, logs the original arguments, and then calls the original method with modified arguments to satisfy the condition required to show the flag.

Sources: [Frida 0x1/Solution/Solution.md:235-244]()

## Calling Static Methods

Static methods can be called without creating an instance of a class.

### Template for Calling Static Methods

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.package.ClassName");
  var result = ClassRef.staticMethod(arg1, arg2);
  console.log("Result:", result);
});
```

In this template, `staticMethod` is called directly on the class reference without creating an instance.

Sources: [README.md:14]()

## Changing Variable Values

You can read and modify variable values, both static and instance variables.

### Accessing and Modifying Instance Variables

```javascript
Java.perform(function() {
  Java.choose("com.package.ClassName", {
    onMatch: function(instance) {
      // Read variable value
      console.log("Current value:", instance.variableName.value);
      
      // Modify variable value
      instance.variableName.value = newValue;
    },
    onComplete: function() {}
  });
});
```

### Accessing and Modifying Static Variables

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.package.ClassName");
  
  // Read static variable
  console.log("Current value:", ClassRef.staticVariable.value);
  
  // Modify static variable
  ClassRef.staticVariable.value = newValue;
});
```

Sources: [README.md:15]()

## Creating Class Instances

Creating new instances of classes allows you to interact with APIs and call methods that require object instances.

### Basic Instance Creation

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.package.ClassName");
  
  // Create instance with no-argument constructor
  var instance = ClassRef.$new();
  
  // Create instance with constructor arguments
  var instanceWithArgs = ClassRef.$new(arg1, arg2);
  
  // Call methods on the new instance
  instance.someMethod();
});
```

### Example from Challenge 0x4

```javascript
Java.perform(function() {
  var Check = Java.use("com.ad2001.frida0x4.Check");
  var checkInstance = Check.$new();
  
  checkInstance.get_flag();
});
```

In this example, a new instance of the `Check` class is created and its `get_flag` method is called to retrieve the flag.

Sources: [README.md:16](), [Frida 0x4/Challenge 0x4.apk:1-169]()

## Method Invocation on Existing Instances

Sometimes you need to work with instances that already exist in the application's memory rather than creating new ones.

### Finding and Using Existing Instances

```javascript
Java.performNow(function() {
  Java.choose("com.package.ClassName", {
    onMatch: function(instance) {
      console.log("Instance found");
      
      // Call methods on the existing instance
      instance.someMethod(arg1, arg2);
    },
    onComplete: function() {
      console.log("Search completed");
    }
  });
});
```

### Example from Challenge 0x5

```javascript
Java.performNow(function() {
  Java.choose("com.ad2001.frida0x5.MainActivity", {
    onMatch: function(instance) {
      console.log("Instance found");
      instance.flag(1337);
    },
    onComplete: function() {}
  });
});
```

This example finds an existing instance of `MainActivity` and calls its `flag` method with the parameter `1337`.

Notes:
- `Java.performNow` immediately executes the code in the current thread
- `Java.choose` scans the heap for instances of the specified class
- `onMatch` is called for each matching instance found
- `onComplete` is called when the search completes

Sources: [Frida 0x5/Solution/Solution.md:40-45](), [Frida 0x5/Solution/Solution.md:143-152]()

## Invoking Methods with Object Arguments

Some methods require objects as arguments, which you may need to create or manipulate.

### Creating and Passing Object Arguments

```javascript
Java.perform(function() {
  // Get references to relevant classes
  var MainClass = Java.use("com.package.MainClass");
  var ArgumentClass = Java.use("com.package.ArgumentClass");
  
  // Create instance of the argument class
  var argInstance = ArgumentClass.$new(constructorArgs);
  
  // Set properties on the argument if needed
  argInstance.property.value = value;
  
  // Call method with the object argument
  var mainInstance = MainClass.$new();
  mainInstance.methodWithObjectArg(argInstance);
});
```

Sources: [README.md:18]()

## Constructor Hooking

Hooking constructors allows you to intercept and modify the initialization of objects.

### Basic Constructor Hooking

```javascript
Java.perform(function() {
  var ClassRef = Java.use("com.package.ClassName");
  
  ClassRef.$init.implementation = function(arg1, arg2) {
    console.log("Constructor called with:", arg1, arg2);
    
    // Call original constructor with same arguments
    this.$init(arg1, arg2);
    
    // Or call with modified arguments
    // this.$init(modifiedArg1, modifiedArg2);
  };
});
```

### Example from Challenge 0x7

```javascript
Java.perform(function() {
  var Checker = Java.use("com.ad2001.frida0x7.Checker");
  
  Checker.$init.implementation = function(param1, param2) {
    // Call original constructor with values > 512 to bypass the check
    this.$init(600, 600);
  };
});
```

This example hooks the constructor of the `Checker` class and replaces the original parameters with values greater than 512, which is required to pass a condition check.

Notes:
- Constructor hooking uses the special `$init` method
- The original constructor can be called using `this.$init(...)`
- This technique is useful for modifying object initialization parameters
- Note that this technique doesn't work on ARM64 devices as mentioned in the Challenge 0x7 solution

Sources: [Frida 0x7/Solution/Solution.md:65-105]()

## Comparison of Java Instrumentation Techniques

| Technique | API Methods | Use Case | Example from Frida-Labs |
|-----------|------------|----------|-------------------------|
| Method Hooking | `Java.use()` and `implementation` | Intercept method calls | Challenge 0x1: Hooking the `check` method |
| Static Method Calling | `Java.use()` | Call static methods without instances | Challenge 0x2: Directly calling static methods |
| Variable Modification | `value` property | Change values of fields | Challenge 0x3: Modifying variable values |
| Class Instantiation | `$new()` | Create new object instances | Challenge 0x4: Creating `Check` class instance |
| Existing Instance Access | `Java.choose()` | Work with objects already in memory | Challenge 0x5: Finding running `MainActivity` |
| Object Arguments | `$new()` and method calls | Create objects to pass as arguments | Challenge 0x6: Creating object arguments |
| Constructor Hooking | `$init.implementation` | Intercept object creation | Challenge 0x7: Hooking `Checker` constructor |

Sources: [README.md:12-23]()

## Best Practices for Java Instrumentation

1. **Script Organization**:
   - Use `Java.perform()` to wrap all Java operations
   - Keep hook implementations concise
   - Use consistent error handling

2. **Performance Considerations**:
   - Minimize operations in frequently called hooks
   - Use `Java.choose()` sparingly as it scans memory
   - Release resources when no longer needed

3. **Debugging Tips**:
   - Use `console.log()` for debugging
   - Check argument types before using them
   - Validate that classes and methods exist before hooking

4. **Common Issues and Solutions**:
   - Class not found: Verify package and class name
   - Method not found: Check method signature and overloads
   - Constructor hooking not working on ARM64: Known limitation

Sources: [Frida 0x5/Solution/Solution.md:56-59](), [Frida 0x7/Solution/Solution.md:65-66]()

## Summary

Java instrumentation with Frida is a powerful approach for dynamically analyzing and modifying Android applications. The techniques covered in this document—method hooking, class instantiation, accessing existing instances, and constructor hooking—form the foundation for more advanced application analysis and manipulation.

The progression from basic method hooking to more advanced techniques like constructor hooking provides a comprehensive toolkit for reverse engineers, security researchers, and developers. By mastering these techniques, you can effectively examine application behavior, bypass security checks, and modify application functionality without changing the original code.

Sources: [README.md:4-10]()

---

# Page: Native Instrumentation Techniques

# Native Instrumentation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frida 0x8/Solution/Solution.md](Frida 0x8/Solution/Solution.md)
- [Frida 0x9/Solution/Solution.md](Frida 0x9/Solution/Solution.md)
- [Frida 0xA/Solution/Solution.md](Frida 0xA/Solution/Solution.md)
- [Frida 0xB/Solution/Solution.md](Frida 0xB/Solution/Solution.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for Frida's native code instrumentation capabilities used throughout the Frida-Labs repository. While [Java Instrumentation Techniques](#4.1) focuses on manipulating Java code, this document addresses the lower-level operations performed on native libraries (`.so` files) in Android applications, covering techniques demonstrated in challenges 0x8 through 0xB.

```mermaid
flowchart TB
    subgraph "Native Instrumentation Techniques"
        direction TB
        Hook["Native Function Hooking"]
        RetVal["Modifying Return Values"]
        Call["Calling Native Functions"]
        Patch["Instruction Patching"]
    end
    
    Hook --> RetVal
    RetVal --> Call
    Call --> Patch
    
    Hook --> C8["Challenge 0x8"]
    RetVal --> C9["Challenge 0x9"]
    Call --> C10["Challenge 0xA"]
    Patch --> C11["Challenge 0xB"]
```

Sources: [README.md:20-23](), [Frida 0x8/Solution/Solution.md:10-11]()

## 1. Native Function Hooking Fundamentals

Native function hooking allows you to intercept calls to functions in native libraries (`.so` files). This is particularly useful for functions implemented in C/C++ that are exposed to Java through JNI (Java Native Interface).

### 1.1. The Interceptor API

The core API for native function hooking in Frida is the `Interceptor.attach()` method, which allows you to specify callbacks when a function is entered and when it returns.

```javascript
Interceptor.attach(targetAddress, {
    onEnter: function (args) {
        console.log('Function entered');
        // Access or modify function arguments
    },
    onLeave: function (retval) {
        console.log('Function exiting');
        // Access or modify return value
    }
});
```

The `onEnter` callback provides access to function arguments, while the `onLeave` callback allows manipulation of the return value.

Sources: [Frida 0x8/Solution/Solution.md:190-201]()

### 1.2. Finding Function Addresses

To hook a native function, you need its memory address. Frida provides several methods to locate function addresses:

```mermaid
flowchart TD
    subgraph "Function Address Resolution"
        direction TB
        FindAddr["Find Function Address"] --> Exports["Module.enumerateExports()"]
        FindAddr --> GetExport["Module.getExportByName()"]
        FindAddr --> FindExport["Module.findExportByName()"]
        FindAddr --> BaseOffset["Module.getBaseAddress() + Offset"]
        FindAddr --> Imports["Module.enumerateImports()"]
        
        Exports --> HookFn["Interceptor.attach()"]
        GetExport --> HookFn
        FindExport --> HookFn
        BaseOffset --> HookFn
        Imports --> HookFn
    end
```

#### 1.2.1. Module.enumerateExports()

Lists all functions exported by a module:

```javascript
var exports = Module.enumerateExports("liba0x9.so");
var targetAddress = exports[0].address;
```

#### 1.2.2. Module.getExportByName() / Module.findExportByName()

Retrieves the address of a specific exported function:

```javascript
// Throws an exception if the export is not found
var targetAddress = Module.getExportByName("libc.so", "strcmp");

// Returns null if the export is not found
var targetAddress = Module.findExportByName("libc.so", "strcmp");
```

#### 1.2.3. Module.getBaseAddress() + Offset

If you know the offset of a function within a library (from a tool like Ghidra):

```javascript
var baseAddress = Module.getBaseAddress("libfrida0xb.so");
var targetAddress = baseAddress.add(offset);
```

#### 1.2.4. Module.enumerateImports()

Lists all functions imported by a module:

```javascript
var imports = Module.enumerateImports("libfrida0x8.so");
var strcmpAddress = imports[4].address; // if strcmp is the 5th import
```

Sources: [Frida 0x8/Solution/Solution.md:209-287]()

## 2. Reading and Manipulating Memory

Frida provides APIs to read from and write to memory, which is crucial for native instrumentation.

### 2.1. Reading Memory

To read strings or data from memory:

```javascript
Interceptor.attach(strcmpAddress, {
    onEnter: function(args) {
        // Read the first string argument
        var string1 = Memory.readUtf8String(args[0]);
        
        // Read the second string argument
        var string2 = Memory.readUtf8String(args[1]);
        
        console.log("Comparing:", string1, "with", string2);
    }
});
```

### 2.2. Memory Permissions

To modify code sections or write to protected memory regions, use `Memory.protect()`:

```javascript
Memory.protect(targetAddress, size, protection);
```

Where:
- `targetAddress`: The starting address of the memory region
- `size`: The size of the region in bytes
- `protection`: A string specifying the protection flags ("r" for read, "w" for write, "x" for execute)

```javascript
// Make a region of memory writable and executable
Memory.protect(targetAddress, 0x1000, "rwx");
```

Sources: [Frida 0x8/Solution/Solution.md:356-371](), [Frida 0xB/Solution/Solution.md:219-236]()

## 3. Modifying Native Function Return Values

Once you've hooked a native function, you can modify its return value in the `onLeave` callback:

```javascript
Interceptor.attach(checkFlagAddress, {
    onEnter: function() {
        console.log("check_flag function called");
    },
    onLeave: function(retval) {
        console.log("Original return value:", retval);
        retval.replace(1337);  // Change the return value
        console.log("Modified return value:", retval);
    }
});
```

The `retval.replace()` method changes the function's return value, allowing you to bypass security checks or modify application behavior.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Function as "Native Function"
    participant Frida as "Frida Script"
    
    App->>Function: Call function
    Function->>Frida: onEnter callback
    Frida-->>Function: Continue execution
    Function->>Frida: onLeave callback with retval
    Frida->>Frida: Modify retval
    Frida-->>App: Return modified value
```

Sources: [Frida 0x9/Solution/Solution.md:59-85]()

## 4. Calling Native Functions

Frida enables you to directly call native functions from your JavaScript code:

### 4.1. Creating NativeFunction Objects

```javascript
// Get the function address
var funcAddress = Module.findBaseAddress("libfrida0xa.so").add(offset);

// Create a NativePointer from the address
var funcPtr = new NativePointer(funcAddress);

// Create a NativeFunction specifying return type and argument types
var nativeFunc = new NativeFunction(funcPtr, 'returnType', ['argType1', 'argType2']);

// Call the function
nativeFunc(arg1, arg2);
```

Common return and argument types include:
- `'void'`: No return value
- `'int'`, `'uint'`, `'long'`, `'ulong'`: Integer types
- `'float'`, `'double'`: Floating-point types
- `'pointer'`: Pointer types
- `'CString'`: Null-terminated C string

### 4.2. Example of Calling a Native Function

```javascript
// Get the address of get_flag function
var address = Module.findBaseAddress("libfrida0xa.so").add(0x18BB0);
var getFlagPtr = new NativePointer(address);

// Create a NativeFunction for get_flag(int, int)
const getFlag = new NativeFunction(getFlagPtr, 'void', ['int', 'int']);

// Call the function with arguments 1 and 2
getFlag(1, 2);
```

Sources: [Frida 0xA/Solution/Solution.md:67-168]()

## 5. Instruction Patching

For more advanced manipulation, Frida allows direct modification of machine code instructions.

### 5.1. Architecture-Specific Writers

Frida provides architecture-specific writers to generate machine code:
- `X86Writer` for x86/x86_64 architecture
- `Arm64Writer` for ARM64 architecture

### 5.2. Basic Instruction Patching Process

```mermaid
flowchart LR
    subgraph "Instruction Patching Process"
        direction LR
        FindAddr["Find Instruction Address"] --> ProtectMem["Memory.protect()"]
        ProtectMem --> CreateWriter["Create Architecture Writer"]
        CreateWriter --> WriteInstr["Write Instructions"]
        WriteInstr --> Flush["writer.flush()"]
        Flush --> Dispose["writer.dispose()"]
    end
```

### 5.3. Example for x86 Architecture

```javascript
// Get the address of the instruction to patch
var targetInstr = Module.getBaseAddress("libfrida0xb.so").add(offset);

// Change memory protection to allow writing
Memory.protect(targetInstr, 0x1000, "rwx");

// Create an X86Writer pointing to the instruction
var writer = new X86Writer(targetInstr);

try {
    // Replace instruction(s) with NOP
    writer.putNop();
    writer.putNop();
    // Add more putNop() calls as needed to match original instruction size
    
    // Apply the changes
    writer.flush();
} finally {
    // Clean up resources
    writer.dispose();
}
```

### 5.4. Example for ARM64 Architecture

```javascript
// Get the address of instruction to patch
var targetInstr = Module.findBaseAddress("libfrida0xb.so").add(0x15248);

// Change memory protection
Memory.protect(targetInstr, 0x1000, "rwx");

// Create an ARM64Writer
var writer = new Arm64Writer(targetInstr);

// Get target address for branch
var targetAddress = Module.findBaseAddress("libfrida0xb.so").add(0x1524c);

try {
    // Replace conditional branch with unconditional branch
    writer.putBImm(targetAddress);
    writer.flush();
} finally {
    writer.dispose();
}
```

Sources: [Frida 0xB/Solution/Solution.md:74-344]()

## 6. Advanced Techniques and Considerations

### 6.1. Instruction Size and Alignment

When patching instructions, it's crucial to maintain the correct instruction size:

- In x86, instructions have variable sizes (1-15 bytes)
- In ARM64, instructions are fixed size (4 bytes) and aligned to 4-byte boundaries

If replacing an instruction with a smaller one, fill the remaining space with NOPs to avoid corrupting the code.

### 6.2. Memory Protection

Code sections in shared libraries typically have "rx" (read and execute) permissions. Before patching instructions, always change the permissions to "rwx" (read, write, and execute) using `Memory.protect()`.

### 6.3. Architecture Detection

For cross-architecture scripts, detect the architecture first:

```javascript
var isArm64 = Process.arch === "arm64";
var isX86 = Process.arch === "ia32";
var isX86_64 = Process.arch === "x64";

if (isArm64) {
    // Use ARM64 specific code
} else if (isX86 || isX86_64) {
    // Use x86 specific code
}
```

### 6.4. Library Loading Events

To hook functions as soon as a library is loaded:

```javascript
Process.findModuleByName("target.so") || Interceptor.attach(Module.findExportByName(null, "dlopen"), {
    onEnter: function(args) {
        this.path = Memory.readUtf8String(args[0]);
    },
    onLeave: function(retval) {
        if (this.path.includes("target.so")) {
            console.log("Library loaded:", this.path);
            // Perform hooking here
        }
    }
});
```

Sources: [Frida 0xB/Solution/Solution.md:112-127](), [Frida 0xB/Solution/Solution.md:230-235]()

## Conclusion

Native instrumentation techniques in Frida provide powerful capabilities for analyzing and modifying Android applications at the binary level. These techniques allow security researchers and developers to inspect and manipulate native code execution, enabling advanced analysis scenarios that aren't possible through Java instrumentation alone.

For practical applications of these techniques, refer to the challenge solutions in the Frida-Labs repository, which provide step-by-step examples of using these techniques to solve specific problems.

Sources: [README.md:4-10]()