<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 6 Metadata System · fetched 2026-11-16 -->

# Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example2.Extension/Colorizer.cs](Extensions/Examples/Example2.Extension/Colorizer.cs)
- [Extensions/dnSpy.Analyzer/AnalyzerService.cs](Extensions/dnSpy.Analyzer/AnalyzerService.cs)
- [Extensions/dnSpy.Analyzer/Commands.cs](Extensions/dnSpy.Analyzer/Commands.cs)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.Designer.cs](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.Designer.cs)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.resx)
- [Extensions/dnSpy.Analyzer/TreeNodes/AttributeAppliedToNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/AttributeAppliedToNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventFiredByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventFiredByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/FieldAccessNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/FieldAccessNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/FieldNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/FieldNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfaceEventImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfaceEventImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfaceMethodImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfaceMethodImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfacePropertyImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfacePropertyImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodOverridesNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodOverridesNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodUsedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/PropertyNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/PropertyNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/PropertyOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/PropertyOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/ScopedWhereUsedAnalyzer.cs](Extensions/dnSpy.Analyzer/TreeNodes/ScopedWhereUsedAnalyzer.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/SearchNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/SearchNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/SubtypesNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/SubtypesNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeExposedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeExposedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeExtensionMethodsNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeExtensionMethodsNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeInstantiationsNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeInstantiationsNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeUsedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/VirtualMethodUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/VirtualMethodUsedByNode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdEventDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdEventDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdExportedTypeCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdExportedTypeCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPointerDataStream.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPointerDataStream.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPropertyDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPropertyDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/LazyList.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/LazyList.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MDAPI.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MDAPI.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MetaData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MetaData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedConstructorDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedConstructorDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedMethodDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedMethodDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFieldRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFieldRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpec.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpec.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpecRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpecRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdConstructorDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdConstructorDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEventDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEventDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdMethodDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdMethodDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdPropertyDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdPropertyDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj)
- [Extensions/dnSpy.StringSearcher/Commands.cs](Extensions/dnSpy.StringSearcher/Commands.cs)
- [Extensions/dnSpy.StringSearcher/ConstantStringReference.cs](Extensions/dnSpy.StringSearcher/ConstantStringReference.cs)
- [Extensions/dnSpy.StringSearcher/CustomAttributeStringReference.cs](Extensions/dnSpy.StringSearcher/CustomAttributeStringReference.cs)
- [Extensions/dnSpy.StringSearcher/ILStringReference.cs](Extensions/dnSpy.StringSearcher/ILStringReference.cs)
- [Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.Designer.cs](Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.Designer.cs)
- [Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.resx](Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.resx)
- [Extensions/dnSpy.StringSearcher/StringFormatter.cs](Extensions/dnSpy.StringSearcher/StringFormatter.cs)
- [Extensions/dnSpy.StringSearcher/StringReference.cs](Extensions/dnSpy.StringSearcher/StringReference.cs)
- [Extensions/dnSpy.StringSearcher/StringReferenceKind.cs](Extensions/dnSpy.StringSearcher/StringReferenceKind.cs)
- [Extensions/dnSpy.StringSearcher/StringReferenceKindConverter.cs](Extensions/dnSpy.StringSearcher/StringReferenceKindConverter.cs)
- [Extensions/dnSpy.StringSearcher/StringReferencesService.cs](Extensions/dnSpy.StringSearcher/StringReferencesService.cs)
- [Extensions/dnSpy.StringSearcher/StringReferencesToolWindowContent.cs](Extensions/dnSpy.StringSearcher/StringReferencesToolWindowContent.cs)
- [Extensions/dnSpy.StringSearcher/StringSearcherConstants.cs](Extensions/dnSpy.StringSearcher/StringSearcherConstants.cs)
- [Extensions/dnSpy.StringSearcher/StringsControl.xaml](Extensions/dnSpy.StringSearcher/StringsControl.xaml)
- [Extensions/dnSpy.StringSearcher/StringsControl.xaml.cs](Extensions/dnSpy.StringSearcher/StringsControl.xaml.cs)
- [Extensions/dnSpy.StringSearcher/StringsControlVM.cs](Extensions/dnSpy.StringSearcher/StringsControlVM.cs)
- [Extensions/dnSpy.StringSearcher/StringsWindowColumnIds.cs](Extensions/dnSpy.StringSearcher/StringsWindowColumnIds.cs)
- [Extensions/dnSpy.StringSearcher/TheExtension.cs](Extensions/dnSpy.StringSearcher/TheExtension.cs)
- [Extensions/dnSpy.StringSearcher/dnSpy.StringSearcher.csproj](Extensions/dnSpy.StringSearcher/dnSpy.StringSearcher.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Utilities/DelayedAction.cs](dnSpy/dnSpy.Contracts.DnSpy/Utilities/DelayedAction.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/CustomAttributesUtils.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/CustomAttributesUtils.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/TypesHierarchyHelpers.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/TypesHierarchyHelpers.cs)
- [dnSpy/dnSpy.Contracts.Logic/MVVM/ViewModelBase.cs](dnSpy/dnSpy.Contracts.Logic/MVVM/ViewModelBase.cs)
- [dnSpy/dnSpy/Documents/TreeView/AssemblyDocumentNodeImpl.cs](dnSpy/dnSpy/Documents/TreeView/AssemblyDocumentNodeImpl.cs)

