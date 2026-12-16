<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 6 Input and Output · fetched 2026-11-19 -->

# Input and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/user_guide/io.rst](doc/source/user_guide/io.rst)
- [doc/source/whatsnew/v3.1.0.rst](doc/source/whatsnew/v3.1.0.rst)
- [pandas/io/_util.py](pandas/io/_util.py)
- [pandas/io/excel/_base.py](pandas/io/excel/_base.py)
- [pandas/io/feather_format.py](pandas/io/feather_format.py)
- [pandas/io/formats/excel.py](pandas/io/formats/excel.py)
- [pandas/io/orc.py](pandas/io/orc.py)
- [pandas/io/parquet.py](pandas/io/parquet.py)
- [pandas/io/parsers/arrow_parser_wrapper.py](pandas/io/parsers/arrow_parser_wrapper.py)
- [pandas/io/parsers/base_parser.py](pandas/io/parsers/base_parser.py)
- [pandas/io/parsers/c_parser_wrapper.py](pandas/io/parsers/c_parser_wrapper.py)
- [pandas/io/parsers/python_parser.py](pandas/io/parsers/python_parser.py)
- [pandas/io/parsers/readers.py](pandas/io/parsers/readers.py)
- [pandas/io/sas/sasreader.py](pandas/io/sas/sasreader.py)
- [pandas/io/spss.py](pandas/io/spss.py)
- [pandas/io/sql.py](pandas/io/sql.py)
- [pandas/tests/io/excel/test_readers.py](pandas/tests/io/excel/test_readers.py)
- [pandas/tests/io/excel/test_style.py](pandas/tests/io/excel/test_style.py)
- [pandas/tests/io/excel/test_writers.py](pandas/tests/io/excel/test_writers.py)
- [pandas/tests/io/parser/dtypes/test_dtypes_basic.py](pandas/tests/io/parser/dtypes/test_dtypes_basic.py)
- [pandas/tests/io/parser/test_parse_dates.py](pandas/tests/io/parser/test_parse_dates.py)
- [pandas/tests/io/parser/test_python_parser_only.py](pandas/tests/io/parser/test_python_parser_only.py)
- [pandas/tests/io/test_feather.py](pandas/tests/io/test_feather.py)
- [pandas/tests/io/test_orc.py](pandas/tests/io/test_orc.py)
- [pandas/tests/io/test_parquet.py](pandas/tests/io/test_parquet.py)
- [pandas/tests/io/test_spss.py](pandas/tests/io/test_spss.py)
- [pandas/tests/io/test_sql.py](pandas/tests/io/test_sql.py)

</details>



## Purpose and Scope

This document describes pandas' I/O (Input/Output) capabilities, with a focus on the parsing architecture used to read data from external sources into DataFrames and Series. The primary emphasis is on CSV and text file parsing, which represents the most commonly used and architecturally complex I/O operation in pandas.

