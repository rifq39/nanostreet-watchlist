from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PageInfo(BaseModel):
    # Fields with defaults are always sent, so mark them required in the schema.
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    total: int = Field(default=0, description="Number of results across all pages")
    next_offset: Optional[int] = Field(
        default=None, description="Offset of the next page, or null on the last page"
    )
