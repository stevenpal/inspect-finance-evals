from pathlib import Path

from defeatbeta_api.data.ticker import Ticker


TICKERS = ("AAPL", "MSFT", "GOOG")
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "income_statements"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for ticker in TICKERS:
        statement = Ticker(ticker).quarterly_income_statement()
        output_path = DATA_DIR / f"{ticker.lower()}_quarterly_income_statement.txt"
        output_path.write_text(statement.table + "\n", encoding="utf-8")
        print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
