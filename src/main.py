from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy
from src.exporters.text_file_exporter import TextFileExporter
from src.context.generator_context import GeneratorContext


def main() -> None:
    addition = AdditionStrategy()
    subtraction = SubtractionStrategy()

    context = GeneratorContext()
    context.generate_mixed_batch(50, addition, subtraction)

    exporter = TextFileExporter()
    filepath = exporter.export(context.get_collection())

    print("=" * 50)
    print("  算术题生成器 - 100以内加减法练习")
    print("=" * 50)
    print(f"\n  成功生成 50 道题目!")
    print(f"  保存路径: {filepath}")
    print(f"\n  包含: 加法 (结果 ≤ 100) + 减法 (结果 ≥ 0)")
    print("=" * 50)


if __name__ == "__main__":
    main()