For information about DataFrame/Series construction from in-memory Python objects, see [Core Data Structures](#2). For details about specific I/O formats and their features, see:
- [CSV and Text File Parsing](#6.1) — Document the read_csv and read_table functions, the three parser engines (C, Python, PyArrow), and features like dtype inference, date parsing, chunked reading, and fixed-width format (read_fwf).
- [Data Ingestion Architecture](#6.2) — Explain the common patterns for data ingestion across I/O functions, including type inference, sanitization, construction of BlockManager, and the dtype_backend parameter.
- [Binary and Columnar Formats](#6.3) — Document I/O support for binary and columnar formats: Parquet (via PyArrow/fastparquet), Feather, ORC, HDF5/PyTables, and Iceberg.
- [Excel, JSON, XML, and Web Formats](#6.4) — Document read_excel/to_excel with multiple engine backends (openpyxl, xlrd, odf, pyxlsb, calamine), read_json/to_json with UltraJSON, read_xml/to_xml, read_html, and the JSON Table Schema.
- [Database and Statistical Format I/O](#6.5) — Document SQL I/O (read_sql, to_sql via SQLAlchemy and ADBC), Stata (.dta), SAS (sas7bdat, xport), SPSS, and clipboard I/O.

**Sources:** [pandas/io/parsers/readers.py:1-5](), [doc/source/user_guide/io.rst:1-14]()

---

## Supported I/O Formats

Pandas provides top-level `reader` functions (e.g., `pd.read_csv()`) that return pandas objects, and corresponding `writer` methods (e.g., `DataFrame.to_csv()`) for exporting data. The following formats are supported:

| Format Type | Description | Reader Function | Writer Method |
|-------------|-------------|-----------------|---------------|
| **Text-based** |
| CSV | Comma-separated values | `read_csv()` | `to_csv()` |
| Fixed-width | Fixed-width text files | `read_fwf()` | N/A |
| JSON | JSON format | `read_json()` | `to_json()` |
| HTML | HTML tables | `read_html()` | `to_html()` |
| XML | XML format | `read_xml()` | `to_xml()` |
| Clipboard | System clipboard | `read_clipboard()` | `to_clipboard()` |
| **Binary** |
| Excel | Microsoft Excel | `read_excel()` | `to_excel()` |
| Parquet | Apache Parquet | `read_parquet()` | `to_parquet()` |
| Feather | Feather format | `read_feather()` | `to_feather()` |
| HDF5 | Hierarchical Data Format | `read_hdf()` | `to_hdf()` |
| ORC | Apache ORC | `read_orc()` | `to_orc()` |
| Iceberg | Apache Iceberg | `read_iceberg()` | `to_iceberg()` |
| Pickle | Python pickle | `read_pickle()` | `to_pickle()` |
| Stata | Stata format | `read_stata()` | `to_stata()` |
| SAS | SAS format | `read_sas()` | N/A |
| SPSS | SPSS format | `read_spss()` | N/A |
| **Database** |
| SQL | SQL databases | `read_sql()` | `to_sql()` |

**Sources:** [doc/source/user_guide/io.rst:16-39](), [doc/source/whatsnew/v3.1.0.rst:126-126]()

---

## CSV Parsing Architecture

### Overview

CSV parsing is the most commonly used I/O operation in pandas and has the most sophisticated architecture. The system supports three distinct parser engines, each optimized for different use cases. The high-level flow transitions from public API functions to the internal `_read` factory, which instantiates a `TextFileReader` to manage the lifecycle of the selected engine.

```mermaid
graph TB
    subgraph "Entry Points"
        read_csv["read_csv()"]
        read_table["read_table()"]
        read_fwf["read_fwf()"]
    end
    
    subgraph "Parser Factory"
        _read["_read()"]
        TextFileReader["TextFileReader"]
    end
    
    subgraph "Parser Engines"
        CParserWrapper["CParserWrapper<br/>(C Engine)"]
        PythonParser["PythonParser<br/>(Python Engine)"]
        ArrowParserWrapper["ArrowParserWrapper<br/>(PyArrow Engine)"]
    end
    
    subgraph "Base Infrastructure"
        ParserBase["ParserBase<br/>(Abstract Base)"]
    end
    
    subgraph "Output"
        DataFrame["DataFrame"]
        Iterator["TextFileReader<br/>(Iterator Mode)"]
    end
    
    read_csv --> _read
    read_table --> _read
    read_fwf --> _read
    
    _read --> TextFileReader
    TextFileReader --> CParserWrapper
    TextFileReader --> PythonParser
    TextFileReader --> ArrowParserWrapper
    
    CParserWrapper --> ParserBase
    PythonParser --> ParserBase
    ArrowParserWrapper --> ParserBase
    
    CParserWrapper --> DataFrame
    PythonParser --> DataFrame
    ArrowParserWrapper --> DataFrame
    
    TextFileReader --> Iterator
```

**Sources:** [pandas/io/parsers/readers.py:257-259](), [pandas/io/parsers/readers.py:1342-1350](), [pandas/io/parsers/base_parser.py:86-86]()

### Entry Point Functions

The `read_csv()` function serves as the primary entry point for reading CSV files. It validates input parameters before passing them to the internal `_read` logic.

```mermaid
graph LR
    subgraph "User API"
        user["User calls read_csv()"]
    end
    
    subgraph "readers.py"
        read_csv_fn["read_csv()<br/>lines 349-406"]
        _read_fn["_read()<br/>lines 257-307"]
    end
    
    subgraph "Validation & Setup"
        validate_params["validate_integer()<br/>validate_names()<br/>check_dtype_backend()"]
    end
    
    subgraph "Parser Creation"
        TextFileReader_class["TextFileReader<br/>lines 1342-1582"]
    end
    
    user --> read_csv_fn
    read_csv_fn --> _read_fn
    _read_fn --> validate_params
    validate_params --> TextFileReader_class
```

The `read_csv()` function accepts parameters organized into categories:
- **Basic**: `filepath_or_buffer`, `sep`, `delimiter`.
- **Column/Index**: `header`, `names`, `index_col`, `usecols`.
- **Parsing**: `dtype`, `engine`, `converters`, `true_values`, `false_values`.
- **NA handling**: `na_values`, `keep_default_na`, `na_filter`.
- **DateTime**: `parse_dates`, `date_format`, `dayfirst`, `cache_dates`.
- **Iteration**: `iterator`, `chunksize`.
- **Performance**: `low_memory`, `memory_map`, `float_precision`.
- **Type backend**: `dtype_backend` (controls nullable dtypes vs NumPy dtypes).

**Sources:** [pandas/io/parsers/readers.py:349-406](), [pandas/io/parsers/readers.py:95-141](), [pandas/io/parsers/readers.py:201-230]()

### Parser Engine Selection

The `TextFileReader` class selects the appropriate parser engine based on the `engine` parameter and feature requirements. If a feature (like `skipfooter`) is requested that the C engine doesn't support, pandas may fall back to the Python engine.

**Engine Capabilities and Constraints:**

| Feature | C Engine | Python Engine | PyArrow Engine |
|---------|----------|---------------|----------------|
| Speed | Fastest | Slowest | Fast (multithreaded) |
| `skipfooter` | ❌ | ✓ | ❌ |
| `float_precision` | ✓ | ❌ | ❌ |
| `low_memory` | ✓ | ❌ | ❌ |
| `converters` | ✓ | ✓ | ❌ |
| `comment` | ✓ | ✓ | ❌ |
| Regex separators | ❌ | ✓ | ❌ |

**Sources:** [pandas/io/parsers/readers.py:168-186](), [pandas/io/parsers/readers.py:1342-1582]()

---

## Excel and Specialized Formats

### Excel I/O
Pandas supports reading Excel files via `read_excel()`, which utilizes specialized engine adapters for different file extensions (`.xls`, `.xlsx`, `.xlsm`, `.xlsb`, `.ods`).

```mermaid
graph TD
    read_excel["read_excel()"]
    ExcelFile["ExcelFile Class"]
    
    subgraph "Engines"
        openpyxl["openpyxl (.xlsx)"]
        calamine["calamine (Fast, .xlsx/.xlsb)"]
        odf["odf (.ods)"]
        pyxlsb["pyxlsb (.xlsb)"]
        xlrd["xlrd (.xls)"]
    end
    
    read_excel --> ExcelFile
    ExcelFile --> openpyxl
    ExcelFile --> calamine
    ExcelFile --> odf
    ExcelFile --> pyxlsb
    ExcelFile --> xlrd
```

Note that `xlrd` and `pyxlsb` engines are deprecated in pandas 3.1.0 in favor of the `calamine` engine. For details, see [Excel, JSON, XML, and Web Formats](#6.4).

**Sources:** [pandas/io/excel/_base.py:168-201](), [doc/source/whatsnew/v3.1.0.rst:104-104]()

### SQL and Database I/O
Database I/O is handled via `read_sql`, which abstracts over different backends like SQLAlchemy and ADBC. It uses `pandasSQL_builder` to select the appropriate database interface.

```mermaid
graph LR
    read_sql["read_sql()"]
    builder["pandasSQL_builder()"]
    SQLAlchemy["SQLAlchemyEngine"]
    SQLite["SQLiteDatabase"]
    ADBC["ADBC Integration"]
    
    read_sql --> builder
    builder --> SQLAlchemy
    builder --> SQLite
    builder --> ADBC
```

For details, see [Database and Statistical Format I/O](#6.5).

**Sources:** [pandas/io/sql.py:44-53](), [pandas/io/sql.py:205-215](), [pandas/tests/io/test_sql.py:45-53]()

---

## Type Inference and dtype_backend

The `dtype_backend` parameter (introduced to support Arrow and Nullable types) significantly alters how I/O functions construct the final `DataFrame`.

- **`numpy` (default)**: Uses standard NumPy arrays (e.g., `float64` for columns with NaNs).
- **`numpy_nullable`**: Uses pandas' nullable extension arrays (e.g., `IntegerArray`, `BooleanArray`).
- **`pyarrow`**: Uses `ArrowExtensionArray` for all columns, allowing zero-copy or near-zero-copy integration with the Arrow ecosystem.

**Sources:** [pandas/io/parsers/readers.py:41-41](), [pandas/io/parsers/base_parser.py:50-56](), [pandas/io/sql.py:174-186]()

---

## Performance Improvements in 3.1.0

The 3.1.0 release includes several I/O performance optimizations:
- **C CSV Engine**: Improved performance when reading from binary file-like objects (e.g., PyArrow S3 handles) by avoiding unnecessary `TextIOWrapper` wrapping.
- **SAS**: Improved `read_sas` performance for compressed SAS7BDAT files by reusing decompression buffers.
- **HTML/Python CSV**: Fixed catastrophic regex backtracking in thousand-separator parsing.
- **Float Parsing**: Improved precision in `read_csv`.

**Sources:** [doc/source/whatsnew/v3.1.0.rst:34-34](), [doc/source/whatsnew/v3.1.0.rst:124-126]()

---

