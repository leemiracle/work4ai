<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Utilities, Concurrency, and Modern C++ Features · fetched 2026-11-17 -->

# Utilities, Concurrency, and Modern C++ Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/testsuite/g++.dg/cpp26/constexpr-eh3.C](gcc/testsuite/g++.dg/cpp26/constexpr-eh3.C)
- [gcc/testsuite/g++.dg/cpp26/constexpr-eh8.C](gcc/testsuite/g++.dg/cpp26/constexpr-eh8.C)
- [gcc/testsuite/g++.dg/warn/Wuninitialized-36.C](gcc/testsuite/g++.dg/warn/Wuninitialized-36.C)
- [libstdc++-v3/acinclude.m4](libstdc++-v3/acinclude.m4)
- [libstdc++-v3/config.h.in](libstdc++-v3/config.h.in)
- [libstdc++-v3/config/abi/post/powerpc64le-linux-gnu/baseline_symbols.txt](libstdc++-v3/config/abi/post/powerpc64le-linux-gnu/baseline_symbols.txt)
- [libstdc++-v3/config/abi/post/x86_64-linux-gnu/baseline_symbols.txt](libstdc++-v3/config/abi/post/x86_64-linux-gnu/baseline_symbols.txt)
- [libstdc++-v3/config/os/mingw32-w64/os_defines.h](libstdc++-v3/config/os/mingw32-w64/os_defines.h)
- [libstdc++-v3/config/os/picolibc/ctype_base.h](libstdc++-v3/config/os/picolibc/ctype_base.h)
- [libstdc++-v3/config/os/picolibc/ctype_configure_char.cc](libstdc++-v3/config/os/picolibc/ctype_configure_char.cc)
- [libstdc++-v3/config/os/picolibc/ctype_inline.h](libstdc++-v3/config/os/picolibc/ctype_inline.h)
- [libstdc++-v3/config/os/picolibc/os_defines.h](libstdc++-v3/config/os/picolibc/os_defines.h)
- [libstdc++-v3/configure](libstdc++-v3/configure)
- [libstdc++-v3/configure.ac](libstdc++-v3/configure.ac)
- [libstdc++-v3/crossconfig.m4](libstdc++-v3/crossconfig.m4)
- [libstdc++-v3/doc/html/index.html](libstdc++-v3/doc/html/index.html)
- [libstdc++-v3/doc/html/manual/extensions.html](libstdc++-v3/doc/html/manual/extensions.html)
- [libstdc++-v3/doc/html/manual/index.html](libstdc++-v3/doc/html/manual/index.html)
- [libstdc++-v3/doc/html/manual/policy_based_data_structures_test.html](libstdc++-v3/doc/html/manual/policy_based_data_structures_test.html)
- [libstdc++-v3/doc/html/manual/policy_data_structures.html](libstdc++-v3/doc/html/manual/policy_data_structures.html)
- [libstdc++-v3/doc/html/manual/policy_data_structures_design.html](libstdc++-v3/doc/html/manual/policy_data_structures_design.html)
- [libstdc++-v3/doc/html/manual/policy_data_structures_using.html](libstdc++-v3/doc/html/manual/policy_data_structures_using.html)
- [libstdc++-v3/doc/html/manual/using.html](libstdc++-v3/doc/html/manual/using.html)
- [libstdc++-v3/doc/html/manual/using_headers.html](libstdc++-v3/doc/html/manual/using_headers.html)
- [libstdc++-v3/doc/html/manual/using_macros.html](libstdc++-v3/doc/html/manual/using_macros.html)
- [libstdc++-v3/doc/xml/manual/policy_data_structures.xml](libstdc++-v3/doc/xml/manual/policy_data_structures.xml)
- [libstdc++-v3/doc/xml/manual/test_policy_data_structures.xml](libstdc++-v3/doc/xml/manual/test_policy_data_structures.xml)
- [libstdc++-v3/doc/xml/manual/using.xml](libstdc++-v3/doc/xml/manual/using.xml)
- [libstdc++-v3/include/Makefile.am](libstdc++-v3/include/Makefile.am)
- [libstdc++-v3/include/Makefile.in](libstdc++-v3/include/Makefile.in)
- [libstdc++-v3/include/bits/atomic_timed_wait.h](libstdc++-v3/include/bits/atomic_timed_wait.h)
- [libstdc++-v3/include/bits/atomic_wait.h](libstdc++-v3/include/bits/atomic_wait.h)
- [libstdc++-v3/include/bits/c++config](libstdc++-v3/include/bits/c++config)
- [libstdc++-v3/include/bits/chrono.h](libstdc++-v3/include/bits/chrono.h)
- [libstdc++-v3/include/bits/chrono_io.h](libstdc++-v3/include/bits/chrono_io.h)
- [libstdc++-v3/include/bits/inplace_tags.h](libstdc++-v3/include/bits/inplace_tags.h)
- [libstdc++-v3/include/bits/new_except.h](libstdc++-v3/include/bits/new_except.h)
- [libstdc++-v3/include/bits/optional_ref.h](libstdc++-v3/include/bits/optional_ref.h)
- [libstdc++-v3/include/bits/ostream_print.h](libstdc++-v3/include/bits/ostream_print.h)
- [libstdc++-v3/include/bits/print.h](libstdc++-v3/include/bits/print.h)
- [libstdc++-v3/include/bits/quoted_string.h](libstdc++-v3/include/bits/quoted_string.h)
- [libstdc++-v3/include/bits/random.h](libstdc++-v3/include/bits/random.h)
- [libstdc++-v3/include/bits/random.tcc](libstdc++-v3/include/bits/random.tcc)
- [libstdc++-v3/include/bits/ranges_algo.h](libstdc++-v3/include/bits/ranges_algo.h)
- [libstdc++-v3/include/bits/std_mutex.h](libstdc++-v3/include/bits/std_mutex.h)
- [libstdc++-v3/include/bits/stdexcept_except.h](libstdc++-v3/include/bits/stdexcept_except.h)
- [libstdc++-v3/include/bits/streambuf_iterator.h](libstdc++-v3/include/bits/streambuf_iterator.h)
- [libstdc++-v3/include/bits/this_thread_sleep.h](libstdc++-v3/include/bits/this_thread_sleep.h)
- [libstdc++-v3/include/bits/uniform_int_dist.h](libstdc++-v3/include/bits/uniform_int_dist.h)
- [libstdc++-v3/include/ext/pb_ds/tree_policy.hpp](libstdc++-v3/include/ext/pb_ds/tree_policy.hpp)
- [libstdc++-v3/include/ext/pb_ds/trie_policy.hpp](libstdc++-v3/include/ext/pb_ds/trie_policy.hpp)
- [libstdc++-v3/include/std/array](libstdc++-v3/include/std/array)
- [libstdc++-v3/include/std/chrono](libstdc++-v3/include/std/chrono)
- [libstdc++-v3/include/std/condition_variable](libstdc++-v3/include/std/condition_variable)
- [libstdc++-v3/include/std/expected](libstdc++-v3/include/std/expected)
- [libstdc++-v3/include/std/format](libstdc++-v3/include/std/format)
- [libstdc++-v3/include/std/forward_list](libstdc++-v3/include/std/forward_list)
- [libstdc++-v3/include/std/list](libstdc++-v3/include/std/list)
- [libstdc++-v3/include/std/mutex](libstdc++-v3/include/std/mutex)
- [libstdc++-v3/include/std/optional](libstdc++-v3/include/std/optional)
- [libstdc++-v3/include/std/ostream](libstdc++-v3/include/std/ostream)
- [libstdc++-v3/include/std/print](libstdc++-v3/include/std/print)
- [libstdc++-v3/include/std/shared_mutex](libstdc++-v3/include/std/shared_mutex)
- [libstdc++-v3/include/std/stacktrace](libstdc++-v3/include/std/stacktrace)
- [libstdc++-v3/include/std/streambuf](libstdc++-v3/include/std/streambuf)
- [libstdc++-v3/include/std/string_view](libstdc++-v3/include/std/string_view)
- [libstdc++-v3/include/std/thread](libstdc++-v3/include/std/thread)
- [libstdc++-v3/libsupc++/exception.h](libstdc++-v3/libsupc++/exception.h)
- [libstdc++-v3/libsupc++/exception_ptr.h](libstdc++-v3/libsupc++/exception_ptr.h)
- [libstdc++-v3/libsupc++/nested_exception.h](libstdc++-v3/libsupc++/nested_exception.h)
- [libstdc++-v3/libsupc++/typeinfo](libstdc++-v3/libsupc++/typeinfo)
- [libstdc++-v3/linkage.m4](libstdc++-v3/linkage.m4)
- [libstdc++-v3/src/c++11/mutex.cc](libstdc++-v3/src/c++11/mutex.cc)
- [libstdc++-v3/src/c++11/thread.cc](libstdc++-v3/src/c++11/thread.cc)
- [libstdc++-v3/src/c++20/atomic.cc](libstdc++-v3/src/c++20/atomic.cc)
- [libstdc++-v3/src/c++20/tzdata.zi](libstdc++-v3/src/c++20/tzdata.zi)
- [libstdc++-v3/src/c++20/tzdb.cc](libstdc++-v3/src/c++20/tzdb.cc)
- [libstdc++-v3/src/c++23/print.cc](libstdc++-v3/src/c++23/print.cc)
- [libstdc++-v3/src/experimental/Makefile.in](libstdc++-v3/src/experimental/Makefile.in)
- [libstdc++-v3/testsuite/18_support/exception_ptr/exception_ptr_cast.cc](libstdc++-v3/testsuite/18_support/exception_ptr/exception_ptr_cast.cc)
- [libstdc++-v3/testsuite/20_util/allocator_traits/members/allocate_hint.cc](libstdc++-v3/testsuite/20_util/allocator_traits/members/allocate_hint.cc)
- [libstdc++-v3/testsuite/20_util/allocator_traits/members/allocate_hint_nonpod.cc](libstdc++-v3/testsuite/20_util/allocator_traits/members/allocate_hint_nonpod.cc)
- [libstdc++-v3/testsuite/20_util/duration/114244.cc](libstdc++-v3/testsuite/20_util/duration/114244.cc)
- [libstdc++-v3/testsuite/20_util/duration/io.cc](libstdc++-v3/testsuite/20_util/duration/io.cc)
- [libstdc++-v3/testsuite/20_util/duration/requirements/typedefs_neg4.cc](libstdc++-v3/testsuite/20_util/duration/requirements/typedefs_neg4.cc)
- [libstdc++-v3/testsuite/20_util/expected/119197.cc](libstdc++-v3/testsuite/20_util/expected/119197.cc)
- [libstdc++-v3/testsuite/20_util/expected/equality.cc](libstdc++-v3/testsuite/20_util/expected/equality.cc)
- [libstdc++-v3/testsuite/20_util/expected/lwg4366.cc](libstdc++-v3/testsuite/20_util/expected/lwg4366.cc)
- [libstdc++-v3/testsuite/20_util/expected/requirements.cc](libstdc++-v3/testsuite/20_util/expected/requirements.cc)
- [libstdc++-v3/testsuite/20_util/optional/constexpr/124910.cc](libstdc++-v3/testsuite/20_util/optional/constexpr/124910.cc)
- [libstdc++-v3/testsuite/20_util/optional/range.cc](libstdc++-v3/testsuite/20_util/optional/range.cc)
- [libstdc++-v3/testsuite/20_util/optional/relops/lwg4370.cc](libstdc++-v3/testsuite/20_util/optional/relops/lwg4370.cc)
- [libstdc++-v3/testsuite/21_strings/basic_string_view/operations/subview/char.cc](libstdc++-v3/testsuite/21_strings/basic_string_view/operations/subview/char.cc)
- [libstdc++-v3/testsuite/21_strings/basic_string_view/operations/subview/wchar_t.cc](libstdc++-v3/testsuite/21_strings/basic_string_view/operations/subview/wchar_t.cc)
- [libstdc++-v3/testsuite/23_containers/vector/bool/format.cc](libstdc++-v3/testsuite/23_containers/vector/bool/format.cc)
- [libstdc++-v3/testsuite/24_iterators/istreambuf_iterator/105580.cc](libstdc++-v3/testsuite/24_iterators/istreambuf_iterator/105580.cc)
- [libstdc++-v3/testsuite/24_iterators/istreambuf_iterator/2.cc](libstdc++-v3/testsuite/24_iterators/istreambuf_iterator/2.cc)
- [libstdc++-v3/testsuite/25_algorithms/replace/lwg4444.cc](libstdc++-v3/testsuite/25_algorithms/replace/lwg4444.cc)
- [libstdc++-v3/testsuite/25_algorithms/replace_if/lwg4444.cc](libstdc++-v3/testsuite/25_algorithms/replace_if/lwg4444.cc)
- [libstdc++-v3/testsuite/25_algorithms/sample/121919.cc](libstdc++-v3/testsuite/25_algorithms/sample/121919.cc)
- [libstdc++-v3/testsuite/25_algorithms/shuffle/121919.cc](libstdc++-v3/testsuite/25_algorithms/shuffle/121919.cc)
- [libstdc++-v3/testsuite/25_algorithms/stable_sort/123180.cc](libstdc++-v3/testsuite/25_algorithms/stable_sort/123180.cc)
- [libstdc++-v3/testsuite/26_numerics/random/distribution_param.cc](libstdc++-v3/testsuite/26_numerics/random/distribution_param.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/cons/input_type_fallback_neg.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/cons/input_type_fallback_neg.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors_exact.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors_exact.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors_fallback.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_constant_distribution/operators/accessors_fallback.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/input_type_fallback_neg.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/input_type_fallback_neg.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/pr125548.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/pr125548.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/pr125548_fallback.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/cons/pr125548_fallback.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors_exact.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors_exact.cc)
- [libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors_fallback.cc](libstdc++-v3/testsuite/26_numerics/random/piecewise_linear_distribution/operators/accessors_fallback.cc)
- [libstdc++-v3/testsuite/26_numerics/random/pr60037-neg.cc](libstdc++-v3/testsuite/26_numerics/random/pr60037-neg.cc)
- [libstdc++-v3/testsuite/26_numerics/random/uniform_int_distribution/operators/pr118665.cc](libstdc++-v3/testsuite/26_numerics/random/uniform_int_distribution/operators/pr118665.cc)
- [libstdc++-v3/testsuite/26_numerics/random/uniform_int_distribution/operators/values.cc](libstdc++-v3/testsuite/26_numerics/random/uniform_int_distribution/operators/values.cc)
- [libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/64351.cc](libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/64351.cc)
- [libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon.cc](libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon.cc)
- [libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon_eng.cc](libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon_eng.cc)
- [libstdc++-v3/testsuite/27_io/print/1.cc](libstdc++-v3/testsuite/27_io/print/1.cc)
- [libstdc++-v3/testsuite/30_threads/shared_timed_mutex/try_lock_until/116586.cc](libstdc++-v3/testsuite/30_threads/shared_timed_mutex/try_lock_until/116586.cc)
- [libstdc++-v3/testsuite/30_threads/this_thread/113327.cc](libstdc++-v3/testsuite/30_threads/this_thread/113327.cc)
- [libstdc++-v3/testsuite/30_threads/thread/id/output.cc](libstdc++-v3/testsuite/30_threads/thread/id/output.cc)
- [libstdc++-v3/testsuite/performance/25_algorithms/for_each.cc](libstdc++-v3/testsuite/performance/25_algorithms/for_each.cc)
- [libstdc++-v3/testsuite/std/format/arguments/args_neg.cc](libstdc++-v3/testsuite/std/format/arguments/args_neg.cc)
- [libstdc++-v3/testsuite/std/format/constexpr.cc](libstdc++-v3/testsuite/std/format/constexpr.cc)
- [libstdc++-v3/testsuite/std/format/debug.cc](libstdc++-v3/testsuite/std/format/debug.cc)
- [libstdc++-v3/testsuite/std/format/debug_nonunicode_neg.cc](libstdc++-v3/testsuite/std/format/debug_nonunicode_neg.cc)
- [libstdc++-v3/testsuite/std/format/dynamic_format.cc](libstdc++-v3/testsuite/std/format/dynamic_format.cc)
- [libstdc++-v3/testsuite/std/format/functions/format.cc](libstdc++-v3/testsuite/std/format/functions/format.cc)
- [libstdc++-v3/testsuite/std/format/functions/format_to.cc](libstdc++-v3/testsuite/std/format/functions/format_to.cc)
- [libstdc++-v3/testsuite/std/format/functions/size.cc](libstdc++-v3/testsuite/std/format/functions/size.cc)
- [libstdc++-v3/testsuite/std/format/ranges/format_kind.cc](libstdc++-v3/testsuite/std/format/ranges/format_kind.cc)
- [libstdc++-v3/testsuite/std/time/clock/utc/leap_second_info-2.cc](libstdc++-v3/testsuite/std/time/clock/utc/leap_second_info-2.cc)
- [libstdc++-v3/testsuite/std/time/format/empty_spec.cc](libstdc++-v3/testsuite/std/time/format/empty_spec.cc)
- [libstdc++-v3/testsuite/std/time/hash.cc](libstdc++-v3/testsuite/std/time/hash.cc)
- [libstdc++-v3/testsuite/std/time/parse/114279.cc](libstdc++-v3/testsuite/std/time/parse/114279.cc)
- [libstdc++-v3/testsuite/std/time/parse/125369.cc](libstdc++-v3/testsuite/std/time/parse/125369.cc)
- [libstdc++-v3/testsuite/std/time/parse/126364.cc](libstdc++-v3/testsuite/std/time/parse/126364.cc)
- [libstdc++-v3/testsuite/std/time/parse/126543.cc](libstdc++-v3/testsuite/std/time/parse/126543.cc)
- [libstdc++-v3/testsuite/std/time/parse/parse.cc](libstdc++-v3/testsuite/std/time/parse/parse.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/116110.cc](libstdc++-v3/testsuite/std/time/time_zone/116110.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/124513.cc](libstdc++-v3/testsuite/std/time/time_zone/124513.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/get_info_sys.cc](libstdc++-v3/testsuite/std/time/time_zone/get_info_sys.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/pr116110_named.cc](libstdc++-v3/testsuite/std/time/time_zone/pr116110_named.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/until_day_on.cc](libstdc++-v3/testsuite/std/time/time_zone/until_day_on.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/wall_cascade.cc](libstdc++-v3/testsuite/std/time/time_zone/wall_cascade.cc)
- [libstdc++-v3/testsuite/std/time/time_zone/zone_merge.cc](libstdc++-v3/testsuite/std/time/time_zone/zone_merge.cc)
- [libstdc++-v3/testsuite/std/time/tzdb/name_matching.cc](libstdc++-v3/testsuite/std/time/tzdb/name_matching.cc)
- [libstdc++-v3/testsuite/std/time/zoned_time/1.cc](libstdc++-v3/testsuite/std/time/zoned_time/1.cc)
- [libstdc++-v3/testsuite/util/testsuite_abi.cc](libstdc++-v3/testsuite/util/testsuite_abi.cc)

