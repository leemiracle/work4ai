# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/org/jd/core/v1/api/Decompiler.java](src/main/java/org/jd/core/v1/api/Decompiler.java)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)

</details>



JD-Core is a standalone Java library that implements a robust Java decompiler written entirely in Java [README.md:1-3](). It supports class files ranging from Java 1.1.8 up to Java 12.0, featuring comprehensive handling of modern language constructs such as lambda expressions, method references, and default methods [README.md:13-15](). JD-Core serves as the core decompilation engine for projects like JD-GUI [README.md:16]().

Sources: `[README.md:1-16]()`

## Decompilation Pipeline Architecture

The decompilation lifecycle revolves around three primary interface contracts: `Loader` (to retrieve raw `.class` binary data by internal name), `Decompiler` (orchestrating the translation), and `Printer` (receiving structured tokens to construct the final source string) [README.md:28-35](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]().

```mermaid
graph TD
    User["User Application"] -->|Calls decompiler.decompile| DecompilerImpl["ClassFileToJavaSourceDecompiler"]
    DecompilerImpl -->|Requests .class bytes| LoaderInterface["org.jd.core.v1.api.loader.Loader"]
    LoaderInterface -->|Returns byte[]| DecompilerImpl
    DecompilerImpl -->|Emits tokens & formatting| PrinterInterface["org.jd.core.v1.api.printer.Printer"]
    PrinterInterface -->|Generates source output| User
```
*Figure 1: High-level API integration contract bridging consumer applications with `Decompiler`, `Loader`, and `Printer`.*

Sources: `[README.md:28-111](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()`

## Pipeline Stages At-A-Glance

Internally, JD-Core transforms raw binary data into an abstract syntax tree (AST) and serializes it back into formatted text through a series of specialized transformation steps.

```mermaid
graph LR
    Bytes["ClassFile Binaries"] -->|Deserialization| CF["ClassFile Model"]
    CF -->|CFG Construction & Reduction| AST["Java Syntax AST"]
    AST -->|Syntax Update Passes| ASTUpdated["Refined AST"]
    ASTUpdated -->|Fragment & Tokenization| Tokens["Token Stream"]
    Tokens -->|Printer Output| Source["Java Source Code"]
```
*Figure 2: Internal translation flow from bytecode to source text.*

Sources: `[README.md:28-111]()`

## Child Pages

For detailed technical documentation on specific subsystems, consult the following parent-child sections:

- **[Getting Started and Build](#1.1)** — Covers the Gradle build script configuration [build.gradle:1-108](), external test dependencies, publication tasks for JCenter/Maven [build.gradle:56-101](), licensing [README.md:113-114](), and library consumption examples [README.md:26-111]().
- **[Public API: Loader, Printer, Decompiler](#1.2)** — Details the core integration contracts, including `Decompiler` [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19](), `Loader`, and `Printer` interfaces [README.md:28-102]().
- **[Message Pipeline Architecture](#1.3)** — Explains how message headers and bodies flow through chained processors from raw bytes down to syntax tokens.

Sources: `[README.md:26-114](), [build.gradle:1-108](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()`

---

# Page: Getting Started and Build

# Getting Started and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)

</details>



## Purpose and Scope
This section details the build infrastructure, dependency management, publication pipeline, licensing terms, and library consumption patterns for `jd-core`. It outlines how `build.gradle` configures the compilation environment, how artifacts are prepared for Maven/JCenter distribution, and the exact API integration contract required to consume `jd-core` as a standalone Java decompiler engine.

---

## Build Configuration and Compilation
The project uses Gradle as its build automation system [build.gradle:1-5] configured for Java 1.8 source and target compatibility [build.gradle:30-31]. The compiler is instructed to enforce strict checking with deprecation and unchecked warnings enabled, along with UTF-8 encoding [build.gradle:32-34].

```mermaid
graph TD
    subgraph BuildLifecycle ["Build Lifecycle"]
        A["JavaCompile"] -->|"-Xlint:deprecation -Xlint:unchecked"| B["SourceSets.main.allJava"]
        B --> C["sourceJar Task"]
        C --> D["Jar Task"]
        D --> E["build/libs/jd-core-x.y.z.jar"]
    end
    Sources: [build.gradle:30-60]
```
*Sources: [build.gradle:30-60]*

The main artifact jar embeds a custom manifest attribute `JD-Core-Version` reflecting the project version `1.1.4` [build.gradle:28,50-54]. A dedicated `sourceJar` task bundles all main Java sources for publication [build.gradle:57-60].

---

## Publication and Licensing
`jd-core` is published to the JCenter/Bintray Maven repository using the `maven-publish` and `gradle-bintray-plugin` plugins [build.gradle:4,5,62-72]. 

```mermaid
graph TD
    subgraph PublicationPipeline ["Publication Pipeline"]
        F["components.java"] --> G["publicationJdCore (MavenPublication)"]
        G -->| "Artifacts: jar, sourceJar" | H["bintrayUpload"]
        H -->| "Repository: JCenter / Maven" | I["org.jd:jd-core:1.1.4"]
    end
    Sources: [build.gradle:62-101]
```
*Sources: [build.gradle:62-101]*

The library is released under the GNU General Public License v3 (GPL-3.0) [build.gradle:89, README.md:113-114, LICENSE:1-114]. The metadata defines `org.jd:jd-core` under the `java-decompiler` user organization on Bintray [build.gradle:84-88].

---

## Library Consumption and Integration Contract
To embed `jd-core` into an external application, consumers must satisfy a three-step integration contract:
1. Implement the `org.jd.core.v1.api.loader.Loader` interface to supply binary class data [README.md:28-30,38-69].
2. Implement the `org.jd.core.v1.api.printer.Printer` interface to receive formatting, tokens, and text output [README.md:31-33,71-102].
3. Invoke `ClassFileToJavaSourceDecompiler.decompile(loader, printer, internalTypeName)` [README.md:34,104-111].

```mermaid
graph TD
    subgraph ConsumerSpace ["Consumer Integration Space"]
        J["YourApplication"] -->| "1. Implement" | K["Loader (org.jd.core.v1.api.loader.Loader)"]
        J -->| "2. Implement" | L["Printer (org.jd.core.v1.api.printer.Printer)"]
        J -->| "3. Invoke" | M["ClassFileToJavaSourceDecompiler"]
        K -->| "load(String internalName)" | M
        M -->| "Emits Tokens/Text" | L
    end
    Sources: [README.md:28-111]
```
*Sources: [README.md:28-111]*

### Loader Implementation Contract
The `Loader` interface requires implementing `load(String internalName)` and `canLoad(String internalName)` [README.md:40-67]. It reads raw `.class` byte streams from resources, filesystems, or custom class repositories.

### Printer Implementation Contract
The `Printer` interface acts as the text generation sink [README.md:73-101]. It receives callbacks for keywords, type declarations, references, indentation adjustments (`indent()`, `unindent()`), and line boundary management (`startLine()`, `endLine()`) [README.md:82-100].

### Decompiler Invocation
Once `Loader` and `Printer` implementations are provided, the decompilation is executed via `ClassFileToJavaSourceDecompiler` [README.md:106-111]:
```java
ClassFileToJavaSourceDecompiler decompiler = new ClassFileToJavaSourceDecompiler();
decompiler.decompile(loader, printer, "path/to/YourClass");
String source = printer.toString();
```
*Sources: [README.md:105-111]*

---

# Page: Public API: Loader, Printer, Decompiler

# Public API: Loader, Printer, Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/org/jd/core/v1/api/Decompiler.java](src/main/java/org/jd/core/v1/api/Decompiler.java)
- [src/main/java/org/jd/core/v1/api/printer/Printer.java](src/main/java/org/jd/core/v1/api/printer/Printer.java)
- [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java](src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)

</details>



## Purpose and Scope
This page details the public contract and integration interfaces of `jd-core`. The public API allows consumers to embed the decompilation engine by implementing two core extension interfaces—`Loader` for binary class retrieval and `Printer` for code formatting—and invoking the main `Decompiler` interface, typically instantiated via `ClassFileToJavaSourceDecompiler`.

---

## 1. The Decompiler Contract (`Decompiler`)

The `Decompiler` interface defines the primary entry points for executing the decompilation pipeline [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19](). It abstracts the underlying conversion steps from bytecode to text.

The primary methods exposed by `Decompiler` are:
* `void decompile(Loader loader, Printer printer, String internalName) throws Exception` [src/main/java/org/jd/core/v1/api/Decompiler.java:16]()
* `void decompile(Loader loader, Printer printer, String internalName, Map<String, Object> configuration) throws Exception` [src/main/java/org/jd/core/v1/api/Decompiler.java:18]()

The concrete implementation, `ClassFileToJavaSourceDecompiler` (instantiated by consumers as shown in `[README.md:106-108]()`), coordinates class file loading, constant pool parsing, control flow graph construction, AST generation, and source emission.

### Integration Contract Summary
| Parameter / Component | Type | Role |
|-----------------------|------|------|
| `loader` | `org.jd.core.v1.api.loader.Loader` | Fetches raw `.class` file bytes given an internal class name. |
| `printer` | `org.jd.core.v1.api.printer.Printer` | Receives generated tokens, indentation commands, and structural markers to build the target source representation. |
| `internalName` | `String` | The fully qualified internal name of the class (e.g., `java/lang/String` or `path/to/YourClass`), without the `.class` extension. |
| `configuration` | `Map<String, Object>` | Optional configuration properties passed to customize decompilation behavior. |

Sources:
- [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()
- [README.md:104-111]()

---

## 2. Resource Retrieval (`Loader`)

The `Loader` interface is responsible for locating and providing raw bytecode for a requested class name. Consumers implement this interface to bridge `jd-core` to their specific class loading mechanism (e.g., file system directories, JAR archives, custom class loaders, or network streams).

### Key Responsibilities
1. **`byte[] load(String internalName) throws LoaderException`**: Given an internal name, returns the raw byte array of the `.class` file, or `null` if the class cannot be found.
2. **`boolean canLoad(String internalName)`**: Pre-checks whether the loader is capable of resolving the given internal name.

```
Title: "Loader Integration Flow"
graph TD
    A["ClassFileToJavaSourceDecompiler"] -->| "load(internalName)" | B["Loader implementation"]
    B -->| "Accesses resource/file" | C["Raw .class byte[]"]
    C -->| "Returns bytecode" | A
```

Sources:
- [README.md:38-68]()

---

## 3. Source Formatting (`Printer`)

The `Printer` interface acts as the target sink for the source generation backend. As the decompilation pipeline processes the AST, it streams tokens, structural keywords, formatting markers, and line control commands into the `Printer`.

### Interface Methods Breakdown
* **Lifecycle**: `start(int maxLineNumber, int majorVersion, int minorVersion)` and `end()` [src/main/java/org/jd/core/v1/api/printer/Printer.java:12-13]().
* **Token Primitives**: 
  * `printText(String text)` [src/main/java/org/jd/core/v1/api/printer/Printer.java:15]()
  * `printNumericConstant(String constant)` [src/main/java/org/jd/core/v1/api/printer/Printer.java:16]()
  * `printStringConstant(String constant, String ownerInternalName)` [src/main/java/org/jd/core/v1/api/printer/Printer.java:17]()
  * `printKeyword(String keyword)` [src/main/java/org/jd/core/v1/api/printer/Printer.java:18]()
* **Declarations & References**: Handles semantic elements such as types, fields, methods, constructors, packages, and modules [src/main/java/org/jd/core/v1/api/printer/Printer.java:20-29]().
* **Indentation & Line Control**: Manages indentation levels (`indent()`, `unindent()`) and line boundaries (`startLine(int lineNumber)`, `endLine()`, `extraLine(int count)`) [src/main/java/org/jd/core/v1/api/printer/Printer.java:31-38]().
* **Markers**: Emits structural scopes such as comments, javadocs, errors, and import blocks (`startMarker(int type)`, `endMarker(int type)`) [src/main/java/org/jd/core/v1/api/printer/Printer.java:40-47]().

Sources:
- [src/main/java/org/jd/core/v1/api/printer/Printer.java:11-48]()
- [README.md:71-102]()

---

## 4. End-to-End Decompilation Architecture

The interaction between the consumer, public API interfaces, and the core decompilation pipeline is illustrated below.

```
Title: "Public API Architecture and Data Flow"
graph LR
    subgraph "Consumer Space"
        CC["Consumer Code"]
        LI["Custom Loader"]
        PI["Custom Printer"]
    end

    subgraph "Public API Contracts"
        D["Decompiler interface"]
        L["Loader interface"]
        PPrinter["Printer interface"]
    end

    subgraph "Core Engine"
        CFI["ClassFileToJavaSourceDecompiler"]
    end

    CC -->| "decompile(loader, printer, name)" | CFI
    CFI -.-|> D
    LI -.-|> L
    PI -.-|> PPrinter
    
    CFI -->| "Loader.load()" | LI
    LI -->| "byte[] bytecode" | CFI
    CFI -->| "Printer methods" | PI
```

Sources:
- [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()
- [src/main/java/org/jd/core/v1/api/printer/Printer.java:11-48]()
- [README.md:36-111]()

---

# Page: Message Pipeline Architecture

# Message Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileTypeDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileTypeDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java)
- [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java](src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java)
- [src/test/java/org/jd/core/v1/JavaEnumTest.java](src/test/java/org/jd/core/v1/JavaEnumTest.java)
- [src/test/java/org/jd/core/v1/JavaLambdaTest.java](src/test/java/org/jd/core/v1/JavaLambdaTest.java)
- [src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java](src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java)
- [src/test/java/org/jd/core/v1/MergeMembersUtilTest.java](src/test/java/org/jd/core/v1/MergeMembersUtilTest.java)

</details>



## Purpose and Scope

The Message Pipeline Architecture governs how decompilation data flows through `jd-core`. Rather than invoking deeply nested method calls across transformation subsystems, `jd-core` encapsulates all inputs, configuration settings, intermediate representations, and outputs within a shared `Message` container (`org.jd.core.v1.model.message.Message`). A linear chain of stateless processor services successively mutates and transforms this message—progressing from raw binary `.class` streams into typed syntax trees, layout fragments, lexical tokens, and ultimately formatted source code written to a `Printer`.

Sources: `[src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:141-175]()`, `[src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java:101-126]()`

---

## The `Message` Data Structure

The `Message` class acts as a shared envelope containing a header map and a body payload. Processors read required inputs (such as the target `loader` or `mainInternalTypeName`) from message headers, execute their transformation phase, and write their results back into the message for downstream processors.

Key headers initialized prior to pipeline execution include:
* `loader`: An instance of `Loader` (e.g., `ZipLoader` or `ClassPathLoader`) used to fetch class file bytes by name.
* `printer`: An instance of `Printer` (e.g., `PlainTextPrinter`) that receives final string/token outputs.
* `mainInternalTypeName`: A `String` representing the fully qualified internal name of the class to decompile (e.g., `"org/apache/commons/codec/Charsets"`).
* `configuration`: A `Map<String, Object>` containing flags such as `"realignLineNumbers"`.

Sources: `[src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:141-175]()`, `[src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java:105-118]()`

---

## Pipeline Processor Stages and Chain of Responsibility

The complete decompilation lifecycle executes six ordered processor stages. Each processor implements a common pattern: it accepts a `Message` instance, extracts its relevant configuration or prior output, performs its transformation pass, and populates the message with the subsequent artifact.

```mermaid
graph TD
    M["Message"] --> Deserializer["DeserializeClassFileProcessor"]
    Deserializer --> Converter["ClassFileToJavaSyntaxProcessor"]
    Converter --> Fragmenter["JavaSyntaxToJavaFragmentProcessor"]
    Fragmenter --> Layouter["LayoutFragmentProcessor"]
    Layouter --> Tokenizer["JavaFragmentToTokenProcessor"]
    Tokenizer --> Writer["WriteTokenProcessor"]
    Writer --> Output["Printer Output"]
```
Sources: `[src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:169-175]()`, `[src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java:112-117]()`

### Processor Responsibilities

1. **`DeserializeClassFileProcessor`**: Reads the binary class file bytes from the `loader` header using `mainInternalTypeName`, parsing them into a structured `ClassFile` model.
2. **`ClassFileToJavaSyntaxProcessor`**: Converts the binary `ClassFile` model into a high-level Java Abstract Syntax Tree (AST), producing class/body declarations such as `ClassFileBodyDeclaration`.
3. **`JavaSyntaxToJavaFragmentProcessor`**: Flattens the structured AST nodes into a stream of layout fragments (`JavaFragment`), which preserve syntactic categorization without formatting or indentation.
4. **`LayoutFragmentProcessor`**: Processes fragments to inject spacing, indentation, and optional line number realignments based on the `configuration` map.
5. **`JavaFragmentToTokenProcessor`**: Transforms layout fragments into concrete lexical tokens.
6. **`WriteTokenProcessor`**: Consumes tokens and invokes the `printer` implementation to output the final source code.

Sources: `[src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:31-38](), [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:169-175]()`

---

## Detailed Stage Data Flow

As the `Message` traverses the processor chain, the internal data model undergoes discrete type transformations. The lifecycle of the payload is summarized below:

```mermaid
graph LR
    Bytes["Binary .class Bytes"] -->|DeserializeClassFileProcessor| CF["ClassFile Model"]
    CF -->|ClassFileToJavaSyntaxProcessor| AST["ClassFileBodyDeclaration AST"]
    AST -->|JavaSyntaxToJavaFragmentProcessor| Frag["JavaFragment Stream"]
    Frag -->|LayoutFragmentProcessor| Spaced["Formatted Fragments"]
    Spaced -->|JavaFragmentToTokenProcessor| Tok["Token Stream"]
    Tok -->|WriteTokenProcessor| Printer["Printer Target"]
```
Sources: `[src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:169-175]()`, `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java:35-41]()`

During the AST conversion phase, structures like `ClassFileBodyDeclaration` manage inner types, field declarations (`ClassFileFieldDeclaration`), and method declarations while retaining bindings and type bounds needed by downstream visitors (`UpdateJavaSyntaxTreeStep2Visitor`, `AutoboxingVisitor`).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java:22-41](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java:32-36]()`

---

# Page: Class File Deserialization

# Class File Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java)
- [src/test/java/org/jd/core/v1/AnnotationConverterTest.java](src/test/java/org/jd/core/v1/AnnotationConverterTest.java)
- [src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java](src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java)

</details>



## Purpose and Scope

The Class File Deserialization subsystem is responsible for reading raw Java binary `.class` files into rich in-memory object models (`ClassFile`) that capture the structural layout of compiled types, constant pools, fields, methods, and attributes [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:10-124](). 

As the entry point for the decompilation pipeline when consuming binary classes, `DeserializeClassFileProcessor` integrates with the `Loader` interface to fetch class bytes and invokes `ClassFileDeserializer` to decode them [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31](), [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-36]().

### Deserialization Pipeline Architecture

```mermaid
graph TD
    Message["Message"] -->|header: loader, mainInternalTypeName| DeserializeClassFileProcessor["DeserializeClassFileProcessor"]
    DeserializeClassFileProcessor -->|loadClassFile| ClassFileDeserializer["ClassFileDeserializer"]
    Loader["Loader"] -->|load bytes| ClassFileDeserializer
    ClassFileDeserializer -->|ClassFileReader| ClassFileReader["ClassFileReader"]
    ClassFileReader -->|Binary parsing| ClassFileModel["ClassFile"]
    ClassFileModel -->|body| Message
    
    subgraph "ClassFile Components"
        ClassFileModel --> CP["ConstantPool"]
        ClassFileModel --> Fld["Field[]"]
        ClassFileModel --> Mtd["Method[]"]
        ClassFileModel --> Attr["HashMap<String, Attribute>"]
    end
```
Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-124](), [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31]()

---

## 2.1. ClassFileDeserializer and Constant Pool

The core parsing logic is handled by `ClassFileDeserializer` and `ClassFileReader`. It verifies the Java magic number (`0xCAFEBABE`), reads minor and major class file versions, and parses the constant pool table containing UTF-8 strings, numeric constants, class references, member references, and method handles [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:101-168](). 

Following the constant pool, it extracts access flags, this class reference, super class references, implemented interfaces, fields, methods, and class-level attributes [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:112-123](). It also handles inner classes by inspecting the `InnerClasses` attribute to discover synthetic inner types and nested structures [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:54-96]().

For detailed technical breakdowns of binary layout parsing, constant pool entry resolution, and inner class tree construction, see [ClassFileDeserializer and Constant Pool](#2.1).

Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:24-168]()

---

## 2.2. Attribute Model

Attributes provide extensible metadata attachments for classes, fields, and methods in the class file specification. The deserialization pipeline parses standard and specialized attributes into dedicated model classes. Key attributes include:
* **Code Attribute**: Contains bytecode instructions, exception handler tables, and line number tables for methods.
* **Signature Attributes**: Captures generic type signatures for classes, fields, and methods.
* **Annotations**: Parses `RuntimeVisibleAnnotations` and `RuntimeInvisibleAnnotations` for reflection and compiler metadata [src/test/java/org/jd/core/v1/AnnotationConverterTest.java:45-48]().
* **Module Attributes**: Supports Java Platform Module System (`module-info.class`) structures.

For complete coverage of all attribute implementations, their class hierarchies, and parsing structures, see [Attribute Model](#2.2).

Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:15-16](), [src/test/java/org/jd/core/v1/AnnotationConverterTest.java:45-48]()

---

# Page: ClassFileDeserializer and Constant Pool

# ClassFileDeserializer and Constant Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/api/printer/Printer.java](src/main/java/org/jd/core/v1/api/printer/Printer.java)
- [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java](src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java)
- [src/test/java/org/jd/core/v1/AnnotationConverterTest.java](src/test/java/org/jd/core/v1/AnnotationConverterTest.java)
- [src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java](src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java)

</details>



## Purpose and Scope

This page covers the binary deserialization phase of `jd-core`, specifically how compiled Java class files (`.class`) are parsed into in-memory model structures (`ClassFile`) and how the constant pool is extracted and queried. The core components involved are `ClassFileDeserializer`, `DeserializeClassFileProcessor`, `ClassFileReader`, and `ConstantPool`.

Sources: `[src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:24-36]`, `[src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31]`, `[src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:13-50]()`

---

## Deserialization Pipeline and Entry Point

The deserialization process begins when `DeserializeClassFileProcessor` delegates to `ClassFileDeserializer.loadClassFile()` or `innerLoadClassFile()` using a `Loader` instance and an internal type name (e.g., `org/jd/core/test/AnnotatedClass`) [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-48](), `[src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31]()`.

```mermaid
graph TD
    Message["Message Header: mainInternalTypeName, loader"] -->|invokes| DCFP["DeserializeClassFileProcessor"]
    DCFP -->|calls| CFD["ClassFileDeserializer.loadClassFile"]
    CFD -->|checks| Loader["Loader.canLoad & Loader.load"]
    Loader -->|returns byte[]| CFR["ClassFileReader"]
    CFR -->|parses bytes| CF["ClassFile Model"]
    CFD -->|parses InnerClasses attr| InnerCF["Inner ClassFiles"]
    
    subCode["Code Entities"]
    subCode --> CFD
    subCode --> DCFP
    subCode --> CFR
    subCode --> CF
```
*Figure 1: Deserialization Pipeline Architecture bridging system stages to code entities.*

Sources: `[src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-99]`, `[src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31]()`

---

## Class File Structure Parsing (`ClassFileDeserializer`)

When `loadClassFile(ClassFileReader reader)` executes, it reads the binary structure defined by the Java Virtual Machine Specification:

1. **Magic Number**: Verifies that the first 4 bytes equal `0xCAFEBABE` (`ClassFileReader.JAVA_MAGIC_NUMBER`) [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:101-106](). Throws `ClassFileFormatException` if invalid.
2. **Version Numbers**: Reads minor and major version unsigned shorts [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:107-108]().
3. **Constant Pool**: Parses constant pool entries count and dispatches tag types [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:110]().
4. **Access Flags and Types**: Reads access flags, `this_class` index, and `super_class` index, resolving them via `ConstantPool` [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:112-117]().
5. **Interfaces, Fields, Methods, Attributes**: Parses remaining top-level sections [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:118-123]().

Sources: `[src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:101-124]()`

---

## Constant Pool Parsing and Resolution

The constant pool loader reads tag bytes iteratively from `ClassFileReader` and instantiates corresponding constant objects [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:126-168](). 

```mermaid
graph TD
    Reader["ClassFileReader.readByte() tag"] --> Switch{"Tag Switch"}
    
    Switch -->|"Tag 1 (Utf8)"| Utf8["ConstantUtf8"]
    Switch -->|"Tag 3 (Integer)"| Int["ConstantInteger"]
    Switch -->|"Tag 4 (Float)"| Float["ConstantFloat"]
    Switch -->|"Tag 5 (Long)"| Long["ConstantLong (consumes 2 entries)"]
    Switch -->|"Tag 6 (Double)"| Double["ConstantDouble (consumes 2 entries)"]
    Switch -->|"Tag 7, 19, 20 (Class)"| Class["ConstantClass"]
    Switch -->|"Tag 8 (String)"| String["ConstantString"]
    Switch -->|"Tag 9,10,11,17,18 (MemberRef)"| Member["ConstantMemberRef"]
    Switch -->|"Tag 12 (NameAndType)"| Nat["ConstantNameAndType"]
    Switch -->|"Tag 15 (MethodHandle)"| Mh["ConstantMethodHandle"]
    
    Utf8 --> CP["ConstantPool Array Wrapper"]
    Int --> CP
    Float --> CP
    Long --> CP
    Double --> CP
    Class --> CP
    String --> CP
    Member --> CP
    Nat --> CP
    Mh --> CP
```
*Figure 2: Constant Pool Tag Dispatch & Resolution Flow.*

### ConstantPool Access API
The `ConstantPool` class wraps the raw constant array and provides helper methods to resolve indices into types, strings, UTF-8 values, or constant values:
* `getConstant(int index)`: Generic lookup for any `Constant` subclass [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:21-23]().
* `getConstantTypeName(int index)`: Resolves a `ConstantClass` entry to its internal name string via its name index [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:25-29]().
* `getConstantString(int index)`: Resolves a `ConstantString` entry to its UTF-8 value [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:31-35]().
* `getConstantUtf8(int index)`: Directly retrieves a `ConstantUtf8` string value [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:37-40]().
* `getConstantValue(int index)`: Resolves primitive or string constant values [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:42-50]().

Sources: `[src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:126-168]`, `[src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java:13-56]()`

---

## Inner Classes Loading and Linking

After loading the main class file, `innerLoadClassFile()` inspects the `InnerClasses` attribute (`AttributeInnerClasses`) [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:54-56](). 

For each inner class reference:
1. It verifies outer/inner class naming relationships (`internalTypeName.equals(ic.getOuterTypeName())` or `innerTypeName.startsWith(innerTypePrefix)`) [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:64-65]().
2. It recursively loads the inner class file [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:66]().
3. If an inner class binary is missing from the loader, an empty fallback `ClassFile` is synthesized [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:80-83]().
4. It sets the outer class reference and access flags (`innerClassFile.setOuterClassFile(classFile)`) [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:85-86]().

Sources: `[src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:54-96]()`

---

# Page: Attribute Model

# Attribute Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/api/loader/LoaderException.java](src/main/java/org/jd/core/v1/api/loader/LoaderException.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/Annotation.java](src/main/java/org/jd/core/v1/model/classfile/attribute/Annotation.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeMethodParameters.java](src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeMethodParameters.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModule.java](src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModule.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModuleMainClass.java](src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModuleMainClass.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModulePackages.java](src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModulePackages.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/CodeException.java](src/main/java/org/jd/core/v1/model/classfile/attribute/CodeException.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/ElementValueEnumConstValue.java](src/main/java/org/jd/core/v1/model/classfile/attribute/ElementValueEnumConstValue.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/MethodParameter.java](src/main/java/org/jd/core/v1/model/classfile/attribute/MethodParameter.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/ModuleInfo.java](src/main/java/org/jd/core/v1/model/classfile/attribute/ModuleInfo.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/PackageInfo.java](src/main/java/org/jd/core/v1/model/classfile/attribute/PackageInfo.java)
- [src/main/java/org/jd/core/v1/model/classfile/attribute/ServiceInfo.java](src/main/java/org/jd/core/v1/model/classfile/attribute/ServiceInfo.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ExpressionVariableInitializer.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ExpressionVariableInitializer.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclarator.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclarator.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/IntegerConstantExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/IntegerConstantExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/reference/AnnotationReference.java](src/main/java/org/jd/core/v1/model/javasyntax/reference/AnnotationReference.java)

</details>



## Purpose and Scope
The attribute model subsystem defines the object representations for Java Virtual Machine (JVM) class file attributes as specified by the JVM Specification. Located in the `org.jd.core.v1.model.classfile.attribute` package, these models capture auxiliary information attached to classes, fields, methods, and code blocks—such as executable bytecode (`Code`), variable names (`LocalVariableTable`), generic type signatures (`Signature`), annotations, and Java 9 module specifications (`AttributeModule`). 

Sources: 
- `src/main/java/org/jd/core/v1/model/classfile/attribute/CodeException.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/Annotation.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModule.java`

---

## Core Attribute Hierarchy
All parsed class file attributes implement the `Attribute` marker interface. The deserialization mechanism populates these structures during class file parsing, allowing downstream processors (such as control flow graph builders and declaration converters) to extract method bodies, generic type information, and metadata.

Title: "Attribute Model Class Hierarchy"
```mermaid
classDiagram
    class Attribute {
        <<interface>>
    }
    class AttributeCode {
        +int maxStack
        +int maxLocals
        +byte[] code
        +CodeException[] exceptionTable
    }
    class AttributeModule {
        +String name
        +int flags
        +String version
        +ModuleInfo[] requires
        +PackageInfo[] exports
    }
    class AttributeMethodParameters {
        +MethodParameter[] parameters
    }
    class AttributeModuleMainClass {
        +ConstantClass mainClass
    }

    Attribute <|-- AttributeCode
    Attribute <|-- AttributeModule
    Attribute <|-- AttributeMethodParameters
    Attribute <|-- AttributeModuleMainClass
```

Sources:
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModule.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModuleMainClass.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeMethodParameters.java`

---

## Code and Exception Attributes
Method bodies are encapsulated primarily by the `AttributeCode` structure, which contains the raw byte array of JVM instructions, stack limitations, local variable frame bounds, and exception handler tables.

Each exception handler range in the bytecode is represented by the `CodeException` class [src/main/java/org/jd/core/v1/model/classfile/attribute/CodeException.java:10-61](), which maps instruction offsets (`startPc`, `endPc`, `handlerPc`) to a constant pool catch type.

Title: "Code Attribute and Exception Handling Data Flow"
```mermaid
graph TD
    classDef fileClass fill:none,stroke:black,stroke-width:2px;
    
    AttributeCode["AttributeCode"]:::fileClass --> CodeBytes["byte[] code"]:::fileClass
    AttributeCode --> ExceptionTable["CodeException[] exceptionTable"]:::fileClass
    ExceptionTable --> CodeException["CodeException"]:::fileClass
    
    CodeException --> StartPc["int startPc"]:::fileClass
    CodeException --> EndPc["int endPc"]:::fileClass
    CodeException --> HandlerPc["int handlerPc"]:::fileClass
    CodeException --> CatchType["int catchType"]:::fileClass
```

Sources:
- `src/main/java/org/jd/core/v1/model/classfile/attribute/CodeException.java`

---

## Annotations and Element Values
Annotations are modeled via the `Annotation` class [src/main/java/org/jd/core/v1/model/classfile/attribute/Annotation.java:10-26](), which holds a type descriptor and an array of `ElementValuePair` items. Individual element values implement the `ElementValue` interface to support constants, arrays, nested annotations, and enum constants.

The `ElementValueEnumConstValue` class [src/main/java/org/jd/core/v1/model/classfile/attribute/ElementValueEnumConstValue.java:10-31]() specifically represents enum constant values within annotations using a descriptor and constant name.

Sources:
- `src/main/java/org/jd/core/v1/model/classfile/attribute/Annotation.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/ElementValueEnumConstValue.java`

---

## Module and Parameter Attributes
Java 9 module declarations (`module-info.class`) and parameter metadata are fully realized through specialized attribute implementations:
- `AttributeModule`: Captures module descriptors including `name`, `flags`, `version`, required modules (`requires`), exported packages (`exports`), opened packages (`opens`), consumed services (`uses`), and provided services (`provides`).
- `ModuleInfo`: Models individual module dependency entries within `AttributeModule` [src/main/java/org/jd/core/v1/model/classfile/attribute/ModuleInfo.java:10-46]().
- `PackageInfo`: Models package-level configurations for exports and opens [src/main/java/org/jd/core/v1/model/classfile/attribute/PackageInfo.java:10-46]().
- `AttributeModuleMainClass`: Holds a reference to the main class of a module via `ConstantClass` [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModuleMainClass.java:12-22]().
- `AttributeMethodParameters`: Stores method parameter metadata names and access flags using `MethodParameter[]` arrays [src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeMethodParameters.java:10-20]().

Sources:
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModule.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/PackageInfo.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/ModuleInfo.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeModuleMainClass.java`
- `src/main/java/org/jd/core/v1/model/classfile/attribute/AttributeMethodParameters.java`

---

# Page: Java Syntax Model (AST)

# Java Syntax Model (AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java)

</details>



## Purpose and Scope

The Java Syntax Model package (`org.jd.core.v1.model.javasyntax`) provides the complete Abstract Syntax Tree (AST) representation used throughout `jd-core` to model decompiled Java source code. Once bytecode is parsed and control flow graphs are structured, the resulting constructs are expressed as interconnected trees of declarations, statements, expressions, and type signatures. 

This page serves as a high-level parent overview of the Java syntax model architecture and its traversal mechanisms. For deep technical details on specific node implementations, refer to the child pages:
- [Expression Nodes](#3.1)
- [Declaration and Statement Nodes](#3.2)
- [Type System Model](#3.3)
- [Visitor Infrastructure and Collections](#3.4)

```mermaid
graph TD
  Root["CompilationUnit"] --> TD["TypeDeclarations"]
  TD --> CD["ClassDeclaration"]
  CD --> BD["BodyDeclaration"]
  BD --> MD["MethodDeclaration"]
  MD --> Stmts["Statement List"]
  Stmts --> Exprs["Expression Nodes"]
  
  classDef default stroke:#000,fill:none;
```
*Figure 1: High-level AST containment hierarchy from `CompilationUnit` down to expression nodes.*

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:20-22` []()

---

## 3.1 Expression Nodes

Expressions represent calculations, values, variable accesses, and operator evaluations within statements and declarations. The expression hierarchy anchors on the `BaseExpression` and `Expression` contracts, managing precedence, line numbering, types, and operator children such as binaries, unaries, method invocations, and conditionals like `TernaryOperatorExpression`.

For detailed information on the expression contracts, factories, and concrete types, see [Expression Nodes](#3.1).

**Sources:**
- `src/main/java/org/jd.core/v1/model/javasyntax/expression/TernaryOperatorExpression.java:12-22` []()

---

## 3.2 Declaration and Statement Nodes

Declarations structure top-level types (classes, interfaces, enums, annotations, and modules) along with their members (fields, constructors, methods, and initializers). Statements represent executable control flow instructions, including conditionals (`IfStatement`, `SwitchStatement`), loops (`WhileStatement`, `ForStatement`, `ForEachStatement`), exception handling (`TryStatement`), and block scopes.

For detailed information on declaration layouts and statement hierarchies, see [Declaration and Statement Nodes](#3.2).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/statement/SingleLineStatementVisitor.java:41-48` []()

---

## 3.3 Type System Model

The type system models Java types uniformly across primitives, reference/object types, arrays, wildcards, and parameterized generics. Classes such as `Type`, `PrimitiveType`, `ObjectType`, and `GenericType` capture fully qualified internal names, type bounds, and type arguments, enabling type resolution and assignability checks during decompilation.

For detailed information on the type hierarchy and parameter binders, see [Type System Model](#3.3).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:14-19` []()

---

## 3.4 Visitor Infrastructure and Collections

AST traversal relies extensively on the visitor pattern. `AbstractJavaSyntaxVisitor` implements multiple visitor interfaces (`ExpressionVisitor`, `StatementVisitor`, `DeclarationVisitor`, `TypeVisitor`, etc.) to provide default no-op or recursive traversals over syntax trees. Specialized visitors like `SingleLineStatementVisitor` inspect specific statement subsets to compute line metrics or formatting constraints.

```mermaid
graph TD
  VisitorVisitor["AbstractJavaSyntaxVisitor"] --> DeclVis["DeclarationVisitor"]
  VisitorVisitor --> ExprVis["ExpressionVisitor"]
  VisitorVisitor --> StmtVis["StatementVisitor"]
  VisitorVisitor --> TypeVis["TypeVisitor"]
  
  VisitorVisitor --> SLV["SingleLineStatementVisitor"]
  VisitorVisitor --> AUEV["AbstractUpdateExpressionVisitor"]
  
  classDef default stroke:#000,fill:none;
```
*Figure 2: Visitor infrastructure showing `AbstractJavaSyntaxVisitor` extending multi-domain visitor contracts and specialized utility visitors.*

For detailed information on visitor contracts, nop implementations, and list collection utilities, see [Visitor Infrastructure and Collections](#3.4).

**Sources:**
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:19-22` []()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java:18-30` []()
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java:19-21` []()

---

# Page: Expression Nodes

# Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ArrayExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ArrayExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/BinaryOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/BinaryOperatorExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ConstructorReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ConstructorReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/EnumConstantReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/EnumConstantReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/Expression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/Expression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/FieldReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/FieldReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/InstanceOfExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/InstanceOfExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/LambdaFormalParametersExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/LambdaFormalParametersExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/LengthExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/LengthExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/NewArray.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/NewArray.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/NewInitializedArray.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/NewInitializedArray.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ObjectTypeReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ObjectTypeReferenceExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ParenthesesExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ParenthesesExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/PostOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/PostOperatorExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/PreOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/PreOperatorExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/SuperExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/SuperExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ThisExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ThisExpression.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java)
- [src/test/java/org/jd/core/v1/CfrTest.java](src/test/java/org/jd/core/v1/CfrTest.java)
- [src/test/java/org/jd/core/v1/JavaAutoboxingTest.java](src/test/java/org/jd/core/v1/JavaAutoboxingTest.java)
- [src/test/java/org/jd/core/v1/JavaOperatorPrecedenceTest.java](src/test/java/org/jd/core/v1/JavaOperatorPrecedenceTest.java)

</details>



## Purpose and Scope

This page documents the **Expression Nodes** subsystem within the `jd-core` Java Syntax Model (`org.jd.core.v1.model.javasyntax.expression`). Expression nodes represent executable Java expressions—such as binary operations, method invocations, field accesses, type casts, object allocations, and constant values—within the abstract syntax tree (AST). These nodes provide the structural building blocks that are eventually traversed by visitors like `ExpressionVisitor` to generate Java source fragments and tokens.

Sources: `[src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:1-65]()`, `[src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:8-34]()`

---

## The `BaseExpression` and `Expression` Contracts

At the core of the expression model is the `BaseExpression` interface, which extends `Base<Expression>` and defines the contract for all expression nodes and expression lists.

Instead of relying on extensive runtime type checking (`instanceof`), `BaseExpression` implements a robust visitor and default-method pattern:
1. **Visitor Dispatch**: Every expression node implements `accept(ExpressionVisitor visitor)` to allow type-safe traversal [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:16]().
2. **Type Identification Predicates**: Default methods such as `isArrayExpression()`, `isBinaryOperatorExpression()`, `isCastExpression()`, and `isFieldReferenceExpression()` return `false` by default, allowing concrete implementations to override only the predicates relevant to them [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:18-42]().
3. **Null-Object Accessors**: Default getter methods (e.g., `getExpression()`, `getParameters()`, `getLeftExpression()`, `getRightExpression()`) return safe fallback values such as `NO_EXPRESSION`, empty strings, or default numbers, reducing null checks across downstream consumers [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:44-64]().

```mermaid
classDiagram
    direction TB
    class Base {
        <<interface>>
    }
    class BaseExpression {
        <<interface>>
        +void accept(ExpressionVisitor visitor)
        +boolean isBinaryOperatorExpression()
        +boolean isCastExpression()
        +boolean isFieldReferenceExpression()
        +boolean isNewExpression()
        +Expression getExpression()
        +BaseExpression getParameters()
    }
    class Expression {
        <<interface>>
        +int getLineNumber()
        +Type getType()
        +ObjectType getObjectType()
        +int getPriority()
    }
    class AbstractLineNumberExpression {
        <<abstract>>
        #int lineNumber
    }
    class AbstractLineNumberTypeExpression {
        <<abstract>>
        #Type type
    }
    class NewExpression {
        -ObjectType type
        -String descriptor
        +void accept(ExpressionVisitor visitor)
    }
    class CastExpression {
        -Expression expression
        -boolean explicit
        +void accept(ExpressionVisitor visitor)
    }
    class FieldReferenceExpression {
        -Expression expression
        -String name
        +void accept(ExpressionVisitor visitor)
    }

    Base <|-- BaseExpression
    BaseExpression <|-- Expression
    Expression <|-- AbstractLineNumberExpression
    Expression <|-- AbstractLineNumberTypeExpression
    AbstractLineNumberExpression <|-- NewExpression
    AbstractLineNumberExpression <|-- EnumConstantReferenceExpression
    AbstractLineNumberTypeExpression <|-- CastExpression
    AbstractLineNumberTypeExpression <|-- FieldReferenceExpression
    AbstractLineNumberTypeExpression <|-- MethodReferenceExpression
```

Sources: `[src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:15-65]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java:14-86]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java:12-68]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/FieldReferenceExpression.java:12-74]()`

---

## Core Expression Node Categories

Expression implementations are organized into logical groups based on their syntactic role:

1. **Allocations and Arrays**:
   - `NewExpression`: Represents standard object instantiation (`new Type(...)`), optionally supporting anonymous inner class bodies (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java:14-86]()`).
   - `NewInitializedArray`: Represents array initializations with explicit values (`new Type[] { ... }`) (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewInitializedArray.java:13-47]()`).
   - `ArrayExpression`: Represents array indexing operations (`expr[index]`).

2. **References and Lookups**:
   - `FieldReferenceExpression`: Represents field access on an expression or type (`expr.fieldName`) (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/FieldReferenceExpression.java:12-74]()`).
   - `EnumConstantReferenceExpression`: Represents references to enum constants (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/EnumConstantReferenceExpression.java:14-53]()`).
   - `ObjectTypeReferenceExpression`: Represents raw type references used in expressions (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/ObjectTypeReferenceExpression.java:13-80]()`).
   - `MethodReferenceExpression` & `ConstructorReferenceExpression`: Represent Java 8 method and constructor references (`Class::method`, `Class::new`) (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodReferenceExpression.java:12-62]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/ConstructorReferenceExpression.java:13-43]()`).

3. **Operators and Casts**:
   - `CastExpression`: Encapsulates explicit or implicit type casting (`(Type) expression`) (`[src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java:12-68]()`).
   - `BinaryOperatorExpression`: Handles infix binary operations (`+`, `-`, `==`, `&`, etc.) with special handling for bitwise/hexa groupings (`[src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:72-94]()`).

Sources: `[src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java:1-65]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java:14-86]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/FieldReferenceExpression.java:12-74]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java:12-68]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewInitializedArray.java:13-47]()`

---

## Visitor Integration and Code Generation Flow

Expression nodes interact directly with the formatting and tokenization pipeline via `ExpressionVisitor`. When converting AST nodes into Java source code, expressions accept an `ExpressionVisitor` instance, which evaluates the node structure, writes out correct operator precedence brackets, manages line numbers, and appends tokens to the active `Fragments` collection.

```mermaid
sequenceDiagram
    participant AST as "ExpressionNode"
    participant EV as "ExpressionVisitor"
    participant Tokens as "TokenStream"

    AST->>EV: "accept(ExpressionVisitor visitor)"
    alt CastExpression
        EV->>AST: "getLineNumber(), getType(), getExpression()"
        EV->>Tokens: "Add LineNumberToken, LeftBracket, Type, RightBracket"
        EV->>AST: "expression.accept(this)"
    else NewExpression
        EV->>AST: "getObjectType(), getParameters()"
        EV->>Tokens: "Add NEW keyword, TypeReference, ParametersBlock"
    else BinaryOperatorExpression
        EV->>AST: "getLeftExpression(), getOperator(), getRightExpression()"
        EV->>Tokens: "Visit Left, Operator TextToken, Visit Right"
    end
