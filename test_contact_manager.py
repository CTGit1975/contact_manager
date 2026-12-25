import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import contact_manager


class ContactManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "contacts.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_list_search_update_and_delete(self):
        with patch.object(contact_manager, "DATA_FILE", self.data_file):
            contact_manager.add_contact("Ada Lovelace", "555-0100", "ada@example.com")
            contacts = contact_manager.load_contacts()
            self.assertEqual(contacts[0]["name"], "Ada Lovelace")

            contact_manager.update_contact("1", "Ada Byron", None, "ada.byron@example.com")
            updated = contact_manager.load_contacts()[0]
            self.assertEqual(updated["name"], "Ada Byron")
            self.assertEqual(updated["email"], "ada.byron@example.com")

            contact_manager.delete_contact("1")
            self.assertEqual(contact_manager.load_contacts(), [])


if __name__ == "__main__":
    unittest.main()
