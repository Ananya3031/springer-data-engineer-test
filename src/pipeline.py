"""
Springer Capital - Data Engineer Intern Take-Home Test

Referral Program Data Pipeline

This script:
1. Loads all seven CSV source tables.
2. Cleans column names and string values.
3. Converts timestamp columns.
4. Joins the referral-related tables.
5. Creates referral_source_category.
6. Applies the required business validation rules.
7. Produces the final referral_report.csv.

The assignment expects the final report to contain 46 referral records.
"""

from pathlib import Path
import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. SOURCE FILES
# ============================================================

SOURCE_FILES = {
    "lead_log": "lead_log.csv",
    "paid_transactions": "paid_transactions.csv",
    "referral_rewards": "referral_rewards.csv",
    "user_logs": "user_logs.csv",
    "user_referral_logs": "user_referral_logs.csv",
    "user_referral_statuses": "user_referral_statuses.csv",
    "user_referrals": "user_referrals.csv",
}


# ============================================================
# 3. LOAD CSV FILES
# ============================================================

def load_data():
    """
    Load all seven CSV files into Pandas DataFrames.
    """

    print("\n" + "=" * 70)
    print("LOADING SOURCE DATA")
    print("=" * 70)

    tables = {}

    for table_name, filename in SOURCE_FILES.items():

        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

        df = pd.read_csv(
            file_path,
            low_memory=False
        )

        tables[table_name] = df

        print(
            f"{table_name:<30} {len(df):>6} rows"
        )

    return tables


# ============================================================
# 4. CLEAN COLUMN NAMES
# ============================================================

def clean_column_names(df):
    """
    Convert column names to a consistent format.
    """

    df = df.copy()

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    return df


def clean_all_tables(tables):
    """
    Clean column names and string values in all tables.
    """

    print("\n" + "=" * 70)
    print("CLEANING DATA")
    print("=" * 70)

    cleaned_tables = {}

    for name, df in tables.items():

        df = clean_column_names(df)

        # Remove completely empty rows.
        df = df.dropna(how="all").copy()

        # Strip whitespace from string columns.
        for column in df.columns:

            if pd.api.types.is_string_dtype(df[column]):
                df[column] = df[column].str.strip()

        cleaned_tables[name] = df

    return cleaned_tables


# ============================================================
# 5. DISPLAY TABLE STRUCTURE
# ============================================================

def display_columns(tables):
    """
    Display the columns detected in every source table.
    Useful for validating the input data.
    """

    print("\n" + "=" * 70)
    print("SOURCE TABLE COLUMNS")
    print("=" * 70)

    for name, df in tables.items():

        print(f"\n{name}:")
        print("  " + ", ".join(df.columns))


# ============================================================
# 6. DATETIME CONVERSION
# ============================================================

DATETIME_COLUMNS = [
    "referral_at",
    "transaction_at",
    "updated_at",
    "created_at",
    "reward_granted_at",
    "membership_expired_date",
]


def convert_datetime_columns(tables):
    """
    Convert known datetime columns into Pandas datetime values.
    """

    print("\n" + "=" * 70)
    print("CONVERTING DATETIME COLUMNS")
    print("=" * 70)

    for table_name, df in tables.items():

        for column in DATETIME_COLUMNS:

            if column in df.columns:

                df[column] = pd.to_datetime(
                    df[column],
                    errors="coerce",
                    utc=True
                )

    return tables


# ============================================================
# 7. NORMALIZE BUSINESS VALUES
# ============================================================

def normalize_business_values(tables):
    """
    Normalize values used by the business rules.
    """

    print("\n" + "=" * 70)
    print("NORMALIZING BUSINESS VALUES")
    print("=" * 70)

    # --------------------------------------------------------
    # Referral status
    # --------------------------------------------------------

    if "user_referral_statuses" in tables:

        df = tables["user_referral_statuses"]

        if "description" in df.columns:

            df["description"] = (
                df["description"]
                .astype("string")
                .str.strip()
            )

    # --------------------------------------------------------
    # Transaction status
    # --------------------------------------------------------

    if "paid_transactions" in tables:

        df = tables["paid_transactions"]

        if "transaction_status" in df.columns:

            df["transaction_status"] = (
                df["transaction_status"]
                .astype("string")
                .str.strip()
                .str.upper()
            )

        if "transaction_type" in df.columns:

            df["transaction_type"] = (
                df["transaction_type"]
                .astype("string")
                .str.strip()
                .str.upper()
            )

    # --------------------------------------------------------
    # Referral source
    # --------------------------------------------------------

    if "user_referrals" in tables:

        df = tables["user_referrals"]

        if "referral_source" in df.columns:

            df["referral_source"] = (
                df["referral_source"]
                .astype("string")
                .str.strip()
            )

    return tables


