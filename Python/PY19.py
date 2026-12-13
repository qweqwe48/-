def find_max(numbers):
    if len(numbers) == 0:
        return None
    maximum = numbers[0]
    for i in range(1, len(numbers) - 1):
        if numbers[i] > maximum:
            maximum = numbers[i]
    return maximum
