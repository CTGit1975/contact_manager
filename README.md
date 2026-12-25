# Contact Manager

A dependency-free Python command-line contact manager.

## Run

```powershell
cd "$env:USERPROFILE\OneDrive\Documents\contact-manager"
python .\contact_manager.py --help
```

## Commands

```powershell
python .\contact_manager.py add "Ada Lovelace" --phone "555-0100" --email "ada@example.com"
python .\contact_manager.py list
python .\contact_manager.py search "Ada"
python .\contact_manager.py update 1 --name "Ada Byron" --email "ada.byron@example.com"
python .\contact_manager.py delete 1
```

Contacts are stored in `contacts.json` beside the application.

## Test

```powershell
python -m unittest -v
```

## Web application

```powershell
python .\web_app.py
```

Open http://127.0.0.1:8000.
