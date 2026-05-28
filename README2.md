# 口算练习软件 - 阶段4：数据处理软件构造

## 一、任务完成情况

在原有 object-orient 项目基础上，完成了阶段4的全部需求：

### 已实现的业务场景

| 场景 | 功能 | 对应模块 |
|------|------|----------|
| **生成端** | 批量产生加法/减法/加减混合练习题，支持去重和导出 | `ProblemGenerator` + `CsvStorage` |
| **录入与判题端** | 读入家长录入答案（逐题交互式 / 批量粘贴），自动判题打分，CSV持久化 | `Grader` + `MenuController` |
| **管理端** | 分析历史成绩，按学生统计；挑出错题生成"错题重练"集 | `StatisticsAnalyzer` + `ErrorReviewGenerator` |

---

## 二、检查要点详细实现

### 检查要点1：交互流程控制

**实现文件**: `src/cli/menu_controller.py` (第63-77行), `src/main.py` (第18-25行)

**具体实现方式**:

1. **菜单主循环** (`MenuController.run()`, `src/cli/menu_controller.py:63-77`): 使用 `while True` 无限循环 + 输入分发构成完整闭环。每次循环打印菜单、读取用户输入、通过字典查找对应处理方法、执行后返回是否退出标志。

2. **10项菜单完整覆盖** (`src/cli/menu_controller.py:48-59`): 生成习题集 → 导出CSV → 加载习题集 → 录入答案并判题 → 查看成绩 → 保存历史 → 统计分析 → 错题重练 → 显示习题集 → 退出系统。

3. **两种答案录入方式** (`src/cli/menu_controller.py:187-262`):
   - 逐题终端录入 (`_grade_interactive`, 第226-241行): for 循环遍历习题集中每道题，`input()` 读取答案，循环内 try/except ValueError 确保输入合法性
   - 批量粘贴录入 (`_grade_from_text`, 第243-262行): while 循环持续读取行直到 EOFError (Ctrl+D/Ctrl+Z)，收集所有行后交由 `Grader.parse_answers_text()` 解析

4. **状态管理** (`src/cli/menu_controller.py:43-44`): 控制器持有 `_current_book` (当前习题集) 和 `_current_record` (当前判题结果) 两个会话状态变量，各菜单方法读写这些状态实现流程串联。

5. **Composition Root** (`src/main.py:18-25`): `main()` 函数创建 `MenuController` 实例并调用 `run()`，所有依赖在控制器构造函数中创建，体现控制反转(IoC)。

6. **流程守卫**: 每个步骤执行前检查前置状态（如判题前检查习题集是否存在、导出前检查习题集非空），状态不满足时给出明确提示并返回主菜单。

---

### 检查要点2：CSV文件格式存储

**实现文件**: `src/storage/csv_storage.py` (全文), `src/interfaces/storage.py` (接口定义), `src/models/history_record.py` (第34-41行, 第43-62行)

**具体实现方式**:

1. **IStorage 抽象接口** (`src/interfaces/storage.py:18-60`): 定义4个抽象方法 — `save_exercise_book()`, `load_exercise_book()`, `save_history_record()`, `load_history_records()`。上层代码依赖此抽象接口而非具体CSV实现，体现依赖倒转原则(DIP)和开闭原则(OCP)。

2. **习题集CSV格式** (`src/storage/csv_storage.py:53-83`):
   - 表头: `operand_a, operator, operand_b` (第34行)
   - 写入 (`save_exercise_book`, 第53-83行): 使用标准库 `csv.writer`，先写表头，再逐行写入每道Formula的三个字段
   - 读取 (`load_exercise_book`, 第85-121行): 使用 `csv.DictReader`，先校验表头非空，按字典键读取每行，调用 `Formula.from_csv_row()` 构造Formula对象，捕获 KeyError/ValueError 处理格式损坏行

