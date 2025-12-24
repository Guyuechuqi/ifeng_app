import yaml
from config.path import DATA_PATH, CONFIG_PATH


def read_yaml(file):
    file_path = DATA_PATH / file
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def write_yaml(file, data):
    file_path = DATA_PATH / file
    with open(file_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, default_flow_style=False)

def read_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)