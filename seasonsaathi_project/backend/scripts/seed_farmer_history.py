import boto3
from decimal import Decimal

ddb = boto3.resource("dynamodb", region_name="eu-north-1")
table = ddb.Table("farmer_history")

items = [
    {
        "farmer_id": "demo-farmer-001",
        "soil": "clay",
        "crop": "soybean",
        "irrigation": "rain-fed",
        "machinery": "manual-cultivator",
        "village": "Dahanu Cluster",
        "farm_size_acres": Decimal("2")
    },
    {
        "farmer_id": "demo-farmer-002",
        "soil": "low_potassium",
        "crop": "cotton",
        "irrigation": "borewell",
        "machinery": "tractor",
        "village": "Wardha Cluster",
        "farm_size_acres": Decimal("3")
    },
    {
        "farmer_id": "demo-farmer-003",
        "soil": "sandy",
        "crop": "groundnut",
        "irrigation": "low",
        "machinery": "rotavator",
        "village": "Beed Cluster",
        "farm_size_acres": Decimal("1.5")
    }
]

for item in items:
    table.put_item(Item=item)

print("Seed data inserted into farmer_history")