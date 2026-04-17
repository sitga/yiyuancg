"""
数据生成模块

负责生成模拟的医疗就诊数据，支持向量化批量生成以提升性能。
"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from medical_analysis_system.core.base_processor import BaseProcessor
from medical_analysis_system.config import get_config
from medical_analysis_system.utils.logger import get_logger
from medical_analysis_system.utils.validators import validate_positive_integer
from medical_analysis_system.utils.exceptions import DataGenerateError


class DataGenerator(BaseProcessor):
    """
    医疗数据生成器

    生成模拟的医院患者就诊数据，包括患者信息、诊断、费用、住院天数等。
    支持向量化批量生成，优化大数据量场景下的性能。

    Attributes:
        n_records: 要生成的记录数
        random_seed: 随机种子
        departments: 科室列表
        diseases: 疾病字典
        genders: 性别列表
        cure_statuses: 治愈状态列表
    """

    def __init__(
        self,
        n_records: Optional[int] = None,
        random_seed: Optional[int] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据生成器

        Args:
            n_records: 要生成的记录数，默认从配置读取
            random_seed: 随机种子，默认从配置读取
            config: 额外配置参数
        """
        super().__init__("数据生成", config)

        # 参数校验和设置
        self.n_records = validate_positive_integer(
            n_records or get_config('data_generation.default_n_records', 20000),
            "记录数"
        )
        self.random_seed = validate_positive_integer(
            random_seed or get_config('data_generation.random_seed', 42),
            "随机种子"
        )

        # 设置随机种子
        np.random.seed(self.random_seed)

        # 加载配置
        self._load_configurations()

        self.logger.info(
            f"初始化完成: n_records={self.n_records}, "
            f"random_seed={self.random_seed}"
        )

    def _load_configurations(self) -> None:
        """加载配置数据"""
        # 科室配置
        self.departments = get_config('departments.list', [])
        self.dept_probabilities = get_config(
            'departments.probabilities',
            [1.0 / len(self.departments)] * len(self.departments)
        )

        # 疾病配置
        self.diseases = get_config('diseases', {})

        # 性别配置
        self.genders = get_config('genders.list', ['男', '女'])
        self.gender_default_probs = get_config(
            'genders.default_probabilities',
            [0.52, 0.48]
        )
        self.gender_pediatric_probs = get_config(
            'genders.pediatric_probabilities',
            [0.55, 0.45]
        )

        # 治愈状态配置
        self.cure_statuses = get_config('cure_statuses.list', [])
        self.cure_severe_probs = get_config(
            'cure_statuses.severe_probabilities',
            [0.15, 0.40, 0.35, 0.10]
        )
        self.cure_long_stay_probs = get_config(
            'cure_statuses.long_stay_probabilities',
            [0.50, 0.35, 0.13, 0.02]
        )
        self.cure_default_probs = get_config(
            'cure_statuses.default_probabilities',
            [0.70, 0.25, 0.04, 0.01]
        )

        # 日期范围
        date_range = get_config('data_generation.date_range', {})
        self.start_date = datetime.strptime(
            date_range.get('start_date', '2023-04-01'),
            '%Y-%m-%d'
        )
        self.end_date = datetime.strptime(
            date_range.get('end_date', '2024-03-31'),
            '%Y-%m-%d'
        )

        # 疾病严重程度分类
        self.severe_diseases = set(
            get_config('disease_severity.severe', [])
        )
        self.moderate_diseases = set(
            get_config('disease_severity.moderate', [])
        )

        # 费用配置
        self.base_costs = {
            'severe': get_config('base_costs.severe', 50000),
            'moderate': get_config('base_costs.moderate', 20000),
            'minor_surgery': get_config('base_costs.minor_surgery', 15000),
            'default': get_config('base_costs.default', 2000)
        }

        # 住院天数配置
        self.max_hospital_days = get_config('hospital_days.max_days', 180)
        self.hospital_days_config = {
            'severe': {
                'base': get_config('hospital_days.severe_base', 5),
                'exp_mean': get_config('hospital_days.severe_exponential_mean', 15)
            },
            'moderate': {
                'base': get_config('hospital_days.moderate_base', 3),
                'exp_mean': get_config('hospital_days.moderate_exponential_mean', 8)
            },
            'mild': {
                'base': get_config('hospital_days.mild_base', 1),
                'exp_mean': get_config('hospital_days.mild_exponential_mean', 5)
            }
        }

        # 费用计算配置
        self.daily_cost_mean = get_config('cost_calculation.daily_cost_mean', 2000)
        self.daily_cost_std = get_config('cost_calculation.daily_cost_std', 500)
        self.random_cost_std = get_config('cost_calculation.random_cost_std', 3000)
        self.min_cost = get_config('cost_calculation.min_cost', 500)

        # 异常数据比例
        self.anomaly_ratio = get_config('data_generation.anomaly_ratio', 0.02)

    def run(self, data: Optional[Any] = None) -> pd.DataFrame:
        """
        执行数据生成

        Args:
            data: 不使用，保持接口一致性

        Returns:
            生成的DataFrame

        Raises:
            DataGenerateError: 生成失败时抛出
        """
        self.log_start(f"开始生成 {self.n_records} 条模拟数据")

        try:
            # 使用向量化批量生成
            df = self._generate_vectorized()

            # 添加异常数据
            self._add_anomalies(df)

            # 优化数据类型
            df = self._optimize_dtypes(df)

            self.log_end(f"数据生成完成，共 {len(df)} 条记录")
            return df

        except Exception as e:
            error_msg = f"数据生成失败: {e}"
            self.logger.error(error_msg)
            raise DataGenerateError(error_msg)

    def _generate_vectorized(self) -> pd.DataFrame:
        """
        使用向量化操作批量生成数据

        Returns:
            生成的DataFrame
        """
        n = self.n_records
        date_range_days = (self.end_date - self.start_date).days

        # 生成患者ID（向量化）
        patient_ids = np.array([f"P{i:06d}" for i in range(1, n + 1)])

        # 生成科室（向量化）
        departments = np.random.choice(
            self.departments,
            size=n,
            p=self.dept_probabilities
        )

        # 生成年龄（向量化，根据科室调整）
        ages = self._generate_ages_vectorized(departments)

        # 生成性别（向量化，根据科室调整）
        genders = self._generate_genders_vectorized(departments)

        # 生成疾病（向量化）
        diseases = self._generate_diseases_vectorized(departments)

        # 生成就诊日期（向量化）
        visit_dates = self._generate_dates_vectorized(n, date_range_days)

        # 生成住院天数（向量化）
        hospital_days = self._generate_hospital_days_vectorized(diseases)

        # 生成治疗费用（向量化）
        treatment_costs = self._generate_costs_vectorized(diseases, hospital_days)

        # 生成治愈状态（向量化）
        cure_statuses = self._generate_cure_statuses_vectorized(diseases, hospital_days)

        # 构建DataFrame
        df = pd.DataFrame({
            '患者ID': patient_ids,
            '年龄': ages,
            '性别': genders,
            '就诊科室': departments,
            '疾病诊断': diseases,
            '治疗费用': np.round(treatment_costs, 2),
            '住院天数': hospital_days,
            '治愈状态': cure_statuses,
            '就诊日期': visit_dates
        })

        return df

    def _generate_ages_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """向量化生成年龄"""
        n = len(departments)
        ages = np.zeros(n, dtype=np.int32)

        for dept in self.departments:
            mask = departments == dept
            count = mask.sum()
            if count == 0:
                continue

            age_config = get_config(f'age_distribution.{dept}', {})
            if not age_config:
                age_config = get_config('age_distribution.default', {})

            mean = age_config.get('mean', 45)
            std = age_config.get('std', 18)
            min_age = age_config.get('min', 0)
            max_age = age_config.get('max', 100)

            dept_ages = np.random.normal(mean, std, count).astype(np.int32)
            dept_ages = np.clip(dept_ages, min_age, max_age)
            ages[mask] = dept_ages

        return ages

    def _generate_genders_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """向量化生成性别"""
        n = len(departments)
        genders = np.empty(n, dtype=object)

        for dept in self.departments:
            mask = departments == dept
            count = mask.sum()
            if count == 0:
                continue

            if dept == '妇产科':
                genders[mask] = '女'
            elif dept == '儿科':
                genders[mask] = np.random.choice(
                    self.genders,
                    size=count,
                    p=self.gender_pediatric_probs
                )
            else:
                genders[mask] = np.random.choice(
                    self.genders,
                    size=count,
                    p=self.gender_default_probs
                )

        return genders

    def _generate_diseases_vectorized(
        self,
        departments: np.ndarray
    ) -> np.ndarray:
        """向量化生成疾病"""
        n = len(departments)
        diseases = np.empty(n, dtype=object)

        for dept in self.departments:
            mask = departments == dept
            count = mask.sum()
            if count == 0:
                continue

            dept_diseases = self.diseases.get(dept, [])
            if dept_diseases:
                diseases[mask] = np.random.choice(dept_diseases, size=count)

        return diseases

    def _generate_dates_vectorized(
        self,
        n: int,
        date_range_days: int
    ) -> np.ndarray:
        """向量化生成日期"""
        random_days = np.random.randint(0, date_range_days + 1, n)
        dates = [self.start_date + timedelta(days=int(d)) for d in random_days]
        return np.array(dates)

    def _generate_hospital_days_vectorized(
        self,
        diseases: np.ndarray
    ) -> np.ndarray:
        """向量化生成住院天数"""
        n = len(diseases)
        days = np.zeros(n, dtype=np.int32)

        # 严重疾病
        severe_mask = np.isin(diseases, list(self.severe_diseases))
        severe_count = severe_mask.sum()
        if severe_count > 0:
            cfg = self.hospital_days_config['severe']
            days[severe_mask] = (
                np.random.exponential(cfg['exp_mean'], severe_count).astype(np.int32)
                + cfg['base']
            )

        # 中等疾病
        moderate_mask = np.isin(diseases, list(self.moderate_diseases))
        moderate_count = moderate_mask.sum()
        if moderate_count > 0:
            cfg = self.hospital_days_config['moderate']
            days[moderate_mask] = (
                np.random.exponential(cfg['exp_mean'], moderate_count).astype(np.int32)
                + cfg['base']
            )

        # 轻微疾病
        mild_mask = ~(severe_mask | moderate_mask)
        mild_count = mild_mask.sum()
        if mild_count > 0:
            cfg = self.hospital_days_config['mild']
            days[mild_mask] = (
                np.random.exponential(cfg['exp_mean'], mild_count).astype(np.int32)
                + cfg['base']
            )

        # 限制最大天数
        days = np.clip(days, 1, self.max_hospital_days)

        return days

    def _generate_costs_vectorized(
        self,
        diseases: np.ndarray,
        hospital_days: np.ndarray
    ) -> np.ndarray:
        """向量化生成治疗费用"""
        n = len(diseases)
        base_costs = np.zeros(n)

        # 根据疾病设置基础费用
        for disease_type, diseases_list in [
            ('severe', list(self.severe_diseases)),
            ('moderate', list(self.moderate_diseases)),
        ]:
            mask = np.isin(diseases, diseases_list)
            base_costs[mask] = self.base_costs[disease_type]

        # 特殊疾病处理
        special_diseases = ['骨折', '阑尾炎', '胆囊炎']
        for disease in special_diseases:
            mask = diseases == disease
            if disease in ['骨折']:
                base_costs[mask] = self.base_costs['moderate']
            else:
                base_costs[mask] = self.base_costs['minor_surgery']

        # 默认费用
        base_costs[base_costs == 0] = self.base_costs['default']

        # 计算总费用
        daily_costs = np.random.normal(
            self.daily_cost_mean,
            self.daily_cost_std,
            n
        )
        random_costs = np.random.normal(0, self.random_cost_std, n)
        total_costs = base_costs + hospital_days * daily_costs + random_costs

        # 确保最小费用
        total_costs = np.maximum(total_costs, self.min_cost)

        return total_costs

    def _generate_cure_statuses_vectorized(
        self,
        diseases: np.ndarray,
        hospital_days: np.ndarray
    ) -> np.ndarray:
        """向量化生成治愈状态"""
        n = len(diseases)
        statuses = np.empty(n, dtype=object)

        # 严重疾病（难以治愈的疾病）
        hard_to_cure = ['肺癌', '胃癌', '肝癌', '帕金森']
        hard_mask = np.isin(diseases, hard_to_cure)
        hard_count = hard_mask.sum()
        if hard_count > 0:
            statuses[hard_mask] = np.random.choice(
                self.cure_statuses,
                size=hard_count,
                p=self.cure_severe_probs
            )

        # 长住院天数
        long_stay_mask = (hospital_days > 30) & ~hard_mask
        long_count = long_stay_mask.sum()
        if long_count > 0:
            statuses[long_stay_mask] = np.random.choice(
                self.cure_statuses,
                size=long_count,
                p=self.cure_long_stay_probs
            )

        # 其他情况
        other_mask = ~(hard_mask | long_stay_mask)
        other_count = other_mask.sum()
        if other_count > 0:
            statuses[other_mask] = np.random.choice(
                self.cure_statuses,
                size=other_count,
                p=self.cure_default_probs
            )

        return statuses

    def _add_anomalies(self, df: pd.DataFrame) -> None:
        """
        添加异常数据用于测试清洗功能

        Args:
            df: 要修改的DataFrame
        """
        n_anomalies = int(len(df) * self.anomaly_ratio)
        if n_anomalies == 0:
            return

        self.logger.debug(f"添加 {n_anomalies} 条异常数据")

        # 先将列转换为可以容纳异常值的类型
        df['年龄'] = df['年龄'].astype(np.float64)
        df['住院天数'] = df['住院天数'].astype(np.float64)
        df['治疗费用'] = df['治疗费用'].astype(np.float64)

        # 添加缺失值
        n_missing = n_anomalies // 4
        if n_missing > 0:
            missing_indices = np.random.choice(df.index, size=n_missing, replace=False)
            n_third = len(missing_indices) // 3
            df.loc[missing_indices[:n_third], '年龄'] = np.nan
            df.loc[missing_indices[n_third:2*n_third], '治疗费用'] = np.nan
            df.loc[missing_indices[2*n_third:], '治愈状态'] = np.nan

        # 添加异常值（住院天数）
        n_outliers = n_anomalies // 4
        if n_outliers > 0:
            outlier_indices = np.random.choice(df.index, size=n_outliers, replace=False)
            df.loc[outlier_indices, '住院天数'] = np.random.choice(
                [400, 500, 600],
                size=len(outlier_indices)
            )

        # 添加逻辑错误
        n_logic = n_anomalies // 4
        if n_logic > 0:
            logic_indices = np.random.choice(df.index, size=n_logic, replace=False)
            for idx in logic_indices:
                if df.loc[idx, '住院天数'] < 3:
                    df.loc[idx, '治愈状态'] = '死亡'

        # 添加极端治疗费用
        n_extreme = n_anomalies // 4
        if n_extreme > 0:
            extreme_indices = np.random.choice(df.index, size=n_extreme, replace=False)
            df.loc[extreme_indices, '治疗费用'] = np.random.choice(
                [0.01, 999999],
                size=len(extreme_indices)
            )

    def _optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        优化DataFrame数据类型以减少内存占用

        Args:
            df: 原始DataFrame

        Returns:
            优化后的DataFrame
        """
        # 对于可能包含NaN的列，使用nullable类型或保持float
        # 年龄：使用Int64（nullable整数类型）
        if df['年龄'].dtype != 'Int64':
            df['年龄'] = df['年龄'].astype('Int64')

        # 住院天数：使用Int64（nullable整数类型）
        if df['住院天数'].dtype != 'Int64':
            df['住院天数'] = df['住院天数'].astype('Int64')

        # 将费用转为float32
        if df['治疗费用'].dtype != np.float32:
            df['治疗费用'] = df['治疗费用'].astype(np.float32)

        return df
