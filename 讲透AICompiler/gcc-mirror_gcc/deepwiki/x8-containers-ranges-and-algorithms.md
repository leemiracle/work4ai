<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Containers, Ranges, and Algorithms · fetched 2026-11-17 -->

# Containers, Ranges, and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/testsuite/g++.dg/reflect/range_args.C](gcc/testsuite/g++.dg/reflect/range_args.C)
- [libstdc++-v3/doc/doxygen/user.cfg.in](libstdc++-v3/doc/doxygen/user.cfg.in)
- [libstdc++-v3/include/bits/deque.tcc](libstdc++-v3/include/bits/deque.tcc)
- [libstdc++-v3/include/bits/ostream.h](libstdc++-v3/include/bits/ostream.h)
- [libstdc++-v3/include/bits/predefined_ops.h](libstdc++-v3/include/bits/predefined_ops.h)
- [libstdc++-v3/include/bits/ranges_base.h](libstdc++-v3/include/bits/ranges_base.h)
- [libstdc++-v3/include/bits/ranges_util.h](libstdc++-v3/include/bits/ranges_util.h)
- [libstdc++-v3/include/bits/regex.h](libstdc++-v3/include/bits/regex.h)
- [libstdc++-v3/include/bits/regex.tcc](libstdc++-v3/include/bits/regex.tcc)
- [libstdc++-v3/include/bits/regex_executor.h](libstdc++-v3/include/bits/regex_executor.h)
- [libstdc++-v3/include/bits/regex_executor.tcc](libstdc++-v3/include/bits/regex_executor.tcc)
- [libstdc++-v3/include/bits/stl_algo.h](libstdc++-v3/include/bits/stl_algo.h)
- [libstdc++-v3/include/bits/stl_algobase.h](libstdc++-v3/include/bits/stl_algobase.h)
- [libstdc++-v3/include/bits/stl_deque.h](libstdc++-v3/include/bits/stl_deque.h)
- [libstdc++-v3/include/bits/stl_heap.h](libstdc++-v3/include/bits/stl_heap.h)
- [libstdc++-v3/include/bits/stl_queue.h](libstdc++-v3/include/bits/stl_queue.h)
- [libstdc++-v3/include/bits/stl_uninitialized.h](libstdc++-v3/include/bits/stl_uninitialized.h)
- [libstdc++-v3/include/bits/version.def](libstdc++-v3/include/bits/version.def)
- [libstdc++-v3/include/bits/version.h](libstdc++-v3/include/bits/version.h)
- [libstdc++-v3/include/debug/deque](libstdc++-v3/include/debug/deque)
- [libstdc++-v3/include/debug/vector](libstdc++-v3/include/debug/vector)
- [libstdc++-v3/include/experimental/bits/simd.h](libstdc++-v3/include/experimental/bits/simd.h)
- [libstdc++-v3/include/experimental/bits/simd_neon.h](libstdc++-v3/include/experimental/bits/simd_neon.h)
- [libstdc++-v3/include/std/deque](libstdc++-v3/include/std/deque)
- [libstdc++-v3/include/std/inplace_vector](libstdc++-v3/include/std/inplace_vector)
- [libstdc++-v3/include/std/mdspan](libstdc++-v3/include/std/mdspan)
- [libstdc++-v3/include/std/ranges](libstdc++-v3/include/std/ranges)
- [libstdc++-v3/include/std/regex](libstdc++-v3/include/std/regex)
- [libstdc++-v3/include/std/spanstream](libstdc++-v3/include/std/spanstream)
- [libstdc++-v3/include/std/string](libstdc++-v3/include/std/string)
- [libstdc++-v3/include/std/syncstream](libstdc++-v3/include/std/syncstream)
- [libstdc++-v3/include/std/type_traits](libstdc++-v3/include/std/type_traits)
- [libstdc++-v3/include/std/vector](libstdc++-v3/include/std/vector)
- [libstdc++-v3/src/c++23/std.cc.in](libstdc++-v3/src/c++23/std.cc.in)
- [libstdc++-v3/testsuite/20_util/specialized_algorithms/uninitialized_move/121789.cc](libstdc++-v3/testsuite/20_util/specialized_algorithms/uninitialized_move/121789.cc)
- [libstdc++-v3/testsuite/20_util/variable_templates_for_traits.cc](libstdc++-v3/testsuite/20_util/variable_templates_for_traits.cc)
- [libstdc++-v3/testsuite/21_strings/basic_string/operations/subview/char.cc](libstdc++-v3/testsuite/21_strings/basic_string/operations/subview/char.cc)
- [libstdc++-v3/testsuite/21_strings/basic_string/operations/subview/wchar_t.cc](libstdc++-v3/testsuite/21_strings/basic_string/operations/subview/wchar_t.cc)
- [libstdc++-v3/testsuite/23_containers/deque/cons/deduction_c++23.cc](libstdc++-v3/testsuite/23_containers/deque/cons/deduction_c++23.cc)
- [libstdc++-v3/testsuite/23_containers/deque/debug/erase.cc](libstdc++-v3/testsuite/23_containers/deque/debug/erase.cc)
- [libstdc++-v3/testsuite/23_containers/deque/debug/invalidation/erase.cc](libstdc++-v3/testsuite/23_containers/deque/debug/invalidation/erase.cc)
- [libstdc++-v3/testsuite/23_containers/deque/modifiers/emplace/118087.cc](libstdc++-v3/testsuite/23_containers/deque/modifiers/emplace/118087.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/cons/1.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/cons/1.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_iota_neg.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_iota_neg.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_range.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_range.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_range_neg.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/cons/from_range_neg.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/copy.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/copy.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/assign.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/assign.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/erase.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/erase.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/multi_insert.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/multi_insert.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/single_insert.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/modifiers/single_insert.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/move.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/move.cc)
- [libstdc++-v3/testsuite/23_containers/inplace_vector/version.cc](libstdc++-v3/testsuite/23_containers/inplace_vector/version.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/at.cc](libstdc++-v3/testsuite/23_containers/mdspan/at.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/extents/custom_integer.cc](libstdc++-v3/testsuite/23_containers/mdspan/extents/custom_integer.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/int_like.h](libstdc++-v3/testsuite/23_containers/mdspan/int_like.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/layout_traits.h](libstdc++-v3/testsuite/23_containers/mdspan/layout_traits.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/class_mandate_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/class_mandate_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/ctors.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/ctors.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/empty.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/empty.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/mapping.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/mapping.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_debug_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_debug_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc](libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/generic.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/generic.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left_padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left_padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right_padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right_padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/stride.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/stride.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/testcases.h](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/testcases.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_mapping.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_mapping.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_neg.cc)
- [libstdc++-v3/testsuite/23_containers/priority_queue/constexpr.cc](libstdc++-v3/testsuite/23_containers/priority_queue/constexpr.cc)
- [libstdc++-v3/testsuite/23_containers/vector/cons/deduction_c++23.cc](libstdc++-v3/testsuite/23_containers/vector/cons/deduction_c++23.cc)
- [libstdc++-v3/testsuite/23_containers/vector/debug/erase.cc](libstdc++-v3/testsuite/23_containers/vector/debug/erase.cc)
- [libstdc++-v3/testsuite/23_containers/vector/debug/invalidation/erase.cc](libstdc++-v3/testsuite/23_containers/vector/debug/invalidation/erase.cc)
- [libstdc++-v3/testsuite/24_iterators/const_iterator/1.cc](libstdc++-v3/testsuite/24_iterators/const_iterator/1.cc)
- [libstdc++-v3/testsuite/24_iterators/range_operations/distance.cc](libstdc++-v3/testsuite/24_iterators/range_operations/distance.cc)
- [libstdc++-v3/testsuite/25_algorithms/contains/1.cc](libstdc++-v3/testsuite/25_algorithms/contains/1.cc)
- [libstdc++-v3/testsuite/25_algorithms/find_if/overloaded_logical_ops.cc](libstdc++-v3/testsuite/25_algorithms/find_if/overloaded_logical_ops.cc)
- [libstdc++-v3/testsuite/25_algorithms/mismatch/overloaded_logical_ops.cc](libstdc++-v3/testsuite/25_algorithms/mismatch/overloaded_logical_ops.cc)
- [libstdc++-v3/testsuite/27_io/spanstream/127006.cc](libstdc++-v3/testsuite/27_io/spanstream/127006.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/adjacent/1.cc](libstdc++-v3/testsuite/std/ranges/adaptors/adjacent/1.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/adjacent_transform/1.cc](libstdc++-v3/testsuite/std/ranges/adaptors/adjacent_transform/1.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/as_const/1.cc](libstdc++-v3/testsuite/std/ranges/adaptors/as_const/1.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/as_input/1.cc](libstdc++-v3/testsuite/std/ranges/adaptors/as_input/1.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/as_rvalue/1.cc](libstdc++-v3/testsuite/std/ranges/adaptors/as_rvalue/1.cc)
- [libstdc++-v3/testsuite/std/ranges/adaptors/transform.cc](libstdc++-v3/testsuite/std/ranges/adaptors/transform.cc)
- [libstdc++-v3/testsuite/std/ranges/conv/1.cc](libstdc++-v3/testsuite/std/ranges/conv/1.cc)
- [libstdc++-v3/testsuite/std/ranges/indices/1.cc](libstdc++-v3/testsuite/std/ranges/indices/1.cc)
- [libstdc++-v3/testsuite/std/ranges/zip_transform/1.cc](libstdc++-v3/testsuite/std/ranges/zip_transform/1.cc)
- [libstdc++-v3/testsuite/util/testsuite_common_types.h](libstdc++-v3/testsuite/util/testsuite_common_types.h)
- [libstdc++-v3/testsuite/util/testsuite_containers.h](libstdc++-v3/testsuite/util/testsuite_containers.h)
- [libstdc++-v3/testsuite/util/testsuite_error.h](libstdc++-v3/testsuite/util/testsuite_error.h)
- [libstdc++-v3/testsuite/util/testsuite_greedy_ops.h](libstdc++-v3/testsuite/util/testsuite_greedy_ops.h)
- [libstdc++-v3/testsuite/util/testsuite_new_operators.h](libstdc++-v3/testsuite/util/testsuite_new_operators.h)
- [libstdc++-v3/testsuite/util/testsuite_random.h](libstdc++-v3/testsuite/util/testsuite_random.h)

