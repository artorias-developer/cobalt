#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional

from domain.exceptions import (
    NotFoundError,
    AuthenticationError,
    UnexpectedError
)
from domain.enums import PermissionEnum
from application.dtos import (
    RoleDto,
    RolesGetPageDto,
    RoleCreateDto,
    RoleUpdateDto,
    UsersGetPageDto,
    UserCreateDto,
    UserUpdateDto
)
from application.contracts.services import (
    AbstractUsersService,
    AbstractRolesService
)
from application.contracts.loggers import AbstractLogger


async def _has_admin_user(
    users_service: AbstractUsersService,
    required_permissions: set
) -> bool:
    """
    Checks if any user with the required permissions exists.

    Parameters:
    - users_service: :class:`AbstractUsersService`.
    - required_permissions: Set of required permissions.

    Returns:
    - bool: True if such a user exists, False otherwise.

    Raises:
    - ValidationError: If a value is not valid.
    """
    current_page = 1
    total_pages = 1

    while current_page <= total_pages:
        users_page_dto = UsersGetPageDto(
            page=current_page,
            limit=100
        )

        try:
            users_page = await users_service.get_page(
                dto=users_page_dto
            )
        except NotFoundError:
            break

        for user in users_page.users:
            user_permissions = set(user.role.permissions)

            if required_permissions.issubset(user_permissions):
                return True

        total_pages = users_page.pages
        current_page += 1

    return False

async def _get_or_create_admin_role(
    roles_service: AbstractRolesService,
    role_name: str,
    required_permissions: set,
    logger: AbstractLogger
) -> RoleDto:
    """
    Finds or creates a role with the given name and ensures it has all permissions.

    Parameters:
    - roles_service: :class:`AbstractRolesService`.
    - role_name: Name of the role to find or create.
    - required_permissions: Set of required permissions.
    - logger: Logger of the application.

    Returns:
    - RoleDto: :class:`RoleDto`.

    Raises:
    - ValidationError: If a value is not valid.
    - ConflictError: If the name is taken by another role.
    - UnexpectedError: If the database rejects the data for an unknown reason.
    - NotFoundError: If the role does not exist.
    """
    admin_role = None
    current_page = 1
    total_pages = 1

    while current_page <= total_pages:
        roles_page_dto = RolesGetPageDto(
            page=current_page,
            limit=100
        )

        try:
            roles_page = await roles_service.get_page(
                dto=roles_page_dto
            )
        except NotFoundError:
            break

        for role in roles_page.roles:
            if role.name != role_name:
                continue

            admin_role = role
            break

        if admin_role:
            break

        total_pages = roles_page.pages
        current_page += 1

    if not admin_role:
        role_dto = RoleCreateDto(
            name=role_name,
            permissions=list(PermissionEnum)
        )

        admin_role = await roles_service.create_one(
            dto=role_dto
        )

        logger.info("Administrator role created with all permissions.")
    else:
        role_permissions = set(admin_role.permissions)

        if not required_permissions.issubset(role_permissions):
            role_dto = RoleUpdateDto(
                permissions=list(PermissionEnum)
            )

            admin_role = await roles_service.update_one(
                role_id=admin_role.id,
                dto=role_dto
            )

            logger.info("Administrator role updated with all permissions.")

    return admin_role

async def _ensure_admin_user(
    users_service: AbstractUsersService,
    login: str,
    password: Optional[str],
    role_id,
    logger: AbstractLogger
) -> None:
    """
    Creates the admin user with the given login and password, or gives an existing user with this login the admin role.
    The password of an existing user is never changed and no password is ever written to the log: restoring the role
    must not reset access to a known default.

    Parameters:
    - users_service: :class:`AbstractUsersService`.
    - login: Login of the admin user.
    - password: Password of the admin user, needed only when the user does not exist.
    - role_id: ID of the admin role.
    - logger: Logger of the application.

    Returns:
    - None.

    Raises:
    - ValidationError: If a value is not valid.
    - NotFoundError: If the role does not exist, or if the user does not exist.
    - ConflictError: If the login is taken by another user.
    - UnexpectedError: If the database rejects the data for an unknown reason, or if the admin user has to be created
      and `APP_ADMIN_PASSWORD` is empty.
    """
    try:
        existing_user = await users_service.get_one_by_login(
            login=login
        )
    except AuthenticationError:
        existing_user = None

    if existing_user:
        user_dto = UserUpdateDto(
            role_id=role_id
        )

        updated_user = await users_service.update_one(
            user_id=existing_user.id,
            dto=user_dto
        )

        logger.info(f'Admin user "{updated_user.login}" got the administrator role back; the password was not changed.')
    else:
        if not password:
            raise UnexpectedError("APP_ADMIN_PASSWORD must be set to create the admin user")

        user_dto = UserCreateDto(
            login=login,
            password=password,
            role_id=role_id
        )

        created_user = await users_service.create_one(
            dto=user_dto
        )

        logger.info(f'Admin user "{created_user.login}" created with the password from APP_ADMIN_PASSWORD.')

async def check_default_user(
    roles_service: AbstractRolesService,
    users_service: AbstractUsersService,
    admin_password: Optional[str],
    logger: AbstractLogger
) -> None:
    """
    Creates a default admin user if necessary.

    Parameters:
    - roles_service: :class:`AbstractRolesService`.
    - users_service: :class:`AbstractUsersService`.
    - admin_password: Password for a newly created admin user.
    - logger: Logger of the application.

    Returns:
    - None.

    Raises:
    - ValidationError: If a value is not valid.
    - ConflictError: If the name is taken by another role, or if the login is taken by another user.
    - UnexpectedError: If the database rejects the data for an unknown reason, or if the admin user has to be created
      and `APP_ADMIN_PASSWORD` is empty.
    - NotFoundError: If the role does not exist, or if the user does not exist.
    """
    role_name = "Administrator"
    login = "admin"

    required_permissions = {
        PermissionEnum.ROLES_VIEW,
        PermissionEnum.ROLES_CREATE,
        PermissionEnum.ROLES_UPDATE,
        PermissionEnum.ROLES_DELETE,
        PermissionEnum.USERS_VIEW,
        PermissionEnum.USERS_CREATE,
        PermissionEnum.USERS_UPDATE,
        PermissionEnum.USERS_DELETE
    }

    if await _has_admin_user(users_service, required_permissions):
        return

    admin_role = await _get_or_create_admin_role(
        roles_service=roles_service,
        role_name=role_name,
        required_permissions=required_permissions,
        logger=logger
    )

    await _ensure_admin_user(
        users_service=users_service,
        login=login,
        password=admin_password,
        role_id=admin_role.id,
        logger=logger
    )