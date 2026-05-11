import pytest

from src.context.generator_context import GeneratorContext
from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy


class TestUniqueGeneration:
    def test_unique_batch_has_no_duplicates(self):
        context = GeneratorContext()
        context.set_strategy(AdditionStrategy())
        context.generate_unique_batch(50)

        problems = list(context.get_collection())
        problem_strings = [str(p) for p in problems]
        assert len(problem_strings) == len(set(problem_strings))

    def test_unique_mixed_batch_has_no_duplicates(self):
        context = GeneratorContext()
        context.generate_unique_mixed_batch(100, AdditionStrategy(), SubtractionStrategy())

        problems = list(context.get_collection())
        problem_strings = [str(p) for p in problems]
        assert len(problem_strings) == len(set(problem_strings))
        assert len(problems) == 100

    def test_unique_batch_respects_constraints(self):
        context = GeneratorContext()
        context.set_strategy(AdditionStrategy())
        context.generate_unique_batch(50)

        for problem in context.get_collection():
            assert problem.operand_a + problem.operand_b <= 100

    def test_unique_mixed_respects_constraints(self):
        context = GeneratorContext()
        context.generate_unique_mixed_batch(50, AdditionStrategy(), SubtractionStrategy())

        for problem in context.get_collection():
            if problem.operator_symbol == "+":
                assert problem.operand_a + problem.operand_b <= 100
            else:
                assert problem.operand_a - problem.operand_b >= 0

    def test_unique_batch_raises_without_strategy(self):
        context = GeneratorContext()
        with pytest.raises(RuntimeError, match="Strategy not set"):
            context.generate_unique_batch(10)

    def test_cannot_exceed_possible_combinations(self):
        """When count exceeds the possible unique combinations, should raise."""
        context = GeneratorContext()

        # Restrict range to make it impossible: only possible sum ≤ 2
        class TinyAdditionStrategy(AdditionStrategy):
            def generate(self):
                from src.models.math_problem import MathProblem
                import random
                a = random.randint(0, 1)
                b = random.randint(0, 1 - a)
                return MathProblem(a, b, "+")

        context.set_strategy(TinyAdditionStrategy())
        with pytest.raises(RuntimeError, match="Could not generate"):
            context.generate_unique_batch(100)

    def test_second_call_accumulates_unique(self):
        context = GeneratorContext()
        context.set_strategy(AdditionStrategy())
        context.generate_unique_batch(20)
        context.generate_unique_batch(20)

        problems = list(context.get_collection())
        problem_strings = [str(p) for p in problems]
        assert len(problem_strings) == len(set(problem_strings))
        assert len(problems) == 40
