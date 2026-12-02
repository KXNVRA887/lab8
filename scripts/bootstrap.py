from __future__ import annotations

import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
OUT = ROOT / "report_outputs"
TOOLS = ["ruff", "flake8", "black", "mypy"]


def venv_python() -> Path:
    """Путь к интерпретатору в .venv для текущей ОС."""
    if sys.platform == "win32":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def run(args: list[str], name: str | None = None) -> int:
    """Запускает команду из корня проекта, печатает и сохраняет вывод."""
    result = subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
    )
    text = (result.stdout + result.stderr).rstrip()
    shown = " ".join(args[1:]) if args[0] == str(venv_python()) else " ".join(args)
    print(f"\n$ {shown}\n{text}\n[код возврата: {result.returncode}]")
    if name:
        header = f"$ {shown}\n"
        (OUT / f"{name}.txt").write_text(
            f"{header}{text}\n[код возврата: {result.returncode}]\n",
            encoding="utf-8",
        )
    return result.returncode


def ensure_env() -> None:
    """Создаёт окружение и ставит инструменты, если они ещё не стоят."""
    py = venv_python()
    if not py.exists():
        print("Создаю виртуальное окружение .venv ...")
        venv.EnvBuilder(with_pip=True).create(VENV)
    probe = subprocess.run(
        [str(py), "-m", "mypy", "--version"], capture_output=True, text=True
    )
    if probe.returncode != 0:
        print("Устанавливаю ruff, flake8, black, mypy ...")
        subprocess.run(
            [str(py), "-m", "pip", "install", "--quiet", *TOOLS], check=True
        )


def demo_experiment(py: str) -> None:
    """Эксперимент варианта Б: строка '55' против числа 55.0."""
    print("\n=== Эксперимент варианта Б: mypy_demo.py ===")
    run([py, "mypy_demo.py"], "08_demo_python_before")
    run([py, "-m", "mypy", "mypy_demo.py"], "09_demo_mypy_before")

    source = (ROOT / "mypy_demo.py").read_text(encoding="utf-8")
    fixed = source.replace('{"debit": "55"}', '{"debit": 55.0}')
    fixed_path = OUT / "mypy_demo_fixed.py"
    fixed_path.write_text(fixed, encoding="utf-8")
    rel = fixed_path.relative_to(ROOT).as_posix()
    run([py, rel], "10_demo_python_after")
    run([py, "-m", "mypy", rel], "11_demo_mypy_after")


def main() -> int:
    """Полный прогон проверок."""
    OUT.mkdir(exist_ok=True)
    ensure_env()
    py = str(venv_python())

    print("=== Версии инструментов ===")
    versions = []
    for cmd in (["--version"], ["-m", "ruff", "--version"],
                ["-m", "flake8", "--version"], ["-m", "black", "--version"],
                ["-m", "mypy", "--version"]):
        out = subprocess.run(
            [py, *cmd], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip().splitlines()
        versions.append(out[0] if out else "?")
    (OUT / "00_versions.txt").write_text("\n".join(versions) + "\n", encoding="utf-8")
    print("\n".join(versions))

    print("\n=== Запуск программ ===")
    run([py, "monolith.py"], "01_monolith")
    run([py, "app/main.py"], "02_modules")

    print("\n=== Линтеры, форматер, типы (раздел 7.2) ===")
    codes = {
        "ruff": run([py, "-m", "ruff", "check", "app"], "03_ruff"),
        "flake8": run([py, "-m", "flake8", "app"], "04_flake8"),
        "black": run([py, "-m", "black", "--check", "app"], "05_black"),
        "mypy": run([py, "-m", "mypy", "app"], "06_mypy"),
    }

    demo_experiment(py)

    print("\n=== Итог ===")
    for tool, code in codes.items():
        print(f"{tool:7} {'OK' if code == 0 else 'ЕСТЬ ЗАМЕЧАНИЯ'}")
    print(f"Свидетельства для отчёта: {OUT}")
    return 0 if all(c == 0 for c in codes.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