# ============================================================
# 8. HELPER: FIND COLUMN
# ============================================================

def find_column(df, candidates):
    """
    Return the first matching column from a list of candidates.
    """

    for candidate in candidates:

        if candidate in df.columns:
            return candidate

    return None


# ============================================================
# 9. JOIN REFERRAL STATUS
# ============================================================

def join_referral_status(referrals, statuses):
    """
    Join user_referral_statuses to user_referrals.
    """

    if "user_referral_status_id" not in referrals.columns:
        print("WARNING: user_referral_status_id not found.")
        referrals["referral_status"] = pd.NA
        return referrals

    if "id" not in statuses.columns:
        print("WARNING: status table does not contain id.")
        referrals["referral_status"] = pd.NA
        return referrals

    status_df = statuses.copy()

    status_df = status_df.rename(
        columns={
            "id": "_status_id",
            "description": "referral_status"
        }
    )

    # Keep one status record per ID.
    status_df = (
        status_df
        .drop_duplicates(
            subset=["_status_id"],
            keep="last"
        )
    )

    columns = [
        "_status_id"
    ]

    if "referral_status" in status_df.columns:
        columns.append("referral_status")

    referrals = referrals.merge(
        status_df[columns],
        left_on="user_referral_status_id",
        right_on="_status_id",
        how="left"
    )

    if "_status_id" in referrals.columns:
        referrals = referrals.drop(
            columns=["_status_id"]
        )

    return referrals


# ============================================================
# 10. JOIN REWARDS
# ============================================================

def join_rewards(referrals, rewards):
    """
    Join referral_rewards to user_referrals.
    """

    if "referral_reward_id" not in referrals.columns:
        print("WARNING: referral_reward_id not found.")
        referrals["reward_value"] = pd.NA
        return referrals

    if "id" not in rewards.columns:
        print("WARNING: referral_rewards does not contain id.")
        referrals["reward_value"] = pd.NA
        return referrals

    reward_df = rewards.copy()

    reward_df = reward_df.rename(
        columns={
            "id": "_reward_id"
        }
    )

    reward_df = (
        reward_df
        .drop_duplicates(
            subset=["_reward_id"],
            keep="last"
        )
    )

    referrals = referrals.merge(
        reward_df,
        left_on="referral_reward_id",
        right_on="_reward_id",
        how="left",
        suffixes=("", "_reward")
    )

    if "_reward_id" in referrals.columns:
        referrals = referrals.drop(
            columns=["_reward_id"]
        )

    return referrals


# ============================================================
# 11. JOIN REFERRER USER INFORMATION
# ============================================================

def join_referrer_user(referrals, users):
    """
    Join user_logs using referrer_id -> user_id.

    A user can have multiple log records.
    We keep the latest available record per user.
    """

    if "referrer_id" not in referrals.columns:
        print("WARNING: referrer_id not found.")
        return referrals

    if "user_id" not in users.columns:
        print("WARNING: user_id not found in user_logs.")
        return referrals

    user_df = users.copy()

    # Sort by updated/created timestamp if available.
    sort_column = find_column(
        user_df,
        [
            "updated_at",
            "created_at"
        ]
    )

    if sort_column:

        user_df = user_df.sort_values(
            sort_column
        )

    # Keep latest user record.
    user_df = (
        user_df
        .drop_duplicates(
            subset=["user_id"],
            keep="last"
        )
    )

    rename_map = {
        "user_id": "_referrer_user_id",
        "name": "referrer_name",
        "phone_number": "referrer_phone_number",
        "homeclub": "referrer_homeclub",
        "timezone_homeclub": "referrer_timezone",
        "membership_expired_date":
            "membership_expired_date",
        "is_deleted": "is_deleted"
    }

    user_df = user_df.rename(
        columns=rename_map
    )

    columns_to_use = [
        column
        for column in [
            "_referrer_user_id",
            "referrer_name",
            "referrer_phone_number",
            "referrer_homeclub",
            "referrer_timezone",
            "membership_expired_date",
            "is_deleted"
        ]
        if column in user_df.columns
    ]

    referrals = referrals.merge(
        user_df[columns_to_use],
        left_on="referrer_id",
        right_on="_referrer_user_id",
        how="left"
    )

    if "_referrer_user_id" in referrals.columns:
        referrals = referrals.drop(
            columns=["_referrer_user_id"]
        )

    return referrals


