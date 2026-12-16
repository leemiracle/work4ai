<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 7 Build and Deployment · fetched 2026-11-16 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)

</details>



This document describes the build and deployment process for the Frida interception and unpinning scripts. The primary purpose is to explain how individual script components are combined into deployable artifacts, the automated CI/CD pipeline in place, and how to manually build the scripts if needed.

For information about the actual configuration of these scripts once built, see [Setup and Configuration](#2).

## Build Process Overview

The frida-interception-and-unpinning project follows a concatenation-based build process. Individual JavaScript modules are combined into a single comprehensive script file that can be directly loaded into Frida. This approach offers several advantages:

- Simplified deployment (only one file needs to be loaded)
- Reduced overhead when loading scripts into Frida
- Preservation of the modular development structure while providing a convenient deployment artifact

```mermaid
flowchart TB
    subgraph "Source Files"
        A["config.js"] --> COMBINED
        B["native-connect-hook.js"] --> COMBINED
        C["android/android-proxy-override.js"] --> COMBINED
        D["android/android-system-certificate-injection.js"] --> COMBINED
        E["android/android-certificate-unpinning.js"] --> COMBINED
        F["android/android-certificate-unpinning-fallback.js"] --> COMBINED
    end
    
    COMBINED["Build Process (Concatenation)"] --> OUTPUT["android-frida-interception-script.js"]
    
    subgraph "Output"
        OUTPUT
    end
```

Sources: [.github/workflows/ci.yml:13-23]()

## CI/CD Pipeline

The project utilizes GitHub Actions to automate the build and deployment process. The pipeline is configured to build the combined script on every push and pull request, ensuring the script can be successfully created with each code change.

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as "GitHub Repository"
    participant CI as "GitHub Actions"
    participant Releases as "GitHub Releases"
    
    Developer->>GitHub: Push commit or PR
    GitHub->>CI: Trigger CI workflow
    Note over CI: Build combined script
    CI->>CI: Concatenate script files
    CI->>GitHub: Upload artifact
    
    alt Tagged Release (v*)
        Developer->>GitHub: Push tag (v*)
        GitHub->>CI: Trigger CI workflow
        CI->>CI: Build combined script
        CI->>Releases: Publish script to releases
    end
```

The CI workflow performs these key steps:

1. Checkout the repository code
2. Build the combined Android script using a simple concatenation process
3. Upload the resulting script as a build artifact
4. On tagged releases (tags starting with "v"), publish the script to GitHub Releases

Sources: [.github/workflows/ci.yml:1-47]()

## Build Artifact Structure

The build process generates a single JavaScript file that contains all necessary components for intercepting and unpinning mobile traffic. The file structure maintains the original order of the components, which is important for proper execution:

```mermaid
flowchart TD
    subgraph "android-frida-interception-script.js"
        A["Configuration Section"]
        B["Native Connection Hooks"]
        C["Android Proxy Override"]
        D["Android Certificate Injection"]
        E["Android Certificate Unpinning"]
        F["Android Certificate Unpinning Fallbacks"]
        
        A --> B --> C --> D --> E --> F
    end
```

Sources: [.github/workflows/ci.yml:17-23]()

## Manual Build Instructions

If you need to build the script manually, you can follow these steps:

1. Ensure you have the basic Unix tools installed, particularly `paste`
2. Create a build directory if it doesn't exist
3. Concatenate the required files in the correct order

Here's the command sequence to build the Android script manually:

```bash
mkdir -p ./build/

paste -sd'\n' ./config.js \
  ./native-connect-hook.js \
  ./android/android-proxy-override.js \
  ./android/android-system-certificate-injection.js \
  ./android/android-certificate-unpinning.js \
  ./android/android-certificate-unpinning-fallback.js \
  > ./build/android-frida-interception-script.js
```

This command concatenates all the necessary files with newlines between them and outputs the result to the specified file in the build directory.

Sources: [.github/workflows/ci.yml:13-23]()

## Deployment and Usage

After building the script, you need to:

1. Configure the built script by setting the required variables at the top of the file:
   - `CERT_PEM`: Your certificate in PEM format
   - `PROXY_HOST`: The hostname of your proxy server
   - `PROXY_PORT`: The port of your proxy server
   - Other optional configuration parameters as needed

2. Load the script into Frida using one of the following methods:
   - From Frida CLI: `frida -U -l ./build/android-frida-interception-script.js -f [target-app]`
   - From a Frida-based tool like Objection
   - Programmatically through the Frida API

### Release Artifacts

For official releases, pre-built scripts are available in the GitHub Releases section of the repository. These contain the same concatenated content but are versioned according to the release tag. The naming convention for these files is:

`android-frida-interception-script-refs/tags/v{version}.js`

Note that these pre-built scripts still require configuration by setting the `CERT_PEM`, `PROXY_HOST`, and `PROXY_PORT` variables in the file.

Sources: [.github/workflows/ci.yml:31-46]()

## Current Limitations

The current build pipeline only produces a combined script for Android. There is no automated build for iOS scripts or a combined cross-platform script. If iOS support is needed, the respective iOS scripts would need to be manually combined or loaded separately.

| Platform | Automated Build | Release Artifact |
|----------|----------------|--------------------|
| Android  | Yes            | android-frida-interception-script.js |
| iOS      | No             | N/A                |

Sources: [.github/workflows/ci.yml:13-23]()

---

