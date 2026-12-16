<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 10 License and Credits · fetched 2026-11-25 -->

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/img/rhasspy25-noborder.png](docs/img/rhasspy25-noborder.png)
- [docs/img/rhasspy25-noborder.svg](docs/img/rhasspy25-noborder.svg)
- [docs/img/rhasspy25.png](docs/img/rhasspy25.png)
- [docs/img/rhasspy25.svg](docs/img/rhasspy25.svg)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides comprehensive information about the licensing of Rhasspy and its components, as well as credits to the tools, libraries, and people that contribute to the Rhasspy ecosystem. For information about contributing to the project, see [Contributing](#9.4).

## Rhasspy License

Rhasspy itself is licensed under the MIT license, which is a permissive open-source license that allows for free use, modification, distribution, and private use of the software.

### MIT License

Copyright 2020-2021 Michael Hansen

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Sources: [docs/license.md]()

## Rhasspy Component Architecture and Licensing

### Component Licensing Diagram

```mermaid
graph TD
    subgraph "Rhasspy Core Components"
        RhasspyCore["rhasspy (MIT)"]
        RhasspyProfile["rhasspy-profile (MIT)"]
        RhasspyServer["rhasspy-server-hermes (MIT)"]
        RhasspyHermes["rhasspy-hermes (MIT)"]
        RhasspySupervisor["rhasspy-supervisor (MIT)"]
    end

    subgraph "Speech to Text"
        ASR["rhasspy-asr (MIT)"]
        ASR_Kaldi["rhasspy-asr-kaldi (MIT)"]
        ASR_DeepSpeech["rhasspy-asr-deepspeech (MIT)"]
        ASR_Pocketsphinx["rhasspy-asr-pocketsphinx (MIT)"]
    end

    subgraph "Wake Word Detection"
        Wake_Porcupine["rhasspy-wake-porcupine (MIT)"]
        Wake_Snowboy["rhasspy-wake-snowboy (MIT)"]
        Wake_Precise["rhasspy-wake-precise (MIT)"]
        Wake_Raven["rhasspy-wake-raven (MIT)"]
    end

    subgraph "Intent Recognition"
        NLU["rhasspy-nlu (MIT)"]
        Fuzzywuzzy["rhasspy-fuzzywuzzy (MIT)"]
        Snips_NLU["rhasspy-snips-nlu (MIT)"]
        Rasa_NLU["rhasspy-rasa-nlu (MIT)"]
    end

    subgraph "Text to Speech"
        TTS_CLI["rhasspy-tts-cli (MIT)"]
        TTS_Wavenet["rhasspy-tts-wavenet (MIT)"]
        TTS_Larynx["rhasspy-tts-larynx (MIT)"]
    end

    RhasspyCore --- RhasspyProfile
    RhasspyCore --- RhasspyServer
    RhasspyCore --- RhasspySupervisor
    RhasspyCore --- RhasspyHermes

    RhasspyHermes --- ASR
    RhasspyHermes --- NLU
    RhasspyHermes --- TTS_CLI
    RhasspyHermes --- Wake_Porcupine
    RhasspyHermes --- Wake_Snowboy
    RhasspyHermes --- Wake_Precise
    RhasspyHermes --- Wake_Raven

    ASR --- ASR_Kaldi
    ASR --- ASR_DeepSpeech
    ASR --- ASR_Pocketsphinx

    NLU --- Fuzzywuzzy
    NLU --- Snips_NLU
    NLU --- Rasa_NLU
```

Rhasspy is composed of multiple components, each residing in its own repository. All Rhasspy components are licensed under the MIT license. The diagram above illustrates the main components of Rhasspy and their relationships.

Sources: [README.md:151-196](), [docs/reference.md:130-136]()

## Rhasspy Repositories

All Rhasspy repositories are licensed under the MIT license. The main repositories include:

| Repository | Purpose |
| --- | --- |
| rhasspy | Main repository for Rhasspy, integrating all components |
| rhasspy-asr | Base package for speech recognition |
| rhasspy-asr-deepspeech | Speech recognition using Mozilla DeepSpeech |
| rhasspy-asr-kaldi | Speech recognition using Kaldi |
| rhasspy-asr-pocketsphinx | Speech recognition using Pocketsphinx |
| rhasspy-dialogue-hermes | Dialogue management with Hermes MQTT |
| rhasspy-fuzzywuzzy | Intent recognition using fuzzy string matching |
| rhasspy-hermes | Python classes for Hermes MQTT protocol |
| rhasspy-nlu | Natural language understanding for Rhasspy |
| rhasspy-profile | Profile management for Rhasspy |
| rhasspy-server-hermes | Web server for Rhasspy |
| rhasspy-tts-cli-hermes | Command-line text to speech for Hermes MQTT |
| rhasspy-wake-porcupine | Porcupine wake word service |
| rhasspy-wake-raven | Wake word detection using Raven |

A complete list of repositories can be found in the main Rhasspy repository on GitHub. All repositories follow the MIT license.

Sources: [README.md:151-196]()

## Third-Party Dependencies and Their Licenses

### Dependencies Licensing Diagram

```mermaid
graph TD
    subgraph "Rhasspy Components"
        Rhasspy["Rhasspy Core (MIT)"]
    end

    subgraph "License Categories"
        MIT["MIT License Components"]
        Apache["Apache 2.0 Components"]
        GPL["GPL Components"]
        LGPL["LGPL Components"]
        Other["Other Licenses"]
    end

    Rhasspy --- MIT
    Rhasspy --- Apache
    Rhasspy --- GPL
    Rhasspy --- LGPL
    Rhasspy --- Other

    MIT --- MIT_List["Larynx, Raven, Phonetisaurus, gruut, OpenTTS"]
    Apache --- Apache_List["Kaldi, Porcupine, Snowboy, SnipsNLU, RasaNLU, PicoTTS, NanoTTS, OpenGrm"]
    GPL --- GPL_List["eSpeak (GPL 3.0), Mycroft Precise (GPL 3.0), Fuzzywuzzy (GPL 2.0)"]
    LGPL --- LGPL_List["MaryTTS (LGPL 3.0), num2words (LGPL 3.0), KenLM (LGPL 2.1)"]
    Other --- Other_List["Pocketsphinx (BSD), Flite (BSD), DeepSpeech (MPL 2.0), Mozilla TTS (MPL 2.0), Wavenet (Proprietary)"]
```

Rhasspy relies on various third-party tools and libraries to provide its functionality. The diagram above illustrates the major categories of third-party dependencies by license type.

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36](), [docs/master-plan.md:43-187]()

