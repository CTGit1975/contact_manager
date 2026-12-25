from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

import contact_manager


def page_html(search_query: str = "") -> str:
    contacts = contact_manager.load_contacts()
    needle = search_query.strip().casefold()
    if needle:
        contacts = [
            contact
            for contact in contacts
            if needle in contact["name"].casefold()
            or needle in contact.get("phone", "").casefold()
            or needle in contact.get("email", "").casefold()
        ]

    rows = []
    for contact in contacts:
        contact_id = escape(contact["id"])
        name = escape(contact["name"])
        phone = escape(contact.get("phone", ""))
        email = escape(contact.get("email", ""))
        rows.append(
            f"""
            <tr>
              <td>{contact_id}</td>
              <td>{name}</td>
              <td>{phone}</td>
              <td>{email}</td>
              <td>
                <form method="post" action="/update" class="inline">
                  <input type="hidden" name="id" value="{contact_id}">
                  <input name="name" value="{name}" aria-label="Name" required>
                  <input name="phone" value="{phone}" aria-label="Phone">
                  <input name="email" value="{email}" aria-label="Email">
                  <button type="submit">Update</button>
                </form>
                <form method="post" action="/delete" class="inline">
                  <input type="hidden" name="id" value="{contact_id}">
                  <button type="submit" class="danger">Delete</button>
                </form>
              </td>
            </tr>
            """
        )

    row_html = "\n".join(rows) if rows else '<tr><td colspan="5">No contacts found.</td></tr>'
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Contact Manager</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 1100px; margin: 2rem auto; padding: 0 1rem; }}
    form.inline {{ display: inline-flex; gap: .35rem; align-items: center; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ text-align: left; border-bottom: 1px solid #ddd; padding: .65rem; }}
    input {{ padding: .45rem; }}
    button {{ padding: .45rem .7rem; cursor: pointer; }}
    .danger {{ color: #a40000; }}
  </style>
</head>
<body>
  <h1>Contact Manager</h1>
  <form method="post" action="/add">
    <input name="name" placeholder="Name" aria-label="Name" required>
    <input name="phone" placeholder="Phone" aria-label="Phone">
    <input name="email" placeholder="Email" aria-label="Email">
    <button type="submit">Add Contact</button>
  </form>
  <form method="get" action="/">
    <p><input name="q" value="{escape(search_query)}" placeholder="Search" aria-label="Search">
    <button type="submit">Search</button></p>
  </form>
  <table>
    <thead><tr><th>ID</th><th>Name</th><th>Phone</th><th>Email</th><th>Actions</th></tr></thead>
    <tbody>{row_html}</tbody>
  </table>
</body>
</html>
"""


class ContactRequestHandler(BaseHTTPRequestHandler):
    def send_html(self, html: str, status: int = 200) -> None:
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def redirect(self) -> None:
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/":
            self.send_error(404)
            return
        query = parse_qs(parsed.query).get("q", [""])[0]
        self.send_html(page_html(query))

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        fields = parse_qs(self.rfile.read(length).decode("utf-8"))
        value = lambda key: fields.get(key, [""])[0].strip()
        parsed_path = unquote(urlparse(self.path).path)

        if parsed_path == "/add":
            name = value("name")
            if name:
                contact_manager.add_contact(name, value("phone") or None, value("email") or None)
            self.redirect()
        elif parsed_path == "/update":
            contact_manager.update_contact(
                value("id"),
                value("name") or None,
                value("phone") or None,
                value("email") or None,
            )
            self.redirect()
        elif parsed_path == "/delete":
            contact_manager.delete_contact(value("id"))
            self.redirect()
        else:
            self.send_error(404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), ContactRequestHandler)
    print("Contact Manager running at http://127.0.0.1:8000")
    server.serve_forever()
