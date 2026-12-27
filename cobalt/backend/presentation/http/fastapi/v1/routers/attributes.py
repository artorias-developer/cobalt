#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from fastapi import APIRouter, Response, status, Depends, Body

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractAttributesService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpAttributesRouter
from presentation.contracts.http.mappers import AbstractAttributesRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    AttributeSchema,
    AttributesGetPageSchema,
    AttributesPageSchema,
    AttributeCreateSchema,
    AttributeUpdateSchema,
    AttributesUpdateSchema,
    AttributesDeleteSchema
)


class HttpAttributesRouter(AbstractHttpAttributesRouter, HttpBaseRouter):
    """
    HTTP endpoints of the attributes. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractAttributesService`.
    """
    router: APIRouter
    attributes_service: AbstractAttributesService
    attributes_mapper: AbstractAttributesRouterMapper

    def __init__(
        self,
        router: APIRouter,
        attributes_service: AbstractAttributesService,
        attributes_mapper: AbstractAttributesRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.attributes_service = attributes_service
        self.attributes_mapper = attributes_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/servers/{server_id}/attributes",
            tags=["Attributes"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.create_many,
            methods=["POST"],
            operation_id="attributes_create_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.update_many,
            methods=["PATCH"],
            operation_id="attributes_update_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.delete_many,
            methods=["DELETE"],
            operation_id="attributes_delete_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_page,
            methods=["GET"],
            operation_id="attributes_get_page",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{attribute_id}",
            endpoint=self.get_one,
            methods=["GET"],
            operation_id="attributes_get_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.create_one,
            methods=["POST"],
            operation_id="attributes_create_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{attribute_id}",
            endpoint=self.update_one,
            methods=["PATCH"],
            operation_id="attributes_update_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{attribute_id}",
            endpoint=self.delete_one,
            methods=["DELETE"],
            operation_id="attributes_delete_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_page(
        self,
        server_id: int,
        schema: AttributesGetPageSchema = Depends()
    ) -> AttributesPageSchema:
        """
        Gets one page of attributes. See :meth:`AbstractAttributesService.get_page`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`AttributesGetPageSchema` with the page, search and sorting.

        Returns:
        - AttributesPageSchema: :class:`AttributesPageSchema` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        request_dto = self.attributes_mapper.get_page_schema_to_dto(
            schema=schema
        )

        response_dto = await self.attributes_service.get_page(
            server_id=server_id,
            dto=request_dto
        )

        return self.attributes_mapper.page_dto_to_schema(
            dto=response_dto
        )

    async def get_one(
        self,
        server_id: int,
        attribute_id: int
    ) -> AttributeSchema:
        """
        Gets an attribute by the ID. See :meth:`AbstractAttributesService.get_one_by_id`.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.

        Returns:
        - AttributeSchema: :class:`AttributeSchema` that was found.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        response_dto = await self.attributes_service.get_one_by_id(
            server_id=server_id,
            attribute_id=attribute_id
        )

        return self.attributes_mapper.dto_to_schema(
            dto=response_dto
        )

    async def create_one(
        self,
        server_id: int,
        schema: AttributeCreateSchema = Body(...)
    ) -> AttributeSchema:
        """
        Creates an attribute. See :meth:`AbstractAttributesService.create_one`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`AttributeCreateSchema` objects.

        Returns:
        - AttributeSchema: :class:`AttributeSchema` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        request_dto = self.attributes_mapper.create_schema_to_dto(
            schema=schema
        )

        response_dto = await self.attributes_service.create_one(
            server_id=server_id,
            dto=request_dto
        )

        return self.attributes_mapper.dto_to_schema(
            dto=response_dto
        )

    async def create_many(
        self,
        server_id: int,
        schemas: List[AttributeCreateSchema] = Body(...)
    ) -> List[AttributeSchema]:
        """
        Creates several attributes at once: all of them, or none. See :meth:`AbstractAttributesService.create_many`.

        Parameters:
        - server_id: ID of the server.
        - schemas: :class:`AttributeCreateSchema` objects.

        Returns:
        - List: :class:`AttributeSchema` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        request_dtos = self.attributes_mapper.create_schemas_to_dtos(
            schemas=schemas
        )

        response_dtos = await self.attributes_service.create_many(
            server_id=server_id,
            dtos=request_dtos
        )

        return self.attributes_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def update_one(
        self,
        server_id: int,
        attribute_id: int,
        schema: AttributeUpdateSchema = Body(...)
    ) -> AttributeSchema:
        """
        Changes an attribute. See :meth:`AbstractAttributesService.update_one`.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.
        - schema: :class:`AttributeUpdateSchema` with the changed values.

        Returns:
        - AttributeSchema: :class:`AttributeSchema` after the change.

        Raises:
        - ValidationError: If neither a key nor a value is given, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or the attribute does not exist.
        """
        request_dto = self.attributes_mapper.update_schema_to_dto(
            attribute_id=attribute_id,
            schema=schema
        )

        response_dto = await self.attributes_service.update_one(
            server_id=server_id,
            dto=request_dto
        )

        return self.attributes_mapper.dto_to_schema(
            dto=response_dto
        )

    async def update_many(
        self,
        server_id: int,
        schemas: List[AttributesUpdateSchema] = Body(...)
    ) -> List[AttributeSchema]:
        """
        Changes several attributes in one transaction. See :meth:`AbstractAttributesService.update_many`.

        Parameters:
        - server_id: ID of the server.
        - schemas: :class:`AttributesUpdateSchema` objects.

        Returns:
        - List: :class:`AttributeSchema` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or an attribute does not exist.
        """
        request_dtos = self.attributes_mapper.update_schemas_to_dtos(
            schemas=schemas
        )

        response_dtos = await self.attributes_service.update_many(
            server_id=server_id,
            dtos=request_dtos
        )

        return self.attributes_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def delete_one(
        self,
        server_id: int,
        attribute_id: int
    ) -> Response:
        """
        Deletes an attribute. See :meth:`AbstractAttributesService.delete_one`.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        await self.attributes_service.delete_one(
            server_id=server_id,
            attribute_id=attribute_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete_many(
        self,
        server_id: int,
        schema: AttributesDeleteSchema = Body(...)
    ) -> Response:
        """
        Deletes several attributes in one transaction. See :meth:`AbstractAttributesService.delete_many`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`AttributesDeleteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If the server or an attribute does not exist.
        """
        await self.attributes_service.delete_many(
            server_id=server_id,
            attribute_ids=schema.root
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )