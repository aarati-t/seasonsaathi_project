import boto3
from botocore.exceptions import ClientError

REGION = "eu-north-1"
TABLE_NAME = "SeasonSaathiDecisionLog"

def create_table():
    ddb = boto3.resource("dynamodb", region_name=REGION)

    # Check if already exists
    try:
        existing = ddb.Table(TABLE_NAME)
        existing.load()
        print(f"✅ Table '{TABLE_NAME}' already exists — nothing to do.")
        return
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            print(f"❌ Unexpected error checking table: {e}")
            raise

    # Create table
    print(f"Creating table '{TABLE_NAME}' in {REGION}...")
    try:
        table = ddb.create_table(
            TableName=TABLE_NAME,
            KeySchema=[
                {"AttributeName": "village_crop", "KeyType": "HASH"},
                {"AttributeName": "timestamp",    "KeyType": "RANGE"},
            ],
            AttributeDefinitions=[
                {"AttributeName": "village_crop", "AttributeType": "S"},
                {"AttributeName": "timestamp",    "AttributeType": "S"},
            ],
            BillingMode="PAY_PER_REQUEST",
        )

        print("Waiting for table to become active...")
        table.wait_until_exists()
        print(f"✅ Table '{TABLE_NAME}' created successfully!")
        print(f"   Region:  {REGION}")
        print(f"   Status:  {table.table_status}")

    except ClientError as e:
        print(f"❌ Failed to create table: {e.response['Error']['Message']}")
        raise


def insert_test_row():
    """Insert one test row to confirm write access."""
    import time
    from decimal import Decimal

    ddb = boto3.resource("dynamodb", region_name=REGION)
    table = ddb.Table(TABLE_NAME)

    try:
        table.put_item(Item={
            "village_crop":       "Dahanu Cluster#soybean",
            "timestamp":          str(time.time()),
            "farmer_id":          "demo-farmer-001",
            "signal":             "WAIT",
            "risk_score":         Decimal("58"),
            "confidence":         "High",
            "explanation_source": "bedrock",
            "soil_source":        "history",
        })
        print("✅ Test row inserted — table is writable!")
    except ClientError as e:
        print(f"❌ Test insert failed: {e.response['Error']['Message']}")


if __name__ == "__main__":
    create_table()
    insert_test_row()
    print("\nDone. Check AWS Console → DynamoDB → SeasonSaathiDecisionLog")
