from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy
from src.exporters.text_file_exporter import TextFileExporter
from src.exporters.test_data_exporter import TestDataExporter
from src.context.generator_context import GeneratorContext
from src.quiz.interactive_quiz import InteractiveQuiz

PROBLEM_COUNT = 50


def main() -> None:
    addition = AdditionStrategy()
    subtraction = SubtractionStrategy()

    context = GeneratorContext()
    context.generate_unique_mixed_batch(PROBLEM_COUNT, addition, subtraction)

    # Save to output/ as .txt for printing
    txt_exporter = TextFileExporter()
    txt_path = txt_exporter.export(context.get_collection())

    # Save to testdata/ as .json for reproducibility
    json_exporter = TestDataExporter()
    json_path = json_exporter.export(context.get_collection())

    # Run the interactive quiz
    quiz = InteractiveQuiz(context.get_collection())
    result = quiz.run()

    print(f"  📄 题目已保存至: {txt_path}")
    print(f"  📋 测试数据已保存至: {json_path}")
    print()


if __name__ == "__main__":
    main()
