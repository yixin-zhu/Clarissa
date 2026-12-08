"""Reading apparatus for the published Gutenberg letters. Passage IDs are one-based."""

import re
from dataclasses import dataclass
from html import escape


# Most original notes occupy one Markdown block. Longer notes continue across blocks.
NOTE_ENDS = {("V02", "L027", 10): 13, ("V02", "L042", 15): 16, ("V02", "L045", 22): 29,
             ("V04", "L033", 40): 42, ("V05", "L008", 27): 29,
             ("V05", "L024", 91): 94, ("V08", "L055", 11): 12, ("V09", "L055", 88): 89}

# The forged letter marks consecutive borrowed passages with a single repeated note.
ADDITIONAL_NOTE_SOURCES = {("V05", "L030", 35): (33,), ("V05", "L030", 60): (58,)}

# Boundaries of documents copied into a numbered letter. Adjacent documents sharing
# a signature and a new heading in the same source paragraph are grouped together.
ENCLOSURES = {
    ("V01", "L004"): [(37, 41, "祖父遗嘱节录")],
    ("V01", "L022"): [(26, 32, "克拉丽莎致哥哥"), (33, 35, "哥哥的回信")],
    ("V01", "L024"): [(3, 16, "哥哥的来信与克拉丽莎的答复")],
    ("V01", "L025"): [(10, 18, "克拉丽莎致母亲"), (21, 29, "母亲的回信"), (36, 38, "父亲的回信")],
    ("V01", "L029"): [(8, 20, "克拉丽莎致哥哥"), (23, 25, "哥哥的回信"),
                      (27, 33, "克拉丽莎致姐姐"), (34, 40, "姐姐的回信")],
    ("V01", "L032"): [(2, 15, "克拉丽莎致伯父"), (16, 23, "伯父的回信"),
                      (24, 81, "克拉丽莎与安东尼叔叔的往来书信")],
    ("V01", "L033"): [(2, 12, "克拉丽莎致索尔姆斯"), (13, 23, "索尔姆斯的回信与哥哥的来信")],
    ("V01", "L041"): [(2, 19, "母亲的来信"), (29, 31, "父亲的来信")],
    ("V01", "L042"): [(69, 71, "克拉丽莎致哥哥"), (85, 90, "哥哥的回信")],
    ("V02", "L006"): [(2, 9, "哥哥的来信"), (13, 19, "克拉丽莎的答复")],
    ("V02", "L007"): [(3, 10, "母亲的封面题字与哥哥的来信"), (11, 17, "克拉丽莎复哥哥")],
    ("V02", "L008"): [(2, 17, "哥哥的来信")],
    ("V02", "L009"): [(18, 37, "克拉丽莎致哥哥")],
    ("V02", "L010"): [(2, 8, "姐姐的来信"), (10, 12, "克拉丽莎致母亲"), (14, 16, "母亲的回信")],
    ("V02", "L015"): [(9, 13, "索尔姆斯的来信"), (15, 18, "克拉丽莎的答复"),
                      (21, 27, "赫维姨妈的来信"), (34, 37, "克拉丽莎致伯父")],
    ("V02", "L016"): [(3, 14, "伯父的来信"), (16, 22, "克拉丽莎的答复")],
    ("V02", "L017"): [(13, 15, "哥哥的来信"), (17, 23, "克拉丽莎致伯父")],
    ("V02", "L018"): [(2, 4, "伯父的回信")],
    ("V02", "L019"): [(49, 52, "克拉丽莎致伯父"), (54, 57, "伯父的回信"),
                      (59, 63, "克拉丽莎再致伯父"), (66, 69, "伯父的回信")],
    ("V02", "L020"): [(6, 21, "洛夫莱斯的来信"), (23, 25, "克拉丽莎的答复")],
    ("V02", "L046"): [(22, 33, "多莉·赫维致克拉丽莎")],
    ("V03", "L038"): [(2, 21, "多尔曼致洛夫莱斯")],
    ("V03", "L055"): [(4, 22, "阿拉贝拉先前写下的信")],
    ("V03", "L059"): [(12, 18, "克拉丽莎答第一封信的节录"), (20, 21, "克拉丽莎答第二封信的节录")],
    ("V04", "L003"): [(52, 65, "洛夫莱斯致贝尔福德的信节录")],
    ("V04", "L004"): [(27, 77, "洛夫莱斯致贝尔福德的信与宴前嘱咐")],
    ("V04", "L019"): [(13, 37, "莫登上校致克拉丽莎")],
    ("V04", "L020"): [(19, 46, "洛夫莱斯致贝尔福德的两封信节录")],
    ("V04", "L029"): [(25, 32, "豪小姐随信另附的一页")],
    ("V04", "L032"): [(2, 11, "洛夫莱斯写下的婚产条件")],
    ("V04", "L033"): [(43, 60, "洛夫莱斯致贝尔福德的四封信节录")],
    ("V04", "L036"): [(18, 22, "贝尔福德另致洛夫莱斯的信节录")],
    ("V04", "L043"): [(8, 22, "安东尼·哈洛向豪太太求婚的信"), (152, 165, "豪太太的答复")],
    ("V04", "L046"): [(21, 41, "洛夫莱斯所写的经过")],
    ("V04", "L048"): [(3, 12, "多卡斯抄出的克拉丽莎复信")],
    ("V04", "L049"): [(27, 34, "夏洛特·蒙塔古致洛夫莱斯"), (38, 39, "克拉丽莎致豪小姐的信节录")],
    ("V04", "L053"): [(39, 43, "克拉丽莎致豪小姐的信节录")],
    ("V05", "L008"): [(14, 39, "克拉丽莎致豪小姐的三封信节录")],
    ("V05", "L017"): [(40, 43, "克拉丽莎递出房门的信")],
    ("V05", "L018"): [(2, 9, "洛夫莱斯的第一张便笺"),
                      (10, 14, "克拉丽莎的答复"),
                      (15, 25, "洛夫莱斯再致克拉丽莎"),
                      (26, 31, "克拉丽莎的第二次答复"),
                      (32, 39, "洛夫莱斯的末一张便笺")],
    ("V05", "L020"): [(11, 93, "安娜·豪致克拉丽莎（以博蒙特小姐为收信人）"),
                      (94, 98, "洛夫莱斯拟以克拉丽莎名义所写的回信")],
    ("V05", "L022"): [(6, 12, "威尔致洛夫莱斯"),
                      (15, 17, "克拉丽莎托人送出的短笺"),
                      (22, 28, "克拉丽莎致洛夫莱斯的短笺")],
    ("V05", "L024"): [(185, 204, "署名汤姆林森的来信"),
                      (209, 220, "署名贝蒂夫人的来信"),
                      (221, 228, "署名夏洛特·蒙塔古的来信"),
                      (248, 258, "署名 M 勋爵的来信")],
    ("V05", "L030"): [(23, 64, "洛夫莱斯仿豪小姐笔迹所写的信")],
    ("V05", "L031"): [(3, 5, "洛夫莱斯冒用克拉丽莎名义所写的便笺")],
    ("V06", "L007"): [(5, 38, "安娜·豪致克拉丽莎（信封题作哈丽雅特·卢卡斯收）")],
    ("V06", "L009"): [(2, 2, "结婚许可证")],
    ("V06", "L011"): [(42, 45, "署名贝蒂·劳伦斯的便笺")],
    ("V06", "L016"): [(24, 30, "克拉丽莎的第一张纸"),
                      (32, 33, "克拉丽莎的第二张纸"),
                      (34, 35, "克拉丽莎的第三张纸"),
                      (36, 37, "克拉丽莎的第四张纸"),
                      (38, 49, "克拉丽莎的第五张纸"),
                      (50, 51, "克拉丽莎的第六张纸"),
                      (52, 57, "克拉丽莎的第七张纸"),
                      (58, 61, "克拉丽莎的第八张纸"),
                      (62, 63, "克拉丽莎的第九张纸"),
                      (64, 75, "克拉丽莎的第十张纸"),
                      (79, 107, "克拉丽莎致洛夫莱斯")],
    ("V06", "L024"): [(4, 6, "克拉丽莎给多卡斯的字据")],
    ("V06", "L027"): [(9, 22, "署名安东尼·汤姆林森的来信")],
    ("V06", "L028"): [(14, 25, "克拉丽莎的手记")],
    ("V06", "L030"): [(9, 21, "安娜·豪致克拉丽莎")],
    ("V09", "L012"): [(8, 19, "克拉丽莎致贝尔福德的遗书"), (27, 33, "莫登上校致小詹姆斯·哈洛")],
    ("V09", "L018"): [(10, 21, "编者略述其余遗书")],
    ("V09", "L020"): [(17, 28, "小詹姆斯·哈洛复莫登上校")],
    ("V09", "L023"): [(28, 34, "洛夫莱斯另附的纸条")],
    ("V09", "L033"): [(14, 97, "克拉丽莎的遗嘱")],
    ("V09", "L036"): [(7, 23, "编者叙述遗嘱执行经过及往来书信"), (24, 44, "克拉丽莎致洛夫莱斯的遗书")],
    ("V09", "L042"): [(28, 31, "编者摘述贝尔福德的复信")],
    ("V09", "L060"): [(14, 21, "洛夫莱斯致莫登上校")],
    ("V09", "L061"): [(2, 9, "莫登上校致洛夫莱斯"), (13, 17, "洛夫莱斯的答复")],
    ("V08", "L010"): [(24, 35, "克拉丽莎的默想")],
    ("V08", "L015"): [(35, 54, "灵魂的仇敌追猎我时")],
    ("V08", "L018"): [(3, 7, "克拉丽莎致洛夫莱斯")],
    ("V08", "L048"): [(5, 16, "棺盖的图案与铭文")],
    ("V08", "L070"): [(8, 16, "安娜·豪致克拉丽莎"), (24, 30, "克拉丽莎口授给安娜·豪的回信")],
    ("V07", "L014"): [(26, 29, "M 勋爵、萨拉夫人与贝蒂夫人的附言"),
                      (30, 32, "洛夫莱斯的附言")],
    ("V07", "L046"): [(16, 28, "克拉丽莎七月十五日的默想")],
    ("V07", "L069"): [(3, 13, "克拉丽莎致约翰·贝尔福德")],
    ("V07", "L081"): [(27, 38, "克拉丽莎的默想")],
    ("V07", "L084"): [(13, 27, "黑丝线缀在信上的默想")],
    ("V06", "L072"): [(25, 29, "安娜·豪写在封套上的话")],
}

