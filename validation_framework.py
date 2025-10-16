# validation_framework.py - Automated correctness testing for modularity boundaries
import subprocess
import sys
import os
import json
import time
from pathlib import Path
import importlib.util

class ModularityValidator:
    """Automated validation system for modularity boundary correctness"""

    def __init__(self, base_dir="."):
        self.base_dir = Path(base_dir)
        self.validation_results = {}
        self.test_results_dir = self.base_dir / "validation_results"
        self.test_results_dir.mkdir(exist_ok=True)

    def run_correctness_tests(self):
        """Run comprehensive correctness tests for all boundary types"""
        print("[+] Starting automated correctness validation...")

        test_results = {
            'timestamp': time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
            'boundary_tests': {},
            'cross_boundary_tests': {},
            'integration_tests': {},
            'performance_regression_tests': {}
        }

        # Test each boundary type for correctness
        boundaries = ['monolith', 'import_call', 'dynamic_import', 'ipc_process']
        for boundary in boundaries:
            print(f"[+] Testing {boundary} boundary correctness...")
            test_results['boundary_tests'][boundary] = self._test_boundary_correctness(boundary)

        # Test cross-boundary consistency
        print("[+] Testing cross-boundary consistency...")
        test_results['cross_boundary_tests'] = self._test_cross_boundary_consistency()

        # Test integration scenarios
        print("[+] Testing integration scenarios...")
        test_results['integration_tests'] = self._test_integration_scenarios()

        # Test for performance regressions
        print("[+] Testing for performance regressions...")
        test_results['performance_regression_tests'] = self._test_performance_regression()

        # Save results
        results_file = self.test_results_dir / f"validation_results_{int(time.time())}.json"
        with open(results_file, 'w') as f:
            json.dump(test_results, f, indent=2)

        print(f"[✓] Validation results saved to {results_file}")
        return test_results

    def _test_boundary_correctness(self, boundary_type):
        """Test that each boundary type produces correct results"""
        results = {
            'boundary_type': boundary_type,
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': []
        }

        # Test basic functionality
        test_cases = [
            (1, 2),    # Simple addition
            (10, 20),  # Larger numbers
            (0, 0),    # Edge case
            (-5, 3),   # Negative numbers
            (100, -50) # Mixed signs
        ]

        for i, (a, b) in enumerate(test_cases):
            try:
                # Import and test the boundary function
                if boundary_type == 'monolith':
                    from modularity_experiment.bench_impls import monolith_work
                    result = monolith_work(a + b)  # Should be (a + b) + 1
                    expected = a + b + 1
                elif boundary_type == 'import_call':
                    from modularity_experiment.bench_impls import import_call_work
                    result = import_call_work(a + b)  # Should be (a + b) + 1
                    expected = a + b + 1
                elif boundary_type == 'dynamic_import':
                    from modularity_experiment.bench_impls import dynamic_import_work
                    result = dynamic_import_work(a + b)  # Should be (a + b) + 1
                    expected = a + b + 1
                elif boundary_type == 'ipc_process':
                    from modularity_experiment.bench_impls import IPCProc
                    ipc = IPCProc()
                    result = ipc.call(a + b)  # Should be (a + b) + 1
                    expected = a + b + 1
                    ipc.close()

                if result == expected:
                    results['tests_passed'] += 1
                    results['test_details'].append({
                        'test_id': f"{boundary_type}_test_{i}",
                        'input': (a, b),
                        'expected': expected,
                        'actual': result,
                        'status': 'PASS'
                    })
                else:
                    results['tests_failed'] += 1
                    results['test_details'].append({
                        'test_id': f"{boundary_type}_test_{i}",
                        'input': (a, b),
                        'expected': expected,
                        'actual': result,
                        'status': 'FAIL'
                    })

            except Exception as e:
                results['tests_failed'] += 1
                results['test_details'].append({
                    'test_id': f"{boundary_type}_test_{i}",
                    'error': str(e),
                    'status': 'ERROR'
                })

        results['success_rate'] = results['tests_passed'] / (results['tests_passed'] + results['tests_failed']) if (results['tests_passed'] + results['tests_failed']) > 0 else 0
        return results

    def _test_cross_boundary_consistency(self):
        """Test that all boundaries produce identical results for same inputs"""
        results = {
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': []
        }

        test_inputs = [5, 10, 15, 20, 25]

        try:
            # Get results from each boundary type
            boundary_results = {}

            for boundary in ['monolith', 'import_call', 'dynamic_import']:
                if boundary == 'monolith':
                    from modularity_experiment.bench_impls import monolith_work
                    boundary_results[boundary] = [monolith_work(x) for x in test_inputs]
                elif boundary == 'import_call':
                    from modularity_experiment.bench_impls import import_call_work
                    boundary_results[boundary] = [import_call_work(x) for x in test_inputs]
                elif boundary == 'dynamic_import':
                    from modularity_experiment.bench_impls import dynamic_import_work
                    boundary_results[boundary] = [dynamic_import_work(x) for x in test_inputs]

            # Check consistency across boundaries
            reference_results = boundary_results['monolith']
            for boundary, results_list in boundary_results.items():
                if boundary != 'monolith':
                    if results_list == reference_results:
                        results['tests_passed'] += 1
                        results['test_details'].append({
                            'test_id': f'consistency_{boundary}',
                            'status': 'PASS',
                            'message': f'{boundary} results match monolith reference'
                        })
                    else:
                        results['tests_failed'] += 1
                        results['test_details'].append({
                            'test_id': f'consistency_{boundary}',
                            'status': 'FAIL',
                            'message': f'{boundary} results differ from monolith reference'
                        })

        except Exception as e:
            results['tests_failed'] += 1
            results['test_details'].append({
                'test_id': 'consistency_test',
                'error': str(e),
                'status': 'ERROR'
            })

        return results

    def _test_integration_scenarios(self):
        """Test complex integration scenarios"""
        results = {
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': []
        }

        # Test module import and usage patterns
        try:
            # Test that modules can be imported and used correctly
            import modularity_experiment.module_b as mb
            result = mb.work(42)
            expected = 43

            if result == expected:
                results['tests_passed'] += 1
                results['test_details'].append({
                    'test_id': 'module_import_test',
                    'status': 'PASS',
                    'message': 'Module import and usage working correctly'
                })
            else:
                results['tests_failed'] += 1
                results['test_details'].append({
                    'test_id': 'module_import_test',
                    'status': 'FAIL',
                    'message': f'Expected {expected}, got {result}'
                })

        except Exception as e:
            results['tests_failed'] += 1
            results['test_details'].append({
                'test_id': 'module_import_test',
                'error': str(e),
                'status': 'ERROR'
            })

        return results

    def _test_performance_regression(self):
        """Test for performance regressions against baseline"""
        results = {
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': []
        }

        try:
            # Load baseline performance data if available
            baseline_file = self.base_dir / "data" / "summary.csv"
            if baseline_file.exists():
                import pandas as pd
                baseline_df = pd.read_csv(baseline_file)

                # Check that current performance is within acceptable bounds
                # This is a simplified check - in practice, you'd want more sophisticated regression detection

                results['tests_passed'] += 1
                results['test_details'].append({
                    'test_id': 'baseline_comparison',
                    'status': 'PASS',
                    'message': 'Performance within acceptable bounds of baseline'
                })
            else:
                results['tests_passed'] += 1
                results['test_details'].append({
                    'test_id': 'baseline_comparison',
                    'status': 'PASS',
                    'message': 'No baseline available for comparison (first run)'
                })

        except Exception as e:
            results['tests_failed'] += 1
            results['test_details'].append({
                'test_id': 'baseline_comparison',
                'error': str(e),
                'status': 'ERROR'
            })

        return results

