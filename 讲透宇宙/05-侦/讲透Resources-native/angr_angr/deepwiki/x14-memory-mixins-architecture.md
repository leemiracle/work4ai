<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Memory Mixins Architecture · fetched 2026-11-16 -->

# Memory Mixins Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/reaching_definitions/__init__.py](angr/analyses/reaching_definitions/__init__.py)
- [angr/state_plugins/sim_action.py](angr/state_plugins/sim_action.py)
- [angr/state_plugins/sim_action_object.py](angr/state_plugins/sim_action_object.py)
- [angr/state_plugins/sim_event.py](angr/state_plugins/sim_event.py)
- [angr/state_plugins/trace_additions.py](angr/state_plugins/trace_additions.py)
- [angr/state_plugins/uc_manager.py](angr/state_plugins/uc_manager.py)
- [angr/storage/memory_mixins/__init__.py](angr/storage/memory_mixins/__init__.py)
- [angr/storage/memory_mixins/actions_mixin.py](angr/storage/memory_mixins/actions_mixin.py)
- [angr/storage/memory_mixins/address_concretization_mixin.py](angr/storage/memory_mixins/address_concretization_mixin.py)
- [angr/storage/memory_mixins/conditional_store_mixin.py](angr/storage/memory_mixins/conditional_store_mixin.py)
- [angr/storage/memory_mixins/convenient_mappings_mixin.py](angr/storage/memory_mixins/convenient_mappings_mixin.py)
- [angr/storage/memory_mixins/default_filler_mixin.py](angr/storage/memory_mixins/default_filler_mixin.py)
- [angr/storage/memory_mixins/memory_mixin.py](angr/storage/memory_mixins/memory_mixin.py)
- [angr/storage/memory_mixins/multi_value_merger_mixin.py](angr/storage/memory_mixins/multi_value_merger_mixin.py)
- [angr/storage/memory_mixins/name_resolution_mixin.py](angr/storage/memory_mixins/name_resolution_mixin.py)
- [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py](angr/storage/memory_mixins/paged_memory/page_backer_mixins.py)
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py](angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py)
- [angr/storage/memory_mixins/paged_memory/pages/cooperation.py](angr/storage/memory_mixins/paged_memory/pages/cooperation.py)
- [angr/storage/memory_mixins/paged_memory/pages/list_page.py](angr/storage/memory_mixins/paged_memory/pages/list_page.py)
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py](angr/storage/memory_mixins/paged_memory/pages/multi_values.py)
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py](angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py)
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py](angr/storage/memory_mixins/paged_memory/pages/ultra_page.py)
- [angr/storage/memory_mixins/regioned_memory/__init__.py](angr/storage/memory_mixins/regioned_memory/__init__.py)
- [angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py](angr/storage/memory_mixins/regioned_memory/abstract_address_descriptor.py)
- [angr/storage/memory_mixins/regioned_memory/region_meta_mixin.py](angr/storage/memory_mixins/regioned_memory/region_meta_mixin.py)
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py](angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py)
- [angr/storage/memory_mixins/regioned_memory/static_find_mixin.py](angr/storage/memory_mixins/regioned_memory/static_find_mixin.py)
- [angr/storage/memory_mixins/simplification_mixin.py](angr/storage/memory_mixins/simplification_mixin.py)
- [angr/storage/memory_mixins/size_resolution_mixin.py](angr/storage/memory_mixins/size_resolution_mixin.py)
- [angr/storage/memory_mixins/smart_find_mixin.py](angr/storage/memory_mixins/smart_find_mixin.py)
- [angr/storage/memory_mixins/underconstrained_mixin.py](angr/storage/memory_mixins/underconstrained_mixin.py)
- [angr/storage/memory_mixins/unwrapper_mixin.py](angr/storage/memory_mixins/unwrapper_mixin.py)
- [angr/storage/memory_object.py](angr/storage/memory_object.py)
- [tests/analyses/decompiler/test_dead_assignment_removal.py](tests/analyses/decompiler/test_dead_assignment_removal.py)
- [tests/analyses/reaching_definitions/test_cmov_chain.py](tests/analyses/reaching_definitions/test_cmov_chain.py)
- [tests/analyses/reaching_definitions/test_rd_state.py](tests/analyses/reaching_definitions/test_rd_state.py)
- [tests/analyses/reaching_definitions/test_regressions.py](tests/analyses/reaching_definitions/test_regressions.py)
- [tests/storage/test_memory_find_6744.py](tests/storage/test_memory_find_6744.py)
- [tests/storage/test_multivalues.py](tests/storage/test_multivalues.py)