```

Sources: `[src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:64-118]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/CastExpression.java:60-62]`, `[src/main/java/org/jd/core/v1/model/javasyntax/expression/NewExpression.java:78-80]()`

---

# Page: Declaration and Statement Nodes

# Declaration and Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/fragment/Fragment.java](src/main/java/org/jd/core/v1/model/fragment/Fragment.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/AnnotationDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/AnnotationDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/EnumDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/EnumDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclarators.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclarators.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/FormalParameters.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/FormalParameters.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/InterfaceDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/InterfaceDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/LocalVariableDeclarators.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/LocalVariableDeclarators.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/MemberDeclarations.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/MemberDeclarations.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ModuleDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ModuleDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclarations.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclarations.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/Expressions.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/Expressions.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/reference/ElementValuePairs.java](src/main/java/org/jd/core/v1/model/javasyntax/reference/ElementValuePairs.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/statement/TryStatement.java](src/main/java/org/jd/core/v1/model/javasyntax/statement/TryStatement.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/ClassFileToJavaSyntaxProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/ClassFileToJavaSyntaxProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileAnnotationDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileAnnotationDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileInterfaceDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileInterfaceDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/statement/ClassFileTryStatement.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/statement/ClassFileTryStatement.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/UpdateJavaSyntaxTreeProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/UpdateJavaSyntaxTreeProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/DeclaredSyntheticLocalVariableVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/DeclaredSyntheticLocalVariableVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/EraseTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/EraseTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java)

</details>



This page documents the AST (Abstract Syntax Tree) node hierarchy for type, member, local variable declarations, and statement structures within `jd-core`. These nodes reside primarily in packages `org.jd.core.v1.model.javasyntax.declaration` and `org.jd.core.v1.model.javasyntax.statement`, with corresponding bytecode-aware classfile extensions in `org.jd.core.v1.service.converter.classfiletojavasyntax.model.javasyntax...`.

---

## 1. Declaration Node Hierarchy

The declaration AST model represents classes, interfaces, annotations, enums, modules, fields, methods, and local variables. All declarations implement the base `Declaration` interface, routing visitor callbacks through `DeclarationVisitor`.

### Type Declarations
Type declarations extend `TypeDeclaration` (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclaration.java:12-46]()`), which maintains common metadata such as modifiers (`flags`), internal names (`internalTypeName`), simple names (`name`), annotation references, and a body declaration container (`bodyDeclaration`).

