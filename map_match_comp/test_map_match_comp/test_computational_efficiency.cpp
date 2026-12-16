#include "test_helpers.hpp"

#include <iomanip>
#include <iostream>

void test_computational_efficiency()
{
    GroundTruth truth = {
        {1, {1, 2, 3, 4}},
        {2, {1, 2, 3, 4}},
        {3, {1, 2, 3, 4}}
    };

    Results first = {
        make_result("A", 1, 100, 10, 100),
        make_result("A", 2, 200, 20, 200),
        make_result("A", 3, 300, 30, 300)
    };

    Results second = {
        make_result("B", 1, 200, 20, 100),
        make_result("B", 2, 400, 40, 200),
        make_result("B", 3, 600, 60, 300)
    };

    Results first_noisy = {
        make_result("A", 1, 200, 10, 100),
        make_result("A", 2, 400, 20, 200),
        make_result("A", 3, 600, 30, 300)
    };

    Results second_noisy = {
        make_result("B", 1, 400, 20, 100),
        make_result("B", 2, 800, 40, 200),
        make_result("B", 3, 1200, 60, 300)
    };

    Conditions conditions = {
        {"noise", 30.0},
        {"interval", 15.0}
    };

    std::string benchmark_output;
    std::expected<void, std::string> result;
    {
        CoutCapture capture;
        result = compare(
            first, second, truth,
            first_noisy, second_noisy, conditions
        );
        benchmark_output = capture.str();
    }

    assert(result.has_value());

    // Verify execution time and throughput for every result.
    const Results* datasets[] = {
        &first, &second, &first_noisy, &second_noisy
    };

    const double expected_times[] = {
        100, 200, 300,
        200, 400, 600,
        200, 400, 600,
        400, 800, 1200
    };

    const double expected_throughput[] = {
        1000, 1000, 1000,
        500, 500, 500,
        500, 500, 500,
        250, 250, 250
    };

    for (size_t i = 0; i < 4; ++i)
    {
        for (size_t j = 0; j < 3; ++j)
        {
            const auto& actual = (*datasets[i])[j];
            size_t index = i * 3 + j;

            assert_near(actual.execution_time, expected_times[index]);
            assert_near(actual.throughput, expected_throughput[index]);
        }
    }

    // Verify aggregation.
    auto a = aggregate_results(first);
    auto b = aggregate_results(second);
    auto a_noisy = aggregate_results(first_noisy);
    auto b_noisy = aggregate_results(second_noisy);

    assert_near(a.execution_time, 200);
    assert_near(a.total_execution_time, 600);
    assert_near(a.preprocessing_time, 60);
    assert_near(a.throughput, 1000);
    assert(a.observation_count == 600);

    assert_near(b.execution_time, 400);
    assert_near(b.total_execution_time, 1200);
    assert_near(b.preprocessing_time, 120);
    assert_near(b.throughput, 500);
    assert(b.observation_count == 600);

    assert_near(a_noisy.execution_time, 400);
    assert_near(a_noisy.total_execution_time, 1200);
    assert_near(a_noisy.throughput, 500);

    assert_near(b_noisy.execution_time, 800);
    assert_near(b_noisy.total_execution_time, 2400);
    assert_near(b_noisy.throughput, 250);

    // Verify reported speedup.
    assert(benchmark_output.find("0.500x") != std::string::npos);

    // Verify performance verdict.
    assert(a.execution_time < b.execution_time);
    assert(a.throughput > b.throughput);

    const double speedup = a.execution_time / b.execution_time;

    std::cout << std::fixed << std::setprecision(2);
    std::cout << "    Algorithm A: Mean time=" << a.execution_time
              << " ms, Throughput=" << a.throughput << " obs/sec\n";
    std::cout << "    Algorithm B: Mean time=" << b.execution_time
              << " ms, Throughput=" << b.throughput << " obs/sec\n";
    std::cout << "    Total execution time: A=" << a.total_execution_time
              << " ms, B=" << b.total_execution_time << " ms\n";
    std::cout << "    Speedup (A/B): " << speedup << "x\n";
}
