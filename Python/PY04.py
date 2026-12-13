def find_last_index(arr, target):
    i = 0
    last = -1
    while i < len(arr) - 1:
        if arr[i] == target:
            last = i
        i += 1
    return last
