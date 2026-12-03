# Демонстрация abs(): модуль вектора [-7, 0, 5, -100].
# Отрицательные константы заданы в дополнительном коде 18 бит:
# -7 = 262137, -100 = 262044.
# R0 - значение, R1 - адрес источника, R2 - адрес приёмника.
# Результат записывается в адреса 10-13 и затем в исходные 0-3.

- load_const:
    B: 0
    C: 262137
- write_memory:
    B: 0
    C: 0

- load_const:
    B: 0
    C: 0
- write_memory:
    B: 0
    C: 1

- load_const:
    B: 0
    C: 5
- write_memory:
    B: 0
    C: 2

- load_const:
    B: 0
    C: 262044
- write_memory:
    B: 0
    C: 3

- load_const:
    B: 1
    C: 0
- load_const:
    B: 2
    C: 10
- abs:
    B: 1
    C: 2

- load_const:
    B: 1
    C: 1
- load_const:
    B: 2
    C: 11
- abs:
    B: 1
    C: 2

- load_const:
    B: 1
    C: 2
- load_const:
    B: 2
    C: 12
- abs:
    B: 1
    C: 2

- load_const:
    B: 1
    C: 3
- load_const:
    B: 2
    C: 13
- abs:
    B: 1
    C: 2

- load_const:
    B: 1
    C: 0
- abs:
    B: 1
    C: 1

- load_const:
    B: 1
    C: 1
- abs:
    B: 1
    C: 1

- load_const:
    B: 1
    C: 2
- abs:
    B: 1
    C: 1

- load_const:
    B: 1
    C: 3
- abs:
    B: 1
    C: 1
