import socket  # loob TCP-sokli
from pathlib import Path  # failisüsteemide teede funtionaalsus

HOST = "127.0.0.1"
PORT = 8080

MAX_HEADER_BYTES = 8192
MAX_BODY_BYTES = 1 * 1024 * 1024
WEB_ROOT = Path(__file__).parent.resolve()


def send_error(conn, status):
    """Saada veakoodid + põhjused."""
    reasons = {
        400: "Bad Request",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        413: "Payload Too Large",
        501: "Not Implemented"
    }
    reason = reasons[status]  # Võtame põhjuse vastavalt veakoodile
    body = f"{status} {reason}\n".encode("utf-8")  # Vormistame utf-8-s keha

    # Paneme paika päise read
    headers = (
        f"HTTP/1.1 {status} {reason}\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"  # Arvutame keha baitide põhjal
        "Connection: close\r\n"
        "\r\n"
    ).encode("ascii")  # Kodeerime ASCII-s

    conn.sendall(headers + body)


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
                send_error(conn, 400)  # Kui päis on liiga suur
                return None
            header_bytes = data[:header_end]  # Need on päise andmed
            initial_body_bytes = data[header_end:]  # Pärast päise lõppu on body andmed
            return header_bytes, initial_body_bytes  # Tagastame päise andmed ja body andmed kui neid on
        if len(data) > MAX_HEADER_BYTES:
            send_error(conn, 400)  # Kui päis on liiga suur
            return None


def parse_request(header_bytes):
    """Tagasta päringumeetod, siht, versioon ja päised."""
    text = header_bytes.decode("ascii")  # Muundame päise andmed ASCII-sse
    lines = text.split("\r\n")  # Murrame päise teksti ridadeks
    request_line = lines[0]  # Esimene rida on alati päringurida
    parts = request_line.split()  # Murrame rea meetodiks, sihiks ja versiooniks
    if len(parts) != 3:
        return None
    method, target, version = parts  # Päringurida

    headers = {}  # Loome päiste ridade sõnastiku
    for line in lines[1:]:  # Read v.a. esimene
        if not line:  # Tühi rida -> päise lõpp
            break
        if ":" not in line:  # Kui koolon puudub
            return None
        name, value = line.split(":", 1)  # Murrab rea osadeks kooloni juures
        headers[name.strip().lower()] = value.strip()  # Lisame sõnastikku (eemaldame ebavajaliku)

    if version != "HTTP/1.1":  # Versioon peab olema HTTP/1.1
        return None
    if not headers.get("host"):  # Kontrollime, et host on olemas
        return None

    return method, target, version, headers


def read_body(conn, initial_body_bytes, headers):
    """Loe ja tagasta päringu keha (POST-funktsiooni korral)."""
    content_length = headers.get("content-length") # Võtame content_length väärtuse
    
    if content_length is None or not content_length.isdigit():  # Kui väärtust pole või kui pole positiivne täisarv
        send_error(conn, 400)
        return None
    content_length = int(content_length)
    if content_length > MAX_BODY_BYTES:  # Kontroll, et pikkus ei ületaks 1 MiB piiri
        send_error(conn, 413)  # 413: content too large
        return None

    body = initial_body_bytes  # Talletame juba saabunud keha baidid muutujas

    if len(body) >= content_length:  # Kui saabunud baite on piisavalt,
        return body[:content_length]  # tagastame lubatud arvu baite.

    while len(body) < content_length:  # Kui pole veel piisavalt baite
        chunk = conn.recv(content_length - len(body))  # Loeme soklist puuduoleva arvu baite

        if not chunk:
            return None  # Ühendus katkes enne, kui kogu keha saabus

        body += chunk  # Lisame baidid kehale

    return body


