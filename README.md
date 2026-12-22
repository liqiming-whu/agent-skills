# agent-skills

我写的通用 Agent Skill 合集。每个 Skill 是 `skills/` 下的一个目录，目录里的 `SKILL.md` 带 frontmatter，可以直接放进支持 Agent Skills 的工具（Claude、Codex、Operit 等）使用。

## 本仓库的 Skill

| Skill | 用途 |
|---|---|
| [de-astra](skills/de-astra/) | 把 gpt-6-astra 风格的科研文稿、文献报告和技术文档改成自然的科研表达：替换软件工程黑话，合并堆叠的防御性否定，领域惯用英文术语（如 track、call peak、reads）保留原文。 |
| [bioinfo-lab-report](skills/bioinfo-lab-report/) | 配合 `de-astra` 起草或改写生信实验报告与实验日报：极简少字，标题用逗号连接的“做了什么，做了什么”平实句式，校准生信记录的中英文用词边界（如保留 repeats、z score、cluster、guide、isoform、workflow、normalize、track、footprint，保留中文粗线期/圆形精子细胞/比对，去掉评估/口径/复核等公文词；不用于学位大论文正文）。 |
| [astra-generator](skills/astra-generator/) | de-astra 的逆向版，娱乐向：把正常的中英文表达改写成 gpt-6-astra 腔（工程黑话、堆叠的防御性否定、流程罗列），分轻度、中度、满级三档，用于整蛊、玩梗和礼貌地反驳网友。 |
| [codex-memory-bridge](skills/codex-memory-bridge/) | 整理 Codex 新旧两套本地记忆，导出适合 ChatGPT Work 的长期偏好，按设备增量备份脱敏摘要到个人私有 GitHub 仓库。 |

## 安装

把 `skills/` 下需要的目录整个复制到所用工具的 skills 目录，例如 Claude Code 的 `~/.claude/skills/`。在 claude.ai 上可以把该目录打包成 zip 后在设置里上传。

### Codex 记忆桥

需要 Python 3.9 或以上版本，脚本只用标准库。把完整目录放到 `~/.agents/skills/` 后，输入 `$codex-memory-bridge 预览本地记忆`。预览不会提交文件。备份可用已连接的 GitHub 账户或本机 GitHub CLI，目标必须是独立的个人私有仓库。通过 [操作说明](skills/codex-memory-bridge/references/workflow.md) 配置设备和定时任务。上传备份与写入 ChatGPT 账户记忆是两个独立操作。

## 我的其他 Skill 仓库

| 仓库 | 内容 |
|---|---|
| [my-operit-skills](https://github.com/liqiming-whu/my-operit-skills) | 在 Operit 上开发的 Skill 合集：酒馆角色迁移到 Operit、火山方舟 Seedream 生图、RP 文风润色、中文文稿审校。 |
| [comfyui-skills](https://github.com/liqiming-whu/comfyui-skills) | ComfyUI 工作流创作与校验、性能测量、Krea 2 提示词工程、LoRA 训练与评估。 |
| [writer-novel-style-distiller](https://github.com/liqiming-whu/writer-novel-style-distiller) | 中文小说文风蒸馏、主角魅力分析与完结收束设计。 |
| [operit-plugin-dev-skill](https://github.com/liqiming-whu/operit-plugin-dev-skill) | Operit 插件开发指南，分 PC 端和手机端（operit-plugin-dev-pro）两个版本。 |
| [gpt-image-2-female-character-prompt-skill](https://github.com/liqiming-whu/gpt-image-2-female-character-prompt-skill) | 为 gpt-image-2 编写成年女性角色封面、角色卡和宣传插画的提示词。 |

## 许可证

[MIT](LICENSE)
