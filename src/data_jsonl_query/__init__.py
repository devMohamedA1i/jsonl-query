"""Streaming NDJSON querying."""

from .core import aggregate, iter_records, matches, parse_clause, stream_query

__version__ = "0.1.0"
__all__ = ["aggregate", "iter_records", "matches", "parse_clause", "stream_query"]
