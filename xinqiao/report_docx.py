"""Editable Word output using python-docx and markdown-it-py, not screenshots."""
import io
from urllib.parse import urlsplit
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from markdown_it import MarkdownIt


def inline(paragraph, children):
    bold = italic = False
    for token in children or []:
        if token.type == "strong_open":
            bold = True
        elif token.type == "strong_close":
            bold = False
        elif token.type == "em_open":
            italic = True
        elif token.type == "em_close":
            italic = False
        elif token.type in {"text", "code_inline"}:
            run = paragraph.add_run(token.content)
            run.bold, run.italic = bold, italic
        elif token.type in {"softbreak", "hardbreak"}:
            paragraph.add_run().add_break()


def build_docx(body, project, mode):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = Inches(1)
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "List Bullet", "List Number"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.font.size = Pt(18 if name == "Title" else 15 if name.startswith("Heading") else 12)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn("w:" + attr), None)
        fonts.set(qn("w:eastAsia"), "SimSun")
        style.paragraph_format.line_spacing = 1.1
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.space_before = Pt(12 if name.startswith("Heading") else 0)
        style.paragraph_format.keep_with_next = name == "Title" or name.startswith("Heading")
        for border in style.element.xpath("./w:pPr/w:pBdr"):
            border.getparent().remove(border)
    tokens = MarkdownIt("commonmark", {"html": False}).parse(body)
    lists = []
    kind = "paragraph"
    for token in tokens:
        if token.type == "bullet_list_open":
            lists.append("List Bullet")
        elif token.type == "ordered_list_open":
            lists.append("List Number")
        elif token.type in {"bullet_list_close", "ordered_list_close"}:
            if lists:
                lists.pop()
        elif token.type == "heading_open":
            kind = token.tag
        elif token.type == "heading_close":
            kind = "paragraph"
        elif token.type == "inline":
            if kind.startswith("h") and len(kind) == 2:
                level = int(kind[1])
                paragraph = doc.add_paragraph(style="Title" if level == 1 else f"Heading {min(level-1, 3)}")
            else:
                paragraph = doc.add_paragraph(style=lists[-1] if lists else "Normal")
            inline(paragraph, token.children)
        elif token.type in {"fence", "code_block"}:
            doc.add_paragraph(token.content.rstrip())
    doc.add_heading("过程记录与生成说明", level=1)
    doc.add_paragraph(f"鑫桥伙伴 v0.1.0，需求版本 {project['revision']}，生成方式：{mode}。")
    doc.add_paragraph("来源登记不等于核验通过；模型或模板输出均需学生审阅。")
    for event in project["events"]:
        doc.add_paragraph(f"{event['at']}\n{event['action']}")
    if project["sources"]:
        doc.add_heading("原始来源链接", level=1)
        for source in project["sources"]:
            p = doc.add_paragraph(f"[{source['id']}] {source['title']}\n")
            url = source.get("url", "")
            if urlsplit(url).scheme in {"http", "https"}:
                link = OxmlElement("w:hyperlink")
                link.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
                run = OxmlElement("w:r")
                text = OxmlElement("w:t")
                text.text = url
                run.append(text)
                link.append(run)
                p._p.append(link)
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
