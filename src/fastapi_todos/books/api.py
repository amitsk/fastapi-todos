from collections.abc import Mapping
from typing import Any

import httpx2

# https://openlibrary.org/api/books?bibkeys=ISBN%3A0201558025&format=json&jscmd=data
BASE_URL = "https://openlibrary.org/api/books"


class BooksApi:
    def __init__(self, transport: httpx2.AsyncBaseTransport | None = None) -> None:
        self.transport = transport

    books_timeout = httpx2.Timeout(10.0)

    async def fetch_book_details(self, isbn: str) -> Mapping[str, Any] | None:
        book_params = {"bibkeys": f"ISBN:{isbn}", "format": "json", "jscmd": "data"}
        async with httpx2.AsyncClient(
            timeout=self.books_timeout, http2=True, transport=self.transport
        ) as client:
            resp = await client.get(BASE_URL, params=book_params)
            resp.raise_for_status()
            payload = resp.json()
            if not isinstance(payload, dict):
                raise ValueError("Invalid Open Library response")
            key = f"ISBN:{isbn}"
            if key not in payload:
                return None
            book = payload[key]
            if not isinstance(book, dict):
                raise ValueError("Invalid book record")
            return {**book, "isbn": isbn}
