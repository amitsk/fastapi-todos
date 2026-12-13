import httpx
import pytest
import respx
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


@pytest.mark.asyncio
@respx.mock
async def test_fetch_book_details_success():
    route = respx.get(BASE_URL).mock(
        return_value=httpx.Response(
            200,
            json={f"ISBN:{ISBN}": BOOK_PAYLOAD},
        )
    )

    booksapi = BooksApi()
    book = await booksapi.fetch_book_details(ISBN)

    assert route.called
    assert book is not None
    assert book["title"] == "Concrete mathematics"
    assert book["isbn"] == ISBN


@pytest.mark.asyncio
@respx.mock
async def test_fetch_book_details_not_found():
    respx.get(BASE_URL).mock(return_value=httpx.Response(200, json={}))

    booksapi = BooksApi()
    book = await booksapi.fetch_book_details("0000000000")

    assert book is None


@pytest.mark.parametrize(
    ("upstream", "expected"),
    [
        (httpx.Response(200, json={f"ISBN:{ISBN}": BOOK_PAYLOAD}), 200),
        (httpx.Response(200, json={}), 404),
        (httpx.Response(503), 502),
        (httpx.Response(200, text="invalid"), 502),
        (httpx.Response(200, json={f"ISBN:{ISBN}": {}}), 502),
        (httpx.ConnectError("offline"), 502),
        (httpx.ReadTimeout("slow"), 504),
    ],
)
@respx.mock
def test_book_endpoint(upstream, expected):
    route = respx.get(BASE_URL, params={"bibkeys": f"ISBN:{ISBN}"})
    if isinstance(upstream, Exception):
        route.mock(side_effect=upstream)
    else:
        route.mock(return_value=upstream)
    with TestClient(app) as client:
        response = client.get(f"/books/{ISBN}")
    assert response.status_code == expected
    if expected == 200:
        assert response.json()["title"] == BOOK_PAYLOAD["title"]
        assert response.json()["isbn"] == ISBN
