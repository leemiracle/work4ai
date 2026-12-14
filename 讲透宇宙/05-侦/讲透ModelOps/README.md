# 讲透ModelOps · 模型操作知识库（DeepWiki／repo-docs／understand 图谱／智能体导航）

> 建组 2026-11-28 · 最近更新 2026-12-14。
> 范围：「模型操作」清单（另一 AI 汇编 314 条 → 核实 262 唯一 slug）：本线新抓 DeepWiki 85 仓＋repo-docs 兜底 92 仓，另 85 slug 复用 work4ai 既有单元（跨组引用，见 §3）。
> 定位：六族模型操作知识一处收齐——`src/research/` 七张深研卡＋`src/模型操作手册.md` 人读手册＋`_kb/` 智能体导航（units／INDEX／digest／XREF／REPO-INDEX）。

## 怎么用（两种读者，两条路）

| 读者 | 路径 |
|---|---|
| 人 | `src/模型操作手册.md`（9 节）→ 学习路径 `_kb/learning-path.md` |
| 智能体 | `_kb/INDEX.tsv`（或本机路由 skill `model-research-kb`）→ `_kb/digest/<id>.md` → 源件行区间 |

## 状态表

| 产物 | 状态 | 规模 |
|---|---|---|
| 人类手册 `src/模型操作手册.md` | ✅ | 47227 B |
| 深研卡 `src/research/*.md` | ✅ | 9 卡 · 613720 B |
| 知识库 `_kb/` | ✅ | digest 42 份 · INDEX.tsv 42 行 |
| 跨线指针 `_kb/XREF.tsv` | ✅ | 240 行 |
| 仓索引 `_kb/REPO-INDEX.tsv` | ✅ | 307 行 |
| understand 图谱 | ✅ | 全链 20 仓 · 仅图谱 0 仓 · 合计节点 24169n／边 43525e（`UNDERSTAND.md` 现加） |
| DeepWiki／repo-docs | ✅ | TRUE_100 85 · REPO_DOCS 92 · NOT_INDEXED 且无 docs 0 · EXIT1（已终判）11→0 |

## 目录

```
README.md · UNDERSTAND.md
_kb/          units.tsv · SECTIONS.tsv · INDEX.tsv · XREF.tsv · REPO-INDEX.tsv · learning-path.md · digest/<id>.md
src/          research/ · experience/ · tools/ · 模型操作手册.md · catalog.tsv · ERRATA-FORMAL.md · PROGRESS.md · PLAN-*.md · TASKBOOK-*.md · NOTES-*.md
<org>_<name>/  deepwiki/ · repo-docs/ · onboarding/ · explain/
```

## 1. 知识单元清单（DeepWiki／repo-docs）

