"""Memory-safe chunked queryset iteration utility."""
from collections.abc import Iterator

from django.db.models import QuerySet


def chunked_queryset_iterator(queryset: QuerySet, chunk_size: int = 200) -> Iterator:
    """Iterate large querysets in bounded chunks without caching full result sets."""
    yield from queryset.iterator(chunk_size=chunk_size)
