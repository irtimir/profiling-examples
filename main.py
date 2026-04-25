import os
import random
import time

import memory_profiler


@memory_profiler.profile
def io_operation():
    filename = 'temp_file.txt'

    with open(filename, 'w') as f:
        # for i in range(random.randint(1000000, 10000000)):
        for i in range(random.randint(100, 200)):
            f.write(f"Line {i}\n")

    with open(filename, 'r') as f:
        lines = f.readlines()

    os.remove(filename)
    return f"{len(lines)} lined read"


@memory_profiler.profile
def memory_operation():
    # large_list = [i for i in range(random.randint(10000000, 100000000))]
    large_list = [i for i in range(random.randint(10000, 20000))]
    total_sum = sum(large_list)
    return f"Sum of elements of a large list: {total_sum}"


def factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * factorial(n - 1)


@memory_profiler.profile
def cpu_operation():
    # n = random.randint(900, 994)
    n = random.randint(4, 6)

    result = None

    for _ in range(10):
        result = factorial(n)

    return f'The factorial of {n} is {result}'


def main():
    MAX_TIME = 300

    start_execution_time = time.time()

    while True:
        print(f'PID: {os.getpid()}')
        start_time = time.time()

        io_result = io_operation()
        print(io_result)

        time.sleep(5)

        memory_result = memory_operation()
        print(memory_result)

        time.sleep(5)

        cpu_result = cpu_operation()
        print(cpu_result)

        time.sleep(5)

        print(f"All operations completed in {time.time() - start_time:.2f} seconds")

        if time.time() - start_execution_time > MAX_TIME:
            break


if __name__ == "__main__":
    main()
