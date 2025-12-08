import psutil
from datetime import datetime
import time
import math
import redis
import os
import json
import sys
import zipfile
import importlib
import inspect
import logging

# os.environ['REDIS_HOST'] = 'localhost'  # default redis host
# os.environ['REDIS_PORT'] = '6379'  # default redis port
# os.environ['MONITORING_INTERVAL'] = '5'  # default monitoring interval in seconds
# os.environ['REDIS_OUTPUT_KEY'] = '2020085547-proj3-output'  # default output key in redis
# os.environ['REDIS_INPUT_KEY'] = 'metrics'  # default input key in redis
# os.environ['HANDLER_MODULE_PATH'] = './my_module.zip'  # path to the handler module zip file

# Load the handler module from zip if exists
zip_path = os.getenv('ZIPFILE_PATH', '/home/samueljesus/Assignment_tp3/my_module.zip')
pyfile = os.getenv('PYFILE_PATH', '/home/samueljesus/Assignment_tp3/my_module.py')

   
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))

output_key = os.getenv('REDIS_OUTPUT_KEY', '2020085547-proj3-output')
redis_input_key = os.getenv('REDIS_INPUT_KEY', 'metrics')

class MockContext:
    def __init__(self):
        # host: Hostname of the server running Redis.
        # port: Port where the Redis server is listening.
        # input_key: Input key used to read monitoring data from Redis.
        # output_key: Output key used to store metrics on Redis.
        # function_getmtime: Timestamp of the last update to your module's Python file.
        # last_execution: Timestamp of last execution of your serverless function and result storage on Redis.
        # env: A JSON-encodable dictionary that persists between calls to your serverless function. 
        #     This variable can be used to persist small amounts of user data (context environment) between executions.

        self.host = REDIS_HOST
        self.port = REDIS_PORT 
        self.input_key = redis_input_key        
        self.output_key = output_key
        self.function_getmtime = 1625247600.0
        self.last_execution = 1625247600.0
        self.env = {}    

def main(handler):

    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

    context = MockContext()
    context.function_getmtime = datetime.now().isoformat()
    context.last_execution = datetime.now().isoformat()

    last_measure_time = time.time()

    while True:

        # Read the metrics from Redis
        metrics_bytes = r.get(redis_input_key)
        metrics = json.loads(metrics_bytes.decode('utf-8'))

        metrics_ts = datetime.fromisoformat(metrics.get('timestamp', 0)).timestamp()

        print(f"Metrics timestamp: {metrics_ts}, Last measure time: {last_measure_time}")
        
        if last_measure_time < metrics_ts:
            last_measure_time = metrics_ts

            # Preserve context env between executions
            last_env = context.env.copy()
            context  = MockContext()
            context.env = last_env
            context.last_execution = datetime.now().isoformat()

            # Process the metrics using the handler
            out = handler(metrics, context)

            # Store the output back to Redis
            r.set(output_key, json.dumps(out))
        
            print(out)
        time.sleep(int(os.getenv('REDIS_MONITORING_PERIOD', 5)))

def update_moving_average(env, key, new_value, dt=1.0, window_sec=60.0):
    alpha = 1 - math.exp(-dt / window_sec)
    # alpha = 2 / (window_sec + 1)  # alternative smoothing factor

    if key not in env:
        # first sample initializes the average
        env[key] = new_valuez
    else:
        # exponential moving average update
        env[key] = alpha * new_value + (1 - alpha) * env[key]

    return env[key]

def invoke_handler(handler_path):
    module_name, func_name = handler_path.rsplit(".", 1)
    fn = getattr(importlib.import_module(module_name), func_name)
    return fn

def load_handler_from_zip(zip_path, func_name="handler"):
    # Adiciona o zip ao sys.path para permitir importação
    if zip_path not in sys.path:
        sys.path.append(zip_path)

    with zipfile.ZipFile(zip_path) as z:
        namelist = z.namelist()

        # Descobre o nome do pacote raiz (pasta)
        modules = {name.split('/')[0] for name in namelist if '/' in name}

        if not modules:
            raise ImportError(
                f"Nenhum módulo encontrado dentro do ZIP '{zip_path}'. "
                "Certifique-se de que o arquivo ZIP contém um diretório de módulo Python."
            )

        # Ex: "Complex_Module"
        module_root = next(iter(modules))
        # Lista todos os arquivos Python dentro do pacote
        python_files = [
            name for name in namelist
            if name.startswith(module_root) and name.endswith(".py")
        ]

        if not python_files:
            raise ImportError(
                f"Nenhum arquivo .py encontrado dentro do pacote '{module_root}' no ZIP."
            )

        # Percorre cada arquivo Python tentando achar a função desejada
        for file in python_files:
            # converte path do zip para nome de módulo Python:
            # ex: "Complex_Module/handle.py" -> "Complex_Module.handle"
            module_name = file.replace("/", ".")[:-3]

            print(f"Tentando importar módulo '{module_name}' do arquivo '{file}'")

            try:
                module = importlib.import_module(module_name)
            except Exception as e:
                print(f"[Aviso] Falha ao importar módulo '{module_name}': {e}")
                continue

            # verifica se o módulo tem a função
            if hasattr(module, func_name):
                fn = getattr(module, func_name)
                if inspect.isfunction(fn):
                    return fn

        # Se chegou aqui, nenhum arquivo contém a função
        raise ImportError(
            f"Função '{func_name}' não encontrada em nenhum arquivo Python do pacote '{module_root}' "
            f"dentro do ZIP '{zip_path}'."
        )


def pyfile_to_module(pyfile_path):
    filename = os.path.basename(pyfile_path)      # my_module.py
    module = filename.replace(".py", "")          # my_module
    return module


if __name__ == "__main__":
    handler_function_name = os.getenv('FUNCTION_HANDLER', 'handler')

    logging.warning(f"zip_path: {zip_path}, pyfile: {pyfile}, handler_function_name: {handler_function_name}")

    # Get all entries (files and directories)
    # directory_path = os.path.dirname(zip_path)
    # all_entries = os.listdir(directory_path)
    # logging.warning(f"All entries in directory '{directory_path}': {all_entries}")
    logging.warning(f"Is zip_path a file? {os.path.isfile(zip_path)}")
    logging.warning(f"REDIS_INPUT_KEY: {redis_input_key}")
    logging.warning(f"REDIS_MONITORING_TIME: {os.getenv('REDIS_MONITORING_PERIOD')}")

    if zip_path and os.path.isfile(zip_path):
        handler = load_handler_from_zip(zip_path, func_name=handler_function_name)
        logging.warning(f"Handler loaded from zip")
    else:
        sys.path.insert(0, os.path.dirname(pyfile))    
        module_name = pyfile_to_module(pyfile)
        handler = invoke_handler(f"{module_name}.{handler_function_name}")
        logging.warning(f"Handler loaded from pyfile")
    
    main(handler)