#!/usr/bin/env python3

from quart import Quart, jsonify, copy_current_websocket_context, websocket, render_template
import asyncio
import sys
import os

from StatManagers.StatManagerFactory import generate
from Nuke import kill_other_instances

## PARAMS ##
PORT = 8080
UPDATE_INTERVAL = 1
MONITORS = ["cpu", "nvidia_gpu"]
##

app = Quart(__name__)


def get_stats():
    cpu_core_usage = psutil.cpu_percent(interval=None, percpu=True)
    cpu_temp = None
    temps = psutil.sensors_temperatures()
    if "coretemp" in temps:
        cpu_temp = temps["coretemp"][0].current
    return {
        "cpu_core_usage": cpu_core_usage,
        "cpu_temp": cpu_temp
    }

@app.route("/")
async def index():
    return await render_template("index.html")

@app.route("/stats")
async def stats_http():
    stats = {name: await manager.data() for name, manager in app.config['MANAGERS'].items()}
    return jsonify(stats)


@app.websocket("/live_stats")
async def stats_ws(ws):
    ### REWORK !! ###
    while True:
        with stats_lock:
            ws.send(json.dumps(latest_stats))
        time.sleep(UPDATE_INTERVAL)
    ### /!\ ###


async def manage_stats():
    managers = app.config['MANAGERS'].values()
    try:
        await asyncio.gather(*(manager.run() for manager in managers))
    except Exception as e:
        print(f"Fatal Error : {e}", file=sys.stderr)
        for manager in managers:
            manager.stop()


async def main(managers):
    try:
        # run managers and web server concurrently
        app.config['MANAGERS'] = managers
        await asyncio.gather(
            manage_stats(),
            app.run_task(host="0.0.0.0", port=8080)
        )
    except Exception as e:
        print(f"Shit went real bad {e}", file=sys.stderr)
        for t in asyncio.all_tasks():
            if t is not asyncio.current_task():
                t.cancel()
        await asyncio.gather(*asyncio.all_tasks(), return_exceptions=True)
        sys.exit(1)


if __name__ == "__main__":
    kill_other_instances(os.path.basename(__file__))
    try:
        managers = {}
        for manager in MONITORS:
            managers[manager] = generate(manager)
        asyncio.run(main(managers))
    except KeyboardInterrupt:
        print("Good boys quit after a Ctrl-C")


### TO DO

# WEB SOCKET!!
# ArgParse => make kill option to just kill every other process and quit
# Make system configurable
# Make frontend sexy!