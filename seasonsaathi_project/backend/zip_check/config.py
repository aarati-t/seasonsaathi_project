from pydantic import BaseModel
import os


class Settings(BaseModel):
    aws_region: str = os.getenv('AWS_REGION', 'eu-north-1')
    bedrock_model_id: str = os.getenv('BEDROCK_MODEL_ID', 'amazon.nova-lite-v1:0')
    use_bedrock: bool = os.getenv('USE_BEDROCK', 'false').lower() == 'true'
    use_dynamodb: bool = os.getenv('USE_DYNAMODB', 'false').lower() == 'true'
    farm_table: str = os.getenv('FARM_TABLE', 'SeasonSaathiFarmProfiles')
    weather_table: str = os.getenv('WEATHER_TABLE', 'SeasonSaathiWeatherMock')
    fallback_table: str = os.getenv('FALLBACK_TABLE', 'SeasonSaathiFallbackRules')
    request_table: str = os.getenv('REQUEST_TABLE', 'SeasonSaathiRequestTracker')
    cloudwatch_namespace: str = os.getenv('CLOUDWATCH_NAMESPACE', 'SeasonSaathi')
    farmer_history_table: str = os.getenv('FARMER_HISTORY_TABLE', 'farmer_history')

settings = Settings()
