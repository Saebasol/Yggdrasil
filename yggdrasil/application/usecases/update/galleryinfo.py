from yggdrasil.domain.entities.galleryinfo import Galleryinfo
from yggdrasil.domain.repositories.galleryinfo import GalleryinfoRepository


class UpdateGalleryinfoUseCase:
    def __init__(self, galleryinfo_repository: GalleryinfoRepository) -> None:
        self.galleryinfo_repository = galleryinfo_repository

    async def execute(self, current: Galleryinfo, updated: Galleryinfo) -> None:
        await self.galleryinfo_repository.update_galleryinfo(current, updated)
