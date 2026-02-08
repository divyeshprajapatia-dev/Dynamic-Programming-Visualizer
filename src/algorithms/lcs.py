import tkinter as tk
from src.utils.visualizer import VisualizerBase
from src.utils.colors import (
    BACKGROUND, HIGHLIGHT_DONE, HIGHLIGHT_CURRENT, 
    HIGHLIGHT_COMPARE, HIGHLIGHT_TRACE, GRID_BG, ACCENT
)

class LCSVisualizer(VisualizerBase):
    def create_input_widgets(self, parent):
        tk.Label(parent, text="String 1:", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_s1 = tk.Entry(parent)
        self.entry_s1.pack(fill=tk.X, padx=5, pady=2)
        self.entry_s1.insert(0, "AGGTAB")

        tk.Label(parent, text="String 2:", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_s2 = tk.Entry(parent)
        self.entry_s2.pack(fill=tk.X, padx=5, pady=2)
        self.entry_s2.insert(0, "GXTXAYB")

    def on_generate(self):
        self.s1 = self.entry_s1.get().strip()
        self.s2 = self.entry_s2.get().strip()
        
        if not self.s1 or not self.s2:
            self.log("Error: Both strings must be non-empty.")
            return

        self.m = len(self.s1)
        self.n = len(self.s2)
        
        # Grid: (m+1) rows, (n+1) cols
        headers_col = ["Init"] + list(self.s2)
        headers_row = ["Init"] + list(self.s1)
        
        self.draw_grid(self.m + 1, self.n + 1, 
                       cell_width=40, cell_height=40, 
                       headers_row=headers_row, headers_col=headers_col)
        
        self.generator = self.algorithm_generator()
        self.log("Initialized LCS. Ready to start.")
        self.set_result("Result: Ready")

    def algorithm_generator(self):
        m = self.m
        n = self.n
        L = [[0 for x in range(n + 1)] for x in range(m + 1)]
        
        self.log(f"Finding LCS of '{self.s1}' and '{self.s2}'")

        # Init first row/col
        for i in range(m + 1):
             L[i][0] = 0
             self.update_cell(i, 0, 0)
             self.highlight_cell(i, 0, HIGHLIGHT_DONE)
        for j in range(n + 1):
             L[0][j] = 0
             self.update_cell(0, j, 0)
             self.highlight_cell(0, j, HIGHLIGHT_DONE)
        yield

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                char1 = self.s1[i-1]
                char2 = self.s2[j-1]
                
                self.highlight_cell(i, j, HIGHLIGHT_CURRENT)
                self.log(f"Comparing s1[{i-1}]='{char1}' with s2[{j-1}]='{char2}'")
                
                if char1 == char2:
                    self.highlight_cell(i-1, j-1, HIGHLIGHT_COMPARE) # Diagonal
                    self.log(f"Match! 1 + L[{i-1}][{j-1}]")
                    L[i][j] = 1 + L[i-1][j-1]
                else:
                    self.highlight_cell(i-1, j, HIGHLIGHT_COMPARE) # Up
                    self.highlight_cell(i, j-1, HIGHLIGHT_COMPARE) # Left
                    self.log(f"No match. Max(Up: {L[i-1][j]}, Left: {L[i][j-1]})")
                    L[i][j] = max(L[i-1][j], L[i][j-1])
                
                self.update_cell(i, j, L[i][j])
                yield 
                
                # Cleanup highlight
                self.highlight_cell(i, j, HIGHLIGHT_DONE)
                if char1 == char2:
                    self.highlight_cell(i-1, j-1, GRID_BG)
                else:
                    self.highlight_cell(i-1, j, GRID_BG)
                    self.highlight_cell(i, j-1, GRID_BG)

        final_len = L[m][n]
        self.log(f"LCS Length: {final_len}")
        self.set_result(f"Length: {final_len}")
        
        # Traceback
        self.log("Starting Traceback...")
        idx = final_len
        lcs_chars = [""] * (idx + 1) # temp buffer
        lcs_res = ""
        
        i = m
        j = n
        self.highlight_cell(i, j, HIGHLIGHT_TRACE)
        yield
        
        while i > 0 and j > 0:
            self.highlight_cell(i, j, HIGHLIGHT_CURRENT)
            char1 = self.s1[i-1]
            char2 = self.s2[j-1]
            
            if char1 == char2:
                self.log(f"Match at '{char1}'. Going diagonal.")
                lcs_res = char1 + lcs_res
                
                # Mark as part of solution
                self.canvas.itemconfig(self.cells[(i, j)], fill=ACCENT)
                self.highlight_cell(i-1, j-1, HIGHLIGHT_TRACE)
                
                i -= 1
                j -= 1
            elif L[i-1][j] > L[i][j-1]:
                self.log("Up is larger. Moving Up.")
                self.highlight_cell(i-1, j, HIGHLIGHT_TRACE)
                # self.highlight_cell(i, j, HIGHLIGHT_DONE) # Reset current if not part of path
                self.canvas.itemconfig(self.cells[(i, j)], fill=HIGHLIGHT_TRACE) # Just trace path
                i -= 1
            else:
                 self.log("Left is larger (or equal). Moving Left.")
                 self.highlight_cell(i, j-1, HIGHLIGHT_TRACE)
                 self.canvas.itemconfig(self.cells[(i, j)], fill=HIGHLIGHT_TRACE) # Just trace path
                 j -= 1
            yield
            
        self.log(f"LCS Found: {lcs_res}")
        self.set_result(f"Length: {final_len} | LCS: {lcs_res}")
