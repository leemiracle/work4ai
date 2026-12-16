<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Actions and Remedial Actions · fetched 2026-11-22 -->

# Actions and Remedial Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [action-api/pom.xml](action-api/pom.xml)
- [action-ial/action-ial-dsl-spi/pom.xml](action-ial/action-ial-dsl-spi/pom.xml)
- [action-ial/action-ial-dsl/pom.xml](action-ial/action-ial-dsl/pom.xml)
- [action-ial/action-ial-simulator/pom.xml](action-ial/action-ial-simulator/pom.xml)
- [action-ial/action-ial-simulator/src/main/java/com/powsybl/action/ial/simulator/tools/AbstractSecurityAnalysisResultBuilder.java](action-ial/action-ial-simulator/src/main/java/com/powsybl/action/ial/simulator/tools/AbstractSecurityAnalysisResultBuilder.java)
- [action-ial/action-ial-util/pom.xml](action-ial/action-ial-util/pom.xml)
- [action-ial/pom.xml](action-ial/pom.xml)
- [ampl-converter/pom.xml](ampl-converter/pom.xml)
- [ampl-executor/pom.xml](ampl-executor/pom.xml)
- [cgmes/cgmes-completion/pom.xml](cgmes/cgmes-completion/pom.xml)
- [cgmes/cgmes-conformity/pom.xml](cgmes/cgmes-conformity/pom.xml)
- [docs/simulation/security/index.md](docs/simulation/security/index.md)
- [docs/simulation/security/two-pass-security-analysis.md](docs/simulation/security/two-pass-security-analysis.md)
- [dynamic-security-analysis/src/test/java/com/powsybl/security/dynamic/distributed/DynamicSecurityAnalysisExecutionHandlersTest.java](dynamic-security-analysis/src/test/java/com/powsybl/security/dynamic/distributed/DynamicSecurityAnalysisExecutionHandlersTest.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java)
- [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java](iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java)
- [iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl-with-branches.txt](iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl-with-branches.txt)
- [iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl.txt](iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl.txt)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/SecurityAnalysisResult.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/SecurityAnalysisResult.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/SecurityAnalysisResultBuilder.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/SecurityAnalysisResultBuilder.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/ChangedPhaseTapChangerSerializerUtil.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/ChangedPhaseTapChangerSerializerUtil.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PostContingencyResultDeserializer.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PostContingencyResultDeserializer.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PostContingencyResultSerializer.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PostContingencyResultSerializer.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PreContingencyResultDeserializer.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PreContingencyResultDeserializer.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PreContingencyResultSerializer.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/json/PreContingencyResultSerializer.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/results/AbstractContingencyResult.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/results/AbstractContingencyResult.java)

</details>



## Purpose and scope

This page covers the action model used by security-analysis operator strategies and the legacy `action-ial` module family. It distinguishes the documented remedial-action concepts from the implementation details that can be confirmed from the available project files: the supplied sources identify the `action-api` artifact and the legacy DSL, simulator, and utility modules, but do not include the action model classes, their JSON serializers, or the implementations of those legacy modules. Accordingly, this page describes their verified module boundaries and documented behavior without inferring unprovided class or JSON details. [action-api/pom.xml:15-23](); [action-ial/action-ial-simulator/pom.xml:15-23](); [action-ial/action-ial-dsl-spi/pom.xml:15-23]()

Sources: `action-api/pom.xml`, `action-ial/action-ial-simulator/pom.xml`, `action-ial/action-ial-dsl-spi/pom.xml`

## Operator strategies and remedial actions

An operator strategy groups a condition with a list of remedial actions. Its contingency context determines whether the strategy applies only before contingencies, to one specified contingency, to every contingency, or to both pre- and post-contingency states. [docs/simulation/security/index.md:63-73]()

The documented action catalog includes changes to loads and boundary-line load parts; switch and terminal connection state; phase- and ratio-tap positions and regulation; shunt-compensator sections; generator set points and regulation; static-var-compensator mode and set point; HVDC emulation or set-point operation; and area interchange targets. `PercentChangeLoadAction` supports setting load active/reactive power or specifying changes by value or percentage. [docs/simulation/security/index.md:75-95]()

