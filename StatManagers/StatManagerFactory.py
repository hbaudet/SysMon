from StatManagers import CPUManager, NvidiaGPUManager

mapping = {
    'cpu': CPUManager.CPUManager,
    'nvidia_gpu': NvidiaGPUManager.NvidiaGPUManager
}

def generate(manager_conf):
    name = manager_conf.get("id", "Who am I?")
    cls = mapping.get(name.lower())
    if not cls:
        print(f"Managers MUST have a name, and it MUST be valid one!")
        print(f"Available managers : {list(mapping.keys())}")
        print(f"Requested conf : {manager_conf}")
        raise ValueError("Invalid Manager")
    return cls(manager_conf)
