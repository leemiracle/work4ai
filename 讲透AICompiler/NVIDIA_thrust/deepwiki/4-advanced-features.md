<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 4 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/monte_carlo.cu](examples/monte_carlo.cu)
- [testing/random.cu](testing/random.cu)
- [testing/type_traits.cu](testing/type_traits.cu)
- [thrust/complex.h](thrust/complex.h)
- [thrust/detail/complex/arithmetic.h](thrust/detail/complex/arithmetic.h)
- [thrust/detail/complex/catrig.h](thrust/detail/complex/catrig.h)
- [thrust/detail/complex/catrigf.h](thrust/detail/complex/catrigf.h)
- [thrust/detail/complex/ccosh.h](thrust/detail/complex/ccosh.h)
- [thrust/detail/complex/ccoshf.h](thrust/detail/complex/ccoshf.h)
- [thrust/detail/complex/cexp.h](thrust/detail/complex/cexp.h)
- [thrust/detail/complex/cexpf.h](thrust/detail/complex/cexpf.h)
- [thrust/detail/complex/clog.h](thrust/detail/complex/clog.h)
- [thrust/detail/complex/clogf.h](thrust/detail/complex/clogf.h)
- [thrust/detail/complex/complex.inl](thrust/detail/complex/complex.inl)
- [thrust/detail/complex/cpow.h](thrust/detail/complex/cpow.h)
- [thrust/detail/complex/cproj.h](thrust/detail/complex/cproj.h)
- [thrust/detail/complex/csinh.h](thrust/detail/complex/csinh.h)
- [thrust/detail/complex/csinhf.h](thrust/detail/complex/csinhf.h)
- [thrust/detail/complex/csqrt.h](thrust/detail/complex/csqrt.h)
- [thrust/detail/complex/csqrtf.h](thrust/detail/complex/csqrtf.h)
- [thrust/detail/complex/ctanh.h](thrust/detail/complex/ctanh.h)
- [thrust/detail/complex/ctanhf.h](thrust/detail/complex/ctanhf.h)
- [thrust/detail/complex/stream.h](thrust/detail/complex/stream.h)
- [thrust/detail/config/compiler_fence.h](thrust/detail/config/compiler_fence.h)
- [thrust/detail/integer_traits.h](thrust/detail/integer_traits.h)
- [thrust/detail/numeric_traits.h](thrust/detail/numeric_traits.h)
- [thrust/detail/type_traits/function_traits.h](thrust/detail/type_traits/function_traits.h)
- [thrust/detail/type_traits/is_metafunction_defined.h](thrust/detail/type_traits/is_metafunction_defined.h)
- [thrust/random.h](thrust/random.h)
- [thrust/random/detail/discard_block_engine.inl](thrust/random/detail/discard_block_engine.inl)
- [thrust/random/detail/linear_congruential_engine.inl](thrust/random/detail/linear_congruential_engine.inl)
- [thrust/random/detail/linear_congruential_engine_discard.h](thrust/random/detail/linear_congruential_engine_discard.h)
- [thrust/random/detail/linear_feedback_shift_engine.inl](thrust/random/detail/linear_feedback_shift_engine.inl)
- [thrust/random/detail/mod.h](thrust/random/detail/mod.h)
- [thrust/random/detail/subtract_with_carry_engine.inl](thrust/random/detail/subtract_with_carry_engine.inl)
- [thrust/random/detail/uniform_int_distribution.inl](thrust/random/detail/uniform_int_distribution.inl)
- [thrust/random/detail/uniform_real_distribution.inl](thrust/random/detail/uniform_real_distribution.inl)
- [thrust/random/detail/xor_combine_engine.inl](thrust/random/detail/xor_combine_engine.inl)
- [thrust/random/detail/xor_combine_engine_max.h](thrust/random/detail/xor_combine_engine_max.h)
- [thrust/random/discard_block_engine.h](thrust/random/discard_block_engine.h)
- [thrust/random/linear_congruential_engine.h](thrust/random/linear_congruential_engine.h)
- [thrust/random/linear_feedback_shift_engine.h](thrust/random/linear_feedback_shift_engine.h)
- [thrust/random/subtract_with_carry_engine.h](thrust/random/subtract_with_carry_engine.h)
- [thrust/random/uniform_int_distribution.h](thrust/random/uniform_int_distribution.h)
- [thrust/random/uniform_real_distribution.h](thrust/random/uniform_real_distribution.h)
- [thrust/random/xor_combine_engine.h](thrust/random/xor_combine_engine.h)