</details>



This page provides a technical overview of the utility types, concurrency primitives, and modern C++ features implemented within `libstdc++-v3`. It covers the internal mechanisms for type-erased sinks in formatting, the implementation of atomic wait/notify operations, the management of time zone databases in `chrono`, and the architecture of random number engines.

## 1. Utility Types and Smart Pointers

### 1.1. Optional and Expected
The `std::optional` implementation relies on `_Optional_payload_base` to manage the lifecycle of the contained value [libstdc++-v3/include/std/optional:112-114](). It uses a internal union `_Storage` to handle memory without necessarily constructing the object [libstdc++-v3/include/std/optional:204-206](). For C++26, range support is integrated via `__glibcxx_want_optional_range_support` [libstdc++-v3/include/std/optional:39-43]().

The `std::expected` class template, defined in `<expected>`, provides a type that represents either a value or an error. It is designed to be a monadic type for error handling.

**Sources:**
- `libstdc++-v3/include/std/optional`
- `libstdc++-v3/include/std/expected`

### 1.2. Shared Pointers
`std::shared_ptr` is built upon `_Sp_counted_base`, which manages the reference counts (`_M_use_count` and `_M_weak_count`) [libstdc++-v3/include/bits/shared_ptr_base.h:124-130](). The library supports different lock policies: `_S_single` (no locking), `_S_mutex`, and `_S_atomic` (using lock-free builtins) [libstdc++-v3/include/bits/shared_ptr_base.h:97-101]().

