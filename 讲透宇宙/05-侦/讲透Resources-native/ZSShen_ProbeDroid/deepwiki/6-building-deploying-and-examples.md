<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 6 Building, Deploying and Examples · fetched 2026-11-16 -->

# Building, Deploying and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto.py](auto.py)
- [engine/jni/Android.mk](engine/jni/Android.mk)

</details>



## Purpose and Scope
This page provides a high-level overview of the build, compilation, and deployment workflow for ProbeDroid, alongside summaries of bundled instrumentation tools, target sample applications, and documentation assets. ProbeDroid relies on a combination of Android NDK (`ndk-build`), Ant, and orchestration scripts (`auto.py`) to build native binaries, the core instrumentation engine (`libProbeDroid.so`), and analysis JARs.

For detailed technical breakdowns, see the respective child pages:
- [Build System and auto.py](#6.1)
- [Example Instrument Tools](#6.2)
- [Sample Target Applications](#6.3)
- [Documentation Assets](#6.4)

---

## Build and Deployment Architecture

The build and deployment workflow is automated via Python orchestration scripts that drive `ndk-build`, Ant, and `adb` device migration [`auto.py:22-144](). The system compiles the native launcher, the native engine (`libProbeDroid.so`), and the instrumentation API JAR before pushing them to designated target directories on the device [`auto.py:60-144]().

```mermaid
graph TD
    subgraph "Build Phase"
        A[auto.py:main] -->|"--install"| B[compile_engine]
        B --> C["ndk-build (launcher/jni)"]
        B --> D["ndk-build (engine/jni)"]
        B --> E["ant compile & build-jar (engine)"]
    end
    subgraph "Deploy Phase"
        A -->|"--deploy"| F[deploy_engine_and_tool]
        F --> G["adb push launcher"]
        F --> H["adb push libProbeDroid.so"]
        F --> I["adb push tools/*.apk"]
    end
```
*Sources: `auto.py:22-144](), `engine/jni/Android.mk:1-57]()*

For detailed instructions on configuration variables, Android.mk/Application.mk setups, and `auto.py` command-line options, see [Build System and auto.py](#6.1).

---

## Example Instrument Tools

ProbeDroid includes sample instrumentation tools under the `tools/` directory that demonstrate how to utilize the `org.probedroid` API to intercept runtime behaviors. Key examples include:
- **StringInspector**: Hooks `StringBuilder` and `StringBuffer` `.toString()` methods to inspect dynamic string manipulations.
- **ComponentInspector**: Intercepts Android Activity and Service startup sequences to log component lifecycles.

```mermaid
graph TD
    subgraph "Instrument Tools Layer"
    J[ToolsRoot] --> K[StringInspector]
    J --> L[ComponentInspector]
    K --> M[BuildGradlePackaging]
    L --> M
    end
```
*Sources: `auto.py:130-143]()*

For full source code layouts, build configurations, and API usage patterns, see [Example Instrument Tools](#6.2).

---

## Sample Target Applications

To evaluate and test instrumentation packages, ProbeDroid provides sample target applications under the `app/` directory. These applications expose various Android components—such as broadcast receivers, phone call handlers, and SMS handlers—which serve as predictable event sources during analysis.
- `app/broadcast`: Broadcast receiver trigger scenarios.
- `app/phonecall`: Telephony event and call state monitoring targets.
- `app/sms`: SMS message receipt and handling targets.

For manifests, activity definitions, receiver layouts, and integration test instructions, see [Sample Target Applications](#6.3).

---

## Documentation Assets

The repository contains visualization diagrams, architectural flowcharts, and demo execution screenshots under the `res/` directory. These assets illustrate concepts such as overall system architecture, gadget deployment lifecycles, and instrumentation outputs on real-world targets like Google Maps and KKTix.

For a complete index of diagrams, screenshot files, and their README references, see [Documentation Assets](#6.4).

---

