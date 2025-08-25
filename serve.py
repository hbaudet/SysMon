#!/usr/bin/env python3

from quart import Quart, jsonify, copy_current_websocket_context, websocket, render_template
import argparse
import asyncio
import json
import sys
import os

from Id import generate_name, uname
from StatManagers.StatManagerFactory import generate
from StatusCodes import WSCode
from Nuke import kill_other_instances

## PARAMS ##
INTERNAL_DEFAULTS = {
    "port": 8080,
    "fallback_interval": 1000,
    "enable_http": False,
    "enable_websocket": True,
    "monitors": [ {"id": "cpu"}, {"id": "nvidia_gpu"} ]
}
## /PARAMS ##

app = Quart(__name__)

@app.route("/")
async def index():
    return await render_template("index.html")


@app.route("/stats")
async def stats_http():
    allow = app.config['ENABLE_HTTP']
    if not allow:
        return jsonify({"error": "HTTP Disabled", "code": 403}), 403
    stats = {manager.name: await manager.data() for manager in app.config['MANAGERS'].values()}
    return jsonify(stats)


async def fetch_manager_updates(manager, websocket, name, id):
    queue = asyncio.Queue()
    manager.sub(name, queue)

    try:
        while True:
            data = await queue.get()
            await websocket.send(json.dumps({"name": manager.name, "data": data, "status": "running"}))
        manager.unsub(name)
    except asyncio.CancelledError:
        manager.unsub(name)
        raise


@app.websocket("/live_stats")
async def stats_ws():
    allow = app.config['ENABLE_WEBSOCKET']
    if not allow:
        await websocket.close(code=WSCode.POLICY_VIOLATION, reason="Web Socket disabled")
        return

    await websocket.accept()
    name, idNum = generate_name()
    await websocket.send(json.dumps({
            "status": "connected",
            "client_name": name,
            "id": idNum,
            "content": f"Welcome {name}!",
            "system": uname()
        }))
    await asyncio.gather(*(fetch_manager_updates(m, websocket, name, idNum) for m in app.config['MANAGERS'].values()))
    await websocket.close(code=WSCode.NORMAL, reason="Managers stopped managing")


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
            app.run_task(host="0.0.0.0", port=app.config['PORT'])
        )
    except Exception as e:
        print(f"Shit went real bad {e}", file=sys.stderr)
        for t in asyncio.all_tasks():
            if t is not asyncio.current_task():
                t.cancel()
        await asyncio.gather(*asyncio.all_tasks(), return_exceptions=True)
        sys.exit(1)


def setup():
    parser = argparse.ArgumentParser()
    parser.add_argument("-k", "--kill",
        action="store_true",
        help="Kill other processes running this script, then exit"
    )
    parser.add_argument("-g", "--get_http",
        type=int,
        default=-1,
        help="Enable HTPP GET request to fetch data (0 => False, Positive => True)"
    )
    parser.add_argument("-w", "--web_socket",
        type=int,
        default=-1,
        help="Enable WEB SOCKET communication to fetch data continuously (0 => False, Positive => True)"
    )
    parser.add_argument(
        "-c", "--config",
        type=str,
        metavar="FILE",
        default=None,
        help="Path to the configuration file"
    )
    parser.add_argument(
        "-p", "--port",
        help="Interface port",
        type=int,
        default=-1
    )
    parser.add_argument(
        "-i", "--interval",
        help="Force global update interval (ms)",
        type=int,
        default=-1
    )
    parser.add_argument(
        "-f", "--fallback_interval",
        help="Set fallback interval if no manager-specific interval is defined (ms)",
        type=int,
        default=-1
    )
    args = parser.parse_args()
    return args


def set_config_overrides(config):
    '''
       Config priorities :
       1- Command Line arguments
       2- Json-defined
       3- Internal defaults       (overriden by dict merging when reading config file)

       Manager update_interval priorities:
       1- Command Line 'interval' argument
       2- Json-defined 'update_interval' key
       3- Json-defined manager-specific 'update_interval'
       4- Command Line 'fallback_interval' argument
       5- Internal default 'fallback_interval' key
    '''
    if args.fallback_interval != -1:
        config['fallback_interval'] = args.fallback_interval
    if args.port != -1:
        config['port'] = args.port
    if args.get_http != -1:
        config['enable_http'] = args.get_http > 0
    if args.web_socket != -1:
        config['enable_websocket'] = args.web_socket > 0
    config['update_interval'] = args.interval
    app.config['ENABLE_HTTP'] = config['enable_http']
    app.config['ENABLE_WEBSOCKET'] = config['enable_websocket']
    app.config['PORT'] = config['port']

    for manager in config['monitors']:
        if config['update_interval'] != -1:
            manager['update_interval'] = config['update_interval']
        elif not manager.get('update_interval'):
            manager['update_interval'] = config['fallback_interval']

    return config


def pre_run(args):
    ## INSURE UNIQUENESS
    kill_other_instances(os.path.basename(__file__))
    if args.kill:
        print("Order 66 executed, exiting. Long live the Empire")
        sys.exit(66)
    
    ## CONFIG
    if args.config:
        path = f"conf/{args.config}.json"
        with open(path, "r") as f:
            json_config = json.load(f)
        config = {**INTERNAL_DEFAULTS, **json_config}
    else:
        print("No conf, reverting to internal defaults")
        config = INTERNAL_DEFAULTS
    return set_config_overrides(config)


def run(optn):
    try:
        managers = {}
        for manager in optn['monitors']:
            managers[manager.get("id")] = generate(manager)
        asyncio.run(main(managers))
    except KeyboardInterrupt:
        print("Good boys quit after a Ctrl-C")
    except Exception as e:
        print(e, file=sys.stderr)


if __name__ == "__main__":
    args = setup()
    optn = pre_run(args)
    run(optn)


### TO DO

## make websocket view customizable in front