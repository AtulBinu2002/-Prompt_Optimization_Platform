#!/usr/bin/env python3

import requests
import json
import sys
import time
from datetime import datetime

class PromptOptimizationAPITester:
    def __init__(self, base_url="https://promptify-10.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            'name': name,
            'success': success,
            'details': details
        })

    def run_test(self, name, method, endpoint, expected_status=200, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else f"{self.api_url}/"
        headers = {'Content-Type': 'application/json'}
        
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            
            if success:
                try:
                    response_data = response.json()
                    self.log_test(name, True, f"Status: {response.status_code}")
                    return True, response_data
                except json.JSONDecodeError:
                    self.log_test(name, True, f"Status: {response.status_code} (No JSON response)")
                    return True, {}
            else:
                try:
                    error_data = response.json()
                    self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}. Error: {error_data}")
                except:
                    self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}. Response: {response.text[:200]}")
                return False, {}

        except requests.exceptions.Timeout:
            self.log_test(name, False, f"Request timeout after {timeout}s")
            return False, {}
        except requests.exceptions.ConnectionError:
            self.log_test(name, False, "Connection error - server may be down")
            return False, {}
        except Exception as e:
            self.log_test(name, False, f"Unexpected error: {str(e)}")
            return False, {}

    def test_basic_connectivity(self):
        """Test basic API connectivity"""
        print("\n" + "="*60)
        print("🚀 TESTING BASIC CONNECTIVITY")
        print("="*60)
        
        success, data = self.run_test(
            "API Root Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_template_operations(self):
        """Test template CRUD operations"""
        print("\n" + "="*60)
        print("📝 TESTING TEMPLATE OPERATIONS")
        print("="*60)
        
        # Test GET templates
        success, templates = self.run_test(
            "Get All Templates",
            "GET",
            "templates",
            200
        )
        
        if not success:
            return False
            
        print(f"   Found {len(templates)} existing templates")
        
        # Test POST template creation
        new_template = {
            "name": "Test Template",
            "content": "You are a helpful assistant. Please {action} about {topic} in a {style} manner.",
            "category": "Testing",
            "tags": "test,automation,api"
        }
        
        success, created_template = self.run_test(
            "Create New Template",
            "POST",
            "templates",
            200,
            new_template
        )
        
        if success and created_template:
            template_id = created_template.get('id')
            print(f"   Created template with ID: {template_id}")
            
            # Test GET specific template
            success, template = self.run_test(
                "Get Specific Template",
                "GET",
                f"templates/{template_id}",
                200
            )
            
            if success:
                print(f"   Retrieved template: {template.get('name')}")
        
        # Test template search and filtering
        success, filtered = self.run_test(
            "Search Templates",
            "GET",
            "templates?search=test&category=Testing",
            200
        )
        
        return success

    def test_genetic_algorithm(self):
        """Test genetic algorithm endpoint"""
        print("\n" + "="*60)
        print("🧬 TESTING GENETIC ALGORITHM")
        print("="*60)
        
        genetic_request = {
            "base_prompt": "Write a creative story about artificial intelligence.",
            "target_improvements": ["clarity", "creativity", "engagement", "detail"],
            "population_size": 5,
            "generations": 2
        }
        
        success, result = self.run_test(
            "Generate Prompt Variations",
            "POST",
            "generate-variations",
            200,
            genetic_request,
            timeout=60  # Longer timeout for genetic algorithm
        )
        
        if success and result:
            variations = result.get('variations', [])
            execution_time = result.get('execution_time', 0)
            print(f"   Generated {len(variations)} variations in {execution_time:.2f}s")
            
            for i, variation in enumerate(variations[:3]):  # Show first 3
                print(f"   Variation {i+1}: {variation[:100]}...")
        
        return success

    def test_prompt_evaluation(self):
        """Test prompt evaluation with OpenAI"""
        print("\n" + "="*60)
        print("🎯 TESTING PROMPT EVALUATION")
        print("="*60)
        
        evaluation_request = {
            "prompt": "Explain quantum computing in simple terms.",
            "test_input": "What is quantum computing?",
            "evaluation_criteria": ["clarity", "accuracy", "completeness"]
        }
        
        success, result = self.run_test(
            "Evaluate Prompt Quality",
            "POST",
            "evaluate-prompt",
            200,
            evaluation_request,
            timeout=60  # Longer timeout for OpenAI API
        )
        
        if success and result:
            evaluation = result.get('evaluation', {})
            execution_time = result.get('execution_time', 0)
            performance_id = result.get('performance_id')
            
            print(f"   Evaluation completed in {execution_time:.2f}s")
            print(f"   Performance ID: {performance_id}")
            
            if 'overall_score' in evaluation:
                print(f"   Overall Score: {evaluation['overall_score']}")
            
            if 'scores' in evaluation:
                print(f"   Detailed Scores: {evaluation['scores']}")
        
        return success

    def test_ab_testing(self):
        """Test A/B testing functionality"""
        print("\n" + "="*60)
        print("⚖️  TESTING A/B TESTING")
        print("="*60)
        
        # Test creating A/B test
        ab_test_request = {
            "test_name": "Creative vs Technical Writing Test",
            "prompt_a": "Write a creative story about space exploration.",
            "prompt_b": "Provide a technical analysis of space exploration methods."
        }
        
        success, result = self.run_test(
            "Create A/B Test",
            "POST",
            "ab-test",
            200,
            ab_test_request,
            timeout=90  # Longer timeout for OpenAI API calls
        )
        
        if success and result:
            test_id = result.get('id')
            winner = result.get('winner')
            confidence = result.get('confidence_score', 0)
            
            print(f"   Test ID: {test_id}")
            print(f"   Winner: Prompt {winner}")
            print(f"   Confidence: {confidence:.2%}")
            
            results = result.get('results', {})
            if results:
                print(f"   Score A: {results.get('score_a')}")
                print(f"   Score B: {results.get('score_b')}")
        
        # Test getting A/B tests
        success, tests = self.run_test(
            "Get A/B Tests",
            "GET",
            "ab-tests",
            200
        )
        
        if success:
            print(f"   Found {len(tests)} A/B tests in history")
        
        return success

    def test_analytics(self):
        """Test analytics endpoints"""
        print("\n" + "="*60)
        print("📊 TESTING ANALYTICS")
        print("="*60)
        
        # Test performance analytics
        success, perf_data = self.run_test(
            "Get Performance Analytics",
            "GET",
            "analytics/performance",
            200
        )
        
        if success and perf_data:
            stats = perf_data.get('stats', {})
            recent_data = perf_data.get('recent_data', [])
            
            print(f"   Total Evaluations: {stats.get('total_evaluations', 0)}")
            print(f"   Average Quality: {stats.get('avg_quality', 0)}")
            print(f"   Average Response Time: {stats.get('avg_response_time', 0):.2f}s")
            print(f"   Recent Data Points: {len(recent_data)}")
        
        # Test usage analytics
        success, usage_data = self.run_test(
            "Get Usage Analytics",
            "GET",
            "analytics/usage",
            200
        )
        
        if success and usage_data:
            category_usage = usage_data.get('category_usage', [])
            endpoint_stats = usage_data.get('endpoint_stats', [])
            
            print(f"   Template Categories: {len(category_usage)}")
            print(f"   API Endpoints Tracked: {len(endpoint_stats)}")
            
            for category in category_usage:
                print(f"     - {category.get('category')}: {category.get('count')} templates")
        
        return success

    def run_all_tests(self):
        """Run all API tests"""
        print("🧪 PROMPT OPTIMIZATION PLATFORM API TESTING")
        print("=" * 80)
        print(f"Testing API at: {self.api_url}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Run all test suites
        tests = [
            self.test_basic_connectivity,
            self.test_template_operations,
            self.test_genetic_algorithm,
            self.test_prompt_evaluation,
            self.test_ab_testing,
            self.test_analytics
        ]
        
        for test in tests:
            try:
                test()
                time.sleep(1)  # Brief pause between test suites
            except Exception as e:
                print(f"\n❌ Test suite failed with error: {str(e)}")
        
        # Print final results
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print("📋 TEST SUMMARY")
        print("="*80)
        
        print(f"Total Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%" if self.tests_run > 0 else "No tests run")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        
        # Show passed tests summary
        passed_tests = [test for test in self.test_results if test['success']]
        if passed_tests:
            print(f"\n✅ PASSED TESTS ({len(passed_tests)}):")
            for test in passed_tests:
                print(f"   • {test['name']}")
        
        print("\n" + "="*80)
        
        return 0 if self.tests_passed == self.tests_run else 1

def main():
    """Main test execution"""
    tester = PromptOptimizationAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())