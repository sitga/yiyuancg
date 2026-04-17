"""
医院患者就诊数据分析系统

一个用于医疗数据生成、清洗、分析和可视化的完整解决方案。

主要模块:
    - config: 配置管理
    - core: 核心抽象类
    - modules: 业务实现模块
    - utils: 工具函数

示例用法:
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
"""

__version__ = '2.0.0'
__author__ = 'Medical Analysis Team'

from medical_analysis_system.modules import (
    DataGenerator,
    DataCleaner,
    DataAnalyzer,
    DataVisualizer
)

__all__ = [
    'DataGenerator',
    'DataCleaner',
    'DataAnalyzer',
    'DataVisualizer',
]
