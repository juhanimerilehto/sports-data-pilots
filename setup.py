"""Copy each pilot into the installed package without duplicating its source."""
import json
from pathlib import Path
from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "sports_data_pilots/catalog.json").read_bytes())


class BuildCollection(build_py):
    def run(self):
        super().run()
        out = Path(self.build_lib) / "sports_data_pilots" / "models"
        out.mkdir(parents=True, exist_ok=True)
        for item in CATALOG:
            key = item["key"]
            self.copy_file(str(ROOT / "pilots" / key / (key + ".py")),
                           str(out / (key + ".py")))


setup(cmdclass={"build_py": BuildCollection})