### License Details by Component Type

#### Speech Recognition

- **CMU Pocketsphinx** - BSD-like license
- **Kaldi** - Apache 2.0 license
- **Mozilla DeepSpeech** - Mozilla Public License 2.0

#### Text to Speech

- **eSpeak** - GPL 3.0
- **flite** - BSD-like license
- **PicoTTS** - Apache 2.0 license
- **NanoTTS** - Apache 2.0 license
- **MaryTTS** - LGPL 3.0
- **Mozilla TTS** - Mozilla Public License 2.0
- **Larynx** - MIT License
- **Google Wavenet** - Proprietary (requires Google Cloud account)

#### Wake Word Detection

- **Porcupine** - Apache 2.0 license
- **Snowboy** - Apache 2.0 license
- **Mycroft Precise** - GPL 3.0
- **Raven** - MIT License

#### Natural Language Understanding

- **Fuzzywuzzy** - GPL 2.0
- **Snips NLU** - Apache 2.0 license
- **Rasa NLU** - Apache 2.0 license
- **OpenGrm** - Apache 2.0 license
- **KenLM** - LGPL 2.1

#### Other Tools

- **Phonetisaurus** - MIT License
- **gruut** - MIT License
- **num2words** - LGPL 3.0

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36](), [docs/master-plan.md:43-187]()

## Compatibility Matrix

The table below shows which speech-to-text and text-to-speech tools are available for each supported language:

| Language | Speech-to-Text Options | Text-to-Speech Options |
| --- | --- | --- |
| English (en) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, flite, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| German (de) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| French (fr) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| Spanish (es) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, OpenTTS, Larynx, Wavenet |
| Italian (it) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| Dutch (nl) | Kaldi, Pocketsphinx | eSpeak, OpenTTS, Larynx, Wavenet |
| Russian (ru) | Kaldi, Pocketsphinx | eSpeak, MaryTTS, OpenTTS, Larynx, Wavenet |

This table represents the officially supported components. For a full list of supported languages and components, see [Supported Languages](#1.2).

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36]()

## Language Resources

Rhasspy uses various language resources for different languages. These resources may have their own licenses:

- **Acoustic Models** - Typically derived from open-source datasets like Mozilla Common Voice, VoxForge, etc.
- **Language Models** - Trained on open-source text corpora
- **Pronunciation Dictionaries** - Derived from resources like Wiktionary, CMU Dictionary, etc.

Each language profile in Rhasspy may have specific credits for the resources used in that language.

Sources: [docs/master-plan.md:42-127]()

## Acknowledgements

Rhasspy would not be possible without the contributions of many individuals and organizations. Special thanks to:

- **Michael Hansen** - Creator and maintainer of Rhasspy
- **All Rhasspy Contributors** - For their code, bug reports, ideas, and feedback
- **The Open Source Community** - For creating and maintaining the tools and libraries that Rhasspy builds upon
- **The Mozilla Foundation** - For their work on DeepSpeech and TTS
- **Snips.AI** - For the Hermes protocol used in Rhasspy's component communication
- **Home Assistant Community** - For their integration and feedback

Sources: [README.md:146-149](), [docs/contributing.md](), [docs/index.md:147-150]()

## License Implications for Users

When using Rhasspy, it's important to be aware of the licensing implications of the components you choose to use:

1. **Rhasspy Core Components**: All MIT licensed, allowing for free use, modification, and distribution
2. **GPL Components** (like eSpeak, Precise, Fuzzywuzzy): Require that any modifications or derivative works also be released under the GPL
3. **LGPL Components** (like MaryTTS, KenLM): Allow linking with non-(L)GPL software, but modifications to the LGPL code itself must be released under LGPL
4. **Proprietary Components** (Google Wavenet): May have usage restrictions and require an account or payment

Depending on your use case, you may want to select components with compatible licenses. For purely personal use, these distinctions are generally not an issue.

Sources: [docs/license.md](), [docs/contributing.md:98-102]()

---

This document provides an overview of the licenses and credits for Rhasspy and its dependencies. If you notice any inaccuracies or omissions, please consider contributing to this documentation.