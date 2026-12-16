<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/osx/resources/universalJavaApplicationStub.sh](src/osx/resources/universalJavaApplicationStub.sh)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)
- [src/website/img/jd-gui.png](src/website/img/jd-gui.png)

</details>



This document provides an introduction to JD-GUI, a standalone graphical utility that displays Java source code from `.class` files. It explains the purpose of the application, its main features, and presents a high-level overview of its architecture.

## What is JD-GUI?

JD-GUI is a Java decompiler with a graphical user interface that enables users to browse reconstructed Java source code from compiled class files. It provides immediate access to methods and fields without requiring the original source code, making it an essential tool for developers working with third-party libraries, legacy code, or lost source code.

Sources: [README.md:1-13]()

## Key Features

JD-GUI offers several key capabilities:

- Decompilation of Java class files into readable source code
- Browsing of reconstructed source code with instant access to methods and fields
- Support for opening single class files or archive files (JAR, WAR, etc.)
- Navigation through packages, classes, and their members
- Search functionality across decompiled code
- Ability to save decompiled source code
- Cross-platform support (Windows, macOS, Linux)

Sources: [README.md:10-13](), [README.md:35-38]()

## System Architecture Overview

JD-GUI is built using a modular architecture centered around the MVC (Model-View-Controller) pattern with extensive use of the Service Provider Interface (SPI) mechanism for extensibility.

### Core Components Diagram

```mermaid
graph TD
    subgraph "User Interface Components"
        App["App (Main Entry Point)"]
        MainView["MainView"]
        MainTabbedPanel["MainTabbedPanel"]
        TreeTabbedPanel["TreeTabbedPanel"]
        MenuBar["MenuBar"]
        ToolBar["ToolBar"]
    end
    
    subgraph "Controller Layer"
        MainController["MainController"]
    end
    
    subgraph "API and Service Layer"
        API["API Interface"]
        FileLoader["FileLoaderService"]
        SourceLoader["SourceLoaderService"]
        Indexer["IndexerService"]
        TreeNodeFactory["TreeNodeFactoryService"]
        TypeFactory["TypeFactoryService"]
        SourceSaver["SourceSaverService"]
    end
    
    subgraph "Decompilation System"
        ClassFilePage["ClassFilePage"]
        Decompiler["ClassFileToJavaSourceDecompiler"]
        ClassFilePrinter["ClassFilePrinter"]
    end
    
    subgraph "Container System"
        Container["Container"]
        JarContainer["JarContainer"]
        WarContainer["WarContainer"]
        GenericContainer["GenericContainer"]
    end
    
    App --> MainController
    MainController --> MainView
    MainView --> MainTabbedPanel
    MainView --> TreeTabbedPanel
    MainView --> MenuBar
    MainView --> ToolBar
    
    MainController --> API
    API --> FileLoader
    API --> SourceLoader
    API --> Indexer
    API --> TreeNodeFactory
    API --> TypeFactory
    API --> SourceSaver
    
    FileLoader --> Container
    Container --> JarContainer
    Container --> WarContainer
    Container --> GenericContainer
    
    MainTabbedPanel --> ClassFilePage
    ClassFilePage --> Decompiler
    Decompiler --> ClassFilePrinter
```

Sources: Architecture diagrams provided in the task description

### Decompilation Process Flow

The following sequence diagram illustrates how JD-GUI processes a class file:

```mermaid
sequenceDiagram
    participant User
    participant MC as "MainController"
    participant CF as "ClassFilePage"
    participant DC as "ClassFileToJavaSourceDecompiler"
    participant CP as "ClassFilePrinter"
    participant SL as "SourceLoader"
    
    User->>MC: Open .class file
    MC->>CF: Create page for class file
    
    alt Source code available
        CF->>SL: Try to load original source
        SL-->>CF: Return source code
    else Source code not available
        CF->>DC: decompile(entry)
        DC->>CP: print Java code
        CP-->>CF: Return formatted code
    end
    
    CF->>MC: Display code
    
    opt Background Source Loading
        CF->>SL: loadSource(entry, listener)
        Note over SL: Potentially download from Maven.org
        SL-->>CF: sourceLoaded(source)
        CF->>CF: Replace decompiled with source
    end
```