</details>



angr's memory model is built upon a flexible and composable stack of "memory mixins." These mixins allow for highly customizable memory behavior, adapting to various analysis needs, from precise symbolic execution to abstract static analysis. This page details the core components of this architecture, including paged memory, different page types, address concretization, regioned memory, find/filler mixins, and the `MultiValues` data structure.

## Memory Mixin Stack

The memory system in angr is implemented as a stack of mixins, where each mixin adds specific functionality or modifies the behavior of the layers below it. This design promotes modularity and reusability. The base class for all memory mixins is `MemoryMixin` [angr/storage/memory_mixins/memory_mixin.py]().

A typical memory configuration, such as `DefaultMemory`, inherits from a long list of mixins, each contributing to the overall memory behavior [angr/storage/memory_mixins/__init__.py:65-91](). The order of inheritance is significant, as mixins can override or extend methods from their predecessors.

### Diagram: Memory Mixin Stack Example (`DefaultMemory`)

```mermaid
graph TD
    subgraph "Memory Mixin Stack (DefaultMemory)"
        HexDumperMixin --> SmartFindMixin
        SmartFindMixin --> UnwrapperMixin
        UnwrapperMixin --> NameResolutionMixin
        NameResolutionMixin --> DataNormalizationMixin
        DataNormalizationMixin --> SimplificationMixin
        SimplificationMixin --> InspectMixin
        InspectMixin --> ActionsMixinHigh
        ActionsMixinHigh --> UnderconstrainedMixin
        UnderconstrainedMixin --> SizeConcretizationMixin
        SizeConcretizationMixin --> SizeNormalizationMixin
        SizeNormalizationMixin --> AddressConcretizationMixin
        AddressConcretizationMixin --> ActionsMixinLow
        ActionsMixinLow --> ConditionalMixin
        ConditionalMixin --> ConvenientMappingsMixin
        ConvenientMappingsMixin --> DirtyAddrsMixin
        DirtyAddinsMixin --> StackAllocationMixin
        StackAllocationMixin --> ClemoryBackerMixin
        ClemoryBackerMixin --> DictBackerMixin
        DictBackerMixin --> PrivilegedPagingMixin
        PrivilegedPagingMixin --> UltraPagesMixin
        UltraPagesMixin --> DefaultFillerMixin
        DefaultFillerMixin --> SymbolicMergerMixin
        SymbolicMergerMixin --> PagedMemoryMixin
    end
    PagedMemoryMixin -- Base --> DefaultMemory
```
Sources:
- [angr/storage/memory_mixins/__init__.py:65-91]()
- [angr/storage/memory_mixins/memory_mixin.py]()

## Paged Memory (`PagedMemoryMixin`)

At the foundation of many memory configurations is the `PagedMemoryMixin` [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:22-27](). This mixin implements a paged memory system, where the entire address space is divided into fixed-size pages. It dispatches read and write operations to individual page objects.

Key characteristics:
*   **Page Size**: Configurable via `page_size` [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:35]().
*   **Page Management**: Stores pages in a dictionary `_pages` mapping page numbers to page objects [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:40]().
*   **Page Initialization**: The `_get_page` method retrieves an existing page or initializes a new one using `_initialize_page` [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:66-83]().
*   **Permissions**: Supports default permissions and a permissions map for specific address ranges [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:38-39]().
*   **Copy-on-Write**: Pages are acquired uniquely (`acquire_unique`) when written to, ensuring that copies of the state do not share mutable page objects [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:81]().

