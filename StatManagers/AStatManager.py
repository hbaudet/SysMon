from abc import ABC, abstractmethod
import asyncio

class AStatManager(ABC):
    def __init__(self, name, update_interval=1):
        self.name = name
        self.update_interval = update_interval
        self._lock = asyncio.Lock()
        self._data = {}
        self._run = False

    @abstractmethod
    def _fetch_data(self) -> dict:
        """Return a dictionary of stat values."""
        pass

    async def _periodic_update(self):
        while self._run:
            data = self._fetch_data()
            async with self._lock:
                self._data = data
            await asyncio.sleep(self.update_interval)

    async def run(self):
        self._run = True
        await self._periodic_update()

    def stop(self):
        self._run = False

    async def data(self) -> dict:
        """Return the manager's name and a copy of its current data."""
        async with self._lock:
            return self._data.copy()
