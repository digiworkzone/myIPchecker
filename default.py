import json
import sys
import urllib.error
import urllib.request

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin

ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo("id")
ADDON_NAME = ADDON.getAddonInfo("name")
MONITOR = xbmc.Monitor()
REQUEST_TIMEOUT = 1.5

IPV4_ENDPOINT = "https://api.ipify.org?format=json"
IP_GEO_ENDPOINT = "https://ipwho.is/{ip}"
FALLBACK_ENDPOINTS = (
    "https://ipwho.is/",
    "http://ip-api.com/json/?fields=query,city,regionName,country,isp,status",
)


def log(message, level=xbmc.LOGINFO):
    xbmc.log(f"[{ADDON_ID}] {message}", level)


def parse_ipwhois(payload):
    if not payload.get("success", True):
        return None

    connection = payload.get("connection") or {}
    return {
        "ip": payload.get("ip", "Unknown"),
        "city": payload.get("city", "Unknown"),
        "region": payload.get("region", "Unknown"),
        "country": payload.get("country", "Unknown"),
        "isp": connection.get("isp", "Unknown"),
    }


def parse_ip_api(payload):
    if payload.get("status") != "success":
        return None

    return {
        "ip": payload.get("query", "Unknown"),
        "city": payload.get("city", "Unknown"),
        "region": payload.get("regionName", "Unknown"),
        "country": payload.get("country", "Unknown"),
        "isp": payload.get("isp", "Unknown"),
    }


def request_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"{ADDON_ID}/{ADDON.getAddonInfo('version')}",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def get_public_ipv4():
    payload = request_json(IPV4_ENDPOINT)
    ip_address = payload.get("ip")
    if not ip_address:
        return None
    return ip_address


def get_ipv4_info():
    ipv4_address = get_public_ipv4()
    if not ipv4_address:
        return None

    payload = request_json(IP_GEO_ENDPOINT.format(ip=ipv4_address))
    info = parse_ipwhois(payload)
    if info:
        info["ip"] = ipv4_address
    return info


def get_ip_info():
    parsers = {
        "https://ipwho.is/": parse_ipwhois,
        "http://ip-api.com/json/?fields=query,city,regionName,country,isp,status": parse_ip_api,
    }

    try:
        info = get_ipv4_info()
        if info:
            log(f"Fetched IPv4 data successfully for {info['ip']}")
            return info
        log("IPv4 lookup returned no data; falling back to default IP detection", xbmc.LOGWARNING)
    except urllib.error.URLError as exc:
        log(f"Network error while requesting IPv4 address: {exc}", xbmc.LOGERROR)
    except Exception as exc:
        log(f"Unexpected error while requesting IPv4 address: {exc}", xbmc.LOGERROR)

    for url in FALLBACK_ENDPOINTS:
        try:
            payload = request_json(url)
            info = parsers[url](payload)
            if info:
                log(f"Fetched IP data successfully from {url}")
                return info
            log(f"IP service returned an unsuccessful response from {url}", xbmc.LOGWARNING)
        except urllib.error.URLError as exc:
            log(f"Network error while requesting {url}: {exc}", xbmc.LOGERROR)
        except Exception as exc:
            log(f"Unexpected error while requesting {url}: {exc}", xbmc.LOGERROR)

    return None


def show_dialog():
    dialog = xbmcgui.Dialog()
    progress = xbmcgui.DialogProgress()
    progress.create(ADDON_NAME, "Loading IP information...")

    info = None
    try:
        progress.update(25, "Checking public IP address...")
        info = get_ip_info()
    finally:
        progress.close()

    while not MONITOR.abortRequested():
        if info:
            heading = f"IP: {info['ip']}"
            lines = [
                f"City:    {info['city']}, {info['region']}",
                f"Country: {info['country']}",
                f"ISP:     {info['isp']}",
            ]
        else:
            heading = "My IP Checker"
            lines = ["Unable to fetch IP info. Check the Kodi log for details."]

        choice = dialog.select(heading, lines + ["Refresh", "Close"])
        refresh_index = len(lines)

        if choice == refresh_index:
            log("User requested an IP info refresh")
            info = get_ip_info()
        elif choice in (refresh_index + 1, -1):
            log("Dialog closed")
            break


def finish_plugin_listing():
    if len(sys.argv) < 2:
        return False

    try:
        handle = int(sys.argv[1])
    except (TypeError, ValueError):
        return False

    # Program add-ons can be launched through the plugin entrypoint.
    # Close the directory handle cleanly after showing the dialog so Kodi
    # doesn't leave the user on a blank, half-open listing.
    xbmcplugin.endOfDirectory(handle, succeeded=True, updateListing=False, cacheToDisc=False)
    return True


def close_program_window_if_needed():
    if finish_plugin_listing():
        # Kodi opens Program add-ons in a container before our dialog appears.
        # Once the dialog is dismissed, step back out of that container so the
        # user returns to the previous screen instead of an empty add-on window.
        xbmc.executebuiltin("Action(Back)")


if __name__ == "__main__":
    log(f"Launching entry point with argv={sys.argv!r}")
    xbmc.executebuiltin(f'Notification({ADDON_NAME}, Loading IP information..., 2500)')
    try:
        show_dialog()
        close_program_window_if_needed()
    except Exception as exc:
        log(f"Fatal error while showing dialog: {exc}", xbmc.LOGERROR)
        xbmcgui.Dialog().ok(ADDON_NAME, "The add-on failed to open.", "Check the Kodi log for details.")
