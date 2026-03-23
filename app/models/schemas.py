from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default_thread"

class ChatResponse(BaseModel):
    status: str

class WorksheetRequest(BaseModel):
    brandIds: list[str] = Field(default_factory=list)
    customerIds: list[str] = Field(default_factory=list)
    language: str = "Vietnamese"
    workspaceId: str = ""

class BrandIdentityRequest(BaseModel):
    worksheetId: str = Field(..., min_length=1)
    language: str = "Vietnamese"
    workspaceId: str = ""

class CustomerProfileRequest(BaseModel):
    brandIdentityId: str = Field(..., min_length=1)
    language: str = "Vietnamese"
    workspaceId: str = ""


class MarketingStrategyRequest(BaseModel):
    worksheetId: str = Field(..., min_length=1)
    campaignType: str = Field(default="awareness")
    productId: str = Field(default="")
    goal: str = ""
    language: str = "Vietnamese"
    workspaceId: str = ""


class MasterContentGenerationRequest(BaseModel):
    campaignId: str = Field(..., min_length=1, description="ID of the marketing campaign")
    languagePreference: str = "Vietnamese"
    workspaceId: str = Field(..., min_length=1, description="Workspace ID for context isolation")


class PlatformVariantGenerationRequest(BaseModel):
    platforms: list[str] = Field(..., min_length=1, description="List of platform codes (e.g., 'facebook', 'instagram', 'linkedin', 'twitter', 'tiktok', 'youtube', 'blog', 'email')")
    languagePreference: str = "Vietnamese"
    workspaceId: str = Field(..., min_length=1, description="Workspace ID for context isolation")


class BatchGenerationRequest(BaseModel):
    campaignId: str = Field(..., min_length=1, description="ID of the marketing campaign")
    language: str = "Vietnamese"
    platforms: list[str] = Field(..., min_length=1, description="List of platform codes (e.g., 'facebook', 'instagram', 'linkedin', 'twitter', 'tiktok', 'youtube', 'blog', 'email')")
    numMasters: int = Field(1, ge=1, le=10, description="Number of master posts to generate")
    workspaceId: str = Field(..., min_length=1, description="Workspace ID for context isolation")


class ContentBriefsGenerationRequest(BaseModel):
    campaignId: str = Field(..., min_length=1, description="ID of the marketing campaign")
    workspaceId: str = Field(..., min_length=1, description="Workspace ID for context isolation")
    language: str = "Vietnamese"
    anglesPerStage: int = Field(6, ge=1, le=10, description="Number of angles to generate per funnel stage")