**Sources:**
- `libstdc++-v3/include/bits/shared_ptr_base.h`

## 2. Concurrency and Atomics

### 2.1. Atomic Wait and Notify
C++20 atomic wait/notify features are implemented by abstraction layers that interface with platform-specific primitives like Linux Futexes [libstdc++-v3/src/c++20/atomic.cc:116-120](). The `__platform_wait` and `__platform_notify` functions are defined based on the availability of platform-specific mechanisms such as `SYS_futex` on Linux or `__ulock_wait`/`__ulock_wake` on Darwin [libstdc++-v3/src/c++20/atomic.cc:127-145](). The `__platform_wait_t` type and `__platform_wait_alignment` constant are defined to match the underlying platform's requirements for atomic operations [libstdc++-v3/include/bits/atomic_wait.h:63-65]().

**Entity Association: Atomic Wait Infrastructure**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WAIT["Wait on Address"]
        NOTIFY["Wake Threads"]
        PLATFORM["Platform Specifics"]
    end

    subgraph "Code Entity Space"
        AW["std::atomic::wait"] --> PW["__detail::__platform_wait"]
        AN["std::atomic::notify_one/all"] --> PN["__detail::__platform_notify"]
        PW -- "Linux" --> FUTEX_WAIT["syscall(SYS_futex, FUTEX_WAIT_BITSET_PRIVATE)"]
        PW -- "Darwin" --> ULOCK_WAIT["__ulock_wait"]
        PN -- "Linux" --> FUTEX_WAKE["syscall(SYS_futex, FUTEX_WAKE_PRIVATE)"]
        PN -- "Darwin" --> ULOCK_WAKE["__ulock_wake"]
    end

    WAIT -.-> AW
    NOTIFY -.-> AN
    PLATFORM -.-> FUTEX_WAIT
    PLATFORM -.-> ULOCK_WAIT
