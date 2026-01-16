"""
Orchestrator - LangGraph Workflow Coordinator
Coordinates the flow between agents using a state graph.
"""
from typing import Any, Dict
from langgraph.graph import StateGraph, END

from state import ScreeningState
from agents import (
    DocumentParserAgent,
    SkillsExtractorAgent,
    JobRequirementsAgent,
    MatchingAgent,
    RecommendationAgent
)


class ResumeScreeningOrchestrator:
    """
    Orchestrates the resume screening workflow using LangGraph.
    Manages agent execution order and state transitions.
    """
    
    def __init__(self):
        """Initialize the orchestrator with all agents and build the graph."""
        # Initialize agents
        self.document_parser = DocumentParserAgent()
        self.skills_extractor = SkillsExtractorAgent()
        self.job_requirements = JobRequirementsAgent()
        self.matching = MatchingAgent()
        self.recommendation = RecommendationAgent()
        
        # Build the workflow graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph for the screening workflow."""
        # Create the graph with our state type
        workflow = StateGraph(ScreeningState)
        
        # Add nodes (agents)
        workflow.add_node("parse_document", self._parse_document_node)
        workflow.add_node("extract_skills", self._extract_skills_node)
        workflow.add_node("parse_job_requirements", self._parse_job_requirements_node)
        workflow.add_node("calculate_match", self._calculate_match_node)
        workflow.add_node("generate_recommendation", self._generate_recommendation_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Set the entry point
        workflow.set_entry_point("parse_document")
        
        # Add conditional edges from document parser
        workflow.add_conditional_edges(
            "parse_document",
            self._check_parsing_success,
            {
                "success": "extract_skills",
                "error": "handle_error"
            }
        )
        
        # Add edge from skills extraction to job requirements
        workflow.add_edge("extract_skills", "parse_job_requirements")
        
        # Add conditional edge after job requirements
        workflow.add_conditional_edges(
            "parse_job_requirements",
            self._check_data_ready,
            {
                "ready": "calculate_match",
                "not_ready": "handle_error"
            }
        )
        
        # Add edge from matching to recommendation
        workflow.add_edge("calculate_match", "generate_recommendation")
        
        # Add final edges to END
        workflow.add_edge("generate_recommendation", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def _parse_document_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Node wrapper for document parser agent."""
        return self.document_parser(state)
    
    def _extract_skills_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Node wrapper for skills extractor agent."""
        return self.skills_extractor(state)
    
    def _parse_job_requirements_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Node wrapper for job requirements agent."""
        return self.job_requirements(state)
    
    def _calculate_match_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Node wrapper for matching agent."""
        return self.matching(state)
    
    def _generate_recommendation_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Node wrapper for recommendation agent."""
        return self.recommendation(state)
    
    def _handle_error_node(self, state: ScreeningState) -> Dict[str, Any]:
        """Handle errors and generate error output."""
        print("\n" + "="*50)
        print("[WARN] ERROR HANDLER: Processing errors...")
        print("="*50)
        
        errors = state.get("errors", [])
        print(f"Errors encountered: {errors}")
        
        # Generate error output
        final_output = {
            "match_score": 0.0,
            "recommendation": "Unable to process - Manual review required",
            "requires_human": True,
            "confidence": 0.0,
            "reasoning_summary": f"Processing failed: {'; '.join(errors) if errors else 'Unknown error'}"
        }
        
        return {
            **state,
            "final_output": final_output,
            "current_agent": "ErrorHandler"
        }
    
    def _check_parsing_success(self, state: ScreeningState) -> str:
        """Check if document parsing was successful."""
        if state.get("resume_text"):
            return "success"
        return "error"
    
    def _check_data_ready(self, state: ScreeningState) -> str:
        """Check if we have enough data for matching."""
        has_profile = state.get("candidate_profile") is not None
        has_requirements = state.get("job_requirements") is not None
        
        if has_profile and has_requirements:
            return "ready"
        return "not_ready"
    
    def run(self, resume_path: str, job_description: str) -> Dict[str, Any]:
        """
        Run the complete resume screening workflow.
        
        Args:
            resume_path: Path to the resume file (PDF or DOCX)
            job_description: Text of the job description
            
        Returns:
            Final output with match_score, recommendation, etc.
        """
        print("\n" + "="*60)
        print("[START] RESUME SCREENING SYSTEM - Starting Analysis")
        print("="*60)
        print(f"Resume: {resume_path}")
        print(f"Job Description: {job_description[:100]}...")
        print("="*60 + "\n")
        
        # Initialize state
        initial_state: ScreeningState = {
            "resume_path": resume_path,
            "job_description": job_description,
            "resume_text": None,
            "file_type": None,
            "candidate_profile": None,
            "job_requirements": None,
            "match_analysis": None,
            "final_output": None,
            "errors": [],
            "current_agent": ""
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        # Return the final output
        return final_state.get("final_output", {
            "match_score": 0.0,
            "recommendation": "Error - No output generated",
            "requires_human": True,
            "confidence": 0.0,
            "reasoning_summary": "System failed to generate output"
        })


def create_orchestrator() -> ResumeScreeningOrchestrator:
    """Factory function to create an orchestrator instance."""
    return ResumeScreeningOrchestrator()
