<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 5 Testing and Verification Strategy · fetched 2026-11-16 -->

# Testing and Verification Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java](src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java)
- [src/test/java/com/example/jadxmcpserver/README.md](src/test/java/com/example/jadxmcpserver/README.md)
- [src/test/java/com/example/jadxmcpserver/TestSuite.java](src/test/java/com/example/jadxmcpserver/TestSuite.java)

</details>



The testing and verification architecture of `jadx-mcp-server` ensures both functional correctness and analytical fidelity when processing Android APK static analysis payloads. The framework bridges deterministic unit and suite assertions with executable measurement probes that monitor analyzer warmth, state caching, and documentation claims.

For details on running the test harness via Maven or shell scripts, consult `[src/test/java/com/example/jadxmcpserver/README.md:1-103]()`.

```mermaid
graph TD
    A["TestSuite"] --> B["CoreFunctionalityTest"]
    A --> C["ApiFunctionalityTest"]
    A --> D["CliFunctionalityTest"]
    A --> E["BackwardCompatibilityTest"]
    B --> F["JadxAnalyzerCore"]
    C --> G["JadxApkAnalyzerAPI"]
    D --> H["JadxApkAnalyzerCLI"]
    E --> I["JadxApkAnalyzer"]

    sub5.1["For details, see 5.1 Functional and Suite Tests"]
```
Sources: `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]`, `[src/test/java/com/example/jadxmcpserver/README.md:1-12]`

---

## 5.1 Functional and Suite Tests

The core validation suite is organized around distinct architectural layers of the Java daemon, verifying everything from low-level JADX graph manipulation up to REST controllers and interactive command-line interfaces. Test execution is centrally managed by `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]()`, which coordinates `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-110]()`, `[src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:1-127]`, and legacy wrappers.

For detailed breakdown of test modes (`core`, `api`, `cli`, `compat`, `all`), assertions, and suite configurations, see [Functional and Suite Tests](#5.1).

Sources: `[src/test/java/com/example/jadxmcpserver/TestSuite.java:1-149]`, `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:1-110]`, `[src/test/java/com/example/jadxmcpserver/ApiFunctionalityTest.java:1-127]`

---

## 5.2 Stability and Reproducibility Probes

Beyond functional assertions, the verification strategy incorporates measurement probes to evaluate analyzer stability across warm versus cold cache states. These probes measure deep reload behavior, index compaction consistency, name resolution stability (`makeAliasRawFullName`), and dex tree structural stability under repeated queries.

For details on warmth-sensitive assertions and metric tracking, see [Stability and Reproducibility Probes](#5.2).

```mermaid
graph TD
    W["ColdStartProbe"] --> X["JadxAnalyzerCoreLoad"]
    X --> Y["WarmStateCache"]
    Y --> Z["DeepReloadVerification"]
    
    sub5.2["For details, see 5.2 Stability and Reproducibility Probes"]
```
Sources: `[src/test/java/com/example/jadxmcpserver/CoreFunctionalityTest.java:18-28]`, `[src/test/java/com/example/jadxmcpserver/README.md:54-67]`

---

## 5.3 Documentation Claim and Figure Verification

To prevent drift between code capabilities and user-facing documentation, the repository employs automated verification mechanisms (`ToolDocstringTest`, `DocClaims`, and `CheckedFigures`). These components parse tool docstrings against implementation boundaries defined in `tool-docstring-claims.md`, keeping performance numbers, result limits, and supported parameters honest.

For details on docstring claim contracts and validation scripts, see [Documentation Claim and Figure Verification](#5.3).

Sources: `[src/test/java/com/example/jadxmcpserver/README.md:1-103]`

---