</details>



The Metadata System in dnSpy provides a comprehensive representation of .NET metadata for debugging purposes. It's designed to mirror the .NET reflection API but is specialized for debugging scenarios where direct access to the runtime's metadata may not be possible or efficient. This system enables dnSpy to inspect, analyze, and manipulate .NET assemblies without requiring them to be loaded in the debugged process.

For information about the Debugger System that uses this metadata representation, see [Debugger System](#4).

## Core Architecture

The Metadata System is organized in a hierarchical structure similar to .NET's own reflection system:

```mermaid
graph TD
    AppDomain["DmdAppDomain"] --> Assembly["DmdAssembly"]
    Assembly --> Module["DmdModule"]
    Module --> MetadataReader["DmdMetadataReader"]
    Module --> Types["DmdType"]
    Types --> Members["DmdMemberInfo"]
    Members --> Methods["DmdMethodBase"]
    Members --> Fields["DmdFieldInfo"]
    Members --> Properties["DmdPropertyInfo"]
    Members --> Events["DmdEventInfo"]
```

Each component in this hierarchy corresponds to a similar concept in .NET:

- `DmdAppDomain`: Serves as the container for all assemblies in a debugging session [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs]()
- `DmdAssembly`: Represents a .NET assembly with its modules and types [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs]()
- `DmdModule`: Represents a module within an assembly [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs]()
- `DmdMetadataReader`: Responsible for reading metadata from various sources [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs]()
- `DmdType`: Represents a .NET type with all its members [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs]()
- `DmdMemberInfo`: Base class for all members (methods, fields, properties, events)

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs]()

## Type System

The type system is one of the most elaborate parts of the Metadata System. It's built around the `DmdType` abstract class, which has various specialized implementations:

