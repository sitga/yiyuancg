"""
核心基类模块

定义数据处理器的抽象基类，为数据生成、清洗、分析、可视化提供统一接口。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import pandas as pd

from medical_analysis_system.utils.logger import get_logger
from medical_analysis_system.utils.validators import validate_dataframe


class BaseProcessor(ABC):
    """
    数据处理器抽象基类

    所有数据处理类（生成、清洗、分析、可视化）的基类，
    定义统一的接口规范和通用功能。

    Attributes:
        name: 处理器名称
        config: 配置参数字典
        logger: 日志记录器
    """

    def __init__(
        self,
        name: str = "BaseProcessor",
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化处理器

        Args:
            name: 处理器名称
            config: 配置参数字典
        """
        self.name = name
        self.config = config or {}
        self.logger = get_logger(self.__class__.__name__)
        self._validate_config()

    def _validate_config(self) -> None:
        """
        验证配置参数

        子类可重写此方法添加特定的配置验证逻辑
        """
        pass

    @abstractmethod
    def run(self, data: Optional[Any] = None) -> Any:
        """
        执行处理流程

        Args:
            data: 输入数据

        Returns:
            处理结果

        Raises:
            子类定义的具体异常
        """
        pass

    def validate(self, data: Any) -> bool:
        """
        验证输入数据

        Args:
            data: 待验证的数据

        Returns:
            验证是否通过
        """
        return True

    def log_start(self, message: str = "") -> None:
        """记录开始日志"""
        msg = f"开始{self.name}" if not message else message
        self.logger.info(msg)

    def log_end(self, message: str = "") -> None:
        """记录结束日志"""
        msg = f"完成{self.name}" if not message else message
        self.logger.info(msg)

    def log_progress(self, message: str) -> None:
        """记录进度日志"""
        self.logger.info(message)


class BaseDataProcessor(BaseProcessor):
    """
    数据处理器基类（针对DataFrame）

    专门处理DataFrame类型数据的基类，提供DataFrame相关的通用功能。
    """

    def __init__(
        self,
        name: str = "BaseDataProcessor",
        config: Optional[Dict[str, Any]] = None,
        required_columns: Optional[list] = None
    ):
        """
        初始化数据处理器

        Args:
            name: 处理器名称
            config: 配置参数字典
            required_columns: 必需的列名列表
        """
        super().__init__(name, config)
        self.required_columns = required_columns or []

    def validate(self, data: pd.DataFrame) -> bool:
        """
        验证DataFrame数据

        Args:
            data: 待验证的DataFrame

        Returns:
            验证是否通过

        Raises:
            ValidationError: 验证失败时抛出
        """
        try:
            validate_dataframe(data, self.required_columns, "输入数据")
            return True
        except Exception as e:
            self.logger.error(f"数据验证失败: {e}")
            return False

    def get_data_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        获取DataFrame基本信息

        Args:
            df: DataFrame数据

        Returns:
            包含基本信息的字典
        """
        return {
            '记录数': len(df),
            '列数': len(df.columns),
            '列名': list(df.columns),
            '内存使用(MB)': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
            '数据类型': df.dtypes.to_dict()
        }