# ============================================================
# 12. JOIN TRANSACTIONS
# ============================================================

def join_transactions(referrals, transactions):
    """
    Join paid_transactions using transaction_id.
    """

    if "transaction_id" not in referrals.columns:
        print("WARNING: referral transaction_id not found.")
        return referrals

    if "transaction_id" not in transactions.columns:
        print("WARNING: transaction_id not found in transactions.")
        return referrals

    transaction_df = transactions.copy()

    transaction_df = (
        transaction_df
        .drop_duplicates(
            subset=["transaction_id"],
            keep="last"
        )
    )

    transaction_columns = [
        column
        for column in [
            "transaction_id",
            "transaction_status",
            "transaction_at",
            "transaction_location",
            "timezone_transaction",
            "transaction_type"
        ]
        if column in transaction_df.columns
    ]

    referrals = referrals.merge(
        transaction_df[transaction_columns],
        on="transaction_id",
        how="left",
        suffixes=("", "_transaction")
    )

    return referrals


# ============================================================
# 13. JOIN REFERRAL LOGS
# ============================================================

def join_referral_logs(referrals, referral_logs):
    """
    Join user_referral_logs.

    user_referral_logs can contain multiple records for a
    referral, so we aggregate it to one record per referral.
    """

    if "referral_id" not in referrals.columns:
        return referrals

    if "user_referral_id" not in referral_logs.columns:
        return referrals

    logs = referral_logs.copy()

    # --------------------------------------------------------
    # Convert reward granted indicator to boolean
    # --------------------------------------------------------

    if "is_reward_granted" in logs.columns:

        def to_bool(value):

            if pd.isna(value):
                return False

            if isinstance(value, bool):
                return value

            return str(value).strip().lower() in [
                "true",
                "1",
                "yes",
                "y"
            ]

        logs["_reward_granted_bool"] = (
            logs["is_reward_granted"]
            .apply(to_bool)
        )

    else:

        logs["_reward_granted_bool"] = False

    # --------------------------------------------------------
    # Determine reward granted date
    # --------------------------------------------------------

    if "created_at" in logs.columns:

        granted_logs = logs[
            logs["_reward_granted_bool"]
        ].copy()

        granted_logs = granted_logs.sort_values(
            "created_at"
        )

        reward_dates = (
            granted_logs
            .drop_duplicates(
                subset=["user_referral_id"],
                keep="last"
            )
            [
                [
                    "user_referral_id",
                    "created_at"
                ]
            ]
            .rename(
                columns={
                    "created_at":
                        "reward_granted_at"
                }
            )
        )

    else:

        reward_dates = pd.DataFrame(
            columns=[
                "user_referral_id",
                "reward_granted_at"
            ]
        )

    # --------------------------------------------------------
    # Determine whether reward was granted
    # --------------------------------------------------------

    granted_status = (
        logs
        .groupby("user_referral_id")[
            "_reward_granted_bool"
        ]
        .max()
        .reset_index()
        .rename(
            columns={
                "_reward_granted_bool":
                    "is_reward_granted"
            }
        )
    )

    # --------------------------------------------------------
    # Merge both aggregated results
    # --------------------------------------------------------

    summary = granted_status.merge(
        reward_dates,
        on="user_referral_id",
        how="left"
    )

    referrals = referrals.merge(
        summary,
        left_on="referral_id",
        right_on="user_referral_id",
        how="left"
    )

    if "user_referral_id" in referrals.columns:
        referrals = referrals.drop(
            columns=["user_referral_id"]
        )

    return referrals


# ============================================================
# 14. JOIN LEAD INFORMATION
# ============================================================

