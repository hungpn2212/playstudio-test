"""
models.py

Pydantic models for fraud detection API input/output validation.
"""
from pydantic import BaseModel, Field
from typing import Literal


class FraudDetectionInput(BaseModel):
    """Input model for fraud detection prediction."""
    
    platform: Literal["Android", "iOS"] = Field(
        ...,
        description="Mobile platform"
    )
    os_version: str = Field(
        ...,
        description="Operating system version",
        examples=["13", "14", "15"]
    )
    ua_channel: Literal["Organic", "Paid"] = Field(
        ...,
        description="User acquisition channel"
    )
    country: str = Field(
        ...,
        min_length=2,
        max_length=2,
        description="ISO 3166-1 alpha-2 country code",
        examples=["US", "GB", "CA"]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "platform": "Android",
                    "os_version": "13",
                    "ua_channel": "Organic",
                    "country": "US"
                }
            ]
        }
    }


class FraudDetectionOutput(BaseModel):
    """Output model for fraud detection prediction."""
    
    is_fraud: int = Field(
        ...,
        description="Predicted fraud label (1 = fraud, 0 = legitimate)"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "is_fraud": 1
                }
            ]
        }
    }



