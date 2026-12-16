<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 3 Code Generator Variants · fetched 2026-11-17 -->

# Code Generator Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CfrontCodeGenerator.cpp](CfrontCodeGenerator.cpp)
- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CodeGeneratorTypes.h](CodeGeneratorTypes.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCfrontTest5.expect](tests/EduCfrontTest5.expect)
- [tests/EduCfrontTest7.expect](tests/EduCfrontTest7.expect)
- [tests/EduCfrontVtable2Test.expect](tests/EduCfrontVtable2Test.expect)
- [tests/EduCfrontVtable3Test.expect](tests/EduCfrontVtable3Test.expect)
- [tests/EduCfrontVtable4Test.expect](tests/EduCfrontVtable4Test.expect)
- [tests/EduCfrontVtable5Test.expect](tests/EduCfrontVtable5Test.expect)
- [tests/EduCfrontVtable6Test.expect](tests/EduCfrontVtable6Test.expect)
- [tests/EduCfrontVtable7Test.expect](tests/EduCfrontVtable7Test.expect)
- [tests/EduCfrontVtablePureFuncTest.expect](tests/EduCfrontVtablePureFuncTest.expect)
- [tests/EduCfrontVtableTest.expect](tests/EduCfrontVtableTest.expect)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/Issue701.cpp](tests/Issue701.cpp)
- [tests/Issue701.expect](tests/Issue701.expect)
- [tests/PlacemenNew2Test.cpp](tests/PlacemenNew2Test.cpp)
- [tests/PlacemenNew2Test.expect](tests/PlacemenNew2Test.expect)
- [tests/PlacemenNewTest.cpp](tests/PlacemenNewTest.cpp)
- [tests/PlacemenNewTest.expect](tests/PlacemenNewTest.expect)
- [tests/p0960Test.cpp](tests/p0960Test.cpp)
- [tests/p0960Test.expect](tests/p0960Test.expect)

</details>



This page describes the different code generator variants available in C++ Insights and how they transform C++ code in various ways. Code generator variants are central to C++ Insights' ability to provide different views of the same code, with each variant specializing in revealing different aspects of what the compiler does.

