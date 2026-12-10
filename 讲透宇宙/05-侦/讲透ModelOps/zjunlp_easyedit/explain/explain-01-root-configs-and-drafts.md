# explain-01 · 仓根配置、说明与开发草稿（图谱层 1，8 文件）

## 1. 角色定位

图谱层 1 是仓根的「门厅」：两份主 README（1.0 与 2.0 各一份）、三份 requirements、一个 Dockerfile、两个开发草稿脚本。这一层不含任何库代码——`easyeditor/` 与 `steer/` 两个顶层包的入口都在各自子树里——但它是**用法与环境的唯一权威文档**，也是贡献者理解「这个仓自我定位」的第一站。八件：`README.md`（1238 行）、`README_2.md`（620 行）、`requirements.txt`（33 行）、`requirements_2.txt`（313 行）、`colab_requirements.txt`（11 行）、`Dockerfile`（57 行）、`edit.py`（3119 行）、`multimodal_edit.py`（817 行）。注意仓根另有 `steering.py`／`vectors_generate.py`／`vectors_apply.py`／`axbench.py`／`multimodal_steering.py` 五个 hydra 应用，它们归图谱层 11（steer 线），不在本层。

## 2. 内部结构

**README.md**（1.0 主文档）：`README.md:177` 起是 Knowledge Editing 任务定义区，`README.md:284` 起的 Overview 给出方法三分类——Memory-based（`README.md:304`）、Meta-learning（`README.md:305`）、Locate-then-edit（`README.md:306`）——与 LLM/LMM 支持矩阵；`README.md:675` Requirements、`README.md:732` Use EasyEdit、`README.md:738` 起是 BaseEditor 七步上手（Step1 选模型 yaml 在 `README.md:749` 附近、Step2 `from easyeditor import MENDHyperParams` 在 `README.md:763`、Step4 `BaseEditor.from_hparams` 在 `README.md:788`）；`README.md:1001` 起 KnowEdit 数据集用法；`README.md:1081` 起贡献指南（New Method／New Dataset 两节）。

**README_2.md**（2.0/steering 主文档）：`README_2.md:26` 起的 IMPORTANT NOTE 明说 EasyEdit2 与原版 EasyEdit **需要不同的 Python 包**、请用全新环境；`README_2.md:70` Implements Methods 列激活类（CAA/LM-Steer/SAE Feature/STA/RePS/Vector Prompt）与 prompt 类方法；`README_2.md:104` Quickly Start（`README_2.md:111`-`README_2.md:113` 建 conda 环境＋`pip install -r requirements_2.txt`、`README_2.md:130` `python steering.py`）；`README_2.md:221` Customizing Steering 逐步展开「生成向量（`README_2.md:258`）→ 应用（`README_2.md:321`）→ 生成（`README_2.md:329`）」的自定义代码；`README_2.md:415` Data Preparation、`README_2.md:474` Vector Library、`README_2.md:506` Evaluation。

**三份 requirements**：`requirements.txt` 是 1.0 线 33 个精确钉版依赖（`requirements.txt:1` torch==2.9.1、`requirements.txt:19` transformers==5.5.4、`requirements.txt:23` peft==0.18.0、`requirements.txt:22` openai==2.8.1、`requirements.txt:30` zhipuai）；`requirements_2.txt` 是 2.0 线 313 行全量锁死（含 vllm、transformer-lens、sae-lens、gradio、ray——1.0 版全无）；`colab_requirements.txt`（11 行）是 Colab 用旧依赖（`colab_requirements.txt:1` datasets==1.18.3、`colab_requirements.txt:7` openai==0.27.9、`colab_requirements.txt:8` peft==0.7.1）——注意 `easyeditor/models/ft_api/ft_api_main.py:43` 的 `openai.api_key = …` 旧 SDK 写法与 colab 这份同代，与 requirements.txt 的 openai==2.8.1 不同代。

**Dockerfile**（57 行）：`Dockerfile:2` FROM ubuntu:22.04 → `Dockerfile:24` 装 Miniconda → `Dockerfile:32` `git clone https://github.com/zjunlp/EasyEdit.git`（clone 上游而非 COPY 本仓，本地改动不进镜像）→ `Dockerfile:36` `COPY environment.yml` + `Dockerfile:37` `conda env create` → `Dockerfile:47`-`Dockerfile:48` 再装 requirements.txt → `Dockerfile:54` `EXPOSE 8888`。

**edit.py**（3119 行开发草稿）：93 个 `def test_` 函数按「test_<方法>_<模型>」模板拼盘——从 `edit.py:17` 的 `test_KE`、`edit.py:33` 的 `test_KN`、`edit.py:183` 的 `test_ROME` 到 `edit.py:2941` 的 `test_deepedit_api`、`edit.py:2950` 的 `test_DPO_llama`；全文件 64 处 `pdb.set_trace`。头部 import（`edit.py:1`-`edit.py:10`）一次性把 23 个超参类从 easyeditor 顶层拉进来。

