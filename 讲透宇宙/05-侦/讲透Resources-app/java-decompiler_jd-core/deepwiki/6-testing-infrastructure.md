<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 6 Testing Infrastructure · fetched 2026-11-16 -->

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

