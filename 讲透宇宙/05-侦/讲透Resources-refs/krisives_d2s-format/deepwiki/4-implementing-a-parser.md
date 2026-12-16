<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · page 4 Implementing a Parser · fetched 2026-11-16 -->

# Implementing a Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The purpose of this section is to provide practical guidance derived from the binary specification for building reliable readers and writers for Diablo II `.d2s` save files. Because the format mixes byte-aligned structures (such as the 765-byte fixed header) with unaligned, bit-packed streams (such as stats and item lists), parser implementation requires specialized techniques. 

For full details on sub-topics, see the respective child pages:
- [Bit-Level Reading Techniques](#4.1)
- [Writing Valid Save Files](#4.2)
- [Known Gaps and Contributing](#4.3)

Sources: `README.md:1-20`

## Bit-Level Reading Techniques

Parsing `.d2s` files requires transitioning from byte-aligned reads in the header to arbitrary bit-offset reading in variable-length sections like stats and item lists. Parsers must handle LSB-first (Least Significant Bit) bitfield extractions to correctly interpret items, modifiers, and stats.

For details, see [Bit-Level Reading Techniques](#4.1).

```mermaid
graph TD
    A["ReadHeaderBytes"] --> B["Read765ByteHeader"]
    B --> C["ExtractStatsBitstream"]
    C --> D["ReadUnalignedBitfields"]
    D --> E["ParseItemList"]
    
    sub:CodeEntities ["Code Entity Space"]
    class A,B,C,D,E codeNode;
```
*Figure 1: Transitioning from header byte-alignment to bit-level item and stat parsing.*

Sources: `README.md:18-57`

## Writing Valid Save Files

Round-trip serialization requires strict adherence to binary layout rules. When modifying save data, parsers must recalculate the file size and update the 32-bit rolling checksum located at byte offset `0x0C`. Diablo II validates this checksum upon loading and will reject the save file if it is corrupted or mismatched.

To compute the checksum, the parser must temporarily zero out the 4-byte checksum field (`README.md:71-73`), iterate through the byte array using the rolling shift algorithm, and write the resulting 32-bit integer back in little-endian byte order (`README.md:92-146`).

For details, see [Writing Valid Save Files](#4.2).

```mermaid
graph TD
    A["readSafeFile"] --> B["ZeroChecksumBytes12To15"]
    B --> C["calculateSum"]
    C --> D["littleToBigEndian"]
    D --> E["writeCheckSumToSafeFile"]

    sub:Serialization ["Save File Round-Trip"]
```
*Figure 2: Checksum recalculation flow using functions from JavaScript and Go reference implementations.*

Sources: `README.md:71-146`

## Known Gaps and Contributing

Certain regions of the `.d2s` format remain incompletely documented or marked as `TODO` within the specification. These include active weapon configurations, hotkey mappings, quest flags, NPC interaction blocks, and specific item properties like low-quality or socket attributes (`README.md:27, 38, 181-235`).

Because the specification relies heavily on community contributions and reverse-engineering efforts (such as external Go and JavaScript implementations), parsers should gracefully handle unknown padding or reserved bytes.

For details, see [Known Gaps and Contributing](#4.3).

Sources: `README.md:27-38`, `README.md:181-235`

---