| 单元 | slug | 产物 | 状态 |
|---|---|---|---|
| [aaquib111_edge-attribution-patching](aaquib111_edge-attribution-patching) | Aaquib111/edge-attribution-patching | repo-docs 1 文件 | docs |
| [adamkarvonen_saebench](adamkarvonen_saebench) | adamkarvonen/SAEBench | repo-docs 14 文件 | docs |
| [advboxes_advbox](advboxes_advbox) | advboxes/AdvBox | repo-docs 22 文件 | docs |
| [agencyenterprise_promptinject](agencyenterprise_promptinject) | agencyenterprise/PromptInject | repo-docs 3 文件 | docs |
| [aimagelab_transfusion](aimagelab_transfusion) | aimagelab/TransFusion | repo-docs 1 文件 | docs |
| [aimhubio_aim](aimhubio_aim) | aimhubio/aim | DeepWiki 29 页 | ✅100% |
| [aiot-mlsys-lab_svd-llm](aiot-mlsys-lab_svd-llm) | AIoT-MLSys-Lab/SVD-LLM | repo-docs 1 文件 | docs |
| [alibaba_roll](alibaba_roll) | alibaba/ROLL | repo-docs 143 文件 | docs |
| [andrewspano_model-fusion-via-retrofitting](andrewspano_model-fusion-via-retrofitting) | AndrewSpano/model-fusion-via-retrofitting | repo-docs 7 文件 | docs |
| [apple_embedding-atlas](apple_embedding-atlas) | apple/embedding-atlas | DeepWiki 31 页 | ✅100% |
| [arcee-ai_mergekit](arcee-ai_mergekit) | arcee-ai/mergekit | DeepWiki 33 页 / 图谱精讲 | ✅100%＋understand |
| [argilla-io_distilabel](argilla-io_distilabel) | argilla-io/distilabel | DeepWiki 31 页 | ✅100% |
| [arthurconmy_automatic-circuit-discovery](arthurconmy_automatic-circuit-discovery) | ArthurConmy/Automatic-Circuit-Discovery | repo-docs 5 文件 | docs |
| [autogptq_autogptq](autogptq_autogptq) | AutoGPTQ/AutoGPTQ | repo-docs 11 文件 | docs |
| [automl_deepcave](automl_deepcave) | automl/DeepCAVE | repo-docs 37 文件 | docs |
| [automl_smac3](automl_smac3) | automl/SMAC3 | repo-docs 34 文件 | docs |
| [bethgelab_foolbox](bethgelab_foolbox) | bethgelab/foolbox | DeepWiki 25 页 | ✅100% |
| [bitsandbytes-foundation_bitsandbytes](bitsandbytes-foundation_bitsandbytes) | bitsandbytes-foundation/bitsandbytes | DeepWiki 34 页 / 图谱精讲 | ✅100%＋understand |
| [borealisai_advertorch](borealisai_advertorch) | BorealisAI/advertorch | repo-docs 8 文件 | docs |
| [c2pa-org_specifications](c2pa-org_specifications) | c2pa-org/specifications | DeepWiki 17 页 | ✅100% |
| [casper-hansen_autoawq](casper-hansen_autoawq) | casper-hansen/AutoAWQ | repo-docs 5 文件 | docs |
| [centerforaisafety_harmbench](centerforaisafety_harmbench) | centerforaisafety/HarmBench | repo-docs 10 文件 | docs |
| [centerforaisafety_wmdp](centerforaisafety_wmdp) | centerforaisafety/wmdp | DeepWiki 13 页 | ✅100% |
| [chrisliu298_awesome-llm-unlearning](chrisliu298_awesome-llm-unlearning) | chrisliu298/awesome-llm-unlearning | repo-docs 1 文件 | docs |
| [clearml_clearml](clearml_clearml) | clearml/clearml | DeepWiki 35 页 | ✅100% |
| [cleverhans-lab_cleverhans](cleverhans-lab_cleverhans) | cleverhans-lab/cleverhans | DeepWiki 15 页 | ✅100% |
| [contentauth_c2pa-rs](contentauth_c2pa-rs) | contentauth/c2pa-rs | DeepWiki 27 页 | ✅100% |
| [cornell-relaxml_quip-sharp](cornell-relaxml_quip-sharp) | Cornell-RelaxML/quip-sharp | repo-docs 1 文件 | docs |
| [danielroich_pti](danielroich_pti) | danielroich/PTI | repo-docs 1 文件 | docs |
| [data-privacy-stack_presidio](data-privacy-stack_presidio) | data-privacy-stack/presidio | DeepWiki 33 页 | ✅100% |
| [databricks_megablocks](databricks_megablocks) | databricks/megablocks | DeepWiki 24 页 | ✅100% |
| [datajuicer_data-juicer](datajuicer_data-juicer) | datajuicer/data-juicer | DeepWiki 67 页 | ✅100% |
| [decoderesearch_saelens](decoderesearch_saelens) | decoderesearch/SAELens | DeepWiki 60 页 | ✅100% |
| [deepchecks_deepchecks](deepchecks_deepchecks) | deepchecks/deepchecks | DeepWiki 27 页 | ✅100% |
| [deepspeedai_deepspeed-mii](deepspeedai_deepspeed-mii) | deepspeedai/DeepSpeed-MII | repo-docs 21 文件 | docs |
| [deepspeedai_deepspeedexamples](deepspeedai_deepspeedexamples) | deepspeedai/DeepSpeedExamples | repo-docs 101 文件 | docs |
| [dropbox_hqq](dropbox_hqq) | dropbox/hqq | DeepWiki 37 页 | ✅100% |
| [dse-msu_deeprobust](dse-msu_deeprobust) | DSE-MSU/DeepRobust | repo-docs 24 文件 | docs |
| [dssg_aequitas](dssg_aequitas) | dssg/aequitas | DeepWiki 25 页 | ✅100% |
| [eladrich_pixel2style2pixel](eladrich_pixel2style2pixel) | eladrich/pixel2style2pixel | DeepWiki 18 页 | ✅100% |
| [eric-mitchell_mend](eric-mitchell_mend) | eric-mitchell/mend | DeepWiki 24 页 | ✅100% |
| [eric-mitchell_serac](eric-mitchell_serac) | eric-mitchell/serac | DeepWiki 22 页 | ✅100% |
| [evandez_remedi](evandez_remedi) | evandez/REMEDI | repo-docs 1 文件 | docs |
| [evidentlyai_evidently](evidentlyai_evidently) | evidentlyai/evidently | DeepWiki 31 页 | ✅100% |
| [evolvinglmms-lab_lmms-eval](evolvinglmms-lab_lmms-eval) | EvolvingLMMs-Lab/lmms-eval | repo-docs 167 文件 | docs |
| [facebookresearch_watermark-anything](facebookresearch_watermark-anything) | facebookresearch/watermark-anything | DeepWiki 15 页 | ✅100% |
| [fairlearn_fairlearn](fairlearn_fairlearn) | fairlearn/fairlearn | DeepWiki 9 页 | ✅100% |
| [fasterdecoding_snapkv](fasterdecoding_snapkv) | FasterDecoding/SnapKV | repo-docs 2 文件 | docs |
| [federatedai_fate](federatedai_fate) | FederatedAI/FATE | repo-docs 80 文件 | docs |
| [fedml-ai_fedml](fedml-ai_fedml) | FedML-AI/FedML | repo-docs 235 文件 | docs |
| [fminference_h2o](fminference_h2o) | FMInference/H2O | repo-docs 300 文件 | docs |
| [fra31_auto-attack](fra31_auto-attack) | fra31/auto-attack | DeepWiki 24 页 | ✅100% |
| [g1910_hypernetworks](g1910_hypernetworks) | g1910/HyperNetworks | repo-docs 1 文件 | docs |
| [gair-nlp_factool](gair-nlp_factool) | GAIR-NLP/factool | repo-docs 4 文件 | docs |
| [ggz14_betterbench](ggz14_betterbench) | GGZ14/BetterBench | repo-docs 5 文件 | docs |
| [giskard-ai_giskard-oss](giskard-ai_giskard-oss) | Giskard-AI/giskard-oss | repo-docs 28 文件 | docs |
| [git-lfs_git-lfs](git-lfs_git-lfs) | git-lfs/git-lfs | DeepWiki 26 页 | ✅100% |
| [google_tunix](google_tunix) | google/tunix | DeepWiki 41 页 | ✅100% |
| [goombalab_hnet](goombalab_hnet) | goombalab/hnet | DeepWiki 21 页 | ✅100% |
| [guardrails-ai_guardrails](guardrails-ai_guardrails) | guardrails-ai/guardrails | DeepWiki 36 页 / 图谱精讲 | ✅100%＋understand |
| [guillaumemeyer_watermarks-remover](guillaumemeyer_watermarks-remover) | guillaumemeyer/watermarks-remover | DeepWiki 32 页 | ✅100% |
| [guy-dar_mini-vec2vec](guy-dar_mini-vec2vec) | guy-dar/mini-vec2vec | repo-docs 1 文件 | docs |
| [haotian-liu_llava](haotian-liu_llava) | haotian-liu/LLaVA | repo-docs 13 文件 | docs |
| [harry24k_adversarial-attacks-pytorch](harry24k_adversarial-attacks-pytorch) | Harry24k/adversarial-attacks-pytorch | repo-docs 8 文件 | docs |
| [harskish_ganspace](harskish_ganspace) | harskish/ganspace | DeepWiki 16 页 | ✅100% |
| [helicone_helicone](helicone_helicone) | Helicone/helicone | DeepWiki 21 页 | ✅100% |
| [hijohnnylin_neuronpedia](hijohnnylin_neuronpedia) | hijohnnylin/neuronpedia | DeepWiki 19 页 | ✅100% |
| [horseee_llm-pruner](horseee_llm-pruner) | horseee/LLM-Pruner | repo-docs 8 文件 | docs |
| [hyperopt_hyperopt](hyperopt_hyperopt) | hyperopt/hyperopt | DeepWiki 16 页 | ✅100% |
| [intel_auto-round](intel_auto-round) | intel/auto-round | DeepWiki 48 页 | ✅100% |
| [intellisys-lab_iseal](intellisys-lab_iseal) | IntelliSys-Lab/iSeal | repo-docs 3 文件 | docs |
| [internlm_lmdeploy](internlm_lmdeploy) | InternLM/lmdeploy | DeepWiki 31 页 | ✅100% |
| [interpretml_interpret](interpretml_interpret) | interpretml/interpret | DeepWiki 19 页 / 图谱精讲 | ✅100%＋understand |
| [iree-org_iree](iree-org_iree) | iree-org/iree | DeepWiki 43 页 | ✅100% |
| [ist-daslab_gptq](ist-daslab_gptq) | IST-DASLab/gptq | repo-docs 3 文件 | docs |
| [ist-daslab_sparsegpt](ist-daslab_sparsegpt) | IST-DASLab/sparsegpt | repo-docs 1 文件 | docs |
| [jailbreakbench_jailbreakbench](jailbreakbench_jailbreakbench) | JailbreakBench/jailbreakbench | repo-docs 2 文件 | docs |
| [jaisidhsingh_hyma](jaisidhsingh_hyma) | jaisidhsingh/hyma | repo-docs 1 文件 | docs |
| [jessevig_bertviz](jessevig_bertviz) | jessevig/bertviz | DeepWiki 14 页 | ✅100% |
| [jia-lab-research_longlora](jia-lab-research_longlora) | JIA-Lab-research/LongLoRA | repo-docs 3 文件 | docs |
| [jquesnelle_yarn](jquesnelle_yarn) | jquesnelle/yarn | DeepWiki 16 页 | ✅100% |
| [jwkirchenbauer_lm-watermarking](jwkirchenbauer_lm-watermarking) | jwkirchenbauer/lm-watermarking | DeepWiki 17 页 | ✅100% |
| [keirp_automatic_prompt_engineer](keirp_automatic_prompt_engineer) | keirp/automatic_prompt_engineer | DeepWiki 15 页 | ✅100% |
| [kmeng01_memit](kmeng01_memit) | kmeng01/memit | DeepWiki 13 页 | ✅100% |
| [kmeng01_rome](kmeng01_rome) | kmeng01/rome | DeepWiki 19 页 | ✅100% |
| [kubeflow_katib](kubeflow_katib) | kubeflow/katib | DeepWiki 24 页 | ✅100% |
| [kubeflow_trainer](kubeflow_trainer) | kubeflow/trainer | DeepWiki 42 页 | ✅100% |
| [licong-lin_negative-preference-optimization](licong-lin_negative-preference-optimization) | licong-lin/negative-preference-optimization | DeepWiki 19 页 | ✅100% |
| [linkedin_lift](linkedin_lift) | linkedin/LiFT | repo-docs 8 文件 | docs |
| [lm-sys_routellm](lm-sys_routellm) | lm-sys/RouteLLM | repo-docs 4 文件 | docs |
| [locuslab_open-unlearning](locuslab_open-unlearning) | locuslab/open-unlearning | DeepWiki 36 页 / 图谱精讲 | ✅100%＋understand |
| [locuslab_tofu](locuslab_tofu) | locuslab/tofu | DeepWiki 18 页 | ✅100% |
| [locuslab_wanda](locuslab_wanda) | locuslab/wanda | DeepWiki 11 页 | ✅100% |
| [magpie-align_magpie](magpie-align_magpie) | magpie-align/magpie | DeepWiki 21 页 | ✅100% |
| [maif_shapash](maif_shapash) | MAIF/shapash | repo-docs 16 文件 | docs |
| [matrixorigin_matrixone](matrixorigin_matrixone) | matrixorigin/matrixone | DeepWiki 40 页 | ✅100% |
| [meta-llama_purplellama](meta-llama_purplellama) | meta-llama/PurpleLlama | repo-docs 80 文件 | docs |
| [meta-pytorch_torchtune](meta-pytorch_torchtune) | meta-pytorch/torchtune | DeepWiki 45 页 | ✅100% |
| [meta_ax](meta_ax) | meta/Ax | repo-docs 27 文件 | docs |
| [microsoft_pyrit](microsoft_pyrit) | microsoft/PyRIT | repo-docs 97 文件 | docs |
| [mit-han-lab_quest](mit-han-lab_quest) | mit-han-lab/Quest | repo-docs 1 文件 | docs |
| [mlfoundations_model-soups](mlfoundations_model-soups) | mlfoundations/model-soups | DeepWiki 25 页 | ✅100% |
| [mlfoundations_task_vectors](mlfoundations_task_vectors) | mlfoundations/task_vectors | DeepWiki 29 页 | ✅100% |
| [modelscope_evalscope](modelscope_evalscope) | modelscope/evalscope | DeepWiki 66 页 | ✅100% |
| [modelscope_modelscope](modelscope_modelscope) | modelscope/modelscope | DeepWiki 39 页 | ✅100% |
| [modeltc_mqbench](modeltc_mqbench) | ModelTC/MQBench | repo-docs 58 文件 | docs |
| [mosaicml_llm-foundry](mosaicml_llm-foundry) | mosaicml/llm-foundry | DeepWiki 29 页 | ✅100% |
| [naver-ai_stylemapgan](naver-ai_stylemapgan) | naver-ai/StyleMapGAN | repo-docs 3 文件 | docs |
| [ndif-team_nnsight](ndif-team_nnsight) | ndif-team/nnsight | DeepWiki 68 页 | ✅100% |
| [ndif-team_nnterp](ndif-team_nnterp) | ndif-team/nnterp | DeepWiki 25 页 | ✅100% |
| [neelnanda-io_neuroscope](neelnanda-io_neuroscope) | neelnanda-io/Neuroscope | repo-docs 1 文件 | docs |
| [neptune-ai_neptune-client](neptune-ai_neptune-client) | neptune-ai/neptune-client | repo-docs 7 文件 | docs |
| [neptune-ai_neptune-client-scale](neptune-ai_neptune-client-scale) | neptune-ai/neptune-client-scale | repo-docs 3 文件 | docs |
| [netease-fuxi_eetq](netease-fuxi_eetq) | NetEase-FuXi/EETQ | repo-docs 3 文件 | docs |
| [neuralmagic_sparseml](neuralmagic_sparseml) | neuralmagic/sparseml | DeepWiki 28 页 | ✅100% |
| [neuralmagic_sparsezoo](neuralmagic_sparsezoo) | neuralmagic/sparsezoo | repo-docs 17 文件 | docs |
| [nlpxucan_wizardlm](nlpxucan_wizardlm) | nlpxucan/WizardLM | repo-docs 7 文件 | docs |
| [nustm_memit-merge](nustm_memit-merge) | NUSTM/MEMIT-Merge | repo-docs 24 文件 | docs |
| [nvidia-nemo_curator](nvidia-nemo_curator) | NVIDIA-NeMo/Curator | repo-docs 300 文件 | docs |
| [nvidia-nemo_guardrails](nvidia-nemo_guardrails) | NVIDIA-NeMo/Guardrails | repo-docs 300 文件 | docs |
| [nvlabs_stylegan2](nvlabs_stylegan2) | NVlabs/stylegan2 | repo-docs 1 文件 | docs |
| [ogkalu2_merge-stable-diffusion-models-without-distortion](ogkalu2_merge-stable-diffusion-models-without-distortion) | ogkalu2/Merge-Stable-Diffusion-models-without-distortion | repo-docs 1 文件 | docs |
| [omertov_encoder4editing](omertov_encoder4editing) | omertov/encoder4editing | repo-docs 1 文件 | docs |
| [open-compass_mmbench](open-compass_mmbench) | open-compass/MMBench | repo-docs 2 文件 | docs |
| [open-compass_vlmevalkit](open-compass_vlmevalkit) | open-compass/VLMEvalKit | repo-docs 26 文件 | docs |
| [openlmlab_lomo](openlmlab_lomo) | OpenLMLab/LOMO | repo-docs 6 文件 | docs |
| [orpatashnik_styleclip](orpatashnik_styleclip) | orpatashnik/StyleCLIP | repo-docs 1 文件 | docs |
| [pachyderm_pachyderm](pachyderm_pachyderm) | pachyderm/pachyderm | DeepWiki 30 页 | ✅100% |
| [pair-code_what-if-tool](pair-code_what-if-tool) | PAIR-code/what-if-tool | repo-docs 32 文件 | docs |
| [prateeky2806_ties-merging](prateeky2806_ties-merging) | prateeky2806/ties-merging | DeepWiki 12 页 | ✅100% |
| [princeton-nlp_llm-shearing](princeton-nlp_llm-shearing) | princeton-nlp/LLM-Shearing | repo-docs 4 文件 | docs |
| [projectnessie_nessie](projectnessie_nessie) | projectnessie/nessie | DeepWiki 25 页 | ✅100% |
| [protectai_llm-guard](protectai_llm-guard) | protectai/llm-guard | DeepWiki 28 页 | ✅100% |
| [protectai_rebuff](protectai_rebuff) | protectai/rebuff | DeepWiki 18 页 | ✅100% |
| [qdata_textattack](qdata_textattack) | QData/TextAttack | repo-docs 84 文件 | docs |
| [qingruzhang_adalora](qingruzhang_adalora) | QingruZhang/AdaLoRA | repo-docs 9 文件 | docs |
| [rjha18_vec2vec](rjha18_vec2vec) | rjha18/vec2vec | DeepWiki 23 页 / 图谱精讲 | ✅100%＋understand |
| [robustbench_robustbench](robustbench_robustbench) | RobustBench/robustbench | repo-docs 3 文件 | docs |
| [sail-sg_lorahub](sail-sg_lorahub) | sail-sg/lorahub | DeepWiki 20 页 | ✅100% |
| [samuela_git-re-basin](samuela_git-re-basin) | samuela/git-re-basin | repo-docs 1 文件 / 图谱精讲 | docs＋understand |
| [saprmarks_dictionary_learning](saprmarks_dictionary_learning) | saprmarks/dictionary_learning | DeepWiki 15 页 | ✅100% |
| [seldonio_alibi](seldonio_alibi) | SeldonIO/alibi | repo-docs 181 文件 | docs |
| [sidak_otfusion](sidak_otfusion) | sidak/otfusion | repo-docs 1 文件 | docs |
| [soumith_net2net.torch](soumith_net2net.torch) | soumith/net2net.torch | repo-docs 1 文件 | docs |
| [stanfordnlp_pyvene](stanfordnlp_pyvene) | stanfordnlp/pyvene | DeepWiki 30 页 | ✅100% |
| [steerapi_stitchnet](steerapi_stitchnet) | steerapi/stitchnet | repo-docs 1 文件 | docs |
| [swanhubx_swanlab](swanhubx_swanlab) | SwanHubX/SwanLab | repo-docs 15 文件 | docs |
| [swj0419_muse_bench](swj0419_muse_bench) | swj0419/muse_bench | repo-docs 1 文件 | docs |
| [sylphai-inc_adalflow](sylphai-inc_adalflow) | SylphAI-Inc/AdalFlow | repo-docs 118 文件 | docs |
| [tatsu-lab_alpaca_eval](tatsu-lab_alpaca_eval) | tatsu-lab/alpaca_eval | DeepWiki 18 页 | ✅100% |
| [teamhg-memex_eli5](teamhg-memex_eli5) | TeamHG-Memex/eli5 | repo-docs 44 文件 | docs |
| [tensorflow_model-card-toolkit](tensorflow_model-card-toolkit) | tensorflow/model-card-toolkit | repo-docs 11 文件 | docs |
| [tensorflow_privacy](tensorflow_privacy) | tensorflow/privacy | DeepWiki 15 页 | ✅100% |
| [tensorflow_tensorboard](tensorflow_tensorboard) | tensorflow/tensorboard | DeepWiki 33 页 | ✅100% |
| [tf-encrypted_tf-encrypted](tf-encrypted_tf-encrypted) | tf-encrypted/tf-encrypted | DeepWiki 23 页 | ✅100% |
| [thunlp_ultrachat](thunlp_ultrachat) | thunlp/UltraChat | repo-docs 1 文件 | docs |
| [traceloop_openllmetry](traceloop_openllmetry) | traceloop/openllmetry | DeepWiki 33 页 | ✅100% |
| [transformerlensorg_circuitsvis](transformerlensorg_circuitsvis) | TransformerLensOrg/CircuitsVis | repo-docs 3 文件 | docs |
| [treeverse_dvclive](treeverse_dvclive) | treeverse/dvclive | repo-docs 4 文件 | docs |
| [treeverse_lakefs](treeverse_lakefs) | treeverse/lakeFS | repo-docs 300 文件 | docs |
| [truera_trulens](truera_trulens) | truera/trulens | DeepWiki 34 页 | ✅100% |
| [trusted-ai_adversarial-robustness-toolbox](trusted-ai_adversarial-robustness-toolbox) | Trusted-AI/adversarial-robustness-toolbox | repo-docs 61 文件 / 图谱精讲 | docs＋understand |
| [trusted-ai_aif360](trusted-ai_aif360) | Trusted-AI/AIF360 | repo-docs 36 文件 | docs |
| [ucinlp_autoprompt](ucinlp_autoprompt) | ucinlp/autoprompt | DeepWiki 22 页 | ✅100% |
| [unitaryai_detoxify](unitaryai_detoxify) | unitaryai/detoxify | DeepWiki 24 页 | ✅100% |
| [vahe1994_aqlm](vahe1994_aqlm) | Vahe1994/AQLM | repo-docs 1 文件 | docs |
| [vllm-project_llm-compressor](vllm-project_llm-compressor) | vllm-project/llm-compressor | DeepWiki 52 页 | ✅100% |
| [whylabs_whylogs](whylabs_whylogs) | whylabs/whylogs | DeepWiki 31 页 | ✅100% |
| [yetone_magpie](yetone_magpie) | yetone/magpie | DeepWiki 69 页 | ✅100% |
| [yizhongw_self-instruct](yizhongw_self-instruct) | yizhongw/self-instruct | DeepWiki 12 页 | ✅100% |
| [yule-buaa_mergelm](yule-buaa_mergelm) | yule-BUAA/MergeLM | repo-docs 1 文件 | docs |
| [yuval-alaluf_restyle-encoder](yuval-alaluf_restyle-encoder) | yuval-alaluf/restyle-encoder | DeepWiki 20 页 | ✅100% |
| [ziplab_sn-net](ziplab_sn-net) | ziplab/SN-Net | repo-docs 9 文件 / 图谱精讲 | docs＋understand |
| [zjunlp_easyedit](zjunlp_easyedit) | zjunlp/EasyEdit | DeepWiki 18 页 / 图谱精讲 | ✅100%＋understand |
| [zjunlp_knowledgeeditingpapers](zjunlp_knowledgeeditingpapers) | zjunlp/KnowledgeEditingPapers | repo-docs 1 文件 | docs |
| [zou-group_textgrad](zou-group_textgrad) | zou-group/textgrad | DeepWiki 33 页 | ✅100% |
| [zyxxmu_dsnot](zyxxmu_dsnot) | zyxxmu/DSnoT | repo-docs 1 文件 | docs |

