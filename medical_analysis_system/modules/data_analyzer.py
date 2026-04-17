"""
数据分析模块

负责执行医疗数据的统计分析，包括年龄分布、科室统计、治愈率等。
"""

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from medical_analysis_system.core.base_processor import BaseDataProcessor
from medical_analysis_system.config import get_config
from medical_analysis_system.utils.exceptions import DataAnalyzeError


class DataAnalyzer(BaseDataProcessor):
    """
    医疗数据分析器

    对清洗后的医疗数据进行多维度统计分析，生成分析报告。

    Attributes:
        df: 要分析的DataFrame
        analysis_results: 分析结果字典
    """

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据分析器

        Args:
            df: 要分析的DataFrame
            config: 分析配置参数
        """
        super().__init__("数据分析", config)
        self.df = df
        self.analysis_results: Dict[str, Any] = {}

    def run(self, data: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
        """
        执行统计分析流程

        Args:
            data: 要分析的DataFrame，如已在初始化时提供则可为None

        Returns:
            分析结果字典

        Raises:
            DataAnalyzeError: 分析失败时抛出
        """
        if data is not None:
            self.df = data

        if self.df is None:
            raise DataAnalyzeError("未提供要分析的数据")

        if not self.validate(self.df):
            raise DataAnalyzeError("输入数据验证失败")

        self.log_start()

        try:
            # 1. 患者年龄分布
            self._analyze_age_distribution()

            # 2. 性别占比
            self._analyze_gender_ratio()

            # 3. 科室统计
            self._analyze_departments()

            # 4. 疾病治愈率
            self._analyze_cure_rates()

            # 5. 费用与住院天数相关性
            self._analyze_correlation()

            # 6. 月度趋势
            self._analyze_monthly_trends()

            self.log_end("统计分析完成")
            return self.analysis_results

        except Exception as e:
            error_msg = f"数据分析失败: {e}"
            self.logger.error(error_msg)
            raise DataAnalyzeError(error_msg)

    def _analyze_age_distribution(self) -> None:
        """分析年龄分布"""
        age_stats = {
            '平均年龄': round(self.df['年龄'].mean(), 2),
            '中位年龄': int(self.df['年龄'].median()),
            '年龄标准差': round(self.df['年龄'].std(), 2),
            '最小年龄': int(self.df['年龄'].min()),
            '最大年龄': int(self.df['年龄'].max())
        }
        self.analysis_results['年龄分布'] = age_stats

        # 年龄段分布
        age_groups_config = get_config('age_groups', {})
        bins = age_groups_config.get('bins', [0, 18, 35, 50, 65, 100])
        labels = age_groups_config.get(
            'labels',
            ['0-17岁', '18-34岁', '35-49岁', '50-64岁', '65岁以上']
        )

        # 使用cut进行分组
        self.df['年龄段'] = pd.cut(
            self.df['年龄'],
            bins=bins,
            labels=labels,
            right=False
        )
        age_group_dist = self.df['年龄段'].value_counts().sort_index()
        self.analysis_results['年龄段分布'] = {
            str(k): int(v) for k, v in age_group_dist.to_dict().items()
        }

    def _analyze_gender_ratio(self) -> None:
        """分析性别占比"""
        gender_counts = self.df['性别'].value_counts()
        total = len(self.df)
        gender_ratio = {
            gender: {
                '人数': int(count),
                '占比(%)': round(count / total * 100, 2)
            }
            for gender, count in gender_counts.items()
        }
        self.analysis_results['性别占比'] = gender_ratio

    def _analyze_departments(self) -> None:
        """分析科室统计"""
        dept_stats = self.df.groupby('就诊科室').agg({
            '患者ID': 'count',
            '治疗费用': ['mean', 'median', 'std'],
            '住院天数': 'mean'
        }).round(2)

        dept_stats.columns = [
            '就诊量', '平均费用', '费用中位数', '费用标准差', '平均住院天数'
        ]
        dept_stats = dept_stats.sort_values('就诊量', ascending=False)

        # 转换为可序列化的字典
        dept_dict = {}
        for dept, row in dept_stats.iterrows():
            dept_dict[dept] = {
                '就诊量': int(row['就诊量']),
                '平均费用': float(row['平均费用']),
                '费用中位数': float(row['费用中位数']),
                '费用标准差': float(row['费用标准差']),
                '平均住院天数': float(row['平均住院天数'])
            }

        self.analysis_results['科室统计'] = dept_dict

    def _analyze_cure_rates(self) -> None:
        """分析疾病治愈率"""
        disease_stats = self.df.groupby('疾病诊断').agg({
            '患者ID': 'count',
            '治愈状态': lambda x: (x == '治愈').sum() / len(x) * 100
        }).round(2)

        disease_stats.columns = ['就诊量', '治愈率(%)']
        disease_stats = disease_stats.sort_values('治愈率(%)', ascending=False)

        # 转换为可序列化的字典
        disease_dict = {}
        for disease, row in disease_stats.iterrows():
            disease_dict[disease] = {
                '就诊量': int(row['就诊量']),
                '治愈率(%)': float(row['治愈率(%)'])
            }

        self.analysis_results['疾病治愈率'] = disease_dict

        # 添加总体治愈率
        total_cured = (self.df['治愈状态'] == '治愈').sum()
        total_records = len(self.df)
        self.analysis_results['总体治愈率'] = {
            '治愈人数': int(total_cured),
            '总人数': int(total_records),
            '治愈率(%)': round(total_cured / total_records * 100, 2)
        }

    def _analyze_correlation(self) -> None:
        """分析费用与住院天数相关性"""
        correlation = self.df['治疗费用'].corr(self.df['住院天数'])
        self.analysis_results['费用与住院天数相关性'] = {
            '相关系数': round(correlation, 4),
            '相关程度': self._interpret_correlation(correlation)
        }

        # 添加更多统计指标
        self.analysis_results['费用统计'] = {
            '平均费用': round(self.df['治疗费用'].mean(), 2),
            '中位费用': round(self.df['治疗费用'].median(), 2),
            '费用标准差': round(self.df['治疗费用'].std(), 2),
            '最小费用': round(self.df['治疗费用'].min(), 2),
            '最大费用': round(self.df['治疗费用'].max(), 2)
        }

        self.analysis_results['住院天数统计'] = {
            '平均天数': round(self.df['住院天数'].mean(), 2),
            '中位天数': int(self.df['住院天数'].median()),
            '天数标准差': round(self.df['住院天数'].std(), 2),
            '最小天数': int(self.df['住院天数'].min()),
            '最大天数': int(self.df['住院天数'].max())
        }

    def _interpret_correlation(self, r: float) -> str:
        """
        解释相关系数的含义

        Args:
            r: 相关系数值

        Returns:
            相关程度描述
        """
        abs_r = abs(r)
        if abs_r >= 0.8:
            return "强相关"
        elif abs_r >= 0.5:
            return "中等相关"
        elif abs_r >= 0.3:
            return "弱相关"
        else:
            return "几乎无关"

    def _analyze_monthly_trends(self) -> None:
        """分析月度趋势"""
        monthly_stats = self.df.groupby('月份').agg({
            '患者ID': 'count',
            '治疗费用': 'mean',
            '住院天数': 'mean'
        }).round(2)

        monthly_stats.columns = ['就诊量', '平均费用', '平均住院天数']

        # 转换为可序列化的字典
        monthly_dict = {}
        for month, row in monthly_stats.iterrows():
            monthly_dict[str(month)] = {
                '就诊量': int(row['就诊量']),
                '平均费用': float(row['平均费用']),
                '平均住院天数': float(row['平均住院天数'])
            }

        self.analysis_results['月度趋势'] = monthly_dict

    def get_analysis_results(self) -> Dict[str, Any]:
        """
        获取分析结果

        Returns:
            分析结果字典的副本
        """
        return self.analysis_results.copy()

    def print_report(self) -> None:
        """打印分析报告"""
        print("\n" + "=" * 60)
        print("医疗数据分析报告")
        print("=" * 60)

        # 年龄分布
        print("\n【年龄分布】")
        age_dist = self.analysis_results.get('年龄分布', {})
        for key, value in age_dist.items():
            print(f"  {key}: {value}")

        # 性别占比
        print("\n【性别占比】")
        gender_ratio = self.analysis_results.get('性别占比', {})
        for gender, stats in gender_ratio.items():
            print(f"  {gender}: {stats['人数']}人 ({stats['占比(%)']}%)")

        # 科室统计（前5）
        print("\n【科室统计TOP5】")
        dept_stats = self.analysis_results.get('科室统计', {})
        sorted_depts = sorted(
            dept_stats.items(),
            key=lambda x: x[1]['就诊量'],
            reverse=True
        )[:5]
        for dept, stats in sorted_depts:
            print(f"  {dept}: {stats['就诊量']}人次, "
                  f"平均费用¥{stats['平均费用']:.0f}")

        # 总体治愈率
        print("\n【治愈率统计】")
        total_cure = self.analysis_results.get('总体治愈率', {})
        print(f"  总体治愈率: {total_cure.get('治愈率(%)', 0)}%")

        # 相关性
        print("\n【相关性分析】")
        corr = self.analysis_results.get('费用与住院天数相关性', {})
        print(f"  费用与住院天数: {corr.get('相关系数', 0)} "
              f"({corr.get('相关程度', '')})")

        print("\n" + "=" * 60)
