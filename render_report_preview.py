from pathlib import Path
import re,html
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,Table,TableStyle,Image,KeepTogether,PageBreak
from reportlab.lib.enums import TA_JUSTIFY,TA_LEFT,TA_CENTER
from PIL import Image as PILImage
root=Path.cwd(); rep=root/"report"; tex=(rep/"main.tex").read_text(encoding="utf-8-sig")
W,H=letter; margin=38; gap=16; cw=(W-2*margin-gap)/2
styles={
"body":ParagraphStyle("body",fontName="Times-Roman",fontSize=10.2,leading=12.0,alignment=TA_JUSTIFY,spaceAfter=5),
"section":ParagraphStyle("section",fontName="Times-Bold",fontSize=11.4,leading=13.5,alignment=TA_CENTER,spaceBefore=9,spaceAfter=4,keepWithNext=True),
"sub":ParagraphStyle("sub",fontName="Times-Italic",fontSize=10.5,leading=12.5,spaceBefore=5,spaceAfter=3,keepWithNext=True),
"caption":ParagraphStyle("caption",fontName="Times-Roman",fontSize=8.5,leading=10.2,spaceBefore=3,spaceAfter=5,alignment=TA_CENTER),
"cell":ParagraphStyle("cell",fontName="Times-Roman",fontSize=8.3,leading=9.6,alignment=TA_LEFT),
"ref":ParagraphStyle("ref",fontName="Times-Roman",fontSize=9,leading=10.5,spaceAfter=4),
}
labels={}; tc=fc=0
for match in re.finditer(r"\\begin\{(table\*?|figure)\}.*?\\end\{\1\}",tex,re.S):
    block=match.group()
    lab=re.search(r"\\label\{([^}]+)\}",block)
    if match.group(1).startswith("table"): tc+=1; number=tc
    else: fc+=1; number=fc
    if lab: labels[lab.group(1)]=str(number)
refs={"cic":"1","engelen":"2","arp":"3"}
def plain(s):
    s=re.sub(r"\\ref\{([^}]+)\}",lambda m:labels.get(m.group(1),"?"),s)
    s=re.sub(r"\\cite\{([^}]+)\}",lambda m:"["+", ".join(refs.get(k,k) for k in m.group(1).split(","))+"]",s)
    s=re.sub(r"\\url\{([^}]+)\}",r"\1",s)
    s=s.replace(r"\%","%").replace("~"," ").replace("$","").replace(r"10^{-4}","10^-4").replace(r"\&","&")
    s=s.replace("--","-")
    return html.escape(s.strip())
def para(s,style="body"): return Paragraph(plain(s),styles[style])
story=[]
def addtext(s):
    for p in re.split(r"\n\s*\n",s.strip()):
        p=" ".join(x.strip() for x in p.splitlines())
        if p and not p.startswith("\\"): story.append(para(p))