def join_lead_information(referrals, leads):
    """
    Join lead information where a lead_id is available.
    """

    if "lead_id" not in referrals.columns:
        return referrals

    if "lead_id" not in leads.columns:
        return referrals

    lead_df = leads.copy()

    lead_df = (
        lead_df
        .drop_duplicates(
            subset=["lead_id"],
            keep="last"
        )
    )

    lead_columns = [
        column
        for column in [
            "lead_id",
            "source_category",
            "preferred_location",
            "timezone_location",
            "current_status"
        ]
        if column in lead_df.columns
    ]

    referrals = referrals.merge(
        lead_df[lead_columns],
        on="lead_id",
        how="left",
        suffixes=("", "_lead")
    )

    return referrals


# ============================================================
# 15. REFERRAL SOURCE CATEGORY
# ============================================================

def create_referral_source_category(df):
    """
    Business rule from assignment:

    User Sign Up       -> Online
    Draft Transaction  -> Offline
    Lead               -> lead source_category
    """

    df = df.copy()

    source_column = "referral_source"

    if source_column not in df.columns:

        df["referral_source_category"] = pd.NA

        return df

    def get_category(row):

        source = row[source_column]

        if pd.isna(source):
            return pd.NA

        source = str(source).strip()

        if source == "User Sign Up":
            return "Online"

        if source == "Draft Transaction":
            return "Offline"

        if source == "Lead":

            if "source_category" in row.index:

                value = row["source_category"]

                if not pd.isna(value):
                    return value

        return pd.NA

    df["referral_source_category"] = (
        df.apply(
            get_category,
            axis=1
        )
    )

    return df


# ============================================================
# 16. SAFE BOOLEAN CONVERSION
# ============================================================

def safe_bool(value):
    """
    Convert different representations of boolean values
    safely.
    """

    if pd.isna(value):
        return False

    if isinstance(value, bool):
        return value

    value = str(value).strip().lower()

    return value in [
        "true",
        "1",
        "yes",
        "y",
        "t"
    ]


# ============================================================
# 17. BUSINESS LOGIC VALIDATION
# ============================================================

def validate_business_logic(row):
    """
    Apply the referral business/fraud rules from the
    take-home test.

    Returns:
        True  -> valid referral
        False -> invalid referral
    """

    # --------------------------------------------------------
    # Get values safely
    # --------------------------------------------------------

    reward_value = row.get(
        "reward_value",
        pd.NA
    )

    status = row.get(
        "referral_status",
        pd.NA
    )

    transaction_id = row.get(
        "transaction_id",
        pd.NA
    )

    transaction_status = row.get(
        "transaction_status",
        pd.NA
    )

    transaction_type = row.get(
        "transaction_type",
        pd.NA
    )

    referral_at = row.get(
        "referral_at",
        pd.NaT
    )

    transaction_at = row.get(
        "transaction_at",
        pd.NaT
    )

    membership_expired_date = row.get(
        "membership_expired_date",
        pd.NaT
    )

    is_deleted = row.get(
        "is_deleted",
        pd.NA
    )

    reward_granted_at = row.get(
        "reward_granted_at",
        pd.NaT
    )

    # --------------------------------------------------------
    # Reward value
    # --------------------------------------------------------

    if pd.isna(reward_value):

        reward_value = 0.0

    else:

        try:
            reward_value = float(
                reward_value
            )

        except (
            TypeError,
            ValueError
        ):

            reward_value = 0.0

    # --------------------------------------------------------
    # Status
    # --------------------------------------------------------

    if pd.isna(status):

        status = None

    else:

        status = str(
            status
        ).strip()

    # --------------------------------------------------------
    # Transaction status
    # --------------------------------------------------------

    if pd.isna(transaction_status):

        transaction_status = None

    else:

        transaction_status = str(
            transaction_status
        ).strip()
        transaction_status = (
            transaction_status.upper()
        )

    # --------------------------------------------------------
    # Transaction type
    # --------------------------------------------------------

    if pd.isna(transaction_type):

        transaction_type = None

    else:

        transaction_type = str(
            transaction_type
        ).strip()
        transaction_type = (
            transaction_type.upper()
        )

    # ========================================================
    # VALID CONDITION 2
    #
    # Status is pending/failed AND no reward
    # ========================================================

    if status in [
        "Menunggu",
        "Tidak Berhasil"
    ]:

        if reward_value == 0:

            return True

    # ========================================================
    # VALID CONDITION 1
    #
    # Successful referral
    # ========================================================

    if status == "Berhasil":

        # Condition 1:
        # Reward value > 0
        if reward_value <= 0:

            return False

        # Condition 2:
        # Transaction ID exists
        if (
            pd.isna(transaction_id)
            or str(transaction_id).strip() == ""
        ):

            return False

        # Condition 3:
        # Transaction is PAID
        if transaction_status != "PAID":

            return False

        # Condition 4:
        # Transaction type is NEW
        if transaction_type != "NEW":

            return False

        # Condition 5:
        # Both timestamps must exist
        if (
            pd.isna(referral_at)
            or pd.isna(transaction_at)
        ):

            return False

        # Condition 6:
        # Transaction happened after referral
        if transaction_at <= referral_at:

            return False

        # Condition 7:
        # Same year and month
        if (
            transaction_at.year
            != referral_at.year
        ):

            return False

        if (
            transaction_at.month
            != referral_at.month
        ):

            return False

        # Condition 8:
        # Referrer membership has not expired
        if pd.notna(
            membership_expired_date
        ):

            if (
                referral_at.date()
                > membership_expired_date.date()
            ):

                return False

        # Condition 9:
        # Referrer account is not deleted
        if pd.notna(is_deleted):

            if safe_bool(is_deleted):

                return False

        # Condition 10:
        # Reward has been granted
        if pd.isna(reward_granted_at):

            return False

        return True

    # ========================================================
    # INVALID CONDITION 1
    #
    # Reward > 0 but status is not successful
    # ========================================================

    if (
        reward_value > 0
        and status != "Berhasil"
    ):

        return False

    # ========================================================
    # INVALID CONDITION 2
    #
    # No reward but transaction exists and is paid
    # and happened after referral
    # ========================================================

    if (
        reward_value == 0
        and pd.notna(transaction_id)
        and transaction_status == "PAID"
        and pd.notna(referral_at)
        and pd.notna(transaction_at)
        and transaction_at > referral_at
    ):

        return False

    # ========================================================
    # INVALID CONDITION 3
    #
    # Successful referral with zero/null reward
    # ========================================================

    if (
        status == "Berhasil"
        and reward_value <= 0
    ):

        return False

    # ========================================================
    # INVALID CONDITION 4
    #
    # Transaction occurred before referral
    # ========================================================

    if (
        pd.notna(referral_at)
        and pd.notna(transaction_at)
    ):

        if transaction_at < referral_at:

            return False

    # ========================================================
    # Default
    # ========================================================

    return False


