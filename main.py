# START
# Lagerverwaltungsprogramm

import sys
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
for unterordner in ("Model_Ritan", "View_Strohmayer", "Controller_Novak"):
    sys.path.insert(0, str(ORDNER / unterordner))

from PySide6.QtWidgets import QApplication

from controller import LagerController
from lager_model import LagerModel
from tab_zugriff import ProductRepository
from ui import MainWindow

# immmer lager.db vom model, egal von wo
DB_DATEI = ORDNER / "Model_Ritan" / "lager.db"


def model_laden():
    return LagerModel(repo=ProductRepository(str(DB_DATEI)))


def main():
    app = QApplication(sys.argv)
    fenster = MainWindow()

    controller = LagerController(fenster, model_laden)
    if controller.starten():
        controller.signale_verbinden()
    app.aboutToQuit.connect(controller.beenden)   # vor dem schließen db sauber zumachen

    fenster.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
