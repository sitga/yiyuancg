"""
自定义异常类模块
定义医疗数据分析系统中使用的所有自定义异常
"""


class MedicalAnalysisError(Exception):
    """医疗数据分析系统基础异常类"""
    
    def __init__(self, message: str = "医疗数据分析系统发生错误"):
        self.message = message
        super().__init__(self.message)
    
    def __str__(self) -> str:
        return self.message


class DataGenerateError(MedicalAnalysisError):
    """数据生成异常"""
    
    def __init__(self, message: str = "数据生成过程中发生错误"):
        super().__init__(message)


class DataCleanError(MedicalAnalysisError):
    """数据清洗异常"""
    
    def __init__(self, message: str = "数据清洗过程中发生错误"):
        super().__init__(message)


class DataAnalyzeError(MedicalAnalysisError):
    """数据分析异常"""
    
    def __init__(self, message: str = "数据分析过程中发生错误"):
        super().__init__(message)


class DataVisualizeError(MedicalAnalysisError):
    """数据可视化异常"""
    
    def __init__(self, message: str = "数据可视化过程中发生错误"):
        super().__init__(message)


class ConfigLoadError(MedicalAnalysisError):
    """配置加载异常"""
    
    def __init__(self, message: str = "配置加载过程中发生错误"):
        super().__init__(message)


class ValidationError(MedicalAnalysisError):
    """参数校验异常"""
    
    def __init__(self, message: str = "参数校验失败"):
        super().__init__(message)
