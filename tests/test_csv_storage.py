"""
================================================================================
[检查要点2] CsvStorage CSV 文件存储单元测试
================================================================================
"""
import os
import tempfile
import pytest
from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.models.history_record import HistoryRecord
from src.storage.csv_storage import CsvStorage


class TestCsvStorageExerciseBook:
    """习题集 CSV 存储测试。"""

    @pytest.fixture
    def storage(self):
        """使用临时目录的 CsvStorage"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield CsvStorage(data_dir=tmpdir)

    def test_save_and_load(self, storage):
        """保存后再加载，数据一致。"""
        book = ExerciseBook("测试", "addition")
        book.add(Formula(10, 5, "+"))
        book.add(Formula(45, 23, "+"))
        book.add(Formula(80, 0, "+"))

        filepath = storage.save_exercise_book(book, "test_addition.csv")
        assert os.path.exists(filepath)

        loaded = storage.load_exercise_book("test_addition.csv")
        assert len(loaded) == 3
        assert loaded.name == "test_addition"
        for i, (orig, loaded_f) in enumerate(zip(book, loaded)):
            assert str(orig) == str(loaded_f)
            assert orig.get_answer() == loaded_f.get_answer()

    def test_save_empty_book_raises(self, storage):
        """保存空习题集应抛出异常。"""
        book = ExerciseBook("空", "addition")
        with pytest.raises(ValueError, match="空"):
            storage.save_exercise_book(book, "empty.csv")

    def test_load_nonexistent_file(self, storage):
        """加载不存在的文件抛出 FileNotFoundError。"""
        with pytest.raises(FileNotFoundError, match="不存在"):
            storage.load_exercise_book("nonexistent.csv")

    def test_list_exercise_books(self, storage):
        """列出所有已保存的习题集。"""
        book = ExerciseBook("测试", "addition")
        book.add(Formula(10, 5, "+"))
        storage.save_exercise_book(book, "book1.csv")
        storage.save_exercise_book(book, "book2.csv")

        files = storage.list_exercise_books()
        assert "book1.csv" in files
        assert "book2.csv" in files

    def test_subtraction_exercise_roundtrip(self, storage):
        """减法习题集的完整往返。"""
        book = ExerciseBook("减法测试", "subtraction")
        book.add(Formula(50, 30, "-"))
        book.add(Formula(100, 50, "-"))
        book.add(Formula(80, 80, "-"))

        storage.save_exercise_book(book, "test_sub.csv")
        loaded = storage.load_exercise_book("test_sub.csv")
        assert len(loaded) == 3
        for f in loaded:
            assert f.operator == "-"
            assert f.get_answer() >= 0


class TestCsvStorageHistory:
    """历史记录 CSV 存储测试。"""

    @pytest.fixture
    def storage(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield CsvStorage(data_dir=tmpdir)

    @pytest.fixture
    def sample_record(self):
        book = ExerciseBook("测试习题", "mixed")
        book.add(Formula(10, 5, "+"))
        book.add(Formula(80, 30, "-"))
        from src.services.grader import Grader
        from src.models.history_record import HistoryRecord
        grader = Grader()
        return grader.grade(book, [15, 50], student_name="小明")

    def test_save_and_load_history(self, storage, sample_record):
        """保存并加载历史记录。"""
        filepath = storage.save_history_record(sample_record, "test_history.csv")
        assert os.path.exists(filepath)

        records = storage.load_history_records()
        assert len(records) == 1
        loaded = records[0]
        assert loaded.student_name == "小明"
        assert loaded.total_count == 2
        assert loaded.score_percent == 100.0

    def test_filter_by_student(self, storage, sample_record):
        """按学生名筛选历史记录。"""
        storage.save_history_record(sample_record, "xiaoming.csv")

        # 姓名为"小明"的记录
        records = storage.load_history_records(student_name="小明")
        assert len(records) == 1

        # 姓名为"不存在"的记录
        records = storage.load_history_records(student_name="不存在")
        assert len(records) == 0

    def test_save_empty_record_raises(self, storage):
        """保存空的答题记录抛出异常。"""
        record = HistoryRecord("测试")
        with pytest.raises(ValueError, match="空"):
            storage.save_history_record(record, "empty_history.csv")
