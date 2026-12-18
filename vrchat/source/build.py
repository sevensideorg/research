"""Build both papers: python -m pip install reportlab; python vrchat/source/build.py.

Requires Liberation Serif/Sans under /usr/share/fonts/truetype/liberation.
Japanese uses ReportLab's standard Japanese CID fonts (viewer font substitution).
"""
from pathlib import Path
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
import json

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'paper.json').read_text())
AUTHORS = 'sevenside (AH3), 1980(AH3), Nemo (AH3)'
for name in ['HeiseiMin-W3', 'HeiseiKakuGo-W5']:
    pdfmetrics.registerFont(UnicodeCIDFont(name))
for name, file in [('Serif','LiberationSerif-Regular.ttf'), ('Sans','LiberationSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/liberation/' + file))

def build(lang):
    jp = lang == 'jpn'
    regular, bold = ('HeiseiMin-W3','HeiseiKakuGo-W5') if jp else ('Serif','Sans')
    body = ParagraphStyle('body',fontName=regular,fontSize=10.3 if jp else 10.7,leading=16.8 if jp else 14.2,wordWrap='CJK' if jp else None,alignment=TA_JUSTIFY,firstLineIndent=10,spaceAfter=7)
    head = ParagraphStyle('head',fontName=bold,fontSize=11,leading=17,spaceBefore=10,spaceAfter=7,keepWithNext=True)
    title = ParagraphStyle('title',fontName=bold,fontSize=16,leading=23,alignment=TA_CENTER,spaceAfter=12,wordWrap='CJK' if jp else None)
    sub = ParagraphStyle('sub',parent=body,alignment=TA_CENTER,firstLineIndent=0,spaceAfter=12)
    ref = ParagraphStyle('ref',parent=body,fontSize=8.2,leading=11.5,firstLineIndent=0,alignment=0,spaceAfter=5)
    story=[]
    def p(text,style=body): story.append(Paragraph(escape(text).replace('\n','<br/>'),style))
    p(DATA['title'][lang],title)
    p(DATA['subtitle'][lang],sub)
    p(AUTHORS+'\nAH3 Tech & Research.',sub)
    for pi, sections in enumerate(DATA['pages']):
        for section in sections:
            if '(continued)' not in section['heading']['eng']:
                p(section['heading'][lang],head)
            for paragraph in section['paragraphs']: p(paragraph[lang])
    p('参考文献・資料' if jp else 'References',head)
    for reference in DATA['references']: p(reference,ref)
    def footer(c,doc):
        c.setLineWidth(.3); c.setStrokeColorRGB(.65,.65,.65)
        c.line(52,43,543,43); c.setFont(regular,8)
        c.drawString(52,30,'AH3 Tech & Research.'); c.drawRightString(543,30,str(doc.page))
    path=ROOT.parent / ('VRChat_avatar_trends_2027_AH3_'+lang+'.pdf')
    doc=SimpleDocTemplate(str(path),pagesize=(595.276,841.89),leftMargin=52,rightMargin=52,topMargin=45,bottomMargin=55,title=DATA['title'][lang],author=AUTHORS)
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(path)

if __name__ == '__main__':
    for language in ['jpn','eng']: build(language)
