import random
import math


class Matrix:

    def __init__(self, rows=0, cols=0, data=None):
       
        if data is not None:
            self.data = data
            self.rows = len(data)
            self.cols = len(data[0])
        else:
            self.rows = rows
            self.cols = cols
            self.data = [[0 for _ in range(cols)] for _ in range(rows)]

    @classmethod
    def random(cls, rows, cols, min_val=-10, max_val=10):
        data = [[random.uniform(min_val, max_val) for _ in range(cols)]
                for _ in range(rows)]
        return cls(data=data)

    @classmethod
    def from_file(cls, filename):
        with open(filename, 'r') as f:
            data = []
            for line in f:
                row = list(map(float, line.strip().split()))
                data.append(row)
        return cls(data=data)

    def to_file(self, filename):
        with open(filename, 'w') as f:
            for row in self.data:
                f.write(" ".join(map(str, row)) + "\n")

    def __add__(self, other):
        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Matrices of different sizes")

        result = [
            [self.data[i][j] + other.data[i][j]
             for j in range(self.cols)]
            for i in range(self.rows)
        ]
        return Matrix(data=result)

    def __sub__(self, other):
        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Matrices of different sizes")

        result = [
            [self.data[i][j] - other.data[i][j]
             for j in range(self.cols)]
            for i in range(self.rows)
        ]
        return Matrix(data=result)

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            result = [
                [self.data[i][j] * other for j in range(self.cols)]
                for i in range(self.rows)
            ]
            return Matrix(data=result)

        if isinstance(other, Matrix):
            if self.cols != other.rows:
                raise ValueError("Cannot multiply matrices: incompatible dimensions")

            result = [[0 for _ in range(other.cols)]
                      for _ in range(self.rows)]

            for i in range(self.rows):
                for j in range(other.cols):
                    for k in range(self.cols):
                        result[i][j] += self.data[i][k] * other.data[k][j]

            return Matrix(data=result)

        raise ValueError("Unknown multiplication type")

    def frobenius_norm(self):
        total = sum(self.data[i][j] ** 2
                    for i in range(self.rows)
                    for j in range(self.cols))
        return math.sqrt(total)

    def max_norm(self):
        max_val = 0
        for row in self.data:
            for val in row:
                max_val = max(max_val, abs(val))
        return max_val

    def __str__(self):
        return "\n".join(" ".join(f"{val:.2f}" for val in row)
                         for row in self.data)
    
    def __repr__(self):
        return f"Matrix({self.rows}×{self.cols})"