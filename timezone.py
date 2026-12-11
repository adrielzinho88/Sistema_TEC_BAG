"""Utilitário de fuso horário - America/Sao_Paulo (Brasília)"""
from datetime import datetime, date, timezone, timedelta

# Fuso horário de Brasília (UTC-3)
FUSO_BRASILIA = timezone(timedelta(hours=-3))


def agora():
    """Retorna datetime atual no fuso de Brasília"""
    return datetime.now(FUSO_BRASILIA).replace(tzinfo=None)


def hoje():
    """Retorna date atual no fuso de Brasília"""
    return datetime.now(FUSO_BRASILIA).date()
