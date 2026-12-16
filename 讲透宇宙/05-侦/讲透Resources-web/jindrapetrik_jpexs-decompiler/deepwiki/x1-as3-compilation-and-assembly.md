<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · extra page AS3 Compilation and Assembly · fetched 2026-11-16 -->

# AS3 Compilation and Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/jsyntaxpane-0.9.5.jar](lib/jsyntaxpane-0.9.5.jar)
- [libsrc/ffdec_lib/lexers/actionscript3_pcode.flex](libsrc/ffdec_lib/lexers/actionscript3_pcode.flex)
- [libsrc/ffdec_lib/lexers/actionscript3_pcode_hilight.flex](libsrc/ffdec_lib/lexers/actionscript3_pcode_hilight.flex)
- [libsrc/ffdec_lib/lexers/actionscript3_script.flex](libsrc/ffdec_lib/lexers/actionscript3_script.flex)
- [libsrc/ffdec_lib/lexers/actionscript_script.flex](libsrc/ffdec_lib/lexers/actionscript_script.flex)
- [libsrc/ffdec_lib/lexers/text.flex](libsrc/ffdec_lib/lexers/text.flex)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2InstructionFlag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2InstructionFlag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/ConvertF4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/ConvertF4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Lf32x4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Lf32x4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/PushFloat4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/PushFloat4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Sf32x4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Sf32x4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/AVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/AVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/RegExpAvm2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/RegExpAvm2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ParsedSymbol.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ParsedSymbol.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolGroup.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolGroup.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScriptLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScriptLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/SymbolType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/SymbolType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/AbstractDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/AbstractDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeOtherDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeOtherDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/docs.css](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/docs.css)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/graphviz/Flasm3Lexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/graphviz/Flasm3Lexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/GraphTextWriter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/GraphTextWriter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/HighlightedTextWriter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/HighlightedTextWriter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightSpecialType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightSpecialType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_ca.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_ca.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_cs.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_cs.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_pt_BR.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_pt_BR.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_tr.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_tr.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_zh.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_zh.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/text/TextLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/text/TextLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/parser/ConditionLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/parser/ConditionLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSourceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSourceItem.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript3.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript3.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/flasm3.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/flasm3.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/swftext.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/swftext.flex)

</details>



## Purpose and Scope

This page documents the ActionScript 3 (AS3) compilation, parsing, and assembly infrastructure within `ffdec_lib`. This subsystem is responsible for translating high-level ActionScript 3 source code or low-level AVM2 P-code back into valid ABC (ActionScript Byte Code) structures, method bodies, and constant pool entries [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110]().

---

## Architecture and Compilation Flow

The compilation and assembly pipeline bridges high-level text input to binary AVM2 bytecode structures (`ABC`, `AVM2ConstantPool`, and `MethodBody`).

```mermaid
graph TD
    subcode["Source Code / P-Code Text"] --> lexer["ActionScriptLexer / Flasm3Lexer"]
    lexer --> parser["ActionScript3Parser / ASM3Parser"]
    parser --> ast["AST Model / GraphTargetItem"]
    ast --> resolver["AbcIndexing & PropertyAVM2Item"]
    resolver --> generator["AVM2SourceGenerator"]
    generator --> bytecode["AVM2Instruction List & MethodBody"]
    bytecode --> abc["ABC Container & AVM2ConstantPool"]
```
*Figure 1: High-level compilation and assembly data flow.*

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:1-139`

---

## ActionScript 3 Parsing and AST Generation

High-level AS3 scripts edited by users or imported via script replacement are processed by `ActionScript3Parser`. This parser converts raw character streams into expression and statement representations that inherit from `GraphTargetItem` and `AssignableAVM2Item`.

- **`ActionScript3Parser`**: Implements grammatical rules for AS3 statements, declarations, classes, packages, and expressions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115]().
- **`PropertyAVM2Item`**: Represents property accesses, method calls, and attribute lookups (`object.property`), holding references to namespace qualifiers and scope information [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java:60-140]().
- **`UnresolvedAVM2Item`**: Acts as a placeholder for variables, types, or methods that require deferred symbol resolution against the constant pool [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java:53-118]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java:60-140`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java:53-118`

---

## AVM2 Bytecode Generation (`AVM2SourceGenerator`)

Once the AST is constructed and symbols are resolved, `AVM2SourceGenerator` translates the graph nodes into linear lists of `AVM2Instruction` objects [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139]().

```mermaid
graph TD
    gen["AVM2SourceGenerator"] --> index["AbcIndexing abcIndex"]
    gen --> emit["Emit AVM2Instruction"]
    emit --> cp["AVM2ConstantPool"]
    emit --> body["MethodBody"]
```
*Figure 2: Bytecode generation relationships.*

- **`AVM2SourceGenerator`**: Implements `SourceGenerator` to traverse target graphs and output stack-based AVM2 opcodes [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139]().
- **Instruction Emission**: Emits specialized instructions such as `JumpIns`, `KillIns`, `PopScopeIns`, and `ConstructSuperIns` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:28-31]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:1-139`

---

## ABC Indexing and Name Resolution

Symbol resolution relies heavily on `AbcIndexing`, which maps classes, scripts, methods, and multinames across ABC files [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:135-138]().

- **`AbcIndexing`**: Provides indexing services to resolve fully qualified names, inherited members, and type dependencies during compilation.
- **`Multiname`**: Represents constant pool entries specifying multi-namespace or qualified identifiers (`QName`, `Multiname`, `TypeName`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java:42-108]().
- **`AVM2ConstantPool`**: Manages constant pools for integers, unsigned integers, doubles, strings, namespaces, namespace sets, and multinames [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java:48-120]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java:42-108`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java:48-120`

---

## Low-Level P-Code Assembly (`ASM3Parser`)

For direct manipulation of low-level ActionScript 3 assembly (Flasm3 / P-code), `ASM3Parser` parses text representations into instructions and updates method bodies directly [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-64]().

- **`ASM3Parser`**: Parses instruction mnemonics, operands, offsets, and label definitions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110]().
- **`AVM2Instruction`**: Encapsulates an instruction definition (`InstructionDefinition`), operand arrays, and source code positioning [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java:56-108]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java:56-108`

---

## Lexers and Tokenization

Both high-level AS3 compilation and low-level P-code assembly depend on lexers generated via JFlex to break character streams into lexical symbols [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-35]().

- **`ActionScriptLexer`**: Tokenizes high-level AS3 scripts, supporting lexical states for strings, XML literals, and identifiers [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-67]().
- **`Flasm3Lexer`**: Scans tokens for AVM2 P-code assembly files and instruction streams [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java:1-50]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-67`

---

## Script Replacer and Compiler Integration

When replacing scripts in the GUI or via batch workflows, `ffdec_lib` integrates either its internal parser/compiler or external Flex/mxmlc-based toolchains to compile modified source text back into binary ABC blocks contained within `ABCContainerTag` and `ABC` instances [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java:88-160]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java:88-160`

---

