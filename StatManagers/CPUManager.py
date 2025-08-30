from StatManagers.AStatManager import AStatManager
import psutil

class CPUManager(AStatManager):
    def __init__(self, conf):
        super().__init__("CPU Manager", conf)

    def _fetch_data(self):
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        cpu_temp = None
        temps = psutil.sensors_temperatures()
        if "coretemp" in temps:
            cpu_temp = temps["coretemp"][0].current
        elif "k10temp" in temps:
            cpu_temp = temps["k10temp"][0].current
        return {"Load per Core": cpu_per_core, "Temperature": cpu_temp}
