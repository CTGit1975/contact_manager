import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional


DATA_FILE = Path(__file__).with_name("contacts.json")


def load_contacts() -> List[Dict[str, str]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as file:
        contacts = json.load(file)
    return contacts if isinstance(contacts, list) else []


def save_contacts(contacts: List[Dict[str, str]]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(contacts, file, indent=2)
        file.write("\n")


def next_id(contacts: List[Dict[str, str]]) -> int:
    return max((int(contact["id"]) for contact in contacts), default=0) + 1


def add_contact(name: str, phone: Optional[str], email: Optional[str]) -> None:
    contacts = load_contacts()
    contact = {
        "id": str(next_id(contacts)),
        "name": name,
        "phone": phone or "",
        "email": email or "",
    }
    contacts.append(contact)
    save_contacts(contacts)
    print(f"Added contact #{contact['id']}: {name}")


def list_contacts() -> None:
    contacts = load_contacts()
    if not contacts:
        print("No contacts found.")
        return
    for contact in contacts:
        print(format_contact(contact))


def format_contact(contact: Dict[str, str]) -> str:
    details = [contact["name"]]
    if contact.get("phone"):
        details.append(f"Phone: {contact['phone']}")
    if contact.get("email"):
        details.append(f"Email: {contact['email']}")
    return f"#{contact['id']} - " + " | ".join(details)


def find_contact(contacts: List[Dict[str, str]], contact_id: str) -> Optional[Dict[str, str]]:
    return next((contact for contact in contacts if contact["id"] == contact_id), None)


def search_contacts(query: str) -> None:
    needle = query.casefold()
    contacts = [
        contact
        for contact in load_contacts()
        if needle in contact["name"].casefold()
        or needle in contact.get("phone", "").casefold()
        or needle in contact.get("email", "").casefold()
    ]
    if not contacts:
        print("No matching contacts found.")
        return
    for contact in contacts:
        print(format_contact(contact))


def update_contact(
    contact_id: str,
    name: Optional[str],
    phone: Optional[str],
    email: Optional[str],
) -> None:
    contacts = load_contacts()
    contact = find_contact(contacts, contact_id)
    if contact is None:
        print(f"Contact #{contact_id} not found.")
        return
    if name is not None:
        contact["name"] = name
    if phone is not None:
        contact["phone"] = phone
    if email is not None:
        contact["email"] = email
    save_contacts(contacts)
    print(f"Updated contact #{contact_id}.")


def delete_contact(contact_id: str) -> None:
    contacts = load_contacts()
    contact = find_contact(contacts, contact_id)
    if contact is None:
        print(f"Contact #{contact_id} not found.")
        return
    contacts.remove(contact)
    save_contacts(contacts)
    print(f"Deleted contact #{contact_id}: {contact['name']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage your contacts.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a contact")
    add_parser.add_argument("name")
    add_parser.add_argument("--phone")
    add_parser.add_argument("--email")

    subparsers.add_parser("list", help="List all contacts")

    search_parser = subparsers.add_parser("search", help="Search contacts")
    search_parser.add_argument("query")

    update_parser = subparsers.add_parser("update", help="Update a contact")
    update_parser.add_argument("id")
    update_parser.add_argument("--name")
    update_parser.add_argument("--phone")
    update_parser.add_argument("--email")

    delete_parser = subparsers.add_parser("delete", help="Delete a contact")
    delete_parser.add_argument("id")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "add":
        add_contact(args.name, args.phone, args.email)
    elif args.command == "list":
        list_contacts()
    elif args.command == "search":
        search_contacts(args.query)
    elif args.command == "update":
        update_contact(args.id, args.name, args.phone, args.email)
    elif args.command == "delete":
        delete_contact(args.id)


if __name__ == "__main__":
    main()
