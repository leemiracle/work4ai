<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · extra page Class Structure Transforms · fetched 2026-11-16 -->

# Class Structure Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)

</details>



This page documents the transforms in the Java AST transformation pipeline that reconstruct high-level class and member structure from compiled bytecode. These transforms address artifacts introduced by the Java compiler for inner classes, enums, records, synthetic accessors, and outer-class reference encoding.

For context on where these transforms fit in the pipeline as a whole, see page [3.6](). For the control-flow and loop transforms that run earlier, see page [3.6.1](). For expression-level simplification transforms, see page [3.6.2]().

---

## Overview

The Java compiler introduces a number of structural artifacts into `.class` files that have no direct source equivalent:

- `access$NNN` bridge methods enabling inner-class cross-access to private members
- Synthetic `this$0` / `this$N` fields holding outer-class instance references
- Synthetic constructor parameters on anonymous and local classes that capture enclosing variables
- Flattened field initializers moved into `<init>` or `<clinit>`
- Enum constants rewritten as static field assignments in `<clinit>`
- Record component accessors and compiler-generated method bodies

The transforms described here systematically undo these transformations to recover readable Java source. All transforms implement `IAstTransform` and operate on the `TypeDeclaration`-rooted Java AST (Layer 2), not the IR AST.

---

## Position in the Pipeline

**Transform pipeline positions for class-structure transforms (selected)**

```mermaid
flowchart TD
    A["EnumRewriterTransform\n(pos 2)"]
    B["EliminateSyntheticAccessorsTransform\n(pos 18)"]
    C["RewriteRecordClassesTransform\n(pos 21)"]
    D["RewriteLocalClassesTransform\n(pos 22)"]
    E["IntroduceOuterClassReferencesTransform\n(pos 23)"]
    F["RewriteInnerClassConstructorCalls\n(pos 24)"]
    G["IntroduceInitializersTransform\n(pos 31)"]
    H["MarkReferencedSyntheticsTransform\n(pos 32)"]
    I["DeclareLocalClassesTransform\n(pos 40)"]
    J["AddStandardAnnotationsTransform\n(pos 41)"]
    K["RemoveHiddenMembersTransform\n(pos 43)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

## `EliminateSyntheticAccessorsTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java]()

When an inner class accesses a `private` member of its enclosing class (or vice versa), the Java compiler emits a package-private synthetic bridge method named `access$NNN`. For example:

```
static int access$000(Outer x) { return x.privateField; }
```

This transform inlines these method bodies at their call sites and removes the method declarations.

### Operation: Two-Phase Approach

