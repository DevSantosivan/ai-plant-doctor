from pathlib import Path
import json
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from PIL import Image

ROOT = Path(__file__).resolve().parent
LESSONS = json.loads((ROOT / ".lesson-data.json").read_text(encoding="utf-8"))
STEM = "AI-PLANT-DOCTOR-TEACHER-MANUAL"
d = Document()
d.core_properties.title = "AI Plant Doctor | Teacher Development Manual"
d.core_properties.author = "AI Plant Doctor"
d.core_properties.subject = "A reproducible, hands-on classroom laboratory manual"
sec = d.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin, sec.bottom_margin = Inches(.72), Inches(.65)
sec.left_margin = sec.right_margin = Inches(.82)
sec.header_distance, sec.footer_distance = Inches(.32), Inches(.32)
sec.different_first_page_header_footer = True

green = RGBColor.from_string("174A36")
dim = RGBColor.from_string("516057")
for name in ("Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Caption", "Footer", "Header", "List Number"):
    d.styles[name].font.name = "Times New Roman"
    d.styles[name].font.color.rgb = RGBColor.from_string("17251E")
normal = d.styles["Normal"]
normal.font.size = Pt(11.5)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.11
for name, size in [("Heading 1",22), ("Heading 2",13)]:
    st = d.styles[name]
    st.font.size = Pt(size)
    st.font.color.rgb = green
    st.font.bold = True
    st.paragraph_format.space_before = Pt(8)
    st.paragraph_format.space_after = Pt(4)
d.styles["Title"].font.size = Pt(40)
d.styles["Title"].font.color.rgb = green
d.styles["Title"].font.bold = True
d.styles["Subtitle"].font.size = Pt(18)
for border in d.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"),"nil")
cap = d.styles["Caption"]
cap.font.size = Pt(9.5)
cap.font.italic = True
cap.font.color.rgb = dim
cap.paragraph_format.space_before = Pt(2)
cap.paragraph_format.space_after = Pt(7)
code = d.styles.add_style("Lab Code",WD_STYLE_TYPE.PARAGRAPH)
code.font.name = "Consolas"
code.font.size = Pt(9)
code.paragraph_format.line_spacing = 1.06
code.paragraph_format.space_after = Pt(0)
code.paragraph_format.left_indent = Inches(.10)
code.paragraph_format.right_indent = Inches(.08)
code.paragraph_format.keep_together = True
code.paragraph_format.widow_control = False
list_style=d.styles["List Number"]
list_style.font.size=Pt(11.5)
list_style.paragraph_format.space_after=Pt(4)
list_style.paragraph_format.line_spacing=1.08
header=sec.header.paragraphs[0]
header.add_run("AI PLANT DOCTOR").bold=True
header.add_run("   Teacher laboratory manual")
header.style.font.size=Pt(9)
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("AI Plant Doctor  /  ").font.size=Pt(9)
field=OxmlElement("w:fldSimple")
field.set(qn("w:instr"),"PAGE")
footer._p.append(field)

def para(label, value):
    p=d.add_paragraph()
    p.add_run(label+"  ").bold=True
    p.add_run(value)
    return p

def figure(name, caption, maxh=2.75, maxw=6.3):
    file=ROOT/"SCREENSHOTS"/name
    if not file.exists():
        return
    with Image.open(file) as im:
        width,height=im.size
    p=d.add_paragraph()
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next=True
    run=p.add_run()
    ref=run.add_picture(str(file),width=Inches(min(maxw,maxh*width/height)))
    ref._inline.docPr.set("descr",caption)
    d.add_paragraph(caption,"Caption")

