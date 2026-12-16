<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Criteria and Network Element Identifiers · fetched 2026-11-22 -->

# Criteria and Network Element Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ampl-converter/src/main/java/com/powsybl/ampl/converter/AmplNetworkWriter.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/AmplNetworkWriter.java)
- [commons/src/main/java/com/powsybl/commons/extensions/AbstractExtendable.java](commons/src/main/java/com/powsybl/commons/extensions/AbstractExtendable.java)
- [commons/src/main/java/com/powsybl/commons/extensions/Extendable.java](commons/src/main/java/com/powsybl/commons/extensions/Extendable.java)
- [commons/src/main/java/com/powsybl/commons/json/JsonUtil.java](commons/src/main/java/com/powsybl/commons/json/JsonUtil.java)
- [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java](contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java)
- [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java](contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java)
- [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java](contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java)
- [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java](contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java)
- [iidm/iidm-criteria/src/test/java/com/powsybl/iidm/criteria/RegexCriterionTest.java](iidm/iidm-criteria/src/test/java/com/powsybl/iidm/criteria/RegexCriterionTest.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractIdentifiable.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractIdentifiable.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractNetwork.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractNetwork.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractPropertiesHolder.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractPropertiesHolder.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/Replace3TwoWindingsTransformersByThreeWindingsTransformers.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/Replace3TwoWindingsTransformersByThreeWindingsTransformers.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/ReplaceThreeWindingsTransformersBy3TwoWindingsTransformers.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/ReplaceThreeWindingsTransformersBy3TwoWindingsTransformers.java)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/NetworkSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/NetworkSerDe.java)

</details>



## Purpose and scope

This page describes how `iidm-criteria` criteria select network elements, how criterion-based contingency lists turn matches into contingencies, and how `NetworkElementIdentifier` implementations resolve elements for identifier-based lists. The available source excerpts show the contingency-list integration and examples of identifier usage; they do not include the definitions of the criterion classes or the identifier interface, so details beyond those call sites are not inferred here. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:13-17]()

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:13-17]()

## Criteria and selection flow

A criterion-based list stores an `IdentifiableType` together with a list of `PropertyCriterion` instances and an optional `RegexCriterion`. Its constructor requires a non-null list name and property-criteria list, and makes an immutable copy of that list. The country and nominal-voltage criteria are obtained through abstract accessors, allowing concrete list types to supply those criteria. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:26-37]()

`getContingencies(Network)` starts with `network.getIdentifiableStream(getIdentifiableType())`. It then applies the available filters in sequence:

1. Country criterion, if present.
2. Nominal-voltage criterion, if present.
3. Every property criterion; all must pass.
4. Regex criterion, if present.

Each criterion is invoked with both the candidate `identifiable` and the list’s `IdentifiableType`. A surviving element becomes a `Contingency` whose ID is the element ID, whose name is its optional name (or `null`), and whose element is produced by `ContingencyElementFactory.create`. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:44-52]()

The order matters operationally: candidates that fail an earlier filter do not proceed through later filters. The implementation does not define how an individual criterion interprets its data; that behavior belongs to the criterion implementations. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:45-52]()

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:26-37](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:44-52]()

### Criterion-to-contingency data flow

**Diagram: `AbstractEquipmentCriterionContingencyList.getContingencies`**

```mermaid
flowchart LR
    A["Network"] --> B["getIdentifiableStream(IdentifiableType)"]
    B --> C["getCountryCriterion().filter"]
    C --> D["getNominalVoltageCriterion().filter"]
    D --> E["PropertyCriterion.filter (allMatch)"]
    E --> F["RegexCriterion.filter"]
    F --> G["ContingencyElementFactory.create"]
    G --> H["new Contingency(id, optionalName, element)"]
```

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:44-52]()

## Country, voltage, property, and regex criteria

The abstract criterion-list implementation exposes `getCountryCriterion()` and `getNominalVoltageCriterion()` as abstract methods returning `Criterion`. This lets concrete list classes provide country and nominal-voltage selection without changing the shared filtering pipeline. The implementation checks each criterion for `null` before applying it. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:44-50]()