```mermaid
graph TD
    DmdType["DmdType"] --> DmdTypeBase["DmdTypeBase"]
    DmdTypeBase --> DmdTypeDef["DmdTypeDef<br>(Type definition)"]
    DmdTypeBase --> DmdTypeRef["DmdTypeRef<br>(Type reference)"]
    DmdTypeBase --> DmdArrayTypes["Array Types"]
    DmdTypeBase --> DmdSpecialTypes["Special Types"]
    
    DmdArrayTypes --> DmdSZArrayType["DmdSZArrayType<br>(T[])"]
    DmdArrayTypes --> DmdMDArrayType["DmdMDArrayType<br>(T[,])"]
    
    DmdSpecialTypes --> DmdPointerType["DmdPointerType<br>(T*)"]
    DmdSpecialTypes --> DmdByRefType["DmdByRefType<br>(ref T)"]
    DmdSpecialTypes --> DmdGenericParameterType["DmdGenericParameterType<br>(T in Class<T>)"]
    DmdSpecialTypes --> DmdGenericInstanceType["DmdGenericInstanceType<br>(List<int>)"]
    DmdSpecialTypes --> DmdGenericInstanceTypeRef["DmdGenericInstanceTypeRef<br>(List<T> where T is TypeRef)"]
    
    DmdTypeDef --> DmdTypeDefMD["DmdTypeDefMD<br>(From metadata)"]
    DmdTypeDef --> DmdNullGlobalType["DmdNullGlobalType<br>(<Module>)"]
    DmdTypeDef --> DmdTypeDefCOMD["DmdTypeDefCOMD<br>(From COM metadata)"]
    
    DmdTypeRef --> DmdTypeRefMD["DmdTypeRefMD<br>(From metadata)"]
    DmdTypeRef --> DmdExportedTypeMD["DmdExportedTypeMD<br>(Forwarded type)"]
```

These specialized types mirror the various ways types can be represented in .NET:

- `DmdTypeDef`: A type definition with complete metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs]()
- `DmdTypeRef`: A reference to a type defined elsewhere [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs]()
- `DmdSZArrayType`: A single-dimensional zero-based array (e.g., `int[]`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs]()
- `DmdMDArrayType`: A multi-dimensional array (e.g., `int[,]`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs]()
- `DmdPointerType`: A pointer type (e.g., `int*`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs]()
- `DmdByRefType`: A by-reference type (e.g., `ref int`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs]()
- `DmdGenericParameterType`: A generic type parameter (e.g., `T` in `List<T>`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs]()
- `DmdGenericInstanceType`: A constructed generic type (e.g., `List<int>`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs]()
- `DmdGenericInstanceTypeRef`: A constructed generic type where generic arguments are `DmdTypeRef` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs]()
- `DmdTypeDefMD`: A `DmdTypeDef` implementation for standard ECMA-335 metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs]()
- `DmdTypeDefCOMD`: A `DmdTypeDef` implementation for COM metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs]()
- `DmdNullGlobalType`: Represents the global `<Module>` type when no other types are present [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs]()

Each type provides methods to access its members (methods, fields, properties, events) and type information (attributes, namespace, etc.).

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs]()

## Metadata Readers

The Metadata System can read metadata from various sources through different implementations of `DmdMetadataReader`:

```mermaid
graph TD
    DmdMetadataReader["DmdMetadataReader<br>(Abstract base)"] --> DmdMetadataReaderBase["DmdMetadataReaderBase<br>(Common functionality)"]
    DmdMetadataReaderBase --> DmdEcma335MetadataReader["DmdEcma335MetadataReader<br>(Standard .NET assemblies)"]
    DmdMetadataReaderBase --> DmdComMetadataReader["DmdComMetadataReader<br>(COM metadata)"]
    DmdMetadataReader --> DmdLazyMetadataReader["DmdLazyMetadataReader<br>(Lazy loading)"]
    DmdMetadataReaderBase --> DmdNullMetadataReader["DmdNullMetadataReader<br>(No metadata)"]
```

These different readers handle various sources of metadata:

- `DmdEcma335MetadataReader`: Reads standard .NET metadata from PE files using dnlib [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs]()
- `DmdComMetadataReader`: Reads metadata from COM interfaces (`IMetaDataImport2`, `IMetaDataAssemblyImport`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs:103-119]()
- `DmdLazyMetadataReader`: Defers metadata loading until needed [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()
- `DmdNullMetadataReader`: Provides empty metadata when none is available [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs]()

The metadata readers are responsible for:
- Reading type definitions and references
- Reading method, field, property, and event metadata
- Reading custom attributes
- Resolving metadata tokens

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs]()

## Type Resolution

