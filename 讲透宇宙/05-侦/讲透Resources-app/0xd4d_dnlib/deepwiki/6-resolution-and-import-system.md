<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 6 Resolution and Import System · fetched 2026-11-16 -->

# Resolution and Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyNameComparer.cs](src/DotNet/AssemblyNameComparer.cs)
- [src/DotNet/AssemblyResolver.cs](src/DotNet/AssemblyResolver.cs)
- [src/DotNet/IAssemblyResolver.cs](src/DotNet/IAssemblyResolver.cs)
- [src/DotNet/IResolver.cs](src/DotNet/IResolver.cs)
- [src/DotNet/ITypeDefFinder.cs](src/DotNet/ITypeDefFinder.cs)
- [src/DotNet/Importer.cs](src/DotNet/Importer.cs)
- [src/DotNet/NullResolver.cs](src/DotNet/NullResolver.cs)
- [src/DotNet/Pdb/Managed/DbiModule.cs](src/DotNet/Pdb/Managed/DbiModule.cs)
- [src/DotNet/Pdb/Managed/DbiNamespace.cs](src/DotNet/Pdb/Managed/DbiNamespace.cs)
- [src/DotNet/ReflectionExtensions.cs](src/DotNet/ReflectionExtensions.cs)
- [src/DotNet/Resolver.cs](src/DotNet/Resolver.cs)
- [src/DotNet/SigComparer.cs](src/DotNet/SigComparer.cs)
- [src/DotNet/TypeDefFinder.cs](src/DotNet/TypeDefFinder.cs)
- [src/DotNet/Utils.cs](src/DotNet/Utils.cs)
- [src/DotNet/Writer/DataWriter.cs](src/DotNet/Writer/DataWriter.cs)

</details>



The Resolution and Import System is the core infrastructure that enables dnlib to find type and member definitions across assembly boundaries and to convert `System.Reflection` types into dnlib's metadata model. This system consists of four main subsystems: assembly resolution (locating assemblies on disk), type/member resolution (finding definitions from references), signature comparison (determining type/member equality), and importing (converting external types into dnlib references).

