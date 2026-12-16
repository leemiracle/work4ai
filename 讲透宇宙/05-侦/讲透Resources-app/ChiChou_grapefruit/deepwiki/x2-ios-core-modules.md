<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · extra page iOS Core Modules · fetched 2026-11-16 -->

# iOS Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/fruity/modules/cookies.ts](agent/src/fruity/modules/cookies.ts)
- [agent/src/fruity/modules/fs.ts](agent/src/fruity/modules/fs.ts)
- [agent/src/fruity/modules/info.ts](agent/src/fruity/modules/info.ts)
- [agent/src/fruity/modules/keychain.ts](agent/src/fruity/modules/keychain.ts)
- [agent/src/fruity/modules/userdefaults.ts](agent/src/fruity/modules/userdefaults.ts)

</details>



This page documents the five iOS-specific data-access modules that make up the core of the Fruity agent's runtime data layer: `fs`, `info`, `keychain`, `cookies`, and `userdefaults`. These modules run inside the target iOS process and are invoked through the Fruity RPC router.

For details on how these modules are registered and exposed to the server, see the iOS Agent overview [6.1](). For the introspection-oriented modules (class dump, WebView, JSContext), see [6.1.2](). For the network interception layer, see [6.1.3]().

---

## Module Map

**Module map: iOS Core Modules**

```mermaid
graph TD
    router["fruity/router.ts\n(module registry)"]

    router --> fs["fs\nagent/src/fruity/modules/fs.ts"]
    router --> info["info\nagent/src/fruity/modules/info.ts"]
    router --> keychain["keychain\nagent/src/fruity/modules/keychain.ts"]
    router --> cookies["cookies\nagent/src/fruity/modules/cookies.ts"]
    router --> userdefaults["userdefaults\nagent/src/fruity/modules/userdefaults.ts"]

    fs --> NSFileManager["ObjC.classes.NSFileManager"]
    fs --> posix["lib/posix.js\n(isWritable, rename)"]
    fs --> plistLib["fruity/lib/plist.js\n(dump)"]

    info --> NSBundle["ObjC.classes.NSBundle"]
    info --> NSProcess["Process (Frida built-in)"]

    keychain --> Security["Security.framework\n(SecItemCopyMatching, SecItemDelete)"]
    keychain --> securityApi["fruity/native/security.js\n(getSecurityApi)"]

    cookies --> NSHTTPCookieStorage["ObjC.classes.NSHTTPCookieStorage"]

    userdefaults --> NSUserDefaults["ObjC.classes.NSUserDefaults"]
```

Sources: [agent/src/fruity/modules/fs.ts:1-12](), [agent/src/fruity/modules/info.ts:1-11](), [agent/src/fruity/modules/keychain.ts:1-9](), [agent/src/fruity/modules/cookies.ts:1-13](), [agent/src/fruity/modules/userdefaults.ts:1-12]()

---

## `fs` — File System

**File:** `agent/src/fruity/modules/fs.ts`

The `fs` module provides file system access within the target app's sandbox. It mixes ObjC bridge calls (for operations that require `NSFileManager` semantics) with Node-style POSIX calls from Frida's built-in `fs` module (for directory listing, to avoid a memory leak observed with the ObjC dictionary API).

### Key Types

| Type | Purpose |
|---|---|
| `MetaData` | Metadata for a single directory entry (name, dir, size, protection, symlink, created) |
| `DirectoryListing` | Result of `ls()` — wraps `cwd`, `writable` flag, and an array of `MetaData` |
| `FileAttributes` | Full NSFileManager attribute set from `attrs()` — maps ObjC keys to JS types |

[agent/src/fruity/modules/fs.ts:50-80]()

### `roots()` — Sandbox Root Paths

[agent/src/fruity/modules/fs.ts:62-74]()

Returns a `Roots` object containing the `home` (tilde-expanded via `NSString.stringByExpandingTildeInPath`) and `bundle` (from `NSBundle.mainBundle().bundlePath()`). Result is cached after first call. The `RootType` values `'~'` and `'!'` used in the GUI map to these two roots; see [5.3]().

### Exported Functions