One of the key features of the Metadata System is type resolution - converting type references (`DmdTypeRef`) to type definitions (`DmdTypeDef`). This is essential for navigating through assembly references.

```mermaid
sequenceDiagram
    participant TypeRef as DmdTypeRef
    participant AppDomain as DmdAppDomainImpl
    participant Assembly as DmdAssemblyImpl
    participant Reader as DmdMetadataReader
    
    TypeRef->>TypeRef: Resolve(throwOnError) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs:63-68]()
    TypeRef->>AppDomain: Resolve(this, throwOnError, ignoreCase) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs:70]()
    AppDomain->>AppDomain: ResolveCore(typeRef) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:884-932]()
    AppDomain->>Assembly: GetType(typeRef, ignoreCase) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:900]()
    Note over Assembly,Reader: If not found, check other assemblies
    Assembly->>Reader: ResolveTypeDef(rid) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs:300]()
    Reader-->>Assembly: DmdTypeDef
    Assembly-->>AppDomain: Return resolved type
    AppDomain-->>TypeRef: Return resolved type
```

The resolution process typically follows these steps:
1. Check if the type is already resolved (cached)
2. Determine the assembly that should contain the type definition
3. Look up the type in that assembly's metadata
4. If found, return the type definition; otherwise, throw or return null

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:884-932](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs:69-80](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs:63-68](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs:300]()

## Member Information

Types contain members like methods, fields, properties, and events. These are represented by specialized classes:

```mermaid
graph TD
    DmdMemberInfo["DmdMemberInfo<br>(Base class)"] --> DmdFieldInfo["DmdFieldInfo<br>(Fields)"]
    DmdMemberInfo --> DmdMethodBase["DmdMethodBase<br>(Methods)"]
    DmdMemberInfo --> DmdPropertyInfo["DmdPropertyInfo<br>(Properties)"]
    DmdMemberInfo --> DmdEventInfo["DmdEventInfo<br>(Events)"]
    DmdMethodBase --> DmdMethodInfo["DmdMethodInfo<br>(Regular methods)"]
    DmdMethodBase --> DmdConstructorInfo["DmdConstructorInfo<br>(Constructors)"]
    DmdMethodBase --> DmdParameterInfo["DmdParameterInfo<br>(Parameters)"]
```

These classes provide access to:
- Member metadata (name, attributes, etc.)
- Custom attributes [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs]()
- For methods: parameters, return type, IL code [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs]()
- For fields: field type, constant value
- For properties: accessors (get/set methods)
- For events: add/remove methods

Each type in the system can enumerate its members through methods like `GetFields()`, `GetMethods()`, etc.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs]()

## Implementation Details

### Custom Modifiers

.NET types can have custom modifiers (`modopt` and `modreq`) that affect type behavior but not type identity. The Metadata System represents these with the `DmdCustomModifier` class.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:32-44]()

### Caching and Lazy Loading

For performance reasons, the Metadata System employs several optimizations:

- Resolved types are cached to avoid repeated resolution [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:58-59]()
- Metadata is loaded lazily when possible [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()
- Member information is cached after first access [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:500-543]()

This is particularly important for large assemblies where not all metadata will be needed.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:58-59](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:500-543](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()

### Thread Safety

The Metadata System includes thread safety mechanisms:

- Locking for critical sections [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:51-70]()
- Atomic operations via `Interlocked` methods [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs:181-182]()
- Volatile fields for shared state

This ensures that multiple threads can safely access the metadata.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:51-70](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs:181-182]()

## Relationship to .NET Reflection

The Metadata System closely mirrors the .NET reflection API:

| .NET Reflection | dnSpy Metadata System |
|-----------------|------------------------|
| AppDomain       | DmdAppDomain          |
| Assembly        | DmdAssembly           |
| Module          | DmdModule             |
| Type            | DmdType               |
| FieldInfo       | DmdFieldInfo          |
| MethodInfo      | DmdMethodInfo         |
| PropertyInfo    | DmdPropertyInfo       |
| EventInfo       | DmdEventInfo          |

