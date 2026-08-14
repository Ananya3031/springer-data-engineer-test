"""
Data Profiling Script
Springer Capital - Data Engineer Intern Take-Home Test

Profiles all source CSV files and generates:
output/profiling_report.csv
"""

from pathlib import Path
import pandas as pd


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# Source files
# ---------------------------------------------------------

SOURCE_FILES = [
    "lead_log.csv",
    "paid_transactions.csv",
    "referral_rewards.csv",
    "user_logs.csv",
    "user_referral_logs.csv",
    "user_referral_statuses.csv",
    "user_referrals.csv",
]


# ---------------------------------------------------------
# Profile one table
# ---------------------------------------------------------

def profile_table(file_path: Path) -> pd.DataFrame:
    """Return profiling information for every column."""

    df = pd.read_csv(file_path)

    profile = []

    for column in df.columns:
        profile.append({
            "table_name": file_path.stem,
            "column_name": column,
            "data_type": str(df[column].dtype),
            "row_count": len(df),
            "null_count": int(df[column].isna().sum()),
            "null_percentage": round(
                (df[column].isna().sum() / len(df)) * 100, 2
            ) if len(df) > 0 else 0,
            "distinct_count": int(df[column].nunique(dropna=True)),
        })

    return pd.DataFrame(profile)


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    all_profiles = []

    print("=" * 60)
    print("SPRINGER CAPITAL - DATA PROFILING")
    print("=" * 60)

    for filename in SOURCE_FILES:

        file_path = DATA_DIR / filename

        if not file_path.exists():
            print(f"[WARNING] File not found: {filename}")
            continue

        print(f"Profiling: {filename}")

        try:
            profile = profile_table(file_path)
            all_profiles.append(profile)

        except Exception as error:
            print(f"[ERROR] Could not profile {filename}: {error}")

    if not all_profiles:
        print("No CSV files were found.")
        return

    final_profile = pd.concat(
        all_profiles,
        ignore_index=True
    )

    output_file = OUTPUT_DIR / "profiling_report.csv"

    final_profile.to_csv(
        output_file,
        index=False
    )

    print()
    print("=" * 60)
    print("PROFILING COMPLETE")
    print("=" * 60)
    print(f"Report saved to: {output_file}")
    print(f"Total columns profiled: {len(final_profile)}")


if __name__ == "__main__":
    main()