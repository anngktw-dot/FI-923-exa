import json
from models import Request, RequestId


class RequestSerializer:
    @staticmethod
    def dumps(requests: list[Request]) -> str:
        return json.dumps([
            {'id': r.id.value, 'title': r.title, 'status': r.status}
            for r in requests
        ], ensure_ascii=False, indent=2)

    @staticmethod
    def loads(content: str) -> list[Request]:
        data = json.loads(content)
        if not isinstance(data, list):
            raise ValueError('Invalid storage')
        result = []
        for item in data:
            if not isinstance(item, dict) or not all(
                isinstance(item.get(k), str) for k in ('id', 'title', 'status')
            ):
                raise ValueError('Invalid request')
            result.append(Request(RequestId(item['id']), item['title'], item['status']))
        if len({r.id for r in result}) != len(result):
            raise ValueError('Duplicate IDs')
        return result