</details>



This section covers the implementation of the C++ Standard Library's core data structures and sequence manipulation utilities within `libstdc++`. It encompasses traditional sequence containers, modern multidimensional spans, the Ranges infrastructure introduced in C++20, and the underlying iterator and SIMD abstractions.

## Containers

### Inplace Vector
The `std::inplace_vector` is a C++26 sequence container that stores elements within its own storage, providing a fixed capacity determined at compile-time [libstdc++-v3/include/std/inplace_vector:60-62](). It avoids dynamic memory allocation by utilizing an internal array buffer `_M_elems` [libstdc++-v3/include/std/inplace_vector:228]().

Key characteristics include:
*   **Storage**: Elements are stored in a raw byte buffer, and the container tracks current occupancy via `_M_size` [libstdc++-v3/include/std/inplace_vector:90-111]().
*   **Exception Safety**: Operations like `push_back` throw `std::bad_alloc` if the fixed capacity `_Nm` is exceeded [libstdc++-v3/include/std/inplace_vector:387-391]().
*   **Triviality**: The container supports trivial copy/move construction and destruction if the underlying type `_Tp` is also trivial [libstdc++-v3/include/std/inplace_vector:142-171]().

Sources: [libstdc++-v3/include/std/inplace_vector:60-62](), [libstdc++-v3/include/std/inplace_vector:90-111](), [libstdc++-v3/include/std/inplace_vector:142-171](), [libstdc++-v3/include/std/inplace_vector:228](), [libstdc++-v3/include/std/inplace_vector:387-391]()

