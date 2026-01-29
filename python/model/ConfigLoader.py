import yaml
import os

from model.AppConfig import AppConfig


class ConfigLoader:
    def load_config(self, filePath: str) -> AppConfig:
        if not os.path.exists(filePath):
            raise RuntimeError(f"ERROR: Config file not found at path: {filePath}")

        try:
            with open(filePath, "r", encoding="utf-8") as f:

                data = yaml.safe_load(f)

                if data is None:
                    raise RuntimeError(
                        "ERROR: Config file was empty or could not be parsed."
                    )

                config = AppConfig(**data)
                return config

        except yaml.YAMLError as e:
            raise RuntimeError(f"ERROR: Invalid YAML syntax. {e}") from e

        except IOError as e:
            raise RuntimeError("ERROR: IO issue while reading config file.") from e
