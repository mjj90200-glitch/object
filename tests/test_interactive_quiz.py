import pytest

from src.collections.problem_collection import ProblemCollection
from src.models.math_problem import MathProblem
from src.quiz.interactive_quiz import InteractiveQuiz, QuizResult


class TestQuizResult:
    def test_initial_state(self):
        result = QuizResult()
        assert result.total == 0
        assert result.correct == 0
        assert result.wrong_count == 0
        assert result.score_percent == 0.0

    def test_score_calculation(self):
        result = QuizResult()
        result.total = 10
        result.correct = 8
        assert result.score_percent == 80.0

    def test_perfect_score(self):
        result = QuizResult()
        result.total = 50
        result.correct = 50
        assert result.score_percent == 100.0

    def test_zero_total(self):
        result = QuizResult()
        result.total = 0
        result.correct = 0
        assert result.score_percent == 0.0


class TestInteractiveQuiz:
    def setup_method(self):
        self.collection = ProblemCollection()
        self.collection.add(MathProblem(10, 5, "+"))
        self.collection.add(MathProblem(20, 8, "-"))
        self.collection.add(MathProblem(7, 3, "+"))
        self.quiz = InteractiveQuiz(self.collection)

    def test_initial_state(self):
        result = self.quiz.get_result()
        assert result.total == 0
        assert result.correct == 0
        assert result.wrong_count == 0

    def test_result_accumulation_manual(self):
        """Manually verify QuizResult tracks correct/wrong correctly."""
        result = self.quiz.get_result()
        result.total = 3
        result.correct = 2
        problem = MathProblem(5, 3, "+")
        result.wrong_items.append((problem, 7))
        assert result.total == 3
        assert result.correct == 2
        assert result.wrong_count == 1
        assert result.score_percent == pytest.approx(66.67, rel=0.1)

    def test_quiz_result_properties(self):
        """Verify QuizResult properties after a simulated quiz session."""
        result = QuizResult()

        # Simulate answering 50 questions with 45 correct
        result.total = 50
        result.correct = 45
        for _ in range(5):
            result.wrong_items.append((MathProblem(1, 1, "+"), 999))

        assert result.total == 50
        assert result.correct == 45
        assert result.wrong_count == 5
        assert result.score_percent == 90.0
