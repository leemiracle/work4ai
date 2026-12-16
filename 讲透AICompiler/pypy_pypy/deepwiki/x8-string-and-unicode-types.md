<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page String and Unicode Types · fetched 2026-11-17 -->

# String and Unicode Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO](TODO)
- [pypy/interpreter/pyparser/parsestring.py](pypy/interpreter/pyparser/parsestring.py)
- [pypy/interpreter/pyparser/test/test_parsestring.py](pypy/interpreter/pyparser/test/test_parsestring.py)
- [pypy/interpreter/test/test_unicodehelper.py](pypy/interpreter/test/test_unicodehelper.py)
- [pypy/interpreter/unicodehelper.py](pypy/interpreter/unicodehelper.py)
- [pypy/interpreter/unicodehelper_win32.py](pypy/interpreter/unicodehelper_win32.py)
- [pypy/module/__pypy__/interp_builders.py](pypy/module/__pypy__/interp_builders.py)
- [pypy/module/__pypy__/interp_identitydict.py](pypy/module/__pypy__/interp_identitydict.py)
- [pypy/module/__pypy__/interp_os.py](pypy/module/__pypy__/interp_os.py)
- [pypy/module/__pypy__/test/test_builders.py](pypy/module/__pypy__/test/test_builders.py)
- [pypy/module/__pypy__/test/test_identitydict.py](pypy/module/__pypy__/test/test_identitydict.py)
- [pypy/module/__pypy__/test/test_os.py](pypy/module/__pypy__/test/test_os.py)
- [pypy/module/_cffi_backend/test/test_wchar_helper.py](pypy/module/_cffi_backend/test/test_wchar_helper.py)
- [pypy/module/_codecs/__init__.py](pypy/module/_codecs/__init__.py)
- [pypy/module/_codecs/interp_codecs.py](pypy/module/_codecs/interp_codecs.py)
- [pypy/module/_codecs/test/test_codecs.py](pypy/module/_codecs/test/test_codecs.py)
- [pypy/objspace/std/bytearrayobject.py](pypy/objspace/std/bytearrayobject.py)
- [pypy/objspace/std/bytesobject.py](pypy/objspace/std/bytesobject.py)
- [pypy/objspace/std/stringmethods.py](pypy/objspace/std/stringmethods.py)
- [pypy/objspace/std/test/test_bytesobject.py](pypy/objspace/std/test/test_bytesobject.py)
- [pypy/objspace/std/test/test_unicodeobject.py](pypy/objspace/std/test/test_unicodeobject.py)
- [pypy/objspace/std/unicodeobject.py](pypy/objspace/std/unicodeobject.py)
- [rpython/rlib/runicode.py](rpython/rlib/runicode.py)
- [rpython/rlib/rutf8.py](rpython/rlib/rutf8.py)
- [rpython/rlib/test/test_runicode.py](rpython/rlib/test/test_runicode.py)
- [rpython/rlib/test/test_rutf8.py](rpython/rlib/test/test_rutf8.py)

</details>



This document describes PyPy's implementation of Python's built-in string types: `str` (bytes), `unicode`, and `bytearray`. It covers the internal representation, type hierarchy, shared operations, and the codec system for encoding/decoding between different character encodings.