### Multidimensional Span (mdspan)
`std::mdspan` provides a view into a contiguous or non-contiguous multi-dimensional array. It decouples the data handle from the layout mapping and accessor [libstdc++-v3/include/std/mdspan:11-34]().

#### Implementation Details
The `mdspan` architecture relies on three primary components:
1.  **Extents**: Managed by `_StaticExtents` and `_ExtentsStorage`, which handle the rank and dimensions (both static and dynamic) [libstdc++-v3/include/std/mdspan:117-191]().
2.  **Layout**: Classes like `layout_right`, `layout_left`, and `layout_stride` define how multidimensional indices map to a linear offset [libstdc++-v3/include/std/mdspan:45-50]().
3.  **Accessor**: Defaults to `default_accessor`, which handles the final pointer dereference [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc:11-12]().

**mdspan Data Flow**
The following diagram illustrates how an index tuple is transformed into a reference:

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `extents` | Defines the shape of the data | [libstdc++-v3/include/std/mdspan:190-226]() |
| `mapping` | Converts `(i, j, k)` to a linear offset | [libstdc++-v3/include/std/mdspan:108-109]() |
| `accessor` | Accesses the memory at the calculated offset | [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc:130-136]() |

**mdspan Data Access Flow**
```mermaid
graph TD
    subgraph "Index Space"
        A["operator(i, j, k)"]
    end
    
    subgraph "Logic Layer"
        B["_ExtentsStorage::M_extent(r)"]
        C["Layout Mapping"]
        D["Accessor::access(ptr, offset)"]
    end
    
    subgraph "Memory Space"
        E["Data Handle (T*)"]
    end

    A --> B
    B --> C
    C --> D
    E --> D
```
Sources: [libstdc++-v3/include/std/mdspan:11-34](), [libstdc++-v3/include/std/mdspan:108-109](), [libstdc++-v3/include/std/mdspan:117-191](), [libstdc++-v3/include/std/mdspan:190-226](), [libstdc++-v3/include/std/mdspan:45-50](), [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc:11-12](), [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc:130-136]()

