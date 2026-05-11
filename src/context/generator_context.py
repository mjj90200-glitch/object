import random

from src.interfaces.problem_generator import IProblemGenerator
from src.collections.problem_collection import ProblemCollection


class GeneratorContext:
    """Context class that uses a strategy to generate a batch of problems."""

    def __init__(self) -> None:
        self._strategy: IProblemGenerator | None = None
        self._collection = ProblemCollection()

    def set_strategy(self, strategy: IProblemGenerator) -> None:
        self._strategy = strategy

    def generate_batch(self, count: int) -> None:
        if self._strategy is None:
            raise RuntimeError("Strategy not set. Call set_strategy() first.")
        for _ in range(count):
            problem = self._strategy.generate()
            self._collection.add(problem)

    def get_collection(self) -> ProblemCollection:
        return self._collection

    def generate_mixed_batch(self, count: int, *strategies: IProblemGenerator) -> None:
        """Generate a batch using multiple strategies chosen at random."""
        if not strategies:
            raise ValueError("At least one strategy is required.")
        for _ in range(count):
            strategy = random.choice(strategies)
            problem = strategy.generate()
            self._collection.add(problem)
