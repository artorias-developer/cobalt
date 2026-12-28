#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from contextlib import asynccontextmanager
from argparse import ArgumentParser
from os import environ, getenv
from typing import AsyncGenerator, Any, Dict

from fastapi import FastAPI, APIRouter
from uvicorn import run as uvicorn_run

from application.contracts.games import AbstractGameModule
from application.shared import gather_in_batches
from infrastructure.databases.postgres import check_default_user
from infrastructure.configs import (
    ApplicationConfig,
    get_application_config
)
from games import ENABLED_GAME_MODULES
from composition import (
    ApplicationContainer,
    setup_fastapi_ioc_container,
    setup_fastapi_app
)


class CobaltApplication:
    """
    Whole application: builds the dependencies, starts and stops everything that runs in the background.
    """
    app: FastAPI
    router: APIRouter
    config: ApplicationConfig
    container: ApplicationContainer
    game_modules: Dict[str, AbstractGameModule]

    def __init__(self):
        self.game_modules = {}

    async def _initialize_clients(self) -> None:
        """
        Initializes all clients.

        Parameters:
        - None.

        Returns:
        - None.
        """
        clients = self.container.clients

        await clients.http.initialize()
        await clients.socket.initialize()
        await clients.caches.initialize()
        await clients.containers.initialize()
        await clients.metrics.initialize()
        await clients.github.initialize()

    async def _close_clients(self) -> None:
        """
        Closes all clients. A failure to close one client doesn't prevent closing the others.

        Parameters:
        - None.

        Returns:
        - None.
        """
        clients = self.container.clients

        for client in (
            clients.github,
            clients.metrics,
            clients.containers,
            clients.caches,
            clients.socket,
            clients.http
        ):
            try:
                await client.close()
            except Exception:
                self.container.logger.exception(f"Error while closing {type(client).__name__}:")

    async def _close_queues(self) -> None:
        """
        Stops the background tasks. A failure to close one queue doesn't prevent closing the other.

        Parameters:
        - None.

        Returns:
        - None.
        """
        for queue in (
            self.container.queue,
            self.container.deletion_queue
        ):
            try:
                await queue.close()
            except Exception:
                self.container.logger.exception("Error while closing queue:")

    async def _initialize_game_modules(self) -> None:
        """
        Initializes the game modules.

        Parameters:
        - None.

        Returns:
        - None.
        """
        app_containers_dir = self.config.server.app_containers_dir
        app_containers_dir.mkdir(parents=True, exist_ok=True)

        for game_module in ENABLED_GAME_MODULES:
            module: AbstractGameModule = game_module(
                app_environment=self.config.server.environment,
                container=self.container,
                app_containers_dir=app_containers_dir,
                host_containers_dir=self.config.server.host_containers_dir
            )

            # One by one: new games get their IDs, and so their place in the list, in this order.
            await module.setup_game()

            self.game_modules[module.name] = module

        await gather_in_batches(
            awaitables=[
                module.setup_loaders()
                for module in self.game_modules.values()
            ]
        )

    async def _check_default_user(self) -> None:
        """
        Creates an admin user if there is no admin in the database.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await check_default_user(
            roles_service=self.container.services.roles,
            users_service=self.container.services.users,
            admin_password=self.config.security.admin_password,
            logger=self.container.logger
        )

    def _enable_cron_jobs(self) -> None:
        """
        Enables all scheduler cron jobs.

        Parameters:
        - None.

        Returns:
        - None.
        """
        scheduler = self.container.scheduler

        for job in self.container.jobs:
            scheduler.add_job(
                name=job.name,
                job=job.instance,
                trigger=job.trigger
            )

        scheduler.start()

    def _disable_cron_jobs(self) -> None:
        """
        Disables all scheduler cron jobs.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the scheduler cannot be stopped.
        """
        self.container.scheduler.shutdown(
            wait=False
        )

    @asynccontextmanager
    async def lifespan(self, app: FastAPI) -> AsyncGenerator[None, Any]:
        """
        FastAPI app lifespan function.

        Parameters:
        - app: FastAPI application.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the scheduler cannot be stopped.
        """
        await self._initialize_clients()
        await self._initialize_game_modules()
        await self._check_default_user()
        self._enable_cron_jobs()
        self.container.logger.info(f"Cobalt running on http://{self.config.server.host}:{self.config.server.port}")
        yield
        self._disable_cron_jobs()
        # Before the clients: the tasks use them for their cleanup.
        await self._close_queues()
        await self._close_clients()

    def initialize(self) -> None:
        """
        Initializes the application.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self.config = get_application_config()

        self.router = APIRouter(
            prefix="/api/v1"
        )

        self.app = FastAPI(
            lifespan=self.lifespan,
            title="Cobalt API",
            version="1.0.0"
        )

        self.container = setup_fastapi_ioc_container(
            config=self.config,
            game_modules=self.game_modules
        )

        setup_fastapi_app(
            app=self.app,
            router=self.router,
            config=self.config,
            container=self.container
        )

        self.app.include_router(self.router)

    def run(self) -> None:
        """
        Starts the web server and blocks until it stops.

        Parameters:
        - None.

        Returns:
        - None.
        """
        parser = ArgumentParser(
            description="Cobalt server startup parameters."
        )

        parser.add_argument(
            "--host",
            type=str,
            default=self.config.server.host,
            help="Host to bind to."
        )

        parser.add_argument(
            "--port",
            type=int,
            default=self.config.server.port,
            help="Port to bind to."
        )

        args = parser.parse_args()

        uvicorn_run(
            app=self.app,
            host=args.host,
            port=args.port,
            workers=1,
            log_config=None,
            access_log=False
        )

def main() -> None:
    """
    Run the Cobalt application.

    Parameters:
    - None.

    Returns:
    - None.
    """
    if getenv("APP_DEBUG_MODE") == "1":
        import pydevd_pycharm
        pydevd_pycharm.settrace(
            host="host.docker.internal",
            port=int(environ["APP_DEBUG_PORT"]),
            stdout_to_server = True,
            stderr_to_server = True
        )

    application = CobaltApplication()
    application.initialize()
    application.run()

if __name__ == "__main__":
    main()