from collections.abc import Iterator
from typing import List

from src.models.math_problem import MathProblem


class ProblemCollection:
    """A collection of MathProblem objects that supports iteration."""

    def __init__(self) -> None:
        self._problems: List[MathProblem] = []

    def add(self, problem: MathProblem) -> None:
        self._problems.append(problem)

    def __iter__(self) -> Iterator[MathProblem]:
        return iter(self._problems)

    def __len__(self) -> int:
        return len(self._problems)

    def __getitem__(self, index: int) -> MathProblem:
        return self._problems[index]
