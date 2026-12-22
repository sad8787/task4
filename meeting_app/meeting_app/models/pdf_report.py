import os
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FUENTE = None
#k   sd

def _obtener_fuente() -> str:
    
    global FUENTE
    if FUENTE:
        return FUENTE
    candidatos = [
        "C:/Windows/Fonts/dejavusans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/times.ttf",
    ]
    for ruta in candidatos:
        if os.path.exists(ruta):
            pdfmetrics.registerFont(TTFont("Cirilica", ruta))
            FUENTE = "Cirilica"
            return FUENTE
    FUENTE = "Helvetica"  
    return FUENTE


def _estilo(tamano: int, negrita: bool = False) -> ParagraphStyle:
    return ParagraphStyle(
        "estilo",
        fontName=_obtener_fuente(),
        fontSize=tamano,
        leading=tamano + 4,
        bold=negrita,
    )


def _saltos(texto: str) -> str:
   
    return (texto.replace("&", "&amp;")
                 .replace("<", "&lt;")
                 .replace(">", "&gt;"))


def generar(resultado: dict) -> bytes:
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )

    h1 = _estilo(20, negrita=True)
    h2 = _estilo(14, negrita=True)
    cuerpo = _estilo(11)

    historia = [
        Paragraph("Резюме встречи", h1),
        Spacer(1, 0.5 * cm),
        Paragraph(_saltos(resultado.get("резюме", "")), cuerpo),
        Spacer(1, 0.8 * cm),
    ]

    sdelano = resultado.get("сделано") or []
    if sdelano:
        historia.append(Paragraph("Что уже сделано", h2))
        historia.append(Spacer(1, 0.3 * cm))
        for item in sdelano:
            historia.append(Paragraph(f"• { _saltos(item) }", cuerpo))
        historia.append(Spacer(1, 0.8 * cm))

    tareas = resultado.get("задачи") or []
    if tareas:
        historia.append(Paragraph("Задачи", h2))
        historia.append(Spacer(1, 0.3 * cm))
        for t in tareas:
            linea = t.get("описание", "")
            if t.get("ответственный"):
                linea = f"{t['ответственный']} — {linea}"
            if t.get("формат_результата"):
                linea += f" (формат: {t['формат_результата']})"
            if t.get("срок"):
                linea += f" (срок: {t['срок']})"
            historia.append(Paragraph(f"• { _saltos(linea) }.", cuerpo))
    else:
        historia.append(Paragraph("На встрече задач не обсуждали.", cuerpo))

    doc.build(historia)
    return buffer.getvalue()