</details>



This page explores the advanced features of the Thrust library that go beyond the core containers and algorithms. We'll cover specialized functionality that enhances Thrust's utility for specific computational domains including type traits, random number generation, and complex number support. These features enable more sophisticated GPU accelerated applications without requiring direct CUDA programming.

## Type Traits and Metaprogramming

The Thrust library includes a comprehensive type traits system that provides compile-time information about types. These traits enable template metaprogramming techniques that help optimize performance and provide generic programming abstractions.

### Key Type Traits

Thrust provides several categories of type traits:

| Category | Purpose | Examples |
|----------|---------|----------|
| Type Properties | Determine properties of types | `is_pod`, `is_contiguous_iterator` |
| Type Transformations | Transform one type to another | `remove_reference`, `promoted_numerical_type` |
| Operator Properties | Check properties of operators | `is_commutative` |

The `is_pod` trait helps determine whether a type is a "Plain Old Data" type, which can be optimized for memory operations:

```cpp
thrust::detail::is_pod<int>::value        // true
thrust::detail::is_pod<float>::value      // true
thrust::detail::is_pod<non_pod>::value    // false
```

The `is_contiguous_iterator` trait identifies iterators that point to contiguous memory:

```cpp
thrust::is_contiguous_iterator<int*>::value                     // true
thrust::is_contiguous_iterator<thrust::device_ptr<int>>::value  // true
thrust::is_contiguous_iterator<CountingIterator>::value         // false
```

The `is_commutative` trait helps the library optimize certain algorithms by identifying commutative operations:

```cpp
thrust::detail::is_commutative<thrust::plus<int>>::value        // true
thrust::detail::is_commutative<thrust::minus<int>>::value       // false
```

Sources: [testing/type_traits.cu:1-126](), [thrust/detail/numeric_traits.h:1-130](), [thrust/detail/integer_traits.h:1-150]()

### Type Traits in Thrust Implementation

```mermaid
graph TD
    subgraph "Type Traits System"
        A["Type Traits"]
        B["Optimization Traits"]
        C["Iterator Traits"]
        D["Value Type Detection"]
        
        A --> B
        A --> C
        A --> D
        
        E["is_pod<T>"]
        F["is_contiguous_iterator<T>"]
        G["is_commutative<Op>"]
        H["numeric_difference<T>"]
        
        B --> E
        C --> F
        B --> G
        D --> H
    end
    
    subgraph "Library Components Using Type Traits"
        AA["Algorithm Dispatch"]
        BB["Memory Operations"]
        CC["Iterator Operations"]
        
        AA --> B
        BB --> E
        CC --> F
        AA --> G
    end
```

Sources: [thrust/detail/type_traits.h](), [thrust/type_traits/is_contiguous_iterator.h](), [thrust/detail/complex/complex.inl:333-334]()

## Random Number Generation

Thrust provides a comprehensive random number generation system similar to the C++ Standard Library's `<random>` facilities but with support for both host and device execution.

### Random Number Engines

A random number engine produces a sequence of pseudo-random integers. Thrust provides several engine types:

