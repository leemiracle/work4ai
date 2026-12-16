<!-- source: DeepWiki mcp.deepwiki.com · repo soot-oss/soot · page 6 Development Tools · fetched 2026-11-16 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.classpath](.classpath)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.project](.project)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)

</details>



This document describes the development tools and infrastructure available for working with and contributing to Soot. It covers the build system, testing framework, IDE integration, code quality tools, and continuous integration pipeline.

## Overview

Soot provides a comprehensive set of development tools to facilitate building, testing, and maintaining the framework. The toolchain includes Maven for build automation, a multi-layered testing framework, Eclipse integration for interactive development, automated code quality checks, and a CI/CD pipeline for continuous validation.

**Development Tool Architecture**

```mermaid
graph TB
    subgraph "Build System"
        Maven["Maven (pom.xml)"]
        XMLGen["XML-to-Code Generation"]
        Profiles["Build Profiles"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>(src/test/java)"]
        SystemTests["System Tests<br/>(src/systemTest)"]
        TestTargets["Test Targets<br/>(src/systemTest/targets)"]
    end
    
    subgraph "Code Quality"
        Checkstyle["Checkstyle Plugin"]
        LicenseCheck["License Check"]
        StyleGuide["Google Style Guide"]
    end
    
    subgraph "IDE Integration"
        EclipsePlugin["Eclipse Plugin"]
        ProjectFiles[".project/.classpath"]
    end
    
    subgraph "CI/CD"
        GHActions["GitHub Actions"]
        StyleJob["Style Check Job"]
        BuildJob["Build & Test Job"]
        DeployJob["Deploy Job"]
    end
    
    Maven --> XMLGen
    Maven --> Profiles
    Maven --> UnitTests
    Maven --> SystemTests
    Maven --> Checkstyle
    Maven --> LicenseCheck
    
    TestTargets --> SystemTests
    
    Checkstyle --> StyleGuide
    
    ProjectFiles --> EclipsePlugin
    
    GHActions --> StyleJob
    GHActions --> BuildJob
    GHActions --> DeployJob
    
    StyleJob --> Checkstyle
    StyleJob --> LicenseCheck
    BuildJob --> Maven
    DeployJob --> Maven
```

Sources: [pom.xml:1-698](), [.github/workflows/ci.yml:1-98](), [README.md:104-107]()

## Build System

Soot uses Maven as its build system with extensive code generation and multi-profile support.

### Maven Configuration

The Maven build is configured in [pom.xml:1-698](). Key aspects include:

| Component | Description |
|-----------|-------------|
| Compiler Target | Java 11 ([pom.xml:55-56]()) |
| Artifact ID | `org.soot-oss:soot` |
| Build Output | `sootclasses-trunk.jar` ([pom.xml:79]()) |
| Generated Sources | 4 directories: singletons, sablecc, options, protobuf ([pom.xml:244-248]()) |

### Code Generation

Soot uses XSLT transformations to generate code from XML specifications:

**Code Generation Pipeline**

```mermaid
graph LR
    subgraph "Source XML"
        SootOpts["soot_options.xml"]
        Singletons["singletons.xml"]
    end
    
    subgraph "XSLT Transformations"
        OptXSL["make-soot-options.xsl"]
        AntXSL["ant-task.xsl"]
        PhaseXSL["phase_options_dialog.xsl"]
        DocXSL["soot_options.xsl"]
        SingleXSL["make-singletons.xsl"]
    end
    
    subgraph "Generated Code"
        OptJava["Options.java"]
        AntJava["AntTask.java"]
        PhaseJava["PhaseOptionsDialog.java"]
        OptHTML["soot_options.html"]
        SingleJava["Singletons.java"]
    end
    
    SootOpts --> OptXSL
    SootOpts --> AntXSL
    SootOpts --> PhaseXSL
    SootOpts --> DocXSL
    Singletons --> SingleXSL
    
    OptXSL --> OptJava
    AntXSL --> AntJava
    PhaseXSL --> PhaseJava
    DocXSL --> OptHTML
    SingleXSL --> SingleJava
```

The XML Maven plugin ([pom.xml:81-175]()) performs these transformations during the build:

1. **Options Generation** - Creates `Options.java` from `soot_options.xml` ([pom.xml:110-123]())
2. **Ant Task Generation** - Creates `AntTask.java` for Ant integration ([pom.xml:124-137]())
3. **Eclipse Dialog Generation** - Creates `PhaseOptionsDialog.java` for Eclipse UI ([pom.xml:138-151]())
4. **Documentation Generation** - Creates HTML documentation ([pom.xml:152-165]())
5. **Singleton Generation** - Creates `Singletons.java` from `singletons.xml` ([pom.xml:94-108]())

