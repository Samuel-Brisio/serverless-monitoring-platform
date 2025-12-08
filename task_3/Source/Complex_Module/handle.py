from datetime import datetime
import time
import math
import logging
logger = logging.getLogger(__name__)
from .Auxiliar_Function.EMA import update_moving_average

def handler(input: dict, context: object) -> dict[str, any]:
    ret = {}
    # for key, value in input.items():
    #     logger.debug(f"Input metric - {key}: {value}")
    #     print(f"{key}: {value}")
    
    # Calculate percent-network-egress
    ingress_bytes = input["net_io_counters_eth0-bytes_sent"]
    egress_bytes = input["net_io_counters_eth0-bytes_recv"]
    
    ret['percent-network-egress'] = egress_bytes / (ingress_bytes + egress_bytes) * 100 if (ingress_bytes + egress_bytes) > 0 else 0
    
    # the percentage of memory caching content (given by the cached and buffer memory areas). 
    cached_memory = input["virtual_memory-cached"]
    buffer_memory = input["virtual_memory-buffers"]
    total_memory = input["virtual_memory-total"]
    ret['percent-memory-cached'] = (cached_memory + buffer_memory) / total_memory * 100 if total_memory > 0 else 0
    
    # The average CPU usage across all cores.
    cpu_cores = {key.split(sep="-")[1]:input[key] for key in input if key.startswith("cpu_percent-")}
    for core, usage in cpu_cores.items():
        avg_key = f'avg-util-cpu{core}-60sec'
        avg_usage = update_moving_average(context.env, avg_key, usage, dt=0.1, window_sec=60.0)
        ret[avg_key] = avg_usage
        
    return ret

def handlerNew(input: dict, context: object) -> dict[str, any]:
    ret = {}
    # for key, value in input.items():
    #     logger.debug(f"Input metric - {key}: {value}")
    #     print(f"{key}: {value}")
    
    # Calculate percent-network-egress
    ingress_bytes = input["net_io_counters_eth0-bytes_sent"]
    egress_bytes = input["net_io_counters_eth0-bytes_recv"]
    
    ret['percent-network-egress'] = egress_bytes / (ingress_bytes + egress_bytes) * 100 if (ingress_bytes + egress_bytes) > 0 else 0
    
    # the percentage of memory caching content (given by the cached and buffer memory areas). 
    cached_memory = input["virtual_memory-cached"]
    buffer_memory = input["virtual_memory-buffers"]
    total_memory = input["virtual_memory-total"]
    ret['percent-memory-cached'] = (cached_memory + buffer_memory) / total_memory * 100 if total_memory > 0 else 0
    
    # The average CPU usage across all cores.
    cpu_cores = {key.split(sep="-")[1]:input[key] for key in input if key.startswith("cpu_percent-")}
    for core, usage in cpu_cores.items():
        avg_key = f'avg-util-cpu{core}-60sec'
        avg_usage = update_moving_average(context.env, avg_key, usage, dt=0.1, window_sec=60.0)
        ret[avg_key] = avg_usage
        
    return ret