- **`ClassDeclaration`**: Represents standard classes and inner classes.
- **`InterfaceDeclaration`**: Extends `TypeDeclaration` to manage interface type parameters (`BaseTypeParameter`) and super-interfaces (`BaseType`) (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/InterfaceDeclaration.java:14-27]()`).
- **`EnumDeclaration`**: Encapsulates enumeration constants (`List<Constant>`) alongside implemented interfaces and body declarations (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/EnumDeclaration.java:16-29]()`). Each constant is modelled via `EnumDeclaration.Constant` (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/EnumDeclaration.java:49-89]`).
- **`AnnotationDeclaration`**: Models annotation types, holding annotation declarators (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/AnnotationDeclaration.java:12-23]()`).
- **`ModuleDeclaration`**: Represents `module-info.class` descriptors, capturing `requires`, `exports`, `opens`, `uses`, and `provides` clauses (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/ModuleDeclaration.java:12-28]()`).

Bytecode-to-syntax conversion phases wrap these standard AST nodes in `ClassFileTypeDeclaration` implementations (e.g., `ClassFileInterfaceDeclaration` `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileInterfaceDeclaration.java:15-21]()` and `ClassFileAnnotationDeclaration` `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileAnnotationDeclaration.java:13-19]()`) which track source line numbers (`firstLineNumber`).

### Member and Local Declarations
Members implement `MemberDeclaration` and include fields and methods:
- **`FieldDeclaration`**: Represents class or interface fields, storing access flags, type, annotation references, and a list of field declarators (`BaseFieldDeclarator`) (`[src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java:13-32]()`). During class file conversion, these are instantiated as `ClassFileFieldDeclaration` to retain original line number coordinates (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java:15-34]()`).
- **Local Variables**: Managed via `LocalVariableDeclaration` and `LocalVariableDeclarator`, tracking local scopes, synthetic status, and initializers.

```mermaid
classDiagram
    class Declaration {
        <<interface>>
        +accept(DeclarationVisitor visitor)
    }
    class MemberDeclaration {
        <<interface>>
    }
    class TypeDeclaration {
        #BaseAnnotationReference annotationReferences
        #int flags
        #String internalTypeName
        #String name
        #BodyDeclaration bodyDeclaration
    }
    class FieldDeclaration {
        #int flags
        #Type type
        #BaseFieldDeclarator fieldDeclarators
        +getFlags() int
        +getType() Type
    }
    class ClassFileFieldDeclaration {
        #int firstLineNumber
        +getFirstLineNumber() int
    }
    class InterfaceDeclaration {
        #BaseTypeParameter typeParameters
        #BaseType interfaces
    }
    class EnumDeclaration {
        #List~Constant~ constants
    }
    class ModuleDeclaration {
        #List~ModuleInfo~ requires
        #List~PackageInfo~ exports
    }

    Declaration <|-- MemberDeclaration
    Declaration <|-- TypeDeclaration
    MemberDeclaration <|-- TypeDeclaration
    MemberDeclaration <|-- FieldDeclaration
    FieldDeclaration <|-- ClassFileFieldDeclaration
    TypeDeclaration <|-- InterfaceDeclaration
    TypeDeclaration <|-- EnumDeclaration
    TypeDeclaration <|-- ModuleDeclaration
```
*Figure 1: Declaration Hierarchy bridging AST interfaces to concrete classes (`FieldDeclaration`, `TypeDeclaration`, and subclasses).*

Sources:
- `[src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java:13-96]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/declaration/TypeDeclaration.java:12-46]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/declaration/InterfaceDeclaration.java:14-46]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/declaration/EnumDeclaration.java:16-120]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/declaration/ModuleDeclaration.java:12-132]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java:15-69]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/model/javasyntax/declaration/ClassFileInterfaceDeclaration.java:15-32]()`
- `[src/main/java/org/jd/core/v1/model/javasyntax/model/javasyntax/declaration/ClassFileAnnotationDeclaration.java:13-30]()`

---

## 2. Statement Node Hierarchy

Statements represent executable control flow and operations inside method bodies. All statements implement the `Statement` interface and are frequently aggregated within a `Statements` collection (which extends `DefaultList<Statement>`).

### Key Statement Types
- **Control Flow**: `IfElseStatement`, `SwitchStatement`, `WhileStatement`, `DoWhileStatement`, and `ForStatement`.
- **Exception and Resource Handling**: `TryStatement` (with specialized decompilation subclasses like `ClassFileTryStatement`), `ThrowStatement`, and `SynchronizedStatement`.
- **Jumps**: `ReturnStatement`, `BreakStatement`, and `ContinueStatement`.

Statements interact closely with visitors during code structuring and cleanups. For example, `RemoveFinallyStatementsVisitor` inspects statement blocks, checks trailing returns/throws, and strips redundant bytecode instrumentation injected into `finally` blocks (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java:18-121]`).

```mermaid
classDiagram
    class Statement {
        <<interface>>
        +accept(StatementVisitor visitor)
        +isReturnStatement() boolean
        +isThrowStatement() boolean
        +isTryStatement() boolean
    }
    class Statements {
        +accept(StatementVisitor visitor)
    }
    class IfElseStatement {
        +getStatements() Statements
        +getElseStatements() Statements
    }
    class SwitchStatement {
        +getBlocks() List~Block~
    }
    class TryStatement {
        +getTryStatements() Statement
        +getCatchClauses() List~CatchClause~
        +getFinallyStatements() Statement
    }
    class ClassFileTryStatement {
        #Statements tryStatements
        #Statements finallyStatements
    }
    class WhileStatement {
        +getCondition() Expression
        +getStatements() Statements
    }
    class ReturnStatement {
        +getExpression() Expression
    }

    Statement <|-- Statements
    Statement <|-- IfElseStatement
    Statement <|-- SwitchStatement
    Statement <|-- TryStatement
    TryStatement <|-- ClassFileTryStatement
    Statement <|-- WhileStatement
    Statement <|-- ReturnStatement
```
*Figure 2: Statement Hierarchy illustrating control flow and exception handling structures.*

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java:18-175]()`

---

## 3. Visitor Infrastructure for Declarations and Statements

Both declarations and statements rely on the Visitor pattern to decouple AST traversal from operations such as type resolution, code generation, and syntax tree updates.

- **`DeclarationVisitor`**: Defines `visit(...)` overloads for `ClassDeclaration`, `InterfaceDeclaration`, `EnumDeclaration`, `AnnotationDeclaration`, `ModuleDeclaration`, `FieldDeclaration`, and `MethodDeclaration`.
- **`StatementVisitor`**: Defines traversal methods for all individual statement classes (`IfElseStatement`, `TryStatement`, `WhileStatement`, `Statements`, etc.), allowing visitors like `RemoveFinallyStatementsVisitor` to recursively prune or rewrite statement trees.

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java:18-175]()`

---

# Page: Type System Model

# Type System Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/type/AbstractNopTypeVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/type/AbstractNopTypeVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/AbstractTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/type/AbstractTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/BaseTypeArgument.java](src/main/java/org/jd/core/v1/model/javasyntax/type/BaseTypeArgument.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/DiamondTypeArgument.java](src/main/java/org/jd/core/v1/model/javasyntax/type/DiamondTypeArgument.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/GenericType.java](src/main/java/org/jd/core/v1/model/javasyntax/type/GenericType.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/InnerObjectType.java](src/main/java/org/jd/core/v1/model/javasyntax/type/InnerObjectType.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java](src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/Type.java](src/main/java/org/jd/core/v1/model/javasyntax/type/Type.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/TypeVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/type/TypeVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/Types.java](src/main/java/org/jd/core/v1/model/javasyntax/type/Types.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardExtendsTypeArgument.java](src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardExtendsTypeArgument.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardSuperTypeArgument.java](src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardSuperTypeArgument.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardTypeArgument.java](src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardTypeArgument.java)
- [src/test/java/org/jd/core/v1/JavaBasicTest.java](src/test/java/org/jd/core/v1/JavaBasicTest.java)
- [src/test/java/org/jd/core/v1/JavaLoopTest.java](src/test/java/org/jd/core/v1/JavaLoopTest.java)

</details>



The **Type System Model** (`org.jd.core.v1.model.javasyntax.type`) represents Java types, type arguments, type parameters, wildcards, and bounds within the `jd-core` abstract syntax tree (AST). This model underpins type resolution (`TypeMaker`), signature parsing, generic type binding, and source fragment generation.

---

## 1. Core Type Hierarchy (`BaseType` & `Type`)

At the root of the type hierarchy is `BaseType`, which abstracts single types as well as collections of types (`Types`) [src/main/java/org/jd/core/v1/model/javasyntax/type/Types.java](). The specific `Type` interface extends `BaseType` and adds array dimensions, type descriptors, and visitor accept methods.

```mermaid
classDiagram
    class BaseType {
        <<interface>>
        +isTypes() boolean
        +accept(TypeVisitor visitor)
    }
    class Type {
        <<interface>>
        +getName() String
        +getDescriptor() String
        +getDimension() int
        +createType(int dimension) Type
        +accept(TypeVisitor visitor)
        +isGenericType() boolean
    }
    class PrimitiveType {
        +String name
        +int flags
        +String descriptor
        +getPrimitiveType(char descriptor) PrimitiveType
    }
    class ObjectType {
        +String internalName
        +String name
        +BaseTypeArgument typeArguments
    }
    class InnerObjectType {
        +ObjectType outerType
        +BaseTypeArgument typeArguments
    }
    class GenericType {
        +String name
        +int dimension
    }
    class Types {
        +Collection~Type~ collection
    }

    BaseType <|-- Type
    BaseType <|-- Types
    Type <|-- PrimitiveType
    Type <|-- ObjectType
    Type <|-- GenericType
    ObjectType <|-- InnerObjectType
```
*Sources: `src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/GenericType.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/Types.java`*

### Key Implementations:
- **`PrimitiveType`**: Represents standard Java primitives (`int`, `boolean`, `double`, etc.) and `void`. It defines bitmask flags (e.g., `FLAG_INT`, `FLAG_BOOLEAN`) and helper type representations such as `MAYBE_INT_TYPE` used during bytecode evaluation and stack type narrowing [src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java:13-42]().
- **`ObjectType`**: Represents reference class and interface types (e.g., `java/lang/String`) along with optional generic type arguments.
- **`InnerObjectType`**: Models nested or inner classes referencing an enclosing `ObjectType`.
- **`GenericType`**: Represents generic type variables (e.g., `<T>`, `<E>`) with dimension support for arrays of generic types [src/main/java/org/jd/core/v1/model/javasyntax/type/GenericType.java:12-24]().
- **`Types`**: Extends `DefaultList<Type>` to manage multi-type structures (such as union types or multi-catch exceptions) [src/main/java/org/jd/core/v1/model/javasyntax/type/Types.java:14]().

---

## 2. Type Arguments and Wildcards

Generics and wildcards are modeled separately from raw types via `BaseTypeArgument` and `TypeArgument` implementations. These classes support upper/lower bounds checking (`isTypeArgumentAssignableFrom`) and visitor traversal.

```mermaid
classDiagram
    class BaseTypeArgument {
        <<interface>>
        +isTypeArgumentAssignableFrom(Map typeBounds, BaseTypeArgument arg) boolean
        +typeArgumentSize() int
        +accept(TypeArgumentVisitor visitor)
    }
    class TypeArgument {
        <<interface>>
    }
    class WildcardTypeArgument {
        +WILDCARD_TYPE_ARGUMENT
    }
    class WildcardExtendsTypeArgument {
        +Type type
    }
    class WildcardSuperTypeArgument {
        +Type type
    }
    class DiamondTypeArgument {
        +DIAMOND
    }

    BaseTypeArgument <|-- TypeArgument
    BaseTypeArgument <|-- BaseType
    TypeArgument <|-- WildcardTypeArgument
    TypeArgument <|-- WildcardExtendsTypeArgument
    TypeArgument <|-- WildcardSuperTypeArgument
    TypeArgument <|-- DiamondTypeArgument
```
*Sources: `src/main/java/org/jd/core/v1/model/javasyntax/type/BaseTypeArgument.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardTypeArgument.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardExtendsTypeArgument.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardSuperTypeArgument.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/DiamondTypeArgument.java`*

### Argument Variations:
- **`WildcardTypeArgument`**: Unbounded wildcard (`?`) [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardTypeArgument.java:12-14]().
- **`WildcardExtendsTypeArgument`**: Upper-bounded wildcard (`? extends T`) [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardExtendsTypeArgument.java:12-17]().
- **`WildcardSuperTypeArgument`**: Lower-bounded wildcard (`? super T`) [src/main/java/org/jd/core/v1/model/javasyntax/type/WildcardSuperTypeArgument.java:12-17]().
- **`DiamondTypeArgument`**: Represents diamond operator inference (`<>`) in constructor invocations [src/main/java/org/jd/core/v1/model/javasyntax/type/DiamondTypeArgument.java:12-15]().

---

## 3. Visitor Infrastructure

The type system provides two decoupled visitor interfaces: `TypeVisitor` for walking type nodes and `TypeArgumentVisitor` for visiting type arguments and wildcards.

```mermaid
classDiagram
    class TypeVisitor {
        <<interface>>
        +visit(PrimitiveType type)
        +visit(ObjectType type)
        +visit(InnerObjectType type)
        +visit(Types types)
        +visit(GenericType type)
    }
    class AbstractNopTypeVisitor {
        <<abstract>>
    }
    class TypeArgumentVisitor {
        <<interface>>
    }
    class AbstractNopTypeArgumentVisitor {
        <<abstract>>
    }

    TypeVisitor <|.. AbstractNopTypeVisitor
    TypeArgumentVisitor <|.. AbstractNopTypeArgumentVisitor
```
*Sources: `src/main/java/org/jd/core/v1/model/javasyntax/type/TypeVisitor.java`, `src/main/java/org/jd/core/v1/model/javasyntax/type/AbstractNopTypeVisitor.java`*

- **`TypeVisitor` / `AbstractNopTypeVisitor`**: Defines handlers for primitives, object types, inner classes, type collections, and generic parameters [src/main/java/org/jd/core/v1/model/javasyntax/type/TypeVisitor.java:10-16]().
- **`TypeArgumentVisitor` / `AbstractNopTypeArgumentVisitor`**: Handles traversal across type arguments, wildcards, and type bounds without requiring implementations to override every single visit method.

---

# Page: Visitor Infrastructure and Collections

# Visitor Infrastructure and Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/AbstractNopExpressionVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/AbstractNopExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/ExpressionVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/ExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodInvocationExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodInvocationExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java)
- [src/main/java/org/jd/core/v1/util/Base.java](src/main/java/org/jd/core/v1/util/Base.java)
- [src/main/java/org/jd/core/v1/util/DefaultList.java](src/main/java/org/jd/core/v1/util/DefaultList.java)

</details>



This section covers the core AST traversal infrastructure and collection utilities in `jd-core`. It details `AbstractJavaSyntaxVisitor`, no-op visitor patterns, and polymorphic collection wrappers (`Base` and `DefaultList`) that simplify navigation and mutation of the Abstract Syntax Tree.

---

## 1. Abstract Java Syntax Visitor Hierarchy

The central traversal mechanism for the Java syntax model is `AbstractJavaSyntaxVisitor` [src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:19-19](). Instead of forcing implementers to write boilerplate dispatcher methods across every syntactic category, `AbstractJavaSyntaxVisitor` implements all major visitor interfaces: `DeclarationVisitor`, `ExpressionVisitor`, `ReferenceVisitor`, `StatementVisitor`, `TypeVisitor`, and `TypeParameterVisitor` [src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java:19-19]().

Subclasses can selectively override visit methods for specific nodes (such as statements or expressions) while relying on default deep-traversal behaviors for everything else. Prominent subclasses include `SingleLineStatementVisitor` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java:18-18]() for inspecting statement line ranges and `AbstractUpdateExpressionVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java:19-19]() for transforming expressions during AST update passes.

```mermaid
graph TD
    VisitorBase["AbstractJavaSyntaxVisitor"] -->|implements| Decl["DeclarationVisitor"]
    VisitorBase -->|implements| Expr["ExpressionVisitor"]
    VisitorBase -->|implements| Stmt["StatementVisitor"]
    VisitorBase -->|implements| Type["TypeVisitor"]
    VisitorBase -->|implements| Ref["ReferenceVisitor"]
    VisitorBase -->|implements| Param["TypeParameterVisitor"]
    
    Sub1["SingleLineStatementVisitor"] -->|extends| VisitorBase
    Sub2["AbstractUpdateExpressionVisitor"] -->|extends| VisitorBase
```
*Figure 1: Visitor Interface Integration and Specialization Subclasses*

Sources: `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java`, `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java`, `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java`

---

## 2. Nop Visitors and Partial Overrides

When a visitor only needs to inspect a narrow subset of expression or statement nodes, implementing the full `ExpressionVisitor` interface [src/main/java/org/jd/core/v1/model/javasyntax/expression/ExpressionVisitor.java:10-47]() creates unnecessary verbosity. The codebase provides no-op adapter classes like `AbstractNopExpressionVisitor` [src/main/java/org/jd/core/v1/model/javasyntax/expression/AbstractNopExpressionVisitor.java:10-47]() which supply empty implementations for every visit method:

* `AbstractNopExpressionVisitor` defines empty stub overrides for all 37 expression types [src/main/java/org/jd/core/v1/model/javasyntax/expression/AbstractNopExpressionVisitor.java:11-46]() defined in `ExpressionVisitor` [src/main/java/org/jd/core/v1/model/javasyntax/expression/ExpressionVisitor.java:11-47]().
* This pattern allows custom analysis passes to focus exclusively on relevant expressions (e.g., `MethodInvocationExpression` [src/main/java/org/jd/core/v1/model/javasyntax/expression/MethodInvocationExpression.java:13-69]() or `TernaryOperatorExpression` [src/main/java/org/jd/core/v1/model/javasyntax/expression/TernaryOperatorExpression.java:12-74]()) without cluttering the codebase with blank delegation methods.

Sources: `src/main/java/org/jd/core/v1/model/javasyntax/expression/AbstractNopExpressionVisitor.java`, `src/main/java/org/jd/core/v1/model/javasyntax/expression/ExpressionVisitor.java`

---

## 3. Polymorphic Collections: `Base` and `DefaultList`

AST nodes often appear either as a single instance or as a list of instances (e.g., an expression vs. a list of expression parameters). To avoid repeated null-checks and type casting, `jd-core` introduces a polymorphic collection infrastructure.

### The `Base<T>` Interface
The `Base<T>` interface [src/main/java/org/jd/core/v1/util/Base.java:14-53]() represents either a single element or a collection of elements. By implementing `Iterable<T>` [src/main/java/org/jd/core/v1/util/Base.java:14-14](), any single AST node can act as its own single-element iterable container [src/main/java/org/jd/core/v1/util/Base.java:35-52]().

### The `DefaultList<E>` Class
`DefaultList<E>` extends `ArrayList<E>` [src/main/java/org/jd/core/v1/util/DefaultList.java:16-16]() and implements `Base<E>` (via inheritance or composition). It adds convenience methods for stack/queue operations and immutable empty-list handling:
* `getFirst()` and `getLast()` [src/main/java/org/jd/core/v1/util/DefaultList.java:49-55]()
* `removeFirst()` and `removeLast()` [src/main/java/org/jd/core/v1/util/DefaultList.java:57-63]()
* Varargs constructors for inline list creation (`DefaultList(E element, E... elements)`) [src/main/java/org/jd/core/v1/util/DefaultList.java:29-37]()
* An internal optimized `EmptyList` implementation that throws `UnsupportedOperationException` on mutation and returns an empty iterator [src/main/java/org/jd/core/v1/util/DefaultList.java:77-94]().

```mermaid
graph TD
    BaseInterface["Base<T>"] -->|extends| Iterable["Iterable<T>"]
    ArrayListClass["ArrayList<E>"] -->|extendedBy| DefaultListClass["DefaultList<E>"]
    DefaultListClass -->|implements| BaseInterface
    DefaultListClass -->|contains| EmptyListInner["EmptyList<E>"]
    EmptyListInner -->|extends| DefaultListClass
```
*Figure 2: Collection Model Architecture bridging `Base` and `DefaultList`*

Sources: `src/main/java/org/jd/core/v1/util/Base.java`, `src/main/java/org/jd/core/v1/util/DefaultList.java`

---

## 4. Traversal Mechanics and List Processing

Visitors navigating statements and expressions frequently encounter `BaseExpression` or `BaseStatement` containers. For example, `SingleLineStatementVisitor` implements `acceptListStatement(List<? extends Statement> list)` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java:194-205]() to efficiently handle statement blocks depending on their size (0, 1, or many statements).

Similarly, `AbstractUpdateExpressionVisitor` utilizes `updateBaseExpression(BaseExpression baseExpression)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java:22-38]() to inspect whether a `BaseExpression` wraps a single expression or a `DefaultList`, iterating over list iterators when necessary to update elements in place [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java:27-37]().

Sources: `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SingleLineStatementVisitor.java`, `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AbstractUpdateExpressionVisitor.java`

---

# Page: Class File to Java Syntax Conversion

# Class File to Java Syntax Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/classfile/ClassFile.java](src/main/java/org/jd/core/v1/model/classfile/ClassFile.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ConstructorDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ConstructorDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/MethodDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/MethodDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/TypeArguments.java](src/main/java/org/jd/core/v1/model/javasyntax/type/TypeArguments.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java)

</details>



## Purpose and Scope

The Class File to Java Syntax Conversion subsystem is the core processing engine of `jd-core`. It translates a low-level, binary-derived `ClassFile` model into a structured, high-level Java Abstract Syntax Tree (`CompilationUnit`) containing declarations, statements, expressions, and type references. 

Orchestrated primarily by `ConvertClassFileProcessor`, this subsystem bridges raw JVM bytecode and constant pools with readable Java syntax through a multi-stage pipeline involving control flow graph reduction, stack-based bytecode parsing, statement structuring, type resolution, and AST normalization passes.

```mermaid
graph TD
  CF["ClassFile"] --> CFP["ConvertClassFileProcessor"]
  CFP --> TM["TypeMaker"]
  CFP --> LVM["LocalVariableMaker"]
  CFP --> BCP["ByteCodeParser"]
  BCP --> SM["StatementMaker"]
  SM --> CFG["ControlFlowGraphReducer"]
  CFG --> UJP["UpdateJavaSyntaxTreeProcessor"]
  UJP --> CU["CompilationUnit"]

  subgraph "Conversion Pipeline"
    CFP
    TM
    LVM
    BCP
    SM
    CFG
    UJP
  end
```
*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:43-80`*, `src/main/java/org/jd/core/v1/model/classfile/ClassFile.java:18-42`*

---

## 4.1. Declaration Conversion

`ConvertClassFileProcessor` serves as the entry point for turning a `ClassFile` model into a Java type declaration. It inspects class access flags to determine whether the binary represents a standard class, interface, enum, annotation, or module. It leverages `TypeMaker` to parse class signatures, superclasses, and implemented interfaces, and constructs corresponding AST nodes such as `ClassFileClassDeclaration`, `ClassFileInterfaceDeclaration`, `ClassFileEnumDeclaration`, and `ClassFileAnnotationDeclaration`.

