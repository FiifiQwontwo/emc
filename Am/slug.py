import random


def my_slugify(text):
    idn = random.randint(1, 50000)
    text = text.lower()
    unsafe = [letter for letter in text if letter == " "]
    if unsafe:
        for letter in unsafe:
            text = text.replace(letter, '-')
    text = u'_'.join(text.split())
    text = f'{text}-{idn}'
    return text
