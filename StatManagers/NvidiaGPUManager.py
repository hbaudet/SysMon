from StatManagers.AStatManager import AStatManager

## NVIDIA ##
# # Init NVML
##
# pynvml.nvmlInit()
# gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)

class NvidiaGPUManager(AStatManager):
    def __init__(self, name="nvidia_gpu"):
        # pynvml.nvmlInit()
        # self.gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        super().__init__(name)

    def _fetch_data(self):
        # util = pynvml.nvmlDeviceGetUtilizationRates(self.gpu_handle).gpu
        # temp = pynvml.nvmlDeviceGetTemperature(
        #     self.gpu_handle, pynvml.NVML_TEMPERATURE_GPU
        # )
        return {"utilization": 42, "temp": 21}



        # gpu_util = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu
        # gpu_temp = pynvml.nvmlDeviceGetTemperature(
            # gpu_handle, pynvml.NVML_TEMPERATURE_GPU
        # )

        # "gpu_util": gpu_util,
        # "gpu_temp": gpu_temp