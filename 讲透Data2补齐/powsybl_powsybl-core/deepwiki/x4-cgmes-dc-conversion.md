<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page CGMES DC Conversion · fetched 2026-11-22 -->

# CGMES DC Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CountryConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CountryConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/RegulatingControlMapping.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/CgmesPhaseTapChangerBuilder.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/CountryConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/CountryConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java)
- [docs/grid_exchange_formats/cgmes/export.md](docs/grid_exchange_formats/cgmes/export.md)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java)
- [iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java](iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java)

</details>



## Purpose and scope

This page describes how CGMES DC equipment is represented in IIDM, the distinction between the reduced HVDC-line representation and the detailed DC model, and the available evidence for how DC-link operating data is derived and updated. It focuses on `DCConversion`, `HvdcConverterConversion`, and `DCLinkUpdate`; the supplied source excerpts expose implementation details for `DCLinkUpdate` and test coverage for both model choices, but do not include the bodies of `DCConversion` or `HvdcConverterConversion`. Accordingly, this page does not infer their internal call sequences or unshown algorithms. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-68]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-68](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:43-67](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:147-160]()

## Model choices: reduced HVDC and detailed DC

CGMES import supports a detailed DC model selected with `CgmesImport.USE_DETAILED_DC_MODEL`. Tests set this option to `"true"` and then retrieve a `VoltageSourceConverter` by its IIDM identifier, demonstrating that the detailed path exposes converter equipment as dedicated IIDM objects. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:147-155]()

The reduced representation is tested without that option: the imported network is queried for `HvdcLine` objects, and the test expects two lines for its fixture. In contrast, the detailed fixture checks dedicated DC object counts, including `DcNode`, `DcSwitch`, `DcGround`, `DcLine`, `VoltageSourceConverter`, and `LineCommutatedConverter`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:37-44](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:48-67]()

| Import representation | IIDM objects evidenced by tests | Selection or observation |
|---|---|---|
| Reduced HVDC | `HvdcLine` | Tests import EQ, optionally SSH/SV, and assert the resulting HVDC-line count. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:37-52]() |
| Detailed DC | `DcNode`, `DcSwitch`, `DcGround`, `DcLine`, `VoltageSourceConverter`, `LineCommutatedConverter` | Selected by setting `CgmesImport.USE_DETAILED_DC_MODEL` to `"true"`; detailed objects are checked in the conversion tests. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:43-67](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:147-155]() |

The detailed-model test fixture describes a mixed bipole: one LCC-based pole with two AC connections and one VSC-based pole with one AC connection; it also describes one DC line per pole, a grounded metallic return, and DC breakers that can short-circuit converters when closed. The assertions verify that the imported IIDM network contains the corresponding dedicated object categories. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:48-67]()

**Diagram: model-selection inputs and observed IIDM representations**

```mermaid
flowchart LR
    EQ["CGMES EQ input"] --> IMPORT["CgmesImport"]
    OPTION["CgmesImport.USE_DETAILED_DC_MODEL = true"] --> IMPORT
    IMPORT --> REDUCED["Reduced representation"]
    IMPORT --> DETAILED["Detailed DC representation"]
    REDUCED --> HVDC["HvdcLine"]
    DETAILED --> NODE["DcNode"]
    DETAILED --> SWITCH["DcSwitch"]
    DETAILED --> GROUND["DcGround"]
    DETAILED --> LINE["DcLine"]
    DETAILED --> VSC["VoltageSourceConverter"]
    DETAILED --> LCC["LineCommutatedConverter"]
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:43-67](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:37-44](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:147-155]()

## Detailed DC equipment and converter units

The detailed-model fixture verifies dedicated IIDM classes and their connections. Its assertions show that a `DcSwitch` connects two DC nodes, has a switch kind and open/closed state, and retains aliases for its DC terminals. A `DcGround` has a resistance and a DC terminal associated with a DC node. A `DcLine` has resistance and two DC terminals connected to DC nodes. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:81-118]()

For the LCC example, the test checks converter losses, control mode, target active power, PCC terminal, reactive model, power factor, and two DC terminals. These assertions establish that the detailed converter representation carries both AC-side and DC-side references, along with converter operating properties. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:120-138]()

The supplied test excerpt does not show the corresponding VSC-property assertions or the implementation of `HvdcConverterConversion`; it therefore does not establish the complete field mapping performed by that conversion class. The named implementation file is `cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java`, but its contents and line numbers were not included in the supplied material.

**Diagram: detailed DC equipment and converter connections**

```mermaid
flowchart LR
    AC["IIDM AC terminal"] --- LCC["LineCommutatedConverter"]
    AC2["IIDM AC terminal"] --- VSC["VoltageSourceConverter"]
    LCC --- NODE1["DcNode"]
    LCC --- NODE2["DcNode"]
    VSC --- NODE3["DcNode"]
    NODE1 --- SWITCH["DcSwitch"]
    SWITCH --- NODE4["DcNode"]
    NODE2 --- DCLINE["DcLine"]
    DCLINE --- NODE5["DcNode"]
    NODE4 --- GROUND["DcGround"]
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:81-138]()

