# 克拉丽莎

塞缪尔·理查逊的书信体小说《克拉丽莎》中文翻译项目，使用 AI 辅助翻译，逐封对照英语底本整理。前六卷已译完，共三百一十八封信，其中第一卷四十四封，第二卷四十八封，第三卷六十二封，第四卷五十五封，第五卷三十六封，第六卷七十三封。各卷卷首均收录书信提要，第一卷另有原序和人物表。

**[进入在线阅读](https://yixin-zhu.github.io/Clarissa/)** · [翻译原则](翻译原则.md) · [英文底本来源](Clarissa-Markdown/sources.json)

每封中文稿保存在 `中文译稿/V卷号/L信号.md`，卷号两位、信号三位，与 `Clarissa-Markdown/units/` 的英文单元对应。提交至 main 后，GitHub Actions 会从译稿重新生成分卷目录和阅读页，发布到 GitHub Pages。

[译名表](译名表.md) 和 [全书大纲](全书大纲.md) 供译者参考，含人物身份与结局。九卷英文电子文本的来源、拆分方式和特殊信号见[底本说明](Clarissa-Markdown/README.md)。

第三卷有几处电子底本讹脱，英文对照保留底本文字。第五十一封信关于“名誉”和“不敢再试”的两句，译文据[牛津文本档案馆所收早期版](https://llds.ling-phil.ox.ac.uk/llds/xmlui/handle/20.500.14106/K051638.003)校读。第四十八封信中洛夫莱斯对约瑟夫说的那句话，底本把 “more rare” 漏作 “more are”，据[异本引文](https://www.collectionscanada.ca/obj/thesescanada/vol1/QMM/TC-QMM-47780.pdf#page=45)译为“比人们想的稀少”。

第四卷有几处拼写会改变句意。第二十封信中克拉丽莎说自己的过失是“无心”的，早期版作 *undesigned*。第五十二封信的谚语“和好人作伴，你也在好人之数”，早期版作 *of the number*。第三十六封信所引拉丁文中的 *poena* 和第四十三封信收信人的姓 *Harlowe* 也据早期版校读。阅读页可切换查看本项目所用的英文底本。[牛津文本档案馆所收第四卷](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.004/K051638.004.html)

第五卷卷首把若干封信合在一条提要下，其中一组漏列了第二十九封的信号；正文仍按底本收录全部三十六封。第九封信的一对原注同指第四卷第五封信，底本正文只印出第一处注号。对照页把第二处注号补在作者提示读者回看前信的括语旁。第二十封信中，洛夫莱斯在安娜原信的页边加了指号；中文在相应段首标 ☞，英文保留指号所在行。第三十封信中，方括号标出洛夫莱斯对第二十封所收豪小姐原信的增改，沿用底本编者的标法。

第五卷第八封信谈洛夫莱斯幼时所受的教导。电子底本在 “His natural bias” 后有缺文，中文据[牛津文本档案馆所收早期版第四册](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.004/K051638.004.html)补出克拉丽莎的推测。同册还保存了第二十封信的一则佚注，指向诺顿太太致豪小姐的信（本译本第四卷第二十六封）。这条补注在英汉对照中均已标明。第三十六封信里，洛夫莱斯连说三个指两个人的词，随即抱怨要把克拉丽莎和另一个男人「合在一个词里说」。电子底本作 *in one world*，中文据[早期版第五册](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.005/K051638.005.html)的 *in one word* 校读。早期版的分卷与本项目九卷本不同。

第六卷第十三封信署日，电子底本作 *Jan. 14*，中文据[早期版第五册第223页](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.005/K051638.005.html)译为六月十四日。第六十封信照录霍奇斯太太信头的“7月2日，星期六”，同卷第六十二封信则将7月2日记作星期日。第十六封信中第八张碎纸的信头在底本印作 *PAPER VIIII*，中文依相邻纸片的顺序作“第八张纸”。其中第十张拼录的诗句保留分行，方括号仍表示写在页边的字句。

第六卷另有三处有注号而没有注文。第八、第三十一封信据[早期版第五册](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.005/K051638.005.html)补回原注，分别指向本译本第五卷第二十封和第六卷第十八封。第六十四封信据[早期版第六册](https://llds.ling-phil.ox.ac.uk/llds/xmlui/bitstream/handle/20.500.14106/K051638.006/K051638.006.html)补回“见下一封信”。英汉对照均标明补注来源。

本地预览可运行 `python -m pip install -r reader/requirements.txt`、`python reader/build.py` 和 `python -m http.server 8000 --directory _site`。
