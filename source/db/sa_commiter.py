from sqlalchemy.ext.asyncio import AsyncSession


class SACommiter:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self) -> None:
        await self.session.commit()

    async def begin(self) -> None:
        await self.session.begin()

    async def rollback(self) -> None:
        await self.session.rollback()
