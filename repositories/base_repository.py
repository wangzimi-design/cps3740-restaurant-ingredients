from contextlib import contextmanager

from mysql.connector import Error, errorcode

from database.connection import DatabaseConnectionError


class RepositoryError(RuntimeError):
    pass


class ValidationError(RepositoryError):
    pass


class DuplicateRecordError(RepositoryError):
    pass


class ReferencedRecordError(RepositoryError):
    pass


class RecordNotFoundError(RepositoryError):
    pass


class BaseRepository:
    def __init__(self, database):
        self.database = database

    @contextmanager
    def cursor(self, *, write=False, duplicate_message='A record with these values already exists.',
               referenced_message='This record is referenced by other data.'):
        try:
            with self.database.cursor(write=write) as cursor:
                yield cursor
        except DatabaseConnectionError as error:
            raise RepositoryError(str(error)) from error
        except Error as error:
            if error.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError(duplicate_message) from error
            if error.errno == errorcode.ER_ROW_IS_REFERENCED_2:
                raise ReferencedRecordError(referenced_message) from error
            raise RepositoryError(f'MySQL could not complete the operation (error {error.errno}).') from error
