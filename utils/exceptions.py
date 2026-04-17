"""
Custom exception classes for medical analysis system.
Provides hierarchical exception handling for business logic.
"""


class MedicalAnalysisError(Exception):
    """Base exception class for all medical analysis errors."""

    def __init__(self, message: str = "An error occurred in medical analysis system"):
        """
        Initialize base exception.

        Args:
            message: Error message
        """
        self.message = message
        super().__init__(self.message)


class DataGenerationError(MedicalAnalysisError):
    """Exception raised during data generation process."""

    def __init__(self, message: str = "Failed to generate medical data"):
        super().__init__(message)


class DataCleanError(MedicalAnalysisError):
    """Exception raised during data cleaning process."""

    def __init__(self, message: str = "Failed to clean medical data"):
        super().__init__(message)


class DataAnalysisError(MedicalAnalysisError):
    """Exception raised during data analysis process."""

    def __init__(self, message: str = "Failed to analyze medical data"):
        super().__init__(message)


class DataVisualizationError(MedicalAnalysisError):
    """Exception raised during data visualization process."""

    def __init__(self, message: str = "Failed to visualize medical data"):
        super().__init__(message)


class ValidationError(MedicalAnalysisError):
    """Exception raised when parameter validation fails."""

    def __init__(self, message: str = "Parameter validation failed", param: str = None):
        """
        Initialize validation error.

        Args:
            message: Error message
            param: Name of the parameter that failed validation
        """
        if param:
            message = f"Validation failed for parameter '{param}': {message}"
        super().__init__(message)
        self.param = param


class ConfigurationError(MedicalAnalysisError):
    """Exception raised when configuration loading fails."""

    def __init__(self, message: str = "Failed to load configuration", config_key: str = None):
        """
        Initialize configuration error.

        Args:
            message: Error message
            config_key: Configuration key that caused the error
        """
        if config_key:
            message = f"Configuration error for key '{config_key}': {message}"
        super().__init__(message)
        self.config_key = config_key


class FileOperationError(MedicalAnalysisError):
    """Exception raised when file operations fail."""

    def __init__(self, message: str = "File operation failed", file_path: str = None):
        """
        Initialize file operation error.

        Args:
            message: Error message
            file_path: Path of the file that caused the error
        """
        if file_path:
            message = f"File operation failed for '{file_path}': {message}"
        super().__init__(message)
        self.file_path = file_path
