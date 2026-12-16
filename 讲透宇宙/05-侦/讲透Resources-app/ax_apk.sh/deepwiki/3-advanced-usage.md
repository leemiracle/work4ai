<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 3 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



This document covers advanced usage scenarios and techniques for apk.sh beyond basic command operations. These include working with split APKs, configuring Frida Gadget for dynamic instrumentation, customizing network security settings, and performing direct bytecode manipulation. For basic command syntax and examples, refer to the [Command Reference](#2).

## Working with Split APKs

Modern Android apps often use Android App Bundles (AAB), which are delivered to devices as split APKs. The `apk.sh pull` command can automatically detect and handle these split APKs.

### Split APK Detection and Combining

```mermaid
flowchart TD
    A["adb shell pm path"] --> B["apk_pull function"]
    B --> C{"Multiple APKs?"}
    C -->|No| D["Pull single APK file"]
    C -->|Yes| E["Create split_dir"]
    E --> F["Pull all split APKs"]
    F --> G["Decode all APKs"]
    G --> H["Copy files from splits to base APK"]
    H --> I["Fix resource identifiers"]
    I --> J["Disable APK splitting in manifest"]
    J --> K["Build combined APK"]
    K --> L["Sign APK"]
```

The process involves:

1. Detecting if a package consists of multiple APK files
2. Creating a directory for the split APKs
3. Pulling all APKs from the device
4. Decoding all APKs with `apktool` using `--resource-mode dummy`
5. Copying non-XML resources from split APKs to the base APK
6. Fixing resource identifiers that use APKTOOL_DUMMY placeholders
7. Disabling APK splitting in the AndroidManifest.xml
8. Building and signing a single combined APK

Sources: [apk.sh:522-534](), [apk.sh:535-626]()

### Practical Example

When pulling a split APK, you might see output like this:

```
[>] Pulling com.example.app: Split apks detected!
[>] Pulling 5 apks in ./com.example.app_split_apks/
[>] Combining split APKs into a single APK...
[>] Walking extracted APKs dirs and copying files to the base APK...
[>] Fixing APKTOOL_DUMMY public resource identifiers...
[>] Disabling APK splitting
[>] Building with java -jar /path/to/apktool.jar b com.example.app_split_apks/base -o file.single.apk --use-aapt2
```

After this process completes, you'll have a single APK file (`file.single.apk`) that contains all the components from the split APKs.

Sources: [apk.sh:526-628]()

## Frida Gadget Configuration

The Frida Gadget injected by `apk.sh patch` can be extensively customized using a JSON configuration file.

### Patching Process with Custom Configuration

```mermaid
flowchart TD
    A["apk.sh patch"] --> B["Download Frida gadget for target arch"]
    B --> C{NO_DIS flag set?}
    C -->|Yes| D["Direct DEX patching"]
    C -->|No| E["Decode and patch smali"]
    D --> F["Search target Activity in DEX files"]
    F --> G["Patch DEX using DEXPatch"]
    E --> H["Inject Frida gadget .so file"]
    H --> I["Find main Activity in smali code"]
    I --> J["Patch smali to load Frida gadget"]
    J --> K["Add Internet permission if needed"]
    G --> K
    K --> L["Build patched APK"]
    L --> M["Sign APK"]
```

Sources: [apk.sh:286-343](), [apk.sh:366-507]()

### Configuration Options

Frida Gadget can be configured via a JSON file passed with the `--gadget-conf` parameter. This file is copied to the APK as `libfrida-gadget.config.so`.

#### Default Configuration (Listen Mode)

The default configuration causes Frida Gadget to listen for connections:

```json
{
  "interaction": {
    "type": "listen",
    "address": "127.0.0.1",
    "port": 27042,
    "on_port_conflict": "fail",
    "on_load": "wait"
  }
}
```

With this configuration, the app will pause at startup until a Frida client connects to it.

Sources: [README.md:49-60]()

#### Script Interaction Mode

For autonomous operation without requiring a connection, you can configure Gadget to load and execute a script:

```json
{
  "interaction": {
    "type": "script",
    "path": "/data/local/tmp/script.js",
    "on_change": "reload"
  }
}
```

This allows your script to run automatically when the app starts and reload when the script changes.

Sources: [README.md:66-75]()

### Implementation Steps

To use a custom Frida Gadget configuration:

1. Create a JSON configuration file
2. Patch the APK with the `--gadget-conf` option:
   ```
   ./apk.sh patch example.apk --arch arm64 --gadget-conf config.json
   ```
3. When using script interaction, push your script to the device:
   ```
   adb push script.js /data/local/tmp
   ```
4. Install and run the patched APK

Sources: [apk.sh:347-352](), [README.md:98-102]()

## Direct Bytecode Patching

For cases where standard decompilation and recompilation cause issues, apk.sh provides direct bytecode patching.

### Bytecode Manipulation Process

```mermaid
flowchart TD
    A["apk.sh patch --no-src"] --> B["Skip smali decompilation"]
    B --> C["Search for target Activity in DEX"]
    C --> D["Find DEX file containing Activity"]
    D --> E["Run DEXPatch on the DEX file"]
    E --> F["Replace original DEX with patched version"]
    F --> G["Build patched APK"]
```

This technique:
- Avoids decompiling and recompiling smali code
- Uses DEXPatch to directly modify the DEX bytecode
- Injects the `System.loadLibrary("frida-gadget")` call
- Preserves the original structure of the APK

Sources: [apk.sh:366-382]()

### When to Use Direct Bytecode Patching

Direct bytecode patching is useful in several scenarios:

1. When APKs fail to rebuild after standard decompilation
2. With heavily obfuscated applications
3. For faster processing of large APKs
4. When encountering "already interned" errors with apktool

To use direct bytecode patching, add the `--no-src` flag:

```
./apk.sh patch example.apk --arch arm --no-src
```

Sources: [README.md:9-10](), [apk.sh:779-783]()

## Network Security Configuration

Android enforces strict network security policies that can interfere with testing. The `-n, --net` flag adds a permissive network security configuration.

### Network Security Modification Process

```mermaid
flowchart TD
    A["apk.sh with --net flag"] --> B["During build process"]
    B --> C["Create res/xml directory"]
    C --> D["Create network_security_config.xml"]
    D --> E["Allow cleartext traffic"]
    D --> F["Trust user certificates"]
    E --> G["Update AndroidManifest.xml"]
    F --> G
    G --> H["Reference config in manifest"]
```

This configuration:
- Allows cleartext (non-HTTPS) traffic
- Trusts user-installed certificates for easier HTTPS interception
- Makes it possible to use tools like Burp Suite or Charles Proxy

Sources: [apk.sh:240-242]()

### Commands Supporting Network Security Configuration

The `-n, --net` flag can be used with multiple commands:

| Command | Effect |
|---------|--------|
| `patch` | Add network security config when patching |
| `build` | Add network security config when building |
| `pull` | Pull and rebuild with network security config |
| `rename` | Rename package and add network security config |

To use this feature:

```
./apk.sh patch example.apk --arch arm --net
```

Sources: [apk.sh:28-30](), [apk.sh:767-769](), [apk.sh:683-689]()

## Advanced Command-line Options

apk.sh provides several flags for fine-tuning its behavior:

| Flag | Description | Commands | Purpose |
|------|-------------|----------|---------|
| `-a, --arch <arch>` | Specify architecture (arm, arm64, x86, x86_64) | patch | Define target CPU architecture for Frida Gadget |
| `-g, --gadget-conf <file>` | Frida Gadget configuration | patch | Customize Frida Gadget behavior |
| `-n, --net` | Add network security config | build, patch, pull, rename | Allow HTTP traffic and user certs |
| `-r, --no-res` | Skip resource decoding | decode, patch | Speed up process, avoid resource errors |
| `-s, --no-src` | Skip DEX disassembly | decode, patch | Use direct bytecode manipulation |
| `--only-main-classes` | Only disassemble main DEX | decode | Handle multidex apps with errors |

### Special Case: Multidex Applications

For complex apps with multiple DEX files (multidex), apk.sh searches through all classes directories:

```mermaid
flowchart TD
    A["Find main Activity"] --> B["Check in smali directory"]
    B --> C{"Activity found?"}
    C -->|Yes| D["Patch smali file"]
    C -->|No| E["Check in smali_classes2"]
    E --> F{"Activity found?"}
    F -->|Yes| G["Patch smali file"]
    F -->|No| H["Continue checking classes3, etc."]
```

If you encounter issues with multidex apps, you can try using `--only-main-classes` to focus only on the primary DEX file:

```
./apk.sh decode example.apk --only-main-classes
```

Sources: [apk.sh:387-406](), [apk.sh:38-39]()

## Combining Advanced Options

The real power of apk.sh comes from combining multiple advanced options. Here are some practical use cases:

### Patching a Complex App with Direct Bytecode Manipulation

```
./apk.sh patch example.apk --arch arm64 --no-src --net
```

This command:
- Patches the APK to load Frida Gadget
- Uses direct bytecode manipulation (no smali decompilation)
- Adds a permissive network security configuration

### Working with Split APKs and Adding Instrumentation

```
./apk.sh pull com.example.app --net
./apk.sh patch file.single.apk --arch arm --gadget-conf script-config.json
```

This sequence:
- Pulls a split APK and combines it into a single APK
- Adds network security configuration
- Patches the combined APK with custom Frida Gadget configuration

### Renaming Package and Adding Instrumentation

```
./apk.sh rename original.apk com.modified.app
./apk.sh patch file.renamed.apk --arch x86_64 --no-res
```

This sequence:
- Renames the package to avoid conflicts with the original app
- Patches the renamed APK with Frida Gadget
- Skips resource decoding to speed up the process

Sources: [apk.sh:656-865]()

## Conclusion

The advanced usage features of apk.sh provide powerful tools for Android application analysis and instrumentation. By understanding these options and their combinations, you can handle complex APKs, automate instrumentation, and customize the behavior to meet specific testing needs.

For more details on specific commands, refer to the individual command documentation in the [Command Reference](#2) section.

---

