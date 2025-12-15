import multiprocessing as mp
import numpy as np
import time
import matplotlib.pyplot as plt
import argparse
import statistics

def worker_proc(A, B, C, N, start, end):
    """Процесс умножает строки матрицы A[start:end] на B, пишет в C."""
    A_local = np.frombuffer(A).reshape(N, N)
    B_local = np.frombuffer(B).reshape(N, N)
    C_local = np.frombuffer(C).reshape(N, N)

    # Этот процесс отвечает за вычисление строк матрицы C от 'start' до 'end'.
    for i in range(start, end): # Цикл по строкам, которые данный конкретный процесс должен вычислить.
        for k in range(N): # Внутренний цикл по столбцам матрицы A (или строкам матрицы B).
            for j in range(N):# Самый внутренний цикл по столбцам матрицы B.
                # Вычисление элемента C[i, j] по формуле суммы произведений A[i, k] * B[k, j]
                C_local[i, j] += A_local[i, k] * B_local[k, j]

"Умножение матриц через Р процессов"
def parallel_mult(N, P):
    A = mp.RawArray('d', N * N) # Создаем три массива в общей памяти. 'd' означает тип данных float
    B = mp.RawArray('d', N * N)
    C = mp.RawArray('d', N * N) # Матрица C (результат) в общей памяти

    # Создаем NumPy-представления для этих RawArray.
    A_np = np.frombuffer(A).reshape(N, N)
    B_np = np.frombuffer(B).reshape(N, N)
    C_np = np.frombuffer(C).reshape(N, N)

    A_np[:] = np.random.rand(N, N)
    B_np[:] = np.random.rand(N, N)
    C_np[:] = 0.0

    t0 = time.time() # Записываем текущее время для измерения начала выполнения.

    procs = [] # Создаем пустой список для хранения объектов процессов
    for p in range(P): # Цикл для создания и запуска P дочерних процессов

        # Вычисляем диапазон строк, которые будет обрабатывать текущий процесс 'p'.
        # Это обеспечивает равномерное распределение работы между процессами
        start = (p * N) // P # Начальная строка для текущего процесса
        end = ((p + 1) * N) // P # Конечная строка для текущего процесса.

        # Создаем объект Process.
        # target указывает функцию, которая будет выполняться в новом процессе (worker_proc).
        # args - это кортеж аргументов, которые будут переданы в worker_proc
        pr = mp.Process(target=worker_proc, args=(A, B, C, N, start, end))
        pr.start() # Запускаем дочерний процесс
        procs.append(pr) # Добавляем объект процесса в список

    for pr in procs: # Цикл по всем запущенным процессам
        pr.join() # Ждем завершения каждого дочернего процесса

    t1 = time.time() # Записываем текущее время после завершения всех процессов
    return t1 - t0 # Возвращаем общее время

"Многократный запуск и усреднение"
def benchmark(N, workers, repeats):
    results = [] # Список для хранения пар (количество процессов, среднее время)

    for P in workers: # Цикл по каждому значению количества процессов, которое нужно протестировать
        times = [] # Список для хранения результатов времени для текущего P (для усреднения)
        print(f"Процессы={P}: ", end="")
        for _ in range(repeats): # Выполняем тест несколько раз для усреднения результатов
            t = parallel_mult(N, P) # Запускаем параллельное умножение
            times.append(t) # Добавляем полученное время в список
            print(".", end="", flush=True)
        print(f" Среднее={statistics.mean(times):.4f} сек")

        results.append((P, statistics.mean(times))) # Добавляем (P, среднее время) в общий список результатов

    return results # Возвращаем список всех результатов

"Построение графика"
def plot_results(results, N):
    xs = [r[0] for r in results] # количество процессов
    ys = [r[1] for r in results] # среднее время