For detailed information on how members, annotations, and nested types are assembled, see [Declaration Conversion](#4.1).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:56-125`*

---

## 4.2. Control Flow Graph Construction and Reduction

To convert unstructured method bytecode containing arbitrary jumps and branch instructions into structured Java loops and conditionals, `jd-core` builds a Control Flow Graph (CFG) of `BasicBlock` elements. The CFG analyzer tracks execution paths and nesting levels, using a cycle-detection watchdog to handle complex loops before passing the graph to reduction algorithms.

For detailed information on basic blocks, loop models, and structured control flow reduction, see [Control Flow Graph Construction and Reduction](#4.2).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:80-130`*

---

## 4.3. Bytecode Parsing to Expressions

The `ByteCodeParser` evaluates method instruction streams by simulating an operand stack. It dispatches individual JVM opcodes, handles method and constructor invocations, processes field accesses, and reconstructs high-level expressions including complex string concatenations and arithmetic operations.

For detailed information on opcode dispatch, stack simulation, and expression builders, see [Bytecode Parsing to Expressions](#4.3).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:88-126`*

---

## 4.4. Statement Generation

Once expressions and basic blocks are established, `StatementMaker` translates low-level blocks and jump instructions into high-level Java statements. This component identifies and structures `for`, `while`, and `do-while` loops, `switch` blocks, `try-catch-finally` clauses, `try-with-resources` constructs, and `synchronized` blocks.

For detailed information on statement grouping and syntax reconstruction, see [Statement Generation](#4.4).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:89-130`*

---

## 4.5. Local Variables and Frames

The `LocalVariableMaker` and associated `Frame` and `RootFrame` models manage variable scopes, register allocations, and local variable naming across method bodies. They analyze variable liveness and debugging attribute tables to generate clean variable declarations and eliminate synthetic variable artifacts.

For detailed information on scoping rules, frame hierarchies, and variable naming, see [Local Variables and Frames](#4.5).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:132-155`*

---

## 4.6. Type Resolution: TypeMaker

`TypeMaker` is responsible for parsing class and method signatures from the constant pool, maintaining type caches, loading super-type hierarchies, determining assignability, and matching method descriptors during invocation resolution. It converts internal JVM type descriptors into robust `Type`, `ObjectType`, and `PrimitiveType` AST nodes.

For detailed information on signature parsing and hierarchy resolution, see [Type Resolution: TypeMaker](#4.6).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:58-61`*

---

## 4.7. Generics: Type Parameter to Type Argument Binding

Generic type safety and parameterization in bytecode often undergo erasure. The binder classes and binding visitors reconstruct generic type arguments, bounds, and wildcard relationships by cross-referencing class signatures and member declarations against enclosing type parameters.

For detailed information on type parameter binding algorithms, see [Generics: Type Parameter to Type Argument Binding](#4.7).

*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:44-54`*

---

## 4.8. AST Update Passes (Steps 0–2)

Following initial AST generation, `UpdateJavaSyntaxTreeProcessor` executes a series of refinement passes (Steps 0 through 2). These passes clean up redundant casts, insert explicit autoboxing and unboxing wrappers, normalize integer types, map synthetic inner class references (using processors like `InitInnerClassVisitor`), initialize fields, and sort class members according to standard Java conventions.

```mermaid
graph TD
  UJP["UpdateJavaSyntaxTreeProcessor"] --> IICV["InitInnerClassVisitor"]
  IICV --> UFARV["UpdateFieldDeclarationsAndReferencesVisitor"]
  
  subgraph "AST Update Pipeline"
    UJP
    IICV
    UFARV
  end
```
*Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:32-76`*

For detailed information on the specific visitor passes and pipeline ordering, see [AST Update Passes (Steps 0–2)](#4.8).

---

# Page: Declaration Conversion

# Declaration Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/classfile/ClassFile.java](src/main/java/org/jd/core/v1/model/classfile/ClassFile.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ClassDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ClassDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ConstructorDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ConstructorDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/MethodDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/MethodDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/TypeArguments.java](src/main/java/org/jd/core/v1/model/javasyntax/type/TypeArguments.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileClassDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileClassDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileTypeDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileTypeDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java)
- [src/test/java/org/jd/core/v1/ControlFlowGraphTest.java](src/test/java/org/jd/core/v1/ControlFlowGraphTest.java)

</details>



## Purpose and Scope
Declaration Conversion is the initial phase of transforming binary-deserialized `ClassFile` structures into the high-level Java Syntax Abstract Syntax Tree (AST). Handled primarily by `ConvertClassFileProcessor`, this subsystem inspects a `ClassFile` model's access flags, attributes, and signatures to construct corresponding type declarations (`CompilationUnit`), including classes, interfaces, enums, annotations, and modules, while initializing inner class relationships and annotations.

Sources:
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:37-80`

---

## ConvertClassFileProcessor and Type Dispatch
The `ConvertClassFileProcessor` implements the `Processor` interface, accepting a `Message` containing a `ClassFile` body and a `typeMaker` header [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:43-60](). It inspects the class flags to determine the specific category of declaration to instantiate:

1. **Enums**: Discovered via `classFile.isEnum()`, delegated to `convertEnumDeclaration(...)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:65-66]().
2. **Annotations**: Discovered via `classFile.isAnnotation()`, delegated to `convertAnnotationDeclaration(...)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:67-68]().
3. **Modules**: Discovered via `classFile.isModule()`, delegated to `convertModuleDeclaration(...)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:69-70]().
4. **Interfaces**: Discovered via `classFile.isInterface()`, delegated to `convertInterfaceDeclaration(...)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:71-72]().
5. **Classes**: Default fallback handled by `convertClassDeclaration(...)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:73-75]().

```mermaid
graph TD
    Message["Message"] --> Processor["ConvertClassFileProcessor.process()"]
    Processor --> CheckEnum{"classFile.isEnum()"}
    CheckEnum -- Yes --> EnumDecl["convertEnumDecorator()"]
    CheckEnum -- No --> CheckAnnot{"classFile.isAnnotation()"}
    CheckAnnot -- Yes --> AnnotDecl["convertAnnotationDeclaration()"]
    CheckAnnot -- No --> CheckMod{"classFile.isModule()"}
    CheckMod -- Yes --> ModDecl["convertModuleDeclaration()"]
    CheckMod -- No --> CheckInt{"classFile.isInterface()"}
    CheckInt -- Yes --> IntDecl["convertInterfaceDeclaration()"]
    CheckInt -- No --> ClassDecl["convertClassDeclaration()"]
    
    EnumDecl --> Result["CompilationUnit"]
    AnnotDecl --> Result
    ModDecl --> Result
    IntDecl --> Result
    ClassDecl --> Result
```
*Diagram 1: ConvertClassFileProcessor Type Dispatch Flow*

Sources:
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:43-80`

---

## Annotation and Signature Integration
During the creation of type declarations, class-level annotations and signatures must be parsed and mapped into the Java syntax model:

- **Annotations**: `AnnotationConverter` parses visible and invisible annotations from the attributes map, translating bytecode element-value pairs into `BaseAnnotationReference` nodes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java:20-51](). Primitive values, class literals (`TypeReferenceDotClassExpression`), and nested annotations are fully realized [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java:112-154]().
- **Type Parameters & Bounds**: `TypeMaker` parses the signature attribute using `PopulateBindingsWithTypeParameterVisitor` to bind type parameters and constraints (`TypeParameterWithTypeBounds`) before generating supertypes and implemented interfaces [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:44-54]().

Sources:
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/ConvertClassFileProcessor.java:82-125`
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java:20-51`

---

## Inner Class and Synthetic Member Processing
Inner classes, anonymous classes, and local classes require special handling to reconstruct synthetic fields (such as `this$` outer references and `val$` captured local variables) and adjust constructor parameter lists. This is performed via `InitInnerClassVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:32-76]().

When visiting a `ConstructorDeclaration`, the visitor scans early statements for assignments to fields starting with `this$` or `val$` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:80-125](). It then strips these synthetic parameters from the formal parameter list so that the decompiled source matches standard Java syntax [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:132-155]().

```mermaid
graph TD
    Visitor["InitInnerClassVisitor.visit(ConstructorDeclaration)"] --> ScanStmts["Iterate Statements"]
    ScanStmts --> CheckExpr{"Expression Type?"}
    CheckExpr -- "this$ field" --> OuterRef["Mark outerTypeFieldName and remove first parameter"]
    CheckExpr -- "val$ field" --> CaptureRef["Add to syntheticInnerFieldNames"]
    CheckExpr -- "Super/This Invocation" --> BreakScan["Stop statement stripping"]
    
    OuterRef --> CleanParams["Strip synthetic parameters from FormalParameters"]
    CaptureRef --> CleanParams
    BreakScan --> CleanParams
```
*Diagram 2: InitInnerClassVisitor Constructor Parameter Adjustments*

Sources:
- `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInnerClassVisitor.java:32-155`

---

# Page: Control Flow Graph Construction and Reduction

# Control Flow Graph Construction and Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java](src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java)
- [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java](src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java)

</details>



## Purpose and Scope

Section 4.2 covers the control flow graph (CFG) subsystem of `jd-core`, which bridges low-level bytecode instructions (`AttributeCode`) inside class files and high-level structured Java statements (`if`, `while`, `for`, `switch`). The process involves scanning instruction offsets, establishing basic block leaders, constructing edge relationships, analyzing dominator trees, and reducing arbitrary jumps into structured loops and conditional blocks.

For detailed information on individual components, refer to the child pages:
- [BasicBlock and Loop Models](#4.2.1) — Covers `BasicBlock` types, flags, edge lists, `Loop` models, and watchdog cycle detection.
- [ControlFlowGraphReducer and Loop Reducer](#4.2.2) — Covers reduction algorithms, dominator computation, and transformation of branches into structured constructs.

---

## CFG Construction Architecture

The CFG construction phase begins when `ControlFlowGraphMaker.make()` processes a compiled method's bytecode attribute (`AttributeCode`). It inspects opcodes to find instruction leaders—targets of jumps, branches, exception handlers, and instructions immediately following control flow operators—and partitions the linear byte array into discrete basic blocks.

```mermaid
graph TD
    Method["Method"] --> Make["ControlFlowGraphMaker.make()"]
    Make --> AttributeCode["AttributeCode"]
    Make --> BasicBlockArray["BasicBlock[] map"]
    BasicBlockArray --> ControlFlowGraph["ControlFlowGraph"]
```
Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java:31-54]()

Each `BasicBlock` is assigned a type mask (e.g., `TYPE_STATEMENTS`, `TYPE_CONDITIONAL_BRANCH`, `TYPE_GOTO`) and bidirectional links (`next`, `branch`, `predecessors`) that establish the initial unstructured flow graph.

---

## Control Flow Reduction Overview

Once the raw CFG is constructed, it undergoes iterative reduction passes. Unstructured control flow graphs often contain arbitrary jumps (`GOTO`), complex conditional chains, and backward edges that represent loops. 

```mermaid
graph TD
    ControlFlowGraph["ControlFlowGraph"] --> Dominator["ControlFlowGraphLoopReducer.buildDominatorIndexes()"]
    Dominator --> NaturalLoops["ControlFlowGraphLoopReducer.identifyNaturalLoops()"]
    NaturalLoops --> Reducer["ControlFlowGraphReducer"]
    Reducer --> StructuredAST["StructuredAST / Statements"]
```
Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:22-63](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:65-103]()

The reduction engine calculates dominator trees using iterative bitset data-flow equations, identifies natural loops via back-edges, and structures nested or exceptional control flow before statement generation.

---

# Page: BasicBlock and Loop Models

# BasicBlock and Loop Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java)

</details>



## Purpose and Scope
This page covers the core data structures used in control flow graph (CFG) construction and reduction within the `jd-core` decompilation pipeline: `BasicBlock`, `Loop`, and `WatchDog`. These classes represent individual basic blocks with rich semantic bitmask types, directed edges, structured loop boundaries, and cycle detection mechanisms to prevent infinite loops during graph traversal and transformation.

---

## 1. BasicBlock Types and Bitmask Groups

The `BasicBlock` class models a sequence of bytecode instructions with a single entry and single exit point, augmented with classification flags that describe its semantic role in the control flow graph [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:15-48]().

Types are defined as bitmasks (powers of two), allowing blocks to possess multiple characteristics simultaneously. Key type definitions include:
- `TYPE_START` and `TYPE_END`: Entry and exit boundaries [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:17-18]().
- `TYPE_STATEMENTS`: Standard sequential statement blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:19]().
- `TYPE_IF`, `TYPE_IF_ELSE`, `TYPE_CONDITIONAL_BRANCH`: Branching and condition blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:32-34]().
- `TYPE_LOOP`, `TYPE_LOOP_START`, `TYPE_LOOP_CONTINUE`, `TYPE_LOOP_END`: Loop structural markers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:39-42]().
- `TYPE_SWITCH`, `TYPE_SWITCH_DECLARATION`, `TYPE_SWITCH_BREAK`: Switch statement structures [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:23-25]().
- `TYPE_TRY`, `TYPE_TRY_DECLARATION`, `TYPE_TRY_JSR`, `TYPE_TRY_ECLIPSE`: Exception handling blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:26-29]().

To facilitate efficient querying during reduction passes, `BasicBlock` groups collections of types into bitmask categories [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:49-53]():
- `GROUP_SINGLE_SUCCESSOR`: Blocks that naturally flow into a single subsequent block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:49]().
- `GROUP_SYNTHETIC`: Generated or structural markers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:50]().
- `GROUP_CODE`: Executable statement or control instruction blocks [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:51]().
- `GROUP_END`: Terminal or flow-terminating nodes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:52]().
- `GROUP_CONDITION`: Boolean condition evaluators [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:53]().

Additionally, immutable singleton constants are pre-defined for common synthetic control targets such as `SWITCH_BREAK`, `LOOP_START`, `LOOP_CONTINUE`, `LOOP_END`, `END`, and `RETURN` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:65-71]().

Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java`

---

## 2. BasicBlock Edges and Navigation

Each `BasicBlock` instance maintains directional references to successor blocks, conditions, and sub-expressions, along with bytecode offset boundaries (`fromOffset`, `toOffset`) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:75-90]().

Key navigation and topology fields include:
- `next`: The primary sequential successor block.
- `branch`: The target block when a conditional branch succeeds or an alternate path is taken.
- `condition`: Associated condition block or expression evaluating the branch.
- `sub1`, `sub2`: Sub-components used in ternary operators or complex nested constructs.
- `exceptionHandlers`: Exception handlers covering this block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:87]().
- `switchCases`: Case branches if the block represents a switch [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:88]().
- `predecessors`: A `HashSet` tracking incoming edges to the block for graph traversal and structural analysis [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java:89]().

```mermaid
graph TD
    subgraph "ControlFlowGraph Space"
        BB1["BasicBlock (TYPE_STATEMENTS)"]
        BB2["BasicBlock (TYPE_IF)"]
        BB3["BasicBlock (TYPE_GOTO)"]
        BB4["BasicBlock (TYPE_RETURN)"]
        
        BB1 -->|"next"| BB2
        BB2 -->|"branch"| BB3
        BB2 -->|"next"| BB4
        BB3 -->|"predecessors"| BB2
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java`

---

## 3. Loop Model

The `Loop` class encapsulates structured loop constructs identified during CFG reduction [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:13-17](). It tracks the loop's entry point, constituent basic blocks, and exit target:

- `start`: The header `BasicBlock` where the loop begins [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:14]().
- `members`: A `HashSet<BasicBlock>` containing all blocks that belong to the loop body [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:15]().
- `end`: The exit `BasicBlock` following loop termination [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:16]().

The class implements standard `equals`, `hashCode`, and `toString` methods to support identification and manipulation in reduction passes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java:44-78]().

```mermaid
graph TD
    subgraph "Loop Model Space"
        LP["Loop"]
        START["BasicBlock start"]
        MEMS["HashSet members"]
        END["BasicBlock end"]
        
        LP -->|"getStart"| START
        LP -->|"getMembers"| MEMS
        LP -->|"getEnd"| END
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/Loop.java`

---

## 4. WatchDog Cycle Detection

Because control flow graphs derived from arbitrary bytecode can contain complex cycles, jumps, or malformed structures, `WatchDog` provides cycle detection during graph traversals and reductions [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/cfg/BasicBlock.java] [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:14-31]().

`WatchDog` maintains a set of visited directed `Link` objects, where each link pairs a parent block index with a child block index [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:15-40]().

- `check(BasicBlock parent, BasicBlock child)`: Verifies if the transition from `parent` to `child` has already been traversed. If the child is not part of `GROUP_END` and the link already exists in the tracking set, a `RuntimeException` is thrown to halt infinite recursion [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:21-31]().
- `clear()`: Resets the watchdog state between independent analysis passes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java:17-19]().

```mermaid
graph TD
    subgraph "WatchDog Verification Flow"
        WD["WatchDog.check(parent, child)"]
        MATCH["child.matchType(GROUP_END)?"]
        EXISTS{"Link already in links?"}
        ERR["Throw RuntimeException"]
        ADD["Add Link to HashSet"]
        
        WD --> MATCH
        MATCH -->|"Yes"| END([Pass])
        MATCH -->|"No"| EXISTS
        EXISTS -->|"Yes"| ERR
        EXISTS -->|"No"| ADD
    end
```
Sources: `src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/WatchDog.java`

---

# Page: ControlFlowGraphReducer and Loop Reducer

# ControlFlowGraphReducer and Loop Reducer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java](src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java)
- [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java](src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java)

</details>



## Purpose and Scope

The reduction subsystem transforms a raw, unstructured control flow graph (CFG) consisting of jump instructions, basic blocks, and conditional branches into structured high-level constructs (`if`, `if-else`, `while`, `for`, `do-while`, and `switch` statements). This phase is orchestrated primarily by `ControlFlowGraphReducer` and `ControlFlowGraphLoopReducer`, working in tandem with `BasicBlock` and `Loop` models.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-63]()`

---

## ControlFlowGraphReducer Implementation

`ControlFlowGraphReducer` performs a recursive traversal of the `ControlFlowGraph` starting from the entry block (`cfg.getStart()`). It maintains a `BitSet` of visited basic block indices to prevent infinite loops during graph traversal.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CFGR["ControlFlowGraphReducer.reduce(ControlFlowGraph)"] --> StartBB["BasicBlock TYPE_START"]
        StartBB --> SwitchBlock["basicBlock.getType()"]
        SwitchBlock -->|TYPE_IF / TYPE_IF_ELSE| Next1["reduce(visited, basicBlock.getNext(), jsrTargets)"]
        SwitchBlock -->|TYPE_CONDITIONAL_BRANCH| CondBranch["ControlFlowGraphReducer.reduceConditionalBranch()"]
        SwitchBlock -->|TYPE_LOOP| LoopRed["ControlFlowGraphReducer.reduceLoop()"]
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62]()
```

Depending on the `BasicBlock` type, `ControlFlowGraphReducer` dispatches to specialized reduction routines:
* `TYPE_START`, `TYPE_STATEMENTS`, `TYPE_IF`, `TYPE_IF_ELSE`, `TYPE_SWITCH`: Delegates directly to `reduce(visited, basicBlock.getNext(), jsrTargets)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:33-43]().
* `TYPE_CONDITIONAL_BRANCH`, `TYPE_CONDITION`: Aggregates consecutive conditions and routes to `reduceConditionalBranch(visited, basicBlock, jsrTargets)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:44-49]().
* `TYPE_LOOP`: Delegates to loop structuring handlers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:56-57]().

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62]()`

---

## Conditional Branch Aggregation and Structuring

When encountering conditional branches, `reduceConditionalBranch` repeatedly invokes `aggregateConditionalBranches` until no further boolean expression combinations (`&&`, `||`, ternary operators) can be folded. 

```mermaid
sequenceDiagram
    participant CFGR as ControlFlowGraphReducer
    participant BB as BasicBlock
    participant WD as WatchDog

    CFGR->>BB: reduceConditionalBranch(visited, basicBlock, jsrTargets)
    loop Aggregate
        CFGR->>BB: aggregateConditionalBranches(basicBlock)
    end
    CFGR->>WD: new WatchDog()
    alt next == branch
        CFGR->>BB: createIf(basicBlock, END, END, branch)
    else Single Successor Chain
        CFGR->>WD: check(nextNext, nextNext.getNext())
        CFGR->>BB: createIf(...) or createIfElse(...)
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:64-154]()
```

The structuring algorithm inspects the immediate successor (`next`) and the branch target (`branch`) to determine whether to construct a simple `if`, an `if-else` block, or a ternary conditional expression (`TYPE_TERNARY_OPERATOR`).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:64-154]()`

---

## Loop Reducer and Dominator Tree Analysis

`ControlFlowGraphLoopReducer` is responsible for identifying natural loops and structuring them into high-level loops (`while`, `for`, `do-while`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CFGLR["ControlFlowGraphLoopReducer"] --> Dominators["buildDominatorIndexes(ControlFlowGraph)"]
        Dominators --> Identify["identifyNaturalLoops(ControlFlowGraph, BitSet[])"]
        Identify --> Search["searchLoopMemberIndexes()"]
        Search --> BuildLoop["Loop Model Construction"]
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-150]()
```

### Dominator Index Calculation
The method `buildDominatorIndexes` computes the dominator set for every `BasicBlock` in the CFG using an iterative data-flow fixed-point algorithm:
1. Initialize the entry block's dominator bitset to contain only the entry block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:22-30]().
2. Initialize all other blocks' dominator bitsets to universal sets (all bits flipped) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:31-35]().
3. Iteratively intersect predecessor dominator sets until convergence [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:41-60]().

### Natural Loop Identification
Once dominators are computed, `identifyNaturalLoops` checks for back-edges (where a block jumps to one of its dominators) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:65-103](). For each back-edge found, loop members are aggregated, and a `Loop` structure is instantiated.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-166]()`

---

## Safety Mechanisms: WatchDog

During complex graph reductions where linear chains of basic blocks are scanned and validated (such as in `reduceConditionalBranch`), `WatchDog` instances protect the decompiler pipeline against infinite loops or malformed block sequences.

* **Cycle Detection**: `WatchDog.check` monitors traversal steps across block iterations [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:105]().
* **State Reset**: Successive traversal paths clear or re-initialize the watchdog state when moving across independent branch arms [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:133]().

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:79-108]()`

---

# Page: Bytecode Parsing to Expressions

# Bytecode Parsing to Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileMethodInvocationExpression.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileMethodInvocationExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileNewExpression.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileNewExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StringConcatenationUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StringConcatenationUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java)

</details>



## Purpose and Scope
This section covers the conversion of raw Java virtual machine bytecode instructions into Java syntax expression trees. Centered around `ByteCodeParser`, this subsystem processes method bytecode within basic blocks, simulates the JVM operand stack using expression nodes, dispatches opcodes, handles method/constructor invocations, applies type parameter binders for generics, and reconstructs high-level constructs such as string concatenations and bridge methods.

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:46-82]()`

---

## 1. Bytecode Opcode Dispatch and Operand Stack

The core engine for parsing bytecode instructions is `ByteCodeParser.parse(...)`. It iterates over the byte array of a method's `Code` attribute within the offsets defined by a `BasicBlock`. Instead of evaluating raw primitive values, it operates on a symbolic evaluation stack implemented as `DefaultStack<Expression>`.

```mermaid
graph TD
    BasicBlock[BasicBlock] -->|provides offsets| ByteCodeParser[ByteCodeParser.parse]
    Method[Method Attribute Code] -->|reads bytecode stream| ByteCodeParser
    ByteCodeParser -->|dispatches opcode| OpcodeSwitch[Opcode Switch Statement]
    OpcodeSwitch -->|pushes/pops| OperandStack[DefaultStackExpression]
    OperandStack -->|produces AST| ExpressionNodes[Expression AST Nodes]

    subCode["Sources: ByteCodeParser.java"]
    style subCode fill:none,stroke:none
```
*Figure 1: Bytecode parsing data flow mapping basic blocks and bytecode bytes to expression evaluation stack.*

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:85-126]()`

---

## 2. Invocation Handling and Type Parameter Binding

Method invocations (`INVOKEVIRTUAL`, `INVOKESPECIAL`, `INVOKESTATIC`, `INVOKEINTERFACE`) and object creation instructions (`NEW`) generate specialized expression nodes such as `ClassFileMethodInvocationExpression` and `ClassFileNewExpression`.

To support Java 5+ generics, type parameters must be bound to actual type arguments. The library abstracts this using `AbstractTypeParametersToTypeArgumentsBinder`, with specific implementations for Java 5 (`Java5TypeParametersToTypeArgumentsBinder`) and legacy Java (`JavaTypeParametersToTypeArgumentsBinder`).

