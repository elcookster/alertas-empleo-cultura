"""Scraper y lector RSS para recopilar ofertas de empleo cultural."""

from __future__ import annotations

import hashlib
import re
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from config import (
    HIGH_RELEVANCE_KEYWORDS,
    MEDIUM_RELEVANCE_KEYWORDS,
    MIN_RELEVANCE_SCORE,
    NEGATIVE_KEYWORDS,
    SOURCES,
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; AlertasEmpleoCulturaBot/1.0; "
        "+https://github.com)"
    ),
    "Accept-Language": "ca-ES,ca;q=0.9,es-ES;q=0.8,es;q=0.7,en;q=0.5",
}

REQUEST_TIMEOUT = 20

# Textos genéricos de navegación o legales que debemos ignorar al analizar páginas HTML
IGNORED_LINK_TEXTS = {
    "inici",
    "inicio",
    "home",
    "contacte",
    "contacto",
    "avis legal",
    "aviso legal",
    "privacitat",
    "privacidad",
    "cookies",
    "politica de cookies",
    "politica de privacitat",
    "mapa web",
    "transparencia",
    "transparència",
    "accedir",
    "iniciar sessio",
    "facebook",
    "instagram",
    "twitter",
    "linkedin",
    "youtube",
    "ca",
    "es",
    "en",
    "catala",
    "castellano",
    "english",
    "treballa amb nosaltres",
    "trabaja con nosotros",
}


@dataclass
class JobOffer:
    """Representa una oferta de empleo detectada."""

    id: str
    title: str
    url: str
    source: str
    score: int
    matched_keywords: list[str] = field(default_factory=list)
    snippet: str = ""


def normalize_text(text: str) -> str:
    """Normaliza texto: minúsculas, sin saltos de línea extra y sin tildes para comparar."""
    text = re.sub(r"\s+", " ", text or "").strip().lower()
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def make_job_id(url: str, title: str) -> str:
    """Genera un identificador estable para evitar duplicados."""
    parsed = urlparse(url)
    clean_url = f"{parsed.netloc}{parsed.path}".rstrip("/").lower()
    if parsed.query and "news.google.com" not in parsed.netloc:
        clean_url = f"{clean_url}?{parsed.query}"
    # Para enlaces de Google News RSS, el título es más estable que la URL de redirección
    key = normalize_text(title) if "news.google.com" in parsed.netloc else clean_url
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def score_offer(title: str, snippet: str = "") -> tuple[int, list[str]]:
    """Calcula la puntuación de relevancia de una oferta según el perfil."""
    combined = normalize_text(f"{title} {snippet}")

    for neg in NEGATIVE_KEYWORDS:
        if normalize_text(neg) in combined:
            return -1, []

    score = 0
    matched: list[str] = []

    for kw in HIGH_RELEVANCE_KEYWORDS:
        if normalize_text(kw) in combined:
            score += 3
            if kw not in matched:
                matched.append(kw)

    for kw in MEDIUM_RELEVANCE_KEYWORDS:
        if normalize_text(kw) in combined:
            score += 1
            if kw not in matched:
                matched.append(kw)

    return score, matched[:6]


def unwrap_google_redirect(url: str) -> str:
    """Extrae la URL real cuando Google Alerts envuelve el enlace en google.com/url."""
    parsed = urlparse(url)
    if "google.com" in parsed.netloc and parsed.path == "/url":
        params = parse_qs(parsed.query)
        target = params.get("url") or params.get("q")
        if target:
            return target[0]
    return url


