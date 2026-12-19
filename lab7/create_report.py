"""Собрать отчёт для одного предупреждения Svace из приложенной карточки."""

from hashlib import sha256
from pathlib import Path

import pypdfium2 as pdfium
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "BAD_COPY_PASTE.pdf"
SOURCE_HASH = "655b7973eab0116d5235bb2e7d58fc4953f0659022bbca4b2b5b6e7adf742f85"
OUTPUT = HERE.parent / "output" / "pdf" / "БСБО-01-23_Ермилов_sql_alter.cc.pdf"
LOCATION = "/server/sql/sql_alter.cc:442"
VERDICT = "Ложное срабатывание"
AUTHOR = "Ермилов Филипп"
GROUP = "БСБО-01-23"
SOURCE_CODE = "https://github.com/MariaDB/server/blob/mariadb-10.11.7/sql/"
INK, GREEN, MUTED = "#152F43", "#006656", "#40596C"


def warning_image():
    """Взять только первую карточку третьей страницы, сохранив все её поля."""
    if sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Изменился исходный PDF. Проверьте страницу и координаты карточки.")
    with pdfium.PdfDocument(SOURCE) as document:
        page = document[2]
        # Границы в пунктах PDF от левого верхнего угла страницы A4.
        box = (40, 207, 533, 528)
        scale = 4
        bitmap = page.render(scale=scale)
        return bitmap.to_pil().crop(tuple(n * scale for n in box)).convert("RGB")


def build_report(destination=OUTPUT):
    destination.parent.mkdir(parents=True, exist_ok=True)
    for name, filename in (("Sans", "DejaVuSans.ttf"), ("Bold", "DejaVuSans-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(HERE / "fonts" / filename)))

    doc = canvas.Canvas(str(destination), pagesize=A4, invariant=1, pageCompression=1)
    doc.setTitle(f"Svace | BAD_COPY_PASTE | {LOCATION}")
    doc.setAuthor(f"{AUTHOR}, {GROUP}")
    doc.setSubject(VERDICT)
    doc.setCreator("lab7/create_report.py")
    # Фиксируем день проверки, чтобы повторная сборка давала тот же файл.
    doc.setDateFormatter(lambda *_: "D:20261219")
    width, height = A4
    left, right = 42, width - 42
    span = right - left

    def line(y, text, size, *, font="Sans", color=INK, align_right=False):
        doc.setFont(font, size)
        doc.setFillColor(HexColor(color))
        if align_right:
            doc.drawRightString(right, y, text)
        else:
            doc.drawString(left, y, text)

    def rule(y):
        doc.setStrokeColor(HexColor("#A3BEC1"))
        doc.setLineWidth(0.7)
        doc.line(left, y, right, y)

    def paragraph(y, text, size=10.8, spacing=15.6, color=INK):
        style = ParagraphStyle("Body", fontName="Sans", fontSize=size, leading=spacing,
                               textColor=HexColor(color), splitLongWords=False)
        item = Paragraph(text, style)
        _, used = item.wrap(span, height)
        item.drawOn(doc, left, y - used)
        return y - used - 9

    line(797, "ЛАБОРАТОРНАЯ РАБОТА 7", 9, font="Bold", color=GREEN)
    line(797, "SVACE   /   BAD_COPY_PASTE", 9, font="Bold", color=MUTED, align_right=True)
    rule(785)
    line(749, VERDICT, 25, font="Bold")
    line(726, LOCATION, 11.5, color=MUTED)
    image = warning_image()
    image_height = span * image.height / image.width
    bottom = 706 - image_height
    doc.drawImage(ImageReader(image), left, bottom, span, image_height)
    line(bottom - 14, "Исходная карточка Svace 3.3.2, BAD_COPY_PASTE.pdf, стр. 3", 8.6, color=MUTED)

    line(bottom - 46, AUTHOR, 14, font="Bold")
    line(bottom - 46, GROUP, 11, font="Bold", color=GREEN, align_right=True)
    y = paragraph(bottom - 60,
                  "Svace предполагает, что в строке 442 вместо table_name нужен alias. "
                  "В эту ветку конструктор попадает, когда новое имя не задано. "
                  "Строка 441 сохраняет псевдоним в new_alias, а строка 442 сохраняет "
                  "имя таблицы в new_name.")
    y = paragraph(y, "Метод is_table_renamed() проверяет смену базы и сравнивает адреса "
                  "new_name.str и table_name.str. В этой ветке адреса должны совпадать. "
                  "В режиме lower_case_table_names == 2 псевдоним может храниться отдельно. "
                  "Подстановка alias тогда означала бы переименование даже при прежней базе.")
    y = paragraph(y, "Строка 442 сохраняет адрес исходного имени. Ошибки копирования здесь "
                  "нет, поэтому эксплуатация предполагаемого дефекта невозможна. "
                  "Исправление не требуется.", color=GREEN)
    if y < 94:
        raise ValueError("Комментарий вышел за пределы области текста.")
    rule(87)
    line(69, "Сверка с MariaDB Server 10.11.7", 9, font="Bold")
    paragraph(61, f'<link href="{SOURCE_CODE}sql_alter.cc#L401-L443" color="{GREEN}">'
              '<u>sql_alter.cc, строки 401-443</u></link>    /    '
              f'<link href="{SOURCE_CODE}sql_alter.h#L342-L350" color="{GREEN}">'
              '<u>sql_alter.h, строки 342-350</u></link><br/>'
              'Точный коммит снимка Svace от 26.03.2024 в исходном PDF не указан.',
              size=8.8, spacing=13, color=MUTED)
    doc.save()


if __name__ == "__main__":
    build_report()
    print(OUTPUT.name)
