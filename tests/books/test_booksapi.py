import httpx2
import pytest
from fastapi.testclient import TestClient

from fastapi_todos.books.api import BASE_URL, BooksApi
from fastapi_todos.main import app

ISBN = "0201558025"
BOOK_PAYLOAD = {
    "url": "http://openlibrary.org/books/OL1429049M/Concrete_mathematics",
    "title": "Concrete mathematics",
    "subtitle": "a foundation for computer science",
    "authors": [
        {
            "url": "http://openlibrary.org/authors/OL720958A/Ronald_L._Graham",
            "name": "Ronald L. Graham",
        }
    ],
    "publishers": [{"name": "Addison-Wesley"}],
    "publish_date": "1994",
    "subjects": [
        {
            "name": "Computer science",
            "url": "https://openlibrary.org/subjects/computer_science",
        }
    ],
    "identifiers": {"isbn_10": [ISBN], "openlibrary": ["OL1429049M"]},
}


def mock_books_api(upstream, isbn=ISBN):
    def handle(request):
        assert request.method == "GET"
        assert str(request.url).split("?")[0] == BASE_URL
        assert dict(request.url.params) == {
            "bibkeys": f"ISBN:{isbn}",
            "format": "json",
            "jscmd": "data",
        }
        if isinstance(upstream, Exception):
            raise upstream
        return upstream

    return BooksApi(transport=httpx2.MockTransport(handle))


async def test_fetch_book_details_success():
    booksapi = mock_books_api(httpx2.Response(200, json={f"ISBN:{ISBN}": BOOK_PAYLOAD}))
    book = await booksapi.fetch_book_details(ISBN)

    assert book is not None
    assert book["title"] == "Concrete mathematics"
    assert book["isbn"] == ISBN


async def test_fetch_book_details_not_found():
    booksapi = mock_books_api(httpx2.Response(200, json={}), "0000000000")
    book = await booksapi.fetch_book_details("0000000000")

    assert book is None


@pytest.mark.parametrize(
    ("upstream", "expected"),
    [
        (httpx2.Response(200, json={f"ISBN:{ISBN}": BOOK_PAYLOAD}), 200),
        (httpx2.Response(200, json={}), 404),
        (httpx2.Response(503), 502),
        (httpx2.Response(200, text="invalid"), 502),
        (httpx2.Response(200, json={f"ISBN:{ISBN}": {}}), 502),
        (httpx2.ConnectError("offline"), 502),
        (httpx2.ReadTimeout("slow"), 504),
    ],
)
def test_book_endpoint(upstream, expected, monkeypatch):
    monkeypatch.setattr("fastapi_todos.books.routers.books_api", mock_books_api(upstream))
    with TestClient(app) as client:
        response = client.get(f"/books/{ISBN}")
    assert response.status_code == expected
    if expected == 200:
        assert response.json()["title"] == BOOK_PAYLOAD["title"]
        assert response.json()["isbn"] == ISBN
