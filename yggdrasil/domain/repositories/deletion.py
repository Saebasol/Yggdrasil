from abc import ABC, abstractmethod


class DeletionRepository(ABC):
    @abstractmethod
    async def get_deleted_galleryinfo_ids(self) -> list[int]:
        raise NotImplementedError

    @abstractmethod
    async def is_galleryinfo_deleted(self, galleryinfo_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def mark_galleryinfo_deleted(self, galleryinfo_id: int) -> None:
        """Record a confirmed deletion at the source without removing local data."""
        raise NotImplementedError

    @abstractmethod
    async def unmark_galleryinfo_deleted(self, galleryinfo_id: int) -> None:
        raise NotImplementedError
