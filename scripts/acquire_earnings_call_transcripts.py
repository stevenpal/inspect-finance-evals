from dataclasses import dataclass
from pathlib import Path

from defeatbeta_api.data.ticker import Ticker


DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "earnings_call_transcripts"


@dataclass(frozen=True)
class TranscriptSelection:
    ticker: str
    fiscal_year: int
    fiscal_quarter: int
    report_date: str

    @property
    def output_path(self) -> Path:
        filename = (
            f"{self.ticker.lower()}_fy{self.fiscal_year}_q{self.fiscal_quarter}.txt"
        )
        return DATA_DIR / filename


# These calls all report the quarter ending in June 2026. Their fiscal-quarter
# labels differ because the companies use different fiscal calendars.
SELECTIONS = (
    TranscriptSelection("AAPL", 2026, 3, "2026-07-30"),
    TranscriptSelection("MSFT", 2026, 4, "2026-07-29"),
    TranscriptSelection("GOOG", 2026, 2, "2026-07-22"),
)


def render_transcript(selection: TranscriptSelection) -> str:
    transcript = Ticker(selection.ticker).earning_call_transcripts().get_transcript(
        selection.fiscal_year,
        selection.fiscal_quarter,
    )
    if transcript.empty:
        raise ValueError("DefeatBeta returned an empty transcript")

    required_columns = {"paragraph_number", "speaker", "content"}
    missing_columns = required_columns.difference(transcript.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"DefeatBeta response is missing columns: {missing}")

    paragraphs = []
    for row in transcript.itertuples(index=False):
        content = str(row.content).strip()
        if not content:
            continue
        paragraphs.append(f"[{row.paragraph_number}] {str(row.speaker).strip()}\n{content}")

    if not paragraphs:
        raise ValueError("DefeatBeta returned no non-empty transcript paragraphs")

    header = (
        f"Ticker: {selection.ticker}\n"
        f"Fiscal year: {selection.fiscal_year}\n"
        f"Fiscal quarter: {selection.fiscal_quarter}\n"
        f"Call/report date: {selection.report_date}\n"
        "Source: DefeatBeta stock_earning_call_transcripts dataset\n"
    )
    return header + "\n" + "\n\n".join(paragraphs) + "\n"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    failures = []

    for selection in SELECTIONS:
        try:
            rendered = render_transcript(selection)
        except Exception as error:
            failures.append(selection.ticker)
            print(
                f"Unavailable: {selection.ticker} FY{selection.fiscal_year} "
                f"Q{selection.fiscal_quarter}: {error}"
            )
            continue

        selection.output_path.write_text(rendered, encoding="utf-8")
        print(
            f"Wrote {selection.output_path} "
            f"({len(rendered):,} characters)"
        )

    if failures:
        unavailable = ", ".join(failures)
        raise SystemExit(f"Transcript acquisition incomplete: {unavailable}")


if __name__ == "__main__":
    main()
