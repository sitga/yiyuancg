"""
自定义异常模块

定义系统中使用的业务异常类。
"""


class MedicalAnalysisError(Exception):
    """医疗分析系统基础异常类"""

    def __init__(self, message: str = "", error_code: str = ""):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class DataGenerateError(MedicalAnalysisError):
    """数据生成错误"""

    def __init__(self, message: str = "数据生成失败"):
        super().__init__(message, error_code="GEN001")


class DataCleanError(MedicalAnalysisError):
    """数据清洗错误"""

    def __init__(self, message: str = "数据清洗失败"):
        super().__init__(message, error_code="CLN001")


class DataAnalyzeError(MedicalAnalysisError):
    """数据分析错误"""

    def __init__(self, message: str = "数据分析失败"):
        super().__init__(message, error_code="ANL001")


class DataVisualizeError(MedicalAnalysisError):
    """数据可视化错误"""

    def __init__(self, message: str = "数据可视化失败"):
        super().__init__(message, error_code="VIS001")


class ConfigError(MedicalAnalysisError):
    """配置错误"""

    def __init__(self, message: str = "配置错误"):
        super().__init__(message, error_code="CFG001")


class ValidationError(MedicalAnalysisError):
    """数据校验错误"""

    def __init__(self, message: str = "数据校验失败"):
        super().__init__(message, error_code="VAL001")


class FileOperationError(MedicalAnalysisError):
    """文件操作错误"""

    def __init__(self, message: str = "文件操作失败", filepath: str = ""):
        self.filepath = filepath
        msg = f"{message}: {filepath}" if filepath else message
        super().__init__(msg, error_code="FIL001")
