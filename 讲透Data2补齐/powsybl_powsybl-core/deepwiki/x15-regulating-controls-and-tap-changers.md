<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Regulating Controls and Tap Changers · fetched 2026-11-22 -->

# Regulating Controls and Tap Changers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CountryConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CountryConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/CountryConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/CountryConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/TransformerUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/TransformerUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java)
- [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_EQ.xml](cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_EQ.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml](cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH_1.xml](cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH_1.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SV.xml](cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SV.xml)
- [cgmes/cgmes-model/src/main/resources/CIM16-update.sparql](cgmes/cgmes-model/src/main/resources/CIM16-update.sparql)

</details>



## Purpose and Scope

Section 4.1.4 describes how the CGMES conversion layer maps regulating-control data to IIDM equipment and constructs transformer tap-changer data. It focuses on the control-mapping coordinator, the transformer tap-changer conversion helpers, and the visible phase tap-changer step-building logic. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:21-40](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-102](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:26-163]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:21-40](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-102](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:26-163]()

## Regulating-Control Mapping

`RegulatingControlMapping` is the coordinator for control conversion. Its constructor creates equipment-specific mappings for generators, transformers, shunt compensators, static var compensators, and VSC converters. `setAllRegulatingControls(Network)` invokes each mapping’s application method, reports controls that were not entirely handled, and clears its cached controls afterward. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:21-40](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:84-109]()

A cached `RegulatingControl` records its lower-cased `mode` and the CGMES `Terminal` identifier. The mapping also tracks whether handling succeeded; an unset or false status results in a pending report for that control when mappings are applied. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:62-82](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:90-108]()

### Natural-language concepts mapped to code entities

This diagram connects CGMES control concepts to the conversion classes and methods that handle them. The coordinator calls the specialized handlers; the handler implementations are not included in the supplied file contents, so this diagram does not assert their detailed mapping behavior. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:21-59](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:94-99]()

**Diagram: CGMES control categories and mapping dispatch**

```mermaid
flowchart LR
    RC["CGMES RegulatingControl"] --> CACHE["cacheRegulatingControls(PropertyBag)"]
    CACHE --> MAP["RegulatingControlMapping.cachedRegulatingControls"]
    MAP --> ALL["setAllRegulatingControls(Network)"]
    ALL --> GEN["RegulatingControlMappingForGenerators.applyRegulatingControls"]
    ALL --> TX["RegulatingControlMappingForTransformers.applyTapChangersRegulatingControl"]
    ALL --> SH["RegulatingControlMappingForShuntCompensators.applyRegulatingControls"]
    ALL --> SVC["RegulatingControlMappingForStaticVarCompensators.applyRegulatingControls"]
    ALL --> VSC["RegulatingControlMappingForVscConverters.applyRegulatingControls"]
    ALL --> PENDING["context.pending for unset or unsuccessful controls"]
    ALL --> CLEAR["cachedRegulatingControls.clear"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:21-59](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:84-109]()

`RegulatingControlMapping` exposes predicates for voltage and reactive-power mode names: `isControlModeVoltage` checks whether the value ends with the voltage tag, while `isControlModeReactivePower` performs a locale-independent lower-case comparison against the reactive-power suffix. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:111-117]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:111-117]()

### IIDM regulation representation

The supplied conversion code imports IIDM `RegulationMode`, `VoltageRegulation`, and `VoltageRegulationHolder` in `AbstractReactiveLimitsOwnerConversion`, and uses `VoltageRegulation` for SVC regulation updates. The visible SVC update logic branches on `RegulationMode.VOLTAGE` and `RegulationMode.REACTIVE_POWER`, computes whether the control should regulate, and updates the corresponding target and regulating flag. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:11-16](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:83-108]()

`StaticVarCompensatorConversion.updateRegulatingControl` returns immediately if the SVC has no `VoltageRegulation`. Otherwise it finds the associated CGMES regulating control, combines `controlEnabled` and the CGMES/default regulating state, and validates the target before enabling voltage or reactive-power regulation. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:83-108]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:11-16](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:83-108]()

### Control mapping data flow

The control’s CGMES identifier is cached from the `RegulatingControl` property in `cacheRegulatingControls`. During transformer conversion, the tap-changer builder obtains the associated control identifier and resolves its transformer-specific regulation data through `context.regulatingControlMapping().forTransformers()`. The coordinator later dispatches application to the transformer mapping. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:84-92](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:94-99](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:60-67]()

**Diagram: CGMES names and conversion entities**

```mermaid
flowchart TB
    CGMES["CGMES RegulatingControl"]
    TERMINAL["CGMES Terminal identifier"]
    MODE["CGMES mode"]
    ID["CgmesNames.REGULATING_CONTROL"]
    BAG["PropertyBag"]
    CACHE["RegulatingControlMapping.cacheRegulatingControls"]
    RECORD["RegulatingControlMapping.RegulatingControl"]
    PHASE["CgmesPhaseTapChangerBuilder.addRegulationData"]
    TRANSFORMERS["RegulatingControlMapping.forTransformers"]
    RESOLVE["forTransformers().getRegulating(regulatingControlId)"]
    IIDM["TapChanger.setRegulating and setRegulatingControlId"]

    CGMES --> BAG
    BAG --> ID
    BAG --> TERMINAL
    BAG --> MODE
    ID --> CACHE
    TERMINAL --> RECORD
    MODE --> RECORD
    CACHE --> RECORD
    BAG --> PHASE
    PHASE --> TRANSFORMERS
    TRANSFORMERS --> RESOLVE
    RESOLVE --> IIDM
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:62-92](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:60-67]()

