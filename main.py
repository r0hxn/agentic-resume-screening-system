"""
Resume Screening System - Main Entry Point

An agentic resume screening and shortlisting assistant that evaluates
candidates against job requirements using multiple specialized agents.

Usage:
    python main.py --resume <path_to_resume> --job "<job_description>"
    python main.py --resume samples/resumes/sample.pdf --job-file samples/job_descriptions/backend.txt
    python main.py --demo  # Run with sample data
"""
import argparse
import json
import os
import sys
from typing import Optional

from config import config
from orchestrator import create_orchestrator


def load_job_description(file_path: str) -> str:
    """Load job description from a file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def save_output(output: dict, output_path: str):
    """Save output to a JSON file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2)
    print(f"\n[FOLDER] Output saved to: {output_path}")


def run_screening(resume_path: str, job_description: str, output_path: Optional[str] = None) -> dict:
    """
    Run the resume screening process.
    
    Args:
        resume_path: Path to the resume file
        job_description: Job description text
        output_path: Optional path to save JSON output
        
    Returns:
        Screening result dictionary
    """
    # Validate configuration
    if not config.validate():
        print("\n[ERROR] Configuration error. Please set GOOGLE_API_KEY environment variable.")
        print("   You can get a free API key from: https://aistudio.google.com/")
        sys.exit(1)
    
    # Create orchestrator and run
    orchestrator = create_orchestrator()
    result = orchestrator.run(resume_path, job_description)
    
    # Save output if path provided
    if output_path:
        save_output(result, output_path)
    
    return result


def run_demo():
    """Run a demo with sample data."""
    print("\n[TARGET] Running demo mode with sample data...\n")
    
    # Check for sample resume
    sample_resume = "samples/resumes/backend_engineer.pdf"
    if not os.path.exists(sample_resume):
        print(f"[ERROR] Sample resume not found at {sample_resume}")
        print("   Please create sample files first or provide your own resume.")
        sys.exit(1)
    
    # Sample job description
    sample_job = """
    Backend Engineer - Python
    
    We're looking for a Backend Engineer to join our growing team.
    
    Requirements:
    - 3+ years of experience with Python
    - Strong understanding of REST APIs
    - Experience with PostgreSQL or similar databases
    - Familiarity with Docker and containerization
    - Good problem-solving skills
    
    Preferred:
    - Experience with FastAPI or Django
    - Knowledge of message queues (RabbitMQ, Kafka)
    - AWS experience
    - CI/CD experience
    
    Responsibilities:
    - Design and implement backend services
    - Write clean, maintainable code
    - Participate in code reviews
    - Collaborate with frontend team
    """
    
    result = run_screening(sample_resume, sample_job, "samples/outputs/demo_output.json")
    
    print("\n" + "="*60)
    print("[LIST] DEMO COMPLETE - Final Output:")
    print("="*60)
    print(json.dumps(result, indent=2))
    
    return result


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Resume Screening System - Evaluate candidates against job requirements",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --resume resume.pdf --job "We need a Python developer with 3+ years experience"
  python main.py --resume resume.docx --job-file job_description.txt
  python main.py --resume resume.pdf --job "..." --output result.json
  python main.py --demo
        """
    )
    
    parser.add_argument(
        "--resume", "-r",
        help="Path to resume file (PDF or DOCX)"
    )
    
    parser.add_argument(
        "--job", "-j",
        help="Job description text (in quotes)"
    )
    
    parser.add_argument(
        "--job-file", "-jf",
        help="Path to file containing job description"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Path to save JSON output"
    )
    
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run with sample data"
    )
    
    args = parser.parse_args()
    
    # Demo mode
    if args.demo:
        run_demo()
        return
    
    # Validate arguments
    if not args.resume:
        parser.error("--resume is required unless using --demo")
    
    if not args.job and not args.job_file:
        parser.error("Either --job or --job-file is required unless using --demo")
    
    # Get job description
    if args.job_file:
        if not os.path.exists(args.job_file):
            print(f"[ERROR] Job description file not found: {args.job_file}")
            sys.exit(1)
        job_description = load_job_description(args.job_file)
    else:
        job_description = args.job
    
    # Validate resume exists
    if not os.path.exists(args.resume):
        print(f"[ERROR] Resume file not found: {args.resume}")
        sys.exit(1)
    
    # Run screening
    result = run_screening(args.resume, job_description, args.output)
    
    # Print result
    print("\n" + "="*60)
    print("[LIST] SCREENING COMPLETE - Final Output:")
    print("="*60)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
