#include "test_helpers.hpp"

#include <iomanip>
#include <iostream>

// Route accuracy.
void test_route_accuracy()
{
    GroundTruth truth = {
        {1, {1, 2, 3, 4}},
        {2, {5, 6, 7, 8}},
        {3, {11, 12, 13, 14}}
    };

    Results first = {
        make_result("A", 1, 100, 0, 100),
        make_result("A", 2, 100, 0, 100),
        make_result("A", 3, 100, 0, 100)
    };

    first[0].matched_route = {1, 2, 3, 4};
    first[1].matched_route = {5, 6, 9, 10};
    first[2].matched_route = {11, 15, 16, 17};

    Results second = first;
    for (auto& r : second)
        r.algorithm_name = "B";

    std::expected<void, std::string> result;
    {
        CoutCapture capture;
        result = compare(
            first, second, truth,
            first, second,
            {{"noise", 30.0}, {"interval", 15.0}}
        );
    }

    assert(result.has_value());

    const double expected[] = {1.0, 0.5, 0.25};

    for (size_t i = 0; i < first.size(); ++i)
    {
        for (const auto* dataset : {&first, &second})
        {
            assert_near((*dataset)[i].precision, expected[i]);
            assert_near((*dataset)[i].recall, expected[i]);
            assert_near((*dataset)[i].f1, expected[i]);
        }
    }

    auto a = aggregate_results(first);
    auto b = aggregate_results(second);

    std::cout << std::fixed << std::setprecision(4);
    std::cout << "    Algorithm A: Precision=" << a.precision
              << ", Recall=" << a.recall << ", F1=" << a.f1 << '\n';
    std::cout << "    Algorithm B: Precision=" << b.precision
              << ", Recall=" << b.recall << ", F1=" << b.f1 << '\n';
    std::cout << "    Trajectories evaluated: " << first.size() << '\n';
}

// Noise robustness.
void test_noise_robustness()
{
    GroundTruth truth = {
        {1, {1, 2, 3, 4}},
        {2, {5, 6, 7, 8}}
    };

    Results first = {
        make_result("A", 1, 100, 10, 100),
        make_result("A", 2, 100, 10, 100)
    };

    Results second = {
        make_result("B", 1, 120, 10, 100),
        make_result("B", 2, 120, 10, 100)
    };

    first[0].matched_route = {1, 2, 3, 4};
    first[1].matched_route = {5, 6, 7, 8};
    second[0].matched_route = {1, 2, 3, 4};
    second[1].matched_route = {5, 6, 7, 8};

    Results first_noisy = first;
    Results second_noisy = second;

    first_noisy[0].matched_route = {1, 2, 9, 10};
    first_noisy[1].matched_route = {5, 6, 9, 10};

    second_noisy[0].matched_route = {1, 2, 3, 9};
    second_noisy[1].matched_route = {5, 6, 7, 9};

    std::expected<void, std::string> result;
    {
        CoutCapture capture;
        result = compare(
            first, second, truth,
            first_noisy, second_noisy,
            {{"noise", 30.0}, {"interval", 15.0}}
        );
    }

    assert(result.has_value());

    auto baseline_a = aggregate_results(first);
    auto baseline_b = aggregate_results(second);
    auto noisy_a = aggregate_results(first_noisy);
    auto noisy_b = aggregate_results(second_noisy);

    assert_near(baseline_a.f1, 1.0);
    assert_near(baseline_b.f1, 1.0);
    assert_near(noisy_a.f1, 0.5);
    assert_near(noisy_b.f1, 0.75);

    double degradation_a = (baseline_a.f1 - noisy_a.f1) / baseline_a.f1 * 100;
    double degradation_b = (baseline_b.f1 - noisy_b.f1) / baseline_b.f1 * 100;

    assert_near(degradation_a, 50.0);
    assert_near(degradation_b, 25.0);
    assert(degradation_b < degradation_a);

    std::cout << std::fixed << std::setprecision(4);
    std::cout << "    Algorithm A: Baseline F1=" << baseline_a.f1
              << ", Noisy F1=" << noisy_a.f1
              << ", Degradation=" << std::setprecision(2) << degradation_a << "%\n";
    std::cout << std::setprecision(4)
              << "    Algorithm B: Baseline F1=" << baseline_b.f1
              << ", Noisy F1=" << noisy_b.f1
              << ", Degradation=" << std::setprecision(2) << degradation_b << "%\n";
}
