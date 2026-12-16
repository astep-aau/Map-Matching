// runner.cpp
#define main map_match_bench_main
#include "../map_match_bench.cpp"
#undef main

#include "test_helpers.hpp"

#include <iostream>

void test_computational_efficiency();
void test_input_validation();
void test_route_accuracy();
void test_noise_robustness();
void test_trajectory_matching();

void run_test(const char* name, void (*test)())
{
    std::cout << "\n[" << name << "]\n";
    test();
    std::cout << "    [PASS]\n";
}

int main()
{
    std::cout << "\n=============================== MAP MATCH TEST SUITE ===============================\n";

    run_test("1. ROUTE ACCURACY", test_route_accuracy);
    run_test("2. NOISE ROBUSTNESS", test_noise_robustness);
    run_test("3. COMPUTATIONAL EFFICIENCY", test_computational_efficiency);
    run_test("4. INPUT VALIDATION", test_input_validation);
    run_test("5. TRAJECTORY MATCHING", test_trajectory_matching);

    std::cout << "\n=============================== ALL TESTS PASSED ===============================\n";
    return 0;
}
