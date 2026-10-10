"""Build the named LAB7 report; reportlab/pdfplumber available in bundled runtime."""
from pathlib import Path
import pdfplumber
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONT = Path('C:/Windows/Fonts')
pdfmetrics.registerFont(TTFont('Body', str(FONT/'arial.ttf')))
pdfmetrics.registerFont(TTFont('Bold', str(FONT/'arialbd.ttf')))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold')
out = ROOT/'output/pdf/БСБО-01-23_Ермилов_BAD_COPY_PASTE.pdf'
out.parent.mkdir(parents=True, exist_ok=True)
scratch = ROOT/'.tmp/pdfs'
scratch.mkdir(parents=True, exist_ok=True)
with pdfplumber.open(ROOT/'lab7/BAD_COPY_PASTE.pdf') as source:
    source.pages[4].crop((40, 494, 535, 758)).to_image(resolution=180).save(scratch/'warning.png')
c = canvas.Canvas(str(out), pagesize=(595.28,841.89))
c.setTitle('LAB 7 — BAD_COPY_PASTE — Ермилов — БСБО-01-23')
c.setAuthor('Ермилов, БСБО-01-23')
style = ParagraphStyle('Body', fontName='Body', fontSize=10.2, leading=14.5, textColor=HexColor('#243447'))

def para(text, y, size=10.2):
    local = ParagraphStyle('P', parent=style, fontSize=size, leading=size*1.42)
    p=Paragraph(text,local)
    _,h=p.wrap(499,750)
    p.drawOn(c,48,y-h)
    return y-h-12

def top(number, title):
    c.setFillColor(HexColor('#123b55')); c.rect(0,766,596,76,fill=1,stroke=0)
    c.setFillColor(HexColor('#ffffff')); c.setFont('Bold',18); c.drawString(48,795,title)
    c.setFont('Body',9); c.drawString(48,778,'ЛАБОРАТОРНАЯ РАБОТА 7 • АНАЛИЗ ПРЕДУПРЕЖДЕНИЯ SVACE')
    c.setFillColor(HexColor('#64748b')); c.setFont('Body',8)
    c.drawString(48,28,'БСБО-01-23 • Ермилов • 26.09.2026')
    c.drawRightString(547,28,f'{number} / 3')

