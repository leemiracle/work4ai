<!-- source: DeepWiki mcp.deepwiki.com · repo Rob--W/crxviewer · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asn1lite.js](src/asn1lite.js)
- [src/crxviewer.js](src/crxviewer.js)
- [src/cws_pattern.js](src/cws_pattern.js)
- [src/domain-fronter.js](src/domain-fronter.js)
- [src/lib/crx-to-zip.js](src/lib/crx-to-zip.js)
- [src/mozcose.js](src/mozcose.js)
- [src/popup.html](src/popup.html)
- [src/test-asn1.html](src/test-asn1.html)

</details>



This page serves as a comprehensive glossary for the CRX Viewer project, defining codebase-specific terms, architectural abbreviations, domain concepts, and technical acronyms used across the extension source code and documentation.

## Term Definitions and Code Pointers

| Term / Concept | Description | Code Pointers |
| --- | --- | --- |
| **CRX** | The file format used by Google Chrome (and Chromium-based browsers) for distributing and installing browser extensions. It encapsulates a zip archive with prepended header metadata (`Cr24`, CRX2, or CRX3). | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:16-93]() |
| **XPI** | Cross-Platform Installer; the file format used by Mozilla Firefox and other Gecko-based browsers (and Thunderbird) for extensions, which is structurally a standard ZIP archive. | `src/cws_pattern.js` [src/cws_pattern.js:78-104]() |
| **NEX** | Opera's legacy extension format (similar to CRX files used by Chromium). Supported via specialized installation triggers and viewers. | `src/crxviewer.js` [src/crxviewer.js:175-180](), `src/popup.html` [src/popup.html:50-52]() |
| **CWS** | Chrome Web Store, the official marketplace for Google Chrome extensions. The application parses its URLs to extract extension IDs and fetch CRX download links. | `src/cws_pattern.js` [src/cws_pattern.js:18-25]() |
| **AMO** | Add-ons Mozilla Organization (`addons.mozilla.org`), the official repository for Firefox extensions and themes. | `src/cws_pattern.js` [src/cws_pattern.js:38-51]() |
| **ATN** | Add-ons Thunderbird Network (`addons.thunderbird.net`), the official extension marketplace for Thunderbird add-ons. | `src/cws_pattern.js` [src/cws_pattern.js:53-59]() |
| **MEA** | Microsoft Edge Addons store, the repository for Microsoft Edge browser extensions. | `src/cws_pattern.js` [src/cws_pattern.js:27-30]() |
| **OWS** | Opera Add-ons Store (`addons.opera.com`), the marketplace gallery for Opera browser extensions. | `src/cws_pattern.js` [src/cws_pattern.js:32-36]() |
| **COSE** | CBOR Object Signing and Encryption. Used in modern Mozilla XPI/signed extension packages to encapsulate signatures and cryptographic keys. | `src/mozcose.js` [src/mozcose.js:105-148]() |
| **EOCD** | End of Central Directory record in ZIP archives, marking the logical end of the central directory structure. | `src/crxviewer.js` |
| **Domain Fronting** | A networking technique that hides the true destination host of an HTTPS request by using a permitted front domain in the SNI/TLS handshake while specifying the target host in the HTTP `Host` header. Used in CRX Viewer to bypass restrictive fetch policies on Mozilla domains. | `src/domain-fronter.js` [src/domain-fronter.js:5-117]() |
| **Page Action** | A browser extension action that appears inside the address bar (or toolbar) contextually based on the current page URL rather than globally for all pages. | `src/cws_pattern.js` [src/cws_pattern.js:61-67]() |
| **DeclarativeContent** | A legacy extension API used to take actions (such as showing a page action) based on URL patterns or CSS selectors without requiring content script injection into every page. | `src/cws_pattern.js` [src/cws_pattern.js:64-64]() |
| **Generic Type** | A high-level file categorization classification (`code`, `markup`, `images`, `locales`, `misc`) derived from file extensions and paths to allow bulk filtering in the UI file list. | `src/crxviewer.js` [src/crxviewer.js:127-163]() |
| **gcount** | Generic type count; the numerical badge indicator shown next to file filter checkboxes representing how many files match a specific generic type category. | `src/crxviewer.js` [src/crxviewer.js:117-123]() |
| **Content Verifier** | Logic verifying package signatures, public keys, and cryptographic hashes (`sha256`, `spark-md5`) associated with extension packages. | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:44-61]() |
| **Embedded Zip** | A scenario where a file extraction step encounters a nested container (such as a CRX file wrapped inside another CRX structure or nested archive fragment). | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:63-84]() |
| **Advanced Opener** | The background or utility routing logic that intercepts store navigation requests and launches the viewer interface with parsed parameters. | `src/crxviewer.js` [src/crxviewer.js:125-125]() |
| **Platform ID** | A numeric identifier representing target operating systems or CPU architectures used when querying platform-specific builds from marketplaces like AMO. | `src/cws_pattern.js` [src/cws_pattern.js:84-100]() |

Sources: `src/crxviewer.js`, `src/cws_pattern.js`, `src/lib/crx-to-zip.js`, `src/domain-fronter.js`, `src/mozcose.js`, `src/popup.html`

---

## Architecture-to-Code Mapping

The following diagram bridges the natural language concepts of external marketplaces and internal processing layers to their corresponding code entities within the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CWS["Chrome Web Store"]
        AMO["Mozilla Add-ons"]
        CRX["CRX Binary Container"]
        COSE["COSE Signature"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CWS_P["cws_pattern.js / get_crx_url()"]
        AMO_P["cws_pattern.js / get_xpi_url()"]
        CRX_Z["crx-to-zip.js / CRXtoZIP()"]
        MOZ_C["mozcose.js / parseMozCOSE()"]
    end

    CWS --> CWS_P
    AMO --> AMO_P
    CRX --> CRX_Z
    COSE --> MOZ_C
```

Sources: `src/cws_pattern.js`, `src/lib/crx-to-zip.js`, `src/mozcose.js`

---

## Security & Parsing Pipeline Concepts

```mermaid
graph LR
    subgraph Parsing ["Parsing Workflow"]
        RawFile["Raw ArrayBuffer"] --> CheckHeader{"Check Header"}
        CheckHeader -->|Cr24 / CRX2 / CRX3| ParseCRX["cr-to-zip.js"]
        CheckHeader -->|CBOR Tag 98| ParseCOSE["mozcose.js"]
        CheckHeader -->|DER TLV| ParseASN1["asn1lite.js"]
    end

    ParseCRX --> ExtractZip["zip.js Archive Extraction"]
    ParseCOSE --> ExtractCert["Extract DER Certificate"]
    ExtractCert --> ParseASN1
```

Sources: `src/lib/crx-to-zip.js`, `src/mozcose.js`, `src/asn1lite.js`