<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 7 License and Attribution · fetched 2026-11-19 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms for OpenVoice, proper citation guidelines for academic and research use, and acknowledgment of the contributors and projects that helped make OpenVoice possible. For information about usage instructions, please refer to [Usage Guide](#4).

## License Terms

OpenVoice (both V1 and V2) is released under the MIT License, owned by MyShell.ai. As of April 2024, both versions are free for commercial and research use.

```mermaid
graph TD
    OpenVoice["OpenVoice Repository"] --> MITLicense["MIT License"]
    MITLicense --> Permissions["Permissions"]
    Permissions --> CommercialUse["Commercial Use"]
    Permissions --> ResearchUse["Research Use"]
    Permissions --> Modification["Code Modification"]
    Permissions --> Distribution["Software Distribution"]
    Permissions --> PrivateUse["Private Use"]
    Permissions --> Sublicense["Sublicensing"]
    
    MITLicense --> Conditions["Conditions"]
    Conditions --> CopyrightNotice["Include Copyright Notice"]
    Conditions --> NoWarranty["No Warranty/Liability"]
```

Sources: [README.md:35-36](), [README.md:66-67](), [LICENSE:1-7]()

### MIT License Details

The MIT License grants users extensive rights to use, modify, and distribute the software, subject to minimal conditions:

| Permission | Description |
|------------|-------------|
| Commercial Use | You may use the software for commercial applications |
| Modification | You may modify the source code |
| Distribution | You may distribute original or modified versions |
| Private Use | You may use the software for private projects |
| Sublicensing | You may incorporate the software into your own licensed products |

**Required Conditions:**
- The original copyright notice and permission notice must be included in all copies or substantial portions of the software
- The software is provided "as is" without warranty of any kind

The full license text can be found in the [LICENSE]() file at the root of the repository.

Sources: [LICENSE:1-7]()

## Citation Information

If you use OpenVoice in academic research or publications, please cite the following paper:

```
@article{qin2023openvoice,
  title={OpenVoice: Versatile Instant Voice Cloning},
  author={Qin, Zengyi and Zhao, Wenliang and Yu, Xumin and Sun, Xin},
  journal={arXiv preprint arXiv:2312.01479},
  year={2023}
}
```

```mermaid
flowchart LR
    YourProject["Your Project/Paper"] --> UsesOpenVoice["Uses OpenVoice"]
    UsesOpenVoice --> LicenseCompliance["MIT License Compliance"]
    LicenseCompliance --> IncludeCopyright["Include Copyright Notice"]
    
    UsesOpenVoice --> AcademicCitation["Academic Citation"]
    AcademicCitation --> CiteOpenVoicePaper["Cite: Qin et al. 2023"]
    AcademicCitation --> CiteRepository["Reference: myshell-ai/OpenVoice"]
    
    UsesOpenVoice --> GoodPractice["Good Practice"]
    GoodPractice --> AcknowledgeFoundations["Acknowledge Foundation Projects"]
```

Sources: [README.md:56-64]()

## Attribution and Acknowledgments

OpenVoice implementation is based on several open-source projects that should be acknowledged when using or extending the codebase:

```mermaid
graph TD
    OpenVoice["myshell-ai/OpenVoice"] --> BasedOn["Implementation Based On"]
    
    BasedOn --> TTSProject["coqui-ai/TTS"]
    BasedOn --> VITSProject["jaywalnut310/vits"]
    BasedOn --> VITS2Project["daniilrobnikov/vits2"]
    
    OpenVoice --> Components["Key Components"]
    Components --> BaseSpeakerTTS["BaseSpeakerTTS"]
    Components --> ToneColorConverter["ToneColorConverter"]
    Components --> SEExtractor["SE Extractor"]
    
    BaseSpeakerTTS --> TechFromTTS["Leverages TTS/VITS technology"]
    ToneColorConverter --> TechFromVITS["Adapts VITS architecture"]
    SEExtractor --> TechFromVITS2["Incorporates VITS2 techniques"]
```

Sources: [README.md:69-70]()

## Main Contributors

The following individuals are the main contributors to the OpenVoice project:

| Contributor | Affiliation |
|-------------|-------------|
| Zengyi Qin | MIT |
| Wenliang Zhao | Tsinghua University |
| Xumin Yu | Tsinghua University |
| Ethan Sun | MyShell |

Sources: [README.md:42-48]()

## Responsible Use Guidelines

While OpenVoice is free for commercial use under the MIT License, we recommend the following responsible use practices:

1. **Transparency**: When using OpenVoice for voice cloning, clearly disclose that the voice is AI-generated
2. **Consent**: Obtain permission before cloning someone's voice for public or commercial purposes
3. **Watermarking**: Consider using audio watermarking for AI-generated voice content
4. **Anti-Misuse**: Do not use the technology for impersonation, fraud, or deception

## Commercial Applications

OpenVoice has been powering the instant voice cloning capability of [myshell.ai](https://app.myshell.ai/explore) since May 2023. The software has been used tens of millions of times by users worldwide.

As of April 2024, both OpenVoice V1 and V2 can be freely used in commercial applications under the terms of the MIT License.

Sources: [README.md:35-36](), [README.md:40-41]()

## License History

- **April 2024**: Both OpenVoice V1 and V2 released under MIT License, free for commercial use
- **Prior to April 2024**: Different licensing terms may have applied (refer to version history in repository for details)

Sources: [README.md:35-36]()

## Related Open-Source Projects

When using OpenVoice, it's good practice to also acknowledge the foundational projects that it builds upon:

| Project | Repository | Contribution to OpenVoice |
|---------|------------|---------------------------|
| TTS | [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | Core text-to-speech functionality |
| VITS | [jaywalnut310/vits](https://github.com/jaywalnut310/vits) | Voice conversion architecture |
| VITS2 | [daniilrobnikov/vits2](https://github.com/daniilrobnikov/vits2) | Enhanced voice synthesis techniques |

Sources: [README.md:69-70]()