top(1,'BAD_COPY_PASTE: вердикт')
y=para('<b>Истинное срабатывание на ошибку копирования.</b><br/>Эксплуатируемость как уязвимости в исследованном пути не подтверждена: чтение ошибочных полей при обработке динамических колонок не найдено.',744,11.5)
y=para('Выбрана локация <b>/server/sql/sql_yacc.yy:9629</b>, MYSQLparse(THD *). Исходный файл BAD_COPY_PASTE.pdf содержит шесть предупреждений; этот отчёт разбирает одно выбранное предупреждение. Связь с точным коммитом snapshot 2024-03-26 в PDF не указана.',y)
c.drawImage(str(scratch/'warning.png'),48,y-267,width=499,height=267)
y-=282
y=para('<b>Комментарий автора — Ермилов, БСБО-01-23.</b> После проверки наличия дробной точности ветка else должна присваивать ноль полю frac. Вместо этого повторно изменяется len. Это нарушает ожидаемую инициализацию двух независимых полей.',y)
y=para('При отсутствии явно заданной точности frac не получает значение, а ранее установленная длина может быть потеряна. Это реальный дефект качества кода; сам фрагмент ещё не доказывает чтение неинициализированной памяти, утечку данных или выполнение кода.',y)
assert y>48
c.showPage()
top(2,'Путь данных и условия влияния')
y=744
for text in [
'<b>1. Контекст.</b> В проверенном официальном MariaDB 10.11.7, commit 87e13722a95af5d9378d990caf48cb6874439347, аналогичный фрагмент находится в sql/sql_yacc.yy:9609–9629 (ошибка на строке 9627). Смещение в две строки не доказывает идентичность этому snapshot Svace, но позволяет проверить окружающий путь.',
'<b>2. Выделение памяти.</b> DYNCALL_CREATE_DEF выделяется через alloc_root; это структура с полями key, value, cs, len, frac, type (sql/item.h). Нельзя предполагать, что выделенная память всегда нулевая. Ветка без has_explicit_dec() не присваивает frac.',
'<b>3. Дальнейшее использование.</b> create_func_dyncol_prepare в sql/item_create.cc копирует структуру в массив defs. В Item_func_dyncol_create в sql/item_strfunc.cc найдены обращения к defs[i].type и defs[i].cs; числовая дробная часть результата берётся из dres->frac. Чтение defs[i].len или defs[i].frac в изученном пути не найдено.',
'<b>4. Вердикт по безопасности.</b> Для исследованного пути практическая эксплуатация не установлена. Классификация: true positive как BAD_COPY_PASTE, не подтверждённая security vulnerability. Отсутствие найденного чтения не является доказательством безопасности всех версий и всех путей программы.',
'<b>5. Когда появится влияние.</b> Если эти поля начнут использоваться для размера выделения, индекса, ограничения копирования или сериализации, достижимая ветка без точности может передать неопределённое значение дальше. Тогда потребуются проверка источника ввода, диапазонов и наблюдаемого эффекта. Возможные CWE: CWE-665 (неполная инициализация); CWE-457 применим только при доказанном чтении.',
'<b>Решение.</b> Исправить присваивание, даже если поля сейчас не влияют на вычисление результата. Это уменьшает риск при дальнейшей доработке. Не присваивать CVSS и не заявлять RCE без воспроизводимого пути эксплуатации.'
]: y=para(text,y)
assert y>48
c.showPage()
top(3,'Исправление и проверка')
y=para('<b>Минимальная правка:</b> в последней ветке else заменить <b>$$-&gt;len = 0;</b> на <b>$$-&gt;frac = 0;</b>. Длину и дробную точность лучше инициализировать независимо сразу после успешного выделения структуры.',744)
y=para('<b>Проверка модели.</b> В lab7/reproducer.c выделена только логика двух присваиваний. Начальное frac = 999 — намеренный маркер, позволяющий не читать неопределённое C-значение. Это модель дефекта, не запуск полного MariaDB и не эксплуатация сервера.',y)
model = ROOT/'artifacts/labs4-8/lab7-model.txt'
if not model.exists():
    model = ROOT/'docs/evidence/labs4-8/lab7-model.txt'
output = model.read_text(encoding='utf-8-sig')
for line in output.splitlines():
    y=para(line.replace(' ','&#160;'),y,9)
y=para('Все четыре сочетания наличия длины и точности проверены assert. При отсутствии точности исходная версия сохраняет маркер frac и обнуляет len; исправленная устанавливает frac = 0 и сохраняет корректную длину. Для полной интеграционной проверки требуются сборка точного snapshot и тесты COLUMN_CREATE / COLUMN_ADD с разными типами.',y)
y=para('<b>Источники и границы проверки</b><br/>1. Задание: <link href="https://sdlc.yonote.ru/share/SDLC_Lab_7" color="#126a88">SDLC_Lab_7</link>.<br/>2. Приложенный BAD_COPY_PASTE.pdf, Svace 3.3.2, отчёт от 27.03.2024, страница 5.<br/>3. <link href="https://github.com/MariaDB/server/tree/87e13722a95af5d9378d990caf48cb6874439347/sql" color="#126a88">Официальный исходный код MariaDB 10.11.7</link>: sql_yacc.yy, item.h, item_create.cc, item_strfunc.cc.<br/>4. Локальные файлы: lab7/reproducer.c, lab7/source-review.txt; журнал: docs/evidence/labs4-8/lab7-model.txt.',y)
y=para('SHA-256 исходного PDF:<br/>655b7973eab0116d5235bb2e7d58fc4953f<br/>0659022bbca4b2b5b6e7adf742f85',y,9)
assert y>48
c.save()
print(out)
