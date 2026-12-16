#pragma once

#include "../map_match_bench.hpp"

#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <streambuf>
#include <string>
#include <unordered_map>
#include <vector>

// Shared framework type aliases.
using Results = std::vector<algorithm_result>;
using GroundTruth = std::unordered_map<int, std::vector<int>>;
using Conditions = std::unordered_map<std::string, double>;

// Shared floating-point tolerance.
constexpr double tolerance = 0.0001;

// Assert that two floating-point values are approximately equal.
inline void assert_near(double actual, double expected)
{
    assert(std::abs(actual - expected) < tolerance);
}

// Capture benchmark tables while allowing the test to print its own summary.
class CoutCapture
{
private:
    std::streambuf* original_buffer;
    std::ostringstream captured_output;

public:
    CoutCapture()
        : original_buffer(std::cout.rdbuf(captured_output.rdbuf()))
    {
    }

    ~CoutCapture()
    {
        std::cout.rdbuf(original_buffer);
    }

    CoutCapture(const CoutCapture&) = delete;
    CoutCapture& operator=(const CoutCapture&) = delete;

    std::string str() const
    {
        return captured_output.str();
    }
};

// Create controlled benchmark results.
inline algorithm_result make_result(
    std::string name,
    int trajectory_id,
    double execution_time,
    double preprocessing_time,
    int observations)
{
    algorithm_result result;

    result.algorithm_name = name;
    result.trajectory_id = trajectory_id;
    result.matched_route = {1, 2, 3, 4};
    result.execution_time = execution_time;
    result.preprocessing_time = preprocessing_time;
    result.observation_count = observations;

    return result;
}
