import os
import re
from dataclasses import dataclass, field
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[1] / '.env'
SETTING_NAMES = ('DB_HOST', 'DB_PORT', 'DB_USER', 'DB_PASSWORD', 'DB_NAME')
DATABASE_NAME = re.compile(r'[a-z][a-z0-9_]{0,63}')


class ConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    host: str = '127.0.0.1'
    port: int = 3306
    user: str = 'root'
    password: str = field(default='', repr=False)
    database: str = 'restaurant_inventory'

    def __post_init__(self):
        if not self.host or not self.user:
            raise ConfigurationError('DB_HOST and DB_USER are required.')
        if not isinstance(self.port, int) or not 1 <= self.port <= 65535:
            raise ConfigurationError('DB_PORT must be an integer from 1 to 65535.')
        if not DATABASE_NAME.fullmatch(self.database):
            raise ConfigurationError('DB_NAME must begin with a lowercase letter and use only lowercase letters, digits, or underscores (64 characters maximum).')

    @classmethod
    def load(cls, path=ENV_FILE, environment=None):
        environment = os.environ if environment is None else environment
        values = {}
        try:
            for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
                name, separator, value = line.partition('=')
                if separator and name.strip() in SETTING_NAMES:
                    values[name.strip()] = value
        except FileNotFoundError:
            pass
        except (OSError, UnicodeError) as error:
            raise ConfigurationError('Cannot read the local .env file. Use UTF-8 text.') from error
        values.update({name: environment[name] for name in SETTING_NAMES if name in environment})
        try:
            port = int(values.get('DB_PORT', '3306'))
        except ValueError as error:
            raise ConfigurationError('DB_PORT must be an integer from 1 to 65535.') from error
        return cls(values.get('DB_HOST', '127.0.0.1').strip(), port,
                   values.get('DB_USER', 'root').strip(), values.get('DB_PASSWORD', ''),
                   values.get('DB_NAME', 'restaurant_inventory').strip())
