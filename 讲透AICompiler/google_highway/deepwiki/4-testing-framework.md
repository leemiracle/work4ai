<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 4 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/highway_test.cc](hwy/highway_test.cc)
- [hwy/tests/arithmetic_test.cc](hwy/tests/arithmetic_test.cc)
- [hwy/tests/convert_test.cc](hwy/tests/convert_test.cc)
- [hwy/tests/swizzle_test.cc](hwy/tests/swizzle_test.cc)
- [hwy/tests/test_util-inl.h](hwy/tests/test_util-inl.h)
- [hwy/tests/test_util.h](hwy/tests/test_util.h)

</details>



Highway's testing framework provides comprehensive verification of SIMD operations across all supported architectures and vector widths. The framework ensures that Highway's portable API produces correct results on x86, ARM, RISC-V, and other platforms, handling the complexity of multi-target compilation and cross-platform validation.

For detailed information about test utilities and assertion macros, see [Test Infrastructure](#4.1). For specifics on how arithmetic, conversion, and other operations are verified, see [Operation Verification](#4.2).

## Test Architecture Overview

Highway's testing system is built around multi-target compilation, where each test is compiled multiple times for different SIMD instruction sets. The framework automatically handles target selection, vector size iteration, and result validation.

### Multi-Target Test Compilation Flow

```mermaid
graph TB
    subgraph "Source_Files"
        TestCC["arithmetic_test.cc<br/>convert_test.cc<br/>swizzle_test.cc"]
        TestUtil["test_util-inl.h"]
        HwyGTest["hwy_gtest.h"]
    end
    
    subgraph "Compilation_Process"
        ForeachTarget["foreach_target.h<br/>HWY_TARGET_INCLUDE"]
        MultiComp["Multiple Compilations<br/>Per Target"]
        TargetSelect["Target Selection<br/>HWY_STATIC_DISPATCH<br/>HWY_DYNAMIC_DISPATCH"]
    end
    
    subgraph "Generated_Test_Executables"
        TestBinary["Test Executable<br/>Contains all targets"]
        Runtime["Runtime Target<br/>Selection & Execution"]
    end
    
    subgraph "Test_Execution"
        TypeIter["Type Iteration<br/>ForAllTypes()"]
        VecIter["Vector Size Iteration<br/>ForPartialVectors()"]
        TestFunc["Test Functors<br/>TestPlusMinus<br/>TestAverage"]
        Assert["Assertions<br/>HWY_ASSERT_VEC_EQ"]
    end
    
    TestCC --> ForeachTarget
    TestUtil --> MultiComp
    HwyGTest --> MultiComp
    ForeachTarget --> MultiComp
    MultiComp --> TargetSelect
    TargetSelect --> TestBinary
    TestBinary --> Runtime
    Runtime --> TypeIter
    TypeIter --> VecIter
    VecIter --> TestFunc
    TestFunc --> Assert
```

Sources: [hwy/tests/arithmetic_test.cc:19-24](), [hwy/tests/test_util-inl.h:24-30](), [hwy/foreach_target.h]()

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Test_Utilities"
        TestUtil["test_util-inl.h"]
        AssertVecEqual["AssertVecEqual()<br/>AssertMaskEqual()"]
        TestMacros["HWY_ASSERT_VEC_EQ<br/>HWY_ASSERT_MASK_EQ"]
    end
    
    subgraph "Type_&_Size_Iteration"
        ForAllTypes["ForAllTypes()<br/>ForFloatTypes()<br/>ForIntegerTypes()"]
        ForPartialVectors["ForPartialVectors<T><br/>ForExtendableVectors<T><br/>ForShrinkableVectors<T>"]
        ForeachCappedR["ForeachCappedR<br/>Template Recursion"]
    end
    
    subgraph "Test_Structure"
        TestStruct["Test Functors<br/>struct TestPlusMinus"]
        OperatorCall["operator()(T, D)<br/>Template Methods"]
        VectorOps["SIMD Operations<br/>Add(), Sub(), Mul()"]
    end
    
    subgraph "Export/Import_System"
        HwyExport["HWY_EXPORT_AND_TEST_P"]
        HwyBefore["HWY_BEFORE_NAMESPACE"]
        TestMain["HWY_TEST_MAIN()"]
    end
    
    TestUtil --> AssertVecEqual
    AssertVecEqual --> TestMacros
    
    ForAllTypes --> ForPartialVectors
    ForPartialVectors --> ForeachCappedR
    
    TestStruct --> OperatorCall
    OperatorCall --> VectorOps
    VectorOps --> TestMacros
    
    TestStruct --> HwyExport
    HwyExport --> HwyBefore
    HwyBefore --> TestMain
```

Sources: [hwy/tests/test_util-inl.h:132-167](), [hwy/tests/test_util-inl.h:617-638](), [hwy/tests/arithmetic_test.cc:27-33]()

## Test Functor Pattern

Highway tests use a consistent functor pattern where test logic is encapsulated in structs with templated `operator()` methods. This allows the same test to run across all supported types and vector sizes.

```mermaid
graph LR
    subgraph "Test_Functor"
        TestStruct["struct TestPlusMinus"]
        OperatorT["operator()(T, D d)"]
        TestLogic["SIMD Test Logic<br/>Add(), Sub()"]
    end
    
    subgraph "Type_Iteration"
        ForAllTypes["ForAllTypes()"]
        TypeList["int8_t, int16_t, int32_t<br/>float, double, etc."]
    end
    
    subgraph "Vector_Size_Iteration"
        ForPartialVectors["ForPartialVectors<TestPlusMinus>"]
        VectorSizes["1, 2, 4, 8, 16+ lanes<br/>All supported widths"]
    end
    
    TestStruct --> OperatorT
    OperatorT --> TestLogic
    ForAllTypes --> TypeList
    TypeList --> ForPartialVectors
    ForPartialVectors --> VectorSizes
    VectorSizes --> OperatorT
```

Sources: [hwy/tests/arithmetic_test.cc:31-57](), [hwy/tests/test_util-inl.h:617-638]()

## Vector and Mask Assertions

The testing framework provides specialized assertion functions that handle the complexity of comparing SIMD vectors and masks across different architectures.

| Assertion Macro | Purpose | Key Features |
|----------------|---------|--------------|
| `HWY_ASSERT_VEC_EQ(d, expected, actual)` | Compare vectors | Handles all lane types via `AssertVecEqual` [hwy/tests/test_util-inl.h:132-161]() |
| `HWY_ASSERT_MASK_EQ(d, expected, actual)` | Compare masks | Validates mask bits and `CountTrue` [hwy/tests/test_util-inl.h:164-177]() |
| `HWY_ASSERT_EQ(expected, actual)` | Compare scalars | Standard equality with target context |
| `HWY_ASSERT_ARRAY_EQ(expected, actual, count)` | Compare arrays | Element-by-element comparison via `AssertArrayEqual` [hwy/tests/test_util.h:168-172]() |

The `AssertVecEqual` function stores vectors to aligned memory using `Store` [hwy/tests/test_util-inl.h:138]() and compares element-by-element, providing detailed error messages including target name and source location.

Sources: [hwy/tests/test_util-inl.h:132-180](), [hwy/tests/test_util.h:168-172]()

## Type and Size Iteration System

Highway's testing system uses a sophisticated template-based approach to iterate over all supported data types and vector sizes. The system ensures comprehensive coverage while maintaining type safety.

### Vector Size Adapters

```mermaid
graph TB
    subgraph "Size_Adapter_Classes"
        ForPartialVectors["ForPartialVectors<Test><br/>All supported sizes"]
        ForExtendableVectors["ForExtendableVectors<Test><br/>Sizes that can be extended"]
        ForShrinkableVectors["ForShrinkableVectors<Test><br/>Sizes that can be shrunk"]
        ForGEVectors["ForGEVectors<MinBits, Test><br/>Sizes >= MinBits"]
    end
    
    subgraph "Implementation_Details"
        ForeachCappedR["ForeachCappedR<T, kMul, kMinArg><br/>Recursive template"]
        CappedTag["CappedTag<T, N, kPow2><br/>Fixed-size vectors"]
        ScalableTag["ScalableTag<T, kPow2><br/>Scalable vectors (RVV/SVE)"]
    end
    
    subgraph "Target-Specific_Logic"
        HwyScalar["HWY_SCALAR: 1 lane only"]
        HwyScalable["HWY_HAVE_SCALABLE<br/>RVV/SVE support"]
        HwyFixed["Fixed-width targets<br/>x86, ARM NEON"]
    end
    
    ForPartialVectors --> ForeachCappedR
    ForExtendableVectors --> ForeachCappedR
    ForShrinkableVectors --> ForeachCappedR
    ForGEVectors --> ForeachCappedR
    
    ForeachCappedR --> CappedTag
    ForeachCappedR --> ScalableTag
    
    CappedTag --> HwyFixed
    ScalableTag --> HwyScalable
    ForeachCappedR --> HwyScalar
```

Sources: [hwy/tests/test_util-inl.h:255-341](), [hwy/tests/test_util-inl.h:617-638](), [hwy/highway_test.cc:105-116]()

### Type Iteration Functions

The framework provides type-specific iteration functions that group related types:

| Function | Types Covered | Usage |
|----------|---------------|--------|
| `ForAllTypes()` | All integer and float types | General operations [hwy/tests/test_util-inl.h:748-755]() |
| `ForIntegerTypes()` | Signed and unsigned integers | Integer-specific operations [hwy/tests/test_util-inl.h:736-742]() |
| `ForFloatTypes()` | float16, float, double | Floating-point operations [hwy/tests/test_util-inl.h:723-728]() |
| `ForSignedTypes()` | int8_t, int16_t, int32_t, int64_t | Signed integer operations [hwy/tests/test_util-inl.h:702-707]() |
| `ForSpecialTypes()` | float16_t, bfloat16_t | Special floating-point types [hwy/tests/test_util-inl.h:710-714]() |

Sources: [hwy/tests/test_util-inl.h:678-782]()

## Export and Test Registration

Highway uses a macro-based system to export tests and register them with the test framework. This system handles the complexity of multi-target compilation and ensures tests run on all supported instruction sets.

The export pattern typically follows this structure in `*_test.cc` files:
1. `HWY_BEFORE_NAMESPACE()` - Macro to handle namespace requirements [hwy/tests/arithmetic_test.cc:27]().
2. `HWY_NAMESPACE` - Target-specific namespace where test logic resides [hwy/tests/arithmetic_test.cc:29]().
3. `HWY_TARGET_INCLUDE` - Defines the source file for multi-target inclusion [hwy/tests/arithmetic_test.cc:20]().

Sources: [hwy/tests/arithmetic_test.cc:19-33](), [hwy/tests/convert_test.cc:18-29]()

## Randomization and Utilities

The framework includes `RandomState`, a 64-bit random generator (Xorshift128+) used to generate test data [hwy/tests/test_util.h:68-86](). It also provides `RandomFiniteValue` to generate valid inputs for floating-point tests [hwy/tests/test_util.h:105-124]().

Loop trip counts in tests are adjusted via `AdjustedReps` to ensure tests run efficiently across different platforms and build types (e.g., debug vs. release) [hwy/tests/test_util.h:38-50]().

Sources: [hwy/tests/test_util.h:38-124]()

---

