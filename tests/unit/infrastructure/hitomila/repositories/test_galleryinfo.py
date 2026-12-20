from struct import pack
from unittest.mock import AsyncMock, MagicMock

import pytest
from aiohttp import ClientConnectionError

from yggdrasil.domain.exceptions import SourceUnavailable
from yggdrasil.infrastructure.hitomila import HitomiLa
from yggdrasil.infrastructure.hitomila.repositories.galleryinfo import (
    HitomiLaGalleryinfoRepository,
)


@pytest.fixture()
def response():
    result = MagicMock()
    result.status = 200
    result.content_type = "application/x-nozomi"
    return result


@pytest.fixture()
def repository(response):
    session = MagicMock()
    session.get.return_value.__aenter__.return_value = response
    return HitomiLaGalleryinfoRepository(HitomiLa(session, ["index-korean.nozomi"]))


@pytest.mark.asyncio
async def test_gallery_not_found(repository, response):
    response.status = 404
    assert await repository.get_galleryinfo(1) is None


@pytest.mark.asyncio
async def test_gallery_gone(repository, response):
    response.status = 410
    assert await repository.get_galleryinfo(1) is None


@pytest.mark.asyncio
async def test_rate_limited_gallery(repository, response):
    response.status = 429
    with pytest.raises(SourceUnavailable):
        await repository.get_galleryinfo(1)


@pytest.mark.asyncio
async def test_gallery_server_error(repository, response):
    response.status = 500
    with pytest.raises(SourceUnavailable):
        await repository.get_galleryinfo(1)


@pytest.mark.asyncio
async def test_gallery_connection_error(repository, response):
    response.text = AsyncMock(side_effect=ClientConnectionError())
    with pytest.raises(SourceUnavailable):
        await repository.get_galleryinfo(1)


@pytest.mark.asyncio
async def test_gallery_timeout(repository, response):
    response.text = AsyncMock(side_effect=TimeoutError())
    with pytest.raises(SourceUnavailable):
        await repository.get_galleryinfo(1)


@pytest.mark.asyncio
async def test_invalid_gallery_response(repository, response):
    response.text = AsyncMock(return_value="<html>Unavailable</html>")
    with pytest.raises(SourceUnavailable):
        await repository.get_galleryinfo(1)


@pytest.mark.asyncio
async def test_missing_index_is_unavailable(repository, response):
    response.status = 404
    with pytest.raises(SourceUnavailable):
        await repository.get_all_galleryinfo_ids()


@pytest.mark.asyncio
async def test_empty_index_is_unavailable(repository, response):
    response.read = AsyncMock(return_value=b"")
    with pytest.raises(SourceUnavailable):
        await repository.get_all_galleryinfo_ids()


@pytest.mark.asyncio
async def test_partial_index_is_not_a_complete_snapshot(repository, response):
    response.status = 206
    response.read = AsyncMock(return_value=pack(">i", 1))
    with pytest.raises(SourceUnavailable):
        await repository.get_all_galleryinfo_ids()
    assert await repository.get_galleryinfo_ids(page=1, item=1) == [1]


@pytest.mark.asyncio
async def test_one_failed_index_invalidates_the_snapshot(repository, response):
    repository.hitomi_la.index_files.append("index-english.nozomi")
    response.read = AsyncMock(side_effect=[pack(">i", 1), b"bad"])
    with pytest.raises(SourceUnavailable):
        await repository.get_all_galleryinfo_ids()