def handle_request(conn, request, initial_body_bytes):
    """Töötle päringut, saada vastus."""
    method, target, version, headers = request

    # Tükeldatud päringukeha pole toetatud.
    if "transfer-encoding" in headers:
        send_error(conn, 501)
        return

    # GET-päringu vastuse saadab handle_get().
    if method == "GET":
        handle_get(conn, target)
        return

    # POST on lubatud ainult /form aadressile.
    if method == "POST":
        if target != "/form":
            send_error(conn, 405)
            return
    else:
        # Kõik muud meetodid pole toetatud.
        send_error(conn, 501)
        return

    # Loe POST-päringu keha. See võib osaliselt olla juba päistega saabunud.
    body = read_body(conn, initial_body_bytes, headers)
    if body is None:
        return

    # Leia vormi "nimi" väli.
    name_bytes = None  # Nimebaidid olgu esialgu tühjad
    for field in body.split(b"&"):  # Jagame keha "&" juures (nt b"nimi=Kati&vanus=20")
        key, separator, value = field.partition(b"=")  # Jagame võtmeks, võrdusmärgiks ja väärtuseks
        if key == b"nimi":
            name_bytes = value if separator else b""  # Kui on võrdudmärk, salvestame nime väärtuse
            break

    name = None

    if name_bytes is not None:  # Ainult siis, kui name_bytes leiti
        # Dekodeeri vormiväärtus: + tähendab tühikut ja %HH baidi väärtust.
        decoded_bytes = bytearray()
        i = 0

        while i < len(name_bytes):
            if name_bytes[i] == ord("+"):
                decoded_bytes.append(ord(" "))
                i += 1
            elif name_bytes[i] == ord("%"):
                if i + 2 >= len(name_bytes):
                    send_error(conn, 400)
                    return

                try:
                    decoded_bytes.append(int(name_bytes[i + 1:i + 3], 16))
                except ValueError:
                    send_error(conn, 400)
                    return

                i += 3
            else:
                decoded_bytes.append(name_bytes[i])
                i += 1

        # Vormiväärtus peab olema kehtiv UTF-8.
        try:
            name = decoded_bytes.decode("utf-8")  # Dekodeerime tavaliseks sõneks
        except UnicodeDecodeError:
            send_error(conn, 400)
            return

    # Puuduva või tühja nime korral kuva nõutud teade.
    if not name:
        name = "Nimi puudub"

    # Eemalda HTML-i erimärgid, et kasutaja tekst ei muutuks HTML-koodiks.
    safe_name = (
        name.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#x27;")
    )

    # Vormistame vastuse keha ja päise, saadame vastuse baitidena.
    response_body = (
        f"<!doctype html><html><body><p>{safe_name}</p></body></html>"
    ).encode("utf-8")

    response_headers = (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: text/html; charset=utf-8\r\n"
        + f"Content-Length: {len(response_body)}\r\n".encode("ascii")
        + b"Connection: close\r\n"
        + b"\r\n"
    )

    conn.sendall(response_headers + response_body)


def handle_client(conn, address):  # Address jääb hetkel kasutamata, selle anname serve() funktsioonile
    """Tegele kliendiühendusega."""
    try:
        conn.settimeout(10)  # Seame soklile 10-sek ajapiirangu
        result = read_headers(conn)  # Loeme päiseid ühendusest (päringu lugemine)
        if result is None:  # Kui päiseid ei tule
            return
        header_bytes, initial_body_bytes = result  # Pakime baidid lahti

        # Proovime päringut parse'ida
        try:
            request = parse_request(header_bytes)
        except UnicodeDecodeError:  # Vigane ASCII-kodeering
            request = None
        if request is None:
            send_error(conn, 400)
            return

        handle_request(conn, request, initial_body_bytes)  # Töötleme päringut

    # Et aegunud või katkine ühendus ei lõpetaks serveri tööd
    except (socket.timeout, OSError):
        pass

    # Lõpuks sulgeme ühenduse
    finally:
        conn.close()


def serve(host=HOST, port=PORT):
    """Loo kuulav sokkel ja ühendused klientidega."""
    # Loome sokli
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # AF_INET - IPv4 aadressid, SOCK_STREAM - TCP-ühendus

    try:
        while True:
            server_socket.bind((host, port))  # Paneme sokli kuulama. Try-tsükli sees juhuks, kui siin tekib viga
            server_socket.listen()
            conn, address = server_socket.accept()  # Võtame ühenduse vastu, anname üle handle_client() funktsioonile
            handle_client(conn, address)
    finally:
        server_socket.close()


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
