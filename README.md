# 医院患者就诊数据分析系统

## 项目功能概述

本系统是一个完整的医院患者就诊数据分析平台，提供以下核心功能：

- **数据生成**：模拟生成患者就诊数据，包括患者ID、年龄、性别、科室、疾病诊断、治疗费用、住院天数、治愈状态、就诊日期等字段
- **数据清洗**：自动处理缺失值、异常值和逻辑错误，确保数据质量
- **统计分析**：多维度统计分析，包括年龄分布、性别占比、科室统计、疾病治愈率、费用相关性、月度趋势等
- **数据可视化**：生成专业的可视化图表，包括年龄分布直方图、科室费用箱线图、月度趋势折线图、疾病多维对比雷达图

## 环境依赖

### Python版本
- Python >= 3.8

### 依赖库
```
pandas>=1.5.0
numpy>=1.21.0
matplotlib>=3.5.0
pyyaml>=6.0
```

### 安装依赖
```bash
pip install -r requirements.txt
```

## 目录结构说明

```
yiyuancg/
├── config/                     # 配置文件目录
│   └── settings.yaml           # 主配置文件（科室、疾病、参数等）
├── core/                       # 核心业务基类
│   ├── __init__.py
│   └── base.py                 # 抽象基类BaseProcessor
├── modules/                    # 具体业务实现
│   ├── __init__.py
│   ├── data_generator.py       # 数据生成模块
│   ├── data_cleaner.py         # 数据清洗模块
│   ├── data_analyzer.py        # 数据分析模块
│   └── data_visualizer.py      # 数据可视化模块
├── utils/                      # 通用工具函数
│   ├── __init__.py
│   ├── exceptions.py           # 自定义异常类
│   ├── logger.py               # 日志工具
│   ├── validators.py           # 参数校验工具
│   └── file_utils.py           # 文件操作工具
├── tests/                      # 单元测试目录
│   └── __init__.py
├── logs/                       # 日志输出目录（运行时创建）
├── main.py                     # 程序入口
├── requirements.txt            # 依赖清单
└── README.md                   # 说明文档
```

## 运行方式

### 基本运行
```bash
python main.py
```

### 命令行参数
```bash
# 指定生成记录数
python main.py --records 50000

# 指定随机种子
python main.py --seed 123

# 指定配置文件
python main.py --config config/settings.yaml

# 不显示图表窗口
python main.py --no-show

# 指定输出文件路径
python main.py --output my_data.csv
```

### 运行结果
运行完成后将生成以下文件：
- `medical_data_cleaned.csv`：清洗后的数据文件
- `medical_analysis_charts.png`：可视化图表
- `logs/medical_analysis.log`：运行日志

## 配置项说明

配置文件位于 `config/settings.yaml`，主要配置项包括：

### 数据生成配置
```yaml
data_generation:
  n_records: 20000          # 生成记录数
  random_seed: 42           # 随机种子
  start_date: "2023-04-01"  # 数据起始日期
  end_date: "2024-03-31"    # 数据结束日期
  anomaly_rate: 0.02        # 异常数据比例
```

### 科室配置
```yaml
departments:
  list: ["内科", "外科", "妇产科", ...]  # 科室列表
  probabilities:                          # 各科室就诊概率
    "内科": 0.18
    "外科": 0.15
    ...
```

### 疾病字典
```yaml
diseases:
  "内科": ["高血压", "糖尿病", "肺炎", ...]
  "外科": ["阑尾炎", "胆囊炎", "骨折", ...]
  ...
```

### 数据清洗阈值
```yaml
data_cleaning:
  outliers:
    max_hospital_days: 365      # 最大住院天数
    min_treatment_cost: 100     # 最小治疗费用
    max_treatment_cost: 500000  # 最大治疗费用
    min_age: 0                  # 最小年龄
    max_age: 120                # 最大年龄
```

### 可视化配置
```yaml
visualization:
  colors:
    primary: "#2E86AB"    # 主色调
    secondary: "#A23B72"  # 次色调
  figure:
    width: 20             # 图表宽度
    height: 16            # 图表高度
    dpi: 150              # 分辨率
```

## 重构核心优化点

### 1. 架构与模块化
| 优化项 | 原代码 | 重构后 |
|--------|--------|--------|
| 文件结构 | 单一文件 | 多模块目录结构 |
| 类设计 | 独立类，无继承关系 | 抽象基类 + 具体实现 |
| 配置管理 | 硬编码在代码中 | YAML配置文件，支持热更新 |
| 接口规范 | 无统一接口 | BaseProcessor定义统一接口 |

### 2. 代码规范
- 严格遵循PEP8编码规范
- 所有类、函数添加完善的docstring文档
- 使用类型注解（typing模块）
- 变量/函数使用小写下划线命名，类名使用大驼峰命名

### 3. 性能优化
| 优化项 | 原代码 | 重构后 |
|--------|--------|--------|
| 数据生成 | 逐行循环生成 | 向量化批量生成 |
| 数据类型 | 默认类型 | 优化为int32/float64减少内存 |
| 重复计算 | 多次计算相同统计量 | 复用分析结果 |

### 4. 工程化能力
- **异常处理**：自定义异常类，完善的try-except捕获
- **日志系统**：标准logging模块，支持控制台+文件输出
- **参数校验**：所有核心函数添加参数校验
- **命令行支持**：支持命令行参数配置

### 5. 可扩展性
- 新增科室/疾病只需修改配置文件
- 新增分析维度只需继承BaseProcessor
- 支持自定义清洗规则和可视化样式

## 扩展开发指南

### 添加新的分析维度
1. 在 `modules/` 目录下创建新模块
2. 继承 `core.base.BaseProcessor` 基类
3. 实现 `run()` 和 `validate()` 方法
4. 在 `main.py` 中调用新模块

### 修改业务规则
1. 编辑 `config/settings.yaml` 配置文件
2. 修改对应的参数值（如科室概率、疾病治愈率等）
3. 重新运行程序即可生效

### 添加新的可视化图表
1. 在 `MedicalDataVisualizer` 类中添加新的绘图方法
2. 在 `_create_figure()` 方法中调用新方法
3. 调整图表布局参数

## 许可证

MIT License
