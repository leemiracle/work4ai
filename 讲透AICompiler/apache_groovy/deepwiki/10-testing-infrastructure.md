<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 10 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/apache/groovy/util/JavaShell.java](src/main/java/org/apache/groovy/util/JavaShell.java)
- [src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java](src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java)
- [src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java](src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java)
- [src/main/java/org/codehaus/groovy/control/Janitor.java](src/main/java/org/codehaus/groovy/control/Janitor.java)
- [src/spec/doc/core-testing-guide.adoc](src/spec/doc/core-testing-guide.adoc)
- [src/spec/doc/guide-integrating.adoc](src/spec/doc/guide-integrating.adoc)
- [src/spec/test/IntegrationTest.groovy](src/spec/test/IntegrationTest.groovy)
- [src/spec/test/testingguide/JavaShellExampleTests.groovy](src/spec/test/testingguide/JavaShellExampleTests.groovy)
- [src/test/groovy/groovy/ValDisabledTest.groovy](src/test/groovy/groovy/ValDisabledTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy](src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy)
- [src/test/groovy/org/apache/groovy/util/JavaShellTest.groovy](src/test/groovy/org/apache/groovy/util/JavaShellTest.groovy)
- [src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy](src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy)
- [subprojects/asciidoc-extensions/build.gradle](subprojects/asciidoc-extensions/build.gradle)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java)
- [subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry](subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry)
- [subprojects/groovy-console/src/spec/doc/groovy-console.adoc](subprojects/groovy-console/src/spec/doc/groovy-console.adoc)
- [subprojects/groovy-test-junit5/build.gradle](subprojects/groovy-test-junit5/build.gradle)
- [subprojects/groovy-test-junit6/build.gradle](subprojects/groovy-test-junit6/build.gradle)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java)
- [subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy)
- [subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy)
- [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java)
- [subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy)

</details>



Apache Groovy provides a robust testing ecosystem that extends standard Java testing frameworks with dynamic capabilities. This infrastructure ranges from enhanced assertion libraries to specialized JUnit extensions for isolation and contract-based testing.

## Core Testing Utilities

Groovy enhances the developer's testing experience through "Power Assertions" and helper classes that bridge the gap between static Java tests and dynamic Groovy scripts.

### Power Assertions
Groovy's `assert` statement is significantly more descriptive than the standard Java version. When an assertion fails, it provides a visual trace of all variables and expressions involved in the failure [src/spec/doc/core-testing-guide.adoc:52-86](). Unlike Java, Groovy assertions are enabled by default and cannot be disabled via JVM flags [src/spec/doc/core-testing-guide.adoc:88-91]().

### GroovyAssert
`GroovyAssert` is the primary entry point for functional testing in JUnit 4+ environments [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:36-40](). It provides static methods to handle common Groovy testing patterns:

| Method | Description |
| :--- | :--- |
| `assertScript(String)` | Compiles and executes a string as a Groovy script, asserting it completes without exception [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:95-97](). |
| `shouldFail(Closure)` | Asserts that a code block throws an exception and returns the caught `Throwable` [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:189-191](). |
| `shouldFail(Class, Closure)` | Asserts that a specific type of exception is thrown [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:214-216](). |

### Mocking and Coercion
Groovy allows for "lightweight" mocking without heavy frameworks by leveraging language features:
* **Map Coercion**: Using the `as` operator to turn a `Map` of closures into an interface implementation [src/spec/doc/core-testing-guide.adoc:127-137]().
* **Closure Coercion**: Coerces a single closure to a Single Abstract Method (SAM) type [src/spec/doc/core-testing-guide.adoc:143-159]().

**Sources:** [src/spec/doc/core-testing-guide.adoc:43-159](), [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:35-216]().

---

## Test Framework Support

Groovy maintains deep integration with major JVM testing frameworks, providing base classes and runners that simplify test execution.

### JUnit Integration
* **GroovyTestCase**: A base class for JUnit 3/4 tests providing `shouldFail`, `assertArrayEquals`, and other helper methods [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:1-30]().
* **JUnit 5 (Jupiter)**: The `groovy-test-junit5` module provides the `JUnit5Runner` and supports property-based testing via `jqwik` [subprojects/groovy-test-junit5/build.gradle:28-45]().
* **AllTestSuite**: A utility to collect and run all Groovy scripts/test cases in a directory matching a specific pattern [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:48-65]().

### Forked JVM Testing
For tests that require clean JVM state (e.g., testing `static final` fields initialized from system properties), the `@ForkedJvm` annotation triggers a fresh process via `ForkedJvmExtension` [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:31-38]().

**Framework Integration Architecture**
```mermaid
graph TD
    subgraph "JUnit_Support"
        A["GroovyTestCase (JUnit 3/4)"]
        B["GroovyAssert (JUnit 4+)"]
        C["JUnit5Runner"]
    end

    subgraph "Execution_Logic"
        D["ForkedJvmExtension"]
        E["ForkedJvmTestRunner"]
        F["ScriptTestAdapter"]
    end

    A --> B
    D --> E
    F -->|"Wraps Scripts as Tests"| A
    C -->|"Uses"| B
```

For details, see [Test Framework Support](#10.1).

**Sources:** [subprojects/groovy-test-junit5/build.gradle:28-45](), [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:48-65](), [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:31-54]().

---

## Spec-Test Pattern and Executable Documentation

Groovy uses the "spec-test" pattern to ensure that documentation remains accurate. Code snippets in `.adoc` (AsciiDoc) files are often pulled from actual test files using tag markers.

### Integration Testing via Shells
The infrastructure supports running pure Java or Groovy code in-memory to validate integration:
* **JavaShell**: Compiles and runs Java code in-memory using the platform's `JavaCompiler`, allowing tests to verify Java-Groovy joint behavior [src/main/java/org/apache/groovy/util/JavaShell.java:51-83]().
* **GroovyShell**: Used extensively in tests to evaluate dynamic scripts with specific `Binding` configurations [src/spec/doc/guide-integrating.adoc:61-80]().

**Documentation-to-Code Mapping**
```mermaid
graph LR
    subgraph "Documentation_Space"
        DOC["core-testing-guide.adoc"]
        SNIP["[source,groovy] tags"]
    end

    subgraph "Code_Entity_Space"
        G_ASSERT["groovy.test.GroovyAssert"]
        G_SHELL["groovy.lang.GroovyShell"]
        INT_TEST["IntegrationTest.groovy"]
    end

    DOC --> SNIP
    SNIP -.->|"References"| INT_TEST
    INT_TEST -->|"Uses"| G_ASSERT
    INT_TEST -->|"Evaluates via"| G_SHELL
```

**Sources:** [src/main/java/org/apache/groovy/util/JavaShell.java:51-127](), [src/spec/doc/guide-integrating.adoc:61-100](), [src/spec/test/IntegrationTest.groovy:24-155]().

---

## Design by Contract (groovy-contracts)

Groovy supports Design by Contract (DbC) through the `groovy-contracts` module. This allows developers to specify formal requirements for their code using annotations that are enforced at runtime via AST transformations.

* **@Requires**: Defines preconditions that must be true before a method is executed.
* **@Ensures**: Defines postconditions that must be true after a method completes.
* **@Invariant**: Defines class-level constraints that must always hold true.

For details, see [Design by Contract (groovy-contracts)](#10.2).

**Sources:** [Wiki Table of Contents: Section 10.2]().

---