| Action | Documented effect |
|---|---|
| `LoadAction` | Changes relative or absolute `P0` and/or `Q0` of a load. [docs/simulation/security/index.md:78-82]() |
| `BoundaryLineAction` | Changes relative or absolute `P0` and/or `Q0` of the load part of a boundary line. [docs/simulation/security/index.md:82-84]() |
| `SwitchAction` | Opens or closes a switch. [docs/simulation/security/index.md:84-85]() |
| `TerminalsConnectionAction` | Opens or closes a terminal. [docs/simulation/security/index.md:85-86]() |
| `PhaseTapChangerTapPositionAction` | Changes a phase tap changer’s tap position. [docs/simulation/security/index.md:86-87]() |
| `RatioTapChangerTapPositionAction` | Changes a ratio tap changer’s tap position. [docs/simulation/security/index.md:87-88]() |
| `PercentChangeLoadAction` | Changes load active and/or reactive power by setting values or specifying value/percentage changes. [docs/simulation/security/index.md:88-89]() |
| `ShuntCompensatorPositionAction` | Changes a shunt compensator’s section. [docs/simulation/security/index.md:89-90]() |
| `PhaseTapChangerRegulationAction` | Changes phase tap changer regulation status. [docs/simulation/security/index.md:90-91]() |
| `RatioTapChangerRegulationAction` | Changes ratio tap changer regulation status. [docs/simulation/security/index.md:90-92]() |
| `GeneratorAction` | Changes generator `targetP`, `targetQ`, regulation status, and `targetV`. [docs/simulation/security/index.md:91-93]() |
| `StaticVarCompensatorAction` | Changes static-var-compensator regulation mode and associated set point. [docs/simulation/security/index.md:92-94]() |
| `HvdcAction` | Enables/disables AC emulation and can change its `P0`/droop, or change active-power set point and converter mode in set-point operation. [docs/simulation/security/index.md:93-95]() |
| `AreaInterchangeTargetAction` | Sets a new area interchange target in MW. [docs/simulation/security/index.md:94-95]() |

The security-analysis documentation describes remedial actions as actions applied when limit violations occur. It distinguishes preventive and curative actions, though the supplied excerpt does not include the complete definitions of those categories. [docs/simulation/security/index.md:75-99]()

Sources: `docs/simulation/security/index.md`

## Strategy and action flow

The security-analysis documentation places actions within an operator strategy: the strategy has a condition and an action list, and its contingency context selects the state or states where that strategy is applicable. Security analysis can assess the base case and post-contingency states, with or without remedial actions, and can monitor pre-contingency, post-contingency, and post-remedial-action states. [docs/simulation/security/index.md:12-14](); [docs/simulation/security/index.md:63-78]()

**Diagram: Strategy concepts mapped to documented code-facing names**

Sources: `docs/simulation/security/index.md:63-78`

```mermaid
flowchart LR
    Network["Network"] --> SecurityAnalysis["Security analysis"]
    ContingencyContext["Contingency context"]
    ContingencyContext --> NONE["NONE"]
    ContingencyContext --> SPECIFIC["SPECIFIC"]
    ContingencyContext --> ONLY_CONTINGENCIES["ONLY_CONTINGENCIES"]
    ContingencyContext --> ALL["ALL"]
    OperatorStrategy["Operator strategy"]
    Condition["Condition"]
    RemedialActions["Remedial actions"]
    OperatorStrategy --> Condition
    OperatorStrategy --> RemedialActions
    ContingencyContext --> OperatorStrategy
    SecurityAnalysis --> PreContingencyState["Pre-contingency state"]
    SecurityAnalysis --> PostContingencyState["Post-contingency state"]
    RemedialActions --> PostRemedialActionState["Post-remedial-action state"]
```

Sources: `docs/simulation/security/index.md:12-14`, `docs/simulation/security/index.md:63-78`

The action names in the documentation are the most precise available bridge from operator terminology to searchable implementation symbols. The supplied files do not show their class definitions or application methods, so the diagram below represents the documented concepts and does not assert a particular Java call graph. [docs/simulation/security/index.md:78-95]()

