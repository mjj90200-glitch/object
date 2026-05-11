from abc import ABC, abstractmethod

from src.models.math_problem import MathProblem


class IProblemGenerator(ABC):
    """Interface (abstract base class) for problem generation strategies."""

    @abstractmethod
    def generate(self) -> MathProblem:
        """Generate a single arithmetic problem."""

    @abstractmethod
    def get_operator_symbol(self) -> str:
        """Return the operator symbol for this strategy."""
