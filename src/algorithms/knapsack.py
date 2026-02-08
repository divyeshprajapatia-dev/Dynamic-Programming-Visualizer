import tkinter as tk
from tkinter import ttk
from src.utils.visualizer import VisualizerBase
from src.utils.colors import (
    BACKGROUND, HIGHLIGHT_CURRENT, HIGHLIGHT_COMPARE, 
    HIGHLIGHT_DONE, HIGHLIGHT_TRACE, ACCENT,
    GRID_BG, SUCCESS_TEXT
)

class KnapsackVisualizer(VisualizerBase):
    def create_input_widgets(self, parent):
        tk.Label(parent, text="Capacity (W):", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_capacity = tk.Entry(parent)
        self.entry_capacity.pack(fill=tk.X, padx=5, pady=2)
        self.entry_capacity.insert(0, "7")

        tk.Label(parent, text="Weights (comma sep):", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_weights = tk.Entry(parent)
        self.entry_weights.pack(fill=tk.X, padx=5, pady=2)
        self.entry_weights.insert(0, "1, 3, 4, 5")

        tk.Label(parent, text="Values (comma sep):", bg=BACKGROUND).pack(fill=tk.X)
        self.entry_values = tk.Entry(parent)
        self.entry_values.pack(fill=tk.X, padx=5, pady=2)
        self.entry_values.insert(0, "1, 4, 5, 7")

    def on_generate(self):
        try:
            self.capacity = int(self.entry_capacity.get())
            self.weights = [int(x.strip()) for x in self.entry_weights.get().split(",")]
            self.values = [int(x.strip()) for x in self.entry_values.get().split(",")]
            
            if len(self.weights) != len(self.values):
                self.log("Error: Weights and Values must have same count")
                return
            
            self.n_items = len(self.weights)
            
            # Setup Grid
            # Columns: 0 to W (W+1 cols)
            # Rows: 0 to n (n+1 rows)
            
            headers_col = [str(w) for w in range(self.capacity + 1)]
            headers_row = ["Init"] + [f"Item {i+1} (w={self.weights[i]}, v={self.values[i]})" for i in range(self.n_items)]
            
            self.draw_grid(self.n_items + 1, self.capacity + 1, 
                           cell_width=50, cell_height=40, 
                           headers_row=headers_row, headers_col=headers_col)
            
            self.generator = self.algorithm_generator()
            self.log("Initialized. Click 'Start' or 'Step Forward'.")
            self.set_result("Result: Ready")
            
        except ValueError:
            self.log("Invalid Input: Please enter integers.")

    def algorithm_generator(self):
        W = self.capacity
        wt = self.weights
        val = self.values
        n = self.n_items
        K = [[0 for x in range(W + 1)] for x in range(n + 1)]

        self.log(f"Starting Knapsack Logic.")
        self.log(f"Capacity: {W}, Items: {n}")

        # Initialize base case (Row 0)
        for w in range(W + 1):
             self.update_cell(0, w, 0)
             self.highlight_cell(0, w, HIGHLIGHT_DONE)
             # yield
        self.log("Initialized Row 0 (0 items) with 0.")
        yield

        for i in range(1, n + 1):
            weight = wt[i-1]
            value = val[i-1]
            self.log(f"Processing Item {i}: Weight={weight}, Value={value}")
            
            for w in range(W + 1):
                self.highlight_cell(i, w, HIGHLIGHT_CURRENT)  # Highlight current cell being calculated
                
                # Highlight dependencies
                # Previous row, same weight
                self.highlight_cell(i-1, w, HIGHLIGHT_COMPARE)
                
                if weight <= w:
                    # Previous row, w - weight
                    prev_w_idx = w - weight
                    self.highlight_cell(i-1, prev_w_idx, HIGHLIGHT_COMPARE)
                    
                    val_include = value + K[i-1][prev_w_idx]
                    val_exclude = K[i-1][w]
                    
                    self.log(f"Cell[{i}][{w}]: Max(Inc: {value}+{K[i-1][prev_w_idx]}, Exc: {val_exclude})")
                    
                    K[i][w] = max(val_include, val_exclude)
                else:
                    self.log(f"Cell[{i}][{w}]: Item heavy ({weight} > {w}), Copy Max({K[i-1][w]})")
                    K[i][w] = K[i-1][w]
                
                self.update_cell(i, w, K[i][w])
                yield
                
                # Restore colors of dependencies
                self.highlight_cell(i-1, w, GRID_BG) # Or whatever default
                if weight <= w:
                     self.highlight_cell(i-1, w-weight, GRID_BG)
                
                self.highlight_cell(i, w, HIGHLIGHT_DONE) # Mark as done

        final_res = K[n][W]
        self.log(f"DP Table Filled. Max Value: {final_res}")
        self.set_result(f"Max Value: {final_res}")
        
        # Traceback
        self.log("Starting Traceback to find items...")
        res = final_res
        w = W
        items_selected = []
        
        # Highlight the starting point
        current_color = HIGHLIGHT_TRACE
        self.highlight_cell(n, w, current_color)
        yield

        for i in range(n, 0, -1):
            self.highlight_cell(i, w, HIGHLIGHT_CURRENT) # Focus current
            val_current = K[i][w]
            val_above = K[i-1][w]
            
            self.log(f"Checking Item {i} at K[{i}][{w}] vs K[{i-1}][{w}]")
            
            # Flash comparison
            self.highlight_cell(i-1, w, HIGHLIGHT_COMPARE)
            yield
            
            if res == K[i-1][w]:
                self.log(f"{res} == {val_above}. Item {i} NOT included.")
                self.highlight_cell(i, w, GRID_BG) # Unmark current path step if not key? Maybe keep trace
                self.highlight_cell(i, w, HIGHLIGHT_TRACE)
            else:
                self.log(f"{res} != {val_above}. Item {i} INCLUDED.")
                items_selected.append(i)
                res = res - val[i-1]
                w = w - wt[i-1]
                
                self.highlight_cell(i, w + wt[i-1], SUCCESS_TEXT) # Make selected items very distinct? Or just Trace color.
                # Actually let's make the selected path distinct
                self.canvas.itemconfig(self.cells[(i, w + wt[i-1])], fill=ACCENT) # Gold for selected
            
            self.highlight_cell(i-1, w + (wt[i-1] if i in items_selected else 0), GRID_BG) # Cleanup compare
            
            # Move to next step in path
            self.highlight_cell(i-1, w, HIGHLIGHT_TRACE)
            yield

        self.log(f"Traceback complete. Items: {items_selected[::-1]}")
        self.set_result(f"Max Value: {final_res} | Items: {items_selected[::-1]}")
