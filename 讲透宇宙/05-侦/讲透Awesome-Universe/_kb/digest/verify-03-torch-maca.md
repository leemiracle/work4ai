---
unit: verify-03-torch-maca
title: 验证 3：torch-maca 获取渠道调研
type: record
source: verify/3-torch-maca.md
level: 工程
topics: [调研记录, torch-maca, mcPyTorch, 沐曦 C500, MXMACA, 容器镜像, 国产卡适配, SD 类模型, LMDeploy, 悬置名单, 四线分水岭, 节点 13]
related: [card-shortdrama, card-rating, verify-04-gpt-sovits-cpu, verify-18-portrait-ep3, verify-19-i2v-ep4]
---
# 验证 3：mcPyTorch 没有免登录直链、容器路线是推荐首选——一份「渠道明确、落地待动作」的调研，不是跑通记录（29 行）
2026-11-13 的探索＋调研（L3），标题自称「四线分水岭」（L1）：节点 13 沐曦 C500×4 硬件就位而 torch 前端缺位，公开 pypi 装不到（L6）。对 agent 的用处：在国产卡上装 PyTorch 之前先读这份——五条结论给的是渠道、包格式、容器命令与验证命令（L10-14），但它是文档调研，落地与否要看后续验证件。

## 根本价值
回答「mcPyTorch 从哪来、怎么装、装完能不能跑 SD 类生成模型」（L6）。独特之处是前两问有答案（渠道与装法，L10-13），第三问留成了待办——并把 RATING 里的国产卡路径从「未知」升为「渠道明确、待下载验证」（L25）。

## 关键结论
- 状态：调研完成，落地待用户/官方渠道动作；实践类型＝探索+调研（L3）。
- 问题：节点 13 沐曦 C500×4 硬件就位但 torch 前端缺位，公开 pypi `pip download torch-maca` 404 实证（L6）。
- 无免登录直链：mcPyTorch wheel 与容器镜像均走沐曦开发者社区（注册）或软件下载中心 softnova，公开 pypi 无包，与节点 13 实测一致（L10）。
- 包格式：`maca-pytorch${torch版本}-py${python版本}-${MXMACA版本}-${arch}.tar.xz`，解压一次给全 mcPyTorch / mcTorchvision / mcTorchaudio / mcApex / mcFlashattn / mcTriton（whl 集合）；mcFlashattn 的存在对 SD/diffusers 是强利好（L11）。
- 容器路线（推荐首选）：镜像同样离线发布，如 `mxc500-torch2.1-py310-mc2.32.0.3-ubuntu22.04-amd64.container.xz`；docker load 后 `docker run --device=/dev/mxcd --device=/dev/dri --group-add video` 直接用，绕开系统 python 依赖问题（节点 13 无 python3 的坑被容器消化）（L12）。
- 安装前置（pip 路线）：MXMACA Driver+SDK（节点 13 已有 `/usr/local/corex-4.3.0`）＋cu-bridge（`/opt/maca/tools/cu-bridge/bin/cucc` 检查）（L13）。
- 验证命令：`python -c "import torch; print(torch.ones(2).cuda())"` ＋三个环境变量（MACA_PATH/LD_LIBRARY_PATH/MACA_CLANG_PATH）（L13）。
- 生态位证据：LMDeploy 已官方支持 C500（推理框架适配完成），飞桨有官方沐曦支持文档，另有 OpenCloudOS 沐曦部署实践——沐曦不是野生平台，主流推理栈已接（L14）。
- 来源（2026-11-13 抓取）：mcPyTorch 快速安装（官方文档 992，curl 全文抓取成功）；用户指南总目录（359，功能支持面：torch.cuda collectives/DDP/amp 全列）；GitHub MetaX-MACA/mcPytorch（L17-19）。
- 下一步：需注册沐曦开发者社区下载 wheel/容器（或光盘渠道），注册动作建议人工（可能要企业信息），下载到节点 13 `~/mxenv/`（L23）。
- 下一步：下载后的装通实验（docker load→hello tensor→SD1.5 小图）由本库接手，产出 verify/3b（L24）。
- 对 RATING 的影响：国产卡路径可行性从「未知」升为「渠道明确、待下载验证」；dcat4/S6 ComfyUI 悬置名单维持，等 hello tensor 后重评（L25）。
- 抓取坑：metax 开发者文档域 WebFetch 被网络策略拦、web_reader MCP 拒 URL，curl 直抓可行（HTML→去 script/style 正则提取）（L28）；GitHub API org repos 查询偶发超时无输出，非致命（L29）。

## 去哪查
- L1-4 文首：日期（2026-11-13）、实践类型、状态
- L5-7 问题：C500 就位而 torch 前端缺位
- L8-15 结论速览：L10 渠道／L11 包格式／L12 容器路线／L13 pip 前置与验证命令／L14 生态位证据
- L16-21 来源：四条外链（官方文档 992、指南 359、GitHub、LMDeploy）
- L22-26 下一步：注册下载、装通实验、对 RATING 的影响
- L27-29 坑钉版：文档域抓取与 GitHub API 超时

## 何时来查
- 问「沐曦 C500 上 torch 从哪下、走 pip 还是容器」→ 先读本 digest，再读 L8-15、L22-26
- 问「装完怎么验证 torch 真的跑在卡上」→ 读 L13
- 问「国产卡这条路的评级为什么还挂着悬置」→ 读 L25，并对照 card-shortdrama 的 S4、S6

## 局限与勘误
- 源件自标状态：调研完成，落地待用户/官方渠道动作（L3）；「装完能不能跑 SD 类生成模型」这一问在本件没有答案（L6），装通实验留作 verify/3b（L24），本语料未见该件。
- 结论来自 2026-11-13 抓取的官方文档与社区页（L16-20）；涉及节点 13 的只有环境事实（pypi 404、无 python3、corex 路径，L6、L12-13），卡上跑通的记录要等装通实验（L24）。
- 镜像名只是「如」举的一例（L12）；源件未说明该镜像与其后实际用于 SD-Turbo、Wan2.2 的容器是否同一个。
- 悬置名单维持原判（L25），即本件不构成 dcat4/S6 可用的证据。
- 源件未见验收 caveat。