| Function | ObjC/POSIX API Used | Notes |
|---|---|---|
| `ls(path)` | `readdirSync` + `lstatSync` | Hidden files (`.` prefix) are skipped. Returns `DirectoryListing`. |
| `rm(path)` | `NSFileManager.removeItemAtPath_error_` | Throws on ObjC error via `throwsError`. |
| `cp(src, dst)` | `NSFileManager.copyItemAtPath_toPath_error_` | Throws on ObjC error. |
| `mv(src, dst)` | `posix.rename` | Direct POSIX rename, not ObjC. |
| `attrs(path)` | `NSFileManager.attributesOfItemAtPath_error_` | Returns typed `FileAttributes` object. |
| `plist(path)` | `NSDictionary.dictionaryWithContentsOfFile_` + `dump()` | Deserializes a plist file. |
| `text(path)` | `NSString.stringWithContentsOfFile_encoding_error_` | UTF-8 only (`NSUTF8StringEncoding = 4`). |
| `data(path)` | `NSData.dataWithContentsOfFile_` | Returns raw `ArrayBuffer` or `null`. |
| `preview(path)` | `NSFileHandle.fileHandleForReadingAtPath_` | Reads first 1 MB via `readDataOfLength_`. |
| `mkdirp(p)` | `NSFileManager.createDirectoryAtPath_withIntermediateDirectories_attributes_error_` | Creates all intermediate directories. |
| `saveText(path, text)` | `NSString.writeToFile_atomically_encoding_error_` | Atomic write, UTF-8. |
| `access(path)` | `posix.isWritable` | Returns boolean. |

[agent/src/fruity/modules/fs.ts:89-256]()

### `throwsError` Helper

[agent/src/fruity/modules/fs.ts:38-48]()

A generic wrapper that allocates an ObjC `NSError**` pointer, invokes the provided function, and raises a JavaScript `Error` using `localizedDescription()` if the error pointer is non-null. Used by `rm`, `cp`, `mkdirp`, `attrs`, and `text`.

### `NS_FILE_ATTR_KEYS` Mapping

[agent/src/fruity/modules/fs.ts:149-168]()

A compile-time mapping from ObjC attribute key constants (e.g., `NSFileCreationDate`) to JavaScript property names (e.g., `created`). This drives the `attrs()` function's result shape via TypeScript mapped types.

---

## `info` — App and Process Information

**File:** `agent/src/fruity/modules/info.ts`

The `info` module exposes static metadata about the running app bundle and the Frida process context.

### Exported Functions

| Function | Returns | Source |
|---|---|---|
| `basics()` | `BasicInfo` | Bundle ID, display name, paths, version strings, home/tmp dirs |
| `urls()` | `URLScheme[]` | Registered URL schemes from `CFBundleURLTypes` |
| `plist()` | Serialized plist | Full `Info.plist` via `dump(NSBundle.mainBundle().infoDictionary())` |
| `processInfo()` | `ProcessInfo` | Platform, arch, pointerSize, pageSize from Frida's `Process` global |

[agent/src/fruity/modules/info.ts:57-116]()

### `BasicInfo` Shape

[agent/src/fruity/modules/info.ts:18-28]()

```
BasicInfo {
  tmp      — Process.getTmpDir()
  home     — Process.getHomeDir()
  id       — bundleIdentifier
  label    — CFBundleDisplayName / CFBundleName / CFBundleAlternateNames
  path     — bundlePath
  main     — executablePath
  version  — CFBundleVersion
  semVer   — CFBundleShortVersionString
  minOS    — MinimumOSVersion
}
```

`getLabel()` [agent/src/fruity/modules/info.ts:30-40]() tries keys in order: `CFBundleDisplayName`, `CFBundleName`, then `CFBundleAlternateNames.firstObject`, falling back to `"N/A"`.

### `URLScheme` Shape

[agent/src/fruity/modules/info.ts:12-16]()

Maps raw `CFBundleURLTypes` dictionary entries (`CFBundleURLName`, `CFBundleURLSchemes`, `CFBundleTypeRole`) to a typed `URLScheme` object.

---

## `keychain` — Keychain Access

**File:** `agent/src/fruity/modules/keychain.ts`

The `keychain` module queries the iOS Security framework via native function calls wrapped in `getSecurityApi()` from `agent/src/fruity/native/security.ts`.

### Keychain Item Classes

[agent/src/fruity/modules/keychain.ts:11-16]()

The `kSecClasses` object maps four symbolic names to their Security framework pointer constants:

| Key | Constant |
|---|---|
| `id` | `kSecClassIdentity` |
| `cert` | `kSecClassCertificate` |
| `generic` | `kSecClassGenericPassword` |
| `internet` | `kSecClassInternetPassword` |

### `KeyChainItem` Interface

[agent/src/fruity/modules/keychain.ts:34-56]()

