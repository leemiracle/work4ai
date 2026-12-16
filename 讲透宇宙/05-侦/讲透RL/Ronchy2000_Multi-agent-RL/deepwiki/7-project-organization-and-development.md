<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 7 Project Organization and Development · fetched 2026-12-07 -->

# Project Organization and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CHANGELOG.md](.github/CHANGELOG.md)
- [.github/workflows/pack-folders.yml](.github/workflows/pack-folders.yml)
- [.gitignore](.gitignore)
- [MADDPG_Continous/.gitignore](MADDPG_Continous/.gitignore)
- [MATD3_Continous/.gitignore](MATD3_Continous/.gitignore)

</details>



This document describes the organizational structure of the Multi-agent-RL repository, its development infrastructure, and distribution mechanisms. It covers repository layout, module independence, automated release processes, and version control strategies. For algorithm-specific implementations, see sections [2](#2) (MARL Algorithms) and [4](#4) (Foundational RL). For environment setup, see [1.2](#1.2).

## Repository Architecture

The Multi-agent-RL repository follows a **flat module structure** where each top-level directory represents an independently usable package. This design supports both monolithic development (cloning the full repository) and modular deployment (downloading individual algorithm packages).

### Directory Structure

```mermaid
graph TB
    subgraph Repository["Multi-agent-RL Repository Root"]
        README["README.md<br/>README_en.md"]
        IMG["img.png<br/>Shared Assets"]
        GH[".github/<br/>CI/CD Infrastructure"]
        ROOT_GIT[".gitignore<br/>Root Level"]
        
        subgraph Production["Production MARL Modules"]
            MADDPG["MADDPG_Continous/<br/>├── main_parameters.py<br/>├── main_train.py<br/>├── main_evaluate.py<br/>├── MADDPG_agent.py<br/>├── models/<br/>└── .gitignore"]
            
            MATD3["MATD3_Continous/<br/>├── main/<br/>│   ├── main_parameters.py<br/>│   ├── main_train.py<br/>│   └── main_evaluate.py<br/>├── models/<br/>│   └── matd3_models/<br/>└── .gitignore"]
            
            HAPPO["HAPPO-MAPPO_Continous_Heterogeneous/<br/>├── HAPPO_main.py<br/>├── HAPPO_evaluate.py<br/>├── algorithm/<br/>│   └── HAPPO_MPE.py<br/>├── models/<br/>└── .gitignore"]
            
            MAPPO["MAPPO_Continous_Homogeneous/<br/>├── MAPPO_main.py<br/>├── MAPPO_evaluate.py<br/>├── algorithm/<br/>│   └── MAPPO_MPE.py<br/>└── .gitignore"]
        end
        
        subgraph Educational["Educational Modules"]
            RL_LEARN["RL_Learning-main/<br/>├── Chapter4/<br/>├── Chapter5/<br/>├── Chapter6/<br/>├── Chapter7/<br/>├── Chapter8/<br/>├── Chapter9/<br/>└── Chapter10/"]
            
            HANDS_ON["动手学强化学习/<br/>(hands_on_RL in releases)<br/>└── Jupyter Notebooks"]
        end
        
        README --> MADDPG
        README --> MATD3
        README --> HAPPO
        README --> MAPPO
        README --> RL_LEARN
        README --> HANDS_ON
        
        GH -.->|"Packages"| MADDPG
        GH -.->|"Packages"| MATD3
        GH -.->|"Packages"| HAPPO
        GH -.->|"Packages"| MAPPO
        GH -.->|"Packages"| RL_LEARN
        GH -.->|"Packages"| HANDS_ON
    end
```

**Sources:** [.github/workflows/pack-folders.yml:143-150](), [MADDPG_Continous/.gitignore](), [MATD3_Continous/.gitignore]()

### Module Independence

Each top-level directory is designed as a **self-contained unit**:

| Module | Entry Points | Configuration | Output Directories |
|--------|--------------|---------------|-------------------|
| `MADDPG_Continous` | `main_train.py`, `main_evaluate.py` | `main_parameters.py` | `models/maddpg_models/`, `data/`, `logs/` |
| `MATD3_Continous` | `main/main_train.py`, `main/main_evaluate.py` | `main/main_parameters.py` | `models/matd3_models/`, `plot/matd3_data/` |
| `HAPPO-MAPPO_Continous_Heterogeneous` | `HAPPO_main.py`, `HAPPO_evaluate.py` | Inline in main files | `models/`, `logs/` |
| `MAPPO_Continous_Homogeneous` | `MAPPO_main.py`, `MAPPO_evaluate.py` | Inline in main files | `models/`, `logs/` |
| `RL_Learning-main` | Chapter-specific scripts | N/A (Educational) | Chapter-specific outputs |
| `动手学强化学习` | Jupyter notebooks | Notebook cells | Inline outputs |

This structure enables users to:
1. **Clone the full repository** for comparative analysis across algorithms
2. **Download individual ZIP packages** from GitHub Releases for single-algorithm deployment
3. **Copy a single directory** to another project without dependency conflicts

**Sources:** [.github/workflows/pack-folders.yml:143-176]()

## Automated Release Process

### GitHub Actions Workflow

The repository uses a GitHub Actions workflow defined in `.github/workflows/pack-folders.yml` to automate the packaging and distribution of six independent modules. The workflow can be triggered by either:
- **Tag push**: Pushing a git tag matching `v*` (e.g., `v1.0.0`)
- **Manual dispatch**: Via GitHub Actions UI with custom changelog input

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions<br/>pack-folders.yml"
    participant Shared as "shared_files/<br/>Preparation"
    participant Zip as "zips/<br/>Packaging"
    participant Release as "GitHub Release"
    
    Dev->>Git: "Push tag v* or<br/>Manual trigger"
    Git->>GHA: "Trigger workflow"
    
    GHA->>GHA: "actions/checkout@v4<br/>fetch-depth: 0"
    
    Note over GHA,Shared: Prepare Shared Files Step
    GHA->>Shared: "mkdir -p shared_files"
    GHA->>Shared: "cp README.md README_en.md img.png shared_files/"
    
    Note over GHA: Prepare Release Body Step
    GHA->>GHA: "Create base_body.md template"
    GHA->>GHA: "Read CHANGELOG.md or manual input"
    GHA->>GHA: "Combine into full_body.md"
    
    Note over GHA,Zip: Package Each Folder Step
    loop "For each TARGET_FOLDERS"
        GHA->>Zip: "mkdir -p temp_$output_name"
        GHA->>Zip: "cp -r $folder temp_$output_name/"
        GHA->>Zip: "cp shared_files/* temp_$output_name/"
        GHA->>Zip: "zip -r zips/$output_name.zip"
    end
    
    Note over GHA,Release: Upload to Release Step
    GHA->>Release: "softprops/action-gh-release@v1"
    GHA->>Release: "Upload zips/*.zip"
    GHA->>Release: "Set body from full_body.md"
    
    Release-->>Dev: "Release published with<br/>6 ZIP artifacts"
```

**Sources:** [.github/workflows/pack-folders.yml:1-187]()

### Workflow Steps Detail

#### Step 1: Checkout Repository

[.github/workflows/pack-folders.yml:24-27]()

The workflow uses `actions/checkout@v4` with `fetch-depth: 0` to retrieve the full git history, ensuring tag information is available for version numbering.

#### Step 2: Prepare Shared Files

[.github/workflows/pack-folders.yml:29-32]()

```bash
mkdir -p shared_files
cp README.md README_en.md img.png shared_files/
```

This creates a staging directory containing documentation and assets that will be included in **every** packaged module, ensuring users have context regardless of which module they download.

#### Step 3: Generate Release Body

[.github/workflows/pack-folders.yml:34-158]()

The workflow constructs a bilingual (Chinese/English) release description through four sub-steps:

1. **Base Template** ([.github/workflows/pack-folders.yml:36-99]()): Defines module descriptions, quick start instructions, and support channels in both Chinese and English.
2. **Changelog Source Selection** ([.github/workflows/pack-folders.yml:101-141]()):
   - Tag trigger: reads `.github/CHANGELOG.md`
   - Manual trigger: uses `github.event.inputs.changelog` (can be a file path or inline text with `\n` separators)
   - If `.github/CHANGELOG.md` contains the `<!-- RELEASE:START -->` marker, only the block between `<!-- RELEASE:START -->` and `<!-- RELEASE:END -->` is extracted via `awk` and used as the changelog content, with a link to the full history file appended.
3. **Version Header** ([.github/workflows/pack-folders.yml:143-145]()): Prepends `# 版本 <tag>` to the changelog content using `github.ref_name`.
4. **Final Assembly** ([.github/workflows/pack-folders.yml:147-153]()): Concatenates the changelog section and the base template into `full_body.md`, which is passed to the release upload step.

#### Step 4: Package Modules

[.github/workflows/pack-folders.yml:139-176]()

The workflow iterates over `TARGET_FOLDERS` array:

```bash
TARGET_FOLDERS=(
  "MADDPG_Continous"
  "MATD3_Continous"
  "HAPPO-MAPPO_Continous_Heterogeneous"
  "MAPPO_Continous_Homogeneous"
  "RL_Learning-main"
  "动手学强化学习"
)
```

For each folder, the workflow:
1. Creates a temporary directory `temp_$output_name`
2. Copies the module directory with its complete internal structure
3. Adds shared files (`README.md`, `README_en.md`, `img.png`)
4. Creates a ZIP archive in `zips/` directory
5. Applies name transformation for non-ASCII folders (e.g., `动手学强化学习` → `hands_on_RL.zip`)

#### Step 5: Create GitHub Release

[.github/workflows/pack-folders.yml:178-187]()

Uses `softprops/action-gh-release@v1` to:
- Create a release with tag `github.ref_name`
- Set release title to `"Release ${{ github.ref_name }}"`
- Attach release body from `full_body.md`
- Upload all `.zip` files from the `zips/` directory

**Sources:** [.github/workflows/pack-folders.yml:1-187]()

### Changelog Management

`.github/CHANGELOG.md` uses a **two-part structure**:

| Section | Delimiters | Used by workflow |
|---------|-----------|-----------------|
| **Current release** | `<!-- RELEASE:START -->` … `<!-- RELEASE:END -->` | Automatically extracted and included in GitHub Release body |
| **Historical archive** | Below `<!-- RELEASE:END -->` | Not extracted; for manual reference only |

When the workflow reads `.github/CHANGELOG.md` and detects the `<!-- RELEASE:START -->` marker, it extracts only the block between the two markers using `awk` [.github/workflows/pack-folders.yml:125-129](). The extracted block is then prefixed with a "本次发布（This Release）" heading and a link to the full file. If the block is empty, the workflow falls back to the full file content.

Each entry in the current-release block uses an HTML anchor (`<a id="...">`) for deep linking, followed by a date and bullet-point description. Example structure from the current changelog [.github/CHANGELOG.md:9-32]():

```
<!-- RELEASE:START -->
<a id="feat-seed-marl-20260226"></a>
**2026.2.26**
1. Added `seed` parameter to HAPPO, MADDPG, MAPPO, MATD3 ...

<a id="fix-issue-8"></a>
**2026.2.19**
1. Fixed issue-8: obtain_episode() early-exit on done=True ...
<!-- RELEASE:END -->
```

The workflow prepends the version number extracted from `github.ref_name` to the changelog content before assembling `full_body.md` [.github/workflows/pack-folders.yml:143-153]().

**Sources:** [.github/CHANGELOG.md:1-48](), [.github/workflows/pack-folders.yml:106-153]()

## Version Control Strategy

### Root-Level Configuration

The root `.gitignore` establishes global exclusion patterns:

```gitignore
# System artifacts
.idea/
**/__pycache__
*.py[cod]
**/.DS_Store
Desktop.ini
Thumbs.db

# Python compilation artifacts
*.pyc
*.swp, *.swa, *.swo

# Development tools
venv/
.vscode/

# User-generated outputs
**/logs/
```

**Key design principle**: The root `.gitignore` excludes **system and development artifacts** but does NOT exclude algorithm-specific outputs. This allows per-module `.gitignore` files to implement custom strategies.

**Sources:** [.gitignore:1-43]()

### Module-Specific Strategies

```mermaid
graph LR
    subgraph Root[".gitignore (Root)"]
        R1["System files:<br/>__pycache__, .DS_Store"]
        R2["Dev tools:<br/>venv/, .vscode/"]
        R3["Global logs:<br/>**/logs/"]
    end
    
    subgraph MADDPG[".gitignore (MADDPG)"]
        M1["**/maddpg_models/<br/>(All trained models)"]
        M2["**/data/*<br/>(Training data)"]
        M3["**/logs/*<br/>(Training logs)"]
        M4["*.pth<br/>(PyTorch checkpoints)"]
        M5["!.gitkeep<br/>(Preserve directories)"]
    end
    
    subgraph MATD3[".gitignore (MATD3)"]
        T1["plot/matd3_data/**<br/>(CSV reward curves)"]
        T2["models/matd3_models/*<br/>(Most checkpoints)"]
        T3["!models/matd3_models/<br/>2025-09-21_19-46/**<br/>(PRESERVED reference)"]
    end
    
    subgraph HAPPO[".gitignore (HAPPO)"]
        H1["Inherits root patterns<br/>(No custom rules)"]
    end
    
    Root -.->|"Applies to all modules"| MADDPG
    Root -.->|"Applies to all modules"| MATD3
    Root -.->|"Applies to all modules"| HAPPO
```

**Sources:** [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-10]()

#### MADDPG Module Strategy

[MADDPG_Continous/.gitignore:1-18]()

**Exclusion patterns**:
- `**/maddpg_models/`: All trained model checkpoints
- `**/data/*`: Training data CSVs
- `**/logs/*`: TensorBoard and console logs
- `*.pth`: Any PyTorch state dictionaries

**Preservation mechanism**:
```gitignore
!**/maddpg_models/.gitkeep
!**/data/.gitkeep
!**/logs/.gitkeep
```

This pattern uses `.gitkeep` files to preserve empty directory structures in version control, ensuring that when users clone the repository, the expected output directories already exist. This prevents runtime errors from missing directories.

**Rationale**: MADDPG models can be large (multiple MB per checkpoint) and are user-generated. The algorithm itself is the intellectual contribution, not specific trained weights.

#### MATD3 Module Strategy

[MATD3_Continous/.gitignore:1-10]()

**Selective preservation pattern**:
```gitignore
# Ignore all models
models/matd3_models/*

# EXCEPT this specific reference implementation
!models/matd3_models/2025-09-21_19-46/
!models/matd3_models/2025-09-21_19-46/**
```

This **whitelist-after-blacklist** pattern uses negated rules (`!`) to preserve a specific checkpoint directory while excluding all others. The preserved checkpoint serves as:
1. **Reference implementation**: Demonstration of expected output format
2. **Quick start artifact**: Users can evaluate performance without training
3. **Validation baseline**: Ensures algorithm reproducibility

The preserved checkpoint includes:
- Actor and critic network weights for all agents
- Configuration parameters used during training
- Performance metrics (from accompanying CSVs)

**Trade-off**: This increases repository size but provides immediate usability. As noted in the CHANGELOG, this was a deliberate feature addition: "为 MATD3 添加了训练好的模型，可无需训练直接下载使用" (Added pre-trained models for MATD3, usable without training).

**Sources:** [MATD3_Continous/.gitignore:1-10](), [.github/CHANGELOG.md:3]()

#### HAPPO/MAPPO Strategy

These modules inherit only root-level patterns and do not define custom `.gitignore` files. This implies:
- Model checkpoints are user-generated and not tracked
- Standard Python artifacts are excluded via root configuration
- Directory structures are created programmatically at runtime

### Version Control Decision Matrix

| Asset Type | Tracked | Module | Justification |
|------------|---------|---------|---------------|
| Source code (`.py`) | ✅ Yes | All | Core intellectual property |
| Configuration files | ✅ Yes | All | Required for reproducibility |
| Documentation (`.md`) | ✅ Yes | All | Usage instructions |
| Training logs | ❌ No | All | User-generated, large size |
| Most model checkpoints | ❌ No | All | User-generated, large size |
| Reference checkpoint | ✅ Yes | MATD3 | Quick start demonstration |
| Data CSVs | ❌ No | All | Derived from training |
| System artifacts | ❌ No | All | Platform-specific |

**Sources:** [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-10]()

## Development Workflow

### Local Development Process

1. **Clone repository**: `git clone https://github.com/Ronchy2000/Multi-agent-RL.git`
2. **Navigate to module**: `cd MADDPG_Continous` (or any other module)
3. **Install dependencies**: `pip install -r requirements.txt`
4. **Run training**: `python main_train.py`
5. **Outputs**: Generated in `models/`, `data/`, `logs/` (ignored by git)

### Release Process

1. **Update changelog**: Edit `.github/CHANGELOG.md` with version changes
2. **Commit changes**: `git add . && git commit -m "Release v1.0.0"`
3. **Create tag**: `git tag v1.0.0`
4. **Push tag**: `git push origin v1.0.0`
5. **Automated packaging**: GitHub Actions triggers, creates release with 6 ZIP files
6. **Distribution**: Users download individual modules from GitHub Releases page

**Alternative**: Manual trigger via GitHub Actions UI with custom changelog input.

### Repository Maintenance

The flat module structure simplifies maintenance:
- **Adding new algorithms**: Create new top-level directory, add to `TARGET_FOLDERS` in workflow
- **Updating shared documentation**: Edit `README.md` and `README_en.md` at root
- **Deprecating algorithms**: Remove from `TARGET_FOLDERS`, archive directory
- **Cross-module changes**: Pattern matching ensures consistency (e.g., all modules use `main_train.py` or similar)

**Sources:** [.github/workflows/pack-folders.yml:143-150]()

## Design Rationale

### Module Independence

**Problem**: Researchers often need only one MARL algorithm, but traditional monolithic repositories force them to clone unnecessary code.

**Solution**: Each module is self-contained with its own entry points, dependencies, and output directories. The automated packaging workflow creates **zero-dependency ZIP files** that can be extracted and used immediately.

**Trade-off**: This creates some duplication (e.g., README files in every release) but dramatically improves usability for end users.

### Selective Checkpoint Preservation

**Problem**: Training MARL algorithms can take hours to days. First-time users want to see results immediately.

**Solution**: MATD3 preserves a reference checkpoint [MATD3_Continous/.gitignore:7-8](), allowing users to run evaluation without training.

**Trade-off**: Increases repository size but provides immediate value and validates reproducibility.

### Bilingual Release Notes

**Problem**: Repository has both Chinese and international users (evidenced by bilingual README files).

**Solution**: The workflow generates release notes in both Chinese and English [.github/workflows/pack-folders.yml:38-98](), ensuring accessibility for all users.

**Sources:** [.github/workflows/pack-folders.yml:38-98](), [MATD3_Continous/.gitignore:7-8]()

---

