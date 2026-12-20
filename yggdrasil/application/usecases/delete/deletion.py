from yggdrasil.domain.repositories.deletion import DeletionRepository


class RestoreGalleryinfoUseCase:
    def __init__(self, deletion_repository: DeletionRepository) -> None:
        self.deletion_repository = deletion_repository

    async def execute(self, galleryinfo_id: int) -> None:
        await self.deletion_repository.unmark_galleryinfo_deleted(galleryinfo_id)
