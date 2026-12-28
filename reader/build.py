from dataclasses import dataclass
from hashlib import sha256
from html import escape
from pathlib import Path
import re
import shutil

import markdown
from annotations import ENCLOSURES, collect_notes, link_citations, mark_references, note_text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
BOOK = ROOT / "Clarissa-Markdown" / "units"
GITHUB = "https://github.com/yixin-zhu/Clarissa"
VOLUMES = "一二三四五六七八九"
ASSETS = {
    name: f"{name}?v={sha256((ROOT / 'reader' / name).read_bytes()).hexdigest()[:12]}"
    for name in ("reader.css", "reader.js")
}


@dataclass
class Letter:
    volume: str
    number: str
    title: str
    subtitle: str
    chinese: list[str]
    english: list[str]
    english_header: str

    @property
    def path(self):
        return f"letters/{self.volume}-{self.number}.html"

    @property
    def volume_title(self):
        return f"第{VOLUMES[int(self.volume[1:]) - 1]}卷"


def blocks(source):
    return re.split(r"\n[ \t]*\n", source.read_text(encoding="utf-8-sig").strip())


def load_letters():
    letters = []
    for path in sorted((ROOT / "中文译稿").glob("V[0-9][0-9]/L[0-9][0-9][0-9].md")):
        volume = path.parent.name
        original = blocks(BOOK / volume / path.name)
        translated = blocks(path)
        if len(translated) < 3 or not translated[0].startswith("## ") or not translated[1].startswith("### "):
            raise ValueError(f"{path} 需要信题、收发信信息和正文")
        letters.append(Letter(volume, path.stem, translated[0][3:], translated[1][4:],
                              translated[2:], original[2:], original[1].lstrip("# ")))
    for path in sorted((ROOT / "中文译稿").glob("V09/Z*.md")):
        original = blocks(BOOK / "V09" / path.name)
        translated = blocks(path)
        if len(original) != len(translated):
            raise ValueError(f"{path} 的中英段落数不一致")
        letters.append(Letter("V09", path.stem, translated[0][3:], translated[1][4:],
                              translated[2:], original[2:], original[1].lstrip("# ")))
    return letters


def md(value):
    # Gutenberg indents some quoted passages that contain a live note reference.
    value = value.strip("\r\n")
    if value.startswith("    ") and '<a class="note-ref"' in value:
        value = "\n".join("> " + line.strip().replace(">>>", "&gt;&gt;&gt;") for line in value.splitlines())
    return markdown.markdown(value, extensions=["sane_lists", "tables"])


def page(title, root, content, letter_path=""):
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · 克拉丽莎</title>
<meta name="description" content="塞缪尔·理查逊《克拉丽莎》中文译本，逐封阅读与英汉对照。">
<link rel="stylesheet" href="{root}{ASSETS['reader.css']}"><script defer src="{root}{ASSETS['reader.js']}"></script></head>
<body data-letter="{letter_path}"><a class="skip" href="#main">跳至正文</a>
<header><div class="bar"><a class="brand" href="{root}index.html"><i class="sigil" aria-hidden="true">C</i>克拉丽莎</a>
<nav aria-label="主导航"><a href="{root}index.html#contents">书信目录</a><a href="{GITHUB}" lang="en">GitHub</a></nav></div></header>
{content}
<footer><div><i lang="en">Clarissa</i><span>塞缪尔·理查逊</span></div><a href="{root}index.html#about">关于译本</a></footer>
</body></html>"""


def front_description(volume):
    return "序言、主要人物与书信提要" if volume == "V01" else "书信提要"


def catalogue(letters):
    sections = []
    for volume in dict.fromkeys(letter.volume for letter in letters):
        group = [letter for letter in letters if letter.volume == volume]
        items = "".join(f'<li><a href="{letter.path}"><strong>{escape(letter.title)}</strong>'
                        f'<span>{escape(letter.subtitle.replace("*", ""))}</span></a></li>' for letter in group)
        front = (f'<a href="letters/{volume}-Front.html">卷首 · {front_description(volume)}</a>'
                 if (ROOT / "中文译稿" / volume / "00-Front.md").exists() else "")
        sections.append(f'<details class="volume"><summary>{group[0].volume_title}</summary>'
                        f'{front}<ol>{items}</ol></details>')
    return "".join(sections)


def home(letters):
    first = letters[0]
    content = f"""<main id="main" class="home"><section class="hero">