```mermaid
graph TD
    InvokeOp[Method Invocation Opcode] -->|creates| MethodInv[ClassFileMethodInvocationExpression]
    MethodInv -->|uses binder| Binder[AbstractTypeParametersToTypeArgumentsBinder]
    Binder -->|Java 5 generics| Java5Binder[Java5TypeParametersToTypeArgumentsBinder]
    Binder -->|Legacy bytecode| JavaBinder[JavaTypeParametersToTypeArgumentsBinder]
    Java5Binder -->|populates bindings| TypeMaker[TypeMaker MethodTypes]

    subCode["Sources: ClassFileMethodInvocationExpression.java, Java5TypeParametersToTypeArgumentsBinder.java"]
    style subCode fill:none,stroke:none
```
*Figure 2: Invocation processing and type argument binding architecture.*

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileMethodInvocationExpression.java:17-49]()`
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java:14-47]()`
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:24-66]()`
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java:14-44]()`

---

## 3. String Concatenation Reconstruction

Java compilers traditionally translate string concatenations (`+` operators) into sequences involving `StringBuilder` or `StringBuffer` (or `invokedynamic` recipes in modern runtimes). `StringConcatenationUtil` detects builder allocation and `append(...)` chains on the expression stack and collapses them back into readable binary operator expressions using the `+` operator.

Key methods in `StringConcatenationUtil`:
- `create(Expression expression, int lineNumber, String typeName)`: Parses nested `append()` calls on `StringBuilder`/`StringBuffer` instances.
- `create(String recipe, BaseExpression parameters)`: Reconstructs concatenations from `invokedynamic` constant pool recipes.
- `create(BaseExpression parameters)`: Flattens parameter lists into binary operator chains.

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StringConcatenationUtil.java:19-120]()`

---

## 4. Bridge Methods and Synthetic Member Updates

Generic type erasure and inner-class field access often generate synthetic bridge methods or accessor methods (e.g., `access$000`). The parsing and expression phases handle these using `UpdateBridgeMethodVisitor` and `UpdateBridgeMethodTypeVisitor` to inline or unwrap synthetic calls back to direct field accesses or properly typed method invocations.

```mermaid
graph TD
    BodyDecl[ClassFileBodyDeclaration] -->|visited by| UpdateVisitor[UpdateBridgeMethodVisitor]
    UpdateVisitor -->|inspects bridge method| MethodDecl[ClassFileMethodDeclaration]
    MethodDecl -->|unwraps return/expression| FieldRef[FieldReferenceExpression]
    MethodDecl -->|unwraps invocation| MethodInv[MethodInvocationExpression]
    UpdateVisitor -->|updates generic return type| TypeMaker[TypeMaker]

    subCode["Sources: UpdateBridgeMethodVisitor.java, UpdateBridgeMethodTypeVisitor.java"]
    style subCode fill:none,stroke:none
```
*Figure 3: Bridge method unwrapping and type updating pass flow.*

Sources:
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java:30-95]()`
- `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java:22-84]()`

---

# Page: Statement Generation

# Statement Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/api/printer/Printer.java](src/main/java/org/jd/core/v1/api/printer/Printer.java)
- [src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java](src/main/java/org/jd/core/v1/model/classfile/ConstantPool.java)
- [src/main/java/org/jd/core/v1/model/fragment/Fragment.java](src/main/java/org/jd/core/v1/model/fragment/Fragment.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/statement/TryStatement.java](src/main/java/org/jd/core/v1/model/javasyntax/statement/TryStatement.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/statement/ClassFileTryStatement.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/statement/ClassFileTryStatement.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeWriter.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SynchronizedStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SynchronizedStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TryWithResourcesStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TryWithResourcesStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateTypeFromTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateTypeFromTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/DeclaredSyntheticLocalVariableVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/DeclaredSyntheticLocalVariableVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveBinaryOpReturnStatementsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveBinaryOpReturnStatementsVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveLastContinueStatementVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveLastContinueStatementVisitor.java)

</details>



This page documents the **Statement Generation** subsystem (`jd-core` section 4.4), which is responsible for translating reduced Control Flow Graphs (`ControlFlowGraph`) and basic blocks into structured Java Abstract Syntax Tree (AST) statement nodes (`Statements`, `Statement`). The core orchestrator for this phase is `StatementMaker`, which coordinates loops, switch statements, synchronized blocks, exceptions, and advanced syntactic constructs like try-with-resources.

---

## 1. StatementMaker Architecture and Control Flow Graph Traversal

The `StatementMaker` class acts as the primary translation engine between the CFG representation and the Java syntax model. It is instantiated per method or constructor via `StatementMaker(TypeMaker, LocalVariableMaker, ClassFileConstructorOrMethodDeclaration)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:64-77]().

The top-level entry point is the `make(ControlFlowGraph cfg)` method [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:79-121](). It initializes local variable scoping frames, kicks off recursive block traversal (`makeStatements`), runs cleanup visitors for `finally` blocks and try-with-resources patterns, optimizes temporary return variables, and handles operators.

```mermaid
graph TD
    CFG["ControlFlowGraph cfg"] --> SM["StatementMaker.make()"]
    SM --> PUSH["LocalVariableMaker.pushFrame()"]
    PUSH --> REC["StatementMaker.makeStatements()"]
    REC --> FIN["RemoveFinallyStatementsVisitor"]
    FIN --> TWR["MergeTryWithResourcesStatementVisitor"]
    TWR --> RET["RemoveBinaryOpReturnStatementsVisitor"]
    RET --> POP["LocalVariableMaker.popFrame()"]
    POP --> OUT["Statements AST"]

    classDef default stroke:#000,fill:#fff;
```

### Sources
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:43-121]()`

---

## 2. Loop and Conditional Generation (`LoopStatementMaker`)

Control flow structures representing loops (`for`, `while`, `do-while`, and enhanced `for-each`) are dispatched to `LoopStatementMaker` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java:33-49](). 

Before building explicit loop nodes, `LoopStatementMaker` strips redundant terminal continue statements using `RemoveLastContinueStatementVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java:56](). For class file major versions supporting Java 5 and above (`majorVersion >= 49`), it attempts to recognize enhanced `for-each` loop patterns over arrays and collections prior to falling back to standard `for` or `while` loops [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java:54-70]().

```mermaid
graph TD
    LS["LoopStatementMaker.makeLoop()"] --> RLC["RemoveLastContinueStatementVisitor"]
    RLC --> CHK{"Java Version >= 5?"}
    CHK -->|Yes| FEA["makeForEachArray() / makeForEachList()"]
    CHK -->|No| FOR["Extract Init, Condition, Update"]
    FEA -->|Matched| RET["Return ForEachStatement"]
    FEA -->|Not Matched| FOR
    FOR --> RET2["Return ForStatement / WhileStatement"]

    classDef default stroke:#000,fill:#fff;
```

### Sources
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java:33-134]()`
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveLastContinueStatementVisitor.java:13-26]()`

---

## 3. Switch Statements and String Switches (`SwitchStatementMaker`)

Switch constructs are initially parsed as primitive integer switch blocks. However, Java 7+ string-based switches compile down to a two-step bytecode pattern: a synthetic switch statement on string `hashCode()` values followed by an ordinal or conditional chain matching exact strings.

`SwitchStatementMaker.makeSwitchString(...)` detects this compiler-generated pattern by inspecting preceding bytecode expressions, mapping synthetic jump indices back to literal string values (`StringConstantExpression`), and rewriting the switch condition and case labels accordingly [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java:23-110]().

### Sources
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/SwitchStatementMaker.java:23-110]()`
* `[src/main/java/org/jd/core/v1/model/javasyntax/expression/StringConstantExpression.java:13-49]()`

---

## 4. Exception Handling, Try/Catch/Finally, and Try-With-Resources

Java bytecode duplicates `finally` block bytecodes across normal exit paths, exception handlers, and return statements. The statement generation pipeline untangles these duplicates using dedicated visitors and pattern matchers:

1. **Finally Pruning**: `RemoveFinallyStatementsVisitor` traverses the AST to identify redundant duplicated statements inside `try`/`catch`/`finally` blocks and prunes them based on control flow terminal instructions (`return`, `throw`, `continue`, `break`) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java:18-121]().
2. **Try-With-Resources Recognition**: `TryWithResourcesStatementMaker` inspects `try` statements with auto-closable resource patterns, verifying resource initialization, null checking, `Throwable` catch clauses, and `addSuppressed()` exception handling invocations to reconstruct clean try-with-resources syntax [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TryWithResourcesStatementMaker.java:24-95]().

```mermaid
graph TD
    TRY["ClassFileTryStatement"] --> RFS["RemoveFinallyStatementsVisitor"]
    RFS --> TWRM["TryWithResourcesStatementMaker.make()"]
    TWRM --> CHK{"Matches AutoCloseable Pattern?"}
    CHK -->|Yes| RES["Reconstruct TryWithResourcesStatement"]
    CHK -->|No| STD["Keep Standard TryStatement"]

    classDef default stroke:#000,fill:#fff;
```

### Sources
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveFinallyStatementsVisitor.java:18-176]()`
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TryWithResourcesStatementMaker.java:24-190]()`

---

## 5. Post-Processing AST Passes

Following initial statement generation, `StatementMaker` executes AST-level cleanup passes to remove compiler-generated artifacts:

* **Binary Op Return Elimination**: `RemoveBinaryOpReturnStatementsVisitor` scans for synthetic assignment and return patterns (such as storing a return value into a temporary variable before returning it) and flattens them into direct return expressions [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveBinaryOpReturnStatementsVisitor.java:22-71]().
* **Frame and Variable Scoping**: Visitors like `ChangeFrameOfLocalVariablesVisitor` ensure that local variable references correctly bind to their proper scoping frames established by block structures [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java:19-29]().

### Sources
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveBinaryOpReturnStatementsVisitor.java:22-75]()`
* `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java:19-54]()`

---

# Page: Local Variables and Frames

# Local Variables and Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/LocalVariableDeclarator.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/LocalVariableDeclarator.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/ObjectType.java](src/main/java/org/jd/core/v1/model/javasyntax/type/ObjectType.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/type/UnmodifiableTypes.java](src/main/java/org/jd/core/v1/model/javasyntax/type/UnmodifiableTypes.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFormalParameter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFormalParameter.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileLocalVariableDeclarator.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileLocalVariableDeclarator.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileLocalVariableReferenceExpression.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileLocalVariableReferenceExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/AbstractLocalVariable.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/AbstractLocalVariable.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/GenericLocalVariable.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/GenericLocalVariable.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/LocalVariableReference.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/LocalVariableReference.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/LocalVariableSet.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/LocalVariableSet.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/ObjectLocalVariable.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/ObjectLocalVariable.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/PrimitiveLocalVariable.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/PrimitiveLocalVariable.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/RootFrame.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/RootFrame.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateInstructionsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateInstructionsVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBlackListNamesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBlackListNamesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RenameLocalVariablesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RenameLocalVariablesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchFromOffsetVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchFromOffsetVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchLocalVariableVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchLocalVariableVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchUndeclaredLocalVariableVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchUndeclaredLocalVariableVisitor.java)
- [src/test/java/org/jd/core/v1/JavaArrayTest.java](src/test/java/org/jd/core/v1/JavaArrayTest.java)

</details>



## Purpose and Scope

The Local Variable and Framing subsystem is responsible for reconstructing high-level Java local variable declarations, lexical scopes, parameter lists, and variable name bindings from low-level JVM bytecode slot indices and debugging attributes. This component bridges the gap between raw bytecode offset ranges and structured Java syntax tree nodes.

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:1-142]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java:1-48]()

---

## 1. Local Variable Hierarchy (`AbstractLocalVariable`)

At the core of the variable model is the abstract base class `AbstractLocalVariable`, which maintains slot indices, offset ranges (`fromOffset`, `toOffset`), variable names, reference lists, and type constraints.

```
+-----------------------------------------------------------------+
|                    AbstractLocalVariable                        |
| - index: int                                                    |
| - fromOffset: int, toOffset: int                                |
| - name: String, declared: boolean                               |
| - references: DefaultList<LocalVariableReference>               |
+-----------------------------------------------------------------+
          ^                      ^                      ^
          |                      |                      |
+-------------------+  +-------------------+  +-------------------+
| ObjectLocalVariable|  |PrimitiveLocalVariable| |GenericLocalVariable|
| - type: Type      |  | - type: PrimitiveType| | - type: GenericType|
+-------------------+  +-------------------+  +-------------------+
```

- **`AbstractLocalVariable`**: Defines foundational tracking for variable mutations, left/right assignments, and reference links [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/AbstractLocalVariable.java:17-132]().
- **`ObjectLocalVariable`**: Represents reference types, arrays, and object instances. Manages dynamic type refinements and assignability checks against type bounds [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/ObjectLocalVariable.java:20-103]().
- **`PrimitiveLocalVariable`**: Represents primitive scalar types (`int`, `boolean`, `float`, etc.).
- **`GenericLocalVariable`**: Represents type parameters and generic-bound local variables [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/GenericLocalVariable.java:16-77]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/AbstractLocalVariable.java:1-132]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/ObjectLocalVariable.java:20-103]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/GenericLocalVariable.java:16-77]()

---

## 2. Scoping and Block Hierarchies (`Frame` and `RootFrame`)

Lexical scopes in decompiled methods are structured using the `Frame` and `RootFrame` classes. Frames organize local variables hierarchically to match block structures, control flow statements, and try/catch blocks.

```mermaid
title "Frame Scoping and Variable Lookup Flow"
graph TD
    Root["RootFrame"] -->|parent| Child["Frame (Block/Scope)"]
    Child -->|getLocalVariable(index)| Lookup["Frame.getLocalVariable(int)"]
    Lookup -->|Found in local array| ReturnVar["Return AbstractLocalVariable"]
    Lookup -->|Not found| Delegate["Delegate to parent.getLocalVariable(index)"]
```

- **`Frame`**: Manages a resizable array of local variables mapped by JVM slot index (`localVariableArray`), child frames, associated statements, and exception variables [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java:29-86]().
- **Variable Lookup (`getLocalVariable`)**: Queries the current frame's slot array; if absent, delegates recursively to the parent frame [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java:70-78]().
- **Variable Merging (`mergeLocalVariable`)**: Reconciles split control-flow paths by checking assignability, unifying types (e.g., finding common primitive types or object supertypes), and coalescing reference collections [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java:88-146]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/localvariable/Frame.java:29-146]()

---

## 3. `LocalVariableMaker` and Initialization Workflow

`LocalVariableMaker` coordinates the setup of parameters, method locals, and implicit variables (`this`, outer class references `this$0`, enum constructor parameters) prior to statement generation [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:33-142]().

```mermaid
title "Natural Language to Code Entity Space: LocalVariableMaker Pipeline"
graph LR
    CFG["ClassFile / Method Attributes"] --> LVM["LocalVariableMaker"]
    LVM -->|Populates Blacklist Names| PBN["PopulateBlackListNamesVisitor"]
    LVM -->|Parses LocalVariableTable| LVS["LocalVariableSet"]
    LVM -->|Configures Parameters| FP["FormalParameters"]
    LVM -->|Initializes Root Scope| RF["RootFrame"]
```

### Initialization Steps:
1. **Blacklist Name Gathering**: Scans class fields, supertypes, interfaces, and method parameters using `PopulateBlackListNamesVisitor` to avoid naming collisions [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:61-91]().
2. **Attribute Parsing**: Extracts entries from `LocalVariableTable` and `LocalVariableTypeTable` attributes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:93-94]().
3. **Implicit Parameters**: Injects `this` for non-static methods, `this$0` for inner class constructors, and `this$enum$name`/`this$enum$index` for enum constructors [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:97-123]().
4. **Formal Parameters**: Constructs `FormalParameters` and `ClassFileFormalParameter` mappings from parameter descriptors and runtime annotations [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:125-142]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LocalVariableMaker.java:33-142]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateInstructionsVisitor.java:103-141]()

---

## 4. AST Integration (`ClassFileLocalVariableDeclarator` and `ClassFileLocalVariableReferenceExpression`)

Local variables link syntax declarations and expressions directly back to their underlying `AbstractLocalVariable` definitions.

- **`ClassFileLocalVariableDeclarator`**: Extends `LocalVariableDeclarator` to implement `LocalVariableReference`, binding variable declarations to specific `AbstractLocalVariable` instances [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileLocalVariableDeclarator.java:15-44]().
- **`ClassFileLocalVariableReferenceExpression`**: Extends `LocalVariableReferenceExpression` to track read/write references at particular bytecode offsets, automatically registering the reference with the target local variable [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileLocalVariableReferenceExpression.java:15-24]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileLocalVariableDeclarator.java:15-50]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileLocalVariableReferenceExpression.java:15-54]()

---

# Page: Type Resolution: TypeMaker

# Type Resolution: TypeMaker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/PrimitiveTypeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/PrimitiveTypeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java)
- [src/test/java/org/jd/core/v1/SignatureParserTest.java](src/test/java/org/jd/core/v1/SignatureParserTest.java)
- [src/test/java/org/jd/core/v1/TypeMakerTest.java](src/test/java/org/jd/core/v1/TypeMakerTest.java)

</details>



## Purpose and Scope

`TypeMaker` is the central type-resolution and signature-parsing engine within the `jd-core` classfile-to-javasyntax conversion pipeline. Located at `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:38-71]`, it bridges raw JVM bytecode metadata (`ClassFile`, `Field`, `Method`, signatures, and descriptors) with the high-level Java Abstract Syntax Tree (`Type`, `ObjectType`, `PrimitiveType`, `GenericType`). 

Its core responsibilities include:
- Parsing JVMS-compliant class, field, and method signatures (including complex generics).
- Maintaining high-performance internal caches for types, descriptors, signatures, and method type definitions.
- Inspecting and traversing class hierarchies using a pluggable `Loader` interface.
- Performing assignability checks between raw and parameterized object types.
- Assisting in method/constructor matching and supporting outer field and bridge method updates during AST post-processing.

---

## Architecture and Internal Caches

`TypeMaker` maintains numerous internal hash maps to avoid redundant parsing and classloading lookups across decompilation passes. These caches store mappings from signatures or descriptors to concrete AST node models (`Type`, `ObjectType`, `TypeTypes`, `MethodTypes`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    TM["TypeMaker [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:38-71]"]
    S2T["signatureToType [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:53]"]
    D2OT["descriptorToObjectType [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:55]"]
    IT2OT["internalTypeNameToObjectType [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:56]"]
    HIER["hierarchy [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:66]"]
    LDR["Loader [src/main/java/org/jd/core/v1/api/loader/Loader.java]"]

    TM --> S2T
    TM --> D2OT
    TM --> IT2OT
    TM --> HIER
    HIER --> LDR

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: TypeMaker Cache and Loader Architecture.*

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:38-71]()`

---

## Signature Parsing Engine

`TypeMaker` parses JVM signatures for classes, fields, and methods. When an attribute like `Signature` is present on a `ClassFile`, `Field`, or `Method`, `TypeMaker` processes generic bounds, type parameters, wildcards, and exception lists.

Key parsing methods in `TypeMaker`:
- `parseClassFileSignature(ClassFile classFile)`: Parses the class signature, extracting `TypeTypes` containing `thisType`, `superType`, `interfaces`, and generic `typeParameters` `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:111-123]()`.
- `parseFieldSignature(ClassFile classFile, Field field)`: Resolves field types, utilizing generic signatures when available or falling back to field descriptors.
- `parseMethodSignature(ClassFile classFile, Method method)`: Parses method return types, parameter lists, type parameters, and thrown exceptions into a `MethodTypes` container.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CF["ClassFile [src/main/java/org/jd/core/v1/model/classfile/ClassFile.java]"]
    PCFS["TypeMaker.parseClassFileSignature [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:111]"]
    PMFS["TypeMaker.parseMethodSignature [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java]"]
    PFS["TypeMaker.parseFieldSignature [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:69]"]
    TT["TypeTypes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java]"]
    MT["MethodTypes [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java]"]

    CF --> PCFS
    CF --> PMFS
    CF --> PFS
    PCFS --> TT
    PMFS --> MT

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Signature Parsing Data Flow.*

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:111-123]`, `[src/test/java/org/jd/core/v1/SignatureParserTest.java:24-143]()`

---

## Hierarchy Loading and Assignability

`TypeMaker` constructs and queries type hierarchies to resolve subclass relationships and interface implementations. Using the configured `Loader`, it loads superclasses and superinterfaces recursively, storing parent-child relationships in the `hierarchy` cache (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:66]()`).

Assignability is evaluated via `isAssignable(...)`, which checks whether a source type can be assigned to a target type considering raw types, super-parameterized object types, and interface implementations (tested in `[src/test/java/org/jd/core/v1/TypeMakerTest.java:131-154]()`).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:63-68]`, `[src/test/java/org/jd/core/v1/TypeMakerTest.java:131-154]()`

---

## Generics and Outer Field Type Updates

Generic type argument binding and inner/outer class relationship adjustments interact closely with `TypeMaker`. For example, `UpdateOuterFieldTypeVisitor` uses `TypeMaker` to inspect constructor bytecode (`ALOAD_0`, `ALOAD_1`, `PUTFIELD`) and reconstruct generic type parameters for outer class references in inner classes (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java:26-107]()`).

Similarly, `UpdateJavaSyntaxTreeStep0Visitor` coordinates step-zero tree updates for generic types, dispatching to `UpdateOuterFieldTypeVisitor` and `UpdateBridgeMethodTypeVisitor` when class major versions indicate Java 5+ support (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:15-47]()`).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java:26-107]`, `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:15-47]()`

---

## Primitive Type Utilities

Complementing object and generic type resolution, `PrimitiveTypeUtil` provides descriptor parsing, tag mapping, and common type inference for primitive values (`[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/PrimitiveTypeUtil.java:16-108]()`). It handles widening conversions and constant tag decoding (e.g., boolean, char, float, double, byte, short, int, long).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/PrimitiveTypeUtil.java:16-108]()`

---

# Page: Generics: Type Parameter to Type Argument Binding

# Generics: Type Parameter to Type Argument Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/type/TypeParameterVisitor.java](src/main/java/org/jd/core/v1/model/javasyntax/type/TypeParameterVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileMethodInvocationExpression.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileMethodInvocationExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileNewExpression.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/expression/ClassFileNewExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StringConcatenationUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StringConcatenationUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeArgumentsToTypeArgumentsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeArgumentsToTypeArgumentsVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeParametersToNonWildcardTypeArgumentsVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeParametersToNonWildcardTypeArgumentsVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypesToTypesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypesToTypesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/GetTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/GetTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeParameterVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeParameterVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/TypeArgumentToTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/TypeArgumentToTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java)
- [src/test/java/org/jd/core/v1/BindTypeParametersToTypeArgumentsVisitorTest.java](src/test/java/org/jd/core/v1/BindTypeParametersToTypeArgumentsVisitorTest.java)

</details>



## Purpose and Scope

The type parameter to type argument binding subsystem is responsible for reconstructing generic type information during the conversion of `ClassFile` models into the Java syntax AST. Because Java bytecode employs type erasure, generic type parameters (such as `<T>`) are stripped or replaced by their bounds at runtime. The decompilation pipeline uses signature attributes, contextual type bindings, and specialized binder classes alongside visitor patterns to map generic type parameters back to concrete type arguments, wildcards, or nested generic structures.

Sources: 
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java:14-47]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:24-49]()

---

## Binder Architecture

Type binders act as factories and translators when constructing constructor invocations, method invocations, field references, and super constructor calls. The base contract is defined by `AbstractTypeParametersToTypeArgumentsBinder`, with concrete implementations for Java 5 generics (`Java5TypeParametersToTypeArgumentsBinder`) and pre-Java 5 or non-generic contexts (`JavaTypeParametersToTypeArgumentsBinder`).

```mermaid
classDiagram
    class AbstractTypeParametersToTypeArgumentsBinder {
        <<abstract>>
        +newConstructorInvocationExpression(...) ClassFileConstructorInvocationExpression
        +newSuperConstructorInvocationExpression(...) ClassFileSuperConstructorInvocationExpression
        +newMethodInvocationExpression(...) ClassFileMethodInvocationExpression
        +newFieldReferenceExpression(...) FieldReferenceExpression
        +bindParameterTypesWithArgumentTypes(Type type, Expression expression) void
        +updateNewExpression(...) void
    }

    class Java5TypeParametersToTypeArgumentsBinder {
        #TypeMaker typeMaker
        #String internalTypeName
        #boolean staticMethod
        #Map contextualBindings
        #Map contextualTypeBounds
        +newConstructorInvocationExpression(...) ClassFileConstructorInvocationExpression
        +newSuperConstructorInvocationExpression(...) ClassFileSuperConstructorInvocationExpression
        +newMethodInvocationExpression(...) ClassFileMethodInvocationExpression
        +newFieldReferenceExpression(...) FieldReferenceExpression
    }

    class JavaTypeParametersToTypeArgumentsBinder {
        +newConstructorInvocationExpression(...) ClassFileConstructorInvocationExpression
        +newSuperConstructorInvocationExpression(...) ClassFileSuperConstructorInvocationExpression
        +newMethodInvocationExpression(...) ClassFileMethodInvocationExpression
        +newFieldReferenceExpression(...) FieldReferenceExpression
        +bindParameterTypesWithArgumentTypes(...) void
    }

    AbstractTypeParametersToTypeArgumentsBinder <|-- Java5TypeParametersToTypeArgumentsBinder
    AbstractTypeParametersToTypeArgumentsBinder <|-- JavaTypeParametersToTypeArgumentsBinder
