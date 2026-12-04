import argparse
import shutil
import subprocess
import sys


def command_version(command):
    if shutil.which(command) is None:
        return 'not found on PATH'
    result = subprocess.run([command, '--version'], capture_output=True, text=True, timeout=5)
    return result.stdout.strip() or result.stderr.strip() or f'exit code {result.returncode}'


def main():
    parser = argparse.ArgumentParser(description='Check the foundation runtime and optional MySQL connection.')
    parser.add_argument('--connect', action='store_true', help='Check the configured server and selected schema.')
    args = parser.parse_args()
    print(f'Python: {sys.version.split()[0]}')
    ready = True
    try:
        import tkinter as tk

        interpreter = tk.Tcl()
        print(f'Tcl: {interpreter.call("info", "patchlevel")}; Tk: {tk.TkVersion}')
    except (ImportError, RuntimeError) as error:
        print(f'Tkinter unavailable: {error}')
        ready = False
    try:
        import mysql.connector

        print(f'mysql-connector-python: {mysql.connector.__version__}')
    except ImportError:
        print('mysql-connector-python is missing. Install requirements.txt.')
        ready = False

    for command in ('mysql', 'mysqld', 'git'):
        try:
            print(f'{command}: {command_version(command)}')
        except (OSError, subprocess.TimeoutExpired) as error:
            print(f'{command}: version check failed ({error})')

    if args.connect and ready:
        from config.settings import ConfigurationError, Settings
        from database.connection import Database, DatabaseConnectionError
        from scripts.init_database import InitializationError, check_version

        try:
            settings = Settings.load()
            with Database(settings).cursor() as cursor:
                version = check_version(cursor)
            print(f'MySQL connection: {version}, schema {settings.database}')
        except (ConfigurationError, DatabaseConnectionError, InitializationError, mysql.connector.Error) as error:
            print(f'MySQL check failed: {error}')
            return 1
    elif not args.connect:
        print('MySQL connection: not checked. Pass --connect to test the configured schema.')
    return 0 if ready else 1


if __name__ == '__main__':
    raise SystemExit(main())
