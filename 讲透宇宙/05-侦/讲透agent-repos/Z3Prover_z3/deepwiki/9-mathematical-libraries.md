<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 9 Mathematical Libraries · fetched 2026-11-19 -->

# Mathematical Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/math/hilbert/hilbert_basis.h](src/math/hilbert/hilbert_basis.h)
- [src/math/polynomial/algebraic_numbers.cpp](src/math/polynomial/algebraic_numbers.cpp)
- [src/math/polynomial/algebraic_numbers.h](src/math/polynomial/algebraic_numbers.h)
- [src/math/polynomial/polynomial.cpp](src/math/polynomial/polynomial.cpp)
- [src/math/polynomial/polynomial.h](src/math/polynomial/polynomial.h)
- [src/math/polynomial/upolynomial.cpp](src/math/polynomial/upolynomial.cpp)
- [src/math/polynomial/upolynomial.h](src/math/polynomial/upolynomial.h)
- [src/nlsat/nlsat_scoped_literal_vector.h](src/nlsat/nlsat_scoped_literal_vector.h)
- [src/nlsat/tactic/goal2nlsat.cpp](src/nlsat/tactic/goal2nlsat.cpp)
- [src/qe/nlqsat.cpp](src/qe/nlqsat.cpp)
- [src/smt/proto_model/proto_model.cpp](src/smt/proto_model/proto_model.cpp)
- [src/smt/proto_model/proto_model.h](src/smt/proto_model/proto_model.h)
- [src/smt/smt_model_generator.cpp](src/smt/smt_model_generator.cpp)
- [src/smt/smt_model_generator.h](src/smt/smt_model_generator.h)
- [src/tactic/tactic_exception.h](src/tactic/tactic_exception.h)
- [src/util/checked_int64.h](src/util/checked_int64.h)
- [src/util/mpff.cpp](src/util/mpff.cpp)
- [src/util/mpff.h](src/util/mpff.h)
- [src/util/mpfx.cpp](src/util/mpfx.cpp)
- [src/util/mpfx.h](src/util/mpfx.h)
- [src/util/mpn.cpp](src/util/mpn.cpp)
- [src/util/mpn.h](src/util/mpn.h)
- [src/util/mpq.cpp](src/util/mpq.cpp)
- [src/util/mpq.h](src/util/mpq.h)
- [src/util/mpq_inf.cpp](src/util/mpq_inf.cpp)
- [src/util/mpq_inf.h](src/util/mpq_inf.h)
- [src/util/mpz.cpp](src/util/mpz.cpp)
- [src/util/mpz.h](src/util/mpz.h)
- [src/util/rational.h](src/util/rational.h)
- [src/util/s_integer.cpp](src/util/s_integer.cpp)

</details>



Z3 relies on a robust set of standalone mathematical libraries to perform precise reasoning over various numeric and algebraic domains. These libraries are designed to be independent of the core SMT solver logic, providing a foundation for multi-precision arithmetic, linear programming, and non-linear algebraic computation.

### System Overview and Code Entities

The following diagram illustrates how high-level mathematical concepts map to specific classes and managers within the Z3 codebase.

**Mathematical Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-precision Integers"]
        B["Arbitrary Rationals"]
        C["Polynomial Expressions"]
        D["Real Algebraic Numbers"]
        E["Univariate Polynomials"]
    end

    subgraph "Code Entity Space"
        A --> A1["mpz / mpz_manager"]
        B --> B1["mpq / mpq_manager"]
        C --> C1["polynomial::manager"]
        D --> D1["algebraic_numbers::anum"]
        E --> E1["upolynomial::manager"]
    end

    A1 -- "src/util/mpz.h" --> A1
    B1 -- "src/util/mpq.h" --> B1
    C1 -- "src/math/polynomial/polynomial.h" --> C1
    D1 -- "src/math/polynomial/algebraic_numbers.h" --> D1
    E1 -- "src/math/polynomial/upolynomial.h" --> E1
