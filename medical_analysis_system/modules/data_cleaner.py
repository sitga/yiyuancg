"""
数据清洗模块

负责清洗医疗数据中的异常值、缺失值和逻辑错误。
"""

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from medical_analysis_system.core.base_processor import BaseDataProcessor
from medical_analysis_system.config import get_config
from medical_analysis_system.utils.exceptions import DataCleanError


class DataCleaner(BaseDataProcessor):
    """
    医疗数据清洗器

    处理数据中的缺失值、异常值和逻辑错误，确保数据质量。

    Attributes:
        df: 要清洗的DataFrame
        cleaning_report: 清洗报告
        config: 清洗配置参数
    """

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据清洗器

        Args:
            df: 要清洗的DataFrame
            config: 清洗配置参数
        """
        # 定义必需的列
        required_columns = get_config(
            'data_cleaning.critical_columns',
            ['患者ID', '就诊科室', '疾病诊断']
        )

        super().__init__("数据清洗", config, required_columns)

        self.df = df.copy() if df is not None else None
        self.cleaning_report: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """加载清洗配置"""
        # 年龄阈值
        self.age_min = get_config('data_cleaning.age_min', 0)
        self.age_max = get_config('data_cleaning.age_max', 120)

        # 费用阈值
        self.cost_min = get_config('cost_calculation.clean_min', 100)
        self.cost_max = get_config('cost_calculation.clean_max', 500000)

        # 住院天数阈值
        self.days_max = get_config('hospital_days.clean_threshold', 365)

        # 治愈状态推断阈值
        self.cure_inference = get_config('data_cleaning.cure_inference', {})
        self.short_stay_threshold = self.cure_inference.get('short_stay', 5)
        self.medium_stay_threshold = self.cure_inference.get('medium_stay', 15)

    def run(self, data: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        执行数据清洗流程

        Args:
            data: 要清洗的DataFrame，如已在初始化时提供则可为None

        Returns:
            清洗后的DataFrame

        Raises:
            DataCleanError: 清洗失败时抛出
        """
        if data is not None:
            self.df = data.copy()

        if self.df is None:
            raise DataCleanError("未提供要清洗的数据")

        # 验证输入数据
        if not self.validate(self.df):
            raise DataCleanError("输入数据验证失败")

        self.log_start()

        try:
            original_count = len(self.df)
            original_memory = self.df.memory_usage(deep=True).sum() / 1024 / 1024

            # 1. 处理缺失值
            self._handle_missing_values()

            # 2. 处理异常值
            self._handle_outliers()

            # 3. 处理逻辑错误
            self._handle_logical_errors()

            # 4. 数据类型转换
            self._convert_data_types()

            # 生成清洗报告
            final_count = len(self.df)
            final_memory = self.df.memory_usage(deep=True).sum() / 1024 / 1024

            self.cleaning_report['原始记录数'] = original_count
            self.cleaning_report['删除记录数'] = original_count - final_count
            self.cleaning_report['剩余记录数'] = final_count
            self.cleaning_report['原始内存(MB)'] = round(original_memory, 2)
            self.cleaning_report['最终内存(MB)'] = round(final_memory, 2)

            self.log_end(
                f"清洗完成: 删除 {original_count - final_count} 条记录, "
                f"剩余 {final_count} 条有效记录"
            )

            return self.df

        except Exception as e:
            error_msg = f"数据清洗失败: {e}"
            self.logger.error(error_msg)
            raise DataCleanError(error_msg)

    def _handle_missing_values(self) -> None:
        """处理缺失值"""
        missing_before = self.df.isnull().sum().sum()
        if missing_before == 0:
            self.cleaning_report['缺失值处理'] = "无缺失值"
            return

        self.logger.debug(f"处理前缺失值数量: {missing_before}")

        # 删除关键字段缺失的记录
        critical_cols = self.required_columns
        before_drop = len(self.df)
        self.df = self.df.dropna(subset=critical_cols)
        after_drop = len(self.df)
        dropped_critical = before_drop - after_drop

        if dropped_critical > 0:
            self.logger.debug(f"删除关键字段缺失记录: {dropped_critical} 条")

        # 年龄缺失：用同科室的中位数填充
        age_missing = self.df['年龄'].isnull().sum()
        if age_missing > 0:
            for dept in self.df['就诊科室'].unique():
                mask = (self.df['就诊科室'] == dept) & (self.df['年龄'].isnull())
                if mask.sum() > 0:
                    median_age = self.df[self.df['就诊科室'] == dept]['年龄'].median()
                    if pd.notna(median_age):
                        self.df.loc[mask, '年龄'] = int(median_age)
            self.logger.debug(f"填充年龄缺失值: {age_missing} 条")

        # 治疗费用缺失：用同疾病的均值填充
        cost_missing = self.df['治疗费用'].isnull().sum()
        if cost_missing > 0:
            for disease in self.df['疾病诊断'].unique():
                mask = (self.df['疾病诊断'] == disease) & (self.df['治疗费用'].isnull())
                if mask.sum() > 0:
                    mean_cost = self.df[self.df['疾病诊断'] == disease]['治疗费用'].mean()
                    if pd.notna(mean_cost):
                        self.df.loc[mask, '治疗费用'] = mean_cost
            self.logger.debug(f"填充费用缺失值: {cost_missing} 条")

        # 治愈状态缺失：根据住院天数推断
        status_missing = self.df['治愈状态'].isnull().sum()
        if status_missing > 0:
            status_mask = self.df['治愈状态'].isnull()
            for idx in self.df[status_mask].index:
                days = self.df.loc[idx, '住院天数']
                if days < self.short_stay_threshold:
                    self.df.loc[idx, '治愈状态'] = '治愈'
                elif days < self.medium_stay_threshold:
                    self.df.loc[idx, '治愈状态'] = '好转'
                else:
                    self.df.loc[idx, '治愈状态'] = '未愈'
            self.logger.debug(f"推断治愈状态缺失值: {status_missing} 条")

        missing_after = self.df.isnull().sum().sum()
        self.cleaning_report['缺失值处理'] = {
            '处理前': int(missing_before),
            '处理后': int(missing_after),
            '关键字段删除': int(dropped_critical)
        }

    def _handle_outliers(self) -> None:
        """处理异常值"""
        outlier_count = 0
        outlier_details = {}

        # 住院天数异常
        invalid_days = self.df['住院天数'] > self.days_max
        days_outliers = invalid_days.sum()
        if days_outliers > 0:
            self.df = self.df[~invalid_days]
            outlier_count += days_outliers
            outlier_details['住院天数异常'] = int(days_outliers)
            self.logger.debug(f"删除住院天数异常记录: {days_outliers} 条")

        # 治疗费用异常
        invalid_cost = (
            (self.df['治疗费用'] < self.cost_min) |
            (self.df['治疗费用'] > self.cost_max)
        )
        cost_outliers = invalid_cost.sum()
        if cost_outliers > 0:
            self.df = self.df[~invalid_cost]
            outlier_count += cost_outliers
            outlier_details['治疗费用异常'] = int(cost_outliers)
            self.logger.debug(f"删除治疗费用异常记录: {cost_outliers} 条")

        # 年龄异常
        invalid_age = (
            (self.df['年龄'] < self.age_min) |
            (self.df['年龄'] > self.age_max)
        )
        age_outliers = invalid_age.sum()
        if age_outliers > 0:
            self.df = self.df[~invalid_age]
            outlier_count += age_outliers
            outlier_details['年龄异常'] = int(age_outliers)
            self.logger.debug(f"删除年龄异常记录: {age_outliers} 条")

        self.cleaning_report['异常值处理'] = {
            '删除总数': int(outlier_count),
            '详情': outlier_details
        }

    def _handle_logical_errors(self) -> None:
        """处理逻辑错误"""
        logic_error_count = 0
        logic_error_details = {}

        # 死亡但住院天数<3天
        death_short_stay = (
            (self.df['治愈状态'] == '死亡') &
            (self.df['住院天数'] < 3)
        )
        death_errors = death_short_stay.sum()
        if death_errors > 0:
            self.df.loc[death_short_stay, '治愈状态'] = '未愈'
            logic_error_count += death_errors
            logic_error_details['死亡但住院太短'] = int(death_errors)
            self.logger.debug(f"修正死亡状态逻辑错误: {death_errors} 条")

        # 治愈但住院天数>60天（不太合理，改为好转）
        cured_long_stay = (
            (self.df['治愈状态'] == '治愈') &
            (self.df['住院天数'] > 60)
        )
        cured_errors = cured_long_stay.sum()
        if cured_errors > 0:
            self.df.loc[cured_long_stay, '治愈状态'] = '好转'
            logic_error_count += cured_errors
            logic_error_details['治愈但住院太长'] = int(cured_errors)
            self.logger.debug(f"修正治愈状态逻辑错误: {cured_errors} 条")

        self.cleaning_report['逻辑错误处理'] = {
            '修正总数': int(logic_error_count),
            '详情': logic_error_details
        }

    def _convert_data_types(self) -> None:
        """转换数据类型"""
        # 确保年龄为整数
        self.df['年龄'] = self.df['年龄'].astype(np.int32)

        # 确保住院天数为整数
        self.df['住院天数'] = self.df['住院天数'].astype(np.int32)

        # 确保就诊日期为datetime类型
        self.df['就诊日期'] = pd.to_datetime(self.df['就诊日期'])

        # 添加月份列用于分析
        self.df['月份'] = self.df['就诊日期'].dt.to_period('M').astype(str)

        self.cleaning_report['数据类型转换'] = {
            '年龄': 'int32',
            '住院天数': 'int32',
            '就诊日期': 'datetime64',
            '新增列': ['月份']
        }

    def get_cleaning_report(self) -> Dict[str, Any]:
        """
        获取清洗报告

        Returns:
            清洗报告字典
        """
        return self.cleaning_report.copy()
