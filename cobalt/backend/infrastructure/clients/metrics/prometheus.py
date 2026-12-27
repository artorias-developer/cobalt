#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timedelta, timezone
from typing import Optional, List, Tuple, Dict

from application.contracts.clients import (
    AbstractMetricsClient, 
    AbstractHttpClient
)
from application.clients.metrics.shared import MetricPoint
from application.contracts.loggers import AbstractLogger


class PrometheusClient(AbstractMetricsClient):
    """
    Metrics client that asks Prometheus with PromQL queries.
    """
    _DEFAULT_INTERVAL: str = "1m"
    _DEFAULT_STEP: int = 3
    _DEFAULT_TIME_RANGE_MINUTES: int = 15

    base_url: str
    http_client: AbstractHttpClient
    logger: AbstractLogger

    def __init__(
        self,
        base_url: str,
        http_client: AbstractHttpClient,
        logger: AbstractLogger
    ):
        self.base_url = base_url.rstrip("/")
        self.http_client = http_client
        self.logger = logger

    async def initialize(self) -> None:
        """
        Open the underlying HTTP client session and prepare the client for use. Should be called on application startup
        if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.http_client.initialize()

    async def close(self) -> None:
        """
        Close the underlying HTTP client session and free its connections. Should be called on application shutdown if
        the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.http_client.close()

    @staticmethod
    def _build_host_cpu_query(
        interval: str
    ) -> str:
        """
        Builds PromQL query for host CPU metrics.

        Parameters:
        - interval: Query interval.

        Returns:
        - str: PromQL query.
        """
        return f'100 - (avg by (instance) (irate(node_cpu_seconds_total{{mode="idle"}}[{interval}])) * 100)'

    @staticmethod
    def _build_host_memory_query(
        interval: str
    ) -> str:
        """
        Builds PromQL query for host memory metrics.

        Parameters:
        - interval: Query interval.

        Returns:
        - str: PromQL query.
        """
        return f'avg_over_time(((1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100)[{interval}:])'

    @staticmethod
    def _build_container_cpu_query(
        interval: str,
        container: str
    ) -> str:
        """
        Builds PromQL query for container CPU metrics. Returns 0 if container CPU usage metric is stale (not updated
        recently).

        Parameters:
        - interval: Query interval.
        - container: Name of the container.

        Returns:
        - str: PromQL query.
        """
        return (
            f'('
            f'  (sum(irate(container_cpu_usage_seconds_total{{name="{container}"}}[{interval}]))'
            f'  / scalar(count(node_cpu_seconds_total{{mode="idle"}}))) * 100'
            f'  and on() (time() - container_last_seen{{name="{container}"}} < 30)'
            f') or on() vector(0)'
        )

    @staticmethod
    def _build_container_memory_query(
        container: str
    ) -> str:
        """
        Builds PromQL query for container memory metrics. Returns 0 if container memory metric is stale (not updated
        recently).

        Parameters:
        - container: Name of the container.

        Returns:
        - str: PromQL query.
        """
        return (
            f'('
            f'  (container_memory_working_set_bytes{{name="{container}"}}'
            f'  / on() group_left() node_memory_MemTotal_bytes) * 100'
            f'  and on() (time() - container_last_seen{{name="{container}"}} < 30)'
            f') or on() vector(0)'
        )

    @staticmethod
    def _build_containers_cpu_query(
        interval: str,
        containers: List[str]
    ) -> str:
        """
        Builds PromQL query for multiple containers CPU metrics. Returns 0 for containers with stale metrics.

        Parameters:
        - interval: Query interval.
        - containers: List of container names.

        Returns:
        - str: PromQL query.
        """
        names_regex = "|".join(containers)
        return (
            f'(sum by (name) (irate(container_cpu_usage_seconds_total{{name=~"{names_regex}"}}[{interval}]))'
            f' / scalar(count(node_cpu_seconds_total{{mode="idle"}}))) * 100'
            f' and on(name) (time() - container_last_seen{{name=~"{names_regex}"}} < 30)'
        )

    @staticmethod
    def _build_containers_memory_query(
        containers: List[str]
    ) -> str:
        """
        Builds PromQL query for multiple containers memory metrics. Returns 0 for containers with stale metrics.

        Parameters:
        - containers: List of container names.

        Returns:
        - str: PromQL query.
        """
        names_regex = "|".join(containers)
        return (
            f'('
            f'  avg by (name) (container_memory_working_set_bytes{{name=~"{names_regex}"}}'
            f'  / on() group_left() node_memory_MemTotal_bytes) * 100'
            f'  and on(name) (time() - container_last_seen{{name=~"{names_regex}"}} < 30)'
            f')'
        )

    @staticmethod
    def _round_value(
        value: Optional[float]
    ) -> float:
        """
        Rounds metric value or returns 0.0 if None.

        Parameters:
        - value: Metric value.

        Returns:
        - float: Rounded value.
        """
        return round(value, 2) if value is not None else 0.0

    def _get_time_range(self) -> Tuple[datetime, datetime]:
        """
        Returns the default start and end time for range queries.

        Parameters:
        - None.

        Returns:
        - Tuple: Start and end datetime objects.
        """
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(minutes=self._DEFAULT_TIME_RANGE_MINUTES) + timedelta(
            seconds=self._DEFAULT_STEP)

        return start_time, end_time

    def _series_to_metric_points(
        self,
        series: List[Tuple[datetime, float]]
    ) -> List[MetricPoint]:
        """
        Converts a time series to a list of :class:`MetricPoint` objects.

        Parameters:
        - series: List of (datetime, float) tuples.

        Returns:
        - List: :class:`MetricPoint` objects.
        """
        return [
            MetricPoint(
                value=self._round_value(value),
                date=timestamp
            )
            for timestamp, value in series
        ]

    async def _query_instant(
        self,
        query: str
    ) -> Optional[float]:
        """
        Executes instant query and returns single value.

        Parameters:
        - query: PromQL query.

        Returns:
        - float: Metric value.
        """
        response = await self.http_client.request(
            url=f"{self.base_url}/api/v1/query",
            params={"query": query}
        )

        if not response:
            return None

        result = response.get("data", {}).get("result")

        if not result:
            return None

        try:
            _, value = result[0]["value"]
            return float(value)
        except Exception:
            self.logger.exception(f"Unexpected Prometheus data format: {result}")
            return None

    async def _query_instant_multiple(
        self,
        query: str
    ) -> Dict[str, float]:
        """
        Executes instant query and returns multiple values grouped by name.

        Parameters:
        - query: PromQL query.

        Returns:
        - Dict: Dictionary mapping name to metric value.
        """
        response = await self.http_client.request(
            url=f"{self.base_url}/api/v1/query",
            params={"query": query}
        )

        if not response:
            return {}

        results = response.get("data", {}).get("result", [])

        if not results:
            return {}

        values_dict = {}

        try:
            for result in results:
                name = result["metric"].get("name")
                value = float(result["value"][1])

                if name:
                    values_dict[name] = value
        except Exception:
            self.logger.exception(f"Unexpected Prometheus data format: {results}")
            return {}

        return values_dict

    async def _query_range(
        self,
        query: str,
        start_time: datetime,
        end_time: datetime,
        step: int
    ) -> List[Tuple[datetime, float]]:
        """
        Executes range query and returns time series.

        Parameters:
        - query: PromQL query.
        - start_time: Start time.
        - end_time: End time.
        - step: Step in seconds.

        Returns:
        - List: List of tuples.
        """
        response = await self.http_client.request(
            url=f"{self.base_url}/api/v1/query_range",
            params={
                "query": query,
                "start": start_time.timestamp(),
                "end": end_time.timestamp(),
                "step": f"{step}s",
            }
        )

        if not response:
            return []

        result = response.get("data", {}).get("result")

        if not result:
            return []

        time_series = []

        for metric in result:
            for timestamp, value in metric["values"]:
                time_series.append((
                    datetime.fromtimestamp(float(timestamp), tz=timezone.utc),
                    float(value),
                ))

        return sorted(time_series, key=lambda x: x[0])

    async def host_last_cpu(self) -> Optional[MetricPoint]:
        """
        Gets the latest CPU load of the host.

        Parameters:
        - None.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        cpu_query = self._build_host_cpu_query(
            interval=self._DEFAULT_INTERVAL
        )

        cpu_value = await self._query_instant(
            query=cpu_query
        )

        if cpu_value is None:
            return None

        return MetricPoint(
            value=self._round_value(cpu_value),
            date=datetime.now(timezone.utc)
        )

    async def host_last_ram(self) -> Optional[MetricPoint]:
        """
        Gets the latest memory usage of the host.

        Parameters:
        - None.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        memory_query = self._build_host_memory_query(
            interval=self._DEFAULT_INTERVAL
        )

        memory_value = await self._query_instant(
            query=memory_query
        )

        if memory_value is None:
            return None

        return MetricPoint(
            value=self._round_value(memory_value),
            date=datetime.now(timezone.utc)
        )

    async def host_all_cpu(self) -> List[MetricPoint]:
        """
        Gets the history of the CPU load of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        start_time, end_time = self._get_time_range()

        cpu_query = self._build_host_cpu_query(
            interval=self._DEFAULT_INTERVAL
        )

        cpu_series = await self._query_range(
            query=cpu_query,
            start_time=start_time,
            end_time=end_time,
            step=self._DEFAULT_STEP
        )

        if not cpu_series:
            return []

        return self._series_to_metric_points(
            series=cpu_series
        )

    async def host_all_ram(self) -> List[MetricPoint]:
        """
        Gets the history of the memory usage of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        start_time, end_time = self._get_time_range()

        memory_query = self._build_host_memory_query(
            interval=self._DEFAULT_INTERVAL
        )

        memory_series = await self._query_range(
            query=memory_query,
            start_time=start_time,
            end_time=end_time,
            step=self._DEFAULT_STEP
        )

        if not memory_series:
            return []

        return self._series_to_metric_points(
            series=memory_series
        )

    async def container_last_cpu(
        self,
        container: str
    ) -> Optional[MetricPoint]:
        """
        Gets the latest CPU load of a container.

        Parameters:
        - container: Name of the container.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        cpu_query = self._build_container_cpu_query(
            interval=self._DEFAULT_INTERVAL,
            container=container
        )

        cpu_value = await self._query_instant(
            query=cpu_query
        )

        if cpu_value is None:
            return None

        return MetricPoint(
            value=self._round_value(cpu_value),
            date=datetime.now(timezone.utc)
        )

    async def container_last_ram(
        self,
        container: str
    ) -> Optional[MetricPoint]:
        """
        Gets the latest memory usage of a container.

        Parameters:
        - container: Name of the container.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        memory_query = self._build_container_memory_query(
            container=container
        )

        memory_value = await self._query_instant(
            query=memory_query
        )

        if memory_value is None:
            return None

        return MetricPoint(
            value=self._round_value(memory_value),
            date=datetime.now(timezone.utc)
        )

    async def container_all_cpu(
        self,
        container: str
    ) -> List[MetricPoint]:
        """
        Gets the history of the CPU load of a container for the chart.

        Parameters:
        - container: Name of the container.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        start_time, end_time = self._get_time_range()

        cpu_query = self._build_container_cpu_query(
            interval=self._DEFAULT_INTERVAL,
            container=container
        )

        cpu_series = await self._query_range(
            query=cpu_query,
            start_time=start_time,
            end_time=end_time,
            step=self._DEFAULT_STEP
        )

        if not cpu_series:
            return []

        return self._series_to_metric_points(
            series=cpu_series
        )

    async def container_all_ram(
        self,
        container: str
    ) -> List[MetricPoint]:
        """
        Gets the history of the memory usage of a container for the chart.

        Parameters:
        - container: Name of the container.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        start_time, end_time = self._get_time_range()

        memory_query = self._build_container_memory_query(
            container=container
        )

        memory_series = await self._query_range(
            query=memory_query,
            start_time=start_time,
            end_time=end_time,
            step=self._DEFAULT_STEP
        )

        if not memory_series:
            return []

        return self._series_to_metric_points(
            series=memory_series
        )

    async def containers_last_cpu(
        self,
        containers: List[str]
    ) -> Dict[str, MetricPoint]:
        """
        Gets the latest CPU load of several containers with one query.

        Parameters:
        - containers: List of container names.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricPoint`.
        """
        if not containers:
            return {}

        cpu_values = await self._query_instant_multiple(
            query=self._build_containers_cpu_query(
                interval=self._DEFAULT_INTERVAL,
                containers=containers
            )
        )

        now = datetime.now(timezone.utc)

        return {
            container: MetricPoint(
                value=self._round_value(cpu_values.get(container)),
                date=now
            )
            for container in containers
        }

    async def containers_last_ram(
        self,
        containers: List[str]
    ) -> Dict[str, MetricPoint]:
        """
        Gets the latest memory usage of several containers with one query.

        Parameters:
        - containers: List of container names.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricPoint`.
        """
        if not containers:
            return {}

        memory_values = await self._query_instant_multiple(
            query=self._build_containers_memory_query(containers=containers)
        )

        now = datetime.now(timezone.utc)

        return {
            container: MetricPoint(
                value=self._round_value(memory_values.get(container)),
                date=now
            )
            for container in containers
        }