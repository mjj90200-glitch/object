import pytest

from src.context.generator_context import GeneratorContext
from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy


class TestGeneratorContext:
    def setup_method(self):
        self.context = GeneratorContext()

    def test_raises_when_strategy_not_set(self):
        with pytest.raises(RuntimeError, match="Strategy not set"):
            self.context.generate_batch(10)

    def test_generate_batch_with_addition(self):
        self.context.set_strategy(AdditionStrategy())
        self.context.generate_batch(30)

        assert len(self.context.get_collection()) == 30

    def test_generate_batch_with_subtraction(self):
        self.context.set_strategy(SubtractionStrategy())
        self.context.generate_batch(30)

        assert len(self.context.get_collection()) == 30

    def test_mixed_batch_generates_correct_count(self):
        self.context.generate_mixed_batch(50, AdditionStrategy(), SubtractionStrategy())
        assert len(self.context.get_collection()) == 50

    def test_mixed_batch_all_problems_valid(self):
        self.context.generate_mixed_batch(100, AdditionStrategy(), SubtractionStrategy())

        for problem in self.context.get_collection():
            answer = problem.get_answer()
            assert 0 <= answer <= 100

    def test_strategy_switching(self):
        self.context.set_strategy(AdditionStrategy())
        self.context.generate_batch(10)

        self.context.set_strategy(SubtractionStrategy())
        self.context.generate_batch(10)

        collection = self.context.get_collection()
        assert len(collection) == 20

    def test_mixed_batch_raises_without_strategies(self):
        with pytest.raises(ValueError, match="At least one strategy"):
            self.context.generate_mixed_batch(10)
