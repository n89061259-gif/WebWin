# KRASH WEBWIN — view-only remote screen

GitHub Pages hosts the dashboard only. The relay server must be deployed separately.

## Deploy
1. In Render, create a new Blueprint from this repository and use `render.yaml`.
2. After deploy, open the service Environment page and copy the generated `AGENT_TOKEN` and `VIEWER_TOKEN`. Do not publish or share them.
3. Open the dashboard, enter the Render service URL and the `VIEWER_TOKEN`, then connect.
4. On the Windows PC, install Python 3.11+ and run:
   `py -m pip install -r agent/requirements.txt`
   `py agent/krash_webwin_agent.py`
5. Enter the Render URL and the `AGENT_TOKEN` when prompted. The PC owner must approve screen sharing in the visible confirmation dialog.

## Security
This prototype is strictly view-only. No remote keyboard/mouse, shell, file access, camera/microphone, stealth, persistence or automatic startup. The client asks for consent every time. Stop sharing by closing the Python window. Use HTTPS/WSS only and keep both tokens private. Rotate tokens immediately if exposed.
