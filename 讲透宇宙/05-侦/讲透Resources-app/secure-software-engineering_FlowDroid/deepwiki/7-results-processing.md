<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 7 Results Processing · fetched 2026-11-16 -->

# Results Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlHandler.java](soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlHandler.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/axml/ApkHandler.java](soot-infoflow-android/src/soot/jimple/infoflow/android/axml/ApkHandler.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/resources/ARSCFileParser.java](soot-infoflow-android/src/soot/jimple/infoflow/android/resources/ARSCFileParser.java)
- [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/postProcessor/SummaryPathBuilder.java](soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/postProcessor/SummaryPathBuilder.java)
- [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/JUnitTests.java](soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/JUnitTests.java)
- [soot-infoflow/src/soot/jimple/infoflow/FlowDroidLocalSplitter.java](soot-infoflow/src/soot/jimple/infoflow/FlowDroidLocalSplitter.java)
- [soot-infoflow/src/soot/jimple/infoflow/data/AccessPath.java](soot-infoflow/src/soot/jimple/infoflow/data/AccessPath.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java](soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/ResultSinkInfo.java](soot-infoflow/src/soot/jimple/infoflow/results/ResultSinkInfo.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java](soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java](soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java](soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSinkInfo.java](soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSinkInfo.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSourceInfo.java](soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSourceInfo.java)
- [soot-infoflow/src/soot/jimple/infoflow/results/xml/XmlConstants.java](soot-infoflow/src/soot/jimple/infoflow/results/xml/XmlConstants.java)
- [soot-infoflow/test/soot/jimple/infoflow/test/junit/JUnitTests.java](soot-infoflow/test/soot/jimple/infoflow/test/junit/JUnitTests.java)

</details>



## Purpose and Scope

This document describes how FlowDroid structures, stores, and persists the results of taint analysis. After the analysis engine completes taint propagation and path reconstruction (documented in [Path Building and Results](#2.4)), the detected data flows must be represented in memory and optionally serialized for persistence and reporting. This page covers the result data structures (`InfoflowResults`, `ResultSourceInfo`, `ResultSinkInfo`) and the XML serialization/deserialization mechanism.

For information about how results are initially constructed during path building, see [Path Building and Results](#2.4). For details about the taint propagation that generates these results, see [Data Flow Problems](#2.2).

---

## Result Data Structures

### Overview

FlowDroid represents detected data leaks as source-to-sink connections stored in `InfoflowResults`. Each detected leak consists of:

1. **Sink Information** (`ResultSinkInfo`) - Where sensitive data flows to
2. **Source Information** (`ResultSourceInfo`) - Where the data originated from
3. **Propagation Paths** - The sequence of statements through which the taint traveled

```mermaid
graph TB
    InfoflowResults["InfoflowResults<br/>Main result container"]
    
    ResultSinkInfo["ResultSinkInfo<br/>Sink location + access path"]
    ResultSourceInfo["ResultSourceInfo<br/>Source location + access path + path"]
    
    AbstractResult["AbstractResultSourceSinkInfo<br/>Base class"]
    
    AccessPath["AccessPath<br/>Tainted data representation"]
    Stmt["Stmt<br/>Jimple statement"]
    Definition["ISourceSinkDefinition<br/>Source/sink definition"]
    
    InfoflowResults -->|"contains many"| ResultSinkInfo
    InfoflowResults -->|"contains many"| ResultSourceInfo
    
    ResultSinkInfo -.extends.- AbstractResult
    ResultSourceInfo -.extends.- AbstractResult
    
    AbstractResult -->|has| AccessPath
    AbstractResult -->|has| Stmt
    AbstractResult -->|has| Definition
    
    ResultSourceInfo -->|"path[]"| Stmt
    ResultSourceInfo -->|"pathAPs[]"| AccessPath
```

**Diagram: Result Data Structure Hierarchy**

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java:1-131](), [soot-infoflow/src/soot/jimple/infoflow/results/ResultSinkInfo.java:1-34](), [soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java:1-115]()

### AbstractResultSourceSinkInfo

The base class for both source and sink information. It stores the common elements that both sources and sinks require:

| Field | Type | Description |
|-------|------|-------------|
| `definition` | `ISourceSinkDefinition` | The source/sink definition that matched this statement |
| `accessPath` | `AccessPath` | The tainted access path (e.g., `obj.field1.field2`) |
| `stmt` | `Stmt` | The Jimple statement where the source/sink occurs |
| `userData` | `Object` | Optional user-defined metadata |

**Key Implementation Details:**

- **Split Local Handling**: The constructor calls `replaceSplitLocalsWithOriginals()` to replace `SplittedLocal` instances with their originals, ensuring results reference the original program locals [soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java:49-60]()
- **Equality**: Supports path-agnostic mode via `InfoflowConfiguration.getOneResultPerAccessPath()` which makes equality depend only on access paths, not paths [soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java:81-82]()

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/AbstractResultSourceSinkInfo.java:17-114]()

### ResultSinkInfo

Represents information about a data flow sink - the location where sensitive data is leaked or used inappropriately.

**Structure:**
```java
public class ResultSinkInfo extends AbstractResultSourceSinkInfo {
    // Inherits: definition, accessPath, stmt, userData
}
```

This class has minimal additional functionality beyond the base class. The primary purpose is type safety and clear semantic distinction from sources.

**String Representation:**
The `toString()` method formats the sink as:
```
<statement> on line <line_number>
```

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/ResultSinkInfo.java:1-34]()

