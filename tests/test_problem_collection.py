import pytest

from src.collections.problem_collection import ProblemCollection
from src.models.math_problem import MathProblem


class TestProblemCollection:
    def setup_method(self):
        self.collection = ProblemCollection()
        self.p1 = MathProblem(10, 5, "+")
        self.p2 = MathProblem(20, 8, "-")
        self.p3 = MathProblem(7, 3, "+")

    def test_empty_collection_length(self):
        assert len(self.collection) == 0

    def test_add_and_length(self):
        self.collection.add(self.p1)
        assert len(self.collection) == 1
        self.collection.add(self.p2)
        assert len(self.collection) == 2

    def test_iteration_yields_all_elements(self):
        self.collection.add(self.p1)
        self.collection.add(self.p2)
        self.collection.add(self.p3)

        items = list(self.collection)
        assert items == [self.p1, self.p2, self.p3]

    def test_iteration_on_empty_collection(self):
        items = list(self.collection)
        assert items == []

    def test_index_access(self):
        self.collection.add(self.p1)
        self.collection.add(self.p2)
        assert self.collection[0] == self.p1
        assert self.collection[1] == self.p2

    def test_index_error_on_out_of_bounds(self):
        self.collection.add(self.p1)
        with pytest.raises(IndexError):
            _ = self.collection[5]

    def test_for_loop_iteration(self):
        self.collection.add(self.p1)
        self.collection.add(self.p2)

        count = 0
        for problem in self.collection:
            assert isinstance(problem, MathProblem)
            count += 1
        assert count == 2
