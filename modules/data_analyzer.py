"""
Medical data analysis module.
Performs statistical analysis on cleaned medical data.
"""

from typing import Dict, Any
import pandas as pd
import numpy as np

from core import BaseProcessor
from config import config
from utils import (
    DataAnalysisError,
    validate_dataframe
)


class MedicalDataAnalyzer(BaseProcessor):
    """
    Medical data analyzer for comprehensive statistical analysis.

    Performs analysis on patient demographics, department statistics,
    cure rates, correlations, and temporal trends.
    """

    REQUIRED_COLUMNS = [
        "年龄", "性别", "就诊科室", "疾病诊断",
        "治疗费用", "住院天数", "治愈状态", "月份"
    ]

    def __init__(self, df: pd.DataFrame):
        """
        Initialize medical data analyzer.

        Args:
            df: Cleaned DataFrame to analyze
        """
        super().__init__()

        self.df = validate_dataframe(df, "df", self.REQUIRED_COLUMNS)
        self._analysis_results: Dict[str, Any] = {}

        self.logger.info(f"Initialized MedicalDataAnalyzer with {len(self.df)} records")

    def validate(self) -> bool:
        """
        Validate input DataFrame for analysis.

        Returns:
            True if validation passes

        Raises:
            DataAnalysisError: If validation fails
        """
        if len(self.df) < 10:
            raise DataAnalysisError(
                f"Insufficient data for analysis: {len(self.df)} records"
            )

        return True

    def run(self) -> Dict[str, Any]:
        """
        Execute complete analysis pipeline.

        Returns:
            Dictionary containing all analysis results

        Raises:
            DataAnalysisError: If analysis fails
        """
        try:
            self.logger.info("Starting medical data analysis...")
            self.validate()

            self._analyze_age_distribution()
            self._analyze_gender_ratio()
            self._analyze_departments()
            self._analyze_cure_rates()
            self._analyze_correlation()
            self._analyze_monthly_trends()

            self._add_report_entry("analysis_completed", True)
            self.logger.info("Medical data analysis completed successfully")

            return self._analysis_results

        except Exception as e:
            raise DataAnalysisError(f"Data analysis failed: {str(e)}") from e

    def _analyze_age_distribution(self) -> None:
        """Analyze patient age distribution statistics."""
        age_stats = {
            "平均年龄": round(self.df["年龄"].mean(), 2),
            "中位年龄": round(self.df["年龄"].median(), 2),
            "年龄标准差": round(self.df["年龄"].std(), 2),
            "最小年龄": int(self.df["年龄"].min()),
            "最大年龄": int(self.df["年龄"].max())
        }
        self._analysis_results["年龄分布"] = age_stats

        bins = config.get("analysis.age_bins", [0, 18, 35, 50, 65, 100])
        labels = config.get(
            "analysis.age_labels",
            ["0-17岁", "18-34岁", "35-49岁", "50-64岁", "65岁以上"]
        )
        self.df["年龄段"] = pd.cut(self.df["年龄"], bins=bins, labels=labels, right=False)

        age_group_dist = self.df["年龄段"].value_counts().sort_index()
        self._analysis_results["年龄段分布"] = age_group_dist.to_dict()

        self.logger.debug("Completed age distribution analysis")

    def _analyze_gender_ratio(self) -> None:
        """Analyze patient gender distribution."""
        gender_ratio = self.df["性别"].value_counts(normalize=True) * 100
        self._analysis_results["性别占比"] = gender_ratio.round(2).to_dict()

        self.logger.debug("Completed gender ratio analysis")

    def _analyze_departments(self) -> None:
        """Analyze department statistics including cost and stay duration."""
        dept_stats = self.df.groupby("就诊科室", observed=True).agg({
            "患者ID": "count",
            "治疗费用": ["mean", "median", "std"],
            "住院天数": "mean"
        }).round(2)

        dept_stats.columns = [
            "就诊量", "平均费用", "费用中位数", "费用标准差", "平均住院天数"
        ]
        dept_stats = dept_stats.sort_values("就诊量", ascending=False)

        self._analysis_results["科室统计"] = dept_stats.to_dict()

        self.logger.debug("Completed department statistics analysis")

    def _analyze_cure_rates(self) -> None:
        """Analyze cure rates by disease."""
        disease_cure = self.df.groupby("疾病诊断", observed=True).agg({
            "患者ID": "count",
            "治愈状态": lambda x: (x == "治愈").sum() / len(x) * 100
        }).round(2)

        disease_cure.columns = ["就诊量", "治愈率(%)"]
        disease_cure = disease_cure.sort_values("治愈率(%)", ascending=False)

        self._analysis_results["疾病治愈率"] = disease_cure.to_dict()

        self.logger.debug("Completed disease cure rates analysis")

    def _analyze_correlation(self) -> None:
        """Analyze correlation between treatment cost and hospital stay."""
        correlation = self.df["治疗费用"].corr(self.df["住院天数"])
        self._analysis_results["费用与住院天数相关性"] = round(correlation, 4)

        self.logger.debug(f"Correlation analysis: coefficient = {correlation:.4f}")

    def _analyze_monthly_trends(self) -> None:
        """Analyze monthly trends in visits and stay duration."""
        monthly_stats = self.df.groupby("月份", observed=True).agg({
            "患者ID": "count",
            "住院天数": "mean"
        }).round(2)

        monthly_stats.columns = ["就诊量", "平均住院天数"]
        self._analysis_results["月度趋势"] = monthly_stats.to_dict()

        self.logger.debug("Completed monthly trends analysis")

    @property
    def analysis_results(self) -> Dict[str, Any]:
        """
        Get complete analysis results.

        Returns:
            Dictionary containing all analysis results
        """
        return self._analysis_results
