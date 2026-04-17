"""
医疗数据分析模块
负责对患者就诊数据进行统计分析
"""

from typing import Any, Dict, Optional
import pandas as pd
import numpy as np

from core.base import BaseProcessor
from utils.exceptions import DataAnalyzeError, ValidationError
from utils.validators import validate_dataframe


class MedicalDataAnalyzer(BaseProcessor):
    """
    医疗数据分析器
    
    负责对患者就诊数据进行统计分析，包括年龄分布、性别占比、
    科室统计、疾病治愈率、费用相关性、月度趋势等分析维度。
    
    Attributes:
        df: 待分析的数据框
        analysis_results: 分析结果字典
        config: 配置字典
    """
    
    def __init__(
        self,
        df: pd.DataFrame,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据分析器
        
        Args:
            df: 待分析的数据框
            config: 配置字典，可选
        
        Raises:
            ValidationError: 数据框校验失败时抛出
        """
        super().__init__(config)
        
        self.df = validate_dataframe(df)
        self.analysis_results: Dict[str, Any] = {}
        
        self._init_config()
    
    def _init_config(self) -> None:
        """初始化分析配置"""
        if self.config:
            viz_config = self.config.get("visualization", {})
            age_bins_config = viz_config.get("age_bins", {})
            self.age_edges = age_bins_config.get("edges", [0, 18, 35, 50, 65, 100])
            self.age_labels = age_bins_config.get(
                "labels", ["0-17岁", "18-34岁", "35-49岁", "50-64岁", "65岁以上"]
            )
        else:
            self.age_edges = [0, 18, 35, 50, 65, 100]
            self.age_labels = ["0-17岁", "18-34岁", "35-49岁", "50-64岁", "65岁以上"]
    
    def validate(self) -> bool:
        """
        校验分析器配置
        
        Returns:
            bool: 校验是否通过
        
        Raises:
            ValidationError: 校验失败时抛出
        """
        if self.df is None or self.df.empty:
            raise ValidationError("数据框不能为空")
        
        return True
    
    def run(self) -> Dict[str, Any]:
        """
        执行统计分析
        
        Returns:
            Dict[str, Any]: 分析结果字典
        
        Raises:
            DataAnalyzeError: 数据分析失败时抛出
        """
        self._log_start("统计分析")
        
        try:
            self.validate()
            
            self._analyze_age_distribution()
            self._analyze_gender_ratio()
            self._analyze_departments()
            self._analyze_cure_rates()
            self._analyze_correlation()
            self._analyze_monthly_trends()
            
            self._result = self.analysis_results
            self._log_complete("统计分析完成")
            return self.analysis_results
            
        except ValidationError:
            raise
        except Exception as e:
            self._log_error("统计分析", e)
            raise DataAnalyzeError(f"统计分析失败: {e}")
    
    def _analyze_age_distribution(self) -> None:
        """
        分析年龄分布
        
        计算年龄的统计指标和年龄段分布
        """
        if "年龄" not in self.df.columns:
            self.logger.warning("数据框中缺少'年龄'列，跳过年龄分布分析")
            return
        
        age_stats = {
            "平均年龄": round(self.df["年龄"].mean(), 2),
            "中位年龄": self.df["年龄"].median(),
            "年龄标准差": round(self.df["年龄"].std(), 2),
            "最小年龄": int(self.df["年龄"].min()),
            "最大年龄": int(self.df["年龄"].max())
        }
        self.analysis_results["年龄分布"] = age_stats
        
        self.df["年龄段"] = pd.cut(
            self.df["年龄"],
            bins=self.age_edges,
            labels=self.age_labels,
            right=False
        )
        age_group_dist = self.df["年龄段"].value_counts().sort_index()
        self.analysis_results["年龄段分布"] = age_group_dist.to_dict()
        
        self.logger.debug("年龄分布分析完成")
    
    def _analyze_gender_ratio(self) -> None:
        """
        分析性别占比
        
        计算男女患者的比例
        """
        if "性别" not in self.df.columns:
            self.logger.warning("数据框中缺少'性别'列，跳过性别占比分析")
            return
        
        gender_ratio = self.df["性别"].value_counts(normalize=True) * 100
        self.analysis_results["性别占比"] = gender_ratio.round(2).to_dict()
        
        self.logger.debug("性别占比分析完成")
    
    def _analyze_departments(self) -> None:
        """
        分析科室统计
        
        计算各科室的就诊量、费用统计、平均住院天数
        """
        required_cols = ["就诊科室", "患者ID", "治疗费用", "住院天数"]
        missing_cols = [col for col in required_cols if col not in self.df.columns]
        
        if missing_cols:
            self.logger.warning(f"数据框中缺少列: {missing_cols}，跳过科室统计")
            return
        
        dept_stats = self.df.groupby("就诊科室").agg({
            "患者ID": "count",
            "治疗费用": ["mean", "median", "std"],
            "住院天数": "mean"
        }).round(2)
        
        dept_stats.columns = ["就诊量", "平均费用", "费用中位数", "费用标准差", "平均住院天数"]
        dept_stats = dept_stats.sort_values("就诊量", ascending=False)
        
        self.analysis_results["科室统计"] = dept_stats.to_dict()
        
        self.logger.debug("科室统计分析完成")
    
    def _analyze_cure_rates(self) -> None:
        """
        分析疾病治愈率
        
        计算各疾病的就诊量和治愈率
        """
        required_cols = ["疾病诊断", "患者ID", "治愈状态"]
        missing_cols = [col for col in required_cols if col not in self.df.columns]
        
        if missing_cols:
            self.logger.warning(f"数据框中缺少列: {missing_cols}，跳过疾病治愈率分析")
            return
        
        disease_cure = self.df.groupby("疾病诊断").agg({
            "患者ID": "count",
            "治愈状态": lambda x: (x == "治愈").sum() / len(x) * 100
        }).round(2)
        
        disease_cure.columns = ["就诊量", "治愈率(%)"]
        disease_cure = disease_cure.sort_values("治愈率(%)", ascending=False)
        
        self.analysis_results["疾病治愈率"] = disease_cure.to_dict()
        
        self.logger.debug("疾病治愈率分析完成")
    
    def _analyze_correlation(self) -> None:
        """
        分析费用与住院天数相关性
        
        计算治疗费用与住院天数的皮尔逊相关系数
        """
        if "治疗费用" not in self.df.columns or "住院天数" not in self.df.columns:
            self.logger.warning("数据框中缺少'治疗费用'或'住院天数'列，跳过相关性分析")
            return
        
        correlation = self.df["治疗费用"].corr(self.df["住院天数"])
        self.analysis_results["费用与住院天数相关性"] = round(correlation, 4)
        
        self.logger.debug("相关性分析完成")
    
    def _analyze_monthly_trends(self) -> None:
        """
        分析月度趋势
        
        计算各月的就诊量和平均住院天数
        """
        required_cols = ["月份", "患者ID", "住院天数"]
        missing_cols = [col for col in required_cols if col not in self.df.columns]
        
        if missing_cols:
            self.logger.warning(f"数据框中缺少列: {missing_cols}，跳过月度趋势分析")
            return
        
        monthly_stats = self.df.groupby("月份").agg({
            "患者ID": "count",
            "住院天数": "mean"
        }).round(2)
        
        monthly_stats.columns = ["就诊量", "平均住院天数"]
        
        self.analysis_results["月度趋势"] = monthly_stats.to_dict()
        
        self.logger.debug("月度趋势分析完成")
    
    def get_analysis_results(self) -> Dict[str, Any]:
        """
        获取分析结果
        
        Returns:
            Dict[str, Any]: 分析结果字典
        """
        return self.analysis_results
