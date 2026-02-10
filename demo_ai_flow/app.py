def greet(name):
    return "Hello " + name


def calculate_total(prices):
    total = 0
    for p in prices:
        total = total + p
    return total


if __name__ == "__main__":
    print(greet("World"))
    print(calculate_total([10, 20, 30]))
