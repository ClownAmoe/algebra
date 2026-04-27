from matrix import Matrix


class LinearSystem:

    def __init__(self, A: Matrix, b: Matrix):
        if A.rows != b.rows:
            raise ValueError("Number of rows in A must equal number of rows in b")

        self.A = A
        self.b = b
        self.x = None
        self.L = None
        self.U = None
        self.steps_log = []


    def gauss_solve(self):
        n = self.A.rows
        if self.A.cols != n:
            raise ValueError("Matrix A must be square (n×n)")

        aug = [
            [float(self.A.data[i][j]) for j in range(n)] + [float(self.b.data[i][0])]
            for i in range(n)
        ]

        L = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

        self.steps_log = []
        self.steps_log.append("=== Gaussian Elimination with Partial Pivoting ===")
        self.steps_log.append(f"System size: {n}×{n}\n")

        for col in range(n):
            max_val, max_row = 0.0, col
            for k in range(col, n):
                if abs(aug[k][col]) > max_val:
                    max_val = abs(aug[k][col])
                    max_row = k

            if max_val < 1e-12:
                self.steps_log.append(f"Column {col + 1}: zero column — skipping.")
                continue

            if max_row != col:
                aug[col], aug[max_row] = aug[max_row], aug[col]
                for k in range(col):
                    L[col][k], L[max_row][k] = L[max_row][k], L[col][k]
                self.steps_log.append(f"Swap R{col + 1} <-> R{max_row + 1}")

            pivot = aug[col][col]
            self.steps_log.append(f"Step {col + 1}: pivot = {pivot:.6f}  at ({col + 1},{col + 1})")

            for row in range(col + 1, n):
                factor = aug[row][col] / pivot
                L[row][col] = factor
                for j in range(col, n + 1):
                    aug[row][j] -= factor * aug[col][j]
                self.steps_log.append(
                    f"  R{row + 1} = R{row + 1} − {factor:.6f}·R{col + 1}"
                )

        rank = 0
        for i in range(n):
            row_nonzero = any(abs(aug[i][j]) > 1e-10 for j in range(n))
            if row_nonzero:
                rank += 1
            elif abs(aug[i][n]) > 1e-9:
                self.steps_log.append("\n✗ Inconsistent system — NO SOLUTION exists.")
                return 'no_solution'

        if rank < n:
            self.steps_log.append(
                f"\n∞ rank(A) = {rank} < n = {n} — INFINITELY MANY solutions."
            )
            return 'infinite'

        self.steps_log.append("\n--- Back Substitution ---")
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            s = aug[i][n]
            for j in range(i + 1, n):
                s -= aug[i][j] * x[j]
            x[i] = s / aug[i][i]
            self.steps_log.append(f"  x{i + 1} = {x[i]:.8f}")

        self.x = Matrix(data=[[v] for v in x])
        self.U = Matrix(data=[[aug[i][j] for j in range(n)] for i in range(n)])
        self.L = Matrix(data=L)

        self.steps_log.append(
            "\n✓ Solution: " + ",  ".join(f"x{i + 1} = {x[i]:.6f}" for i in range(n))
        )
        return 'unique'

    def find_inverse(self):
        n = self.A.rows
        if n != self.A.cols:
            raise ValueError("Only square matrices can be inverted")

        aug = [
            [float(self.A.data[i][j]) for j in range(n)]
            + [1.0 if i == j else 0.0 for j in range(n)]
            for i in range(n)
        ]

        for col in range(n):
            max_val, max_row = 0.0, col
            for k in range(col, n):
                if abs(aug[k][col]) > max_val:
                    max_val = abs(aug[k][col])
                    max_row = k

            if max_val < 1e-12:
                raise ValueError("Matrix is singular — it has no inverse")

            if max_row != col:
                aug[col], aug[max_row] = aug[max_row], aug[col]

            pivot = aug[col][col]
            for j in range(2 * n):
                aug[col][j] /= pivot

            for row in range(n):
                if row == col:
                    continue
                factor = aug[row][col]
                for j in range(2 * n):
                    aug[row][j] -= factor * aug[col][j]

        return Matrix(data=[[aug[i][n + j] for j in range(n)] for i in range(n)])

    def condition_number(self):
        try:
            inv = self.find_inverse()
            return self.A.frobenius_norm() * inv.frobenius_norm()
        except ValueError:
            return float('inf')

    def seidel_solve(self, epsilon=1e-6, max_iterations=1000):
        n = self.A.rows
        if self.A.cols != n:
            raise ValueError("Matrix A must be square (n×n)")
        
        self.steps_log = []
        self.steps_log.append("=== Seidel Iterative Method ===\n")
        self.steps_log.append(f"System size: {n}×{n}")
        self.steps_log.append(f"Required accuracy (ε): {epsilon}")
        self.steps_log.append(f"Maximum iterations: {max_iterations}\n")
        
        converges = True
        self.steps_log.append("--- Convergence Analysis ---")
        for i in range(n):
            diag = abs(self.A.data[i][i])
            sum_off_diag = sum(abs(self.A.data[i][j]) for j in range(n) if j != i)
            converges_row = diag > sum_off_diag
            converges = converges and converges_row
            
            self.steps_log.append(
                f"Row {i+1}: |a[{i+1},{i+1}]| = {diag:.6f} {'>' if converges_row else '≤'} "
                f"{sum_off_diag:.6f} (sum of |a[{i+1},j]|) → {'✓' if converges_row else '✗'}"
            )
        
        if converges:
            self.steps_log.append("\n✓ CONVERGENCE CONDITIONS ARE MET\n")
        else:
            self.steps_log.append("\n✗ CONVERGENCE CONDITIONS NOT MET - Method may diverge!\n")
        
        x = [0.0] * n
        self.steps_log.append("--- Iteration Process ---")
        self.steps_log.append(f"{'Iter':<6} {'Max Error':<15} {'Solution':<50}")
        self.steps_log.append("-" * 70)
        
        for iteration in range(max_iterations):
            x_old = x[:]
            
            for i in range(n):
                s = float(self.b.data[i][0])
                for j in range(n):
                    if j != i:
                        s -= self.A.data[i][j] * x[j]
                x[i] = s / self.A.data[i][i]
            
            error = max(abs(x[i] - x_old[i]) for i in range(n))
            
            sol_str = ", ".join(f"x{i+1}={x[i]:.4f}" for i in range(min(n, 4)))
            if n > 4:
                sol_str += ", ..."
            
            self.steps_log.append(f"{iteration+1:<6} {error:<15.8e} {sol_str:<50}")
            
            if error < epsilon:
                self.steps_log.append("-" * 70)
                self.steps_log.append(f"\n✓ CONVERGED after {iteration + 1} iterations")
                self.steps_log.append(f"Final error: {error:.8e}")
                self.steps_log.append(f"Final solution: " + 
                                     ", ".join(f"x{i+1}={x[i]:.8f}" for i in range(n)))
                
                self.x = Matrix(data=[[v] for v in x])
                return {
                    'status': 'success',
                    'x': x,
                    'iterations': iteration + 1,
                    'converges': converges,
                    'final_error': error
                }
        
        self.steps_log.append("-" * 70)
        self.steps_log.append(f"\n✗ Did NOT converge after {max_iterations} iterations")
        self.steps_log.append(f"Final error: {error:.8e}")
        
        self.x = Matrix(data=[[v] for v in x])
        return {
            'status': 'no_convergence' if not converges else 'failed',
            'x': x,
            'iterations': max_iterations,
            'converges': converges,
            'final_error': error
        }

    def gauss_banded_solve(self, num_upper_diag=1, num_lower_diag=1):
        n = self.A.rows
        if self.A.cols != n:
            raise ValueError("Matrix A must be square (n×n)")
        
        self.steps_log = []
        self.steps_log.append("=== Gaussian Elimination for Banded Matrix ===\n")
        self.steps_log.append(f"System size: {n}×{n}")
        self.steps_log.append(f"Upper diagonals: {num_upper_diag}, Lower diagonals: {num_lower_diag}\n")
        
        aug = [
            [float(self.A.data[i][j]) for j in range(n)] + [float(self.b.data[i][0])]
            for i in range(n)
        ]
        
        self.steps_log.append("--- Forward Elimination ---")
        
        for col in range(n):
            max_val, max_row = 0.0, col
            for k in range(col, n):
                if abs(aug[k][col]) > max_val:
                    max_val = abs(aug[k][col])
                    max_row = k
            
            if max_val < 1e-12:
                self.steps_log.append(f"Step {col+1}: Pivot too small - matrix may be singular")
                return {'status': 'singular', 'steps_log': self.steps_log}
            
            if max_row != col:
                aug[col], aug[max_row] = aug[max_row], aug[col]
                self.steps_log.append(f"Step {col+1}: Swap R{col+1} <-> R{max_row+1}")
            
            pivot = aug[col][col]
            self.steps_log.append(f"Step {col+1}: Pivot = {pivot:.6f}")
            
            for row in range(col + 1, min(col + num_lower_diag + 1, n)):
                factor = aug[row][col] / pivot
                self.steps_log.append(f"  Eliminate R{row+1}: factor = {factor:.6f}")
                
                for j in range(col, n + 1):
                    aug[row][j] -= factor * aug[col][j]
        
        self.steps_log.append("\n--- Back Substitution ---")
        x = [0.0] * n
        
        for i in range(n - 1, -1, -1):
            s = aug[i][n]
            for j in range(i + 1, n):
                s -= aug[i][j] * x[j]
            
            if abs(aug[i][i]) < 1e-12:
                self.steps_log.append(f"x{i+1}: Cannot solve - diagonal element too small")
                return {'status': 'singular', 'steps_log': self.steps_log}
            
            x[i] = s / aug[i][i]
            self.steps_log.append(f"  x{i+1} = {x[i]:.8f}")
        
        band_size = num_upper_diag + 1 + num_lower_diag
        band = [[0.0 for _ in range(n)] for _ in range(band_size)]
        
        for i in range(n):
            for j in range(n):
                if -num_lower_diag <= i - j <= num_upper_diag:
                    band_row = i - j + num_lower_diag
                    if 0 <= band_row < band_size:
                        band[band_row][j] = self.A.data[i][j]
        
        self.x = Matrix(data=[[v] for v in x])
        self.steps_log.append(f"\n✓ Solution: " + 
                             ", ".join(f"x{i+1}={x[i]:.6f}" for i in range(n)))
        
        return {
            'status': 'success',
            'x': x,
            'band_storage': band,
            'band_size': band_size
        }

    def __str__(self):
        result = f"Coefficient Matrix A ({self.A.rows}×{self.A.cols}):\n{self.A}\n"
        result += f"\nRight-hand side vector b ({self.b.rows}×{self.b.cols}):\n{self.b}"
        if self.x is not None:
            result += f"\nSolution vector x ({self.x.rows}×{self.x.cols}):\n{self.x}"
        return result