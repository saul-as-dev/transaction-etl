"""
Custom exceptions for pipeline error handeling.
Makes errors clean and catchable.
"""

class PipeLineError(Exception):
    """Base exception for all pipeline errors"""
    pass

class ExtractionError(PipeLineError):
    """Failed to read from source"""
    pass

class ValidationError(PipeLineError):
    """Data failed business rules"""
    pass

class TransformationError(PipeLineError):
    """Failed during cleaning/transformation"""
    pass

class LoadError(PipeLineError):
    """Failed to write to destination"""
    pass

class QuarentineError(PipeLineError):
    """Failed to save to quarentine"""
    pass

#Usage:
#if not file_path.exists():
#    raise ExtractorError(f"Can not find the file: {file_path}"")