**Diagram: Remedial-action concepts mapped to documented action symbols**

Sources: `docs/simulation/security/index.md:78-95`

```mermaid
flowchart TD
    OperatorStrategy["Operator strategy"]
    RemedialActions["Remedial actions"]
    OperatorStrategy --> RemedialActions
    RemedialActions --> LoadActions["LoadAction / PercentChangeLoadAction"]
    RemedialActions --> BoundaryLineAction["BoundaryLineAction"]
    RemedialActions --> ConnectionActions["SwitchAction / TerminalsConnectionAction"]
    RemedialActions --> TapChangerActions["PhaseTapChangerTapPositionAction / RatioTapChangerTapPositionAction"]
    RemedialActions --> TapRegulationActions["PhaseTapChangerRegulationAction / RatioTapChangerRegulationAction"]
    RemedialActions --> ShuntAction["ShuntCompensatorPositionAction"]
    RemedialActions --> GeneratorAction["GeneratorAction"]
    RemedialActions --> SvcAction["StaticVarCompensatorAction"]
    RemedialActions --> HvdcAction["HvdcAction"]
    RemedialActions --> AreaAction["AreaInterchangeTargetAction"]
```

Sources: `docs/simulation/security/index.md:63-95`

## `action-api`: module boundary and JSON scope

The Maven artifact is `powsybl-action-api`, named `Action`, with the description “Powsybl action API.” Its compile dependencies include `powsybl-iidm-api` and `powsybl-iidm-modification`, which establishes the module’s declared dependency boundary but does not, by itself, specify how individual actions are represented or applied. [action-api/pom.xml:21-23](); [action-api/pom.xml:45-56]()

The POM enables the Groovy Maven plugin and declares the Java module name `com.powsybl.action`. The supplied `action-api` file does not identify action interfaces, concrete action classes, JSON schema, serializers, or deserializers. Those details therefore cannot be documented reliably from the available material. [action-api/pom.xml:25-43]()

| Concern | What the supplied source confirms |
|---|---|
| Maven artifact | `powsybl-action-api`. [action-api/pom.xml:21-23]() |
| Java module name | `com.powsybl.action`. [action-api/pom.xml:25-36]() |
| Declared IIDM dependencies | `powsybl-iidm-api` and `powsybl-iidm-modification`. [action-api/pom.xml:45-56]() |
| Action model class hierarchy | Not shown in the supplied sources. |
| Action JSON format and serialization classes | Not shown in the supplied sources. |

Sources: `action-api/pom.xml`

## Legacy `action-ial` modules

The supplied Maven descriptors identify the legacy module family as `powsybl-action-ial` and show three relevant component boundaries:

| Module | Verified role and dependency evidence |
|---|---|
| `action-ial-dsl-spi` | Named “Action DSL SPI” and described as interfaces to extend the DSL. It depends on Groovy and `powsybl-contingency-api`. [action-ial/action-ial-dsl-spi/pom.xml:21-23](); [action-ial/action-ial-dsl-spi/pom.xml:41-52]() |
| `action-ial-simulator` | Named “Action simulator” and described as a tool to run simulations with preventive or curative actions. It depends on `powsybl-action-ial-dsl`, computation, contingency, IIDM, IIDM serialization, load-flow API, security-analysis API, and tools. [action-ial/action-ial-simulator/pom.xml:21-23](); [action-ial/action-ial-simulator/pom.xml:41-94]() |
| `action-ial-util` | Its POM is listed among additional files, but its contents are not supplied; its specific classes and responsibilities are not established here. |

The simulator’s dependencies show its integration boundary: it includes the DSL, computation infrastructure, IIDM and serialization, load flow, and security analysis. These declarations establish dependencies, not the simulator’s internal execution sequence or the behavior of individual classes. [action-ial/action-ial-simulator/pom.xml:41-94]()

The DSL SPI’s dependency on `powsybl-contingency-api` and Groovy is consistent with an extensible Groovy DSL associated with contingency workflows. The supplied POM does not expose the SPI interfaces, extension-loading mechanism, or DSL syntax. [action-ial/action-ial-dsl-spi/pom.xml:21-23](); [action-ial/action-ial-dsl-spi/pom.xml:41-52]()

