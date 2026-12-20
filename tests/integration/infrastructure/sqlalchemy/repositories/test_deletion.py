import pytest

from tests.unit.domain.entities.conftest import sample_galleryinfo as sample_galleryinfo
from yggdrasil.application.usecases.delete.deletion import RestoreGalleryinfoUseCase
from yggdrasil.application.usecases.get.deletion import GetDeletedGalleryinfoIdsUseCase
from yggdrasil.domain.entities.galleryinfo import Galleryinfo
from yggdrasil.infrastructure.sqlalchemy.repositories.deletion import (
    SADeletionRepository,
)
from yggdrasil.infrastructure.sqlalchemy.repositories.galleryinfo import (
    SAGalleryinfoRepository,
)


@pytest.mark.asyncio
async def test_add_and_remove_galleryinfo_deletion(
    sample_galleryinfo: Galleryinfo,
    galleryinfo_repository: SAGalleryinfoRepository,
    deletion_repository: SADeletionRepository,
):
    await galleryinfo_repository.add_galleryinfo(sample_galleryinfo)

    await deletion_repository.mark_galleryinfo_deleted(sample_galleryinfo.id)
    await deletion_repository.mark_galleryinfo_deleted(sample_galleryinfo.id)

    assert await deletion_repository.is_galleryinfo_deleted(sample_galleryinfo.id)
    assert await GetDeletedGalleryinfoIdsUseCase(deletion_repository).execute() == [
        sample_galleryinfo.id
    ]

    await RestoreGalleryinfoUseCase(deletion_repository).execute(sample_galleryinfo.id)

    assert not await deletion_repository.is_galleryinfo_deleted(sample_galleryinfo.id)
    restored = await galleryinfo_repository.get_galleryinfo_without_deleted(
        sample_galleryinfo.id
    )
    assert restored == sample_galleryinfo
