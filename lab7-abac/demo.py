"""Запуск реестра и настроек с независимыми подключениями к одной БД."""
import tkinter as tk

from access import connect
from admin import Editor
from app import Registry


def main():
    root = tk.Tk()
    Registry(root, connect())
    settings = tk.Toplevel(root)
    Editor(settings, connect())
    settings.protocol("WM_DELETE_WINDOW", settings.withdraw)

    def show_settings(event=None):
        settings.deiconify()
        settings.lift()

    root.bind("<F2>", show_settings)
    root.update_idletasks()
    left = min(1070, root.winfo_screenwidth() - settings.winfo_reqwidth() - 54)
    root.geometry(f"{max(910, left)}x630+10+50")
    settings.geometry(f"+{max(0, root.winfo_screenwidth() - settings.winfo_reqwidth() - 18)}+50")
    root.mainloop()


if __name__ == "__main__":
    main()