<div class="intro"><p class="original-title" lang="en">Samuel Richardson</p><h1>克拉丽莎</h1>
<p class="subtitle" lang="en"><i>Clarissa, or the History of a Young Lady</i></p>
<p class="byline"><span>塞缪尔·理查逊 著</span> <span>朱奕新与GPT-6.2 Astra 译</span> <span>GPT-6.3 Astra 校订</span></p>
<a class="primary" id="start" href="{first.path}">从第一封读起</a></div>
<div class="letter-art" aria-hidden="true"><div class="stationery"><span>Miss Clarissa Harlowe</span><em>Harlowe-Place</em></div><div class="envelope"><b>C</b></div></div></section>
<section id="contents" class="contents"><div class="section-title"><h2>书信目录</h2><p>已译 {sum(letter.number.startswith("L") for letter in letters)} 封</p></div>
<div id="catalogue">{catalogue(letters)}</div></section>
<section id="about" class="about"><h2>关于译本</h2><p>这部小说由接连往来的书信组成。九卷书信依底本顺序收录，末卷另有结语和后记。阅读时可随时开启英文对照。</p>
<p>本译本使用 AI 辅助翻译。底本采用 Project Gutenberg 九卷电子文本的 GITenberg 镜像。</p>
<p><a href="{GITHUB}/blob/main/翻译原则.md">翻译原则</a>　<a href="{GITHUB}/blob/main/Clarissa-Markdown/sources.json">底本来源</a>　<a href="{GITHUB}/issues">反馈译文</a></p></section></main>"""
    return page("在线阅读", "./", content)


def render_notes(letter, notes, published):
    if not notes:
        return ""
    items = []
    previous = None
    for note in notes:
        paragraphs = []
        for pos in range(note.start, note.end + 1):
            zh = note_text(letter.chinese[pos-1], pos == note.start)
            en = note_text(letter.english[pos-1], pos == note.start)
            if (letter.volume, letter.number, note.start) == ("V05", "L024", 91):
                # The author cites three editorial references inside his own marginal note.
                for stars, label in (("****", "③"), ("***", "②"), ("**", "①")):
                    zh, en = zh.replace(stars, label), en.replace(stars, label)
            zh, previous = link_citations(zh, letter, published, previous)
            en = escape(en)
            if (letter.volume, letter.number, pos) in {("V08", "L002", 6), ("V08", "L006", 4)}:
                # The two enclosures contain numbered inventories. Keep one item per line.
                zh = re.sub(r"\s+(?=[2-9]\. )", "<br>", zh)
                en = re.sub(r"\s+(?=[2-9]\. [A-Z])", "<br>", en)
            if (letter.volume, letter.number, pos) == ("V08", "L055", 12):
                zh, en = ("<br>".join(escape(line.strip()) for line in text.strip().splitlines())
                          for text in (letter.chinese[pos-1], letter.english[pos-1]))
            paragraphs.append(f'<div class="passage" id="p{pos}"><p>{zh}</p>'
                              f'<div class="original" lang="en"><p>{en}</p></div></div>')
        items.append(f'<li>{"".join(paragraphs)}<a class="note-back" href="#ref-{note.number}" '
                     f'aria-label="原注 {note.number}，回到正文">↩ 回到正文</a></li>')
    return '<aside class="endnotes" aria-labelledby="notes-title"><h2 id="notes-title">原注</h2><ol>' + "".join(items) + '</ol></aside>'


def chapter(letter, links, published):
    equal = len(letter.chinese) == len(letter.english)
    annotated = equal and letter.number != "Front"
    notes = collect_notes(letter) if annotated else []
    note_positions = {pos for note in notes for pos in range(note.start, note.end + 1)}
    by_source = {}
    for note in notes:
        for source in (note.source, *note.additional_sources):
            by_source.setdefault(source, []).append(note)
    enclosures = ENCLOSURES.get((letter.volume, letter.number), []) if annotated else []
    starts = {start: label for start, _, label in enclosures}
    ends = {end for _, end, _ in enclosures}
    sections = []
    for pos, para in enumerate(letter.chinese, 1):
        if pos in note_positions:
            continue
        if pos in starts:
            label = starts[pos] if starts[pos].startswith("编者") else f"随信抄录 · {starts[pos]}"
            sections.append(f'<section class="enclosure" aria-labelledby="enc-{pos}">'
                            f'<h2 id="enc-{pos}">{escape(label)}</h2>')
        original = letter.english[pos-1] if equal else ""
        if (letter.volume, letter.number, pos) in {("V06", "L012", 3), ("V07", "L055", 5),
                                                  ("V07", "L067", 4), ("V07", "L082", 5), ("V08", "L043", 21),
                                                  ("V09", "L042", 30)}:
            para, _ = link_citations(para.lstrip(), letter, published)
            if (letter.volume, letter.number) == ("V07", "L055"):
                para = para.replace('V07-L041.html"', 'V07-L041.html#p16"')
        if pos in by_source:
            para = mark_references(para, by_source[pos], letter.chinese, position=pos)
            original = mark_references(original, by_source[pos], letter.english, english=True, position=pos)
        en = f'<div class="original" lang="en">{md(original)}</div>' if equal else ""
        sections.append(f'<section class="passage" id="p{pos}">{md(para)}{en}</section>')
        if pos in ends:
            sections.append('</section>')
    if not equal:
        sections.append('<section class="original" lang="en"><h2>英文原文</h2>' +
                        md("\n\n".join(letter.english)) + '</section>')
    subtitle = escape(letter.subtitle)
    relationship = ""
    subtitle_notes = by_source.get(0, [])
    if annotated:
        relation = re.search(r"［(答第[^］]+|续第[^］]+|附第[^］]+|第[^］]+封信中所指的来信|(?:此时)?尚未收到[^］]+)］", letter.subtitle)
        if relation:
            subtitle = escape(letter.subtitle.replace(relation[0], "").strip())
            description, _ = link_citations(relation[1], letter, published)
            relation_notes = [note for note in subtitle_notes if note.marker in relation[1]]
            if relation_notes:
                description = mark_references(description, relation_notes, letter.chinese, position=0)
                subtitle_notes = [note for note in subtitle_notes if note not in relation_notes]
            relationship = f'<p class="letter-relation">来信关系 · {description}</p>'
    english_header = escape(letter.english_header)
    if subtitle_notes:
        subtitle = mark_references(subtitle, subtitle_notes, letter.chinese, position=0)
    if 0 in by_source:
        english_header = mark_references(english_header, by_source[0], letter.english, english=True, position=0)
    content = f"""<main class="reading" id="main"><div class="reader-tools" hidden>
