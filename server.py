import socket  # loob TCP-sokli
import threading  # mitu klienti korraga
from pathlib import Path  # failisüsteemide teede funtionaalsus

HOST = "0.0.0.0"
PORT = 8080

MAX_HEADER_BYTES = 8192
MAX_BODY_BYTES = 1 * 1024 * 1024
WEB_ROOT = Path(__file__).parent.resolve()


def read_headers(conn):
    """Loe kuni HTTP-päise lõpuni."""
    # TODO: Support headers arriving across multiple recv() calls.
    # TODO: Enforce MAX_HEADER_BYTES.
    # TODO: Preserve any body bytes received with the headers.
    pass


def parse_request(header_bytes):
    """Tagasta päringumeetod, sihtmärk, versioon ja päised."""
    # TODO: Parse the request line and headers.
    # TODO: Check the HTTP version and required Host header.
    pass


def read_body(conn, initial_body_bytes, headers):
    """Loe ja tagasta päringu keha."""
    # TODO: For POST, validate Content-Length.
    # TODO: Enforce MAX_BODY_BYTES.
    # TODO: Handle a body that started arriving with the headers.
    pass


def handle_request(conn, request):
    """Töötle päringut, saada vastus."""
    # TODO: Add request handling.
    pass


def send_error(conn, status_code):
    """Saada HTTP veakood."""
    # TODO: Format and send the response.
    pass


def handle_client(conn, address):
    """Tegele kliendiühendusega."""
    try:
        # TODO: Read and parse the request, then handle it.
        pass
    finally:
        conn.close()


def serve(host=HOST, port=PORT):
    """Loo kuulav sokkel ja ühendused klientidega."""
    # TODO: Bind and listen.
    # TODO: Accept connections and dispatch handle_client.
    pass


def get_file_path(target):
    """Map a GET request target to a path inside WEB_ROOT."""
    # TODO: Remove the query string from target.
    # TODO: Map "/" to "/index.html".
    # TODO: Build and resolve the requested path.
    # TODO: Check that the resolved path stays inside WEB_ROOT.
    pass


def read_static_file(path):
    """Return file bytes and a Content-Type, or indicate an error."""
    # TODO: Check that the path exists and is a regular file.
    # TODO: Read the file as bytes.
    # TODO: Determine Content-Type for HTML, CSS, PNG, and JPEG.
    # TODO: Use application/octet-stream for other files.
    pass


def handle_get(conn, target):
    """Serve the requested file or send an appropriate error response."""
    # TODO: Use get_file_path() and read_static_file().
    # TODO: Send 403 for paths outside WEB_ROOT.
    # TODO: Send 404 when the file is missing or not a regular file.
    # TODO: Send the file bytes with the selected Content-Type.
    pass


if __name__ == "__main__":
    serve()
