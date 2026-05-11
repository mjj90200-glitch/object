import os
import json
from datetime import datetime
from typing import List, Dict, Any

from src.collections.problem_collection import ProblemCollection


class TestDataExporter:
    """Exports problem sets as JSON test data for reproducibility and verification."""

    def __init__(self, output_dir: str = "testdata") -> None:
        self._output_dir = output_dir

    def export(self, collection: ProblemCollection) -> str:
        os.makedirs(self._output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"problem_set_{timestamp}.json"
        filepath = os.path.join(self._output_dir, filename)

        data: Dict[str, Any] = {
            "timestamp": datetime.now().isoformat(),
            "problem_count": len(collection),
            "problems": [
                {
                    "index": i + 1,
                    "operand_a": p.operand_a,
                    "operand_b": p.operand_b,
                    "operator": p.operator_symbol,
                    "answer": p.get_answer(),
                }
                for i, p in enumerate(collection)
            ],
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return filepath

    def load(self, filepath: str) -> ProblemCollection:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        from src.models.math_problem import MathProblem

        collection = ProblemCollection()
        for item in data["problems"]:
            collection.add(
                MathProblem(
                    operand_a=item["operand_a"],
                    operand_b=item["operand_b"],
                    operator_symbol=item["operator"],
                )
            )
        return collection