```mermaid
flowchart LR
    subgraph "Phase 1: PhaseOneVisitor"
        P1["scan TypeDeclarations"]
        P2["match MethodDeclaration\nagainst SYNTHETIC_GET_ACCESSOR\nSYNTHETIC_SET_ACCESSOR patterns"]
        P3["register in _accessMethodDeclarations\nkeyed by makeMethodKey()"]
        P1 --> P2 --> P3
    end

    subgraph "Phase 2: visitInvocationExpression"
        P4["look up callee key\nin _accessMethodDeclarations"]
        P5["clone MethodDeclaration"]
        P6["ReplaceSuperReferencesVisitor\nrewrites first arg as Outer.this"]
        P7["InliningHelper.inlineMethod()\nsubstitutes arguments into body"]
        P8["replace InvocationExpression\nwith inlined expression or assignment"]
        P4 --> P5 --> P6 --> P7 --> P8
    end

    P3 --> P4
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java:50-185]()

### Pattern Matching

Static `MethodDeclaration` pattern objects are defined at class-load time for each shape of accessor that the Java compiler can emit:

| Pattern constant | Description |
|---|---|
| `SYNTHETIC_GET_ACCESSOR` | `static T access$NNN(Owner x) { return x.field; }` |
| `SYNTHETIC_SET_ACCESSOR` | `static void access$NNN(Owner x, T v) { x.field = v; }` |
| `SYNTHETIC_SET_ACCESSOR_ALT` | variant with pre-read of old value |
| `SYNTHETIC_STATIC_GET_ACCESSOR` | variant for static field reads |
| `SYNTHETIC_STATIC_SET_ACCESSOR` | variant for static field writes |

If the first argument to the accessor is a `this` or `OuterType.this` reference, `ReplaceSuperReferencesVisitor` rewrites the parameter references inside the cloned body before inlining.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java:272-320]()

---

## `LocalClassHelper`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java]()

`LocalClassHelper` is a utility class (not itself a pipeline transform) called by `IntroduceInitializersTransform` and `RewriteLocalClassesTransform`. Its primary method is `replaceClosureMembers()`, which processes anonymous and local class declarations that capture outer-scope state.

### What the compiler does

For an anonymous class or local class capturing a variable `b`, the compiler:
1. Adds a synthetic `final` constructor parameter for `b`
2. Assigns it to a synthetic `val$b` field inside the constructor
3. References `this.val$b` throughout the class body

### What `replaceClosureMembers` does

It runs two visitor phases over the `TypeDeclaration`:

```mermaid
flowchart TD
    subgraph "Phase 1: ClosureRewriterPhaseOneVisitor"
        V1["visitConstructorDeclaration"]
        V2["for each synthetic parameter assignment\nbefore super() call:\nrecord in _replacements and _initializers\nadd to _parametersToRemove\nadd to _nodesToRemove"]
        V1 --> V2
    end
    subgraph "Intermediate: rewriteThisReferences"
        V3["ThisReferenceReplacingVisitor\nrewrites this in captured initializers"]
    end
    subgraph "Phase 2: ClosureRewriterPhaseTwoVisitor"
        V4["replace field references\n(val$b → b, this$0 → Outer.this)\nusing _replacements map"]
    end
    subgraph "Cleanup"
        V5["remove captured args\nfrom each instantiation site\nremove synthetic nodes"]
    end
    V2 --> V3 --> V4 --> V5
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java:46-105]()

---

## `IntroduceInitializersTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java]()

The Java compiler moves all field initializers into the constructor (`<init>`) or static initializer (`<clinit>`). For example:

```java
class Foo { int x = 5; }
// compiled as: constructor body contains: this.x = 5;
```

`IntroduceInitializersTransform` scans the class body and moves such assignments back to the field declaration.

### Operation

1. `FieldGatherer` pre-pass collects all `FieldDeclaration` nodes that have no initializer, keyed by field name.
2. Main visitor scans constructors and static initializers, pattern-matching assignments to known fields using `FIELD_ASSIGNMENT_PATTERN`.
3. For each match, the assignment expression is extracted and set as the `VariableInitializer.Initializer` on the corresponding `FieldDeclaration`.
4. After the visitor completes, `LocalClassHelper.introduceInitializerBlocks()` promotes groups of non-field assignments remaining in constructors into instance initializer blocks (`{ ... }`).

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java:39-140]()

---

## `IntroduceOuterClassReferencesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java]()

The compiler represents outer-class references via synthetic `this$0` (and deeper `this$1`, etc.) fields. Accesses look like `this.this$0.someField`.

This transform:
1. Identifies synthetic `this$N` fields in inner class constructors.
2. Rewrites member accesses through those fields as qualified `OuterClass.this.someField` expressions.
3. Removes the synthetic constructor parameters that pass in the outer-class reference.

It tracks the full outer-class chain using `MetadataHelper.isEnclosedBy()` to correctly qualify references at each level of nesting.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java]()

---

## `RewriteLocalClassesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java]()

Processes both anonymous object creation expressions (`new Foo() { ... }`) and named local class declarations within method bodies. For each, it delegates to `LocalClassHelper.replaceClosureMembers()` to perform the closure rewriting described above.

For named local classes, the `TypeDeclaration` starts out attached to the `CompilationUnit` as a peer of the enclosing class. `DeclareLocalClassesTransform` (further down the pipeline) subsequently moves it inside the method body at the correct position.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java]()

---

## `MarkReferencedSyntheticsTransform` and `RemoveHiddenMembersTransform`

These two transforms are designed to work in sequence.

**Files:**
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java]()
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java]()

### `MarkReferencedSyntheticsTransform`

