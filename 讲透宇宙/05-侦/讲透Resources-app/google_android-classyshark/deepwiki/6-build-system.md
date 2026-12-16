<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ClassySharkAndroid/build.gradle](ClassySharkAndroid/build.gradle)
- [ClassySharkWS/build.gradle](ClassySharkWS/build.gradle)
- [ClassySharkWS/gradlew](ClassySharkWS/gradlew)
- [ClassySharkWS/gradlew.bat](ClassySharkWS/gradlew.bat)
- [ClassySharkWS/src/META-INF/MANIFEST.MF](ClassySharkWS/src/META-INF/MANIFEST.MF)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java)
- [third_party/ASMDEX.LICENSE](third_party/ASMDEX.LICENSE)
- [third_party/java-binutils.LICENSE](third_party/java-binutils.LICENSE)

</details>



## Purpose and Scope

This document describes the build system used by ClassyShark, including build configuration, dependencies, and output artifacts. The build system is responsible for compiling source code, managing dependencies, and packaging the application for distribution.

ClassyShark uses Gradle as its primary build tool, with separate configurations for the desktop (ClassySharkWS) and Android (ClassySharkAndroid) versions.

## Build System Architecture

The build system is implemented using Gradle and is organized into separate build configurations for the desktop and Android applications.

```mermaid
graph TD
    subgraph "Build System Components"
        GR["Gradle Build Tool"]
        WB["ClassySharkWS Build"]
        AB["ClassySharkAndroid Build"]
        TD["Third-party Dependencies"]
    end
    
    subgraph "Build Outputs"
        JA["JAR Artifacts"]
        FA["Fat JAR"]
        AP["APK Artifacts"]
    end
    
    GR --> WB
    GR --> AB
    
    WB --> JA
    WB --> FA
    AB --> AP
    
    TD --> WB
    TD --> AB
    
    classDef nocolor fill:#fff,stroke:#000;
    class GR,WB,AB,TD,JA,FA,AP nocolor;
```

Sources: [ClassySharkWS/build.gradle:1-67](), [ClassySharkAndroid/build.gradle:1-24]()

## Desktop Build Configuration (ClassySharkWS)

The desktop version of ClassyShark uses a detailed Gradle configuration defined in `build.gradle`. This configuration specifies dependencies, source directories, and packaging options.

### Core Configuration

The core build settings establish the basic project parameters, including Java compatibility and repository sources.

```mermaid
classDiagram
    class "build.gradle" {
        +group: "classyshark"
        +version: "1.0-SNAPSHOT"
        +plugins: java, java-library-distribution
        +sourceCompatibility: 1.8
    }
    
    class "SourceConfiguration" {
        +sourceSets: main
        +java.srcDirs: src/
        +resources.srcDirs: src/
    }
    
    class "Repositories" {
        +flatDir: ../third_party
        +mavenCentral()
    }
    
    "build.gradle" --> "SourceConfiguration"
    "build.gradle" --> "Repositories"
```

Sources: [ClassySharkWS/build.gradle:1-27]()

### Custom Source Directory Structure

ClassyShark doesn't follow the standard Maven/Gradle project layout. Instead, it uses a custom source directory structure:

```
ClassySharkWS/
├── src/                  # Main source directory (non-standard location)
│   └── com/google/classyshark/  # Main package hierarchy
├── build.gradle          # Build configuration
├── gradlew               # Gradle wrapper script
└── third_party/          # Local dependencies
```

The build script is configured to handle this non-standard layout:

```
sourceSets {
    main {
        java {
            srcDirs = ['src/']
        }
        resources {
            srcDirs = ['src/']
        }
    }
}
```

Sources: [ClassySharkWS/build.gradle:17-27]()

### Dependency Management

The ClassySharkWS build configuration manages two types of dependencies:

1. **Local JAR dependencies** - Stored in the `third_party` directory
2. **Maven dependencies** - Retrieved from Maven Central

```mermaid
graph TD
    subgraph "Dependency Management"
        BD["build.gradle dependencies"]
        
        subgraph "Local Dependencies"
            LD["../third_party directory"]
            AS["asmdex-1.0.jar"]
            UT["util-2.0.6.jar"]
            JB["java-binutils.jar"]
        end
        
        subgraph "Maven Dependencies"
            MA["Maven Central Repository"]
            ASM["org.ow2.asm:asm-all:5.2"]
            DEX["org.smali:dexlib2:2.2.7"]
            BC["org.apache.bcel:bcel:6.5.0"]
            RF["com.squareup.retrofit2:converter-gson:2.9.0"]
            GS["com.google.code.gson:gson-parent:2.9.0"]
            GV["com.google.guava:guava:31.1-jre"]
            OK["com.squareup.okhttp3:okhttp:4.10.0"]
            OI["com.squareup.okio:okio:3.2.0"]
            RT["com.squareup.retrofit2:retrofit:2.9.0"]
        end
    end
    
    BD --> LD
    BD --> MA
    
    LD --> AS
    LD --> UT
    LD --> JB
    
    MA --> ASM
    MA --> DEX
    MA --> BC
    MA --> RF
    MA --> GS
    MA --> GV
    MA --> OK
    MA --> OI
    MA --> RT
    
    classDef nocolor fill:#fff,stroke:#000;
    class BD,LD,AS,UT,JB,MA,ASM,DEX,BC,RF,GS,GV,OK,OI,RT nocolor;
```

