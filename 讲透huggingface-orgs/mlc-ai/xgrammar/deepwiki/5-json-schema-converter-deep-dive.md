<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 5 JSON Schema Converter Deep Dive · fetched 2026-11-18 -->

# JSON Schema Converter Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This document provides a detailed examination of the JSON Schema to EBNF conversion pipeline in xgrammar. It covers the architecture, intermediate representations, and generation algorithms that transform JSON Schema specifications into executable EBNF grammars for constrained LLM generation.

For information about the Python API for JSON schema grammars, see [Grammar Definition and Construction](#3.1). For details on structural tags which provide an alternative schema system, see [Structural Tags Deep Dive](#6).

## Purpose and Scope

The JSON Schema Converter system transforms JSON Schema documents (Draft 2020-12 compatible) into EBNF grammar rules that can be compiled and executed by xgrammar's runtime matching engine. This enables grammar-guided generation that enforces complex structural and type constraints defined in JSON Schema.

The system consists of three main phases:
1. Parsing: JSON Schema → `SchemaSpec` Intermediate Representation [cpp/json_schema_converter.cc:142-144]()
2. Conversion: `SchemaSpec` IR → EBNF Grammar Rules [cpp/json_schema_converter.cc:276-285]()
3. Optimization: Rule deduplication and caching via `GenerateCacheManager` [cpp/json_schema_converter.h:218-236]()

This page provides an architectural overview. Detailed subsystems are covered in the child sections below.

Sources: [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter.cc:276-285](), [cpp/json_schema_converter.h:218-236]()

## Conversion Pipeline Overview

The conversion process transforms JSON Schema through multiple stages to produce optimized EBNF grammar. The entry point is typically `Grammar::FromJSONSchema` [cpp/grammar.cc:46-63](), which internally invokes the JSON schema conversion pipeline.

**Title: JSON Schema to EBNF Pipeline**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Input["JSON Schema Document"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Parse["SchemaParser::Parse() [cpp/json_schema_converter.cc:142-144]()"]
        IR["SchemaSpec [cpp/json_schema_converter.h:176-192]()"]
        Convert["JSONSchemaConverter::Convert() [cpp/json_schema_converter.cc:276-285]()"]
        Cache["GenerateCacheManager [cpp/json_schema_converter.h:218-236]()"]
        EBNF["Grammar AST / EBNF String"]

        Input --> Parse
        Parse --> IR
        IR --> Convert
        Convert --> Cache
        Cache --> EBNF
    end
```

Sources: [cpp/json_schema_converter.cc:142](), [cpp/json_schema_converter.h:159-174](), [cpp/json_schema_converter.h:218-236](), [cpp/grammar.cc:46-63]()

## Core Architecture

The architecture separates the logic of understanding JSON Schema semantics from the logic of generating EBNF syntax.

**Title: System Architecture and Code Entities**
```mermaid
graph TB
    subgraph CodeEntitySpace ["Code Entity Space"]
        Parser["SchemaParser [cpp/json_schema_converter.cc:142-144]()"]
        SchemaSpec["SchemaSpec [cpp/json_schema_converter.h:176-192]()"]
        IntSpec["IntegerSpec [cpp/json_schema_converter.h:36-44]()"]
        NumSpec["NumberSpec [cpp/json_schema_converter.h:46-53]()"]
        StrSpec["StringSpec [cpp/json_schema_converter.h:55-62]()"]
        ArrSpec["ArraySpec [cpp/json_schema_converter.h:77-85]()"]
        ObjSpec["ObjectSpec [cpp/json_schema_converter.h:87-112]()"]
        Converter["JSONSchemaConverter [cpp/json_schema_converter.h:276-285]()"]
        XMLConverter["XMLToolCallingConverter [cpp/json_schema_converter_ext.h:28-128]()"]
        IndentMgr["IndentManager [cpp/json_schema_converter.h:241-268]()"]
        CacheMgr["GenerateCacheManager [cpp/json_schema_converter.h:218-236]()"]

        Parser --> SchemaSpec
        SchemaSpec --> IntSpec
        SchemaSpec --> NumSpec
        SchemaSpec --> StrSpec
        SchemaSpec --> ArrSpec
        SchemaSpec --> ObjSpec
        SchemaSpec --> Converter
        Converter --> XMLConverter
        Converter --> IndentMgr
        Converter --> CacheMgr
    end
```

Sources: [cpp/json_schema_converter.h:36-285](), [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter_ext.h:28-128]()

---

## 5.1 Converter Architecture

The conversion pipeline relies on a two-stage design: `SchemaParser` parses raw JSON input into a typed intermediate representation (`SchemaSpec`), and `JSONSchemaConverter` translates the intermediate representation into EBNF rules. Additionally, `XMLToolCallingConverter` extends the base generator to support specialized model-specific XML tool-calling formats.

For details, see [Converter Architecture](#5.1).

Sources: [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter_ext.h:28-128]()

---

## 5.2 Supported JSON Schema Features

xgrammar supports a comprehensive subset of JSON Schema Draft 2020-12 constructs, including basic types (`integer`, `number`, `string`, `boolean`, `null`), composite keywords (`anyOf`, `allOf`, `enum`, `const`), and structural constraints.

For details, see [Supported JSON Schema Features](#5.2).

Sources: [cpp/json_schema_converter.h:36-174]()

---

## 5.3 Object and Array Schema Processing

Object and array schemas require careful handling of property ordering, required versus optional keys, additional properties, pattern properties, prefix items, and cardinality bounds (`minItems`, `maxItems`, `minProperties`, `maxProperties`). These are translated into corresponding EBNF sequence and choice structures.

For details, see [Object and Array Schema Processing](#5.3).

Sources: [cpp/json_schema_converter.h:77-112]()

---

## 5.4 Formatting and Whitespace Control

Generated output formatting is managed through `IndentManager`, which handles flexible whitespace (`any_whitespace`), pretty-printing indentation (`indent`), custom key-value or item separators (`separators`), strict mode validation, and whitespace token bounds (`max_whitespace_cnt`).

For details, see [Formatting and Whitespace Control](#5.4).

Sources: [cpp/json_schema_converter.h:241-268](), [tests/python/test_json_schema_converter.py:19-28]()

---

## 5.5 String Formats and Numeric Ranges

String constraints (`pattern`, `format`, `min_length`, `max_length`) and numeric constraints (`minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `multipleOf`) are compiled into precise regular expressions and EBNF token patterns.

For details, see [String Formats and Numeric Ranges](#5.5).

Sources: [cpp/json_schema_converter.h:36-62]()

---