```
*Figure 1: Bridge from Natural Language binder concepts to concrete class implementations (`AbstractTypeParametersToTypeArgumentsBinder`, `Java5TypeParametersToTypeArgumentsBinder`, `JavaTypeParametersToTypeArgumentsBinder`).*

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AbstractTypeParametersToTypeArgumentsBinder.java:14-47]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:24-49]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/JavaTypeParametersToTypeArgumentsBinder.java:14-44]()

`Java5TypeParametersToTypeArgumentsBinder` resolves context bindings from constructor or method declarations [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:42-49](), populating type parameter maps and invoking binders when encountering expressions like `ClassFileConstructorInvocationExpression` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:52-66]() and `ClassFileSuperConstructorInvocationExpression` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:69-94]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/Java5TypeParametersToTypeArgumentsBinder.java:42-94]()

---

## Binding Visitors and Mapping Logic

To substitute `GenericType` instances with actual `TypeArgument` or `Type` structures, the engine uses a suite of visitors. These visitors traverse type hierarchies, substitute parameters based on active binding maps, and handle wildcards (`WildcardExtendsTypeArgument`, `WildcardSuperTypeArgument`, `WildcardTypeArgument`).

```mermaid
flowchart TD
    subgraph "Visitor Code Entity Space"
        PT["PopulateBindingsWithTypeParameterVisitor"]
        BT["BindTypesToTypesVisitor"]
        BAT["BindTypeArgumentsToTypeArgumentsVisitor"]
        TA["TypeArgumentToTypeVisitor"]
        GB["GetTypeArgumentVisitor"]
    end

    PT -->|"Extracts bounds & parameters"| MAP["Map<String, TypeArgument> bindings"]
    MAP --> BT
    MAP --> BAT
    BT -->|"Replaces GenericType with bound Type"| RES1["Resolved Type"]
    BAT -->|"Replaces GenericType with TypeArgument"| RES2["Resolved TypeArgument"]
    BAT --> TA
```
*Figure 2: Visitor interactions for populating and applying generic type parameter bindings.*

- `PopulateBindingsWithTypeParameterVisitor`: Extracts type parameters and type bounds from type declarations and registers them into local binding maps [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeParameterVisitor.java:18-32]().
- `BindTypesToTypesVisitor`: Replaces instances of `GenericType` with mapped types from the binding context (e.g., mapping `I` to `Integer`) [src/test/java/org/jd/core/v1/BindTypeParametersToTypeArgumentsVisitorTest.java:21-37]().
- `BindTypeArgumentsToTypeArgumentsVisitor`: Traverses `TypeArguments` and wildcard arguments (`WildcardExtendsTypeArgument`, `WildcardSuperTypeArgument`) to apply bindings recursively [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeArgumentsToTypeArgumentsVisitor.java:37-184]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeParameterVisitor.java:14-40]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/BindTypeArgumentsToTypeArgumentsVisitor.java:16-184]()
- [src/test/java/org/jd/core/v1/BindTypeParametersToTypeArgumentsVisitorTest.java:21-56]()

---

## Bridge Method Processing and Generics

Compilers emit bridge methods to preserve polymorphic overriding when generic types are erased. The decompilation pipeline identifies and processes these methods using `UpdateBridgeMethodVisitor` and `UpdateBridgeMethodTypeVisitor` to restore original method signatures and invocation expressions.

- `UpdateBridgeMethodVisitor`: Intercepts `MethodInvocationExpression` nodes to check if the target invocation points to a synthetic bridge method, subsequently unwrapping parameters and fields to match the user-written source structure [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java:30-74]().
- `UpdateBridgeMethodTypeVisitor`: Inspects method code attributes (such as `GETFIELD`, `INVOKEVIRTUAL`) inside synthetic accessor or bridge methods to correct returned generic types via `TypeMaker` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java:22-81]().

Sources:
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodVisitor.java:30-123]()
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateBridgeMethodTypeVisitor.java:22-84]()

---

# Page: AST Update Passes (Steps 0–2)

# AST Update Passes (Steps 0–2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/ClassDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/ClassDeclaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/Declaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/Declaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/FieldDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/ClassFileToJavaSyntaxProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/ClassFileToJavaSyntaxProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileClassDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileClassDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorOrMethodDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorOrMethodDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileEnumDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileEnumDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileFieldDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileMethodDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileMethodDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileStaticInitializerDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileStaticInitializerDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/UpdateJavaSyntaxTreeProcessor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/UpdateJavaSyntaxTreeProcessor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AddCastExpressionVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AddCastExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateLocalVariableVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateLocalVariableVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateParameterVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/CreateParameterVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/EraseTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/EraseTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitEnumVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitEnumVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInstanceFieldVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInstanceFieldVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitStaticFieldVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitStaticFieldVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeArgumentVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/PopulateBindingsWithTypeArgumentVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveDefaultConstructorVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveDefaultConstructorVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchLocalVariableReferenceVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SearchLocalVariableReferenceVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SortMembersVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/SortMembersVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateIntegerConstantTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateIntegerConstantTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep1Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep1Visitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java)
- [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java](src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java)
- [src/test/java/org/jd/core/v1/JavaEnumTest.java](src/test/java/org/jd/core/v1/JavaEnumTest.java)
- [src/test/java/org/jd/core/v1/JavaLambdaTest.java](src/test/java/org/jd/core/v1/JavaLambdaTest.java)
- [src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java](src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java)
- [src/test/java/org/jd/core/v1/MergeMembersUtilTest.java](src/test/java/org/jd/core/v1/MergeMembersUtilTest.java)

</details>



### Purpose and Scope
The AST update phase is responsible for refining the raw Abstract Syntax Tree (AST) generated during bytecode parsing and statement structuring into idiomatic, high-level Java source structures. This pipeline transforms compiler-generated artifacts (such as synthetic fields, wrapper method invocations, explicit boxing/unboxing, and index/name parameters in enums) back into standard Java syntax constructs. 

This phase is orchestrated by `UpdateJavaSyntaxTreeProcessor` and executed via multi-pass visitor patterns (`UpdateJavaSyntaxTreeStep1Visitor` and `UpdateJavaSyntaxTreeStep2Visitor`) operating on `ClassFileBodyDeclaration` models.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/processor/UpdateJavaSyntaxTreeProcessor.java](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java]()`

---

## Pipeline Architecture and Pass Orchestration

The AST update pipeline runs after control flow graph reduction and statement generation have established basic blocks and statement hierarchies. Step 0 and Step 1 perform foundational local variable and parameter resolution, while Step 2 coordinates high-level structural transformations across types, fields, constructors, and expressions.

### Diagram: Natural Language Space to Code Entity Space — AST Update Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["AST Processing Pipeline"] --> B["Integer Type Resolution"]
      A --> C["Inner Class Binding"]
      A --> D["Field Initializer Extraction"]
      A --> E["Enum Reconstruction"]
      A --> F["Cast & Autoboxing Optimization"]
      A --> G["Member Sorting"]
    end

    subgraph "Code Entity Space"
      B --> H["UpdateIntegerConstantTypeVisitor"]
      C --> I["InitInnerClassVisitor"]
      D --> J["InitStaticFieldVisitor & InitInstanceFieldVisitor"]
      E --> K["InitEnumVisitor"]
      F --> L["AddCastExpressionVisitor & AutoboxingVisitor"]
      G --> M["SortMembersVisitor & AggregateFieldsVisitor"]
    end

    H & I & J & K & L & M --> N["ClassFileBodyDeclaration"]
    N --> O["UpdateJavaSyntaxTreeStep2Visitor"]
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java]()`

---

## Detailed Visitor Passes in Step 2

Step 2 is the most intensive phase of AST refinement. It visits body declarations recursively, updating types, fields, methods, and inner classes in a specific sequence.

### 1. Integer Constants and Bitwise/Comparison Types
`UpdateIntegerConstantTypeVisitor` ensures that integer literals used in bitwise operations (`&`, `|`, `^`), conditional statements, and method arguments (such as `String:indexOf(I)I`) match expected primitive types rather than defaulting strictly to `int`.

```java
// Example handling in UpdateIntegerConstantTypeVisitor
TYPES.put("java/lang/String:indexOf(I)I", c);
TYPES.put("java/lang/String:indexOf(II)I", ci);
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateIntegerConstantTypeVisitor.java:28-48]()`

### 2. Inner Class References and Outer Pointers
`InitInnerClassVisitor` (and its sub-visitor `UpdateNewExpressionVisitor`) identifies synthetic fields like `this$0` that represent outer class references in non-static inner classes. It rewrites constructor invocations (`NewExpression`) to transparently pass outer instance parameters.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java:27-34]()`

### 3. Field Initializer Extraction
`InitStaticFieldVisitor` and `InitInstanceFieldVisitor` scan static initializers and constructors to detect assignments made immediately after super/this constructor calls. If an assignment matches a field declaration, it lifts the expression out of the constructor body and embeds it directly into the field declarator initializer.

```java
// InitInstanceFieldVisitor scanning constructor statements for field initialization
public void visit(ConstructorDeclaration declaration) {
    ClassFileConstructorDeclaration cfcd = (ClassFileConstructorDeclaration)declaration;
    if ((cfcd.getStatements() != null) && cfcd.getStatements().isStatements()) {
        Statements statements = (Statements) cfcd.getStatements();
        ListIterator<Statement> iterator = statements.listIterator();
        SuperConstructorInvocationExpression superConstructorCall = searchSuperConstructorCall(iterator);
        // ...
    }
}
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInstanceFieldVisitor.java:29-124]()`

### 4. Enum Reconstruction
`InitEnumVisitor` processes classes flagged with `FLAG_ENUM`. It strips compiler-injected parameters (ordinal index and name strings) from enum constructors, extracts enum constants from static initialization new expressions, sorts them via `EnumConstantComparator`, and marks synthetic helper methods like `values()` and `valueOf()` with `FLAG_SYNTHETIC`.

```java
public class InitEnumVisitor extends AbstractJavaSyntaxVisitor {
    protected ClassFileBodyDeclaration bodyDeclaration = null;
    protected DefaultList<ClassFileEnumDeclaration.ClassFileConstant> constants = new DefaultList<>();
    // ...
}
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitEnumVisitor.java:21-36]()`

### 5. Casts and Autoboxing Optimization
* `AddCastExpressionVisitor`: Inserts explicit cast expressions where generic type erasure or strict primitive widening/narrowing requires it, especially around return statements and throws clauses.
* `AutoboxingVisitor`: Evaluates class file major versions (`majorVersion >= 49` for Java 5+). When boxing/unboxing is supported, it collapses explicit static method calls like `Integer.valueOf(x)` back into `x` and unboxing calls like `integer.intValue()` back into the underlying variable reference.

```java
// AutoboxingVisitor collapsing valueOf invocations
if ((parameterSize == 1) &&
    expression.getName().equals("valueOf") &&
    expression.getDescriptor().equals(VALUEOF_DESCRIPTOR_MAP.get(expression.getInternalTypeName())))
{
    return expression.getParameters().getFirst();
}
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AddCastExpressionVisitor.java:31-156](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java:16-83]()`

### 6. Member Aggregation and Sorting
`AggregateFieldsVisitor` and `SortMembersVisitor` group related field declarations together and order members (fields, constructors, methods, and nested inner types) to produce clean, readable source code layout structures.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java:17-18]()`

---

## Diagram: Execution Flow of Step 2 Visitors

```mermaid
sequenceDiagram
    participant P as UpdateJavaSyntaxTreeProcessor
    participant V2 as UpdateJavaSyntaxTreeStep2Visitor
    participant IC as InitInnerClassVisitor
    participant SF as InitStaticFieldVisitor
    participant IF as InitInstanceFieldVisitor
    participant EN as InitEnumVisitor
    participant AB as AutoboxingVisitor

    P->>V2: visit(BodyDeclaration)
    V2->>IC: UpdateNewExpressionVisitor.visit(declaration)
    V2->>SF: initStaticFieldVisitor.visit(declaration)
    V2->>IF: initInstanceFieldVisitor.visit(declaration)
    V2->>V2: removeDefaultConstructorVisitor.visit(declaration)
    V2->>V2: AGGREGATE_FIELDS_VISITOR & SORT_MEMBERS_VISITOR
    alt Outer Body Declaration
        V2->>AB: AUTOBOXING_VISITOR.visit(declaration)
    end
    alt Enum Declaration
        V2->>EN: initEnumVisitor.visit(cfed.getBodyDeclaration())
    end
```
Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java:38-105]()`

---

# Page: Source Generation Backend

# Source Generation Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java)

</details>



The Source Generation Backend represents the final phase of the `jd-core` decompilation pipeline. Its core responsibility is to translate the high-level Java Abstract Syntax Tree (`CompilationUnit`) into a formatted, syntactically correct stream of source code text. This subsystem bridges the gap between structured syntax nodes and flat text outputs by passing data through a multi-stage pipeline consisting of fragment generation, layout realignment, tokenization, and final printing.

```mermaid
graph TD
    A["CompilationUnit"] --> B["JavaSyntaxToJavaFragmentProcessor"]
    B --> C["List<Fragment>"]
    C --> D["LayoutFragmentProcessor"]
    D --> E["Structured Fragments"]
    E --> F["TokenizeJavaFragmentVisitor"]
    F --> G["Token Stream"]
    G --> H["PrintTokenVisitor"]
    H --> I["Printer"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:24-41]()

---

## 5.1 Java Syntax to Fragments

The first stage of the backend transforms the hierarchical Java syntax model into an ordered list of semantic fragments. This step resolves package imports, type references, and dispatches syntax tree nodes through specialized visitors (`CompilationUnitVisitor`, `ExpressionVisitor`, `TypeVisitor`, and `StatementVisitor`). 

The entry point for this phase is `JavaSyntaxToJavaFragmentProcessor`, which initializes an import search visitor and a compilation unit visitor to build the initial fragment collection [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:26-40]().

For details on the visitor hierarchy, factory patterns, and import resolution, see [Java Syntax to Fragments](#5.1).

```mermaid
graph LR
    CU["CompilationUnit"] --> JSTFP["JavaSyntaxToJavaFragmentProcessor"]
    JSTFP --> SIV["SearchImportsVisitor"]
    JSTFP --> CIV["CompilationUnitVisitor"]
    SIV --> IF["ImportsFragment"]
    CIV --> FRAG["List<Fragment>"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java:24-41]()

---

## 5.2 Layout and Line Number Realignment

Once fragments are generated, they lack final indentation, spacing, and precise line number mappings. The layout phase processes the raw fragment list to inject whitespace, compute indentation depths, and ensure line numbers align correctly with the original or estimated bytecode positions.

For details on spacing rules, alignment logic, and line number corrections, see [Layout and Line Number Realignment](#5.2).

---

## 5.3 Tokenizer and Token Writer

The final transformation step converts the layout-adjusted fragments into low-level tokens. The `TokenizeJavaFragmentVisitor` inspects each fragment and produces a stream of tokens representing keywords, identifiers, operators, and literals. Finally, `PrintTokenVisitor` consumes these tokens and writes them directly to the target `Printer` implementation.

For details on the token model, `TokenizeJavaFragmentVisitor`, and `PrintTokenVisitor`, see [Tokenizer and Token Writer](#5.3).

---

# Page: Java Syntax to Fragments

# Java Syntax to Fragments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/classfile/Constants.java](src/main/java/org/jd/core/v1/model/classfile/Constants.java)
- [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java](src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/declaration/Declaration.java](src/main/java/org/jd/core/v1/model/javasyntax/declaration/Declaration.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java)
- [src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/TypeReferenceDotClassExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileConstructorDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileMethodDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileMethodDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInstanceFieldVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/InitInstanceFieldVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveDefaultConstructorVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/RemoveDefaultConstructorVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/JavaSyntaxToJavaFragmentProcessor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/StringUtil.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/StringUtil.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java](src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java)
- [src/test/java/org/jd/core/v1/TypeTest.java](src/test/java/org/jd/core/v1/TypeTest.java)
- [src/test/java/org/jd/core/v1/services/javasyntax/type/visitor/PrintTypeVisitor.java](src/test/java/org/jd/core/v1/services/javasyntax/type/visitor/PrintTypeVisitor.java)

</details>



## Purpose and Scope

This page covers section 5.1 of the decompilation pipeline: transforming the fully-resolved Java Abstract Syntax Tree (AST) into an intermediate representation composed of structural `Fragment` nodes and linear `Token` sequences. This stage bridges the gap between abstract syntax declarations/statements and the formatting-aware layout engine. The subsystem relies on a chained visitor hierarchy (`TypeVisitor`, `ExpressionVisitor`, `StatementVisitor`, and `CompilationUnitVisitor`), supported by import analysis (`SearchImportsVisitor` and `ImportsFragment`) and fragment construction utilities (`JavaFragmentFactory`).

Sources: 
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:27-53]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:34-57]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:25-50]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:24-65]()

---

## 1. Visitor Inheritance and Architecture

The conversion process is structured around a deep class inheritance hierarchy extending `AbstractJavaSyntaxVisitor`. Each subclass layers additional syntax-handling capabilities on top of its parent, accumulating tokens and fragments.

```mermaid
classDiagram
    direction TB
    class AbstractJavaSyntaxVisitor {
        +visit(CompilationUnit)
        +safeAccept()
    }
    class TypeVisitor {
        #Loader loader
        #Tokens tokens
        #ImportsFragment importsFragment
        +visit(PrimitiveType)
        +visit(ObjectType)
        +visit(InnerObjectType)
        +visit(TypeArguments)
    }
    class ExpressionVisitor {
        #Fragments fragments
        +visit(ArrayExpression)
        +visit(BinaryOperatorExpression)
        +visit(CastExpression)
        +visit(ConstructorInvocationExpression)
    }
    class StatementVisitor {
        +visit(AssertStatement)
        +visit(BreakStatement)
        +visit(DoWhileStatement)
        +visit(ForStatement)
    }
    class CompilationUnitVisitor {
        +visit(AnnotationDeclaration)
        +visit(ArrayVariableInitializer)
    }

    AbstractJavaSyntaxVisitor <|-- TypeVisitor : extends
    TypeVisitor <|-- ExpressionVisitor : extends
    ExpressionVisitor <|-- StatementVisitor : extends
    StatementVisitor <|-- CompilationUnitVisitor : extends
```
*Figure 1: Visitor Inheritance Hierarchy mapping natural language syntax layers to concrete visitor classes.*

Sources:
- `src/main/java/org/jd/core/v1/model/javasyntax/AbstractJavaSyntaxVisitor.java` []()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:24-65]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:34-57]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:25-50]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:27-53]()

---

## 2. Type, Expression, and Statement Visitors

### TypeVisitor
`TypeVisitor` handles raw type definitions, including primitive types, object references, inner classes, wildcards, and generic type arguments [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:68-169]().
- **Primitives**: Maps primitive flag bits (`FLAG_BOOLEAN`, `FLAG_INT`, etc.) to respective `KeywordToken` instances [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:87-102]().
- **Object Types**: Emits reference tokens via `newTypeReferenceToken(type, currentInternalTypeName)` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:105-120]().
- **Generic Type Arguments**: Appends angle brackets and visits type arguments if `genericTypesSupported` is true (`majorVersion >= 49`, Java 5+) [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:60-61,147-153]().

### ExpressionVisitor
Extending `TypeVisitor`, `ExpressionVisitor` processes expression nodes such as binary operations, casts, constants, and method/constructor invocations [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:34-174]().
- **Binary Operators**: Dispatches operators, formatting special bitwise operations (`&`, `|`, `^`) with hex visitor support [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:72-94]().
- **Casts**: Appends explicit cast parentheses and line number tokens when `expression.isExplicit()` is true [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:106-118]().
- **Diamond Operators**: Respects `diamondOperatorSupported` (`majorVersion >= 51`, Java 7+) when processing type arguments [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:48,56]().

### StatementVisitor
Extending `ExpressionVisitor`, `StatementVisitor` translates statement nodes into token blocks [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:25-50]().
- **Control Flow Statements**: Formats `DoWhileStatement`, `ForStatement`, `AssertStatement`, `BreakStatement`, and `ContinueStatement` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:53-181]().
- **Block Grouping**: Collaborates with `JavaFragmentFactory` to wrap statements in `StartStatementsBlockFragment` and `EndStatementsBlockFragment` groups [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:125-131]().

Sources:
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/TypeVisitor.java:24-169]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:34-174]()
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:25-181]()

---

## 3. CompilationUnitVisitor and Member Generation

`CompilationUnitVisitor` is the root visitor for translating complete class declarations, interfaces, annotations, enums, modules, and compilation units into movable and fixed fragment blocks [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:27-53]().

```mermaid
sequenceDiagram
    participant AST as CompilationUnit
    participant CUV as CompilationUnitVisitor
    searchImports->>AST: "SearchImportsVisitor.visit(CompilationUnit)"
    AST->>CUV: "accept(CompilationUnitVisitor)"
    CUV->>CUV: "visit(AnnotationDeclaration) / visit(ClassDeclaration)"
    CUV->>JavaFragmentFactory: "JavaFragmentFactory.addStartTypeBody(fragments)"
    JavaFragmentFactory-->>CUV: "StartBodyFragment"
    CUV->>CUV: "Store context & visit members"
    CUV->>JavaFragmentFactory: "JavaFragmentFactory.addEndTypeBody(fragments, start)"
```
*Figure 2: Data flow sequence for processing type declarations and managing body fragments.*

- **Synthetic Elements**: Filters out synthetic members unless required (e.g., checking `FLAG_SYNTHETIC`) [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:57]()
- **Movable Blocks**: Wraps type declarations in `StartMovableJavaBlockFragment` and `EndMovableJavaBlockFragment` to allow member reordering and layout alignment [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:58,100]()

Sources:
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:27-102]()

---

## 4. Import Management (`SearchImportsVisitor` and `ImportsFragment`)

Before rendering tokens, `SearchImportsVisitor` traverses the AST to identify all external type references and determine which types need `import` declarations [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java:24-51]().

- **Package Filtering**: Compares type internal package prefixes against `internalPackagePrefix` to omit same-package references from imports [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java:33-37]()
- **ImportsFragment**: Accumulates import candidates in an internal map, tracking usage frequencies via `ImportCountComparator` [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java:18-35,120-125]()
- **Line Budgeting**: `initLineCounts()` and `getImports()` truncate low-frequency imports if they exceed line budget constraints [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java:52-88]()

Sources:
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java:24-51]()
- `src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java` [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java:18-126]()

