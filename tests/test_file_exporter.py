import os
import tempfile

from src.collections.problem_collection import ProblemCollection
from src.exporters.text_file_exporter import TextFileExporter
from src.models.math_problem import MathProblem


class TestTextFileExporter:
    def setup_method(self):
        self.temp_dir = tempfile.mkdtemp()
        self.exporter = TextFileExporter(output_dir=self.temp_dir)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_export_creates_file(self):
        collection = ProblemCollection()
        collection.add(MathProblem(10, 5, "+"))

        filepath = self.exporter.export(collection)
        assert os.path.isfile(filepath)

    def test_export_output_dir_auto_created(self):
        new_dir = os.path.join(self.temp_dir, "nested", "output")
        exporter = TextFileExporter(output_dir=new_dir)

        collection = ProblemCollection()
        collection.add(MathProblem(1, 1, "+"))
        filepath = exporter.export(collection)

        assert os.path.isdir(new_dir)
        assert os.path.isfile(filepath)

    def test_export_writes_correct_content(self):
        collection = ProblemCollection()
        collection.add(MathProblem(10, 5, "+"))
        collection.add(MathProblem(20, 8, "-"))

        filepath = self.exporter.export(collection)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert "10 + 5 =" in content
        assert "20 - 8 =" in content
        assert " 1." in content
        assert " 2." in content

    def test_export_empty_collection(self):
        collection = ProblemCollection()
        filepath = self.exporter.export(collection)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert content == ""

    def test_export_sequential_numbering(self):
        collection = ProblemCollection()
        for i in range(10):
            collection.add(MathProblem(i, i, "+"))

        filepath = self.exporter.export(collection)

        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()

        assert len(lines) == 10
        assert lines[0].startswith(" 1.")
        assert lines[9].startswith("10.")
