"""Custom exception classes used across the ezweb library."""


class EzWebException(Exception):
    """Base exception for all ezweb-related errors."""


class InvalidURLException(EzWebException):
    """Raised when a given URL is malformed or invalid."""


class RequestFailedException(EzWebException):
    """Raised when an HTTP request fails or returns an error status."""


class ParseException(EzWebException):
    """Raised when HTML content cannot be parsed correctly."""
