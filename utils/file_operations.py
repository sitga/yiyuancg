"""
File operation utilities for medical analysis system.
Provides safe file I/O operations with proper error handling.
"""

import os
from typing import Any, Optional

import pandas as pd
import matplotlib.pyplot as plt

from .exceptions import FileOperationError
from .logger import get_logger

logger = get_logger(__name__)


def save_dataframe_to_csv(
    df: pd.DataFrame,
    file_path: str,
    index: bool = False,
    encoding: str = "utf-8-sig",
    **kwargs: Any
) -> None:
    """
    Save DataFrame to CSV file with error handling.

    Args:
        df: DataFrame to save
        file_path: Output file path
        index: Whether to include index column
        encoding: File encoding
        **kwargs: Additional arguments for pandas to_csv

    Raises:
        FileOperationError: If saving fails
    """
    try:
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        df.to_csv(file_path, index=index, encoding=encoding, **kwargs)
        logger.info(f"Successfully saved data to {file_path}")

    except IOError as e:
        raise FileOperationError(
            f"Failed to save CSV file: {str(e)}",
            file_path
        ) from e


def save_figure(
    fig: plt.Figure,
    file_path: str,
    dpi: int = 150,
    bbox_inches: str = "tight",
    facecolor: str = "white",
    **kwargs: Any
) -> None:
    """
    Save matplotlib figure to file with error handling.

    Args:
        fig: Matplotlib figure to save
        file_path: Output file path
        dpi: Resolution in dots per inch
        bbox_inches: Bounding box setting
        facecolor: Background color
        **kwargs: Additional arguments for savefig

    Raises:
        FileOperationError: If saving fails
    """
    try:
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        fig.savefig(
            file_path,
            dpi=dpi,
            bbox_inches=bbox_inches,
            facecolor=facecolor,
            **kwargs
        )
        logger.info(f"Successfully saved figure to {file_path}")

    except IOError as e:
        raise FileOperationError(
            f"Failed to save figure: {str(e)}",
            file_path
        ) from e


def load_csv_to_dataframe(
    file_path: str,
    encoding: str = "utf-8-sig",
    **kwargs: Any
) -> pd.DataFrame:
    """
    Load CSV file into DataFrame with error handling.

    Args:
        file_path: Input file path
        encoding: File encoding
        **kwargs: Additional arguments for pandas read_csv

    Returns:
        Loaded DataFrame

    Raises:
        FileOperationError: If loading fails
    """
    if not os.path.exists(file_path):
        raise FileOperationError(
            "File does not exist",
            file_path
        )

    try:
        df = pd.read_csv(file_path, encoding=encoding, **kwargs)
        logger.info(f"Successfully loaded data from {file_path}")
        return df

    except IOError as e:
        raise FileOperationError(
            f"Failed to load CSV file: {str(e)}",
            file_path
        ) from e
