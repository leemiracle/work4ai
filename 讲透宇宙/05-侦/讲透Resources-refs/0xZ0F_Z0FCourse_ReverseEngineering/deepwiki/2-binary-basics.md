<!-- source: DeepWiki mcp.deepwiki.com · repo 0xZ0F/Z0FCourse_ReverseEngineering · page 2 Binary Basics · fetched 2026-11-16 -->

# Binary Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 2 - BinaryBasics/2.0 BinaryBasics.md](Chapter 2 - BinaryBasics/2.0 BinaryBasics.md)
- [Chapter 2 - BinaryBasics/2.1 NumberSystems.md](Chapter 2 - BinaryBasics/2.1 NumberSystems.md)
- [Chapter 2 - BinaryBasics/2.2 ASCII.md](Chapter 2 - BinaryBasics/2.2 ASCII.md)
- [Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md](Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md)
- [Chapter 2 - BinaryBasics/2.6 Mindset.md](Chapter 2 - BinaryBasics/2.6 Mindset.md)
- [Chapter 2 - BinaryBasics/[ignore]/NumsCorrect.png](Chapter 2 - BinaryBasics/[ignore]/NumsCorrect.png)
- [Chapter 2 - BinaryBasics/[ignore]/NumsRainbow.png](Chapter 2 - BinaryBasics/[ignore]/NumsRainbow.png)
- [Chapter 2 - BinaryBasics/[ignore]/NumsRed.png](Chapter 2 - BinaryBasics/[ignore]/NumsRed.png)
- [FilesNeeded/FilesNeeded.md](FilesNeeded/FilesNeeded.md)

</details>



This page provides a comprehensive overview of fundamental binary concepts essential for reverse engineering. Understanding these basic principles is critical before diving into assembly language and advanced reverse engineering techniques. This document covers number systems, data representation, bits and bytes, and the logical mindset required when working with computers at a low level.

