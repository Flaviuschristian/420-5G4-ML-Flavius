#!/usr/bin/env bash
# Start a virtual X display (:99) exposed in the browser through noVNC.
# Usage: bash agent/gui/display.sh
# Then open http://localhost:6080/vnc.html (VS Code forwards the port).
set -euo pipefail

DISPLAY_NUM=":99"
VNC_PORT=5900
WEB_PORT=6080
LOGDIR="/tmp/gui-display"
mkdir -p "$LOGDIR"

if xdpyinfo -display "$DISPLAY_NUM" >/dev/null 2>&1; then
    echo "Display $DISPLAY_NUM already running."
else
    Xvfb "$DISPLAY_NUM" -screen 0 1280x800x24 -ac +extension GLX +render -noreset \
        >"$LOGDIR/xvfb.log" 2>&1 &
    for _ in $(seq 1 30); do
        xdpyinfo -display "$DISPLAY_NUM" >/dev/null 2>&1 && break
        sleep 0.2
    done
    echo "Started Xvfb on $DISPLAY_NUM."
fi

if pgrep -x openbox >/dev/null 2>&1; then
    echo "openbox already running."
else
    DISPLAY="$DISPLAY_NUM" openbox >"$LOGDIR/openbox.log" 2>&1 &
    echo "Started openbox."
fi

if pgrep -x x11vnc >/dev/null 2>&1; then
    echo "x11vnc already running."
else
    x11vnc -display "$DISPLAY_NUM" -forever -shared -nopw -localhost -rfbport "$VNC_PORT" \
        >"$LOGDIR/x11vnc.log" 2>&1 &
    echo "Started x11vnc on localhost:$VNC_PORT."
fi

if pgrep -f "websockify.*$WEB_PORT" >/dev/null 2>&1; then
    echo "websockify already running."
else
    websockify --web=/usr/share/novnc "$WEB_PORT" "localhost:$VNC_PORT" \
        >"$LOGDIR/websockify.log" 2>&1 &
    echo "Started noVNC on port $WEB_PORT."
fi

cat <<EOF

Display ready.
  DISPLAY=$DISPLAY_NUM
  Browser: http://localhost:$WEB_PORT/vnc.html
  Run app: cd agent/gui && DISPLAY=$DISPLAY_NUM .venv/bin/python app.py
  Logs:    $LOGDIR
EOF
