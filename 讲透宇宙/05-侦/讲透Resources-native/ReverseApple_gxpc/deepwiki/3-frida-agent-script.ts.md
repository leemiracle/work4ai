<!-- source: DeepWiki mcp.deepwiki.com · repo ReverseApple/gxpc · page 3 Frida Agent (script.ts) · fetched 2026-11-16 -->

# Frida Agent (`script.ts`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script.ts](script.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the Frida-based JavaScript/TypeScript agent (`script.ts`) injected into target macOS processes by the `gxpc` host. The agent is responsible for intercepting `libxpc.dylib` exports, extracting complex XPC message types, decoding binary property lists (including custom variants like `bplist15`), and streaming structured payloads back to the Go host application.

As a parent page, this document outlines the core architecture of the Frida agent and delegates deep technical specifics to its child pages:
- For intercepting exports and tracing event handlers, see [XPC Hooks and CModule Trampolines](#3.1).
- For recursive XPC object parsing and binary plist decoding, see [XPC Object Parsing and bplist Decoding](#3.2).
- For host-supplied offsets and dynamic resolution, see [RPC setup() and Symbol Offset Resolution](#3.3).

---

## Architecture Overview

The Frida agent initializes by resolving `libxpc.dylib` [script.ts:3-4]() and binding to key Objective-C runtime classes such as `NSXPCDecoder` and `NSPropertyListSerialization` [script.ts:7-11](). It maps native XPC type symbols (`_xpc_type_dictionary`, `_xpc_type_array`, etc.) [script.ts:56-82]() to identify data structures dynamically at runtime.

```mermaid
graph TD
  sub:Host["Go Host Application"] -->|RPC setup()| ag:Init["script.ts Initialization"]
  ag:Init --> lib:XPC["libxpc.dylib Exports"]
  lib:XPC --> hooks["XPC Connection Hooks"]
  hooks --> parser["XPC Object & bplist Parser"]
  parser -->|send()| sub:Host
  
  classDef default font-family:monospace;
```
*Figure 1: High-level data flow between the Go host and the injected agent.*

**Sources:** `script.ts:1-147`

---

## 3.1. XPC Hooks and CModule Trampolines

The agent intercepts core messaging routines exported by `libxpc.dylib`, including `xpc_connection_send_message`, `xpc_connection_send_message_with_reply`, `xpc_connection_send_message_with_reply_sync`, and `xpc_connection_set_event_handler` [script.ts:14-19](). To capture arguments efficiently and trace message flow across asynchronous boundaries, it leverages Frida interceptors and custom CModule trampolines.

For details on the intercepted functions, argument extraction, the `ps()` callback, and event handler tracing, see [XPC Hooks and CModule Trampolines](#3.1).

```mermaid
graph TD
  sub:Export["libxpc.dylib Export"] -->|Intercept| hook["Frida Interceptor.attach"]
  hook --> tr["CModule / Native Trampoline"]
  tr --> ext["Argument Extraction"]
  ext --> cb["ps() Callback"]
  
  classDef default font-family:monospace;
```
*Figure 2: Interception pipeline for XPC exports.*

**Sources:** `script.ts:14-20`

---

## 3.2. XPC Object Parsing and bplist Decoding

When an `xpc_object_t` is intercepted, the agent determines its underlying type using `xpc_get_type()` and compares it against global type references like `xpc_type_dictionary` and `xpc_type_array` [script.ts:35-82](). It recursively traverses complex containers via helper functions such as `xpc_dictionary_get_value()` and `xpc_array_get_value()` [script.ts:36-48](). Special binary plist formats (`bplist15`, `bplist16`, `bplist17`) are decoded using CoreFoundation helpers and Objective-C runtime bridges like `NSXPCDecoder`.

For details on type detection, recursive extraction, dictionary key scraping, and `jlutil` round-trips, see [XPC Object Parsing and bplist Decoding](#3.2).

```mermaid
graph TD
  obj["xpc_object_t"] -->|xpc_get_type| typeCheck["getValueTypeName()"]
  typeCheck -->|dictionary| dict["xpc_dictionary_get_value"]
  typeCheck -->|array| arr["xpc_array_get_value"]
  typeCheck -->|data| bplist["CFBinaryPlistCreate15 / NSXPCDecoder"]
  dict --> parse["Recursive extract()"]
  arr --> parse
  
  classDef default font-family:monospace;
```
*Figure 3: Recursive parsing tree for XPC objects.*

**Sources:** `script.ts:33-83`, `script.ts:104-147`

---

## 3.3. RPC setup() and Symbol Offset Resolution

Because macOS system library offsets can vary across operating system versions and builds, the Go host exposes an RPC configuration mechanism. Upon injection, the host calls the agent's setup routine to supply exact virtual memory offsets for internal functions such as `__CFBinaryPlistCreate15` and `_xpc_connection_call_event_handler`. If offsets are missing or dynamic discovery fails, the agent falls back to runtime symbol resolution.

For details on how host-supplied offsets configure function pointers and handle dynamic fallbacks, see [RPC setup() and Symbol Offset Resolution](#3.3).

```mermaid
graph TD
  host["Go Host"] -->|RPC setup()| agentSetup["script.ts RPC Handler"]
  agentSetup -->|Configure Offset| cfp["__CFBinaryPlistCreate15"]
  agentSetup -->|Configure Offset| ehp["_xpc_connection_call_event_handler"]
  cfp --> fallback["Dynamic Fallback Resolution"]
  ehp --> fallback
  
  classDef default font-family:monospace;
```
*Figure 4: Symbol offset resolution and RPC configuration flow.*

**Sources:** `script.ts:27-31`

---

