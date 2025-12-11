import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class todo_app:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced To-Do App")
        self.root.geometry("540x560")
        self.tasks_file = "tasks.json"

        # ===== ENTRY FRAME =====
        entry_frame = ttk.Frame(root, padding=10)
        entry_frame.pack(fill="x")

        self.task_var = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.task_var)
        self.entry.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.entry.bind("<Return>", lambda e: self.add_task())

        # DUE DATE DISPLAY
        self.due_var = tk.StringVar(value="No due date")
        self.due_entry = ttk.Entry(entry_frame, textvariable=self.due_var, width=14, state="readonly")
        self.due_entry.pack(side="left", padx=5)

        ttk.Button(entry_frame, text="Pick Date", command=self.open_date_picker).pack(side="left")

        # PRIORITY COMBOBOX
        self.priority_var = tk.StringVar(value="Medium")
        self.priority_menu = ttk.Combobox(
            entry_frame,
            textvariable=self.priority_var,
            values=["High", "Medium", "Low"],
            width=8,
            state="readonly"
        )
        self.priority_menu.pack(side="left", padx=5)

        add_btn = ttk.Button(entry_frame, text="Add Task", command=self.add_task)
        add_btn.pack(side="right")

        # ===== LIST FRAME =====
        list_frame = ttk.Frame(root, padding=(10, 0, 10, 10))
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(list_frame, height=16, activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        self.listbox.bind("<Double-Button-1>", lambda e: self.toggle_done())

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.configure(yscrollcommand=scrollbar.set)

        # ===== BUTTON FRAME =====
        btn_frame = ttk.Frame(root, padding=10)
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_task).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Done / Undone", command=self.toggle_done).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear All", command=self.clear_all).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save", command=self.save_tasks).pack(side="right")

        # LOAD TASKS
        self.tasks = []
        self.load_tasks()
        self.refresh_listbox()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ===== DATE PICKER =====
    def open_date_picker(self):
        picker = tk.Toplevel(self.root)
        picker.title("Select Due Date")
        picker.geometry("260x180")
        picker.resizable(False, False)

        ttk.Label(picker, text="Day").pack()
        day_var = tk.IntVar(value=datetime.now().day)
        tk.Spinbox(picker, from_=1, to=31, textvariable=day_var, width=5).pack()

        ttk.Label(picker, text="Month").pack()
        month_var = tk.IntVar(value=datetime.now().month)
        tk.Spinbox(picker, from_=1, to=12, textvariable=month_var, width=5).pack()

        ttk.Label(picker, text="Year").pack()
        year_var = tk.IntVar(value=datetime.now().year)
        tk.Spinbox(picker, from_=datetime.now().year, to=datetime.now().year + 5,textvariable=year_var, width=7).pack()

        def set_date():
            try:
                date = datetime(year_var.get(), month_var.get(), day_var.get())
                self.due_var.set(date.strftime("%d-%m-%Y"))
                picker.destroy()
            except:
                messagebox.showerror("Invalid", "Invalid date selected.")

        ttk.Button(picker, text="Set Due Date", command=set_date).pack(pady=10)

    # ===== TASK FUNCTIONS =====
    def add_task(self):
        text = self.task_var.get().strip()
        due = self.due_var.get()
        priority = self.priority_var.get()

        if not text:
            messagebox.showinfo("Info", "Enter a task first.")
            return

        time_added = datetime.now().strftime("%I:%M %p | %d-%m-%Y")

        self.tasks.append({
            "text": text,
            "done": False,
            "time": time_added,
            "due": due,
            "priority": priority
        })

        self.task_var.set("")
        self.due_var.set("No due date")
        self.priority_var.set("Medium")
        self.refresh_listbox()

    def delete_task(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Info", "Nothing selected.")
            return
        del self.tasks[sel[0]]
        self.refresh_listbox()

    def toggle_done(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        index = sel[0]
        self.tasks[index]["done"] = not self.tasks[index]["done"]
        self.refresh_listbox()

    def clear_all(self):
        if not self.tasks:
            messagebox.showinfo("Info", "No tasks to clear.")
            return
        if messagebox.askyesno("Confirm", "Delete ALL tasks?"):
            self.tasks.clear()
            self.refresh_listbox()

    # ===== OVERDUE CHECK =====
    def is_overdue(self, due_date):
        try:
            due = datetime.strptime(due_date, "%d-%m-%Y")
            return due.date() < datetime.now().date()
        except:
            return False

    # ===== DISPLAY LIST =====
    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)

        for i, t in enumerate(self.tasks):
            prefix = "✔️ " if t["done"] else ""
            display = f"{prefix}{t['text']} | {t['time']} | Due: {t['due']} | {t['priority']}"
            self.listbox.insert(tk.END, display)

            # Priority color
            if t["priority"] == "High":
                self.listbox.itemconfig(i, fg="red")
            elif t["priority"] == "Medium":
                self.listbox.itemconfig(i, fg="orange")
            else:
                self.listbox.itemconfig(i, fg="green")

            # Overdue
            if not t["done"] and self.is_overdue(t["due"]):
                self.listbox.itemconfig(i, fg="white", bg="red")

    def save_tasks(self):
        try:
            with open(self.tasks_file, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", "Tasks saved successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save tasks:\n{e}")

    def load_tasks(self):
        if not os.path.exists(self.tasks_file):
            return
        try:
            with open(self.tasks_file, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
        except:
            self.tasks = []

    def on_closing(self):
        try:
            with open(self.tasks_file, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except:
            pass
        self.root.destroy()


# ===== MAIN =====
if __name__ == "__main__":
    root = tk.Tk()
    app = todo_app(root)
    root.mainloop()