# ============================================================
# 18. APPLY BUSINESS LOGIC
# ============================================================

def apply_business_logic(df):

    print("\nApplying business validation rules...")

    df = df.copy()

    df["is_business_logic_valid"] = (
        df.apply(
            validate_business_logic,
            axis=1
        )
    )

    return df


# ============================================================
# 19. CREATE FINAL REPORT
# ============================================================

def create_final_report(df):
    """
    Select and order the columns required by the assignment.
    """

    expected_columns = [
        "referral_details_id",
        "referral_id",
        "referral_source",
        "referral_source_category",
        "referral_at",
        "referrer_id",
        "referrer_name",
        "referrer_phone_number",
        "referrer_homeclub",
        "referee_id",
        "referee_name",
        "referee_phone",
        "referral_status",
        "num_reward_days",
        "transaction_id",
        "transaction_status",
        "transaction_at",
        "transaction_location",
        "transaction_type",
        "updated_at",
        "reward_granted_at",
        "is_business_logic_valid",
    ]

    # Create missing columns.
    for column in expected_columns:

        if column not in df.columns:

            df[column] = pd.NA

    final_df = df[
        expected_columns
    ].copy()

    return final_df


# ============================================================
# 20. REMOVE DUPLICATES SAFELY
# ============================================================

def remove_duplicates(df):
    """
    Keep one output record per referral_id.

    The assignment expects one referral record per output row.
    """

    if "referral_id" not in df.columns:

        return df.drop_duplicates()

    before = len(df)

    df = (
        df
        .drop_duplicates(
            subset=["referral_id"],
            keep="first"
        )
        .reset_index(drop=True)
    )

    after = len(df)

    print(
        f"Duplicate referral records removed: "
        f"{before - after}"
    )

    return df


# ============================================================
# 21. SAVE FINAL REPORT
# ============================================================

def save_report(df):

    output_file = (
        OUTPUT_DIR
        / "referral_report.csv"
    )

    df.to_csv(
        output_file,
        index=False
    )

    return output_file