Sources: [pom.xml:81-175]()

### Build Profiles

Maven profiles control test execution based on Java version:

| Profile | Java Version | Excluded Tests |
|---------|--------------|----------------|
| Java8 | 8 | Java9Test, Java11Test |
| Java9 | 9+ | Java11Test |
| Java11 | 11+ | None |

The active profile is selected via Maven property ([pom.xml:596-613]()):

```
mvn test -PJava11
```

Sources: [pom.xml:596-613](), [.github/workflows/ci.yml:34-45]()

### Deployment Profile

The `deploy` profile ([pom.xml:614-696]()) is activated for releases and includes:

- **Central Publishing Plugin** - Publishes to Maven Central ([pom.xml:625-633]())
- **GPG Signing** - Signs artifacts with GPG ([pom.xml:636-656]())
- **Source/Javadoc Generation** - Attaches sources and Javadoc ([pom.xml:658-680]())
- **Assembly Plugin** - Creates jar-with-dependencies ([pom.xml:681-693]())

Sources: [pom.xml:614-696]()

## Testing Framework

Soot has two distinct test suites with different purposes and structures.

### Test Organization

**Test Structure**

```mermaid
graph TB
    subgraph "Unit Tests"
        UT["src/test/java"]
        UTR["src/test/resources"]
    end
    
    subgraph "System Tests"
        ST["src/systemTest/java"]
        STT["src/systemTest/targets"]
        STR["src/systemTest/resources"]
        STTR["src/systemTest/targets-resources"]
    end
    
    subgraph "Build Outputs"
        TC["target/test-classes"]
        STC["target/systemTest-classes"]
        STTC["target/systemTest-target-classes"]
    end
    
    UT --> TC
    UTR --> TC
    ST --> STC
    STR --> STC
    STT --> STTC
    STTR --> STTC
    
    TC --> Surefire["maven-surefire-plugin"]
    STC --> Surefire
    STTC --> Surefire
```

Sources: [pom.xml:253-339](), [.classpath:9-45]()

### Unit Tests

Located in `src/test/java`, these tests validate individual components:

- Fast execution
- Mock dependencies using PowerMock/Mockito ([pom.xml:530-546]())
- Use Hamcrest matchers ([pom.xml:523-528]())
- Run in the `default-test` phase

Example test structure from [src/test/java/soot/asm/backend/InstanceOfCastsTest.java:37-94]():

```java
public class InstanceOfCastsTest extends AbstractASMBackendTest {
  @Override
  protected void generate(TraceClassVisitor cw) {
    // Generate bytecode for testing
  }
  
  @Override
  protected String getTargetClass() {
    return "soot.asm.backend.targets.InstanceOfCasts";
  }
}
```

Sources: [src/test/java/soot/asm/backend/InstanceOfCastsTest.java:1-94](), [pom.xml:516-546]()

### System Tests

Located in `src/systemTest/java`, these tests validate end-to-end functionality by running Soot on actual Java programs.

**System Test Workflow**

```mermaid
graph LR
    subgraph "Test Targets"
        JavaSrc["Java Source<br/>(src/systemTest/targets)"]
        Resources["Resources<br/>(targets-resources)"]
    end
    
    subgraph "Compilation"
        Compile["maven-compiler-plugin"]
        TargetClasses["target/systemTest-target-classes"]
    end
    
    subgraph "Test Execution"
        TestCode["Test Code<br/>(src/systemTest/java)"]
        Framework["AbstractTestingFramework"]
        Soot["Soot Analysis"]
    end
    
    subgraph "Validation"
        Assert["Assertions"]
        Results["Test Results"]
    end
    
    JavaSrc --> Compile
    Resources --> TargetClasses
    Compile --> TargetClasses
    
    TargetClasses --> TestCode
    TestCode --> Framework
    Framework --> Soot
    
    Soot --> Assert
    Assert --> Results
```

The build process ([pom.xml:261-289]()):

1. Compiles test target Java files to `target/systemTest-target-classes`
2. Copies test target resources ([pom.xml:200-213]())
3. Compiles test code to `target/systemTest-classes`
4. Executes tests via Surefire ([pom.xml:316-330]())

Example system test from [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java:37-58]():

```java
@PowerMockIgnore({"com.sun.org.apache.xerces.*", "javax.xml.*", "org.xml.*", "org.w3c.*"})
public class Issue1146Test extends AbstractTestingFramework {
  @Test
  public void getVertragTest() {
    String testClass = "soot.lambdaMetaFactory.Issue1146";
    final SootMethod target = prepareTarget(
        methodSigFromComponents(testClass, "soot.lambdaMetaFactory.Issue1146$Vertrag", 
                                "getVertrag", "java.lang.String"),
        testClass, "java.util.function.Function");
    // if no exception is thrown, everything is working as intended
  }
}
```