3. **历史记录CSV格式** (`src/storage/csv_storage.py:134-174`):
   - 元数据行: `#, student, <姓名>, exercise, <习题名>, timestamp, <时间>, score, <得分>` (第154-159行)
   - 表头: `index, operand_a, operator, operand_b, correct_answer, student_answer, is_correct` (第35-38行)
   - is_correct列: 使用 "✓" / "✗" 标记对错 (第169行)

4. **AnswerEntry的CSV序列化** (`src/models/history_record.py:34-41, 43-62`):
   - `to_csv_row()` (第34-41行): 将单条答题记录格式化为CSV行字符串
   - `from_csv_row()` (第43-62行): 从CSV行字典构造AnswerEntry，`is_correct` 通过 `== "✓"` 还原为布尔值

5. **文件命名规范**: 习题集文件 → `{题型}_{时间戳}.csv`，历史记录 → `{学生名}_{时间戳}.csv`，时间戳格式为 `%Y%m%d_%H%M%S`

6. **目录结构**: 习题集存储在 `data/exercise_books/`，历史记录存储在 `data/history_records/`，构造时自动创建 (`_ensure_dirs()`, 第46-49行)

---

### 检查要点3：防御性编程与异常处理

**实现文件**: 全模块均有涉及，核心集中在以下位置

**具体实现方式**:

1. **CsvStorage 层** (`src/storage/csv_storage.py`):
   - **空数据校验** (第60-61行, 第140-141行): `save_exercise_book()` 和 `save_history_record()` 在写入前检查数据非空，抛出 `ValueError`
   - **文件存在性检查** (第91-93行): `load_exercise_book()` 使用 `os.path.isfile()` 检查文件存在，不存在抛出 `FileNotFoundError`
   - **CSV表头校验** (第104-105行): 读取CSV后检查 `fieldnames is None`
   - **行级错误处理** (第106-117行): 遍历CSV行时捕获 `KeyError`(列缺失) 和 `ValueError`(格式错误)，抛出带行号的明确异常信息
   - **损坏文件跳过** (第188-194行): `load_history_records()` 遍历文件时捕获异常并跳过损坏文件，继续处理其他文件，而非直接崩溃
   - **IO异常包装** (第80-81行, 第118-119行, 第171-172行): 底层 `OSError` 被捕获后重新包装为 `IOError` 并附加文件路径信息
   - **目录自动创建** (第46-49行): `_ensure_dirs()` 使用 `os.makedirs(exist_ok=True)` 确保数据目录存在

2. **MenuController 层** (`src/cli/menu_controller.py`):
   - **用户输入验证** (第119-124行, 第168-176行, 第230-237行): 所有 `input()` 返回值都经过 try/except 捕获 `ValueError`，非法输入给出中文提示并使用默认值或允许重试
   - **菜单选项校验** (第70-76行): 输入不在字典键中时打印提示而非崩溃
   - **题型选择校验** (第113-115行): 题型选择不在合法范围内时返回主菜单
   - **业务异常捕获** (第138-139行, 第151-152行, 第181-182行, 第209-211行等): 各操作方法用 try/except 包裹业务调用，捕获 `ValueError`, `RuntimeError`, `IOError`, `FileNotFoundError` 并打印用户友好的错误信息

3. **Formula 层** (`src/models/formula.py`):
   - **正则解析失败** (第75-79行): `from_string()` 解析失败抛出带格式提示的 `ValueError`
   - **CSV行非数字** (第96-99行): `from_csv_row()` 捕获 `ValueError` 并重新抛出带字段名的明确异常

4. **Grader 层** (`src/services/grader.py`):
   - **答案数量不匹配** (第137-140行): `parse_answers_text()` 在 `expected_count` 参数非None时校验解析出的答案数量
   - **非法行异常** (第133-135行): 无法从行中提取数字时抛出 `ValueError`
   - **CSV解析异常** (第162-163行): `parse_answers_csv()` 无法将部分解析为整数时抛出异常

