<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Constants.java](src/main/java/com/heliosdecompiler/helios/Constants.java)
- [src/main/java/com/heliosdecompiler/helios/Helios.java](src/main/java/com/heliosdecompiler/helios/Helios.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java](src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java)
- [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java](src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java)
- [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip](src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip)

</details>



This page provides comprehensive technical definitions and implementation details for Helios-specific terms, core classes, data structures, and subsystems. It serves as a reference manual for developers navigating the codebase.

---

## 1. Workspace, File Model & Data Structures

### OpenedFile
`OpenedFile` represents a loaded container or file (such as a `.jar`, `.zip`, `.apk`, or raw `.class` file) within the Helios workspace. It manages the underlying file bytes, provides entry access through virtual file systems, and hooks into `OpenedFileController` for loading, unloading, and refreshing workspace contents.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java()`

### TreeNode
`TreeNode` represents a node in the hierarchical navigation tree displayed by `FileTreeController`. It models directories, packages, classes, and archive entries, supporting tree diffing, lazy expansion, and custom icon rendering.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java()`

### ClassData
`ClassData` is a data holder structure containing raw class file byte arrays, constant pool details, and class metadata. It serves as the primary input unit passed into disassemblers and decompilers within the transformation pipeline.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java()`

### TransformationResult
`TransformationResult` encapsulates the output of a transformer execution. It holds either the resulting source code/disassembled text or an error state along with execution metrics.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java()`

### DATA_DIR
`DATA_DIR` is a `File` constant pointing to the application's root configuration and workspace directory located at `~/.helios`. It hosts subdirectories such as `addons`, `enjarify`, and `settings.xml`.

```java
public static final File DATA_DIR = new File(
        System.getProperty("user.home") + File.separator + "." + Constants.REPO_NAME.toLowerCase());
```
Sources: `src/main/java/com/heliosdecompiler/helios/Constants.java:29-30`

---

## 2. Transformer Subsystem & External Tooling

### Transformer
An abstract or API-level representation of a code processing engine (such as CFR, Fernflower, Procyon, Krakatau, or Javap). Transformers ingest `ClassData` and produce string-based outputs or modified bytecode.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:33-54()`

### TransformerType
`TransformerType` is a generic class used to categorize different kinds of transformation controllers, such as `TransformerType.DECOMPILER` and `TransformerType.DISASSEMBLER`.

```java
public class TransformerType<T extends BaseTransformerController<?>> {
    public static final TransformerType<DecompilerController<?>> DECOMPILER = new TransformerType<>("decompiler", "Decompiler");
    public static final TransformerType<DisassemblerController<?>> DISASSEMBLER = new TransformerType<>("disassembler", "Disassembler");
...
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`

### DecompilerController
`DecompilerController` is the base controller class managing decompiler implementations (CFR, Fernflower, Procyon, Krakatau). It exposes settings binding, configuration builders, and execution hooks for UI editor tabs.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java()`

### Krakatau
Krakatau is an integrated Python-based bytecode assembler and disassembler suite. Helios executes Krakatau scripts via external process wrappers (`ProcessController`) to perform round-trip bytecode manipulation.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java()`

### Enjarify
Enjarify is Google's Python-based DEX-to-JAR conversion tool. Bundled as a resource zip (`enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip`), Helios unpacks it to `ENJARIFY_DIR` at runtime to convert Android `.dex` packages into standard Java bytecode containers.

Sources: `src/main/java/com/heliosdecompiler/helios/Constants.java:26-32`, `src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip()`

---

## Diagram: Natural Language to Code Entity Space (Transformer Subsystem)

The following diagram bridges natural language concepts of the transformer subsystem to their concrete code entities in Guice and the controller layer.

```mermaid
graph TD
    A["NaturalLanguageTransformerType"] -->|MapsTo| B["TransformerType.DECOMPILER"]
    C["NaturalLanguageDecompilerEngine"] -->|ManagedBy| D["DecompilerController"]
    E["NaturalLanguagePythonAssembler"] -->|ImplementedBy| F["KrakatauDisassemblerController"]
    G["NaturalLanguageDexConverter"] -->|UnpackedTo| H["Constants.ENJARIFY_DIR"]
    
