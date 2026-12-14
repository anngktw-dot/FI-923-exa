from models import Request, RequestId
from repository import FileRequestRepository, RequestRepository, RepositoryError


def show_requests(repo: RequestRepository) -> None:
    for request in repo.all():
        print(f'{request.id.value}: {request.title} [{request.status}]')


def main():
    repo: RequestRepository = FileRequestRepository('requests.json')
    first = Request(RequestId('001'), 'Deliver medical supplies')
    second = Request(RequestId('002'), 'Check warehouse inventory')

    try:
        print('Create requests:')
        repo.save(first)
        repo.save(second)
        show_requests(repo)

        print('\nFind request:')
        print(repo.get(first.id))
        print('Equal:', repo.get(first.id) == first)

        print('\nUpdate status:')
        first.status = 'done'
        repo.save(first)
        show_requests(repo)

        print('\nDelete request:')
        repo.delete(second.id)
        show_requests(repo)
    except RepositoryError as error:
        print(error)


if __name__ == '__main__':
    main()