## DC links and `DCLinkUpdate`

`DCLinkUpdate` is constructed with an IIDM `HvdcLine`, two converter `PropertyBag` instances, and `DefaultData`. Its constructor retains those inputs and immediately computes the converter mode, active-power target, and loss factors. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-50]()

The update logic reads the converter properties `operatingMode`, `targetPpcc`, and `poleLossP`. To determine the direction, it first recognizes operating-mode values ending in `rectifier` or `inverter`, case-insensitively. If those values do not establish the direction, finite PCC targets can select the mode based on their signs. If neither source is decisive, it uses `DefaultData.mode()`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:36-39](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:52-88]()

For active power, the documented implementation comment defines `targetP` as AC active power on the rectifier side. A nonzero rectifier-side `targetPpcc` is used directly. Otherwise, a nonzero inverter-side target is used to derive rectifier-side power, accounting for inverter pole losses and resistive losses. If a target is defined but both are zero, `targetP` becomes zero; if neither is defined, the default target is used. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:138-157]()

Pole-loss values are read separately for each converter. When a pole loss is absent (`NaN`), the corresponding default value is used and marked as default; otherwise, the supplied value is used. The shown resistive-loss calculations use the `HvdcLine` resistance and nominal voltage. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:90-98](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:122-136]()

`computeLossFactors()` treats zero target power as a special case and takes both factors from `DefaultData`. For nonzero power, the shown code calculates a factor from pole loss divided by incoming power when the pole loss is explicitly supplied, while preserving the corresponding default factor when that pole loss was defaulted. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:159-167]()

| Concern | `DCLinkUpdate` behavior |
|---|---|
| Inputs | `HvdcLine`, converter 1 and converter 2 property bags, and `DefaultData`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:41-50]() |
| Direction | Prefer converter operating modes; otherwise use finite `targetPpcc` signs; otherwise use the default mode. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:52-68]() |
| Active-power target | Store rectifier-side AC active power, deriving it from the inverter-side target and losses when needed. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:138-157]() |
| Pole losses | Use the converter’s `poleLossP` if present; otherwise use the corresponding default. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:90-98]() |
| Loss factors | Use default factors when target power is zero; for nonzero power, use explicit pole-loss data where available. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:159-167]() |

**Diagram: `DCLinkUpdate` property-to-derived-value flow**

