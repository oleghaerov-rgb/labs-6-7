import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from access import connect
from admin import Editor
from app import Registry


class InterfaceTest(unittest.TestCase):
    def test_live_permissions_and_buttons(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.sqlite3"
            root = tk.Tk()
            root.withdraw()
            db = connect(path)
            admin_db = connect(path)
            try:
                view = Registry(root, db)
                panel = Editor(tk.Toplevel(root), admin_db)
                self.assertFalse(view.buttons.winfo_children())
                view.person.current(1)
                view.refresh()
                self.assertEqual(view.table.get_children(), ("101","102","103"))
                self.assertEqual(view.buttons.winfo_children()[0]["text"], "Взять в работу")
                panel.fields[2][0].current(1)
                panel.save()
                view.watch()
                self.assertEqual(view.table.get_children(), ("106","107","108"))
                panel.switches[3].set(0)
                panel.toggle(3)
                view.watch()
                self.assertFalse(view.buttons.winfo_children())
                view.person.current(2)
                view.refresh()
                self.assertEqual(view.buttons.winfo_children()[0]["text"], "Подтвердить")
                view.buttons.winfo_children()[0].invoke()
                self.assertEqual(view.table.get_children(), ("107",))
            finally:
                root.destroy()
                db.close()
                admin_db.close()
