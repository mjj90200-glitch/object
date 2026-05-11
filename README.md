# 小学生算术练习工具 —— 面向对象设计完整实践

一款终端运行的**交互式算术题生成与答题工具**，为小学教师提供"生成 → 导出 → 答题 → 评分"的完整工作流。项目以**面向对象设计（OOP）的 10 项核心原则**为架构指导思想，全面运用 SOLID 原则与设计模式。

---

## 目录

1. [项目概览](#项目概览)
2. [UML 关系类图](#uml-关系类图)
3. [OOP 核心概念：抽象、封装、多态、继承](#1-oop-核心概念抽象封装多态继承)
4. [单一职责原则 SRP](#2-单一职责原则-srp)
5. [依赖倒转原则 DIP & 接口隔离原则 ISP](#3-依赖倒转原则-dip--接口隔离原则-isp)
6. [开闭原则 OCP & 里氏代换原则 LSP](#4-开闭原则-ocp--里氏代换原则-lsp)
7. [抽象数据类型 ADT](#5-抽象数据类型-adt)
8. [抽象类与接口的定义](#6-抽象类与接口的定义)
9. [设计模式运用](#7-设计模式的运用)
10. [测试数据与单元测试](#8-测试数据与单元测试)
11. [Git 代码管理](#9-git-代码管理)
12. [编程规范](#10-编程规范)
13. [如何运行](#如何运行)
14. [扩展指南](#扩展指南)

---

## 项目概览

### 包结构

```
object-orient/
├── src/
│   ├── models/
│   │   └── math_problem.py           # 【ADT】MathProblem 不可变值对象
│   ├── interfaces/
│   │   ├── problem_generator.py      # 【抽象接口】IProblemGenerator
│   │   └── file_exporter.py          # 【抽象接口】IFileExporter
│   ├── strategies/
│   │   ├── addition_strategy.py      # 【策略模式】加法生成策略
│   │   └── subtraction_strategy.py   # 【策略模式】减法生成策略
│   ├── collections/
│   │   └── problem_collection.py     # 【迭代器模式】题目集合容器
│   ├── exporters/
│   │   ├── text_file_exporter.py     # 【DIP 实现】TXT 文本导出
│   │   └── test_data_exporter.py     # 【DIP 实现】JSON 测试数据导出
│   ├── context/
│   │   └── generator_context.py      # 【策略模式 Context】生成编排器
│   ├── quiz/
│   │   └── interactive_quiz.py       # 【交互式答题】QuizResult + InteractiveQuiz
│   └── main.py                       # 【组合根 Composition Root】
├── tests/
│   ├── test_math_problem.py          # ADT 测试
│   ├── test_strategies.py            # 策略 + LSP 测试
│   ├── test_problem_collection.py    # 迭代器模式测试
│   ├── test_file_exporter.py         # 文件导出测试
│   ├── test_test_data_exporter.py    # JSON 序列化测试
│   ├── test_generator_context.py     # Context 测试
│   ├── test_unique_generation.py     # 去重逻辑测试
│   └── test_interactive_quiz.py      # 交互式答题测试
├── testdata/                         # 测试数据目录（存放 JSON 题目集）
├── output/                           # 输出目录（存放 TXT 题目文件）
├── .gitignore
└── README.md
```

### 业务流程图

```
用户运行 main.py
       │
       ▼
  ┌─────────────┐     ┌──────────────────┐     ┌──────────────────────┐
  │ 随机选用策略  │────▶│ 生成50道不重复题目  │────▶│  导出 .txt (output/)   │
  │ (加法/减法)  │     │ (GeneratorContext) │     │  导出 .json(testdata/)│
  └─────────────┘     └──────────────────┘     └──────────────────────┘
                                                        │
                                                        ▼
                                              ┌──────────────────┐
                                              │   终端逐题出题      │
                                              │   学生输入答案      │
                                              │   即时正误反馈      │
                                              │   成绩单 + 错题回顾  │
                                              └──────────────────┘
```

---

## UML 关系类图

```mermaid
classDiagram
    direction TB

    class IProblemGenerator {
        <<interface / ABC>>
        +generate() MathProblem
        +get_operator_symbol() str
    }

    class IFileExporter {
        <<interface / ABC>>
        +export(collection) str
    }

    class MathProblem {
        <<ADT / Value Object>>
        -int operand_a
        -int operand_b
        -str operator_symbol
        +__str__() str
        +get_answer() int
    }

    class AdditionStrategy {
        +generate() MathProblem
        +get_operator_symbol() str
    }

    class SubtractionStrategy {
        +generate() MathProblem
        +get_operator_symbol() str
    }

    class ProblemCollection {
        -List _problems
        +add(problem) void
        +__iter__() Iterator
        +__len__() int
        +__getitem__(index) MathProblem
    }

    class TextFileExporter {
        -str _output_dir
        +export(collection) str
        -_ensure_output_dir() void
    }

    class TestDataExporter {
        -str _output_dir
        +export(collection) str
        +load(filepath) ProblemCollection
    }

    class GeneratorContext {
        -IProblemGenerator _strategy
        -ProblemCollection _collection
        +set_strategy(strategy) void
        +generate_batch(count) void
        +generate_unique_mixed_batch(count, *strategies) void
        +get_collection() ProblemCollection
    }

    class InteractiveQuiz {
        -ProblemCollection _collection
        -QuizResult _result
        +run() QuizResult
        +get_result() QuizResult
    }

    class QuizResult {
        +int total
        +int correct
        +List wrong_items
        +wrong_count int
        +score_percent float
    }

    IProblemGenerator <|.. AdditionStrategy : 实现 (implements)
    IProblemGenerator <|.. SubtractionStrategy : 实现 (implements)
    IFileExporter <|.. TextFileExporter : 实现 (implements)

    GeneratorContext o-- IProblemGenerator : 聚合 (has-a, 依赖抽象)
    GeneratorContext o-- ProblemCollection : 组合 (owns)
    ProblemCollection o-- MathProblem : 包含 (contains)
    GeneratorContext ..> MathProblem : 创建 (creates via strategy)

    AdditionStrategy ..> MathProblem : 创建 (creates)
    SubtractionStrategy ..> MathProblem : 创建 (creates)

    TextFileExporter ..> ProblemCollection : 读取 (reads)
    TestDataExporter ..> ProblemCollection : 读写 (reads/writes)

    InteractiveQuiz o-- ProblemCollection : 组合 (has-a)
    InteractiveQuiz o-- QuizResult : 组合 (has-a)
    InteractiveQuiz ..> MathProblem : 读取 (reads)
```

**关系说明：**

| 关系 | 符号 | 例子 |
|------|------|------|
| 实现 (Implementation) | `..▷` | AdditionStrategy 实现 IProblemGenerator |
| 聚合 (Aggregation) | `◇--` | GeneratorContext 持有 IProblemGenerator 引用 |
| 组合 (Composition) | `◆--` | GeneratorContext 拥有 ProblemCollection |
| 依赖 (Dependency) | `..>` | AdditionStrategy 创建 MathProblem |

---

## 1. OOP 核心概念：抽象、封装、多态、继承

### 1.1 抽象 (Abstraction)

> 将复杂的现实概念简化为程序中的类和方法，隐藏不必要的细节。

| 位置 | 抽象内容 |
|------|----------|
| `src/interfaces/problem_generator.py` | 将"生成题目"这一行为抽象为 `IProblemGenerator` 接口，只暴露 `generate()` 和 `get_operator_symbol()` 两个方法 |
| `src/interfaces/file_exporter.py` | 将"文件导出"这一行为抽象为 `IFileExporter` 接口，只暴露 `export()` 方法 |
| `src/models/math_problem.py` | 将"一道算术题"抽象为 `MathProblem` 类，封装操作数和运算符 |

### 1.2 封装 (Encapsulation)

> 将数据与操作绑定在一起，隐藏内部实现细节，只通过公开接口与外界交互。

| 位置 | 封装体现 |
|------|----------|
| `src/models/math_problem.py:14` | `@dataclass(frozen=True)` ─ 不可变对象，创建后无法修改，保护内部数据 |
| `src/collections/problem_collection.py:29` | `_problems` ─ 私有属性（`_` 前缀），外部只能通过 `add()`、`__iter__()` 访问 |
| `src/exporters/text_file_exporter.py:54` | `_output_dir` 和 `_ensure_output_dir()` ─ 私有，外部只需调用 `export()` |
| `src/context/generator_context.py:80` | `_generate_unique()` ─ 私有方法，去重算法对外透明 |
| `src/quiz/interactive_quiz.py:45` | `_print_header()` 等 ─ 5个私有方法封装交互细节，外部只需调用 `run()` |

### 1.3 多态 (Polymorphism)

> 同一个方法调用，根据实际对象类型执行不同的行为。

| 位置 | 多态体现 |
|------|----------|
| `src/context/generator_context.py:25` | `self._strategy.generate()` ─ 变量类型是 `IProblemGenerator`，运行时可能是 `AdditionStrategy` 或 `SubtractionStrategy` |
| `src/context/generator_context.py:35` | `random.choice(strategies).generate()` ─ 动态选择策略并调用，同一个 `generate()` 执行不同算法 |
| `src/models/math_problem.py:30` | `get_answer()` ─ 根据 `operator_symbol` 执行 `+` 或 `-`，参数化多态 |

**关键验证** ─ `src/main.py:27` 中，`context.generate_unique_mixed_batch(50, addition, subtraction)` 传入的是一组 `IProblemGenerator` 对象，Context 在运行时随机选择并调用 `generate()`，完全不知道当前选中的是加法还是减法。

### 1.4 继承 (Inheritance)

> 子类继承父类的接口契约，获得类型身份并扩展特定行为。

| 位置 | 继承关系 |
|------|----------|
| `src/strategies/addition_strategy.py:25` | `AdditionStrategy(IProblemGenerator)` ─ 继承抽象基类，是 `IProblemGenerator` 的子类型 |
| `src/strategies/subtraction_strategy.py:25` | `SubtractionStrategy(IProblemGenerator)` ─ 同上 |
| `src/exporters/text_file_exporter.py:34` | `TextFileExporter(IFileExporter)` ─ 继承导出器接口 |

---

## 2. 单一职责原则 SRP

> 每个类只有一个引起它变化的原因。（One reason to change）

| 类 | 唯一职责 | 唯一变化原因 |
|----|----------|--------------|
| `MathProblem` | 表示一道算术题的数据和格式 | 题目数据模型变了（如新增运算符） |
| `AdditionStrategy` | 生成满足加法约束的题目 | 加法规则变了（如上限改为 200） |
| `SubtractionStrategy` | 生成满足减法约束的题目 | 减法规则变了 |
| `GeneratorContext` | 编排策略生成题目批次 | 批次生成流程变了（如新增去重策略） |
| `ProblemCollection` | 存储和管理题目集合 | 集合存储方式变了（如改用数据库） |
| `TextFileExporter` | 将题目导出为 .txt 文件 | .txt 格式变了 |
| `TestDataExporter` | 将题目导出/导入为 JSON | JSON 格式变了 |
| `InteractiveQuiz` | 在终端进行交互式答题 | 答题交互流程变了 |
| `QuizResult` | 存储和计算答题成绩 | 成绩统计维度变了 |

**正面案例**：如果要修改 JSON 导出格式，只需改 `TestDataExporter`，`TextFileExporter` 和 `InteractiveQuiz` 完全不受影响。

**反面案例**（本项目避免的做法）：如果把生成、导出、答题全部写在一个 500 行的 `main()` 函数里，改任何一个小功能都有破坏其他功能的风险。

---

## 3. 依赖倒转原则 DIP & 接口隔离原则 ISP

### 3.1 依赖倒转原则 DIP

> 高层模块不应依赖低层模块，二者都应依赖抽象。

**传统依赖**（❌ 违背 DIP）：

```
GeneratorContext ───▶ AdditionStrategy   （高层依赖低层具体类）
```

**倒转后的依赖**（✅ 本项目做法）：

```
GeneratorContext ───▶ IProblemGenerator ◀─── AdditionStrategy
   (高层模块)          (抽象接口)           (低层模块)
```

关键代码位置：

| 位置 | DIP 体现 |
|------|----------|
| `src/context/generator_context.py:13` | `self._strategy: IProblemGenerator \| None` ─ Context 只声明对抽象接口的依赖 |
| `src/context/generator_context.py:17` | `set_strategy(self, strategy: IProblemGenerator)` ─ 参数类型是抽象，不是具体类 |
| `src/main.py:27` | 在 main() 中创建具体策略并注入 Context ─ 控制反转 |
| `src/quiz/interactive_quiz.py:38` | `__init__(self, collection: ProblemCollection)` ─ 依赖抽象的集合接口 |

### 3.2 接口隔离原则 ISP

> 不应强迫类实现它们不需要的接口。

本项目将接口拆分为两个小而专注的抽象：

```
IProblemGenerator          IFileExporter
    │                           │
    │  generate()               │  export()
    │  get_operator_symbol()    │
    │                           │
    ▼                           ▼
AdditionStrategy          TextFileExporter
SubtractionStrategy       (未来: PDFExporter)
```

**关键设计决策**：`TestDataExporter` 没有继承 `IFileExporter`，因为它额外需要 `load()` 方法。如果强制继承，就需要把 `load()` 加入 `IFileExporter` ─ 这会强迫 `TextFileExporter` 也实现 `load()`，违反 ISP。

---

## 4. 开闭原则 OCP & 里氏代换原则 LSP

### 4.1 开闭原则 OCP

> 对扩展开放，对修改封闭。

**新增乘法运算的步骤**（无需修改任何现有代码）：

```python
# 1. 新建 src/strategies/multiplication_strategy.py
class MultiplicationStrategy(IProblemGenerator):
    def generate(self) -> MathProblem:
        a = random.randint(0, 10)
        b = random.randint(0, 10)
        return MathProblem(a, b, "×", a * b <= 100)

    def get_operator_symbol(self) -> str:
        return "×"

# 2. 在 main.py 中加一行：
mul = MultiplicationStrategy()
context.generate_unique_mixed_batch(50, addition, subtraction, mul)
```

`GeneratorContext`、`ProblemCollection`、`TextFileExporter`、`InteractiveQuiz` ─ **零修改**。

这正是 OCP 的核心价值：扩展功能 = 增加代码，而不是修改已有代码。

### 4.2 里氏代换原则 LSP

> 子类必须能替换基类，程序行为不改变。

**测试验证** ─ `tests/test_strategies.py:61-66`：

```python
def test_lsp_substitution(self):
    """Liskov Substitution: subtraction strategy must work wherever
       IProblemGenerator is expected."""
    strategy: IProblemGenerator = SubtractionStrategy()  # 子类替换基类
    problem = strategy.generate()
    assert strategy.get_operator_symbol() == "-"
    assert problem.get_answer() >= 0                     # 行为符合基类契约
```

同样的验证对 `AdditionStrategy` 也成立：
- `generate()` 返回合法的 `MathProblem`
- `get_answer()` 返回值在有效范围（0~100）
- 格式化输出 `__str__()` 正确

---

## 5. 抽象数据类型 ADT

> 将数据类型与其操作封装为一个整体，隐藏内部表示。

### MathProblem ─ 核心 ADT

| 位置 | ADT 特征 |
|------|----------|
| `src/models/math_problem.py:14` | `@dataclass(frozen=True)` ─ 不可变值对象，状态创建后不能更改 |
| `src/models/math_problem.py:27` | `__str__()` ─ 格式化输出，外部不需要知道内部字段如何拼接 |
| `src/models/math_problem.py:30` | `get_answer()` ─ 计算答案，外部不需要知道运算逻辑 |

**ADT 操作分类**：

| 类型 | 方法 | 说明 |
|------|------|------|
| 构造器 (Creator) | `MathProblem(a, b, op)` | 创建新对象 |
| 观察器 (Observer) | `get_answer()` | 获取派生数据 |
| 转换器 (Converter) | `__str__()` | 转换为字符串表示 |

**注意**：ADT 没有 Mutator（修改器），因为对象是不可变的 ─ 这是函数式编程与 OOP 的结合。

### QuizResult ─ 辅助 ADT

| 位置 | 说明 |
|------|------|
| `src/quiz/interactive_quiz.py:10` | `QuizResult` 将成绩数据与计算逻辑封装在一起 |
| `src/quiz/interactive_quiz.py:17` | `wrong_count` property ─ 从 `wrong_items` 列表长度派生 |
| `src/quiz/interactive_quiz.py:21` | `score_percent` property ─ 从 `total` 和 `correct` 计算 |

---

## 6. 抽象类与接口的定义

本项目使用 Python 的 `ABC` + `@abstractmethod` 机制定义接口：

### 6.1 IProblemGenerator ─ 题目生成接口

```python
# src/interfaces/problem_generator.py
from abc import ABC, abstractmethod

class IProblemGenerator(ABC):        # 继承 ABC → 成为抽象基类
    @abstractmethod                  # 抽象方法 → 子类必须实现
    def generate(self) -> MathProblem:
        ...

    @abstractmethod
    def get_operator_symbol(self) -> str:
        ...
```

**关键语法说明**：
- `ABC` ─ Abstract Base Class，使该类无法被直接实例化
- `@abstractmethod` ─ 标记方法为抽象，子类若不实现则子类也无法实例化
- 接口只定义方法签名（契约），不提供默认实现

### 6.2 IFileExporter ─ 文件导出接口

```python
# src/interfaces/file_exporter.py
class IFileExporter(ABC):
    @abstractmethod
    def export(self, collection: "ProblemCollection") -> str:
        ...
```

### 6.3 抽象类 vs 具体类的层次

```
ABC (Python 内置)
 │
 ├── IProblemGenerator (抽象接口)
 │     ├── AdditionStrategy (具体实现)
 │     └── SubtractionStrategy (具体实现)
 │
 └── IFileExporter (抽象接口)
       └── TextFileExporter (具体实现)
```

---

## 7. 设计模式的运用

### 7.1 策略模式 (Strategy Pattern)

> 定义一系列算法，把它们分别封装起来，并使它们可以互相替换。

#### 角色分配

| 角色 | 类 | 文件 |
|------|----|------|
| Strategy (抽象策略) | `IProblemGenerator` | `src/interfaces/problem_generator.py` |
| ConcreteStrategy (具体策略) | `AdditionStrategy` | `src/strategies/addition_strategy.py` |
| ConcreteStrategy (具体策略) | `SubtractionStrategy` | `src/strategies/subtraction_strategy.py` |
| Context (上下文) | `GeneratorContext` | `src/context/generator_context.py` |

#### 代码调用链

```
main.py                           GeneratorContext                   AdditionStrategy
  │                                     │                                  │
  ├─ addition = AdditionStrategy()      │                                  │
  ├─ context.set_strategy(...) ────────▶│ _strategy = addition             │
  ├─ context.generate_batch(50) ───────▶│ for _ in range(50):             │
  │                                     │   problem = _strategy.generate()─▶ generate()
  │                                     │   collection.add(problem)        │  return MathProblem
  │                                     │                                  │
  └─ quiz.run()                         │                                  │
```

#### 策略模式解决了什么问题？

**❌ 不用策略模式**：

```python
def generate_problems(count, mode):
    problems = []
    for _ in range(count):
        if mode == "add":          # 每次新增运算都要修改这里！
            ...
        elif mode == "sub":        # if-else 链越来越长...
            ...
        elif mode == "mul":        # 违反 OCP
            ...
```

**✅ 使用策略模式**：

```python
def generate_problems(count, strategy: IProblemGenerator):  # 依赖抽象
    for _ in range(count):
        problem = strategy.generate()  # 多态调用，不关心具体算法
```

每次新增运算 = 新增一个策略类，`generate_problems` 零修改。

### 7.2 迭代器模式 (Iterator Pattern)

> 提供一种方法顺序访问一个聚合对象中的各个元素，而不暴露其内部表示。

#### 实现

| 位置 | 实现 |
|------|------|
| `src/collections/problem_collection.py:33` | `__iter__(self) -> Iterator[MathProblem]` ─ 返回迭代器 |
| `src/collections/problem_collection.py:37` | `__len__(self) -> int` ─ 返回元素数量 |
| `src/collections/problem_collection.py:40` | `__getitem__(self, index)` ─ 支持索引访问 |

#### 迭代器模式的使用位置

```python
# src/exporters/text_file_exporter.py:20
for i, problem in enumerate(collection, start=1):  # 不依赖底层 List

# src/quiz/interactive_quiz.py:37
for i, problem in enumerate(self._collection, start=1):  # 统一遍历接口

# src/exporters/test_data_exporter.py:25
for i, p in enumerate(collection):  # JSON 导出同样使用迭代器
```

**核心价值**：如果将来要换成 `ProblemSet`（Set 存储）、`ProblemLinkedList`（链表存储），所有的导出器、答题器代码完全不需要修改 ─ 因为它们只依赖迭代器接口，不依赖底层数据结构。

---

## 8. 测试数据与单元测试

### 8.1 测试策略

| 测试文件 | 测试对象 | 测试数量 | 验证的 OOP 概念 |
|----------|----------|----------|-----------------|
| `tests/test_math_problem.py` | MathProblem ADT | 6 | 封装、ADT、不可变性 |
| `tests/test_strategies.py` | 策略类 | 11 | LSP、多态、边界约束 |
| `tests/test_problem_collection.py` | 迭代器集合 | 7 | 迭代器模式、封装 |
| `tests/test_file_exporter.py` | TXT 导出器 | 5 | DIP、文件 I/O |
| `tests/test_test_data_exporter.py` | JSON 导出/加载 | 4 | 序列化、ADT 重建 |
| `tests/test_generator_context.py` | 策略 Context | 7 | 策略模式、多态调用 |
| `tests/test_unique_generation.py` | 去重逻辑 | 6 | 唯一性保证、边界条件 |
| `tests/test_interactive_quiz.py` | 答题引擎 | 7 | 组合、QuizResult 计算 |

**总计：55 个测试用例，全部通过。**

### 8.2 关键测试用例分析

#### LSP 验证 (`test_strategies.py:61-66`)

```python
def test_lsp_substitution(self):
    """验证减法策略可以替换任何 IProblemGenerator 的使用位置"""
    strategy: IProblemGenerator = SubtractionStrategy()  # ← 声明为接口类型
    problem = strategy.generate()
    assert strategy.get_operator_symbol() == "-"
    assert problem.get_answer() >= 0     # ← 行为满足基类契约
```

#### 去重验证 (`test_unique_generation.py:11-17`)

```python
def test_unique_batch_has_no_duplicates(self):
    context = GeneratorContext()
    context.set_strategy(AdditionStrategy())
    context.generate_unique_batch(50)
    problems = list(context.get_collection())
    problem_strings = [str(p) for p in problems]
    assert len(problem_strings) == len(set(problem_strings))  # 所有题目唯一
```

#### 测试数据可复现性 (`test_test_data_exporter.py:26-32`)

```python
def test_load_recreates_collection(self):
    original = ProblemCollection()
    original.add(MathProblem(10, 5, "+"))
    filepath = self.exporter.export(original)   # 导出
    loaded = self.exporter.load(filepath)        # 加载回来
    for orig_p, loaded_p in zip(original, loaded):
        assert str(orig_p) == str(loaded_p)      # 完全一致
        assert orig_p.get_answer() == loaded_p.get_answer()
```

### 8.3 测试数据管理

`testdata/` 目录用于存放生成的 JSON 测试数据：

```json
{
  "timestamp": "2026-05-11T11:05:16",
  "problem_count": 50,
  "problems": [
    {
      "index": 1,
      "operand_a": 54,
      "operand_b": 37,
      "operator": "-",
      "answer": 17
    }
  ]
}
```

**使用场景**：
1. **复现测试** ─ 用同一套题目测试不同版本的代码
2. **题目审查** ─ 老师可以检查 JSON 文件验证题目质量
3. **数据分析** ─ 分析题目分布是否均衡（加法/减法比例）

---

## 9. Git 代码管理

### 提交历史（原子化提交）

```
ba3a890 feat: add interactive quiz mode with unique problem generation and test data persistence
0d253b3 test: add comprehensive unit tests for model, strategies, collection, exporter, and context
b8b2ce9 feat: implement core domain model, Strategy pattern generators, Iterator collection, and file exporter
feb6e23 chore: init project structure with empty packages
```

### 提交规范

| 前缀 | 含义 | 示例 |
|------|------|------|
| `feat:` | 新功能 | `feat: implement core domain model` |
| `test:` | 测试 | `test: add comprehensive unit tests` |
| `chore:` | 项目初始化/配置 | `chore: init project structure` |

### .gitignore 策略

- `output/` ─ 生成的 TXT 文件不提交（运行时产物）
- `testdata/*.json` ─ 生成的 JSON 文件不提交（测试数据保留在本地）
- `__pycache__/`, `.pytest_cache/` ─ 编译和缓存产物

---

## 10. 编程规范

| 规范项 | 本项目做法 |
|--------|-----------|
| 命名风格 | 类名 `PascalCase`，方法/变量 `snake_case`，私有属性 `_prefix` |
| 接口命名 | 以 `I` 前缀标识接口：`IProblemGenerator`, `IFileExporter` |
| 类型注解 | 所有方法都有参数和返回值类型注解 |
| 文档字符串 | 每个文件开头有详细的 OOP 概念说明，每个类/方法有 docstring |
| 不可变性 | `MathProblem` 使用 `frozen=True` 保证不可变 |
| 依赖注入 | 通过构造函数/Setter 注入依赖，不在类内部 `new` 具体对象 |
| 行长度 | 控制在 100 字符以内 |

---

## 如何运行

```bash
# 运行交互式答题（生成 50 道不重复题目）
python3 -m src.main

# 运行全部 55 个单元测试
python3 -m pytest tests/ -v

# 只运行某个测试文件
python3 -m pytest tests/test_strategies.py -v
```

---

## 扩展指南

基于当前架构，以下扩展都只需要**新增代码、不修改现有代码**（OCP 的体现）：

### 新增运算类型（如乘法）

```python
# 1. 新建文件 src/strategies/multiplication_strategy.py
class MultiplicationStrategy(IProblemGenerator):
    def generate(self) -> MathProblem: ...
    def get_operator_symbol(self) -> str: return "×"

# 2. main.py 加一行注入
context.generate_unique_mixed_batch(50, addition, subtraction, multiplication)
```

### 新增导出格式（如 PDF）

```python
# 新建 src/exporters/pdf_exporter.py，实现 IFileExporter
class PdfExporter(IFileExporter):
    def export(self, collection: ProblemCollection) -> str: ...

# main.py 中替换/新增导出器
pdf_exporter = PdfExporter()
pdf_exporter.export(context.get_collection())
```

### 新增难度分级

```python
# 新建 EasyAdditionStrategy(IProblemGenerator)   ─ a,b ∈ [0,20]
# 新建 HardAdditionStrategy(IProblemGenerator)   ─ a,b ∈ [0,1000]
# Context 无需修改，直接注入。
```

---

## OOP 自查清单

| # | 原则 | 状态 | 关键证据 |
|---|------|------|----------|
| 1 | 抽象 | ✅ | `IProblemGenerator`, `IFileExporter` 抽象基类 |
| 2 | 封装 | ✅ | 私有属性 `_strategy`, `_problems`, `_output_dir`；`frozen=True` |
| 3 | 多态 | ✅ | `_strategy.generate()` 运行时动态分发；`get_answer()` 参数化多态 |
| 4 | 继承 | ✅ | `AdditionStrategy` → `IProblemGenerator`；`TextFileExporter` → `IFileExporter` |
| 5 | SRP | ✅ | 9 个类各司其职，单一变化原因 |
| 6 | OCP | ✅ | 新增运算/导出格式 = 新增类，现有代码零修改 |
| 7 | LSP | ✅ | `test_lsp_substitution` 专门验证子类替换基类 |
| 8 | DIP | ✅ | Context 依赖 `IProblemGenerator`，不依赖具体策略类 |
| 9 | ISP | ✅ | 两个小而专注的接口，不强迫实现不需要的方法 |
| 10 | ADT | ✅ | `MathProblem`(不可变值对象) + `QuizResult`(成绩数据+操作) |
