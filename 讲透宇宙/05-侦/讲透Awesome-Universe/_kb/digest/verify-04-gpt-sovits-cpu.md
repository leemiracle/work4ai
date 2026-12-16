---
unit: verify-04-gpt-sovits-cpu
title: 验证 4：GPT-SoVITS CPU 推理（shortdrama）
type: record
source: verify/4-gpt-sovits-cpu.md
level: 工程
topics: [验证记录, shortdrama 线, GPT-SoVITS, TTS 层钉版, CPU 推理, 九层依赖链, HF_HUB_OFFLINE, huggingface-hub 版本冲突, G2PWModel, hf-mirror 302, Content-Length 对账法, pkill -f 自匹配, 节点 13]
related: [verify-08-wav2lip, verify-13-end-to-end, verify-16-episode1, verify-03-torch-maca, card-shortdrama, card-rating]
---
# 验证 4：GPT-SoVITS 在节点 13 宿主机 CPU 上合成出一句中文 wav，★升格「已验证」——附九层依赖链逐层修法（39 行）
2026-11-13 深夜的 RATING #4 验证，跨两次死机（L3）：运行模式是沐曦 C500 宿主机 python、CPU 模式 is_half=false（L6），终果是 396,844 B 的 RIFF wav（L37）。对 agent 的用处：一份九层「每层一错、按修复顺序」排好的依赖故障表（L8-19），外加几条可跨项目复用的元坑（L30-34）。

## 根本价值
回答「GPT-SoVITS 推理 1 句中文能不能产出 wav、把 TTS 层钉版」（L6）。独特之处是把模型源、下载、依赖冲突、缺文件、离线、漏装、缺模型七类故障拆成九层并各给根因与修法（L8-19），其中层 6 的根因最反直觉：transformers 的联网检查在无外网机器上伪装成文件缺失（L16）。

## 关键结论
- 状态：PASS——★升格「已验证」（L3）。
- 假设（RATING #4）：GPT-SoVITS 在节点 13（沐曦 C500 宿主机 python，CPU 模式 is_half=false）推理 1 句中文→产出 wav→TTS 层钉版（L6）。
- 层 1 模型源：modelscope `RVC-Boss/GPT-SoVITS` 404，根因是模型仓 id 想当然；真源＝lj1995/GPT-SoVITS（HF）＋XXXXRT/GPT-SoVITS-Pretrained（魔搭镜像，仓库残缺：GET 散文件判空）（L11）。
- 层 2 下载：hf-mirror 302 指回 huggingface 本尊（只代理元数据），n13 对 hf 000/SSL reset；修法＝本机（clash）拉→scp 内网推送，1.1GB=90s 对外网 1h（L12）。
- 层 3 依赖：`huggingface-hub==2.4.0` ImportError——v4 脚本 `-U huggingface_hub` 破坏 transformers（要 <1.0）；修法＝`pip install "huggingface-hub<1.0"`（0.36.2）（L13）。
- 层 4-5 缺文件：roberta vocab 15B 是 "Entry not found" 错误页被当文件写入（lj1995 仓根本没这俩文件），从 hfl 原仓补 vocab.txt(109KB)+tokenizer_config.json（L14）；hubert feature extractor OSError 是漏 preprocessor_config.json(212B)（L15）。
- 层 6 离线：transformers 联网检查在无外网机器伪装成文件缺失（手动 local_files_only=True 可过＝决定性证据）；修法＝`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`，API 起载 10s（L16）。
- 层 7-8 漏装：TorchCodec required（torch 2.14 音频加载切 torchcodec 后端）→`pip install torchcodec`（L17）；No module resampy（requirements 首轮 timeout 漏装）→补 resampy+pydub+einops（L18）。
- 层 9 缺模型：合成期 Connection reset by peer——G2PWModel 缺失触发 g2pw/onnx_api.py:74 自动下载（README 安装第 2 步漏）；修法＝G2PWModel.zip（魔搭 XXXXRT，本机拉→scp；n13 对魔搭 CDN zip 同样 SSL reset＝钉版三证）（L19）。
- 运行配方：环境 `/root/mxenv/sovits-env`（torch 2.14.1 CPU + torchcodec + resampy + hf-hub<1.0）（L23）；`export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`（L25）；`python api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml`，~10s 起（L26）。
- 元坑：Content-Length 对账法——curl rc≠0 ≠ 未完成，对 HEAD 的 Content-Length 校验可抓「其实已完整」（roberta 651MB 非 1.3GB 勘误同法）（L31）。
- 元坑：pkill -f 自匹配第三形态（L32）——同命令行内既有 bracket 防匹配串又有裸调用串时 bracket 失效，杀进程与启动分两条 ssh（L32）；n13 与本机差 ~22min，mtime 判活要先 date 对时（L33）。
- 脚本工具链：tools/n13_{sovits,go,final,g2pw}.sh＋n13_fix_v*.sh（演进史）＋sovits_par_dl.sh（本机 4 流并行断点续传）（L34）。
- 终果（2026-11-13 21:5x G2PW 就位后一次通过）：API_UP 10s；POST /tts → wav 396,844 B（RIFF magic 验证过），ELAPSED≈10s 级（CPU 单句，G2PW onnx 635MB 加载含在首调内）（L36-37）。
- 终判：TTS 层钉版；TTS（#4）→Wav2Lip（#8）两环全通，dcat2 数字人管线在国产卡宿主机 CPU 即可跑（L38）；产出 /root/mxenv/tts_out.bin，G2PW 真实 zip=589MB（非传说的 1GB+）（L39）。

## 去哪查
- L1-4 文首：日期（跨两次死机）与状态行
- L5-7 问题：RATING #4 假设与运行模式
- L8-20 九层依赖链全钉版：L11-12 模型源与下载／L13-16 依赖、缺文件与离线变量／L17-19 torchcodec、resampy、G2PW
- L21-29 运行配方：环境、模型目录、环境变量、API 启动与 POST 示例
- L30-35 元坑钉版：L31 Content-Length 对账／L32 pkill 自匹配／L33 双时钟差／L34 脚本工具链
- L36-39 终果：一次通过的数字与终判

## 何时来查
- 问「无外网机器上 GPT-SoVITS 起不来，按什么顺序排」→ 先读本 digest，再读 L8-20、L21-29
- 问「transformers 明明文件都在却报缺文件」→ 读 L16
- 问「大文件下载中断，怎么判断其实已经下完」→ 读 L31
- 问「CPU 上一句 TTS 要多久」→ 读 L36-37

## 局限与勘误
- 跑在宿主机 CPU 上（L6）：本件不构成 GPT-SoVITS 在沐曦卡上走 GPU 推理的证据。
- 源件给的通过证据是 wav 的 RIFF magic 与体积（L37）；音色相似度等质量指标源件未记录，所用 ref 音频在示例里是占位（L27）。
- ELAPSED≈10s 级含首调的 G2PW onnx 635MB 加载（L37）；稳态单句耗时源件未记录。
- 过程跨两次死机（L3）；九层是「每层一错，按修复顺序」的表（L8）。
- 源件未见验收 caveat。
