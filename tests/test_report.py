"""Проверки исходного предупреждения, результата и независимой пересборки."""

from pathlib import Path
import re
import tempfile
import unittest

import pdfplumber
import pypdfium2 as pdfium

from lab7.create_report import OUTPUT, SOURCE, build_report, warning_image

ROOT = Path(__file__).resolve().parents[1]


class ReportTests(unittest.TestCase):
    def test_source_warning(self):
        with pdfplumber.open(SOURCE) as source:
            self.assertEqual(len(source.pages), 5)
            card = source.pages[2].crop((40, 207, 533, 528)).extract_text()
            self.assertIn("/server/sql/sql_alter.cc:442", card)
            self.assertIn("441 new_alias= alias;", card)
            self.assertIn("442 new_name= table_name;", card)
            self.assertNotIn("sql_connect.cc", card)

    def test_one_final_pdf(self):
        self.assertEqual(OUTPUT.name, "БСБО-01-23_Ермилов_sql_alter.cc.pdf")
        self.assertEqual(list((ROOT / "output").rglob("*.pdf")), [OUTPUT])
        with pdfplumber.open(OUTPUT) as report:
            self.assertEqual(len(report.pages), 1)
            page = report.pages[0]
            self.assertAlmostEqual(page.width, 595.28, places=1)
            self.assertAlmostEqual(page.height, 841.89, places=1)
            self.assertNotRegex(page.extract_text().lower(), r"черновик|sql_yacc|draft")

    def test_card_pixels_and_position(self):
        with pdfplumber.open(OUTPUT) as report:
            page = report.pages[0]
            self.assertEqual(len(page.images), 1)
            card = page.images[0]
            source = warning_image()
            self.assertEqual(card["srcsize"], source.size)
            self.assertTrue(card["stream"].get_data() == source.tobytes())
            verdict = page.search("Ложное срабатывание")[0]
            author = page.search("Ермилов Филипп")[0]
            comment = page.search("Svace предполагает")[0]
            self.assertLess(verdict["bottom"], card["top"])
            self.assertLess(card["bottom"], author["top"])
            self.assertLess(author["bottom"], comment["top"])

    def test_conclusion_and_references(self):
        with pdfplumber.open(OUTPUT) as report:
            page = report.pages[0]
            text = " ".join(page.extract_text().split())
            for expected in ("БСБО-01-23", "/server/sql/sql_alter.cc:442",
                             "is_table_renamed()", "lower_case_table_names == 2",
                             "эксплуатация предполагаемого дефекта невозможна"):
                self.assertIn(expected, text)
            refs = " ".join(link["uri"] for link in page.hyperlinks)
            self.assertIn("sql_alter.cc#L401-L443", refs)
            self.assertIn("sql_alter.h#L342-L350", refs)

    def test_render(self):
        with pdfium.PdfDocument(OUTPUT) as report:
            image = report[0].render(scale=2).to_pil()
            self.assertEqual(image.size, (1191, 1684))
            self.assertLess(image.convert("L").getextrema()[0], 30)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / OUTPUT.name
            build_report(copy)
            # Flate-сжатие встроенного изображения зависит от версии zlib в
            # окружении, поэтому сравниваем содержимое, а не побайтовое.
            with pdfplumber.open(copy) as new, pdfplumber.open(OUTPUT) as old:
                self.assertEqual(len(new.pages), len(old.pages))
                self.assertEqual(new.pages[0].extract_text(),
                                 old.pages[0].extract_text(),
                                 "Текст повторной сборки отличается от отчёта в output/pdf.")
                self.assertEqual([(i["width"], i["height"]) for i in new.pages[0].images],
                                 [(i["width"], i["height"]) for i in old.pages[0].images])
                self.assertEqual([link["uri"] for link in new.pages[0].hyperlinks],
                                 [link["uri"] for link in old.pages[0].hyperlinks])

    def test_local_links(self):
        for filename in ("README.md", "REPORT.md", "ANSWERS.md"):
            body = (ROOT / filename).read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if link.startswith(("https://", "#")):
                    continue
                path = (ROOT / link.split("#")[0]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.exists(), link)
