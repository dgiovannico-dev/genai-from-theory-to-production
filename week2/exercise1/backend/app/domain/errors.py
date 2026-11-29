"""Domain / application errors (framework-agnostic)."""


class DomainError(Exception):
    """Base for errors that originate in domain or use-case rules."""


class ChatValidationError(DomainError):
    """The chat turn request violates a domain rule."""


class LlmGatewayError(DomainError):
    """The LLM backend failed or returned an unusable response."""


class AssistantNotFoundError(DomainError):
    """No assistant exists for the given id."""


class AssistantValidationError(DomainError):
    """Assistant create/update payload is invalid."""


class DocumentMissingError(DomainError):
    """The assistant has no uploaded document yet."""