## 2. understand 图谱与精讲

图谱 JSON 落各仓 `.understand-anything/`（本地克隆里），本目录只放文档；仓级明细见 [UNDERSTAND.md](UNDERSTAND.md)。全链单元（ONBOARDING＋explain 齐备）：

- [EleutherAI_lm-evaluation-harness](EleutherAI_lm-evaluation-harness/)
- [OpenRLHF_OpenRLHF](OpenRLHF_OpenRLHF/)
- [arcee-ai_mergekit](arcee-ai_mergekit/)
- [bitsandbytes-foundation_bitsandbytes](bitsandbytes-foundation_bitsandbytes/)
- [guardrails-ai_guardrails](guardrails-ai_guardrails/)
- [hiyouga_LlamaFactory](hiyouga_LlamaFactory/)
- [huggingface_huggingface_hub](huggingface_huggingface_hub/)
- [huggingface_peft](huggingface_peft/)
- [huggingface_trl](huggingface_trl/)
- [interpretml_interpret](interpretml_interpret/)
- [locuslab_open-unlearning](locuslab_open-unlearning/)
- [optuna_optuna](optuna_optuna/)
- [rjha18_vec2vec](rjha18_vec2vec/)
- [samuela_git-re-basin](samuela_git-re-basin/)
- [shap_shap](shap_shap/)
- [stanfordnlp_dspy](stanfordnlp_dspy/)
- [trusted-ai_adversarial-robustness-toolbox](trusted-ai_adversarial-robustness-toolbox/)
- [volcengine_verl](volcengine_verl/)
- [ziplab_sn-net](ziplab_sn-net/)
- [zjunlp_easyedit](zjunlp_easyedit/)

