<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · extra page Resource Identity and Configuration Qualifiers · fetched 2026-11-16 -->

# Resource Identity and Configuration Qualifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResItem.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResItem.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar](brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar)

</details>



This leaf page details the internal representation of Android resource identities, type definitions, entry specifications, overlayable resource policies, and configuration qualifiers within Apktool's resource processing subsystem. It covers bit-packed resource identifiers, validation rules for obfuscated or malicious inputs, policy-based overlay constraints, and device configuration parameters.

## ResId Packing and Bit Manipulation

Android resource identifiers (`ResId`) are 32-bit integers structured into three distinct bit-fields: a package ID (bits 24–31), a type ID (bits 16–23), and an entry ID (bits 0–15). Apktool encapsulates these values in the `ResId` class (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:22-100]()`), which extends `Number` and implements `Comparable<ResId>` to support efficient caching and comparison.

The `ResId` class provides factory methods to instantiate identifiers from raw 32-bit integers or individual components, enforcing range assertions via `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:37-40]()`:

```java
public static ResId of(int pkgId, int typeId, int entryId) {
    assert (pkgId & 0xFF) == pkgId && (typeId & 0xFF) == typeId && (entryId & 0xFFFF) == entryId;
    return of((pkgId << 24) | (typeId << 16) | entryId);
}
```

To minimize memory overhead during large resource table parsing, `ResId` maintains a static cache map (`sCache`) that deduplicates instances (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:25-35]()`). Component extraction is performed via unsigned bit-shifting:
* `pkgId()`: Shifts right by 24 bits and masks with `0xFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:42-44]()`).
* `typeId()`: Shifts right by 16 bits and masks with `0xFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:46-48]()`).
* `entryId()`: Masks with `0xFFFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:50-52]()`).

### Diagram: Resource Identity Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["32-bit Resource ID"] --> B["Package ID (8-bit)"]
        A --> C["Type ID (8-bit)"]
        A --> D["Entry ID (16-bit)"]
    end

    subgraph "Code Entity Space"
        E["ResId.java"] --> F["ResId.of(int pkgId, int typeId, int entryId)"]
        F --> G["ResId.pkgId() >>> 24 & 0xFF"]
        F --> H["ResId.typeId() >>> 16 & 0xFF"]
        F --> I["ResId.entryId() & 0xFFFF"]
        F --> J["sCache (HashMap<Integer, ResId>)"]
    end

    B --> F
    C --> F
    D --> F
```
Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java`

---

## Resource Type Specifications and Types

Resource types in an APK are managed via `ResTypeSpec` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:26-148]()`) and `ResType` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java:23-85]()`). A `ResTypeSpec` represents the specification of a resource type within a package (e.g., `layout`, `string`, `drawable`), defining its ID, name, and whether it represents a bag structure (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:38-105]()`).

### Type Validation and Security

Because obfuscated or malicious APKs may contain invalid or malformed type names, `ResTypeSpec` validates type names against a strict whitelist via `isValidTypeName(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:50-80]()`). If a type name fails validation, Apktool falls back to a deterministic format: `invalid%02X` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:47]`).

Standard type formats are mapped statically in `STANDARD_TYPE_FORMATS` to validate value compatibility through `isValueCompatible(ResItem)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:27-36, 107-122]()`).

`ResType` associates a `ResTypeSpec` with a specific device configuration (`ResConfig`) and an optional feature flag (`FeatureFlag`) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java:23-33]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java`

---

## Resource Entries and Entry Specifications

`ResEntrySpec` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:19-103]()`) defines the specification of an individual resource entry within a `ResTypeSpec`, tracking its local entry ID, its computed `ResId`, and its name.

### Entry Name Sanitization

To prevent parsing errors during XML generation and source reconstruction, `ResEntrySpec` inspects entry names using `isValidEntryName(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:37-55]()`). Entry names must:
1. Not be empty (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:39-42]()`).
2. Start with a valid Java identifier start character (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:44-46]()`).
3. Contain only valid Java identifier parts, periods (`.`), or hyphens (`-`) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:48-53]()`).

If an entry name violates these constraints (e.g., due to obfuscation or empty strings in the key string pool), Apktool prefixes the entry with `RENAMED_PREFIX` followed by its `ResId` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:34]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java`

---

## Overlayable Resources

Android runtime resource overlay (RRO) configurations are modeled by `ResOverlayable` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:28-213]()`). It groups resource entries into security policies that dictate which system or vendor partitions are permitted to overlay specific resources.

### Policy Flags and Serialization

`ResOverlayable` supports bitwise policy flags such as `FLAG_PUBLIC`, `FLAG_SYSTEM_PARTITION`, `FLAG_VENDOR_PARTITION`, `FLAG_SIGNATURE`, and `FLAG_ACTOR_SIGNATURE` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:31-48]()`). 

During resource decoding, policies are serialized into `<overlayable>` XML structures via `serializeToXml(XmlSerializer)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:79-111]()`). Entries referenced by `ResId` arrays within each policy are resolved back to their corresponding `ResEntrySpec` objects using `mPackage.getEntrySpec(...)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:132-162]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java`

---

## Configuration Qualifiers and SDK Version Parsing

Device configurations are represented by `ResConfig` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java:22-711]()`), which mirrors the Android `ResTable_config` structure. It defines constants for device metrics including screen orientation, touchscreens, densities (`DENSITY_LOW`, `DENSITY_MEDIUM`, `DENSITY_HIGH`, `DENSITY_XHIGH`, `DENSITY_XXHIGH`, `DENSITY_XXXHIGH`), keyboard types, navigation modes, UI mode types (including MIUI extensions like `UI_MODE_TYPE_GODZILLAUI`), and SDK version thresholds (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java:22-148]()`).

### SDK Version Resolution

SDK version parsing is handled by `SdkInfo.toSdkVersionInt(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:149-194]()`). This function translates standard Android SDK level strings and codenames into integer constants:
* Codenames like `"Base"`, `"Cupcake"`, `"Froyo"`, `"Gingerbread"`, `"Honeycomb"`, `"IceCreamSandwich"`, `"JellyBean"`, `"KitKat"`, `"Lollipop"`, `"Marshmallow"`, `"Nougat"`, `"O"`, `"P"`, `"Q"`, `"R"`, `"S"`, `"Tiramisu"`, `"UpsideDownCake"`, `"VanillaIceCream"`, and `"Baklava"` map to their respective version integers (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:169-194]()`).
* Development indicators like `"SDK_CUR_DEVELOPMENT"` map to `SdkInfo.SDK_CUR_DEVELOPMENT` (10,000) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:63]()`).
* Numeric strings are parsed via `Long.parseLong` with bounds checking (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:155-167]()`).

### Diagram: Configuration and Overlay Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Device Configuration (Locale, Density, SDK)"] --> N2["Runtime Overlay Policy"]
        N3["SDK Codenames (Tiramisu, UpsideDownCake)"] --> N4["Target SDK Version Bounds"]
    end

    subgraph "Code Entity Space"
        E1["ResConfig.java"] --> E2["Density & UI Mode Constants"]
        E3["SdkInfo.java"] --> E4["toSdkVersionInt(String)"]
        E5["ResOverlayable.java"] --> E6["Policy Flags & serializeToXml()"]
    end

    N1 --> E1
    N2 --> E5
    N3 --> E4
    N4 --> E3
```
Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java`

---

