import configparser
import os


def read_config(file_path=None):
    config = configparser.ConfigParser()
    try:
        if file_path is None:
            # Set the default path to 'project\config\config.ini'
            file_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.ini')

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Config file not found: {file_path}")

        config.read(file_path)

        # Check if required sections and keys are present
        if 'database' not in config or 'host' not in config['database']:
            raise KeyError("Missing 'database' section or 'host' key in config file")

        if 'generation' not in config or 'office_count' not in config['generation']:
            raise KeyError("Missing 'generation' section or 'office_count' key in config file")

    except (FileNotFoundError, KeyError, configparser.Error) as e:
        print(f"Error reading config file: {e}")
        # Handle the error appropriately, e.g., by exiting the program or using default values
        raise

    return config