```
Sources: [src/util/mpz.h:81-128](), [src/util/mpq.h:24-38](), [src/math/polynomial/polynomial.h:116-120](), [src/math/polynomial/algebraic_numbers.cpp:41-53](), [src/math/polynomial/upolynomial.h:137-140]()

---

### Numeric Primitives and LP Core
The foundation of Z3's mathematical capabilities is its multi-precision numeric library. Z3 can be configured to use either an internal implementation (`_MP_INTERNAL`) or the GNU Multiple Precision (GMP) library (`_MP_GMP`) [src/util/mpz.cpp:28-34]().

*   **Multi-precision Arithmetic**: Managed by `mpz_manager` for integers [src/util/mpz.h:145-146]() and `mpq_manager` for rationals [src/util/mpq.h:40-41](). These managers handle memory allocation via a `small_object_allocator` [src/util/mpz.h:147]() and provide thread-safe operations when `SYNCH` is enabled.
*   **Rational Wrapper**: The `rational` class [src/util/rational.h:23-37]() provides a high-level, reference-counted interface to `mpq` objects, simplifying expression management throughout the solver.
*   **Low-level Naturals**: The `mpn_manager` [src/util/mpn.h:27]() provides raw algorithms for multi-precision natural numbers, including division [src/util/mpn.h:46-49]() and multiplication [src/util/mpn.h:42-44]().

For details, see [Numeric Primitives and LP Core](#9.2).

Sources: [src/util/mpz.cpp:28-34](), [src/util/mpz.h:145-160](), [src/util/mpq.h:40-50](), [src/util/rational.h:23-71](), [src/util/mpn.h:27-49]()

---

### Polynomial Arithmetic and Algebraic Numbers
For non-linear reasoning, Z3 implements advanced libraries for polynomial manipulation and real algebraic number computation.

*   **Multivariate Polynomials**: The `polynomial::manager` [src/math/polynomial/polynomial.h:116]() handles multivariate polynomials, supporting operations like factorization [src/math/polynomial/polynomial.cpp:41-63]() and variable-to-degree mapping [src/math/polynomial/polynomial.h:64-71]().
*   **Univariate Polynomials**: The `upolynomial::manager` [src/math/polynomial/upolynomial.h:137]() provides a dense representation optimized for root isolation and factorization [src/math/polynomial/upolynomial.cpp:11-16](). It includes specialized support for square-free factorization and Greatest Common Divisor (GCD) [src/math/polynomial/upolynomial.cpp:142-154]().
*   **Real Algebraic Numbers**: Managed by `algebraic_numbers::manager` [src/math/polynomial/algebraic_numbers.cpp:65-67](), these represent real roots of univariate polynomials using isolating intervals [src/math/polynomial/algebraic_numbers.cpp:41-45](). The implementation uses Sturm sequences and refinement to compare algebraic numbers [src/math/polynomial/algebraic_numbers.cpp:95-98]().

For details, see [Polynomial Arithmetic and Algebraic Numbers](#9.1).

Sources: [src/math/polynomial/polynomial.h:116-193](), [src/math/polynomial/upolynomial.cpp:11-154](), [src/math/polynomial/algebraic_numbers.cpp:41-100]()

---

### Library Interdependencies

The mathematical libraries are layered, with basic numeric types serving as the building blocks for more complex algebraic structures.

**Library Dependency Hierarchy**
```mermaid
graph BT
    subgraph "Algebraic Layers"
        AN["algebraic_numbers (Real Roots)"]
        UP["upolynomial (Univariate)"]
        POLY["polynomial (Multivariate)"]
    end

    subgraph "Numeric Core"
        RAT["rational / mpq"]
        MPZ["mpz (BigInt)"]
        MPN["mpn (Natural Core)"]
    end

    AN --> UP
    UP --> MPZ
    POLY --> MPZ
    RAT --> MPZ
    MPZ --> MPN
```
Sources: [src/math/polynomial/algebraic_numbers.cpp:72-73](), [src/math/polynomial/upolynomial.h:137-140](), [src/math/polynomial/polynomial.h:118-122](), [src/util/mpz.h:28-29](), [src/util/mpq.h:21-25]()

---

### Performance Considerations
*   **Small Integer Optimization**: `mpz` uses a `mpz_kind` [src/util/mpz.h:78]() to distinguish between `mpz_small` (stored directly in the class) and `mpz_large` (requiring heap allocation) [src/util/mpz.h:101-128]().
*   **GCD Algorithms**: Z3 implements multiple GCD strategies including Euclid, Binary, and Lehmer algorithms, selected based on the configuration and platform [src/util/mpz.cpp:36-47]().
*   **Memory Management**: The `mpz_manager` utilizes a `small_object_allocator` [src/util/mpz.h:147]() to reduce heap fragmentation for the high volume of small multi-precision integers generated during solving.

Sources: [src/util/mpz.h:78-128](), [src/util/mpz.cpp:36-47](), [src/util/mpz.h:147-150]()

---

