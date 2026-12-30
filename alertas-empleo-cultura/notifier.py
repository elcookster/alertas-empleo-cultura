"""Envío de alertas por correo electrónico (HTML + texto plano) vía SMTP."""

from __future__ import annotations

import html
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from config import NATIVE_ALERT_LINKS
from scraper import JobOffer


def build_email_content(
    offers: list[JobOffer],
    errors: list[str],
) -> tuple[str, str, str]:
    """Construye asunto, cuerpo en texto plano y cuerpo en HTML."""
    today = datetime.now().strftime("%d/%m/%Y")
    count = len(offers)
    subject = (
        f"🎨 {count} nueva{'s' if count != 1 else ''} oferta{'s' if count != 1 else ''} "
        f"cultural{'es' if count != 1 else ''} en Barcelona ({today})"
        if count > 0
        else f"🎨 Resumen diario de empleo cultural ({today}) — Sin novedades"
    )

    high_priority = [o for o in offers if o.score >= 5]
    other_offers = [o for o in offers if o.score < 5]

    # --- Texto plano ---
    plain_lines = [
        f"Resumen de ofertas culturales nuevas ({today})",
        "=" * 50,
        "",
    ]
    if not offers:
        plain_lines.append("Hoy no se han detectado ofertas nuevas en las fuentes vigiladas.")
    else:
        for o in offers:
            kws = ", ".join(o.matched_keywords)
            plain_lines.append(f"- [{o.source}] {o.title}")
            plain_lines.append(f"  Enlace: {o.url}")
            if kws:
                plain_lines.append(f"  Palabras clave: {kws}")
            plain_lines.append("")

    plain_lines.append("Accesos rápidos (LinkedIn, InfoJobs, Indeed, CIDO):")
    for label, link in NATIVE_ALERT_LINKS:
        plain_lines.append(f"- {label}: {link}")

    plain_body = "\n".join(plain_lines)

    # --- HTML ---
    def render_offer_card(o: JobOffer) -> str:
        safe_title = html.escape(o.title)
        safe_source = html.escape(o.source)
        safe_url = html.escape(o.url, quote=True)
        badges = " ".join(
            f'<span style="display:inline-block;background:#f3efe6;color:#6b5324;'
            f'font-size:11px;padding:2px 8px;border-radius:12px;margin-right:4px;">'
            f"{html.escape(kw)}</span>"
            for kw in o.matched_keywords
        )
        return f"""
        <div style="border:1px solid #e5e7eb;border-left:4px solid #b58d3d;border-radius:6px;padding:12px 14px;margin-bottom:12px;background:#ffffff;">
          <div style="font-size:12px;color:#6b7280;margin-bottom:4px;">{safe_source}</div>
          <a href="{safe_url}" style="font-size:15px;font-weight:600;color:#111827;text-decoration:none;">
            {safe_title}
          </a>
          <div style="margin-top:8px;">{badges}</div>
          <div style="margin-top:8px;">
            <a href="{safe_url}" style="font-size:13px;color:#8a6520;font-weight:600;text-decoration:underline;">
              Ver oferta →
            </a>
          </div>
        </div>
        """

    sections_html = ""
    if not offers:
        sections_html = (
            '<p style="color:#4b5563;">Hoy no se han detectado ofertas nuevas en las fuentes vigiladas.</p>'
        )
    else:
        if high_priority:
            sections_html += (
                '<h3 style="color:#1f2937;border-bottom:1px solid #e5e7eb;padding-bottom:6px;">'
                f"⭐ Alta afinidad ({len(high_priority)})</h3>"
                + "".join(render_offer_card(o) for o in high_priority)
            )
        if other_offers:
            sections_html += (
                '<h3 style="color:#1f2937;border-bottom:1px solid #e5e7eb;padding-bottom:6px;margin-top:20px;">'
                f"📌 Otras ofertas culturales ({len(other_offers)})</h3>"
                + "".join(render_offer_card(o) for o in other_offers)
            )

    native_links_html = "".join(
        f'<li style="margin-bottom:6px;"><a href="{html.escape(url, quote=True)}" '
        f'style="color:#1d4ed8;text-decoration:none;">{html.escape(label)}</a></li>'
        for label, url in NATIVE_ALERT_LINKS
    )

    errors_html = ""
    if errors:
        err_items = "".join(f"<li>{html.escape(e)}</li>" for e in errors)
        errors_html = f"""
        <div style="margin-top:20px;padding:10px;background:#fef2f2;border-radius:6px;font-size:12px;color:#991b1b;">
          <strong>Fuentes con incidencias hoy ({len(errors)}):</strong>
          <ul style="margin:6px 0 0 18px;padding:0;">{err_items}</ul>
        </div>
        """

    html_body = f"""
    <html>
      <body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f9fafb;padding:20px;margin:0;">
        <div style="max-width:640px;margin:0 auto;background:#ffffff;border-radius:10px;overflow:hidden;border:1px solid #e5e7eb;">
          <div style="background:#1c2431;color:#ffffff;padding:20px 24px;border-bottom:4px solid #b58d3d;">
            <h2 style="margin:0;font-size:20px;">Alertas de Empleo · Arte y Patrimonio</h2>
            <p style="margin:6px 0 0 0;font-size:13px;color:#d1d5db;">
              Barcelona y Maresme · {today}
            </p>
          </div>
          <div style="padding:20px 24px;">
            {sections_html}
            <div style="margin-top:24px;padding:14px;background:#f3f4f6;border-radius:8px;">
              <div style="font-size:13px;font-weight:600;color:#1f2937;margin-bottom:8px;">
                🔎 Revisión rápida en portales externos
              </div>
              <ul style="margin:0;padding-left:18px;font-size:13px;">
                {native_links_html}
              </ul>
            </div>
            {errors_html}
          </div>
        </div>
      </body>
    </html>
    """

    return subject, plain_body, html_body


def send_email_alert(offers: list[JobOffer], errors: list[str]) -> None:
    """Envía el correo usando las credenciales SMTP configuradas en variables de entorno."""
    smtp_host = os.environ.get("SMTP_HOST", "").strip() or "smtp.gmail.com"
    smtp_port = int(os.environ.get("SMTP_PORT", "").strip() or "587")
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_password = os.environ.get("SMTP_PASSWORD", "").strip()
    email_to = os.environ.get("EMAIL_TO", "").strip() or "carlarubiomorales2@gmail.com"

    if not smtp_user or not smtp_password:
        raise RuntimeError(
            "Faltan las variables de entorno SMTP_USER y/o SMTP_PASSWORD. "
            "Configúralas en GitHub Secrets o en tu entorno local."
        )

    subject, plain_body, html_body = build_email_content(offers, errors)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"Alertas Empleo Cultura <{smtp_user}>"
    msg["To"] = email_to
    msg.attach(MIMEText(plain_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    recipients = [addr.strip() for addr in email_to.split(",") if addr.strip()]

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(smtp_user, smtp_password)
        server.sendmail(smtp_user, recipients, msg.as_string())