---

## 5. `JavaFragmentFactory` and Fragment Structure

`JavaFragmentFactory` provides static helper methods that instantiate specialized layout fragments [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java:15-225](). These fragments control vertical spacing, block boundaries, and indentation.

| Fragment Factory Method | Target Fragment Class | Role / Description |
| :--- | :--- | :--- |
| `JavaFragmentFactory.addSpacerAfterPackage()` | `SpacerFragment` | Inserts blank lines following package declarations [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java:16-19]() |
| `JavaFragmentFactory.addStartTypeBody()` | `StartBodyFragment` | Marks the opening brace of a class, interface, or enum body [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/CompilationUnitVisitor.java:72]() |
| `JavaFragmentFactory.addSpacerBetweenMembers()` | `SpacerBetweenMembersFragment` | Controls vertical separation between fields, methods, and nested types [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java:124-126]() |
| `JavaFragmentFactory.addStartStatementsDoWhileBlock()` | `StartStatementsBlockFragment` | Initiates statement blocks for `do-while` loops [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/StatementVisitor.java:126]() |

Sources:
- `src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/JavaFragmentFactory.java:15-136]()

---

# Page: Layout and Line Number Realignment

# Layout and Line Number Realignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java](src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java)
- [src/test/java/org/jd/core/v1/JavaFragmentToTokenTest.java](src/test/java/org/jd/core/v1/JavaFragmentToTokenTest.java)
- [src/test/java/org/jd/core/v1/JavaSyntaxToJavaSourceTest.java](src/test/java/org/jd/core/v1/JavaSyntaxToJavaSourceTest.java)
- [src/test/java/org/jd/core/v1/LayoutFragmentProcessorTest.java](src/test/java/org/jd/core/v1/LayoutFragmentProcessorTest.java)
- [src/test/java/org/jd/core/v1/WriteTokenTest.java](src/test/java/org/jd/core/v1/WriteTokenTest.java)
- [src/test/resources/zip/data-java-jdk-1.1.8.zip](src/test/resources/zip/data-java-jdk-1.1.8.zip)
- [src/test/resources/zip/data-java-jdk-1.3.1.zip](src/test/resources/zip/data-java-jdk-1.3.1.zip)

</details>



## Purpose and Scope

The Layout and Line Number Realignment subsystem manages the spacing, structural alignment, and optional line number synchronization of decompiled Java source fragments. Centered around `LayoutFragmentProcessor`, this layer processes lists of fragments produced during the source generation phase and optimizes their vertical and horizontal positioning—particularly matching decompiled line markers with original bytecode line numbers when configuration parameters demand it.

`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:26-32]()`

---

## Processor Pipeline and Configuration

`LayoutFragmentProcessor` implements the `Processor` interface and operates on a `Message` payload containing decompilation headers and a body consisting of a list of `Fragment` instances. 

Before execution, the processor reads specific configuration headers from the `Message` object:
* `maxLineNumber`: Maximum line number present in the class file.
* `containsByteCode`: Flag indicating if embedded bytecode should prevent line realignment.
* `showBridgeAndSynthetic`: Flag indicating visibility of synthetic/bridge members.
* `configuration.realignLineNumbers`: Boolean toggle enabling line realignment logic.

If line realignment is active and conditions are met, fragments are passed to a section-building visitor before undergoing layout optimization passes.

```mermaid
graph TD
    Message["Message Header & Body"] -->|Extracts Headers| LFP["LayoutFragmentProcessor.process()"]
    LFP -->|Check Config| Check{"Realign Enabled?"}
    Check -->|Yes| BSV["BuildSectionsVisitor"]
    Check -->|No| Exit["Skip Layout"]
    BSV -->|Accept Fragments| Sec["List<Section>"]
```
*Title: Layouter Configuration and Section Initialization Flow*
Sources: `[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:34-53]()`

---

## Section Building and Fragment Partitioning

Once `BuildSectionsVisitor` parses the input fragments (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:49-51]()`), it groups them into discrete `Section` objects. Each section isolates regions containing movable or flexible fragments alongside optional fixed anchors (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:53]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        LFP2["LayoutFragmentProcessor.process()"]
        BSV2["BuildSectionsVisitor"]
        Sec2["Section"]
        FF["FlexibleFragment"]
        FXF["FixedFragment"]
    end

    subnl["Natural Language Space"]
        Fragments["Fragment Collection"] -->|Visit & Partition| BSV2
        BSV2 -->|Builds| Sec2
        Sec2 -->|Contains| FF
        Sec2 -->|Contains| FXF
    end

    LFP2 --> BSV2
```
*Title: Bridging Fragment Partitioning Concepts to Code Entities*
Sources: `[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:46-76]()`

---

## Iterative Constraint Relaxation and Spacing

The core layout logic executes an iterative loop bounded by a maximum constraint-relaxation limit (capped at 20 outer iterations) (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:57-64]()`). Within each iteration:

1. **Spacer Updates**: `UpdateSpacerBetweenMovableBlocksVisitor` is reset and applied to all flexible fragments and fixed fragments within each section (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:65-76]()`).
2. **Inner Layout Pass**: Sections undergo up to 10 inner layout passes (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:78-89]()`) using `section.layout(false)` (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:83]()`) until stable.
3. **Rating & Convergence**: Section constraints are evaluated via `section.updateRate()` (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:96]()`). If constraint sums fail to decrease or the most constrained section reaches a rating of zero, the loop terminates (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:106-116]()`). Otherwise, constraints are released using `mostConstrainedSection.releaseConstraints(holder)` (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:118]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        USV["UpdateSpacerBetweenMovableBlocksVisitor"]
        SecLayout["Section.layout(boolean)"]
        Rate["Section.updateRate()"]
        Release["Section.releaseConstraints(VisitorsHolder)"]
    end

    Loop["Outer Optimization Loop"] -->|Reset Visitor| USV
    USV -->|Visit Fragments| SecLayout
    SecLayout -->|Evaluate| Rate
    Rate -->|Check Constraints| Release
    Release -->|Re-evaluate| Loop
```
*Title: Iterative Layout Optimization Flow*
Sources: `[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:54-121]()`

---

## Finalization and Fragment Re-collection

Following optimization convergence, a forced layout pass finalizes positioning (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:123-126]()`). The original message body fragment list is cleared and repopulated sequentially from the processed sections' flexible and fixed fragments (`[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:128-140]()`).

Sources: `[src/main/java/org/jd/core/v1/service/layouter/LayoutFragmentProcessor.java:123-140]()`

---

# Page: Tokenizer and Token Writer

# Tokenizer and Token Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java](src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java)
- [src/main/java/org/jd/core/v1/model/token/DeclarationToken.java](src/main/java/org/jd/core/v1/model/token/DeclarationToken.java)
- [src/main/java/org/jd/core/v1/model/token/EndMarkerToken.java](src/main/java/org/jd/core/v1/model/token/EndMarkerToken.java)
- [src/main/java/org/jd/core/v1/model/token/ReferenceToken.java](src/main/java/org/jd/core/v1/model/token/ReferenceToken.java)
- [src/main/java/org/jd/core/v1/model/token/StartMarkerToken.java](src/main/java/org/jd/core/v1/model/token/StartMarkerToken.java)
- [src/main/java/org/jd/core/v1/model/token/TextToken.java](src/main/java/org/jd/core/v1/model/token/TextToken.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java)
- [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java](src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java)
- [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java](src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java)

</details>



The Tokenizer and Token Writer subsystem is the final stage of the jd-core decompilation pipeline. Its primary responsibility is converting structured `JavaFragment` trees into a linear stream of atomic `Token` objects via `TokenizeJavaFragmentVisitor`, and subsequently emitting those tokens through `PrintTokenVisitor` to fulfill the contract defined by the `Printer` interface.

---

## 1. The Token Model

Tokens represent the smallest lexical units in the generated output stream. All token types implement the `Token` interface, which uses the visitor pattern to route rendering logic.

Key token classes and their roles include:
* **`TextToken`**: Encapsulates punctuation, operators, and fixed whitespace strings such as `COMMA`, `DOT`, `SEMICOLON`, `SPACE`, and bracket pairs [src/main/java/org/jd/core/v1/model/token/TextToken.java:10-61]().
* **`KeywordToken`**: Represents reserved Java keywords (e.g., `do`, `import`, `for`, `try`, `while`).
* **`DeclarationToken`**: Represents declared symbols, holding an internal type name, entity name, descriptor, and category (`TYPE`, `FIELD`, `METHOD`, `CONSTRUCTOR`, `PACKAGE`, `MODULE`) [src/main/java/org/jd/core/v1/model/token/DeclarationToken.java:12-57]().
* **`ReferenceToken`**: Extends `DeclarationToken` to represent code references, including an owner internal name for link resolution [src/main/java/org/jd/core/v1/model/token/ReferenceToken.java:10-39]().
* **`StartMarkerToken` & `EndMarkerToken`**: Delimit special zones in the output stream such as comments (`Printer.COMMENT`), javadocs (`Printer.JAVADOC`), syntax errors (`Printer.ERROR`), and import blocks (`Printer.IMPORT_STATEMENTS`) [src/main/java/org/jd/core/v1/model/token/StartMarkerToken.java:12-38](), [src/main/java/org/jd/core/v1/model/token/EndMarkerToken.java:12-38]().
* **`NewLineToken`**: Encapsulates vertical spacing and newline counts.

### Token Hierarchy Diagram

```mermaid
graph TD
    Token["Token"] --> TextToken["TextToken"]
    Token --> KeywordToken["KeywordToken"]
    Token --> DeclarationToken["DeclarationToken"]
    Token --> StartMarkerToken["StartMarkerToken"]
    Token --> EndMarkerToken["EndMarkerToken"]
    Token --> NewLineToken["NewLineToken"]
    DeclarationToken --> ReferenceToken["ReferenceToken"]
```
Sources: [src/main/java/org/jd/core/v1/model/token/TextToken.java:10-61](), [src/main/java/org/jd/core/v1/model/token/DeclarationToken.java:12-57](), [src/main/java/org/jd/core/v1/model/token/ReferenceToken.java:10-39](), [src/main/java/org/jd/core/v1/model/token/StartMarkerToken.java:12-38](), [src/main/java/org/jd/core/v1/model/token/EndMarkerToken.java:12-38]()

---

## 2. TokenizeJavaFragmentVisitor

`TokenizeJavaFragmentVisitor` implements `JavaFragmentVisitor` to traverse the `JavaFragment` tree produced by the layout and fragmenter stages [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java:20-45](). It linearizes hierarchical layout blocks into a flat `DefaultList<Token>` collection.

### Key Responsibilities
* **Block Transitions**: Handles block openings and closures (`EndBlockFragment`, `EndBodyFragment`, `EndSingleStatementBlockFragment`), injecting appropriate indentation modifiers and spacing tokens based on line count deltas [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java:48-171]().
* **Control Structure Formatting**: Translates structured constructs (such as infinite `for` loops, `do-while` loops, and `try-catch` structures) into their exact token sequences using predefined token arrays [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java:23-34]().

Sources: [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java:20-685]()

---

## 3. PrintTokenVisitor and Printer Integration

`PrintTokenVisitor` implements `TokenVisitor` to consume the linear token stream and drive a target `Printer` instance [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java:15-208]().

### Data Flow and Pipeline Integration

```mermaid
graph TD
    JavaFragmentTree["JavaFragment Tree"] -->|visit| TokenizeJavaFragmentVisitor["TokenizeJavaFragmentVisitor"]
    TokenizeJavaFragmentVisitor -->|produces| TokenList["DefaultList<Token>"]
    TokenList -->|traversed by| PrintTokenVisitor["PrintTokenVisitor"]
    PrintTokenVisitor -->|backward/forward search| SearchLineNumberVisitor["SearchLineNumberVisitor"]
    PrintTokenVisitor -->|emits methods| PrinterImpl["Printer API Implementation"]
```
Sources: [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java:37-45](), [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java:15-208]()

### Line Number Realignment and Output Execution
* **Line Number Resolution (`searchLineNumber`)**: When preparing newlines, `PrintTokenVisitor` relies on an internal helper class, `SearchLineNumberVisitor`, to inspect neighboring tokens using both backward and forward passes [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java:159-207](). This ensures correct bytecode-to-source line number mapping even when tokens lack direct line number associations.
* **Printer Callbacks**: Each token type invokes corresponding rendering callbacks on the `Printer` target, such as `printKeyword()`, `printText()`, `printReference()`, `printDeclaration()`, `indent()`, and `unindent()` [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java:38-138]().

Sources: [src/main/java/org/jd/core/v1/service/writer/visitor/PrintTokenVisitor.java:15-208]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/model/javasyntax/declaration/ClassFileBodyDeclaration.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/AutoboxingVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep2Visitor.java)
- [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java](src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java)
- [src/test/java/org/jd/core/v1/JavaEnumTest.java](src/test/java/org/jd/core/v1/JavaEnumTest.java)
- [src/test/java/org/jd/core/v1/JavaLambdaTest.java](src/test/java/org/jd/core/v1/JavaLambdaTest.java)
- [src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java](src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java)
- [src/test/java/org/jd/core/v1/MergeMembersUtilTest.java](src/test/java/org/jd/core/v1/MergeMembersUtilTest.java)

</details>



The testing infrastructure of `jd-core` ensures the correctness, robustness, and regression resistance of the decompilation pipeline. It combines unit tests for specific language features, integration tests across various JDK versions, round-trip compilation checks using the Java compiler API, and specialized test utilities.

Sources: [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:30-134](), [src/test/java/org/jd/core/v1/JavaEnumTest.java:34-71]()

Diagram Title: "Testing Pipeline Overview"
```mermaid
graph TD
    JarFileToJavaSourceTest["JarFileToJavaSourceTest"] -->|Loads jar/class| ZipLoader["ZipLoader"]
    ZipLoader -->|Feeds bytes| Message["Message"]
    Message --> DeserializeClassFileProcessor["DeserializeClassFileProcessor"]
    DeserializeClassFileProcessor --> ClassFileToJavaSyntaxProcessor["ClassFileToJavaSyntaxProcessor"]
    ClassFileToJavaSyntaxProcessor --> JavaSyntaxToJavaFragmentProcessor["JavaSyntaxToJavaFragmentProcessor"]
    JavaSyntaxToJavaFragmentProcessor --> LayoutFragmentProcessor["LayoutFragmentProcessor"]
    LayoutFragmentProcessor --> JavaFragmentToTokenProcessor["JavaFragmentToTokenProcessor"]
    JavaFragmentToTokenProcessor --> WriteTokenProcessor["WriteTokenProcessor"]
    WriteTokenProcessor --> PlainTextPrinter["PlainTextPrinter"]
    PlainTextPrinter --> CompilerUtil["CompilerUtil.compile"]
```
Sources: [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:131-175]()

## 6.1 Language Feature Test Suites

Language feature test suites validate complex Java language constructs such as lambdas, method overloading, enums, generics, and inner classes. Tests like `JavaEnumTest` and `JavaLambdaTest` decompile bytecode compiled against specific JDK versions and verify that the output conforms to expected patterns and compiles successfully via `CompilerUtil`.

For details, see [Language Feature Test Suites](#6.1).

Sources: [src/test/java/org/jd/core/v1/JavaEnumTest.java:34-71](), [src/test/java/org/jd/core/v1/JavaLambdaTest.java:32-68]()

## 6.2 Test Utilities: Loaders, Printers, Compiler

The test framework relies on robust utilities to feed binaries and inspect outputs. `ZipLoader` and `ClassPathLoader` supply class files, while `PlainTextPrinter` captures generated source code. `CompilerUtil` provides round-trip compilation verification, and `PatternMaker` facilitates regex-based assertions on line numbers and structure.

For details, see [Test Utilities: Loaders, Printers, Compiler](#6.2).

Sources: [src/test/java/org/jd/core/v1/JarFileToJavaSourceTest.java:141-175](), [src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java:30-71]()

Diagram Title: "Test Utility Component Architecture"
```mermaid
graph LR
    InputStream["InputStream"] --> ZipLoader["ZipLoader"]
    ZipLoader --> Loader["Loader"]
    Printer["Printer"] --> PlainTextPrinter["PlainTextPrinter"]
    PlainTextPrinter --> SourceString["String source"]
    SourceString --> CompilerUtil["CompilerUtil.compile"]
    SourceString --> PatternMaker["PatternMaker.make"]
```
Sources: [src/test/java/org/jd/core/v1/JavaEnumTest.java:44-50](), [src/test/java/org/jd/core/v1/JavaMethodOverloadingTest.java:61-71]()

## 6.3 Test Fixtures and JDK Data Archives

Test fixtures include source code resources and pre-compiled JDK zip archives stored under `src/test/resources`. These archives (e.g., `data-java-jdk-1.7.0.zip`, `data-java-jdk-1.8.0.zip`) contain reference classes spanning multiple Java runtime versions, enabling comprehensive regression testing across language specifications.

For details, see [Test Fixtures and JDK Data Archives](#6.3).

Sources: [src/test/java/org/jd/core/v1/JavaEnumTest.java:44-48](), [src/test/java/org/jd/core/v1/JavaLambdaTest.java:42-46]()

---

# Page: Language Feature Test Suites

# Language Feature Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java](src/main/java/org/jd/core/v1/model/javasyntax/type/PrimitiveType.java)
- [src/test/java/org/jd/core/v1/Java9InterfaceTest.java](src/test/java/org/jd/core/v1/Java9InterfaceTest.java)
- [src/test/java/org/jd/core/v1/JavaAnnotationTest.java](src/test/java/org/jd/core/v1/JavaAnnotationTest.java)
- [src/test/java/org/jd/core/v1/JavaAnonymousClassTest.java](src/test/java/org/jd/core/v1/JavaAnonymousClassTest.java)
- [src/test/java/org/jd/core/v1/JavaAssertTest.java](src/test/java/org/jd/core/v1/JavaAssertTest.java)
- [src/test/java/org/jd/core/v1/JavaBasicTest.java](src/test/java/org/jd/core/v1/JavaBasicTest.java)
- [src/test/java/org/jd/core/v1/JavaGenericTest.java](src/test/java/org/jd/core/v1/JavaGenericTest.java)
- [src/test/java/org/jd/core/v1/JavaIfElseTest.java](src/test/java/org/jd/core/v1/JavaIfElseTest.java)
- [src/test/java/org/jd/core/v1/JavaInnerOuterClassTest.java](src/test/java/org/jd/core/v1/JavaInnerOuterClassTest.java)
- [src/test/java/org/jd/core/v1/JavaLoopTest.java](src/test/java/org/jd/core/v1/JavaLoopTest.java)
- [src/test/java/org/jd/core/v1/JavaSwitchTest.java](src/test/java/org/jd/core/v1/JavaSwitchTest.java)
- [src/test/java/org/jd/core/v1/JavaSynchronizedBlockTest.java](src/test/java/org/jd/core/v1/JavaSynchronizedBlockTest.java)
- [src/test/java/org/jd/core/v1/JavaTernaryOperatorTest.java](src/test/java/org/jd/core/v1/JavaTernaryOperatorTest.java)
- [src/test/java/org/jd/core/v1/JavaTryCatchFinallyTest.java](src/test/java/org/jd/core/v1/JavaTryCatchFinallyTest.java)

</details>



## Purpose and Scope

The language feature test suites form the regression and correctness testing layer of `jd-core`. Implemented as JUnit `TestCase` subclasses in `src/test/java/org/jd/core/v1/`, these test suites validate the entire decompilation pipeline across specific Java language constructs, ranging from basic types and control flow loops to complex generics, inner classes, annotations, and modern JDK language enhancements [src/test/java/org/jd/core/v1/JavaLoopTest.java:34-42](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:32-40](). 

Each test suite loads pre-compiled class files packaged within versioned JDK archives using `ZipLoader`, processes them through the standard `Message` processor chain, asserts structural correctness via regular expression pattern matching (`PatternMaker`), and guarantees functional syntactic validity by recompiling the resulting source code via `CompilerUtil` [src/test/java/org/jd/core/v1/JavaLoopTest.java:44-69](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:76-102]().

Sources: `[src/test/java/org/jd/core/v1/JavaLoopTest.java:34-42](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:32-40]()`

---

## Test Execution Lifecycle and Pipeline Orchestration

Every test suite class instantiates the core processing pipeline components: `DeserializeClassFileProcessor`, `ClassFileToJavaSyntaxProcessor`, `JavaSyntaxToJavaFragmentProcessor`, `LayoutFragmentProcessor`, `JavaFragmentToTokenProcessor`, and `WriteTokenProcessor` [src/test/java/org/jd/core/v1/JavaLoopTest.java:35-41](). 

The shared `decompile(...)` utility method configures a `Message` container with the target loader, printer, internal class name, and processing configuration flags before executing processors sequentially [src/test/java/org/jd/core/v1/JavaGenericTest.java:80-93]().

```mermaid
graph TD
    TestClass["JavaLoopTest / JavaGenericTest"] -->|"creates"| Msg["Message"]
    Msg -->|"sets header"| Loader["ZipLoader"]
    Msg -->|"sets header"| Printer["PlainTextPrinter"]
    Msg -->|"executes"| Deserializer["DeserializeClassFileProcessor"]
    Deserializer --> Converter["ClassFileToJavaSyntaxProcessor"]
    Converter --> Fragmenter["JavaSyntaxToJavaFragmentProcessor"]
    Fragmenter --> Layouter["LayoutFragmentProcessor"]
    Layouter --> Tokenizer["JavaFragmentToTokenProcessor"]
    Tokenizer --> Writer["WriteTokenProcessor"]
    Writer -->|"outputs"| Source["Source String"]
    
    subclass TestClass,Msg,Loader,Printer,Deserializer,Converter,Fragmenter,Layouter,Tokenizer,Writer,Source flow_control
```

Sources: `[src/test/java/org/jd/core/v1/JavaLoopTest.java:34-42](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:76-102]()`

---

## Language Feature Coverage Matrix

The test suite is partitioned into specialized classes targeting specific language domains and bytecode transformation edges:

| Test Class | Target Language Feature | Key Verification Aspects |
| --- | --- | --- |
| `JavaLoopTest` | `while`, `for`, `do-while` | Loop reduction, `continue`/`break` jumps, complex boolean conditions [src/test/java/org/jd/core/v1/JavaLoopTest.java:43-66]() |
| `JavaIfElseTest` | `if`, `else if`, `else` | Short-circuit evaluation ordering, nested conditional blocks [src/test/java/org/jd/core/v1/JavaIfElseTest.java:42-78]() |
| `JavaSwitchTest` | `switch` statements & expressions | Table/lookup switches, enum switches, string switches [src/test/java/org/jd/core/v1/JavaSwitchTest.java:43-116]() |
| `JavaSynchronizedBlockTest` | `synchronized` blocks | Monitor enter/exit patterns, exception handling wrappers [src/test/java/org/jd/core/v1/JavaSynchronizedBlockTest.java:42-67]() |
| `JavaGenericTest` | Type parameters & bounds | Wildcards (`? extends`, `? super`), generic methods, erasure handling [src/test/java/org/jd/core/v1/JavaGenericTest.java:42-64]() |
| `JavaAnnotationTest` | Annotations & metadata | Retention policies, array elements, default attribute values [src/test/java/org/jd/core/v1/JavaAnnotationTest.java:42-71]() |
| `JavaAssertTest` | `assert` statements | Conditional assertion bytecode, failure messages [src/test/java/org/jd/core/v1/JavaAssertTest.java:42-57]() |
| `JavaAnonymousClassTest` | Anonymous inner classes | Synthetic constructor parameters, enclosing scope binding [src/test/java/org/jd/core/v1/JavaAnonymousClassTest.java:42-76]() |
| `JavaInnerOuterClassTest` | Inner, nested, & local classes | `this$0` field management, qualified `this` expressions [src/test/java/org/jd/core/v1/JavaInnerOuterClassTest.java:42-101]() |
| `Java9InterfaceTest` | Default & private interface methods | JDK 9 interface method accessibility and body structures [src/test/java/org/jd/core/v1/Java9InterfaceTest.java:42-61]() |

Sources: `[src/test/java/org/jd/core/v1/JavaLoopTest.java:43-66](), [src/test/java/org/jd/core/v1/JavaIfElseTest.java:42-78](), [src/test/java/org/jd/core/v1/JavaSwitchTest.java:43-116](), [src/test/java/org/jd/core/v1/JavaSynchronizedBlockTest.java:42-67](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:42-64](), [src/test/java/org/jd/core/v1/JavaAnnotationTest.java:42-71](), [src/test/java/org/jd/core/v1/JavaAssertTest.java:42-57](), [src/test/java/org/jd/core/v1/JavaAnonymousClassTest.java:42-76](), [src/test/java/org/jd/core/v1/JavaInnerOuterClassTest.java:42-101](), [src/test/java/org/jd/core/v1/Java9InterfaceTest.java:42-61]()`

---

## Round-Trip Compilation Verification

To prove that the generated source code is syntactically and semantically valid Java code, each test concludes by feeding the decompiled output string back into the system compiler via `CompilerUtil.compile(...)` [src/test/java/org/jd/core/v1/JavaLoopTest.java:68-68](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:69-73]().

```mermaid
graph TD
    DecompiledSource["Decompiled Source String"] -->|"wraps in"| SourceFile["JavaSourceFileObject"]
    SourceFile -->|"passes to"| CompilerUtil["CompilerUtil.compile"]
    CompilerUtil -->|"invokes Javac"| Javac["Java Compiler API"]
    Javac -->|"returns boolean"| CompileResult{"Compilation Success?"}
    CompileResult -->|Yes| TestPass["Test Passes"]
    CompileResult -->|No| TestFail["Test Fails / AssertionError"]
    
    subclass DecompiledSource,SourceFile,CompilerUtil,Javac,CompileResult,TestPass,TestFail compilation_flow
