# My IP Checker

`My IP Checker` is a Kodi Program add-on that shows your public IP address, city, region, country, and ISP in a simple dialog.

## What It Does

- Opens from `Add-ons > Program add-ons > My IP Checker`
- Shows a loading dialog while it fetches IP data
- Displays:
  - public IP
  - city and region
  - country
  - ISP
- Lets you refresh the lookup from the dialog
- Can optionally auto-open a few seconds after Kodi starts

## Current Behavior

- Main add-on entry point: `default.py`
- Kodi startup service: `services.py`
- Settings file: `resources/settings.xml`
- Add-on manifest: `addon.xml`

When opened manually from Kodi, the add-on launches immediately and fetches network data with a `1.5` second request timeout.

When Kodi starts, `services.py` checks the `Show on startup` setting. If enabled, it waits 5 seconds and then opens the add-on automatically.

## Dialog Flow

1. Kodi opens the add-on from `Program add-ons`
2. The add-on shows `Loading IP information...`
3. It fetches the public IP and location data
4. It shows a selectable dialog with:
   - IP
   - City and region
   - Country
   - ISP
   - `Refresh`
   - `Close`
5. After closing, the add-on exits back to the previous Kodi screen

## Data Sources

Primary lookups:

- `https://api.ipify.org?format=json`
- `https://ipwho.is/{ip}`

Fallback lookups:

- `https://ipwho.is/`
- `http://ip-api.com/json/?fields=query,city,regionName,country,isp,status`

## Kodi Settings

This add-on currently includes one setting:

- `Show on startup`

If enabled, Kodi will auto-open the add-on shortly after startup.

## Install In Kodi

Create a zip where these files are at the top level of the archive:

```text
addon.xml
default.py
services.py
resources/settings.xml
```

Then in Kodi:

1. Go to `Add-ons`
2. Open the package icon
3. Choose `Install from zip file`
4. Select your add-on zip

## Notes

- This add-on is registered as a clickable Kodi `Program add-on`
- It also includes a startup service for optional auto-launch
- If Kodi seems to use old behavior after changes, restart Kodi or bump the version in `addon.xml`