```mermaid
flowchart LR
    CONVERTER1["converter1 PropertyBag"] --> MODE["computeMode()"]
    CONVERTER2["converter2 PropertyBag"] --> MODE
    DEFAULT["DefaultData"] --> MODE
    MODE --> ACTIVE["computeActivePowers()"]
    CONVERTER1 --> ACTIVE
    CONVERTER2 --> ACTIVE
    HVDC["HvdcLine"] --> ACTIVE
    DEFAULT --> ACTIVE
    ACTIVE --> TARGET["targetP"]
    TARGET --> LOSSES["computeLossFactors()"]
    CONVERTER1 --> LOSSES
    CONVERTER2 --> LOSSES
    DEFAULT --> LOSSES
    LOSSES --> FACTORS["lossFactor1 / lossFactor2"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-50](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:52-68](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:90-98](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:138-167]()

## Import and update lifecycle evidenced by tests

The tests exercise importing EQ alone, EQ with SSH, and staged SSH/SV updates. In the staged case, EQ is imported first, SSH inputs are applied in sequence, and SV is then applied; assertions check that flow and loss-factor expectations differ before and after SV is read. This shows that DC-related state can be assembled across profile updates, though the test excerpt does not expose the internal production call chain that applies those updates. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:55-77]()

A separate test enables `CgmesImport.USE_PREVIOUS_VALUES_DURING_UPDATE`, applies empty SSH and SV inputs, and checks that selected previous values remain while flows become unassigned. This is evidence for the update option’s tested purpose in this fixture; the excerpt does not show the implementation’s general merge rules. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:79-95]()

**Diagram: profile-level DC import and update test flow**

```mermaid
flowchart LR
    EQ["hvdc_EQ.xml"] --> NETWORK["Network"]
    SSH["hvdc_SSH.xml"] --> UPDATE1["readCgmesResources(...)"]
    NETWORK --> UPDATE1
    UPDATE1 --> SSH1["hvdc_SSH_1.xml"]
    SSH1 --> UPDATE2["readCgmesResources(...)"]
    UPDATE2 --> SV["hvdc_SV.xml"]
    SV --> UPDATE3["readCgmesResources(...)"]
    UPDATE3 --> CHECK["assertFlowsAfterSv / assertLossFactorAfterSv"]
    PREVIOUS["CgmesImport.USE_PREVIOUS_VALUES_DURING_UPDATE"] --> EMPTY["empty SSH and SV update"]
    NETWORK --> EMPTY
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:55-77](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:79-95]()

## Export boundary and DC-model implications

For CGMES EQ export, `EquipmentExport.write` writes the ordinary network equipment and then invokes DC-specific writers for converter units, DC nodes, DC switches, DC grounds, DC line segments, and AC/DC converters. It first obtains converter-unit mappings and derives mappings for DC nodes, then passes those mappings to the relevant writers. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-67](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:108-116]()

This exporter sequence is useful when tracing how detailed IIDM DC objects are represented in an EQ output. The supplied excerpt does not include the bodies of the DC writer methods or the implementations of `getAcDcConvertersUnit`, `getConvertersDcNodeConvertersUnit`, and `getAllDcNodesConvertersUnit`; their internal mappings should therefore be inspected in the source before relying on more specific serialization details. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:108-116]()

**Diagram: export orchestration from IIDM DC entities to EQ writer calls**

```mermaid
flowchart LR
    NETWORK["Network"] --> UNITS["getAcDcConvertersUnit(network, context)"]
    UNITS --> NODE_UNITS["getConvertersDcNodeConvertersUnit(network, acDcConvertersUnit)"]
    NODE_UNITS --> WRITE_UNITS["writeDcConverterUnits(...)"]
    UNITS --> ALL_NODES["getAllDcNodesConvertersUnit(network, acDcConvertersUnit)"]
    ALL_NODES --> WRITE_NODES["writeDcNodes(...)"]
    NETWORK --> WRITE_SWITCHES["writeDcSwitches(...)"]
    NETWORK --> WRITE_GROUNDS["writeDcGrounds(...)"]
    NETWORK --> WRITE_LINES["writeDcLineSegments(...)"]
    NETWORK --> WRITE_CONVERTERS["writeAcDcConverters(...)"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:108-116]()

## Verification and practical tracing

`AcDcConversionTest` is the most direct supplied example for detailed-model structure: it enables the detailed option, imports a mixed-bipole EQ fixture, and checks the counts and properties of DC nodes, switches, grounds, lines, and converters. `HvdcUpdateTest` covers reduced HVDC import, staged profile updates, previous-value behavior, and an SSH round trip for VSC reactive-power regulation. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:38-67](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:33-95](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:108-145]()

For source navigation, start with `DCLinkUpdate` for reduced-link direction, target power, and losses; use `AcDcConversionTest` to identify expected detailed IIDM entities and relationships; and inspect `DCConversion` and `HvdcConverterConversion` in the repository for conversion implementation details not present in the supplied excerpts. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-50](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:48-67]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCLinkUpdate.java:24-50](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java:38-67](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:33-95](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java:108-145]()

---

