<!-- source: DeepWiki mcp.deepwiki.com · repo threatrack/ghidra-fidb-repo · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.src](README.src)

</details>



This document provides step-by-step instructions for integrating the pre-generated Function ID databases with your Ghidra installation. These databases enable automatic function identification during reverse engineering analysis across multiple architectures and library types.

For detailed information about the available libraries and their contents, see [Function ID Databases](#3). For repository maintenance procedures, see [Repository Maintenance](#4).

## Prerequisites

Before using the Function ID databases, ensure you have:

- **Ghidra Installation**: A working Ghidra reverse engineering platform installation
- **Architecture Compatibility**: Target binaries that match the available database architectures
- **File System Access**: Ability to copy files to your Ghidra installation directory or source tree

## Installation Methods

The repository provides multiple integration approaches to accommodate different deployment scenarios and user preferences.

### Method 1: Direct Import (Recommended)

This approach imports individual databases through Ghidra's built-in interface without modifying the installation.

```mermaid
flowchart TD
    FIDB["*.fidb files<br/>Repository downloads"]
    GHIDRA["Ghidra Application"]
    MENU["Tools → FunctionID → Attach existing FidDB..."]
    IMPORT["Database Import Dialog"]
    ACTIVE["Active Function ID Database"]
    
    FIDB --> GHIDRA
    GHIDRA --> MENU
    MENU --> IMPORT
    IMPORT --> ACTIVE
    
    ACTIVE --> ANALYSIS["Auto-Analysis Engine"]
    ANALYSIS --> MATCHING["Function Matching"]
    MATCHING --> LABELING["Automated Function Labeling"]
```

**Steps:**
1. Download the required `.fidb` files from the repository
2. Launch Ghidra and open your project
3. Navigate to `Tools → FunctionID → Attach existing FidDB...`
4. Select the downloaded `.fidb` file in the dialog
5. Verify the database appears in the FunctionID manager

Sources: [README.md:15]()

### Method 2: Source Tree Integration

This method embeds the databases into Ghidra builds by placing them in the source tree before compilation.

```mermaid
flowchart LR
    REPO["Repository *.fidb files"]
    SRCDIR["~/git/ghidra.bin/Ghidra/Features/FunctionID/src/main/fidb/"]
    BUILD["Ghidra Build Process"]
    DIST["build/dist/ghidra_*.zip"]
    
    REPO --> SRCDIR
    SRCDIR --> BUILD
    BUILD --> DIST
    
    BUILD --> EMBED["Embedded Databases"]
    EMBED --> DIST
```

**Steps:**
1. Clone or download the Ghidra source repository
2. Copy `.fidb` files to `~/git/ghidra.bin/Ghidra/Features/FunctionID/src/main/fidb/`
3. Build Ghidra from source using the standard build process
4. The resulting distribution will include the embedded databases

Sources: [README.md:16]()

### Method 3: Installation Directory Deployment

This approach uses pre-unpacked database files for direct deployment to existing Ghidra installations.

```mermaid
flowchart TD
    RELEASE["Pre-unpacked fidbf files<br/>Release archives"]
    DOWNLOAD["Download ghidra-fidb-repo_*.zip"]
    EXTRACT["Extract *.fidbf files"]
    GHIDRA_HOME["$GHIDRA_HOME/Ghidra/Features/FunctionID/data/"]
    
    RELEASE --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> GHIDRA_HOME
    
    GHIDRA_HOME --> AVAILABLE["Available in Ghidra"]
    AVAILABLE --> ANALYSIS["Ready for Analysis"]
```

**Steps:**
1. Download the pre-unpacked files archive from releases
2. Extract the `.fidbf` files from the archive
3. Copy extracted files to `$GHIDRA_HOME/Ghidra/Features/FunctionID/data/`
4. Restart Ghidra to recognize the new databases

Sources: [README.md:17]()

### Method 4: Alternative Deployment (Experimental)

This method attempts direct `.fidb` file deployment but may have compatibility issues.

**Note**: This method is marked as potentially buggy and should be used with caution.

Sources: [README.md:19]()

## Integration Workflow

The following diagram illustrates how the Function ID databases integrate with Ghidra's analysis pipeline:

```mermaid
sequenceDiagram
    participant USER as "User"
    participant GHIDRA as "Ghidra Platform"
    participant FIDB as "Function ID Database"
    participant ANALYSIS as "Analysis Engine"
    participant BINARY as "Target Binary"
    
    USER->>GHIDRA: "Load target binary"
    GHIDRA->>FIDB: "Query function signatures"
    FIDB->>ANALYSIS: "Provide signature matches"
    ANALYSIS->>BINARY: "Apply function labels"
    BINARY->>GHIDRA: "Enhanced analysis results"
    GHIDRA->>USER: "Display identified functions"
```

## Database File Structure

The repository organizes databases by architecture and library type:

| File Pattern | Architecture | Library Type | Example |
|--------------|--------------|--------------|---------|
| `*-x86.LE.32.*.fidb` | x86 32-bit Little Endian | Various | `libc-x86.LE.32.default.fidb` |
| `*-x86.LE.64.*.fidb` | x86 64-bit Little Endian | Various | `gcc-x86.LE.64.default.fidb` |
| `*-ARM.LE.32.*.fidb` | ARM 32-bit Little Endian | Various | `teskalabs-ARM.LE.32.v8.fidb` |
| `*-AARCH64.LE.64.*.fidb` | ARM 64-bit Little Endian | Various | `libc-AARCH64.LE.64.v8A.fidb` |
| `el6.*.fidb` | Enterprise Linux 6 | System Libraries | `el6.x86_64.fidb` |
| `el7.*.fidb` | Enterprise Linux 7 | System Libraries | `el7.i686.fidb` |

Sources: [README.md:40-525]()

## Verification Steps

After installation, verify the databases are properly integrated:

1. **Check Database Availability**
   - Open Ghidra and navigate to `Tools → FunctionID`
   - Verify your installed databases appear in the list

2. **Test Function Identification**
   - Open a binary that matches your installed database architectures
   - Run auto-analysis with Function ID enabled
   - Check for automatically labeled functions in the Symbol Tree

3. **Validate Database Statistics**
   - Review the function count statistics for your databases
   - Compare against the documented entry counts in the repository

## Next Steps

Once the Function ID databases are installed and verified:

- **Explore Available Libraries**: Review [Function ID Databases](#3) for comprehensive coverage details
- **Architecture-Specific Analysis**: Select databases matching your target binary architectures
- **Performance Optimization**: Choose specific library databases rather than loading all available databases

## Common Issues

### Database Not Recognized
If Ghidra doesn't recognize the database files:
- Verify file permissions allow read access
- Check that files are in the correct directory structure
- Restart Ghidra after file placement

### Missing Function Matches
If expected functions aren't being identified:
- Confirm the target binary architecture matches the database
- Verify the library versions align with the database contents
- Check that auto-analysis has Function ID enabled

Sources: [README.md:1-41](), [README.src:1-41]()

---