Sources: Architecture diagrams provided in the task description

## Extensibility via Service Provider Interface (SPI)

One of JD-GUI's key architectural features is its extensibility through Java's Service Provider Interface (SPI) mechanism. This allows components to be plugged in without modifying the core application code.

```mermaid
graph LR
    API["API Core"] --> SPIs["SPIs (Service Provider Interfaces)"]
    
    SPIs --> FileLoader["FileLoader"]
    SPIs --> TreeNodeFactory["TreeNodeFactory"]
    SPIs --> ContainerFactory["ContainerFactory"]
    SPIs --> Indexer["Indexer"]
    SPIs --> SourceLoader["SourceLoader"]
    SPIs --> SourceSaver["SourceSaver"]
    SPIs --> TypeFactory["TypeFactory"]
    
    FileLoader --> ClassFileLoader["ClassFileLoaderProvider"]
    FileLoader --> JarFileLoader["JarFileLoaderProvider"]
    
    ContainerFactory --> JarContainer["JarContainerFactoryProvider"]
    ContainerFactory --> WarContainer["WarContainerFactoryProvider"]
    ContainerFactory --> GenericContainer["GenericContainerFactoryProvider"]
    
    SourceLoader --> MavenOrgSourceLoader["MavenOrgSourceLoaderProvider"]
```

For more detailed information about the SPI architecture, see [Service Provider Interface System](#2.2).

Sources: Architecture diagrams provided in the task description

## Building and Package Distribution

JD-GUI is built using Gradle and can be packaged for multiple platforms:

| Platform | Output Format |
|----------|--------------|
| Windows  | .exe executable |
| macOS    | .app bundle |
| Linux    | .deb and .rpm packages |
| All      | .jar file |

```mermaid
flowchart TD
    Build["./gradlew build"] --> Jar["Generate JAR files"]
    Jar --> MinJar["jd-gui-x.y.z-min.jar"]
    Jar --> FullJar["jd-gui-x.y.z.jar"]
    
    Build --> Distributions["Platform Distributions"]
    Distributions --> Windows["Windows: jd-gui-windows-x.y.z.zip"]
    Distributions --> macOS["macOS: jd-gui-osx-x.y.z.tar"]
    Distributions --> Linux["Linux: jd-gui-x.y.z.deb, jd-gui-x.y.z.rpm"]
```

Sources: [README.md:15-27](), [src/osx/resources/universalJavaApplicationStub.sh:1-308]()

## Running JD-GUI

JD-GUI can be started in several ways:

- Double-clicking on the JAR file
- Using the platform-specific application (Windows .exe, macOS app, Linux package)
- Running via command line: `java -jar jd-gui-x.y.z.jar`

Basic operations include:
- Opening files via "File > Open File..." menu
- Using recent files from "File > Recent Files" menu
- Drag and drop files from the file explorer

Sources: [README.md:29-38]()

## Extending JD-GUI

JD-GUI can be extended by developing additional services that implement the SPI interfaces. Extensions can be added to the classpath when launching the application:

```
java -classpath jd-gui-x.y.z.jar;myextension1.jar;myextension2.jar org.jd.gui.App
```

For more detailed information about development guidelines and extension mechanisms, see [Development Guidelines](#8).

Sources: [README.md:40-52]()

## Related Information

For more detailed information about specific aspects of JD-GUI, refer to the following pages:

- [Architecture](#2) - Detailed architecture of JD-GUI
- [MVC Pattern](#2.1) - MVC implementation in JD-GUI
- [Service Provider Interface System](#2.2) - Detailed explanation of SPI architecture
- [Build System](#3) - How JD-GUI is built and packaged
- [Decompilation System](#4.1) - How class files are decompiled
- [Container and Navigation System](#6) - How JD-GUI handles file containers and navigation

---

