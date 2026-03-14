import sys
import time
import signal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import AGENT_CONFIGS
from data.db_manager import DatabaseManager
from core.storage import Storage
from agents.osint_agent import OSINTAgent
from agents.ttaa_agent import TTAAgent
from agents.aiia_agent import AIIAAgent
from agents.ksa_agent import KSAAgent
from core.scheduler import AgentScheduler
from core.report_generator import ReportGenerator
from utils.logger import setup_logger
from datetime import datetime

logger = setup_logger("Runner")


class AIRunner:
    def __init__(self):
        self.db = DatabaseManager()
        self.storage = Storage()
        self.agents = {}
        self.report_generator = ReportGenerator()
        self.scheduler = None
        self.running = False

    def initialize(self):
        logger.info("Initializing AI Ecosystem Monitor")

        if AGENT_CONFIGS.get("osint", {}).get("enabled", False):
            self.agents["osint"] = OSINTAgent(AGENT_CONFIGS["osint"], self.db)
            logger.info("OSINT Agent enabled")

        if AGENT_CONFIGS.get("ttaa", {}).get("enabled", False):
            self.agents["ttaa"] = TTAAgent(AGENT_CONFIGS["ttaa"], self.db)
            logger.info("TTAA Agent enabled")

        if AGENT_CONFIGS.get("aiia", {}).get("enabled", False):
            self.agents["aiia"] = AIIAAgent(AGENT_CONFIGS["aiia"], self.db)
            logger.info("AIIA Agent enabled")

        if AGENT_CONFIGS.get("ksa", {}).get("enabled", False):
            self.agents["ksa"] = KSAAgent(AGENT_CONFIGS["ksa"], self.db)
            logger.info("KSA Agent enabled")

        logger.info(f"System initialized with {len(self.agents)} agents")

    def run_daily_cycle(self):
        logger.info("Starting daily cycle")

        for agent_name, agent in self.agents.items():
            logger.info(f"Running {agent_name}")
            result = agent.execute()
            logger.info(f"{agent_name} result: {result.get('status')}")

        logger.info("Generating daily brief")
        self.report_generator.generate_daily_brief(self.storage)

        logger.info("Daily cycle completed")

    def run_weekly_cycle(self):
        logger.info("Starting weekly cycle")

        logger.info("Generating weekly report")
        self.report_generator.generate_weekly_report(self.storage)

        logger.info("Generating landscape analysis")
        self.report_generator.generate_landscape_analysis(self.storage)

        logger.info("Weekly cycle completed")

    def start_continuous(self):
        logger.info("Starting continuous operation")
        self.running = True

        self.scheduler = AgentScheduler(self.agents)
        self.scheduler.setup_daily_tasks()
        self.scheduler.setup_hourly_health_check()
        self.scheduler.start()

    def stop(self):
        logger.info("Stopping system")
        self.running = False
        if self.scheduler:
            self.scheduler.stop()
        logger.info("System stopped")


def run_once():
    runner = AIRunner()
    runner.initialize()
    runner.run_daily_cycle()
    logger.info("Single run completed")


def run_continuous():
    runner = AIRunner()
    runner.initialize()

    def signal_handler(sig, frame):
        logger.info("Received shutdown signal")
        runner.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        runner.start_continuous()
        while runner.running:
            time.sleep(60)
    except KeyboardInterrupt:
        runner.stop()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["once", "continuous"], default="once")
    args = parser.parse_args()

    if args.mode == "once":
        run_once()
    else:
        run_continuous()
