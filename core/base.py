"""
Core base classes for medical analysis system.
Defines abstract base classes and common interfaces for all processors.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging


class BaseProcessor(ABC):
    """
    Abstract base class for all data processors.
    Defines common interface for data generation, cleaning, analysis, and visualization.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize base processor.

        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.logger = logging.getLogger(self.__class__.__name__)
        self._processing_report: Dict[str, Any] = {}

    @abstractmethod
    def validate(self) -> bool:
        """
        Validate input parameters and data.

        Returns:
            True if validation passes, False otherwise

        Raises:
            ValidationError: If validation fails
        """
        pass

    @abstractmethod
    def run(self) -> Any:
        """
        Execute the main processing logic.

        Returns:
            Processed result (data, analysis results, or None)
        """
        pass

    @property
    def processing_report(self) -> Dict[str, Any]:
        """
        Get processing report dictionary.

        Returns:
            Dictionary containing processing statistics and metrics
        """
        return self._processing_report

    def _add_report_entry(self, key: str, value: Any) -> None:
        """
        Add an entry to the processing report.

        Args:
            key: Entry key
            value: Entry value
        """
        self._processing_report[key] = value

    def __repr__(self) -> str:
        """
        Return string representation of processor.

        Returns:
            Class name string
        """
        return f"{self.__class__.__name__}()"
