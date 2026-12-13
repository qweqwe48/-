import random

def generate_token(length=32):
    chars = 'abcdef0123456789'
    return ''.join(random.choice(chars) for _ in range(length))
