# ROFL v2 transport format

RoflLens treats a replay as an immutable byte sequence and validates every
offset before reading it.

## Container

The file begins with the `RIOT` magic, format version, client version, protocol
digest fields, and a header-size boundary. The final four bytes encode the
metadata JSON length. Immediately before metadata is a 256-byte signature. The
remaining region between the header and signature consists of 17-byte chunk
headers followed by raw or Zstandard-compressed bodies.

Each chunk records its ID, slot, stream ID, expected uncompressed size, and
stored compressed size. A zero compressed size means the body is raw. Decoded
length must match the declared raw size.

## Network blocks

Decoded chunks contain marker-framed network blocks. Markers select absolute or
relative time, a new or reused packet ID, absolute or delta param values, and an
8-bit or 32-bit payload length. RoflLens carries the stream, chunk ID, block
offset, timestamp, packet ID, param, and payload length into every record.

Payload bytes are not copied unless requested. Truncated markers, non-finite
timestamps, out-of-range lengths, bad chunk boundaries, and decompression-size
mismatches produce typed `RoflParseError` failures with offsets and context.

See [research-notes.zh-CN.md](research-notes.zh-CN.md) for byte layouts,
validation counts, and the derivation history.
