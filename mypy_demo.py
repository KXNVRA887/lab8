from __future__ import annotations


def total_debit(records: list[dict[str, str | float]]) -> float:
    result = 0.0
    for record in records:
        result += record["debit"]
    return result


def demo() -> None:
    """Демонстрирует позднее проявление бага типов."""
    good: list[dict[str, str | float]] = [{"debit": 48.5}]
    bad: list[dict[str, str | float]] = [{"debit": "55"}]
    print("good:", total_debit(good))
    print("bad:", total_debit(bad)) 


if __name__ == "__main__":
    demo()
