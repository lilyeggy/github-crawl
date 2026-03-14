import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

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

logger = setup_logger("Main")


class AIMonitorSystem:
    def __init__(self):
        self.db = DatabaseManager()
        self.storage = Storage()
        self.agents = {}
        self.report_generator = ReportGenerator()

    def initialize_agents(self):
        logger.info("Initializing agents")

        if "osint" in AGENT_CONFIGS:
            self.agents["osint"] = OSINTAgent(AGENT_CONFIGS["osint"], self.db)

        if "ttaa" in AGENT_CONFIGS:
            self.agents["ttaa"] = TTAAgent(AGENT_CONFIGS["ttaa"], self.db)

        if "aiia" in AGENT_CONFIGS:
            self.agents["aiia"] = AIIAAgent(AGENT_CONFIGS["aiia"], self.db)

        if "ksa" in AGENT_CONFIGS:
            self.agents["ksa"] = KSAAgent(AGENT_CONFIGS["ksa"], self.db)

        logger.info(f"Initialized {len(self.agents)} agents")

    def run_agent(self, agent_name: str):
        if agent_name not in self.agents:
            logger.error(f"Agent {agent_name} not found")
            return {"status": "error", "message": "Agent not found"}

        agent = self.agents[agent_name]
        return agent.execute()

    def run_all_agents(self):
        logger.info("Running all agents")
        results = []

        for name, agent in self.agents.items():
            result = agent.execute()
            results.append(result)

        return results

    def generate_report(self, report_type: str):
        if report_type == "daily":
            return self.report_generator.generate_daily_brief(self.storage)
        elif report_type == "weekly":
            return self.report_generator.generate_weekly_report(self.storage)
        elif report_type == "landscape":
            return self.report_generator.generate_landscape_analysis(self.storage)
        else:
            return {"status": "error", "message": "Unknown report type"}

    def start_scheduler(self):
        logger.info("Starting scheduler")
        scheduler = AgentScheduler(self.agents)
        scheduler.setup_daily_tasks()
        scheduler.setup_hourly_health_check()
        return scheduler.start()


def main():
    parser = argparse.ArgumentParser(description="AI Ecosystem Monitor")
    parser.add_argument("--mode", choices=["run", "schedule", "report"], default="run",
                       help="Execution mode")
    parser.add_argument("--agent", help="Specific agent to run")
    parser.add_argument("--report-type", choices=["daily", "weekly", "landscape"],
                       help="Report type to generate")

    args = parser.parse_args()

    system = AIMonitorSystem()
    system.initialize_agents()

    if args.mode == "run":
        if args.agent:
            result = system.run_agent(args.agent)
            print(f"Result: {result}")
        else:
            results = system.run_all_agents()
            print(f"All agents completed: {len(results)}")

    elif args.mode == "schedule":
        print("Starting scheduler (press Ctrl+C to stop)...")
        system.start_scheduler()

    elif args.mode == "report":
        if not args.report_type:
            print("Please specify --report-type")
            return

        result = system.generate_report(args.report_type)
        print(f"Report generated: {result}")


if __name__ == "__main__":
    main()
