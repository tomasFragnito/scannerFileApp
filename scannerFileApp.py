import os
import json
import tkinter as tk
from tkinter import ttk, messagebox

EXTENSIONS = {
    ".txt", ".py", ".js", ".ts", ".json", ".html", ".css",
    ".md", ".xml", ".csv", ".log", ".ini", ".yml", ".yaml"
}

class FileScannerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Mini File Scanner")
        self.root.geometry("750x550")

        # frame filtros
        filter_frame = tk.LabelFrame(root, text="Formatos de archivo")
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        self.ext_vars = {}

        for ext in EXTENSIONS:
            var = tk.BooleanVar(value=True)
            chk = tk.Checkbutton(filter_frame, text=ext, variable=var)
            chk.pack(side=tk.LEFT, padx=5)
            self.ext_vars[ext] = var

        tk.Button(root, text="Escanear", command=self.scan_files).pack(pady=5)

        # treeview
        self.tree = ttk.Treeview(root)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree["columns"] = ("path")
        self.tree.column("#0", width=400)
        self.tree.heading("#0", text="Archivo")
        self.tree.column("path", width=0, stretch=False)

        self.checked = {}
        self.tree.bind("<Button-1>", self.toggle_check)

        tk.Button(root, text="Copiar seleccionados", command=self.copy_selected).pack(pady=5)

    def get_selected_extensions(self):
        return [ext for ext, var in self.ext_vars.items() if var.get()]

    def scan_files(self):
        self.tree.delete(*self.tree.get_children())
        self.checked.clear()

        selected_exts = self.get_selected_extensions()
        base_dir = os.getcwd()

        nodes = {}

        for root_dir, dirs, files in os.walk(base_dir):

            rel_dir = os.path.relpath(root_dir, base_dir)

            parent = ""

            if rel_dir != ".":
                parts = rel_dir.split(os.sep)
                current_path = ""
                for part in parts:
                    current_path = os.path.join(current_path, part)
                    if current_path not in nodes:
                        nodes[current_path] = self.tree.insert(parent, "end", text=part, open=True)
                    parent = nodes[current_path]

            for file in files:
                _, ext = os.path.splitext(file)

                if ext.lower() in selected_exts:
                    full_path = os.path.join(root_dir, file)

                    node = self.tree.insert(parent, "end", text=f"[x] {file}", values=(full_path,))
                    self.checked[node] = True

    def toggle_check(self, event):
        item = self.tree.identify_row(event.y)
        if item in self.checked:
            self.checked[item] = not self.checked[item]
            file_name = self.tree.item(item, "text")[4:]
            mark = "[x]" if self.checked[item] else "[ ]"
            self.tree.item(item, text=f"{mark} {file_name}")

    def copy_selected(self):

        data = []
        base_dir = os.getcwd()

        for item, is_checked in self.checked.items():
            if is_checked:
                path = self.tree.item(item, "values")[0]

                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()

                    data.append({
                        "title": os.path.relpath(path, base_dir),
                        "data": content
                    })

                except Exception as e:
                    print(f"No se pudo leer {path}: {e}")

        if not data:
            messagebox.showwarning("Aviso", "No hay archivos seleccionados")
            return

        with open("scannerFiles.json", "w", encoding="utf-8") as jsonFile:
            json.dump(data, jsonFile, indent=4, ensure_ascii=False)

        messagebox.showinfo("Listo", f"Se guardaron {len(data)} archivos en scannerFiles.json")


root = tk.Tk()
app = FileScannerApp(root)
root.mainloop()