| Engine Type | Description | Example |
|-------------|-------------|---------|
| `linear_congruential_engine` | Implements linear congruential algorithm | `minstd_rand`, `minstd_rand0` |
| `subtract_with_carry_engine` | Implements subtract-with-carry algorithm | `ranlux24_base`, `ranlux48_base` |
| `discard_block_engine` | Discards values from base engine | `ranlux24`, `ranlux48` |
| `xor_combine_engine` | Combines output from multiple engines | `taus88` |
| `linear_feedback_shift_engine` | Implements linear feedback shift algorithm | Used in `taus88` |

Example usage of a random engine:

```cpp
thrust::default_random_engine rng(seed);  // Initialize with a seed
result_type random_value = rng();         // Generate a random number
```

### Random Number Distributions

Distributions transform the output of engines to follow specific probability distributions:

| Distribution Type | Description | Result Type |
|-------------------|-------------|-------------|
| `uniform_int_distribution` | Produces uniform integers in a range | Integer types |
| `uniform_real_distribution` | Produces uniform reals in a range | Floating-point types | 
| `normal_distribution` | Produces normally distributed reals | Floating-point types |

Example usage of a distribution:

```cpp
thrust::uniform_real_distribution<float> dist(0.0f, 1.0f);
float random_value = dist(rng);  // Generate a random float in [0,1)
```

### Random Number Generation Architecture

```mermaid
graph TD
    subgraph "Random Number Generation System"
        A["Random Engines"]
        B["Random Distributions"]
        C["Engine Adaptors"]
        
        A -->|"generates raw numbers"| B
        C -->|"modifies behavior"| A
        
        subgraph "Engines"
            D["linear_congruential_engine"]
            E["subtract_with_carry_engine"]
            F["linear_feedback_shift_engine"]
        end
        
        subgraph "Adaptors"
            G["discard_block_engine"]
            H["xor_combine_engine"]
        end
        
        subgraph "Distributions"
            I["uniform_int_distribution"]
            J["uniform_real_distribution"]
            K["normal_distribution"]
        end
        
        A --- D
        A --- E
        A --- F
        C --- G
        C --- H
        B --- I
        B --- J
        B --- K
    end
```

Sources: [thrust/random.h:1-118](), [thrust/random/linear_congruential_engine.h:1-294](), [thrust/random/subtract_with_carry_engine.h:1-256](), [thrust/random/xor_combine_engine.h:1-271](), [thrust/random/linear_feedback_shift_engine.h:1-272](), [thrust/random/uniform_real_distribution.h:1-350]()

### Example: Monte Carlo Pi Estimation

The `monte_carlo.cu` example demonstrates using Thrust's random number generation to estimate π:

```cpp
struct estimate_pi : public thrust::unary_function<unsigned int, float> {
    __host__ __device__
    float operator()(unsigned int thread_id) {
        unsigned int seed = hash(thread_id);
        thrust::default_random_engine rng(seed);
        thrust::uniform_real_distribution<float> u01(0, 1);
        
        // Take N samples in a quarter circle
        float sum = 0;
        for(unsigned int i = 0; i < N; ++i) {
            float x = u01(rng);
            float y = u01(rng);
            float dist = sqrtf(x*x + y*y);
            if(dist <= 1.0f)
                sum += 1.0f;
        }
        return sum * 4.0f / N;
    }
};
```

This example leverages parallel execution by generating independent random streams across multiple threads.

Sources: [examples/monte_carlo.cu:1-81](), [testing/random.cu:1-932]()

## Complex Numbers

Thrust provides a `complex<T>` class template for representing complex numbers, which is designed to work in both host and device code, unlike `std::complex`.

### Complex Class Template

The `complex<T>` class implements a complex number with real and imaginary parts of type `T`:

| Component | Description |
|-----------|-------------|
| Constructors | Create complex numbers from real/imaginary parts |
| Accessors | `real()`, `imag()` to get component values |
| Arithmetic | `+`, `-`, `*`, `/` operations between complex numbers |
| Elementary Functions | `exp`, `log`, `pow`, `sqrt` |
| Trigonometric Functions | `sin`, `cos`, `tan` and their inverses |
| Hyperbolic Functions | `sinh`, `cosh`, `tanh` and their inverses |

