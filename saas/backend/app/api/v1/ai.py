"""AI helpers: caption gen, hashtag suggest, rewrite per platform, best-time."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...deps import current_org_id
from ...services import ai as ai_svc

router = APIRouter(prefix="/ai", tags=["ai"])


class CaptionIn(BaseModel):
    topic: str
    platform: str = "twitter"
    tone: str = "friendly"
    audience: str = "tech professionals"


class RewriteIn(BaseModel):
    body: str
    platform: str


class HashtagsIn(BaseModel):
    body: str
    platform: str = "twitter"
    limit: int = 5


class BestTimeIn(BaseModel):
    account_id: int


@router.post("/caption")
def caption(payload: CaptionIn, _: int = Depends(current_org_id)):
    return {"text": ai_svc.generate_caption(**payload.model_dump())}


@router.post("/rewrite")
def rewrite(payload: RewriteIn, _: int = Depends(current_org_id)):
    return {"text": ai_svc.rewrite_for_platform(payload.body, payload.platform)}


@router.post("/hashtags")
def hashtags(payload: HashtagsIn, _: int = Depends(current_org_id)):
    return {"tags": ai_svc.suggest_hashtags(payload.body, payload.platform, payload.limit)}


@router.post("/best-time")
def best_time(payload: BestTimeIn, org_id: int = Depends(current_org_id)):
    return {"slots": ai_svc.best_time(org_id, payload.account_id)}
