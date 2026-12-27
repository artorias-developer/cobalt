#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    Login,
    HashedPassword,
    Salt
)
from domain.entities import (
    UserEntity,
    UserCreateEntity,
    UserUpdateEntity
)
from infrastructure.contracts.databases.mappers import (
    AbstractUsersRepositoryMapper,
    AbstractRolesRepositoryMapper,
    AbstractSettingsRepositoryMapper
)
from infrastructure.databases.postgres.models import UserModel


class UsersRepositoryMapper(AbstractUsersRepositoryMapper):
    """
    Converts the users between database models and entities.
    """
    roles_mapper: AbstractRolesRepositoryMapper
    settings_mapper: AbstractSettingsRepositoryMapper

    def __init__(
        self,
        roles_mapper: AbstractRolesRepositoryMapper,
        settings_mapper: AbstractSettingsRepositoryMapper
    ):
        self.roles_mapper = roles_mapper
        self.settings_mapper = settings_mapper

    def model_to_entity(
        self,
        model: UserModel
    ) -> UserEntity:
        """
        Converts :class:`UserModel` to :class:`UserEntity`.

        Parameters:
        - model: :class:`UserModel`.

        Returns:
        - UserEntity: :class:`UserEntity` with the same data.
        """
        return UserEntity(
            id=model.id,
            login=Login(model.login),
            hashed_password=HashedPassword(model.hashed_password),
            salt=Salt(model.salt),
            sessions_version=model.sessions_version,
            role=self.roles_mapper.model_to_entity(
                model=model.role
            ),
            settings=self.settings_mapper.model_to_entity(
                model=model.settings
            ),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[UserModel]
    ) -> List[UserEntity]:
        """
        Converts every :class:`UserModel` to :class:`UserEntity`.

        Parameters:
        - models: :class:`UserModel` objects.

        Returns:
        - List: :class:`UserEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        entity: UserCreateEntity
    ) -> UserModel:
        """
        Converts :class:`UserCreateEntity` to :class:`UserModel`.

        Parameters:
        - entity: :class:`UserCreateEntity` with the values of the new user.

        Returns:
        - UserModel: :class:`UserModel` with the same data.
        """
        return UserModel(
            login=entity.login.value,
            hashed_password=entity.hashed_password.value,
            salt=entity.salt.value,
            sessions_version=entity.sessions_version,
            role_id=entity.role_id
        )

    def update_entity_to_model(
        self,
        model: UserModel,
        entity: UserUpdateEntity
    ) -> UserModel:
        """
        Writes the changed values of :class:`UserUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`UserModel`.
        - entity: :class:`UserUpdateEntity` with the changed values.

        Returns:
        - UserModel: The same row with the new values.
        """
        if entity.login is not None:
            model.login = entity.login.value

        if entity.hashed_password is not None:
            model.hashed_password = entity.hashed_password.value

        if entity.salt is not None:
            model.salt = entity.salt.value

        if entity.sessions_version is not None:
            model.sessions_version = entity.sessions_version

        if entity.role_id is not None:
            model.role_id = entity.role_id

        return model