### ResultSourceInfo

Represents information about a data flow source, including the complete propagation path from source to sink.

**Additional Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `path` | `Stmt[]` | Sequence of statements in the taint propagation path |
| `pathAPs` | `AccessPath[]` | Access paths at each statement along the path |
| `pathCallSites` | `Stmt[]` | Call site statements for interprocedural flows |
| `pathAgnosticResults` | `boolean` | Whether paths are included in equality comparisons |

**Path Information:**

The path arrays work together to provide a complete picture of how taint propagates:

```mermaid
graph LR
    Source["Source Stmt<br/>path[0]"]
    Stmt1["Intermediate Stmt<br/>path[1]"]
    Stmt2["Intermediate Stmt<br/>path[2]"]
    Sink["Sink Stmt<br/>path[n]"]
    
    AP0["AccessPath<br/>pathAPs[0]"]
    AP1["AccessPath<br/>pathAPs[1]"]
    AP2["AccessPath<br/>pathAPs[2]"]
    APn["AccessPath<br/>pathAPs[n]"]
    
    Source --> Stmt1 --> Stmt2 --> Sink
    Source -.has.- AP0
    Stmt1 -.has.- AP1
    Stmt2 -.has.- AP2
    Sink -.has.- APn
```

**Diagram: Path Structure in ResultSourceInfo**

**Path-Agnostic Mode:**

When `pathAgnosticResults` is `true`, the path information is excluded from `hashCode()` and `equals()` comparisons [soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java:90-97](), [soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java:119-126](). This allows FlowDroid to report only unique source-sink pairs without considering different paths between them.

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/ResultSourceInfo.java:1-131]()

### Usage in Tests

The test infrastructure validates results by checking specific source-sink relationships:

```java
// From JUnitTests
InfoflowResults map = infoflow.getResults();
assertTrue(map.containsSinkMethod(sink));
assertTrue(map.isPathBetweenMethods(sink, sourceDeviceId));
```

Sources: [soot-infoflow/test/soot/jimple/infoflow/test/junit/JUnitTests.java:131-154]()

---

## XML Serialization

FlowDroid provides XML serialization to persist analysis results for later inspection, reporting, or comparison.

### Serialization Architecture

```mermaid
graph LR
    InfoflowResults["InfoflowResults<br/>In-memory results"]
    Serializer["InfoflowResultsSerializer<br/>Writes XML"]
    XMLFile["XML File<br/>results.xml"]
    Reader["InfoflowResultsReader<br/>Reads XML"]
    SerializedResults["SerializedInfoflowResults<br/>Deserialized data"]
    
    InfoflowResults -->|serialize| Serializer
    Serializer -->|write| XMLFile
    XMLFile -->|read| Reader
    Reader -->|parse| SerializedResults
    
    SerializedSinkInfo -.contained in.- SerializedResults
    SerializedSourceInfo -.contained in.- SerializedResults
```

**Diagram: XML Serialization Flow**

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:1-350](), [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java:1-240]()

### InfoflowResultsSerializer

The serializer converts `InfoflowResults` to XML format.

**Key Components:**

| Component | Description |
|-----------|-------------|
| File Format Version | `FILE_FORMAT_VERSION = 102` - versioning for backward compatibility |
| Configuration | Uses `InfoflowConfiguration` to determine what to serialize |
| ICFG Reference | Optional `IInfoflowCFG` for extracting method signatures |

**Serialization Process:**

