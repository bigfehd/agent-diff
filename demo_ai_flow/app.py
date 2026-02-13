import logging
from typing import Iterable


def greet(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if name == "":
        raise ValueError("name must not be empty")
    return "Hello " + name


def calculate_total(prices: Iterable[float]) -> float:
    if prices is None:
        raise TypeError("prices must be an iterable of numbers")

    total = 0
    for p in prices:
        if not isinstance(p, (int, float)):
            raise TypeError("prices must contain only numbers")
        total = total + p
    return total


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        greeting = greet("World")
        total = calculate_total([10, 20, 30])
    except (TypeError, ValueError) as exc:
        logging.error("Input validation failed: %s", exc)
        return 1

    print(greeting)
    print(total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