For information about the core architecture, see [Core Architecture](#2). For details about specific feature handlers implemented by the code generators, see [Feature Handlers](#4).

## Overview

C++ Insights includes multiple code generator variants that produce different types of output from the same input code. These variants allow users to see their code transformed in various ways to reveal different aspects of how the compiler processes it.

```mermaid
flowchart TD
    A["C++ Source Code"] --> B["C++ Insights Tool"]
    B --> C{"Generator Selection"}
    C -->|"Default Mode"| D["CodeGenerator"]
    C -->|"-edu-show-cfront"| E["CfrontCodeGenerator"]
    C -->|"-edu-show-coroutine-transformation"| F["CoroutinesCodeGenerator"]
    
    D --> G["Standard C++ Output\n(Explicit Types, Templates, etc.)"]
    E --> H["C-like Output\nwith Explicit VTables"]
    F --> I["Coroutine Transformation\nto State Machine"]
```

The selection of which code generator to use is determined by command-line options provided to C++ Insights.

Sources: [Insights.cpp:184-191](), [CfrontCodeGenerator.cpp:83-93]()

## The CodeGeneratorVariant Class

The `CodeGeneratorVariant` class serves as a wrapper that selects and manages the appropriate code generator based on command-line options.

```mermaid
classDiagram
    class CodeGeneratorVariant {
        -union CodeGenerators cgs
        -CodeGenerator* cg
        -OutputFormatHelper& ofm
        +CodeGeneratorVariant(OutputFormatHelper&)
        +Set()
        +operator->() CodeGenerator*
    }
    
    class "union CodeGenerators" {
        +CodeGenerator cg
        +CfrontCodeGenerator cfcg
        +CodeGenerators(OutputFormatHelper&)
        +~CodeGenerators()
    }
    
    CodeGeneratorVariant *-- "union CodeGenerators"
```

This class uses a union to store either a `CodeGenerator` or a `CfrontCodeGenerator` instance, and provides access to whichever is active through its pointer operators.

### How Generator Selection Works

The generator selection logic is implemented in the `CodeGenerators` constructor:

```cpp
CodeGeneratorVariant::CodeGenerators::CodeGenerators(OutputFormatHelper& _outputFormatHelper,
                                                     CodeGenerator::LambdaStackType& lambdaStack,
                                                     CodeGenerator::ProcessingPrimaryTemplate processingPrimaryTemplate)
{
    if(GetInsightsOptions().UseShow2C) {
        new(&cfcg) CfrontCodeGenerator{...};
    } else {
        new(&cg) CodeGenerator{...};
    }
}
```

For coroutines, the selection happens at usage time in `CppInsightASTConsumer::HandleTranslationUnit`:

```cpp
if(GetInsightsOptions().UseShow2C) {
    if(GetInsightsOptions().ShowCoroutineTransformation) {
        gInsightsOptions.UseShow2C = false;
    } else {
        gInsightsOptions.ShowLifetime = true;
    }
}
```

Sources: [CodeGenerator.h:669-687](), [CfrontCodeGenerator.cpp:81-93](), [Insights.cpp:184-191]()

## Base CodeGenerator

The `CodeGenerator` class is the primary tool that transforms AST nodes into human-readable C++ code. It's designed to make the compiler's implicit operations explicit.

```mermaid
classDiagram
    class CodeGenerator {
        -LifetimeTracker mLifeTimeTracker
        -LambdaStackType mLambdaStack
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl*)
        +InsertArg(const Stmt*)
        +InsertTemplateArgs(const T&)
        +InsertFunctionNameWithReturnType(const FunctionDecl&)
        #FormatCast(std::string_view, const QualType&, const Expr*, const CastKind&)
        #InsertCXXMethodDecl(const CXXMethodDecl*, SkipBody)
    }
    
    class OutputFormatHelper {
        -std::string mOutput
        +Append(const auto&...)
        +AppendNewLine(const auto&...)
        +OpenScope()
        +CloseScope()
    }
    
    CodeGenerator --> OutputFormatHelper : uses
```

The base `CodeGenerator` focuses on making implicit C++ language features explicit, such as:
- Showing template instantiations
- Revealing lambda transformations
- Displaying auto type deductions
- Making range-based for loop machinery visible

Sources: [CodeGenerator.h:86-460](), [CodeGenerator.cpp:43-95]()

## Specialized CodeGenerators

### CfrontCodeGenerator

The `CfrontCodeGenerator` transforms modern C++ into C-like code with explicit vtable handling, similar to the old Cfront compiler that translated C++ to C.

```mermaid
classDiagram
    CodeGenerator <|-- CfrontCodeGenerator
    
    class CfrontCodeGenerator {
        -static DenseMap<std::pair<Decl*, std::pair<CXXRecordDecl*, CXXRecordDecl*>>, int> mVirtualFunctions
        -bool mInsertSemi
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertArg(const CXXNewExpr*)
        +FormatCast(const std::string_view, const QualType&, const Expr*, const CastKind&)
        +VtableData()
    }
    
    class CfrontVtableData {
        +QualType vptpTypedef
        +CXXRecordDecl* vtableRecordDecl
        +QualType vtableRecordType
        +VtblArrayVar(int size)
        +VtblPtrField(const CXXRecordDecl*)
    }
    
    CfrontCodeGenerator ..> CfrontVtableData : creates
```

Key features of the CfrontCodeGenerator include:
- Transforming C++ objects into C-style structs
- Converting virtual function calls to explicit vtable lookups
- Replacing constructors and destructors with explicit function calls
- Converting operator overloads to C-style functions
- Handling memory allocations via explicit function calls

Example transformation:
```cpp
// Original C++ code
class Base {
public:
    virtual void fun() { puts("Base::fun"); }
};

void call(Base* b) {
    b->fun();
}

// Transformed by CfrontCodeGenerator
typedef struct Base {
    __mptr* __vptrBase;
} Base;

inline void funBase(Base* __this) {
    puts("Base::fun");
}

inline Base* Constructor_Base(Base* __this) {
    __this->__vptrBase = __vtbl_array[0];
    return __this;
}

void call(Base* b) {
    (*((void (*)(Base*))(b->__vptrBase[0]).f))((((Base*)(char*)(b)) + (b->__vptrBase[0]).d));
}

__mptr __vtbl_Base[1] = {0, 0, (__vptp)funBase};
__mptr* __vtbl_array[1] = {__vtbl_Base};
```

Sources: [CfrontCodeGenerator.cpp:25-227](), [CodeGenerator.h:610-662](), [tests/EduCfrontVtable4Test.expect:18-127]()

### CoroutinesCodeGenerator

The `CoroutinesCodeGenerator` transforms C++20 coroutines into their equivalent state machine implementations, revealing the compiler-generated frame structure and control flow.

```mermaid
classDiagram
    CodeGenerator <|-- CoroutinesCodeGenerator
    
    class CoroutinesCodeGenerator {
        -eState mState
        -size_t mPosBeforeFunc
        -size_t mSuspendsCount
        -std::string mFrameName
        -CoroutineASTData mASTData
        +InsertArg(const CoroutineBodyStmt*)
        +InsertArg(const CoroutineSuspendExpr*)
        +InsertArg(const CoreturnStmt*)
        +InsertCoroutine(const FunctionDecl&, const CoroutineBodyStmt*)
    }
    
    class CoroutineASTData {
        +CXXRecordDecl* mFrameType
        +FieldDecl* mPromiseField
        +FieldDecl* mSuspendIndexField
        +FieldDecl* mInitialAwaitResumeCalledField
        +std::vector<const CXXThisExpr*> mThisExprs
    }
    
    CoroutinesCodeGenerator o-- CoroutineASTData
```

Key features of the CoroutinesCodeGenerator include:
- Creating a frame structure to hold coroutine state
- Transforming co_await, co_yield, and co_return into state machine transitions
- Converting the coroutine body into a resume function with suspend points
- Adding explicit promise object handling
- Implementing final and initial suspend points

Example transformation (simplified):
```cpp
// Original C++ code
generator<int> fun() {
    co_yield 1;
    co_yield 2;
    co_return 3;
}

// Transformed by CoroutinesCodeGenerator
struct __funFrame {
    void (*resume_fn)(__funFrame*);
    void (*destroy_fn)(__funFrame*);
    promise_type __promise;
    int __suspend_index;
    bool __initial_await_suspend_called;
};

generator<int> fun() {
    __funFrame* __f = new __funFrame();
    __f->__suspend_index = 0;
    __f->resume_fn = &__funResume;
    __funResume(__f);
    return __f->__promise.get_return_object();
}

void __funResume(__funFrame* __f) {
    switch(__f->__suspend_index) {
        case 0: break;
        case 1: goto __resume_1;
        case 2: goto __resume_2;
    }
    
    // initial_suspend
    if(!__f->__promise.initial_suspend().await_ready()) {
        __f->__suspend_index = 1;
        return;
    }
    
    __resume_1:
    // co_yield 1
    __f->__promise.yield_value(1);
    __f->__suspend_index = 2;
    return;
    
    __resume_2:
    // co_yield 2
    __f->__promise.yield_value(2);
    __f->__suspend_index = 3;
    return;
    
    // co_return 3
    __f->__promise.return_value(3);
    __f->__promise.final_suspend();
}
```

Sources: [CoroutinesCodeGenerator.cpp:35-407](), [CodeGenerator.h:531-605](), [tests/EduCoroutineFunctionTemplateTest.expect:145-227]()

### Other Specialized Generators

C++ Insights includes several other specialized code generators to handle specific language features:

1. **ArrayInitCodeGenerator**: Handles array initialization expressions by inserting indices explicitly.

2. **StructuredBindingsCodeGenerator**: Transforms structured bindings into their underlying variable declarations.

3. **UsingCodeGenerator**: Handles using declarations and directives.

4. **LambdaCodeGenerator**: Specialized handling for lambdas, particularly capturing this pointers.

5. **LambdaInitCaptureCodeGenerator**: Handles lambda init captures which use `std::move`.

6. **LambdaNameOnlyCodeGenerator**: Simplified generator that just provides the lambda name.

7. **MultiStmtDeclCodeGenerator**: Handles cases where multiple init statements declare variables.

Sources: [CodeGenerator.cpp:121-141](), [CodeGenerator.cpp:141-161](), [CodeGenerator.cpp:165-195](), [CodeGenerator.cpp:199-228](), [CodeGenerator.h:464-473](), [CodeGenerator.h:486-510]()

## CodeGeneratorVariant Usage

The code generator variants are created and used throughout the codebase. The primary creation point is in `CppInsightASTConsumer::HandleTranslationUnit`:

```cpp
OutputFormatHelper outputFormatHelper{};
CodeGeneratorVariant codeGenerator{outputFormatHelper};

// ...

codeGenerator->InsertArg(d);
```

The `CodeGeneratorVariant` automatically selects the appropriate code generator based on command-line options, and the `operator->` forwards calls to the active generator.

Sources: [Insights.cpp:213-214](), [Insights.cpp:255]()

## Configuration Options

The code generator variants are controlled by several command-line options:

| Option | Effect |
|--------|--------|
| `-edu-show-cfront` | Activates the CfrontCodeGenerator to output C-like code with explicit vtables |
| `-edu-show-coroutine-transformation` | Activates the CoroutinesCodeGenerator for coroutine transformations |
| `-edu-show-lifetime` | Shows variable lifetimes (enabled automatically with `-edu-show-cfront`) |
| `-edu-show-initlist` | Shows std::initializer_list usage (enabled automatically with `-edu-show-lifetime`) |

When both `-edu-show-cfront` and `-edu-show-coroutine-transformation` are provided, the coroutine transformation takes precedence.

Sources: [Insights.cpp:184-196]()

---

