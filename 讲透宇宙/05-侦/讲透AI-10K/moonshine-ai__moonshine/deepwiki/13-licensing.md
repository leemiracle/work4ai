<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 13 Licensing · fetched 2026-11-19 -->

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page describes the licensing terms that apply to the Moonshine Voice codebase and its models. It covers which license applies to each component, the terms for non-commercial and commercial use, attribution requirements, and per-model licensing distinctions. For information on downloading models, see [Model Management](#4.6).

---

## Component Licensing Summary

The repository is split into three distinct licensing categories:

| Component | License |
|---|---|
| Source code (excluding `core/third-party`) | MIT License |
| English-language models | MIT License |
| Non-English-language models | Moonshine Community License |
| `core/third-party` source | Per-project open source licenses |

Sources: [LICENSE:1-8](), [README.md:762-766]()

---

## MIT License (Code and English Models)

The following are released under the standard MIT License:

- All source code in the repository except the contents of `core/third-party/`
- All English-language model files (ONNX/ORT weights and tokenizer)

Copyright is held by **Useful Sensors, Inc. (dba Moonshine AI)**.

The MIT License grants permission to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software without restriction, subject to including the copyright notice in all copies.

Sources: [LICENSE:10-33](), [README.md:762-764]()

---

## Moonshine Community License (Non-English Models)

Models for all non-English languages (Arabic, Japanese, Korean, Mandarin, Spanish, Ukrainian, Vietnamese) are released under the **Moonshine AI Community License Agreement** (last updated June 15, 2025). This license has three tiers based on use type and revenue.

### License Tiers

The diagram below maps the three license tiers to the conditions that apply to each:

**Moonshine Community License Decision Flow**

```mermaid
flowchart TD
    A["Using Moonshine AI Materials"] --> B{"Primary purpose?"}
    B --> C["Research or Non-Commercial\n(personal, hobbyist, evaluation)"]
    B --> D["Commercial Purpose\n(product, service, internal business ops)"]
    C --> E["Section II: Research &\nNon-Commercial License\nFree, no registration required"]
    D --> F{"Annual revenue\nof You + Affiliates?"}
    F --> G["Under USD $1,000,000"]
    F --> H["USD $1,000,000 or more"]
    G --> I["Section III: Commercial License\nFree, must register at\nmoonshine.ai/community-license"]
    H --> J["License automatically terminates\nMust obtain enterprise license\nfrom moonshine.ai/enterprise"]
```

Sources: [LICENSE:36-106]()

### Definitions

| Term | Meaning |
|---|---|
| **Research Purpose** | Academic or scientific advancement; not primarily intended for commercial advantage |
| **Non-Commercial Purpose** | Personal/hobbyist use, evaluation, or testing; not primarily for commercial advantage |
| **Commercial Purpose** | Creating/modifying/distributing products or services, including hosted services, APIs, and internal business operations |
| **Derivative Works** | Any derivative work of the Moonshine AI Materials including fine-tuned and LoRA models; does _not_ include model outputs |
| **Affiliate** | Any entity under >50% common ownership or control |

Sources: [LICENSE:186-212]()

---

## Per-Model Licensing Reference

The following table maps each model variant to its applicable license. For the full list of model variants and architectures, see [Model Variants](#8).

| Language | Architecture | License |
|---|---|---|
| English | Tiny | MIT |
| English | Tiny Streaming | MIT |
| English | Base | MIT |
| English | Small Streaming | MIT |
| English | Medium Streaming | MIT |
| Arabic | Base | Moonshine Community License |
| Japanese | Base | Moonshine Community License |
| Korean | Tiny | Moonshine Community License |
| Mandarin | Base | Moonshine Community License |
| Spanish | Base | Moonshine Community License |
| Ukrainian | Base | Moonshine Community License |
| Vietnamese | Base | Moonshine Community License |

Sources: [README.md:762-765](), [LICENSE:1-8]()

---

## License Structure in the Repository

The diagram below shows which paths in the repository are covered by which license, mapping directly to file system locations.

**Repository Path to License Mapping**

```mermaid
graph TD
    root["moonshine/ (repo root)"]
    root --> code["Source code\npython/, swift/, android/,\ncore/ (excl. third-party)"]
    root --> third_party["core/third-party/\n(per-subfolder LICENSE files)"]
    root --> models_en["English model files\n(encoder_model.ort,\ndecoder_model_merged.ort,\ntokenizer.bin)"]
    root --> models_nonen["Non-English model files\n(Arabic, Japanese, Korean,\nMandarin, Spanish, Ukrainian,\nVietnamese)"]
    root --> LICENSE_file["LICENSE\n(this file contains both\nSection 1 MIT and\nSection 2 Community)"]

    code -->|"Section 1"| mit["MIT License\nCopyright 2025\nUseful Sensors, Inc.\n(dba Moonshine AI)"]
    models_en -->|"Section 1"| mit
    models_nonen -->|"Section 2"| community["Moonshine Community License"]
    third_party --> third_party_lic["Individual project licenses\n(see each subfolder)"]
```

Sources: [LICENSE:1-8](), [README.md:762-766]()

---

## Commercial Use Requirements

If you use non-English models for a **Commercial Purpose** with annual revenue under $1,000,000:

1. **Register** at `https://moonshine.ai/community-license`
2. Follow the **distribution and attribution** requirements (see below)

If annual revenue exceeds $1,000,000 at any time (individually or in aggregate with affiliates), all licenses under this Agreement terminate automatically. An enterprise license must be requested from `https://moonshine.ai/enterprise`.

Sources: [LICENSE:83-106]()

---

## Attribution Requirements

When distributing or making available the Moonshine AI Materials or any Derivative Works, you must:

1. Provide a copy of the Moonshine AI Community License Agreement to the third party.
2. Include the following notice in a `Notice` text file:

   ```
   This Moonshine AI Model is licensed under the Moonshine AI Community License,
   Copyright © Moonshine AI Ltd. All Rights Reserved
   ```

3. Prominently display **"Powered by Moonshine AI"** on a related website, user interface, blog post, about page, or product documentation.

Sources: [LICENSE:110-124]()

---

## Key Restrictions

| Restriction | Detail |
|---|---|
| No trademark use | You may not use Moonshine AI's name or marks beyond what Section IV(a) requires |
| No training competing foundational models | You may not use Materials or outputs to create or improve any foundational generative AI model (excluding the Models or Derivative Works themselves) |
| Compliance with AUP | Use must adhere to the Moonshine AI Acceptable Use Policy at `moonshine.ai/use-policy` |
| Trade Control Laws | Use must comply with applicable U.S. and non-U.S. export control and trade sanctions laws |

Sources: [LICENSE:124-135]()

---

## Third-Party Code Licenses

The `core/third-party/` directory contains vendored open source libraries, each governed by their own license. Per the `LICENSE` file, each subfolder contains a `LICENSE` file from the originating project. Refer to those individual files for their specific terms.

Notable third-party dependencies acknowledged in `README.md` include:

- **ONNX Runtime** — Microsoft (MIT License)
- **Silero VAD** — Alexander Veysov
- **DocTest** — Viktor Kirilov
- **UTF8 CPP** — Nemanja Trifunovic

Sources: [LICENSE:1-4](), [README.md:749-758](), [README.md:766]()

---

## Warranty and Liability Disclaimers

Both the MIT License and the Moonshine Community License include standard disclaimer language:

- All materials are provided **"AS IS"** without any warranty of title, non-infringement, merchantability, or fitness for purpose.
- Moonshine AI and its affiliates are **not liable** for any lost profits or direct, indirect, special, consequential, incidental, exemplary, or punitive damages arising from this Agreement.
- The Agreement is **governed by the laws of California, USA**.

Sources: [LICENSE:159-185]()