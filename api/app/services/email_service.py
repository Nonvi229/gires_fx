import logging
from html import escape
from app.core.config import settings
from app.core.email import send_email

logger = logging.getLogger(__name__)


def send_verification_email(to: str, code: str) -> None:
    # DEV : affiche le code dans le terminal.
    # PROD : branche ici SMTP ou un service (Resend, SendGrid, Brevo...) et supprime ce print.
    send_email(to, "Code de vérification GIRES FX", f"Votre code de vérification est : {code}")
    print(f"[EMAIL] Code de vérification pour {to} : {code}")


def send_already_registered_email(to: str) -> None:
    # DEV : affichage dans le terminal.
    # PROD : « Vous avez déjà un compte GIRES FX. Connectez-vous, ou réinitialisez
    # votre mot de passe si vous l'avez oublié », avec les liens /login et /forgot-password.
    send_email(to, "Compte GIRES FX existant", f"Vous avez déjà un compte GIRES FX. Connectez-vous, ou réinitialisez votre mot de passe si vous l'avez oublié.")
    print(f"[EMAIL] {to} a déjà un compte : rappel connexion / mot de passe oublié")


def _login_url() -> str:
    base = getattr(settings, "frontend_origin", "http://localhost:5173")
    return f"{base.rstrip('/')}/login"


def send_welcome_email(to: str, name: str) -> None:
    """Mail de bienvenue après activation du compte. N'échoue jamais."""
    url = _login_url()
    text = (
        f"Bonjour {name},\n\n"
        "Bienvenue sur GIRES FX ! Votre compte est activé.\n\n"
        "GIRES FX est une simulation : vous tradez avec un capital virtuel, "
        "aucun argent réel n'est utilisé.\n\n"
        f"Connectez-vous ici : {url}\n\n"
        "À très bientôt,\nL'équipe GIRES FX"
    )
    page = (
        '<div style="font-family:Arial,sans-serif;max-width:480px;margin:auto;color:#10203a">'
        f"<h2>Bienvenue, {escape(name)} !</h2>"
        "<p>Votre compte GIRES FX est activé.</p>"
        "<p>GIRES FX est une <b>simulation</b> : vous tradez avec un capital virtuel, "
        "aucun argent réel n'est utilisé.</p>"
        f'<p><a href="{escape(url, quote=True)}" style="display:inline-block;padding:10px 22px;'
        'background:#0a1324;color:#fff;border-radius:8px;text-decoration:none">Se connecter</a></p>'
        "<p>À très bientôt,<br>L'équipe GIRES FX</p></div>"
    )
    try:
        send_email(to, "Bienvenue sur GIRES FX", text, html=page)
    except Exception:
        logger.exception("Échec de l'envoi du mail de bienvenue à %s", to)