## Ranges and Adaptors

The Ranges library provides a unified interface for iterating over data and composing transformations.

### Core Infrastructure
*   **Customization Point Objects (CPOs)**: `ranges::begin`, `ranges::end`, and `ranges::size` are implemented as CPOs to handle arrays, member functions, and ADL-discovered functions uniformly [libstdc++-v3/include/bits/ranges_base.h:105-189]().
*   **View Interface**: `view_interface` provides common functionality (like `.empty()`, `.size()`, `.front()`) for range adaptors based on their iterator types [libstdc++-v3/include/std/ranges:107-117]().

### Range Adaptors
Adaptors like `filter_view`, `transform_view`, and `zip_view` allow lazy evaluation of sequences [libstdc++-v3/include/std/ranges:69-77]().

**Range Adaptor Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["Lazy Transformation"]
        NL2["Predicate Filtering"]
        NL3["Combining Sequences"]
    end

    subgraph "Code Entity Space"
        CE1["std::ranges::transform_view"]
        CE2["std::ranges::filter_view"]
        CE3["std::ranges::zip_view"]
        
        NL1 --- CE1
        NL2 --- CE2
        NL3 --- CE3
        
        CE1 -- "Defined in" --> B1["bits/ranges_util.h"]
        CE2 -- "Defined in" --> B2["std/ranges"]
        CE3 -- "Defined in" --> B3["std/tuple"]
    end
