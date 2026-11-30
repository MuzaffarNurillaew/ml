"""Builds the Word style template pandoc uses when compiling the report.
Encodes the brief's format rules so every build is consistent: Arial 12,
single-spaced, A4, student ID in the header of every page, numbered pages,
cover / TOC / each section on its own page.

Usage: uv run python scripts/build_reference_docx.py <base-docx> <out-docx> <student-id>
"""
import sys

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def set_font(style, name, size_pt, bold=None):
    style.font.name = name
    style.font.size = Pt(size_pt)
    if bold is not None:
        style.font.bold = bold
    # Also set the East Asian font so Word doesn't fall back to Calibri.
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def add_page_field(paragraph):
    # A live PAGE field: Word fills in the number on each page.
    run = paragraph.add_run()
    for tag, attrs, text in [
        ("w:fldChar", {qn("w:fldCharType"): "begin"}, None),
        ("w:instrText", {}, "PAGE"),
        ("w:fldChar", {qn("w:fldCharType"): "separate"}, None),
        ("w:fldChar", {qn("w:fldCharType"): "end"}, None),
    ]:
        el = run._r.makeelement(qn(tag), attrs)
        if text:
            el.text = text
        run._r.append(el)


def setup_page(doc, student_id):
    section = doc.sections[0]
    # A4 with 2.54 cm margins.
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Cm(2.54))

    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    p.alignment = 2  # right
    p.add_run(f"Student ID: {student_id}")

    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = 1  # center
    add_page_field(p)


def add_table_borders(style):
    # Pandoc's "Table" style has no cell borders, so tables print as loose
    # text in Word. Give every cell a thin single line.
    tbl_pr = style.element.find(qn("w:tblPr"))
    borders = tbl_pr.makeelement(qn("w:tblBorders"), {})
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(borders.makeelement(qn(f"w:{edge}"), {
            qn("w:val"): "single", qn("w:sz"): "4",
            qn("w:space"): "0", qn("w:color"): "000000",
        }))
    # Schema order: tblBorders goes before tblCellMar.
    cell_mar = tbl_pr.find(qn("w:tblCellMar"))
    if cell_mar is not None:
        cell_mar.addprevious(borders)
    else:
        tbl_pr.append(borders)


def get_style(doc, name):
    # Match by exact .name: Styles.__getitem__ is unreliable with the
    # casing quirks in pandoc's default template.
    for style in doc.styles:
        if style.name == name:
            return style
    return None


def main():
    base_path, out_path, student_id = sys.argv[1], sys.argv[2], sys.argv[3]
    doc = Document(base_path)

    body_styles = ["Normal", "Body Text", "First Paragraph", "Compact",
                   "Author", "Date", "Subtitle", "Image Caption", "Table Caption"]
    for name in body_styles:
        style = get_style(doc, name)
        if style is not None:
            set_font(style, "Arial", 12)
            style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    heading_sizes = {"Title": 20, "Heading 1": 16, "Heading 2": 14,
                     "Heading 3": 12, "TOC Heading": 16}
    for name, size in heading_sizes.items():
        style = get_style(doc, name)
        if style is not None:
            set_font(style, "Arial", size, bold=True)
            style.font.color.rgb = None  # plain black, not pandoc's blue

    # Cover page, TOC and each report section (Heading 1) on a fresh page.
    for name in ("TOC Heading", "Heading 1"):
        style = get_style(doc, name)
        if style is not None:
            style.paragraph_format.page_break_before = True

    table = get_style(doc, "Table")
    if table is not None:
        add_table_borders(table)

    setup_page(doc, student_id)
    doc.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
