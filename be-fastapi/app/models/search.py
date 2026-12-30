from typing import List

from pydantic import BaseModel, ConfigDict

from app.models.asset import Asset


class ProviderError(BaseModel):
    provider: str
    message: str


class SearchResponse(BaseModel):
    # Fields with defaults are always sent, so mark them required in the schema.
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    query: str
    results: List[Asset]
    provider_errors: List[ProviderError] = []
