<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 5 Label Management · fetched 2026-11-16 -->

# Label Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/LabelInterfaces.cs](Diz.Core.Interfaces/LabelInterfaces.cs)
- [Diz.Core.Interfaces/ModelInterfaces.cs](Diz.Core.Interfaces/ModelInterfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/LabelProvider.cs](Diz.Core/model/LabelProvider.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs](Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)

</details>



## Purpose and Scope

This page documents the label system in DiztinGUIsh: the interfaces that define label contracts, the concrete storage classes, the dual permanent/temporary label model, and the mirrored-address lookup cache used during assembly export.

Labels are SNES-address-keyed annotations that map a numeric address to a symbolic name (and optional comment). They appear as the `%label%` column in exported assembly output. For how labels appear in the WinForms UI, see [WinForms User Interface](#8). For how labels are populated during trace log import, see [Emulator Data Import](#9). For how labels are serialized into `.diz` project files, see [Project Files](#6).

---

## Interface Hierarchy

The label system is defined in `Diz.Core.Interfaces/LabelInterfaces.cs` and `Diz.Core.Interfaces/ModelInterfaces.cs`. The hierarchy separates read-only access from mutation, and standard mutation from temporary-label management.

**Label interfaces — type diagram:**

```mermaid
classDiagram
    class IReadOnlyLabel {
        +string Name
        +string Comment
        +IEnumerable~IReadOnlyContextMapping~ ContextMappings
    }
    class IAnnotationLabel {
        +string Name
        +string Comment
        +ObservableCollection~IContextMapping~ ContextMappings
        +string GetName(string contextName)
    }
    class IReadOnlyLabelProvider {
        +IEnumerable~KVP~ Labels
        +GetLabel(snesAddress) IAnnotationLabel
        +GetLabelName(snesAddress) string
        +GetLabelComment(snesAddress) string
        +IMirroredLabelCacheSearch MirroredLabelCacheSearch
    }
    class ILabelProvider {
        +AddLabel(snesAddress, label, overwrite)
        +DeleteAllLabels()
        +RemoveLabel(snesAddress)
        +SetAll(newLabels)
        +AppendLabels(newLabels, smartMerge)
        +SortLabels()
    }
    class ILabelService
    class ITemporaryLabelProvider {
        +AddOrReplaceTemporaryLabel(snesAddress, label)
        +ClearTemporaryLabels()
        +LockLabelsCache()
        +UnlockLabelsCache()
    }
    class ILabelServiceWithTempLabels
    class IMirroredLabelCacheSearch {
        +SearchOptimizedForMirroredLabel(snesAddress)
    }

    IReadOnlyLabel <|-- IAnnotationLabel
    IReadOnlyLabelProvider <|-- ILabelProvider
    ILabelProvider <|-- ILabelService
    IReadOnlyLabelProvider <|-- ILabelService
    ILabelProvider <|-- ITemporaryLabelProvider
    ILabelService <|-- ILabelServiceWithTempLabels
    ITemporaryLabelProvider <|-- ILabelServiceWithTempLabels
    IReadOnlyLabelProvider --> IMirroredLabelCacheSearch : "exposes"
```

Sources: [Diz.Core.Interfaces/LabelInterfaces.cs:48-100](), [Diz.Core.Interfaces/ModelInterfaces.cs:163-185]()

---

## Label Data Types

### `IAnnotationLabel`

Defined in [Diz.Core.Interfaces/LabelInterfaces.cs:56-68](). Represents a single label attached to a SNES address. Key members:

| Member | Type | Description |
|--------|------|-------------|
| `Name` | `string` | Default label name, used in assembly output |
| `Comment` | `string` | Optional comment attached to this label |
| `ContextMappings` | `ObservableCollection<IContextMapping>` | Per-context name overrides (see Regions) |
| `GetName(contextName)` | `string` | Returns context-specific name if one matches, else `Name` |

Context mappings allow the same address to have different label names depending on which `IRegion` the export is currently processing — useful when different game modes reuse the same RAM address for different purposes.

### `IContextMapping` / `IReadOnlyContextMapping`

Defined in [Diz.Core.Interfaces/LabelInterfaces.cs:35-45](). A pairing of `Context` (a string matching a region's `ContextToApply`) with `NameOverride` (the alternate label name to use in that context).

---

## Storage Classes

All concrete label storage classes extend `LabelProviderBase` [Diz.Core/model/LabelProvider.cs:78-87](), which provides `GetLabelName` and `GetLabelComment` as convenience wrappers over `GetLabel`.

### `LabelsCollection`

[Diz.Core/model/LabelProvider.cs:362-471]()

The basic dictionary-backed label store. Holds a `Dictionary<int, IAnnotationLabel>` keyed by SNES address. Implements `ILabelService`.

**Key operations:**

| Method | Behavior |
|--------|----------|
| `AddLabel(addr, label, overwrite)` | Adds if not present; removes first if `overwrite=true` |
| `AppendLabels(dict, smartMerge)` | Bulk-add; with `smartMerge=true`, merges non-empty fields into existing entries rather than failing |
| `SortLabels()` | Re-creates the dictionary ordered by address key |
| `DeleteAllLabels()` | Clears the dictionary |

`LabelsCollection` does **not** fire any change events — it is a passive store. Change notification lives in `LabelsServiceWithTemp`.

Sources: [Diz.Core/model/LabelProvider.cs:362-471]()

---

### `LabelsServiceWithTemp`

[Diz.Core/model/LabelProvider.cs:89-278]()

The primary label service exposed by `Data`. Wraps two `LabelsCollection` instances:

- **`NormalProvider`** — permanent, user-created labels. Serialized to disk.
- **`TemporaryProvider`** — auto-generated labels that only exist during a single export operation (e.g., auto-labeled code entry points created during trace log import). Marked `[XmlIgnore]` and never saved.

Fires `OnLabelChanged` after any mutation to the permanent store.

**Class relationship diagram:**

```mermaid
classDiagram
    class LabelsServiceWithTemp {
        -ILabelService NormalProvider
        -ILabelService TemporaryProvider
        -Dictionary cachedLabels
        -IMirroredLabelCacheSearch mirroredLabelCacheSearch
        +event OnLabelChanged
        +AddLabel(snesAddress, label, overwrite)
        +AddOrReplaceTemporaryLabel(snesAddress, label)
        +ClearTemporaryLabels()
        +LockLabelsCache()
        +UnlockLabelsCache()
        +GetLabel(snesAddress) IAnnotationLabel
        +IEnumerable Labels
    }
    class LabelsCollection {
        +Dictionary~int,IAnnotationLabel~ Labels
        +AddLabel()
        +AppendLabels()
        +SortLabels()
        +DeleteAllLabels()
        +GetLabel(snesAddress)
    }
    class LabelProviderBase {
        <<abstract>>
        +GetLabel(snesAddress)*
        +GetLabelName(snesAddress)
        +GetLabelComment(snesAddress)
    }
    class Data {
        +LabelsServiceWithTemp Labels
        +Dictionary LabelsSerialization
    }

    LabelProviderBase <|-- LabelsServiceWithTemp
    LabelProviderBase <|-- LabelsCollection
    LabelsServiceWithTemp o-- LabelsCollection : "NormalProvider"
    LabelsServiceWithTemp o-- LabelsCollection : "TemporaryProvider"
    Data o-- LabelsServiceWithTemp : "owns"
```

Sources: [Diz.Core/model/LabelProvider.cs:89-278](), [Diz.Core/model/snes/Data.cs:81-86](), [Diz.Core/model/snes/Data.cs:231-232]()

---

## Permanent vs. Temporary Labels

The two-tier model exists to support assembly export. During export, the `LogCreator` (see [Assembly Export](#7.2)) auto-generates labels for code and data addresses that the user hasn't yet named. These must be visible during the export run but must **not** be saved to the project file.

| Property | Permanent (`NormalProvider`) | Temporary (`TemporaryProvider`) |
|----------|-----------------------------|---------------------------------|
| User-created | Yes | No |
| Serialized to disk | Yes | No (`[XmlIgnore]`) |
| Added via | `AddLabel()` | `AddOrReplaceTemporaryLabel()` |
| Removed via | `RemoveLabel()` / `DeleteAllLabels()` | `ClearTemporaryLabels()` |
| Priority | Higher — always returned first | Lower — only used if no permanent label exists |

The guard in `AddOrReplaceTemporaryLabel` [Diz.Core/model/LabelProvider.cs:120-129]() ensures a temporary label can never silently shadow a permanent label: if `NormalProvider.GetLabel(snesAddress) != null`, the temporary add is skipped.

`GetLabel` [Diz.Core/model/LabelProvider.cs:169-175]() always returns the permanent label first, falling back to the temporary store only when no permanent entry exists at that address.

---

## Cache Lock / Unlock Mechanism

During assembly export, the full label collection is iterated many times. Calling `NormalProvider.Labels.Concat(TemporaryProvider.Labels)` for every lookup is prohibitively slow. The cache mechanism solves this.

```mermaid
sequenceDiagram
    participant "LogCreator" as exporter
    participant "LabelsServiceWithTemp" as svc
    participant "LabelsMirroredLabelCacheSearch" as cache

    exporter->>svc: "LockLabelsCache()"
    svc->>svc: "cachedLabels = ConcatNormalAndTempLabels().ToDictionary()"
    svc->>cache: "new LabelsMirroredLabelCacheSearch(cachedLabels)"
    svc-->>exporter: "cache locked"

    loop "per exported line"
        exporter->>svc: "GetLabel(snesAddress)"
        svc-->>exporter: "cachedLabels[snesAddress]"
        exporter->>cache: "SearchOptimizedForMirroredLabel(snesAddress)"
        cache-->>exporter: "(labelAddress, labelEntry)"
    end

    exporter->>svc: "UnlockLabelsCache()"
    svc->>svc: "cachedLabels = null"
    svc->>svc: "mirroredLabelCacheSearch = null"
```

**Rules enforced while the cache is locked:**
Any call to `AddLabel`, `RemoveLabel`, `DeleteAllLabels`, `AddOrReplaceTemporaryLabel`, `ClearTemporaryLabels`, `AppendLabels`, `SetAll`, or `SortLabels` will throw `InvalidOperationException("Cannot modify labels while cache is locked")`.

Sources: [Diz.Core/model/LabelProvider.cs:140-164](), [Diz.Core/model/LabelProvider.cs:120-138]()

---

## `LabelsMirroredLabelCacheSearch`

[Diz.Core/model/LabelProvider.cs:17-67]()

SNES memory has mirrored address regions: WRAM at `$7E`/`$7F` is accessible via page-zero mirrors in banks `$00`–`$3F`, and I/O registers have similar aliasing. When generating assembly output, the exporter must check whether a referenced address's label already exists at a different (mirrored) address, to avoid emitting redundant labels.

Naively searching all labels for every candidate address is O(N²). `LabelsMirroredLabelCacheSearch` pre-filters the full label set at lock time to include only:

- Labels that are **not** `+`/`-` relative labels (`RomUtil.IsValidPlusMinusLabel`)
- Labels that are **not** auto-generated prefixes: `UNREACH_`, `CODE_`, `DATA_`, `DATA8_`, `DATA16_`, `DATA24_`, `LOOSE_OP_`, `TEXT_`
- Labels whose address is a WRAM or I/O mirror (`RomUtil.GetWramAddressFromSnesAddress != -1` or `RomUtil.GetUnmirroredIoRegionFromBank != -1`)

This produces a small subset of the full label dictionary. `SearchOptimizedForMirroredLabel` then iterates only that subset, calling `RomUtil.AreLabelsSameMirror(snesAddress, kvp.Key)` to find a match.

```mermaid
flowchart TD
    A["Full label set\n(NormalProvider + TemporaryProvider)"] --> B["Filter pass at LockLabelsCache()"]
    B --> C{"Is WRAM or\nIO mirror address?"}
    C -- "No" --> D["Excluded"]
    C -- "Yes" --> E{"Auto-generated\nprefix?"}
    E -- "Yes\n(CODE_, DATA_, etc.)" --> D
    E -- "No" --> F{"Is +/- label?"}
    F -- "Yes" --> D
    F -- "No" --> G["Included in\nexporterLabelsSubset"]
    G --> H["LabelsMirroredLabelCacheSearch\n(small subset)"]
    H --> I["SearchOptimizedForMirroredLabel()\niterates subset only"]
```

Sources: [Diz.Core/model/LabelProvider.cs:17-67]()

---

## Integration with `Data`

`Data` [Diz.Core/model/snes/Data.cs:81-86]() constructs a `LabelsServiceWithTemp` in its constructor and exposes it as:

- `Data.Labels` — typed as `LabelsServiceWithTemp` (concrete, for internal use)
- `IData.Labels` — typed as `ILabelServiceWithTempLabels` (interface, for injection consumers)

For XML serialization, `Data` exposes `LabelsSerialization` [Diz.Core/model/snes/Data.cs:57-61]() — a plain `Dictionary<int, IAnnotationLabel>` property that gets/sets only the permanent (`NormalProvider`) labels. This property is what the XML serializer reads and writes; temporary labels are never persisted.

```mermaid
classDiagram
    class Data {
        +LabelsServiceWithTemp Labels
        +Dictionary LabelsSerialization
    }
    class IData {
        +ILabelServiceWithTempLabels Labels
    }
    class LabelsServiceWithTemp {
        +ILabelService NormalProvider
        +ILabelService TemporaryProvider
    }

    Data ..|> IData
    Data --> LabelsServiceWithTemp : "Labels (concrete)"
    IData --> ILabelServiceWithTempLabels : "Labels (interface)"
    Data ..> "Dictionary~int,IAnnotationLabel~" : "LabelsSerialization\n(serialization only)"
```

Sources: [Diz.Core/model/snes/Data.cs:57-86](), [Diz.Core/model/snes/Data.cs:231-232]()

---

## Summary: Responsibility Table

| Class / Interface | File | Role |
|---|---|---|
| `IAnnotationLabel` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Label data contract (name, comment, context mappings) |
| `IReadOnlyLabelProvider` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Read-only label lookup contract |
| `ILabelProvider` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Mutation contract (add, remove, set) |
| `ITemporaryLabelProvider` | `Diz.Core.Interfaces/ModelInterfaces.cs` | Temp label + cache lock/unlock contract |
| `ILabelServiceWithTempLabels` | `Diz.Core.Interfaces/ModelInterfaces.cs` | Combined service interface used by `IData` |
| `LabelProviderBase` | `Diz.Core/model/LabelProvider.cs` | Abstract base; `GetLabelName` / `GetLabelComment` helpers |
| `LabelsCollection` | `Diz.Core/model/LabelProvider.cs` | Dictionary-backed flat store; no event firing |
| `LabelsServiceWithTemp` | `Diz.Core/model/LabelProvider.cs` | Dual permanent+temp store; fires `OnLabelChanged`; manages cache |
| `LabelsMirroredLabelCacheSearch` | `Diz.Core/model/LabelProvider.cs` | Pre-filtered subset for fast mirrored-address label lookups |

---

