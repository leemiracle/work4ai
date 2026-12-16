<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 4 SDK Integration Pipeline (PackageTool) · fetched 2026-11-16 -->

# SDK Integration Pipeline (PackageTool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)

</details>



## Purpose and Scope

This page covers the `PackageTool` system: its role in injecting one or more third-party SDKs into an existing APK, the data model that drives it (`BuildConfig`/`SDKConfig`), and the ordered sequence of operations in `PackageTool.build()`. The pipeline is the most complex subsystem in the codebase and coordinates nearly every core facility.

Related pages:
- For the individual APK operations (`decompile`, `recompile`, `signApk`) called by this pipeline, see [Core APK Operations](#3).
- For the manifest merging internals, see [Manifest Merging](#4.2).
- For resource and asset merging details, see [Resource and Asset Merging](#4.3).
- For `FileConfigTool` and `SmaliTool`, see [File Configuration and Smali Modification](#4.4).

---

## Overview

`PackageTool` takes a base APK and a list of SDK packages, decompiles the APK, injects each SDK's code, resources, assets, and manifest entries, then recompiles and signs the result. It is parameterized entirely through a `BuildConfig` object.

**Entry point:** `PackageTool.build(BuildConfig buildConfig)`
[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

---

## Data Model

### BuildConfig Fields

`BuildConfig` is a plain-data inner class of `PackageTool` with public fields. All pipeline behavior is driven by these fields.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:257-278]()

| Field | Type | Role |
|---|---|---|
| `apk` | `File` | Source APK to be repackaged |
| `sdkList` | `SDKConfig[]` | Ordered list of SDKs to inject |
| `packageName` | `String` | Override package name (applicationId) |
| `icon` | `File` | Replacement app icon PNG |
| `label` | `String` | Replacement app label string |
| `keystoreConfig` | `KeystoreConfig` | Signing credentials |
| `copyFile` | `Map<File,String>` | Arbitrary extra files to copy into decompile dir |
| `assetsFileList` | `Map<File,String>` | Extra assets copied to `assets/` in decompile dir |
| `abiFilters` | `String[]` | Keep only listed ABI directories under `lib/` |
| `signatureMethod` | `String` | `"V1"` or `"V2"` (default) |
| `landscape` | `boolean` | Select landscape vs. portrait SDK manifest variant |
| `targetSdkVersion` | `String` | Written to `apktool.yml` before recompile |
| `versionCode` | `String` | Override version code |
| `versionName` | `String` | Override version name |
| `applicationName` | `String` | SDK Application subclass name |
| `overrideApplication` | `boolean` | Replace rather than extend existing Application class |
| `suffix` | `String` | Appended to signed APK filename |
| `channel` | `String` | Channel tag (currently stored, not directly consumed by `build()`) |
| `apkSigner` | `File` | Path to `apksigner` binary for V2 signing |

### SDKConfig Fields

Each entry in `sdkList` is an `SDKConfig`, which identifies one SDK directory and its per-SDK overrides.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:243-255]()

| Field | Type | Role |
|---|---|---|
| `path` | `File` | Root directory of the SDK package |
| `metaData` | `Map<String,String>` | `<meta-data>` entries to inject into manifest |
| `placeHolderValues` | `Map<String,String>` | Manifest placeholder substitution map |
| `assetsFileList` | `Map<File,String>` | Per-SDK additional assets |
| `fileConfig` | `FileConfig` | Key/value replacements to apply to a specific file |
| `splashSetting` | `ManifestCombiner.SplashSetting` | Splash screen injection config |

An SDK directory is expected to contain this layout:

```
<sdk.path>/
  AndroidManifest.xml          # landscape or default manifest
  AndroidManifest-port.xml     # portrait manifest (optional)
  jar/                         # .jar files → converted to smali
  smali/                       # pre-built smali files
  smali_lib/                   # additional smali files
  assets/                      # assets to merge
  res/                         # resources to merge
  appcompat-v7_res/            # fallback appcompat resources
  lib/                         # native .so files per ABI
```

---

## Pipeline: `PackageTool.build()`

**Figure 1 — `build()` execution sequence**

```mermaid
flowchart TD
    BC["BuildConfig"] --> build["PackageTool.build()"]

    build --> step1["1. Clean decompile dir\nFileHelper.delete(decompileDir)"]
    step1 --> step2["2. Decompile APK\nApkToolPlus.decompile()"]
    step2 --> step3["3. ABI filter\ndelete non-matching lib/ subdirs"]
    step3 --> step4["4. Copy top-level assets\nbuildConfig.assetsFileList"]
    step4 --> step5["5. Merge each SDK\nmergeSDK() per sdkList entry"]
    step5 --> step6["6. Copy extra files\ncopyFile(decompileDir, buildConfig.copyFile)"]
    step6 --> step7["7. Set targetSdkVersion\nApkToolYml.setTargetVersion().save()"]
    step7 --> step8["8. Recompile APK\nApkToolPlus.recompile()"]
    step8 --> step9["9. Sign APK\nsignApk() or signApkV2()"]
    step9 --> out["Output: name_signed[_suffix].apk"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

### Step-by-step notes

**Step 1–2: Decompile**

The source APK is decompiled with `--only-main-classes` and `-f` (force overwrite). Output directory is `<apk_parent>/<apk_name_no_suffix>/`.

**Step 3: ABI filtering**

If `buildConfig.abiFilters` is non-empty, every subdirectory of `lib/` whose name is not in the filter list is deleted. This trims native libraries down to the target ABI set.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:184-200]()

**Step 4: Top-level asset copy**

`buildConfig.assetsFileList` maps source `File` → relative destination path inside `assets/`. Each entry is copied with `FileHelper.copyFile()`.

**Step 5: SDK merge loop**

`mergeSDK()` is called once per `SDKConfig` in `sdkList` order. This is where the bulk of injection occurs (see below).

**Step 6: Extra file copy**

`buildConfig.copyFile` is a `Map<File,String>`. Each entry copies a source file into the decompile directory at the given relative path.

**Step 7: targetSdkVersion**

If `buildConfig.targetSdkVersion` is set, `ApkToolYml` reads `apktool.yml`, calls `setTargetVersion()`, and saves it before recompile.

**Step 8–9: Recompile and sign**

`ApkToolPlus.recompile()` rebuilds the APK. If `keystoreConfig` is set, the unsigned build artifact is signed using either V1 (`jarsigner`) or V2 (`apksigner`) depending on `buildConfig.signatureMethod`. The intermediate recompile artifact is deleted after signing.

---

## `mergeSDK()` Detail

**Figure 2 — `mergeSDK()` internal flow**

```mermaid
flowchart TD
    sdk["SDKConfig"] --> msdk["mergeSDK(sdk, buildConfig, decompileDir)"]

    msdk --> j2s["jar2smali()\nconvert sdk/jar/*.jar → sdk/smali/"]
    j2s --> mf["Select manifest\nAndroidManifest.xml or AndroidManifest-port.xml"]
    mf --> mc["ManifestCombiner.combine()\nmerge SDK manifest into decompile dir"]
    mc --> cs["FileHelper.copyDir()\ncopy smali/ + smali_lib/ into decompile smali/"]
    cs --> ca["FileHelper.copyDir()\ncopy sdk/assets/ into decompile assets/"]
    ca --> caf["Copy sdk.assetsFileList entries"]
    caf --> cr["ResMerger.copyRes()\ncopy sdk/res/ into decompile res/"]
    cr --> sn["ResMerger.setString()\nset app_name in res/values/strings.xml"]
    sn --> av7["ResMerger.copyRes()\ncopy appcompat-v7_res/ if !hasSupportV7()"]
    av7 --> so["ResMerger.copySo()\ncopy sdk/lib/ into decompile lib/"]
    so --> fc["FileConfigTool.setParams().save()\nif sdk.fileConfig != null"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:37-143]()

### Manifest selection

The `buildConfig.landscape` flag controls which manifest file is loaded from the SDK directory:

| `landscape` | File tried first | Fallback |
|---|---|---|
| `true` | `AndroidManifest.xml` | — |
| `false` | `AndroidManifest-port.xml` | `AndroidManifest.xml` |

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:46-53]()

### ManifestCombiner configuration

A new `ManifestCombiner` is constructed for every SDK merge, targeting the decompiled directory's `AndroidManifest.xml` as both main file and output.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:58-97]()

The following setters are called conditionally:

| Condition | Setter called |
|---|---|
| Always | `setApplicationId(buildConfig.packageName)` |
| Always | `setLabel(buildConfig.label)` |
| `sdk.splashSetting != null` | `setSplashSetting(sdk.splashSetting)` |
| `buildConfig.versionCode` non-empty | `setVersionCode()` |
| `buildConfig.versionName` non-empty | `setVersionName()` |
| `buildConfig.applicationName` non-empty | `setApplicationName(name, overrideApplication)` |
| `sdk.metaData` non-empty | `setMetadata(sdk.metaData)` |
| `sdk.placeHolderValues` non-empty | `setPlaceHolderValues(sdk.placeHolderValues)` |
| `buildConfig.icon != null` | `setIcon("@mipmap/<appIconName>")` + file copy |

### Icon injection

When `buildConfig.icon` is set, the icon PNG is copied directly to `res/mipmap-xxxhdpi-v4/<appIconName>.png` inside the decompile directory, and `ManifestCombiner.setIcon()` updates the manifest attribute.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:91-94]()

### AppCompat V7 detection

Before copying appcompat resources, `hasSupportV7()` reads `res/values/styles.xml` from the decompile directory and checks for the string `Theme.AppCompat.Light.NoActionBar`. If found, the appcompat copy is skipped.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:145-156]()

