"""
数据校验工具模块
提供参数校验和数据验证功能
"""

from typing import Any, Optional
import pandas as pd

from utils.exceptions import ValidationError


def validate_positive_integer(
    value: Any,
    param_name: str,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None
) -> int:
    """
    校验参数是否为正整数
    
    Args:
        value: 待校验的值
        param_name: 参数名称，用于错误信息
        min_value: 最小值限制
        max_value: 最大值限制
    
    Returns:
        int: 校验通过的正整数
    
    Raises:
        ValidationError: 参数校验失败时抛出
    """
    if not isinstance(value, int):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"参数 '{param_name}' 必须是整数，当前类型: {type(value)}")
    
    if value <= 0:
        raise ValidationError(f"参数 '{param_name}' 必须是正整数，当前值: {value}")
    
    if min_value is not None and value < min_value:
        raise ValidationError(f"参数 '{param_name}' 不能小于 {min_value}，当前值: {value}")
    
    if max_value is not None and value > max_value:
        raise ValidationError(f"参数 '{param_name}' 不能大于 {max_value}，当前值: {value}")
    
    return value


def validate_random_seed(value: Any) -> int:
    """
    校验随机种子参数
    
    Args:
        value: 待校验的随机种子值
    
    Returns:
        int: 校验通过的随机种子
    
    Raises:
        ValidationError: 参数校验失败时抛出
    """
    if value is None:
        return 42
    
    if not isinstance(value, int):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"随机种子必须是整数，当前类型: {type(value)}")
    
    return value


def validate_dataframe(
    df: Any,
    required_columns: Optional[list] = None,
    check_empty: bool = True
) -> pd.DataFrame:
    """
    校验DataFrame对象
    
    Args:
        df: 待校验的DataFrame
        required_columns: 必需的列名列表
        check_empty: 是否检查空DataFrame
    
    Returns:
        pd.DataFrame: 校验通过的DataFrame
    
    Raises:
        ValidationError: 校验失败时抛出
    """
    if not isinstance(df, pd.DataFrame):
        raise ValidationError(f"输入必须是 pandas.DataFrame，当前类型: {type(df)}")
    
    if check_empty and df.empty:
        raise ValidationError("DataFrame 不能为空")
    
    if required_columns:
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            raise ValidationError(f"DataFrame 缺少必需列: {missing_columns}")
    
    return df


def validate_config(config: dict, required_keys: Optional[list] = None) -> dict:
    """
    校验配置字典
    
    Args:
        config: 待校验的配置字典
        required_keys: 必需的键列表
    
    Returns:
        dict: 校验通过的配置字典
    
    Raises:
        ValidationError: 校验失败时抛出
    """
    if not isinstance(config, dict):
        raise ValidationError(f"配置必须是字典类型，当前类型: {type(config)}")
    
    if required_keys:
        missing_keys = set(required_keys) - set(config.keys())
        if missing_keys:
            raise ValidationError(f"配置缺少必需键: {missing_keys}")
    
    return config