The same pipeline supports multiple property criteria: `getPropertyCriteria().stream().allMatch(...)` means a candidate must satisfy every configured property criterion. Regex selection is represented by an optional `RegexCriterion`, applied after the property filters. The supplied implementation shows where these criteria participate, but not the regex syntax, property lookup rules, or country/voltage matching algorithms. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:29-36](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:47-50]()

Tests demonstrate concrete country-criterion usage: a `TwoCountriesCriterion` is passed to a `LineCriterionContingencyList`, and a `SingleCountryCriterion` is passed to an `InjectionCriterionContingencyList`. In the tested network, selecting French lines yields two contingencies, while selecting lines between France and Belgium yields one; selecting Belgian generators yields one. These are test outcomes for the constructed fixture, not general claims about every possible network. [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:55-81]()

The tests also construct an injection criterion list with a `null` country criterion and an empty property-criteria list, and verify that all five fixture generators are included. A `SingleCountryCriterion` constructed with an empty country list is also tested as selecting all five fixture generators. [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:83-104]()

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:29-36](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:44-50](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:55-104]()

## Criterion-based contingency-list examples

The tests exercise line, injection, HVDC-line, and two-windings-transformer criterion lists. The examples show the list constructors receiving the list name, applicable criteria, property criteria, and regex criterion; `null` is used for omitted optional criteria and `Collections.emptyList()` for no property criteria. [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:55-60](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:75-85](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:106-119]()

| Example | Criterion-list type | Test observation |
|---|---|---|
| Lines selected by country | `LineCriterionContingencyList` | French selection returns two fixture lines; France-to-Belgium selection returns one. |
| Generators selected by country | `InjectionCriterionContingencyList` | Belgian selection returns one fixture generator. |
| All fixture generators | `InjectionCriterionContingencyList` | With no country criterion and no property criteria, the test returns five generators. |
| HVDC line selected by countries | `HvdcLineCriterionContingencyList` | The France-to-Belgium selection returns the fixture contingency `HVDC1`. |
| Two-windings transformer selected by country | `TwoWindingsTransformerCriterionContingencyList` | The test constructs a France-selected list; the provided excerpt does not show its assertion. |

[contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:55-119]()

Sources: [contingency/contingency-api/src/test/java/com/powsybl/contingency/CriterionContingencyListTest.java:55-119]()

## Network element identifiers

`IdentifierContingencyList` is the identifier-based alternative to criterion-based selection. It stores a list of `NetworkElementIdentifier` objects, requires a non-null list name, and copies the supplied identifier list into an immutable list. It reports type `"identifier"` and version `"1.3"`; `getIdentifiants()` returns an immutable copy of the stored identifiers. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-53]()

For each identifier, `getContingencies(Network)` calls `filterIdentifiable(network)`. Identifiers with no matches are skipped for contingency creation. Matched identifiables are converted to `ContingencyElement` objects using `ContingencyElementFactory.create`. The list then chooses between two forms:

- If `isMonoElementContingencies()` is true, it creates one contingency per element. The contingency ID is the element ID; the name is looked up from the network using that ID when possible.
- Otherwise, it creates one contingency containing the matching elements. Its ID comes from `getContingencyId()` when present, or from a generated ID formed by joining element IDs with `" + "` and prefixing `"Contingency : "`.

Finally, the generated contingencies are filtered through `Contingency.isValid(network)`. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:55-80](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:98-103]()

**Diagram: `NetworkElementIdentifier` resolution in `IdentifierContingencyList`**

```mermaid
flowchart LR
    A["IdentifierContingencyList.networkElementIdentifiers"] --> B["NetworkElementIdentifier.filterIdentifiable(Network)"]
    B --> C["ContingencyElementFactory.create"]
    C --> D{"isMonoElementContingencies"}
    D -->|"true"| E["one Contingency per element"]
    D -->|"false"| F["one Contingency for matched elements"]
    E --> G["Contingency.isValid(Network)"]
    F --> G
    G --> H["getContingencies result"]
```

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:55-80]()

### Identifier types demonstrated by tests

