import tkinter as tk
from tkinter import messagebox, ttk

from access import connect, perform, visible

INK = "#162C42"
MUTED = "#496078"
BLUE = "#1059B6"
BG = "#F2F5F9"


def theme(root):
    root.configure(bg=BG)
    root.option_add("*Font", "{Segoe UI} 11")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=("Segoe UI", 11), foreground=INK)
    style.configure("TCombobox", padding=6, arrowsize=15)
    style.map("TCombobox", fieldbackground=[("readonly", "white")],
              selectbackground=[("readonly", "white")], selectforeground=[("readonly", INK)])
    style.configure("TButton", padding=(15, 8), background="white", bordercolor="#BAC8D7")
    style.configure("Primary.TButton", background=BLUE, foreground="white", borderwidth=0)
    style.map("Primary.TButton", background=[("pressed", "#103B7B"), ("active", "#144A91")])
    style.configure("Treeview", rowheight=44, background="white", borderwidth=0)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), padding=(6, 9),
                    background="#E1E9F2", foreground=MUTED, relief="flat")
    style.map("Treeview", background=[("selected", "#D7E9FF")],
              foreground=[("selected", "#093F82")])


def label(parent, text, size=11, color=INK, bold=False):
    return tk.Label(parent, text=text, fg=color, bg=parent["bg"], anchor="w",
                    font=("Segoe UI", size, "bold" if bold else "normal"))


class Registry:
    def __init__(self, root, db):
        self.db = db
        self.root = root
        root.title("Городские заявки  •  Учебный стенд ABAC")
        root.geometry("1070x630")
        root.minsize(910, 550)
        theme(root)
        header = tk.Frame(root, bg=INK, padx=26, pady=14)
        header.pack(fill="x")
        label(header, "Городские заявки", 18, "white", True).pack(side="left")
        self.people = dict(db.execute("SELECT id,name FROM employees ORDER BY id"))
        self.person = ttk.Combobox(header, state="readonly", values=list(self.people.values()), width=23)
        self.person.pack(side="right")
        label(header, "Смотреть от имени", 10, "#D3E2F3").pack(side="right", padx=12)
        self.person.current(0)
        self.person.bind("<<ComboboxSelected>>", self.refresh)
        main = tk.Frame(root, bg=BG)
        main.pack(fill="both", expand=True, padx=26, pady=18)
        self.profile = label(main, "", 12, INK, True)
        self.profile.pack(fill="x")
        bar = tk.Frame(main, bg=BG)
        bar.pack(fill="x", pady=(6, 12))
        self.count = label(bar, "", 11, MUTED)
        self.count.pack(side="left")
        ttk.Button(bar, text="Обновить", command=self.refresh).pack(side="right")
        bottom = tk.Frame(main, bg="white", padx=16, pady=12, height=82)
        bottom.pack(side="bottom", fill="x", pady=(12, 0))
        bottom.pack_propagate(False)
        self.buttons = tk.Frame(bottom, bg="white")
        self.buttons.pack(side="right")
        self.selected = label(bottom, "", 12, INK, True)
        self.selected.pack(anchor="w")
        self.hint = label(bottom, "", 10, MUTED)
        self.hint.pack(anchor="w")
        columns = {"№":60, "Работа":280, "Адрес":160, "Вид работ":130, "Район":115, "Статус":145}
        table = self.table = ttk.Treeview(main, columns=list(columns), show="headings", selectmode="browse")
        scroll = ttk.Scrollbar(main, command=table.yview)
        scroll.pack(side="right", fill="y")
        table.configure(yscrollcommand=scroll.set)
        for col, width in columns.items():
            table.heading(col, text=col, anchor="w")
            table.column(col, width=width, minwidth=45, anchor="w")
        table.tag_configure("odd", background="#F7FAFD")
        table.pack(fill="both", expand=True)
        table.bind("<<TreeviewSelect>>", self.details)
        root.bind("<F5>", self.refresh)
        self.refresh()
        self.watch()

    def watch(self):
        if self.db.execute("PRAGMA data_version").fetchone()[0] != self.version:
            self.refresh()
        self.root.after(750, self.watch)

    def refresh(self, event=None):
        self.version = self.db.execute("PRAGMA data_version").fetchone()[0]
        self.employee_id = list(self.people)[self.person.current()]
        employee, self.rows = visible(self.db, self.employee_id)
        self.profile.config(text="   /   ".join(filter(None, [
            employee["role"], employee["department"],
            employee["district"] + " район" if employee["district"] else None])))
        self.count.config(text=f"Доступно заявок   {len(self.rows)}")
        old = self.table.focus()
        self.table.delete(*self.table.get_children())
        for i, (number, (row, _)) in enumerate(self.rows.items()):
            self.table.insert("", "end", iid=str(number), values=(
                number, row["description"], row["address"], row["work"],
                row["district"], row["status"]), tags=("odd" if i % 2 else "even",))
        if self.rows:
            item = old if self.table.exists(old) and old else str(next(iter(self.rows)))
            self.table.selection_set(item)
            self.table.focus(item)
            self.table.see(item)
        self.details()

    def details(self, event=None):
        for button in self.buttons.winfo_children():
            button.destroy()
        selection = self.table.selection()
        if not selection:
            self.selected.config(text="Выбери заявку" if self.rows else "Нет доступных заявок")
            self.hint.config(text="")
            return
        number = int(selection[0])
        row, actions = self.rows[number]
        self.selected.config(text=f"№ {number}    {row['description']}")
        self.hint.config(text=f"{row['address']}   ·   {row['status']}" +
                         ("" if actions else "   ·   Только просмотр"))
        for key, action in actions.items():
            ttk.Button(self.buttons, text=action["label"], style="Primary.TButton",
                       command=lambda k=key: self.apply(number, k)).pack(side="left", padx=3)

    def apply(self, number, action):
        try:
            target = perform(self.db, self.employee_id, number, action)
        except PermissionError as error:
            messagebox.showwarning("Доступ изменился", str(error))
            self.refresh()
            return
        self.refresh()
        self.count.config(text=f"Доступно заявок   {len(self.rows)}      •      № {number} — {target}")


if __name__ == "__main__":
    window = tk.Tk()
    Registry(window, connect())
    window.mainloop()