The corresponding test target is in [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java:34-56]():

```java
public class Issue1146 {
  public Vertrag getVertrag(String vsnr) {
    List<String> myList = Arrays.asList("element1", "element2", "element3");
    myList.forEach(element -> System.out.println(element));
    return new Vertrag();
  }
  
  private class Vertrag { }
}
```

Sources: [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java:1-59](), [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java:1-57](), [pom.xml:261-330]()

### Test Execution

The Surefire plugin ([pom.xml:292-339]()) is configured with:

- **Fork Settings** - No fork reuse, single fork count ([pom.xml:304-305]())
- **Excluded Groups** - Controlled by profile ([pom.xml:306]())
- **JVM Arguments** - Opens Java modules for testing ([pom.xml:307-314]())
- **Two Executions** - Separate for system tests and unit tests ([pom.xml:316-338]())

Run tests with:
```
mvn test                    # All tests
mvn test -PJava11          # With Java 11 profile
mvn test -Dtest=Issue1146Test  # Specific test
```

Sources: [pom.xml:292-339](), [README.md:104-106]()

## Code Quality Tools

Soot enforces code quality through automated checks integrated into the build process.

### Checkstyle

The Checkstyle plugin ([pom.xml:355-381]()) validates code style compliance:

**Checkstyle Configuration**

| Property | Value |
|----------|-------|
| Configuration | `codingstyle/soot_checkstyle_checks.xml` ([pom.xml:72]()) |
| Checkstyle Version | 8.18 ([pom.xml:70]()) |
| Fail on Violation | true ([pom.xml:73]()) |
| Phase | verify ([pom.xml:367]()) |

The style is based on the Google Java Style Guide with some relaxations ([CONTRIBUTING.md:14-16]()):

```
mvn checkstyle:check
```

Sources: [pom.xml:355-381](), [CONTRIBUTING.md:14-23]()

### License Header Checking

The license-maven-plugin ([pom.xml:382-410]()) ensures all source files have correct LGPL headers:

| Setting | Value |
|---------|-------|
| License | LGPL v2.1 ([pom.xml:391]()) |
| Inception Year | 1997 ([pom.xml:389]()) |
| Organization | Raja Vallée-Rai and others ([pom.xml:392]()) |
| Checked Directories | src/main/java, src/test/java, src/systemTest ([pom.xml:393-399]()) |
| Phase | verify ([pom.xml:407]()) |

The license header must appear after the package declaration ([CONTRIBUTING.md:25-27]()).

Run license check:
```
mvn license:check-file-header
```

Sources: [pom.xml:382-410](), [CONTRIBUTING.md:25-27]()

### Pre-Commit Validation

Before committing or creating pull requests, run:
```
mvn clean verify
```

This executes:
1. Code generation (XSLT transforms)
2. Compilation
3. Unit tests
4. System tests
5. Checkstyle validation
6. License header checking

Sources: [CONTRIBUTING.md:29](), [pom.xml:1-441]()

## Eclipse Integration

The Soot Eclipse Plugin integrates Soot's analysis and transformation capabilities with the Eclipse IDE.

### Plugin Architecture

**Eclipse Plugin Architecture**

```mermaid
graph TD
    subgraph "Eclipse Platform"
        EP["Eclipse Plugin System"]
        EUI["Eclipse UI Extensions"]
        EJE["Java Editor"]
        ER["Eclipse Resources"]
    end
    
    subgraph "Soot Eclipse Plugin"
        SP["SootPlugin"]
        CFGEd["CFG Editor"]
        JimEd["Jimple Editor"]
        OptDlg["Options Dialog"]
        SRunner["Soot Runner"]
        AttrH["Attribute Handler"]
    end
    
    subgraph "Soot Framework"
        SM["soot.Main"]
        SO["soot.Options"]
        SJ["soot.jimple"]
        SCFG["soot.toolkits.graph"]
        SA["soot.tagkit"]
    end
    
    EP --> SP
    EUI --> CFGEd
    EUI --> JimEd
    EUI --> OptDlg
    EJE --> AttrH
    ER --> SRunner
    
    SP --> SRunner
    SRunner --> SM
    OptDlg --> SO
    JimEd --> SJ
    CFGEd --> SCFG
    AttrH --> SA
```

Sources: [.project:1-24](), [.classpath:1-68]()

### Installation

The Soot Eclipse Plugin can be installed through Eclipse's update mechanism:

