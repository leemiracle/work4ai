<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 7 Utilities and Helper Functions · fetched 2026-11-19 -->

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.unreleased/pr_9458](.unreleased/pr_9458)
- [sql/chunk_constraint.sql](sql/chunk_constraint.sql)
- [sql/util_internal_table_ddl.sql](sql/util_internal_table_ddl.sql)
- [sql/util_time.sql](sql/util_time.sql)
- [src/time_utils.c](src/time_utils.c)
- [src/time_utils.h](src/time_utils.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [test/expected/constraint.out](test/expected/constraint.out)
- [test/expected/partitioning.out](test/expected/partitioning.out)
- [test/expected/util.out](test/expected/util.out)
- [test/sql/constraint.sql](test/sql/constraint.sql)
- [test/sql/partitioning.sql](test/sql/partitioning.sql)
- [test/sql/util.sql](test/sql/util.sql)
- [test/src/test_time_utils.c](test/src/test_time_utils.c)
- [tsl/src/bgw_policy/policy_utils.c](tsl/src/bgw_policy/policy_utils.c)
- [tsl/src/bgw_policy/policy_utils.h](tsl/src/bgw_policy/policy_utils.h)
- [tsl/src/continuous_aggs/finalize.h](tsl/src/continuous_aggs/finalize.h)

</details>



This page documents various utility functions within the TimescaleDB codebase that provide common services such as time handling, size calculations, and other helper operations. These functions are crucial for maintaining consistency and efficiency across different TimescaleDB features.

This is a PARENT page. For detailed information on specific utility categories, please refer to the child pages:
- [Time Conversions and Internal Representation](#7.1) — Explains `ts_time_value_to_internal`, the `int64` microsecond representation, and interval conversions.
- [Time Bucket Functions](#7.2) — Documents `time_bucket`, time bucket comparisons, and bucketing strategies.
- [Relation Size and Statistics Functions](#7.3) — Documents `ts_relation_size`, `ts_hypertable_approximate_size`, and other size calculation functions.

## Overview of Utilities

The utility functions in TimescaleDB serve several key purposes:

1.  **Time Management**: Centralized handling of time values, including conversions between various PostgreSQL time types and TimescaleDB's internal `int64` microsecond representation. This ensures consistent time-based partitioning, aggregation, and policy execution.
2.  **Size and Statistics**: Functions to calculate the size of relations (tables, indexes) and hypertables, providing insights into storage usage and aiding in capacity planning.
3.  **General Helpers**: A collection of miscellaneous helper functions for tasks like string manipulation, type coercion, and PostgreSQL catalog lookups.

These utilities are primarily implemented in `src/utils.c` [src/utils.c:1-1002]() and `src/time_utils.c` [src/time_utils.c:1-300](), with corresponding header files `src/utils.h` [src/utils.h:1-177]() and `src/time_utils.h` [src/time_utils.h:1-113](). Many are exposed as SQL functions for user interaction.

### Utility Function Categories

The following diagram illustrates the main categories of utility functions and their high-level interactions within TimescaleDB.

```mermaid
graph TD
    A[TimescaleDB Core] --> B{Utility Functions}

    B --> C1[Time Handling]
    B --> C2[Size & Statistics]
    B --> C3[General Helpers]

    C1 --> C1a[Time Conversions]
    C1 --> C1b[Time Bucketing]
    C1 --> C1c[Interval Operations]

    C2 --> C2a[Relation Size]
    C2 --> C2b[Hypertable Size]

    C3 --> C3a[Type Coercion]
    C3 --> C3b[Catalog Lookups]
    C3 --> C3c[Error Handling]

    C1a -- "Internal int64 µs" --> D1[Hypertables]
    C1b -- "Bucket boundaries" --> D2[Continuous Aggregates]
    C1c -- "Policy intervals" --> D3[Policies]
    C2a -- "Storage metrics" --> D4[Monitoring]
    C2b -- "Storage metrics" --> D4
    C3a -- "Data type flexibility" --> D1
    C3b -- "Metadata access" --> D1
    C3c -- "Robustness" --> A

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#bbf,stroke:#333,stroke-width:2px
    style C3 fill:#bfb,stroke:#333,stroke-width:2px
```
Sources: [src/utils.c:1-1002](), [src/utils.h:1-177](), [src/time_utils.c:1-300](), [src/time_utils.h:1-113]()

## Time Handling Utilities

TimescaleDB's time handling utilities provide a robust and consistent way to manage time-series data across various PostgreSQL data types. This system is fundamental to features like hypertable partitioning, continuous aggregates, and data retention policies.

For a detailed explanation of how time values are converted and represented internally, see [Time Conversions and Internal Representation](#7.1).
For information on functions related to grouping data into time intervals, see [Time Bucket Functions](#7.2).

Sources: [src/utils.c:45-53](), [src/time_utils.h:59-61]()

## Relation Size and Statistics Functions

TimescaleDB provides functions to query the size and other statistics of hypertables and their underlying chunks. These functions are essential for monitoring storage usage, understanding data distribution, and optimizing database performance.

For a comprehensive guide to these functions, see [Relation Size and Statistics Functions](#7.3).

Sources: [src/utils.h:108-110]()

---

