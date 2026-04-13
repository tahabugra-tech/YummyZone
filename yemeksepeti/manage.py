#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import webbrowser
import threading
import time


def open_dashboard():
    """Server açıldıktan biraz sonra dashboard sayfasını aç."""
    # Serverın başlaması için kısa bir gecikme (0.5 saniye)
    time.sleep(0.5)
    url = "http://127.0.0.1:8000/order/dashboard/"
    webbrowser.open(url)


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yemeksepeti.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Eğer runserver komutu çalıştırılıyorsa, dashboardu otomatik aç
    if len(sys.argv) > 1 and sys.argv[1] == "runserver":
        threading.Thread(target=open_dashboard).start()

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
