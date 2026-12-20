from json import loads
from struct import unpack
from typing import Any, cast

from aiohttp import ClientError

from yggdrasil.domain.entities.galleryinfo import Galleryinfo
from yggdrasil.domain.entities.raw_galleryinfo import RawGalleryinfo
from yggdrasil.domain.exceptions import SourceUnavailable
from yggdrasil.domain.repositories.galleryinfo import GalleryinfoRepository
from yggdrasil.infrastructure.hitomila import HitomiLa


class HitomiLaGalleryinfoRepository(GalleryinfoRepository):
    def __init__(self, hitomi_la: HitomiLa) -> None:
        self.hitomi_la = hitomi_la

    async def get_galleryinfo(self, id: int) -> Galleryinfo | None:
        request_url = self.hitomi_la.ltn_url.with_path(f"galleries/{id}.js")
        try:
            async with self.hitomi_la.session.get(
                request_url, allow_redirects=False
            ) as response:
                if response.status in (404, 410):
                    return None
                if response.status != 200:
                    raise SourceUnavailable(
                        f"Gallery request returned HTTP {response.status}."
                    )
                data = loads((await response.text()).removeprefix("var galleryinfo = "))
                if not isinstance(data, dict):
                    raise SourceUnavailable("Invalid gallery response.")
                return RawGalleryinfo.from_dict(
                    cast(dict[str, Any], data)
                ).to_galleryinfo()
        except (ClientError, TimeoutError, ValueError, TypeError, KeyError) as exc:
            raise SourceUnavailable(f"Unable to read gallery {id}.") from exc

    async def get_galleryinfo_without_deleted(self, id: int) -> Galleryinfo | None:
        return await self.get_galleryinfo(id)

    async def __fetch_galleryinfo(self, headers: dict[str, str]) -> list[int]:
        index: list[int] = []
        statuses = (200, 206) if "Range" in headers else (200,)
        for request_url in self.hitomi_la.index_url:
            try:
                async with self.hitomi_la.session.get(
                    request_url, headers=headers, allow_redirects=False
                ) as response:
                    if response.status not in statuses:
                        raise SourceUnavailable(
                            f"Index request returned HTTP {response.status}."
                        )
                    if response.content_type in ("text/html", "application/json"):
                        raise SourceUnavailable("Invalid gallery index.")
                    body = await response.read()
            except (ClientError, TimeoutError) as exc:
                raise SourceUnavailable("Unable to read gallery index.") from exc
            if not body or len(body) % 4:
                raise SourceUnavailable("Invalid gallery index.")
            index.extend(unpack(f">{len(body) // 4}i", body))
        if not index or min(index) <= 0:
            raise SourceUnavailable("Invalid gallery index.")
        return index

    async def get_galleryinfo_ids(self, page: int = 1, item: int = 25) -> list[int]:
        byte_start = (page - 1) * item * 4
        byte_end = byte_start + item * 4 - 1
        headers = {
            **self.hitomi_la.headers,
            "Range": f"bytes={byte_start}-{byte_end}",
        }
        return await self.__fetch_galleryinfo(headers=headers)

    async def get_all_galleryinfo_ids(self) -> list[int]:
        return await self.__fetch_galleryinfo(headers=self.hitomi_la.headers)

    async def get_all_galleryinfo_ids_without_deleted(self) -> list[int]:
        return await self.get_all_galleryinfo_ids()

    async def add_galleryinfo(self, galleryinfo: Galleryinfo) -> int:
        raise NotImplementedError

    async def update_galleryinfo(
        self, current: Galleryinfo, updated: Galleryinfo
    ) -> None:
        raise NotImplementedError

    async def is_galleryinfo_exists(self, id: int) -> bool:
        return await self.get_galleryinfo(id) is not None

    async def delete_galleryinfo(self, id: int) -> None:
        raise NotImplementedError
