import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matrix import Matrix
from linear import LinearSystem


class EditableMatrixTable:
    def __init__(self, parent, rows=3, cols=3):
        self.frame = tk.LabelFrame(parent, text="Matrix",
                                   bg="#982598", fg="#15173D", 
                                   font=("Arial", 12, "bold"),
                                   relief=tk.FLAT, bd=2)
        self.rows = rows
        self.cols = cols
        self.entries = []
        
        self.scrollbar = ttk.Scrollbar(self.frame, orient=tk.HORIZONTAL)
        self.scrollbarVer = ttk.Scrollbar(self.frame, orient=tk.VERTICAL)
        self.scrollbarVer.pack(side=tk.RIGHT, fill=tk.Y)
        self.scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Canvas(self.frame, bg="#982598", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar.config(command=self.canvas.xview)
        self.scrollbarVer.config(command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=self.scrollbar.set)
        
        self.inner_frame = tk.Frame(self.canvas, bg="#982598")
        self.canvas.create_window(0, 0, window=self.inner_frame, anchor=tk.NW)
        
        self.create_table()
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def create_table(self):
        for i in range(self.rows):
            row_entries = []
            for j in range(self.cols):
                entry = tk.Entry(self.inner_frame, width=12, justify='center', 
                               font=("Arial", 12, "bold"),
                               bg="#F1E9E9", fg="#15173D", 
                               relief=tk.FLAT, bd=2)
                entry.grid(row=i, column=j, padx=4, pady=4)
                entry.insert(0, "0.0")
                row_entries.append(entry)
            self.entries.append(row_entries)
    
    def get_matrix(self):
        try:
            data = []
            for i in range(self.rows):
                row = []
                for j in range(self.cols):
                    val = float(self.entries[i][j].get())
                    row.append(val)
                data.append(row)
            return Matrix(data=data)
        except ValueError:
            messagebox.showerror("Error", "All cells must contain numbers")
            return None
    
    def set_matrix(self, matrix):

        self.rows = matrix.rows
        self.cols = matrix.cols
        
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        
        self.entries = []
        self.create_table()
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        for i in range(matrix.rows):
            for j in range(matrix.cols):
                self.entries[i][j].delete(0, tk.END)
                self.entries[i][j].insert(0, f"{matrix.data[i][j]:.2f}")
    
    def clear(self):
        for row in self.entries:
            for entry in row:
                entry.delete(0, tk.END)
                entry.insert(0, "0.0")
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)


class GaussWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Gaussian Elimination — Linear System Solver")
        self.window.geometry("1400x920")
        self.window.configure(bg="#F1E9E9")
        self.n = 3

        outer = tk.Frame(self.window, bg="#F1E9E9")
        outer.pack(fill=tk.BOTH, expand=True)

        self._canvas = tk.Canvas(outer, bg="#F1E9E9", highlightthickness=0)
        vscroll = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(self._canvas, bg="#F1E9E9")
        self._canvas_window = self._canvas.create_window((0, 0), window=self._inner, anchor=tk.NW)

        self._inner.bind("<Configure>", self._on_frame_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self.window.bind("<MouseWheel>", self._on_mousewheel)

        self._build_controls()
        self._build_input_section()
        self.build_min_max_inputs(self._canvas)
        self._build_action_buttons()
        self._build_result_section()
        self._build_log()
        self._resize_tables(3)

    def _on_frame_configure(self, event=None):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _build_controls(self):
        f = tk.Frame(self._inner, bg="#982598", pady=5)
        f.pack(fill=tk.X, padx=10, pady=(10, 0))

        tk.Label(f, text="System size n:", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(10, 4))
        self.n_entry = tk.Entry(f, width=4, font=("Arial", 11),
                                bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.n_entry.insert(0, "3")
        self.n_entry.pack(side=tk.LEFT, padx=2)

        for text, cmd in [
            ("Resize",             self._apply_resize),
            ("🔄 Random",          self._generate_random),
            ("📂 Load file [A|b]", self._load_from_file),
        ]:
            ttk.Button(f, text=text, command=cmd).pack(side=tk.LEFT, padx=4)

    def _build_input_section(self):
        lf = tk.LabelFrame(self._inner, text="Input system  A · x = b",
                           bg="#982598", fg="#F1E9E9",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=6)

        self.table_A = EditableMatrixTable(lf, rows=3, cols=3)
        self.table_A.frame.config(text="Matrix A  (n×n)")
        self.table_A.pack(side=tk.LEFT, padx=6, pady=5)

        tk.Label(lf, text="· x =", font=("Arial", 18, "bold"),
                 fg="#15173D", bg="#982598").pack(side=tk.LEFT, padx=6)

        self.table_b = EditableMatrixTable(lf, rows=3, cols=1)
        self.table_b.frame.config(text="Vector b")
        self.table_b.pack(side=tk.LEFT, padx=6, pady=5)

    def build_min_max_inputs(self, parent):
        lf = tk.LabelFrame(self._inner, text="Range for random values",
                           bg="#982598", fg="#F1E9E9",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(lf, text="· x =", font=("Arial", 18, "bold"),
                 fg="#15173D", bg="#982598").pack(side=tk.LEFT, padx=6)

    def _build_action_buttons(self):
        f = tk.Frame(self._inner, bg="#F1E9E9")
        f.pack(fill=tk.X, padx=10, pady=4)

        ttk.Button(f, text="⚡ Solve  (Gauss method)",
                   command=self._solve).pack(side=tk.LEFT, padx=5)
        ttk.Button(f, text="🔄 Find inverse  A⁻¹",
                   command=self._find_inverse).pack(side=tk.LEFT, padx=5)
        ttk.Button(f, text="📐 Condition number",
                   command=self._show_condition).pack(side=tk.LEFT, padx=5)

    def _build_result_section(self):
        row1 = tk.Frame(self._inner, bg="#F1E9E9")
        row1.pack(fill=tk.X, padx=10, pady=4)

        x_lf = tk.LabelFrame(row1, text="Solution  x",
                              bg="#F1E9E9", fg="#15173D",
                              font=("Arial", 11, "bold"), relief=tk.FLAT)
        x_lf.pack(side=tk.LEFT, padx=5)
        self.table_x = EditableMatrixTable(x_lf, rows=3, cols=1)
        self.table_x.pack(padx=3, pady=3)

        l_lf = tk.LabelFrame(row1, text="L  (lower triangular)",
                              bg="#F1E9E9", fg="#15173D",
                              font=("Arial", 11, "bold"), relief=tk.FLAT)
        l_lf.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)
        self.table_L = EditableMatrixTable(l_lf, rows=3, cols=3)
        self.table_L.pack(padx=3, pady=3)

        u_lf = tk.LabelFrame(row1, text="U  (upper triangular)",
                              bg="#F1E9E9", fg="#15173D",
                              font=("Arial", 11, "bold"), relief=tk.FLAT)
        u_lf.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)
        self.table_U = EditableMatrixTable(u_lf, rows=3, cols=3)
        self.table_U.pack(padx=3, pady=3)

        row2 = tk.Frame(self._inner, bg="#F1E9E9")
        row2.pack(fill=tk.X, padx=10, pady=2)

        inv_lf = tk.LabelFrame(row2, text="Inverse matrix  A⁻¹",
                               bg="#F1E9E9", fg="#15173D",
                               font=("Arial", 11, "bold"), relief=tk.FLAT)
        inv_lf.pack(side=tk.LEFT, padx=5)
        self.table_inv = EditableMatrixTable(inv_lf, rows=3, cols=3)
        self.table_inv.pack(padx=3, pady=3)

    def _build_log(self):
        f = tk.Frame(self._inner, bg="#982598")
        f.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(f, text="📝 Gauss Steps Log", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(anchor=tk.W, padx=10, pady=3)
        self.log_text = tk.Text(f, height=14, font=("Courier", 10),
                                bg="#15173D", fg="#E491C9", relief=tk.FLAT)
        log_scroll = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)
        self.log_text.pack(fill=tk.X, padx=10, pady=5)

    def _resize_tables(self, n):
        self.n = n
        zero_sq  = Matrix(rows=n, cols=n)
        zero_vec = Matrix(rows=n, cols=1)
        self.table_A.set_matrix(zero_sq)
        self.table_b.set_matrix(zero_vec)
        self.table_x.set_matrix(zero_vec)
        self.table_L.set_matrix(zero_sq)
        self.table_U.set_matrix(zero_sq)
        self.table_inv.set_matrix(zero_sq)

    def _apply_resize(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid integer ≥ 1", parent=self.window)
            return
        self._resize_tables(n)

    def _generate_random(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid size", parent=self.window)
            return
        A = Matrix.random(n, n, -1000, 1000)
        b = Matrix.random(n, 1, -1000, 1000)
        self.n = n
        self.table_A.set_matrix(A)
        self.table_b.set_matrix(b)
        self._log("🔄 Random system generated.")

    def _load_test1(self):
        A = Matrix(data=[[2.0,  1.0, -1.0],
                         [-3.0, -1.0,  2.0],
                         [-2.0,  1.0,  2.0]])
        b = Matrix(data=[[8.0], [-11.0], [-3.0]])
        self.n = 3
        self.n_entry.delete(0, tk.END)
        self.n_entry.insert(0, "3")
        self.table_A.set_matrix(A)
        self.table_b.set_matrix(b)
        self._log("📋 Test 1 loaded: well-conditioned 3×3 system.")
        self._log("   Expected unique solution:  x₁=2,  x₂=3,  x₃=−1")

    def _load_test2(self):
        n = 4
        data = [[1.0 / (i + j + 1) for j in range(n)] for i in range(n)]
        A = Matrix(data=data)
        b = Matrix(data=[[sum(data[i])] for i in range(n)])
        self.n = n
        self.n_entry.delete(0, tk.END)
        self.n_entry.insert(0, "4")
        self.table_A.set_matrix(A)
        self.table_b.set_matrix(b)
        self._log("📋 Test 2 loaded: ill-conditioned 4×4 Hilbert matrix.")
        self._log("   b = row sums  →  theoretical solution: x = [1,1,1,1]")
        self._log("   (Condition number is very large — numerical errors expected!)")

    def _load_from_file(self):
        filename = filedialog.askopenfilename(
            parent=self.window,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            with open(filename, 'r') as fh:
                rows_raw = [list(map(float, line.split()))
                            for line in fh if line.strip()]
            n = len(rows_raw)
            if not all(len(r) == n + 1 for r in rows_raw):
                raise ValueError(
                    "Expected n rows each with n+1 values (augmented matrix [A|b])."
                )
            A = Matrix(data=[[rows_raw[i][j] for j in range(n)] for i in range(n)])
            b = Matrix(data=[[rows_raw[i][n]] for i in range(n)])
            self.n = n
            self.n_entry.delete(0, tk.END)
            self.n_entry.insert(0, str(n))
            self.table_A.set_matrix(A)
            self.table_b.set_matrix(b)
            self._log(f"📂 Loaded from: {filename}")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _get_system(self):
        A = self.table_A.get_matrix()
        b = self.table_b.get_matrix()
        if A is None or b is None:
            return None
        if A.rows != A.cols:
            messagebox.showerror("Error", "Matrix A must be square (n×n).", parent=self.window)
            return None
        if A.rows != b.rows:
            messagebox.showerror("Error", "A rows must equal b rows.", parent=self.window)
            return None
        return LinearSystem(A, b)

    def _solve(self):
        system = self._get_system()
        if system is None:
            return

        self.log_text.delete(1.0, tk.END)
        try:
            status = system.gauss_solve()
            self._log("\n".join(system.steps_log))

            if status == 'unique':
                self.table_x.set_matrix(system.x)
                self.table_L.set_matrix(system.L)
                self.table_U.set_matrix(system.U)

                cond = system.condition_number()
                cond_str = f"{cond:.4f}" if cond < 1e15 else "∞  (singular)"
                self._log(f"\nCondition number  μ(A) = {cond_str}")
                if cond > 1000:
                    self._log("⚠️  ILL-CONDITIONED matrix (cond > 1000)."
                              "  Numerical errors may be significant.")

                sol = "\n".join(
                    f"  x{i + 1} = {system.x.data[i][0]:.8f}"
                    for i in range(system.x.rows)
                )
                messagebox.showinfo("Unique Solution",
                                    f"Solution found:\n{sol}", parent=self.window)

            elif status == 'no_solution':
                messagebox.showwarning("No Solution",
                                       "The system is inconsistent — it has NO solution.",
                                       parent=self.window)

            elif status == 'infinite':
                messagebox.showinfo("Infinite Solutions",
                                    "The system has INFINITELY MANY solutions.",
                                    parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _find_inverse(self):
        system = self._get_system()
        if system is None:
            return
        try:
            inv = system.find_inverse()
            self.table_inv.set_matrix(inv)

            product = system.A * inv
            n = system.A.rows
            passed = all(
                abs(product.data[i][j] - (1.0 if i == j else 0.0)) < 1e-6
                for i in range(n) for j in range(n)
            )
            self._log("✓ Inverse matrix A⁻¹ computed.")
            self._log("  Verification A·A⁻¹ = I: "
                      + ("PASSED ✓" if passed else "FAILED ✗  (numerical errors)"))
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _show_condition(self):
        system = self._get_system()
        if system is None:
            return
        try:
            cond = system.condition_number()
            cond_str = f"{cond:.4f}" if cond < 1e15 else "∞"
            self._log(f"📐 Condition number  μ(A) = {cond_str}")
            if cond > 1000:
                msg = (f"μ(A) = {cond_str}\n\n"
                       "⚠️  ILL-CONDITIONED matrix!\n"
                       "Numerical solution may be inaccurate.")
            else:
                msg = f"μ(A) = {cond_str}\n\nMatrix is well-conditioned."
            messagebox.showinfo("Condition Number", msg, parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)


class SeidelWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Seidel Iterative Method — Linear System Solver")
        self.window.geometry("1400x900")
        self.window.configure(bg="#F1E9E9")
        self.n = 3

        outer = tk.Frame(self.window, bg="#F1E9E9")
        outer.pack(fill=tk.BOTH, expand=True)

        self._canvas = tk.Canvas(outer, bg="#F1E9E9", highlightthickness=0)
        vscroll = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(self._canvas, bg="#F1E9E9")
        self._canvas_window = self._canvas.create_window((0, 0), window=self._inner, anchor=tk.NW)

        self._inner.bind("<Configure>", self._on_frame_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self.window.bind("<MouseWheel>", self._on_mousewheel)

        self._build_controls()
        self._build_input_section()
        self._build_action_buttons()
        self._build_result_section()
        self._build_log()
        self._resize_tables(3)

    def _on_frame_configure(self, event=None):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _build_controls(self):
        f = tk.Frame(self._inner, bg="#982598", pady=5)
        f.pack(fill=tk.X, padx=10, pady=(10, 0))

        tk.Label(f, text="System size n:", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(10, 4))
        self.n_entry = tk.Entry(f, width=4, font=("Arial", 11),
                                bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.n_entry.insert(0, "3")
        self.n_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(f, text="  Precision (ε):", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(20, 4))
        self.eps_entry = tk.Entry(f, width=10, font=("Arial", 11),
                                  bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.eps_entry.insert(0, "1e-6")
        self.eps_entry.pack(side=tk.LEFT, padx=2)

        ttk.Button(f, text="Resize", command=self._apply_resize).pack(side=tk.LEFT, padx=4)
        ttk.Button(f, text="🔄 Random", command=self._generate_random).pack(side=tk.LEFT, padx=4)
        ttk.Button(f, text="📂 Load file", command=self._load_from_file).pack(side=tk.LEFT, padx=4)

    def _build_input_section(self):
        lf = tk.LabelFrame(self._inner, text="Input system  A · x = b",
                           bg="#982598", fg="#F1E9E9",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=6)

        self.table_A = EditableMatrixTable(lf, rows=3, cols=3)
        self.table_A.frame.config(text="Matrix A  (n×n)")
        self.table_A.pack(side=tk.LEFT, padx=6, pady=5)

        tk.Label(lf, text="· x =", font=("Arial", 18, "bold"),
                 fg="#15173D", bg="#982598").pack(side=tk.LEFT, padx=6)

        self.table_b = EditableMatrixTable(lf, rows=3, cols=1)
        self.table_b.frame.config(text="Vector b")
        self.table_b.pack(side=tk.LEFT, padx=6, pady=5)

    def _build_action_buttons(self):
        f = tk.Frame(self._inner, bg="#F1E9E9")
        f.pack(fill=tk.X, padx=10, pady=4)

        ttk.Button(f, text="⚡ Solve (Seidel method)", command=self._solve).pack(side=tk.LEFT, padx=5)

    def _build_result_section(self):
        lf = tk.LabelFrame(self._inner, text="Solution x",
                           bg="#F1E9E9", fg="#15173D",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=4)
        
        self.table_x = EditableMatrixTable(lf, rows=3, cols=1)
        self.table_x.pack(padx=3, pady=3)

    def _build_log(self):
        f = tk.Frame(self._inner, bg="#982598")
        f.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(f, text="📝 Seidel Iteration Log", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(anchor=tk.W, padx=10, pady=3)
        self.log_text = tk.Text(f, height=14, font=("Courier", 10),
                                bg="#15173D", fg="#E491C9", relief=tk.FLAT)
        log_scroll = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)
        self.log_text.pack(fill=tk.X, padx=10, pady=5)

    def _resize_tables(self, n):
        self.n = n
        zero_sq = Matrix(rows=n, cols=n)
        zero_vec = Matrix(rows=n, cols=1)
        self.table_A.set_matrix(zero_sq)
        self.table_b.set_matrix(zero_vec)
        self.table_x.set_matrix(zero_vec)

    def _apply_resize(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid integer ≥ 1", parent=self.window)
            return
        self._resize_tables(n)

    def _generate_random(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid size", parent=self.window)
            return
        A = Matrix.random(n, n, -100, 100)
        b = Matrix.random(n, 1, -100, 100)
        self.n = n
        self.table_A.set_matrix(A)
        self.table_b.set_matrix(b)
        self.log_text.delete(1.0, tk.END)
        self._log("🔄 Random system generated.")

    def _load_from_file(self):
        filename = filedialog.askopenfilename(
            parent=self.window,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            with open(filename, 'r') as fh:
                rows_raw = [list(map(float, line.split()))
                            for line in fh if line.strip()]
            n = len(rows_raw)
            if not all(len(r) == n + 1 for r in rows_raw):
                raise ValueError("Expected n rows each with n+1 values (augmented matrix [A|b]).")
            A = Matrix(data=[[rows_raw[i][j] for j in range(n)] for i in range(n)])
            b = Matrix(data=[[rows_raw[i][n]] for i in range(n)])
            self.n = n
            self.n_entry.delete(0, tk.END)
            self.n_entry.insert(0, str(n))
            self.table_A.set_matrix(A)
            self.table_b.set_matrix(b)
            self.log_text.delete(1.0, tk.END)
            self._log(f"📂 Loaded from: {filename}")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _solve(self):
        A = self.table_A.get_matrix()
        b = self.table_b.get_matrix()
        if A is None or b is None:
            return
        if A.rows != A.cols:
            messagebox.showerror("Error", "Matrix A must be square (n×n).", parent=self.window)
            return
        if A.rows != b.rows:
            messagebox.showerror("Error", "A rows must equal b rows.", parent=self.window)
            return

        try:
            eps = float(self.eps_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid precision value", parent=self.window)
            return

        self.log_text.delete(1.0, tk.END)
        try:
            system = LinearSystem(A, b)
            result = system.seidel_solve(epsilon=eps, max_iterations=1000)
            
            self._log("\n".join(system.steps_log))
            
            if result['status'] == 'success':
                self.table_x.set_matrix(system.x)
                sol = "\n".join(f"  x{i+1} = {result['x'][i]:.8f}" for i in range(len(result['x'])))
                msg = (f"✓ Solution found in {result['iterations']} iterations\n"
                       f"Final error: {result['final_error']:.8e}\n"
                       f"Convergence conditions: {'MET ✓' if result['converges'] else 'NOT MET ⚠'}\n\n"
                       f"{sol}")
                messagebox.showinfo("Success", msg, parent=self.window)
            else:
                messagebox.showwarning("No Convergence", 
                                      f"Method did not converge after {result['iterations']} iterations",
                                      parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)


class BandedWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Banded Matrix Gaussian Elimination")
        self.window.geometry("1400x900")
        self.window.configure(bg="#F1E9E9")
        self.n = 3

        outer = tk.Frame(self.window, bg="#F1E9E9")
        outer.pack(fill=tk.BOTH, expand=True)

        self._canvas = tk.Canvas(outer, bg="#F1E9E9", highlightthickness=0)
        vscroll = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(self._canvas, bg="#F1E9E9")
        self._canvas_window = self._canvas.create_window((0, 0), window=self._inner, anchor=tk.NW)

        self._inner.bind("<Configure>", self._on_frame_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self.window.bind("<MouseWheel>", self._on_mousewheel)

        self._build_controls()
        self._build_input_section()
        self._build_action_buttons()
        self._build_result_section()
        self._build_log()
        self._resize_tables(3)

    def _on_frame_configure(self, event=None):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _build_controls(self):
        f = tk.Frame(self._inner, bg="#982598", pady=5)
        f.pack(fill=tk.X, padx=10, pady=(10, 0))

        tk.Label(f, text="System size n:", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(10, 4))
        self.n_entry = tk.Entry(f, width=4, font=("Arial", 11),
                                bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.n_entry.insert(0, "3")
        self.n_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(f, text="  Upper diag:", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(20, 4))
        self.upper_entry = tk.Entry(f, width=4, font=("Arial", 11),
                                    bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.upper_entry.insert(0, "1")
        self.upper_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(f, text="  Lower diag:", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=(20, 4))
        self.lower_entry = tk.Entry(f, width=4, font=("Arial", 11),
                                    bg="#F1E9E9", fg="#15173D", relief=tk.FLAT)
        self.lower_entry.insert(0, "1")
        self.lower_entry.pack(side=tk.LEFT, padx=2)

        ttk.Button(f, text="Resize", command=self._apply_resize).pack(side=tk.LEFT, padx=4)
        ttk.Button(f, text="🔄 Random", command=self._generate_random).pack(side=tk.LEFT, padx=4)
        ttk.Button(f, text="📂 Load file", command=self._load_from_file).pack(side=tk.LEFT, padx=4)

    def _build_input_section(self):
        lf = tk.LabelFrame(self._inner, text="Input system  A · x = b",
                           bg="#982598", fg="#F1E9E9",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=6)

        self.table_A = EditableMatrixTable(lf, rows=3, cols=3)
        self.table_A.frame.config(text="Matrix A  (n×n)")
        self.table_A.pack(side=tk.LEFT, padx=6, pady=5)

        tk.Label(lf, text="· x =", font=("Arial", 18, "bold"),
                 fg="#15173D", bg="#982598").pack(side=tk.LEFT, padx=6)

        self.table_b = EditableMatrixTable(lf, rows=3, cols=1)
        self.table_b.frame.config(text="Vector b")
        self.table_b.pack(side=tk.LEFT, padx=6, pady=5)

    def _build_action_buttons(self):
        f = tk.Frame(self._inner, bg="#F1E9E9")
        f.pack(fill=tk.X, padx=10, pady=4)

        ttk.Button(f, text="⚡ Solve (Banded Gaussian)", command=self._solve).pack(side=tk.LEFT, padx=5)

    def _build_result_section(self):
        lf = tk.LabelFrame(self._inner, text="Solution x",
                           bg="#F1E9E9", fg="#15173D",
                           font=("Arial", 11, "bold"), relief=tk.FLAT)
        lf.pack(fill=tk.X, padx=10, pady=4)
        
        self.table_x = EditableMatrixTable(lf, rows=3, cols=1)
        self.table_x.pack(padx=3, pady=3)

    def _build_log(self):
        f = tk.Frame(self._inner, bg="#982598")
        f.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(f, text="📝 Banded Gaussian Steps Log", font=("Arial", 11, "bold"),
                 fg="#F1E9E9", bg="#982598").pack(anchor=tk.W, padx=10, pady=3)
        self.log_text = tk.Text(f, height=14, font=("Courier", 10),
                                bg="#15173D", fg="#E491C9", relief=tk.FLAT)
        log_scroll = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)
        self.log_text.pack(fill=tk.X, padx=10, pady=5)

    def _resize_tables(self, n):
        self.n = n
        zero_sq = Matrix(rows=n, cols=n)
        zero_vec = Matrix(rows=n, cols=1)
        self.table_A.set_matrix(zero_sq)
        self.table_b.set_matrix(zero_vec)
        self.table_x.set_matrix(zero_vec)

    def _apply_resize(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid integer ≥ 1", parent=self.window)
            return
        self._resize_tables(n)

    def _generate_random(self):
        try:
            n = int(self.n_entry.get())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid size", parent=self.window)
            return
        A = Matrix.random(n, n, -100, 100)
        b = Matrix.random(n, 1, -100, 100)
        self.n = n
        self.table_A.set_matrix(A)
        self.table_b.set_matrix(b)
        self.log_text.delete(1.0, tk.END)
        self._log("🔄 Random system generated.")

    def _load_from_file(self):
        filename = filedialog.askopenfilename(
            parent=self.window,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            with open(filename, 'r') as fh:
                rows_raw = [list(map(float, line.split()))
                            for line in fh if line.strip()]
            n = len(rows_raw)
            if not all(len(r) == n + 1 for r in rows_raw):
                raise ValueError("Expected n rows each with n+1 values (augmented matrix [A|b]).")
            A = Matrix(data=[[rows_raw[i][j] for j in range(n)] for i in range(n)])
            b = Matrix(data=[[rows_raw[i][n]] for i in range(n)])
            self.n = n
            self.n_entry.delete(0, tk.END)
            self.n_entry.insert(0, str(n))
            self.table_A.set_matrix(A)
            self.table_b.set_matrix(b)
            self.log_text.delete(1.0, tk.END)
            self._log(f"📂 Loaded from: {filename}")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _solve(self):
        A = self.table_A.get_matrix()
        b = self.table_b.get_matrix()
        if A is None or b is None:
            return
        if A.rows != A.cols:
            messagebox.showerror("Error", "Matrix A must be square (n×n).", parent=self.window)
            return
        if A.rows != b.rows:
            messagebox.showerror("Error", "A rows must equal b rows.", parent=self.window)
            return

        try:
            upper = int(self.upper_entry.get())
            lower = int(self.lower_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid band parameters", parent=self.window)
            return

        self.log_text.delete(1.0, tk.END)
        try:
            system = LinearSystem(A, b)
            result = system.gauss_banded_solve(num_upper_diag=upper, num_lower_diag=lower)
            
            self._log("\n".join(system.steps_log))
            
            if result['status'] == 'success':
                self.table_x.set_matrix(system.x)
                sol = "\n".join(f"  x{i+1} = {result['x'][i]:.8f}" for i in range(len(result['x'])))
                msg = f"✓ Solution found with banded method\n\n{sol}"
                messagebox.showinfo("Success", msg, parent=self.window)
            else:
                messagebox.showerror("Error", f"Solving failed: {result['status']}", parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.window)

    def _log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)


class MatrixApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Matrix Calculator - Advanced Edition")
        self.root.geometry("1400x900")
        self.root.configure(bg="#F1E9E9")
        
        self.setup_style()
        
        self.matrix_A = None
        self.matrix_B = None
        self.result_matrix = None
        self.last_operation = None
        self.scalar_value = 2.0
        self.size_a_rows = 3
        self.size_a_cols = 3
        self.size_b_rows = 3
        self.size_b_cols = 3
        
        title_frame = tk.Frame(self.root, bg="#F1E9E9")
        title_frame.pack(fill=tk.X, padx=10, pady=15)
        tk.Label(title_frame, text="🔢 Matrix Calculator", 
                font=("Arial", 20, "bold"), fg="#15173D", bg="#F1E9E9").pack()
        
        header_container = tk.Frame(self.root, bg="#F1E9E9")
        header_container.pack(fill=tk.X, padx=10, pady=10)
        
        header_canvas = tk.Canvas(header_container, bg="#982598", highlightthickness=0, height=80)
        header_scroll = ttk.Scrollbar(header_container, orient=tk.HORIZONTAL, command=header_canvas.xview)
        header_canvas.configure(xscrollcommand=header_scroll.set)
        
        header_canvas.pack(side=tk.TOP, fill=tk.X)
        header_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        
        top_frame = tk.Frame(header_canvas, bg="#982598")
        header_canvas.create_window((0, 0), window=top_frame, anchor=tk.NW)
        
        tk.Label(top_frame, text="Matrix A (rows×cols):", font=("Arial", 10, "bold"), 
                fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=5)
        self.rows_a_entry = tk.Entry(top_frame, width=3, font=("Arial", 10), 
                                      bg="#F1E9E9", fg="#15173D")
        self.rows_a_entry.insert(0, "3")
        self.rows_a_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(top_frame, text="×", font=("Arial", 10), fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT)
        self.cols_a_entry = tk.Entry(top_frame, width=3, font=("Arial", 10), 
                                      bg="#F1E9E9", fg="#15173D")
        self.cols_a_entry.insert(0, "3")
        self.cols_a_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(top_frame, text="📂 Load A", 
                  command=self.load_matrix_a).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="💾 Save A", 
                  command=self.save_matrix_a).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="🔄 Generate A", 
                  command=self.generate_matrix_a).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        tk.Label(top_frame, text="Matrix B (rows×cols):", font=("Arial", 10, "bold"), 
                fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT, padx=5)
        self.rows_b_entry = tk.Entry(top_frame, width=3, font=("Arial", 10), 
                                      bg="#F1E9E9", fg="#15173D")
        self.rows_b_entry.insert(0, "3")
        self.rows_b_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(top_frame, text="×", font=("Arial", 10), fg="#F1E9E9", bg="#982598").pack(side=tk.LEFT)
        self.cols_b_entry = tk.Entry(top_frame, width=3, font=("Arial", 10), 
                                      bg="#F1E9E9", fg="#15173D")
        self.cols_b_entry.insert(0, "3")
        self.cols_b_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(top_frame, text="📂 Load B", 
                  command=self.load_matrix_b).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="💾 Save B", 
                  command=self.save_matrix_b).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="🔄 Generate B", 
                  command=self.generate_matrix_b).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Button(top_frame, text="❌ Clear", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5, pady=5)

        ttk.Button(top_frame, text="💾 Save Result", 
                    command=self.save_matrix_result).pack(side=tk.LEFT, padx=5, pady=5)

        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        ttk.Button(top_frame, text="Gauss System",
                  command=self.open_gauss_window).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="Seidel Method",
                  command=self.open_seidel_window).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(top_frame, text="Banded Gaussian",
                  command=self.open_banded_window).pack(side=tk.LEFT, padx=5, pady=5)
        
        top_frame.update_idletasks()
        header_canvas.configure(scrollregion=header_canvas.bbox("all"))
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=False, padx=10, pady=10)
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
        
        self.tab_matrix_ops = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_matrix_ops, text="Matrix & Matrix")
        self.create_matrix_ops_tab()
        
        self.tab_scalar_ops = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_scalar_ops, text="Matrix & Number")
        self.create_scalar_ops_tab()
        
        self.tab_norms = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_norms, text="Norms")
        self.create_norms_tab()
        
        main_frame = tk.Frame(self.root, bg="#F1E9E9")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.table_a = EditableMatrixTable(main_frame)
        self.table_a.frame.config(text="📊 Matrix A")
        self.table_a.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        op_frame = tk.Frame(main_frame, bg="#F1E9E9")
        op_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=15)
        
        tk.Label(op_frame, text="Operation:", font=("Arial", 11, "bold"), 
                fg="#15173D", bg="#F1E9E9").pack(pady=10)
        self.operation_var = tk.StringVar(value="+")
        self.operation_combo = ttk.Combobox(op_frame, textvariable=self.operation_var,
                                            values=["+", "-", "×"], state="readonly", width=10,
                                            font=("Arial", 11))
        self.operation_combo.pack(pady=5)
        
        ttk.Button(op_frame, text="Calculate\n=", 
                  command=self.compute_result).pack(pady=15, ipadx=15, ipady=20)
        
        self.right_container = tk.Frame(main_frame, bg="#F1E9E9")
        self.right_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.table_b = EditableMatrixTable(self.right_container)
        self.table_b.frame.config(text="📊 Matrix B")
        self.table_b.pack(fill=tk.BOTH, expand=True)
        
        self.scalar_frame = tk.Frame(self.right_container, bg="#982598", height=200)
        
        tk.Label(self.scalar_frame, text="Enter Number k:", font=("Arial", 12, "bold"), 
                fg="#15173D", bg="#982598").pack(pady=20)
        self.scalar_entry = tk.Entry(self.scalar_frame, font=("Arial", 16, "bold"), 
                                     justify='center', width=15,
                                     bg="#F1E9E9", fg="#15173D",
                                     relief=tk.FLAT, bd=2)
        self.scalar_entry.pack(pady=15, ipady=10)
        self.scalar_entry.insert(0, "2.0")
        
        result_frame = tk.Frame(main_frame, bg="#F1E9E9")
        result_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(result_frame, text="📊 Result", font=("Arial", 12, "bold"), 
                fg="#15173D", bg="#F1E9E9").pack(pady=5)
        tk.Label(result_frame, text="=", font=("Arial", 20, "bold"), 
                fg="#E491C9", bg="#F1E9E9").pack(pady=5)
        
        self.table_result = EditableMatrixTable(result_frame)
        self.table_result.frame.config()
        self.table_result.pack(fill=tk.BOTH, expand=True)
        
        output_frame = tk.Frame(self.root, bg="#982598")
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(output_frame, text="📝 Information Log", font=("Arial", 11, "bold"), 
                fg="#F1E9E9", bg="#982598").pack(anchor=tk.W, padx=10, pady=5)
        
        self.output_text = tk.Text(output_frame, height=8, width=100,
                                   font=("Courier", 10),
                                   bg="#15173D", fg="#E491C9",
                                   relief=tk.FLAT, bd=2)
        self.output_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.show_info("✓ Add matrices A and B and select an operation")
    
    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background="#F1E9E9")
        style.configure('TLabelFrame', background="#982598", foreground="#15173D")
        style.configure('TButton', font=("Arial", 10), background="#E491C9", foreground="#15173D")
        style.configure('TLabel', background="#F1E9E9", foreground="#15173D")
        style.configure('TEntry', fieldbackground="#F1E9E9")
        style.configure('TNotebook', background="#F1E9E9")
        style.configure('TNotebook.Tab', padding=[20, 10], background="#E491C9", foreground="#15173D")
    
    def on_tab_change(self, event=None):
        selected_tab = self.notebook.index(self.notebook.select())
        
        if selected_tab == 1:
            self.table_b.frame.pack_forget()
            self.scalar_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.scalar_frame.pack_forget()
            self.table_b.frame.pack(fill=tk.BOTH, expand=True)
    
    def create_matrix_ops_tab(self):
        frame = ttk.Frame(self.tab_matrix_ops, padding=10)
        frame.pack(fill=tk.X)
        
        ttk.Label(frame, text="Select operation:").pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="A + B", command=lambda: self.set_operation("+")).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="A - B", command=lambda: self.set_operation("-")).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="A × B", command=lambda: self.set_operation("×")).pack(side=tk.LEFT, padx=2)
    
    def create_scalar_ops_tab(self):
        frame = ttk.Frame(self.tab_scalar_ops, padding=10)
        frame.pack(fill=tk.X)
        
        ttk.Label(frame, text="Matrix A × number k").pack(side=tk.LEFT, padx=5)
        ttk.Label(frame, text="(Enter number on the right and click Calculate)").pack(side=tk.LEFT, padx=5)
    
    def create_norms_tab(self):
        frame = ttk.Frame(self.tab_norms, padding=10)
        frame.pack(fill=tk.X)
        
        ttk.Label(frame, text="Calculate norm:").pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Frobenius Norm A", 
                  command=self.norm_a_frobenius).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Frobenius Norm B", 
                  command=self.norm_b_frobenius).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Max Norm A", 
                  command=self.norm_a_max).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Max Norm B", 
                  command=self.norm_b_max).pack(side=tk.LEFT, padx=2)
    
    def set_operation(self, op):
        self.operation_var.set(op)
    
    def generate_matrix_a(self):
        try:
            rows = int(self.rows_a_entry.get())
            cols = int(self.cols_a_entry.get())
            if rows < 1 or cols < 1:
                messagebox.showerror("Error", "Rows and columns must be >= 1")
                return
        except ValueError:
            messagebox.showerror("Error", "Enter valid numbers for matrix size")
            return
        
        self.matrix_A = Matrix.random(rows, cols, -1000, 1000)
        self.table_a.set_matrix(self.matrix_A)
        self.show_info(f"✓ Matrix A generated ({rows}×{cols})")
    
    def generate_matrix_b(self):
        try:
            rows = int(self.rows_b_entry.get())
            cols = int(self.cols_b_entry.get())
            if rows < 1 or cols < 1:
                messagebox.showerror("Error", "Rows and columns must be >= 1")
                return
        except ValueError:
            messagebox.showerror("Error", "Enter valid numbers for matrix size")
            return
        
        self.matrix_B = Matrix.random(rows, cols, -10, 10)
        self.table_b.set_matrix(self.matrix_B)
        self.show_info(f"✓ Matrix B generated ({rows}×{cols})")
    
    def load_matrix_a(self):
        filename = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                self.matrix_A = Matrix.from_file(filename)
                self.rows_a_entry.delete(0, tk.END)
                self.rows_a_entry.insert(0, str(self.matrix_A.rows))
                self.cols_a_entry.delete(0, tk.END)
                self.cols_a_entry.insert(0, str(self.matrix_A.cols))
                self.table_a.set_matrix(self.matrix_A)
                self.show_info(f"✓ Matrix A loaded: {self.matrix_A.rows}×{self.matrix_A.cols}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")
    
    def load_matrix_b(self):
        filename = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                self.matrix_B = Matrix.from_file(filename)
                self.rows_b_entry.delete(0, tk.END)
                self.rows_b_entry.insert(0, str(self.matrix_B.rows))
                self.cols_b_entry.delete(0, tk.END)
                self.cols_b_entry.insert(0, str(self.matrix_B.cols))
                self.table_b.set_matrix(self.matrix_B)
                self.show_info(f"✓ Matrix B loaded: {self.matrix_B.rows}×{self.matrix_B.cols}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")
    
    def save_matrix_a(self):
        self.matrix_A = self.table_a.get_matrix()
        if self.matrix_A is None:
            return
        
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
                                               filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                self.matrix_A.to_file(filename)
                self.show_info(f"✓ Matrix A saved: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
    
    
    def save_matrix_result(self):
        self.result_matrix = self.table_result.get_matrix()
        if self.result_matrix is None:
            return
        
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
                                               filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                self.result_matrix.to_file(filename)
                self.show_info(f"✓ Result matrix saved: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
    
    def save_matrix_b(self):
        self.matrix_B = self.table_b.get_matrix()
        if self.matrix_B is None:
            return
        
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
                                               filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                self.matrix_B.to_file(filename)
                self.show_info(f"✓ Matrix B saved: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
    
    def clear_all(self):
        self.table_a.clear()
        self.table_b.clear()
        self.table_result.clear()
        self.matrix_A = None
        self.matrix_B = None
        self.result_matrix = None
        self.show_info("Cleared")
    
    def compute_result(self):
        selected_tab = self.notebook.index(self.notebook.select())
        
        self.matrix_A = self.table_a.get_matrix()
        if self.matrix_A is None:
            return
        
        try:
            if selected_tab == 0:
                self.matrix_B = self.table_b.get_matrix()
                if self.matrix_B is None:
                    return
                
                op = self.operation_var.get()
                
                if op == "+":
                    self.result_matrix = self.matrix_A + self.matrix_B
                    self.show_info(f"✓ A + B calculated: ({self.result_matrix.rows}×{self.result_matrix.cols})")
                elif op == "-":
                    self.result_matrix = self.matrix_A - self.matrix_B
                    self.show_info(f"✓ A - B calculated: ({self.result_matrix.rows}×{self.result_matrix.cols})")
                elif op == "×":
                    self.result_matrix = self.matrix_A * self.matrix_B
                    self.show_info(f"✓ A × B calculated: ({self.result_matrix.rows}×{self.result_matrix.cols})")
            
            elif selected_tab == 1:
                try:
                    k = float(self.scalar_entry.get())
                except ValueError:
                    messagebox.showerror("Error", "Enter a valid number")
                    return
                
                self.result_matrix = self.matrix_A * k
                self.show_info(f"✓ A × {k} calculated: ({self.result_matrix.rows}×{self.result_matrix.cols})")
            
            self.table_result.set_matrix(self.result_matrix)
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def norm_a_frobenius(self):
        self.matrix_A = self.table_a.get_matrix()
        if self.matrix_A is None:
            return
        
        norm = self.matrix_A.frobenius_norm()
        self.show_info(f"✓ Frobenius Norm A = {norm:.6f}")
        messagebox.showinfo("Norm", f"Frobenius Norm A = {norm:.6f}")
    
    def norm_b_frobenius(self):
        self.matrix_B = self.table_b.get_matrix()
        if self.matrix_B is None:
            return
        
        norm = self.matrix_B.frobenius_norm()
        self.show_info(f"✓ Frobenius Norm B = {norm:.6f}")
        messagebox.showinfo("Norm", f"Frobenius Norm B = {norm:.6f}")
    
    def norm_a_max(self):
        self.matrix_A = self.table_a.get_matrix()
        if self.matrix_A is None:
            return
        
        norm = self.matrix_A.max_norm()
        self.show_info(f"✓ Max Norm A = {norm:.6f}")
        messagebox.showinfo("Norm", f"Max Norm A = {norm:.6f}")
    
    def norm_b_max(self):
        self.matrix_B = self.table_b.get_matrix()
        if self.matrix_B is None:
            return
        
        norm = self.matrix_B.max_norm()
        self.show_info(f"✓ Max Norm B = {norm:.6f}")
        messagebox.showinfo("Norm", f"Max Norm B = {norm:.6f}")
    
    def show_info(self, message):
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)

    def open_gauss_window(self):
        GaussWindow(self.root)

    def open_seidel_window(self):
        SeidelWindow(self.root)

    def open_banded_window(self):
        BandedWindow(self.root)


if __name__ == "__main__":
    root = tk.Tk()
    app = MatrixApp(root)
    root.mainloop()