    B --> I["TransformerController"]
    D --> I
    F --> I
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:33-54`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`, `src/main/java/com/heliosdecompiler/helios/Constants.java:26-33`

---

## 3. Concurrency, Messaging & UI Controllers

### BackgroundTask
`BackgroundTask` represents an asynchronous background operation executed concurrently (managed via `BackgroundTaskHelper` and cached thread pools). It tracks progress and reports status changes to the UI layer.

Sources: `src/main/java/com/heliosdecompiler/helios/utils/BackgroundTaskHelper.java()`

### MessageHandler
`MessageHandler` defines the interface contract for prompt dialogs, error popups, long message viewers, and file choosers across the application.

```java
public interface MessageHandler {
    CompletableFuture<Void> handleLongMessage(Message shortMessage, String longMessage);
    void handleException(Message.FormattedMessage message, Throwable exception);
    void handleError(Message.FormattedMessage message, Runnable after);
    void handleMessage(Message.FormattedMessage message, Runnable after);
    void prompt(Message.FormattedMessage format, Consumer<Boolean> result);
    FileChooserView chooseFile();
}
```
Sources: `src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45`

### GraphicsProvider
`GraphicsProvider` is a Service Provider Interface (SPI) loaded dynamically via system properties in `Helios.main()` to initialize the UI framework (e.g., `JavaFXGraphicsProvider`).

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:59-63`, `src/main/java/com/heliosdecompiler/helios/ui/GraphicsProvider.java()`

### UserInterfaceController
`UserInterfaceController` is an abstraction layer managing OS-specific UI behaviors, window initialization, and integration hooks (such as `WindowsUIController` vs `UnsupportedUIController`).

```java
public static Class<? extends UserInterfaceController> getUIControllerImpl() throws ClassNotFoundException {
    if (OSUtils.getOS() == OSUtils.OS.WINDOWS) {
        return Class.forName("com.heliosdecompiler.helios.controller.ui.impl.WindowsUIController").asSubclass(UserInterfaceController.class);
    }
    return UnsupportedUIController.class;
}
```
Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:124-130`, `src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java()`

### NestedController
A design pattern used in JavaFX FXML views where child components have dedicated controller classes linked hierarchically to parent views.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/MainViewController.java()`

### GuiceFXMLLoader
A custom FXMLLoader utility that delegates controller instantiation to Google Guice injectors, allowing dependency injection into JavaFX view controllers.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/GuiceFXMLLoader.java()`

### CodeArea
`CodeArea` is a rich text editing component provided by RichTextFX, used within decompiler and disassembler views to render syntax-highlighted Java source code and bytecode listings.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/view/DecompilerView.java()`

---

## Diagram: Natural Language to Code Entity Space (UI & Bootstrap)

The following diagram maps high-level UI bootstrapping and messaging concepts to their corresponding classes in the codebase.

```mermaid
graph TD
    A["NaturalLanguageStartupSplash"] -->|Invokes| B["GraphicsProvider.startSplash"]
    C["NaturalLanguageDependencyInjector"] -->|Configures| D["Guice.createInjector"]
    E["NaturalLanguageErrorPopup"] -->|ImplementedBy| F["JavaFXMessageHandler"]
    G["NaturalLanguageOSUIHook"] -->|SelectedBy| H["UserInterfaceController"]
    
    B --> I["Helios.main"]
    D --> I
    F --> J["JavaFXMessageHandler"]
    H --> K["WindowsUIController"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:54-130`, `src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:37-38`

---

## 4. Configuration, Utilities & OS Integration

### Troolean
A three-state configuration type representing `TRUE`, `FALSE`, or `DEFAULT` (unset), allowing hierarchical override of user settings.

Sources: `src/main/java/com/heliosdecompiler/helios/settings/Troolean.java()`

### Either
`Either<L, R>` is a functional container type representing one of two possible values (typically left for errors/failures and right for successful results).

Sources: `src/main/java/com/heliosdecompiler/helios/utils/Either.java()`

### SemVer Update Flow
The semantic versioning update flow executed by `UpdateController`. At startup, Helios queries remote GitHub/CI release endpoints, compares the running version (`Constants.REPO_VERSION`) against the latest semantic release tag, and prompts the user to download updates.

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:104`, `src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java()`

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:54-142`, `src/main/java/com/heliosdecompiler/helios/Constants.java:22-39`, `src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45`