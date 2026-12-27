#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import (
    UserDto,
    UsersGetPageDto,
    UsersPageDto,
    UserCreateDto,
    UserUpdateDto
)
from presentation.contracts.http.mappers import (
    AbstractUsersRouterMapper,
    AbstractRolesRouterMapper,
    AbstractSettingsRouterMapper
)
from presentation.http.fastapi.v1.schemas import (
    UserSchema,
    UserMeSchema,
    UsersGetPageSchema,
    UsersPageSchema,
    UserCreateSchema,
    UserUpdateSchema
)


class UsersRouterMapper(AbstractUsersRouterMapper):
    """
    Converts the users between DTOs and schemas of the API.
    """
    roles_mapper: AbstractRolesRouterMapper
    settings_mapper: AbstractSettingsRouterMapper

    def __init__(
        self,
        roles_mapper: AbstractRolesRouterMapper,
        settings_mapper: AbstractSettingsRouterMapper
    ):
        self.roles_mapper = roles_mapper
        self.settings_mapper = settings_mapper

    def dto_to_schema(
        self,
        dto: UserDto
    ) -> UserSchema:
        """
        Converts :class:`UserDto` to :class:`UserSchema`.

        Parameters:
        - dto: :class:`UserDto`.

        Returns:
        - UserSchema: :class:`UserSchema` with the same data.
        """
        return UserSchema(
            id=dto.id,
            login=dto.login,
            role=self.roles_mapper.dto_to_schema(
                dto=dto.role
            ),
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[UserDto]
    ) -> List[UserSchema]:
        """
        Converts every :class:`UserDto` to :class:`UserSchema`.

        Parameters:
        - dtos: :class:`UserDto` objects.

        Returns:
        - List: :class:`UserSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def page_dto_to_schema(
        self,
        dto: UsersPageDto
    ) -> UsersPageSchema:
        """
        Converts :class:`UsersPageDto` to :class:`UsersPageSchema`.

        Parameters:
        - dto: :class:`UsersPageDto`.

        Returns:
        - UsersPageSchema: :class:`UsersPageSchema` with the same data.
        """
        return UsersPageSchema(
            users=self.dtos_to_schemas(
                dtos=dto.users
            ),
            total=dto.total,
            page=dto.page,
            pages=dto.pages
        )

    def get_page_schema_to_dto(
        self,
        schema: UsersGetPageSchema
    ) -> UsersGetPageDto:
        """
        Converts :class:`UsersGetPageSchema` to :class:`UsersGetPageDto`.

        Parameters:
        - schema: :class:`UsersGetPageSchema` with the page, search and sorting.

        Returns:
        - UsersGetPageDto: :class:`UsersGetPageDto` with the same data.
        """
        return UsersGetPageDto(
            page=schema.page,
            search=schema.search,
            sort_field=schema.sort_field,
            sort_direction=schema.sort_direction,
            limit=schema.limit
        )

    def dto_to_me_schema(
        self,
        dto: UserDto
    ) -> UserMeSchema:
        """
        Converts :class:`UserDto` to :class:`UserMeSchema`.

        Parameters:
        - dto: :class:`UserDto`.

        Returns:
        - UserMeSchema: :class:`UserMeSchema` with the same data.
        """
        return UserMeSchema(
            id=dto.id,
            login=dto.login,
            role=self.roles_mapper.dto_to_schema(
                dto=dto.role
            ),
            settings=self.settings_mapper.dto_to_schema(
                dto=dto.settings
            ),
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def create_schema_to_dto(
        self,
        schema: UserCreateSchema
    ) -> UserCreateDto:
        """
        Converts :class:`UserCreateSchema` to :class:`UserCreateDto`.

        Parameters:
        - schema: :class:`UserCreateSchema` with the values of the new user.

        Returns:
        - UserCreateDto: :class:`UserCreateDto` with the same data.
        """
        return UserCreateDto(
            login=schema.login,
            password=schema.password,
            role_id=schema.role_id
        )

    def update_schema_to_dto(
        self,
        schema: UserUpdateSchema
    ) -> UserUpdateDto:
        """
        Converts :class:`UserUpdateSchema` to :class:`UserUpdateDto`.

        Parameters:
        - schema: :class:`UserUpdateSchema` with the changed values.

        Returns:
        - UserUpdateDto: :class:`UserUpdateDto` with the same data.
        """
        return UserUpdateDto(
            login=schema.login,
            password=schema.password,
            role_id=schema.role_id
        )
