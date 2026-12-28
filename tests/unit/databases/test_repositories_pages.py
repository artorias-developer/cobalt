#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Page queries of the repositories: every sort field offered by the API is a column of the model, the search text is
matched literally.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.dialects import postgresql

from domain.enums import (
    AttributeSortFieldEnum,
    GameSortFieldEnum,
    RoleSortFieldEnum,
    ServerSortFieldEnum,
    UserSortFieldEnum
)
from domain.entities import (
    AttributesGetPageEntity,
    GamesGetPageEntity,
    RolesGetPageEntity,
    ServersGetPageEntity,
    UsersGetPageEntity
)
from domain.value_objects import PageNumber, Search
from infrastructure.databases.postgres.models import (
    AttributeModel,
    GameModel,
    RoleModel,
    ServerModel,
    UserModel
)
from infrastructure.databases.postgres.repositories import (
    AttributesRepository,
    GamesRepository,
    RolesRepository,
    ServersRepository,
    UsersRepository
)


@pytest.mark.parametrize(
    ("sort_fields", "model"),
    [
        (AttributeSortFieldEnum, AttributeModel),
        (GameSortFieldEnum, GameModel),
        (RoleSortFieldEnum, RoleModel),
        (ServerSortFieldEnum, ServerModel),
        (UserSortFieldEnum, UserModel)
    ]
)
def test_sort_fields_are_model_columns(sort_fields, model):
    assert {field.value for field in sort_fields} <= set(model.__table__.columns.keys())


@pytest.mark.parametrize(
    ("repository_class", "entity_class", "arguments"),
    [
        (AttributesRepository, AttributesGetPageEntity, {"server_id": 1}),
        (GamesRepository, GamesGetPageEntity, {}),
        (RolesRepository, RolesGetPageEntity, {}),
        (ServersRepository, ServersGetPageEntity, {}),
        (UsersRepository, UsersGetPageEntity, {})
    ]
)
async def test_search_wildcards_are_escaped(repository_class, entity_class, arguments):
    repository = repository_class(MagicMock(), MagicMock(), MagicMock())
    repository.paginate = AsyncMock(return_value=([], 0, 1, 1))

    await repository.get_page(
        entity=entity_class(page=PageNumber(1), search=Search("a_b%")),
        session=MagicMock(),
        **arguments
    )

    query = repository.paginate.await_args.kwargs["stmt"].compile(dialect=postgresql.dialect())
    patterns = [value for value in query.params.values() if isinstance(value, str)]

    assert patterns and set(patterns) == {"a/_b/%"}
    assert query.string.count("ESCAPE '/'") == len(patterns)


@pytest.mark.parametrize(
    ("repository_class", "entity_class", "sort_field", "arguments"),
    [
        (AttributesRepository, AttributesGetPageEntity, next(iter(AttributeSortFieldEnum)), {"server_id": 1}),
        (GamesRepository, GamesGetPageEntity, next(iter(GameSortFieldEnum)), {}),
        (RolesRepository, RolesGetPageEntity, next(iter(RoleSortFieldEnum)), {}),
        (ServersRepository, ServersGetPageEntity, next(iter(ServerSortFieldEnum)), {}),
        (UsersRepository, UsersGetPageEntity, next(iter(UserSortFieldEnum)), {})
    ]
)
async def test_equal_rows_are_ordered_by_id(repository_class, entity_class, sort_field, arguments):
    # Without the second key rows with equal values may be repeated on one page and missing on another.
    repository = repository_class(MagicMock(), MagicMock(), MagicMock())
    repository.paginate = AsyncMock(return_value=([], 0, 1, 1))

    await repository.get_page(
        entity=entity_class(page=PageNumber(1), sort_field=sort_field),
        session=MagicMock(),
        **arguments
    )

    order = [str(clause) for clause in repository.paginate.await_args.kwargs["stmt"]._order_by_clauses]

    assert len(order) == 2
    assert order[-1].endswith(".id ASC")