NOTE_START = re.compile(r"^\s*(\*{5,6}(?!\*)|\*{3,4}(?=\s+(?:See\b|Ibid\b|见|同上))|\*{1,2})(?!\*)\s*(?=\S)")
MARKER = re.compile(r"(?<!\*)\*{1,6}(?!\*)")


@dataclass
class Note:
    number: int
    start: int
    end: int
    source: int
    marker: str
    additional_sources: tuple = ()


def collect_notes(letter):
    notes = []
    latest = {marker: 0 for marker in MARKER.findall(letter.english_header)}
    for pos, original in enumerate(letter.english, 1):
        if notes and pos <= notes[-1].end:
            continue
        start = NOTE_START.match(original)
        if start:
            marker = start[1]
            source = latest.pop(marker, None)
            if source is None:
                raise ValueError(f"{letter.path} p{pos}: original note has no matching reference")
            end = NOTE_ENDS.get((letter.volume, letter.number, pos), pos)
            extra = ADDITIONAL_NOTE_SOURCES.get((letter.volume, letter.number, pos), ())
            notes.append(Note(len(notes) + 1, pos, end, source, marker, extra))
        else:
            for marker in MARKER.findall(original):
                latest[marker] = pos
    return notes


def note_text(text, first):
    if first:
        text = NOTE_START.sub("", text, count=1)
    text = re.sub(r"(?<=-)\n[ \t]*", "", text.strip())
    return re.sub(r"\s*\n\s*", " ", text)


