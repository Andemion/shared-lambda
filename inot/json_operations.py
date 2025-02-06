import json

def write_in_json(file_path, data):
    with open(file_path, 'w+') as f:
        json.dump(data, f)

def read_json(configFile):
    with open(configFile, 'r+') as f:
        regexes = json.load(f)
    return regexes