The tests demonstrate `IdBasedNetworkElementIdentifier` for direct ID lookup and `VoltageLevelAndOrderNetworkElementIdentifier` for identifying an element using voltage-level IDs and an order character. They also demonstrate `NetworkElementIdentifierContingencyList` as an identifier that groups multiple nested identifiers into one contingency, with an explicit contingency ID. The excerpts show these constructors and outcomes, but do not include the identifier classes’ definitions or complete matching rules. [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-50](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:52-90](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:92-105]()

| Identifier class | Demonstrated construction or use |
|---|---|
| `IdBasedNetworkElementIdentifier` | Used with an element ID alone, or with two strings in the test examples. |
| `VoltageLevelAndOrderNetworkElementIdentifier` | Constructed with two voltage-level IDs, an order character, and a contingency ID; the test resolves a line contingency. |
| `NetworkElementIdentifierContingencyList` | Wraps several identifiers and an explicit contingency ID to group their matched elements. |
| `IdentifierContingencyList` | Holds the identifiers and expands them into validated `Contingency` results. |

[contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-105](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-80]()

Sources: [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-105](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-80]()

### Missing identifiers and diagnostic reporting

`getNotFoundElements(Network)` asks each configured identifier for its missing element IDs using `getNotFoundElements(network)`. Non-empty sets are added to a map keyed by the identifier’s explicit contingency ID, if present, or by a generated ID based on the identifier’s filtered contingency elements. This method provides a diagnostic path separate from `getContingencies`. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:83-96]()

Tests verify missing-ID reporting for unknown IDs such as `"test"` and `"Unknown"`, while existing IDs are converted into contingency elements. They also show that a grouped identifier can yield a contingency containing multiple types of elements, including a line, generator, HVDC line, and load. [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-50](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:52-90]()

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:83-96](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-50](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:52-90]()

## Natural-language concepts mapped to code entities

This map connects the domain-level terms used when describing selection and contingencies to the symbols shown in the implementation. The arrows represent the code flow documented above, not a separate runtime subsystem. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:26-52](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-80]()

**Diagram: Criteria vocabulary to criterion-list code**

```mermaid
flowchart LR
    A["Network element type"] --> B["IdentifiableType"]
    C["Country selection"] --> D["getCountryCriterion"]
    E["Nominal voltage selection"] --> F["getNominalVoltageCriterion"]
    G["Property selection"] --> H["PropertyCriterion"]
    I["Name or ID pattern selection"] --> J["RegexCriterion"]
    B --> K["AbstractEquipmentCriterionContingencyList"]
    D --> K
    F --> K
    H --> K
    J --> K
    K --> L["ContingencyElementFactory.create"]
    L --> M["Contingency"]
```

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/AbstractEquipmentCriterionContingencyList.java:26-52]()

**Diagram: Identifier vocabulary to code entities**

```mermaid
flowchart LR
    A["Explicit network element ID"] --> B["IdBasedNetworkElementIdentifier"]
    C["Voltage levels and order"] --> D["VoltageLevelAndOrderNetworkElementIdentifier"]
    E["Grouped element selection"] --> F["NetworkElementIdentifierContingencyList"]
    B --> G["NetworkElementIdentifier"]
    D --> G
    F --> G
    G --> H["IdentifierContingencyList.networkElementIdentifiers"]
    H --> I["filterIdentifiable(Network)"]
    I --> J["ContingencyElementFactory.create"]
    J --> K["Contingency"]
    H --> L["getNotFoundElements(Network)"]
```

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:29-34](), [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:55-96](), [contingency/contingency-api/src/test/java/com/powsybl/contingency/NetworkElementIdentifierContingencyListTest.java:31-105]()

## Relationship to actions and scope boundary

The supplied source excerpts document criteria and identifier use in contingency lists. They do not include action model or action serialization files, so they do not establish how `NetworkElementIdentifier` is used by actions or whether actions share the same resolution path. For action-specific identifier behavior, consult the action-related implementation rather than assuming it from `IdentifierContingencyList`. [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-80]()

Sources: [contingency/contingency-api/src/main/java/com/powsybl/contingency/list/IdentifierContingencyList.java:24-80]()

---