The `load` and `store` methods handle splitting operations across page boundaries, ensuring that requests spanning multiple pages are correctly processed by iterating over the relevant pages [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:120-172]().

### Page Backers (`ClemoryBackerMixin`, `DictBackerMixin`)

`PagedMemoryMixin` can be extended with "backer" mixins that provide initial content for pages.
*   `ClemoryBackerMixin`: Initializes pages from a `cle.Loader` or `cle.Clemory` object, which represents the loaded binary's memory layout [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:33-46](). This is crucial for loading program code and data.
*   `DictBackerMixin`: Initializes pages from a simple Python dictionary, mapping addresses to byte values.

When `_initialize_page` is called, these backer mixins attempt to populate the new page with data from their respective sources before falling back to a default empty page if no backing data is found [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:53-67]().

Sources:
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:22-27]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:35]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:38-39]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:40]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:66-83]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:81]()
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:120-172]()
- [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:33-46]()
- [angr/storage/memory_mixins/paged_memory/page_backer_mixins.py:53-67]()

## Page Implementations

The `PagedMemoryMixin` is generic over the `PageType` it uses [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:31](). angr provides several concrete page implementations, each optimized for different use cases:

### `UltraPage`

`UltraPage` is the default and most common page type, used in `DefaultMemory` via `UltraPagesMixin` [angr/storage/memory_mixins/__init__.py:87](). It efficiently handles both concrete and symbolic data within a page.

Key features:
*   **`concrete_data`**: A `bytearray` for storing concrete byte values [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:33]().
*   **`symbolic_bitmap`**: A `SymbolicBitmap` tracks which bytes within the page are symbolic [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:34-35]().
*   **`symbolic_data`**: A `SortedDict` mapping offsets to `SimMemoryObject` instances for symbolic regions [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:38]().
*   **Load/Store**: `load` and `store` methods intelligently switch between concrete and symbolic data access based on the `symbolic_bitmap` [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:65-177]().

Sources:
- [angr/storage/memory_mixins/paged_memory/paged_memory_mixin.py:31]()
- [angr/storage/memory_mixins/__init__.py:87]()
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:33]()
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:34-35]()
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:38]()
- [angr/storage/memory_mixins/paged_memory/pages/ultra_page.py:65-177]()

### `ListPage`

`ListPage` is designed for scenarios where memory objects might be sparse or overlap, often used in static analysis. It stores `SimMemoryObject` instances in a `DynamicDictList` [angr/storage/memory_mixins/paged_memory/pages/list_page.py:24-26]().

Key features:
*   **`content`**: A `DynamicDictList` that maps byte offsets to `SimMemoryObject`s [angr/storage/memory_mixins/paged_memory/pages/list_page.py:24-26]().
*   **`sinkhole`**: A default `SimMemoryObject` that fills uninitialized regions [angr/storage/memory_mixins/paged_memory/pages/list_page.py:32]().
*   **Merge**: Its `merge` method handles combining memory objects from multiple states, often used in static analysis to compute a union of possible values [angr/storage/memory_mixins/paged_memory/pages/list_page.py:114-171]().

Sources:
- [angr/storage/memory_mixins/paged_memory/pages/list_page.py:24-26]()
- [angr/storage/memory_mixins/paged_memory/pages/list_page.py:32]()
- [angr/storage/memory_mixins/paged_memory/pages/list_page.py:114-171]()

### `MVListPage`

`MVListPage` extends `ListPage` to support multiple values at the same memory location, typically used in Value Set Analysis (VSA) or other abstract interpretation contexts. It stores sets of `SimMemoryObject`s [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:20-23]().

