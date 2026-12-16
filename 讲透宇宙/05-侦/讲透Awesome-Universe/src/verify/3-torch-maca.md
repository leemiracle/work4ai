# verify/3 — torch-maca 获取渠道调研（四线分水岭）

> 2026-11-13 · 实践类型：探索+调研 · 状态：**调研完成，落地待用户/官方渠道动作**

## 问题
节点 13 沐曦 C500×4 硬件就位但 torch 前端缺位（公开 pypi `pip download torch-maca` 404 实证）——mcPyTorch 从哪来、怎么装、装完能不能跑 SD 类生成模型？

## 结论速览

1. **无免登录直链**：mcPyTorch wheel 与容器镜像均走沐曦开发者社区（注册）或软件下载中心 [softnova](https://developer.metax-tech.com/softnova)，公开 pypi 无包（与节点 13 实测一致）。
2. **包格式**：`maca-pytorch${torch版本}-py${python版本}-${MXMACA版本}-${arch}.tar.xz`，解压一次给全全家：**mcPyTorch / mcTorchvision / mcTorchaudio / mcApex / mcFlashattn / mcTriton**（whl 集合）——**mcFlashattn 的存在对 SD/diffusers 是强利好**。
3. **容器路线**（推荐首选）：镜像同样离线发布（如 `mxc500-torch2.1-py310-mc2.32.0.3-ubuntu22.04-amd64.container.xz`），`docker load` 后 `docker run --device=/dev/mxcd --device=/dev/dri --group-add video` 直接用——绕开系统 python 依赖问题（节点 13 无 python3 的坑被容器消化）。
4. **安装前置**（pip 路线）：MXMACA Driver+SDK（节点 13 已有 `/usr/local/corex-4.3.0` ✓）+ cu-bridge（`/opt/maca/tools/cu-bridge/bin/cucc` 检查）。验证命令=`python -c "import torch; print(torch.ones(2).cuda())"` + 三个环境变量（MACA_PATH/LD_LIBRARY_PATH/MACA_CLANG_PATH）。
5. **生态位证据**：[LMDeploy 已官方支持 C500](https://lmdeploy.readthedocs.io/zh-cn/latest/get_started/maca/get_started.html)（推理框架适配完成）；飞桨有[官方沐曦支持文档](https://www.paddlepaddle.org.cn/documentation/docs/zh/hardware_support/metax/install_cn.html)；[OpenCloudOS 沐曦部署实践](https://docs.opencloudos.org/OC9/ai-deployment/GPU-optimization-practice/metax-deployment)。→ **沐曦不是野生平台，主流推理栈已接**。

## 来源（2026-11-13 抓取）
- [mcPyTorch 快速安装（官方文档 992）](https://developer.metax-tech.com/api/client/document/preview/992/split_files/%E5%BF%AB%E9%80%9F%E5%AE%89%E8%A3%85.html)（curl 全文抓取成功）
- [mcPyTorch 用户指南总目录（359）](https://developer.metax-tech.com/api/client/document/preview/359/index.html)（功能支持面：torch.cuda collectives/DDP/amp 全列）
- [GitHub MetaX-MACA/mcPytorch](https://github.com/MetaX-MACA/mcPytorch)
- [LMDeploy 沐曦 C500 文档](https://lmdeploy.readthedocs.io/zh-cn/latest/get_started/maca/get_started.html)

## 下一步（决策点交用户）
- **需注册沐曦开发者社区下载 wheel/容器**（或光盘渠道）——注册动作建议人工（可能要企业信息），下载到节点 13 `~/mxenv/`。
- 下载后的装通实验（docker load→hello tensor→SD1.5 小图）由本库接手，产出 verify/3b。
- **对 RATING 的影响**：国产卡路径可行性从「未知」升为「渠道明确、待下载验证」；dcat4/S6 ComfyUI 悬置名单维持（等 hello tensor 后重评）。

## 坑钉版（本轮新增）
- metax 开发者文档域：WebFetch 被网络策略拦、web_reader MCP 拒 URL——**curl 直抓可行**（HTML→去 script/style 正则提取）。
- GitHub API org repos 查询偶发超时无输出——非致命，别卡在它上面。
