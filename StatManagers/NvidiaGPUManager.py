from StatManagers.AStatManager import AStatManager
import pynvml

class NvidiaGPUManager(AStatManager):
    def __init__(self, conf):
        pynvml.nvmlInit()
        self.gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        super().__init__("Nvidia GPU", conf)

    def _fetch_data(self):
        util = pynvml.nvmlDeviceGetUtilizationRates(self.gpu_handle).gpu
        temp = pynvml.nvmlDeviceGetTemperatureV(
            self.gpu_handle, pynvml.NVML_TEMPERATURE_GPU
        )
        return {"Load": util, "Temperature": temp}


