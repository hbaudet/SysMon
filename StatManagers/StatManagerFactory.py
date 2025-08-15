from StatManagers import CPUManager, NvidiaGPUManager

mapping = {
    'cpu': CPUManager.CPUManager,
    'nvidia_gpu': NvidiaGPUManager.NvidiaGPUManager
}

def generate(name='Anonymous Stat Manager'):
    cls = mapping.get(name.lower())
    if not cls:
        raise ValueError(f"No Stat Manager available for {name}")
    return cls()
