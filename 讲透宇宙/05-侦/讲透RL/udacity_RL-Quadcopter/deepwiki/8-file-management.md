<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/RL-Quadcopter · page 8 File Management · fetched 2026-12-07 -->

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/out/.gitignore](quad_controller_rl/out/.gitignore)
- [quad_controller_rl/sim/.gitignore](quad_controller_rl/sim/.gitignore)

</details>



## Purpose and Scope

This document covers the file management system within the RL-Quadcopter repository, including output directories, temporary files, version control exclusions, and build artifacts. The system manages files across multiple environments including the host machine, virtual machine, and simulation environment.

For information about build system configuration, see [Build System](#6). For development workflow and iteration cycles, see [Development Workflow](#5).

## Output Directory Structure

The system maintains organized output directories for different types of generated content during training and simulation runs.

### Main Output Directory

The primary output directory `quad_controller_rl/out/` serves as the central location for all generated files during RL training episodes. This directory is configured to exclude all content from version control while preserving the directory structure.

```mermaid
graph TD
    subgraph "quad_controller_rl"
        OutDir["out/"]
        SimDir["sim/"]
        SrcDir["src/"]
        
        subgraph "Output Management"
            GitIgnoreOut[".gitignore"]
            EpisodeLogs["Episode Logs"]
            ResultsCSV["Results CSV Files"]
            PlotFiles["Plot Output Files"]
        end
        
        subgraph "Simulation Assets"
            GitIgnoreSim[".gitignore"]
            SimReadme["README"]
            SimAssets["Downloaded Assets"]
        end
    end
    
    OutDir --> GitIgnoreOut
    OutDir --> EpisodeLogs
    OutDir --> ResultsCSV
    OutDir --> PlotFiles
    
    SimDir --> GitIgnoreSim
    SimDir --> SimReadme
    SimDir --> SimAssets
```

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

### Simulation Directory Management

The `quad_controller_rl/sim/` directory handles simulation-related files and assets. This directory maintains a similar exclusion pattern, preserving only essential documentation while excluding downloaded or generated simulation assets.

## Version Control Exclusions

The system implements a comprehensive `.gitignore` strategy to prevent temporary files and generated content from being committed to version control.

### Output Directory Exclusions

The output directory uses a blanket exclusion pattern that prevents all generated files from being tracked:

| Pattern | Purpose | Files Affected |
|---------|---------|----------------|
| `*` | Exclude all files | All generated content |
| `!.gitignore` | Preserve gitignore file | Version control configuration |

### Simulation Directory Exclusions  

The simulation directory uses selective exclusion to maintain essential documentation:

| Pattern | Purpose | Files Affected |
|---------|---------|----------------|
| `*` | Exclude all files | Downloaded simulation assets |
| `!.gitignore` | Preserve gitignore file | Version control configuration |
| `!README` | Preserve documentation | Setup instructions |

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## File Management Workflow

The file management system follows a structured approach for handling different types of files throughout the development and execution lifecycle.

```mermaid
flowchart TD
    subgraph "File Generation"
        TrainingRun["Training Episode"]
        OutputFiles["Generated Files"]
        LogFiles["Log Files"]
        ResultFiles["Result Files"]
    end
    
    subgraph "File Storage"
        OutDirectory["quad_controller_rl/out/"]
        SimDirectory["quad_controller_rl/sim/"]
        TempFiles["Temporary Files"]
    end
    
    subgraph "Version Control"
        GitIgnoreOut["out/.gitignore"]
        GitIgnoreSim["sim/.gitignore"]
        ExcludedFiles["Excluded from Git"]
        TrackedFiles["Tracked Files"]
    end
    
    subgraph "Cleanup Operations"
        ManualCleanup["Manual Cleanup"]
        AutoCleanup["Automatic Cleanup"]
        SystemRestart["System Restart"]
    end
    
    TrainingRun --> OutputFiles
    TrainingRun --> LogFiles
    TrainingRun --> ResultFiles
    
    OutputFiles --> OutDirectory
    LogFiles --> OutDirectory
    ResultFiles --> OutDirectory
    
    OutDirectory --> GitIgnoreOut
    SimDirectory --> GitIgnoreSim
    
    GitIgnoreOut --> ExcludedFiles
    GitIgnoreSim --> ExcludedFiles
    
    ExcludedFiles --> ManualCleanup
    TempFiles --> AutoCleanup
    SystemRestart --> AutoCleanup
```

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## Generated File Types

The system produces various types of files during operation that require different management approaches:

### Training Output Files
- Episode logs and metrics
- CSV files containing training statistics
- Checkpoint files for model states
- Plot files for visualization

### Simulation Assets
- Downloaded DroneSim components
- Configuration files for simulation parameters
- Temporary communication files
- Cache files for performance optimization

### Build Artifacts
- Compiled ROS packages
- Generated message files
- CMake build directories
- Python bytecode files

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## Directory Management Best Practices

### Output Directory Maintenance
1. **Regular Cleanup**: Periodically remove old training runs to prevent disk space accumulation
2. **Organized Structure**: Maintain consistent naming conventions for episode outputs
3. **Backup Strategy**: Archive important results before cleanup operations

### Simulation Directory Maintenance
1. **Asset Management**: Keep simulation assets separate from source code
2. **Documentation Preservation**: Maintain README files for setup instructions
3. **Version Isolation**: Separate different simulation versions in subdirectories

### Version Control Strategy
1. **Selective Tracking**: Only track essential configuration files
2. **Exclusion Patterns**: Use comprehensive `.gitignore` patterns for generated content
3. **Documentation**: Maintain clear documentation of excluded file types

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()