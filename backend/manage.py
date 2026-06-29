#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    # Default to development settings for local manage.py use. Production
    # deployments set DJANGO_SETTINGS_MODULE=config.settings.production
    # explicitly (see config/wsgi.py).
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you in the right virtualenv "
            "(backend/.venv) and is it installed?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
