"""Custom error classes for the pipeline."""


class PipelineError(Exception):
    """Base pipeline exception."""


class AgentError(PipelineError):
    """Raised when an agent fails."""


class ConfigurationError(PipelineError):
    """Raised on invalid/missing configuration."""


class RetryableError(AgentError):
    """Transient error — agent should retry."""


class PermanentError(AgentError):
    """Non-recoverable error — fail immediately."""


class ModelNotAvailableError(AgentError):
    """AI model not loaded or unavailable."""


class StorageError(PipelineError):
    """Asset storage read/write failure."""


class QualityGateError(PipelineError):
    """Output failed quality gate check."""
