<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page IGM and CGM Support · fetched 2026-11-22 -->

# IGM and CGM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/pom.xml](cgmes/cgmes-conversion/pom.xml)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/TerminalConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/TerminalConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/EquivalentBranchEq.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/EquivalentBranchEq.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/SeriesCompensatorEq.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/SeriesCompensatorEq.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GroundUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GroundUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-invalid-voltage-bus.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-invalid-voltage-bus.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-target-deadband.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-target-deadband.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/miniGridNodeBreaker.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/miniGridNodeBreaker.txt)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_EQ.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_EQ.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH_1.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH_1.xml)
- [docs/grid_exchange_formats/cgmes/import.md](docs/grid_exchange_formats/cgmes/import.md)

</details>



## Purpose and Scope

This page explains how CGMES import represents Individual Grid Models (IGMs) and Common Grid Models (CGMs), how a CGM can be split into subnetworks, what the supplied tests show about multithreaded import, and how operational profiles can update an existing IIDM `Network`. The import documentation describes the CGMES-to-IIDM process; this page focuses on IGM/CGM handling and update workflows. [docs/grid_exchange_formats/cgmes/import.md:3-5]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-5]()

## Model Types

### Individual Grid Model (IGM)

An IGM is a grid model supplied as its own CGMES dataset. The conformity tests import individual catalog datasets as `Network` instances and check their substation counts. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:49-100]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:49-100]()

### Common Grid Model (CGM)

A CGM is an assembled model that can contain the equipment of multiple IGMs. The importer can represent an assembled CGM as one `Network` with subnetworks, or import it without that subnetwork structure. Tests cover both separated and unseparated imports; the unseparated case also demonstrates that separately imported networks can be combined with `Network.merge`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-69] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99]()

A CGM need not imply that all operational data is shared in one profile: the import documentation describes EQ as the equipment profile and SSH, TP, and SV as operational profiles that may be supplied separately. [docs/grid_exchange_formats/cgmes/import.md:19-25]()

**IGM and CGM concepts mapped to code entities**

```mermaid
flowchart LR
    IGM["IGM dataset"] --> READ["Network.read"]
    READ --> NETWORK["Network"]
    CGM["Assembled CGM dataset"] --> SPLIT["CgmesImport subnetworks option"]
    SPLIT --> SUBNETWORKS["Network.getSubnetworks"]
    SUBNETWORKS --> MERGE["Network.merge"]
    MERGE --> COMBINED["Network representing combined model"]
```

Sources: [docs/grid_exchange_formats/cgmes/import.md:23-25] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-69] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99]()

## Import Process

### CGM Detection and Separation

`CgmesImport` defines `SubnetworkDefinedBy` with `FILENAME` and `MODELING_AUTHORITY` values. The conformity tests exercise both choices by setting `IMPORT_CGM_WITH_SUBNETWORKS_DEFINED_BY` and reading an assembled CGM. They verify that the resulting `Network` exposes two subnetworks for the micro-grid fixture. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-95] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99]()

The importer’s constructor also configures pre- and post-processors, while the CGM multithreaded-import test’s expected report shows separate “Reading CGMES Triplestore” and “Importing CGMES file(s)” work for different input basenames. The supplied excerpts do not expose the importer’s task-submission or thread-coordination implementation, so they do not establish the precise scheduling or merge mechanics. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-104] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:45-55] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-106]()

**Import concepts mapped to code entities**

```mermaid
flowchart TD
    PARAM["IMPORT_CGM_WITH_SUBNETWORKS"] --> IMPORT["CgmesImport"]
    STRATEGY["SubnetworkDefinedBy.FILENAME"]
    STRATEGY2["SubnetworkDefinedBy.MODELING_AUTHORITY"]
    STRATEGY --> IMPORT
    STRATEGY2 --> IMPORT
    IMPORT --> READ["Network.read"]
    READ --> RESULT["Network.getSubnetworks"]
    TEST["CgmWithSubnetworksMultithreadedImportTest"] --> REPORT["Reading CGMES Triplestore"]
    TEST --> REPORT2["Importing CGMES file(s)"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-104] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:43-55] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-106]()

### Separation Strategies

#### Separation by Modeling Authority

`SubnetworkDefinedBy.MODELING_AUTHORITY` is the importer option for defining subnetworks by modeling authority. The test sets this option and checks that the assembled fixture yields two subnetworks. The `CgmesImport` excerpt identifies the strategy enum, but does not show the implementation that extracts or groups modeling-authority metadata. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-95] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:89-99]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-95] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:89-99]()

#### Separation by Filename

`SubnetworkDefinedBy.FILENAME` is the importer option for defining subnetworks by filename. The test uses it to import the assembled micro-grid fixture and checks for two subnetworks, ordered as BE then NL. A larger conformity test also uses this option and checks for eight subnetworks in a catalog CGM. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-95] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-87] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-142]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:92-95] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-87] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-142]()

### Subnetwork Representation and Merging

The tests demonstrate two supported representations of assembled data:

- With subnetwork separation enabled, `Network.getSubnetworks()` returns the component networks. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99]()
- With separation disabled, separate IGM imports can be combined using `Network.merge`. In the micro-grid test, merging the BE and NL networks produces a combined network whose substation count is the sum of the two inputs; the test also checks that boundary lines have been converted into tie lines. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65]()

The boundary-to-tie-line behavior is relevant to interpreting the merged network: the test verifies the merged `TieLine` objects against their associated boundary lines. This page does not describe the boundary-conversion implementation; see [Boundary Handling](#4.1.3). [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:52-65]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99]()

### Import Configuration

| Import setting | Values shown in supplied code | Effect demonstrated |
|---|---|---|
| `IMPORT_CGM_WITH_SUBNETWORKS` | `"true"` or `"false"` | Selects whether the assembled CGM is imported with subnetwork separation in the conformity tests. |
| `IMPORT_CGM_WITH_SUBNETWORKS_DEFINED_BY` | `FILENAME` or `MODELING_AUTHORITY` | Selects the strategy used to define subnetworks. |

The test excerpts establish the setting names and exercised values, but do not show defaults or the complete parameter documentation. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-45] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-148]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-45] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:78-99] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-148]()

## Multithreaded Import

The supplied test is named `CgmWithSubnetworksMultithreadedImportTest`. Its expected report includes repeated triplestore-reading and CGMES-import sections for different input basenames, with conversion and update stages recorded for each import. This is evidence that multithreaded CGM import with subnetworks is covered by a dedicated test; the excerpts do not show executor submission, synchronization, exception propagation, or merge code, so those details are not specified here. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:43-55] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-153]()

**Report stages in the multithreaded-import test**

```mermaid
flowchart TD
    DATA["CGMES input files"] --> STORE["Reading CGMES Triplestore"]
    STORE --> IMPORT["Importing CGMES file(s)"]
    IMPORT --> PRE["Applying preprocessors"]
    PRE --> MAP["Building mappings"]
    MAP --> CONVERT["Converting equipment and network objects"]
    CONVERT --> POST["Applying postprocessors"]
    POST --> NETWORK["CGMES network imported"]
    NETWORK --> UPDATE["Converting during update and Updating IIDM elements"]
    UPDATE --> VALIDATE["Running validation checks on IIDM network"]
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:45-101] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-153]()