def hyperlink(paragraph, text, url=None, anchor=None):
    link=OxmlElement("w:hyperlink")
    if anchor: link.set(qn("w:anchor"),anchor)
    else: link.set(qn("r:id"),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement("w:r")
    ppr=OxmlElement("w:rPr")
    color=OxmlElement("w:color"); color.set(qn("w:val"),"174A36"); ppr.append(color)
    run.append(ppr)
    txt=OxmlElement("w:t"); txt.text=text; run.append(txt); link.append(run)
    paragraph._p.append(link)

def bookmark(p,name,index):
    start=OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"),str(index))
    start.set(qn("w:name"),name)
    end=OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"),str(index))
    p._p.insert(1,start)
    p._p.append(end)

def pageref(p, name, default):
    f=OxmlElement("w:fldSimple")
    f.set(qn("w:instr"),f"PAGEREF {name} \\h")
    run=OxmlElement("w:r"); el=OxmlElement("w:t"); el.text=str(default)
    run.append(el); f.append(run); p._p.append(f)

def numbered(text, i):
    p=d.add_paragraph(style="Normal")
    p.paragraph_format.left_indent=Inches(.22)
    p.paragraph_format.first_line_indent=Inches(-.22)
    p.paragraph_format.space_after=Pt(4)
    p.add_run(f"{i}. ").bold=True
    p.add_run(text)

def codeblock(text):
    for line in text.splitlines():
        p=d.add_paragraph(line,"Lab Code")
        pp=p._p.get_or_add_pPr()
        shade=OxmlElement("w:shd"); shade.set(qn("w:fill"),"EEF3EE"); pp.append(shade)

d.add_paragraph("TEACHER LABORATORY MANUAL",style="Subtitle").runs[0].font.color.rgb=dim
d.add_paragraph("AI Plant Doctor",style="Title")
d.add_paragraph("Build an offline leaf recognition app",style="Subtitle")
d.add_paragraph("Fourteen practical lessons for a first project in Angular, Python and machine learning.")
figure("11-interface.png", "Working application on a public leaf camera fixture.",maxh=3.3)
para("Platform","Windows PowerShell, Node 24, Python 3.12, Chrome or Edge")
para("Companion material","Use with the COMPLETE-SOURCE-CODE folder and SCREENSHOTS in this bundle.")
para("Classroom question","How often does AI agree with our observed visual leaf condition?")

d.add_page_break()
d.add_heading("Table of contents",1)
for l in LESSONS:
    p=d.add_paragraph()
    p.paragraph_format.space_after=Pt(3)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.65),WD_ALIGN_PARAGRAPH.RIGHT)
    p.add_run(f"{l['n']:02d}  ")
    hyperlink(p,l["title"],anchor=f"Lesson{l['n']}")
    p.add_run("\t")
    pageref(p,f"Lesson{l['n']}",3+2*(l['n']-1))
d.add_heading("Before you begin",2)
d.add_paragraph("Create a separate working folder. Make each named file and paste the complete matching source sheet. Run only the commands in the shaded blocks. Save files before running and stop a running server with Ctrl+C before rebuilding.")
d.add_paragraph("The small verification run measured 29.2% raw test accuracy on 24 photos, with 0% recall for both leaf classes. It proves the training-to-browser workflow. It does not establish reliable recognition. The reference graph is available for a classroom demo. It measured 75.9% raw on 162 held-out photos and had 17.6% dry/wilted raw recall.")
d.add_paragraph("The Windows installers, full new publisher download, physical front/rear switching and a controlled face benchmark were outside the successful fresh verification. Browser camera tests used a fixture. See the separate evidence log.")
for l in LESSONS:
    n=l["n"]
    d.add_page_break()
    p=d.add_heading(f"Lesson {n:02d}  {l['title']}",1)
    bookmark(p,f"Lesson{n}",n)
    para("Learning objective",l["goal"])
    para("Materials",l["materials"])
    para("Time",l["time"])
    para("Location",l["location"])
    d.add_heading("Instructions",2)
    for i,text in enumerate(l["steps"],1): numbered(text,i)
    d.add_heading("PowerShell",2)
    codeblock(l["cmd"])
    if l.get("links"):
        p=d.add_paragraph()
        p.paragraph_format.space_before=Pt(5)
        labels=["VS Code","Node 24","Python for Windows","Python extension","Pylance","Angular Language Service"]
        for i,url in enumerate(l["links"]):
            if i: p.add_run("   ")
            hyperlink(p,labels[i],url)
    d.add_page_break()
    d.add_heading(f"Lesson {n:02d} check",1)
    d.add_heading("Complete source sheets",2)
    d.add_paragraph(l["files"])
    if l["sheet"]:
        p=d.add_paragraph()
        p.paragraph_format.space_after=Pt(4)
        for i,path in enumerate(l["sheet"]):
            if i:p.add_run("  /  ")
            r=p.add_run(path); r.font.name="Consolas"; r.font.size=Pt(8.5)
    d.add_heading("Expected output",2)
    d.add_paragraph(l["output"])
    figure(l["visual"],f"Figure {n}. {l['caption']}")
    if n==2 and (ROOT/"SCREENSHOTS/02-vscode.png").exists():
        figure("02-vscode.png","Practice project view in VS Code.",1.3)
    if n==14:
        table=d.add_table(rows=4,cols=6)
        table.style="Table Grid"; table.alignment=WD_TABLE_ALIGNMENT.CENTER
        for i,t in enumerate(["Sample","Observed","Predicted","Score","Outcome","Notes"]):
            table.cell(0,i).text=t
        d.add_paragraph()
    para("Common error",l["error"])
    para("Completion checklist","[  ] "+l["check"])
    para("Practice",l["practice"])
d.save(ROOT/(STEM+".docx"))