## Transformer Tap-Changer Conversion

`AbstractTransformerConversion` provides helpers that translate the intermediate conversion-layer `TapChanger` representation into IIDM ratio and phase tap-changer adders. Both helpers copy load-tap-changing capability, low tap position, and current tap position, then create one IIDM step per intermediate step. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-78]()

### Ratio tap changer builder-to-IIDM mapping

`setToIidmRatioTapChanger(TapChanger, RatioTapChangerAdder)` transfers the load-tap-changing flag and tap positions, then writes each step’s electrical data. It converts the intermediate `ratio` to IIDM `rho` as its reciprocal (`1 / ratio`), and transfers `r`, `x`, `b1`, and `g1` to the IIDM step’s `r`, `x`, `b`, and `g`. The method finishes by calling `add()` on the ratio tap changer adder. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-68]()

| Intermediate `TapChanger.Step` value | IIDM ratio-tap step value |
|---|---|
| `ratio` | `rho = 1 / ratio` |
| `r` | `r` |
| `x` | `x` |
| `b1` | `b` |
| `g1` | `g` |

The conversion uses `b1` and `g1` rather than summing the two winding-side values; the source comments explicitly note this choice. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:50-65]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-68]()

### Phase tap changer builder-to-IIDM mapping

`setToIidmPhaseTapChanger(TapChanger, PhaseTapChangerAdder, Context)` copies the common tap positions and sends each intermediate step through `setPhaseTapChangerStep`. That helper maps `ratio` to `rho = 1 / ratio`, negates the intermediate angle when setting IIDM `alpha`, and transfers the step’s resistance, reactance, `b1`, and `g1`. If `x` is `NaN`, it records a fix through `context.fixed` and uses `0.0`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:70-102]()

| Intermediate `TapChanger.Step` value | IIDM phase-tap step value |
|---|---|
| `ratio` | `rho = 1 / ratio` |
| `angle` | `alpha = -angle` |
| `r` | `r` |
| `x` | `x`, with `NaN` fixed to `0.0` |
| `b1` | `b` |
| `g1` | `g` |

As with ratio tap changers, the phase conversion uses `b1` and `g1`, not a sum of values from both sides. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:80-101]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:70-102]()

### Transformer control references

The transformer conversion helpers `setContextRegulatingDataRatio` and `setContextRegulatingDataPhase` ask `context.regulatingControlMapping().forTransformers()` to build the respective control data when a tap changer is present. The ratio path passes the tap changer ID, regulating-control ID, and `tculControlMode`; the phase path passes the tap changer ID and regulating-control ID. Both return `null` if no tap changer is supplied. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:104-116]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:104-116]()

## CGMES Phase Tap-Changer Step Builder

`CgmesPhaseTapChangerBuilder` extends `AbstractCgmesTapChangerBuilder`. Its constructor reads the phase tap changer’s type, table identifier, and supplied `xtx` value from the property bag/context inputs. The type is also lower-cased with `Locale.ROOT` for comparisons. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:26-40]()

`build()` rejects an unsupported type: it reports the unexpected `PHASE_TAP_CHANGER_TYPE` through `context.invalid` and returns `null`. For a valid type, it delegates to `super.build()` and sets the original type on the resulting tap changer. The source comment explains that retaining the original type is needed to determine the class used in SSH export, especially when only SSH is written. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-58]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:26-58]()

### Regulation metadata and step selection

`addRegulationData()` obtains the regulating-control ID using `RegulatingControlMappingForTransformers.getRegulatingControlId(p)`, then sets the tap changer’s ID, resolved regulating object, control ID, and `TapChanger.controlEnabled` value. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:60-67]()

`addSteps()` selects the step-construction strategy using the phase tap changer type:

| Type test | Step-building path |
|---|---|
| Linear | `addStepsLinear()` |
| Tabular | Read table points; use them if present and valid, otherwise use linear steps |
| Asymmetrical | `addStepsAsymmetrical()` |
| Symmetrical | `addStepsSymmetrical()` |
| Other fallback | Add one default step |

