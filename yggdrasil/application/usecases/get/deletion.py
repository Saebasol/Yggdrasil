from yggdrasil.domain.repositories.deletion import DeletionRepository


class GetDeletedGalleryinfoIdsUseCase:
    def __init__(self, deletion_repository: DeletionRepository) -> None:
        self.deletion_repository = deletion_repository

    async def execute(self) -> list[int]:
        return await self.deletion_repository.get_deleted_galleryinfo_ids()
