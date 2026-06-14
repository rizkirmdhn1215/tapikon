from fastapi import APIRouter, HTTPException, Request

from app.domain.schemas import EndpointConfigResponse, EndpointConfigUpdate
from app.repositories.system_log_repository import EndpointConfigRepository

router = APIRouter()


@router.get("", response_model=EndpointConfigResponse)
async def get_endpoint_config(request: Request):
    repo = EndpointConfigRepository(request.app.state.db)
    config = await repo.get_active()
    if not config:
        raise HTTPException(status_code=404, detail="No endpoint config found")

    return EndpointConfigResponse(
        id=config.id,
        name=config.name,
        endpoint_ph_min=config.endpointPhMin,
        endpoint_ph_max=config.endpointPhMax,
        approaching_ph_min=config.approachingPhMin,
        approaching_ph_max=config.approachingPhMax,
        over_titrated_ph=config.overTitratedPh,
        under_titrated_ph=config.underTitratedPh,
        is_active=config.isActive,
    )


@router.put("", response_model=EndpointConfigResponse)
async def update_endpoint_config(request: Request, body: EndpointConfigUpdate):
    repo = EndpointConfigRepository(request.app.state.db)
    config = await repo.get_active()
    if not config:
        raise HTTPException(status_code=404, detail="No endpoint config found")

    updated = await repo.update(config.id, {
        "endpointPhMin": body.endpoint_ph_min,
        "endpointPhMax": body.endpoint_ph_max,
        "approachingPhMin": body.approaching_ph_min,
        "approachingPhMax": body.approaching_ph_max,
        "overTitratedPh": body.over_titrated_ph,
        "underTitratedPh": body.under_titrated_ph,
    })

    return EndpointConfigResponse(
        id=updated.id,
        name=updated.name,
        endpoint_ph_min=updated.endpointPhMin,
        endpoint_ph_max=updated.endpointPhMax,
        approaching_ph_min=updated.approachingPhMin,
        approaching_ph_max=updated.approachingPhMax,
        over_titrated_ph=updated.overTitratedPh,
        under_titrated_ph=updated.underTitratedPh,
        is_active=updated.isActive,
    )
