from unittest.mock import AsyncMock, Mock, call

import pytest

from yggdrasil.infrastructure.mongodb import MongoDB
from yggdrasil.infrastructure.mongodb.repositories.info import MongoDBInfoRepository


@pytest.mark.asyncio
@pytest.mark.parametrize("count", [0, 42])
async def test_count_info_uses_exact_indexed_count(count: int):
    mongodb = Mock(spec=MongoDB)
    mongodb.collection = Mock()
    mongodb.collection.count_documents = AsyncMock(return_value=count)
    repository = MongoDBInfoRepository(mongodb)

    result = await repository.count_info()

    assert result == count
    mongodb.collection.count_documents.assert_awaited_once_with({}, hint="_id_")
    assert mongodb.collection.mock_calls == [call.count_documents({}, hint="_id_")]