```
*Sources: [libstdc++-v3/src/c++20/atomic.cc:121-164](), [libstdc++-v3/include/bits/atomic_wait.h:63-129]()*

### 2.2. Memory Ordering
The library defines `memory_order` as a scoped enum in C++20, mapping to internal compiler builtins like `__atomic_thread_fence` [libstdc++-v3/include/bits/atomic_base.h:65-80](), [libstdc++-v3/include/bits/atomic_base.h:150-152]().

**Sources:**
- `libstdc++-v3/src/c++20/atomic.cc`
- `libstdc++-v3/include/bits/atomic_base.h`
- `libstdc++-v3/include/bits/atomic_wait.h`

## 3. Formatting Library (`std::format`)

The `std::format` implementation uses a type-erased "Sink" architecture to support writing to various output targets (strings, iterators, etc.) without template bloat [libstdc++-v3/include/std/format:108-112]().

### 3.1. Formatting Architecture
- **`_Sink`**: The base class for type-erased character buffers [libstdc++-v3/include/std/format:109]().
- **`basic_format_arg`**: Represents a single argument to be formatted, using a variant-like internal storage [libstdc++-v3/include/std/format:164-165]().
- **`basic_format_string`**: Provides compile-time checking of format strings using `consteval` constructors [libstdc++-v3/include/std/format:171-178](). The `_GLIBCXX_CONSTEXPR_FORMAT` macro is used to conditionally enable `constexpr` for formatting features depending on the C++ standard version [libstdc++-v3/include/std/format:67-71]().

**Data Flow: Formatting Process**
```mermaid
graph LR
    STR["basic_format_string<_CharT, _Args...>"] --> PARSE["__format::_Dynamic_format_string<_CharT>"]
    ARGS["basic_format_args<_Context>"] --> CTX["basic_format_context<_Sink_iter<_CharT>, _CharT>"]
    CTX --> SINK_ITER["__format::_Sink_iter<_CharT>"]
    SINK_ITER --> SINK["__format::_Sink<_CharT>"]
    SINK --> OUT["Output (e.g., std::string, std::ostream_iterator)"]