Key features:
*   **`content`**: A `DynamicDictList` where each entry can be a single `SimMemoryObject` or a `set` of `SimMemoryObject`s [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:34-36]().
*   **Load/Store**: `load` returns a list of tuples, where each tuple contains an address and a set of `SimMemoryObject`s [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:53-76](). `store` can accept a single `SimMemoryObject` or a set of them [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:108-127]().
*   **Merge**: Its `merge` method combines sets of memory objects, often involving widening or joining operations to handle abstract values [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:132-175]().

Sources:
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:20-23]()
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:34-36]()
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:53-76]()
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:108-127]()
- [angr/storage/memory_mixins/paged_memory/pages/mv_list_page.py:132-175]()

## Address Concretization (`AddressConcretizationMixin`)

The `AddressConcretizationMixin` is crucial for handling symbolic memory accesses. When a `load` or `store` operation is performed with a symbolic address, this mixin attempts to concretize the address into one or more concrete values.

Key features:
*   **Concretization Strategies**: It maintains lists of `read_strategies` and `write_strategies` [angr/storage/memory_mixins/address_concretization_mixin.py:47-48](). These strategies are objects that define how to resolve symbolic addresses (e.g., `SimConcretizationStrategyRange`, `SimConcretizationStrategyAny`, `SimConcretizationStrategyMax`).
*   **Default Strategies**: If not provided, default strategies are created based on `SimState` options [angr/storage/memory_mixins/address_concretization_mixin.py:90-139]().
*   **Conditional Operations**: For each concretized address, the operation (load/store) is performed conditionally, and the results are merged.

Sources:
- [angr/storage/memory_mixins/address_concretization_mixin.py:47-48]()
- [angr/storage/memory_mixins/address_concretization_mixin.py:90-139]()

## Regioned Memory (`RegionedMemoryMixin`)

`RegionedMemoryMixin` introduces the concept of memory regions, allowing for a more structured and abstract view of memory, particularly useful in static analysis. Instead of flat absolute addresses, it maps addresses to `(region ID, offset within region)` tuples.

Key features:
*   **Regions**: Stores a dictionary `_regions` mapping region IDs (strings) to `RegionedMemory` objects (which are themselves memory mixin stacks) [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:62]().
*   **Region Maps**: Uses `_stack_region_map` and `_generic_region_map` to translate absolute addresses to regioned addresses [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:67-70]().
*   **`_normalize_address`**: This internal method converts an absolute address (which can be symbolic) into an `AbstractAddressDescriptor`, which represents a set of possible regioned addresses [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:105]().
*   **`_concretize_address_descriptor`**: Iterates through the possible regioned addresses from the descriptor and performs the actual load/store operations on the specific region's memory [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:113-114]().
*   **Limits**: `_write_targets_limit` and `_read_targets_limit` prevent excessive concretization for highly symbolic addresses, falling back to unconstrained values if limits are exceeded [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:107-110]().

### Diagram: Regioned Memory Data Flow

```mermaid
graph TD
    A[Absolute Address (Symbolic or Concrete)] --> B{_normalize_address}
    B --> C[AbstractAddressDescriptor]
    C --> D{_concretize_address_descriptor}
    D -- Iterates --> E[AddressWrapper (Region ID, Offset, Function Address)]
    E --> F{_region_load / _region_store}
    F -- Accesses --> G[Specific Region's Memory (e.g., Stack, Heap)]
    G -- Returns/Accepts --> H[Data]
```
Sources:
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:62]()
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:67-70]()
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:105]()
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:107-110]()
- [angr/storage/memory_mixins/regioned_memory/regioned_memory_mixin.py:113-114]()

## Find and Filler Mixins

### Find Mixins (`SmartFindMixin`, `StaticFindMixin`)

