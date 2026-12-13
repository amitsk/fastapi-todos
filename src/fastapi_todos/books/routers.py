import httpx2
from fastapi import APIRouter, HTTPException

from .api import BooksApi
from .models import Book

books_router = APIRouter()
books_api = BooksApi()


@books_router.get("/{isbn}")
async def get_book(isbn: str) -> Book:
    try:
        book = await books_api.fetch_book_details(isbn)
        if book is None:
            raise HTTPException(404, "Book not found")
        return Book.model_validate(book)
    except httpx2.TimeoutException as exc:
        raise HTTPException(504, "Open Library timed out") from exc
    except (httpx2.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Invalid response from Open Library") from exc