For information about assembly language concepts, see [Assembly Language](#3).

## Number Systems

Computers use different numerical bases to represent data. Understanding how to convert between these systems is fundamental to reverse engineering.

### Decimal (Base 10)

The decimal system is what humans typically use in everyday life. It uses 10 digits (0-9) to represent numbers.

Example: 243 in base 10
- 243 = (10² × 2) + (10¹ × 4) + (10⁰ × 3) = 200 + 40 + 3

Decimal numbers are sometimes denoted with a suffix 'd' (e.g., 12d) or without any special notation.

Sources: Chapter 2 - BinaryBasics/2.1 NumberSystems.md

### Binary (Base 2)

Binary is the fundamental number system used by computers. It uses only two digits (0 and 1) to represent numbers.

Example: 101 in binary
- 101b = (2² × 1) + (2¹ × 0) + (2⁰ × 1) = 4 + 0 + 1 = 5d

Binary numbers are typically denoted with a suffix 'b' (e.g., 1010b) or padded with leading zeros.

Common powers of 2:

| Power | Value |
|-------|-------|
| 2⁰    | 1     |
| 2¹    | 2     |
| 2²    | 4     |
| 2³    | 8     |
| 2⁴    | 16    |
| 2⁵    | 32    |
| 2⁶    | 64    |
| 2⁷    | 128   |
| 2⁸    | 256   |
| 2⁹    | 512   |
| 2¹⁰   | 1024  |

Sources: Chapter 2 - BinaryBasics/2.1 NumberSystems.md

### Hexadecimal (Base 16)

Hexadecimal uses 16 digits (0-9 and A-F where A=10, B=11, ..., F=15) to represent numbers. It's commonly used in reverse engineering because it provides a more compact way to represent binary data.

Example: 0x4A in hexadecimal
- 0x4A = (16¹ × 4) + (16⁰ × 10) = 64 + 10 = 74d

Hexadecimal numbers are typically denoted with a prefix '0x' (e.g., 0xFF) or suffix 'h' (e.g., FFh).

Sources: Chapter 2 - BinaryBasics/2.1 NumberSystems.md

### Number System Conversion Workflow

```mermaid
flowchart LR
    B["Binary (Base 2)"]
    D["Decimal (Base 10)"]
    H["Hexadecimal (Base 16)"]
    
    B -->|"4 bits = 1 hex digit"| H
    H -->|"1 hex digit = 4 bits"| B
    B -->|"Convert by powers of 2"| D
    D -->|"Convert to powers of 2"| B
    H -->|"Convert by powers of 16"| D
    D -->|"Convert to powers of 16"| H
```

Sources: Chapter 2 - BinaryBasics/2.1 NumberSystems.md

### Prefixes and Suffixes for Number Representation

To distinguish between different number systems, various prefixes and suffixes are used:

| Number System | Common Notations | Examples |
|---------------|------------------|----------|
| Decimal       | d or nothing     | 12d, 12  |
| Binary        | b or padding with 0s | 101b, 00101 |
| Hexadecimal   | 0x prefix or h suffix | 0x12, 12h |
| Hexadecimal (byte format) | \x prefix | \x12\x45\x21 |

The \x prefix is typically used per-byte in hexadecimal, where two hexadecimal digits make one byte.

Sources: Chapter 2 - BinaryBasics/2.1 NumberSystems.md

## Data Representation

### ASCII

Computers only understand numbers, so text is represented through numerical values using standards like ASCII (American Standard Code for Information Interchange).

Example: The letter "A" is represented as 0x41 (65 in decimal) in ASCII.

When 0x41414141 is interpreted as ASCII, it represents "AAAA". The same data could be interpreted differently depending on context:
- As a memory address: 0x41414141
- As ASCII text: "AAAA"

This concept of interpretation is fundamental in reverse engineering.

Sources: Chapter 2 - BinaryBasics/2.2 ASCII.md

### Data Size Hierarchy

```mermaid
flowchart TD
    bit["Bit (1 binary digit: 0 or 1)"]
    nibble["Nibble (4 bits)"]
    byte["Byte (8 bits)"]
    word["Word (2 bytes/16 bits)"]
    dword["DWORD (4 bytes/32 bits)"]
    qword["QWORD (8 bytes/64 bits)"]
    
    bit -->|"4 bits = 1 nibble"| nibble
    nibble -->|"2 nibbles = 1 byte"| byte
    byte -->|"2 bytes = 1 word"| word
    word -->|"2 words = 1 DWORD"| dword
    dword -->|"2 DWORDs = 1 QWORD"| qword
```

Sources: Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md

### Signed vs. Unsigned Numbers

- **Signed Numbers**: Can represent both positive and negative values
- **Unsigned Numbers**: Can only represent positive values (starting from 0)

In signed numbers, one bit (typically the most significant bit) is used to indicate whether the number is positive or negative. This is why signed numbers have a smaller positive range than unsigned numbers of the same bit length.

Sources: Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md

### Data Type Sizes and Ranges

Common data types and their sizes:

| Data Type | Size | Range (Signed) | Range (Unsigned) |
|-----------|------|----------------|------------------|
| Char      | 1 byte | -128 to 127    | 0 to 255         |
| Int (16-bit) | 2 bytes | -32,768 to 32,767 | 0 to 65,535 |
| Int (32-bit) | 4 bytes | -2,147,483,648 to 2,147,483,647 | 0 to 4,294,967,295 |
| Int (64-bit) | 8 bytes | -9,223,372,036,854,775,808 to 9,223,372,036,854,775,807 | 0 to 18,446,744,073,709,551,615 |
| Bool      | 1 byte | N/A (true/false) | N/A (true/false) |

Note: Although a boolean value only needs 1 bit (0 or 1), it typically occupies a full byte due to memory alignment constraints in most systems.

Sources: Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md

### Significance of Digits

The significance of a digit refers to its value contribution to the number:
- Most significant digit/bit (MSD/MSB): Has the highest place value (leftmost)
- Least significant digit/bit (LSD/LSB): Has the lowest place value (rightmost)

Example: In the decimal number 124
- Most significant digit: 1 (represents 100)
- Least significant digit: 4 (represents 4)

This concept is crucial in reverse engineering when examining memory and register values.

Sources: Chapter 2 - BinaryBasics/2.3 BitsAndBytes.md

## Bitwise Operations

Bitwise operations manipulate individual bits within a binary number. These operations are fundamental in low-level programming and reverse engineering.

### Common Bitwise Operations

```mermaid
flowchart TD
    A["Bitwise Operations"]
    AND["AND (&)"]
    OR["OR (|)"]
    XOR["XOR (^)"]
    NOT["NOT (~)"]
    SHL["Left Shift (<<)"]
    SHR["Right Shift (>>)"]
    
    A --> AND
    A --> OR
    A --> XOR
    A --> NOT
    A --> SHL
    A --> SHR
    
    AND --> AND_EX["1 & 1 = 1\n1 & 0 = 0\n0 & 1 = 0\n0 & 0 = 0"]
    OR --> OR_EX["1 | 1 = 1\n1 | 0 = 1\n0 | 1 = 1\n0 | 0 = 0"]
    XOR --> XOR_EX["1 ^ 1 = 0\n1 ^ 0 = 1\n0 ^ 1 = 1\n0 ^ 0 = 0"]
    NOT --> NOT_EX["~1 = 0\n~0 = 1"]
    SHL --> SHL_EX["1 << 1 = 2\n1 << 2 = 4"]
    SHR --> SHR_EX["4 >> 1 = 2\n4 >> 2 = 1"]
```

## Computer Logic and Mindset

### Computers Are Literal

Computers operate with pure logic and don't make assumptions. Consider a rule: "Write numbers 1-10 and make all even numbers red."

This could result in multiple valid interpretations:
1. Only even numbers are red, all odd numbers are black
2. Even numbers are red, odd numbers can be any color
3. Even numbers are red, but not all numbers need to be displayed

The computer follows the exact rules given, not implied ones. This mindset is crucial for reverse engineering, where you must interpret exactly what the code is doing without making assumptions.

Sources: Chapter 2 - BinaryBasics/2.6 Mindset.md

### What is a Protocol?

A protocol is a template that specifies where different pieces of data are located within a larger data structure. Protocols allow computers to understand and parse complex data.

Example protocol:
```
BIRTHDAY(MMDDYYYY)NAME/NumOfChildren/HomeAddress
```

This protocol tells the computer that:
1. The first 8 characters represent a birthdate
2. Characters after the birthdate until the first '/' represent a name
3. Characters between the first and second '/' represent number of children
4. All remaining characters after the second '/' represent a home address

Example data: `01011990JohnDoe/0/123MainSt`

Understanding protocols is essential in reverse engineering as you often need to interpret data structures without documentation.

Sources: Chapter 2 - BinaryBasics/2.6 Mindset.md

### Data Interpretation in Reverse Engineering

```mermaid
flowchart LR
    RawData["Raw Data\n(0x41414141)"]
    
    RawData -->|"Interpreted as ASCII"| Text["Text\n(AAAA)"]
    RawData -->|"Interpreted as Memory Address"| Address["Address\n(0x41414141)"]
    RawData -->|"Interpreted as Decimal"| Decimal["Decimal\n(1094795585)"]
    RawData -->|"Interpreted as Instructions"| Code["Assembly Code"]
    
    Text -->|"Reverse Engineer"| Understanding["Understanding\nof Data Purpose"]
    Address -->|"Reverse Engineer"| Understanding
    Decimal -->|"Reverse Engineer"| Understanding
    Code -->|"Reverse Engineer"| Understanding
```

Sources: Chapter 2 - BinaryBasics/2.2 ASCII.md, Chapter 2 - BinaryBasics/2.6 Mindset.md

### Equality in Computing

Computers determine equality through simple operations. To check if two values are equal, a computer simply subtracts one from the other. If the result is zero, they're equal.

This methodology extends to all comparison operations:
- Equal: Subtraction equals zero
- Greater than: Subtraction results in a positive number
- Less than: Subtraction results in a negative number

This simple approach demonstrates how fundamental operations drive even complex logical decisions in computing. When reverse engineering, understanding these basic comparison operations helps decode conditional logic in programs.

Sources: Chapter 2 - BinaryBasics/2.6 Mindset.md

---

