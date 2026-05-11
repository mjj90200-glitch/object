import os
from datetime import datetime

from src.interfaces.file_exporter import IFileExporter
from src.collections.problem_collection import ProblemCollection


class TextFileExporter(IFileExporter):
    """Exports problems to a timestamped .txt file in the output directory."""

    def __init__(self, output_dir: str = "output") -> None:
        self._output_dir = output_dir

    def export(self, collection: ProblemCollection) -> str:
        self._ensure_output_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"problems_{timestamp}.txt"
        filepath = os.path.join(self._output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            for i, problem in enumerate(collection, start=1):
                f.write(f"{i:2d}. {problem}\n")

        return filepath

    def _ensure_output_dir(self) -> None:
        os.makedirs(self._output_dir, exist_ok=True)
