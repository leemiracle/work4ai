<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · extra page Email and Document Processing · fetched 2026-11-16 -->

# Email and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dependencies.py](refinery/lib/dependencies.py)
- [refinery/lib/ole/__init__.py](refinery/lib/ole/__init__.py)
- [refinery/lib/ole/crypto.py](refinery/lib/ole/crypto.py)
- [refinery/lib/ole/decompiler.py](refinery/lib/ole/decompiler.py)
- [refinery/lib/ole/file.py](refinery/lib/ole/file.py)
- [refinery/lib/ole/forms.py](refinery/lib/ole/forms.py)
- [refinery/lib/ole/pcode.py](refinery/lib/ole/pcode.py)
- [refinery/lib/ole/rtf.py](refinery/lib/ole/rtf.py)
- [refinery/lib/ole/vba.py](refinery/lib/ole/vba.py)
- [refinery/lib/outlook.py](refinery/lib/outlook.py)
- [refinery/lib/rtfc.py](refinery/lib/rtfc.py)
- [refinery/lib/thirdparty/xlm/__init__.py](refinery/lib/thirdparty/xlm/__init__.py)
- [refinery/lib/thirdparty/xlm/interpreter.py](refinery/lib/thirdparty/xlm/interpreter.py)
- [refinery/lib/thirdparty/xlm/model.py](refinery/lib/thirdparty/xlm/model.py)
- [refinery/lib/thirdparty/xlm/parser.py](refinery/lib/thirdparty/xlm/parser.py)
- [refinery/lib/thirdparty/xlm/wrappers.py](refinery/lib/thirdparty/xlm/wrappers.py)
- [refinery/units/formats/email.py](refinery/units/formats/email.py)
- [refinery/units/formats/office/doctxt.py](refinery/units/formats/office/doctxt.py)
- [refinery/units/formats/office/rtfc.py](refinery/units/formats/office/rtfc.py)
- [refinery/units/formats/office/vbapc.py](refinery/units/formats/office/vbapc.py)
- [refinery/units/formats/office/xlmdeobf.py](refinery/units/formats/office/xlmdeobf.py)
- [refinery/units/formats/office/xlxtr.py](refinery/units/formats/office/xlxtr.py)
- [refinery/units/formats/office/xtdoc.py](refinery/units/formats/office/xtdoc.py)
- [refinery/units/formats/office/xtrtf.py](refinery/units/formats/office/xtrtf.py)
- [refinery/units/formats/pdf.py](refinery/units/formats/pdf.py)
- [refinery/units/sinks/ppjscript.py](refinery/units/sinks/ppjscript.py)
- [test/lib/test_rtfc.py](test/lib/test_rtfc.py)
- [test/units/formats/office/test_xlmdeobf.py](test/units/formats/office/test_xlmdeobf.py)
- [test/units/formats/office/test_xlxtr.py](test/units/formats/office/test_xlxtr.py)
- [test/units/formats/office/test_xtdoc.py](test/units/formats/office/test_xtdoc.py)
- [test/units/formats/office/test_xtrtf.py](test/units/formats/office/test_xtrtf.py)
- [test/units/formats/test_email.py](test/units/formats/test_email.py)
- [test/units/formats/test_pdf.py](test/units/formats/test_pdf.py)
- [test/units/sinks/test_ppjscript.py](test/units/sinks/test_ppjscript.py)

</details>



This document covers the units responsible for processing email messages and document formats within the refinery framework. This includes extraction from Outlook message files, MIME email documents, PDF files, and Microsoft Office formats (including VBA and XLM macro processing).

## Overview

The email and document processing system provides specialized units for extracting content from common document and communication formats. The system handles both binary document formats (PDF, Outlook MSG, OLE/Compound File) and text-based formats (MIME email) while providing robust extraction of embedded macros, attachments, and metadata.

### Email Processing Architecture

```mermaid
graph TB
    subgraph "xtmail_unit"["xtmail Unit"]
        xtmail_class["xtmail"]
        handles_method["handles()"]
        unpack_method["unpack()"]
    end
    
    subgraph "outlook_processing"["Outlook Processing"]
        MsgFile_lib["refinery.lib.outlook.MsgFile"]
        get_parts_outlook["_get_parts_outlook()"]
        make_message["make_message()"]
    end
    
    subgraph "mime_processing"["MIME Processing"]
        email_parser["email.parser.Parser"]
        chardet_lib["chardet library"]
        get_parts_regular["_get_parts_regular()"]
        mimewords_unit["mimewords unit"]
    end
    
    subgraph "output_generation"["Output Generation"]
        get_headparts["_get_headparts()"]
        headers_txt["headers.txt"]
        headers_json["headers.json"]
        body_files["body files (.txt/.htm/.rtf)"]
        attachments["attachments/"]
    end
    
    xtmail_class --> handles_method
    handles_method --> unpack_method
    unpack_method --> get_parts_outlook
    unpack_method --> get_parts_regular
    
    get_parts_outlook --> MsgFile_lib
    get_parts_outlook --> make_message
    
    get_parts_regular --> email_parser
    get_parts_regular --> chardet_lib
    get_parts_regular --> mimewords_unit
    
    get_parts_outlook --> get_headparts
    get_parts_regular --> get_headparts
    get_headparts --> headers_txt
    get_headparts --> headers_json
    make_message --> body_files
    get_parts_outlook --> attachments
    get_parts_regular --> attachments
```

