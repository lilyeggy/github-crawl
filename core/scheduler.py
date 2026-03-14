import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, Callable, List, Optional
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from utils.logger import setup_logger

logger = setup_logger("Scheduler")


@dataclass
class Task:
    name: str
    func: Callable
    interval_hours: float
    last_run: Optional[datetime] = None
    enabled: bool = True

    def should_run(self) -> bool:
        if not self.enabled:
            return False
        if self.last_run is None:
            return True
        elapsed = datetime.now() - self.last_run
        return elapsed >= timedelta(hours=self.interval_hours)


class Scheduler:
    def __init__(self):
        self.tasks: List[Task] = []
        self.running = False
        self.check_interval = 60

    def add_task(self, name: str, func: Callable, interval_hours: float, enabled: bool = True):
        task = Task(
            name=name,
            func=func,
            interval_hours=interval_hours,
            enabled=enabled
        )
        self.tasks.append(task)
        logger.info(f"Added task: {name} (interval: {interval_hours}h)")

    def remove_task(self, name: str):
        self.tasks = [t for t in self.tasks if t.name != name]
        logger.info(f"Removed task: {name}")

    def execute_task(self, task: Task) -> Dict[str, Any]:
        logger.info(f"Executing task: {task.name}")
        start_time = time.time()

        try:
            result = task.func()
            elapsed = time.time() - start_time
            task.last_run = datetime.now()

            logger.info(f"Task {task.name} completed in {elapsed:.2f}s")
            return {
                "task": task.name,
                "status": "success",
                "elapsed_seconds": elapsed,
                "result": result
            }
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"Task {task.name} failed: {str(e)}")
            return {
                "task": task.name,
                "status": "error",
                "elapsed_seconds": elapsed,
                "error": str(e)
            }

    def run_once(self):
        results = []
        for task in self.tasks:
            if task.should_run():
                result = self.execute_task(task)
                results.append(result)
        return results

    def start(self):
        self.running = True
        logger.info("Scheduler started")

        while self.running:
            try:
                self.run_once()
            except Exception as e:
                logger.error(f"Scheduler error: {str(e)}")

            time.sleep(self.check_interval)

    def start_async(self):
        thread = threading.Thread(target=self.start, daemon=True)
        thread.start()
        logger.info("Scheduler started in background")
        return thread

    def stop(self):
        self.running = False
        logger.info("Scheduler stopped")


class AgentScheduler:
    def __init__(self, agents: Dict[str, Any]):
        self.scheduler = Scheduler()
        self.agents = agents

    def setup_daily_tasks(self):
        for agent_name, agent in self.agents.items():
            config = agent.config if hasattr(agent, 'config') else {}
            interval = config.get("interval_hours", 24)
            enabled = config.get("enabled", True)

            self.scheduler.add_task(
                name=agent_name,
                func=agent.execute,
                interval_hours=interval,
                enabled=enabled
            )

    def setup_hourly_health_check(self):
        def health_check():
            logger.info("Running health check")
            return {"status": "healthy", "timestamp": datetime.now().isoformat()}

        self.scheduler.add_task(
            name="health_check",
            func=health_check,
            interval_hours=1,
            enabled=True
        )

    def start(self):
        self.scheduler.start_async()
        return self

    def stop(self):
        self.scheduler.stop()