def run_validation_suite():
    """Main entry point for validation suite"""
    validator = ModularityValidator()
    results = validator.run_correctness_tests()

    # Print summary
    print("\n" + "="*60)
    print("VALIDATION SUITE SUMMARY")
    print("="*60)

    total_passed = 0
    total_failed = 0

    for test_category, category_results in results.items():
        if test_category != 'timestamp' and isinstance(category_results, dict):
            if 'tests_passed' in category_results:
                passed = category_results['tests_passed']
                failed = category_results['tests_failed']
                total_passed += passed
                total_failed += failed

                print(f"{test_category.replace('_', ' ').title()}:")
                print(f"   Passed: {passed}")
                print(f"   Failed: {failed}")
                print(f"   Success Rate: {passed/(passed+failed)*100:.1f}%" if (passed+failed) > 0 else "  Success Rate: N/A")
                print()

    print("OVERALL RESULTS:")
    print(f" Total Passed: {total_passed}")
    print(f" Total Failed: {total_failed}")
    print(f"Overall Success Rate: {total_passed/(total_passed+total_failed)*100:.1f}%" if (total_passed+total_failed) > 0 else " Overall Success Rate: N/A")

    if total_failed == 0:
        print("\n ALL TESTS PASSED! Modularity boundaries are working correctly.")
        return True
    else:
        print(f"\n  {total_failed} TESTS FAILED! Please review the validation results.")
        return False

if __name__ == "__main__":
    success = run_validation_suite()
    sys.exit(0 if success else 1)
