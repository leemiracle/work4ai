<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 6 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Mono.Cecil.Tests.props](Mono.Cecil.Tests.props)
- [Mono.Cecil/ExportedType.cs](Mono.Cecil/ExportedType.cs)
- [Test/Mono.Cecil.Tests.csproj](Test/Mono.Cecil.Tests.csproj)
- [Test/Mono.Cecil.Tests/BaseTestFixture.cs](Test/Mono.Cecil.Tests/BaseTestFixture.cs)
- [Test/Mono.Cecil.Tests/ModuleTests.cs](Test/Mono.Cecil.Tests/ModuleTests.cs)
- [Test/Mono.Cecil.Tests/ResolveTests.cs](Test/Mono.Cecil.Tests/ResolveTests.cs)
- [Test/Resources/assemblies/TypeForwarderLoop1.dll](Test/Resources/assemblies/TypeForwarderLoop1.dll)
- [Test/Resources/assemblies/TypeForwarderLoop2.dll](Test/Resources/assemblies/TypeForwarderLoop2.dll)
- [rocks/Test/Mono.Cecil.Rocks.Tests.csproj](rocks/Test/Mono.Cecil.Rocks.Tests.csproj)
- [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj](symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj)
- [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj](symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj)

</details>



This document covers the testing infrastructure and development practices used in the Mono.Cecil project. It provides guidance for contributors working on the codebase, including how to run tests, understand the test framework, and follow established development patterns. For information about the overall project structure and packaging, see [Project Structure](#5).

## Test Infrastructure

Mono.Cecil uses a comprehensive test infrastructure built on NUnit, centered around the `BaseTestFixture` class that provides utilities for testing assembly manipulation scenarios.

### BaseTestFixture Architecture

The test infrastructure is organized around several key components that work together to provide a robust testing environment:

```mermaid
graph TB
    BaseTestFixture["BaseTestFixture"]
    TestRunner["TestRunner"]
    TestCase["TestCase"]
    ModuleTestCase["ModuleTestCase"]
    CSharpTestCase["CSharpTestCase"]
    ILTestCase["ILTestCase"]
    CompilationService["CompilationService"]
    
    BaseTestFixture --> TestRunner
    BaseTestFixture --> TestCase
    TestCase --> ModuleTestCase
    TestCase --> CSharpTestCase
    TestCase --> ILTestCase
    TestRunner --> TestCase
    CSharpTestCase --> CompilationService
    ILTestCase --> CompilationService
    
    TestRunner --> ReadDeferred["ReadDeferred Mode"]
    TestRunner --> ReadImmediate["ReadImmediate Mode"]
    TestRunner --> WriteFromDeferred["WriteFromDeferred Mode"]
    TestRunner --> WriteFromImmediate["WriteFromImmediate Mode"]
```

The `BaseTestFixture` class provides several categories of functionality:

**Platform Detection**: Methods like `IgnoreOnMono()`, `IgnoreOnCoreClr()`, and `OnlyOnWindows()` allow tests to be conditionally executed based on the runtime environment [Test/Mono.Cecil.Tests/BaseTestFixture.cs:27-43]().

**Resource Management**: Utility methods for accessing test resources including assemblies, C# source files, and IL files [Test/Mono.Cecil.Tests/BaseTestFixture.cs:45-83]().

**Test Execution**: The `TestModule()`, `TestCSharp()`, and `TestIL()` methods provide standardized ways to execute tests with different input sources [Test/Mono.Cecil.Tests/BaseTestFixture.cs:126-139]().

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:25-157]()

### Test Execution Patterns

Tests in Mono.Cecil follow a consistent execution pattern that validates functionality across multiple scenarios:

```mermaid
flowchart TD
    TestStart["Test Starts"]
    TestCase["Create TestCase"]
    ReadDeferred["Run ReadDeferred"]
    ReadImmediate["Run ReadImmediate"]
    WriteFromDeferred["Run WriteFromDeferred"]
    WriteFromImmediate["Run WriteFromImmediate"]
    TestEnd["Test Complete"]
    
    TestStart --> TestCase
    TestCase --> ReadDeferred
    ReadDeferred --> ReadImmediate
    ReadImmediate --> WriteFromDeferred
    WriteFromDeferred --> WriteFromImmediate
    WriteFromImmediate --> TestEnd
```

Each test runs through four execution modes handled by the `TestRunner` class:

1. **ReadDeferred**: Loads the module with deferred reading mode
2. **ReadImmediate**: Loads the module with immediate reading mode  
3. **WriteFromDeferred**: Loads with deferred mode, runs the test, then writes and reloads
4. **WriteFromImmediate**: Loads with immediate mode, runs the test, then writes and reloads

This pattern ensures that Mono.Cecil's functionality works correctly in both reading modes and survives round-trip serialization [Test/Mono.Cecil.Tests/BaseTestFixture.cs:141-157]().

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:288-398]()

### Test Case Types

The testing infrastructure supports three primary test case types:

| Test Case Type | Purpose | Source Location |
|---|---|---|
| `ModuleTestCase` | Tests using pre-compiled assembly resources | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:234-248]() |
| `CSharpTestCase` | Tests using C# source files compiled at test time | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:250-267]() |
| `ILTestCase` | Tests using IL source files compiled at test time | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:269-286]() |

