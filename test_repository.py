import tempfile
import unittest
from pathlib import Path
from dataclasses import FrozenInstanceError
from models import Request, RequestId
from serializer import RequestSerializer
from repository import FileRequestRepository


class TestRepository(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'requests.json'
        self.repo = FileRequestRepository(str(self.path))
        self.request = Request(RequestId('1'), 'Test')

    def test_empty(self):
        self.assertEqual(self.repo.all(), [])
        self.assertIsNone(self.repo.get(RequestId('missing')))

    def test_frozen(self):
        with self.assertRaises(FrozenInstanceError):
            self.request.id.value = '2'

    def test_serialization(self):
        self.assertEqual(RequestSerializer.loads(RequestSerializer.dumps([self.request])), [self.request])

    def test_save_update_delete(self):
        self.repo.save(self.request)
        self.assertEqual(self.repo.get(self.request.id), self.request)
        self.request.status = 'done'
        self.repo.save(self.request)
        self.assertEqual(self.repo.all(), [self.request])
        self.repo.delete(self.request.id)
        self.assertEqual(self.repo.all(), [])

    def test_corruption_recovery(self):
        self.repo.save(self.request)
        self.path.write_text('{bad json')
        self.assertEqual(self.repo.all(), [self.request])
        self.assertEqual(RequestSerializer.loads(self.path.read_text()), [self.request])

    def test_missing_primary(self):
        self.repo.save(self.request)
        self.path.unlink()
        self.assertEqual(self.repo.all(), [self.request])

    def test_both_corrupt(self):
        self.repo.save(self.request)
        self.path.write_text('bad')
        self.repo.backup.write_text('bad')
        self.assertEqual(self.repo.all(), [])


if __name__ == '__main__':
    unittest.main()
