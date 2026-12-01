"""Вспомогательный слой для сборки отчёта в формате DOCX (python-docx)."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report" / "assets"

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"


def _set_run_font(run, name: str, size: float, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def _shade(paragraph, fill: str):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def _cell_shade(cell, fill: str):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def _field(paragraph, instr: str, size: float = 12):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_el)
    run._r.append(fld_sep)
    run._r.append(txt)
    run._r.append(fld_end)
    _set_run_font(run, BODY_FONT, size)


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_no = 0
        self.tab_no = 0
        self._setup()

    # ------------------------------------------------------------ стили
    def _setup(self):
        doc = self.doc
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin, sec.right_margin = Cm(3.0), Cm(1.5)
        sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

        normal = doc.styles["Normal"]
        normal.font.name = BODY_FONT
        normal.font.size = Pt(14)
        rpr = normal.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(attr), BODY_FONT)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Cm(1.25)

        for name, size, before, after in (("Heading 1", 18, 0, 12),
                                          ("Heading 2", 15, 12, 6),
                                          ("Heading 3", 14, 10, 4),
                                          ("Heading 4", 13, 8, 3)):
            st = doc.styles[name]
            st.font.name = BODY_FONT
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = RGBColor(0, 0, 0)
            st.paragraph_format.space_before = Pt(before)
            st.paragraph_format.space_after = Pt(after)
            st.paragraph_format.keep_with_next = True
            st.paragraph_format.first_line_indent = Cm(0)
            st.paragraph_format.line_spacing = 1.5
            rpr = st.element.get_or_add_rPr()
            rfonts = rpr.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                rpr.append(rfonts)
            for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rfonts.set(qn(attr), BODY_FONT)

        footer = sec.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.first_line_indent = Cm(0)
        _field(fp, "PAGE", 12)

    # ------------------------------------------------------------ текст
    def h1(self, text, page_break=True):
        if page_break:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        p = self.doc.add_paragraph(style="Heading 1")
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(text)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph(style="Heading 2")
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(text)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(style="Heading 3")
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(text)
        return p

    def h4(self, text):
        p = self.doc.add_paragraph(style="Heading 4")
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(text)
        return p

    def insert_heading_before(self, prefix: str, text: str, level: int = 3):
        """Вставляет заголовок перед первым заголовком, начинающимся с prefix."""
        target = None
        for p in self.doc.paragraphs:
            if p.style.name.startswith("Heading") and p.text.startswith(prefix):
                target = p
                break
        if target is None:
            return None
        new_p = self.doc.add_paragraph(style=f"Heading {level}")
        new_p.paragraph_format.first_line_indent = Cm(0)
        new_p.add_run(text)
        target._p.addprevious(new_p._p)
        return new_p

    def p(self, text="", indent=True, align="justify", bold=False, italic=False,
          size=14, space_after=0):
        para = self.doc.add_paragraph()
        pf = para.paragraph_format
        pf.first_line_indent = Cm(1.25) if indent else Cm(0)
        pf.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                        "center": WD_ALIGN_PARAGRAPH.CENTER,
                        "left": WD_ALIGN_PARAGRAPH.LEFT,
                        "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        pf.space_after = Pt(space_after)
        if text:
            run = para.add_run(text)
            _set_run_font(run, BODY_FONT, size, bold, italic)
        return para

    def rich(self, parts, indent=True, align="justify"):
        """parts: список (текст, bold, italic)."""
        para = self.doc.add_paragraph()
        para.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
        para.paragraph_format.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                                           "center": WD_ALIGN_PARAGRAPH.CENTER,
                                           "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
        for text, bold, italic in parts:
            run = para.add_run(text)
            _set_run_font(run, BODY_FONT, 14, bold, italic)
        return para

    def bullets(self, items, style=None):
        for item in items:
            para = self.doc.add_paragraph()
            pf = para.paragraph_format
            pf.left_indent = Cm(1.25)
            pf.first_line_indent = Cm(-0.6)
            pf.space_after = Pt(2)
            pf.line_spacing = 1.5
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            run = para.add_run("– " + item)
            _set_run_font(run, BODY_FONT, 14)

    def numbered(self, items):
        self.bullets(items, style="List Number")

    # ------------------------------------------------------------ объекты
    def figure(self, name, caption, width_cm=16.0, space_before=6):
        path = ASSETS / name
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.first_line_indent = Cm(0)
        para.paragraph_format.space_before = Pt(space_before)
        para.paragraph_format.keep_with_next = True
        para.add_run().add_picture(str(path), width=Cm(width_cm))
        self.fig_no += 1
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.first_line_indent = Cm(0)
        cap.paragraph_format.space_before = Pt(4)
        cap.paragraph_format.space_after = Pt(10)
        run = cap.add_run(f"Рисунок {self.fig_no} — {caption}")
        _set_run_font(run, BODY_FONT, 12)
        return self.fig_no

    def table(self, headers, rows, caption, widths=None, font_size=11,
              align_center_cols=None, header_fill="E8EDF7", space_after=10):
        self.tab_no += 1
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cap.paragraph_format.first_line_indent = Cm(0)
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.space_after = Pt(4)
        run = cap.add_run(f"Таблица {self.tab_no} — {caption}")
        _set_run_font(run, BODY_FONT, 12)

        table = self.doc.add_table(rows=1, cols=len(headers))
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        hdr = table.rows[0].cells
        for i, text in enumerate(headers):
            hdr[i].text = ""
            para = hdr[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.0
            run = para.add_run(str(text))
            _set_run_font(run, BODY_FONT, font_size, bold=True)
            _cell_shade(hdr[i], header_fill)
        trpr = table.rows[0]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:tblHeader"))

        for row in rows:
            cells = table.add_row().cells
            for i, text in enumerate(row):
                cells[i].text = ""
                para = cells[i].paragraphs[0]
                center = align_center_cols is None or i in align_center_cols
                para.alignment = (WD_ALIGN_PARAGRAPH.CENTER if center
                                  else WD_ALIGN_PARAGRAPH.LEFT)
                para.paragraph_format.first_line_indent = Cm(0)
                para.paragraph_format.space_after = Pt(0)
                para.paragraph_format.line_spacing = 1.0
                run = para.add_run(str(text))
                _set_run_font(run, BODY_FONT, font_size)

        if widths:
            tbl = table._tbl
            layout = OxmlElement("w:tblLayout")
            layout.set(qn("w:type"), "fixed")
            tbl.tblPr.append(layout)
            for gc, w in zip(tbl.tblGrid.gridCol_lst, widths):
                gc.set(qn("w:w"), str(int(w * 567)))
            for row in table.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)

        for row in table.rows:
            trpr = row._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit")
            trpr.append(cant)

        tail = self.doc.add_paragraph()
        tail.paragraph_format.space_after = Pt(space_after)
        tail.paragraph_format.line_spacing = 1.0
        tail.paragraph_format.first_line_indent = Cm(0)
        return self.tab_no

    def code(self, path, font_size=8.5, max_lines=None):
        text = Path(path).read_text(encoding="utf-8").splitlines()
        if max_lines:
            text = text[:max_lines]
        para = self.doc.add_paragraph()
        pf = para.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_before = Pt(4)
        pf.space_after = Pt(8)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _shade(para, "F4F4F4")
        for i, line in enumerate(text):
            run = para.add_run(line if line else " ")
            _set_run_font(run, CODE_FONT, font_size)
            if i < len(text) - 1:
                run.add_break()
        return para

    def code_inline(self, text, font_size=9.5, align="left"):
        para = self.doc.add_paragraph()
        pf = para.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_before = Pt(2)
        pf.space_after = Pt(6)
        pf.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                        "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
        pf.keep_together = True
        _shade(para, "F4F4F4")
        run = para.add_run(text)
        _set_run_font(run, CODE_FONT, font_size)
        return para

    def note(self, text):
        para = self.doc.add_paragraph()
        pf = para.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.5)
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        pf.line_spacing = 1.15
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _shade(para, "FBF8E8")
        run = para.add_run(text)
        _set_run_font(run, BODY_FONT, 12, italic=True)

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(path))
        return path
