# 07 · Sparrowhawk 部署线：pynini_export、FAR 导出与 C++ 生产闭环

## 角色定位

tools/text_processing_deployment/ 是全仓唯一的部署面：把 Python 侧 pynini WFST 语法导出为 OpenFst FAR 文件，送进 C++ 生产后端 Sparrowhawk 跑。目录仅 8 件（671 行）：pynini_export.py 366 行是导出引擎，export_grammars.sh 108 行是流程编排，sh_test.sh 65 行驱动端到端容器测试，docker/{build.sh,launch.sh} 与 Dockerfile 40 行构成容器底座（README.rst :9 行是门面）。**这条线的存在理由**：pynini 只能在 Linux x86_64 上跑且建图以分钟计，生产 TTS/ASR 服务不可能带 Python 运行时——FAR 是"研究态 Python 图"与"服务态 C++ 图"之间的唯一载体，且**导出的 FAR 与 Sparrowhawk 版本锁死**（Dockerfile:38），不存在"跨后端移植"这回事。

## 内部结构

**pynini_export.py** 两个对称入口：itn_grammars()（:30）装配 `{'TOKENIZE_AND_CLASSIFY': ITNClassifyFst(...), 'verbalize': {'ALL': ITNVerbalizeFst().fst, 'REDUP': pynini.accep("REDUP")}}`（:33-40）；tn_grammars()（:46）同构，TNVerbalizeFst 显式 `deterministic=True`（:57）。语言解析不靠 if/elif 链而是**按 lang 动态 import + 别名**：`from ...inverse_text_normalization.en.taggers.tokenize_and_classify import ClassifyFst as ITNClassifyFst`（:149-152 一组语言一个分支，en/de/es 等各起一段 :164-196）。export_grammars()（:63）把 graphs 按 category 写成 `{out_dir}/{category}.far`，generator_main 落盘（:81）；输出目录命名三段式 `{language}_{grammars}_{input_case}`（:357）。两道闸：ru/es_en/hi_en/mr 四语只允许 ITN 导出，TN 直接 `raise ValueError('Only ITN grammars could be deployed...')`（:143-144）；未知语言 `KeyError(f"Language {args.language} is not defined for export.")`（:356）。CLI 面向脚本复用：--output_dir（:86）、--grammars 二选一 tn/itn（:117）、--input_case 默认 cased（:120）、--cache_dir（:132）、--overwrite_cache（:130）。

**export_grammars.sh** 是三段编排：whitelist 文件存在性检查转 flag（:69-71）→ 检查 cache 里 classify/tokenize_and_classify.far 与 verbalize/verbalize.far 是否已存在（:80-87，缺任一则强制 --overwrite_cache）→ 调 pynini_export.py（:91-92，`|| exit 1` 硬失败）→ 按 MODE 分叉：test/interactive 追加 `_${GRAMMARS}` 后先 docker/build.sh 再 docker/launch.sh（:102-105），export 模式到此为止（:107）。

**sh_test.sh** 是容器测试入口：echo 全部参数（:42-47）、whitelist 检查（:49-54）、调 export_grammars.sh --MODE="export"（:56-58）、然后把两个 FAR 拷进容器内 Sparrowhawk 的文档示例位 `documentation/grammars_${LANGUAGE}_${GRAMMARS}_${INPUT_CASE}/en_toy/{classify,verbalize}/`（:60-66）——en_toy 是 Sparrowhawk 的标准语法挂载点。

## 外部连接

