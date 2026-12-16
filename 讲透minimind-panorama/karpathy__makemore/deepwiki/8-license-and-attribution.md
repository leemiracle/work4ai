<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 8 License and Attribution · fetched 2026-11-26 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms of the makemore repository, attribution requirements, and references to academic works that informed its development. For information about using the software, see [Getting Started](#2).

## License Terms

Makemore is distributed under the MIT License, one of the most permissive open-source licenses available.

### MIT License Details

The full text of the license can be found in the [LICENSE:1-21]() file in the repository. The license grants:

- Permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software
- Freedom to deal with the software without restriction
- No warranty of any kind

The only requirement is that the original copyright notice and permission notice must be included in all copies or substantial portions of the software.

```mermaid
flowchart TD
    A["MIT License"] --> B["Permissions"]
    A --> C["Requirements"]
    A --> D["Limitations"]
    
    B --> B1["Use"]
    B --> B2["Copy"]
    B --> B3["Modify"]
    B --> B4["Distribute"]
    B --> B5["Sublicense"]
    B --> B6["Sell copies"]
    
    C --> C1["Include Copyright Notice"]
    C --> C2["Include License Text"]
    
    D --> D1["No Warranty"]
    D --> D2["No Liability"]
```

Sources: [LICENSE:1-21]()

### Copyright Holder

The copyright for makemore is held by Andrej Karpathy (2022) as specified in the LICENSE file.

## Proper Attribution

When using or referencing makemore in your own projects, the following attribution approaches are recommended:

### Code Attribution

When incorporating makemore code into your project, you must include the original MIT License text and copyright notice as per the license requirements.

### Repository Citation

When citing makemore in academic work, you may use the following format:

```
Karpathy, A. (2022). makemore [Computer software]. Retrieved from https://github.com/karpathy/makemore
```

## Relationship to Codebase Components

The MIT License applies to all components of the makemore repository, including all model implementations.

```mermaid
flowchart LR
    A["LICENSE file"] --> B["makemore.py"]
    
    B --> M1["Bigram Model"]
    B --> M2["MLP Model"]
    B --> M3["CNN Model"]
    B --> M4["RNN & GRU Models"]
    B --> M5["Transformer Model"]
    
    A -.-> M1
    A -.-> M2
    A -.-> M3
    A -.-> M4
    A -.-> M5
```

Sources: [LICENSE:1-21](), [README.md:9-16]()

## Academic References

Makemore acknowledges several key academic papers that informed its implementation. These references are valuable for understanding the theoretical foundations of the model architectures.

### Referenced Academic Works

The implementation of makemore draws from multiple academic papers, which are cited in the [README.md:9-16](). The chart below shows which papers informed each model architecture in the codebase:

```mermaid
graph TD
    subgraph "Code Entities"
        C1["makemore.py: Bigram"]
        C2["makemore.py: MLP"]
        C3["makemore.py: CNN"]
        C4["makemore.py: RNN"]
        C5["makemore.py: LSTM"]
        C6["makemore.py: GRU"]
        C7["makemore.py: Transformer"]
    end
    
    subgraph "Academic Publications"
        P1["Bengio et al. 2003"]
        P2["DeepMind WaveNet 2016"]
        P3["Mikolov et al. 2010"]
        P4["Graves et al. 2014"]
        P5["Kyunghyun Cho et al. 2014"]
        P6["Vaswani et al. 2017"]
    end
    
    C2 --- P1
    C3 --- P2
    C4 --- P3
    C5 --- P4
    C6 --- P5
    C7 --- P6
```

Sources: [README.md:9-16]()

## Full Paper Citations

For those interested in exploring the academic foundations of makemore, here are the complete citations for the papers referenced in the README:

| Model | Paper Citation |
|-------|----------------|
| MLP | Bengio, Y., Ducharme, R., Vincent, P., & Jauvin, C. (2003). A neural probabilistic language model. Journal of Machine Learning Research, 3, 1137-1155. |
| CNN | Oord, A. V. D., et al. (2016). WaveNet: A generative model for raw audio. arXiv preprint arXiv:1609.03499. |
| RNN | Mikolov, T., et al. (2010). Recurrent neural network based language model. Proceedings of Interspeech. |
| LSTM | Graves, A. (2014). Generating sequences with recurrent neural networks. arXiv preprint arXiv:1308.0850. |
| GRU | Cho, K., et al. (2014). Learning phrase representations using RNN encoder-decoder for statistical machine translation. arXiv preprint arXiv:1409.1259. |
| Transformer | Vaswani, A., et al. (2017). Attention is all you need. Advances in Neural Information Processing Systems. |

Sources: [README.md:9-16]()

## Attribution Requirements Summary

The following table summarizes what is required vs. permitted when using makemore:

| Action | Status | Notes |
|--------|--------|-------|
| Commercial use | Permitted | You may use makemore in commercial projects |
| Modification | Permitted | You may modify the code |
| Distribution | Permitted | You may distribute original or modified versions |
| Private use | Permitted | You may use it privately |
| Include license | Required | You must include the original license text |
| Include copyright notice | Required | You must include the copyright notice |
| State changes | Not required | You don't need to document your changes |
| Provide warranty | Not required | No warranty is provided or required |

Sources: [LICENSE:1-21]()

## Educational Purpose

As noted in [README.md:6](), makemore is "mostly intended for educational purposes." While the MIT License permits commercial use, users should be aware of this primary educational intent.