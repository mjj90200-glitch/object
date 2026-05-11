from dataclasses import dataclass


@dataclass(frozen=True)
class MathProblem:
    """Immutable value object representing a single arithmetic problem."""

    operand_a: int
    operand_b: int
    operator_symbol: str

    def __str__(self) -> str:
        return f"{self.operand_a} {self.operator_symbol} {self.operand_b} = "

    def get_answer(self) -> int:
        if self.operator_symbol == "+":
            return self.operand_a + self.operand_b
        if self.operator_symbol == "-":
            return self.operand_a - self.operand_b
        raise ValueError(f"Unsupported operator: {self.operator_symbol}")
