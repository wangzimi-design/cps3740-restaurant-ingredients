from repositories.base_repository import BaseRepository, RecordNotFoundError, ValidationError


class CategoryRepository(BaseRepository):
    FIELDS = 'category_id, category_name, description'
    DUPLICATE = 'A category with this name already exists.'

    @staticmethod
    def clean_values(name, description):
        name = name.strip()
        description = description.strip()
        if not name:
            raise ValidationError('Category name is required.')
        if len(name) > 80:
            raise ValidationError('Category name must be 80 characters or fewer.')
        if len(description) > 255:
            raise ValidationError('Description must be 255 characters or fewer.')
        return name, description or None

    def list(self, search=''):
        search = search.strip().replace('!', '!!').replace('%', '!%').replace('_', '!_')
        pattern = f'%{search}%'
        with self.cursor() as cursor:
            cursor.execute(f'SELECT {self.FIELDS} FROM categories WHERE category_name LIKE %s ESCAPE \'!\' '
                           'OR description LIKE %s ESCAPE \'!\' ORDER BY category_name, category_id',
                           (pattern, pattern))
            return cursor.fetchall()

    def get(self, category_id):
        with self.cursor() as cursor:
            cursor.execute(f'SELECT {self.FIELDS} FROM categories WHERE category_id = %s', (category_id,))
            return cursor.fetchone()

    def create(self, name, description=''):
        values = self.clean_values(name, description)
        with self.cursor(write=True, duplicate_message=self.DUPLICATE) as cursor:
            cursor.execute('INSERT INTO categories (category_name, description) VALUES (%s, %s)', values)
            return cursor.lastrowid

    def update(self, category_id, name, description=''):
        values = self.clean_values(name, description)
        with self.cursor(write=True, duplicate_message=self.DUPLICATE) as cursor:
            cursor.execute('UPDATE categories SET category_name = %s, description = %s WHERE category_id = %s',
                           (*values, category_id))
            if not cursor.rowcount:
                cursor.execute('SELECT category_id FROM categories WHERE category_id = %s FOR UPDATE', (category_id,))
                if cursor.fetchone() is None:
                    raise RecordNotFoundError('This category no longer exists.')

    def delete(self, category_id):
        with self.cursor(write=True, referenced_message='This category is assigned to one or more ingredients.') as cursor:
            cursor.execute('DELETE FROM categories WHERE category_id = %s', (category_id,))
            if not cursor.rowcount:
                raise RecordNotFoundError('This category no longer exists.')
