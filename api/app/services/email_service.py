import logging
from html import escape

from app.core.config import settings
from app.core.email import send_email

logger = logging.getLogger(__name__)


def _base_url() -> str:
    return getattr(settings, "frontend_url", "http://localhost:5173").rstrip("/")


def _button(label: str, url: str, primary: bool = True) -> str:
    bg, color, border = ("#0a1324", "#ffffff", "#0a1324") if primary else ("#ffffff", "#0a1324", "#c9d6ec")
    return (
        f'<a href="{escape(url, quote=True)}" style="display:inline-block;padding:10px 22px;'
        f"margin:0 8px 8px 0;background:{bg};color:{color};border:1px solid {border};"
        f'border-radius:8px;text-decoration:none;font-weight:600">{escape(label)}</a>'
    )


def _layout(title: str, body_html: str, buttons_html: str = "") -> str:
    """Gabarit commun des mails : styles en ligne, compatible avec les clients mail."""
    return (
        '<div style="background:#f3f6fb;padding:24px 12px;font-family:Arial,sans-serif">'
        '<div style="max-width:480px;margin:auto;background:#ffffff;border-radius:12px;'
        'padding:28px;color:#10203a;line-height:1.5">'
        '<div style="font-size:13px;letter-spacing:.2em;color:#5b7bb0;font-weight:700">GIRES FX</div>'
        f'<h2 style="margin:12px 0 16px">{escape(title)}</h2>'
        f"{body_html}"
        f'<div style="margin-top:20px">{buttons_html}</div>'
        "</div></div>"
    )


def send_verification_email(to: str, code: str) -> None:
    minutes = settings.code_expire_minutes
    text = (
        "Bonjour,\n\n"
        f"Votre code de vérification GIRES FX est : {code}\n\n"
        f"Il expire dans {minutes} minutes. Ne le communiquez à personne.\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, ignorez ce message."
    )
    body = (
        "<p>Voici votre code de vérification :</p>"
        '<p style="margin:16px 0;padding:14px;text-align:center;background:#eef3fb;border-radius:10px;'
        'font-family:Consolas,monospace;font-size:32px;font-weight:700;letter-spacing:10px;color:#0a1324">'
        f"{escape(code)}</p>"
        f"<p>Il expire dans <b>{minutes} minutes</b>. Ne le communiquez à personne.</p>"
        '<p style="color:#7a8aa6;font-size:13px">Si vous n\'êtes pas à l\'origine de cette demande, '
        "ignorez ce message.</p>"
    )
    send_email(to, "Code de vérification GIRES FX", text, html=_layout("Vérifiez votre adresse", body))
    # DEV : affiche le code dans le terminal. À supprimer en production.
    print(f"[EMAIL] Code de vérification pour {to} : {code}")


def send_already_registered_email(to: str) -> None:
    login_url, reset_url = f"{_base_url()}/login", f"{_base_url()}/forgot-password"
    text = (
        "Bonjour,\n\n"
        "Quelqu'un a tenté de créer un compte GIRES FX avec cette adresse, "
        "mais vous avez déjà un compte.\n\n"
        f"Connectez-vous : {login_url}\n"
        f"Mot de passe oublié : {reset_url}\n\n"
        "Si ce n'était pas vous, ignorez ce message : votre compte n'a pas été modifié."
    )
    body = (
        "<p>Une inscription a été tentée avec cette adresse, mais <b>vous avez déjà un compte</b> "
        "GIRES FX.</p>"
        '<p style="color:#7a8aa6;font-size:13px">Si ce n\'était pas vous, ignorez ce message : '
        "votre compte n'a pas été modifié.</p>"
    )
    buttons = _button("Se connecter", login_url) + _button("Mot de passe oublié", reset_url, primary=False)
    send_email(to, "Compte GIRES FX existant", text, html=_layout("Vous avez déjà un compte", body, buttons))
    # DEV : affichage dans le terminal. À supprimer en production.
    print(f"[EMAIL] {to} a déjà un compte : rappel connexion / mot de passe oublié")


def send_welcome_email(to: str, name: str) -> None:
    """Mail de bienvenue après activation du compte. N'échoue jamais."""
    url = f"{_base_url()}/login"
    text = (
        f"Bonjour {name},\n\n"
        "Bienvenue sur GIRES FX ! Votre compte est activé.\n\n"
        "GIRES FX est une application qui vous permet d'automatiser vos prises de positions en trading d'indices synthétiques.\n\n"
        f"Connectez-vous ici : {url}\n\n"
        "À très bientôt,\nL'équipe GIRES FX"
    )
    body = (
        "<p>Votre compte GIRES FX est activé.</p>"
        "<p>À très bientôt,<br>L'équipe GIRES FX</p>"
    )
    try:
        send_email(
            to, "Bienvenue sur GIRES FX", text,
            html=_layout(f"Bienvenue, {name} !", body, _button("Se connecter", url)),
        )
    except Exception:
        logger.exception("Échec de l'envoi du mail de bienvenue à %s", to)