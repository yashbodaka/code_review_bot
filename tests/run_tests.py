"""Test runner for the Code Review Bot."""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path so we can import app module
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.review_chain import review_file
from security_issues import SECURITY_TESTS
from performance_issues import PERFORMANCE_TESTS
from bug_patterns import BUG_TESTS
from good_code import GOOD_CODE_TESTS


class TestRunner:
    def __init__(self):
        self.results = {"security": [], "performance": [], "bugs": [], "good_code": []}
        self.summary = {"total_tests": 0, "passed": 0, "failed": 0, "accuracy": 0.0, "false_negatives": 0}
    
    async def run_test_category(self, category_name, test_dict, category_key):
        print(f"\n{'='*60}")
        print(f"Testing {category_name.upper()}")
        print(f"{'='*60}")
        
        for filename, test_info in test_dict.items():
            code = test_info["code"]
            expected_count = test_info["expected_count"]
            description = test_info["description"]
            
            print(f"\n[TEST] {filename}")
            print(f"   {description}")
            
            review = await review_file(filename, code)
            actual_count = len(review.issues)
            
            passed = actual_count >= expected_count
            self.summary["total_tests"] += 1
            
            if passed:
                self.summary["passed"] += 1
                status = "[PASS]"
            else:
                self.summary["failed"] += 1
                status = "[FAIL]"
                self.summary["false_negatives"] += (expected_count - actual_count)
            
            print(f"   {status} - Expected {expected_count}, Found {actual_count}")
            
            if review.issues:
                for issue in review.issues:
                    print(f"     - [{issue.category}] Line {issue.line_number}: {issue.severity}")
            
            self.results[category_key].append({
                "filename": filename,
                "description": description,
                "expected": expected_count,
                "actual": actual_count,
                "passed": passed,
            })
    
    def calculate_accuracy(self):
        if self.summary["total_tests"] == 0:
            return
        self.summary["accuracy"] = (self.summary["passed"] / self.summary["total_tests"] * 100)
    
    def save_report(self, filepath="test_report.json"):
        self.calculate_accuracy()
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": self.summary,
            "results_by_category": self.results,
        }
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        return filepath, report
    
    def print_summary(self, report):
        summary = report["summary"]
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']}")
        print(f"Failed: {summary['failed']}")
        print(f"Accuracy: {summary['accuracy']:.1f}%")
        print(f"False Negatives: {summary['false_negatives']}")


async def main():
    runner = TestRunner()
    await runner.run_test_category("Security Issues", SECURITY_TESTS, "security")
    await runner.run_test_category("Performance Issues", PERFORMANCE_TESTS, "performance")
    await runner.run_test_category("Bug Patterns", BUG_TESTS, "bugs")
    await runner.run_test_category("Good Code Examples", GOOD_CODE_TESTS, "good_code")
    
    report_path, report = runner.save_report("test_report.json")
    runner.print_summary(report)
    
    print(f"\n[REPORT] Full report saved to: {report_path}")


if __name__ == "__main__":
    asyncio.run(main())