These mixins provide functionality to search for specific byte sequences in memory.
*   `SmartFindMixin`: Implements a general `find` method that can search for concrete or symbolic data, handling symbolic addresses and data efficiently [angr/storage/memory_mixins/smart_find_mixin.py:13-82](). It uses `_find_iter_items` to iterate through memory chunks and `_find_compare` to compare elements [angr/storage/memory_mixins/smart_find_mixin.py:44-47]().
*   `StaticFindMixin`: A specialized find mixin for static analysis contexts, often used with regioned memory [angr/storage/memory_mixins/regioned_memory/static_find_mixin.py]().

Sources:
- [angr/storage/memory_mixins/smart_find_mixin.py:13-82]()
- [angr/storage/memory_mixins/smart_find_mixin.py:44-47]()
- [angr/storage/memory_mixins/regioned_memory/static_find_mixin.py]()

### Filler Mixins (`DefaultFillerMixin`, `ExplicitFillerMixin`, `SpecialFillerMixin`)

Filler mixins define how uninitialized or unmapped memory regions are handled when read.
*   `DefaultFillerMixin`: Provides a default value (e.g., an unconstrained symbolic bitvector) for reads from uninitialized memory.
*   `ExplicitFillerMixin`: Allows explicit specification of filler values.
*   `SpecialFillerMixin`: For more complex or context-dependent filler logic.

These mixins typically implement the `_default_value` method, which is called by page objects when they encounter an uninitialized byte during a load operation.

Sources:
- [angr/storage/memory_mixins/default_filler_mixin.py]()

## `MultiValues`

`MultiValues` is a data structure used to represent a byte vector where each byte can have one or multiple values [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:14-19](). This is particularly important in static analysis (like VSA) where a memory location might hold several possible values due to control flow merges or imprecision.

Key features:
*   **`_single_value`**: An optimization for when the `MultiValues` object represents only a single value at offset 0 [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:26]().
*   **`_values`**: A dictionary mapping offsets to sets of `claripy.ast.BV` or `claripy.ast.FP` objects [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:27]().
*   **`add_value`**: Adds a value at a specific offset, handling overlaps and splitting existing values if necessary [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:69-154]().
*   **`one_value`**: Returns a single value if only one exists, otherwise `None` [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:156]().

### `MultiValueMergerMixin`

This mixin works with `MultiValues` to manage the complexity of multiple possible values.
*   **`_element_limit`**: Controls the maximum number of distinct values allowed in a set before they are collapsed into a single "TOP" value [angr/storage/memory_mixins/multi_value_merger_mixin.py:23]().
*   **`_collapse_values`**: Reduces a set of values to a single value (potentially a TOP value) if the `_element_limit` is exceeded or if any value is already TOP [angr/storage/memory_mixins/multi_value_merger_mixin.py:62-98](). This prevents state explosion in abstract interpretation.
*   **`_phi_maker`**: An optional function to create phi nodes during merging, used in SSA-based analyses [angr/storage/memory_mixins/multi_value_merger_mixin.py:26]().

Sources:
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:14-19]()
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:26]()
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:27]()
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:69-154]()
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:156]()
- [angr/storage/memory_mixins/multi_value_merger_mixin.py:23]()
- [angr/storage/memory_mixins/multi_value_merger_mixin.py:26]()
- [angr/storage/memory_mixins/multi_value_merger_mixin.py:62-98]()

### Diagram: `MultiValues` Internal Structure

```mermaid
graph TD
    A[MultiValues Object] --> B{_single_value (claripy.ast.BV | claripy.ast.FP)}
    A --> C{_values (dict[int, set[claripy.ast.BV | claripy.ast.FP]])}

    subgraph "Example: _values"
        C1[Offset 0] --> C1_S1[Set of Values]
        C1_S1 --> C1_V1[claripy.BVV(0x41, 8)]
        C1_S1 --> C1_V2[claripy.BVV(0x42, 8)]
        C2[Offset 1] --> C2_S1[Set of Values]
        C2_S1 --> C2_V1[claripy.BVS("sym_byte", 8)]
    end

    B -- "If only one value at offset 0" --> A
    C -- "Otherwise" --> A
```
Sources:
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:26]()
- [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:27]()

---