All fields are optional and map to Security framework attributes:

| Field | Attribute |
|---|---|
| `clazz` | Symbolic class name (`generic`, `internet`, etc.) |
| `entitlementGroup` | `kSecAttrAccessGroup` |
| `service` | `kSecAttrService` |
| `account` | `kSecAttrAccount` (decoded from `NSData` if needed) |
| `label` | `kSecAttrLabel` |
| `data` | `kSecValueData` as UTF-8 string |
| `raw` | `kSecValueData` base64-encoded |
| `acl` | Parsed ACL flags string |
| `prot` | `kSecAttrAccessible` constant name |

### `list(withBiometricId?)` Function

[agent/src/fruity/modules/keychain.ts:170-250]()

Iterates over all four keychain classes. For each class, builds a query `NSMutableDictionary` with `kSecReturnAttributes`, `kSecReturnData`, `kSecReturnRef`, and `kSecMatchLimitAll`. When `withBiometricId` is `false` (the default), sets `kSecUseAuthenticationUIFail` to skip items that require biometric prompts. Calls `SecItemCopyMatching` via the native API bridge, then maps each result to a `KeyChainItem`.

**ACL parsing flow:**

```mermaid
flowchart TD
    A["list() iterates items"] --> B["item.objectForKey_(kSecAttrAccessControl)"]
    B --> C{"access != null?"}
    C -- Yes --> D["dumpACL(item)"]
    C -- No --> E["acl = undefined"]
    D --> F["SecAccessControlGetRequirePassword"]
    D --> G["SecAccessControlGetConstraints"]
    G --> H["Parse kAKSKeyOp*, kACMKeyAcl* keys"]
    H --> I["Yield human-readable flags\ne.g. kSecAccessControlBiometryAny"]
    I --> J["readable.acl = flags.join(' | ')"]
```

[agent/src/fruity/modules/keychain.ts:67-155]()

### `remove(service, account)` Function

[agent/src/fruity/modules/keychain.ts:157-168]()

Deletes a generic password item by `service`+`account`. Throws a typed error for `errSecItemNotFound` (`-25300`).

Sources: [agent/src/fruity/modules/keychain.ts:1-251]()

---

## `cookies` — HTTP Cookie Management

**File:** `agent/src/fruity/modules/cookies.ts`

The `cookies` module operates on `NSHTTPCookieStorage.sharedHTTPCookieStorage()`. All operations are in-process and affect the shared cookie jar for the current `NSURLSession` configuration.

### `Cookie` Interface

[agent/src/fruity/modules/cookies.ts:21-35]()

| Field | Type | Notes |
|---|---|---|
| `name` | `string` | |
| `value` | `string` | |
| `domain` | `string` | |
| `path` | `string` | |
| `version` | `number` | |
| `expiresDate` | `Date \| null` | |
| `isSecure` | `boolean` | |
| `isHTTPOnly` | `boolean` | |
| `portList` | `number[]` | |
| `isSessionOnly` | `boolean` | |
| `sameSitePolicy` | `string?` | Only read if `respondsToSelector_("sameSitePolicy")` |

### Exported Functions

| Function | Description |
|---|---|
| `list()` | Returns all cookies as `Cookie[]` |
| `add(cookie)` | Converts `Cookie` → `NSHTTPCookie` via `NSCookieFromJS`, calls `setCookie_` |
| `update(predicate, field, value)` | Finds a cookie matching `CookiePredicate`, mutates `expiresDate` or `value` field, re-inserts |
| `remove(predicate)` | Finds and calls `deleteCookie_` |
| `clear()` | Calls `removeCookiesSinceDate_` with epoch `0` |

[agent/src/fruity/modules/cookies.ts:187-258]()

### Property Key Resolution

[agent/src/fruity/modules/cookies.ts:37-43]()

`PropertyKey(suffix)` looks up `NSHTTPCookie<suffix>` in the `Foundation` module's export table and wraps the pointer as an `NSString`. This provides the canonical ObjC property dictionary keys used by `NSHTTPCookie.cookieWithProperties_`.

### `NSCookieFromJS` / `JSCookieFromNS`

[agent/src/fruity/modules/cookies.ts:45-149]()

Two conversion functions handle the translation between the JavaScript `Cookie` interface and `NSHTTPCookie` objects. `JSCookieFromNS` guards `sameSitePolicy` access with `respondsToSelector_` since the method is not available on older iOS versions.

---

## `userdefaults` — NSUserDefaults

