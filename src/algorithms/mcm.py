import tkinter as tk
import sys
from src.utils.visualizer import VisualizerBase
from src.utils.colors import (
    BACKGROUND, GRID_BORDER, GRID_BG, 
    HIGHLIGHT_DONE, HIGHLIGHT_CURRENT, HIGHLIGHT_COMPARE, HIGHLIGHT_TRACE
)

class MCMVisualizer(VisualizerBase):
    def create_input_widgets(self, parent):
        tk.Label(parent, text="Dimensions (comma sep):", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_dims = tk.Entry(parent)
        self.entry_dims.pack(fill=tk.X, padx=5, pady=2)
        self.entry_dims.insert(0, "10, 20, 30, 40, 30")
        tk.Label(parent, text="Example: 10, 20, 30 means A(10x20), B(20x30)", font=("Helvetica", 9), bg=BACKGROUND).pack(fill=tk.X)

    def on_generate(self):
        try:
            raw_dims = self.entry_dims.get().strip().split(",")
            self.p = [int(x.strip()) for x in raw_dims]
            if len(self.p) < 2:
                self.log("Error: Need at least 2 dimensions (1 matrix).")
                return
            
            self.n_matrices = len(self.p) - 1
            self.n = self.n_matrices
            
            self.draw_mcm_grids()
            
            self.generator = self.algorithm_generator()
            self.log("Initialized MCM. Outputting Cost Table (M) and Split Table (S).")
            self.set_result("Result: Ready")
            
        except ValueError:
            self.log("Invalid Input: Please enter integers.")

    def draw_mcm_grids(self):
        self.canvas.delete("all")
        self.cells = {} # (table_type, row, col) -> item_id
        self.text_ids = {} # (table_type, row, col) -> text_id
        
        n = self.n
        cell_size = 40
        
        # M Table (Cost)
        start_x_m = 50
        start_y_m = 50
        
        self.canvas.create_text(start_x_m + (n*cell_size)/2, start_y_m - 25, text="Cost Table (m)", font=self.header_font)
        
        for r in range(1, n + 1):
            for c in range(1, n + 1):
                # Only upper triangle needed
                if r <= c:
                    x1 = start_x_m + (c-1) * cell_size
                    y1 = start_y_m + (r-1) * cell_size
                    x2 = x1 + cell_size
                    y2 = y1 + cell_size
                    
                    rect = self.canvas.create_rectangle(x1, y1, x2, y2, outline=GRID_BORDER, fill=GRID_BG)
                    text = self.canvas.create_text(x1 + cell_size/2, y1 + cell_size/2, text="", font=self.cell_font)
                    
                    self.cells[('m', r, c)] = rect
                    self.text_ids[('m', r, c)] = text
                    
                    # Row/Col headers for M
                    if r == 1:
                        self.canvas.create_text(x1 + cell_size/2, start_y_m - 10, text=str(c), font=("Helvetica", 8))
                    if c == n:
                        self.canvas.create_text(start_x_m - 10, y1 + cell_size/2, text=str(r), font=("Helvetica", 8))

        # S Table (Split) - Positioned to the right
        start_x_s = start_x_m + (n * cell_size) + 50
        start_y_s = start_y_m
        
        self.canvas.create_text(start_x_s + (n*cell_size)/2, start_y_s - 25, text="Split Table (s)", font=self.header_font)

        for r in range(1, n + 1):
            for c in range(1, n + 1):
                if r < c: # Strict upper triangle for splits
                    x1 = start_x_s + (c-1) * cell_size
                    y1 = start_y_s + (r-1) * cell_size
                    x2 = x1 + cell_size
                    y2 = y1 + cell_size
                    
                    rect = self.canvas.create_rectangle(x1, y1, x2, y2, outline=GRID_BORDER, fill=GRID_BG)
                    text = self.canvas.create_text(x1 + cell_size/2, y1 + cell_size/2, text="", font=self.cell_font)
                    
                    self.cells[('s', r, c)] = rect
                    self.text_ids[('s', r, c)] = text
        
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def update_mcm_cell(self, table_type, r, c, value, color=None):
        if (table_type, r, c) in self.text_ids:
            # Format large numbers
            disp_val = str(value)
            if isinstance(value, int) and value > 9999:
                 disp_val = "Inf" if value > 999999 else str(value)
            self.canvas.itemconfig(self.text_ids[(table_type, r, c)], text=disp_val)
        
        if color and (table_type, r, c) in self.cells:
             self.canvas.itemconfig(self.cells[(table_type, r, c)], fill=color)

    def highlight_mcm(self, table_type, r, c, color):
        if (table_type, r, c) in self.cells:
             self.canvas.itemconfig(self.cells[(table_type, r, c)], fill=color)

    def algorithm_generator(self):
        n = self.n
        p = self.p
        m = [[0 for x in range(n + 1)] for x in range(n + 1)]
        s = [[0 for x in range(n + 1)] for x in range(n + 1)]
        
        # Init diagonals (cost 0)
        for i in range(1, n + 1):
            m[i][i] = 0
            self.update_mcm_cell('m', i, i, 0)
            self.highlight_mcm('m', i, i, HIGHLIGHT_DONE)
        yield
        
        # L is chain length
        for L in range(2, n + 1):
            for i in range(1, n - L + 2):
                j = i + L - 1
                m[i][j] = float('inf')
                
                self.log(f"Computing m[{i},{j}] (Len {L})")
                self.highlight_mcm('m', i, j, HIGHLIGHT_CURRENT)  # Highlight target in M
                if i < j: self.highlight_mcm('s', i, j, HIGHLIGHT_CURRENT) # Highlight target in S
                
                for k in range(i, j):
                    # q = m[i, k] + m[k+1, j] + p[i-1]*p[k]*p[j]
                    q = m[i][k] + m[k+1][j] + p[i-1]*p[k]*p[j]
                    
                    self.log(f"  Split at k={k}: m[{i}][{k}] + m[{k+1}][{j}] + cost = {q}")
                    
                    # Highlight dependencies temporarily
                    self.highlight_mcm('m', i, k, HIGHLIGHT_COMPARE)
                    self.highlight_mcm('m', k+1, j, HIGHLIGHT_COMPARE)
                    yield
                    
                    if q < m[i][j]:
                        m[i][j] = q
                        s[i][j] = k
                        self.update_mcm_cell('m', i, j, q)
                        self.update_mcm_cell('s', i, j, k)
                    
                    # Un-highlight dependencies
                    self.highlight_mcm('m', i, k, GRID_BG if i != k else HIGHLIGHT_DONE) # Keep diagonal done
                    self.highlight_mcm('m', k+1, j, GRID_BG if k+1 != j else HIGHLIGHT_DONE)
                
                self.highlight_mcm('m', i, j, HIGHLIGHT_DONE)
                if i < j: self.highlight_mcm('s', i, j, HIGHLIGHT_DONE)

        final_cost = m[1][n]
        self.log(f"Min Cost: {final_cost}")
        self.set_result(f"Min Cost: {final_cost}")
        
        # Traceback Parenthesization
        self.log("Reconstructing Parenthesization...")
        
        # We need to construct the string AND animate.
        # Let's do a synchronized approach.
        yield from self.animate_trace(s, 1, n)
        
        # Final result (re-compute or store)
        final_parens = self.get_parens_str(s, 1, n)
        self.log(f"Optimal Parenthesization: {final_parens}")
        self.set_result(f"Cost: {final_cost} | {final_parens}")

    def animate_trace(self, s, i, j):
        if i == j:
             return
        
        k = s[i][j]
        # Highlight split point used
        self.highlight_mcm('s', i, j, HIGHLIGHT_TRACE)
        self.log(f"Split A{i}..A{j} at k={k}")
        yield
        
        yield from self.animate_trace(s, i, k)
        yield from self.animate_trace(s, k+1, j)

    def get_parens_str(self, s, i, j):
        if i == j:
            return f"A{i}"
        else:
            k = s[i][j]
            left = self.get_parens_str(s, i, k)
            right = self.get_parens_str(s, k+1, j)
            return f"({left} {right})"
