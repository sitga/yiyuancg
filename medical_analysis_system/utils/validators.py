"""
数据校验工具模块

提供参数校验和数据验证功能。
"""

from typing import Any, Optional, Union
import pandas as pd
import numpy as np


class ValidationError(ValueError):
    """数据校验错误"""
    pass


def validate_positive_integer(
    value: Any,
    name: str = "参数",
    allow_none: bool = False
) -> int:
    """
    校验正整数

    Args:
        value: 待校验值
        name: 参数名称（用于错误提示）
        allow_none: 是否允许None

    Returns:
        校验后的整数值

    Raises:
        ValidationError: 校验失败时抛出
    """
    if value is None and allow_none:
        return value

    if not isinstance(value, (int, np.integer)):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{name}必须是整数，当前值: {value}")

    if value <= 0:
        raise ValidationError(f"{name}必须是正整数，当前值: {value}")

    return value


def validate_integer(
    value: Any,
    name: str = "参数",
    allow_none: bool = False
) -> int:
    """
    校验整数

    Args:
        value: 待校验值
        name: 参数名称
        allow_none: 是否允许None

    Returns:
        校验后的整数值

    Raises:
        ValidationError: 校验失败时抛出
    """
    if value is None and allow_none:
        return value

    if not isinstance(value, (int, np.integer)):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{name}必须是整数，当前值: {value}")

    return value


def validate_dataframe(
    df: Any,
    required_columns: Optional[list] = None,
    name: str = "DataFrame"
) -> pd.DataFrame:
    """
    校验DataFrame

    Args:
        df: 待校验的DataFrame
        required_columns: 必需的列名列表
        name: 对象名称

    Returns:
        校验后的DataFrame

    Raises:
        ValidationError: 校验失败时抛出
    """
    if df is None:
        raise ValidationError(f"{name}不能为None")

    if not isinstance(df, pd.DataFrame):
        raise ValidationError(f"{name}必须是pandas DataFrame")

    if df.empty:
        raise ValidationError(f"{name}不能为空")

    if required_columns:
        missing = set(required_columns) - set(df.columns)
        if missing:
            raise ValidationError(
                f"{name}缺少必需列: {', '.join(missing)}"
            )

    return df


def validate_probability(
    value: Any,
    name: str = "概率"
) -> float:
    """
    校验概率值（0-1之间）

    Args:
        value: 待校验值
        name: 参数名称

    Returns:
        校验后的浮点数值

    Raises:
        ValidationError: 校验失败时抛出
    """
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{name}必须是数值，当前值: {value}")

    if not 0 <= value <= 1:
        raise ValidationError(f"{name}必须在0-1之间，当前值: {value}")

    return value


def validate_range(
    value: Union[int, float],
    min_value: Optional[Union[int, float]] = None,
    max_value: Optional[Union[int, float]] = None,
    name: str = "参数"
) -> Union[int, float]:
    """
    校验数值范围

    Args:
        value: 待校验值
        min_value: 最小值
        max_value: 最大值
        name: 参数名称

    Returns:
        校验后的数值

    Raises:
        ValidationError: 校验失败时抛出
    """
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{name}必须是数值，当前值: {value}")

    if min_value is not None and value < min_value:
        raise ValidationError(
            f"{name}不能小于{min_value}，当前值: {value}"
        )

    if max_value is not None and value > max_value:
        raise ValidationError(
            f"{name}不能大于{max_value}，当前值: {value}"
        )

    return value
