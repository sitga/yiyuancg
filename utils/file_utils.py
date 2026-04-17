"""
文件操作工具模块
提供配置加载、文件保存等功能
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml

from utils.exceptions import ConfigLoadError, DataCleanError, DataVisualizeError
from utils.logger import get_logger

logger = get_logger()


def load_config(config_path: str = "config/settings.yaml") -> Dict[str, Any]:
    """
    加载YAML配置文件
    
    Args:
        config_path: 配置文件路径
    
    Returns:
        Dict[str, Any]: 配置字典
    
    Raises:
        ConfigLoadError: 配置文件加载失败时抛出
    """
    try:
        path = Path(config_path)
        if not path.exists():
            raise ConfigLoadError(f"配置文件不存在: {config_path}")
        
        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        
        if config is None:
            raise ConfigLoadError(f"配置文件为空: {config_path}")
        
        logger.info(f"配置文件加载成功: {config_path}")
        return config
    
    except yaml.YAMLError as e:
        logger.error(f"YAML解析错误: {e}")
        raise ConfigLoadError(f"配置文件解析失败: {e}")
    except IOError as e:
        logger.error(f"文件读取错误: {e}")
        raise ConfigLoadError(f"配置文件读取失败: {e}")


def save_csv(
    df,
    filepath: str,
    index: bool = False,
    encoding: str = "utf-8-sig"
) -> bool:
    """
    保存DataFrame到CSV文件
    
    Args:
        df: 要保存的DataFrame
        filepath: 目标文件路径
        index: 是否保存索引
        encoding: 文件编码
    
    Returns:
        bool: 保存是否成功
    
    Raises:
        DataCleanError: 保存失败时抛出
    """
    try:
        ensure_dir(filepath)
        df.to_csv(filepath, index=index, encoding=encoding)
        logger.info(f"数据已保存至: {filepath}")
        return True
    except IOError as e:
        logger.error(f"CSV文件保存失败: {e}")
        raise DataCleanError(f"CSV文件保存失败: {e}")
    except Exception as e:
        logger.error(f"数据保存过程中发生未知错误: {e}")
        raise DataCleanError(f"数据保存失败: {e}")


def save_figure(
    fig,
    filepath: str,
    dpi: int = 150,
    bbox_inches: str = "tight",
    facecolor: str = "white",
    edgecolor: str = "none"
) -> bool:
    """
    保存matplotlib图表到文件
    
    Args:
        fig: matplotlib图表对象
        filepath: 目标文件路径
        dpi: 图像分辨率
        bbox_inches: 边界框设置
        facecolor: 背景色
        edgecolor: 边框色
    
    Returns:
        bool: 保存是否成功
    
    Raises:
        DataVisualizeError: 保存失败时抛出
    """
    try:
        ensure_dir(filepath)
        fig.savefig(
            filepath,
            dpi=dpi,
            bbox_inches=bbox_inches,
            facecolor=facecolor,
            edgecolor=edgecolor
        )
        logger.info(f"图表已保存至: {filepath}")
        return True
    except IOError as e:
        logger.error(f"图表文件保存失败: {e}")
        raise DataVisualizeError(f"图表文件保存失败: {e}")
    except Exception as e:
        logger.error(f"图表保存过程中发生未知错误: {e}")
        raise DataVisualizeError(f"图表保存失败: {e}")


def ensure_dir(filepath: str) -> Path:
    """
    确保文件所在目录存在，不存在则创建
    
    Args:
        filepath: 文件路径
    
    Returns:
        Path: 目录路径对象
    
    Raises:
        OSError: 目录创建失败时抛出
    """
    path = Path(filepath)
    dir_path = path.parent
    
    if not dir_path.exists():
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"创建目录: {dir_path}")
        except OSError as e:
            logger.error(f"目录创建失败: {dir_path}, 错误: {e}")
            raise OSError(f"目录创建失败: {dir_path}")
    
    return dir_path
