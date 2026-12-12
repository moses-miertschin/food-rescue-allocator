"""Make the donor flyer: a one-page PDF asking stores and cafes to give food, with a QR code to the donor page
and tap-to-text / tap-to-email links so anyone can pass it on.

Run:   python3 tools/make_donor_flyer.py [DONOR_PAGE_URL]
       URL defaults to $BASE_URL/donate (the address the app runs at), else http://localhost:8703/donate.
Out:   docs/donor-flyer.pdf (the app serves it at /donor-flyer.pdf and links it on the Donor offers tab).
Needs: reportlab (already installed; its QR code module is used, no other package).

When the public address changes (new Funnel link or real website):
  1. python3 tools/make_donor_flyer.py https://NEW-ADDRESS/donate
  2. Open docs/donor-flyer.pdf and scan the QR code with a phone to check it opens the donor page.
"""
import os, sys
from urllib.parse import quote
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "donor-flyer.pdf")
CLAY, SLATE, GREY = HexColor("#C96442"), HexColor("#141413"), HexColor("#5E5D59")


def links(url):
    """Tap-to-text and tap-to-email links with the message already written. No phone or address: the reader picks."""
    msg = f"Have food you cannot sell today? Give it to the Montgomery County Food Bank. Post it here: {url}"
    return f"sms:?&body={quote(msg)}", f"mailto:?subject={quote('Give your extra food to the food bank')}&body={quote(msg)}"


def button(c, x, y, w, h, label, href):
    c.setFillColor(CLAY); c.roundRect(x, y, w, h, h / 2, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 16); c.drawCentredString(x + w / 2, y + h / 2 - 6, label)
    c.linkURL(href, (x, y, x + w, y + h), relative=0)


def make(url, out=OUT):
    W, H = letter
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Give food today: Montgomery County Food Bank")
    c.setFillColor(CLAY); c.rect(0, H - 110, W, 110, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 34); c.drawString(54, H - 66, "Have extra food today?")
    c.setFont("Helvetica", 17); c.drawString(54, H - 94, "Give it to the Montgomery County Food Bank.")
    c.setFillColor(SLATE); c.setFont("Helvetica", 15)
    lines = ["Sandwiches, salads, bread, fresh food you cannot sell today:",
             "post it in 2 minutes from your phone, with a photo.",
             "We offer it to nearby pantries and call you about pickup.",
             "It reaches families the same day instead of the dumpster."]
    for i, t in enumerate(lines):
        c.drawString(54, H - 150 - i * 22, t)
    size = 250
    code = qr.QrCodeWidget(url)
    x1, y1, x2, y2 = code.getBounds()
    d = Drawing(size, size, transform=[size / (x2 - x1), 0, 0, size / (y2 - y1), 0, 0])
    d.add(code)
    qx, qy = (W - size) / 2, H - 520
    renderPDF.draw(d, c, qx, qy)
    c.linkURL(url, (qx, qy, qx + size, qy + size), relative=0)
    c.setFont("Helvetica-Bold", 18); c.drawCentredString(W / 2, qy - 26, "Scan to post your food")
    c.setFont("Helvetica", 12); c.setFillColor(CLAY); c.drawCentredString(W / 2, qy - 46, url)
    c.linkURL(url, (W / 2 - 200, qy - 52, W / 2 + 200, qy - 36), relative=0)
    sms, mail = links(url)
    c.setFillColor(SLATE); c.setFont("Helvetica-Bold", 15); c.drawCentredString(W / 2, qy - 100, "Know someone with extra food? Send them this:")
    button(c, W / 2 - 230, qy - 160, 210, 42, "Text it to someone", sms)
    button(c, W / 2 + 20, qy - 160, 210, 42, "Email it to someone", mail)
    c.setFillColor(GREY); c.setFont("Helvetica", 9)
    c.drawCentredString(W / 2, 40, "Demo flyer made at the Houston Claude Code Impact Lab, 12/12/2026. Sample only, not an official food bank notice.")
    c.save()
    return out


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__); sys.exit(0)
    url = sys.argv[1] if len(sys.argv) > 1 else (os.environ.get("BASE_URL") or "http://localhost:8703").rstrip("/") + "/donate"
    print(make(url), "for", url)
