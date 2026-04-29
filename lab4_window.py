import tkinter as tk
from tkinter import messagebox, ttk
from matrix import Matrix
from linear import LinearSystem
from graph import Graph


# ─────────────────────────────────────────────
#  Вбудований міні-редактор матриці (без прокрутки)
# ─────────────────────────────────────────────

class SmallMatrixTable:
    """Компактна таблиця для введення / перегляду матриці."""

    def __init__(self, parent, rows=5, cols=5, label="", editable=True):
        self.rows = rows
        self.cols = cols
        self.editable = editable
        self.frame = tk.LabelFrame(parent, text=label,
                                   bg="#1B1B2F", fg="#E2B96F",
                                   font=("Courier", 10, "bold"),
                                   relief=tk.FLAT, bd=2)
        self.entries = []
        self._build()

    def _build(self):
        for w in self.frame.winfo_children():
            w.destroy()
        self.entries = []
        state = "normal" if self.editable else "disabled"
        for i in range(self.rows):
            row_e = []
            for j in range(self.cols):
                bg = "#0D0D1A" if (i + j) % 2 == 0 else "#131326"
                e = tk.Entry(self.frame, width=7, justify="center",
                             font=("Courier", 10),
                             bg=bg, fg="#A8E6CF",
                             disabledbackground="#0a0a16",
                             disabledforeground="#4a6060",
                             relief=tk.FLAT, state=state)
                e.grid(row=i, column=j, padx=2, pady=2)
                e.insert(0, "0.0")
                row_e.append(e)
            self.entries.append(row_e)

    def get_matrix(self):
        try:
            data = [[float(self.entries[i][j].get())
                     for j in range(self.cols)]
                    for i in range(self.rows)]
            return Matrix(data=data)
        except ValueError:
            messagebox.showerror("Помилка", "Усі клітинки мають містити числа.")
            return None

    def set_matrix(self, matrix: Matrix):
        self.rows = matrix.rows
        self.cols = matrix.cols
        self._build()
        state = "normal" if self.editable else "disabled"
        for i in range(matrix.rows):
            for j in range(matrix.cols):
                e = self.entries[i][j]
                e.config(state="normal")
                e.delete(0, tk.END)
                v = matrix.data[i][j]
                e.insert(0, f"{v:.3g}")
                if not self.editable:
                    e.config(state="disabled")

    def pack(self, **kw):
        self.frame.pack(**kw)

    def grid(self, **kw):
        self.frame.grid(**kw)


# ─────────────────────────────────────────────
#  Головне вікно Лабораторної роботи 4
# ─────────────────────────────────────────────

