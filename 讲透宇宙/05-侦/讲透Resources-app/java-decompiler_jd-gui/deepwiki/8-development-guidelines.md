<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 8 Development Guidelines · fetched 2026-11-16 -->

# Development Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory)

</details>



## Purpose and Scope

This page provides guidelines and information for developers who want to contribute to or extend JD-GUI. It covers environment setup, extension mechanisms, and development best practices. The document focuses on the technical aspects of JD-GUI development, with special emphasis on its Service Provider Interface (SPI) architecture that enables extensibility.

For information about the overall architecture of JD-GUI, see [Architecture](#2). For details about the build system, see [Build System](#3).

## Setting Up Your Development Environment

### Requirements

- JDK 8 or later
- Git
- Gradle (wrapper included in repository)

### Getting Started

1. Clone the repository:
   ```
   git clone https://github.com/java-decompiler/jd-gui.git
   cd jd-gui
   ```

2. Build the project:
   ```
   ./gradlew build
   ```

3. Run JD-GUI:
   ```
   ./gradlew run
   ```

### IDE Configuration

JD-GUI supports development in major Java IDEs. The repository contains specific gitignore entries for IDE-specific files:

- IntelliJ IDEA: Import as a Gradle project
- Eclipse: Import as a Gradle project
- Both IDEs will create configuration files that are already in `.gitignore`

Sources: [.gitignore:11-16](), [.gitignore:18-22]()

## Project Structure

JD-GUI follows a modular architecture with three main modules:

```mermaid
graph TD
    subgraph "Project Structure"
        API["api module: SPI interfaces"]
        APP["app module: application core"]
        SERVICES["services module: SPI implementations"]
        
        API <-- depends on --- APP
        API <-- depends on --- SERVICES
    end
```

### Key Directories

- `api/` - Contains SPI interfaces that define extension points
- `app/` - Main application logic and UI components
- `services/` - Default implementations of the SPI interfaces
- `src-generated/` - Generated sources (excluded from version control)

Sources: [.gitignore:7-9]()

## Extending JD-GUI with Service Provider Interfaces (SPI)

JD-GUI uses Java's Service Provider Interface (SPI) mechanism extensively for extensibility. This allows you to extend functionality without modifying the core codebase.

```mermaid
graph TB
    subgraph "JD-GUI Extension System"
        API["API Core"] -- "defines" --> SPIs["Service Provider Interfaces"]
        SPIs -- "implemented by" --> Providers["Service Providers"]
        Providers -- "registered in" --> META["META-INF/services files"]
        META -- "loaded via" --> ServiceLoader["Java ServiceLoader"]
    end
```

### Available Extension Points

JD-GUI offers multiple extension points through its SPI system:

| SPI Interface | Purpose | Examples |
|---------------|---------|----------|
| `ContainerFactory` | Creates container objects for different archive types | JarContainerFactoryProvider, WarContainerFactoryProvider |
| `FileLoader` | Loads specific file types | ClassFileLoaderProvider, JarFileLoaderProvider |
| `TreeNodeFactory` | Creates tree nodes for navigation panel | ClassFileTreeNodeFactoryProvider, PackageTreeNodeFactoryProvider |
| `Indexer` | Indexes file contents for search | JavaFileIndexerProvider, ZipFileIndexerProvider |
| `SourceSaver` | Saves decompiled source code | ClassFileSourceSaverProvider, ZipFileSourceSaverProvider |
| `TypeFactory` | Creates type representations | ClassFileTypeFactoryProvider |

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-34](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-10]()

## Implementing a Custom Service Provider

To extend JD-GUI with custom functionality, you need to implement the appropriate SPI interface and register your implementation.

### Step 1: Implement the SPI Interface

For example, to support a new archive format, implement the `ContainerFactory` interface:

```java
public class MyCustomContainerFactoryProvider implements ContainerFactory {
    @Override 
    public String[] getSelectors() { 
        return new String[] {"*:file:*.myformat"}; 
    }
    
    @Override
    public Container build(API api, Container.Entry entry) {
        // Implementation here
    }
}
```

### Step 2: Register Your Implementation

Create or edit a file in `META-INF/services/` with the fully qualified name of the SPI interface:

```
META-INF/services/org.jd.gui.spi.ContainerFactory
```

Add your implementation class name to this file:

```
com.example.MyCustomContainerFactoryProvider
```

### Key Concepts for Provider Implementation

1. **Selectors**: Each provider defines selectors that determine when it should be used
2. **Priority**: Order in the service file matters (providers listed first have higher priority)
3. **API Access**: Implementations receive access to the JD-GUI API for core functionality

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:25](), [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:17]()

## Provider Patterns and Best Practices

