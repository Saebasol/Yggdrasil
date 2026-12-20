from yggdrasil.domain.exceptions import GalleryinfoNotFound
from yggdrasil.domain.repositories.galleryinfo import GalleryinfoRepository


class DeleteGalleryinfoUseCase:
    """Permanently remove local data. Never used to mirror an upstream deletion."""

    def __init__(self, galleryinfo_repository: GalleryinfoRepository) -> None:
        self.galleryinfo_repository = galleryinfo_repository

    async def execute(self, id: int) -> None:
        if not await self.galleryinfo_repository.is_galleryinfo_exists(id):
            raise GalleryinfoNotFound.from_id(id)
        await self.galleryinfo_repository.delete_galleryinfo(id)