```mermaid
stateDiagram-v2
    [*] --> WriteRoot
    WriteRoot --> WriteResults : results not empty
    WriteRoot --> WritePerformance : has performance data
    WriteResults --> WriteSink : for each sink
    WriteSink --> WriteAccessPath
    WriteAccessPath --> WriteFields : has fields
    WriteFields --> WriteSink : done
    WriteSink --> WriteSources
    WriteSources --> WriteSource : for each source
    WriteSource --> WriteSourceAP
    WriteSourceAP --> WritePath : serializeTaintPath=true
    WritePath --> WritePathElement : for each stmt
    WritePathElement --> WritePathAP
    WritePathAP --> WritePath : next element
    WritePath --> WriteSource : done
    WriteSource --> WriteSources : next source
    WriteSources --> WriteResults : done
    WritePerformance --> WriteEntry : for each metric
    WriteEntry --> WritePerformance : next
    WritePerformance --> [*]
    WriteResults --> WritePerformance
```

**Diagram: Serialization State Machine**

**Key Methods:**

1. **`serialize(InfoflowResults, String)`** - Main entry point [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:69-99]()
   - Opens file output stream
   - Creates XML stream writer
   - Writes root element with format version and termination state
   - Delegates to helper methods

2. **`writeDataFlows(InfoflowResults, XMLStreamWriter)`** - Writes all detected flows [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:176-190]()
   - Iterates through all sinks in results
   - Writes each sink with `writeSinkInfo()`
   - Writes all sources for that sink with `writeSourceInfo()`

3. **`writeSourceInfo(ResultSourceInfo, XMLStreamWriter)`** - Writes source details [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:199-246]()
   - Writes statement, line number, method signature
   - Writes category from source definition
   - Writes access path with `writeAccessPath()`
   - Optionally writes taint propagation path

4. **`writeAccessPath(AccessPath, XMLStreamWriter)`** - Writes access path structure [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:312-336]()
   - Writes base value and type
   - Writes `taintSubFields` flag
   - Iterates through field fragments

**XML Output Example:**

```xml
<DataFlowResults FileFormatVersion="102" TerminationState="Success">
  <Results>
    <Result>
      <Sink Statement="..." Method="..." LineNumber="42">
        <AccessPath Value="r0" Type="java.lang.String" TaintSubFields="false"/>
      </Sink>
      <Sources>
        <Source Statement="..." Method="..." Category="PHONE">
          <AccessPath Value="r1" Type="java.lang.String" TaintSubFields="false">
            <Fields>
              <Field Value="field1" Type="int"/>
            </Fields>
          </AccessPath>
          <TaintPath>
            <PathElement Statement="..." Method="...">
              <AccessPath Value="r2" Type="..."/>
            </PathElement>
          </TaintPath>
        </Source>
      </Sources>
    </Result>
  </Results>
  <PerformanceData>
    <PerformanceEntry Name="TaintPropagationSeconds" Value="15"/>
    <PerformanceEntry Name="PathReconstructionSeconds" Value="3"/>
  </PerformanceData>
</DataFlowResults>
```

**Configuration Options:**

- **`serializeTaintPath`** - Controls whether propagation paths are included [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:34](), [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:345-347]()
- **Line Numbers** - Enabled via `config.getEnableLineNumbers()` [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:202-204]()

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:1-350]()

### InfoflowResultsReader

The reader parses XML files back into data structures.

**Parsing Approach:**

Uses a state machine with a stack to track the current parsing context:

```mermaid
graph TD
    State["State Enum"]
    
    Init["init"]
    DataFlowResults["dataFlowResults"]
    Results["results"]
    Result["result"]
    Sink["sink"]
    Sources["sources"]
    Source["source"]
    TaintPath["taintPath"]
    PathElement["pathElement"]
    AccessPath["accessPath"]
    Fields["fields"]
    Field["field"]
    PerformanceData["performanceData"]
    PerformanceEntry["performanceEntry"]
    
    State --> Init
    State --> DataFlowResults
    State --> Results
    State --> Result
    State --> Sink
    State --> Sources
    State --> Source
    State --> TaintPath
    State --> PathElement
    State --> AccessPath
    State --> Fields
    State --> Field
    State --> PerformanceData
    State --> PerformanceEntry
```

**Diagram: Reader State Enumeration**

**Key Methods:**

1. **`readResults(String)`** - Main entry point [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java:37-209]()
   - Opens XML input stream
   - Creates XML stream reader with security settings (external entities disabled)
   - Maintains state stack for parsing context
   - Accumulates data as elements are encountered

2. **State Machine Logic** [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java:64-202]():
   - Pushes states onto stack when entering elements
   - Pops states when exiting elements
   - Validates state transitions
   - Builds data structures at appropriate boundaries

**Parsing States:**

