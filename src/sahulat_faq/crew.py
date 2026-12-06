import os

from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent

from sahulat_faq.tools.custom_tool import search_faq, create_ticket

load_dotenv()  # .env se LLM_MODEL aur API key padhne ke liye


@CrewBase
class SahulatFaq():
    """Sahulat support crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def support_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['support_agent'],  # type: ignore[index]
            tools=[search_faq, create_ticket],
            llm=LLM(model=os.getenv("LLM_MODEL"), temperature=0.2),
            verbose=True,
        )

    @task
    def support_task(self) -> Task:
        return Task(
            config=self.tasks_config['support_task'],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Sahulat support crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )