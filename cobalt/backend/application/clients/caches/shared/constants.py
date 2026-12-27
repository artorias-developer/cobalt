#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

class CacheConstants:
    """
    Cache-related constants.

    Key kinds:
    - `*_ITEM_*_KEY`: one cached item, read by its exact key.
    - `*_PAGE_KEY`: one cached page; `{version}` is the current value of the resource's `*_VERSION_KEY`, so
      changing the version makes every old page unreachable at once.
    - `*_VERSION_KEY`: a random token of the resource's current cache version; every write to the resource
      replaces it, which also stops in-flight reads from caching data loaded before the write.
    - `*_TAG_KEY`: a set of item keys that depend on another object (users of a role, servers of a game);
      invalidating the tag deletes those items.
    """
    EXPIRATION_5_MINUTES: int = 5 * 60
    EXPIRATION_1_HOUR: int = 1 * 60 * 60
    EXPIRATION_1_DAY: int = 24 * 60 * 60

    USERS_VERSION_KEY: str = "users:version"
    USERS_PAGE_KEY: str = "users:page:{version}:{page}:{search}:{sort_field}:{sort_direction}:{limit}"
    USERS_ITEM_BY_ID_KEY: str = "users:item:id:{user_id}"
    USERS_ITEM_BY_LOGIN_KEY: str = "users:item:login:{login}"
    USERS_USER_TAG_KEY: str = "users:tag:user:{user_id}"
    USERS_ROLE_TAG_KEY: str = "users:tag:role:{role_id}"

    ROLES_VERSION_KEY: str = "roles:version"
    ROLES_PAGE_KEY: str = "roles:page:{version}:{page}:{search}:{sort_field}:{sort_direction}:{limit}"
    ROLES_ITEM_BY_ID_KEY: str = "roles:item:id:{role_id}"

    GAMES_VERSION_KEY: str = "games:version"
    GAMES_PAGE_KEY: str = "games:page:{version}:{page}:{search}:{sort_field}:{sort_direction}:{limit}"
    GAMES_ITEM_BY_ID_KEY: str = "games:item:id:{game_id}"
    GAMES_ITEM_BY_NAME_KEY: str = "games:item:name:{name}"
    GAMES_GAME_TAG_KEY: str = "games:tag:game:{game_id}"

    LOADERS_VERSION_KEY: str = "loaders:version"
    LOADERS_ITEM_BY_ID_KEY: str = "loaders:item:id:{game_id}:{loader_id}"
    LOADERS_ITEM_BY_NAME_KEY: str = "loaders:item:name:{game_id}:{name}"
    LOADERS_LOADER_TAG_KEY: str = "loaders:tag:loader:{loader_id}"

    SERVERS_VERSION_KEY: str = "servers:version"
    SERVERS_PAGE_KEY: str = "servers:page:{version}:{page}:{search}:{sort_field}:{sort_direction}:{limit}"
    SERVERS_ITEM_BY_ID_KEY: str = "servers:item:id:{server_id}"
    SERVERS_GAME_TAG_KEY: str = "servers:tag:game:{game_id}"

    ATTRIBUTES_VERSION_KEY: str = "attributes:version:{server_id}"
    ATTRIBUTES_PAGE_KEY: str = "attributes:page:{server_id}:{version}:{page}:{search}:{sort_field}:{sort_direction}:{limit}"
    ATTRIBUTES_ITEM_BY_ID_KEY: str = "attributes:item:id:{server_id}:{attribute_id}"
    ATTRIBUTES_SERVER_TAG_KEY: str = "attributes:tag:server:{server_id}"

    METRICS_HOST_DISK_KEY: str = "metrics:host:disk"

    SESSION_KEYS_PREFIX: str = "session:"
    SESSION_KEY: str = "session:{session_hash}"
    SESSION_VALUE: str = "{user_id}:{sessions_version}"
    SESSION_VALUE_SEPARATOR: str = ":"