Sources: [refinery/units/formats/email.py:19-151](), [refinery/lib/outlook.py:1-20]()

## Email Message Processing

The `xtmail` unit provides comprehensive email processing capabilities, supporting both Microsoft Outlook message files (`.msg`) and standard MIME email documents.

### Outlook Message Processing

For Outlook `.msg` files, refinery uses a custom implementation in `refinery.lib.outlook.MsgFile`. It extracts message headers, body parts (HTML, Plain Text, RTF), and attachments recursively.

*   **Body Extraction**: The `make_message` function within `_get_parts_outlook` handles the generation of `.htm`, `.txt`, and `.rtf` body files [refinery/units/formats/email.py:61-68]().
*   **Special Item Support**: It includes specific logic for `CONTACT` (vCard-like), `APPOINTMENT`, and `MEETING` message classes, exporting them as JSON [refinery/units/formats/email.py:101-123]().
*   **Recursive Attachments**: If an attachment is itself a `MsgFile` (embedded message), it is processed recursively [refinery/units/formats/email.py:127-138]().

### MIME Document Processing

Regular MIME documents are processed using Python's built-in `email.parser.Parser`. Refinery adds:
*   **Encoding Detection**: Uses `chardet` to identify the correct codec for the raw message [refinery/units/formats/email.py:151-164]().
*   **Heuristic Decoding**: If a MIME part fails to decode, refinery attempts to carve and decode Base64 payloads manually [refinery/units/formats/email.py:183-196]().

Sources: [refinery/units/formats/email.py:58-145](), [refinery/units/formats/email.py:151-200]()

## Office Document and Macro Analysis

Refinery provides a suite of tools for analyzing Microsoft Office documents, focusing on content extraction and macro deobfuscation.

### VBA P-Code Decompilation

The `vbapc` unit handles "VBA Code Stomping" scenarios where the source code in an Office document is modified to hide the actual functionality executed via compiled p-code.

```mermaid
graph TD
    subgraph "VBA_Pipeline"["VBA Analysis Pipeline"]
        doc_input["Office Document (OLE)"]
        vbapc_unit["vbapc Unit"]
        PCodeDisassembler["PCodeDisassembler"]
        PCodeParser["PCodeParser (Decompiler)"]
        output_vba["Decompiled VBA Source"]
    end

    subgraph "Code_Entities"["Code Entities"]
        PCodeDis_class["refinery.lib.ole.pcode.PCodeDisassembler"]
        VBADecompiler_class["refinery.lib.ole.decompiler.VBADecompiler"]
        VBAStack_class["refinery.lib.ole.decompiler.VBAStack"]
    end

    doc_input --> vbapc_unit
    vbapc_unit --> PCodeDis_class
    PCodeDis_class --> PCodeParser
    PCodeParser --> VBADecompiler_class
    VBADecompiler_class --> VBAStack_class
    VBADecompiler_class --> output_vba
```

Sources: [refinery/units/formats/office/vbapc.py:8-42](), [refinery/lib/ole/pcode.py:1-77](), [refinery/lib/ole/decompiler.py:1-112]()

*   **`vbapc`**: Extracts and decompiles VBA macro p-code. Use `-R` for raw disassembly [refinery/units/formats/office/vbapc.py:8-27]().
*   **`PCodeDisassembler`**: Iterates through OLE streams to find VBA projects and disassemble opcodes [refinery/lib/ole/pcode.py:30-77]().
*   **`VBADecompiler`**: Reconstructs VBA source text by executing opcodes against a `VBAStack` [refinery/lib/ole/decompiler.py:107-156]().

### Excel XLM (V4.0) Macro Deobfuscation

The `xlmdeobf` unit emulates Excel 4.0 macros, which are often used in malicious documents to bypass traditional VBA analysis.