**multimodal_edit.py**（817 行多模态草稿）：43 个顶层函数分三族（train_ 19／edit_ 8／test_ 14，另有 `print_result` 等两个辅助函数）——train_ 族（如 `multimodal_edit.py:25` 起 train_MEND 系列，全部 `MENDMultimodalTrainingHparams.from_hparams('hparams/TRAINING/MEND/…')`，`multimodal_edit.py:26` 是第一处）、edit_ 族（`multimodal_edit.py:353` 起 edit_IKE 系列、`multimodal_edit.py:754` `edit_WISE`）、test_ 族（`multimodal_edit.py:183` 起）；`multimodal_edit.py:13` 的 `print_result` 打五指标。

## 3. 外部连接

两个草稿是图谱层 2／4／5 算法的**消费者**：`edit.py:1` 导入 `BaseEditor`（定义在 `easyeditor/editors/editor.py:98`），`edit.py:8` 导入三个数据集类（注册在 `easyeditor/dataset/__init__.py:1`-`easyeditor/dataset/__init__.py:16`）。`multimodal_edit.py` 对应消费 `MultimodalEditor`（`easyeditor/editors/multimodal_editor.py:139`）。README 是文档节点，被图谱标 documents 边指向各算法目录（如 `README.md` 的方法链接指向 `examples/` 下的说明文档）。Dockerfile 与三份 requirements 是 config 节点，环境语义上约束全仓。

## 4. 数据流

这一层没有运行期数据流，只有**配置流**：requirements → conda/pip 环境 → 仓根 cwd 运行（无 setup.py，两个包靠 cwd 解析）。edit.py 的数据流是「硬编码 prompts/ground_truth/target_new 列表 → 超参类 from_hparams → `BaseEditor.from_hparams` → `editor.edit(...)`」——每个 test 函数自带 2-3 条样例，等于一份可运行的用法目录。multimodal_edit.py 的 train_ 族走 `MultimodalTrainer`（如 `hparams/TRAINING/MEND/minigpt4.yaml` 配置）、edit_/test_ 族走 `editor.edit_dataset(...)`（`multimodal_edit.py:712` 附近调用）＋COCO val2014 图像路径。

## 5. 设计决策

①**双 README 双环境**：1.0 与 2.0 的依赖代差大（transformers 5.5.4 vs vllm/sae-lens 全家桶），用两份 requirements＋IMPORTANT NOTE（`README_2.md:26`）硬隔离，代价是同一仓两套环境。②**Dockerfile 形同虚设**：`Dockerfile:36` 依赖仓内不存在的 environment.yml，且 `Dockerfile:32` clone 上游——本地构建必失败，实际装环境走 README 的 conda 命令。③**草稿不清理**：edit.py 的 93 个 test 函数里 `main()`（`edit.py:3020`）只激活 `test_deepedit_api()`（`edit.py:3116`），其余全靠手工改注释翻牌——这是作者个人的冒烟习惯，不是测试框架；`edit.py:22`／`edit.py:417`／`edit.py:1083`／`edit.py:1195` 的 `KEHyperParams.from_hparams(...)` 是死代码（仓内没有 KEHyperParams 类，NameError）。④**colab 版停更**：11 行旧依赖与主 requirements 完全不同代。

## 6. 新人提示

- 读代码别从 edit.py 开始精读——它是**草稿拼盘**，64 处 `pdb.set_trace`（如各 test 函数中段）会在你跑的时候打断；先读 README 的七步示例再回来把 edit.py 当「全方法×全模型的调用样例索引」查。
- 跑 1.0 与 2.0 请务必分环境（`README_2.md:26` 的警告是认真的）；装 1.0 用 `requirements.txt`，别误用 `colab_requirements.txt`。
- Dockerfile 当前不可用（environment.yml 缺失）；要容器化需自备该文件或改写。
- `edit.py` 里的 KE 相关条目（`edit.py:125` `test_KE_Hyperparams`、`edit.py:131` `test_KE_Meta_Train`）引用的 `KETrainingHparams` 是**存在的**（`easyeditor/trainer/training_hparams/ke_training_hparams.py`），但 `KEHyperParams` 不存在——两个名字别搞混。
- `multimodal_edit.py` 的函数名前缀（train_/edit_/test_）即用途：train_ 训超网络、edit_ 做编辑评测、test_ 多为更早的冒烟版；同方法常有 debug 后缀变体（如 `multimodal_edit.py:50`），非稳定 API。
