class AnalysisError(Exception):
    def __init__(self, message: str, code: str = "ANALYSIS_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)

class LLMServiceError(AnalysisError):
    def __init__(self, message: str = "Failed to generate analysis"):
        super().__init__(message, code="LLM_ERROR")

class NewsServiceError(AnalysisError):
    def __init__(self, message: str = "Failed to fetch news"):
        super().__init__(message, code="NEWS_ERROR")

class RateLimitError(AnalysisError):
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, code="RATE_LIMIT_ERROR")