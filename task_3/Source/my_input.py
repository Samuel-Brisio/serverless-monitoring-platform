import psutil
from datetime import datetime

def coletar_metricas():
    dados = {}

    # Timestamp
    dados["timestamp"] = datetime.now().isoformat()

    # CPU frequency (MHz)
    freq = psutil.cpu_freq()
    dados["cpu_freq_current"] = freq.current if freq else None

    # CPU percent per core
    cpu_percents = psutil.cpu_percent(percpu=True)
    for i, pct in enumerate(cpu_percents):
        dados[f"cpu_percent-{i}"] = pct

    # CPU stats
    stats = psutil.cpu_stats()
    dados["cpu_stats-ctx_switches"] = stats.ctx_switches
    dados["cpu_stats-interrupts"] = stats.interrupts
    dados["cpu_stats-soft_interrupts"] = stats.soft_interrupts
    dados["cpu_stats-syscalls"] = stats.syscalls

    # Number of PIDs
    dados["n_pids"] = len(psutil.pids())

    # Memory info
    vm = psutil.virtual_memory()
    dados["virtual_memory-total"] = vm.total
    dados["virtual_memory-available"] = vm.available
    dados["virtual_memory-percent"] = vm.percent
    dados["virtual_memory-used"] = vm.used
    dados["virtual_memory-free"] = vm.free
    dados["virtual_memory-active"] = getattr(vm, "active", None)
    dados["virtual_memory-inactive"] = getattr(vm, "inactive", None)
    dados["virtual_memory-buffers"] = getattr(vm, "buffers", None)
    dados["virtual_memory-cached"] = getattr(vm, "cached", None)
    dados["virtual_memory-shared"] = getattr(vm, "shared", None)
    dados["virtual_memory-slab"] = getattr(vm, "slab", None)

    # Network info for interface eth0 (ou outra se não existir)
    net = psutil.net_io_counters(pernic=True)
    iface = "eth0"
    if iface not in net:
        # pega qualquer interface disponível
        iface = list(net.keys())[0]

    n = net[iface]
    dados[f"net_io_counters_{iface}-bytes_sent1"] = n.bytes_sent
    dados[f"net_io_counters_{iface}-bytes_recv1"] = n.bytes_recv
    dados[f"net_io_counters_{iface}-packets_sent1"] = n.packets_sent
    dados[f"net_io_counters_{iface}-packets_recv1"] = n.packets_recv
    dados[f"net_io_counters_{iface}-errin1"] = n.errin
    dados[f"net_io_counters_{iface}-errout1"] = n.errout
    dados[f"net_io_counters_{iface}-dropin1"] = n.dropin
    dados[f"net_io_counters_{iface}-dropout1"] = n.dropout

    return dados


r = redis.Redis(host='localhost', port=6379, db=0)