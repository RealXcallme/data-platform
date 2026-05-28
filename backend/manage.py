#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    manage_dir = os.path.dirname(os.path.abspath(__file__))

    from django.test import runner as _runner
    _original_find_top_level = _runner.find_top_level
    def _patched_find_top_level(top_level):
        result = _original_find_top_level(top_level)
        manage_resolved = os.path.realpath(manage_dir)
        result_resolved = os.path.realpath(result)
        if result_resolved != manage_resolved and manage_resolved.startswith(result_resolved + os.sep):
            return manage_dir
        return result
    _runner.find_top_level = _patched_find_top_level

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
