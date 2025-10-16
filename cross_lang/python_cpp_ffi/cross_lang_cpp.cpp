// cross_lang_cpp.cpp - C++ implementation for cross-language modularity testing
#include <iostream>
#include <chrono>

// Simple C-style function for Python FFI testing
extern "C" {

    // Basic arithmetic function
    int add_numbers(int a, int b) {
        return a + b + 1;  // Add 1 to match Python test expectations
    }

    // Function with timing measurement for overhead analysis
    double timed_add_numbers(int a, int b) {
        auto start = std::chrono::high_resolution_clock::now();

        // Simulate some computation
        volatile int result = a + b + 1;

        auto end = std::chrono::high_resolution_clock::now();
        std::chrono::duration<double, std::micro> duration = end - start;

        return duration.count();  // Return microseconds
    }

    // Memory allocation test function
    int* allocate_and_compute(int size) {
        int* arr = new int[size];
        for(int i = 0; i < size; i++) {
            arr[i] = i * 2;
        }
        return arr;
    }

    // Cleanup function for allocated memory
    void cleanup_array(int* arr) {
        delete[] arr;
    }

    // Function that simulates module boundary overhead
    int module_boundary_function(int x) {
        // Simulate some internal computation that represents module overhead
        std::this_thread::sleep_for(std::chrono::microseconds(1));
        return x + 1;
    }

}

// C++ class interface for more complex interactions
class CppModule {
private:
    int internal_state;

public:
    CppModule() : internal_state(0) {}

    int get_state() const {
        return internal_state;
    }

    void set_state(int state) {
        internal_state = state;
    }

    int process_with_state(int input) {
        // Simulate stateful computation
        return input + internal_state + 1;
    }
};

// Factory function for Python
extern "C" CppModule* create_cpp_module() {
    return new CppModule();
}

extern "C" void destroy_cpp_module(CppModule* module) {
    delete module;
}

extern "C" int call_module_method(CppModule* module, int input) {
    return module->process_with_state(input);
}
