# 克拉丽莎

塞缪尔·理查逊的书信体小说《克拉丽莎》中文翻译项目，使用 AI 辅助翻译，逐封对照英语底本整理。第一卷四十四封、第二卷四十八封均已译完，共九十二封。两卷卷首均收录书信提要，第一卷另有原序和人物表。

**[进入在线阅读](https://yixin-zhu.github.io/Clarissa/)** · [翻译原则](翻译原则.md) · [英文底本来源](Clarissa-Markdown/sources.json)

每封中文稿保存在 `中文译稿/V卷号/L信号.md`，卷号两位、信号三位，与 `Clarissa-Markdown/units/` 的英文单元对应。提交至 main 后，GitHub Actions 会从译稿重新生成分卷目录和阅读页，发布到 GitHub Pages。

[译名表](译名表.md) 和 [全书大纲](全书大纲.md) 供译者参考，含人物身份与结局。九卷英文电子文本的来源、拆分方式和特殊信号见[底本说明](Clarissa-Markdown/README.md)。

本地预览可运行 `python -m pip install -r reader/requirements.txt`、`python reader/build.py` 和 `python -m http.server 8000 --directory _site`。
