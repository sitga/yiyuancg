"""
医疗数据生成模块
负责生成模拟的患者就诊数据，支持大数据量的向量化生成
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from core.base import BaseProcessor
from utils.exceptions import DataGenerateError, ValidationError
from utils.validators import validate_positive_integer, validate_random_seed


class MedicalDataGenerator(BaseProcessor):
    """
    医疗数据生成器
    
    负责生成模拟的患者就诊数据，包括患者ID、年龄、性别、科室、
    疾病诊断、治疗费用、住院天数、治愈状态、就诊日期等字段。
    
    使用向量化操作优化大数据量场景下的生成效率。
    
    Attributes:
        n_records: 生成记录数
        random_seed: 随机种子
        config: 配置字典
    """
    
    def __init__(
        self,
        n_records: int = 20000,
        random_seed: int = 42,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据生成器
        
        Args:
            n_records: 生成记录数，默认20000
            random_seed: 随机种子，默认42
            config: 配置字典，可选
        
        Raises:
            ValidationError: 参数校验失败时抛出
        """
        super().__init__(config)
        
        self.n_records = validate_positive_integer(n_records, "n_records", min_value=1)
        self.random_seed = validate_random_seed(random_seed)
        
        np.random.seed(self.random_seed)
        
        self._init_data_dictionaries()
    
    def _init_data_dictionaries(self) -> None:
        """初始化数据字典，从配置或默认值加载"""
        if self.config:
            dept_config = self.config.get("departments", {})
            self.departments = dept_config.get("list", self._default_departments())
            self.dept_probs = dept_config.get("probabilities", self._default_dept_probs())
            
            self.diseases = self.config.get("diseases", self._default_diseases())
            self.age_dist = self.config.get("age_distribution", self._default_age_dist())
            self.gender_dist = self.config.get("gender_distribution", self._default_gender_dist())
            self.hospital_days_config = self.config.get("hospital_days", self._default_hospital_days())
            self.cost_config = self.config.get("treatment_cost", self._default_cost_config())
            self.cure_config = self.config.get("cure_status", self._default_cure_config())
            
            gen_config = self.config.get("data_generation", {})
            self.start_date = datetime.strptime(
                gen_config.get("start_date", "2023-04-01"), "%Y-%m-%d"
            )
            self.end_date = datetime.strptime(
                gen_config.get("end_date", "2024-03-31"), "%Y-%m-%d"
            )
            self.anomaly_rate = gen_config.get("anomaly_rate", 0.02)
        else:
            self._use_defaults()
    
    def _use_defaults(self) -> None:
        """使用默认配置"""
        self.departments = self._default_departments()
        self.dept_probs = self._default_dept_probs()
        self.diseases = self._default_diseases()
        self.age_dist = self._default_age_dist()
        self.gender_dist = self._default_gender_dist()
        self.hospital_days_config = self._default_hospital_days()
        self.cost_config = self._default_cost_config()
        self.cure_config = self._default_cure_config()
        self.start_date = datetime(2023, 4, 1)
        self.end_date = datetime(2024, 3, 31)
        self.anomaly_rate = 0.02
    
    def _default_departments(self) -> List[str]:
        return ["内科", "外科", "妇产科", "儿科", "骨科", "神经内科", "心血管科", "肿瘤科"]
    
    def _default_dept_probs(self) -> Dict[str, float]:
        return {
            "内科": 0.18, "外科": 0.15, "妇产科": 0.12, "儿科": 0.10,
            "骨科": 0.12, "神经内科": 0.13, "心血管科": 0.12, "肿瘤科": 0.08
        }
    
    def _default_diseases(self) -> Dict[str, List[str]]:
        return {
            "内科": ["高血压", "糖尿病", "肺炎", "胃炎", "支气管炎"],
            "外科": ["阑尾炎", "胆囊炎", "骨折", "创伤", "疝气"],
            "妇产科": ["妊娠高血压", "产后出血", "子宫肌瘤", "卵巢囊肿", "早产"],
            "儿科": ["小儿肺炎", "腹泻", "发热", "哮喘", "手足口病"],
            "骨科": ["腰椎间盘突出", "关节炎", "骨质疏松", "脊柱侧弯", "股骨头坏死"],
            "神经内科": ["脑梗塞", "癫痫", "帕金森", "偏头痛", "神经衰弱"],
            "心血管科": ["冠心病", "心律失常", "心力衰竭", "心肌炎", "动脉硬化"],
            "肿瘤科": ["肺癌", "胃癌", "乳腺癌", "结肠癌", "肝癌"]
        }
    
    def _default_age_dist(self) -> Dict[str, Dict]:
        return {
            "儿科": {"mean": 8, "std": 5, "min_age": 0, "max_age": 14},
            "妇产科": {"mean": 32, "std": 8, "min_age": 18, "max_age": 50},
            "心血管科": {"mean": 65, "std": 12, "min_age": 40, "max_age": 95},
            "肿瘤科": {"mean": 65, "std": 12, "min_age": 40, "max_age": 95},
            "default": {"mean": 45, "std": 18, "min_age": 0, "max_age": 100}
        }
    
    def _default_gender_dist(self) -> Dict[str, Dict]:
        return {
            "妇产科": {"gender": "女"},
            "儿科": {"male_prob": 0.55, "female_prob": 0.45},
            "default": {"male_prob": 0.52, "female_prob": 0.48}
        }
    
    def _default_hospital_days(self) -> Dict:
        return {
            "severe_diseases": {
                "list": ["肺癌", "胃癌", "肝癌", "脑梗塞", "冠心病"],
                "base_days": 5, "scale": 15
            },
            "surgery_diseases": {
                "list": ["骨折", "阑尾炎", "胆囊炎"],
                "base_days": 3, "scale": 8
            },
            "default": {"base_days": 1, "scale": 5},
            "max_days": 180
        }
    
    def _default_cost_config(self) -> Dict:
        return {
            "severe_diseases": {"list": ["肺癌", "胃癌", "肝癌"], "base_cost": 50000},
            "chronic_diseases": {"list": ["脑梗塞", "冠心病", "骨折"], "base_cost": 20000},
            "surgery_diseases": {"list": ["阑尾炎", "胆囊炎"], "base_cost": 15000},
            "default": {"base_cost": 2000},
            "daily_cost_mean": 2000, "daily_cost_std": 500,
            "random_cost_std": 3000, "min_cost": 500
        }
    
    def _default_cure_config(self) -> Dict:
        return {
            "severe_diseases": {
                "list": ["肺癌", "胃癌", "肝癌", "帕金森"],
                "probabilities": {"治愈": 0.15, "好转": 0.40, "未愈": 0.35, "死亡": 0.10}
            },
            "long_stay": {
                "threshold_days": 30,
                "probabilities": {"治愈": 0.50, "好转": 0.35, "未愈": 0.13, "死亡": 0.02}
            },
            "default": {
                "probabilities": {"治愈": 0.70, "好转": 0.25, "未愈": 0.04, "死亡": 0.01}
            }
        }
    
    def validate(self) -> bool:
        """
        校验生成器配置
        
        Returns:
            bool: 校验是否通过
        
        Raises:
            ValidationError: 校验失败时抛出
        """
        if self.n_records <= 0:
            raise ValidationError(f"记录数必须为正整数，当前值: {self.n_records}")
        
        if not self.departments:
            raise ValidationError("科室列表不能为空")
        
        if not self.diseases:
            raise ValidationError("疾病字典不能为空")
        
        return True
    
    def run(self) -> pd.DataFrame:
        """
        执行数据生成
        
        Returns:
            pd.DataFrame: 生成的患者就诊数据
        
        Raises:
            DataGenerateError: 数据生成失败时抛出
        """
        self._log_start("数据生成")
        
        try:
            self.validate()
            df = self._generate_vectorized()
            self._add_anomalies(df)
            self._result = df
            self._log_complete(f"数据生成完成，共 {len(df)} 条记录")
            return df
        except ValidationError:
            raise
        except Exception as e:
            self._log_error("数据生成", e)
            raise DataGenerateError(f"数据生成失败: {e}")
    
    def _generate_vectorized(self) -> pd.DataFrame:
        """
        使用向量化操作生成数据，优化大数据量场景性能
        
        Returns:
            pd.DataFrame: 生成的数据框
        """
        n = self.n_records
        probs = [self.dept_probs.get(d, 0.1) for d in self.departments]
        probs = np.array(probs) / sum(probs)
        
        departments = np.random.choice(self.departments, size=n, p=probs)
        
        patient_ids = np.array([f"P{str(i+1).zfill(6)}" for i in range(n)])
        
        ages = self._generate_ages_vectorized(departments)
        
        genders = self._generate_genders_vectorized(departments)
        
        diseases = self._generate_diseases_vectorized(departments)
        
        date_range = (self.end_date - self.start_date).days
        random_days = np.random.randint(0, date_range + 1, size=n)
        visit_dates = [self.start_date + timedelta(days=int(d)) for d in random_days]
        
        hospital_days = self._generate_hospital_days_vectorized(diseases)
        
        treatment_costs = self._generate_costs_vectorized(diseases, hospital_days)
        
        cure_statuses = self._generate_cure_statuses_vectorized(diseases, hospital_days)
        
        df = pd.DataFrame({
            "患者ID": patient_ids,
            "年龄": ages.astype(np.int32),
            "性别": genders,
            "就诊科室": departments,
            "疾病诊断": diseases,
            "治疗费用": np.round(treatment_costs, 2).astype(np.float64),
            "住院天数": hospital_days.astype(np.int32),
            "治愈状态": cure_statuses,
            "就诊日期": visit_dates
        })
        
        return df
    
    def _generate_ages_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        向量化生成年龄数据
        
        Args:
            departments: 科室数组
        
        Returns:
            np.ndarray: 年龄数组
        """
        n = len(departments)
        ages = np.zeros(n, dtype=np.int32)
        
        for dept in np.unique(departments):
            mask = departments == dept
            count = mask.sum()
            
            if dept in self.age_dist:
                config = self.age_dist[dept]
            else:
                config = self.age_dist["default"]
            
            mean = config["mean"]
            std = config["std"]
            min_age = config["min_age"]
            max_age = config["max_age"]
            
            dept_ages = np.random.normal(mean, std, count)
            dept_ages = np.clip(dept_ages, min_age, max_age)
            ages[mask] = dept_ages
        
        return ages
    
    def _generate_genders_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        向量化生成性别数据
        
        Args:
            departments: 科室数组
        
        Returns:
            np.ndarray: 性别数组
        """
        n = len(departments)
        genders = np.empty(n, dtype=object)
        
        for dept in np.unique(departments):
            mask = departments == dept
            
            if dept == "妇产科":
                genders[mask] = "女"
            elif dept == "儿科":
                male_prob = self.gender_dist.get("儿科", {}).get("male_prob", 0.55)
                genders[mask] = np.random.choice(
                    ["男", "女"], size=mask.sum(), p=[male_prob, 1-male_prob]
                )
            else:
                male_prob = self.gender_dist.get("default", {}).get("male_prob", 0.52)
                genders[mask] = np.random.choice(
                    ["男", "女"], size=mask.sum(), p=[male_prob, 1-male_prob]
                )
        
        return genders
    
    def _generate_diseases_vectorized(self, departments: np.ndarray) -> np.ndarray:
        """
        向量化生成疾病诊断数据
        
        Args:
            departments: 科室数组
        
        Returns:
            np.ndarray: 疾病诊断数组
        """
        n = len(departments)
        diseases = np.empty(n, dtype=object)
        
        for dept in np.unique(departments):
            mask = departments == dept
            dept_diseases = self.diseases.get(dept, ["未知疾病"])
            diseases[mask] = np.random.choice(dept_diseases, size=mask.sum())
        
        return diseases
    
    def _generate_hospital_days_vectorized(
        self, diseases: np.ndarray
    ) -> np.ndarray:
        """
        向量化生成住院天数数据
        
        Args:
            diseases: 疾病诊断数组
        
        Returns:
            np.ndarray: 住院天数数组
        """
        n = len(diseases)
        hospital_days = np.zeros(n, dtype=np.int32)
        
        severe_list = self.hospital_days_config["severe_diseases"]["list"]
        severe_base = self.hospital_days_config["severe_diseases"]["base_days"]
        severe_scale = self.hospital_days_config["severe_diseases"]["scale"]
        
        surgery_list = self.hospital_days_config["surgery_diseases"]["list"]
        surgery_base = self.hospital_days_config["surgery_diseases"]["base_days"]
        surgery_scale = self.hospital_days_config["surgery_diseases"]["scale"]
        
        default_base = self.hospital_days_config["default"]["base_days"]
        default_scale = self.hospital_days_config["default"]["scale"]
        
        max_days = self.hospital_days_config["max_days"]
        
        severe_mask = np.isin(diseases, severe_list)
        surgery_mask = np.isin(diseases, surgery_list) & ~severe_mask
        default_mask = ~severe_mask & ~surgery_mask
        
        severe_count = severe_mask.sum()
        if severe_count > 0:
            hospital_days[severe_mask] = np.clip(
                np.random.exponential(severe_scale, severe_count).astype(np.int32) + severe_base,
                1, max_days
            )
        
        surgery_count = surgery_mask.sum()
        if surgery_count > 0:
            hospital_days[surgery_mask] = np.clip(
                np.random.exponential(surgery_scale, surgery_count).astype(np.int32) + surgery_base,
                1, max_days
            )
        
        default_count = default_mask.sum()
        if default_count > 0:
            hospital_days[default_mask] = np.clip(
                np.random.exponential(default_scale, default_count).astype(np.int32) + default_base,
                1, max_days
            )
        
        return hospital_days
    
    def _generate_costs_vectorized(
        self, diseases: np.ndarray, hospital_days: np.ndarray
    ) -> np.ndarray:
        """
        向量化生成治疗费用数据
        
        Args:
            diseases: 疾病诊断数组
            hospital_days: 住院天数数组
        
        Returns:
            np.ndarray: 治疗费用数组
        """
        n = len(diseases)
        base_costs = np.full(n, self.cost_config["default"]["base_cost"], dtype=np.float64)
        
        severe_list = self.cost_config["severe_diseases"]["list"]
        severe_cost = self.cost_config["severe_diseases"]["base_cost"]
        chronic_list = self.cost_config["chronic_diseases"]["list"]
        chronic_cost = self.cost_config["chronic_diseases"]["base_cost"]
        surgery_list = self.cost_config["surgery_diseases"]["list"]
        surgery_cost = self.cost_config["surgery_diseases"]["base_cost"]
        
        base_costs[np.isin(diseases, severe_list)] = severe_cost
        base_costs[np.isin(diseases, chronic_list)] = chronic_cost
        base_costs[np.isin(diseases, surgery_list)] = surgery_cost
        
        daily_mean = self.cost_config["daily_cost_mean"]
        daily_std = self.cost_config["daily_cost_std"]
        random_std = self.cost_config["random_cost_std"]
        min_cost = self.cost_config["min_cost"]
        
        daily_costs = np.random.normal(daily_mean, daily_std, n)
        random_costs = np.random.normal(0, random_std, n)
        
        treatment_costs = base_costs + hospital_days * daily_costs + random_costs
        treatment_costs = np.maximum(treatment_costs, min_cost)
        
        return treatment_costs
    
    def _generate_cure_statuses_vectorized(
        self, diseases: np.ndarray, hospital_days: np.ndarray
    ) -> np.ndarray:
        """
        向量化生成治愈状态数据
        
        Args:
            diseases: 疾病诊断数组
            hospital_days: 住院天数数组
        
        Returns:
            np.ndarray: 治愈状态数组
        """
        n = len(diseases)
        cure_statuses = np.empty(n, dtype=object)
        
        severe_list = self.cure_config["severe_diseases"]["list"]
        severe_probs = self.cure_config["severe_diseases"]["probabilities"]
        threshold = self.cure_config["long_stay"]["threshold_days"]
        long_probs = self.cure_config["long_stay"]["probabilities"]
        default_probs = self.cure_config["default"]["probabilities"]
        
        status_options = ["治愈", "好转", "未愈", "死亡"]
        
        severe_mask = np.isin(diseases, severe_list)
        long_stay_mask = (hospital_days > threshold) & ~severe_mask
        default_mask = ~severe_mask & ~long_stay_mask
        
        severe_probs_arr = [severe_probs[s] for s in status_options]
        long_probs_arr = [long_probs[s] for s in status_options]
        default_probs_arr = [default_probs[s] for s in status_options]
        
        severe_count = severe_mask.sum()
        if severe_count > 0:
            cure_statuses[severe_mask] = np.random.choice(
                status_options, size=severe_count, p=severe_probs_arr
            )
        
        long_count = long_stay_mask.sum()
        if long_count > 0:
            cure_statuses[long_stay_mask] = np.random.choice(
                status_options, size=long_count, p=long_probs_arr
            )
        
        default_count = default_mask.sum()
        if default_count > 0:
            cure_statuses[default_mask] = np.random.choice(
                status_options, size=default_count, p=default_probs_arr
            )
        
        return cure_statuses
    
    def _add_anomalies(self, df: pd.DataFrame) -> None:
        """
        添加异常数据用于测试清洗功能
        
        Args:
            df: 原始数据框，会被原地修改
        """
        n_anomalies = int(len(df) * self.anomaly_rate)
        
        if n_anomalies == 0:
            return
        
        n_missing = n_anomalies // 4
        n_outliers = n_anomalies // 4
        n_logic_errors = n_anomalies // 4
        n_extreme_costs = n_anomalies // 4
        
        all_indices = df.index.to_numpy()
        
        if n_missing > 0:
            missing_indices = np.random.choice(all_indices, size=n_missing, replace=False)
            third = n_missing // 3
            df.loc[missing_indices[:third], "年龄"] = np.nan
            df.loc[missing_indices[third:2*third], "治疗费用"] = np.nan
            df.loc[missing_indices[2*third:], "治愈状态"] = np.nan
        
        remaining_indices = np.setdiff1d(all_indices, missing_indices) if n_missing > 0 else all_indices
        
        if n_outliers > 0 and len(remaining_indices) > 0:
            outlier_indices = np.random.choice(
                remaining_indices, size=min(n_outliers, len(remaining_indices)), replace=False
            )
            outlier_values = np.random.choice([400, 500, 600], size=len(outlier_indices))
            for idx, val in zip(outlier_indices, outlier_values):
                df.loc[idx, "住院天数"] = int(val)
            remaining_indices = np.setdiff1d(remaining_indices, outlier_indices)
        
        if n_logic_errors > 0 and len(remaining_indices) > 0:
            logic_indices = np.random.choice(
                remaining_indices, size=min(n_logic_errors, len(remaining_indices)), replace=False
            )
            short_stay_mask = df.loc[logic_indices, "住院天数"] < 3
            short_stay_indices = logic_indices[short_stay_mask]
            if len(short_stay_indices) > 0:
                df.loc[short_stay_indices, "治愈状态"] = "死亡"
            remaining_indices = np.setdiff1d(remaining_indices, logic_indices)
        
        if n_extreme_costs > 0 and len(remaining_indices) > 0:
            extreme_indices = np.random.choice(
                remaining_indices, size=min(n_extreme_costs, len(remaining_indices)), replace=False
            )
            df.loc[extreme_indices, "治疗费用"] = np.random.choice([0.01, 999999], size=len(extreme_indices))