| State | Triggered By | Action |
|-------|-------------|---------|
| `dataFlowResults` | `<DataFlowResults>` | Load file format version |
| `results` | `<Results>` | Prepare to collect results |
| `result` | `<Result>` | Start new source-sink pair |
| `sink` | `<Sink>` | Read sink statement, method |
| `accessPath` | `<AccessPath>` | Read AP value, type, flags |
| `fields` | `<Fields>` | Prepare to read field sequence |
| `field` | `<Field>` | Add field to AP |
| `sources` | `<Sources>` | Prepare to read sources |
| `source` | `<Source>` | Read source statement, method |
| `taintPath` | `<TaintPath>` | Clear path element list |
| `pathElement` | `<PathElement>` | Read path stmt, create element |
| `performanceData` | `<PerformanceData>` | Create performance data object |
| `performanceEntry` | `<PerformanceEntry>` | Parse metric name/value |

**Output Data Structures:**

The reader produces `SerializedInfoflowResults` containing:
- `SerializedSourceInfo` - Deserialized source information
- `SerializedSinkInfo` - Deserialized sink information  
- `SerializedAccessPath` - Access path without Soot object references
- `SerializedPathElement` - Path element without Soot object references

These serialized versions use strings instead of Soot objects (`Stmt`, `SootField`, etc.) since the Soot scene may not be initialized during deserialization.

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java:1-240](), [soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSourceInfo.java:1-87](), [soot-infoflow/src/soot/jimple/infoflow/results/xml/SerializedSinkInfo.java:1-29]()

### XmlConstants

Centralized constants for XML element and attribute names ensure consistency between serialization and deserialization.

**Tag Names:**

| Constant | XML Tag |
|----------|---------|
| `root` | `DataFlowResults` |
| `results` | `Results` |
| `result` | `Result` |
| `sink` | `Sink` |
| `source` | `Source` |
| `accessPath` | `AccessPath` |
| `fields` | `Fields` |
| `field` | `Field` |
| `taintPath` | `TaintPath` |
| `pathElement` | `PathElement` |
| `performanceData` | `PerformanceData` |
| `performanceEntry` | `PerformanceEntry` |

**Attribute Names:**

| Constant | XML Attribute |
|----------|---------------|
| `fileFormatVersion` | `FileFormatVersion` |
| `terminationState` | `TerminationState` |
| `statement` | `Statement` |
| `method` | `Method` |
| `value` | `Value` |
| `type` | `Type` |
| `taintSubFields` | `TaintSubFields` |
| `category` | `Category` |

**Performance Metric Names:**

| Constant | Metric |
|----------|--------|
| `PERF_CALLGRAPH_SECONDS` | `CallgraphConstructionSeconds` |
| `PERF_TAINT_PROPAGATION_SECONDS` | `TaintPropagationSeconds` |
| `PERF_PATH_RECONSTRUCTION_SECONDS` | `PathReconstructionSeconds` |
| `PERF_TOTAL_RUNTIME_SECONDS` | `TotalRuntimeSeconds` |
| `PERF_MAX_MEMORY_CONSUMPTION` | `MaxMemoryConsumption` |
| `PERF_SOURCE_COUNT` | `SourceCount` |
| `PERF_SINK_COUNT` | `SinkCount` |

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/xml/XmlConstants.java:1-73]()

### Integration with Analysis Pipeline

```mermaid
graph TB
    subgraph "Analysis Phase"
        IFDS["IFDS Solver<br/>Taint propagation"]
        PathBuilder["ContextSensitivePathBuilder<br/>Path reconstruction"]
        InfoflowResults["InfoflowResults<br/>In-memory results"]
    end
    
    subgraph "Persistence Phase"
        Serializer["InfoflowResultsSerializer"]
        XMLFile["results.xml"]
    end
    
    subgraph "Later Analysis"
        Reader["InfoflowResultsReader"]
        SerializedResults["SerializedInfoflowResults"]
        Reporter["Report Generator"]
    end
    
    IFDS --> PathBuilder
    PathBuilder --> InfoflowResults
    InfoflowResults --> Serializer
    Serializer --> XMLFile
    
    XMLFile --> Reader
    Reader --> SerializedResults
    SerializedResults --> Reporter
```

**Diagram: Results Processing in Analysis Pipeline**

The results processing occurs in two distinct phases:

1. **Analysis Phase**: Results are built in memory during taint analysis and path reconstruction
2. **Persistence Phase**: Results are optionally serialized to XML for later use

This separation allows:
- **Fast in-memory processing** during analysis
- **Persistent storage** for audit trails and reporting
- **Independent analysis** of results without re-running FlowDroid
- **Comparison** of results across different runs or configurations

Sources: [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsSerializer.java:1-350](), [soot-infoflow/src/soot/jimple/infoflow/results/xml/InfoflowResultsReader.java:1-240]()

---

