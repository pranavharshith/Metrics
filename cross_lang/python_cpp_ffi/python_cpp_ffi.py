# python_cpp_ffi.py - Python interface for C++ cross-language modularity testing
import ctypes
import os
import time
import psutil
from pathlib import Path

class CppFFIModule:
    """Python interface for C++ FFI testing"""

    def __init__(self):
        self.cpp_lib = None
        self.cpp_module = None
        self._load_cpp_library()

    def _load_cpp_library(self):
        """Load the compiled C++ library"""
        # Try to find the compiled library
        lib_path = None

        # Check for compiled library in various locations
        possible_paths = [
            "cross_lang/python_cpp_ffi/cross_lang_cpp.so",  # Linux
            "cross_lang/python_cpp_ffi/cross_lang_cpp.dll",  # Windows
            "cross_lang/python_cpp_ffi/libcross_lang_cpp.so",  # Linux alternative
        ]

        for path in possible_paths:
            if os.path.exists(path):
                lib_path = path
                break

        if lib_path is None:
            # Try to compile if source exists but binary doesn't
            cpp_source = "cross_lang/python_cpp_ffi/cross_lang_cpp.cpp"
            if os.path.exists(cpp_source):
                print("[+] C++ source found, attempting compilation...")
                self._compile_cpp_library()
                # Try again after compilation
                for path in possible_paths:
                    if os.path.exists(path):
                        lib_path = path
                        break

        if lib_path is None:
            print("[-] C++ library not found and compilation failed")
            print("[-] Cross-language tests will be skipped")
            return

        try:
            self.cpp_lib = ctypes.CDLL(lib_path)
            print(f"[+] Loaded C++ library: {lib_path}")

            # Set up function signatures
            self.cpp_lib.add_numbers.argtypes = [ctypes.c_int, ctypes.c_int]
            self.cpp_lib.add_numbers.restype = ctypes.c_int

            self.cpp_lib.timed_add_numbers.argtypes = [ctypes.c_int, ctypes.c_int]
            self.cpp_lib.timed_add_numbers.restype = ctypes.c_double

            # Set up class interface functions
            self.cpp_lib.create_cpp_module.restype = ctypes.c_void_p
            self.cpp_lib.destroy_cpp_module.argtypes = [ctypes.c_void_p]
            self.cpp_lib.call_module_method.argtypes = [ctypes.c_void_p, ctypes.c_int]
            self.cpp_lib.call_module_method.restype = ctypes.c_int

        except Exception as e:
            print(f"[-] Failed to load C++ library: {e}")
            self.cpp_lib = None

    def _compile_cpp_library(self):
        """Attempt to compile C++ library"""
        try:
            import subprocess

            # Detect platform and compiler
            if os.name == 'nt':  # Windows
                compiler = 'g++' if self._check_command('g++') else 'cl'
                if compiler == 'g++':
                    # Use MinGW on Windows
                    cmd = [
                        'g++', '-shared', '-o',
                        'cross_lang/python_cpp_ffi/cross_lang_cpp.dll',
                        'cross_lang/python_cpp_ffi/cross_lang_cpp.cpp',
                        '-Wl,--out-implib,cross_lang/python_cpp_ffi/libcross_lang_cpp.a'
                    ]
                else:
                    print("[-] Visual Studio compiler not supported in automated build")
                    return False
            else:  # Unix-like
                cmd = [
                    'g++', '-std=c++11', '-shared', '-fPIC', '-o',
                    'cross_lang/python_cpp_ffi/cross_lang_cpp.so',
                    'cross_lang/python_cpp_ffi/cross_lang_cpp.cpp'
                ]

            print(f"[+] Compiling C++ library with: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print("[+] C++ compilation successful")
                return True
            else:
                print(f"[-] C++ compilation failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"[-] Compilation error: {e}")
            return False

    def _check_command(self, command):
        """Check if a command is available"""
        try:
            import subprocess
            subprocess.run([command, '--version'], capture_output=True)
            return True
        except:
            return False

    def add_numbers(self, a, b):
        """Call C++ add_numbers function"""
        if self.cpp_lib is None:
            raise RuntimeError("C++ library not loaded")

        return self.cpp_lib.add_numbers(a, b)

    def timed_add_numbers(self, a, b):
        """Call C++ function with timing measurement"""
        if self.cpp_lib is None:
            raise RuntimeError("C++ library not loaded")

        return self.cpp_lib.timed_add_numbers(a, b)

    def create_module(self):
        """Create a C++ module instance"""
        if self.cpp_lib is None:
            raise RuntimeError("C++ library not loaded")

        return self.cpp_lib.create_cpp_module()

    def call_module_method(self, module_ptr, input_val):
        """Call a method on a C++ module instance"""
        if self.cpp_lib is None:
            raise RuntimeError("C++ library not loaded")

        return self.cpp_lib.call_module_method(module_ptr, input_val)

    def destroy_module(self, module_ptr):
        """Destroy a C++ module instance"""
        if self.cpp_lib is None:
            raise RuntimeError("C++ library not loaded")

        self.cpp_lib.destroy_cpp_module(module_ptr)

def python_call_cpp(x):
    """Python function that calls C++ via FFI"""
    try:
        cpp_module = CppFFIModule()
        return cpp_module.add_numbers(x, 0)  # Call with dummy second parameter
    except Exception as e:
        print(f"[-] C++ FFI call failed: {e}")
        return x + 1  # Fallback to Python implementation

def measure_cpp_ffi_overhead():
    """Measure the overhead of Python ↔ C++ FFI calls"""
    print("[+] Measuring Python ↔ C++ FFI overhead...")

    # Test basic functionality
    cpp_module = CppFFIModule()

    if cpp_module.cpp_lib is None:
        print("[-] C++ library not available, skipping FFI tests")
        return None

    # Test cases
    test_cases = [1, 10, 100, 1000, 10000]

    results = {
        'boundary_type': 'python_cpp_ffi',
        'test_results': [],
        'overhead_measurements': {}
    }

    for test_val in test_cases:
        # Measure C++ call overhead
        mem_before = psutil.Process(os.getpid()).memory_info().rss

        start_time = time.perf_counter()
        result = cpp_module.add_numbers(test_val, 0)
        end_time = time.perf_counter()

        mem_after = psutil.Process(os.getpid()).memory_info().rss

        latency = (end_time - start_time) * 1e6  # Convert to microseconds
        memory_delta = mem_after - mem_before

        results['test_results'].append({
            'input': test_val,
            'output': result,
            'latency_us': latency,
            'memory_delta': memory_delta
        })

    # Calculate average overhead
    latencies = [r['latency_us'] for r in results['test_results']]
    results['overhead_measurements'] = {
        'avg_latency_us': sum(latencies) / len(latencies),
        'min_latency_us': min(latencies),
        'max_latency_us': max(latencies),
        'total_measurements': len(latencies)
    }

    print(f"[+] C++ FFI average latency: {results['overhead_measurements']['avg_latency_us']:.3f} µs")

    return results

# Standalone test function
if __name__ == "__main__":
    print("Testing Python ↔ C++ FFI modularity boundary...")

    # Test basic functionality
    try:
        cpp_module = CppFFIModule()
        result = cpp_module.add_numbers(5, 3)
        print(f"C++ function result: {result}")
        print("C++ FFI boundary test passed")
    except Exception as e:
        print(f" C++ FFI test failed: {e}")

    # Test overhead measurement
    overhead_results = measure_cpp_ffi_overhead()
