"""
文件操作工具模块

提供文件读写、路径处理等通用功能。
"""

import os
from pathlib import Path
from typing import Any, Optional, Union

import pandas as pd
import matplotlib.pyplot as plt

from medical_analysis_system.utils.logger import get_logger
from medical_analysis_system.utils.exceptions import FileOperationError

logger = get_logger(__name__)


def ensure_dir(path: Union[str, Path]) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        Path对象
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_dataframe(
    df: pd.DataFrame,
    filepath: Union[str, Path],
    index: bool = False,
    encoding: str = 'utf-8-sig',
    **kwargs
) -> str:
    """
    保存DataFrame到CSV文件

    Args:
        df: 要保存的DataFrame
        filepath: 文件路径
        index: 是否保存索引
        encoding: 编码格式
        **kwargs: 其他pandas.to_csv参数

    Returns:
        保存的文件路径

    Raises:
        FileOperationError: 保存失败时抛出
    """
    try:
        filepath = Path(filepath)
        ensure_dir(filepath.parent)

        df.to_csv(filepath, index=index, encoding=encoding, **kwargs)
        logger.info(f"数据已保存至: {filepath}")
        return str(filepath)

    except Exception as e:
        error_msg = f"保存CSV文件失败: {e}"
        logger.error(error_msg)
        raise FileOperationError(error_msg, str(filepath))


def load_dataframe(
    filepath: Union[str, Path],
    encoding: str = 'utf-8',
    **kwargs
) -> pd.DataFrame:
    """
    从CSV文件加载DataFrame

    Args:
        filepath: 文件路径
        encoding: 编码格式
        **kwargs: 其他pandas.read_csv参数

    Returns:
        加载的DataFrame

    Raises:
        FileOperationError: 加载失败时抛出
    """
    try:
        filepath = Path(filepath)

        if not filepath.exists():
            raise FileNotFoundError(f"文件不存在: {filepath}")

        df = pd.read_csv(filepath, encoding=encoding, **kwargs)
        logger.info(f"已从 {filepath} 加载 {len(df)} 条记录")
        return df

    except Exception as e:
        error_msg = f"加载CSV文件失败: {e}"
        logger.error(error_msg)
        raise FileOperationError(error_msg, str(filepath))


def save_figure(
    fig: plt.Figure,
    filepath: Union[str, Path],
    dpi: int = 150,
    bbox_inches: str = 'tight',
    facecolor: str = 'white',
    **kwargs
) -> str:
    """
    保存matplotlib图表

    Args:
        fig: matplotlib Figure对象
        filepath: 保存路径
        dpi: 分辨率
        bbox_inches: 边界设置
        facecolor: 背景色
        **kwargs: 其他savefig参数

    Returns:
        保存的文件路径

    Raises:
        FileOperationError: 保存失败时抛出
    """
    try:
        filepath = Path(filepath)
        ensure_dir(filepath.parent)

        fig.savefig(
            filepath,
            dpi=dpi,
            bbox_inches=bbox_inches,
            facecolor=facecolor,
            edgecolor='none',
            **kwargs
        )
        logger.info(f"图表已保存至: {filepath}")
        return str(filepath)

    except Exception as e:
        error_msg = f"保存图表失败: {e}"
        logger.error(error_msg)
        raise FileOperationError(error_msg, str(filepath))


def get_project_root() -> Path:
    """
    获取项目根目录

    Returns:
        项目根目录Path对象
    """
    current_file = Path(__file__).resolve()
    # 从utils/file_utils.py向上回溯到项目根目录
    return current_file.parent.parent.parent


def get_data_dir() -> Path:
    """
    获取数据目录，不存在则创建

    Returns:
        数据目录Path对象
    """
    data_dir = get_project_root() / 'data'
    return ensure_dir(data_dir)


def get_output_dir() -> Path:
    """
    获取输出目录，不存在则创建

    Returns:
        输出目录Path对象
    """
    output_dir = get_project_root() / 'output'
    return ensure_dir(output_dir)
