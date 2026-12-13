def filter_positive(numbers):
    result = []
    for n in numbers:
        if n > 0:
            result = result + [n]
    return result
