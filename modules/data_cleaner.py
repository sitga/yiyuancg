"""
Medical data cleaning module.
Cleans and preprocesses medical data with proper validation and error handling.
"""

from typing import Dict
import pandas as pd
import numpy as np

from core import BaseProcessor
from config import config
from utils import (
    DataCleanError,
    validate_dataframe
)


class MedicalDataCleaner(BaseProcessor):
    """
    Medical data cleaner with comprehensive cleaning strategies.

    Handles missing values, outliers, logical errors, and type conversions
    for medical patient visit datasets.
    """

    REQUIRED_COLUMNS = [
        "患者ID", "年龄", "性别", "就诊科室", "疾病诊断",
        "治疗费用", "住院天数", "治愈状态", "就诊日期"
    ]

    def __init__(self, df: pd.DataFrame):
        """
        Initialize medical data cleaner.

        Args:
            df: Raw DataFrame to clean
        """
        super().__init__()

        self.raw_df = validate_dataframe(df, "df", self.REQUIRED_COLUMNS)
        self.clean_df = self.raw_df.copy()

        self.logger.info(f"Initialized MedicalDataCleaner with {len(self.raw_df)} records")

    def validate(self) -> bool:
        """
        Validate input DataFrame structure and content.

        Returns:
            True if validation passes

        Raises:
            ValidationError: If validation fails
        """
        if len(self.raw_df) == 0:
            raise DataCleanError("Input DataFrame is empty")

        return True

    def run(self) -> pd.DataFrame:
        """
        Execute complete data cleaning pipeline.

        Returns:
            Cleaned DataFrame

        Raises:
            DataCleanError: If cleaning fails
        """
        try:
            self.logger.info("Starting data cleaning process...")
            self.validate()

            original_count = len(self.clean_df)

            self._handle_missing_values()
            self._handle_outliers()
            self._handle_logical_errors()
            self._convert_data_types()
            self._optimize_memory()

            final_count = len(self.clean_df)

            self._add_report_entry("original_records", original_count)
            self._add_report_entry("removed_records", original_count - final_count)
            self._add_report_entry("final_records", final_count)

            self.logger.info(
                f"Data cleaning completed: removed {original_count - final_count} "
                f"records, {final_count} remaining"
            )

            return self.clean_df

        except Exception as e:
            raise DataCleanError(f"Data cleaning failed: {str(e)}") from e

    def _handle_missing_values(self) -> None:
        """
        Handle missing values in the dataset.
        - Drops records with critical missing fields
        - Imputes age with department median
        - Imputes cost with disease mean
        - Infers cure status based on hospital stay
        """
        missing_before = int(self.clean_df.isnull().sum().sum())

        self.clean_df = self.clean_df.dropna(subset=["患者ID", "就诊科室", "疾病诊断"])

        for dept in self.clean_df["就诊科室"].unique():
            mask = (self.clean_df["就诊科室"] == dept) & (self.clean_df["年龄"].isnull())
            if mask.sum() > 0:
                median_age = self.clean_df[self.clean_df["就诊科室"] == dept]["年龄"].median()
                self.clean_df.loc[mask, "年龄"] = median_age

        for disease in self.clean_df["疾病诊断"].unique():
            mask = (self.clean_df["疾病诊断"] == disease) & (self.clean_df["治疗费用"].isnull())
            if mask.sum() > 0:
                mean_cost = self.clean_df[self.clean_df["疾病诊断"] == disease]["治疗费用"].mean()
                self.clean_df.loc[mask, "治疗费用"] = mean_cost

        status_mask = self.clean_df["治愈状态"].isnull()
        if status_mask.any():
            self.clean_df.loc[status_mask & (self.clean_df["住院天数"] < 5), "治愈状态"] = "治愈"
            self.clean_df.loc[
                status_mask & (self.clean_df["住院天数"] >= 5) & (self.clean_df["住院天数"] < 15),
                "治愈状态"
            ] = "好转"
            self.clean_df.loc[status_mask & (self.clean_df["住院天数"] >= 15), "治愈状态"] = "未愈"

        self._add_report_entry("missing_values_handled", missing_before)
        self.logger.debug(f"Handled {missing_before} missing values")

    def _handle_outliers(self) -> None:
        """Handle outlier values based on configured thresholds."""
        outlier_count = 0

        invalid_days = self.clean_df["住院天数"] > config.get("cleaning.max_hospital_days", 365)
        outlier_count += int(invalid_days.sum())
        self.clean_df = self.clean_df[~invalid_days]

        invalid_cost = (
            (self.clean_df["治疗费用"] < config.get("cleaning.min_treatment_cost", 100)) |
            (self.clean_df["治疗费用"] > config.get("cleaning.max_treatment_cost", 500000))
        )
        outlier_count += int(invalid_cost.sum())
        self.clean_df = self.clean_df[~invalid_cost]

        invalid_age = (
            (self.clean_df["年龄"] < config.get("cleaning.min_age", 0)) |
            (self.clean_df["年龄"] > config.get("cleaning.max_age", 120))
        )
        outlier_count += int(invalid_age.sum())
        self.clean_df = self.clean_df[~invalid_age]

        self._add_report_entry("outliers_removed", outlier_count)
        self.logger.debug(f"Removed {outlier_count} outlier records")

    def _handle_logical_errors(self) -> None:
        """Correct logical inconsistencies in the dataset."""
        error_count = 0

        death_short_stay = (
            (self.clean_df["治愈状态"] == "死亡") &
            (self.clean_df["住院天数"] < config.get("cleaning.death_min_days", 3))
        )
        error_count += int(death_short_stay.sum())
        self.clean_df.loc[death_short_stay, "治愈状态"] = "未愈"

        cured_long_stay = (
            (self.clean_df["治愈状态"] == "治愈") &
            (self.clean_df["住院天数"] > config.get("cleaning.cured_max_days", 60))
        )
        error_count += int(cured_long_stay.sum())
        self.clean_df.loc[cured_long_stay, "治愈状态"] = "好转"

        self._add_report_entry("logical_errors_corrected", error_count)
        self.logger.debug(f"Corrected {error_count} logical errors")

    def _convert_data_types(self) -> None:
        """Convert columns to appropriate data types."""
        self.clean_df["年龄"] = self.clean_df["年龄"].astype("int32")
        self.clean_df["住院天数"] = self.clean_df["住院天数"].astype("int32")
        self.clean_df["就诊日期"] = pd.to_datetime(self.clean_df["就诊日期"])
        self.clean_df["月份"] = self.clean_df["就诊日期"].dt.to_period("M").astype(str)

        self.logger.debug("Completed data type conversions")

    def _optimize_memory(self) -> None:
        """Optimize DataFrame memory usage by downcasting numeric types."""
        initial_memory = self.clean_df.memory_usage(deep=True).sum() / 1024 ** 2

        for col in ["治疗费用"]:
            if col in self.clean_df.columns:
                self.clean_df[col] = pd.to_numeric(
                    self.clean_df[col], downcast="float"
                )

        final_memory = self.clean_df.memory_usage(deep=True).sum() / 1024 ** 2
        memory_reduction = ((initial_memory - final_memory) / initial_memory) * 100

        self._add_report_entry("memory_reduction_pct", round(memory_reduction, 2))
        self.logger.debug(
            f"Memory optimized: {initial_memory:.2f}MB -> {final_memory:.2f}MB "
            f"({memory_reduction:.1f}% reduction)"
        )

    @property
    def cleaning_report(self) -> Dict[str, any]:
        """
        Get detailed cleaning report.

        Returns:
            Dictionary containing cleaning statistics
        """
        return self.processing_report
