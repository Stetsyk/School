"""Готові зразки до практикуму «Мої документи» (6 клас, урок І-10а): справжні .docx і мініатюри .png у «Додатки».

Дані — з `moi_dokumenty.THEMES` (ті самі, що на слайдах-зразках). Фото — умовні малюнки з `dokument.ART`,
перетворені в PNG через Chrome. Фото стоїть з обтіканням «навколо» (wrapSquare), шапка таблиці жирна з заливкою,
сторінка A4 (тема ⭐ — альбомна). Мініатюру PNG робить LibreOffice (через тимчасовий PDF) + pdftoppm.

Запуск: python3 Tools/slides/moi_dokumenty_docx.py [ключі тем]  (потрібні python-docx, playwright + google-chrome, soffice, pdftoppm)
"""
import os
import shutil
import subprocess
import tempfile

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

from deck import REPO
from dokument import ART
from moi_dokumenty import THEMES

LESSON = "Урок І-10а. Практикум «Мої документи»"
OUT = os.path.join(REPO, "Презентації уроків", "6 клас", "Додатки", LESSON)
FONT = "Arial"


def art_png(art, path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = br.new_page(viewport={"width": 640, "height": 480})
        pg.set_content(f'<body style="margin:0"><svg width="640" height="480" viewBox="0 0 160 120">{ART[art]}</svg></body>')
        pg.screenshot(path=path)
        br.close()


def _font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def para(doc, text, size=12, bold=False, italic=False, align=None, style=None, space_after=4, color=None):
    p = doc.add_paragraph(style=style)
    if text:
        _font(p.add_run(text), size, bold, italic, color)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    return p


def float_picture(p, png, width_cm):
    """Фото в абзаці з обтіканням «навколо» (як «Обтікання текстом» у Google Документах)."""
    run = p.add_run()
    run.add_picture(png, width=Cm(width_cm))
    inline = run._r.xpath(".//wp:inline")[0]
    ext = inline.find(qn("wp:extent"))
    cx, cy = ext.get("cx"), ext.get("cy")
    graphic = inline.find(qn("a:graphic"))
    anchor = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "pic", "r")} distT="0" distB="114300" distL="0" distR="228600" simplePos="0" '
        f'relativeHeight="1" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="0">'
        f'<wp:simplePos x="0" y="0"/>'
        f'<wp:positionH relativeFrom="column"><wp:posOffset>0</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="paragraph"><wp:posOffset>0</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:wrapSquare wrapText="bothSides"/><wp:docPr id="1" name="Фото"/><wp:cNvGraphicFramePr/></wp:anchor>')
    anchor.append(graphic)
    inline.getparent().replace(inline, anchor)


def caption(doc, t):
    para(doc, t["caption"], size=10, italic=True, color="45484D", space_after=8)


def add_list(doc, block, numbered):
    title, items = block
    para(doc, title, size=13, bold=True, space_after=2)
    for x in items:
        para(doc, x, style="List Number" if numbered else "List Bullet", space_after=1)


def add_table(doc, block):
    title, rows = block
    para(doc, title, size=13, bold=True, space_after=4).paragraph_format.space_before = Pt(8)
    tb = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tb.style = "Table Grid"
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            cell = tb.cell(r, c)
            cell.text = ""
            _font(cell.paragraphs[0].add_run(v), 12, bold=(r == 0))
            if r == 0:
                cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" '
                                                            f'w:fill="DCE4EE"/>'))


def build(t, png, path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    if t.get("landscape"):
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(2))
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)

    para(doc, t["title"], size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    if t.get("sub"):
        para(doc, t["sub"], size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    order = t.get("order", ("ul", "ol", "table"))
    first = next(b for b in order if b in ("ul", "ol"))  # фото з обтіканням — біля першого списку
    for b in order:
        if b == first:
            float_picture(para(doc, "", space_after=0), png, 6.0)
        if b == "ul":
            add_list(doc, t["ul"], False)
        elif b == "ol":
            add_list(doc, t["ol"], True)
        else:
            add_table(doc, t["table"])
        if b == first:
            caption(doc, t)
    doc.save(path)


def main(keys=None):
    """keys — ключі тем, які перезібрати (python3 moi_dokumenty_docx.py game diy); без них — усі."""
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp()
    for t in THEMES:
        if keys and t["key"] not in keys:
            continue
        png = os.path.join(tmp, t["key"] + ".png")
        art_png(t["art"], png)
        base = os.path.join(OUT, f"Зразок — {t['name']}")
        build(t, png, base + ".docx")
        # PDF — лише проміжний, для мініатюри: *.pdf у сховищі йдуть через Git LFS, тож у «Додатки» його не кладемо
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, base + ".docx"],
                       check=True, capture_output=True)
        pdf = os.path.join(tmp, os.path.basename(base) + ".pdf")
        subprocess.run(["pdftoppm", "-png", "-r", "60", "-singlefile", pdf, base], check=True)
        print(base)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or None)
