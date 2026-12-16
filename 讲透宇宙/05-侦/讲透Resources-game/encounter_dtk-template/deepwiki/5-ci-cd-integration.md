<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 5 CI/CD Integration · fetched 2026-11-16 -->

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github.example/workflows/build.yml](.github.example/workflows/build.yml)
- [docs/github_actions.md](docs/github_actions.md)

</details>



This document explains the Continuous Integration and Continuous Deployment (CI/CD) capabilities provided by the DTK Template repository. It covers how to set up automated builds using GitHub Actions, configure the necessary build environment, and track decompilation progress through CI artifacts.

## Overview

The DTK Template includes a CI/CD integration framework that enables automated building and testing whenever code changes are pushed or pull requests are submitted. The system is designed to keep copyrighted game assets private while making the decompilation codebase public, requiring a specific dual-repository setup.

```mermaid
flowchart LR
    A["Code Repository<br>(Public)"] --> |"push/PR events"| B["GitHub Actions"]
    C["Build Repository<br>(Private)"] --> |"provides"| D["Container Image"]
    D --> B
    B --> E["Build Process"]
    E --> F["Map Files (.MAP)"]
    E --> G["Progress Report (report.json)"]
```

Sources: [.github.example/workflows/build.yml](/), [docs/github_actions.md](/docs/github_actions.md)

## Repository Structure

The CI/CD setup involves two separate repositories:

1. **Main Repository** (public): Contains the decompilation code, build system, and GitHub Actions workflow
2. **Build Repository** (private): Contains original game assets and creates the build container

This separation preserves the legal integrity of the project by keeping copyrighted game assets private while making the decompilation progress public.

```mermaid
flowchart TB
    subgraph "Public Repository"
        A["dtk-template"]
        A1[".github/workflows/build.yml"]
        A2["configure.py"]
        A3["build system"]
    end
    
    subgraph "Private Repository"
        B["dtk-template-build"]
        B1["orig/GAMEID/"]
        B2["Dockerfile"]
    end
    
    subgraph "GitHub Container Registry"
        C["ghcr.io/my/game-build:main"]
    end
    
    B1 --> |"contains"| B3["Original game files"]
    B --> |"builds & publishes"| C
    A1 --> |"container: reference"| C
    C --> |"provides to"| A1
```

Sources: [docs/github_actions.md:9-27](/docs/github_actions.md), [.github.example/workflows/build.yml:9-12](/github.example/workflows/build.yml)

## Setting Up the Build Repository

The build repository is essential as it provides the original game assets needed for verification while keeping them private:

1. Create a private repository from the `encounter/dtk-template-build` template
2. Add your game's assets to the `orig/GAMEID` directory
3. Wait for the container build action to complete
4. Configure package access permissions for your main repository

```mermaid
sequenceDiagram
    actor User
    participant MainRepo as "Main Repository"
    participant BuildRepo as "Build Repository"
    participant GHCR as "GitHub Container Registry"
    
    User->>BuildRepo: Create private repository
    User->>BuildRepo: Add game assets to orig/GAMEID/
    BuildRepo->>GHCR: Build and publish container
    User->>GHCR: Grant "Read" access to Main Repository
    MainRepo->>GHCR: Pull container during workflow
```

Sources: [docs/github_actions.md:9-27](/docs/github_actions.md)

## Configuring GitHub Actions Workflow

To configure the GitHub Actions workflow in your main repository:

1. Rename `.github.example` to `.github`
2. Update the `container:` reference in `build.yml` to point to your build container
3. Replace `GAMEID` with your game's ID (or list of IDs for multi-version support)
4. Commit and push the changes

The workflow file [`build.yml`](/github.example/workflows/build.yml) defines a job that:
- Runs on Ubuntu using your private container image
- Checks out the repository code
- Copies original game files from the container
- Builds the project using `configure.py` and `ninja`
- Uploads map files and progress reports as artifacts

```mermaid
flowchart TD
    A["GitHub Actions<br>build job"] --> B["actions/checkout@v4"]
    B --> C["Git config setup"]
    C --> D["Copy orig/ directory"]
    D --> E["configure.py --map --version"]
    E --> F["ninja all_source progress report.json"]
    F --> G["Upload artifacts"]
    G --> H["Map files (.MAP)"]
    G --> I["Progress report (report.json)"]
```

Sources: [.github.example/workflows/build.yml:20-54](/github.example/workflows/build.yml), [docs/github_actions.md:28-38](/docs/github_actions.md)

## Build Process in CI

The CI build process executes the following key commands:

```
python configure.py --map --version ${{ matrix.version }} --binutils /binutils --compilers /compilers
ninja all_source progress build/${{ matrix.version }}/report.json
```

These commands:
1. Configure the build for a specific game version
2. Generate build files using `configure.py`
3. Compile all source files with `ninja all_source`
4. Calculate and record progress with `ninja progress`
5. Create a JSON report containing decompilation metrics

Sources: [.github.example/workflows/build.yml:36-40](/github.example/workflows/build.yml)

## Package Configuration

To enable your main repository's workflow to access the build container:

1. Go to your build repository's package settings on GitHub
2. Navigate to the container package settings
3. Under "Manage Actions access", add your main repository with the "Read" role

This configuration ensures your CI/CD workflow can access the build environment without exposing original game assets.

| Repository | Role | Purpose |
|------------|------|---------|
| Build repository | Owner | Creates and manages the container |
| Main repository | Read | Uses the container for CI builds |

Sources: [docs/github_actions.md:22-26](/docs/github_actions.md)

## Build Artifacts

The workflow generates and uploads two types of artifacts:

1. **Map Files** (`.MAP`): Generated during linking, useful for debugging
2. **Progress Report** (`report.json`): Contains decompilation metrics

These artifacts are available for download from the GitHub Actions run page and provide valuable information about the build and current decompilation status.

```mermaid
flowchart TD
    A["ninja build process"] --> B["build/$GAMEID/*.MAP"]
    A --> C["build/$GAMEID/report.json"]
    B --> |"actions/upload-artifact@v4"| D["GitHub Actions<br>Artifacts Storage"]
    C --> |"actions/upload-artifact@v4"| D
    D --> E["Download via GitHub UI"]
    D --> F["Access via GitHub API"]
```

Sources: [.github.example/workflows/build.yml:42-54](/github.example/workflows/build.yml)

## Integration with decomp.dev

Once your CI/CD pipeline is operational, you can integrate with decomp.dev to track decompilation progress:

1. Ensure the build workflow runs successfully on the main branch
2. Visit https://decomp.dev/manage/new
3. Select your GitHub repository
4. Complete the registration process

The decomp.dev service will use the progress reports from your CI builds to visualize and track decompilation progress over time.

Sources: [docs/github_actions.md:40-46](/docs/github_actions.md)

## Security Considerations

When setting up CI/CD for decompilation projects:

- **Never** include original game assets in the public repository
- Keep the build repository strictly private
- Configure minimal access permissions for GitHub Packages
- Review GitHub Actions logs to ensure no sensitive information is exposed

Sources: [docs/github_actions.md:13-14](/docs/github_actions.md)

## Troubleshooting

If you encounter issues with your CI/CD setup:

- Verify the build container is correctly referenced in your workflow
- Check that the game assets are properly placed in the build repository
- Ensure package access permissions are configured correctly
- Review GitHub Actions logs for specific error messages

For additional help, the GC/Wii Decompilation Discord's #decomp.dev channel is a recommended resource.

Sources: [docs/github_actions.md:46](/docs/github_actions.md)

---

