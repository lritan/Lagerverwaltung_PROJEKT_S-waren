"""Fehler - für Controller"""


class LagerError(Exception):
    """Basisklasse aller fachlichen Fehler."""


class UngueltigeEingabeError(LagerError):
    pass


class DoppelterNameError(LagerError):
    pass


class ProduktNichtGefundenError(LagerError):
    pass


class ZuWenigBestandError(LagerError):
    pass