- **Dockerfile 是一条时代锁定链**：FROM continuumio/miniconda3:25.3.1-1（:19）→ Debian stretch 已 EOL 只能走 archive.debian.org（:26）→ conda-forge thrax=1.3.4（:29，Google 文法工具）→ re2 钉 2022-02-01 tag（:30-31）→ **protobuf 2.5.0**（:32-34，2013 年的版本，Sparrowhawk 上游锁死）→ conda 库路径写进 ld.so.conf（:35-37）→ **clone anand-nv/sparrowhawk 的 nemo_tests 分支**（:38）→ shunit2 单测框架（:39）。勘误钉版（ONBOARDING §7.10）：**不是 google/sparrowhawk 上游，是 NVIDIA 内部 fork**——排查 C++ 行为差异必须看 fork。
- **CI 集成是 L2 级**：Jenkinsfile:500/:507/:514 三个 "Run Sparrowhawk test" stage 跑 sh_test.sh（:502/:509/:516），再由 tests/nemo_text_processing/en/ 的 test_sparrowhawk_inverse_text_normalization.sh（:503）等脚本驱动容器内比对——部署线不是"用户自己玩"，CI 每次提交都验。
- **一个侥幸兼容**：Jenkinsfile:538/:550 用 `--output=` 调 pynini_export.py，而 argparse 定义的是 `--output_dir`（pynini_export.py:86）——靠 argparse 无歧义前缀匹配才没炸，改参数名前先想想 CI。
- 上游依赖：FAR 由 en/graph_utils.py 的 generator_main 写出（nemo_text_processing/text_normalization/en/graph_utils.py:174），图本体来自 01-06 篇的三级范式。

## 数据流

导出流：语言 import 桥解析 ClassifyFst/VerbalizeFst（:149-196）→ tn/itn_grammars() 组装 dict（:30-60，REDUP 特殊键是重打分占位）→ export_grammars 按 category 写 FAR（:63-81）→ 落在 `{output_dir}/{language}_{grammars}_{input_case}/{classify,verbalize}/*.far`（:357）。部署流：export_grammars.sh 查缓存（:84-87）→ 未命中则 python 重建（分钟级）→ build.sh `docker build --rm -t sparrowhawk`（docker/build.sh:17-18）→ launch.sh `docker run --shm-size=4g --ulimit memlock=-1 --ulimit stack=64G`（docker/launch.sh:59-62），并把 tests/nemo_text_processing/ 整目录挂进容器（:64）——测试数据随容器跑。测试流：sh_test.sh 把新导出的两个 FAR 覆盖 en_toy 挂载位（:65-66）→ 容器内 Sparrowhawk 按 FAR 转写 → 宿主脚本比对期望输出。

## 设计决策

三个取舍。**FAR 而非在线建图**：研究侧改 Python 即时生效、生产侧吃预编译 FAR，代价是每次语法改动必须重新导出+重发，CI 三 stage 把这个成本变成门禁而非人责。**容器内锁死全套 2013-2022 时代依赖**：Sparrowhawk 对 thrax/protobuf 版本极度敏感，与其让用户解决依赖地狱，不如 40 行 Dockerfile 全钉死——stretch 存档源 + protobuf 2.5.0 是"冻结优先于更新"的教科书。**fork 而非上游**：nemo_tests 分支携带 NVIDIA 的适配补丁，与 google 上游有行为差——fork 是资产也是债（上游修复不会自动到来）。

## 新人提示

- 跑通最小闭环：`bash export_grammars.sh --MODE="interactive" --GRAMMARS="itn_grammars" --LANGUAGE="en"`（sh_test.sh:56 硬编码 --MODE="export" 只做导出，交互模式走 export_grammars.sh 的 :102-105 分支），进容器后 Sparrowhawk 提示符可直接打句子试 ITN。
- 导出失败先看 :143-144：ru/es_en/hi_en/mr 选 tn_grammars 是硬限制不是 bug；再看 :356 KeyError 是否拼错语言码。
- FAR 不生效先查三段式目录名（:357）——input_case 不同就是不同目录，cased/lower_cased 各一份 FAR。
- 改了 C++ 侧行为要重建镜像：build.sh 传 --no-cache（export_grammars.sh:95-97 的 FORCE_REBUILD 透传）。
- CI 上 Sparrowhawk stage 红了别只看 python 测试：sh_test.sh 的 exit code 串了 export→build→launch 三段，先定位死在哪段。
- 对比 Python 与 C++ 输出差异是排查金标准：同一句过 normalize.py 与容器内 Sparrowhawk，不一致即 fork 适配差异。
