<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 10 Dependency Injection and Service Registration · fetched 2026-11-16 -->

# Dependency Injection and Service Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.PowerShell/packages.lock.json](Diz.App.PowerShell/packages.lock.json)
- [Diz.App.Winforms/packages.lock.json](Diz.App.Winforms/packages.lock.json)
- [Diz.Controllers/Diz.Controllers/packages.lock.json](Diz.Controllers/Diz.Controllers/packages.lock.json)
- [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj](Diz.Core.Interfaces/Diz.Core.Interfaces.csproj)
- [Diz.Core.Interfaces/packages.lock.json](Diz.Core.Interfaces/packages.lock.json)
- [Diz.Core/packages.lock.json](Diz.Core/packages.lock.json)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Cpu.65816/packages.lock.json](Diz.Cpu.65816/packages.lock.json)
- [Diz.Import/packages.lock.json](Diz.Import/packages.lock.json)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)
- [Diz.Test/packages.lock.json](Diz.Test/packages.lock.json)

</details>



This page documents how DiztinGUIsh uses [LightInject](https://www.lightinject.net/) for inversion of control (IoC) across all Diz projects. It covers the assembly-scanning bootstrap mechanism, all service registrations in `DizCoreServicesCompositionRoot`, the CPU-module registrations, `Func`-based factory patterns for deferred instantiation, and how the test infrastructure participates in the container.

For details on specific services registered here, see the pages that describe them: project file management ([6]()), XML serialization ([6.1]()), migration ([6.2]()), controllers ([7]()), and testing utilities ([11]()).

---

## IoC Container

All Diz projects use **LightInject** (v6.6.4) as their IoC container. LightInject is a lightweight, high-performance container that supports `ICompositionRoot`-based registration, assembly scanning, delegate factories, and decorators.

The central entry point for container construction in tests is `DizServiceProvider.CreateServiceContainer()`, called from `ContainerFixture.CreateServiceContainer()` in [Diz.Test/Utils/ServiceContainerFixture.cs:85-86]().

---

## Assembly Auto-Scanning

**Bootstrap diagram — how `RegisterAssembly` triggers composition roots:**

```mermaid
flowchart TD
    A["DizCoreServicesDllRegistration\n.RegisterServicesInDizDlls(IServiceRegistry)"]
    B["serviceRegistry.RegisterAssembly(\"Diz*.dll\")"]
    C["Diz.Core.dll\nICompositionRoot implementations"]
    D["Diz.Cpu.65816.dll\nICompositionRoot implementations"]
    E["Diz.Controllers.dll\nICompositionRoot implementations"]
    F["Other Diz*.dll assemblies"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F

    C --> G["DizCoreServicesCompositionRoot.Compose()"]
    D --> H["DizCpu65816ServiceRoot.Compose()"]
```

Sources: [Diz.Core/services/CoreServices.cs:14-19]()

`DizCoreServicesDllRegistration.RegisterServicesInDizDlls` is a single static method that calls `serviceRegistry.RegisterAssembly("Diz*.dll")`. LightInject scans all loaded DLLs whose name matches the glob pattern, finds every class implementing `ICompositionRoot`, and calls `Compose(IServiceRegistry)` on each one.

This means adding a new DLL named `Diz.Something.dll` with its own `ICompositionRoot` implementation is sufficient to register its services — no manual wiring to the bootstrap call is needed.

---

## `DizCoreServicesCompositionRoot` Registrations

Defined in [Diz.Core/services/CoreServices.cs:22-73](). Decorated with `[UsedImplicitly]` because LightInject discovers and instantiates it through reflection.

**Registration map:**

| Interface | Concrete Type | Notes |
|---|---|---|
| `IFilesystemService` | `FilesystemService` | Standard file I/O abstraction |
| `IData` | `Data` | Core ROM data model |
| `IMigrationRunner` | `MigrationRunner` | Receives `IEnumerable<IMigration>` via constructor injection |
| `IProjectFactory` | `ProjectFactory` | Constructs `Project` instances |
| `IProjectImportSettingsFactory` | `ProjectImportSettingsFactory` | Builds import settings |
| `IProjectImporter` | `ProjectImporter` | Orchestrates ROM import |
| `IProjectFileUserPrefs` | `ProjectFileUserPrefs` | User-preference file model |
| `IProjectFileManager` | `ProjectFileManager` | Open/Save lifecycle for `.diz` files |
| `IXmlSerializerFactory` | `XmlSerializerFactory` | Creates configured ExtendedXmlSerializer instances |
| `IProjectXmlSerializer` | factory lambda | See factory section below |
| `IDataFactory` | `DataFactory` | Default `IData` factory |
| `IDataFactory` | `XmlSerializerFactory.SnesDataInterceptor` | Decorator over `DataFactory` |
| `IFileByteProvider` | `FileByteProviderSingleFile` | Default single-file provider |
| `FileByteProviderSingleFile` | `FileByteProviderSingleFile` | Registered as concrete type for factory use |
| `FileByteProviderMultipleFiles` | `FileByteProviderMultipleFiles` | Registered as concrete type for factory use |
| `ILinkedRomBytesProvider` | `LinkedRomBytesFileSearchProvider` | Locates the ROM file on disk when loading a project |

Sources: [Diz.Core/services/CoreServices.cs:22-73]()

---

## `IProjectXmlSerializer` Factory Registration

`IProjectXmlSerializer` is registered using an explicit factory lambda rather than a simple type mapping. This is because its constructor takes two already-registered services by interface:

```
IProjectXmlSerializer  ←  new ProjectXmlSerializer(
    xmlSerializerFactory: IXmlSerializerFactory,
    migrationRunner:      IMigrationRunner
)
```

[Diz.Core/services/CoreServices.cs:42-45]()

This pattern is used when a constructor argument cannot be matched by type alone (e.g., it requires a specific overloaded constructor or a non-default parameter).

---

## `Func`-Based Factory Registrations

Two factory patterns appear in `DizCoreServicesCompositionRoot`.

### `Func<string, IFileByteProvider>`

[Diz.Core/services/CoreServices.cs:52-60]()

A `Func<string, IFileByteProvider>` delegate is registered that dispatches on a string type key:

| Key string | Returns |
|---|---|
| `"Single"` | `FileByteProviderSingleFile` |
| `"Multiple"` | `FileByteProviderMultipleFiles` |
| anything else | throws `InvalidOperationException` |

Callers inject this delegate and invoke it with the appropriate key string, deferring the choice of implementation to call-time. This is how `ProjectFileManager` (and the controller layer — see [7]()) can select a file byte reading strategy without taking a direct dependency on either concrete type.

### Fallback: `IReadFromFileBytes`

[Diz.Core/services/CoreServices.cs:68-70]()

A `RegisterFallback` handler returns a new `ReadFromFileBytes` instance whenever `IReadFromFileBytes` is requested and no explicit registration is found. In tests, this default is overridden with a mock.

---

## `DataAddSnesApiDecorator` and the CPU Service Root

The `Diz.Cpu.65816` project provides `DizCpu65816ServiceRoot`, its own `ICompositionRoot`. It is discovered automatically by the assembly scan because its DLL matches `Diz*.dll`.

This composition root registers CPU-specific services including `DataAddSnesApiDecorator`, which wraps `IData` instances to attach SNES-specific API methods. For full details on what the CPU module registers, see [4]().

---

## Service Dependency Graph

**Diagram — key interface-to-implementation relationships in the container:**

```mermaid
flowchart LR
    subgraph "Diz.Core registrations"
        IFilesystemService["IFilesystemService"] --> FilesystemService["FilesystemService"]
        IData["IData"] --> Data["Data"]
        IMigrationRunner["IMigrationRunner"] --> MigrationRunner["MigrationRunner"]
        IProjectFileManager["IProjectFileManager"] --> ProjectFileManager["ProjectFileManager"]
        IXmlSerializerFactory["IXmlSerializerFactory"] --> XmlSerializerFactory["XmlSerializerFactory"]
        IProjectXmlSerializer["IProjectXmlSerializer"] --> ProjectXmlSerializer["ProjectXmlSerializer"]
        IFileByteProvider["IFileByteProvider"] --> FileByteProviderSingleFile["FileByteProviderSingleFile"]
        ILinkedRomBytesProvider["ILinkedRomBytesProvider"] --> LinkedRomBytesFileSearchProvider["LinkedRomBytesFileSearchProvider"]
        FuncFileBytes["Func(string, IFileByteProvider)"] --> FileByteProviderSingleFile
        FuncFileBytes --> FileByteProviderMultipleFiles["FileByteProviderMultipleFiles"]
        IDataFactory["IDataFactory"] --> DataFactory["DataFactory"]
        IDataFactory --> SnesDataInterceptor["XmlSerializerFactory.SnesDataInterceptor"]
    end

    subgraph "Constructor dependencies"
        ProjectXmlSerializer --> IXmlSerializerFactory
        ProjectXmlSerializer --> IMigrationRunner
        MigrationRunner --> IMigrations["IEnumerable(IMigration)"]
    end
```

Sources: [Diz.Core/services/CoreServices.cs:22-73]()

---

## Test Infrastructure

The `ContainerFixture` base class in [Diz.Test/Utils/ServiceContainerFixture.cs]() provides a self-contained LightInject scope for each test class. It:

1. Creates a `ServiceContainer` via `DizServiceProvider.CreateServiceContainer()`.
2. Calls `DizCoreServicesDllRegistration.RegisterServicesInDizDlls(container)` to perform the same assembly scan used in production.
3. Calls the virtual `Configure(IServiceRegistry)` method, allowing subclasses to override or add registrations.
4. Opens a scope and injects any private fields decorated with `[Inject]` by resolving them from the container.

**Diagram — test fixture service container lifecycle:**

```mermaid
sequenceDiagram
    participant T as "Test class\n(ContainerFixture subclass)"
    participant CF as "ContainerFixture"
    participant SP as "DizServiceProvider"
    participant REG as "DizCoreServicesDllRegistration"
    participant C as "IServiceContainer"

    T->>CF: constructor()
    CF->>SP: CreateServiceContainer()
    SP-->>CF: IServiceContainer
    CF->>REG: RegisterServicesInDizDlls(container)
    REG->>C: RegisterAssembly("Diz*.dll")
    CF->>T: Configure(container) [virtual override]
    T->>C: Register<IFoo, Bar>() [overrides]
    CF->>CF: BeginScope()
    CF->>CF: InjectPrivateFields()
    Note over CF: Resolves [Inject]-tagged fields\nfrom the container scope
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()

### The `[Inject]` Attribute

Fields on a `ContainerFixture` subclass annotated with `[Inject]` are automatically resolved from the container after construction. Example from tests:

```csharp
[Inject] private readonly IProjectXmlSerializer serializer = null!;
[Inject] private readonly ISnesSampleProjectFactory sampleProjectCreator = null!;
```

[Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:16-17]()

If `injectOnlyTaggedFields` is `true` (the default), only `[Inject]`-tagged fields are resolved. If `injectFieldsOnlyIfNull` is `true` (the default), fields that have already been assigned are left alone.

### Overriding Registrations in Tests

`ContainerFixture` subclasses can override `Configure(IServiceRegistry)` to replace registrations. They can also override `ConfigureAndRegisterServiceContainer()` to re-register services after the global scan has run, since later registrations overwrite earlier ones in LightInject.

The `Bug050Fixture` test class in [Diz.Test/bugs/Bug050_JapaneseText.cs:162-197]() demonstrates both patterns:

- `Configure()` replaces `IReadFromFileBytes` with a mock.
- `ConfigureAndRegisterServiceContainer()` re-registers `IProjectXmlSerializer` with a custom `migrateLoadedXmlToVersion` argument to restrict which migrations run during the test.

---

## Summary of Composition Roots

| Class | DLL | Purpose |
|---|---|---|
| `DizCoreServicesCompositionRoot` | `Diz.Core.dll` | All core domain services |
| `DizCpu65816ServiceRoot` | `Diz.Cpu.65816.dll` | CPU emulation services, `DataAddSnesApiDecorator` |
| *(controller root)* | `Diz.Controllers.dll` | Controller and factory registrations |

All are discovered automatically by `DizCoreServicesDllRegistration.RegisterServicesInDizDlls` via `serviceRegistry.RegisterAssembly("Diz*.dll")`.

Sources: [Diz.Core/services/CoreServices.cs:14-19](), [Diz.Test/Utils/ServiceContainerFixture.cs:44-48]()

---

