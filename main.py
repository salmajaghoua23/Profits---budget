import tkinter as tk
from tkinter import ttk, scrolledtext
import sqlite3
from datetime import datetime
import ttkbootstrap as tb
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ConstructionProfitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💼 Application de Calcul de Profit - Construction")
        self.root.geometry("1000x700")
        style = tb.Style(theme="flatly")  # Thème moderne

        self.colors = {
            "blue": "#007bff",
            "green": "#28a745",
            "orange": "#fd7e14",
            "white": "#ffffff"
        }

        # Base de données
        self.db_name = 'construction_projects.db'
        self.init_database()

        # UI
        self.create_widgets()

    # ----------------- DATABASE -----------------
    def init_database(self):
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date TEXT NOT NULL,
                market_budget REAL NOT NULL,
                employee_salary REAL NOT NULL,
                product_costs REAL NOT NULL,
                total_costs REAL NOT NULL,
                profit REAL NOT NULL
            )
        ''')
        self.conn.commit()

    # ----------------- UI -----------------
    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Onglets
        self.home_frame = ttk.Frame(self.notebook)
        self.project_frame = ttk.Frame(self.notebook)
        self.history_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.home_frame, text="🏠 Accueil")
        self.notebook.add(self.project_frame, text="📋 Nouveau Projet")
        self.notebook.add(self.history_frame, text="📜 Historique")

        self.create_home_tab()
        self.create_project_tab()
        self.create_history_tab()

    # ----------------- HOME -----------------
    def create_home_tab(self):
        title = ttk.Label(
            self.home_frame,
            text="💼 Gestion des Profits - Construction",
            font=("Arial", 20, "bold"),
            foreground=self.colors["blue"]
        )
        title.pack(pady=10)

        desc = (
            "Bienvenue dans votre outil professionnel 👷‍♂️\n\n"
            "➡ Saisissez vos projets\n"
            "➡ Le profit est calculé et enregistré automatiquement\n"
            "➡ Consultez vos historiques\n\n"
            "Graphique dynamique des profits par projet"
        )
        ttk.Label(self.home_frame, text=desc, font=("Arial", 12), justify="center").pack(pady=10)

        # Statistiques rapides
        stats_frame = ttk.Frame(self.home_frame)
        stats_frame.pack(pady=10)

        self.total_projects_label = ttk.Label(
            stats_frame,
            text=f"📊 Total Projets: {self.get_total_projects()}",
            font=("Arial", 14, "bold"),
            foreground=self.colors["orange"]
        )
        self.total_projects_label.grid(row=0, column=0, padx=40)

        self.total_profit_label = ttk.Label(
            stats_frame,
            text=f"💰 Profit Global: {self.get_total_profit():.2f} €",
            font=("Arial", 14, "bold"),
            foreground=self.colors["green"]
        )
        self.total_profit_label.grid(row=0, column=1, padx=40)

        # Graphique
        self.graph_frame = ttk.Frame(self.home_frame)
        self.graph_frame.pack(pady=20, fill="both", expand=True)
        self.show_profit_graph()

    # ----------------- PROJECT -----------------
    def create_project_tab(self):
        form_frame = ttk.LabelFrame(
            self.project_frame, text=" ➕ Nouveau Projet ", padding=20
        )
        form_frame.pack(pady=20, padx=20, fill="x")

        fields = [
            ("Nom du projet:", "name"),
            ("Budget du marché (€):", "market_budget"),
            ("Salaires des employés (€):", "employee_salary"),
            ("Frais des produits (€):", "product_costs")
        ]

        self.entries = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(form_frame, text=label, font=("Arial", 11)).grid(
                row=i, column=0, sticky="w", pady=10, padx=10
            )
            entry = ttk.Entry(form_frame, width=50, font=("Arial", 11))
            entry.grid(row=i, column=1, pady=10, padx=10)
            self.entries[key] = entry

        # Boutons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        tb.Button(btn_frame, text="✅ Calculer le Profit",
                  bootstyle="success", width=20, command=self.calculate_profit).pack(side="left", padx=15)
        tb.Button(btn_frame, text="🧹 Effacer",
                  bootstyle="danger", width=20, command=self.clear_form).pack(side="left", padx=15)

        # Résultat
        self.result_text = scrolledtext.ScrolledText(
            form_frame, width=70, height=10, state="disabled",
            background=self.colors["white"], foreground=self.colors["blue"],
            font=("Courier", 11)
        )
        self.result_text.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

    # ----------------- HISTORY -----------------
    def create_history_tab(self):
        controls = ttk.Frame(self.history_frame)
        controls.pack(pady=10, fill="x")

        tb.Button(controls, text="🔄 Actualiser", bootstyle="info", width=15, command=self.load_history).pack(side="left", padx=10)
        tb.Button(controls, text="⬇ Exporter CSV", bootstyle="secondary", width=15, command=self.export_to_csv).pack(side="left", padx=10)

        columns = ("id", "name", "date", "market_budget", "employee_salary", "product_costs", "total_costs", "profit")
        self.history_tree = ttk.Treeview(self.history_frame, columns=columns, show="headings", height=18)

        headers = ["ID", "Nom", "Date", "Budget", "Salaires", "Produits", "Total Coûts", "Profit"]
        for col, head in zip(columns, headers):
            self.history_tree.heading(col, text=head)
            self.history_tree.column(col, width=120, anchor="center")

        self.history_tree.pack(fill="both", expand=True, padx=20, pady=20)
        self.load_history()

    # ----------------- CALCUL -----------------
    def calculate_profit(self):
        try:
            name = self.entries["name"].get().strip()
            market_budget = float(self.entries["market_budget"].get() or 0)
            employee_salary = float(self.entries["employee_salary"].get() or 0)
            product_costs = float(self.entries["product_costs"].get() or 0)

            if not name:
                return

            total_costs = employee_salary + product_costs
            profit = market_budget - total_costs
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Enregistrement automatique
            self.cursor.execute('''
                INSERT INTO projects (name, date, market_budget, employee_salary, product_costs, total_costs, profit)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, date, market_budget, employee_salary, product_costs, total_costs, profit))
            self.conn.commit()

            # Affichage résultat
            result = (
                f"📌 Projet: {name}\n📅 Date: {date}\n"
                f"-----------------------------\n"
                f"Budget marché: {market_budget:.2f} €\n"
                f"Salaires: {employee_salary:.2f} €\n"
                f"Produits: {product_costs:.2f} €\n"
                f"Total coûts: {total_costs:.2f} €\n"
                f"=============================\n"
                f"💰 PROFIT: {profit:.2f} €"
            )
            self.result_text.config(state="normal")
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state="disabled")

            # Mise à jour statistiques et graphique
            self.total_projects_label.config(text=f"📊 Total Projets: {self.get_total_projects()}")
            self.total_profit_label.config(text=f"💰 Profit Global: {self.get_total_profit():.2f} €")
            self.show_profit_graph()

        except ValueError:
            return

    # ----------------- CLEAR -----------------
    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.result_text.config(state="normal")
        self.result_text.delete(1.0, tk.END)
        self.result_text.config(state="disabled")

    # ----------------- HISTORY -----------------
    def load_history(self):
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)
        self.cursor.execute('SELECT * FROM projects ORDER BY date DESC')
        for project in self.cursor.fetchall():
            self.history_tree.insert('', 'end', values=project)

    # ----------------- STATS -----------------
    def get_total_projects(self):
        self.cursor.execute('SELECT COUNT(*) FROM projects')
        return self.cursor.fetchone()[0]

    def get_total_profit(self):
        self.cursor.execute('SELECT SUM(profit) FROM projects')
        result = self.cursor.fetchone()[0]
        return result if result else 0.0

    def export_to_csv(self):
        try:
            self.cursor.execute('SELECT * FROM projects ORDER BY date DESC')
            projects = self.cursor.fetchall()
            with open('projets_construction.csv', 'w', encoding='utf-8') as f:
                f.write("ID;Nom;Date;Budget;Salaires;Produits;Total;Profit\n")
                for p in projects:
                    f.write(";".join(map(str, p)) + "\n")
        except Exception:
            pass

    # ----------------- GRAPH -----------------
    def show_profit_graph(self):
        # Supprimer ancien graphique
        for widget in self.graph_frame.winfo_children():
            widget.destroy()

        self.cursor.execute('SELECT name, profit FROM projects ORDER BY date')
        data = self.cursor.fetchall()
        if not data:
            return

        names = [d[0] for d in data]
        profits = [d[1] for d in data]

        fig, ax = plt.subplots(figsize=(9,4))

        # Tracer la tendance
        ax.plot(names, profits, marker='o', color='#007bff', linewidth=2, markersize=8)

        # Colorer les points selon positif ou négatif
        for i, profit in enumerate(profits):
            color = 'green' if profit >= 0 else 'orange'
            ax.plot(i, profit, marker='o', color=color, markersize=10)
            ax.text(i, profit + (0.05 * max(profits)), f"{profit:.0f}€", ha='center', va='bottom', fontweight='bold')

        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=45, ha='right', fontsize=10)
        ax.set_ylabel("Profit (€)")
        ax.set_title("📈 Tendance des Profits par Projet")
        ax.grid(True, linestyle='--', alpha=0.5)

        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


# ----------------- MAIN -----------------
if __name__ == "__main__":
    root = tb.Window(themename="flatly")
    app = ConstructionProfitApp(root)
    root.mainloop()