---

## Key Classes and Their Roles

**Figure 3 — Class relationships in the PackageTool package**

```mermaid
classDiagram
    class PackageTool {
        +String appIconName
        +build(BuildConfig)
        -mergeSDK(SDKConfig, BuildConfig, File)
        -jar2smali(File jarDir, File smaliDir)
        -hasSupportV7(File decompileDir) bool
        +copyFile(File decompileDir, Map)
    }

    class BuildConfig {
        +File apk
        +SDKConfig[] sdkList
        +String packageName
        +File icon
        +String label
        +KeystoreConfig keystoreConfig
        +Map copyFile
        +Map assetsFileList
        +String[] abiFilters
        +String signatureMethod
        +String targetSdkVersion
        +boolean landscape
        +boolean overrideApplication
        +String applicationName
        +String suffix
        +File apkSigner
    }

    class SDKConfig {
        +File path
        +Map metaData
        +Map placeHolderValues
        +Map assetsFileList
        +FileConfig fileConfig
        +SplashSetting splashSetting
    }

    class FileConfig {
        +String path
        +Map config
    }

    class ManifestCombiner {
        +combine() bool
        +setApplicationId(String)
        +setApplicationName(String, bool)
        +setIcon(String)
        +setLabel(String)
        +setVersionCode(String)
        +setVersionName(String)
        +setMetadata(Map)
        +setPlaceHolderValues(Map)
        +setSplashSetting(SplashSetting)
        +setSmaliDir(File)
    }

    class FileConfigTool {
        +setParam(String, String)
        +setParams(Map)
        +save()
    }

    class ApkToolPlus {
        +decompile(File, File, Callback)
        +recompile(File, File, Callback)
        +jar2smali(File, File)
        +signApk(File, File, KeystoreConfig)
        +signApkV2(File, File, File, KeystoreConfig)
    }

    class ApkToolYml {
        +setTargetVersion(String)
        +save()
    }

    PackageTool --> BuildConfig
    BuildConfig --> SDKConfig
    SDKConfig --> FileConfig
    PackageTool --> ManifestCombiner
    PackageTool --> FileConfigTool
    PackageTool --> ApkToolPlus
    PackageTool --> ApkToolYml
```

Sources:
[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:1-280]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:1-527]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:1-41]()
[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:1-498]()

---

## Output File Naming

The following naming convention is used, all relative to the source APK's parent directory:

| File | Name pattern |
|---|---|
| Decompile directory | `<name>/` |
| Recompiled APK | `<name>_recompile.apk` |
| Signed APK | `<name>_signed.apk` or `<name>_signed_<suffix>.apk` |

Where `<name>` is the APK filename without extension (`FileHelper.getNoSuffixName(buildConfig.apk)`).

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:170-176]()

---

## Signing Dispatch

Signing only occurs if `buildConfig.keystoreConfig` is non-null. The method is chosen by `buildConfig.signatureMethod`:

```
if signatureMethod == "V1" (case-insensitive):
    ApkToolPlus.signApk(recompileApk, signedApk, keystoreConfig)
else:
    ApkToolPlus.signApkV2(apkSigner, recompileApk, signedApk, keystoreConfig)
```

The recompile artifact (`<name>_recompile.apk`) is deleted after the signed output is produced.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:228-240]()

For details on the signing implementations, see [APK Signing](#3.2).

---