1. In Eclipse, go to **Help → Install New Software**
2. Enter the update site URL: `http://www.sable.mcgill.ca/soot/eclipse/updates/`
3. Select the Soot plugin and follow the installation instructions
4. Restart Eclipse after installation

The plugin is compatible with Eclipse 3.1 and later versions. It works with Java 1.5 or later, which is also required for Soot itself.

Sources: [index.html:92-107](), [eclipse/updates/index.html](), [soot_download.html:118-134]()

### Features

The Soot Eclipse Plugin provides several key capabilities:

| Feature | Description |
|---------|-------------|
| Optimization | Apply Soot's optimizations to class files directly within Eclipse |
| Decompilation | Import and decompile class files using the Dava decompiler |
| Jimple Editing | Edit Jimple code with syntax highlighting |
| Attribute Visualization | View attribute information at both source and IR levels |
| Interactive CFG | Develop and debug analyses with an interactive control flow graph |

### Workflow

**Typical Plugin Usage Workflow**

```mermaid
graph LR
    subgraph "Input"
        JF["Java Source/Class Files"]
    end
    
    subgraph "Actions"
        SC["Configure Soot Options"]
        RS["Run Soot"]
        CJ["Create Jimple"]
        DD["Dava Decompile"]
    end
    
    subgraph "Output Views"
        JV["Jimple View"]
        DV["Decompiled Code"]
        AV["Attribute View"]
        CV["CFG Analysis"]
    end
    
    JF --> SC
    SC --> RS
    JF --> CJ
    JF --> DD
    JF --> RS
    
    RS --> JV
    RS --> AV
    RS --> CV
    CJ --> JV
    DD --> DV
    AV --> JF
```

### Usage

#### Setting Up

After installing the plugin, you need to enable its menus:

1. Select **Window → Customize Perspective**
2. Expand the "Other" option in the tree
3. Click on "Soot" then "OK"

This adds Soot menu items under the Project menu. You should also switch to the Java Perspective by selecting **Window → Open Perspective → Java**.

#### Running Soot

You can run Soot on different targets:

**On Projects**
1. Select any Java file in the project
2. Choose **Project → Soot** and select one of the options:
   - **Create Jimple for Project** - generates Jimple files
   - **Dava Decompile Project** - decompiles class files
   - **Run Soot...** - opens a dialog with all Soot options
   - **Manage Configurations...** - opens a dialog to manage saved configurations

**On Files or Folders**
1. Select the file or folder in the Package Explorer
2. Right-click and select **Soot** followed by the desired action

#### Working with Attributes

Soot can generate code attributes that appear as annotations in the source code. To enable this:

1. Select **Output Options → Output Format → Jimple File**
2. Under **Jimple Annotations Pack**, enable the desired checks
   - Null Pointer Check Options
   - Array Bounds Check Options

After running Soot, markers will appear in the generated Jimple files and original Java source files. Hovering over these markers displays attribute tooltips.

#### Attribute Visualization

The Eclipse plugin supports three ways to visualize Soot attributes:

1. **Text tooltips** - display information when hovering over code
2. **Color highlighting** - highlights code sections with background colors
3. **Pop-up links** - links to other parts of the code

The attribute types are:

| Attribute Type | Class | Description |
|----------------|-------|-------------|
| String Tags | `StringTag` | Shows text information in tooltips |
| Color Tags | `ColorTag` | Highlights code with background colors |
| Link Tags | `LinkTag` | Creates clickable links to other code locations |

#### Interactive CFG

The Control Flow Graph viewer provides interactive features for analysis development:

1. Step through execution paths
2. Visualize flow information
3. Track analysis states

The CFG viewer includes controls for:
- Stepping forward/backward
- Completing method analysis
- Moving to the next method
- Stopping interaction

#### Using Custom Main Classes

For advanced users who extend Soot with custom implementations, the plugin supports running custom Main classes:

1. Put your compiled classes in the Eclipse plugin directory
2. Edit the plugin.xml file to include your classes path
3. In the Soot Options Dialog, specify your custom main class

#### Memory Considerations

For memory-intensive Soot configurations, it may be necessary to increase Eclipse's memory allocation:

```
eclipse -vmargs -Xmx300M
```

This provides more heap space for complex analyses and transformations.

Sources: [eclipse/soot-eclipse-plugin-howto.html:127-130]()

## Development History

The Soot Eclipse Plugin was developed by Jennifer Lhotak and has evolved with Soot over multiple versions. It has gone through several improvements since its initial inclusion in Soot 2.0:

- Version 2.0 (2003): First release of the Eclipse plugin
- Version 2.2.1 (2005): Updated to work with Eclipse 3.x
- Later versions: Improved visual attributes, attribute management, and interactive CFGs

Sources: [CHANGES:227-243](), [credits:80-82]()

---

