"""
Comprehensive Test Suite for Resume Screening System
Tests all combinations of resumes and job descriptions to evaluate system performance.
"""
import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Tuple

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Force stdout to flush immediately
sys.stdout.reconfigure(line_buffering=True)

from config import config
from orchestrator import create_orchestrator


class TestResult:
    """Container for test results."""
    def __init__(self, resume: str, job: str, expected_match: str):
        self.resume = resume
        self.job = job
        self.expected_match = expected_match  # "high", "medium", "low"
        self.result = None
        self.error = None
        self.duration = 0
        self.passed = False


def run_comprehensive_tests():
    """Run comprehensive tests on all sample combinations."""
    
    print("\n" + "="*80)
    print("COMPREHENSIVE TEST SUITE - Resume Screening System")
    print("="*80)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")
    
    # Check configuration
    if not config.validate():
        print("[ERROR] Configuration validation failed!")
        return None
    
    # Define test cases
    # Format: (resume_path, job_file_path, expected_match_level)
    test_cases = [
        # Good matches - resume matches job role
        ("samples/resumes/backend_engineer.pdf", "samples/job_descriptions/backend_engineer.txt", "high"),
        ("samples/resumes/frontend_developer.pdf", "samples/job_descriptions/frontend_engineer.txt", "high"),
        
        # Medium matches - some skill overlap
        ("samples/resumes/backend_engineer.pdf", "samples/job_descriptions/data_scientist.txt", "medium"),
        ("samples/resumes/frontend_developer.pdf", "samples/job_descriptions/backend_engineer.txt", "medium"),
        
        # Poor matches - different fields
        ("samples/resumes/marketing_manager.pdf", "samples/job_descriptions/backend_engineer.txt", "low"),
        ("samples/resumes/marketing_manager.pdf", "samples/job_descriptions/data_scientist.txt", "low"),
        
        # Cross-checks
        ("samples/resumes/backend_engineer.pdf", "samples/job_descriptions/frontend_engineer.txt", "medium"),
        ("samples/resumes/frontend_developer.pdf", "samples/job_descriptions/data_scientist.txt", "low"),
        ("samples/resumes/marketing_manager.pdf", "samples/job_descriptions/frontend_engineer.txt", "low"),
    ]
    
    # Filter to only existing files
    valid_test_cases = []
    for resume, job, expected in test_cases:
        if os.path.exists(resume) and os.path.exists(job):
            valid_test_cases.append((resume, job, expected))
        else:
            print(f"[SKIP] Test case skipped - missing files: {resume} or {job}")
    
    if not valid_test_cases:
        print("[ERROR] No valid test cases found!")
        return None
    
    print(f"[INFO] Running {len(valid_test_cases)} test cases...\n")
    
    # Create orchestrator
    orchestrator = create_orchestrator()
    
    # Run tests
    results: List[TestResult] = []
    
    for i, (resume_path, job_file, expected) in enumerate(valid_test_cases, 1):
        print(f"\n{'='*80}")
        print(f"TEST {i}/{len(valid_test_cases)}")
        print(f"Resume: {resume_path}")
        print(f"Job: {job_file}")
        print(f"Expected Match Level: {expected.upper()}")
        print("="*80)
        
        test = TestResult(resume_path, job_file, expected)
        
        print(f"[PROGRESS] Starting Test {i}...")
        
        try:
            # Load job description
            with open(job_file, 'r', encoding='utf-8') as f:
                job_description = f.read()
            
            # Run screening
            start_time = time.time()
            result = orchestrator.run(resume_path, job_description)
            test.duration = time.time() - start_time
            
            test.result = result
            
            # Evaluate if test passed
            match_score = result.get("match_score", 0)
            if expected == "high" and match_score >= 0.70:
                test.passed = True
            elif expected == "medium" and 0.30 <= match_score < 0.70:
                test.passed = True
            elif expected == "low" and match_score < 0.50:
                test.passed = True
            else:
                test.passed = False  # Score doesn't align with expectation
            
            print(f"\n[RESULT] Match Score: {match_score:.2f}")
            print(f"[RESULT] Recommendation: {result.get('recommendation', 'N/A')}")
            print(f"[RESULT] Confidence: {result.get('confidence', 'N/A')}")
            print(f"[RESULT] Duration: {test.duration:.2f}s")
            print(f"[RESULT] Test Status: {'PASS' if test.passed else 'FAIL'}")
            
            # Add delay to respect API rate limits
            if i < len(valid_test_cases):
                print(f"[WAIT] Waiting {config.RETRY_DELAY}s before next test (Rate Limit Safety)...")
                time.sleep(config.RETRY_DELAY)
            
        except Exception as e:
            test.error = str(e)
            print(f"[ERROR] Test failed with exception: {e}")
        
        results.append(test)
    
    return results


