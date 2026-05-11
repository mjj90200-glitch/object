import os
import json
import tempfile

from src.collections.problem_collection import ProblemCollection
from src.exporters.test_data_exporter import TestDataExporter
from src.models.math_problem import MathProblem


class TestTestDataExporter:
    def setup_method(self):
        self.temp_dir = tempfile.mkdtemp()
        self.exporter = TestDataExporter(output_dir=self.temp_dir)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_export_creates_json_file(self):
        collection = ProblemCollection()
        collection.add(MathProblem(10, 5, "+"))
        collection.add(MathProblem(20, 8, "-"))

        filepath = self.exporter.export(collection)
        assert os.path.isfile(filepath)
        assert filepath.endswith(".json")

    def test_export_contains_correct_structure(self):
        collection = ProblemCollection()
        collection.add(MathProblem(45, 23, "+"))
        collection.add(MathProblem(89, 14, "-"))

        filepath = self.exporter.export(collection)

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["problem_count"] == 2
        assert "timestamp" in data
        assert len(data["problems"]) == 2
        assert data["problems"][0]["operand_a"] == 45
        assert data["problems"][0]["operand_b"] == 23
        assert data["problems"][0]["operator"] == "+"
        assert data["problems"][0]["answer"] == 68
        assert data["problems"][0]["index"] == 1

    def test_load_recreates_collection(self):
        original = ProblemCollection()
        original.add(MathProblem(10, 5, "+"))
        original.add(MathProblem(20, 8, "-"))

        filepath = self.exporter.export(original)
        loaded = self.exporter.load(filepath)

        assert len(loaded) == len(original)
        for orig_p, loaded_p in zip(original, loaded):
            assert str(orig_p) == str(loaded_p)
            assert orig_p.get_answer() == loaded_p.get_answer()

    def test_roundtrip_preserves_data(self):
        original = ProblemCollection()
        for i in range(10):
            original.add(MathProblem(i, 100 - i, "+"))

        filepath = self.exporter.export(original)
        loaded = self.exporter.load(filepath)

        assert len(loaded) == 10
        for i, problem in enumerate(loaded):
            assert problem.operand_a == i
            assert problem.operand_b == 100 - i
            assert problem.operator_symbol == "+"
