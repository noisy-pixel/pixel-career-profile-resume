"""Minimal, ATS-safe .docx writer using only the standard library.

Single column, real Word heading/list styles, no tables, text boxes, headers or images, so
applicant tracking systems (Workday, Taleo, iCIMS…) parse it cleanly. Dates sit on a right tab.
"""
from __future__ import annotations

import datetime as dt
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

PAPER = {"letter": (12240, 15840), "a4": (11906, 16838)}  # twips
MARGIN = 1008  # 0.7in


def _hex(color: str, default: str = "1F5E63") -> str:
    c = (color or "").lstrip("#")
    return c.upper() if re.fullmatch(r"[0-9a-fA-F]{6}", c) else default


def _runs(text: str, bold: bool = False) -> str:
    """Convert text with **bold** spans into w:r runs."""
    out = []
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text or "")):
        if not part:
            continue
        is_bold = bold or i % 2 == 1
        rpr = "<w:rPr><w:b/></w:rPr>" if is_bold else ""
        segs = part.split("\t")
        inner = "<w:tab/>".join(f'<w:t xml:space="preserve">{escape(s)}</w:t>' for s in segs)
        out.append(f"<w:r>{rpr}{inner}</w:r>")
    return "".join(out)


class Doc:
    def __init__(self, paper: str, accent: str):
        self.w, self.h = PAPER.get(paper, PAPER["letter"])
        self.text_width = self.w - 2 * MARGIN
        self.accent = _hex(accent)
        self.body: list[str] = []

    def p(self, text: str = "", style: str = "Normal", bold: bool = False, right: str | None = None,
          keep_next: bool = False) -> None:
        ppr = [f'<w:pStyle w:val="{style}"/>']
        if keep_next:
            ppr.append("<w:keepNext/>")
        if right is not None:
            ppr.append(f'<w:tabs><w:tab w:val="right" w:pos="{self.text_width}"/></w:tabs>')
            text = f"{text}\t{right}"
        self.body.append(f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{_runs(text, bold)}</w:p>")

    def bullet(self, text: str) -> None:
        self.body.append(
            '<w:p><w:pPr><w:pStyle w:val="ListBullet"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/>'
            f"</w:numPr></w:pPr>{_runs(text)}</w:p>"
        )

    # ---- package parts ----
    def _document(self) -> str:
        sect = (f'<w:sectPr><w:pgSz w:w="{self.w}" w:h="{self.h}"/>'
                f'<w:pgMar w:top="{MARGIN - 144}" w:right="{MARGIN}" w:bottom="{MARGIN - 144}" w:left="{MARGIN}" '
                'w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>')
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                f"<w:body>{''.join(self.body)}{sect}</w:body></w:document>")

    def _styles(self) -> str:
        a = self.accent

        def style(sid, name, size, bold=False, color="262B30", before=0, after=60, based="Normal", extra=""):
            b = "<w:b/>" if bold else ""
            return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>'
                    f'<w:basedOn w:val="{based}"/><w:qFormat/><w:pPr><w:spacing w:before="{before}" w:after="{after}"/>'
                    f'{extra}</w:pPr><w:rPr>{b}<w:color w:val="{color}"/><w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
                    "</w:rPr></w:style>")

        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" '
            'w:eastAsia="Calibri"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="60" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
            "</w:docDefaults>"
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
            '<w:rPr><w:color w:val="262B30"/></w:rPr></w:style>'
            + style("Title", "Title", 40, True, "1A2024", 0, 20)
            + style("Subtitle", "Subtitle", 22, False, a, 0, 40)
            + style("Contact", "Contact", 19, False, "55616A", 0, 120)
            + style("Heading1", "heading 1", 22, True, a, 220, 80,
                    extra=f'<w:keepNext/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="{a}"/></w:pBdr>'
                          '<w:outlineLvl w:val="0"/>')
            + style("Heading2", "heading 2", 21, True, "1A2024", 140, 0, extra='<w:keepNext/><w:outlineLvl w:val="1"/>')
            + style("RoleLine", "Role Line", 20, False, "3A444C", 20, 40, extra="<w:keepNext/>")
            + style("Blurb", "Company Blurb", 19, False, "55616A", 0, 40, extra="<w:keepNext/>")
            + style("ListBullet", "List Bullet", 20, False, "262B30", 0, 30,
                    extra='<w:ind w:left="300" w:hanging="200"/>')
            + style("Small", "Small", 19, False, "55616A", 0, 40)
            + style("LetterBody", "Letter Body", 22, False, "262B30", 0, 200)
            + "</w:styles>"
        )

    @staticmethod
    def _numbering() -> str:
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/>'
                '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/>'
                '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="300" w:hanging="200"/></w:pPr></w:lvl></w:abstractNum>'
                '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')

    def save(self, path: Path, title: str, author: str) -> None:
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        parts = {
            "[Content_Types].xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
                '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
                '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
                "</Types>"),
            "_rels/.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                "</Relationships>"),
            "word/_rels/document.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
                "</Relationships>"),
            "word/document.xml": self._document(),
            "word/styles.xml": self._styles(),
            "word/numbering.xml": self._numbering(),
            "docProps/core.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
                'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                f"<dc:title>{escape(title)}</dc:title><dc:creator>{escape(author)}</dc:creator>"
                f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
                f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>'),
            "docProps/app.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                "<Application>career-profile</Application></Properties>"),
        }
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, xml in parts.items():
                z.writestr(name, xml)
