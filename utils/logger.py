"""
日志工具模块
提供统一的日志配置和获取功能
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

_loggers = {}


def setup_logger(
    name: str = "medical_analysis",
    log_dir: str = "logs",
    log_file: str = "medical_analysis.log",
    level: int = logging.INFO,
    console_output: bool = True
) -> logging.Logger:
    """
    配置并返回日志记录器
    
    Args:
        name: 日志记录器名称
        log_dir: 日志文件目录
        log_file: 日志文件名
        level: 日志级别
        console_output: 是否输出到控制台
    
    Returns:
        logging.Logger: 配置好的日志记录器
    
    Raises:
        OSError: 创建日志目录或文件失败时抛出
    """
    if name in _loggers:
        return _loggers[name]
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    log_path = Path(log_dir)
    try:
        log_path.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise OSError(f"创建日志目录失败: {log_dir}, 错误: {e}")
    
    file_handler = logging.FileHandler(
        log_path / log_file,
        mode="a",
        encoding="utf-8"
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    _loggers[name] = logger
    return logger


def get_logger(name: str = "medical_analysis") -> logging.Logger:
    """
    获取已配置的日志记录器
    
    Args:
        name: 日志记录器名称
    
    Returns:
        logging.Logger: 日志记录器
    
    Raises:
        ValueError: 日志记录器未初始化时抛出
    """
    if name not in _loggers:
        return setup_logger(name)
    return _loggers[name]