Sources: [ClassySharkWS/build.gradle:29-45]()

The dependencies serve the following purposes:

| Dependency | Purpose |
|------------|---------|
| asmdex-1.0.jar | DEX bytecode manipulation and analysis |
| util-2.0.6.jar | Utility functions |
| java-binutils.jar | Binary file utilities |
| asm-all | Java bytecode manipulation and analysis |
| dexlib2 | DEX file parsing and analysis |
| bcel | Java class file analysis |
| retrofit2 | REST API client for Java |
| gson | JSON serialization/deserialization |
| guava | Collection of utility classes |
| okhttp | HTTP client |
| okio | I/O library |

The `JavaDependenciesInspector` class references many of these libraries when analyzing APK dependencies, helping identify duplicate or deprecated libraries in analyzed applications.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java:48-148]()

### Packaging Configuration

The build system defines two JAR packaging tasks:

1. **Default JAR** - Contains only the ClassyShark classes
2. **Fat JAR** - Contains ClassyShark classes and all dependencies (self-contained executable)

```mermaid
graph TD
    subgraph "JAR Packaging"
        BP["build.gradle packaging"]
        
        subgraph "Default JAR Task"
            JT["jar task"]
            MF["MANIFEST.MF"]
            MC["Main-Class: com.google.classyshark.Main"]
            CP["Class-Path: configurations.compile"]
        end
        
        subgraph "Fat JAR Task"
            FJ["fatJar task"]
            FM["MANIFEST.MF"]
            FMC["Main-Class: com.google.classyshark.Main"]
            ZT["zipTree of all dependencies"]
        end
    end
    
    BP --> JT
    BP --> FJ
    
    JT --> MF
    MF --> MC
    MF --> CP
    
    FJ --> FM
    FM --> FMC
    FJ --> ZT
    
    classDef nocolor fill:#fff,stroke:#000;
    class BP,JT,MF,MC,CP,FJ,FM,FMC,ZT nocolor;
```

Sources: [ClassySharkWS/build.gradle:47-66](), [ClassySharkWS/src/META-INF/MANIFEST.MF:1-4]()

## Android Build Configuration

The Android version uses a separate Gradle configuration with Android-specific build settings.

```
buildscript {
    repositories {
        jcenter()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:3.0.0-beta2'
    }
}

allprojects {
    repositories {
        jcenter()
    }
}
```

Sources: [ClassySharkAndroid/build.gradle:1-24]()

## Build Process

The build process consists of several stages that transform source code into distributable artifacts.

```mermaid
flowchart TD
    subgraph "ClassySharkWS Build Process"
        A["Gradle Build Invocation"]
        B["Compile Java Sources"]
        C["Process Resources"]
        D["Copy Dependencies"]
        E["Generate Default JAR"]
        F["Generate Fat JAR (optional)"]
        G["Create Distribution (optional)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    classDef nocolor fill:#fff,stroke:#000;
    class A,B,C,D,E,F,G nocolor;
```

Common build tasks include:

1. **Clean build**: `./gradlew clean build`
2. **Create default JAR**: `./gradlew jar`
3. **Create fat JAR**: `./gradlew fatJar`
4. **Create distribution ZIP**: `./gradlew distZip`

Sources: [ClassySharkWS/build.gradle:5-66](), [ClassySharkWS/gradlew:1-172]()

## Build Exclusions

The repository's `.gitignore` file indicates which build artifacts and temporary files are not tracked in version control:

```
.gradle/
ClassySharkWS/.gradle/
ClassySharkWS/build/
ClassySharkWS/out/
ClassySharkWS/ClassyShark*.jar
```

This helps keep the repository clean and focused on source code rather than generated artifacts.

Sources: [.gitignore:1-46]()

## Third-Party Dependencies and Licensing

ClassyShark depends on several third-party libraries, each with its own license. These licenses are documented in the repository:

| Library | License | File |
|---------|---------|------|
| java-binutils | Eclipse Public License 1.0 | [third_party/java-binutils.LICENSE]() |
| ASMDEX | BSD 3-Clause License | [third_party/ASMDEX.LICENSE]() |

The build system ensures that these dependencies are properly included in the packaged application.

Sources: [third_party/java-binutils.LICENSE:1-70](), [third_party/ASMDEX.LICENSE:1-29]()

## Integration with Other Systems

The build system integrates with other ClassyShark components:

```mermaid
graph TD
    subgraph "System Integration"
        BS["Build System"]
        SG["SilverGhost Core Engine"]
        UI["User Interfaces"]
        UP["Update System"]
    end
    
    BS -->|"Packages"| SG
    BS -->|"Packages"| UI
    BS -->|"Configures"| UP
    
    classDef nocolor fill:#fff,stroke:#000;
    class BS,SG,UI,UP nocolor;
```

The build system provides the foundation that allows all other components to function together as a cohesive application.

Sources: [ClassySharkWS/build.gradle:1-67](), [ClassySharkWS/src/META-INF/MANIFEST.MF:1-4]()