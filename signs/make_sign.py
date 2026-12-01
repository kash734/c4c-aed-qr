"""Generate the printable C4C QR sign mock-up (two pages: demo link + future domain).

Usage:  pip install reportlab
        C4C_FONT_DIR=/path/to/firasans python3 make_sign.py out.pdf
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor, white, black
import os, sys

# Folder holding FiraSans-Regular/Bold/Black.ttf (free from Google Fonts).
F = os.environ.get("C4C_FONT_DIR", "/usr/share/fonts/truetype/google-fonts/ofl/firasans/").rstrip("/") + "/"
for n, f in [("R","FiraSans-Regular.ttf"),("B","FiraSans-Bold.ttf"),("K","FiraSans-Black.ttf")]:
    pdfmetrics.registerFont(TTFont(n, F+f))

RED, GREEN, BLUE, INK, MUTED, YEL, YEL2 = map(HexColor, ["#c8102e","#0b7a43","#1d4f91","#121a21","#4d5b67","#ffd84d","#f2c400"])
W, H = letter
M = 40

def heart(c, x, y, s, fill, line):
    # heart centred at (x, y), width about 2s
    c.setFillColor(fill)
    p = c.beginPath()
    p.moveTo(x, y - 0.95*s)
    p.curveTo(x - 0.35*s, y - 0.6*s, x - 1.0*s, y - 0.15*s, x - 1.0*s, y + 0.3*s)
    p.curveTo(x - 1.0*s, y + 0.85*s, x - 0.3*s, y + 1.05*s, x, y + 0.55*s)
    p.curveTo(x + 0.3*s, y + 1.05*s, x + 1.0*s, y + 0.85*s, x + 1.0*s, y + 0.3*s)
    p.curveTo(x + 1.0*s, y - 0.15*s, x + 0.35*s, y - 0.6*s, x, y - 0.95*s)
    c.drawPath(p, stroke=0, fill=1)
    c.setStrokeColor(line); c.setLineWidth(s*0.13); c.setLineCap(1); c.setLineJoin(1)
    q = c.beginPath()
    pts = [(-0.72,0.15),(-0.3,0.15),(-0.15,0.5),(0.05,-0.35),(0.25,0.15),(0.72,0.15)]
    q.moveTo(x+pts[0][0]*s, y+pts[0][1]*s)
    for a,b in pts[1:]: q.lineTo(x+a*s, y+b*s)
    c.drawPath(q, stroke=1, fill=0)

def hazard(c, y, h, text):
    c.saveState()
    p = c.beginPath(); p.rect(0, y, W, h); c.clipPath(p, stroke=0)
    c.setFillColor(YEL); c.rect(0, y, W, h, stroke=0, fill=1)
    c.setFillColor(YEL2)
    for i in range(-2, 40):
        x0 = i*24
        q = c.beginPath(); q.moveTo(x0, y); q.lineTo(x0+12, y); q.lineTo(x0+12+h, y+h); q.lineTo(x0+h, y+h); q.close()
        c.drawPath(q, stroke=0, fill=1)
    c.restoreState()
    c.setFillColor(INK); c.setFont("K", 15)
    c.drawCentredString(W/2, y + h/2 - 5, text)

def fit(c, text, font, size, maxw):
    while pdfmetrics.stringWidth(text, font, size) > maxw and size > 6: size -= 0.5
    return size

def page(c, url, strip, url_note):
    # red band
    band_h = 168
    c.setFillColor(RED); c.rect(0, H-band_h, W, band_h, stroke=0, fill=1)
    heart(c, M+44, H-band_h/2, 38, white, RED)
    c.setFillColor(white)
    c.setFont("B", 20); c.drawString(M+104, H-62, "Medical emergency?")
    c.setFont("K", 56); c.drawString(M+102, H-122, "Call 9-1-1")
    c.setFont("B", 18); c.drawString(M+104, H-150, "first, from any phone.")

    hazard(c, H-band_h-34, 34, strip)

    # QR block
    top = H - band_h - 34
    c.setFillColor(INK); c.setFont("K", 30)
    c.drawCentredString(W/2, top-50, "Scan to find the nearest AED")
    c.setFillColor(MUTED); c.setFont("R", 15)
    c.drawCentredString(W/2, top-74, "Opens a web page. No app, no login.")

    q = 236
    qx, qy = (W-q)/2, top - 92 - q - 16
    c.setFillColor(GREEN); c.roundRect(qx-16, qy-16, q+32, q+32, 18, stroke=0, fill=1)
    c.setFillColor(white); c.roundRect(qx-6, qy-6, q+12, q+12, 10, stroke=0, fill=1)
    w = QrCodeWidget(url, barLevel="M")
    b = w.getBounds(); bw, bh = b[2]-b[0], b[3]-b[1]
    d = Drawing(q, q, transform=[q/bw,0,0,q/bh,0,0]); d.add(w)
    renderPDF.draw(d, c, qx, qy)

    # printed backup info
    y = qy - 16 - 30
    rows = [
        ("Nearest AED", "Main Hall AED, beside the main hallway, about 35 m", "Fictional demo data"),
        ("Campus security", "Number to be confirmed for the pilot", None),
    ]
    for label, value, note in rows:
        c.setFillColor(MUTED); c.setFont("B", 12); c.drawString(M+8, y+2, label.upper() if False else label)
        c.setFillColor(INK); c.setFont("B", fit(c, value, "B", 16, W-2*M-150))
        c.drawString(M+140, y, value)
        if note:
            c.setFillColor(MUTED); c.setFont("R", 11); c.drawString(M+140, y-15, note)
        c.setStrokeColor(HexColor("#d9dee3")); c.setLineWidth(1); c.line(M, y-24, W-M, y-24)
        y -= 46

    # footer
    fh = 96
    c.setFillColor(INK); c.rect(0, 0, W, fh, stroke=0, fill=1)
    c.setFillColor(white); c.setFont("K", 22); c.drawString(M, fh-38, "Sign A-1")
    c.setFont("R", 13); c.drawString(M, fh-58, "West Entrance, Example University Building")
    c.setFont("R", 10.5); c.setFillColor(HexColor("#c9d1d8"))
    c.drawString(M, 18, url_note)
    heart(c, W-M-150, fh-40, 13, RED, white)
    c.setFillColor(white); c.setFont("B", 13); c.drawString(W-M-130, fh-38, "Compassion 4")
    c.drawString(W-M-130, fh-54, "Compressions")
    c.setFont("R", 10.5); c.setFillColor(HexColor("#c9d1d8"))
    c.drawString(W-M-130, fh-70, "Because anyone can")
    c.drawString(W-M-130, fh-83, "save a life.")
    c.showPage()

out = sys.argv[1]
c = canvas.Canvas(out, pagesize=letter)
c.setTitle("C4C AED QR sign mock-up (A-1)"); c.setAuthor("Compassion 4 Compressions")
page(c, "https://claude.ai/artifact/GctrbKTCBp7Mng4an7ZmBB#A-1",
     "DEMONSTRATION  ·  NOT IN SERVICE",
     "Demo code: opens the private C4C demo (claude.ai). For presentation use only.")
page(c, "https://aed.compassion4compressions.org/q/A-1",
     "PILOT DESIGN PREVIEW  ·  CODE NOT LIVE YET",
     "aed.compassion4compressions.org/q/A-1")
c.save()
print("ok")
