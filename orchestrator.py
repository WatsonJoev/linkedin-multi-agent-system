"""
Multi-Agent Orchestrator
========================
Coordinates multiple agents and routes tasks to the appropriate agent.
"""

from typing import Dict, List, Optional, Any
from agents.base import BaseAgent, AgentRegistry


class Orchestrator:
    """
    Orchestrates multiple agents, routing tasks to the appropriate agent.
    
    This class provides:
    - Agent lifecycle management
    - Task routing based on agent capabilities
    - Inter-agent communication (future)
    """
    
    def __init__(self):
        """Initialize the orchestrator."""
        self.agents: Dict[str, BaseAgent] = {}
        self._default_agent: Optional[str] = None
    
    def register_agent(
        self, 
        agent: BaseAgent, 
        set_default: bool = False
    ) -> None:
        """
        Register an agent with the orchestrator.
        
        Args:
            agent: Agent instance to register
            set_default: Whether to set as default agent
        """
        self.agents[agent.name] = agent
        if set_default or self._default_agent is None:
            self._default_agent = agent.name
        print(f"[+] Registered agent: {agent.name}")
    
    def create_agent(
        self, 
        agent_name: str, 
        set_default: bool = False,
        **kwargs
    ) -> Optional[BaseAgent]:
        """
        Create and register an agent by name.
        
        Args:
            agent_name: Name of the agent type to create
            set_default: Whether to set as default
            **kwargs: Arguments for agent constructor
            
        Returns:
            Created agent or None
        """
        agent = AgentRegistry.create_agent(agent_name, **kwargs)
        if agent:
            self.register_agent(agent, set_default)
        return agent
    
    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """
        Get an agent by name.
        
        Args:
            name: Agent name
            
        Returns:
            Agent instance or None
        """
        return self.agents.get(name)
    
    def get_default_agent(self) -> Optional[BaseAgent]:
        """Get the default agent."""
        if self._default_agent:
            return self.agents.get(self._default_agent)
        return None
    
    def set_default_agent(self, name: str) -> bool:
        """
        Set the default agent.
        
        Args:
            name: Agent name
            
        Returns:
            True if successful
        """
        if name in self.agents:
            self._default_agent = name
            return True
        return False
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """
        List all registered agents with their info.
        
        Returns:
            List of agent info dicts
        """
        return [
            {**agent.get_info(), "is_default": name == self._default_agent}
            for name, agent in self.agents.items()
        ]
    
    def route_task(
        self, 
        task: str, 
        agent_name: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Route a task to an agent.
        
        Args:
            task: Task description/message
            agent_name: Specific agent to use (default agent if None)
            **kwargs: Additional arguments for the agent
            
        Returns:
            Agent response
        """
        agent = None
        
        if agent_name:
            agent = self.agents.get(agent_name)
            if not agent:
                return f"[ERROR] Agent '{agent_name}' not found"
        else:
            agent = self.get_default_agent()
            if not agent:
                return "[ERROR] No default agent set"
        
        return agent.invoke(task, **kwargs)
    
    def remove_agent(self, name: str) -> bool:
        """
        Remove an agent.
        
        Args:
            name: Agent name
            
        Returns:
            True if removed
        """
        if name in self.agents:
            del self.agents[name]
            if self._default_agent == name:
                self._default_agent = next(iter(self.agents), None)
            return True
        return False
    
    def clear_all_histories(self):
        """Clear chat history for all agents."""
        for agent in self.agents.values():
            agent.clear_history()


# Global orchestrator instance
_orchestrator: Optional[Orchestrator] = None


def get_orchestrator() -> Orchestrator:
    """Get the global orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator
