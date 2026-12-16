<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 7 Generic Utilities and Base Layer · fetched 2026-11-12 -->

# Generic Utilities and Base Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/base/__init__.py](vectorbt/base/__init__.py)
- [vectorbt/generic/__init__.py](vectorbt/generic/__init__.py)
- [vectorbt/generic/enums.py](vectorbt/generic/enums.py)
- [vectorbt/generic/splitters.py](vectorbt/generic/splitters.py)

</details>



This page provides a high-level overview of the foundational modules that underpin all other vectorbt subsystems. These modules include the pandas accessors system, array utilities, configuration management, and Numba-compiled kernels. They are crucial for vectorbt's performance, flexibility, and seamless integration with pandas.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [Pandas Accessors System](#7.1)
- [Array Operations and Broadcasting](#7.2)
- [Configuration and Caching](#7.3)
- [Numba Optimization](#7.4)
- [Stats and Plots Builders](#7.5)

## Pandas Accessors System

The `.vbt` accessor pattern is central to how vectorbt extends pandas Series and DataFrames. It provides a consistent and intuitive interface for applying vectorbt's specialized functionalities directly to pandas objects. The system is built upon a hierarchy of accessor classes, with `BaseAccessor` and `GenericAccessor` forming the core. These accessors are registered dynamically and offer common methods like `apply`, `concat`, `combine`, and `apply_and_concat` for flexible data manipulation. Subclass accessors, such as those for signals, returns, and OHLCV data, inherit and extend this base functionality to provide domain-specific methods.

For details, see [Pandas Accessors System](#7.1).
Sources: [vectorbt/generic/__init__.py:1-6](), [vectorbt/base/__init__.py:1-4]()

## Array Operations and Broadcasting

This module focuses on utilities for efficient array manipulation and broadcasting, which are fundamental to vectorbt's vectorized approach. Key components include `reshape_fns` and `index_fns` for transforming array shapes and handling indexing, `combine_fns` for merging arrays, and `ColumnGrouper` for managing column-wise operations. The `ArrayWrapper` class is a critical abstraction that wraps NumPy arrays as pandas objects, ensuring that column metadata and indexing are preserved and correctly managed across operations.

For details, see [Array Operations and Broadcasting](#7.2).
Sources: [vectorbt/base/__init__.py:6-8]()

## Configuration and Caching

vectorbt employs a robust configuration and caching system to manage global and module-specific settings, and to optimize performance by storing results of expensive computations. The `Config` and `Configured` classes provide a flexible way to define and apply configurations, including the global `vbt.settings`. This system supports per-module keys, such as `engine` and `caching` settings. Decorators like `@cached_property` and `@cached_method` enable automatic caching with configurable conditions, while various utility functions handle checks, templates, and mapping.

For details, see [Configuration and Caching](#7.3).

## Numba Optimization

The `vectorbt.generic.nb` module is a cornerstone of vectorbt's performance, housing a collection of Numba-compiled functions. These functions provide highly optimized implementations for common array operations, including transforms, rolling and expanding window calculations, apply/reduce patterns, and groupby functions. It also includes specialized kernels for detecting ranges and drawdowns. The conventions within the `nb` module ensure that these functions are efficient and seamlessly integrate with the broader vectorbt ecosystem.

For details, see [Numba Optimization](#7.4).
Sources: [vectorbt/generic/__init__.py:8-10](), [vectorbt/generic/enums.py:1-6]()

## Stats and Plots Builders

The `StatsBuilderMixin` and `PlotsBuilderMixin` are crucial for generating comprehensive statistics and flexible plots across various vectorbt components. These mixins allow for the definition of metric and subplot configurations, enabling consistent reporting and visualization. The system includes generic plotting components such as `Gauge`, `Bar`, `Scatter`, `Histogram`, `Box`, `Heatmap`, and `Volume` charts, along with a figure factory, themes, and color utilities to ensure high-quality and customizable outputs.

For details, see [Stats and Plots Builders](#7.5).

---

