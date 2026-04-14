from pydantic import BaseModel


class ConfigItem(BaseModel):
    key: str
    value: str | None
    description: str | None


class ConfigUpdate(BaseModel):
    configs: list[ConfigItem]


class ConfigResponse(BaseModel):
    id: int
    key: str
    value: str | None
    description: str | None

    model_config = {"from_attributes": True}