<label><input id="bilingual" type="checkbox"> 英文对照</label>
<label>字号 <select id="size"><option value="small">小</option><option value="normal" selected>标准</option><option value="large">大</option><option value="wide">特大</option></select></label>
<label><input id="night" type="checkbox"> 夜间</label></div>
<article><div class="letter-heading"><p class="volume-label">{letter.volume_title}</p><h1>{escape(letter.title)}</h1>
<p>{subtitle}</p>{relationship}<p lang="en" class="original">{english_header}</p></div>
{''.join(sections)}{render_notes(letter, notes, published)}</article><nav class="turn" aria-label="翻页">{''.join(links)}</nav></main>"""
    return page(f"{letter.volume_title} · {letter.title}", "../", content, letter.path)


def build():
    letters = load_letters()
    if not letters:
        raise ValueError("没有找到中文译稿")
    published = {(letter.volume, letter.number): letter for letter in letters}
    (OUT / "letters").mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(home(letters), encoding="utf-8")
    for i, letter in enumerate(letters):
        links = []
        front_file = ROOT / "中文译稿" / letter.volume / "00-Front.md"
        if letter.number == "L001" and front_file.exists():
            front = Letter(letter.volume, "Front", "卷首", front_description(letter.volume),
                           blocks(front_file), blocks(BOOK / letter.volume / front_file.name), "")
            front_links = ['<a href="../index.html#contents">回到书信目录</a>',
                           f'<a href="../{letter.path}">读第一封信</a>']
            if i > 0:
                front_links.insert(0, f'<a href="../{letters[i-1].path}">上一卷末封</a>')
            (OUT / front.path).write_text(chapter(front, front_links, published), encoding="utf-8")
            links.append(f'<a href="../{front.path}">本卷卷首</a>')
        elif i > 0:
            previous = letters[i-1]
            label = "上一封" if letter.number.startswith("L") else previous.title
            links.append(f'<a href="../{previous.path}">{escape(label)}</a>')
        links.append('<a href="../index.html#contents">回到书信目录</a>')
        if i + 1 < len(letters):
            following = letters[i+1]
            if following.volume != letter.volume and (ROOT / "中文译稿" / following.volume / "00-Front.md").exists():
                links.append(f'<a href="../letters/{following.volume}-Front.html">下一卷 · 卷首</a>')
            else:
                label = "下一封" if following.number.startswith("L") else following.title
                links.append(f'<a href="../{following.path}">{escape(label)}</a>')
        (OUT / letter.path).write_text(chapter(letter, links, published), encoding="utf-8")
    for name in ASSETS:
        shutil.copyfile(ROOT / "reader" / name, OUT / name)


if __name__ == "__main__":
    build()
