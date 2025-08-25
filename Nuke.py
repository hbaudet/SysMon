import os
import signal
import subprocess

def kill_other_instances(script_name):
    try:
        pids = subprocess.check_output(["pgrep", "-f", script_name]).decode().split()
        for pid in pids:
            if int(pid) != os.getpid():             # avoid killing yourself
                os.kill(int(pid), signal.SIGKILL)   # kill every other instances of script to avoid conflicts!
                print(f"Killed PID {pid} running {script_name}. Die Replicant!")
    except subprocess.CalledProcessError as e:
        print(e)
