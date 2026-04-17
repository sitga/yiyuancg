"""
Medical data generation module.
Generates synthetic patient visit data with optimized vectorized operations.
Supports large-scale data generation (1M+ records) with batching capability.
"""

from typing import Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from core import BaseProcessor
from config import config
from utils import (
    DataGenerationError,
    ValidationError,
    validate_positive_integer,
    validate_integer
)


class MedicalDataGenerator(BaseProcessor):
    """
    Medical data generator with vectorized operations for performance.

    Generates synthetic patient visit data including demographics,
    department, diagnosis, cost, and treatment outcome information.
    """

    REQUIRED_COLUMNS = [
        "患者ID", "年龄", "性别", "就诊科室", "疾病诊断",
        "治疗费用", "住院天数", "治愈状态", "就诊日期"
    ]

    def __init__(
        self,
        n_records: Optional[int] = None,
        random_seed: Optional[int] = None
    ):
        """
        Initialize medical data generator.

        Args:
            n_records: Number of records to generate (default from config)
            random_seed: Random seed for reproducibility (default from config)
        """
        super().__init__()

        self.n_records = validate_positive_integer(
            n_records or config.get("data_generation.default_records", 20000),
            "n_records"
        )
        self.random_seed = validate_integer(
            random_seed or config.get("data_generation.default_seed", 42),
            "random_seed"
        )

        np.random.seed(self.random_seed)

        self.departments = config.get("departments")
        self.department_weights = config.get("department_weights")
        self.diseases = config.get("diseases")
        self.genders = config.get("genders")
        self.cure_statuses = config.get("cure_statuses")

        self.logger.info(
            f"Initialized MedicalDataGenerator with {self.n_records} records, "
            f"random seed: {self.random_seed}"
        )

    def validate(self) -> bool:
        """
        Validate configuration and parameters.

        Returns:
            True if validation passes

        Raises:
            ValidationError: If validation fails
        """
        if not self.departments:
            raise ValidationError("No departments configured", "departments")

        if not self.diseases:
            raise ValidationError("No diseases configured", "diseases")

        if len(self.departments) != len(self.department_weights):
            raise ValidationError(
                f"Departments count ({len(self.departments)}) does not match "
                f"weights count ({len(self.department_weights)})",
                "departments"
            )

        return True

    def run(self) -> pd.DataFrame:
        """
        Execute data generation with vectorized operations.

        Returns:
            Generated DataFrame containing medical records

        Raises:
            DataGenerationError: If data generation fails
        """
        try:
            self.logger.info("Starting medical data generation...")
            self.validate()

            df = self._generate_batch_data()
            self._add_anomalies(df)

            self._add_report_entry("records_generated", len(df))
            self.logger.info(f"Data generation completed: {len(df)} records")

            return df

        except Exception as e:
            raise DataGenerationError(f"Data generation failed: {str(e)}") from e

    def _generate_batch_data(self) -> pd.DataFrame:
        """
        Generate data using vectorized operations for better performance.

        Returns:
            Generated DataFrame
        """
        n = self.n_records

        data = {}

        data["患者ID"] = [f"P{str(i+1).zfill(6)}" for i in range(n)]

        data["就诊科室"] = np.random.choice(
            self.departments, size=n, p=self.department_weights
        )

        data["年龄"] = self._generate_ages_vectorized(data["就诊科室"])

        data["性别"] = self._generate_genders_vectorized(data["就诊科室"])

        data["疾病诊断"] = self._generate_diseases_vectorized(data["就诊科室"])

        data["就诊日期"] = self._generate_visit_dates_vectorized(n)

        data["住院天数"] = self._generate_hospital_days_vectorized(data["疾病诊断"])

        data["治疗费用"] = self._generate_treatment_costs_vectorized(
            data["疾病诊断"], data["住院天数"]
        )

        data["治愈状态"] = self._generate_cure_status_vectorized(
            data["疾病诊断"], data["住院天数"]
        )

        df = pd.DataFrame(data)

        df["年龄"] = df["年龄"].astype("int32")
        df["住院天数"] = df["住院天数"].astype("int32")

        return df

    def _generate_ages_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        Generate ages using vectorized operations.

        Args:
            departments: Array of department names

        Returns:
            Array of ages
        """
        n = len(departments)
        ages = np.zeros(n, dtype=np.int32)

        pediatric_mask = departments == "儿科"
        if pediatric_mask.any():
            ages[pediatric_mask] = np.clip(
                np.random.normal(
                    config.get("data_generation.age_distribution.pediatrics.mean"),
                    config.get("data_generation.age_distribution.pediatrics.std"),
                    size=pediatric_mask.sum()
                ).astype(np.int32),
                config.get("data_generation.age_distribution.pediatrics.min"),
                config.get("data_generation.age_distribution.pediatrics.max")
            )

        obstetrics_mask = departments == "妇产科"
        if obstetrics_mask.any():
            ages[obstetrics_mask] = np.clip(
                np.random.normal(
                    config.get("data_generation.age_distribution.obstetrics.mean"),
                    config.get("data_generation.age_distribution.obstetrics.std"),
                    size=obstetrics_mask.sum()
                ).astype(np.int32),
                config.get("data_generation.age_distribution.obstetrics.min"),
                config.get("data_generation.age_distribution.obstetrics.max")
            )

        elderly_mask = np.isin(departments, ["心血管科", "肿瘤科"])
        if elderly_mask.any():
            ages[elderly_mask] = np.clip(
                np.random.normal(
                    config.get("data_generation.age_distribution.elderly_specialized.mean"),
                    config.get("data_generation.age_distribution.elderly_specialized.std"),
                    size=elderly_mask.sum()
                ).astype(np.int32),
                config.get("data_generation.age_distribution.elderly_specialized.min"),
                config.get("data_generation.age_distribution.elderly_specialized.max")
            )

        other_mask = ~(pediatric_mask | obstetrics_mask | elderly_mask)
        if other_mask.any():
            ages[other_mask] = np.clip(
                np.random.normal(
                    config.get("data_generation.age_distribution.default.mean"),
                    config.get("data_generation.age_distribution.default.std"),
                    size=other_mask.sum()
                ).astype(np.int32),
                config.get("data_generation.age_distribution.default.min"),
                config.get("data_generation.age_distribution.default.max")
            )

        return ages

    def _generate_genders_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        Generate genders using vectorized operations.

        Args:
            departments: Array of department names

        Returns:
            Array of genders
        """
        n = len(departments)
        genders = np.full(n, "", dtype=object)

        obstetrics_mask = departments == "妇产科"
        genders[obstetrics_mask] = "女"

        pediatric_mask = departments == "儿科"
        if pediatric_mask.any():
            pediatric_indices = np.where(pediatric_mask)[0]
            genders[pediatric_indices] = np.random.choice(
                self.genders,
                size=len(pediatric_indices),
                p=[
                    config.get("data_generation.gender_distribution.pediatrics_male_prob"),
                    1 - config.get("data_generation.gender_distribution.pediatrics_male_prob")
                ]
            )

        other_mask = ~(obstetrics_mask | pediatric_mask)
        if other_mask.any():
            other_indices = np.where(other_mask)[0]
            genders[other_indices] = np.random.choice(
                self.genders,
                size=len(other_indices),
                p=[
                    config.get("data_generation.gender_distribution.default_male_prob"),
                    1 - config.get("data_generation.gender_distribution.default_male_prob")
                ]
            )

        return genders

    def _generate_diseases_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        Generate diseases using vectorized operations.

        Args:
            departments: Array of department names

        Returns:
            Array of disease diagnoses
        """
        n = len(departments)
        diseases = np.full(n, "", dtype=object)

        for dept in self.departments:
            mask = departments == dept
            if mask.any():
                dept_diseases = self.diseases.get(dept, [])
                if dept_diseases:
                    diseases[mask] = np.random.choice(dept_diseases, size=mask.sum())

        return diseases

    def _generate_visit_dates_vectorized(self, n: int) -> pd.DatetimeIndex:
        """
        Generate visit dates using vectorized operations.

        Args:
            n: Number of dates to generate

        Returns:
            DatetimeIndex of visit dates
        """
        start_date = datetime.strptime(config.get("data_generation.start_date"), "%Y-%m-%d")
        end_date = datetime.strptime(config.get("data_generation.end_date"), "%Y-%m-%d")
        date_range = (end_date - start_date).days

        day_offsets = np.random.randint(0, date_range + 1, size=n)
        dates = pd.to_datetime([start_date + timedelta(days=int(d)) for d in day_offsets])

        return dates

    def _generate_hospital_days_vectorized(self, diseases: np.ndarray) -> np.ndarray:
        """
        Generate hospital days using vectorized operations.

        Args:
            diseases: Array of disease names

        Returns:
            Array of hospital days
        """
        n = len(diseases)
        days = np.zeros(n, dtype=np.int32)

        severe_mask = np.isin(
            diseases,
            config.get("special_diseases.severe_cancer") +
            config.get("special_diseases.severe_cardio")
        )
        if severe_mask.any():
            days[severe_mask] = (
                np.random.exponential(
                    config.get("data_generation.hospital_days.severe_diseases.scale"),
                    size=severe_mask.sum()
                ).astype(np.int32) +
                config.get("data_generation.hospital_days.severe_diseases.base")
            )

        surgery_mask = np.isin(diseases, config.get("special_diseases.surgery"))
        surgery_mask = surgery_mask & ~severe_mask
        if surgery_mask.any():
            days[surgery_mask] = (
                np.random.exponential(
                    config.get("data_generation.hospital_days.surgery_diseases.scale"),
                    size=surgery_mask.sum()
                ).astype(np.int32) +
                config.get("data_generation.hospital_days.surgery_diseases.base")
            )

        other_mask = ~(severe_mask | surgery_mask)
        if other_mask.any():
            days[other_mask] = (
                np.random.exponential(
                    config.get("data_generation.hospital_days.default.scale"),
                    size=other_mask.sum()
                ).astype(np.int32) +
                config.get("data_generation.hospital_days.default.base")
            )

        days = np.minimum(days, config.get("data_generation.hospital_days.max_days"))

        return days

    def _generate_treatment_costs_vectorized(
        self,
        diseases: np.ndarray,
        hospital_days: np.ndarray
    ) -> np.ndarray:
        """
        Generate treatment costs using vectorized operations.

        Args:
            diseases: Array of disease names
            hospital_days: Array of hospital days

        Returns:
            Array of treatment costs
        """
        n = len(diseases)
        base_costs = np.full(n, config.get("data_generation.treatment_cost.base_costs.default"))

        severe_cancer_mask = np.isin(diseases, config.get("special_diseases.severe_cancer"))
        base_costs[severe_cancer_mask] = config.get("data_generation.treatment_cost.base_costs.severe_cancer")

        severe_cardio_mask = np.isin(diseases, config.get("special_diseases.severe_cardio"))
        base_costs[~severe_cancer_mask & severe_cardio_mask] = config.get(
            "data_generation.treatment_cost.base_costs.severe_cardio"
        )

        surgery_mask = np.isin(diseases, config.get("special_diseases.surgery"))
        surgery_mask = surgery_mask & ~(severe_cancer_mask | severe_cardio_mask)
        base_costs[surgery_mask] = config.get("data_generation.treatment_cost.base_costs.surgery")

        costs = (
            base_costs +
            hospital_days * np.random.normal(
                config.get("data_generation.treatment_cost.per_day_mean"),
                config.get("data_generation.treatment_cost.per_day_std"),
                size=n
            ) +
            np.random.normal(
                0,
                config.get("data_generation.treatment_cost.noise_std"),
                size=n
            )
        )

        costs = np.maximum(costs, config.get("data_generation.treatment_cost.min_cost"))

        return np.round(costs, 2)

    def _generate_cure_status_vectorized(
        self,
        diseases: np.ndarray,
        hospital_days: np.ndarray
    ) -> np.ndarray:
        """
        Generate cure status using vectorized operations.

        Args:
            diseases: Array of disease names
            hospital_days: Array of hospital days

        Returns:
            Array of cure statuses
        """
        n = len(diseases)
        statuses = np.full(n, "", dtype=object)

        low_cure_rate_mask = np.isin(diseases, config.get("special_diseases.low_cure_rate"))
        if low_cure_rate_mask.any():
            indices = np.where(low_cure_rate_mask)[0]
            statuses[indices] = np.random.choice(
                self.cure_statuses,
                size=len(indices),
                p=config.get("data_generation.cure_status_weights.severe_diseases")
            )

        long_stay_mask = hospital_days > config.get(
            "data_generation.cure_status_weights.long_stay_threshold"
        )
        long_stay_mask = long_stay_mask & ~low_cure_rate_mask
        if long_stay_mask.any():
            indices = np.where(long_stay_mask)[0]
            statuses[indices] = np.random.choice(
                self.cure_statuses,
                size=len(indices),
                p=config.get("data_generation.cure_status_weights.long_stay")
            )

        other_mask = ~(low_cure_rate_mask | long_stay_mask)
        if other_mask.any():
            indices = np.where(other_mask)[0]
            statuses[indices] = np.random.choice(
                self.cure_statuses,
                size=len(indices),
                p=config.get("data_generation.cure_status_weights.default")
            )

        return statuses

    def _add_anomalies(self, df: pd.DataFrame) -> None:
        """
        Add anomalies to the dataset for testing cleaning functionality.

        Args:
            df: DataFrame to add anomalies to (modified in-place)
        """
        anomaly_ratio = config.get("data_generation.anomaly_ratio", 0.02)
        n_anomalies = int(len(df) * anomaly_ratio)

        if n_anomalies == 0:
            return

        missing_indices = np.random.choice(df.index, size=n_anomalies // 4, replace=False)
        df.loc[missing_indices[:len(missing_indices)//3], "年龄"] = np.nan
        df.loc[
            missing_indices[len(missing_indices)//3:2*len(missing_indices)//3],
            "治疗费用"
        ] = np.nan
        df.loc[missing_indices[2*len(missing_indices)//3:], "治愈状态"] = np.nan

        outlier_indices = np.random.choice(df.index, size=n_anomalies // 4, replace=False)
        df.loc[outlier_indices, "住院天数"] = np.random.choice(
            [400, 500, 600], size=len(outlier_indices)
        ).astype(np.int32)

        logic_error_indices = np.random.choice(df.index, size=n_anomalies // 4, replace=False)
        short_stay_mask = df.loc[logic_error_indices, "住院天数"] < 3
        df.loc[
            logic_error_indices[short_stay_mask],
            "治愈状态"
        ] = "死亡"

        extreme_cost_indices = np.random.choice(df.index, size=n_anomalies // 4, replace=False)
        df.loc[extreme_cost_indices, "治疗费用"] = np.random.choice(
            [0.01, 999999], size=len(extreme_cost_indices)
        )

        self.logger.info(f"Added {n_anomalies} anomaly records to dataset")
