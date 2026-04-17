"""
配置模块

本模块负责加载和管理系统配置，支持从YAML文件读取配置参数。
"""

import os
import yaml
from typing import Any, Dict, Optional


class Config:
    """配置管理类"""

    _instance: Optional['Config'] = None
    _config_data: Dict[str, Any] = {}

    def __new__(cls, config_path: Optional[str] = None) -> 'Config':
        """单例模式确保配置只加载一次"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config(config_path)
        return cls._instance

    def _load_config(self, config_path: Optional[str] = None) -> None:
        """加载配置文件"""
        if config_path is None:
            # 默认配置文件路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(current_dir, 'settings.yaml')

        if not os.path.exists(config_path):
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        with open(config_path, 'r', encoding='utf-8') as f:
            self._config_data = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项，支持点号分隔的嵌套键

        Args:
            key: 配置键，如 'data_generation.default_n_records'
            default: 默认值

        Returns:
            配置值或默认值
        """
        keys = key.split('.')
        value = self._config_data

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self._config_data.copy()


# 全局配置实例
config = Config()


# 便捷访问函数
def get_config(key: str, default: Any = None) -> Any:
    """获取配置项的便捷函数"""
    return config.get(key, default)