**Example Usage Pattern**:
```csharp
TestModule("hello.exe", module => {
    Assert.AreEqual("hello.exe", module.Name);
    Assert.AreEqual(new Guid("C3BC2BD3-2576-4D00-A80E-465B5632415F"), module.Mvid);
});
```

Sources: [Test/Mono.Cecil.Tests/ModuleTests.cs:77-85]()

## Test Project Structure

The Mono.Cecil test suite is organized into multiple projects that test different aspects of the library:

```mermaid
graph TB
    subgraph "Core Tests"
        MainTests["Mono.Cecil.Tests<br/>Core library tests"]
    end
    
    subgraph "Extension Tests"
        RocksTests["Mono.Cecil.Rocks.Tests<br/>Extension method tests"]
    end
    
    subgraph "Symbol Tests"
        PdbTests["Mono.Cecil.Pdb.Tests<br/>Windows PDB tests"]
        MdbTests["Mono.Cecil.Mdb.Tests<br/>Mono MDB tests"]
    end
    
    subgraph "Dependencies"
        Cecil["Mono.Cecil"]
        Rocks["Mono.Cecil.Rocks"]
        Pdb["Mono.Cecil.Pdb"]
        Mdb["Mono.Cecil.Mdb"]
    end
    
    MainTests --> Cecil
    RocksTests --> Cecil
    RocksTests --> MainTests
    RocksTests --> Rocks
    PdbTests --> Cecil
    PdbTests --> MainTests
    PdbTests --> Pdb
    MdbTests --> Cecil
    MdbTests --> MainTests
    MdbTests --> Mdb
```

### Test Project Configuration

All test projects share common configuration through `Mono.Cecil.Tests.props`:

- **Testing Framework**: NUnit 3.14.0 with Microsoft.NET.Test.Sdk 17.9.0
- **Target Frameworks**: .NET 8.0 and .NET Framework 4.0
- **Test Adapter**: NUnit3TestAdapter 4.5.0

The main test project includes additional dependencies for C# compilation on .NET 8.0 [Test/Mono.Cecil.Tests.csproj:6-10]().

Sources: [Test/Mono.Cecil.Tests.csproj:1-29](), [Mono.Cecil.Tests.props:1-16](), [rocks/Test/Mono.Cecil.Rocks.Tests.csproj:1-23](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:1-23](), [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj:1-23]()

## Development Practices

### Build Configuration

The project uses a centralized build configuration system through `Directory.Build.props`:

**Key Build Settings**:
- Assembly signing with `cecil.snk` key file
- Conditional compilation symbols for .NET Core (`NET_CORE`)
- Public signing on non-Windows platforms
- Source link integration for debugging

**Multi-targeting Support**:
- .NET 8.0 for modern development
- .NET Framework 4.0 for legacy compatibility
- Conditional package references based on target framework

Sources: [Directory.Build.props:1-31]()

### Resource Management

Tests rely heavily on pre-compiled test assemblies and source files stored in the `Resources` directory. The `BaseTestFixture` provides utilities to locate and access these resources:

```csharp
// Access pre-compiled assembly
var module = GetResourceModule("hello.exe");

// Compile C# source at test time  
TestCSharp("CustomAttributes.cs", module => { /* test logic */ });

// Compile IL source at test time
TestIL("generics.il", module => { /* test logic */ });
```

The resource location system automatically finds the `Resources` directory relative to the test source file [Test/Mono.Cecil.Tests/BaseTestFixture.cs:101-111]().

### Test Verification

Tests can optionally verify generated assemblies using the `CompilationService.Verify()` method, which ensures the output is valid .NET metadata [Test/Mono.Cecil.Tests/BaseTestFixture.cs:374-375]().

### Symbol Provider Testing

The framework supports testing with different symbol providers for debug information:

```csharp
TestModule("assembly.dll", module => { /* test */ }, 
    symbolReaderProvider: typeof(PdbReaderProvider),
    symbolWriterProvider: typeof(PdbWriterProvider));
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:126-139]()

## Test Examples

### Module Information Testing

A typical test verifies basic module properties:

```csharp
[Test]
public void ModuleInformation()
{
    TestModule("hello.exe", module => {
        Assert.IsNotNull(module);
        Assert.AreEqual("hello.exe", module.Name);
        Assert.AreEqual(new Guid("C3BC2BD3-2576-4D00-A80E-465B5632415F"), module.Mvid);
    });
}
```

Sources: [Test/Mono.Cecil.Tests/ModuleTests.cs:77-85]()

### Resolution Testing

Tests frequently verify that type and member resolution works correctly across assembly boundaries:

```csharp
[Test]
public void StringEmpty()
{
    var string_empty = GetReference<Func<string>, FieldReference>(() => string.Empty);
    var definition = string_empty.Resolve();
    
    Assert.IsNotNull(definition);
    Assert.AreEqual("System.String System.String::Empty", definition.FullName);
}
```

Sources: [Test/Mono.Cecil.Tests/ResolveTests.cs:17-31]()

### Roundtrip Testing

The framework supports testing debug information roundtrips:

```csharp
protected static ModuleDefinition RoundtripModule(ModuleDefinition module, RoundtripType roundtripType)
{
    // Write module with debug symbols
    module.Write(file, new WriterParameters {
        SymbolWriterProvider = symbolWriterProvider,
    });
    
    // Read back with debug symbols  
    return ModuleDefinition.ReadModule(file, new ReaderParameters {
        SymbolReaderProvider = symbolReaderProvider,
        InMemory = true
    });
}
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:165-205]()

---