5. **ProblemGenerator 层** (`src/services/problem_generator.py`):
   - **生成超限保护** (第98-102行, 第125-129行): `MAX_GENERATION_ATTEMPTS = 5000` 防止无限循环，超出时抛出 `RuntimeError`
   - **非法题型断言** (第67-68行): 使用 assert 在开发期捕获非法题型

6. **ErrorReview 层** (`src/services/error_review.py`):
   - **空记录处理** (第61-62行): 传入空列表时抛出 `ValueError`
   - **学生不存在** (第68-69行): 筛选后无匹配记录时抛出 `ValueError`
   - **无记录返回None** (第107-112行): `generate_from_weakest()` 在无记录时返回 `None` 而非崩溃

---

### 检查要点4：字符串与正则表达式

**实现文件**: `src/models/formula.py` (第15-17行, 第67-84行), `src/services/grader.py` (第24-27行, 第101-141行)

**具体实现方式**:

1. **算式解析正则** (`src/models/formula.py:15-17`):
   ```python
   _FORMULA_PATTERN = re.compile(
       r"^\s*(?P<a>\d{1,3})\s*(?P<op>[+\-])\s*(?P<b>\d{1,3})\s*$"
   )
   ```
   - 使用**预编译正则** (`re.compile`) 提高性能，避免每次调用重复编译
   - 使用**命名捕获组** `(?P<a>...)`, `(?P<op>...)`, `(?P<b>...)` 提取操作数和运算符
   - 模式说明: `\d{1,3}` 匹配1-3位数字，`[+\-]` 匹配加号或减号，`\s*` 容忍任意空白

2. **Formula.from_string()** (`src/models/formula.py:66-84`):
   - 调用 `_FORMULA_PATTERN.match()` 进行匹配
   - 通过 `match.group("a")`, `match.group("b")`, `match.group("op")` 提取命名组
   - 匹配失败时抛出带格式示例的 `ValueError`

3. **答案文本解析正则** (`src/services/grader.py:24-27`):
   ```python
   _NUMBER_EXTRACT_PATTERN = re.compile(r"-?\d+")
   _PURE_NUMBER_PATTERN = re.compile(r"^\s*(-?\d+)\s*$")
   ```
   - `_NUMBER_EXTRACT_PATTERN`: 提取行中所有整数（含负数），用于从复杂格式中抓取答案数字
   - `_PURE_NUMBER_PATTERN`: 匹配整行就是纯数字的情况，作为快速路径

4. **Grader.parse_answers_text()** (`src/services/grader.py:101-141`):
   - **逐行解析策略**: 先尝试整行匹配纯数字 (`_PURE_NUMBER_PATTERN.match`)，成功后直接转换
   - **回退匹配**: 纯数字不匹配时，用 `_NUMBER_EXTRACT_PATTERN.findall()` 提取所有数字，取最后一个 (`numbers[-1]`) 作为答案
   - **支持格式**: "56"(纯数字)、"12. 56"(题号前缀)、"第12题: 56"(中文格式)、"12, 56"(逗号分隔)、"2.50"(编号点号)
   - **空行跳过**: `if not line: continue`

5. **CSV答案解析** (`src/services/grader.py:145-164`):
   ```python
   cleaned = re.sub(r'[\s"\']+', '', text)
   ```
   - 使用正则清理空白和引号，然后按逗号分隔解析

6. **测试覆盖** (`tests/test_formula.py:81-133`, `tests/test_grader.py:103-160`):
   - Formula解析测试: 标准加法、标准减法、多余空格、非法格式、空字符串、乘法运算符
   - 答案解析测试: 纯数字、题号前缀、中文格式、混合格式、空行、数量不匹配、非法行、CSV格式、带引号CSV、非法CSV

---

### 检查要点5：数据建模与数据结构

**实现文件**: `src/models/formula.py` (全文), `src/models/exercise_book.py` (全文), `src/models/history_record.py` (全文), `src/services/statistics_analyzer.py` (第17-48行)

