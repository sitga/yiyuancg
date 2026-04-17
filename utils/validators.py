"""
Parameter validation utilities for medical analysis system.
Provides type checking and value validation for function parameters.
"""

from typing import Any, Optional
import pandas as pd
import numpy as np

from .exceptions import ValidationError


def validate_positive_integer(value: Any, param_name: str, min_value: int = 1) -> int:
    """
    Validate that a value is a positive integer.

    Args:
        value: Value to validate
        param_name: Name of the parameter for error messages
        min_value: Minimum allowed value (default: 1)

    Returns:
        Validated integer value

    Raises:
        ValidationError: If value is not a positive integer
    """
    if not isinstance(value, (int, np.integer)):
        raise ValidationError(
            f"must be an integer, got {type(value).__name__}",
            param_name
        )

    if value < min_value:
        raise ValidationError(
            f"must be greater than or equal to {min_value}, got {value}",
            param_name
        )

    return int(value)


def validate_integer(value: Any, param_name: str) -> int:
    """
    Validate that a value is an integer.

    Args:
        value: Value to validate
        param_name: Name of the parameter for error messages

    Returns:
        Validated integer value

    Raises:
        ValidationError: If value is not an integer
    """
    if not isinstance(value, (int, np.integer)):
        raise ValidationError(
            f"must be an integer, got {type(value).__name__}",
            param_name
        )

    return int(value)


def validate_dataframe(df: Any, param_name: str, required_columns: Optional[list] = None) -> pd.DataFrame:
    """
    Validate that a value is a non-empty pandas DataFrame with required columns.

    Args:
        df: Value to validate
        param_name: Name of the parameter for error messages
        required_columns: List of required column names

    Returns:
        Validated DataFrame

    Raises:
        ValidationError: If value is not a valid DataFrame
    """
    if not isinstance(df, pd.DataFrame):
        raise ValidationError(
            f"must be a pandas DataFrame, got {type(df).__name__}",
            param_name
        )

    if df.empty:
        raise ValidationError(
            "DataFrame cannot be empty",
            param_name
        )

    if required_columns:
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValidationError(
                f"missing required columns: {', '.join(missing_columns)}",
                param_name
            )

    return df


def validate_string(value: Any, param_name: str, allowed_values: Optional[list] = None) -> str:
    """
    Validate that a value is a string, optionally checking against allowed values.

    Args:
        value: Value to validate
        param_name: Name of the parameter for error messages
        allowed_values: List of allowed string values

    Returns:
        Validated string

    Raises:
        ValidationError: If value is not a valid string
    """
    if not isinstance(value, str):
        raise ValidationError(
            f"must be a string, got {type(value).__name__}",
            param_name
        )

    if allowed_values and value not in allowed_values:
        raise ValidationError(
            f"must be one of {allowed_values}, got '{value}'",
            param_name
        )

    return value


def validate_range(
    value: float,
    param_name: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None
) -> float:
    """
    Validate that a numeric value falls within a range.

    Args:
        value: Value to validate
        param_name: Name of the parameter for error messages
        min_value: Minimum allowed value (inclusive)
        max_value: Maximum allowed value (inclusive)

    Returns:
        Validated value

    Raises:
        ValidationError: If value is outside the allowed range
    """
    if min_value is not None and value < min_value:
        raise ValidationError(
            f"must be greater than or equal to {min_value}, got {value}",
            param_name
        )

    if max_value is not None and value > max_value:
        raise ValidationError(
            f"must be less than or equal to {max_value}, got {value}",
            param_name
        )

    return value