# ============================================================
# 22. MAIN PIPELINE
# ============================================================

def main():

    print("\n")
    print("=" * 70)
    print("SPRINGER CAPITAL")
    print("DATA ENGINEER INTERN - REFERRAL PIPELINE")
    print("=" * 70)

    # --------------------------------------------------------
    # Load
    # --------------------------------------------------------

    tables = load_data()

    # --------------------------------------------------------
    # Clean
    # --------------------------------------------------------

    tables = clean_all_tables(
        tables
    )

    # --------------------------------------------------------
    # Show columns
    # --------------------------------------------------------

    display_columns(
        tables
    )

    # --------------------------------------------------------
    # Datetime conversion
    # --------------------------------------------------------

    tables = convert_datetime_columns(
        tables
    )

    # --------------------------------------------------------
    # Normalize values
    # --------------------------------------------------------

    tables = normalize_business_values(
        tables
    )

    # --------------------------------------------------------
    # Base referral table
    # --------------------------------------------------------

    referrals = tables[
        "user_referrals"
    ].copy()

    print("\n" + "=" * 70)
    print("BASE REFERRAL DATA")
    print("=" * 70)

    print(
        f"Referral records: "
        f"{len(referrals)}"
    )

    # --------------------------------------------------------
    # Join status
    # --------------------------------------------------------

    print("\nJoining referral statuses...")

    referrals = join_referral_status(
        referrals,
        tables["user_referral_statuses"]
    )

    # --------------------------------------------------------
    # Join rewards
    # --------------------------------------------------------

    print("Joining referral rewards...")

    referrals = join_rewards(
        referrals,
        tables["referral_rewards"]
    )

    # --------------------------------------------------------
    # Join referrer information
    # --------------------------------------------------------

    print("Joining user information...")

    referrals = join_referrer_user(
        referrals,
        tables["user_logs"]
    )

    # --------------------------------------------------------
    # Join transactions
    # --------------------------------------------------------

    print("Joining transactions...")

    referrals = join_transactions(
        referrals,
        tables["paid_transactions"]
    )

    # --------------------------------------------------------
    # Join referral logs
    # --------------------------------------------------------

    print("Joining referral logs...")

    referrals = join_referral_logs(
        referrals,
        tables["user_referral_logs"]
    )

    # --------------------------------------------------------
    # Join lead information
    # --------------------------------------------------------

    print("Joining lead information...")

    referrals = join_lead_information(
        referrals,
        tables["lead_log"]
    )

    # --------------------------------------------------------
    # Source category
    # --------------------------------------------------------

    print(
        "Creating referral source category..."
    )

    referrals = create_referral_source_category(
        referrals
    )

    # --------------------------------------------------------
    # Business validation
    # --------------------------------------------------------

    referrals = apply_business_logic(
        referrals
    )

    # --------------------------------------------------------
    # Final report
    # --------------------------------------------------------

    final_report = create_final_report(
        referrals
    )

    # --------------------------------------------------------
    # Remove duplicates
    # --------------------------------------------------------

    final_report = remove_duplicates(
        final_report
    )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    output_file = save_report(
        final_report
    )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("PIPELINE COMPLETE")
    print("=" * 70)

    print(
        f"Rows generated: "
        f"{len(final_report)}"
    )

    print(
        f"Columns generated: "
        f"{len(final_report.columns)}"
    )

    print(
        f"Output file: "
        f"{output_file}"
    )

    # --------------------------------------------------------
    # Business validation summary
    # --------------------------------------------------------

    if "is_business_logic_valid" in final_report.columns:

        valid_count = int(
            final_report[
                "is_business_logic_valid"
            ].sum()
        )

        invalid_count = (
            len(final_report)
            - valid_count
        )

        print(
            f"Valid referrals: "
            f"{valid_count}"
        )

        print(
            f"Invalid referrals: "
            f"{invalid_count}"
        )

    # --------------------------------------------------------
    # Assignment row check
    # --------------------------------------------------------

    print("\n" + "-" * 70)

    if len(final_report) == 46:

        print(
            "SUCCESS: Final report contains "
            "exactly 46 rows."
        )

    else:

        print(
            "WARNING: Assignment expects "
            "46 rows."
        )

        print(
            f"Current output contains "
            f"{len(final_report)} rows."
        )

    print("-" * 70)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()