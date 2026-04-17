"""
医疗数据清洗模块
负责清洗患者就诊数据，处理缺失值、异常值和逻辑错误
"""

from typing import Any, Dict, Optional
import numpy as np
import pandas as pd

from core.base import BaseProcessor
from utils.exceptions import DataCleanError, ValidationError
from utils.validators import validate_dataframe


class MedicalDataCleaner(BaseProcessor):
    """
    医疗数据清洗器
    
    负责清洗患者就诊数据，包括处理缺失值、异常值、逻辑错误等。
    提供详细的清洗报告，记录每一步的处理结果。
    
    Attributes:
        df: 待清洗的数据框
        cleaning_report: 清洗报告字典
        config: 配置字典
    """
    
    def __init__(
        self,
        df: pd.DataFrame,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据清洗器
        
        Args:
            df: 待清洗的数据框
            config: 配置字典，可选
        
        Raises:
            ValidationError: 数据框校验失败时抛出
        """
        super().__init__(config)
        
        self.df = validate_dataframe(df, check_empty=False).copy()
        self.cleaning_report: Dict[str, Any] = {}
        
        self._init_thresholds()
    
    def _init_thresholds(self) -> None:
        """初始化清洗阈值参数"""
        if self.config:
            cleaning_config = self.config.get("data_cleaning", {})
            
            outliers_config = cleaning_config.get("outliers", {})
            self.max_hospital_days = outliers_config.get("max_hospital_days", 365)
            self.min_treatment_cost = outliers_config.get("min_treatment_cost", 100)
            self.max_treatment_cost = outliers_config.get("max_treatment_cost", 500000)
            self.min_age = outliers_config.get("min_age", 0)
            self.max_age = outliers_config.get("max_age", 120)
            
            logic_config = cleaning_config.get("logical_errors", {})
            self.death_min_days = logic_config.get("death_min_days", 3)
            self.cured_max_days = logic_config.get("cured_max_days", 60)
            
            missing_config = cleaning_config.get("missing_values", {})
            self.drop_columns = missing_config.get("drop_columns", ["患者ID", "就诊科室", "疾病诊断"])
        else:
            self._use_default_thresholds()
    
    def _use_default_thresholds(self) -> None:
        """使用默认阈值"""
        self.max_hospital_days = 365
        self.min_treatment_cost = 100
        self.max_treatment_cost = 500000
        self.min_age = 0
        self.max_age = 120
        self.death_min_days = 3
        self.cured_max_days = 60
        self.drop_columns = ["患者ID", "就诊科室", "疾病诊断"]
    
    def validate(self) -> bool:
        """
        校验清洗器配置
        
        Returns:
            bool: 校验是否通过
        
        Raises:
            ValidationError: 校验失败时抛出
        """
        if self.df is None:
            raise ValidationError("数据框不能为空")
        
        if not isinstance(self.df, pd.DataFrame):
            raise ValidationError(f"输入必须是 pandas.DataFrame，当前类型: {type(self.df)}")
        
        return True
    
    def run(self) -> pd.DataFrame:
        """
        执行数据清洗
        
        Returns:
            pd.DataFrame: 清洗后的数据框
        
        Raises:
            DataCleanError: 数据清洗失败时抛出
        """
        self._log_start("数据清洗")
        original_count = len(self.df)
        
        try:
            self.validate()
            
            self._handle_missing_values()
            self._handle_outliers()
            self._handle_logical_errors()
            self._convert_data_types()
            
            final_count = len(self.df)
            self.cleaning_report["删除记录数"] = original_count - final_count
            self.cleaning_report["剩余记录数"] = final_count
            
            self._result = self.df
            self._log_complete(f"数据清洗完成，删除 {original_count - final_count} 条异常记录，剩余 {final_count} 条有效记录")
            return self.df
            
        except ValidationError:
            raise
        except Exception as e:
            self._log_error("数据清洗", e)
            raise DataCleanError(f"数据清洗失败: {e}")
    
    def _handle_missing_values(self) -> None:
        """
        处理缺失值
        
        删除关键字段缺失的记录，对其他字段使用合理策略填充
        """
        missing_before = self.df.isnull().sum().sum()
        
        valid_drop_cols = [col for col in self.drop_columns if col in self.df.columns]
        if valid_drop_cols:
            self.df = self.df.dropna(subset=valid_drop_cols)
        
        if "年龄" in self.df.columns and self.df["年龄"].isnull().any():
            if "就诊科室" in self.df.columns:
                for dept in self.df["就诊科室"].unique():
                    mask = (self.df["就诊科室"] == dept) & (self.df["年龄"].isnull())
                    if mask.sum() > 0:
                        median_age = self.df.loc[self.df["就诊科室"] == dept, "年龄"].median()
                        if pd.notna(median_age):
                            self.df.loc[mask, "年龄"] = median_age
        
        if "治疗费用" in self.df.columns and self.df["治疗费用"].isnull().any():
            if "疾病诊断" in self.df.columns:
                for disease in self.df["疾病诊断"].unique():
                    mask = (self.df["疾病诊断"] == disease) & (self.df["治疗费用"].isnull())
                    if mask.sum() > 0:
                        mean_cost = self.df.loc[self.df["疾病诊断"] == disease, "治疗费用"].mean()
                        if pd.notna(mean_cost):
                            self.df.loc[mask, "治疗费用"] = mean_cost
        
        if "治愈状态" in self.df.columns and self.df["治愈状态"].isnull().any():
            if "住院天数" in self.df.columns:
                status_mask = self.df["治愈状态"].isnull()
                for idx in self.df[status_mask].index:
                    days = self.df.loc[idx, "住院天数"]
                    if days < 5:
                        self.df.loc[idx, "治愈状态"] = "治愈"
                    elif days < 15:
                        self.df.loc[idx, "治愈状态"] = "好转"
                    else:
                        self.df.loc[idx, "治愈状态"] = "未愈"
        
        self.cleaning_report["缺失值处理"] = f"处理前缺失值总数: {missing_before}"
        self.logger.debug(f"缺失值处理完成，处理前缺失值: {missing_before}")
    
    def _handle_outliers(self) -> None:
        """
        处理异常值
        
        删除住院天数、治疗费用、年龄等字段的异常记录
        """
        outlier_count = 0
        
        if "住院天数" in self.df.columns:
            invalid_days = self.df["住院天数"] > self.max_hospital_days
            outlier_count += invalid_days.sum()
            self.df = self.df[~invalid_days]
        
        if "治疗费用" in self.df.columns:
            invalid_cost = (
                (self.df["治疗费用"] < self.min_treatment_cost) |
                (self.df["治疗费用"] > self.max_treatment_cost)
            )
            outlier_count += invalid_cost.sum()
            self.df = self.df[~invalid_cost]
        
        if "年龄" in self.df.columns:
            invalid_age = (
                (self.df["年龄"] < self.min_age) |
                (self.df["年龄"] > self.max_age)
            )
            outlier_count += invalid_age.sum()
            self.df = self.df[~invalid_age]
        
        self.cleaning_report["异常值处理"] = f"删除异常记录: {outlier_count}"
        self.logger.debug(f"异常值处理完成，删除异常记录: {outlier_count}")
    
    def _handle_logical_errors(self) -> None:
        """
        处理逻辑错误
        
        修正治愈状态与住院天数不符等逻辑错误
        """
        logic_error_count = 0
        
        if "治愈状态" in self.df.columns and "住院天数" in self.df.columns:
            death_short_stay = (
                (self.df["治愈状态"] == "死亡") &
                (self.df["住院天数"] < self.death_min_days)
            )
            logic_error_count += death_short_stay.sum()
            self.df.loc[death_short_stay, "治愈状态"] = "未愈"
            
            cured_long_stay = (
                (self.df["治愈状态"] == "治愈") &
                (self.df["住院天数"] > self.cured_max_days)
            )
            self.df.loc[cured_long_stay, "治愈状态"] = "好转"
        
        self.cleaning_report["逻辑错误处理"] = f"修正逻辑错误: {logic_error_count}"
        self.logger.debug(f"逻辑错误处理完成，修正逻辑错误: {logic_error_count}")
    
    def _convert_data_types(self) -> None:
        """
        转换数据类型
        
        将各字段转换为正确的数据类型，优化内存占用
        """
        if "年龄" in self.df.columns:
            self.df["年龄"] = self.df["年龄"].astype(np.int32)
        
        if "住院天数" in self.df.columns:
            self.df["住院天数"] = self.df["住院天数"].astype(np.int32)
        
        if "就诊日期" in self.df.columns:
            self.df["就诊日期"] = pd.to_datetime(self.df["就诊日期"])
        
        if "就诊日期" in self.df.columns:
            self.df["月份"] = self.df["就诊日期"].dt.to_period("M").astype(str)
        
        self.logger.debug("数据类型转换完成")
    
    def get_cleaning_report(self) -> Dict[str, Any]:
        """
        获取清洗报告
        
        Returns:
            Dict[str, Any]: 清洗报告字典
        """
        return self.cleaning_report