```mermaid
flowchart TD
    subgraph "Provider Implementation Pattern"
        START["Create Provider Class"] --> IMPL["Implement SPI Interface"]
        IMPL --> SELECTOR["Define Selectors"]
        SELECTOR --> REGISTER["Register in META-INF/services"]
        REGISTER --> TEST["Test with JD-GUI"]
    end
```

### Common Provider Patterns

1. **Selector Definition**: Use clear and specific selectors to ensure your provider is used only for appropriate files

   ```java
   @Override 
   public String[] getSelectors() { 
       return appendSelectors("*:file:*.myformat"); 
   }
   ```

2. **Inheritance**: Consider extending existing providers for similar file types

   ```java
   public class MyCustomSaverProvider extends ZipFileSourceSaverProvider {
       @Override 
       public String[] getSelectors() { 
           return new String[] {"*:file:*.myformat"}; 
       }
   }
   ```

3. **Exception Handling**: Use `ExceptionUtil.printStackTrace()` for debugging exceptions

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:23-67](), [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:15-33]()

## Detailed Provider Examples

### Container Factory Provider

Container factories create `Container` objects that represent file archives or directories.

```mermaid
graph LR
    subgraph "Container Factory System"
        API["API"] -- "selects" --> FACTORY["ContainerFactory"]
        FACTORY -- "creates" --> CONTAINER["Container"]
        CONTAINER -- "contains" --> ENTRIES["Container.Entry objects"]
    end
```

Key considerations:
- Order in META-INF/services is important (generic providers should be last)
- Each provider should handle specific file types

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7]()

### Source Saver Provider

Source saver providers enable saving decompiled source code to disk.

```mermaid
graph TD
    subgraph "Source Saving Process"
        API["API"] -- "calls" --> SAVER["SourceSaver"]
        SAVER -- "uses" --> PROVIDER["SourceSaverProvider"]
        PROVIDER -- "saves" --> FILES["Source Files"]
    end
```

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:23-67]()

### Indexer Provider

Indexer providers create search indexes for different file types.

```mermaid
graph TD
    subgraph "Indexing System"
        API["API"] -- "calls" --> INDEXER["Indexer"]
        INDEXER -- "creates" --> INDEXES["Indexes"]
        ENTRY["Container.Entry"] -- "is processed by" --> INDEXER
    end
```

Sources: [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:15-33]()

## Adding Support for New File Types

One of the most common extension tasks is adding support for a new file type. This typically requires implementing several providers:

1. **FileLoader Provider**: For opening the file
2. **TreeNodeFactory Provider**: For displaying the file in the tree
3. **ContainerFactory Provider** (for archive formats): For accessing the file's contents
4. **Indexer Provider**: For enabling search
5. **SourceSaver Provider**: For saving decompiled source

```mermaid
graph TD
    subgraph "New File Type Support"
        FILE["MyFormat File"] -- "opened by" --> LOADER["MyFormatFileLoaderProvider"]
        FILE -- "displayed as" --> TREENODE["MyFormatTreeNodeFactoryProvider"]
        FILE -- "contents accessed via" --> CONTAINER["MyFormatContainerFactoryProvider"]
        FILE -- "indexed by" --> INDEXER["MyFormatIndexerProvider"]
        FILE -- "saved by" --> SAVER["MyFormatSourceSaverProvider"]
    end
```

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-34](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-10]()

## Build and Deployment Considerations

When developing for JD-GUI, keep in mind how the application is built and deployed:

### SPI Configuration Merging

During the build process, all `META-INF/services` files from dependencies are merged. This means your extension's service provider files must be correctly structured to be recognized.

### ProGuard Minification

JD-GUI uses ProGuard for minification. Ensure your extensions properly preserve necessary classes and methods if they will be distributed with JD-GUI.

### Cross-Platform Compatibility

JD-GUI supports Windows, macOS, and Linux. Test your extensions on multiple platforms if possible.

## Contribution Guidelines

When contributing to JD-GUI:

1. **Follow License Requirements**: JD-GUI is distributed under GPLv3
2. **Document Your Changes**: Include comments and documentation
3. **Write Tests**: Ensure your code functions correctly
4. **Follow Existing Patterns**: Maintain consistency with the existing code

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Test thoroughly
5. Submit a pull request with a clear description

## Troubleshooting Common Issues

- **Provider Not Called**: Check your selectors and the order in META-INF/services
- **Build Failures**: Ensure dependencies are correctly declared
- **Runtime Errors**: Check for proper exception handling

## Conclusion

JD-GUI's SPI architecture makes it highly extensible. By implementing the appropriate interfaces and registering your providers, you can add support for new file types, customize existing functionality, or integrate with other tools.

For architectural details, see [Service Provider Interface System](#2.2).