Walks the entire Java AST and, for each `MemberReference` in the tree, checks whether the referenced member is synthetic. If a synthetic member is still referenced after the earlier transforms have run (e.g., a synthetic field that couldn't be fully eliminated), it is marked so that `RemoveHiddenMembersTransform` will not remove it.

### `RemoveHiddenMembersTransform`

Walks `TypeDeclaration` members and removes those for which `AstBuilder.isMemberHidden()` returns `true`. This covers:
- Synthetic fields (e.g., `$assertionsDisabled`, `this$0`, `val$x`) that are no longer referenced
- Synthetic methods that are no longer referenced
- Empty default constructors with only a `super()` call
- Empty `<clinit>` bodies

```mermaid
flowchart LR
    subgraph "MarkReferencedSyntheticsTransform"
        M1["visitMemberReferenceExpression"]
        M2["resolve to FieldDefinition\nor MethodDefinition"]
        M3["if isSynthetic()\nmark as REFERENCED_SYNTHETIC"]
        M1 --> M2 --> M3
    end
    subgraph "RemoveHiddenMembersTransform"
        R1["visitFieldDeclaration\nvisitMethodDeclarationOverride\nvisitConstructorDeclaration\nvisitTypeDeclarationOverride"]
        R2["AstBuilder.isMemberHidden()"]
        R3["node.remove()"]
        R1 --> R2 --> R3
    end
    M3 --> R2
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java:41-143]()

---

## `AddStandardAnnotationsTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java]()

Standard Java annotations are stored in bytecode attributes, but the decompiled AST does not automatically include them as annotation nodes. This transform adds them back explicitly.

| Annotation | Trigger condition |
|---|---|
| `@Override` | Method overrides a supertype method or implements an interface default |
| `@Deprecated` | `MethodDefinition.isDeprecated()` or `TypeDefinition.isDeprecated()` |
| `@FunctionalInterface` | Interface has exactly one abstract method |
| `@SafeVarargs` | Method is `final`/`static`/constructor, has varargs parameter, and no unchecked warnings |

It uses `MetadataHelper` methods (e.g., `isAssignableFrom`, type resolution) to check override relationships at each level of the class hierarchy.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java]()

---

## `EnumRewriterTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java]()

Runs early in the pipeline (position 2). Enum classes compile to regular classes with a complex `<clinit>` that assigns each constant. This transform reconstructs the high-level enum declaration.

### What it does

1. `findValuesField()` identifies the synthetic `$VALUES` field using pattern matching against the `values()` method body.
2. `visitFieldDeclaration` collects all `FieldDeclaration` nodes for enum constants.
3. `visitAssignmentExpression` collects the `ObjectCreationExpression` for each constant from `<clinit>`.
4. `rewrite()` pairs each constant field with its initializer, converting the field into an `EnumMemberDeclaration` and moving the constructor arguments inline.
5. Synthetic constructor parameters (the implicit `String name, int ordinal` that `Enum` requires) are removed from all enum constructors.
6. The synthetic `$VALUES` array assignment is removed.

```mermaid
flowchart TD
    E1["TypeDeclaration\nis enum?"]
    E2["findValuesField():\npattern-match values() body\nto locate $VALUES field"]
    E3["Collect FieldDeclarations\nfor enum constants\n→ _valueFields"]
    E4["Collect ObjectCreationExpressions\nfor enum constant assignments in clinit\n→ _valueInitializers"]
    E5["rewrite():\nconvert fields to EnumMemberDeclaration\nwith inline constructor args"]
    E6["Remove synthetic\nconstructor parameters"]
    E7["Remove $VALUES assignment\nfrom clinit"]
    E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java]()

---

## `RewriteRecordClassesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java]()

