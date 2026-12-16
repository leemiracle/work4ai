<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · page 4 Java/Android API Mocking · fetched 2026-11-16 -->

# Java/Android API Mocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)

</details>



The purpose of this section is to provide an overview of `mocks.py`, which is responsible for intercepting standard Java and Android library calls during Dalvik bytecode execution and emulating their behavior natively in Python [mocks.py:1-188](). Because the Kaitai-parsed DEX files do not include the underlying bytecode for core framework and runtime libraries, Katalina relies on Python-based mocks to supply return values, manage state, and log application behavior [mocks.py:15-188]().

## 4.1 Mock Dispatch Mechanism

The mock dispatch mechanism maps fully qualified class and method names (FQCN) to native Python functions defined in `mocks.py` [mocks.py:19-188](). When the virtual machine encounters a method invocation that targets an unparsed or external library class, it intercepts the call, resolves the method signature, and inspects method descriptors for proper overload resolution [mocks.py:137-148](). 

Functions such as `_method_descriptor` construct string representations like `"(Ljava/lang/String;J)V"` to distinguish between overloaded method variants, which is critical for types like `String.valueOf` that accept varying primitive and reference parameters [mocks.py:137-146](). 

For details on the dispatch logic, FQCN name mangling, and VM integration, see [Mock Dispatch Mechanism](#4.1).

Sources: `mocks.py:137-188`

```mermaid
datamodel
    title "Mock Dispatch Architecture"
    VM [VMExecutionEngine] --> MethodResolver ["_method_descriptor()"]
    MethodResolver --> DescriptorParser ["_descriptor_args()"]
    DescriptorParser --> NativeMock ["Ljava_lang_String_valueOf()"]
```
Sources: `mocks.py:137-188`

## 4.2 String, Collection and Encoding Mocks

Katalina implements native wrappers for fundamental Java and Android data structures, including `java.lang.String`, `java.lang.StringBuilder`, `java.io.ByteArrayOutputStream`, and `android.util.Base64` [mocks.py:19-123](). These mocks manage string decoding, array manipulations, and character indexing while bridging Python and Java type systems [mocks.py:19-123]().

For instance, `Landroid_util_Base64_decode` handles base64 and URL-safe decoding with fallback padding correction [mocks.py:19-39](), while `Ljava_lang_String_0init0` decodes raw byte arrays into strings and dumps diagnostic strings through the logging pipeline [mocks.py:76-91]().

For details on string handling, collection emulations, and iterators, see [String, Collection and Encoding Mocks](#4.2).

Sources: `mocks.py:19-123`

## 4.3 Crypto and Reflection Mocks

Advanced runtime behaviors—such as cryptographic operations and reflective method lookups—are managed via persistent state maps and runtime inspection utilities [mocks.py:12-13](). The module uses a global `state_data` dictionary to preserve state across multiple invocations (such as keeping track of `Cipher` instances or secret keys during AES decryption workflows) [mocks.py:12-13]().

Additionally, reflection primitives and stack trace queries are intercepted to prevent malware from failing when querying its execution environment or dynamically loading classes.

For details on `SecretKeySpec`, `Cipher`, reflection pipelines, and stack traces, see [Crypto and Reflection Mocks](#4.3).

Sources: `mocks.py:1-13`

```mermaid
graph TD
    subgraph "Natural Language Space"
        CryptoAnalysis["Cryptographic Operations"]
        ReflectionPipeline["Reflective Class Loading"]
    end
    subgraph "Code Entity Space"
        StateStorage["state_data dictionary"]
        StringHandlers["Ljava_lang_String_valueOf"]
        Base64Decoder["Landroid_util_Base64_decode"]
    end
    CryptoAnalysis --> StateStorage
    ReflectionPipeline --> StringHandlers
    StringHandlers --> Base64Decoder
```
Sources: `mocks.py:1-39`

---

