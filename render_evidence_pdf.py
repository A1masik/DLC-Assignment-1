import json, base64, textwrap, io, math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image
root=Path.cwd(); rep=root/"report"; ev=rep/"evidence"
ev.mkdir(exist_ok=True)
nb=json.loads((root/"notebooks"/"executed_assignment.ipynb").read_text(encoding="utf-8"))
W,H=landscape(A4); pdf=rep/"notebook_evidence_rendered.pdf"
c=canvas.Canvas(str(pdf),pagesize=(W,H))
c.setTitle("Executed notebook evidence - CS-2430")
m=33; font=8.8; leading=11.5; width=W-2*m
page=0; y=0; n=0
def newpage(part=1):
    global y,page
    page+=1
    c.setFillColor(HexColor("#192c3f")); c.setFont("Helvetica-Bold",13)
    c.drawString(m,H-32,f"CS-2430 | Executed notebook evidence | In [{n}]")
    c.setFillColor(HexColor("#555555")); c.setFont("Helvetica",8.5)
    c.drawRightString(W-m,H-32,f"Rendered from actual notebook outputs | page {page}")
    c.setStrokeColor(HexColor("#a8b4be")); c.line(m,H-41,W-m,H-41)
    y=H-59
def finish():
    c.showPage()
def ensure(h):
    global y
    if y-h<m:
        finish(); newpage()
def heading(t):
    global y
    ensure(23); c.setFillColor(HexColor("#192c3f")); c.setFont("Helvetica-Bold",10)
    c.drawString(m,y,t); y-=17
def lines(text,code=False):
    global y
    for line in text.replace("\t","    ").splitlines() or [""]:
        # Preserve indentation and all output, wrapping very long lines.
        expanded=textwrap.wrap(line,width=145,replace_whitespace=False,drop_whitespace=False,
                                break_long_words=True,break_on_hyphens=False) or [""]
        for q in expanded:
            ensure(leading); c.setFillColor(HexColor("#15212d" if code else "#101010"))
            c.setFont("Courier",font); c.drawString(m,y,q); y-=leading
def img(data):
    global y
    b=base64.b64decode("".join(data) if isinstance(data,list) else data)
    im=Image.open(io.BytesIO(b)); iw,ih=im.size
    scale=min(width/iw,(H-120)/ih,1.0); iw,ih=iw*scale,ih*scale
    ensure(ih+15); c.drawImage(ImageReader(im),m,y-ih,width=iw,height=ih,mask="auto")
    y-=ih+14
for cell in nb["cells"]:
    if cell["cell_type"]!="code": continue
    n=cell["execution_count"]; newpage()
    heading("Code")
    lines("".join(cell["source"]),True)
    heading("Output")
    for o in cell["outputs"]:
        t=o["output_type"]
        if t=="stream": lines("".join(o.get("text",[])))
        else:
            d=o.get("data",{})
            if "image/png" in d: img(d["image/png"])
            elif "text/plain" in d: lines("".join(d["text/plain"]))
            elif t=="error": lines("\n".join(o.get("traceback",[])))
    finish()
c.save(); print("Rendered evidence:",page,"pages")