```

Sources: `[src/test/java/org/jd/core/v1/JavaLoopTest.java:68-68](), [src/test/java/org/jd/core/v1/JavaGenericTest.java:69-73]()`

---

# Page: Test Utilities: Loaders, Printers, Compiler

# Test Utilities: Loaders, Printers, Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/AnnotationConverter.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/CharacterUtil.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/util/CharacterUtil.java)
- [src/test/java/org/jd/core/v1/ControlFlowGraphTest.java](src/test/java/org/jd/core/v1/ControlFlowGraphTest.java)
- [src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java](src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java)
- [src/test/java/org/jd/core/v1/compiler/CompilerUtil.java](src/test/java/org/jd/core/v1/compiler/CompilerUtil.java)
- [src/test/java/org/jd/core/v1/compiler/JavaSourceFileObject.java](src/test/java/org/jd/core/v1/compiler/JavaSourceFileObject.java)
- [src/test/java/org/jd/core/v1/loader/ZipLoader.java](src/test/java/org/jd/core/v1/loader/ZipLoader.java)
- [src/test/java/org/jd/core/v1/printer/PlainTextMetaPrinter.java](src/test/java/org/jd/core/v1/printer/PlainTextMetaPrinter.java)
- [src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java](src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java)
- [src/test/java/org/jd/core/v1/regex/PatternMaker.java](src/test/java/org/jd/core/v1/regex/PatternMaker.java)

</details>



## Purpose and Scope
This page details the testing infrastructure utilities in `jd-core`, focusing on the supporting classes used for binary class loading, source code printing with metadata, round-trip compilation verification, regular expression test assertions, and Control Flow Graph (CFG) visualization via PlantUML. These utilities isolate components of the decompilation pipeline during integration and regression testing.

---

## 1. Test Loaders: `ZipLoader`

The `ZipLoader` utility implements the `Loader` interface to supply class bytecode from compressed zip or jar archives during test execution [src/test/java/org/jd/core/v1/loader/ZipLoader.java:20-20](). 

When initialized with an `InputStream`, `ZipLoader` iterates through all entries in the zip container, reading non-directory entries into an internal `HashMap<String, byte[]>` mapping entry paths to raw byte arrays [src/test/java/org/jd/core/v1/loader/ZipLoader.java:23-49](). The `load(String internalName)` method appends `.class` to the requested internal name and retrieves the corresponding bytecode array from the map [src/test/java/org/jd/core/v1/loader/ZipLoader.java:53-56](). Similarly, `canLoad(String internalName)` checks map containment [src/test/java/org/jd/core/v1/loader/ZipLoader.java:58-61]().

```mermaid
graph TD
    InputStream["InputStream"] -->|Passed to constructor| ZipLoader["ZipLoader (org.jd.core.v1.loader.ZipLoader)"]
    ZipLoader -->|Extracts entries| Map["HashMap map<String, byte[]>"]
    TestRequest["Loader.load(String internalName)"] -->|Queries| ZipLoader
    ZipLoader -->|Appends .class and retrieves| Map
    Map -->|Returns byte[]| TestRequest

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Diagram 1: Mapping test archive loading requests to `ZipLoader` and internal data structures.*

**Sources:**
- `src/test/java/org/jd/core/v1/loader/ZipLoader.java:20-61`

---

## 2. Output Printers: `PlainTextPrinter` and `PlainTextMetaPrinter`

Printers consume tokenized outputs and convert them into character streams or specialized test strings.

### `PlainTextPrinter`
`PlainTextPrinter` implements the `Printer` interface to generate standard text representations with adjustable indentation and formatting [src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:13-13](). It maintains state for indentation count, real line numbers, and character buffers [src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:17-21](). It supports optional unicode character escaping via `printText(String text)` [src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:60-83]() and formats line numbers in output comments [src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:125-131]().

### `PlainTextMetaPrinter`
Extending `PlainTextPrinter`, `PlainTextMetaPrinter` injects debugging tags and semantic metadata directly into the printed output stream [src/test/java/org/jd/core/v1/printer/PlainTextMetaPrinter.java:10-10](). It overrides methods such as `printStringConstant`, `printDeclaration`, and `printReference` to append XML-like metadata annotations (e.g., `<META-DECLARATION>`, `<META-REFERENCE>`, `<META-STRING>`) containing internal names, descriptors, and binding types [src/test/java/org/jd/core/v1/printer/PlainTextMetaPrinter.java:12-41](). This enables structural validation tests to verify that names and references resolve to correct types.

**Sources:**
- `src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:13-13`, `src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:17-21`, `src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:60-83`, `src/test/java/org/jd/core/v1/printer/PlainTextPrinter.java:125-131`
- `src/test/java/org/jd/core/v1/printer/PlainTextMetaPrinter.java:10-41`

---

## 3. Round-Trip Compilation Infrastructure

To verify that decompiled Java source code is syntactically correct and semantically equivalent to original binaries, the test suite employs dynamic round-trip compilation utilities.

### `JavaSourceFileObject`
`JavaSourceFileObject` extends `SimpleJavaFileObject` to wrap in-memory Java source code strings into compilation unit file objects recognized by the standard Java compiler API [src/test/java/org/jd/core/v1/compiler/JavaSourceFileObject.java:14-33]().

### `CompilerUtil`
`CompilerUtil` invokes the system Java compiler (`ToolProvider.getSystemJavaCompiler()`) to compile generated source objects programmatically [src/test/java/org/jd/core/v1/compiler/CompilerUtil.java:20-26](). It configures compilation options, source/target versions, classpath references, and collects diagnostics [src/test/java/org/jd/core/v1/compiler/CompilerUtil.java:28-58]().

```mermaid
graph TD
    DecompiledSource["Decompiled Source String"] -->|Wrapped by| JavaSourceFileObject["JavaSourceFileObject (org.jd.core.v1.compiler.JavaSourceFileObject)"]
    JavaSourceFileObject -->|Passed as JavaFileObject| CompilerUtil["CompilerUtil.compile(...)"]
    CompilerUtil -->|Invokes ToolProvider| SystemCompiler["javax.tools.JavaCompiler"]
    SystemCompiler -->|Outputs bytecode| DestinationDir["build/test-recompiled"]

    sub6["Natural Language Space to Code Entity Space"]
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Diagram 2: Mapping round-trip compilation stages to `JavaSourceFileObject` and `CompilerUtil`.*

**Sources:**
- `src/test/java/org/jd/core/v1/compiler/JavaSourceFileObject.java:14-33`
- `src/test/java/org/jd/core/v1/compiler/CompilerUtil.java:20-61`

---

## 4. Pattern Making (`PatternMaker`)

The `PatternMaker` utility assists in constructing robust regular expressions for matching decompiled code fragments in unit tests [src/test/java/org/jd/core/v1/regex/PatternMaker.java:10-10](). 

It provides static `make(...)` methods that wrap input strings with dotall flags (`(?s).*`), escape regex special characters (`[`, `]`, `(`, `)`, `.`, `?`, `+`, `*`, `|`, `^`), and normalize whitespace around braces and commas [src/test/java/org/jd/core/v1/regex/PatternMaker.java:11-44](). This prevents brittle test failures caused by minor formatting or line-break variations.

**Sources:**
- `src/test/java/org/jd/core/v1/regex/PatternMaker.java:10-44`

---

## 5. Control Flow Graph Visualization (`ControlFlowGraphPlantUMLWriter`)

The `ControlFlowGraphPlantUMLWriter` utility transforms a method's `ControlFlowGraph` into a PlantUML state diagram script for inspection and debugging [src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java:24-38]().

It performs a reachability search starting from `cfg.getStart()` to collect all reachable `BasicBlock` instances [src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java:43-48], [src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java:99-151](). It then formats basic block states, types, offsets, and transition edges into PlantUML syntax with color-coded styling (e.g., reduced vs. synthetic blocks) [src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java:55-93]().

**Sources:**
- `src/test/java/org/jd/core/v1/cfg/ControlFlowGraphPlantUMLWriter.java:24-151`

---

# Page: Test Fixtures and JDK Data Archives

# Test Fixtures and JDK Data Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/resources/java/org/jd/core/test/AdvancedSwitch.java](src/test/resources/java/org/jd/core/test/AdvancedSwitch.java)
- [src/test/resources/java/org/jd/core/test/Basic.java](src/test/resources/java/org/jd/core/test/Basic.java)
- [src/test/resources/java/org/jd/core/test/For.java](src/test/resources/java/org/jd/core/test/For.java)
- [src/test/resources/java/org/jd/core/test/InterfaceWithDefaultMethods.java](src/test/resources/java/org/jd/core/test/InterfaceWithDefaultMethods.java)
- [src/test/resources/java/org/jd/core/test/While.java](src/test/resources/java/org/jd/core/test/While.java)
- [src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip](src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip)
- [src/test/resources/zip/data-java-ibm-j9_vm.zip](src/test/resources/zip/data-java-ibm-j9_vm.zip)
- [src/test/resources/zip/data-java-jdk-1.4.2.zip](src/test/resources/zip/data-java-jdk-1.4.2.zip)
- [src/test/resources/zip/data-java-jdk-1.5.0.zip](src/test/resources/zip/data-java-jdk-1.5.0.zip)
- [src/test/resources/zip/data-java-jdk-1.6.0.zip](src/test/resources/zip/data-java-jdk-1.6.0.zip)
- [src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip](src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip)
- [src/test/resources/zip/data-java-jdk-1.7.0.zip](src/test/resources/zip/data-java-jdk-1.7.0.zip)
- [src/test/resources/zip/data-java-jdk-1.8.0.zip](src/test/resources/zip/data-java-jdk-1.8.0.zip)
- [src/test/resources/zip/data-java-jdk-10.0.2.zip](src/test/resources/zip/data-java-jdk-10.0.2.zip)
- [src/test/resources/zip/data-java-jdk-9.0.1.zip](src/test/resources/zip/data-java-jdk-9.0.1.zip)

</details>



This page details the test fixtures, Java source test vectors, and pre-compiled JDK binary archives housed under `src/test/resources/`. These resources form the backbone of `jd-core`'s regression test suite, enabling robust validation of class file deserialization, control flow graph construction, generic type resolution, and syntax generation across diverse Java compiler versions (JDK 1.4 through 10) and distinct compiler toolchains (such as `javac` and the Eclipse Compiler for Java, ECJ).

---

## 1. Java Source Test Fixtures

The `src/test/resources/java/` directory contains clean, idiomatic Java source files representing a comprehensive spectrum of Java language features, control flow constructs, and structural paradigms. These sources are compiled during test execution or matched against decompilation outputs to verify structural fidelity.

Key test fixture files include:
* `src/test/resources/java/org/jd/core/test/Basic.java`: Exercises basic class declarations, serial version UIDs, static initializers, string concatenation, primitive arrays, operator precedence, scope handling, and nested exceptions [src/test/resources/java/org/jd/core/test/Basic.java:1-189]().
* `src/test/resources/java/org/jd/core/test/For.java`: Validates loop structuring across standard `for` loops, multi-variable initializers, infinite loops, empty loops, enhanced `for-each` loops, and complex nested `try-catch` blocks within loop bodies [src/test/resources/java/org/jd/core/test/For.java:1-292]().

### Sources
* `src/test/resources/java/org/jd/core/test/Basic.java`
* `src/test/resources/java/org/jd/core/test/For.java`

---

## 2. Multi-JDK and Compiler Archive Suites

To ensure backward and forward compatibility with varying bytecode generation strategies, constant pool layouts, and attribute structures emitted by different Java compiler versions, `jd-core` embeds pre-compiled `.zip` archives within `src/test/resources/zip/`. 

Each archive encapsulates a suite of compiled `.class` files (including inner classes, enums, annotations, and anonymous classes) built by specific runtime environments and compilers:

| Archive Name | Description / Target Toolchain |
| --- | --- |
| `data-java-jdk-1.4.2.zip` | Pre-generics era bytecode, vintage jump andjsr/ret instruction patterns [src/test/resources/zip/data-java-jdk-1.4.2.zip:1-34]() |
| `data-java-jdk-1.5.0.zip` | Early generics, annotations, enums, and autoboxing bytecode structures [src/test/resources/zip/data-java-jdk-1.5.0.zip:1-32]() |
| `data-java-jdk-1.6.0.zip` | Stack map table introductions and standard 1.6 verification types [src/test/resources/zip/data-java-jdk-1.6.0.zip:1-31]() |
| `data-java-jdk-1.7.0.zip` | `switch` on strings, try-with-resources bytecode patterns [src/test/resources/zip/data-java-jdk-1.7.0.zip:1-363]() |
| `data-java-jdk-1.7.0-no-debug-info.zip` | Stripped local variable tables and line numbers, testing heuristic variable naming [src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip:1-65]() |
| `data-java-jdk-1.8.0.zip` | Lambdas, default interface methods, type annotations [src/test/resources/zip/data-java-jdk-1.8.0.zip:1-338]() |
| `data-java-jdk-9.0.1.zip` | Module descriptors (`module-info.class`) and early JPMS layouts [src/test/resources/zip/data-java-jdk-9.0.1.zip:1-105]() |
| `data-java-jdk-10.0.2.zip` | Local variable type inference (`var`) bytecode representations [src/test/resources/zip/data-java-jdk-10.0.2.zip:1-127]() |
| `data-java-eclipse-java-compiler-3.13.0.zip` | Alternative compiler instruction orderings and synthetic member signatures from ECJ [src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip:1-35]() |

### Sources
* `src/test/resources/zip/data-java-jdk-1.4.2.zip`
* `src/test/resources/zip/data-java-jdk-1.5.0.zip`
* `src/test/resources/zip/data-java-jdk-1.6.0.zip`
* `src/test/resources/zip/data-java-jdk-1.7.0.zip`
* `src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip`
* `src/test/resources/zip/data-java-jdk-1.8.0.zip`
* `src/test/resources/zip/data-java-jdk-9.0.1.zip`
* `src/test/resources/zip/data-java-jdk-10.0.2.zip`
* `src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip`

---

## 3. Test Fixture Decompilation Pipeline

Test execution harnesses load these zip archives and source files to run round-trip regression validations. The pipeline bridges static test assets into the core deserialization and decompilation classes.

Diagram: Test Fixture Ingestion Data Flow
```mermaid
graph TD
  JavaSource["Basic.java / For.java"] --> CompilerUtil["CompilerUtil"]
  ZipArchive["data-java-jdk-1.7.0.zip"] --> ZipLoader["ZipLoader"]
  ZipNoDebug["data-java-jdk-1.7.0-no-debug-info.zip"] --> ZipLoader
  ZipECJ["data-java-eclipse-java-compiler-3.13.0.zip"] --> ZipLoader
  
  ZipLoader --> ClassFileDeserializer["ClassFileDeserializer"]
  CompilerUtil --> ClassFileToJavaSourceDecompiler["ClassFileToJavaSourceDecompiler"]
  ClassFileDeserializer --> ClassFileToJavaSourceDecompiler
  
  ClassFileToJavaSourceDecompiler --> PlainTextPrinter["PlainTextPrinter"]
```
### Sources
* `src/test/resources/java/org/jd/core/test/Basic.java`
* `src/test/resources/java/org/jd/core/test/For.java`
* `src/test/resources/zip/data-java-jdk-1.7.0.zip`
* `src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip`
* `src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip`

---

## 4. Compiler Version Compatibility Matrix

The test suite validates that `jd-core` handles bytecode variations across major JDK milestones, ensuring that changes in constant pool structures, stack map verification, and synthetic member generation do not disrupt the parser or AST builder.

Diagram: Bytecode Archive Version Matrix
```mermaid
graph TD
  subgraph "Legacy Runtimes"
    V14["data-java-jdk-1.4.2.zip"]
    V15["data-java-jdk-1.5.0.zip"]
    V16["data-java-jdk-1.6.0.zip"]
  end

  subgraph "Modern Runtimes"
    V17["data-java-jdk-1.7.0.zip"]
    V17ND["data-java-jdk-1.7.0-no-debug-info.zip"]
    V18["data-java-jdk-1.8.0.zip"]
    V9["data-java-jdk-9.0.1.zip"]
    V10["data-java-jdk-10.0.2.zip"]
  end

  subgraph "Alternative Toolchains"
    ECJ["data-java-eclipse-java-compiler-3.13.0.zip"]
  end

  V14 --> ZipLoader["ZipLoader"]
  V15 --> ZipLoader
  V16 --> ZipLoader
  V17 --> ZipLoader
  V17ND --> ZipLoader
  V18 --> ZipLoader
  V9 --> ZipLoader
  V10 --> ZipLoader
  ECJ --> ZipLoader

  ZipLoader --> CFDS["ClassFileDeserializer"]
  CFDS --> CFG["ControlFlowGraphReducer"]
```
### Sources
* `src/test/resources/zip/data-java-jdk-1.4.2.zip`
* `src/test/resources/zip/data-java-jdk-1.5.0.zip`
* `src/test/resources/zip/data-java-jdk-1.6.0.zip`
* `src/test/resources/zip/data-java-jdk-1.7.0.zip`
* `src/test/resources/zip/data-java-jdk-1.7.0-no-debug-info.zip`
* `src/test/resources/zip/data-java-jdk-1.8.0.zip`
* `src/test/resources/zip/data-java-jdk-9.0.1.zip`
* `src/test/resources/zip/data-java-jdk-10.0.2.zip`
* `src/test/resources/zip/data-java-eclipse-java-compiler-3.13.0.zip`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java)

</details>



## Purpose and Scope
This page defines the central terminology, concepts, data structures, and architectural components used throughout `jd-core`. It serves as a reference guide linking natural language terms to their corresponding code entities, classes, and mechanisms within the decompiler codebase.

---

## Term Definitions

### 1. Internal Type Name
* **Definition**: The internal representation of a class or interface name as defined by the Java Virtual Machine Specification (JVMS §4.2.1), where package components and enclosing names are separated by forward slashes (`/`) instead of dots (`.`), and nested classes use a dollar sign (`$`). For example, `java/lang/String` or `org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser`.
* **Code Entities**: Referenced via `ClassFile#getInternalTypeName()` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:71] and `ObjectType`.

### 2. Basic Block
* **Definition**: A straight-line sequence of bytecode instructions with no branches (no jumps into or out of the middle of the block, except at the entry and exit points). Basic blocks form the nodes of a Control Flow Graph (`ControlFlowGraph`).
* **Code Entities**: `BasicBlock` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:22], `ControlFlowGraph` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:23].

### 3. Control Flow Graph (CFG)
* **Definition**: A directed graph representing all paths that might be traversed through a method's bytecode during its execution. The graph consists of `BasicBlock` nodes connected by edges representing conditional branches, unconditional jumps, or sequential execution.
* **Code Entities**: `ControlFlowGraph`, reduced via `ControlFlowGraphReducer` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19].

### 4. Fragment
* **Definition**: A structural unit in the source generation backend that wraps collections of tokens, representing elements such as compilation units, imports, or layout structures before being written out by a `Printer`.
* **Code Entities**: `Fragment` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:12], `Fragments`.

### 5. Token
* **Definition**: The atomic lexical unit emitted during code formatting and source generation (e.g., keyword tokens, operator tokens, text tokens, reference tokens, and line number tokens).
* **Code Entities**: `KeywordToken` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:35], `TextToken`, `ReferenceToken` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:164], `PrintTokenVisitor`.

### 6. Bridge Method
* **Definition**: A synthetic method generated by the Java compiler (typically to support covariant return types or generic type erasure) that delegates calls to another method with matching semantics.
* **Code Entities**: `UpdateBridgeMethodTypeVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:21].

### 7. Binder
* **Definition**: Utility components responsible for mapping generic type parameters to actual type arguments across class signatures, method declarations, and expressions.
* **Code Entities**: `AbstractTypeParametersToTypeArgumentsBinder` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:59], `Java5TypeParametersToTypeArgumentsBinder` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:78], `BindTypesToTypesVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:19].

### 8. Frame (Scope Frame)
* **Definition**: Represents lexical scopes for local variables and blocks during statement generation, tracking variable declarations, lifetimes, and nesting.
* **Code Entities**: `LocalVariableMaker`, `ChangeFrameOfLocalVariablesVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java:19].

### 9. Watchdog
* **Definition**: A safety and cycle-detection mechanism used during CFG reduction, loop structuring, and statement generation to prevent infinite loops or excessive iterations when processing malformed or complex control flow graphs.
* **Code Entities**: `WatchDog` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:82].

---

## Architectural Mapping Diagram

The following diagram illustrates how natural language concepts map to concrete classes within the `jd-core` codebase:

```mermaid
graph TD
    A["Internal Type Name"] --> B["ObjectType / ClassFile.getInternalTypeName()"]
    C["Basic Block & CFG"] --> D["BasicBlock & ControlFlowGraph"]
    E["Fragment & Token"] --> F["Fragment & KeywordToken / ReferenceToken"]
    G["Bridge Method"] --> H["UpdateBridgeMethodTypeVisitor"]
    I["Binder"] --> J["AbstractTypeParametersToTypeArgumentsBinder"]
    K["Frame"] --> L["LocalVariableMaker"]
    M["Watchdog"] --> N["WatchDog"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:22-79](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:82](), [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:12-35]()*, [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:21]()

---

## Decompilation Lifecycle Terms

```mermaid
sequenceDiagram
    participant Loader as Loader API
    participant Deserializer as ClassFileDeserializer
    participant CFG as ControlFlowGraph / BasicBlock
    participant Statement as StatementMaker / ByteCodeParser
    participant Backend as Fragmenter / Tokenizer

    Loader->>Deserializer: Read .class bytes
    Deserializer->>CFG: Build BasicBlocks & CFG
    CFG->>Statement: Parse Bytecode & Reduce CFG (WatchDog)
    Statement->>Backend: Generate AST & Java Syntax
    Backend->>Printer: Emit Tokens & Fragments
```
*Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:85-110](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:79-121](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:21-62]()*, [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:46-60]()