*   **Emulation**: Uses `XLMInterpreter` to step through formulas and resolve obfuscated values [refinery/units/formats/office/xlmdeobf.py:133-147]().
*   **Extraction**: Can also be used in "extract-only" mode (`-x`) to simply dump cell formulas without emulation [refinery/units/formats/office/xlmdeobf.py:120-131]().

Sources: [refinery/units/formats/office/xlmdeobf.py:7-66](), [refinery/units/formats/office/xlmdeobf.py:106-150]()

### Document Text and Stream Extraction

*   **`doctxt`**: Extracts text body from `.doc` (OLE), `.docx` (OOXML), and `.odt` formats. It parses the internal XML structure (e.g., `word/document.xml`) or the OLE `WordDocument` stream [refinery/units/formats/office/doctxt.py:21-54]().
*   **`xtdoc`**: A general-purpose OLE/Zip extractor for Office files. It handles MSI-style name encoding via `convert_msi_name` [refinery/units/formats/office/xtdoc.py:10-47]().
*   **`xlxtr`**: Specialized Excel data extractor supporting `.xls`, `.xlsx`, and `.xlsb`. It abstracts over multiple libraries (`openpyxl`, `xlrd2`, `pyxlsb2`) via the `Workbook` wrapper [refinery/units/formats/office/xlxtr.py:140-180]().

## PDF Document Processing

The `xtpdf` unit extracts objects and embedded content from PDF documents. It primarily utilizes `pikepdf` for tree walking and `pymupdf` (MuPDF) for rendering or password handling.

### PDF Extraction Architecture

```mermaid
graph TB
    subgraph "PDF_Logic"["PDF Logic Space"]
        xtpdf_unit["xtpdf Unit"]
        mu_open["MuPDF Authentication"]
        pike_walk["PikePDF Tree Walk"]
        object_extract["Object Extraction"]
    end

    subgraph "PDF_Entities"["PDF Code Entities"]
        xtpdf_class["refinery.units.formats.pdf.xtpdf"]
        mupdf_lib["refinery.units.formats.pdf.xtpdf._mupdf"]
        pikepdf_lib["refinery.units.formats.pdf.xtpdf._pikepdf"]
        walk_pike_fn["_walk_pike()"]
        UnpackResult_obj["UnpackResult"]
    end

    xtpdf_unit --> xtpdf_class
    xtpdf_class --> mupdf_lib
    xtpdf_class --> pikepdf_lib
    xtpdf_class --> mu_open
    mu_open --> walk_pike_fn
    walk_pike_fn --> object_extract
    object_extract --> UnpackResult_obj
```

Sources: [refinery/units/formats/pdf.py:24-46](), [refinery/units/formats/pdf.py:192-214]()

*   **Object Walking**: The `_walk_pike` method recursively traverses the PDF dictionary and array structures, resolving indirect objects and handling cycles via a `memo` list [refinery/units/formats/pdf.py:132-155]().
*   **Stream Handling**: Extracts raw stream buffers (e.g., FlateDecode streams) and attempts to convert metadata dictionaries to JSON [refinery/units/formats/pdf.py:156-191]().
*   **Encryption**: Supports password-protected PDFs via the `--pwd` argument, using MuPDF for authentication [refinery/units/formats/pdf.py:198-205]().

Sources: [refinery/units/formats/pdf.py:132-214]()

## Summary of Units

| Unit | Description | Key Dependencies |
| :--- | :--- | :--- |
| `xtmail` | Extracts headers, body, and attachments from MSG and MIME. | `refinery.lib.outlook`, `email.parser` |
| `xtpdf` | Extracts objects and embedded files from PDF documents. | `pikepdf`, `pymupdf` |
| `doctxt` | Extracts text content from Word and OpenDocument files. | `defusedxml`, `refinery.lib.ole.file` |
| `xtdoc` | General OLE/Zip extractor for Office documents. | `refinery.lib.ole.file`, `xtzip` |
| `vbapc` | Decompiles VBA p-code (handles code stomping). | `refinery.lib.ole.pcode`, `refinery.lib.ole.decompiler` |
| `xlmdeobf` | Deobfuscates and emulates Excel 4.0 macros. | `refinery.lib.thirdparty.xlm` |
| `xlxtr` | Extracts data from Excel sheets (XLS, XLSX, XLSB). | `openpyxl`, `xlrd2`, `pyxlsb2` |
| `rtfc` | Processes and cleans RTF documents. | `refinery.lib.rtfc` |

Sources: [refinery/units/formats/email.py:19-23](), [refinery/units/formats/pdf.py:24-27](), [refinery/units/formats/office/doctxt.py:21-25](), [refinery/units/formats/office/vbapc.py:8-16](), [refinery/units/formats/office/xlmdeobf.py:7-11]()

---

