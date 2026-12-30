"""Ortak ortam: kurulum klasörü, beceriye özel Python paketleri ve tarayıcı yolu."""
import os, shutil, sys
from pathlib import Path

HOME = Path(os.environ.get("EDUMAT_HOME") or Path.home() / ".cache" / "educational-materials")
NM = HOME / "node_modules"
HAZIR = HOME / ".ok-2"
if (HOME / "py").is_dir():
    sys.path.append(str(HOME / "py"))  # sistemdeki paket varsa önce o kullanılır


def tarayici():
    """Kurulu Chrome/Chromium yolu; yoksa None (Playwright'ın kendi tarayıcısı denenir)."""
    secili = os.environ.get("EDUMAT_CHROME")
    if secili:
        if not Path(secili).is_file():
            raise SystemExit(f"EDUMAT_CHROME dosyası yok: {secili}")
        return secili
    for ad in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(ad):
            return shutil.which(ad)
    program = [os.environ.get(k, "") for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    adaylar = ["/opt/pw-browsers/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    adaylar += [os.path.join(p, r"Google\Chrome\Application\chrome.exe") for p in program if p]
    return next((a for a in adaylar if Path(a).is_file()), None)


def baslat(p):
    """Playwright tarayıcısını başlatır; bulunamazsa ne yapılacağını söyler."""
    yol = tarayici()
    try:
        return p.chromium.launch(executable_path=yol) if yol else p.chromium.launch()
    except Exception as e:
        py = f'PYTHONPATH="{HOME / "py"}" ' if (HOME / "py").is_dir() else ""
        raise SystemExit(f"Tarayıcı başlatılamadı ({str(e).splitlines()[0]}). Chrome kurun, EDUMAT_CHROME ile yolunu verin "
                         f"ya da şunu çalıştırın: {py}python3 -m playwright install chromium")
