from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token lifetime in seconds")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer",
                    "expires_in": 3600,
                }
            ]
        }
    }


class NLPRequest(BaseModel):
    query: str = Field(..., description="Natural language question about the data")

    model_config = {
        "json_schema_extra": {
            "examples": [{"query": "What are the top 5 brands by revenue?"}]
        }
    }


class NLPResponse(BaseModel):
    answer: str = Field(..., description="Natural language answer")
    sql_query: str | None = Field(None, description="Generated SQL query executed")
    raw_data: list[dict] = Field(default_factory=list, description="Query result rows")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "answer": "The top 5 brands by revenue are AA, 3M, CASABLANCA...",
                    "sql_query": "SELECT brand, SUM(product_revenue) as total FROM product_events GROUP BY brand ORDER BY total DESC LIMIT 5",
                    "raw_data": [{"brand": "AA", "total": 250025.19}],
                }
            ]
        }
    }


class HealthResponse(BaseModel):
    status: str = Field(..., description="Service health status")

    model_config = {
        "json_schema_extra": {"examples": [{"status": "ok"}]}
    }


class ErrorDetail(BaseModel):
    detail: str = Field(..., description="Error message")

    model_config = {
        "json_schema_extra": {"examples": [{"detail": "Invalid client credentials"}]}
    }
