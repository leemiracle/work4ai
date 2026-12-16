<!-- source: DeepWiki mcp.deepwiki.com · repo arkadiyt/protodump · extra page Syntax, Editions, Options and Escaping · fetched 2026-11-16 -->

# Syntax, Editions, Options and Escaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protodump/fixtures/edition.proto](pkg/protodump/fixtures/edition.proto)
- [pkg/protodump/fixtures/escaping.proto2](pkg/protodump/fixtures/escaping.proto2)
- [pkg/protodump/proto.go](pkg/protodump/proto.go)

</details>



This section details how `protodump` handles protobuf syntax versions (proto2, proto3, editions), string escaping mechanics, and filename resolution within the reconstruction subsystem.

---

## String Escaping Implementation

The reconstruction engine converts raw string and byte slice values from descriptors back into valid `.proto` source representations. This requires careful escaping of control characters, quotes, backslashes, and high-bit bytes.

The core escaping logic resides in `escapeProtoString`, which iterates over the input string byte by byte [pkg/protodump/proto.go:26-47]():
- Backslashes (`\`) and double quotes (`"`) are escaped with a leading backslash [pkg/protodump/proto.go:30-33]().
- Newlines (`\n`), carriage returns (`\r`), and tabs (`\t`) are mapped to their respective escape sequences [pkg/protodump/proto.go:34-39]().
- Control characters (`c < 0x20`) and high-bit bytes (`c >= 0x7f`) are formatted into three-digit octal escape sequences (`\%03o`) using `fmt.Fprintf` [pkg/protodump/proto.go:40-41]().
- All other standard ASCII characters are written directly [pkg/protodump/proto.go:42-44]().

Additionally, `ProtoDefinition.writeQuoted` wraps strings in double quotes by invoking `escapeProtoString` [pkg/protodump/proto.go:77-81]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawString["Raw String Containing Control or Special Characters"]
    end
    subgraph "CodeEntitySpace"
        RawString --> escapeProtoString["escapeProtoString(s string)"]
        escapeProtoString --> Eval{"Byte Evaluation"}
        Eval -->|c == '\\' or '\"'| EscapeLiteral["Write Escaped Literal"]
        Eval -->|c == '\n', '\r', '\t'| EscapeControl["Write Escape Sequence"]
        Eval -->|c < 0x20 or c >= 0x7f| EscapeOctal["fmt.Fprintf(&b, \\%03o, c)"]
        Eval -->|Default ASCII| WriteByte["b.WriteByte(c)"]
        EscapeLiteral --> Builder["strings.Builder"]
        EscapeControl --> Builder
        EscapeOctal --> Builder
        WriteByte --> Builder
    end
```
Sources: `[pkg/protodump/proto.go:26-47]`, `[pkg/protodump/proto.go:77-81]()`

---

## Editions and Syntax Handling

Protobuf files can declare syntax via `syntax = "proto2";`, `syntax = "proto3";`, or newer edition declarations such as `edition = "2023";` as seen in test fixtures [pkg/protodump/fixtures/edition.proto:1]().

The function `editionString(d protoreflect.FileDescriptor)` inspects a file descriptor to resolve edition strings [pkg/protodump/proto.go:49-58]():
1. It converts the descriptor into a `FileDescriptorProto` using `protodesc.ToFileDescriptorProto(d)` and fetches the edition string [pkg/protodump/proto.go:50]().
2. It strips the `EDITION_` prefix (e.g., converting `EDITION_2023` to `2023`) [pkg/protodump/proto.go:51-52]().
3. It validates the remainder as a numeric string using `strconv.Atoi` before returning [pkg/protodump/proto.go:53-57]().

Sources: `[pkg/protodump/proto.go:49-58]`, `[pkg/protodump/fixtures/edition.proto:1-1]`

---

## Filename Resolution

When emitting reconstructed `.proto` files, `protodump` determines the output file path using `ProtoDefinition.Filename()` [pkg/protodump/proto.go:87-95](). 

The method inspects the `go_package` option from the underlying file descriptor proto (`pd.pb.GetOptions().GetGoPackage()`) [pkg/protodump/proto.go:88](). If a semicolon separator is present, it extracts the directory path preceding the semicolon and joins it with the base name of the descriptor path using `path.Join` [pkg/protodump/proto.go:89-94](). Otherwise, it falls back directly to `pd.descriptor.Path()` [pkg/protodump/proto.go:90-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Descriptor["FileDescriptor / FileDescriptorProto"]
    end
    subgraph "CodeEntitySpace"
        Descriptor --> Filename["pd.Filename()"]
        Filename --> GetGoPackage["pd.pb.GetOptions().GetGoPackage()"]
        GetGoPackage --> CheckIndex["strings.Index(goPackage, ';')"]
        CheckIndex -->|Found| PathJoin["path.Join(goPackage[:index], path.Base(pd.descriptor.Path()))"]
        CheckIndex -->|NotFound| DescriptorPath["pd.descriptor.Path()"]
        
        Descriptor --> editionString["editionString(d protoreflect.FileDescriptor)"]
        editionString --> ToFileDescriptorProto["protodesc.ToFileDescriptorProto(d)"]
        ToFileDescriptorProto --> GetEdition["GetEdition().String()"]
        GetEdition --> TrimPrefix["strings.TrimPrefix(edition, 'EDITION_')"]
    end
```
Sources: `[pkg/protodump/proto.go:49-58]`, `[pkg/protodump/proto.go:87-95]()`

---

