import json
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


class TrainingPlannerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("840x540")

        self.data_file = Path("trainings.json")
        self.workouts: list[dict] = []

        self.date_var = tk.StringVar()
        self.type_var = tk.StringVar()
        self.duration_var = tk.StringVar()

        self.filter_type_var = tk.StringVar(value="All")
        self.filter_date_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self) -> None:
        form = ttk.LabelFrame(self.root, text="Add Workout", padding=10)
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form, textvariable=self.date_var, width=18).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(form, text="Workout type").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(form, textvariable=self.type_var, width=18).grid(row=0, column=3, sticky="w", padx=5, pady=5)

        ttk.Label(form, text="Duration (minutes)").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        ttk.Entry(form, textvariable=self.duration_var, width=12).grid(row=0, column=5, sticky="w", padx=5, pady=5)

        ttk.Button(form, text="Add Workout", command=self.add_workout).grid(
            row=0, column=6, padx=5, pady=5
        )

        filters = ttk.LabelFrame(self.root, text="Filters", padding=10)
        filters.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Label(filters, text="Type").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.type_filter_box = ttk.Combobox(
            filters,
            textvariable=self.filter_type_var,
            values=["All"],
            state="readonly",
            width=16,
        )
        self.type_filter_box.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(filters, text="Date (YYYY-MM-DD)").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(filters, textvariable=self.filter_date_var, width=18).grid(
            row=0, column=3, sticky="w", padx=5, pady=5
        )

        ttk.Button(filters, text="Apply", command=self.refresh_table).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(filters, text="Clear", command=self.clear_filters).grid(row=0, column=5, padx=5, pady=5)

        actions = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        actions.pack(fill="x")

        ttk.Button(actions, text="Save JSON", command=self.save_json).pack(side="left", padx=(0, 5))
        ttk.Button(actions, text="Load JSON", command=self.load_json).pack(side="left")

        columns = ("date", "type", "duration")
        self.table = ttk.Treeview(self.root, columns=columns, show="headings", height=16)
        self.table.heading("date", text="Date")
        self.table.heading("type", text="Workout type")
        self.table.heading("duration", text="Duration (minutes)")

        self.table.column("date", width=180, anchor="center")
        self.table.column("type", width=260, anchor="center")
        self.table.column("duration", width=180, anchor="center")

        self.table.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def validate_date(self, date_text: str) -> bool:
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_workout(self) -> None:
        date_text = self.date_var.get().strip()
        workout_type = self.type_var.get().strip()
        duration_text = self.duration_var.get().strip()

        if not date_text or not workout_type or not duration_text:
            messagebox.showerror("Input error", "All fields are required.")
            return

        if not self.validate_date(date_text):
            messagebox.showerror("Input error", "Date must be in YYYY-MM-DD format.")
            return

        try:
            duration = float(duration_text)
        except ValueError:
            messagebox.showerror("Input error", "Duration must be a number.")
            return

        if duration <= 0:
            messagebox.showerror("Input error", "Duration must be positive.")
            return

        self.workouts.append(
            {
                "date": date_text,
                "type": workout_type,
                "duration": duration,
            }
        )

        self.date_var.set("")
        self.type_var.set("")
        self.duration_var.set("")

        self._refresh_filter_types()
        self.refresh_table()

    def _refresh_filter_types(self) -> None:
        types = sorted({item["type"] for item in self.workouts})
        values = ["All", *types]
        self.type_filter_box["values"] = values
        if self.filter_type_var.get() not in values:
            self.filter_type_var.set("All")

    def _get_filtered_workouts(self) -> list[dict]:
        selected_type = self.filter_type_var.get().strip()
        selected_date = self.filter_date_var.get().strip()

        if selected_date and not self.validate_date(selected_date):
            messagebox.showerror("Filter error", "Filter date must be in YYYY-MM-DD format.")
            return []

        filtered = self.workouts

        if selected_type and selected_type != "All":
            filtered = [item for item in filtered if item["type"] == selected_type]

        if selected_date:
            filtered = [item for item in filtered if item["date"] == selected_date]

        return filtered

    def refresh_table(self) -> None:
        for row_id in self.table.get_children():
            self.table.delete(row_id)

        for item in self._get_filtered_workouts():
            self.table.insert("", "end", values=(item["date"], item["type"], item["duration"]))

    def clear_filters(self) -> None:
        self.filter_type_var.set("All")
        self.filter_date_var.set("")
        self.refresh_table()

    def save_json(self) -> None:
        try:
            with self.data_file.open("w", encoding="utf-8") as f:
                json.dump(self.workouts, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", f"Data saved to {self.data_file}")
        except OSError as exc:
            messagebox.showerror("Save error", str(exc))

    def load_json(self) -> None:
        if not self.data_file.exists():
            messagebox.showwarning("Load warning", f"File not found: {self.data_file}")
            return

        try:
            with self.data_file.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showerror("Load error", str(exc))
            return

        if not isinstance(loaded, list):
            messagebox.showerror("Load error", "JSON must contain a list of workouts.")
            return

        validated: list[dict] = []
        for index, item in enumerate(loaded, start=1):
            if not isinstance(item, dict):
                messagebox.showerror("Load error", f"Record #{index} is not an object.")
                return

            date_text = str(item.get("date", "")).strip()
            workout_type = str(item.get("type", "")).strip()
            duration_raw = item.get("duration", "")

            if not date_text or not workout_type:
                messagebox.showerror("Load error", f"Record #{index} has empty fields.")
                return

            if not self.validate_date(date_text):
                messagebox.showerror("Load error", f"Record #{index} has invalid date format.")
                return

            try:
                duration = float(duration_raw)
            except (TypeError, ValueError):
                messagebox.showerror("Load error", f"Record #{index} has non-numeric duration.")
                return

            if duration <= 0:
                messagebox.showerror("Load error", f"Record #{index} has non-positive duration.")
                return

            validated.append(
                {
                    "date": date_text,
                    "type": workout_type,
                    "duration": duration,
                }
            )

        self.workouts = validated
        self._refresh_filter_types()
        self.refresh_table()
        messagebox.showinfo("Loaded", f"Loaded {len(self.workouts)} workout(s).")


def main() -> None:
    root = tk.Tk()
    app = TrainingPlannerApp(root)
    app._refresh_filter_types()
    root.mainloop()


if __name__ == "__main__":
    main()
