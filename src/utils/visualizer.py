import tkinter as tk
from tkinter import ttk, font
import time
from src.utils.colors import (
    BACKGROUND, PRIMARY, SECONDARY, TEXT_MAIN,
    GRID_BG, GRID_BORDER, GRID_HEADER_TEXT,
    HIGHLIGHT_CURRENT, HIGHLIGHT_COMPARE, HIGHLIGHT_DONE, HIGHLIGHT_TRACE,
    SUCCESS_TEXT, ACCENT
)

class VisualizerBase:
    def __init__(self, parent, title):
        self.parent = parent
        self.title = title
        self.steps = [] # List or generator of steps
        self.current_step = 0
        self.delay = 0.5
        self.paused = False
        self.running = False
        self.generator = None

        # Setup fonts
        self.header_font = font.Font(family="Helvetica", size=16, weight="bold")
        self.normal_font = font.Font(family="Helvetica", size=11)
        self.cell_font = font.Font(family="Courier", size=10, weight="bold")

        self._setup_ui()

    def _setup_ui(self):
        # Main Container
        self.main_frame = tk.Frame(self.parent, bg=BACKGROUND)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Header
        header_frame = tk.Frame(self.main_frame, bg=BACKGROUND)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        lbl_title = tk.Label(header_frame, text=self.title, font=self.header_font, bg=BACKGROUND, fg=PRIMARY)
        lbl_title.pack(side=tk.LEFT)

        # Controls
        controls_frame = tk.Frame(header_frame, bg=BACKGROUND)
        controls_frame.pack(side=tk.RIGHT)

        self.btn_back = ttk.Button(controls_frame, text="Current Step", command=self.on_start, state=tk.NORMAL) # Changed semantics, simplified for now
        self.btn_start = ttk.Button(controls_frame, text="Start/Pause", command=self.toggle_pause)
        self.btn_step = ttk.Button(controls_frame, text="Step Forward", command=self.step_forward)
        self.btn_reset = ttk.Button(controls_frame, text="Reset", command=self.reset)

        # self.btn_back.pack(side=tk.LEFT, padx=2)
        self.btn_start.pack(side=tk.LEFT, padx=2)
        self.btn_step.pack(side=tk.LEFT, padx=2)
        self.btn_reset.pack(side=tk.LEFT, padx=2)
        
        # Speed Control
        tk.Label(controls_frame, text="Speed:", bg=BACKGROUND).pack(side=tk.LEFT, padx=(10, 2))
        self.speed_scale = tk.Scale(controls_frame, from_=0.1, to=2.0, orient=tk.HORIZONTAL, resolution=0.1, length=100, bg=BACKGROUND, highlightthickness=0)
        self.speed_scale.set(0.5)
        self.speed_scale.pack(side=tk.LEFT)
        self.speed_scale.bind("<ButtonRelease-1>", lambda event: self.update_speed())

        # Content Area (Split into Input/Viz/Explanation)
        content_pane = tk.PanedWindow(self.main_frame, orient=tk.HORIZONTAL, sashwidth=5, bg=GRID_BORDER)
        content_pane.pack(fill=tk.BOTH, expand=True)

        # Left: Input & Explanation
        left_frame = tk.Frame(content_pane, bg=BACKGROUND)
        content_pane.add(left_frame, minsize=250, width=300)

        self._input_frame = tk.LabelFrame(left_frame, text="Input", bg=BACKGROUND, fg=TEXT_MAIN, font=self.normal_font)
        self._input_frame.pack(fill=tk.X, padx=5, pady=5)
        self.create_input_widgets(self._input_frame) # To be implemented by subclasses

        self.btn_generate = ttk.Button(left_frame, text="Initialize", command=self.on_generate)
        self.btn_generate.pack(pady=5)

        explain_frame = tk.LabelFrame(left_frame, text="Explanation / Trace", bg=BACKGROUND, fg=TEXT_MAIN, font=self.normal_font)
        explain_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.explain_text = tk.Text(explain_frame, bg="white", height=10, width=30, state=tk.DISABLED, font=self.normal_font, wrap=tk.WORD)
        self.explain_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Right: Visualization (Canvas)
        right_frame = tk.Frame(content_pane, bg=BACKGROUND)
        content_pane.add(right_frame, minsize=400)
        
        self.canvas = tk.Canvas(right_frame, bg="white", highlightthickness=1, highlightbackground=GRID_BORDER)
        v_scroll = tk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        h_scroll = tk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Final Answer Display (Bottom of Right Frame)
        self.result_frame = tk.Frame(right_frame, bg=BACKGROUND, height=50)
        self.result_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        self.lbl_result = tk.Label(self.result_frame, text="Result: Not Started", font=("Helvetica", 14, "bold"), bg=BACKGROUND, fg=TEXT_MAIN)
        self.lbl_result.pack()

    def create_input_widgets(self, parent):
        """Override this to add input fields"""
        pass

    def on_generate(self):
        """Override this to initialize the algorithm"""
        pass
    
    def on_start(self):
         """Start the visualization"""
         pass

    def log(self, message):
        self.explain_text.config(state=tk.NORMAL)
        self.explain_text.insert(tk.END, f"• {message}\n")
        self.explain_text.see(tk.END)
        self.explain_text.config(state=tk.DISABLED)

    def clear_log(self):
        self.explain_text.config(state=tk.NORMAL)
        self.explain_text.delete(1.0, tk.END)
        self.explain_text.config(state=tk.DISABLED)

    def draw_grid(self, rows, cols, cell_width=50, cell_height=30, headers_row=None, headers_col=None):
        self.canvas.delete("all")
        self.cells = {} # (row, col) -> item_id
        self.text_ids = {} # (row, col) -> text_id
        
        start_x = 60
        start_y = 60
        
        # Draw Column Headers
        if headers_col:
            for c, text in enumerate(headers_col):
                x = start_x + c * cell_width
                self.canvas.create_text(x + cell_width/2, start_y - 15, text=str(text), font=self.normal_font, fill=GRID_HEADER_TEXT)
        
        # Draw Row Headers
        if headers_row:
             for r, text in enumerate(headers_row):
                y = start_y + r * cell_height
                self.canvas.create_text(start_x - 30, y + cell_height/2, text=str(text), font=self.normal_font, fill=GRID_HEADER_TEXT)

        for r in range(rows):
            for c in range(cols):
                x1 = start_x + c * cell_width
                y1 = start_y + r * cell_height
                x2 = x1 + cell_width
                y2 = y1 + cell_height
                
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, outline=GRID_BORDER, fill=GRID_BG, tags="grid")
                text = self.canvas.create_text(x1 + cell_width/2, y1 + cell_height/2, text="", font=self.cell_font, fill=TEXT_MAIN)
                
                self.cells[(r, c)] = rect
                self.text_ids[(r, c)] = text
        
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def update_cell(self, row, col, value, color=None):
        if (row, col) in self.text_ids:
            self.canvas.itemconfig(self.text_ids[(row, col)], text=str(value))
        if color and (row, col) in self.cells:
             self.canvas.itemconfig(self.cells[(row, col)], fill=color)

    def highlight_cell(self, row, col, color=HIGHLIGHT_CURRENT):
         if (row, col) in self.cells:
             self.canvas.itemconfig(self.cells[(row, col)], fill=color)

    def set_result(self, text):
        self.lbl_result.config(text=text, fg=SUCCESS_TEXT)

    def update_speed(self):
        self.delay = self.speed_scale.get()

    def toggle_pause(self):
        if not self.running:
             self.running = True
             self.paused = False
             self.btn_start.config(text="Pause")
             self.run_process()
        else:
             self.paused = not self.paused
             self.btn_start.config(text="Resume" if self.paused else "Pause")
             if not self.paused:
                 self.run_process()

    def step_forward(self):
        if self.generator:
            try:
                next(self.generator)
            except StopIteration:
                self.running = False
                self.generator = None
                self.btn_start.config(text="Finished", state=tk.DISABLED)

    def run_process(self):
        if self.paused or not self.running or not self.generator:
            return
        
        try:
            next(self.generator)
            self.parent.after(int(self.delay * 1000), self.run_process)
        except StopIteration:
            self.running = False
            self.generator = None
            self.btn_start.config(text="Finished", state=tk.DISABLED)

    def reset(self):
        self.running = False
        self.paused = False
        self.generator = None
        self.btn_start.config(text="Start", state=tk.NORMAL)
        self.canvas.delete("all")
        self.clear_log()
        self.set_result("Result: Not Started")
