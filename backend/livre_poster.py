"""Affiche A4 « Livre de Vie » à imprimer (clubs, résidences)."""
import io
from functools import lru_cache
from pathlib import Path

import qrcode
from PIL import Image
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

BRAND = Path(__file__).parent / "static" / "livre_brand"
NAVY, TERRA, CREAM, GOLD = HexColor("#1E3A5F"), HexColor("#D9734F"), HexColor("#F6EBD3"), HexColor("#F7D58B")
URL = "https://generaquiz.fr"


@lru_cache(maxsize=4)
def _jpeg(name: str) -> bytes:
    out = io.BytesIO()
    Image.open(BRAND / name).convert("RGB").save(out, "JPEG", quality=85)
    return out.getvalue()


def _img(name: str) -> ImageReader:
    return ImageReader(io.BytesIO(_jpeg(name)))


def _rounded_image(c, img, x, y, size, border):
    c.saveState()
    p = c.beginPath()
    p.roundRect(x, y, size, size, 16)
    c.clipPath(p, stroke=0, fill=0)
    c.drawImage(img, x, y, size, size)
    c.restoreState()
    c.setStrokeColor(HexColor(border))
    c.setLineWidth(5)
    c.roundRect(x, y, size, size, 16, stroke=1, fill=0)


def _persona(c, img, cx, top, name, lines, border, bubble):
    size = 132
    _rounded_image(c, _img(img), cx - size / 2, top - size, size, border)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(cx, top - size - 20, name)
    c.setFillColor(HexColor(bubble))
    c.roundRect(cx - 72, top - size - 82, 144, 52, 14, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawCentredString(cx, top - size - 52, lines[0])
    c.drawCentredString(cx, top - size - 68, lines[1])


def _cover(c, x, top, width, name):
    height = width * 1264 / 848
    y = top - height
    c.setFillColor(HexColor("#0F2340"))
    c.rect(x - 6, y - 4, width + 10, height + 6, stroke=0, fill=1)
    c.drawImage(_img("cover_pdf.jpg"), x, y, width, height)
    cx = x + width / 2
    c.setFillColor(CREAM)
    c.setFont("Times-Bold", 27)
    c.drawCentredString(cx, top - 50, "Mon livre")
    c.drawCentredString(cx, top - 77, "de vie,")
    size = 18
    while size > 10 and c.stringWidth(name, "Times-BoldItalic", size) > width - 30:
        size -= 1
    band = max(140, c.stringWidth(name, "Times-BoldItalic", size) + 24)
    c.setFillColor(HexColor("#9E2F2F"))
    c.roundRect(cx - band / 2, top - 120, band, 30, 6, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.setFont("Times-BoldItalic", size)
    c.drawCentredString(cx, top - 111, name)
    c.setFillColor(CREAM)
    c.setFont("Times-Italic", 10)
    c.drawCentredString(cx, y + 10, "Mes souvenirs, notre histoire.")


def _step(c, x, top, n, title, lines, color):
    w, h = 165, 96
    c.setFillColor(HexColor(color))
    c.roundRect(x, top - h, w, h, 14, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.circle(x + 24, top - 26, 11, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(x + 24, top - 30, str(n))
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(x + 42, top - 31, title)
    c.setFont("Helvetica", 12)
    for i, line in enumerate(lines):
        c.drawString(x + 18, top - 58 - i * 16, line)


@lru_cache(maxsize=16)
def poster_pdf(name: str = "Jean-Jacques") -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("GénéraQuiz — Votre Livre de Vie")
    w, h = A4
    c.setFillColor(HexColor("#FDF3E4"))
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setFillColor(HexColor("#F9E3B0"))
    c.circle(520, h - 420, 240, stroke=0, fill=1)
    c.circle(20, h - 640, 120, stroke=0, fill=1)

    # En-tête
    c.setFillColor(white)
    c.setStrokeColor(HexColor("#F0E2C8"))
    c.roundRect(24, h - 112, w - 48, 88, 16, stroke=1, fill=1)
    c.setFillColor(TERRA)
    c.circle(62, h - 68, 20, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.circle(78, h - 68, 20, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.setFont("Times-Bold", 15)
    c.drawCentredString(70, h - 73, "GQ")
    c.setFont("Times-Bold", 32)
    c.setFillColor(NAVY)
    c.drawString(114, h - 66, "Généra")
    c.setFillColor(TERRA)
    c.drawString(114 + c.stringWidth("Généra", "Times-Bold", 32), h - 66, "Quiz")
    c.setFillColor(HexColor("#5B6B7C"))
    c.setFont("Helvetica", 12)
    c.drawString(115, h - 88, "Le jeu qui rapproche les générations")
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(w - 44, h - 60, "Pour toutes")
    c.drawRightString(w - 44, h - 75, "les générations")

    # Titre
    c.setFont("Times-Bold", 40)
    c.drawString(32, h - 172, "Votre Livre de Vie,")
    c.setFillColor(TERRA)
    c.drawString(32, h - 214, "un trésor à transmettre.")
    c.setFillColor(NAVY)
    c.setFont("Helvetica", 15)
    c.drawString(32, h - 246, "Vos souvenirs deviennent un livre")
    c.drawString(32, h - 265, "à partager avec ceux que vous aimez.")

    # Suzanne · livre · Pierre
    _persona(c, "suzanne.webp", 106, h - 318, "Suzanne", ["« Je raconte", "mes souvenirs. »"], "#E9967A", "#F9CDB8")
    _cover(c, (w - 178) / 2, h - 290, 178, name)
    _persona(c, "pierre.webp", w - 106, h - 318, "Pierre", ["« Je les partage", "en famille. »"], "#A9CF8A", "#D6E8B8")

    # 3 étapes
    top = h - 580
    _step(c, 32, top, 1, "Racontez", ["Par écrit ou", "à voix haute."], "#F9CDB8")
    _step(c, 215, top, 2, "Rassemblez", ["Vos petits et", "grands moments."], "#F7DB8A")
    _step(c, 398, top, 3, "Transmettez", ["Votre histoire", "à vos proches."], "#D6E8B8")

    # Pied navy + QR code
    c.setFillColor(NAVY)
    c.rect(0, 0, w, 150, stroke=0, fill=1)
    c.setFillColor(HexColor("#F2C46D"))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(32, 112, "Commencez votre Livre de Vie")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 32)
    c.drawString(32, 72, "generaquiz.fr")
    c.setFont("Helvetica", 11.5)
    c.drawString(32, 46, "Livre de Vie en PDF selon l'offre.")
    c.drawString(32, 30, "Livre imprimé proposé en option.")
    c.setFillColor(white)
    c.roundRect(w - 146, 20, 112, 112, 12, stroke=0, fill=1)
    qr = qrcode.make(URL, border=1).convert("RGB")
    c.drawImage(ImageReader(qr), w - 138, 28, 96, 96)

    c.showPage()
    c.save()
    return buf.getvalue()