```
*Sources: [libstdc++-v3/include/std/format:82-192](), [libstdc++-v3/include/std/format:128-130](), [libstdc++-v3/include/std/format:109-110]()*

**Sources:**
- `libstdc++-v3/include/std/format`
- `libstdc++-v3/include/bits/print.h`

## 4. Chrono and Time Zones

The `chrono` subsystem extends standard time utilities to include `utc_clock`, `tai_clock`, and `gps_clock` [libstdc++-v3/include/std/chrono:100-102]().

### 4.1. Time Zone Database (`tzdb`)
The `tzdb` implementation manages a singly-linked list of `_Node` objects [libstdc++-v3/src/c++20/tzdb.cc:153-156](). Each `_Node` contains a `tzdb` and a `vector<Rule>` [libstdc++-v3/src/c++20/tzdb.cc:157-159](). It uses atomic pointers (`_S_head_cache`) for lock-free access to the head of the database list when supported by the hardware [libstdc++-v3/src/c++20/tzdb.cc:178-185](). The `tzdb_list` singleton `_S_the_list` provides access to the linked list [libstdc++-v3/src/c++20/tzdb.cc:166](). The `zoneinfo_dir_override` function allows overriding the default zoneinfo directory [libstdc++-v3/src/c++20/tzdb.cc:93-105](). If `TZDB_DISABLED` is defined, support for loading tzdata is disabled, and `__throw_disabled` is called [libstdc++-v3/src/c++20/tzdb.cc:110-115]().

### 4.2. Duration Formatting
Durations are formatted using `__units_suffix`, which provides compile-time widening of strings (e.g., "ns", "us", "s") to the appropriate character type (`char` or `wchar_t`) [libstdc++-v3/include/bits/chrono_io.h:62-103](). The `operator<<` for `duration` uses `std::format_to` internally for custom period formatting [libstdc++-v3/include/bits/chrono_io.h:111-117](). The `local_time_format` function creates an object to associate timezone information with a `local_time` [libstdc++-v3/include/bits/chrono_io.h:177-181]().

**Sources:**
- `libstdc++-v3/include/std/chrono`
- `libstdc++-v3/src/c++20/tzdb.cc`
- `libstdc++-v3/include/bits/chrono_io.h`

## 5. Random Number Generation

The `<random>` implementation provides engines and distributions.

### 5.1. Random Engines
- **`linear_congruential_engine`**: Implements $x = (ax + c) \pmod m$. It uses Schrage's algorithm in `__calc` to prevent integer overflow during intermediate calculations [libstdc++-v3/include/bits/random.tcc:49-67](). The `seed` method initializes the engine, ensuring the ring identity is not a member of the convergence set [libstdc++-v3/include/bits/random.tcc:116-126]().
- **`mersenne_twister_engine`**: Manages a large state array of size `__n` [libstdc++-v3/include/bits/random.tcc:192-208]().
- **`__rand_uint128`**: A helper struct that emulates 128-bit integers for platforms lacking native support, required for certain engine calculations [libstdc++-v3/include/bits/random.h:82-110](). This struct provides arithmetic operators (`+=`, `-=`, `*=`, `/=`) for 128-bit unsigned integers [libstdc++-v3/include/bits/random.h:127-224]().

### 5.2. `generate_canonical`
The `generate_canonical` function template converts the output of an integral uniform random number generator to a floating-point result in the range [0, 1) [libstdc++-v3/include/bits/random.h:63-66](). The implementation includes specific tests to verify its behavior, especially concerning edge cases like generating exactly 1.0, which should be avoided [libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon.cc:47]().

**Sources:**
- `libstdc++-v3/include/bits/random.h`
- `libstdc++-v3/include/bits/random.tcc`
- `libstdc++-v3/testsuite/26_numerics/random/uniform_real_distribution/operators/gencanon.cc`

---

