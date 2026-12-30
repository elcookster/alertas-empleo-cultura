"""Punto de entrada del sistema de alertas de empleo cultural."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from notifier import send_email_alert
from scraper import collect_all_offers

DATA_FILE = Path(__file__).parent / "data" / "seen_jobs.json"


def load_seen_jobs() -> dict[str, dict[str, str]]:
    """Carga el historial de ofertas ya notificadas."""
    if not DATA_FILE.exists():
        return {}
    try:
        content = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return content.get("seen", {})
    except (json.JSONDecodeError, OSError):
        return {}


def save_seen_jobs(seen: dict[str, dict[str, str]]) -> None:
    """Guarda el historial de ofertas notificadas."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Limitar historial a las 2000 ofertas más recientes para mantener el archivo ligero
    if len(seen) > 2000:
        sorted_items = sorted(seen.items(), key=lambda kv: kv[1].get("first_seen", ""), reverse=True)
        seen = dict(sorted_items[:2000])

    payload = {"seen": seen}
    DATA_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sistema de alertas de empleo cultural en Barcelona.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra las ofertas nuevas por consola sin enviar correo ni modificar seen_jobs.json.",
    )
    parser.add_argument(
        "--force-email",
        action="store_true",
        help="Envía el correo aunque no haya ofertas nuevas (útil para probar la configuración SMTP).",
    )
    args = parser.parse_args()

    print("🔎 Buscando ofertas en fuentes culturales de Barcelona y Cataluña...")
    all_offers, errors = collect_all_offers()
    seen = load_seen_jobs()

    new_offers = [offer for offer in all_offers if offer.id not in seen]

    print(f"✅ Ofertas relevantes encontradas hoy: {len(all_offers)}")
    print(f"🆕 Ofertas nuevas (no enviadas antes): {len(new_offers)}")
    if errors:
        print(f"⚠️ Fuentes con incidencias ({len(errors)}):")
        for err in errors:
            print(f"   - {err}")

    if args.dry_run:
        print("\n--- MODO DRY-RUN (no se envía correo ni se guarda historial) ---")
        for o in new_offers:
            print(f"  [score={o.score}] [{o.source}] {o.title}\n    -> {o.url}")
        return

    if new_offers or args.force_email:
        print("📧 Enviando alerta por correo electrónico...")
        send_email_alert(new_offers, errors)
        print("✉️ Correo enviado correctamente.")

        now_iso = datetime.now(timezone.utc).isoformat()
        for o in new_offers:
            seen[o.id] = {
                "title": o.title,
                "url": o.url,
                "source": o.source,
                "first_seen": now_iso,
            }
        save_seen_jobs(seen)
        print("💾 Historial actualizado en data/seen_jobs.json.")
    else:
        print("ℹ️ No hay ofertas nuevas hoy. No se envía correo.")


if __name__ == "__main__":
    main()
