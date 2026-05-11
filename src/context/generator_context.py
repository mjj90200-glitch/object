import random
from typing import Set

from src.interfaces.problem_generator import IProblemGenerator
from src.collections.problem_collection import ProblemCollection

MAX_GENERATION_ATTEMPTS = 5000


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

    def generate_unique_batch(self, count: int) -> None:
        """Generate a batch of unique problems using the current strategy."""
        if self._strategy is None:
            raise RuntimeError("Strategy not set. Call set_strategy() first.")
        self._generate_unique(count, lambda: self._strategy.generate())

    def generate_unique_mixed_batch(self, count: int, *strategies: IProblemGenerator) -> None:
        """Generate a batch of unique problems using mixed strategies."""
        if not strategies:
            raise ValueError("At least one strategy is required.")
        self._generate_unique(count, lambda: random.choice(strategies).generate())

    def _generate_unique(self, count: int, generate_fn) -> None:
        seen: Set[str] = {str(p) for p in self._collection}
        needed = count
        attempts = 0
        while needed > 0:
            if attempts >= MAX_GENERATION_ATTEMPTS:
                raise RuntimeError(
                    f"Could not generate {count} unique problems "
                    f"after {MAX_GENERATION_ATTEMPTS} attempts."
                )
            problem = generate_fn()
            key = str(problem)
            if key not in seen:
                seen.add(key)
                self._collection.add(problem)
                needed -= 1
            attempts += 1