**具体实现方式**:

1. **Formula - 不可变值对象** (`src/models/formula.py:20-113`):
   - **ADT设计**: 使用 `@dataclass(frozen=True)` 装饰器确保不可变性，创建后字段不可修改
   - **三个字段**: `operand_a: int`, `operand_b: int`, `operator: str`
   - **封装方法**: `get_answer()` 计算正确答案，`__str__()` 格式化输出，隐藏内部表示
   - **工厂方法**: `from_string()` 从字符串解析、`from_csv_row()` 从CSV行构造
   - **序列化**: `to_csv_row()` 导出CSV行字符串

2. **ExerciseBook - 习题集集合** (`src/models/exercise_book.py:20-75`):
   - **内部数据结构**: `self._formulas: List[Formula]` — 使用Python内置List存储Formula对象
   - **迭代器协议**: `__iter__()` 返回 `iter(self._formulas)`，使对象可被 `for...in` 遍历
   - **长度协议**: `__len__()` 返回列表长度，支持 `len(book)` 语法
   - **索引协议**: `__getitem__()` 支持 `book[i]` 按索引访问
   - **防御性拷贝**: `get_formulas()` 返回 `list(self._formulas)` 副本防止外部修改内部状态
   - **元数据**: `name`, `problem_type`, `created_at` 描述习题集属性
   - **统计方法**: `count_by_operator()` 使用 `dict` 聚合各运算符题目数量

3. **HistoryRecord - 历史记录** (`src/models/history_record.py:65-137`):
   - **内部数据结构**: `self._entries: List[AnswerEntry]` — 使用List管理答题明细
   - **计算属性**: `correct_count` (使用 `sum()` 生成器表达式), `wrong_count` (推导计算), `score_percent` (百分比计算)
   - **过滤属性**: `wrong_entries` (列表推导式过滤), `wrong_formulas` (提取错题算式)
   - **摘要方法**: `get_summary()` 返回 `dict` 格式的成绩摘要

4. **AnswerEntry - 答题明细** (`src/models/history_record.py:20-62`):
   - **数据类**: `@dataclass` 装饰的DTO对象，包含 `index`, `formula`, `correct_answer`, `student_answer`, `is_correct`
   - **CSV序列化**: `to_csv_row()` 和 `from_csv_row()` 方法

5. **StudentStats - 学生统计** (`src/services/statistics_analyzer.py:17-47`):
   - **数据结构组合**: 使用 `List[float]` 存储历次得分、`List[AnswerEntry]` 存储所有错题
   - **计算属性**: `avg_score` (sum/len), `max_score` (max), `min_score` (min), `total_wrong` (len)
   - **聚合方法**: `add_record()` 将新记录的数据追加到现有列表中

6. **StatisticsAnalyzer中的数据结构** (`src/services/statistics_analyzer.py:50-128`):
   - **字典分组**: `Dict[str, StudentStats]` — 以学生姓名为键的Map结构
   - **defaultdict聚合** (第108行): `defaultdict(int)` 按运算符统计错题数
   - **趋势排序**: `sorted(records, key=lambda r: r.timestamp)` 按时间排序

7. **ErrorReviewGenerator中的数据结构** (`src/services/error_review.py:72-83`):
   - **Set去重**: `seen: set` 使用Python集合去除重复错题（以字符串形式作为键）
   - **多层遍历**: 嵌套for循环遍历records → wrong_formulas进行合并和去重

8. **ProblemGenerator中的数据结构** (`src/services/problem_generator.py:94-108`):
   - **Set去重**: `seen = set()` 使用集合存储已生成题目的字符串表示
   - **循环控制**: while循环 + attempts计数器确保在合理次数内完成唯一性生成

---

### 检查要点6：表驱动编程

**实现文件**: `src/services/problem_generator.py` (第22-25行, 第28-33行), `src/cli/menu_controller.py` (第48-59行, 第92-95行, 第102-106行)

**具体实现方式**:

1. **策略工厂映射表** (`src/services/problem_generator.py:22-25`):
   ```python
   _STRATEGY_FACTORY: Dict[str, Callable[[], IProblemGenerator]] = {
       "addition":     AdditionStrategy,
       "subtraction":  SubtractionStrategy,
   }
   ```
   - 题型名称字符串 → 策略类的字典映射
   - 替代 `if type == "addition": ... elif type == "subtraction": ...` 的条件分支
   - 使用时: `strategy = _STRATEGY_FACTORY[problem_type]()` (第78行)
   - 扩展: 新增题型只需在字典中加一行，无需修改 `generate_exercise_book()` 等核心方法

2. **题型标签映射表** (`src/services/problem_generator.py:28-33`):
   ```python
   _TYPE_LABELS: Dict[str, str] = {
       "addition":     "加法练习题",
       "subtraction":  "减法练习题",
       "mixed":        "加减混合练习题",
   }
   ```
   - 题型名称 → 中文描述的字典映射
   - `get_type_label()` 直接从映射表查找 (第150-152行)

3. **菜单操作映射表** (`src/cli/menu_controller.py:48-59`):
   ```python
   self._MENU_ACTIONS: Dict[str, Tuple[str, Callable, str]] = {
       "1": ("生成习题集", self._do_generate, "..."),
       "2": ("导出习题集", self._do_export, "..."),
       # ... 共10项
   }
   ```
   - 菜单键 → (标签, 处理方法, 说明) 的三元组映射
   - **菜单分发** (第70-71行): `_, handler, _ = self._MENU_ACTIONS[choice]` — 一次字典查找完成分发，消除if/elif链
   - **动态菜单渲染** (第92-95行): 遍历 `_MENU_ACTIONS` 字典项生成菜单文本，新增菜单项自动出现在界面上
   - 扩展: 新增功能只需在字典中添加一项，`run()` 和 `_print_menu()` 无需修改

4. **题型选择子菜单** (`src/cli/menu_controller.py:102-117`):
   ```python
   type_menu = {
       "1": ("addition", "加法 (a + b ≤ 100)"),
       "2": ("subtraction", "减法 (a - b ≥ 0)"),
       "3": ("mixed", "加减混合"),
   }
   ```
   - 生成习题集时的题型选择同样使用表驱动，动态渲染选项并使用 `type_menu[type_choice]` 查找

5. **设计优势**: 所有映射表都是平面字典结构，新增一项不会影响其他项；键值查找 O(1) 时间复杂度；数据与逻辑分离，映射表是数据，处理方法是逻辑。

---

### 检查要点7：契约式编程

**实现文件**: `src/models/formula.py` (第35-52行), `src/services/grader.py` (第60-94行), `src/services/problem_generator.py` (第65-86行), `src/services/statistics_analyzer.py` (第72-79行), `src/services/error_review.py` (第36-49行, 第86-95行), `src/strategies/addition_strategy.py` (第17-18行), `src/strategies/subtraction_strategy.py` (第17-18行)

**具体实现方式**:

1. **Formula 构造契约** (`src/models/formula.py:35-52`):
   - **前置条件 (Require)** — 在 `__post_init__()` 中通过 assert 检查:
     - `operand_a ∈ [0, 100]` — 操作数a范围 (第38-39行)
     - `operand_b ∈ [0, 100]` — 操作数b范围 (第40-41行)
     - `operator ∈ {"+", "-"}` — 运算符合法性 (第43-44行)
   - **后置条件 (Ensure)** — 同样在 `__post_init__()` 中检查:
     - 加法: `a + b ≤ 100` (第47-49行)
     - 减法: `a - b ≥ 0` (第50-52行)
   - 所有断言消息使用 `Require:` / `Ensure:` 前缀区分前置/后置条件
   - **触发时机**: `@dataclass(frozen=True)` 使 `__post_init__()` 在每次构造后自动执行