Sources: `action-ial/action-ial-dsl-spi/pom.xml`, `action-ial/action-ial-simulator/pom.xml`

## Legacy module relationships

The diagram maps the module names and declared dependencies to their project roles. Arrows indicate POM dependency declarations only; they should not be read as runtime call edges. [action-ial/action-ial-dsl-spi/pom.xml:41-52](); [action-ial/action-ial-simulator/pom.xml:41-94]()

**Diagram: `action-ial` module dependency boundary**

Sources: `action-ial/action-ial-dsl-spi/pom.xml:21-23`, `action-ial/action-ial-dsl-spi/pom.xml:41-52`, `action-ial/action-ial-simulator/pom.xml:21-23`, `action-ial/action-ial-simulator/pom.xml:41-94`

```mermaid
flowchart LR
    ActionDslSpi["action-ial-dsl-spi"]
    Groovy["org.apache.groovy:groovy"]
    ContingencyApi["powsybl-contingency-api"]
    ActionSimulator["action-ial-simulator"]
    ActionDsl["powsybl-action-ial-dsl"]
    Computation["powsybl-computation"]
    IidmApi["powsybl-iidm-api"]
    IidmSerde["powsybl-iidm-serde"]
    LoadFlowApi["powsybl-loadflow-api"]
    SecurityAnalysisApi["powsybl-security-analysis-api"]
    Tools["powsybl-tools"]
    ActionDslSpi --> Groovy
    ActionDslSpi --> ContingencyApi
    ActionSimulator --> ActionDsl
    ActionSimulator --> Computation
    ActionSimulator --> ContingencyApi
    ActionSimulator --> IidmApi
    ActionSimulator --> IidmSerde
    ActionSimulator --> LoadFlowApi
    ActionSimulator --> SecurityAnalysisApi
    ActionSimulator --> Tools
```

Sources: `action-ial/action-ial-dsl-spi/pom.xml:41-52`, `action-ial/action-ial-simulator/pom.xml:41-94`

## Related security-analysis context

Security analysis detects violations on the base case and after contingencies; the documented remedial-action workflow adds action application to those states. The available description names current, active-power, apparent-power, voltage, and voltage-angle violations, but this page does not attempt to specify how action selection is triggered internally. [docs/simulation/security/index.md:12-26]()

The legacy simulator module declares dependencies on both `powsybl-security-analysis-api` and `powsybl-loadflow-api`, as well as computation, IIDM, and IIDM serialization. The POM confirms those integration dependencies but does not establish specific invocation order, result processing, or state-restoration behavior. [action-ial/action-ial-simulator/pom.xml:41-94]()

Sources: `docs/simulation/security/index.md:12-26`, `action-ial/action-ial-simulator/pom.xml:41-94`

## Implementation details not established by the supplied sources

The following requested details are not visible in the provided file contents and should be verified against the corresponding implementation files before documenting them:

- `action-api` interfaces and concrete action class definitions, including constructors, fields, validation, and execution behavior. The supplied POM contains module metadata and dependencies only. [action-api/pom.xml:21-56]()
- Action JSON structure, serializer/deserializer classes, and round-trip behavior. No action JSON implementation or tests are included in the supplied sources.
- The DSL grammar, DSL entry points, SPI interfaces, and how DSL declarations produce actions. The supplied SPI POM establishes its stated extension purpose and dependencies only. [action-ial/action-ial-dsl-spi/pom.xml:21-23](); [action-ial/action-ial-dsl-spi/pom.xml:41-52]()
- The simulator’s implementation classes and execution algorithm. Its POM establishes the stated simulator purpose and dependency set, not internal control flow. [action-ial/action-ial-simulator/pom.xml:21-23](); [action-ial/action-ial-simulator/pom.xml:41-94]()
- The contents and responsibilities of `action-ial-util`; only the path to its POM is listed in the supplied material.

Sources: `action-api/pom.xml:21-56`, `action-ial/action-ial-dsl-spi/pom.xml:21-23`, `action-ial/action-ial-dsl-spi/pom.xml:41-52`, `action-ial/action-ial-simulator/pom.xml:21-94`

---