class Lab4Window:
    # Колірна схема
    BG   = "#0D0D1A"
    BG2  = "#1B1B2F"
    ACC  = "#E2B96F"   # золотисто-жовтий
    ACC2 = "#A8E6CF"   # м'ятний
    ACC3 = "#FF6B9D"   # рожевий
    FG   = "#E0E0FF"
    LOG_BG = "#050510"
    LOG_FG = "#A8E6CF"

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Лабораторна 4 — Графи & RCM")
        self.window.geometry("1500x980")
        self.window.configure(bg=self.BG)

        self._graph: Graph | None = None
        self._perm:  list  | None = None
        self._matrix_orig:  Matrix | None = None
        self._b_orig:       Matrix | None = None
        self._matrix_reord: Matrix | None = None
        self._b_reord:      Matrix | None = None

        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ---- scrollable outer wrapper --------------------------------
        outer = tk.Frame(self.window, bg=self.BG)
        outer.pack(fill=tk.BOTH, expand=True)

        canv = tk.Canvas(outer, bg=self.BG, highlightthickness=0)
        vscroll = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=canv.yview)
        canv.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        canv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(canv, bg=self.BG)
        cw = canv.create_window((0, 0), window=self._inner, anchor=tk.NW)
        self._inner.bind("<Configure>",
                         lambda e: canv.configure(scrollregion=canv.bbox("all")))
        canv.bind("<Configure>",
                  lambda e: canv.itemconfig(cw, width=e.width))
        self.window.bind("<MouseWheel>",
                         lambda e: canv.yview_scroll(int(-1*(e.delta/120)), "units"))

        # ---- Title ---------------------------------------------------
        tk.Label(self._inner,
                 text="◈  Лабораторна робота 4  ◈  Графи та стрічковий вигляд матриць",
                 font=("Courier", 14, "bold"),
                 fg=self.ACC, bg=self.BG).pack(pady=(14, 4))

        # ---- Row 0: examples + input matrix --------------------------
        r0 = tk.Frame(self._inner, bg=self.BG)
        r0.pack(fill=tk.X, padx=12, pady=6)

        # Examples panel
        ex_lf = tk.LabelFrame(r0, text="Приклади розріджених матриць",
                               bg=self.BG2, fg=self.ACC,
                               font=("Courier", 10, "bold"), relief=tk.FLAT)
        ex_lf.pack(side=tk.LEFT, padx=6, fill=tk.Y)

        for txt, cmd in [
            ("Приклад 1 — тридіагональна 5×5",  self._load_ex1),
            ("Приклад 2 — зірка+ребра 7×7",      self._load_ex2),
            ("Приклад 3 — SPD розріджена 6×6",   self._load_ex3),
        ]:
            tk.Button(ex_lf, text=txt, command=cmd,
                      font=("Courier", 10), bg="#252540", fg=self.ACC2,
                      activebackground="#353560", activeforeground=self.ACC,
                      relief=tk.FLAT, padx=8, pady=4).pack(
                          fill=tk.X, padx=8, pady=3)

        # Matrix A input
        mat_lf = tk.LabelFrame(r0, text="Матриця A  (введіть або завантажте приклад)",
                                bg=self.BG2, fg=self.ACC,
                                font=("Courier", 10, "bold"), relief=tk.FLAT)
        mat_lf.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)

        self._tbl_A = SmallMatrixTable(mat_lf, 5, 5, label="", editable=True)
        self._tbl_A.pack(padx=6, pady=6)

        # Vector b input
        b_lf = tk.LabelFrame(r0, text="Вектор b",
                              bg=self.BG2, fg=self.ACC,
                              font=("Courier", 10, "bold"), relief=tk.FLAT)
        b_lf.pack(side=tk.LEFT, padx=6, fill=tk.Y)
        self._tbl_b = SmallMatrixTable(b_lf, 5, 1, label="", editable=True)
        self._tbl_b.pack(padx=6, pady=6)

        # ---- Row 1: build graph buttons ------------------------------
        r1 = tk.Frame(self._inner, bg=self.BG)
        r1.pack(fill=tk.X, padx=12, pady=4)

        for txt, cmd in [
            ("🔨 Побудувати граф",                  self._build_graph),
            ("📍 Перевірити шлях i → j",            self._query_path),
            ("🔵 Гібс: псевдопериферійна вершина",  self._run_gibbs),
            ("🔄 Катхіл-Маккі (RCM)",               self._run_rcm),
            ("⚡ Розв'язати (повна + стрічкова)",    self._solve_both),
        ]:
            tk.Button(r1, text=txt, command=cmd,
                      font=("Courier", 10, "bold"),
                      bg="#1E1E3A", fg=self.ACC,
                      activebackground="#2E2E5A", activeforeground=self.ACC2,
                      relief=tk.FLAT, padx=10, pady=6).pack(
                          side=tk.LEFT, padx=5)

        # Path query inputs
        pq = tk.Frame(self._inner, bg=self.BG)
        pq.pack(fill=tk.X, padx=16, pady=2)
        tk.Label(pq, text="Від вершини i:", font=("Courier", 10),
                 fg=self.FG, bg=self.BG).pack(side=tk.LEFT)
        self._i_entry = tk.Entry(pq, width=4, font=("Courier", 11),
                                 bg="#1B1B2F", fg=self.ACC2, relief=tk.FLAT)
        self._i_entry.insert(0, "1")
        self._i_entry.pack(side=tk.LEFT, padx=4)
        tk.Label(pq, text="до вершини j:", font=("Courier", 10),
                 fg=self.FG, bg=self.BG).pack(side=tk.LEFT, padx=(10, 0))
        self._j_entry = tk.Entry(pq, width=4, font=("Courier", 11),
                                 bg="#1B1B2F", fg=self.ACC2, relief=tk.FLAT)
        self._j_entry.insert(0, "5")
        self._j_entry.pack(side=tk.LEFT, padx=4)

        # ---- Row 2: reordered matrix + bandwidth --------------------
        r2 = tk.Frame(self._inner, bg=self.BG)
        r2.pack(fill=tk.X, padx=12, pady=6)

        orig_lf = tk.LabelFrame(r2, text="Переставлена матриця A′ (після RCM)",
                                 bg=self.BG2, fg=self.ACC3,
                                 font=("Courier", 10, "bold"), relief=tk.FLAT)
        orig_lf.pack(side=tk.LEFT, padx=6)
        self._tbl_reord = SmallMatrixTable(orig_lf, 5, 5,
                                           label="", editable=False)
        self._tbl_reord.pack(padx=6, pady=6)

        bw_lf = tk.LabelFrame(r2, text="Ширина смуги",
                               bg=self.BG2, fg=self.ACC3,
                               font=("Courier", 10, "bold"), relief=tk.FLAT)
        bw_lf.pack(side=tk.LEFT, padx=10, fill=tk.Y)
        self._bw_label = tk.Label(bw_lf,
                                  text="До:  —\nПісля: —",
                                  font=("Courier", 14, "bold"),
                                  fg=self.ACC2, bg=self.BG2, justify=tk.LEFT)
        self._bw_label.pack(padx=16, pady=20)

        sol_lf = tk.LabelFrame(r2, text="Результати розв'язання",
                                bg=self.BG2, fg=self.ACC3,
                                font=("Courier", 10, "bold"), relief=tk.FLAT)
        sol_lf.pack(side=tk.LEFT, padx=6, fill=tk.BOTH, expand=True)
        self._sol_text = tk.Text(sol_lf, height=10, font=("Courier", 10),
                                 bg=self.LOG_BG, fg=self.LOG_FG, relief=tk.FLAT)
        self._sol_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # ---- Log -----------------------------------------------------
        log_lf = tk.LabelFrame(self._inner, text="📝 Журнал виконання",
                                bg=self.BG2, fg=self.ACC,
                                font=("Courier", 10, "bold"), relief=tk.FLAT)
        log_lf.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        log_scroll = ttk.Scrollbar(log_lf, orient=tk.VERTICAL)
        self._log = tk.Text(log_lf, height=18, font=("Courier", 10),
                            bg=self.LOG_BG, fg=self.LOG_FG,
                            yscrollcommand=log_scroll.set, relief=tk.FLAT)
        log_scroll.config(command=self._log.yview)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5, padx=(0, 8))
        self._log.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self._log_write("Ласкаво просимо до Лабораторної роботи 4.\n"
                        "Оберіть приклад або введіть власну матрицю, "
                        "потім натисніть «Побудувати граф».")

    # ── Helpers ───────────────────────────────────────────────────────

    def _log_write(self, txt: str):
        self._log.insert(tk.END, txt + "\n")
        self._log.see(tk.END)

    def _log_lines(self, lines: list):
        self._log_write("\n".join(lines))

    def _sol_write(self, txt: str):
        self._sol_text.insert(tk.END, txt + "\n")
        self._sol_text.see(tk.END)

    # ── Load examples ─────────────────────────────────────────────────

    def _load_example(self, mat_fn, b_data):
        A = mat_fn()
        b = Matrix(data=[[float(v)] for v in b_data])
        self._tbl_A.set_matrix(A)
        self._tbl_b.set_matrix(b)
        self._graph = None
        self._perm  = None
        self._log_write(f"\n[Приклад завантажено] {A.rows}×{A.cols}")

    def _load_ex1(self):
        self._load_example(Graph.example_sparse_1,
                           [3.0, 2.0, 1.0, 4.0, 2.0])

    def _load_ex2(self):
        self._load_example(Graph.example_sparse_2,
                           [5.0, 3.0, 7.0, 2.0, 6.0, 4.0, 1.0])

    def _load_ex3(self):
        self._load_example(Graph.example_sparse_3,
                           [1.0, 2.0, 3.0, 4.0, 5.0, 6.0])

    # ── Algorithm callbacks ────────────────────────────────────────────

    def _read_AB(self):
        A = self._tbl_A.get_matrix()
        b = self._tbl_b.get_matrix()
        if A is None or b is None:
            return None, None
        if A.rows != A.cols:
            messagebox.showerror("Помилка", "Матриця A повинна бути квадратною.")
            return None, None
        if A.rows != b.rows:
            messagebox.showerror("Помилка", "Розміри A та b не співпадають.")
            return None, None
        return A, b

    def _build_graph(self):
        A, b = self._read_AB()
        if A is None:
            return
        self._matrix_orig = A
        self._b_orig = b
        self._graph = Graph(A)
        self._perm  = None

        n = self._graph.n
        self._log_write(
            f"\n{'='*55}\n"
            f"Граф побудовано: {n} вершин\n"
            f"Список суміжності:\n"
            f"{self._graph.adjacency_str()}\n"
            f"Ширина смуги (поточна): {self._graph.bandwidth()}"
        )
        self._bw_label.config(
            text=f"До:  {self._graph.bandwidth()}\nПісля: —")

    def _query_path(self):
        if self._graph is None:
            messagebox.showwarning("Увага", "Спочатку побудуйте граф.")
            return
        try:
            i = int(self._i_entry.get()) - 1
            j = int(self._j_entry.get()) - 1
        except ValueError:
            messagebox.showerror("Помилка", "Введіть цілі числа для i та j.")
            return
        n = self._graph.n
        if not (0 <= i < n and 0 <= j < n):
            messagebox.showerror("Помилка",
                                 f"Вершини мають бути від 1 до {n}.")
            return
        exists, length, path, logs = self._graph.check_path(i, j)
        self._log_write("\n" + "\n".join(logs))

    def _run_gibbs(self):
        if self._graph is None:
            messagebox.showwarning("Увага", "Спочатку побудуйте граф.")
            return
        v, logs = self._graph.gibbs_pseudo_peripheral()
        self._log_write("\n" + "\n".join(logs))

    def _run_rcm(self):
        if self._graph is None:
            messagebox.showwarning("Увага", "Спочатку побудуйте граф.")
            return
        perm, logs = self._graph.cuthill_mckee()
        self._perm = perm
        self._log_write("\n" + "\n".join(logs))

        A_reord = self._graph.reorder_matrix(self._matrix_orig, perm)
        b_reord = self._graph.reorder_vector(self._b_orig, perm)
        self._matrix_reord = A_reord
        self._b_reord      = b_reord

        self._tbl_reord.set_matrix(A_reord)

        bw_before = self._graph.bandwidth()
        bw_after  = self._graph.bandwidth(perm)
        self._bw_label.config(
            text=f"До:  {bw_before}\nПісля: {bw_after}")

    def _solve_both(self):
        if self._matrix_orig is None:
            messagebox.showwarning("Увага", "Спочатку побудуйте граф.")
            return

        self._sol_text.delete("1.0", tk.END)

        # ─── 1. Розв'язання повністю заповненою матрицею (Гаусс) ───
        self._sol_write("=" * 50)
        self._sol_write("① ПОВНА МАТРИЦЯ — Метод Гауса")
        self._sol_write("=" * 50)
        try:
            sys_full = LinearSystem(self._matrix_orig, self._b_orig)
            status = sys_full.gauss_solve()
            if status == "unique":
                self._sol_write("✓ Розв'язок знайдено:")
                for idx in range(sys_full.x.rows):
                    self._sol_write(
                        f"  x{idx + 1} = {sys_full.x.data[idx][0]:.8f}")
            else:
                self._sol_write(f"✗ Статус: {status}")
        except Exception as e:
            self._sol_write(f"Помилка: {e}")

        # ─── 2. Стрічкова матриця після RCM ────────────────────────
        self._sol_write("\n" + "=" * 50)
        self._sol_write("② СТРІЧКОВА МАТРИЦЯ — Метод Гауса (після RCM)")
        self._sol_write("=" * 50)

        if self._matrix_reord is None or self._perm is None:
            self._sol_write("⚠  RCM ще не виконано. Запускаю автоматично...")
            self._run_rcm()

        if self._matrix_reord is None:
            self._sol_write("✗ RCM не вдалося виконати.")
            return

        bw = self._graph.bandwidth(self._perm)
        self._sol_write(f"   Ширина смуги після RCM: {bw}")

        try:
            sys_band = LinearSystem(self._matrix_reord, self._b_reord)
            result = sys_band.gauss_banded_solve(
                num_upper_diag=bw, num_lower_diag=bw)

            if result["status"] == "success":
                x_reord = result["x"]
                # Повернути до початкового порядку
                n = len(x_reord)
                x_orig = [0.0] * n
                for new_idx, old_idx in enumerate(self._perm):
                    x_orig[old_idx] = x_reord[new_idx]

                self._sol_write("✓ Розв'язок (стрічковий метод):")
                for idx in range(n):
                    self._sol_write(
                        f"  x{idx + 1} = {x_orig[idx]:.8f}")

                # Порівняння
                self._sol_write("\n--- Порівняння розв'язків ---")
                try:
                    sys_full2 = LinearSystem(self._matrix_orig, self._b_orig)
                    sys_full2.gauss_solve()
                    max_diff = max(
                        abs(x_orig[k] - sys_full2.x.data[k][0])
                        for k in range(n))
                    self._sol_write(
                        f"Максимальна різниця: {max_diff:.2e}  "
                        f"({'✓ ОК' if max_diff < 1e-6 else '⚠ ПЕРЕВІРТЕ'})")
                except Exception:
                    pass
            else:
                self._sol_write(f"✗ Статус: {result['status']}")
        except Exception as e:
            self._sol_write(f"Помилка: {e}")


# ─────────────────────────────────────────────
#  Точка входу (для самостійного тестування)
# ─────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    Lab4Window(root)
    root.mainloop()
