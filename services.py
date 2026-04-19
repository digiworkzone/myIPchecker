import xbmc
import xbmcaddon

ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo("id")
MONITOR = xbmc.Monitor()


def log(message, level=xbmc.LOGINFO):
    xbmc.log(f"[{ADDON_ID}] {message}", level)


def run_startup_dialog():
    if not ADDON.getSettingBool("autostart"):
        log("Autostart disabled; skipping startup dialog")
        return

    if MONITOR.waitForAbort(5):
        return

    log("Launching startup dialog via RunAddon")
    xbmc.executebuiltin(f'RunAddon({ADDON_ID})')


if __name__ == "__main__":
    run_startup_dialog()
