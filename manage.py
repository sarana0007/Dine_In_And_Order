#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DineIn_And_Order.settings')

    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        # If the default runserver command is used without a host/port,
        # bind to all interfaces so local network devices can access it.
        positional_args = [a for a in sys.argv[2:] if not a.startswith('-')]
        if not positional_args:
            sys.argv.insert(2, '0.0.0.0:8000')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
