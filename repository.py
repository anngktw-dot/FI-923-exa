from abc import ABC, abstractmethod
from pathlib import Path
import os
import tempfile
from models import Request, RequestId
from serializer import RequestSerializer


class RepositoryError(Exception):
    pass


class RequestRepository(ABC):
    @abstractmethod
    def save(self, request: Request) -> None:
        pass

    @abstractmethod
    def get(self, request_id: RequestId) -> Request | None:
        pass

    @abstractmethod
    def all(self) -> list[Request]:
        pass

    @abstractmethod
    def delete(self, request_id: RequestId) -> None:
        pass


class FileRequestRepository(RequestRepository):
    def __init__(self, filename: str):
        self.path = Path(filename)
        self.backup = self.path.with_name(self.path.name + '.bak')
        self.serializer = RequestSerializer()

    def _read(self, path: Path) -> list[Request] | None:
        try:
            return self.serializer.loads(path.read_text(encoding='utf-8'))
        except (FileNotFoundError, ValueError):
            return None
        except OSError:
            raise RepositoryError('Cannot read requests') from None

    def _write(self, path: Path, content: str) -> None:
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                    dir=path.parent, delete=False) as file:
                temp = Path(file.name)
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, path)
        except OSError:
            raise RepositoryError('Cannot save requests') from None
        finally:
            if temp is not None:
                try:
                    temp.unlink(missing_ok=True)
                except OSError:
                    pass

    def all(self) -> list[Request]:
        requests = self._read(self.path)
        if requests is not None:
            return requests
        requests = self._read(self.backup)
        if requests is not None:
            self._write(self.path, self.serializer.dumps(requests))
            return requests
        return []

    def _persist(self, requests: list[Request]) -> None:
        content = self.serializer.dumps(requests)
        self._write(self.path, content)
        self._write(self.backup, content)

    def save(self, request: Request) -> None:
        requests = {r.id: r for r in self.all()}
        requests[request.id] = request
        self._persist(list(requests.values()))

    def get(self, request_id: RequestId) -> Request | None:
        return next((r for r in self.all() if r.id == request_id), None)

    def delete(self, request_id: RequestId) -> None:
        self._persist([r for r in self.all() if r.id != request_id])
