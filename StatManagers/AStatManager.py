from abc import ABC, abstractmethod
import asyncio

class AStatManager(ABC):
    def __init__(self, name, conf):
        self.name = name
        self.update_interval = conf['update_interval'] / 1000
        self._lock = asyncio.Lock()
        self._data = {}
        self._run = False
        self._ws_clients = {}

    @abstractmethod
    def _fetch_data(self) -> dict:
        """Return a dictionary of stat values."""
        pass

    def sub(self, client, queue: asyncio.Queue):
        print(f"{client} subbed to {self.name}")
        self._ws_clients[client] = queue

    def unsub(self, client):
        print(f"{client} unsubbed from {self.name}")
        self._ws_clients.pop(client)

    async def _periodic_update(self):
        while self._run:
            data = self._fetch_data()
            async with self._lock:
                self._data = data
                for client_queue in self._ws_clients.values():
                    await client_queue.put(data.copy())
            await asyncio.sleep(self.update_interval)

    async def run(self):
        if self._run:
            pass
        self._run = True
        await self._periodic_update()

    def stop(self):
        self._run = False

    async def data(self) -> dict:
        async with self._lock:
            return self._data.copy()