def run_edge_case_tests():
    """Test edge cases and error handling."""
    
    print("\n" + "="*80)
    print("EDGE CASE TESTS - Resume Screening System")
    print("="*80)
    
    # Check configuration first
    if not config.validate():
        print("[SKIP] Edge case tests skipped - API key not configured")
        return []
    
    orchestrator = create_orchestrator()
    edge_results = []
    
    # Test 1: Non-existent file
    print("\n[TEST] Non-existent resume file...")
    try:
        result = orchestrator.run("nonexistent_file.pdf", "Some job description")
        edge_results.append({
            "test": "Non-existent file",
            "passed": result.get("requires_human", False) and result.get("match_score", 1) == 0,
            "result": result
        })
        print(f"   Result: {result}")
    except Exception as e:
        edge_results.append({
            "test": "Non-existent file",
            "passed": False,
            "error": str(e)
        })
        print(f"   Error: {e}")
    
    # Test 2: Empty job description
    print("\n[TEST] Empty job description...")
    if os.path.exists("samples/resumes/backend_engineer.pdf"):
        try:
            result = orchestrator.run("samples/resumes/backend_engineer.pdf", "")
            edge_results.append({
                "test": "Empty job description",
                "passed": result is not None,
                "result": result
            })
            print(f"   Result: Match Score={result.get('match_score', 'N/A')}")
        except Exception as e:
            edge_results.append({
                "test": "Empty job description",
                "passed": False,
                "error": str(e)
            })
            print(f"   Error: {e}")
    
    # Test 3: Very short job description
    print("\n[TEST] Very short job description...")
    if os.path.exists("samples/resumes/backend_engineer.pdf"):
        try:
            result = orchestrator.run("samples/resumes/backend_engineer.pdf", "Python developer needed")
            edge_results.append({
                "test": "Very short job description",
                "passed": result is not None and "match_score" in result,
                "result": result
            })
            print(f"   Result: Match Score={result.get('match_score', 'N/A')}")
        except Exception as e:
            edge_results.append({
                "test": "Very short job description",
                "passed": False,
                "error": str(e)
            })
            print(f"   Error: {e}")
    
    # Test 4: Very long job description
    print("\n[TEST] Very long job description...")
    if os.path.exists("samples/resumes/backend_engineer.pdf"):
        long_job = """
        Senior Staff Principal Software Engineer - Full Stack Development
        
        We are looking for an exceptional engineer with extensive experience in:
        """ + "\n- ".join([f"Skill {i}" for i in range(100)])
        
        try:
            result = orchestrator.run("samples/resumes/backend_engineer.pdf", long_job)
            edge_results.append({
                "test": "Very long job description",
                "passed": result is not None and "match_score" in result,
                "result": result
            })
            print(f"   Result: Match Score={result.get('match_score', 'N/A')}")
        except Exception as e:
            edge_results.append({
                "test": "Very long job description",
                "passed": False,
                "error": str(e)
            })
            print(f"   Error: {e}")
    
    return edge_results


