"""Local-only user-defined mail suffixes. No accounts or network access."""
import json
import os
from pathlib import Path
import re
import tempfile

DEFAULT_MAIL_SUFFIXES = (
    "@gmail.com", "@outlook.fr", "@outlook.com", "@hotmail.fr",
    "@hotmail.com", "@live.fr", "@orange.fr", "@wanadoo.fr",
    "@free.fr", "@sfr.fr", "@laposte.net", "@yahoo.fr",
    "@yahoo.com", "@icloud.com", "@proton.me",
)
MAX_CUSTOM_DOMAINS = 5
_DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")

def normalize_custom_domains(values):
    if not isinstance(values, (list, tuple)):
        raise ValueError("Liste de domaines invalide.")
    result = []
    for value in values:
        if not isinstance(value, str):
            raise ValueError("Domaine invalide.")
        value = value.strip().lower().removeprefix("@")
        if not value:
            continue
        if len(value) > 60 or not _DOMAIN.fullmatch(value):
            raise ValueError("Saisissez uniquement un domaine, par exemple @exemple.fr.")
        suffix = "@" + value
        if suffix not in DEFAULT_MAIL_SUFFIXES and suffix not in result:
            result.append(suffix)
        if len(result) > MAX_CUSTOM_DOMAINS:
            raise ValueError("Ajoutez au maximum cinq domaines personnalisés.")
    return result

def mail_suffixes(custom=()):
    # Gmail first, followed by the user's own domains.
    return (DEFAULT_MAIL_SUFFIXES[0], *normalize_custom_domains(custom), *DEFAULT_MAIL_SUFFIXES[1:])

def custom_domains_path(settings_path):
    return Path(settings_path).with_name("mail_domains.json")

def load_custom_domains(settings_path):
    path = custom_domains_path(settings_path)
    try:
        if path.stat().st_size > 8192:
            return []
        return normalize_custom_domains(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, UnicodeError):
        return []

def save_custom_domains(settings_path, values):
    domains = normalize_custom_domains(values)
    path = custom_domains_path(settings_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".mail-domains-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(domains, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return domains
