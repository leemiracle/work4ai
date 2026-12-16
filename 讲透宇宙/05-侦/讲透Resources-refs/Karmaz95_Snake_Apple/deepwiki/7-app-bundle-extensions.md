<!-- source: DeepWiki mcp.deepwiki.com · repo Karmaz95/Snake_Apple · page 7 App Bundle Extensions · fetched 2026-11-16 -->

# App Bundle Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App Bundle Extension/custom/XPC/text_terminal_xpc.zip](App Bundle Extension/custom/XPC/text_terminal_xpc.zip)
- [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.js](App Bundle Extension/custom/calculate_electron_asar_integrity_hash.js)
- [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.py](App Bundle Extension/custom/calculate_electron_asar_integrity_hash.py)
- [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.sh](App Bundle Extension/custom/calculate_electron_asar_integrity_hash.sh)
- [App Bundle Extension/custom/electron_patcher.py](App Bundle Extension/custom/electron_patcher.py)
- [App Bundle Extension/custom/make_bundle_exe.sh](App Bundle Extension/custom/make_bundle_exe.sh)
- [App Bundle Extension/custom/make_dmg.sh](App Bundle Extension/custom/make_dmg.sh)

</details>



This document describes tools and techniques for working with macOS application bundles, with specific focus on modification, creation, and packaging of app bundles. It covers Electron application patching, bundle creation, DMG packaging, and related utilities.