def mark_references(text, notes, paragraphs, english=False, position=None):
    by_marker = {n.marker: n for n in notes}
    # A note belongs to its nearest preceding marker, even within one paragraph.
    last = {m[0]: m.start() for m in MARKER.finditer(text)}
    def replace(match):
        if match.start() != last[match[0]]:
            return match[0]
        note = by_marker.pop(match[0], None)
        if note is None:
            return match[0]
        lang = "-en" if english else ""
        if position in note.additional_sources:
            lang += f"-p{position}"
        label = f"Original note {note.number}" if english else f"原注 {note.number}"
        tip = note_text(paragraphs[note.start - 1], first=True)
        if len(tip) > 160 or note.end > note.start:
            tip = tip[:160].rstrip() + "…"
        return (f'<sup><a class="note-ref" id="ref-{note.number}{lang}" href="#p{note.start}" '
                f'aria-label="{label}" title="{escape(tip)}">[{note.number}]</a></sup>')
    result = MARKER.sub(replace, text)
    if by_marker:
        raise ValueError(f"Missing note reference: {next(iter(by_marker.values()))}")
    return result


DIGITS = "零一二三四五六七八九"
NUM = "[一二三四五六七八九十百〇零]+"
CITATION = re.compile(
    rf"(?P<volume>第{NUM}卷|同卷|本卷)?(?P<refs>第{NUM}(?:封?[、与]第?{NUM})*封(?:书信|信))"
    r"|(?P<relative>[上下]一封信)|(?P<ibid>同上)"
)


