# run_tables.py — paste in VS Code, run with python run_tables.py
import boto3

db = boto3.client("dynamodb", region_name="eu-north-1")

tables = [
    {
        "TableName": "SeasonSaathiFarmProfiles",
        "AttributeDefinitions": [
            {"AttributeName": "farm_id", "AttributeType": "S"},
            {"AttributeName": "village", "AttributeType": "S"}
        ],
        "KeySchema": [{"AttributeName": "farm_id", "KeyType": "HASH"}],
        "GlobalSecondaryIndexes": [{
            "IndexName": "village-index",
            "KeySchema": [{"AttributeName": "village", "KeyType": "HASH"}],
            "Projection": {"ProjectionType": "ALL"}
        }],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "SeasonSaathiWeatherMock",
        "AttributeDefinitions": [
            {"AttributeName": "village", "AttributeType": "S"},
            {"AttributeName": "week_key", "AttributeType": "S"}
        ],
        "KeySchema": [
            {"AttributeName": "village", "KeyType": "HASH"},
            {"AttributeName": "week_key", "KeyType": "RANGE"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "SeasonSaathiFallbackRules",
        "AttributeDefinitions": [
            {"AttributeName": "rule_id", "AttributeType": "S"}
        ],
        "KeySchema": [{"AttributeName": "rule_id", "KeyType": "HASH"}],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "SeasonSaathiRequestTracker",
        "AttributeDefinitions": [
            {"AttributeName": "request_id", "AttributeType": "S"}
        ],
        "KeySchema": [{"AttributeName": "request_id", "KeyType": "HASH"}],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "farmer_history",
        "AttributeDefinitions": [
            {"AttributeName": "farmer_id", "AttributeType": "S"}
        ],
        "KeySchema": [{"AttributeName": "farmer_id", "KeyType": "HASH"}],
        "BillingMode": "PAY_PER_REQUEST"
    },
]

for t in tables:
    try:
        db.create_table(**t)
        print(f"✅ Created: {t['TableName']}")
    except db.exceptions.ResourceInUseException:
        print(f"⚠️  Already exists: {t['TableName']}")
    except Exception as e:
        print(f"❌ Failed {t['TableName']}: {e}")

print("\nDone. Verify:")
print("aws dynamodb list-tables --region eu-north-1")