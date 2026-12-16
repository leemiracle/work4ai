<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/dex-oracle · page 4 Device Execution Subsystem · fetched 2026-11-16 -->

# Device Execution Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/src/main/java/org/cf/oracle/ClassNameUtils.java](driver/src/main/java/org/cf/oracle/ClassNameUtils.java)
- [driver/src/main/java/org/cf/oracle/Driver.java](driver/src/main/java/org/cf/oracle/Driver.java)
- [lib/dex-oracle/driver.rb](lib/dex-oracle/driver.rb)

</details>



## Purpose and Scope

The Device Execution Subsystem is responsible for bridging static analysis and live-device execution. It packages target DEX bytecode alongside a specialized Java driver (`org.cf.oracle.Driver`), pushes the resulting bundle to a connected Android device or emulator via ADB, and executes methods inside the Dalvik/ART runtime using `app_process`. This page provides a high-level overview of the execution pipeline, split into component-specific child pages.

---

## Architecture Overview

The subsystem coordinates between the Ruby host environment (`Driver`) and the Java payload executed on the Android device (`org.cf.oracle.Driver`). 

```mermaid
graph TD
  RubyDriver["Driver#run"] -->|install od.zip| Device["Android Device"]
  RubyDriver -->|push od-targets.json| Device
  Device -->|app_process| AppProcess["app_process"]
  AppProcess -->|executes| JavaDriver["org.cf.oracle.Driver#main"]
  JavaDriver -->|Method.invoke| Reflection["Method#invoke"]
  Reflection -->|Gson JSON| Output["od-output.json"]
  Output -->|adb pull| RubyDriver
```
*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

---

## Sub-Topics and Child Pages

### 4.1 Ruby Driver (ADB Orchestration)

The Ruby `Driver` class manages communication with the target Android device via ADB commands [lib/dex-oracle/driver.rb:9-38](). It discovers writable device directories (such as `/data/local` or `/data/local/tmp`) [lib/dex-oracle/driver.rb:134-147](), merges the target DEX file with the driver DEX into a single `od.zip` archive using `dx` [lib/dex-oracle/driver.rb:40-68](), and executes methods or batch targets using `app_process` [lib/dex-oracle/driver.rb:70-107](). It also includes robust error handling, retries for segmentation faults [lib/dex-oracle/driver.rb:74-87,94-105](), and output caching.

For details, see [Ruby Driver (ADB Orchestration)](#4.1).

*Sources: `lib/dex-oracle/driver.rb`*

### 4.2 Java Driver (`org.cf.oracle`)

The Java driver component runs inside the Android runtime via `app_process` [driver/src/main/java/org/cf/oracle/Driver.java:94-155](). Its main entry point, `org.cf.oracle.Driver.main`, initializes environment spoofing [driver/src/main/java/org/cf/oracle/Driver.java:101-105](), parses execution targets [driver/src/main/java/org/cf/oracle/Driver.java:107-112](), and reflects upon target methods using `invokeMethod` [driver/src/main/java/org/cf/oracle/Driver.java:68-87](). It serializes return values via Gson with custom type adapters handled by `ClassNameUtils` [driver/src/main/java/org/cf/oracle/Driver.java:34-48,46-48](), writing results to `od-output.json` or exceptions to `od-exception.txt` [driver/src/main/java/org/cf/oracle/Driver.java:28-31,147-151]().

For details, see [Java Driver (org.cf.oracle)](#4.2).

*Sources: `driver/src/main/java/org/cf/oracle/Driver.java`, `driver/src/main/java/org/cf/oracle/ClassNameUtils.java`*

### 4.3 Invocation Targets & Batch Protocol

To optimize performance and minimize ADB overhead, `dex-oracle` supports batched execution of method targets. The Ruby `Driver` serializes method invocations—including class names, method signatures, and arguments—into a target format identified by SHA-256 hashes (`make_target`) [lib/dex-oracle/driver.rb:109-120](). These batches are transferred to the device via `od-targets.json` [lib/dex-oracle/driver.rb:124-132](), parsed on the device by `TargetParser`, and executed iteratively before returning a consolidated mapping of execution statuses and outputs [lib/dex-oracle/driver.rb:149-160]().

For details, see [Invocation Targets & Batch Protocol](#4.3).

*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

### 4.4 Building the Driver DEX

The `driver/` directory contains a Gradle project responsible for compiling the Java driver sources into bytecode suitable for Android runtimes [driver/src/main/java/org/cf/oracle/Driver.java:1-156](). Build automation scripts and resource resolution helpers bundle the resulting `driver.dex` and dependency tools like `dx.jar` into the gem's resource path (`res/driver.dex`, `res/dx.jar`) so they are readily available during runtime installation [lib/dex-oracle/driver.rb:40-68]().

For details, see [Building the Driver DEX](#4.4).

*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

---

## Component Integration Diagram

```mermaid
graph TD
  subgraph RubyHost["Ruby Orchestration Layer"]
    DriverClass["Driver"]
    ResourcesModule["Resources"]
  end

  subgraph DeviceTransport["ADB Transport & Storage"]
    DriverDir["/data/local/od.zip"]
    TargetsJson["/data/local/od-targets.json"]
    OutputJson["/data/local/od-output.json"]
  end

  subgraph JavaPayload["Java Execution Layer"]
    MainClass["org.cf.oracle.Driver"]
    Parser["org.cf.oracle.options.TargetParser"]
    NameUtils["org.cf.oracle.ClassNameUtils"]
  end

  DriverClass -->|install| ResourcesModule
  ResourcesModule -->|pushes zip| DriverDir
  DriverClass -->|push batch| TargetsJson
  TargetsJson -->|read by| Parser
  MainClass -->|invokes| Parser
  MainClass -->|uses| NameUtils
  MainClass -->|writes| OutputJson
  OutputJson -->|pull batch| DriverClass
```
*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`, `driver/src/main/java/org/cf/oracle/ClassNameUtils.java`*

---

