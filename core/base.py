"""
核心基类模块
定义数据处理器的抽象基类，提供统一的接口规范
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import pandas as pd

from utils.logger import get_logger


class BaseProcessor(ABC):
    """
    数据处理器抽象基类
    
    所有数据处理类（生成器、清洗器、分析器、可视化器）都应继承此类，
    实现统一的接口规范，确保代码结构的一致性和可扩展性。
    
    Attributes:
        config: 配置字典
        logger: 日志记录器
        _result: 处理结果
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化基类
        
        Args:
            config: 配置字典，可选
        """
        self.config = config or {}
        self.logger = get_logger()
        self._result: Any = None
    
    @abstractmethod
    def run(self) -> Any:
        """
        执行主要处理逻辑的抽象方法
        
        子类必须实现此方法，定义具体的处理流程。
        
        Returns:
            Any: 处理结果
        """
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """
        校验处理前置条件的抽象方法
        
        子类必须实现此方法，定义具体的校验逻辑。
        
        Returns:
            bool: 校验是否通过
        
        Raises:
            ValidationError: 校验失败时抛出
        """
        pass
    
    def get_result(self) -> Any:
        """
        获取处理结果
        
        Returns:
            Any: 处理结果
        """
        return self._result
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """
        设置配置
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.logger.debug("配置已更新")
    
    def _log_start(self, task_name: str) -> None:
        """
        记录任务开始日志
        
        Args:
            task_name: 任务名称
        """
        self.logger.info(f"开始执行: {task_name}")
    
    def _log_complete(self, task_name: str) -> None:
        """
        记录任务完成日志
        
        Args:
            task_name: 任务名称
        """
        self.logger.info(f"执行完成: {task_name}")
    
    def _log_error(self, task_name: str, error: Exception) -> None:
        """
        记录错误日志
        
        Args:
            task_name: 任务名称
            error: 异常对象
        """
        self.logger.error(f"执行失败: {task_name}, 错误: {str(error)}")
