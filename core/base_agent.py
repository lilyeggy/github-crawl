from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import time
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from data.db_manager import DatabaseManager
from utils.logger import setup_logger


class BaseAgent(ABC):
    def __init__(self, name: str, config: Dict[str, Any], db: DatabaseManager):
        self.name = name
        self.config = config
        self.db = db
        self.logger = setup_logger(name)
        self.enabled = config.get("enabled", True)

    @abstractmethod
    def run(self) -> Dict[str, Any]:
        pass

    def should_run(self) -> bool:
        if not self.enabled:
            self.logger.info(f"{self.name} is disabled")
            return False
        return True

    def execute(self) -> Dict[str, Any]:
        if not self.should_run():
            return {"status": "skipped", "reason": "disabled"}

        self.logger.info(f"{self.name} starting execution")
        start_time = time.time()

        try:
            result = self.run()
            elapsed = time.time() - start_time
            self.logger.info(f"{self.name} completed in {elapsed:.2f}s")
            return {
                "status": "success",
                "agent": self.name,
                "elapsed_seconds": elapsed,
                "result": result
            }
        except Exception as e:
            elapsed = time.time() - start_time
            self.logger.error(f"{self.name} failed after {elapsed:.2f}s: {str(e)}")
            return {
                "status": "error",
                "agent": self.name,
                "elapsed_seconds": elapsed,
                "error": str(e)
            }

    def get_config_value(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)
