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
    # Loome tühja baidiväärtuse
    data = b""
    # Loe andmeid kliendi soklist chunkide kaupa.
    while True:
        chunk = conn.recv(1024)  # Chunki maksimaalne suurus on 1KB (1024 baiti)
        if not chunk:  # Kui ühendus katkeb, tagasta None
            return None
        data += chunk
        marker = data.find(b"\r\n\r\n") # Leiame päise lõpu
        if marker != -1:  # Kui leiti päise lõpp
            header_end = marker + 4  # Päise lõpu algus + 4 baiti (lõpu pikkus)
            if header_end > MAX_HEADER_BYTES:
                return None  # Kui päis on liige suur
            header_bytes = data[:header_end]  # Need on päise andmed
            initial_body_bytes = data[header_end:]  # Pärast päise lõppu on body andmed
            return header_bytes, initial_body_bytes  # Tagastame päise andmed ja body andmed kui neid on
        if len(data) > MAX_HEADER_BYTES:
            return None  # Kui päis on liiga suur


def parse_request(header_bytes):
    """Tagasta päringumeetod, sihtmärk, versioon ja päised."""
    text = header_bytes.decode("ascii")  # Muundame päise andmed ASCII-sse
    lines = text.split("\r\n")  # Murrame päise teksti ridadeks
    request_line = lines[0]  # Esimene rida on alati päringurida
    parts = request_line.split()  # Murrame rea meetodiks, sihtmärgiks ja versiooniks
    if len(parts) != 3:
        return None
    method, target, version = parts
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
    # Loome sokli, paneme kuulama.
    server_socket = socket.socket()
    server_socket.bind((host, port))
    server_socket.listen()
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
