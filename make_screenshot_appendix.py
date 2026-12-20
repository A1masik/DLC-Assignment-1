from pathlib import Path
from PIL import Image, ImageChops
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.utils import ImageReader
from math import ceil

root=Path(__file__).parent
evidence=root/'report/evidence'
out=root/'report/notebook_screenshots.pdf'
labels={
2:(1,'Dataset and class counts'),3:(1,'Duplicate and conflicting-label audit'),4:(1,'Feature quality audit'),
5:(2,'Data cleaning'),6:(2,'Train / validation / test split'),7:(2,'Train-only preprocessing'),
8:(3,'Baseline model tuning'),9:(4,'MLP architecture and training loop'),10:(4,'MLP seeds and learning curves'),
12:(5,'Test metrics'),13:(5,'Confusion matrix and error analysis'),
14:(6,'Naive pipeline and overlap'),15:(6,'Clean versus naive comparison'),16:(6,'Exact raw-row overlap')
}
W,H=landscape(A4); m=26; space=H-90
c=canvas.Canvas(str(out),pagesize=(W,H)); c.setTitle('CIC-IDS2017 - Notebook screenshot evidence')
page=0
for n,(task,title) in labels.items():
    p=evidence/f'cell_{n:02}.png'
    im=Image.open(p).convert('RGB')
    # Trim blank outer canvas only; preserve the original capture separately.
    diff=ImageChops.difference(im,Image.new('RGB',im.size,'white')).convert('L').point(lambda x:255 if x>15 else 0)
    box=diff.getbbox()
    if box:
        l,t,r,b=box; im=im.crop((max(0,l-12),max(0,t-12),min(im.width,r+12),min(im.height,b+12)))
    scale=min((W-2*m)/im.width,0.9)
    maxh=int(space/scale)
    parts=max(1,ceil((im.height-30)/(maxh-30)))
    segments=[(j*(maxh-30),min(j*(maxh-30)+maxh,im.height)) for j in range(parts)]
    if n == 10:
        segments=[(0,930),(900,1740),(1715,im.height)]
        parts=len(segments)
    for j,(top,bot) in enumerate(segments):
        piece=im.crop((0,top,im.width,bot)); page+=1
        c.setFont('Helvetica-Bold',13); c.drawString(m,H-27,f'Task {task} | Cell {n}: {title}')
        c.setFont('Helvetica',9); c.drawString(m,H-43,'Actual Chrome screenshot of executed notebook HTML' + (f' | Part {j+1} of {parts}' if parts>1 else ''))
        c.setStrokeColorRGB(.75,.75,.75); c.line(m,H-50,W-m,H-50)
        dw=piece.width*scale; dh=piece.height*scale
        c.drawImage(ImageReader(piece),m,H-58-dh,width=dw,height=dh)
        c.setFont('Helvetica',8); c.drawString(m,15,'CS-2430  |  DLC Assignment 1'); c.drawRightString(W-m,15,f'Evidence {page}')
        c.showPage()
c.save()
print('Evidence pages:',page)
