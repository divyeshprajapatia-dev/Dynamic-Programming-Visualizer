import tkinter as tk
from tkinter import ttk
import sys
import os

# Add project root to path so imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.colors import (
    BACKGROUND, PRIMARY, SECONDARY, TEXT_MAIN
)
# Import algorithms ( placeholders for now if files don't exist yet, but structure is ready)
# from src.algorithms.knapsack import KnapsackVisualizer
# from src.algorithms.lcs import LCSVisualizer
# from src.algorithms.mcm import MCMVisualizer

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DP Algorithm Visualizer")
        self.root.geometry("1100x700")
        self.root.configure(bg=BACKGROUND)

        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', font=('Helvetica', 10), background=PRIMARY, foreground='white', borderwidth=0)
        style.map('TButton', background=[('active', SECONDARY)])
        
        # Title
        title_frame = tk.Frame(root, bg=SECONDARY, height=60)
        title_frame.pack(fill=tk.X)
        title_lbl = tk.Label(title_frame, text="Dynamic Programming Visualizer", font=("Helvetica", 20, "bold"), bg=SECONDARY, fg="white")
        title_lbl.pack(pady=15)

        # Sidebar Menu
        menu_frame = tk.Frame(root, bg="#CBD5E1", width=200)
        menu_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        # Content Area
        self.content_frame = tk.Frame(root, bg=BACKGROUND)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Menu Buttons
        self.add_menu_button(menu_frame, "0/1 Knapsack", self.show_knapsack)
        self.add_menu_button(menu_frame, "Longest Common Subsequence", self.show_lcs)
        self.add_menu_button(menu_frame, "Matrix Chain Multiplication", self.show_mcm)
        self.add_menu_button(menu_frame, "Exit", root.quit)

        self.current_visualizer = None
        
        # Show default welcome screen
        self.show_welcome()

    def add_menu_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command, 
                        bg="white", fg=TEXT_MAIN, 
                        font=("Helvetica", 12), 
                        relief=tk.FLAT, 
                        padx=10, pady=10, 
                        anchor="w")
        btn.pack(fill=tk.X, padx=2, pady=1)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        self.current_visualizer = None

    def show_welcome(self):
        self.clear_content()
        lbl = tk.Label(self.content_frame, text="Select an Algorithm to Visualize", font=("Helvetica", 18), bg=BACKGROUND, fg=SECONDARY)
        lbl.pack(expand=True)

    def show_knapsack(self):
        self.clear_content()
        from src.algorithms.knapsack import KnapsackVisualizer
        self.current_visualizer = KnapsackVisualizer(self.content_frame, "0/1 Knapsack Problem")

    def show_lcs(self):
        self.clear_content()
        from src.algorithms.lcs import LCSVisualizer
        self.current_visualizer = LCSVisualizer(self.content_frame, "Longest Common Subsequence")

    def show_mcm(self):
        self.clear_content()
        from src.algorithms.mcm import MCMVisualizer
        self.current_visualizer = MCMVisualizer(self.content_frame, "Matrix Chain Multiplication")

def main():
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
