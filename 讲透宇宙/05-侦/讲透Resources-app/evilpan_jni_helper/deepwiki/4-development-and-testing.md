<!-- source: DeepWiki mcp.deepwiki.com · repo evilpan/jni_helper · page 4 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This document covers the development workflow, testing infrastructure, and CI/CD pipeline for the JNI Helper toolkit. It explains how the project maintains code quality, automates builds, and validates functionality across the extraction tool and reverse engineering plugins.

For detailed information about the CI/CD pipeline implementation, see [CI/CD Pipeline](#4.1). For specifics about the demo application used in testing, see [Demo Application](#4.2).

## Development Workflow Overview

The JNI Helper project follows a continuous integration approach where every code change triggers automated testing using a demo Android application. The development cycle integrates APK building, JNI signature extraction, and plugin validation into a unified workflow.

### CI/CD Integration Flow

```mermaid
graph TD
    DEV["Developer Push"] --> TRIGGER["GitHub Actions Trigger"]
    TRIGGER --> CHECKOUT["actions/checkout@v4"]
    CHECKOUT --> JAVA_SETUP["actions/setup-java@v4<br/>Oracle JDK 17"]
    JAVA_SETUP --> APK_BUILD["./gradlew assembleDebug"]
    APK_BUILD --> DEPS["pip3 install -r requirements.txt"]
    DEPS --> TEST["./extract_jni.py demo_apk/app-debug.apk"]
    TEST --> DECISION{"startsWith(github.ref, 'refs/tags/')"}
    DECISION -->|Yes| RELEASE["softprops/action-gh-release@v2"]
    DECISION -->|No| END["Workflow Complete"]
    RELEASE --> END
    
    APK_BUILD --> APK_FILE["app-debug.apk"]
    APK_FILE --> TEST
    APK_FILE --> RELEASE
```

This diagram shows the automated workflow from code push to potential release, with the demo APK serving as the primary test artifact.

Sources: [.github/workflows/main.yml:1-30]()

### Build and Test Matrix

| Stage | Tool | Purpose | Output |
|-------|------|---------|--------|
| Checkout | `actions/checkout@v4` | Source code retrieval | Working directory |
| Java Setup | `actions/setup-java@v4` | Oracle JDK 17 installation | Java environment |
| APK Build | `./gradlew assembleDebug` | Demo application compilation | `app-debug.apk` |
| Dependencies | `pip3 install` | Python packages installation | Runtime environment |
| Extraction Test | `./extract_jni.py` | JNI signature extraction | `signature.json` |
| Release | `action-gh-release@v2` | Tagged release creation | GitHub release |

Sources: [.github/workflows/main.yml:11-29]()

## Testing Strategy

The testing approach validates the complete pipeline from APK analysis to signature generation. The system uses the demo application as a controlled test case containing known JNI methods and native libraries.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant GRADLE as "gradlew assembleDebug"
    participant APK as "app-debug.apk"
    participant EXTRACT as "extract_jni.py"
    participant OUTPUT as "signature.json"
    
    CI->>GRADLE: "cd demo_apk && bash ./gradlew assembleDebug --stacktrace"
    GRADLE->>APK: Generate debug APK
    APK-->>CI: "demo_apk/app/build/outputs/apk/debug/app-debug.apk"
    CI->>EXTRACT: "./extract_jni.py demo_apk/app/build/outputs/apk/debug/app-debug.apk"
    EXTRACT->>APK: Analyze DEX and SO files
    EXTRACT->>OUTPUT: Generate JNI signatures
    OUTPUT-->>CI: Validation complete
    
    Note over GRADLE,APK: "--stacktrace for debugging"
    Note over EXTRACT,OUTPUT: Tests full extraction pipeline
```

The test validates that `extract_jni.py` can successfully process the demo APK and generate valid JNI signature data without errors.

Sources: [.github/workflows/main.yml:19-23]()

## Continuous Integration Pipeline

The CI system runs on Ubuntu with specific permissions to enable release creation. The workflow triggers on every push event, ensuring immediate feedback on code changes.

### Pipeline Configuration

The workflow uses Oracle JDK 17 for Android development compatibility and installs Python dependencies before running extraction tests. The `contents: write` permission enables automated release creation when version tags are pushed.

```mermaid
flowchart LR
    PUSH["git push"] --> UBUNTU["runs-on: ubuntu-latest"]
    UBUNTU --> PERMISSIONS["contents: write"]
    PERMISSIONS --> ORACLE_JDK["Oracle JDK 17"]
    ORACLE_JDK --> GRADLEW["bash ./gradlew assembleDebug"]
    GRADLEW --> PIP["pip3 install -r requirements.txt"]
    PIP --> EXTRACT_TEST["./extract_jni.py app-debug.apk"]
    
    TAG_PUSH["git push --tags"] --> TAG_CHECK["startsWith(github.ref, 'refs/tags/')"]
    TAG_CHECK --> RELEASE_ACTION["softprops/action-gh-release@v2"]
    RELEASE_ACTION --> ARTIFACT["files: app-debug.apk"]
    RELEASE_ACTION --> NOTES["generate_release_notes: true"]
```

The pipeline supports both continuous testing and automated releases, with the demo APK serving as both test input and release artifact.

Sources: [.github/workflows/main.yml:5-29]()

## Local Development Setup

For local development, developers need to replicate the CI environment components:

### Required Tools
- **Java Development Kit**: Oracle JDK 17 for Android compatibility
- **Python Environment**: Python 3 with dependencies from `requirements.txt`
- **Android SDK**: For APK building and debugging
- **Gradle Wrapper**: Included in `demo_apk` directory

### Development Commands

```bash
# Build demo APK locally
cd demo_apk
bash ./gradlew assembleDebug --stacktrace

# Install Python dependencies
pip3 install -r requirements.txt

# Test extraction pipeline
./extract_jni.py demo_apk/app/build/outputs/apk/debug/app-debug.apk
```

This mirrors the exact commands used in the CI pipeline, ensuring consistency between local and automated testing environments.

Sources: [.github/workflows/main.yml:14-23]()

## Release Management

The CI system automatically creates GitHub releases when version tags are pushed. The release includes the demo APK as an artifact and generates release notes automatically.

### Release Trigger Mechanism

```mermaid
graph LR
    TAG["git tag v1.0.0"] --> PUSH["git push origin v1.0.0"]
    PUSH --> REF_CHECK["startsWith(github.ref, 'refs/tags/')"]
    REF_CHECK --> ACTION["softprops/action-gh-release@v2"]
    ACTION --> FILES["files: app-debug.apk"]
    ACTION --> NOTES["generate_release_notes: true"]
    FILES --> RELEASE["GitHub Release Created"]
    NOTES --> RELEASE
```

The release process ensures that every tagged version includes a tested APK artifact that demonstrates the toolkit's functionality.

Sources: [.github/workflows/main.yml:24-29]()

---

