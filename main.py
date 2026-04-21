import customtkinter as ctk
from storage import load_data
from core import add_workflow, delete_workflow, search_workflows, launch_workflow, edit_workflow

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("cherry.json")


class AutoFlowApp:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.geometry("900x600")
        self.app.title("AutoFlow")
        self.app.resizable(True, True)

        self.workflows = load_data()

        self.app.grid_rowconfigure(1, weight=1)
        self.app.grid_columnconfigure(0, weight=0)
        self.app.grid_columnconfigure(1, weight=1)

        self._build_header()
        self._build_left_panel()
        self._build_right_panel()
        self._build_status_bar()

        self.refresh_view()
        self.app.mainloop()

    def _build_header(self):
        header = ctk.CTkFrame(self.app, corner_radius=0, height=55)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        ctk.CTkLabel(header, text="AutoFlow",
                     font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left", padx=20, pady=12)

    def _build_left_panel(self):
        panel = ctk.CTkFrame(self.app, width=270, corner_radius=0)
        panel.grid(row=1, column=0, sticky="nsew")
        panel.grid_propagate(False)
        panel.grid_columnconfigure(0, weight=1)

        # --- Create ---
        ctk.CTkLabel(panel, text="Create Workflow",
                     font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=14, pady=(18, 6), sticky="w")

        self.name_entry = ctk.CTkEntry(panel, placeholder_text="Workflow name")
        self.name_entry.grid(row=1, column=0, padx=14, pady=4, sticky="ew")

        self.url_entry = ctk.CTkEntry(panel, placeholder_text="URLs (comma-separated)")
        self.url_entry.grid(row=2, column=0, padx=14, pady=4, sticky="ew")

        ctk.CTkButton(panel, text="Add Workflow",
                      command=self.gui_add
        ).grid(row=3, column=0, padx=14, pady=(4, 16), sticky="ew")

        ctk.CTkFrame(panel, height=1).grid(row=4, column=0, sticky="ew", padx=14)

        # --- Manage ---
        ctk.CTkLabel(panel, text="Manage",
                     font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=5, column=0, padx=14, pady=(16, 6), sticky="w")

        self.dropdown = ctk.CTkOptionMenu(panel, values=[])
        self.dropdown.grid(row=6, column=0, padx=14, pady=4, sticky="ew")

        ctk.CTkButton(panel, text="Launch",
                      command=self.gui_launch
        ).grid(row=7, column=0, padx=14, pady=4, sticky="ew")

        ctk.CTkButton(panel, text="Delete",
                      fg_color="transparent", border_width=1,
                      command=self.gui_delete
        ).grid(row=8, column=0, padx=14, pady=4, sticky="ew")

        ctk.CTkButton(panel, text="Edit",
                      fg_color="transparent", border_width=1,
                      command=self.gui_edit
        ).grid(row=9, column=0, padx=14, pady=(4, 16), sticky="ew")

        ctk.CTkFrame(panel, height=1).grid(row=10, column=0, sticky="ew", padx=14)

        # --- Search ---
        ctk.CTkLabel(panel, text="Search",
                     font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=11, column=0, padx=14, pady=(16, 6), sticky="w")

        self.search_entry = ctk.CTkEntry(panel, placeholder_text="Keyword...")
        self.search_entry.grid(row=12, column=0, padx=14, pady=4, sticky="ew")

        ctk.CTkButton(panel, text="Search",
                      command=self.gui_search
        ).grid(row=13, column=0, padx=14, pady=(4, 14), sticky="ew")

    def _build_right_panel(self):
        panel = ctk.CTkFrame(self.app, corner_radius=0)
        panel.grid(row=1, column=1, sticky="nsew")
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(panel, text="Workflows",
                     font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=16, pady=(14, 6), sticky="w")

        self.output_frame = ctk.CTkScrollableFrame(panel)
        self.output_frame.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")

        self.output_label = ctk.CTkLabel(
            self.output_frame, text="",
            justify="left", anchor="nw", wraplength=650
        )
        self.output_label.pack(padx=10, pady=10, anchor="nw", fill="both", expand=True)

    def _build_status_bar(self):
        bar = ctk.CTkFrame(self.app, height=28, corner_radius=0)
        bar.grid(row=2, column=0, columnspan=2, sticky="ew")
        bar.grid_propagate(False)

        self.status_label = ctk.CTkLabel(bar, text="")
        self.status_label.pack(side="left", padx=12)

    # --- Helper ---
    def update_ui(self, result):
        self.workflows, msg = result
        self.refresh_view()
        self.status_label.configure(text=msg)

    # --- Actions ---

    def refresh_view(self):
        if not self.workflows:
            self.output_label.configure(text="No workflows saved yet.")
        else:
            lines = []
            for name, urls in self.workflows.items():
                lines.append(f"▸ {name}")
                for url in urls:
                    lines.append(f"    {url}")
                lines.append("")
            self.output_label.configure(text="\n".join(lines).rstrip())

        keys = list(self.workflows.keys())
        self.dropdown.configure(values=keys or ["—"])
        self.dropdown.set(keys[0] if keys else "—")

    def gui_add(self):
        name = self.name_entry.get()
        urls = self.url_entry.get().split(",")
        self.update_ui(add_workflow(self.workflows, name, urls))

    def gui_delete(self):
        self.update_ui(delete_workflow(self.workflows, self.dropdown.get()))

    def gui_search(self):
        results = search_workflows(self.workflows, self.search_entry.get())
        if not results:
            self.output_label.configure(text="No results found.")
            return

        lines = [f"▸ {name} → {url}" if url else f"▸ {name}" for name, url in results]
        self.output_label.configure(text="\n".join(lines))

    def gui_launch(self):
        self.update_ui(launch_workflow(self.workflows, self.dropdown.get()))

    def gui_edit(self):
        name = self.dropdown.get()
        if name not in self.workflows:
            self.status_label.configure(text="No workflow selected.")
            return

        popup = ctk.CTkToplevel(self.app)
        popup.title("Edit Workflow")
        popup.geometry("400x300")
        popup.resizable(False, False)
        popup.grab_set()

        popup.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(popup, text="Workflow Name").grid(row=0, column=0, padx=16, pady=(16, 4), sticky="w")

        name_entry = ctk.CTkEntry(popup)
        name_entry.insert(0, name)
        name_entry.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="ew")

        ctk.CTkLabel(popup, text="URLs (one per line)").grid(row=2, column=0, padx=16, pady=(0, 4), sticky="w")

        url_box = ctk.CTkTextbox(popup, height=120)
        url_box.insert("1.0", "\n".join(self.workflows[name]))
        url_box.grid(row=3, column=0, padx=16, pady=(0, 12), sticky="ew")

        def save():
            new_name = name_entry.get()
            new_urls = url_box.get("1.0", "end").splitlines()
            self.update_ui(edit_workflow(self.workflows, name, new_name, new_urls))
            popup.destroy()

        ctk.CTkButton(popup, text="Save", command=save).grid(row=4, column=0, padx=16, pady=(0, 16), sticky="ew")


AutoFlowApp()