**File:** `agent/src/fruity/modules/userdefaults.ts`

The `userdefaults` module wraps `NSUserDefaults.standardUserDefaults()` for reading and writing the standard defaults database.

### Supported Value Types

Per the Apple documentation comment in the source [agent/src/fruity/modules/userdefaults.ts:15-20](), defaults values must be property list types. The module maps these to a `UserDefaultsType` discriminant:

| `UserDefaultsType` | ObjC Class |
|---|---|
| `"data"` | `NSData` |
| `"string"` | `NSString` |
| `"number"` | `NSNumber` |
| `"date"` | `NSDate` |
| `"array"` | `NSArray` |
| `"dict"` | `NSDictionary` |

[agent/src/fruity/modules/userdefaults.ts:22-36]()

### `UserDefaultsEntry` / `UserDefaultsDict`

[agent/src/fruity/modules/userdefaults.ts:37-46]()

Each entry carries three fields:
- `type`: one of the `UserDefaultsType` values above
- `readable`: the result of `.toString()` on the ObjC object
- `value`: the result of `toJS(value)` from the ObjC bridge

### Exported Functions

| Function | Description |
|---|---|
| `enumerate()` | Calls `dictionaryRepresentation()`, iterates all keys, returns `UserDefaultsDict` |
| `update(key, value)` | Updates `NSString` (string), `NSDate` (timestamp ms), or `NSData` (base64 string). Throws on type mismatch or unsupported type. |
| `remove(key)` | Calls `removeObjectForKey_`. No existence check required. |

[agent/src/fruity/modules/userdefaults.ts:74-145]()

### `update()` Type Dispatch

[agent/src/fruity/modules/userdefaults.ts:104-140]()

The `update` function reads the current value of the key to determine its ObjC class before writing. Only three type updates are supported:

```mermaid
flowchart TD
    update["update(key, value)"]
    update --> check["objectForKey_(key)"]
    check --> nsstring{"isKindOfClass NSString\nAND value is string"}
    check --> nsdate{"isKindOfClass NSDate\nAND value is number"}
    check --> nsdata{"isKindOfClass NSData\nAND value is string"}
    nsstring --> setString["setObject_forKey_(value, key)"]
    nsdate --> setDate["NSDate.dateWithTimeIntervalSince1970_(value)\nsetObject_forKey_(nsDate, key)"]
    nsdata --> setData["NSData.alloc.initWithBase64EncodedString_options_(value, 0)\nsetObject_forKey_(nsData, key)"]
    nsstring -- "no" --> err["throw Error: type mismatch\nor unsupported type"]
    nsdate -- "no" --> err
    nsdata -- "no" --> err
```

> **Note:** `NSNumber` and `Boolean` are explicitly unsupported for updates — the comment at [agent/src/fruity/modules/userdefaults.ts:97-102]() explains that `NSNumber`/`BOOL` cannot be reliably distinguished at runtime.

Sources: [agent/src/fruity/modules/userdefaults.ts:1-147]()

---

## Cross-Module Data Flow

**Data-access call flow from GUI to ObjC runtime**

```mermaid
sequenceDiagram
    participant GUI as "Web GUI"
    participant Server as "Backend (src/session.ts)"
    participant Agent as "fruity/index.ts\n(rpc.exports.invoke)"
    participant Router as "fruity/router.ts"
    participant Mod as "Core Module\n(fs / info / keychain / cookies / userdefaults)"
    participant ObjC as "ObjC Runtime / Security.framework"

    GUI->>Server: "Socket.IO RPC call\ne.g. fruity.fs.ls(path)"
    Server->>Agent: "Frida RPC invoke('fs', 'ls', [path])"
    Agent->>Router: "router.dispatch('fs', 'ls', args)"
    Router->>Mod: "fs.ls(path)"
    Mod->>ObjC: "readdirSync / NSFileManager / SecItemCopyMatching / etc."
    ObjC-->>Mod: "Raw ObjC objects / POSIX results"
    Mod-->>Router: "Serializable JS value"
    Router-->>Agent: "return value"
    Agent-->>Server: "RPC result"
    Server-->>GUI: "Resolved promise"
```

Sources: [agent/src/fruity/modules/fs.ts:1-12](), [agent/src/fruity/modules/keychain.ts:1-9](), [agent/src/fruity/modules/info.ts:1-11](), [agent/src/fruity/modules/cookies.ts:1-13](), [agent/src/fruity/modules/userdefaults.ts:1-12]()

---