```
Sources: [libstdc++-v3/include/bits/ranges_base.h:105-189](), [libstdc++-v3/include/std/ranges:107-117](), [libstdc++-v3/include/std/ranges:69-77](), [libstdc++-v3/include/std/tuple:54-55]()

## Algorithms and Iterators

### Iterator Infrastructure
GCC implements the C++20 iterator concepts, distinguishing between `input_iterator`, `forward_iterator`, `bidirectional_iterator`, and `random_access_iterator` [libstdc++-v3/include/bits/ranges_base.h:194-211](). The `__normal_iterator` wrapper is used extensively in `std::vector` and `std::inplace_vector` to provide a standard-compliant iterator interface over raw pointers [libstdc++-v3/include/std/inplace_vector:72-75]().

### Regular Expressions (regex)
The `std::regex` library provides functionality for pattern matching with regular expressions. The core matching logic is handled by the `_Executor` class template [libstdc++-v3/include/bits/regex_executor.h:57-58]().

The `_Executor` operates in two primary modes:
*   **DFS (Depth-First Search) mode**: This mode applies a backtracking algorithm on the NFA (Nondeterministic Finite Automaton) and input string. It explores all possible state transitions recursively [libstdc++-v3/include/bits/regex_executor.tcc:140-160]().
*   **BFS (Breadth-First Search) mode**: This mode is an alternative to DFS, typically used when backreferences are not present, potentially offering better performance for certain patterns [libstdc++-v3/include/bits/regex_executor.h:65-66]().

The `_M_search()` method in `_Executor` attempts to find a match within the input sequence. It can perform a search from the current position (`_M_search_from_first()`) and, if `match_continuous` is not set, will advance the starting position and retry [libstdc++-v3/include/bits/regex_executor.tcc:41-53]().

The `__regex_algo_impl` function in `bits/regex.tcc` acts as a dispatcher for `regex_match` and `regex_search`, determining whether to use DFS or BFS based on the regex flags and the presence of backreferences [libstdc++-v3/include/bits/regex.tcc:45-71]().

### SIMD Vectors
For data-parallel algorithms, `libstdc++` provides a `simd` implementation. The `basic_vec` class template is the core abstraction, supporting arithmetic operators through SIMD intrinsics or GCC's vector extensions [libstdc++-v3/include/experimental/bits/simd.h:51-73]().

**SIMD Vector Hierarchy**
*   `_VecBase`: Provides the iterator interface and basic operator overloading [libstdc++-v3/include/experimental/bits/simd.h:76-241]().
*   `basic_vec`: The primary user-facing SIMD type, specialized for different ABI tags [libstdc++-v3/include/experimental/bits/simd.h:250-255]().

### Comparison Categories
The library provides three-way comparison support via `partial_ordering`, `weak_ordering`, and `strong_ordering` classes in `<compare>` [libstdc++-v3/libsupc++/compare:58-230](). These are used by containers and algorithms to implement `operator<=>`.

| Type | Characteristics | Code Reference |
| :--- | :--- | :--- |
| `partial_ordering` | Supports `unordered` (e.g., NaN in floats) | [libstdc++-v3/libsupc++/compare:83-112]() |
| `weak_ordering` | Supports equivalence without equality | [libstdc++-v3/libsupc++/compare:187-204]() |
| `strong_ordering` | Total ordering where equivalence implies equality | [libstdc++-v3/libsupc++/compare:42-45]() |

Sources: [libstdc++-v3/include/bits/regex.tcc:45-71](), [libstdc++-v3/include/bits/regex_executor.h:57-58](), [libstdc++-v3/include/bits/regex_executor.h:65-66](), [libstdc++-v3/include/bits/regex_executor.tcc:140-160](), [libstdc++-v3/include/bits/regex_executor.tcc:41-53](), [libstdc++-v3/include/std/inplace_vector:72-75](), [libstdc++-v3/include/bits/ranges_base.h:194-211](), [libstdc++-v3/include/experimental/bits/simd.h:250-255](), [libstdc++-v3/include/experimental/bits/simd.h:51-73](), [libstdc++-v3/include/experimental/bits/simd.h:76-241](), [libstdc++-v3/libsupc++/compare:42-45](), [libstdc++-v3/libsupc++/compare:58-230](), [libstdc++-v3/libsupc++/compare:83-112](), [libstdc++-v3/libsupc++/compare:187-204]()

---