Example of creating and using complex numbers:

```cpp
thrust::complex<float> z1(1.0f, 2.0f);           // 1 + 2i
thrust::complex<float> z2 = z1 * z1;             // Complex multiplication
thrust::complex<float> z3 = thrust::exp(z1);     // Complex exponential
float magnitude = thrust::abs(z1);               // Magnitude of complex number
```

### Complex Number Architecture

```mermaid
graph TD
    subgraph "Complex Number System"
        A["thrust::complex<T>"]
        B["Basic Operations"]
        C["Elementary Functions"]
        D["Trigonometric Functions"]
        E["Hyperbolic Functions"]
        
        A --- B
        A --- C
        A --- D
        A --- E
        
        B1["operator+/operator-"]
        B2["operator*/operator/"]
        B3["operator==, etc."]
        
        C1["exp/log/pow"]
        C2["sqrt/norm/abs"]
        
        D1["sin/cos/tan"]
        D2["asin/acos/atan"]
        
        E1["sinh/cosh/tanh"]
        E2["asinh/acosh/atanh"]
        
        B --- B1
        B --- B2
        B --- B3
        
        C --- C1
        C --- C2
        
        D --- D1
        D --- D2
        
        E --- E1
        E --- E2
    end
```

Unlike `std::complex`, Thrust's implementation:
1. Works in both host and device code
2. Supports special handling for GPU/CUDA contexts
3. Provides additional optimizations for performance

### Implementation Details

Thrust's complex implementation manages its memory layout carefully to ensure efficient operations:

```cpp
template <typename T>
struct complex {
    // ... public interface ...
  private:
    typename detail::complex_storage<T, sizeof(T) * 2>::type data;
};
```

The `complex_storage` type is carefully implemented to handle alignment requirements across different compilers and architectures, ensuring optimal performance.

For numerical operations, specialized implementations handle edge cases (infinities, NaN values) and provide optimized algorithms for various functions like square root, logarithm, and trigonometric functions.

Sources: [thrust/complex.h:1-1048](), [thrust/detail/complex/complex.inl:1-356](), [thrust/detail/complex/catrig.h:1-696](), [thrust/detail/complex/clog.h:1-214](), [thrust/detail/complex/csqrt.h:1-246]()

## Integration with Core Thrust Features

These advanced features are designed to work seamlessly with core Thrust components like algorithms and containers.

```mermaid
graph TD
    subgraph "Thrust Advanced Features"
        A["Type Traits System"]
        B["Random Number Generation"]
        C["Complex Numbers"]
    end
    
    subgraph "Core Thrust Components"
        D["Algorithms"]
        E["Containers"]
        F["Iterators"]
        G["Execution Policies"]
    end
    
    A -->|"optimizes"| D
    A -->|"specializes for"| F
    B -->|"used in"| D
    C -->|"stored in"| E
    C -->|"processed by"| D
    G -->|"controls execution of"| D
```

For example, you can store complex numbers in Thrust containers and process them with Thrust algorithms:

```cpp
// Create a vector of complex numbers
thrust::device_vector<thrust::complex<float>> complex_vector(100);

// Fill with random complex numbers
thrust::default_random_engine rng;
thrust::uniform_real_distribution<float> dist(-1.0f, 1.0f);
thrust::transform(thrust::counting_iterator<int>(0),
                thrust::counting_iterator<int>(100),
                complex_vector.begin(),
                [&] __device__ (int i) {
                    return thrust::complex<float>(dist(rng), dist(rng));
                });

// Compute the magnitude of each complex number
thrust::device_vector<float> magnitudes(100);
thrust::transform(complex_vector.begin(), complex_vector.end(),
                magnitudes.begin(),
                thrust::abs<thrust::complex<float>>);
```

The advanced features covered in this page extend Thrust's functionality beyond basic parallel algorithms and data structures, enabling more sophisticated applications while maintaining high performance on GPU hardware.

---