def table_block(block):
    cap=re.search(r"\\caption\{([^}]+)\}",block).group(1)
    lab=re.search(r"\\label\{([^}]+)\}",block).group(1)
    n=labels[lab]
    tab=re.search(r"\\begin\{tabular\}\{(?:[^{}]|\{[^{}]*\})*\}(.*?)\\end\{tabular\}",block,re.S)
    if not tab: raise ValueError(block[:120])
    rows=[]
    raw=tab.group(1)
    raw=re.sub(r"\\(?:toprule|midrule|bottomrule)","",raw)
    for item in raw.split(r"\\"):
        item=item.strip()
        if not item: continue
        rows.append([v.strip() for v in item.split("&")])
    # Report-wide metric table is split into two readable blocks in this local preview.
    groups=[]
    if len(rows[0])>5:
        groups=[[[r[i] for i in [0,1,2,3,4]] for r in rows],[[r[i] for i in [0,5,6,7,8]] for r in rows]]
    else:groups=[rows]
    for j,g in enumerate(groups):
        captext=f"TABLE {n}. {cap}"+(" (continued)" if j else "")
        cells=[[para(x,"cell") for x in r] for r in g]
        widths=[cw*.38]+[cw*.62/(len(g[0])-1)]*(len(g[0])-1) if len(g[0])>1 else [cw]
        t=Table(cells,colWidths=widths,repeatRows=1,hAlign="CENTER")
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LINEABOVE",(0,0),(-1,0),.65,colors.black),("LINEBELOW",(0,0),(-1,0),.4,colors.black),("LINEBELOW",(0,-1),(-1,-1),.65,colors.black),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#f0f0f0")),("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),3),("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
        story.append(KeepTogether([para(captext,"caption"),t,Spacer(1,5)]))
def fig_block(block):
    name=re.search(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}",block).group(1)
    cap=re.search(r"\\caption\{([^}]+)\}",block).group(1)
    lab=re.search(r"\\label\{([^}]+)\}",block).group(1)
    p=rep/"figures"/name
    w,h=PILImage.open(p).size
    scale=min(cw/w,200/h)
    im=Image(str(p),width=w*scale,height=h*scale)
    story.append(KeepTogether([im,para("Fig. "+labels[lab]+". "+cap,"caption")]))
abstract=re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}",tex,re.S).group(1)
story.append(Paragraph("<b>Abstract—</b>"+plain(abstract),styles["body"]))
story.append(Paragraph("<b>Index Terms—</b> intrusion detection, data leakage, CIC-IDS2017, MLP, average precision.",styles["body"]))
main=tex[tex.index(r"\section{Introduction}"):tex.index(r"\begin{thebibliography}")]
pattern=r"\\begin\{(table\*?|figure)\}.*?\\end\{\1\}|\\(?:section|subsection)\{[^}]+\}"
last=0; sec=0; sub=0
for m in re.finditer(pattern,main,re.S):
    addtext(main[last:m.start()]); block=m.group()
    if block.startswith(r"\begin{table"):table_block(block)
    elif block.startswith(r"\begin{figure"):fig_block(block)
    elif block.startswith(r"\section"):
        sec+=1;sub=0; story.append(para(str(sec)+". "+re.search(r"\{([^}]+)\}",block).group(1).upper(),"section"))
    else:
        sub+=1; story.append(para(chr(64+sub)+". "+re.search(r"\{([^}]+)\}",block).group(1),"sub"))
    last=m.end()
addtext(main[last:])
story.append(para("REFERENCES","section"))
for i,key in enumerate(["cic","engelen","arp"],1):
    m=re.search(r"\\bibitem\{"+key+r"\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\})",tex,re.S)
    story.append(para(f"[{i}] "+m.group(1),"ref"))
story.append(para("CONTRIBUTION AND AI DISCLOSURE","section"))
story.append(para("Almas Gabdisalim prepared the project environment and downloaded the course data (commit 2f49cb1). According to the student, the instructor permits AI assistance. ChatGPT/Codex wrote and ran the notebook, diagnosed numerical rounding and drafted the report (commit b19d673)."))
story.append(para("Planned independent review and defense: Almas Gabdisalim - implementation, data preparation, leakage checks, training and reproducibility; Farkhad Akanov - exploratory analysis, comparison and interpretation; Abylaikhan Sapargaliuly - dataset documentation, evidence, formatting and submission checklist. These are assigned roles, not verified individual contributions."))
story.append(para("Evidence appendix: executed notebook code and outputs follow as rendered pages, not direct screenshots. A genuine browser capture of cell 3 is included. This main report is an IEEE-like local preview, not a compiled IEEEtran output."))
def header(c,doc):
    c.saveState()
    if doc.page==1:
        c.setFont("Times-Roman",19)
        c.drawCentredString(W/2,H-46,"Leakage-Free Data Preparation and MLP-Based")
        c.drawCentredString(W/2,H-68,"Intrusion Detection on CIC-IDS2017")
        c.setFont("Times-Roman",11)
        c.drawCentredString(W/2,H-90,"Almas Gabdisalim, Farkhad Akanov, Abylaikhan Sapargaliuly")
        c.setFont("Times-Roman",10)
        c.drawCentredString(W/2,H-105,"Deep Learning in Cybersecurity | CS-2430")
    c.setFont("Times-Roman",8)
    c.drawCentredString(W/2,18,str(doc.page))
    c.restoreState()
def frames(top):
    return [Frame(margin,35,cw,H-top-35,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0),Frame(margin+cw+gap,35,cw,H-top-35,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)]
doc=BaseDocTemplate(str(rep/"DLC_CS-2430_report_preview.pdf"),pagesize=letter,title="Leakage-Free Data Preparation and MLP-Based Intrusion Detection",author="Almas Gabdisalim, Farkhad Akanov, Abylaikhan Sapargaliuly")
doc.addPageTemplates([PageTemplate(id="first",frames=frames(123),onPage=header,autoNextPageTemplate="later"),PageTemplate(id="later",frames=frames(38),onPage=header)])
doc.build(story)
print("Main report preview generated")
