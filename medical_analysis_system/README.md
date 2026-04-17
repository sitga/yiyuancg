# 医院患者就诊数据分析系统

一个用于医疗数据生成、清洗、统计分析和可视化的完整解决方案。本系统采用模块化架构设计，支持大数据量处理，符合工业级开发标准。

## 功能概述

- **数据生成**：模拟真实的医院患者就诊数据，包括患者信息、诊断、费用、住院天数等
- **数据清洗**：自动处理缺失值、异常值和逻辑错误
- **数据分析**：多维度统计分析（年龄分布、科室统计、治愈率、相关性等）
- **数据可视化**：生成专业的分析图表（年龄分布、费用箱线图、趋势图、雷达图）

## 环境依赖

```bash
pip install -r requirements.txt
```

主要依赖：
- Python >= 3.8
- pandas >= 1.5.0
- numpy >= 1.21.0
- matplotlib >= 3.5.0
- pyyaml >= 6.0

## 目录结构

```
medical_analysis_system/
├── config/                 # 配置文件
│   ├── __init__.py        # 配置管理类
│   └── settings.yaml      # 主配置文件
├── core/                   # 核心抽象类
│   ├── __init__.py
│   └── base_processor.py  # 处理器基类
├── modules/                # 业务实现模块
│   ├── __init__.py
│   ├── data_generator.py  # 数据生成器
│   ├── data_cleaner.py    # 数据清洗器
│   ├── data_analyzer.py   # 数据分析器
│   └── data_visualizer.py # 数据可视化器
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── logger.py          # 日志工具
│   ├── validators.py      # 数据校验
│   ├── exceptions.py      # 自定义异常
│   └── file_utils.py      # 文件操作
├── tests/                  # 单元测试目录（预留）
├── main.py                 # 程序入口
├── requirements.txt        # 依赖列表
└── README.md              # 项目说明
```

## 运行方式

### 基本用法

```bash
# 使用默认参数运行（生成20000条记录）
python main.py

# 指定记录数
python main.py --records 100000

# 指定随机种子
python main.py --seed 123

# 指定输出目录
python main.py --output ./my_output

# 保存原始数据
python main.py --save-raw

# 跳过可视化
python main.py --no-viz
```

### 作为模块使用

```python
from medical_analysis_system.modules import (
    DataGenerator,
    DataCleaner,
    DataAnalyzer,
    DataVisualizer
)

# 生成数据
generator = DataGenerator(n_records=20000, random_seed=42)
df = generator.run()

# 清洗数据
cleaner = DataCleaner(df)
clean_df = cleaner.run()

# 分析数据
analyzer = DataAnalyzer(clean_df)
results = analyzer.run()

# 可视化
visualizer = DataVisualizer(clean_df, results)
visualizer.run()
```

## 配置项说明

配置文件位于 `config/settings.yaml`，主要配置项包括：

### 数据生成配置
```yaml
data_generation:
  default_n_records: 20000    # 默认记录数
  random_seed: 42             # 随机种子
  date_range:                 # 日期范围
    start_date: "2023-04-01"
    end_date: "2024-03-31"
  anomaly_ratio: 0.02         # 异常数据比例
```

### 科室和疾病配置
```yaml
departments:
  list: [内科, 外科, 妇产科, ...]  # 科室列表
  probabilities: [0.18, 0.15, ...]  # 就诊概率

diseases:
  内科: [高血压, 糖尿病, ...]       # 各科室疾病
```

### 清洗阈值配置
```yaml
data_cleaning:
  age_min: 0                  # 年龄最小值
  age_max: 120                # 年龄最大值
```

### 可视化配置
```yaml
visualization:
  colors:                     # 图表颜色
    primary: "#2E86AB"
    secondary: "#A23B72"
  figure_size:                # 图表尺寸
    width: 20
    height: 16
  dpi: 150                    # 分辨率
```

## 重构的核心优化点

### 1. 架构与模块化

| 原代码 | 重构后 |
|--------|--------|
| 单一文件（664行） | 模块化目录结构（10+文件） |
| 类之间紧耦合 | 基于抽象基类的松耦合设计 |
| 硬编码配置 | YAML配置文件，支持热更新 |
| 无统一接口 | BaseProcessor定义统一接口 |

### 2. 性能优化

| 优化项 | 原实现 | 新实现 |
|--------|--------|--------|
| 数据生成 | 逐行循环 | 向量化批量生成 |
| 数据类型 | 默认类型 | int32/float32优化 |
| 大数据支持 | 内存占用高 | 分批处理支持 |
| 重复计算 | 多次遍历 | 缓存复用 |

### 3. 代码规范

- **PEP8规范**：变量命名（snake_case）、行长度、空行等
- **类型注解**：完整的参数和返回值类型标注
- **文档字符串**：所有类和方法都有详细docstring
- **模块文档**：每个模块都有职责说明

### 4. 工程化能力

| 能力 | 实现方式 |
|------|----------|
| 日志系统 | 标准logging模块，分级记录 |
| 异常处理 | 自定义业务异常类 |
| 参数校验 | validators模块，类型检查 |
| 文件操作 | 统一封装，异常处理 |

### 5. 可扩展性

- **新增处理器**：继承BaseProcessor即可
- **配置扩展**：修改YAML配置文件
- **日志定制**：通过配置调整日志行为
- **可视化定制**：继承DataVisualizer重写方法

### 6. 可测试性

- 单一职责的类设计
- 依赖注入支持
- 配置与代码分离
- 预留tests目录

## 输出文件

运行后会在output目录生成：

- `medical_data_cleaned.csv` - 清洗后的数据
- `medical_data_raw.csv` - 原始数据（使用--save-raw时）
- `medical_analysis_charts.png` - 分析图表
- `medical_analysis.log` - 运行日志

## 许可证

MIT License