For information about numeric types and arbitrary precision arithmetic, see [Numeric Types and Arbitrary Precision Arithmetic](#2.4.4). For dictionary and set objects, see [Dictionary and Set Objects](#2.4.2).

## Type Hierarchy and Core Classes

PyPy implements three string-like types that share common functionality through mixins and inheritance:

```mermaid
graph TB
    W_Root["W_Root<br/>(base object)"]
    W_AbstractBytesObject["W_AbstractBytesObject<br/>exact_class_applevel_name='str'"]
    W_BytesObject["W_BytesObject<br/>_immutable_fields_=['_value']<br/>_value: str"]
    W_UnicodeObject["W_UnicodeObject<br/>_immutable_fields_=['_utf8', '_length']<br/>_utf8: str<br/>_length: int<br/>_index_storage"]
    W_BytearrayObject["W_BytearrayObject<br/>_data: list[char]<br/>_offset: int"]
    StringMethods["StringMethods<br/>(mixin)"]
    
    W_Root --> W_AbstractBytesObject
    W_Root --> W_UnicodeObject
    W_Root --> W_BytearrayObject
    
    W_AbstractBytesObject --> W_BytesObject
    
    StringMethods -.->|"import_from_mixin"| W_BytesObject
    StringMethods -.->|"import_from_mixin"| W_UnicodeObject
    StringMethods -.->|"import_from_mixin"| W_BytearrayObject
```

**Sources:** [pypy/objspace/std/bytesobject.py:25-27](), [pypy/objspace/std/unicodeobject.py:49-59](), [pypy/objspace/std/bytearrayobject.py:26-37](), [pypy/objspace/std/stringmethods.py:16]()

### W_BytesObject

`W_BytesObject` represents immutable byte strings (Python 2 `str` type). It stores the actual byte string in the `_value` field:

| Field | Type | Purpose |
|-------|------|---------|
| `_value` | `str` (RPython) | The actual byte string content |

Key methods:
- `str_w(space)` - unwrap to RPython string at [pypy/objspace/std/bytesobject.py:454-455]()
- `buffer_w(space, flags)` - provide buffer interface at [pypy/objspace/std/bytesobject.py:460-462]()

**Sources:** [pypy/objspace/std/bytesobject.py:439-446]()

### W_UnicodeObject

`W_UnicodeObject` represents immutable unicode strings using **UTF-8 internal encoding**. This is a key optimization in PyPy:

| Field | Type | Purpose |
|-------|------|---------|
| `_utf8` | `str` (RPython) | UTF-8 encoded representation |
| `_length` | `int` | Number of unicode codepoints (not bytes) |
| `_index_storage` | `rutf8.Utf8IndexStorage` | Optional index for fast random access |

The UTF-8 representation means that ASCII strings have the same memory representation as byte strings, but non-ASCII characters use 2-4 bytes per character.

**Sources:** [pypy/objspace/std/unicodeobject.py:49-59]()

### W_BytearrayObject

`W_BytearrayObject` represents mutable byte arrays. It uses a resizable list for efficient mutation:

| Field | Type | Purpose |
|-------|------|---------|
| `_data` | `list[char]` | Resizable list supporting raw pointer access |
| `_offset` | `int` | Offset for efficient deletion from start |

The `_offset` field enables efficient `del x[0]` operations by incrementing the offset instead of shifting the entire list.

**Sources:** [pypy/objspace/std/bytearrayobject.py:26-43]()

## UTF-8 Internal Representation

### Design Rationale

PyPy uses UTF-8 as the internal representation for unicode strings, unlike CPython 2.x (which uses UCS-2/UCS-4) and CPython 3.3+ (which uses flexible representation). This design provides:

1. **Memory efficiency** - ASCII strings use 1 byte per character
2. **Compatibility** - Direct mapping to/from UTF-8 encoded data
3. **Performance** - No conversion needed for I/O operations

```mermaid
graph LR
    subgraph "Unicode String u'Hello äöü'"
        UnicodeStr["W_UnicodeObject"]
        UTF8["_utf8='Hello \\xc3\\xa4\\xc3\\xb6\\xc3\\xbc'"]
        Length["_length=9"]
        Index["_index_storage=null_storage()"]
    end
    
    UnicodeStr --> UTF8
    UnicodeStr --> Length
    UnicodeStr --> Index
    
    subgraph "ASCII Subset u'Hello'"
        ASCIIStr["W_UnicodeObject"]
        ASCIIU8["_utf8='Hello'"]
        ASCIILen["_length=5"]
    end
    
    ASCIIStr --> ASCIIU8
    ASCIIStr --> ASCIILen
    
    Note1["1 byte = 1 char<br/>for ASCII"]
    Note2["Variable length<br/>2-4 bytes for<br/>non-ASCII"]
    
    ASCIIU8 -.-> Note1
    UTF8 -.-> Note2
```

**Sources:** [pypy/objspace/std/unicodeobject.py:53-59]()

### Index Storage for Random Access

Since UTF-8 uses variable-length encoding, accessing the nth character requires traversing from the beginning. To optimize repeated random access, PyPy lazily creates an index storage:

```mermaid
graph TB
    subgraph "First Access"
        GetItem1["w_unicode._getitem_result(space, n)"]
        CheckIndex1["_index_storage == null_storage()?"]
        CreateIndex["_compute_index_storage()<br/>rutf8.create_utf8_index_storage"]
        UseIndex1["Use index to find byte position"]
        
        GetItem1 --> CheckIndex1
        CheckIndex1 -->|"Yes"| CreateIndex
        CreateIndex --> UseIndex1
        CheckIndex1 -->|"No"| UseIndex1
    end
    
    subgraph "Subsequent Access"
        GetItem2["w_unicode._getitem_result(space, m)"]
        UseIndex2["Use cached index storage"]
        
        GetItem2 --> UseIndex2
    end
    
    CreateIndex -.->|"Cached"| UseIndex2
```

The index storage uses a compact representation that stores byte positions at intervals, reducing memory overhead while maintaining O(1) average access time.

**Sources:** [pypy/objspace/std/unicodeobject.py:958-965](), [rpython/rlib/rutf8.py:1-16]()

### rutf8 Utilities

The `rpython.rlib.rutf8` module provides low-level UTF-8 manipulation functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `next_codepoint_pos(code, pos)` | Get position of next character | [rpython/rlib/rutf8.py:131-150]() |
| `prev_codepoint_pos(code, pos)` | Get position of previous character | [rpython/rlib/rutf8.py:152-173]() |
| `codepoint_at_pos(code, pos)` | Get codepoint value at position | [rpython/rlib/rutf8.py:175-199]() |
| `check_utf8(s, allow_surrogates, start, end)` | Validate UTF-8 and count codepoints | [rpython/rlib/rutf8.py:238-246]() |
| `unichr_as_utf8(code, allow_surrogates)` | Encode codepoint to UTF-8 | [rpython/rlib/rutf8.py:40-61]() |

**Sources:** [rpython/rlib/rutf8.py:1-306]()

## String Methods and Operations

### StringMethods Mixin

The `StringMethods` class provides shared implementations for string operations across `W_BytesObject`, `W_UnicodeObject`, and `W_BytearrayObject`:

```mermaid
graph LR
    subgraph "Shared Operations"
        SM["StringMethods"]
        
        Search["descr_find<br/>descr_rfind<br/>descr_index<br/>descr_rindex"]
        Modify["descr_replace<br/>descr_upper<br/>descr_lower<br/>descr_title"]
        Split["descr_split<br/>descr_rsplit<br/>descr_splitlines"]
        Check["descr_startswith<br/>descr_endswith<br/>descr_contains"]
        Format["descr_center<br/>descr_ljust<br/>descr_rjust<br/>descr_zfill"]
    end
    
    SM --> Search
    SM --> Modify
    SM --> Split
    SM --> Check
    SM --> Format
    
    W_BytesObject -.->|"uses"| SM
    W_UnicodeObject -.->|"uses"| SM
    W_BytearrayObject -.->|"uses"| SM
```

**Sources:** [pypy/objspace/std/stringmethods.py:16-700]()

### Type-Specific Customization

Each string type customizes behavior by implementing abstract methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `_val(space)` | Get underlying value | Returns `_value` or `_utf8` |
| `_len()` | Get length | Character count or byte count |
| `_chr(char)` | Convert single character | Type-specific conversion |
| `_new(value)` | Create new instance | Construct new string object |
| `_empty()` | Return empty instance | Singleton or new empty object |

**Sources:** [pypy/objspace/std/stringmethods.py:16-31](), [pypy/objspace/std/unicodeobject.py:145-182]()

### Unicode-Specific Methods

`W_UnicodeObject` provides additional methods for unicode operations using the `unicodedb` module:

```python
# Character classification
_isupper(ch)  -> unicodedb.isupper(ch)
_islower(ch)  -> unicodedb.islower(ch)
_isalpha(ch)  -> unicodedb.isalpha(ch)
_isdigit(ch)  -> unicodedb.isdigit(ch)
_isdecimal(ch) -> unicodedb.isdecimal(ch)

# Case conversion
descr_upper() -> unicodedb.toupper()
descr_lower() -> unicodedb.tolower()
descr_title() -> unicodedb.totitle()
```

**Sources:** [pypy/objspace/std/unicodeobject.py:183-216](), [pypy/objspace/std/unicodeobject.py:539-706]()

## Encoding and Decoding

### Codec System Architecture

PyPy's codec system provides encoding/decoding between unicode strings and byte strings:

```mermaid
graph TB
    subgraph "Codec Registry"
        CodecState["CodecState<br/>codec_search_path<br/>codec_search_cache<br/>codec_error_registry"]
        Encodings["encodings module<br/>(Python)"]
        
        CodecState -->|"imports on first use"| Encodings
    end
    
    subgraph "Encoding Pipeline"
        W_Unicode["W_UnicodeObject<br/>_utf8 string"]
        EncodeObj["encode_object(space, w_unicode,<br/>encoding, errors)"]
        EncodeFunc["encoding-specific function<br/>(e.g., utf8_encode_ascii)"]
        W_Bytes["W_BytesObject<br/>_value bytes"]
        
        W_Unicode --> EncodeObj
        EncodeObj --> EncodeFunc
        EncodeFunc --> W_Bytes
    end
    
    subgraph "Decoding Pipeline"
        W_Bytes2["W_BytesObject<br/>_value bytes"]
        DecodeObj["decode_object(space, w_bytes,<br/>encoding, errors)"]
        DecodeFunc["encoding-specific function<br/>(e.g., str_decode_utf8)"]
        W_Unicode2["W_UnicodeObject<br/>_utf8 string"]
        
        W_Bytes2 --> DecodeObj
        DecodeObj --> DecodeFunc
        DecodeFunc --> W_Unicode2
    end
    
    CodecState -.->|"provides"| EncodeFunc
    CodecState -.->|"provides"| DecodeFunc
```

**Sources:** [pypy/module/_codecs/interp_codecs.py:15-98](), [pypy/objspace/std/unicodeobject.py:1582-1687]()

### Built-in Encoding Functions

PyPy provides fast-path implementations for common encodings:

| Encoding | Encode Function | Decode Function |
|----------|----------------|----------------|
| ASCII | `utf8_encode_ascii()` | `str_decode_ascii()` |
| Latin-1 | `utf8_encode_latin_1()` | `str_decode_latin_1()` |
| UTF-8 | Direct (already UTF-8) | `str_decode_utf8()` |
| UTF-16 | `unicode_encode_utf_16()` | `str_decode_utf_16()` |
| UTF-32 | `unicode_encode_utf_32()` | `str_decode_utf_32()` |
| MBCS (Windows) | `utf8_encode_mbcs()` | `str_decode_mbcs()` |

For UTF-8, encoding from `W_UnicodeObject` to bytes is optimized since the internal representation is already UTF-8:

```python
# Fast path for UTF-8 encoding (from unicodeobject.py)
if encoding in ('utf-8', 'utf8', 'UTF-8'):
    if not rutf8.has_surrogates(utf8, 0, len(utf8)):
        # Already valid UTF-8, return directly
        return space.newbytes(utf8)
```

**Sources:** [pypy/interpreter/unicodehelper.py:191-222](), [pypy/objspace/std/unicodeobject.py:1605-1632]()

### Error Handling

The codec system supports multiple error handling strategies through the `CodecState.codec_error_registry`:

```mermaid
graph LR
    subgraph "Error Handlers"
        Strict["strict<br/>Raise exception"]
        Ignore["ignore<br/>Skip invalid bytes"]
        Replace["replace<br/>Use replacement char"]
        XMLRef["xmlcharrefreplace<br/>Use XML entities"]
        Backslash["backslashreplace<br/>Use escape sequences"]
    end
    
    subgraph "Error Handler Flow"
        Encode["Encoding operation"]
        Error["Invalid character"]
        Handler["Look up error handler"]
        Decision["Handler decision"]
        Continue["Continue with<br/>replacement or skip"]
        
        Encode --> Error
        Error --> Handler
        Handler --> Decision
        Decision --> Continue
        Continue --> Encode
    end
    
    Handler -.->|"e.g."| Replace
```

Error handlers receive the error context and return a replacement string and position to continue:

```python
def errorhandler(errors, encoding, reason, input, startpos, endpos):
    # Custom error handling logic
    return replacement_unicode, newpos
```

**Sources:** [pypy/module/_codecs/interp_codecs.py:169-290](), [pypy/interpreter/unicodehelper.py:12-42]()

### Encode/Decode Helper Functions

The `unicodehelper` module provides convenience functions that integrate with the codec system:

```mermaid
graph TB
    subgraph "High-Level API"
        EncodeObj["encode_object(space, w_data,<br/>encoding, errors)"]
        DecodeObj["decode_object(space, w_data,<br/>encoding, errors)"]
        UnicodeFromObj["unicode_from_object(space, w_obj)"]
    end
    
    subgraph "Specialized Functions"
        DecodeUniEsc["decode_unicode_escape(space, string)"]
        DecodeRawUniEsc["decode_raw_unicode_escape(space, string)"]
        CheckASCII["check_ascii_or_raise(space, string)"]
        CheckUTF8["check_utf8_or_raise(space, string)"]
    end
    
    subgraph "Low-Level Decode"
        StrDecodeASCII["str_decode_ascii(s, errors,<br/>final, errorhandler)"]
        StrDecodeLatin1["str_decode_latin_1(s, errors,<br/>final, errorhandler)"]
        StrDecodeUTF8["str_decode_utf8(s, errors,<br/>final, errorhandler)"]
    end
    
    EncodeObj --> StrDecodeASCII
    DecodeObj --> StrDecodeLatin1
    DecodeUniEsc --> StrDecodeUTF8
```

**Sources:** [pypy/interpreter/unicodehelper.py:59-384](), [pypy/objspace/std/unicodeobject.py:1582-1687]()

## Performance Optimizations

### String Interning

PyPy interns short strings (length ≤ 2) to save memory and speed up comparisons:

```python
def is_w(self, space, w_other):
    # From W_UnicodeObject
    s1 = space.utf8_w(self)
    s2 = space.utf8_w(w_other)
    if len(s2) > 2:
        return s1 is s2  # Identity check
    else:
        return s1 == s2  # Value check (already interned)
```

**Sources:** [pypy/objspace/std/unicodeobject.py:75-87]()

### JIT Optimizations

The JIT compiler can optimize string operations through several mechanisms:

1. **Constant folding** - Slicing and indexing with constant indices uses `@jit.unroll_safe` loops
2. **Record known results** - UTF-8 validation results are recorded to avoid re-checking
3. **Elidable functions** - Many string operations are marked `@jit.elidable` for pure computation elimination

```python
@jit.elidable
def next_codepoint_pos_dont_look_inside(utf8, p):
    return rutf8.next_codepoint_pos(utf8, p)

def utf8_w(self, space):
    # Record that _utf8 is valid UTF-8
    jit.record_known_result(self._length, 
                           rutf8._check_utf8, 
                           self._utf8, True, 0, -1)
    return self._utf8
```

**Sources:** [pypy/objspace/std/unicodeobject.py:36-46](), [pypy/objspace/std/unicodeobject.py:108-110]()

### Lazy Index Storage

The UTF-8 index storage is created lazily and only when needed for random access patterns:

```python
def _get_index_storage(self):
    return jit.conditional_call_elidable(
        self._index_storage,
        W_UnicodeObject._compute_index_storage, 
        self)

def _compute_index_storage(self):
    storage = rutf8.create_utf8_index_storage(self._utf8, self._length)
    self._index_storage = storage
    return storage
```

**Sources:** [pypy/objspace/std/unicodeobject.py:958-965]()

### ASCII Fast Paths

Many operations have optimized fast paths for ASCII-only strings:

```python
def is_ascii(self):
    # Check if all bytes are < 0x80
    return self._length == len(self._utf8)

def descr_lower(self, space):
    if self.is_ascii():
        # Use fast byte-wise lower()
        return space.newutf8(self._utf8.lower(), len(self._utf8))
    return self._lower_unicode(self._utf8)
```

**Sources:** [pypy/objspace/std/unicodeobject.py:1019-1027](), [pypy/objspace/std/unicodeobject.py:539-551]()

---