def generate_test_report(main_results: List[TestResult], edge_results: List[Dict]):
    """Generate a comprehensive test report."""
    
    print("\n" + "="*80)
    print("TEST REPORT SUMMARY")
    print("="*80)
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "main_tests": {
            "total": len(main_results) if main_results else 0,
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "details": []
        },
        "edge_tests": {
            "total": len(edge_results) if edge_results else 0,
            "passed": 0,
            "failed": 0,
            "details": []
        },
        "scores": {
            "high_match_accuracy": 0,
            "medium_match_accuracy": 0,
            "low_match_accuracy": 0,
            "average_confidence": 0,
            "average_duration": 0
        }
    }
    
    if main_results:
        high_correct = 0
        high_total = 0
        medium_correct = 0
        medium_total = 0
        low_correct = 0
        low_total = 0
        total_confidence = 0
        total_duration = 0
        
        for result in main_results:
            detail = {
                "resume": result.resume,
                "job": result.job,
                "expected": result.expected_match,
                "passed": result.passed,
                "duration": result.duration
            }
            
            if result.result:
                detail["match_score"] = result.result.get("match_score", 0)
                detail["confidence"] = result.result.get("confidence", 0)
                detail["recommendation"] = result.result.get("recommendation", "N/A")
                total_confidence += result.result.get("confidence", 0)
            
            if result.error:
                detail["error"] = result.error
                report["main_tests"]["errors"] += 1
            elif result.passed:
                report["main_tests"]["passed"] += 1
            else:
                report["main_tests"]["failed"] += 1
            
            total_duration += result.duration
            
            # Track by expected level
            if result.expected_match == "high":
                high_total += 1
                if result.passed:
                    high_correct += 1
            elif result.expected_match == "medium":
                medium_total += 1
                if result.passed:
                    medium_correct += 1
            else:
                low_total += 1
                if result.passed:
                    low_correct += 1
            
            report["main_tests"]["details"].append(detail)
        
        # Calculate accuracies
        report["scores"]["high_match_accuracy"] = round(high_correct / high_total * 100, 1) if high_total > 0 else 0
        report["scores"]["medium_match_accuracy"] = round(medium_correct / medium_total * 100, 1) if medium_total > 0 else 0
        report["scores"]["low_match_accuracy"] = round(low_correct / low_total * 100, 1) if low_total > 0 else 0
        report["scores"]["average_confidence"] = round(total_confidence / len(main_results), 2) if main_results else 0
        report["scores"]["average_duration"] = round(total_duration / len(main_results), 2) if main_results else 0
    
    if edge_results:
        for result in edge_results:
            report["edge_tests"]["details"].append(result)
            if result.get("passed"):
                report["edge_tests"]["passed"] += 1
            else:
                report["edge_tests"]["failed"] += 1
    
    # Print summary
    print(f"\n[MAIN TEST RESULTS]:")
    print(f"   Total: {report['main_tests']['total']}")
    print(f"   [PASS] Passed: {report['main_tests']['passed']}")
    print(f"   [FAIL] Failed: {report['main_tests']['failed']}")
    print(f"   [WARN] Errors: {report['main_tests']['errors']}")
    
    print(f"\n[EDGE CASE TEST RESULTS]:")
    print(f"   Total: {report['edge_tests']['total']}")
    print(f"   [PASS] Passed: {report['edge_tests']['passed']}")
    print(f"   [FAIL] Failed: {report['edge_tests']['failed']}")
    
    print(f"\n[ACCURACY SCORES]:")
    print(f"   High Match Accuracy: {report['scores']['high_match_accuracy']}%")
    print(f"   Medium Match Accuracy: {report['scores']['medium_match_accuracy']}%")
    print(f"   Low Match Accuracy: {report['scores']['low_match_accuracy']}%")
    print(f"   Average Confidence: {report['scores']['average_confidence']}")
    print(f"   Average Duration: {report['scores']['average_duration']}s")
    
    # Overall score
    if report["main_tests"]["total"] > 0:
        overall_pass_rate = (report["main_tests"]["passed"] / report["main_tests"]["total"]) * 100
        print(f"\n[TARGET] OVERALL PASS RATE: {overall_pass_rate:.1f}%")
    
    # Save report
    report_path = "samples/outputs/test_report.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\n[FOLDER] Full report saved to: {report_path}")
    
    return report


if __name__ == "__main__":
    print("\n" + "="*40)
    print("\n   RESUME SCREENING SYSTEM - COMPREHENSIVE TEST SUITE")
    print("\n" + "="*40)
    
    # Run main tests
    main_results = run_comprehensive_tests()
    
    # Run edge case tests
    edge_results = run_edge_case_tests()
    
    # Generate report
    report = generate_test_report(main_results, edge_results)
    
    print("\n" + "="*80)
    print("TEST SUITE COMPLETED")
    print("="*80)
