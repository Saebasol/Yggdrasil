from yggdrasil.domain.entities.info import Info
from yggdrasil.domain.repositories.info import InfoRepository


class UpdateInfoUseCase:
    def __init__(self, info_repository: InfoRepository) -> None:
        self.info_repository = info_repository

    async def execute(self, info: Info) -> None:
        await self.info_repository.update_info(info)
