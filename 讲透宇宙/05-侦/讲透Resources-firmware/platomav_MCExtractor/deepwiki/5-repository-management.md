<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 5 Repository Management · fetched 2026-11-16 -->

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Repository Management functionality in MCExtractor, which enables users to build and maintain organized collections of microcode binaries for Intel, AMD, VIA, and Freescale processors. Repository Management creates structured directories with standardized file naming conventions to facilitate microcode management and retrieval.

This document focuses specifically on how repositories are created, organized, and maintained using the `-repo` parameter. For information about creating combined microcode files, see [Microcode Blob Format](#2.2).

Sources: [MCE.py:97-127](), [README.md:70-71]()

## Repository Structure

When using the `-repo` parameter, MCExtractor automatically creates vendor-specific repository directories within the main MCExtractor directory. Each vendor's microcodes are stored in their respective directories with standardized filenames.

### Repository Directory Hierarchy

```mermaid
graph TD
    MCE["MCExtractor Directory (mce_dir)"]
    RepoIntel["Repo_Intel Directory"]
    RepoAMD["Repo_AMD Directory"]
    RepoVIA["Repo_VIA Directory"]
    RepoFSL["Repo_Freescale Directory"]
    
    MCE --- RepoIntel
    MCE --- RepoAMD
    MCE --- RepoVIA
    MCE --- RepoFSL
    
    RepoIntel --- IntelMC1["cpuC0652_plat82_ver00000118_2025-03-20_PRD_3C03A576.bin"]
    RepoIntel --- IntelMC2["cpuA06D1_plat95_ver010003A5_2025-03-05_PRD_5B08C13C.bin"]
    
    RepoAMD --- AMDMC1["cpu00B40F40_ver0B404032_2025-02-21_D1FBED27.bin"]
    RepoAMD --- AMDMC2["cpu00A90F00_ver0A90000B_2024-11-22_B12FA662.bin"]
    
    RepoVIA --- VIAMC["cpu40670_ver00000000_sig[46700010]_2011-08-09_000CC8E3.bin"]
    
    RepoFSL --- FSLMC["Freescale Microcode Files"]
```

Sources: [MCE.py:962-965](), [Changelog.txt:3-26]()

## Repository Building Implementation

The repository building functionality is implemented through the `build_mc_repo()` function in MCE.py. This function is called when MCExtractor processes a microcode file with the `-repo` parameter set.

### Repository Building Process

```mermaid
sequenceDiagram
    participant User
    participant MCE as "MCExtractor (MCE.py)"
    participant BuildRepo as "build_mc_repo(vendor, mc_name)"
    participant FileSystem as "File System"
    
    User->>MCE: Run with -repo parameter
    Note over MCE: param.build_repo = True
    MCE->>MCE: Process input files
    MCE->>MCE: Extract microcode metadata
    MCE->>MCE: Generate standardized name (mc_name)
    MCE->>BuildRepo: Call with vendor and mc_name
    BuildRepo->>FileSystem: repo_dir = os.path.join(mce_dir, 'Repo_%s' % vendor, '')
    BuildRepo->>FileSystem: if not os.path.isdir(repo_dir): os.mkdir(repo_dir)
    BuildRepo->>FileSystem: shutil.copyfile(in_file, repo_dir + mc_name + '.bin')
    MCE->>User: Display results
```

The `build_mc_repo()` function performs these key operations:
1. Creates a vendor-specific repository directory if it doesn't exist
2. Copies the microcode file to that directory with a standardized name

Sources: [MCE.py:962-965]()

## Standardized Naming Conventions

MCExtractor uses vendor-specific naming conventions for microcode files in repositories. These naming schemes incorporate key metadata that allows for easy identification and version tracking.

### Intel Microcode Naming

Intel microcode files follow this pattern:
```
cpuXXXXX_platXX_verXXXXXXXX_YYYY-MM-DD_TYPE_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | C0652 |
| plat | Platform IDs | 82 |
| ver | Version | 00000118 |
| Date | Date (Year-Month-Day) | 2025-03-20 |
| TYPE | Production (PRD) or Pre-production (PRE) | PRD |
| CHECKSUM | File checksum | 3C03A576 |

Example: `cpuC0652_plat82_ver00000118_2025-03-20_PRD_3C03A576.bin`

Sources: [Changelog.txt:3-18]()

### AMD Microcode Naming

AMD microcode files follow this pattern:
```
cpuXXXXXXXX_verXXXXXXXX_YYYY-MM-DD_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | 00B40F40 |
| ver | Version | 0B404032 |
| Date | Date (Year-Month-Day) | 2025-02-21 |
| CHECKSUM | File checksum | D1FBED27 |

Example: `cpu00B40F40_ver0B404032_2025-02-21_D1FBED27.bin`

Sources: [Changelog.txt:19-26]()

### VIA Microcode Naming

VIA microcode files follow this pattern:
```
cpuXXXXX_verXXXXXXXX_sigXXXXXXXX_YYYY-MM-DD_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | 40670 |
| ver | Version | 00000000 |
| sig | Signature | [46700010] |
| Date | Date (Year-Month-Day) | 2011-08-09 |
| CHECKSUM | File checksum | 000CC8E3 |

Example: `cpu40670_ver00000000_sig[46700010]_2011-08-09_000CC8E3.bin`

Sources: [Changelog.txt:1382]()

### Freescale Microcode Naming

Freescale microcode files follow a pattern based on their unique metadata:
```
nameXXXX_modXXXX_majXX_minXX_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| name | Processor name | P2020 |
| mod | Model number | 2060 |
| maj | Major version | 01 |
| min | Minor version | 00 |
| CHECKSUM | File checksum | A34F8742 |

## Using Repository Management

To build microcode repositories using MCExtractor, follow these steps:

1. Run MCExtractor with the `-repo` parameter:
   ```
   python MCE.py [path/to/input/files] -repo
   ```

2. MCExtractor will process the input files, extract the microcode metadata, and create repositories with properly named files.

3. The repositories are created in the MCExtractor directory, organized by vendor.

You can combine the `-repo` parameter with other parameters for enhanced functionality:
- `-repo -add`: Build repositories and add new microcodes to the database
- `-repo -info`: Build repositories and display detailed microcode information
- `-repo -dbn`: Build repositories and rename input files based on DB naming conventions

Sources: [MCE.py:97-129](), [README.md:70-71]()

## Repository Management Workflow

The following diagram illustrates the complete workflow of repository management in MCExtractor:

```mermaid
graph TD
    A["Start MCExtractor with -repo"] --> B["Parse input files"]
    B --> C["Extract microcode metadata"]
    C --> D["For each microcode"]
    D --> E["Identify vendor (Intel/AMD/VIA/FSL)"]
    E --> F["Generate standardized filename"]
    F --> G["Create vendor repository if needed"]
    G --> H["Save microcode to repository"]
    H --> I{{"More microcodes?"}}
    I -- Yes --> D
    I -- No --> J["Complete - repositories created"]

    subgraph "build_mc_repo Function"
        G
        H
    end
```

Sources: [MCE.py:962-965]()

## Relationship to Microcode Database

The repository management feature works hand-in-hand with MCExtractor's database functionality. The database (MCE.db) maintains information about known microcodes, which helps in:

1. Identifying microcodes when building repositories
2. Determining the correct naming scheme based on vendor and metadata
3. Checking if a microcode is the latest version

When using the `-repo` parameter with `-add`, any new microcodes found will be added to the database, helping to keep both your repositories and the database up-to-date.

```mermaid
graph LR
    Input["Input Files"] --> MCE["MCExtractor"]
    MCE <--> DB[(MCE.db Database)]
    MCE --> Repo["Repository Directories"]
    
    subgraph "Repository Management"
        Repo
    end
    
    subgraph "Database Integration"
        DB
    end
```

Sources: [MCE.py:1041-1066](), [README.md:40-42]()

## Best Practices for Repository Management

1. **Regular Updates**: Periodically check for new microcode releases and update repositories.
2. **Version Control**: Consider using a version control system (e.g., Git) to track changes in your repositories.
3. **Backup**: Regularly back up repository directories to prevent data loss.
4. **Organization**: Maintain the vendor-specific directory structure for easier navigation.
5. **Integration**: Use the `-search` parameter to easily find specific microcodes in your repositories.
6. **Validation**: Use the `-last` parameter to check if your repository contains the latest known microcode versions.

Sources: [README.md:42-46]()

## Repository Management vs. Microcode Blob

MCExtractor offers two ways to organize microcodes: Repository Management and Microcode Blob.

| Feature | Repository Management | Microcode Blob |
|---------|----------------------|---------------|
| Command | `-repo` | `-blob` |
| Storage | Individual files in directories | Single combined file |
| Organization | By vendor | Intel or AMD only |
| Access | Direct file access | Requires extraction |
| Use Case | Organized collection and management | Compact storage and distribution |

For applications requiring individual file access and clear organization, Repository Management is recommended. For compactness and portability, the Microcode Blob format may be preferable.

Sources: [MCE.py:97-127](), [README.md:70-75]()

---