def fetch_rss_source(source: dict[str, Any]) -> list[JobOffer]:
    """Obtiene ofertas desde un feed RSS 2.0 o Atom (incluidos Google Alerts)."""
    resp = requests.get(source["url"], headers=HEADERS, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()

    root = ET.fromstring(resp.content)
    offers: list[JobOffer] = []

    raw_entries: list[tuple[str, str, str]] = []

    # 1) Formato RSS 2.0 (<item>)
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        description = (item.findtext("description") or "").strip()
        raw_entries.append((title, link, description))

    # 2) Formato Atom (<entry>, usado por Google Alerts)
    atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//atom:entry", atom_ns) + root.findall(".//entry"):
        title_el = entry.find("atom:title", atom_ns) or entry.find("title")
        link_el = entry.find("atom:link", atom_ns) or entry.find("link")
        content_el = (
            entry.find("atom:content", atom_ns)
            or entry.find("atom:summary", atom_ns)
            or entry.find("content")
            or entry.find("summary")
        )
        title = (title_el.text or "").strip() if title_el is not None else ""
        link = (link_el.attrib.get("href", "") or (link_el.text or "")).strip() if link_el is not None else ""
        description = (content_el.text or "").strip() if content_el is not None else ""
        raw_entries.append((title, link, description))

    for raw_title, raw_link, description in raw_entries:
        title = BeautifulSoup(raw_title, "html.parser").get_text(" ", strip=True)
        link = unwrap_google_redirect(raw_link)
        if not title or not link:
            continue

        clean_snippet = BeautifulSoup(description, "html.parser").get_text(" ", strip=True)[:240]

        score, matched = score_offer(title, clean_snippet)
        if score >= MIN_RELEVANCE_SCORE:
            offers.append(
                JobOffer(
                    id=make_job_id(link, title),
                    title=title,
                    url=link,
                    source=source["name"],
                    score=score,
                    matched_keywords=matched,
                    snippet=clean_snippet,
                )
            )

    return offers


def fetch_html_source(source: dict[str, Any]) -> list[JobOffer]:
    """Extrae posibles ofertas de empleo de una página web pública."""
    resp = requests.get(source["url"], headers=HEADERS, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Eliminar elementos de navegación y pie de página para reducir ruido
    for tag in soup.find_all(["nav", "header", "footer", "script", "style", "noscript"]):
        tag.decompose()

    main_area = soup.find("main") or soup.find("article") or soup.body or soup
    offers: list[JobOffer] = []
    seen_local: set[str] = set()

    for a_tag in main_area.find_all("a", href=True):
        href = a_tag["href"].strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue

        full_url = urljoin(source["url"], href)
        raw_title = re.sub(r"\s+", " ", a_tag.get_text(" ", strip=True)).strip()

        # Si el enlace dice "Més informació" o similar, intentar leer el título del contenedor padre
        norm_title = normalize_text(raw_title)
        if len(raw_title) < 12 or norm_title in {
            "mes informacio",
            "mas informacion",
            "ver oferta",
            "veure oferta",
            "llegir mes",
            "leer mas",
            "descarregar",
            "descargar",
            "bases",
            "pdf",
        }:
            parent = a_tag.find_parent(["article", "li", "div", "tr", "section"])
            if parent:
                heading = parent.find(["h1", "h2", "h3", "h4", "strong"])
                if heading:
                    raw_title = re.sub(r"\s+", " ", heading.get_text(" ", strip=True)).strip()

        if len(raw_title) < 10 or len(raw_title) > 220:
            continue

        if normalize_text(raw_title) in IGNORED_LINK_TEXTS:
            continue

        # Contexto del contenedor padre para mejorar la puntuación
        snippet = ""
        parent = a_tag.find_parent(["article", "li", "div", "tr"])
        if parent:
            snippet = re.sub(r"\s+", " ", parent.get_text(" ", strip=True))[:240]

        score, matched = score_offer(raw_title, snippet)
        if score < MIN_RELEVANCE_SCORE:
            continue

        job_id = make_job_id(full_url, raw_title)
        if job_id in seen_local:
            continue
        seen_local.add(job_id)

        offers.append(
            JobOffer(
                id=job_id,
                title=raw_title,
                url=full_url,
                source=source["name"],
                score=score,
                matched_keywords=matched,
                snippet="" if snippet == raw_title else snippet,
            )
        )

    return offers


def collect_all_offers() -> tuple[list[JobOffer], list[str]]:
    """Recorre todas las fuentes configuradas y devuelve (ofertas, errores)."""
    all_offers: dict[str, JobOffer] = {}
    errors: list[str] = []

    for source in SOURCES:
        try:
            if source["type"] == "rss":
                found = fetch_rss_source(source)
            else:
                found = fetch_html_source(source)

            for offer in found:
                # Quedarse con la versión de mayor puntuación si se repite en varias fuentes
                if offer.id not in all_offers or offer.score > all_offers[offer.id].score:
                    all_offers[offer.id] = offer
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{source['name']}: {exc}")

    sorted_offers = sorted(all_offers.values(), key=lambda x: (-x.score, x.source, x.title))
    return sorted_offers, errors