2. **Grader.grade() 判题契约** (`src/services/grader.py:62-94`):
   - **前置条件** (第62-65行):
     - `assert not book.is_empty()` — 习题集非空
     - `assert len(student_answers) == len(book)` — 答案数量与题目数量一致
   - **后置条件** (第84-94行):
     - `assert record.total_count == len(book)` — 记录数等于题目数
     - 逐条验证 `entry.is_correct == (student_answer == expected)` — 判题结果与答案实际对比一致
   - 断言失败时附带详细上下文信息（如实际数量 vs 期望数量）

3. **ProblemGenerator.generate_exercise_book() 生成契约** (`src/services/problem_generator.py:65-86`):
   - **前置条件** (第66-68行):
     - `assert count > 0` — 生成数量必须为正
     - `assert problem_type in _VALID_TYPES` — 题型必须是合法值
   - **后置条件** (第82-86行):
     - `assert len(book) == count` — 实际生成数量等于期望数量
     - `for f in book: assert f.is_valid()` — 逐题验证合法性

4. **StatisticsAnalyzer.analyze() 分析契约** (`src/services/statistics_analyzer.py:72-79`):
   - **后置条件**: 每个学生的 `total_exercises` (练习次数) 等于原始记录中该学生的记录数
   - 遍历每个学生的统计，通过列表推导筛选该学生的记录并比对数量

5. **ErrorReviewGenerator 错题重练契约** (`src/services/error_review.py:36-49, 86-95`):
   - `generate_from_record()` 前置: `assert record.total_count > 0` (第36行)
   - `generate_from_record()` 后置: `assert len(book) == record.wrong_count` (第46行) — 错题集数量=原始错题数
   - `generate_from_records()` 后置 (第86-95行): 双重遍历原始记录，逐题验证错题集中的每道题在原始数据中确实是答错的

6. **策略层契约** (`src/strategies/addition_strategy.py:16-18`, `src/strategies/subtraction_strategy.py:16-17`):
   - 加法策略: 通过 `b = random.randint(0, 100 - a)` 在生成阶段确保 a + b ≤ 100
   - 减法策略: 通过 `b = random.randint(0, a)` 在生成阶段确保 a - b ≥ 0
   - Formula 构造函数的 `__post_init__` 作为第二道防线再次校验

7. **测试覆盖契约边界** (`tests/test_formula.py:43-66`, `tests/test_grader.py:62-75`, `tests/test_problem_generator.py:58-66`):
   - 前置条件违反测试: 使用 `pytest.raises(AssertionError, match="...")` 验证断言正确触发
   - 后置条件满足测试: 正常调用后验证返回值符合后置条件

---

## 三、项目目录结构