However, there are important differences:
- The Metadata System can operate without loading assemblies into the debugged process
- It can represent metadata from different .NET runtimes (.NET Framework, .NET Core, Mono)
- It's optimized specifically for debugging scenarios

## Usage in dnSpy

The Metadata System is used extensively throughout dnSpy:

1.  **Assembly Browser**: Displays type hierarchies, members, and attributes
2.  **Decompiler**: Provides type information needed for accurate decompilation
3.  **Debugger**: Evaluates expressions, examines variables, and navigates call stacks
4.  **Assembly Editor**: Allows inspecting and modifying metadata
5.  **Analyzer Extension**: The `dnSpy.StringSearcher` extension, for example, uses the metadata system to analyze string references within modules. It iterates through `ModuleDef` and `TypeDef` objects to find string literals in custom attributes, fields, and methods. [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-208]()

This system is central to dnSpy's ability to work with .NET assemblies in a sophisticated manner.

### Analyzer Extension: String Searcher

The `dnSpy.StringSearcher` extension provides functionality to find string references within loaded assemblies. It leverages the `dnlib` library for static analysis of metadata.

```mermaid
graph TD
    User["User Interaction"] --> StringsControl["StringsControl (UI)"]
    StringsControl --> StringsControlVM["StringsControlVM (ViewModel)"]
    StringsControlVM --> StringReferencesService["StringReferencesService (Service)"]
    StringReferencesService --> ModuleDef["dnlib.DotNet.ModuleDef"]
    StringReferencesService --> TypeDef["dnlib.DotNet.TypeDef"]
    StringReferencesService --> MethodDef["dnlib.DotNet.MethodDef"]
    StringReferencesService --> FieldDef["dnlib.DotNet.FieldDef"]
    StringReferencesService --> CustomAttribute["dnlib.DotNet.CustomAttribute"]
    StringReferencesService --> StringReference["StringReference (Result Model)"]
    StringReference --> StringsControlVM
    StringReference --> StringsControl

    subgraph Analysis Process
        StringReferencesService -- "AnalyzeMetadataRoots" --> CustomAttribute
        StringReferencesService -- "AnalyzeModules" --> TypeDef
        TypeDef -- "AnalyzeCustomAttributeProvider" --> CustomAttribute
        TypeDef -- "AnalyzeFields" --> FieldDef
        TypeDef -- "AnalyzeMethods" --> MethodDef
        MethodDef -- "AnalyzeInstructions" --> ILStringReference["ILStringReference"]
        CustomAttribute -- "AnalyzeCustomAttribute" --> CustomAttributeStringReference["CustomAttributeStringReference"]
        FieldDef -- "AnalyzeField" --> ConstantStringReference["ConstantStringReference"]
    end
```

The `StringReferencesService` [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:55-56]() is the core component for analysis. It takes a collection of `ModuleDef` objects and performs the following:
-   **`AnalyzeMetadataRoots`**: Scans module-level and assembly-level custom attributes for string literals [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-188]().
-   **`AnalyzeModules`**: Iterates through all types (`TypeDef`) within the selected modules [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:191-194](). For each type, it further analyzes:
    -   **Custom Attributes**: Uses `AnalyzeCustomAttributeProvider` to find strings in custom attributes applied to the type [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:207]().
    -   **Fields**: Uses `AnalyzeFields` to find string literals in field initializers [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:210]().
    -   **Methods**: Uses `AnalyzeMethods` to find string literals in method bodies (IL instructions) [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:211]().

The results are encapsulated in `StringReference` objects, which are then displayed in the `StringsControl` UI. `StringReference` has specialized subclasses like `ILStringReference`, `CustomAttributeStringReference`, and `ConstantStringReference` to represent different origins of the string literal [Extensions/dnSpy.StringSearcher/StringReference.cs:39]().

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](), [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:45-52](), [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-208](), [Extensions/dnSpy.StringSearcher/StringReference.cs:39]()

---