For information about inter-process communication mechanisms including XPC services, see [Inter-Process Communication](#6).

## 1. Overview of macOS App Bundles

A macOS application bundle is a directory structure with the `.app` extension that appears to users as a single file. This structure organizes executable code, resources, and supporting files that make up a macOS application.

```mermaid
graph TD
    subgraph "App Bundle Structure"
        AppBundle["Application.app"] --> Contents["Contents/"]
        Contents --> MacOS["MacOS/"]
        Contents --> Resources["Resources/"]
        Contents --> Frameworks["Frameworks/"]
        Contents --> InfoPlist["Info.plist"]
        MacOS --> Executable["Executable binary"]
        Resources --> AssetCatalog["Assets.xcassets"]
        Resources --> AppAsar["app.asar (Electron)"]
        Frameworks --> Framework1["Framework1.framework"]
        Frameworks --> Framework2["Framework2.framework"]
    end
```

Sources: [App Bundle Extension/custom/make_bundle_exe.sh]()

### 1.1 Key Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| `Contents/MacOS/` | Contains the main executable binary | Entry point of the application |
| `Contents/Resources/` | Contains resources like images, localization files | Assets needed by the application |
| `Contents/Frameworks/` | Contains embedded frameworks and libraries | Dependency management |
| `Contents/Info.plist` | Property list file with app metadata | Defines app properties and capabilities |
| `Contents/Resources/app.asar` | Archive file in Electron apps | Contains app code and assets |

Sources: [App Bundle Extension/custom/make_bundle_exe.sh]()

## 2. Electron App Patching

The Snake_Apple project includes tools for modifying Electron-based applications, which are packaged differently from traditional macOS applications. Electron apps store their code and resources in ASAR (Electron Archive) files.

### 2.1 ASAR File Format

ASAR is a simple archive format used by Electron to package source code and resources. It consists of:
- A header with metadata about the files
- The actual file contents

The ElectronAsarIntegrity feature in macOS Electron apps verifies the integrity of the ASAR file by storing a SHA-256 hash of the header in the app's Info.plist.

```mermaid
graph LR
    subgraph "ASAR Structure"
        A["ASAR File"] --> B["Header (metadata)"]
        A --> C["File contents"]
        B --> D["File paths"]
        B --> E["Sizes"]
        B --> F["Offsets"]
    end
```

Sources: [App Bundle Extension/custom/electron_patcher.py](), [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.py]()

### 2.2 ElectronAsarIntegrity Mechanism

```mermaid
sequenceDiagram
    participant App as "Electron App"
    participant ASARFile as "app.asar"
    participant InfoPlist as "Info.plist"
    
    Note over App, InfoPlist: Integrity Verification
    App->>InfoPlist: Read ElectronAsarIntegrity hash
    App->>ASARFile: Read ASAR header
    App->>App: Calculate SHA-256 hash of header
    App->>App: Compare calculated hash with stored hash
    Note over App: If hashes don't match, app fails to launch
```

The `ASARCalculator` class in the project handles the calculation of these integrity hashes:

Sources: [App Bundle Extension/custom/electron_patcher.py:7-28]()

### 2.3 Patching Process

The `ASARPatcher` class implements the workflow for modifying Electron applications:

```mermaid
flowchart TD
    A["Start"] --> B["Extract ASAR file"]
    B --> C["Modify extracted content"]
    C --> D["Repack ASAR file"]
    D --> E["Check for ElectronAsarIntegrity"]
    E --> |"If used"| F["Calculate new hash"]
    F --> G["Update Info.plist with new hash"]
    G --> H["Resign application"]
    E --> |"If not used"| H
    H --> I["End"]
```

Sources: [App Bundle Extension/custom/electron_patcher.py:30-87]()

Key methods in `ASARPatcher`:

1. `extractASAR()`: Extracts the app.asar file to a directory ([App Bundle Extension/custom/electron_patcher.py:34-44]())
2. `packASAR()`: Repacks modified content into app.asar ([App Bundle Extension/custom/electron_patcher.py:62-88]())
3. `checkIfElectronAsarIntegrityIsUsed()`: Determines if integrity verification is enabled ([App Bundle Extension/custom/electron_patcher.py:55-60]())
4. `dumpEntitlements()`: Extracts entitlements for re-signing ([App Bundle Extension/custom/electron_patcher.py:45-53]())

The patching process preserves the app's functionality by:
1. Maintaining the ASAR format structure
2. Updating the integrity hash in Info.plist
3. Re-signing the application with original entitlements

Sources: [App Bundle Extension/custom/electron_patcher.py]()

### 2.4 Integrity Hash Calculation Utilities

The project provides multiple implementations for calculating ASAR integrity hashes:

1. **Python Implementation**:
```python
def calcASARHeaderHash(asar_header):
    return hashlib.sha256(asar_header).hexdigest()
```

2. **JavaScript/TypeScript Implementation**:
```javascript
const generateAsarIntegrity = (asarPath) => {
  const headerString = asar.getRawHeader(asarPath).headerString;
  const hash = crypto.createHash('sha256').update(headerString).digest('hex');
  return { algorithm: 'SHA256', hash };
};
```

Sources: [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.py](), [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.js]()

## 3. Custom App Bundle Creation

The project includes scripts for creating macOS application bundles from scratch.

### 3.1 Basic Bundle Structure Creation

The `make_bundle_exe.sh` script demonstrates creating an application bundle with the following steps:

```mermaid
flowchart TD
    A["Create directory structure"] --> B["Set up framework"]
    B --> C["Create header files"]
    C --> D["Compile dynamic library"]
    D --> E["Create symbolic links"]
    E --> F["Create Info.plist files"]
    F --> G["Compile main executable"]
    G --> H["Sign the application"]
```

Sources: [App Bundle Extension/custom/make_bundle_exe.sh]()

### 3.2 Framework Integration

Frameworks in macOS follow a specific structure and versioning scheme:

```mermaid
graph TD
    subgraph "Framework Structure"
        Framework["Framework.framework/"] --> Versions["Versions/"]
        Framework --> FrameworkLink["Framework (symlink)"]
        Framework --> HeadersLink["Headers (symlink)"]
        Framework --> ResourcesLink["Resources (symlink)"]
        Versions --> A["A/"]
        Versions --> CurrentLink["Current (symlink to A)"]
        A --> Binary["Framework binary"]
        A --> Headers["Headers/"]
        A --> Resources["Resources/"]
        Headers --> HeaderFiles["Header files (.h)"]
        Resources --> ResourceFiles["Resource files"]
        Resources --> FrameworkInfoPlist["Info.plist"]
    end
```

Important considerations for framework integration:
1. Correct installation name using `install_name_tool`
2. Setting up proper symbolic links
3. Creating appropriate framework Info.plist
4. Setting runtime search paths with `@rpath`

Sources: [App Bundle Extension/custom/make_bundle_exe.sh:4-43]()

### 3.3 Bundle Packaging

The project includes a script for packaging application bundles into DMG (Disk Image) files for distribution:

```mermaid
flowchart LR
    A["App Bundle"] --> B["Create temporary directory"]
    B --> C["Copy app into temporary directory"]
    C --> D["Create DMG with hdiutil"]
    D --> E["Distributable DMG file"]
```

The `make_dmg.sh` script demonstrates this process:

Sources: [App Bundle Extension/custom/make_dmg.sh]()

## 4. Command Line Tools Usage

The project provides command-line interfaces for its app bundle modification tools:

### 4.1 Electron Patcher Usage

```
# Extract ASAR file
python electron_patcher.py extract [app_path] [output_directory]

# Pack modified content back to ASAR
python electron_patcher.py pack [input_directory] [app_path]
```

The tool automatically handles:
- Extracting app.asar from the application bundle
- Recalculating integrity hashes if needed
- Re-signing the application after modification

Sources: [App Bundle Extension/custom/electron_patcher.py:90-115]()

### 4.2 Integrity Hash Calculator Usage

```
# Python version
python calculate_electron_asar_integrity_hash.py [path_to_asar_file]

# JavaScript version
node calculate_electron_asar_integrity_hash.js [path_to_asar_file]

# Shell script (creates and runs TypeScript version)
./calculate_electron_asar_integrity_hash.sh [path_to_asar_file]
```

Sources: [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.py](), [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.js](), [App Bundle Extension/custom/calculate_electron_asar_integrity_hash.sh]()

## 5. Security Considerations

Working with app bundles involves several security mechanisms:

### 5.1 Code Signing

The tools in this project handle code signing to ensure application integrity after modification:

```mermaid
flowchart TD
    A["Modify app bundle"] --> B["Extract original entitlements"]
    B --> C["Re-sign with original entitlements"]
    C --> D["Verifiable application"]
```

Key code signing operations:
1. Dumping entitlements: `codesign -d --entitlements :-`
2. Signing: `codesign --force --entitlements [entitlements_file] --sign -`

Sources: [App Bundle Extension/custom/electron_patcher.py:45-53](), [App Bundle Extension/custom/electron_patcher.py:82-86]()

### 5.2 Integrity Protection

The `ElectronAsarIntegrity` mechanism protects Electron applications from unauthorized modifications. The project's tools preserve this security feature by:

1. Detecting if the mechanism is in use
2. Calculating a new hash after modification
3. Updating the hash in Info.plist

Sources: [App Bundle Extension/custom/electron_patcher.py:55-80]()

## 6. Practical Applications

The tools in this section enable several practical use cases:

1. **Application Analysis**: Extracting and examining app contents
2. **Feature Modification**: Adding or changing app functionality
3. **Bug Fixes**: Patching issues in applications without source access
4. **Test Environment Creation**: Creating controlled app environments for security testing

For application security analysis and code signing verification, the CrimsonUroboros tool covered in other sections of this wiki uses these app bundle operations as part of its comprehensive macOS security analysis capabilities.

Sources: [App Bundle Extension/custom/electron_patcher.py]()

## 7. Summary

The App Bundle Extensions component of the Snake_Apple project provides tools and techniques for working with macOS application bundles, with particular focus on Electron applications. Key capabilities include:

1. Extracting and modifying Electron ASAR files
2. Handling ElectronAsarIntegrity verification
3. Creating custom application bundles with frameworks
4. Packaging applications into DMG files
5. Preserving code signatures and security mechanisms

These tools support the project's broader goals of macOS security research and analysis by enabling detailed examination and controlled modification of application bundles.

Sources: [App Bundle Extension/custom/electron_patcher.py](), [App Bundle Extension/custom/make_bundle_exe.sh](), [App Bundle Extension/custom/make_dmg.sh]()

---

