"""Отдельное окно для настройки учебного стенда."""
import tkinter as tk
from tkinter import ttk

from access import connect
from app import BG, BLUE, MUTED, label, theme


class Editor:
    def __init__(self, root, db):
        self.db = db
        root.title("Настройка доступа  •  ABAC")
        theme(root)
        main = tk.Frame(root, bg=BG)
        main.pack(padx=24, pady=20, fill="both", expand=True)
        label(main, "Карточка сотрудника", 16, bold=True).pack(anchor="w")
        self.fields = []
        for title, table in [("Сотрудник","employees"), ("Роль","roles"),
                             ("Отдел","departments"), ("Район","districts")]:
            row = tk.Frame(main, bg=BG)
            row.pack(fill="x", pady=4)
            label(row, title, 11, MUTED).pack(side="left")
            choices = dict(db.execute(f"SELECT id,name FROM {table} ORDER BY id"))
            if table in ("departments", "districts"):
                choices[None] = "Не задан"
            box = ttk.Combobox(row, state="readonly", width=28, values=list(choices.values()))
            box.pack(side="right")
            self.fields.append((box, list(choices)))
        person = self.fields[0][0]
        person.bind("<<ComboboxSelected>>", self.load)
        person.current(1 if len(self.fields[0][1]) > 1 else 0)
        self.notice = label(main, "", 10, BLUE)
        self.notice.pack(fill="x")
        ttk.Button(main, text="Сохранить сотрудника", style="Primary.TButton",
                   command=self.save).pack(fill="x")
        label(main, "Правила для всех сотрудников", 14, bold=True).pack(anchor="w", pady=(20, 6))
        self.switches = {}
        for rule in db.execute("""
            SELECT p.id,r.name,a.label,p.enabled FROM policies p
            JOIN roles r ON r.id=p.role_id JOIN actions a ON a.id=p.action_id ORDER BY p.id
        """):
            key = rule["id"]
            self.switches[key] = tk.IntVar(value=rule["enabled"])
            tk.Checkbutton(main, bg=BG, activebackground=BG,
                           text=f"{rule['name']}   /   {rule['label']}",
                           variable=self.switches[key], command=lambda k=key: self.toggle(k)
                           ).pack(anchor="w")
        label(main, "Галочки меняют права сразу.", 10, MUTED).pack(anchor="w", pady=6)
        self.load()

    def values(self):
        return [keys[box.current()] for box, keys in self.fields]

    def load(self, event=None):
        row = self.db.execute("SELECT role_id,department_id,district_id FROM employees WHERE id=?",
                              (self.values()[0],)).fetchone()
        for value, (box, keys) in zip(row, self.fields[1:]):
            box.current(keys.index(value))
        self.notice.config(text="")

    def save(self):
        person, role, department, district = self.values()
        with self.db:
            self.db.execute("UPDATE employees SET role_id=?,department_id=?,district_id=? WHERE id=?",
                            (role, department, district, person))
        self.notice.config(text="Изменения сохранены")

    def toggle(self, key):
        with self.db:
            self.db.execute("UPDATE policies SET enabled=? WHERE id=?", (self.switches[key].get(), key))


if __name__ == "__main__":
    window = tk.Tk()
    Editor(window, connect())
    window.mainloop()
