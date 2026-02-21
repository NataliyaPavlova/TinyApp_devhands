from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models import TestTable

router = APIRouter(tags=["db"])


@router.get("/db")
async def get_latest_db_value(session: AsyncSession = Depends(get_session)):
    stmt = (
        select(TestTable)
        .order_by(TestTable.created_at.desc())
        .limit(1)
    )
    result = await session.execute(stmt)
    row = result.scalar_one_or_none()

    value = row.value if row else None
    return {"db_value": value}