Java 16+ record classes ([JEP 395](https://openjdk.org/jeps/395)) compile to regular classes with a `Record` attribute. The compiler also generates accessor methods, plus `equals()`, `hashCode()`, and `toString()` via `invokedynamic`.

### Detection

Checks whether the `TypeDefinition` has a `RecordAttribute` (attribute name `Record`) via `SourceAttribute.find(AttributeNames.Record, ...)`.

### Rewriting steps

1. **Component extraction**: reads `RecordComponentInfo` entries from the `RecordAttribute` to get the canonical component list and types.
2. **Constructor rewriting**: removes synthetic assignments in the canonical constructor that simply do `this.x = x`.
3. **Accessor removal**: for each component, the matching no-argument accessor method is removed from the `TypeDeclaration`.
4. **Generated method removal**: `equals()`, `hashCode()`, and `toString()` bodies that match the `INVOKE_DYNAMIC_BODY` pattern (i.e., delegating to an `invokedynamic` call) are removed.
5. **Declaration rewriting**: changes the `TypeDeclaration` to use `record` class type with a parameter list derived from the components.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java]()
Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java]()

---

## `DeclareLocalClassesTransform`

This transform runs late in the pipeline (position 40). After `RewriteLocalClassesTransform` has cleaned up closure members, named local classes still exist as top-level peers of the enclosing class. `DeclareLocalClassesTransform` moves each `TypeDeclaration` for a local class into the method body, inserting a `LocalTypeDeclarationStatement` immediately before the first statement that instantiates or otherwise references the class.

---

## `IntroducePatternMatchingTransform`

Listed as `IntroducePatternMatchingTransform` in the pipeline (position 39). Rewrites `instanceof` type checks followed by a cast into the Java 16+ pattern-matching `instanceof` syntax: `if (x instanceof Foo f) { ... }`.

---

## Inter-transform Dependencies

The class-structure transforms depend on each other in a specific order. The diagram below shows the key data dependencies.

**Data flow between class-structure transforms**

```mermaid
flowchart TD
    ES["EliminateSyntheticAccessorsTransform\ninlines access$NNN calls"]
    RL["RewriteLocalClassesTransform\nreplaceClosureMembers()"]
    OC["IntroduceOuterClassReferencesTransform\nrewrites this$0 → OuterClass.this"]
    IC["RewriteInnerClassConstructorCalls\nfixes qualified new expressions"]
    II["IntroduceInitializersTransform\ninlines field initializers\nfrom constructors"]
    MS["MarkReferencedSyntheticsTransform\nmarks still-needed synthetics"]
    RH["RemoveHiddenMembersTransform\nremoves unreferenced synthetics"]

    ES -->|"access methods removed;\nrefs replaced in-place"| OC
    RL -->|"closure params removed;\nval$x → x replacements"| OC
    OC -->|"this$0 refs rewritten;\nsynthetic fields orphaned"| IC
    IC -->|"constructor args cleaned"| II
    II -->|"field decls have initializers;\nclinit body reduced"| MS
    MS -->|"synthetic members tagged\nREFERENCED_SYNTHETIC or not"| RH
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

## Summary Table

| Transform class | Pipeline position | Key action |
|---|---|---|
| `EnumRewriterTransform` | 2 | Reconstructs `enum` constant declarations; removes synthetic init artifacts |
| `EliminateSyntheticAccessorsTransform` | 18 | Inlines `access$NNN` bridge methods at call sites |
| `RewriteRecordClassesTransform` | 21 | Reconstructs `record` declarations; removes generated accessors and `equals`/`hashCode`/`toString` |
| `RewriteLocalClassesTransform` | 22 | Rewrites closures in anonymous/local classes via `LocalClassHelper` |
| `IntroduceOuterClassReferencesTransform` | 23 | Replaces `this$0` field accesses with `OuterClass.this` |
| `RewriteInnerClassConstructorCalls` | 24 | Fixes inner class `new` expressions to use qualified receiver syntax |
| `IntroduceInitializersTransform` | 31 | Moves field assignments from constructors back to field declaration initializers |
| `MarkReferencedSyntheticsTransform` | 32 | Marks synthetic members still referenced after earlier transforms |
| `DeclareLocalClassesTransform` | 40 | Moves local `TypeDeclaration` nodes into the enclosing method body |
| `IntroducePatternMatchingTransform` | 39 | Rewrites `instanceof` + cast into pattern-matching `instanceof` |
| `AddStandardAnnotationsTransform` | 41 | Adds `@Override`, `@Deprecated`, `@FunctionalInterface` from metadata |
| `RemoveHiddenMembersTransform` | 43 | Removes synthetic/hidden members not marked as still-referenced |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

