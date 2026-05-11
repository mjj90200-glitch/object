from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.collections.problem_collection import ProblemCollection


class IFileExporter(ABC):
    """Interface (abstract base class) for file export strategies."""

    @abstractmethod
    def export(self, collection: "ProblemCollection") -> str:
        """Export the collection to a file and return the file path."""