def chinese_number(text):
    if "百" in text:
        hundreds, rest = text.split("百")
        return chinese_number(hundreds) * 100 + chinese_number(rest.lstrip("零〇"))
    if "十" in text:
        tens, ones = text.split("十")
        return (chinese_number(tens) if tens else 1) * 10 + chinese_number(ones)
    return DIGITS.index(text) if text else 0


def link_citations(text, letter, published, previous=None):
    """Resolve references within editorial text only. Ibid. carries the last cited location."""
    volume = letter.volume
    def link(label, target):
        nonlocal previous
        previous = target
        if target == ("V09", "L064"):
            target = ("V09", "L063")  # The copy-text skips LXIII.
        cited = published.get(target)
        if not cited:
            return label
        description = escape(f"{cited.volume_title} · {cited.title}")
        return f'<a href="../{cited.path}" aria-label="{description}" title="{description}">{label}</a>'

    def resolve(match):
        nonlocal volume
        if match["ibid"]:
            return link(match[0], previous) if previous else match[0]
        if match["relative"]:
            n = int(letter.number[1:]) + (1 if match[0][0] == "下" else -1)
            return link(match[0], (volume, f"L{n:03}"))
        prefix = match["volume"] or ""
        if prefix == "同卷" and previous:
            volume = previous[0]
        elif prefix.startswith("第"):
            volume = f"V{chinese_number(prefix[1:-1]):02}"
        elif prefix == "本卷":
            volume = letter.volume
        parts = re.split("([、与])", match["refs"])
        for i in range(0, len(parts), 2):
            n = chinese_number(re.search(NUM, parts[i])[0])
            parts[i] = link((prefix if i == 0 else "") + parts[i], (volume, f"L{n:03}"))
        return "".join(parts)
    return CITATION.sub(resolve, escape(text)), previous