```
object-orient/
├── src/
│   ├── models/                          # [检查要点5] 数据模型层
│   │   ├── formula.py                   # Formula ADT：不可变算式值对象
│   │   ├── exercise_book.py             # ExerciseBook：习题集集合
│   │   └── history_record.py            # HistoryRecord + AnswerEntry：历史记录
│   ├── interfaces/                      # [OCP/DIP] 抽象接口层
│   │   ├── problem_generator.py         # IProblemGenerator：题目生成策略接口
│   │   ├── file_exporter.py             # IFileExporter：文件导出接口（保持兼容）
│   │   └── storage.py                   # IStorage：数据存储抽象接口
│   ├── strategies/                      # 策略模式实现
│   │   ├── addition_strategy.py         # 加法策略 [检查要点7：契约]
│   │   └── subtraction_strategy.py      # 减法策略 [检查要点7：契约]
│   ├── services/                        # [业务逻辑层]
│   │   ├── problem_generator.py         # 题目生成服务 [检查要点6：表驱动]
│   │   ├── grader.py                    # 判题器 [检查要点4,7]
│   │   ├── statistics_analyzer.py       # 成绩统计分析
│   │   └── error_review.py              # 错题重练生成
│   ├── storage/                         # [数据访问层]
│   │   └── csv_storage.py              # CSV存储实现 [检查要点2,3]
│   ├── cli/                             # [交互层/控制流]
│   │   └── menu_controller.py           # 菜单控制器 [检查要点1,6]
│   └── main.py                          # Composition Root 组合根
├── tests/
│   ├── test_formula.py                  # Formula 构造/解析/正则/契约测试
│   ├── test_grader.py                   # 判题逻辑 + 答案解析测试
│   ├── test_csv_storage.py              # CSV 读写往返测试
│   ├── test_problem_generator.py        # 表驱动 + 契约测试
│   ├── test_statistics.py               # 统计分析 + 错题重练测试
│   ├── test_unique_generation.py        # 去重逻辑测试
│   ├── test_strategies.py              # 策略/LSP 测试
│   ├── test_math_problem.py            # (原有) MathProblem ADT 测试
│   ├── test_problem_collection.py      # (原有) 集合测试
│   ├── test_file_exporter.py           # (原有) 文件导出测试
│   ├── test_test_data_exporter.py      # (原有) JSON 导出测试
│   ├── test_generator_context.py       # (原有) Context 测试
│   └── test_interactive_quiz.py        # (原有) 交互答题测试
├── data/                               # CSV 数据目录
│   ├── exercise_books/                 # 习题集 CSV 文件
│   └── history_records/                # 历史成绩 CSV 文件
├── output/                             # TXT 导出目录
├── testdata/                           # JSON 测试数据目录
└── README.md                           # 原有 OOP 设计文档
```

---

## 四、架构分层

```
┌──────────────────────────────────────────┐
│         交互层 / 控制流 (CLI)              │
│  src/cli/menu_controller.py              │
│  src/quiz/interactive_quiz.py            │
├──────────────────────────────────────────┤
│         业务逻辑层 (Services)              │
│  ProblemGenerator / Grader               │
│  StatisticsAnalyzer / ErrorReviewGenerator│
├──────────────────────────────────────────┤
│         数据访问层 (Storage)              │
│  interfaces/storage.py  ← IStorage (ABC) │
│  storage/csv_storage.py ← CsvStorage     │
│  (未来: storage/sql_storage.py)          │
├──────────────────────────────────────────┤
│         领域模型层 (Models)               │
│  Formula / ExerciseBook / HistoryRecord   │
│  MathProblem / ProblemCollection         │
└──────────────────────────────────────────┘
```

---

## 五、如何运行

```bash
# 运行交互式菜单（完整闭环）
python3 -m src.main

# 运行全部单元测试
python3 -m pytest tests/ -v

# 只运行阶段4新增的测试
python3 -m pytest tests/test_formula.py tests/test_grader.py \
    tests/test_csv_storage.py tests/test_problem_generator.py \
    tests/test_statistics.py -v
```

---

## 六、检查要点快速索引

| # | 检查要点 | 核心文件 | 核心技术 |
|---|----------|----------|----------|
| 1 | 交互流程控制 | `src/cli/menu_controller.py:63-77` | while循环 + 状态管理 + 输入分发 |
| 2 | CSV文件格式存储 | `src/storage/csv_storage.py` | csv模块 + DictReader/Writer + 元数据行 |
| 3 | 防御性编程与异常处理 | 全模块 | try/except + assert + 边界检查 + 跳过损坏 |
| 4 | 字符串与正则表达式 | `src/models/formula.py:15-17`, `src/services/grader.py:24-27` | re.compile + 命名捕获组 + findall |
| 5 | 数据建模与数据结构 | `src/models/` 全部 | dataclass + List/Dict/Set + 迭代器协议 |
| 6 | 表驱动编程 | `src/services/problem_generator.py:22-25`, `src/cli/menu_controller.py:48-59` | Dict映射替代if/elif + 动态菜单渲染 |
| 7 | 契约式编程 | `src/models/formula.py:35-52`, `src/services/grader.py:62-94` | __post_init__ + assert Require/Ensure |
