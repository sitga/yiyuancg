"""
日志工具模块

提供统一的日志记录功能，支持控制台和文件双输出。
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from medical_analysis_system.config import get_config


def setup_logger(
    name: str = "medical_analysis",
    level: Optional[int] = None,
    log_file: Optional[str] = None,
    console_output: bool = True,
    file_output: bool = True
) -> logging.Logger:
    """
    配置并返回日志记录器

    Args:
        name: 日志记录器名称
        level: 日志级别，默认从配置读取
        log_file: 日志文件路径，默认从配置读取
        console_output: 是否输出到控制台
        file_output: 是否输出到文件

    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)

    # 避免重复配置
    if logger.handlers:
        return logger

    # 设置日志级别
    if level is None:
        level_name = get_config('logging.level', 'INFO')
        level = getattr(logging, level_name.upper(), logging.INFO)
    logger.setLevel(level)

    # 日志格式
    log_format = get_config(
        'logging.format',
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    date_format = get_config('logging.date_format', '%Y-%m-%d %H:%M:%S')
    formatter = logging.Formatter(log_format, date_format)

    # 控制台处理器
    if console_output and get_config('logging.console_output', True):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # 文件处理器
    if file_output and get_config('logging.file_output', True):
        if log_file is None:
            log_file = get_config('logging.file', 'medical_analysis.log')

        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# 默认日志记录器
default_logger = setup_logger()


def get_logger(name: str = "medical_analysis") -> logging.Logger:
    """获取日志记录器的便捷函数"""
    return logging.getLogger(name)