## 3. 既有单元跨组引用

catalog 的 EXISTS／EXISTS_OLD 行——只列路径不复制内容（正文在这些单元所在组）。

| name | slug | 单元路径 | 来源 |
|---|---|---|---|
| Arize Phoenix | Arize-ai/phoenix | ~/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透AgentEco/arize-ai_phoenix;~/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透AwesomeAgents/phoenix;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/Arize-ai__phoenix | 既有 |
| DSPy | stanfordnlp/dspy | ~/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透AgentEco/stanfordnlp_dspy;~/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透AwesomeAgents/dspy;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/stanfordnlp__dspy | 既有 |
| MLC-LLM | mlc-ai/mlc-llm | ~/ai/work4ai/讲透宇宙/02-透/讲透MLC-LLM;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/mlc-ai__mlc-llm | 既有 |
| SGLang | sgl-project/sglang | ~/ai/work4ai/讲透宇宙/02-透/讲透SGLang/deepwiki-20261030;~/ai/work4ai/讲透宇宙/02-透/讲透SGLang;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/sgl-project__sglang | 既有 |
| TransformerLens | TransformerLensOrg/TransformerLens | ~/ai/work4ai/讲透宇宙/02-透/讲透TransformerLens | 既有 |
| Triton | triton-lang/triton | ~/ai/work4ai/讲透宇宙/02-透/讲透Triton;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/triton-lang__triton | 既有 |
| vLLM | vllm-project/vllm | ~/ai/work4ai/讲透宇宙/02-透/讲透vLLM;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/vllm-project__vllm | 既有 |
| AReaL | areal-project/AReaL | ~/ai/work4ai/讲透宇宙/03-查/讲透AReaL;~/ai/work4ai/讲透宇宙/05-侦/讲透RL/areal-project_AReaL | 既有 |
| Colossal-AI | hpcaitech/ColossalAI | ~/ai/work4ai/讲透宇宙/03-查/讲透ColossalAI;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/hpcaitech__ColossalAI | 既有 |
| DeepSpeed-MoE | deepspeedai/DeepSpeed | ~/ai/work4ai/讲透宇宙/03-查/讲透DeepSpeed;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/deepspeedai__DeepSpeed | 既有 |
| Apache TVM | apache/tvm | ~/ai/work4ai/讲透宇宙/03-查/讲透TVM;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/apache__tvm | 既有 |
| TorchAO QAT | pytorch/ao | ~/ai/work4ai/讲透宇宙/03-查/讲透ao | 既有 |
| BoTorch | meta-pytorch/botorch | ~/ai/work4ai/讲透宇宙/03-查/讲透botorch | 旧名单元 |
| Captum | meta-pytorch/captum | ~/ai/work4ai/讲透宇宙/03-查/讲透captum | 旧名单元 |
| FiftyOne | voxel51/fiftyone | ~/ai/work4ai/讲透宇宙/03-查/讲透fiftyone;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/voxel51__fiftyone | 既有 |
| Flower | flwrlabs/flower | ~/ai/work4ai/讲透宇宙/03-查/讲透flower | 旧名单元 |
| AWQ | mit-han-lab/llm-awq | ~/ai/work4ai/讲透宇宙/03-查/讲透llm-awq | 既有 |
| ONNX | onnx/onnx | ~/ai/work4ai/讲透宇宙/03-查/讲透onnx;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/onnx__onnx | 既有 |
| ONNX Runtime | microsoft/onnxruntime | ~/ai/work4ai/讲透宇宙/03-查/讲透onnxruntime;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/microsoft__onnxruntime | 既有 |
| Opacus | meta-pytorch/opacus | ~/ai/work4ai/讲透宇宙/03-查/讲透opacus | 旧名单元 |
| OpenCompass | open-compass/opencompass | ~/ai/work4ai/讲透宇宙/03-查/讲透opencompass | 既有 |
| Optuna | optuna/optuna | ~/ai/work4ai/讲透宇宙/03-查/讲透optuna;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/optuna__optuna | 既有 |
| Ray Tune | ray-project/ray | ~/ai/work4ai/讲透宇宙/03-查/讲透ray;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/ray-project__ray;~/ai/work4ai/讲透宇宙/05-侦/讲透DeepRL生态/ray | 既有 |
| SmoothQuant | mit-han-lab/smoothquant | ~/ai/work4ai/讲透宇宙/03-查/讲透smoothquant | 既有 |
| StreamingLLM | mit-han-lab/streaming-llm | ~/ai/work4ai/讲透宇宙/03-查/讲透streaming-llm | 既有 |
| TensorLy | tensorly/tensorly | ~/ai/work4ai/讲透宇宙/03-查/讲透tensorly | 既有 |
| Unsloth | unslothai/unsloth | ~/ai/work4ai/讲透宇宙/03-查/讲透unsloth;~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/unslothai__unsloth | 既有 |
| LiteLLM | BerriAI/litellm | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/BerriAI__litellm;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/BerriAI_litellm | 既有 |
| FlashAttention | Dao-AILab/flash-attention | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/Dao-AILab__flash-attention | 既有 |
| lm-evaluation-harness | EleutherAI/lm-evaluation-harness | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/EleutherAI__lm-evaluation-harness;~/ai/work4ai/讲透宇宙/05-侦/讲透Harness/EleutherAI_lm-evaluation-harness | 既有 |
| Megatron-LM | NVIDIA/Megatron-LM | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/NVIDIA__Megatron-LM;~/ai/work4ai/讲透宇宙/05-侦/讲透NVIDIA/Megatron-LM | 既有 |
| TensorRT-LLM | NVIDIA/TensorRT-LLM | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/NVIDIA__TensorRT-LLM;~/ai/work4ai/讲透宇宙/05-侦/讲透NVIDIA/TensorRT-LLM | 既有 |
| TensorRT | NVIDIA/TensorRT | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/NVIDIA__TensorRT;~/ai/work4ai/讲透宇宙/05-侦/讲透NVIDIA/TensorRT | 既有 |
| PySyft | OpenMined/PySyft | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/OpenMined__PySyft | 既有 |
| OpenRLHF | OpenRLHF/OpenRLHF | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/OpenRLHF__OpenRLHF;~/ai/work4ai/讲透宇宙/05-侦/讲透RL/OpenRLHF_OpenRLHF | 既有 |
| Portkey | Portkey-AI/gateway | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/Portkey-AI__gateway;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/Portkey-AI_gateway | 既有 |
| AutoGluon | autogluon/autogluon | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/autogluon__autogluon | 既有 |
| Axolotl | axolotl-ai-cloud/axolotl | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/axolotl-ai-cloud__axolotl | 既有 |
| Opik | comet-ml/opik | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/comet-ml__opik;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/comet-ml_opik | 既有 |
| DeepEval | confident-ai/deepeval | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/confident-ai__deepeval;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/confident-ai_deepeval | 既有 |
| Dolt | dolthub/dolt | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/dolthub__dolt | 既有 |
| xformers | facebookresearch/xformers | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/facebookresearch__xformers | 既有 |
| GGUF / llama.cpp 量化 | ggml-org/llama.cpp | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/ggml-org__llama.cpp | 既有 |
| SentencePiece | google/sentencepiece | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/google__sentencepiece | 既有 |
| LLaMA-Factory | hiyouga/LlamaFactory | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/hiyouga__LlamaFactory | 既有 |
| PEFT | huggingface/peft | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/huggingface__peft;~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/peft | 既有 |
| TGI | huggingface/text-generation-inference | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/huggingface__text-generation-inference | 既有 |
| tokenizers | huggingface/tokenizers | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/huggingface__tokenizers;~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/tokenizers | 既有 |
| TRL | huggingface/trl | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/huggingface__trl;~/ai/work4ai/讲透宇宙/05-侦/讲透RL/huggingface_trl;~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/trl | 既有 |
| Grad-CAM | jacobgil/pytorch-grad-cam | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/jacobgil__pytorch-grad-cam | 既有 |
| Langfuse | langfuse/langfuse | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/langfuse__langfuse;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/langfuse_langfuse | 既有 |
| MT-Bench | lm-sys/FastChat | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/lm-sys__FastChat | 既有 |
| Ludwig Hypernetwork Combiner | ludwig-ai/ludwig | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/ludwig-ai__ludwig | 既有 |
| Netron | lutzroeder/netron | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/lutzroeder__netron | 既有 |
| LIME | marcotcr/lime | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/marcotcr__lime | 既有 |
| NNI | microsoft/nni | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/microsoft__nni | 既有 |
| MLX | ml-explore/mlx | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/ml-explore__mlx | 既有 |
| MLflow | mlflow/mlflow | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/mlflow__mlflow;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/mlflow_mlflow | 既有 |
| ms-swift | modelscope/ms-swift | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/modelscope__ms-swift | 既有 |
| Ollama | ollama/ollama | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/ollama__ollama | 既有 |
| promptfoo | promptfoo/promptfoo | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/promptfoo__promptfoo;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/promptfoo_promptfoo | 既有 |
| PyTorch hooks / torch.fx | pytorch/pytorch | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/pytorch__pytorch | 既有 |
| Q-Former | salesforce/LAVIS | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/salesforce__LAVIS | 既有 |
| SHAP | shap/shap | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/shap__shap | 既有 |
| DVC | treeverse/dvc | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/treeverse__dvc | 既有 |
| verl | verl-project/verl | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/verl-project__verl;~/ai/work4ai/讲透宇宙/05-侦/讲透RL/verl-project_verl | 既有 |
| RAGAS | vibrantlabsai/ragas | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/vibrantlabsai__ragas;~/ai/work4ai/讲透宇宙/05-侦/讲透Agent/vibrantlabsai_ragas | 既有 |
| W&B | wandb/wandb | ~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/wandb__wandb | 既有 |
| Kong AI Gateway | Kong/kong | ~/ai/work4ai/讲透宇宙/05-侦/讲透AIOS/Kong_kong | 既有 |
| HELM | stanford-crfm/helm | ~/ai/work4ai/讲透宇宙/05-侦/讲透Harness/stanford-crfm_helm | 既有 |
| Garak | NVIDIA/garak | ~/ai/work4ai/讲透宇宙/05-侦/讲透NVIDIA/garak | 既有 |
| NeMo-RL | NVIDIA-NeMo/RL | ~/ai/work4ai/讲透宇宙/05-侦/讲透RL/NVIDIA-NeMo_RL | 既有 |
| slime | THUDM/slime | ~/ai/work4ai/讲透宇宙/05-侦/讲透RL/THUDM_slime | 既有 |
| SynthID-Text | google-deepmind/synthid-text | ~/ai/work4ai/讲透宇宙/05-侦/讲透google-deepmind/synthid-text | 既有 |
| Distil-Whisper | huggingface/distil-whisper | ~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/distil-whisper | 既有 |
| Hugging Face Hub | huggingface/huggingface_hub | ~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/huggingface_hub | 既有 |
| LightEval | huggingface/lighteval | ~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/lighteval | 既有 |
| Optimum | huggingface/optimum | ~/ai/work4ai/讲透宇宙/05-侦/讲透huggingface/optimum | 既有 |
| MiniLLM | microsoft/LMOps | ~/ai/work4ai/讲透宇宙/05-侦/讲透microsoft/LMOps | 既有 |
| LongRoPE | microsoft/LongRoPE | ~/ai/work4ai/讲透宇宙/05-侦/讲透microsoft/LongRoPE | 既有 |
| LIDA | microsoft/lida | ~/ai/work4ai/讲透宇宙/05-侦/讲透microsoft/lida | 既有 |
| Responsible AI Toolbox | microsoft/responsible-ai-toolbox | ~/ai/work4ai/讲透宇宙/05-侦/讲透microsoft/responsible-ai-toolbox | 既有 |
| LLM-eval | openai/simple-evals | ~/ai/work4ai/讲透宇宙/05-侦/讲透openai/simple-evals | 既有 |
| tiktoken | openai/tiktoken | ~/ai/work4ai/讲透宇宙/05-侦/讲透openai/tiktoken | 既有 |
| Transformer Debugger | openai/transformer-debugger | ~/ai/work4ai/讲透宇宙/05-侦/讲透openai/transformer-debugger | 既有 |

> 生成时间 2026-12-14 · 生成命令 `python3 /usr-data/data1/aiplus/model-ops/tools/w4_readme.py`（幂等重跑；除本行外两次输出逐字节相同）
> 镜像同步：在活语料根执行 `bash tools/mirror_to_work4ai.sh --regen-readme`（语料根＝`src/` 所镜像的源头目录）
> 镜像内 `src/tools/` 是脱敏后的参考副本（本地路径已按替换表改写），不可直接运行
> 深研卡见 `src/research/`；形式勘误见 `src/ERRATA-FORMAL.md`；台账见 `src/PROGRESS.md`