`CgmesImport` imports Java executor-related types and `CleanableExecutors`, but the provided excerpt only shows imports, not their use. Those declarations alone are not sufficient to document thread-pool lifecycle or concurrency behavior. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:22-22] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:69-72]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:22-22] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:69-72]()

## Network Update from SSH and SV

### Import and Update Model

CGMES separates equipment definitions from operational data: EQ describes equipment and its physical characteristics, while SSH, TP, and SV provide operational data. The documented workflow is to create the `Network` with `Network.read`, then apply later operational profiles to that network with `network.update`. Updates use the CGMES identifiers and triplestore settings used during import; EQ profiles are not accepted by the documented update workflow. [docs/grid_exchange_formats/cgmes/import.md:19-25] [docs/grid_exchange_formats/cgmes/import.md:28-34]()

The `LoadUpdateTest` exercises an EQ-only initial import followed by SSH and SV updates. It checks that load values change after SSH updates and that flow values are assigned after the SV update. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:51-75]()

**Profile update flow**

```mermaid
sequenceDiagram
    participant DS as "CGMES DataSource"
    participant READ as "Network.read"
    participant NET as "Network"
    participant UPDATE as "network.update"
    DS->>READ: "EQ and optionally operational profiles"
    READ->>NET: "Initial IIDM model"
    DS->>UPDATE: "Later SSH, TP, or SV profiles"
    UPDATE->>NET: "Apply operational data to existing model"
```

Sources: [docs/grid_exchange_formats/cgmes/import.md:19-25] [docs/grid_exchange_formats/cgmes/import.md:28-34] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:51-75]()

### Partial SSH Files and Previous Values

For partial SSH files, the documented option `iidm.import.cgmes.use-previous-values-during-update` allows missing data to be filled from values already recorded in the model. The documentation describes this for a sequence of SSH updates; the load and switch tests also exercise the option with empty operational profiles and verify that existing values are retained. [docs/grid_exchange_formats/cgmes/import.md:36-43] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:77-89] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java:67-77]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:36-43] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:77-89] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java:67-77]()

### Variants for Time-Dependent Operational Data

When successive updates are applied to the same variant, the documentation states that only the final operational state remains in that variant. To retain multiple hourly states, create a new variant for each update by cloning the initial variant and making the clone the working variant before applying the update. [docs/grid_exchange_formats/cgmes/import.md:43-50]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:43-50]()

### Identifier and Update Consistency

The update must use the same values for `iidm.import.cgmes.source-for-iidm-id` and `iidm.import.cgmes.decode-escaped-identifiers` as the original import; the documentation also requires the same configured `iidm.import.cgmes.powsybl-triplestore`. [docs/grid_exchange_formats/cgmes/import.md:23-25]()

The load update test checks that a configured identifier source is used consistently for the initial EQ import and subsequent SSH updates. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:67-75]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:23-25] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:67-75]()

### Update Example Coverage

The tests cover representative update paths:

| Test coverage | Import/update sequence | Verified behavior |
|---|---|---|
| Loads | EQ, then SSH, another SSH, then SV | Load setpoints update; SV supplies flows. |
| Switches | EQ, then SSH updates | Switch state is updated; previous values can be retained when configured. |
| Export round trip | Export SSH, alter IIDM values, then `network.update` from exported data | Load setpoints and switch open states are restored from the SSH update. |

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:51-75] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:116-149] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java:90-128]()

## Related Test Cases

- `CgmesConformity3ConversionTest` covers CGM import with and without subnetworks, using both filename and modeling-authority separation, and a merge of separately imported networks. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-99]()
- `ReliCapGridTest` exercises individual catalog imports and CGM subnetwork separation by filename and modeling authority. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:49-100] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-171]()
- `CgmWithSubnetworksMultithreadedImportTest` supplies an expected functional report for CGM import work organized around multiple input basenames. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:43-55] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-153]()
- `LoadUpdateTest` and `SwitchUpdateTest` cover profile updates and SSH round trips. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:51-75] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java:90-128]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-99] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:49-100] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java:121-171] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:43-55] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:102-153] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:51-75] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java:90-128]()

---

