from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
DOCS_DIR = BASE_DIR / "docs"

DOCS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# Data dictionary for final referral report
# ---------------------------------------------------------

dictionary = [
    {
        "column_name": "referral_details_id",
        "data_type": "String",
        "description": "Unique identifier for the referral detail record.",
        "business_meaning": "Identifies the specific referral record."
    },
    {
        "column_name": "referral_id",
        "data_type": "String",
        "description": "Unique identifier of the referral.",
        "business_meaning": "Used to identify and track a referral."
    },
    {
        "column_name": "referral_source",
        "data_type": "String",
        "description": "Source through which the referral was generated.",
        "business_meaning": "Shows where the referral originated."
    },
    {
        "column_name": "referral_source_category",
        "data_type": "String",
        "description": "Business category assigned to the referral source.",
        "business_meaning": "Categorizes the referral as Online, Offline, or a Lead source category."
    },
    {
        "column_name": "referral_at",
        "data_type": "Datetime",
        "description": "Date and time when the referral was created.",
        "business_meaning": "Shows when the referral started."
    },
    {
        "column_name": "referrer_id",
        "data_type": "String",
        "description": "Identifier of the user who made the referral.",
        "business_meaning": "Identifies the referring customer."
    },
    {
        "column_name": "referrer_name",
        "data_type": "String",
        "description": "Name of the referring user.",
        "business_meaning": "Identifies the referrer by name."
    },
    {
        "column_name": "referrer_phone_number",
        "data_type": "String",
        "description": "Phone number of the referring user.",
        "business_meaning": "Contact information associated with the referrer."
    },
    {
        "column_name": "referrer_homeclub",
        "data_type": "String",
        "description": "Home club associated with the referrer.",
        "business_meaning": "Shows the referrer's home club."
    },
    {
        "column_name": "referee_id",
        "data_type": "String",
        "description": "Identifier of the person who was referred.",
        "business_meaning": "Identifies the new customer or referred person."
    },
    {
        "column_name": "referee_name",
        "data_type": "String",
        "description": "Name of the referred person.",
        "business_meaning": "Identifies the referee by name."
    },
    {
        "column_name": "referee_phone",
        "data_type": "String",
        "description": "Phone number of the referred person.",
        "business_meaning": "Contact information associated with the referee."
    },
    {
        "column_name": "referral_status",
        "data_type": "String",
        "description": "Current status of the referral.",
        "business_meaning": "Shows whether the referral is successful, pending, or unsuccessful."
    },
    {
        "column_name": "num_reward_days",
        "data_type": "Numeric",
        "description": "Number of reward days associated with the referral.",
        "business_meaning": "Represents the reward duration."
    },
    {
        "column_name": "transaction_id",
        "data_type": "String",
        "description": "Identifier of the transaction associated with the referral.",
        "business_meaning": "Links a referral to its related transaction."
    },
    {
        "column_name": "transaction_status",
        "data_type": "String",
        "description": "Current status of the related transaction.",
        "business_meaning": "Indicates whether the transaction was paid or had another status."
    },
    {
        "column_name": "transaction_at",
        "data_type": "Datetime",
        "description": "Date and time when the transaction occurred.",
        "business_meaning": "Shows when the referral-related transaction happened."
    },
    {
        "column_name": "transaction_location",
        "data_type": "String",
        "description": "Location where the transaction occurred.",
        "business_meaning": "Shows the location associated with the transaction."
    },
    {
        "column_name": "transaction_type",
        "data_type": "String",
        "description": "Type of transaction associated with the referral.",
        "business_meaning": "Used by the business validation rules."
    },
    {
        "column_name": "updated_at",
        "data_type": "Datetime",
        "description": "Date and time when the referral record was last updated.",
        "business_meaning": "Shows the latest update time of the referral."
    },
    {
        "column_name": "reward_granted_at",
        "data_type": "Datetime",
        "description": "Date and time when the referral reward was granted.",
        "business_meaning": "Shows whether and when the reward was granted."
    },
    {
        "column_name": "is_business_logic_valid",
        "data_type": "Boolean",
        "description": "Indicates whether the referral satisfies the required business validation rules.",
        "business_meaning": "TRUE means the referral passes the business rules; FALSE means it does not."
    },
]


# ---------------------------------------------------------
# Create Excel
# ---------------------------------------------------------

df = pd.DataFrame(dictionary)

output_file = DOCS_DIR / "data_dictionary.xlsx"

with pd.ExcelWriter(
    output_file,
    engine="openpyxl"
) as writer:

    df.to_excel(
        writer,
        sheet_name="Data Dictionary",
        index=False
    )

print("=" * 60)
print("DATA DICTIONARY CREATED")
print("=" * 60)
print(f"File: {output_file}")
print(f"Columns documented: {len(df)}")