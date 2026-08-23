import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys
import shutil

# Get the directory where the script or executable is located
if getattr(sys, 'frozen', False):
    # Running as a PyInstaller bundle
    SCRIPT_DIR = os.path.dirname(sys.executable)
    BUNDLE_DIR = sys._MEIPASS
else:
    # Running as a normal Python script
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_DIR = SCRIPT_DIR

DATA_FILE = os.path.join(SCRIPT_DIR, "ingredients.json")
COCKTAILS_FILE = os.path.join(SCRIPT_DIR, "cocktails.json")

# Copy bundled data files on first run if they don't exist next to the executable
if getattr(sys, 'frozen', False):
    bundled_data_file = os.path.join(BUNDLE_DIR, "ingredients.json")
    bundled_cocktails_file = os.path.join(BUNDLE_DIR, "cocktails.json")
    
    if not os.path.exists(DATA_FILE) and os.path.exists(bundled_data_file):
        try:
            shutil.copy2(bundled_data_file, DATA_FILE)
        except Exception:
            pass
            
    if not os.path.exists(COCKTAILS_FILE) and os.path.exists(bundled_cocktails_file):
        try:
            shutil.copy2(bundled_cocktails_file, COCKTAILS_FILE)
        except Exception:
            pass


class IVCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ IV Calculator ✨")
        self.root.geometry("700x800")
        self.root.minsize(600, 600)  # Ensures the window doesn't get too small
        self.root.configure(bg="#f4f1ea") # A warm, soft background color

        # Custom Styling
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Colors
        self.PRIMARY_COLOR = "#FF6B6B"    # Coral red
        self.SECONDARY_COLOR = "#4ECDC4"  # Teal
        self.BG_COLOR = "#f4f1ea"         # Cream
        self.TEXT_COLOR = "#2d3436"       # Dark grey
        self.FRAME_BG = "#ffffff"         # White
        self.HOVER_COLOR = "#ff4757"      # Darker Coral
        self.DANGER_COLOR = "#ff4d4d"     # Red for delete

        # Configure TTK Styles
        self.style.configure("TLabel", background=self.FRAME_BG, foreground=self.TEXT_COLOR, font=("Segoe UI", 11))
        self.style.configure("TNotebook", background=self.BG_COLOR, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=self.BG_COLOR, foreground=self.TEXT_COLOR, font=("Segoe UI", 12, "bold"), padding=[10, 5])
        self.style.map("TNotebook.Tab", background=[("selected", self.FRAME_BG)], foreground=[("selected", self.PRIMARY_COLOR)])
        
        self.style.configure("TLabelframe", background=self.BG_COLOR, borderwidth=0)
        self.style.configure("TLabelframe.Label", background=self.BG_COLOR, foreground=self.PRIMARY_COLOR, font=("Segoe UI", 13, "bold"))
        self.style.configure("Inner.TLabelframe", background=self.FRAME_BG)
        self.style.configure("Inner.TLabelframe.Label", background=self.FRAME_BG, foreground=self.SECONDARY_COLOR, font=("Segoe UI", 12, "bold"))
        
        self.style.configure("TButton", font=("Segoe UI", 11, "bold"), background=self.PRIMARY_COLOR, foreground="white", padding=6)
        self.style.map("TButton", background=[("active", self.HOVER_COLOR)])
        
        self.style.configure("Danger.TButton", font=("Segoe UI", 11, "bold"), background=self.DANGER_COLOR, foreground="white", padding=6)
        self.style.map("Danger.TButton", background=[("active", "#cc0000")])
        
        self.style.configure("Secondary.TButton", font=("Segoe UI", 11, "bold"), background=self.SECONDARY_COLOR, foreground="white", padding=6)
        self.style.map("Secondary.TButton", background=[("active", "#3ab5ac")])

        self.style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.SECONDARY_COLOR, foreground="white")
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=30, background=self.FRAME_BG, fieldbackground=self.FRAME_BG)
        self.style.map("Treeview", background=[("selected", "#ffeaa7")], foreground=[("selected", self.TEXT_COLOR)])
        
        self.ingredients = []
        self.cocktails = []
        self.draft_ingredients = [] # Holds dicts of {"name": name, "dose": float}
        self.editing_cocktail_index = None
        self.load_data()

        # Header Title
        title_label = tk.Label(root, text="✨ IV Calculator ✨", font=("Segoe UI", 24, "bold"), bg=self.BG_COLOR, fg=self.PRIMARY_COLOR)
        title_label.pack(pady=15)

        # Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Tab 1: Base Ingredients
        self.tab_ingredients = tk.Frame(self.notebook, bg=self.BG_COLOR)
        self.notebook.add(self.tab_ingredients, text=" 🧪 Base Ingredients ")
        self.setup_ingredients_tab()

        # Tab 2: Cocktails
        self.tab_cocktails = tk.Frame(self.notebook, bg=self.BG_COLOR)
        self.notebook.add(self.tab_cocktails, text=" 🍹 IV Bag Cocktails ")
        self.setup_cocktails_tab()
        
        # When switching tabs, refresh the ingredient dropdown in the cocktail tab
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)


    # ==========================================
    # DATA MANAGEMENT
    # ==========================================
    def load_data(self):
        # Load Ingredients
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    self.ingredients = json.load(f)
            except Exception as e:
                self.ingredients = []
                
        # Load Cocktails
        if os.path.exists(COCKTAILS_FILE):
            try:
                with open(COCKTAILS_FILE, "r") as f:
                    self.cocktails = json.load(f)
            except Exception as e:
                self.cocktails = []

    def save_ingredients(self):
        try:
            with open(DATA_FILE, "w") as f:
                json.dump(self.ingredients, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save ingredients: {e}")

    def save_cocktails(self):
        try:
            with open(COCKTAILS_FILE, "w") as f:
                json.dump(self.cocktails, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save cocktails: {e}")

    def get_ingredient_by_name(self, name):
        for ing in self.ingredients:
            if ing["name"] == name:
                return ing
        return None

    # ==========================================
    # TAB 1: INGREDIENTS MANAGER
    # ==========================================
    def setup_ingredients_tab(self):
        # --- Section 1: Ingredient Cost ---
        cost_frame = ttk.LabelFrame(self.tab_ingredients, text=" 🛒 Add New Ingredient ")
        cost_frame.pack(padx=10, pady=10, fill="x")

        inner_cost_frame = tk.Frame(cost_frame, bg=self.FRAME_BG, padx=20, pady=15, highlightbackground="#e1ded8", highlightthickness=1)
        inner_cost_frame.pack(fill="x")
        inner_cost_frame.columnconfigure(1, weight=1)

        ttk.Label(inner_cost_frame, text="Name:").grid(row=0, column=0, sticky="e", pady=8)
        self.name_entry = ttk.Entry(inner_cost_frame, font=("Segoe UI", 11))
        self.name_entry.grid(row=0, column=1, padx=10, pady=8, sticky="we")

        ttk.Label(inner_cost_frame, text="Cost ($):").grid(row=1, column=0, sticky="e", pady=8)
        self.cost_entry = ttk.Entry(inner_cost_frame, font=("Segoe UI", 11))
        self.cost_entry.grid(row=1, column=1, padx=10, pady=8, sticky="we")

        ttk.Label(inner_cost_frame, text="Qty per cost:").grid(row=2, column=0, sticky="e", pady=8)
        
        qty_frame = tk.Frame(inner_cost_frame, bg=self.FRAME_BG)
        qty_frame.grid(row=2, column=1, padx=10, pady=8, sticky="we")
        
        self.qty_entry = ttk.Entry(qty_frame, font=("Segoe UI", 11))
        self.qty_entry.pack(side="left", fill="x", expand=True)

        self.unit_var = tk.StringVar(value="ml")
        self.unit_dropdown = ttk.Combobox(qty_frame, textvariable=self.unit_var, values=["ml", "g"], state="readonly", width=8, font=("Segoe UI", 11))
        self.unit_dropdown.pack(side="left", padx=(10, 0))

        btn_container = tk.Frame(inner_cost_frame, bg=self.FRAME_BG)
        btn_container.grid(row=3, column=0, columnspan=2, pady=(15, 5))
        ttk.Button(btn_container, text="✨ Add Ingredient ✨", command=self.add_ingredient).pack()

        # --- Section 2: Ingredients List ---
        list_frame = ttk.LabelFrame(self.tab_ingredients, text=" 📋 Ingredients List ")
        list_frame.pack(padx=10, pady=5, fill="both", expand=True)
        
        inner_list_frame = tk.Frame(list_frame, bg=self.FRAME_BG, highlightbackground="#e1ded8", highlightthickness=1)
        inner_list_frame.pack(fill="both", expand=True)

        action_frame = tk.Frame(inner_list_frame, bg=self.FRAME_BG)
        action_frame.pack(side="bottom", fill="x", pady=10, padx=10)

        self.edit_btn = ttk.Button(action_frame, text="✏️ Edit Selected", command=self.edit_ingredient, style="Secondary.TButton")
        self.edit_btn.pack(side="left", padx=5)

        self.delete_btn = ttk.Button(action_frame, text="🗑️ Delete Selected", command=self.delete_ingredient, style="Danger.TButton")
        self.delete_btn.pack(side="right", padx=5)

        columns = ("Name", "Cost", "Quantity", "Unit")
        self.tree = ttk.Treeview(inner_list_frame, columns=columns, show="headings", style="Treeview")
        
        self.tree.heading("Name", text="Name")
        self.tree.heading("Cost", text="Cost ($)")
        self.tree.heading("Quantity", text="Qty")
        self.tree.heading("Unit", text="Unit")
        
        self.tree.column("Name", width=200, stretch=True)
        self.tree.column("Cost", width=100, anchor="center", stretch=False)
        self.tree.column("Quantity", width=100, anchor="center", stretch=False)
        self.tree.column("Unit", width=80, anchor="center", stretch=False)
        
        scrollbar = ttk.Scrollbar(inner_list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="top", fill="both", expand=True)

        self.tree.tag_configure('oddrow', background="#fdfdfd")
        self.tree.tag_configure('evenrow', background="#f0f8ff")

        self.populate_tree()

    def populate_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, ing in enumerate(self.ingredients):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=(ing["name"], f"${ing['cost']:.2f}", ing["quantity"], ing["unit"]), tags=(tag,))

    def add_ingredient(self):
        name = self.name_entry.get().strip()
        cost_str = self.cost_entry.get().strip()
        qty_str = self.qty_entry.get().strip()
        unit = self.unit_var.get()

        if not name or not cost_str or not qty_str:
            messagebox.showwarning("Input Error", "Please fill out all fields.")
            return

        try:
            cost = float(cost_str)
            qty = float(qty_str)
        except ValueError:
            messagebox.showwarning("Input Error", "Cost and Quantity must be valid numbers.")
            return

        # Check for duplicates
        if any(i["name"].lower() == name.lower() for i in self.ingredients):
            messagebox.showwarning("Duplicate", "An ingredient with this name already exists.")
            return

        self.ingredients.append({"name": name, "cost": cost, "quantity": qty, "unit": unit})
        self.save_ingredients()
        self.populate_tree()

        self.name_entry.delete(0, tk.END)
        self.cost_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.name_entry.focus()

    def edit_ingredient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Edit", "Please select an ingredient to edit first.")
            return

        item_id = selected[0]
        index = self.tree.index(item_id)
        ing = self.ingredients[index]

        edit_win = tk.Toplevel(self.root)
        edit_win.title("Edit Ingredient")
        edit_win.geometry("400x350")
        edit_win.configure(bg=self.BG_COLOR)
        edit_win.transient(self.root)
        edit_win.grab_set()

        inner_frame = tk.Frame(edit_win, bg=self.FRAME_BG, padx=20, pady=20, highlightbackground="#e1ded8", highlightthickness=1)
        inner_frame.pack(padx=20, pady=20, fill="both", expand=True)
        inner_frame.columnconfigure(1, weight=1)

        tk.Label(inner_frame, text="✏️ Edit Ingredient", font=("Segoe UI", 16, "bold"), bg=self.FRAME_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(inner_frame, text="Name:").grid(row=1, column=0, sticky="e", pady=8)
        edit_name = ttk.Entry(inner_frame, font=("Segoe UI", 11))
        edit_name.insert(0, ing["name"])
        edit_name.grid(row=1, column=1, padx=10, pady=8, sticky="we")

        ttk.Label(inner_frame, text="Cost ($):").grid(row=2, column=0, sticky="e", pady=8)
        edit_cost = ttk.Entry(inner_frame, font=("Segoe UI", 11))
        edit_cost.insert(0, str(ing["cost"]))
        edit_cost.grid(row=2, column=1, padx=10, pady=8, sticky="we")

        ttk.Label(inner_frame, text="Qty per cost:").grid(row=3, column=0, sticky="e", pady=8)
        
        edit_qty_frame = tk.Frame(inner_frame, bg=self.FRAME_BG)
        edit_qty_frame.grid(row=3, column=1, padx=10, pady=8, sticky="we")
        
        edit_qty = ttk.Entry(edit_qty_frame, font=("Segoe UI", 11))
        edit_qty.insert(0, str(ing["quantity"]))
        edit_qty.pack(side="left", fill="x", expand=True)

        ttk.Label(inner_frame, text="Unit:").grid(row=4, column=0, sticky="e", pady=8)
        edit_unit_var = tk.StringVar(value=ing["unit"])
        edit_unit = ttk.Combobox(inner_frame, textvariable=edit_unit_var, values=["ml", "g"], state="readonly", width=8, font=("Segoe UI", 11))
        edit_unit.grid(row=4, column=1, padx=10, pady=8, sticky="w")

        def save_edits():
            name = edit_name.get().strip()
            cost_str = edit_cost.get().strip()
            qty_str = edit_qty.get().strip()
            unit = edit_unit_var.get()

            if not name or not cost_str or not qty_str:
                messagebox.showwarning("Input Error", "Please fill out all fields.", parent=edit_win)
                return
            try:
                cost = float(cost_str)
                qty = float(qty_str)
            except ValueError:
                messagebox.showwarning("Input Error", "Cost and Quantity must be valid numbers.", parent=edit_win)
                return

            self.ingredients[index] = {"name": name, "cost": cost, "quantity": qty, "unit": unit}
            self.save_ingredients()
            self.populate_tree()
            edit_win.destroy()

        btn_frame = tk.Frame(inner_frame, bg=self.FRAME_BG)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Save", command=save_edits).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Cancel", command=edit_win.destroy, style="Secondary.TButton").pack(side="right", padx=10)

    def delete_ingredient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Delete", "Please select an ingredient to delete first.")
            return
        item_id = selected[0]
        index = self.tree.index(item_id)
        ing = self.ingredients[index]
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{ing['name']}'?", icon="warning"):
            del self.ingredients[index]
            self.save_ingredients()
            self.populate_tree()


    # ==========================================
    # TAB 2: COCKTAIL BUILDER
    # ==========================================
    def setup_cocktails_tab(self):
        # Top half: Cocktail Builder
        builder_frame = ttk.LabelFrame(self.tab_cocktails, text=" 🧪 Cocktail Builder ")
        builder_frame.pack(padx=10, pady=10, fill="x")
        
        inner_builder = tk.Frame(builder_frame, bg=self.FRAME_BG, padx=10, pady=10, highlightbackground="#e1ded8", highlightthickness=1)
        inner_builder.pack(fill="x")
        inner_builder.columnconfigure(1, weight=1)
        inner_builder.columnconfigure(2, weight=1)

        # Cocktail Name
        ttk.Label(inner_builder, text="Cocktail Name:").grid(row=0, column=0, sticky="e", pady=5)
        self.cocktail_name_entry = ttk.Entry(inner_builder, font=("Segoe UI", 11))
        self.cocktail_name_entry.grid(row=0, column=1, columnspan=2, padx=10, pady=5, sticky="we")

        # Select Ingredient
        ttk.Label(inner_builder, text="Select Ingredient:").grid(row=1, column=0, sticky="e", pady=5)
        self.cocktail_ing_var = tk.StringVar()
        self.cocktail_ing_cb = ttk.Combobox(inner_builder, textvariable=self.cocktail_ing_var, state="readonly", font=("Segoe UI", 11))
        self.cocktail_ing_cb.grid(row=1, column=1, padx=10, pady=5, sticky="we")
        self.cocktail_ing_cb.bind("<<ComboboxSelected>>", self.on_ingredient_selected)

        # Dose Input
        ttk.Label(inner_builder, text="Dose:").grid(row=1, column=2, sticky="e", pady=5)
        dose_frame = tk.Frame(inner_builder, bg=self.FRAME_BG)
        dose_frame.grid(row=1, column=3, sticky="we", padx=10)
        self.cocktail_dose_entry = ttk.Entry(dose_frame, font=("Segoe UI", 11), width=8)
        self.cocktail_dose_entry.pack(side="left")
        self.cocktail_dose_unit_label = tk.Label(dose_frame, text="ml/g", bg=self.FRAME_BG, fg=self.TEXT_COLOR, font=("Segoe UI", 11))
        self.cocktail_dose_unit_label.pack(side="left", padx=5)

        ttk.Button(inner_builder, text="➕ Add to Cocktail", command=self.add_to_cocktail_draft, style="Secondary.TButton").grid(row=2, column=0, columnspan=4, pady=10)

        # Draft Ingredients Treeview
        draft_frame = tk.Frame(inner_builder, bg=self.FRAME_BG)
        draft_frame.grid(row=3, column=0, columnspan=4, sticky="we", pady=5)

        cols = ("Ingredient", "Dose", "Cost")
        self.draft_tree = ttk.Treeview(draft_frame, columns=cols, show="headings", height=4, style="Treeview")
        self.draft_tree.heading("Ingredient", text="Ingredient")
        self.draft_tree.heading("Dose", text="Dose")
        self.draft_tree.heading("Cost", text="Cost")
        self.draft_tree.column("Ingredient", width=200)
        self.draft_tree.column("Dose", width=80, anchor="center")
        self.draft_tree.column("Cost", width=80, anchor="center")
        self.draft_tree.pack(side="left", fill="x", expand=True)
        
        draft_btn_frame = tk.Frame(draft_frame, bg=self.FRAME_BG)
        draft_btn_frame.pack(side="right", padx=10)
        ttk.Button(draft_btn_frame, text="Remove", command=self.remove_from_draft, style="Danger.TButton").pack()

        # Save Cocktail
        self.draft_total_label = tk.Label(inner_builder, text="Draft Total: $0.00", font=("Segoe UI", 12, "bold"), bg=self.FRAME_BG, fg=self.PRIMARY_COLOR)
        self.draft_total_label.grid(row=4, column=0, columnspan=2, sticky="w", padx=10, pady=10)

        cocktail_btn_frame = tk.Frame(inner_builder, bg=self.FRAME_BG)
        cocktail_btn_frame.grid(row=4, column=2, columnspan=2, sticky="e", padx=10, pady=10)

        self.save_cocktail_btn = ttk.Button(cocktail_btn_frame, text="💾 Save Cocktail", command=self.save_draft_cocktail)
        self.save_cocktail_btn.pack(side="left", padx=5)

        self.cancel_cocktail_btn = ttk.Button(cocktail_btn_frame, text="❌ Cancel", command=self.cancel_edit_cocktail, style="Secondary.TButton")
        # cancel button is not packed until edit mode


        # Bottom half: Calculated Costs
        costs_frame = ttk.LabelFrame(self.tab_cocktails, text=" 📊 Calculated Costs ")
        costs_frame.pack(padx=10, pady=10, fill="both", expand=True)

        inner_costs = tk.Frame(costs_frame, bg=self.FRAME_BG, highlightbackground="#e1ded8", highlightthickness=1)
        inner_costs.pack(fill="both", expand=True)

        action_frame2 = tk.Frame(inner_costs, bg=self.FRAME_BG)
        action_frame2.pack(side="bottom", fill="x", pady=10, padx=10)
        
        self.edit_cocktail_btn = ttk.Button(action_frame2, text="✏️ Edit Cocktail", command=self.edit_cocktail, style="Secondary.TButton")
        self.edit_cocktail_btn.pack(side="left", padx=5)

        self.del_cocktail_btn = ttk.Button(action_frame2, text="🗑️ Delete Cocktail", command=self.delete_cocktail, style="Danger.TButton")
        self.del_cocktail_btn.pack(side="right", padx=5)

        cols2 = ("Name", "Ingredients", "Total Cost")
        self.cocktail_tree = ttk.Treeview(inner_costs, columns=cols2, show="headings", style="Treeview")
        self.cocktail_tree.heading("Name", text="Cocktail Name")
        self.cocktail_tree.heading("Ingredients", text="Ingredients Summary")
        self.cocktail_tree.heading("Total Cost", text="Total Cost")
        self.cocktail_tree.column("Name", width=150)
        self.cocktail_tree.column("Ingredients", width=250, stretch=True)
        self.cocktail_tree.column("Total Cost", width=100, anchor="center")
        
        scr2 = ttk.Scrollbar(inner_costs, orient=tk.VERTICAL, command=self.cocktail_tree.yview)
        self.cocktail_tree.configure(yscroll=scr2.set)
        scr2.pack(side="right", fill="y")
        self.cocktail_tree.pack(side="top", fill="both", expand=True)

        self.cocktail_tree.tag_configure('oddrow', background="#fdfdfd")
        self.cocktail_tree.tag_configure('evenrow', background="#f0f8ff")

        self.update_ingredient_dropdown()
        self.populate_cocktails()

    def on_tab_changed(self, event):
        self.update_ingredient_dropdown()

    def update_ingredient_dropdown(self):
        names = [ing["name"] for ing in self.ingredients]
        self.cocktail_ing_cb["values"] = names

    def on_ingredient_selected(self, event):
        name = self.cocktail_ing_var.get()
        ing = self.get_ingredient_by_name(name)
        if ing:
            self.cocktail_dose_unit_label.config(text=ing["unit"])

    def calc_ingredient_cost(self, ing, dose):
        if ing["quantity"] <= 0:
            return 0
        return (ing["cost"] / ing["quantity"]) * dose

    def add_to_cocktail_draft(self):
        name = self.cocktail_ing_var.get()
        dose_str = self.cocktail_dose_entry.get().strip()

        if not name or not dose_str:
            messagebox.showwarning("Error", "Please select an ingredient and enter a dose.")
            return

        ing = self.get_ingredient_by_name(name)
        if not ing:
            return

        try:
            dose = float(dose_str)
        except ValueError:
            messagebox.showwarning("Error", "Dose must be a number.")
            return

        cost = self.calc_ingredient_cost(ing, dose)
        
        self.draft_ingredients.append({
            "name": name,
            "dose": dose,
            "cost": cost,
            "unit": ing["unit"]
        })
        
        self.populate_draft_tree()
        self.cocktail_dose_entry.delete(0, tk.END)

    def remove_from_draft(self):
        selected = self.draft_tree.selection()
        if not selected:
            return
        item_id = selected[0]
        index = self.draft_tree.index(item_id)
        del self.draft_ingredients[index]
        self.populate_draft_tree()

    def populate_draft_tree(self):
        for item in self.draft_tree.get_children():
            self.draft_tree.delete(item)
        
        total = 0.0
        for draft in self.draft_ingredients:
            total += draft["cost"]
            self.draft_tree.insert("", "end", values=(draft["name"], f"{draft['dose']} {draft['unit']}", f"${draft['cost']:.2f}"))
        
        self.draft_total_label.config(text=f"Draft Total: ${total:.2f}")

    def save_draft_cocktail(self):
        c_name = self.cocktail_name_entry.get().strip()
        if not c_name:
            messagebox.showwarning("Error", "Please enter a Cocktail Name.")
            return
        if not self.draft_ingredients:
            messagebox.showwarning("Error", "Please add at least one ingredient.")
            return
        
        total_cost = sum(d["cost"] for d in self.draft_ingredients)
        
        cocktail = {
            "name": c_name,
            "ingredients": self.draft_ingredients.copy(),
            "total_cost": total_cost
        }
        
        if self.editing_cocktail_index is not None:
            self.cocktails[self.editing_cocktail_index] = cocktail
            self.editing_cocktail_index = None
            self.save_cocktail_btn.config(text="💾 Save Cocktail")
            self.cancel_cocktail_btn.pack_forget()
            messagebox.showinfo("Success", f"Cocktail '{c_name}' updated successfully!")
        else:
            self.cocktails.append(cocktail)
            messagebox.showinfo("Success", f"Cocktail '{c_name}' saved successfully!")

        self.save_cocktails()
        self.populate_cocktails()
        
        # Clear draft
        self.draft_ingredients = []
        self.populate_draft_tree()
        self.cocktail_name_entry.delete(0, tk.END)
        self.cocktail_ing_cb.set('')
        self.cocktail_dose_unit_label.config(text="ml/g")

    def populate_cocktails(self):
        for item in self.cocktail_tree.get_children():
            self.cocktail_tree.delete(item)
            
        for i, c in enumerate(self.cocktails):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            summary = ", ".join(f"{d['name']} ({d['dose']}{d['unit']})" for d in c["ingredients"])
            self.cocktail_tree.insert("", "end", values=(c["name"], summary, f"${c['total_cost']:.2f}"), tags=(tag,))

    def edit_cocktail(self):
        selected = self.cocktail_tree.selection()
        if not selected:
            messagebox.showinfo("Edit", "Please select a cocktail to edit.")
            return
        item_id = selected[0]
        index = self.cocktail_tree.index(item_id)
        c = self.cocktails[index]
        
        self.editing_cocktail_index = index
        self.save_cocktail_btn.config(text="💾 Update Cocktail")
        self.cancel_cocktail_btn.pack(side="left", padx=5)
        
        self.cocktail_name_entry.delete(0, tk.END)
        self.cocktail_name_entry.insert(0, c["name"])
        
        self.draft_ingredients = c["ingredients"].copy()
        self.populate_draft_tree()
        
        messagebox.showinfo("Edit Mode", f"Loaded '{c['name']}' into the builder. Make your changes and click Update Cocktail.")

    def cancel_edit_cocktail(self):
        self.editing_cocktail_index = None
        self.save_cocktail_btn.config(text="💾 Save Cocktail")
        self.cancel_cocktail_btn.pack_forget()
        
        self.cocktail_name_entry.delete(0, tk.END)
        self.draft_ingredients = []
        self.populate_draft_tree()

    def delete_cocktail(self):
        selected = self.cocktail_tree.selection()
        if not selected:
            messagebox.showinfo("Delete", "Please select a cocktail to delete.")
            return
        item_id = selected[0]
        index = self.cocktail_tree.index(item_id)
        c = self.cocktails[index]
        
        if messagebox.askyesno("Confirm Delete", f"Delete cocktail '{c['name']}'?", icon="warning"):
            del self.cocktails[index]
            self.save_cocktails()
            self.populate_cocktails()

if __name__ == "__main__":
    root = tk.Tk()
    app = IVCalculatorApp(root)
    root.mainloop()
