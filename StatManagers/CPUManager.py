from StatManagers.AStatManager import AStatManager
import psutil

class CPUManager(AStatManager):
    def __init__(self, name="cpu"):
        super().__init__(name)

    def _fetch_data(self):
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        cpu_temp = None
        temps = psutil.sensors_temperatures()
        if "coretemp" in temps:
            cpu_temp = temps["coretemp"][0].current
        return {"per_core": cpu_per_core, "temp": cpu_temp}