For a tabular changer, an empty table immediately selects the linear fallback. A non-empty table is checked with `isTableValid`; valid points go to `addStepsFromTable`, and invalid points also fall back to linear steps. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:69-92]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:60-92]()

### Step calculations

For linear steps, the builder iterates from `lowStep` through `highStep`. Each step has ratio `1.0`; its angle is zero unless `stepPhaseShiftIncrement` is non-`NaN` and non-zero, in which case the angle is `(step - neutralStep) * stepPhaseShiftIncrement`. After constructing those steps, it calls `stepXforLinearAndSymmetrical()`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:94-108]()

For table-based steps, the property bags are sorted by their `STEP` value. Each point contributes angle, ratio, resistance, reactance, conductance, and susceptance, with `fixing` supplying defaults of `0.0` for angle and electrical impedance/admittance fields and `1.0` for ratio. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:110-131]()

For asymmetrical steps, the builder uses `NEUTRAL_STEP`, `VOLTAGE_STEP_INCREMENT`, and `WINDING_CONNECTION_ANGLE`. It calculates the real and imaginary components of the step transformation, derives ratio with `Math.hypot`, and derives angle with `Math.atan2`. It then checks the minimum and maximum reactance values before computing per-step `x`; invalid or unavailable bounds cause the reactance adjustment to be skipped. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:133-163]()

**Diagram: Phase tap-changer CGMES type to step builder**

```mermaid
flowchart TD
    TYPE["PHASE_TAP_CHANGER_TYPE"] --> VALID["CgmesPhaseTapChangerBuilder.validType"]
    VALID -->|linear| LINEAR["addStepsLinear"]
    VALID -->|tabular| TABLE["context.phaseTapChangerTablePoints"]
    TABLE --> EMPTY{"table empty"}
    EMPTY -->|yes| LINEAR
    EMPTY -->|no| TABLE_VALID{"isTableValid"}
    TABLE_VALID -->|yes| POINTS["addStepsFromTable"]
    TABLE_VALID -->|no| LINEAR
    VALID -->|asymmetrical| ASYM["addStepsAsymmetrical"]
    VALID -->|symmetrical| SYM["addStepsSymmetrical"]
    VALID -->|unsupported| INVALID["context.invalid and build returns null"]
    LINEAR --> INTERMEDIATE["TapChanger steps"]
    POINTS --> INTERMEDIATE
    ASYM --> INTERMEDIATE
    SYM --> INTERMEDIATE
    INTERMEDIATE --> IIDM["AbstractTransformerConversion.setToIidmPhaseTapChanger"]
```

The final edge represents the phase-step conversion helper’s input type and behavior; the supplied files define the builder and the helper separately, but do not show a call site connecting them. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-92](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:70-102]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-92](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:70-102]()

## SSH Updates and Regulation State

The supplied transformer SSH fixture contains phase-tap-changer records with `TapChanger.controlEnabled` set to `false`, alongside `TapChanger.step` values. It also contains `TapChangerControl` records with `RegulatingControl.enabled`, `targetDeadband`, `targetValue`, and `targetValueUnitMultiplier` fields. These fixture entries demonstrate that tap position/control-enabled data and control target/enabled data are represented separately in SSH input. [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml:11-22](), [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml:24-35](), [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml:37-48]()

The supplied `VoltageRegulationTest` asserts that an EQ-only import can create regulation with targets unset and regulation disabled, while importing EQ and SSH data yields populated targets and enabled regulation for examples of local and remote voltage or reactive-power control. It also tests applying SSH after an earlier import and reapplying SSH after setting regulation off and target values to `NaN`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:36-76](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:78-107](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:109-145]()

Sources: [cgmes/cgmes-conversion/src/test/resources/update/transformer/transformer_SSH.xml:11-48](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:36-76](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:78-107](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java:109-145]()

## Validation and Reporting

The mapping coordinator reports a pending issue for each cached regulating control whose application status remains unset or false. It then clears the cache, so the tracking is scoped to that application pass. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:101-109]()

The phase tap-changer builder reports an invalid type through `context.invalid` and returns `null`; a `NaN` phase-step reactance is fixed to zero in the IIDM conversion helper and reported through `context.fixed`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-48](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:80-88]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:101-109](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-48](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:80-88]()

## Summary

`RegulatingControlMapping` caches controls and dispatches their application to equipment-specific mappings, then reports controls that were not fully handled. Transformer conversion helpers map intermediate tap-changer steps into IIDM ratio- or phase-tap-changer adders; the phase builder selects step-generation logic from the CGMES phase tap changer type and handles table fallback and invalid types. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:84-109](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-102](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-131]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java:84-109](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:44-102](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java:42-131]()

---

