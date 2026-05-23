from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.units import inch

import sys
from PIL import Image as PILImage, ImageDraw, ImageFont

md_path = 'nanobot_project_summary.md'
pdf_path = 'nanobot_project_summary_expanded.pdf'

styles = getSampleStyleSheet()
styleN = styles['Normal']
styleH = styles['Heading1']

def md_to_paragraphs(text):
    parts = text.split('\n\n')
    elems = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if p.startswith('#'):
            # heading line
            heading = p.split('\n')[0].lstrip('# ').strip()
            elems.append(Paragraph(heading, styleH))
            rest = '\n'.join(p.split('\n')[1:]).strip()
            if rest:
                elems.append(Paragraph(rest.replace('\n', '<br/>'), styleN))
        else:
            p = p.replace('```', '')
            elems.append(Paragraph(p.replace('\n', '<br/>'), styleN))
        elems.append(Spacer(1,12))
    return elems

def draw_architecture_diagram(path):
    w, h = 1200, 600
    img = PILImage.new('RGB', (w, h), color='white')
    d = ImageDraw.Draw(img)
    font = None
    try:
        font = ImageFont.truetype('arial.ttf', 14)
    except Exception:
        font = ImageFont.load_default()

    # boxes
    boxes = [
        ((50,50,350,150),'WhatsApp / Telegram'),
        ((450,50,750,150),'Node Bridge (Baileys)'),
        ((850,50,1150,150),'WhatsAppChannel (Python)'),
        ((450,250,750,350),'Message Bus'),
        ((850,250,1150,350),'Agent Loop (LLM)')
    ]
    for (x1,y1,x2,y2),label in boxes:
        d.rectangle([x1,y1,x2,y2], outline='black', width=2)
        try:
            wtext, htext = font.getsize(label)
        except Exception:
            bbox = d.textbbox((0,0), label, font=font)
            wtext = bbox[2] - bbox[0]
            htext = bbox[3] - bbox[1]
        d.text(((x1+x2-wtext)/2,(y1+y2-htext)/2), label, fill='black', font=font)

    # arrows
    d.line([(350,100),(450,100)], fill='black', width=2)
    d.line([(750,100),(850,100)], fill='black', width=2)
    d.line([(750,300),(850,300)], fill='black', width=2)
    d.line([(1000,175),(1000,250)], fill='black', width=2)

    img.save(path)

def draw_sdlc_diagram(path):
    w, h = 1000, 300
    img = PILImage.new('RGB', (w, h), color='white')
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('arial.ttf', 12)
    except Exception:
        font = ImageFont.load_default()

    steps = ['Requirements','Design','Implementation','Testing','Deployment','Maintenance']
    x = 30
    for s in steps:
        d.rectangle([x,100,x+140,160], outline='black', width=2)
        try:
            wtext, htext = font.getsize(s)
        except Exception:
            bbox = d.textbbox((0,0), s, font=font)
            wtext = bbox[2] - bbox[0]
            htext = bbox[3] - bbox[1]
        d.text((x+(140-wtext)/2, (130-htext/2)), s, fill='black', font=font)
        x += 160
        if x < 900:
            d.line([(x-20,130),(x,130)], fill='black', width=2)

    img.save(path)

if __name__ == '__main__':
    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            md = f.read()
    except FileNotFoundError:
        print('Source markdown not found:', md_path)
        sys.exit(1)

    arch_png = 'architecture.png'
    sdlc_png = 'sdlc_flow.png'
    draw_architecture_diagram(arch_png)
    draw_sdlc_diagram(sdlc_png)

    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []

    # Add title
    story.append(Paragraph('Nanobot — Project Summary', styleH))
    story.append(Spacer(1,12))

    # Insert architecture image
    story.append(Image(arch_png, width=6.5*inch, height=3*inch))
    story.append(Spacer(1,12))

    # content
    story.extend(md_to_paragraphs(md))

    # Add SDLC diagram at end
    story.append(Spacer(1,12))
    story.append(Paragraph('SDLC Flow', styleH))
    story.append(Image(sdlc_png, width=6.5*inch, height=2*inch))

    doc.build(story)
    print('PDF written to', pdf_path)
