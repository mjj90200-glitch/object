"""
================================================================================
【面向对象概念：接口替换 & 单一职责原则 SRP】
================================================================================
TestDataExporter 以 JSON 格式导出题目数据，用于测试数据持久化。

与 TextFileExporter 的关系：
  两者都实现了 export(collection) 方法（虽然未继承 IFileExporter），
  体现了"面向接口编程"的思想 ─ main.py 可以用相同的方式使用两种导出器。

  注意：TestDataExporter 故意没有继承 IFileExporter，因为它多了一个 load() 方法。
  如果强制继承，需要在 IFileExporter 中也加 load() ─ 这会让 TXT 导出器被迫实现
  一个不需要的方法，违反接口隔离原则(ISP)。
  （另一种做法是再抽象一个 ISerializer 接口包含 load+export，这是设计取舍）

单一职责(SRP)：
  这个类只负责 JSON 格式的序列化/反序列化，与其他导出格式无关。
================================================================================
"""
import os
import json
from datetime import datetime
from typing import List, Dict, Any

from src.collections.problem_collection import ProblemCollection


class TestDataExporter:
    """
    JSON 测试数据导出器 ─ 用于保存和恢复题目集。

    【封装】:
      export() 和 load() 是对外暴露的唯一方法。
      JSON 序列化的内部细节（字段名、缩进格式）被封装在类内部。

    【ADT 的使用】:
      load() 方法将 JSON 数据反序列化后，重新构建为 MathProblem 对象，
      保持了类型安全 ─ 加载后的数据仍然是强类型的 MathProblem 集合，
      而非松散的 dict。
    """

    def __init__(self, output_dir: str = "testdata") -> None:
        self._output_dir = output_dir

    def export(self, collection: ProblemCollection) -> str:
        """将题目集合序列化为 JSON 文件并保存。"""
        os.makedirs(self._output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"problem_set_{timestamp}.json"
        filepath = os.path.join(self._output_dir, filename)

        data: Dict[str, Any] = {
            "timestamp": datetime.now().isoformat(),
            "problem_count": len(collection),
            "problems": [
                {
                    "index": i + 1,
                    "operand_a": p.operand_a,
                    "operand_b": p.operand_b,
                    "operator": p.operator_symbol,
                    "answer": p.get_answer(),
                }
                for i, p in enumerate(collection)     # 使用迭代器模式遍历集合
            ],
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return filepath

    def load(self, filepath: str) -> ProblemCollection:
        """从 JSON 文件加载题目集合，恢复为 ProblemCollection 对象。"""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        from src.models.math_problem import MathProblem

        collection = ProblemCollection()
        for item in data["problems"]:
            collection.add(
                MathProblem(
                    operand_a=item["operand_a"],
                    operand_b=item["operand_b"],
                    operator_symbol=item["operator"],
                )
            )
        return collection
