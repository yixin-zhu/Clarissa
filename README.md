# 克拉丽莎

塞缪尔·理查逊的书信体小说《克拉丽莎》中文翻译项目，使用 AI 辅助翻译，逐封对照英语底本整理。前四卷已译完，共二百零九封信，其中第一卷四十四封，第二卷四十八封，第三卷六十二封，第四卷五十五封。各卷卷首均收录书信提要，第一卷另有原序和人物表。

**[进入在线阅读](https://yixin-zhu.github.io/Clarissa/)** · [翻译原则](翻译原则.md) · [英文底本来源](Clarissa-Markdown/sources.json)

每封中文稿保存在 `中文译稿/V卷号/L信号.md`，卷号两位、信号三位，与 `Clarissa-Markdown/units/` 的英文单元对应。提交至 main 后，GitHub Actions 会从译稿重新生成分卷目录和阅读页，发布到 GitHub Pages。

[译名表](译名表.md) 和 [全书大纲](全书大纲.md) 供译者参考，含人物身份与结局。九卷英文电子文本的来源、拆分方式和特殊信号见[底本说明](Clarissa-Markdown/README.md)。

第三卷有几处电子底本讹脱，英文对照保留底本文字。第五十一封信关于“名誉”和“不敢再试”的两句，译文据[牛津文本档案馆所收早期版](https://llds.ling-phil.ox.ac.uk/llds/xmlui/handle/20.500.14106/K051638.003)校读。第四十八封信中洛夫莱斯对约瑟夫说的那句话，底本把 “more rare” 漏作 “more are”，据[异本引文](https://www.collectionscanada.ca/obj/thesescanada/vol1/QMM/TC-QMM-47780.pdf#page=45)译为“比人们想的稀少”。

第四卷有几处拼写会改变句意。第二十封信中克拉丽莎说自己的过失是“无心”的，早期版作 *undesigned*。第五十二封信的谚语“和好人作伴，你也在好人之数”，早期版作 *of the number*。第三十六封信所引拉丁文中的 *poena* 和第四十三封信收信人的姓 *Harlowe* 也据早期版校读。阅读页可切换查看本项目所用的英文底本。[牛津文本档案馆所收第四卷](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.004/K051638.004.html)

本地预览可运行 `python -m pip install -r reader/requirements.txt`、`python reader/build.py` 和 `python -m http.server 8000 --directory _site`。
