"""
Descargador de videos de YouTube en formato MP4
Requisito: pip install yt-dlp
"""

import yt_dlp
import os
import sys


def descargar_video(url: str, carpeta_destino: str = ".") -> None:
    """
    Descarga un video de YouTube en la mejor calidad MP4 disponible.

    Args:
        url: URL del video de YouTube.
        carpeta_destino: Carpeta donde se guardará el video (por defecto: directorio actual).
    """
    os.makedirs(carpeta_destino, exist_ok=True)

    opciones = {
        # Mejor video MP4 + mejor audio, fusionados en un único archivo MP4
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(carpeta_destino, "%(title)s.%(ext)s"),
        "noplaylist": True,          # Solo descarga el video, no la lista completa
        "progress_hooks": [_hook_progreso],
        # --- Mitigaciones para el error "HTTP 403: Forbidden" ---
        "retries": 10,               # Reintenta la petición varias veces
        "fragment_retries": 10,      # Reintenta cada fragmento
        # Prueba varios "player clients" de YouTube; algunos evitan el bloqueo 403
        "extractor_args": {
            "youtube": {"player_client": ["android", "web", "tv"]}
        },
    }

    # Si defines la variable de entorno YT_COOKIES_BROWSER (p.ej. "chrome",
    # "firefox", "edge"), yt-dlp usará las cookies de ese navegador. Esto
    # resuelve los 403 causados por anti-bot, edad restringida o sesión.
    navegador_cookies = os.environ.get("YT_COOKIES_BROWSER")
    if navegador_cookies:
        opciones["cookiesfrombrowser"] = (navegador_cookies,)

    print(f"\n🔍 Obteniendo información del video...")
    with yt_dlp.YoutubeDL(opciones) as ydl:
        info = ydl.extract_info(url, download=False)
        titulo = info.get("title", "video")
        duracion = info.get("duration", 0)
        minutos, segundos = divmod(duracion, 60)

        print(f"📹 Título   : {titulo}")
        print(f"⏱  Duración : {minutos}m {segundos}s")
        print(f"📁 Destino  : {os.path.abspath(carpeta_destino)}\n")

        ydl.download([url])

    print(f"\n✅ Descarga completada: {titulo}.mp4")


def _hook_progreso(d: dict) -> None:
    """Muestra el progreso de la descarga en la consola."""
    if d["status"] == "downloading":
        pct = d.get("_percent_str", "?%").strip()
        vel = d.get("_speed_str", "?").strip()
        eta = d.get("_eta_str", "?").strip()
        print(f"\r  ⬇  {pct}  |  Velocidad: {vel}  |  ETA: {eta}   ", end="", flush=True)
    elif d["status"] == "finished":
        print(f"\r  ✔  Descarga del fragmento finalizada, procesando...          ")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        # Modo interactivo si no se pasa argumento
        url = input("Ingresa la URL del video de YouTube: ").strip()
        carpeta = input("Carpeta de destino (Enter para usar la actual): ").strip() or "."
    else:
        url = sys.argv[1]
        carpeta = sys.argv[2] if len(sys.argv) > 2 else "."

    descargar_video(url, carpeta)