For detailed information about reading assemblies from disk, see [Reading Assemblies](#3). For information about the type system itself, see [Type System](#5).

## Overview

When working with .NET assemblies, you frequently encounter references to types and members defined in other assemblies. For example, a `TypeRef` might reference `System.String` from mscorlib, or a `MemberRef` might reference a method in a different assembly. The Resolution and Import System provides the infrastructure to:

1. **Locate assemblies** on disk (GAC, local directories, probing paths)
2. **Resolve references** to their actual definitions (TypeRef → TypeDef, MemberRef → MethodDef/FieldDef)
3. **Compare types and signatures** to determine equivalence across different representations
4. **Import external types** from `System.Reflection` into dnlib's metadata model

This system is critical for any tool that needs to analyze relationships between assemblies, such as decompilers, obfuscators, or static analysis tools.

Sources: [src/DotNet/AssemblyResolver.cs:1-824](), [src/DotNet/Resolver.cs:1-164](), [src/DotNet/Importer.cs:1-676](), [src/DotNet/SigComparer.cs:1-1580]()

## Core Components

The following diagram shows the primary classes in the Resolution and Import System and their relationships:

```mermaid
graph TB
    subgraph "Assembly Resolution"
        IAssemblyResolver["IAssemblyResolver<br/>(interface)"]
        AssemblyResolver["AssemblyResolver<br/>Searches GAC, disk, probing paths"]
        ModuleContext["ModuleContext<br/>Shared resolver instance"]
    end
    
    subgraph "Type and Member Resolution"
        IResolver["IResolver<br/>(interface)"]
        Resolver["Resolver<br/>Resolves TypeRef/MemberRef"]
        ITypeDefFinder["ITypeDefFinder<br/>(interface)"]
        TypeDefFinder["TypeDefFinder<br/>Finds types in module"]
    end
    
    subgraph "Signature Comparison"
        SigComparer["SigComparer<br/>Compares types and signatures"]
        TypeEqualityComparer["TypeEqualityComparer"]
        MethodEqualityComparer["MethodEqualityComparer"]
        FieldEqualityComparer["FieldEqualityComparer"]
        SigComparerOptions["SigComparerOptions<br/>(flags enum)"]
    end
    
    subgraph "Import System"
        Importer["Importer<br/>Converts System.Reflection to dnlib"]
        ImportMapper["ImportMapper<br/>Custom type mapping"]
        ImporterOptions["ImporterOptions<br/>(flags enum)"]
    end
    
    subgraph "References"
        TypeRef["TypeRef<br/>External type reference"]
        MemberRef["MemberRef<br/>Method/field reference"]
        TypeSpec["TypeSpec<br/>Generic instantiation"]
        MethodSpec["MethodSpec<br/>Generic method instantiation"]
    end
    
    subgraph "Definitions"
        TypeDef["TypeDef<br/>Type definition"]
        MethodDef["MethodDef<br/>Method definition"]
        FieldDef["FieldDef<br/>Field definition"]
        AssemblyDef["AssemblyDef<br/>Assembly"]
    end
    
    IAssemblyResolver -.implemented by.-> AssemblyResolver
    IResolver -.implemented by.-> Resolver
    ITypeDefFinder -.implemented by.-> TypeDefFinder
    
    AssemblyResolver --> ModuleContext
    Resolver --> AssemblyResolver
    Resolver --> TypeDefFinder
    
    TypeEqualityComparer --> SigComparer
    MethodEqualityComparer --> SigComparer
    FieldEqualityComparer --> SigComparer
    SigComparer --> SigComparerOptions
    
    Importer --> ImportMapper
    Importer --> ImporterOptions
    Importer --> Resolver
    
    TypeRef -.resolves to.-> TypeDef
    MemberRef -.resolves to.-> MethodDef
    MemberRef -.resolves to.-> FieldDef
    TypeSpec -.resolves to.-> TypeDef
    MethodSpec -.uses.-> MethodDef
    
    Resolver -.produces.-> TypeDef
    Resolver -.produces.-> MethodDef
    Resolver -.produces.-> FieldDef
    AssemblyResolver -.produces.-> AssemblyDef
    Importer -.creates.-> TypeRef
    Importer -.creates.-> MemberRef
```

Sources: [src/DotNet/IAssemblyResolver.cs:9-18](), [src/DotNet/IResolver.cs:7-34](), [src/DotNet/AssemblyResolver.cs:14-822](), [src/DotNet/Resolver.cs:10-163](), [src/DotNet/SigComparer.cs:8-519](), [src/DotNet/Importer.cs:51-167]()

## Resolution Flow

The resolution process follows a multi-stage pipeline to locate definitions from references:

```mermaid
flowchart TD
    Start["Client Code<br/>Has TypeRef or MemberRef"]
    
    Start --> CheckCache{"Check Module's<br/>AssemblyResolver Cache"}
    CheckCache -->|Hit| ReturnCached["Return Cached<br/>AssemblyDef"]
    CheckCache -->|Miss| SearchPaths
    
    SearchPaths["Search Paths<br/>(ordered)"]
    SearchPaths --> PreSearch["1. PreSearchPaths<br/>(custom paths)"]
    PreSearch --> SearchGAC["2. GAC Search<br/>(if enabled)"]
    SearchGAC --> ModulePaths["3. Module Directory<br/>+ probing paths"]
    ModulePaths --> PostSearch["4. PostSearchPaths<br/>(custom paths)"]
    
    PostSearch --> LoadAsm{"Assembly<br/>Found?"}
    LoadAsm -->|Yes| FindExact{"FindExactMatch<br/>enabled?"}
    LoadAsm -->|No| ReturnNull["Return null"]
    
    FindExact -->|Yes| ExactCompare["Compare Assembly Name<br/>Exactly"]
    FindExact -->|No| ClosestCompare["Find Closest<br/>Version Match"]
    
    ExactCompare --> MatchResult{"Matches?"}
    MatchResult -->|Yes| CacheAdd["Add to Cache"]
    MatchResult -->|No| ReturnNull
    
    ClosestCompare --> CacheAdd
    CacheAdd --> EnableTypeDefCache{"EnableTypeDefCache<br/>enabled?"}
    EnableTypeDefCache -->|Yes| EnableCache["Enable type cache<br/>on all modules"]
    EnableTypeDefCache -->|No| ResolveType
    EnableCache --> ResolveType
    
    ResolveType["Resolve TypeRef<br/>within Assembly"]
    ResolveType --> CheckTypeDef{"Found in<br/>TypeDef table?"}
    CheckTypeDef -->|Yes| ReturnTypeDef["Return TypeDef"]
    CheckTypeDef -->|No| CheckExported["Check ExportedType<br/>table"]
    
    CheckExported --> ForwardChain{"Type<br/>Forwarded?"}
    ForwardChain -->|Yes| SearchPaths
    ForwardChain -->|No| ReturnNull
    
    ReturnCached --> End["Return Result"]
    ReturnTypeDef --> End
    ReturnNull --> End
```

Sources: [src/DotNet/AssemblyResolver.cs:213-283](), [src/DotNet/AssemblyResolver.cs:393-415](), [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Resolver.cs:76-95]()

## Assembly Resolution Details

`AssemblyResolver` is the primary class responsible for locating assemblies. It searches multiple locations in priority order:

| Search Location | Description | Configuration |
|----------------|-------------|---------------|
| **PreSearchPaths** | Custom paths searched first | `AssemblyResolver.PreSearchPaths` list |
| **GAC** | Global Assembly Cache (Windows) or Mono GAC | `AssemblyResolver.UseGAC` property |
| **Module Directory** | Same directory as the source module | Automatic |
| **Probing Paths** | Paths from .config file `<probing>` element | Parsed from assembly.dll.config |
| **PostSearchPaths** | Custom paths searched last | `AssemblyResolver.PostSearchPaths` list |

The resolver maintains an internal cache (`Dictionary<string, AssemblyDef>`) keyed by assembly full name to avoid redundant disk I/O:

```mermaid
graph LR
    Resolve["Resolve(IAssembly, ModuleDef)"]
    Resolve --> CheckCache{"Cache<br/>Contains Key?"}
    CheckCache -->|Yes| ReturnCached["Return Cached"]
    CheckCache -->|No| FrameworkRedirect["Apply Framework<br/>Redirect (optional)"]
    FrameworkRedirect --> Search["Search Paths"]
    Search --> Load["ModuleDefMD.Load(path)"]
    Load --> Compare["Compare Assembly Names"]
    Compare --> AddCache["Add to Cache"]
    AddCache --> Return["Return AssemblyDef"]
```

**Key Properties:**

- `FindExactMatch` (bool): If true, assembly version/token must match exactly. If false, finds closest version match.
- `EnableFrameworkRedirect` (bool): Redirects .NET Framework assemblies to match source module's framework version.
- `EnableTypeDefCache` (bool): Enables O(1) type lookup in resolved assemblies by building a hash table.
- `UseGAC` (bool): Whether to search the Global Assembly Cache.

Sources: [src/DotNet/AssemblyResolver.cs:139-210](), [src/DotNet/AssemblyResolver.cs:393-447](), [src/DotNet/AssemblyResolver.cs:467-495](), [src/DotNet/AssemblyResolver.cs:583-687]()

## Type and Member Resolution

The `Resolver` class resolves `TypeRef` and `MemberRef` instances to their actual definitions:

```mermaid
graph TB
    TypeRefResolve["TypeRef.Resolve()"]
    MemberRefResolve["MemberRef.Resolve()"]
    
    TypeRefResolve --> GetScope["Get ResolutionScope"]
    GetScope --> ScopeType{"Scope Type?"}
    
    ScopeType -->|AssemblyRef| ResolveAsm["Resolve Assembly<br/>(via IAssemblyResolver)"]
    ScopeType -->|ModuleDef| SearchModule["Search Module.Types"]
    ScopeType -->|ModuleRef| FindModule["Find Module in Assembly"]
    ScopeType -->|null| SearchCurrent["Search Current Module"]
    
    ResolveAsm --> FindType["Assembly.Find(TypeRef)"]
    FindType --> TypeDefFound{"TypeDef<br/>Found?"}
    TypeDefFound -->|Yes| ReturnTypeDef["Return TypeDef"]
    TypeDefFound -->|No| CheckExported["Check ExportedType<br/>Follow forwarding chain"]
    
    CheckExported --> ResolveAsm
    
    SearchModule --> TypeDefFound
    FindModule --> TypeDefFound
    SearchCurrent --> TypeDefFound
    
    MemberRefResolve --> GetParent["Get Parent<br/>(IMemberRefParent)"]
    GetParent --> ParentType{"Parent Type?"}
    
    ParentType -->|TypeRef| ResolveParent["Resolve TypeRef to TypeDef"]
    ParentType -->|TypeDef| UseDirect["Use TypeDef directly"]
    ParentType -->|TypeSpec| ExtractGeneric["Extract underlying type"]
    ParentType -->|ModuleRef| GetGlobalType["Get Module's GlobalType"]
    
    ResolveParent --> FindMember["TypeDef.Resolve(MemberRef)"]
    UseDirect --> FindMember
    ExtractGeneric --> ResolveParent
    GetGlobalType --> FindMember
    
    FindMember --> MemberFound{"Member<br/>Found?"}
    MemberFound -->|Yes| ReturnMember["Return MethodDef<br/>or FieldDef"]
    MemberFound -->|No| ReturnNull["Return null"]
```

The `Resolver` class uses `SigComparer` internally to match references with definitions, since names alone are insufficient (e.g., overloaded methods require signature comparison).

Sources: [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Resolver.cs:115-161](), [src/DotNet/Resolver.cs:76-112]()

## Signature Comparison System

`SigComparer` provides semantic equality testing for types, methods, fields, properties, and events. This is necessary because the same logical type can have multiple representations:

| Representation | Example | Usage Context |
|---------------|---------|---------------|
| `TypeDef` | Actual definition in module | When type is defined locally |
| `TypeRef` | Reference to external type | When type is from another assembly |
| `TypeSpec` | Generic instantiation like `List<int>` | When type has generic arguments |
| `TypeSig` | Type signature (in-memory) | When describing types in signatures |
| `ExportedType` | Type forwarded to another assembly | When type moved between assemblies |

The comparison must handle all combinations (TypeDef vs TypeRef, TypeRef vs TypeSpec, etc.) and determine semantic equality:

```mermaid
graph TB
    Compare["SigComparer.Equals(IType a, IType b)"]
    
    Compare --> CheckRef{"Same<br/>Reference?"}
    CheckRef -->|Yes| ReturnTrue["Return true"]
    CheckRef -->|No| GetKind["Determine Type Kinds"]
    
    GetKind --> BothSame{"Both Same<br/>Kind?"}
    BothSame -->|TypeDef vs TypeDef| CompareTypeDef["Compare Module + Name<br/>+ Namespace + Nesting"]
    BothSame -->|TypeRef vs TypeRef| CompareTypeRef["Compare Scope + Name<br/>+ Namespace + Nesting"]
    BothSame -->|TypeSpec vs TypeSpec| CompareSig["Compare TypeSig"]
    BothSame -->|TypeSig vs TypeSig| CompareSig
    
    BothSame -->|No| CrossKind["Cross-Kind Comparison"]
    CrossKind --> ResolveFirst["Resolve references<br/>if needed"]
    ResolveFirst --> CompareResolved["Compare resolved<br/>definitions"]
    
    CompareTypeDef --> CheckOptions["Apply SigComparerOptions"]
    CompareTypeRef --> CheckOptions
    CompareSig --> RecurseGeneric{"Contains<br/>Generic Args?"}
    
    CheckOptions --> CaseInsensitive{"CaseInsensitive<br/>flag set?"}
    CaseInsensitive -->|Yes| IgnoreCase["Case-insensitive<br/>string comparison"]
    CaseInsensitive -->|No| CaseSensitive["Case-sensitive<br/>string comparison"]
    
    RecurseGeneric -->|Yes| CompareArgs["Recursively compare<br/>generic arguments"]
    RecurseGeneric -->|No| CompareName["Compare element type"]
    
    CompareArgs --> AllMatch{"All Args<br/>Match?"}
    AllMatch -->|Yes| ReturnTrue
    AllMatch -->|No| ReturnFalse["Return false"]
    
    IgnoreCase --> Scope{"DontCompareTypeScope<br/>flag set?"}
    CaseSensitive --> Scope
    Scope -->|Yes| SkipScope["Skip scope comparison"]
    Scope -->|No| CompareScope["Compare module/assembly"]
    
    SkipScope --> ReturnTrue
    CompareScope --> Match{"All Parts<br/>Match?"}
    Match -->|Yes| ReturnTrue
    Match -->|No| ReturnFalse
    CompareName --> Match
```

**SigComparerOptions Flags** (key options):

| Flag | Effect |
|------|--------|
| `DontCompareTypeScope` | Ignores assembly/module when comparing types |
| `CompareMethodFieldDeclaringType` | Includes declaring type in method/field comparison |
| `CaseInsensitiveAll` | Case-insensitive name matching |
| `DontCompareReturnType` | Ignores return type in method comparison |
| `PrivateScopeIsComparable` | Allows PrivateScope members to match MemberRefs |
| `ReferenceCompareForMemberDefsInSameModule` | Uses reference equality for same-module members |

Sources: [src/DotNet/SigComparer.cs:358-519](), [src/DotNet/SigComparer.cs:906-1032](), [src/DotNet/SigComparer.cs:1124-1325](), [src/DotNet/SigComparer.cs:11-353]()

## Import System

The `Importer` converts `System.Reflection` types into dnlib's metadata model. This is essential when you need to reference .NET Framework types from code that uses System.Reflection (e.g., when generating IL that calls into the BCL):

```mermaid
graph TB
    ReflectionType["System.Type<br/>(System.Reflection)"]
    ReflectionMethod["MethodInfo<br/>(System.Reflection)"]
    ReflectionField["FieldInfo<br/>(System.Reflection)"]
    
    ImportType["Importer.Import(Type)"]
    ImportMethod["Importer.Import(MethodBase)"]
    ImportField["Importer.Import(FieldInfo)"]
    
    ReflectionType --> ImportType
    ReflectionMethod --> ImportMethod
    ReflectionField --> ImportField
    
    ImportType --> CheckMapper{"ImportMapper<br/>override?"}
    CheckMapper -->|Yes| UseMapper["Use custom mapping"]
    CheckMapper -->|No| CheckCorlib{"Is CorLib<br/>primitive?"}
    
    UseMapper --> CreateRef
    CheckCorlib -->|Yes| UseCorlib["Use module.CorLibTypes"]
    CheckCorlib -->|No| CheckElementType["Determine ElementType"]
    
    CheckElementType --> ElementKind{"Element<br/>Kind?"}
    ElementKind -->|Ptr/ByRef/Array| RecurseElement["Recursively import<br/>element type"]
    ElementKind -->|GenericInst| ImportGeneric["Import generic type def<br/>+ all generic arguments"]
    ElementKind -->|Var/MVar| CreateGenericParam["Create GenericVar or<br/>GenericMVar"]
    ElementKind -->|Class/ValueType| CreateTypeRef["Create TypeRef"]
    
    RecurseElement --> WrapSig["Wrap in PtrSig/<br/>ByRefSig/ArraySig"]
    ImportGeneric --> CreateGenericInstSig["Create GenericInstSig"]
    CreateGenericParam --> ReturnSig["Return TypeSig"]
    
    CreateTypeRef --> CheckModule{"In Same<br/>Module?"}
    CheckModule -->|Yes TryToUseDefs| ResolveDef["Resolve to TypeDef"]
    CheckModule -->|No| CreateResScope["Create AssemblyRef<br/>or ModuleRef"]
    
    ResolveDef --> UseDef["Return TypeDef"]
    CreateResScope --> CreateRef["Create TypeRef"]
    CreateRef --> TryResolve{"TryToUseDefs<br/>enabled?"}
    TryResolve -->|Yes| AttemptResolve["Attempt resolve<br/>to TypeDef"]
    TryResolve -->|No| ReturnRef["Return TypeRef"]
    AttemptResolve --> Found{"Resolved?"}
    Found -->|Yes| UseDef
    Found -->|No| ReturnRef
    
    UseCorlib --> ReturnSig
    WrapSig --> ReturnSig
    CreateGenericInstSig --> ReturnSig
    UseDef --> ReturnSig
    ReturnRef --> ReturnSig
    
    ImportMethod --> MethodKind{"Generic<br/>Method?"}
    MethodKind -->|Yes| CreateMethodSpec["Create MethodSpec<br/>+ GenericInstMethodSig"]
    MethodKind -->|No| CreateMemberRef["Create MemberRef<br/>with MethodSig"]
    
    ImportField --> CreateFieldRef["Create MemberRef<br/>with FieldSig"]
    
    CreateMethodSpec --> ReturnMethod["Return IMethod"]
    CreateMemberRef --> ReturnMethod
    CreateFieldRef --> ReturnField["Return IField"]
```

**ImporterOptions Flags:**

| Flag | Effect |
|------|--------|
| `TryToUseTypeDefs` | Returns `TypeDef` instead of `TypeRef` when type is in target module |
| `TryToUseMethodDefs` | Returns `MethodDef` instead of `MemberRef` when method is in target module |
| `TryToUseFieldDefs` | Returns `FieldDef` instead of `MemberRef` when field is in target module |
| `TryToUseDefs` | Combines all three above flags |
| `TryToUseExistingAssemblyRefs` | Reuses existing `AssemblyRef` instances when possible |

**ImportMapper** allows custom type mapping when entities have been renamed in the target module.

Sources: [src/DotNet/Importer.cs:169-262](), [src/DotNet/Importer.cs:446-532](), [src/DotNet/Importer.cs:612-669](), [src/DotNet/Importer.cs:54-90](), [src/DotNet/Importer.cs:12-49]()

## Common Usage Patterns

### Pattern 1: Basic Assembly Resolution

```csharp
// Create resolver with default context
var resolver = new AssemblyResolver();
resolver.DefaultModuleContext = new ModuleContext(resolver);

// Add custom search paths
resolver.PreSearchPaths.Add(@"C:\MyLibs");

// Resolve an assembly
var asmRef = module.GetAssemblyRef("System.Core");
var asmDef = resolver.Resolve(asmRef, module);

if (asmDef != null) {
    // Found assembly
    var types = asmDef.ManifestModule.Types;
}
```

### Pattern 2: Resolving TypeRef to TypeDef

```csharp
// Get or create a Resolver
var resolver = new Resolver(assemblyResolver);

// Resolve a TypeRef
TypeRef typeRef = /* ... */;
TypeDef typeDef = resolver.Resolve(typeRef, sourceModule);

if (typeDef != null) {
    // Successfully resolved
    var methods = typeDef.Methods;
}
```

### Pattern 3: Importing System.Reflection Types

```csharp
var module = ModuleDefMD.Load("MyAssembly.dll");
var importer = new Importer(module);

// Import a type
var stringType = importer.Import(typeof(string));
// Returns: TypeRef to System.String in mscorlib

// Import a method
var concatMethod = typeof(string).GetMethod("Concat", 
    new[] { typeof(string), typeof(string) });
var methodRef = importer.Import(concatMethod);
// Returns: MemberRef to String.Concat(string, string)
```

### Pattern 4: Comparing Types Across Assemblies

```csharp
var comparer = new SigComparer(SigComparerOptions.DontCompareTypeScope);

TypeRef typeRef1 = /* from module1 */;
TypeDef typeDef2 = /* from module2 */;

if (comparer.Equals(typeRef1, typeDef2)) {
    // Same logical type despite different representations
}

// Use predefined comparers
var typeEqComp = TypeEqualityComparer.Instance;
var methodEqComp = MethodEqualityComparer.DontCompareDeclaringTypes;
```

### Pattern 5: Using ModuleContext

```csharp
// ModuleContext ties resolver to modules
var resolver = new AssemblyResolver();
var moduleCtx = new ModuleContext(resolver);

// Load module with context
var module = ModuleDefMD.Load("Library.dll", moduleCtx);

// Resolver is automatically used for TypeRef.Resolve()
var typeRef = module.GetTypeRef("System", "Object");
var typeDef = typeRef.Resolve(); // Uses moduleCtx.AssemblyResolver
```

Sources: [src/DotNet/AssemblyResolver.cs:199-210](), [src/DotNet/Resolver.cs:28-29](), [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Importer.cs:118-167](), [src/DotNet/SigComparer.cs:524-589]()

## Caching and Performance

The Resolution and Import System uses several caching strategies to optimize performance:

| Cache Type | Location | Key | Purpose |
|-----------|----------|-----|---------|
| **Assembly Cache** | `AssemblyResolver.cachedAssemblies` | Assembly full name | Avoid re-loading assemblies from disk |
| **Module Search Paths** | `AssemblyResolver.moduleSearchPaths` | ModuleDef | Cache probing paths per module |
| **TypeDef Cache** | `ModuleDef.EnableTypeDefFindCache` | Type full name or TypeRef | O(1) type lookup instead of O(n) linear search |
| **Comparison Cache** | `RecursionCounter` in SigComparer | N/A | Prevent infinite recursion on circular type references |

**Performance Tips:**

1. Enable `AssemblyResolver.EnableTypeDefCache = true` (default) for resolved assemblies
2. Add frequently-searched directories to `PreSearchPaths` to avoid GAC searches
3. Set `FindExactMatch = false` to allow version-flexible resolution
4. Use `ITypeDefFinder.IsCacheEnabled = true` for O(1) type lookups in large modules
5. Reuse `SigComparer` and equality comparer instances instead of creating new ones

Sources: [src/DotNet/AssemblyResolver.cs:32-41](), [src/DotNet/AssemblyResolver.cs:252-261](), [src/DotNet/AssemblyResolver.cs:168-176](), [src/DotNet/TypeDefFinder.cs:29-71](), [src/DotNet/SigComparer.cs:540-542]()

## Error Handling

Resolution operations may fail for various reasons. The system provides both nullable and exception-throwing variants:

| Method Pattern | Behavior on Failure | Example |
|---------------|---------------------|---------|
| `Resolve(...)` | Returns `null` | `TypeDef td = typeRef.Resolve();` |
| `ResolveThrow(...)` | Throws exception | `TypeDef td = typeRef.ResolveThrow();` |

**Exception Types:**

- `AssemblyResolveException`: Assembly could not be located
- `TypeResolveException`: Type could not be resolved
- `MemberRefResolveException`: Method or field could not be resolved

Example error handling:

```csharp
try {
    var typeDef = resolver.ResolveThrow(typeRef, sourceModule);
    // Use typeDef
} catch (TypeResolveException ex) {
    // Handle resolution failure
    Console.WriteLine($"Failed to resolve: {ex.Message}");
}

// Or use null-checking pattern
var typeDef = resolver.Resolve(typeRef, sourceModule);
if (typeDef == null) {
    // Handle resolution failure
}
```

Sources: [src/DotNet/IAssemblyResolver.cs:56-64](), [src/DotNet/IResolver.cs:62-67](), [src/DotNet/IResolver.cs:76-81]()

## Related Pages

For more detailed information about specific subsystems:

- **[Assembly Resolution](#6.1)**: Detailed coverage of `AssemblyResolver`, GAC searching, probing paths, and framework redirection
- **[Type and Member Resolution](#6.2)**: In-depth explanation of `Resolver`, `TypeRef.Resolve()`, `MemberRef.Resolve()`, and `ExportedType` forwarding
- **[Signature Comparison (SigComparer)](#6.3)**: Complete guide to `SigComparer`, equality comparers, options flags, and hash code generation
- **[Importing Types (Importer)](#6.4)**: Detailed documentation on `Importer`, `ImportMapper`, converting System.Reflection types, and generic method handling

---

