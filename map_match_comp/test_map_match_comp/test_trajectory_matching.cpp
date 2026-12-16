#include "test_helpers.hpp"

#include <iostream>

void test_trajectory_matching()
{
    GroundTruth truth = {
        {1, {10, 20, 30, 40}},
        {2, {50, 60, 70, 80}},
        {3, {90, 100, 110, 120}},
        {99, {130, 140, 150, 160}}
    };

    Results first = {
        make_result("A", 1, 100, 10, 100),
        make_result("A", 2, 100, 10, 100),
        make_result("A", 3, 100, 10, 100)
    };

    Results second = {
        make_result("B", 3, 120, 10, 100),
        make_result("B", 1, 120, 10, 100),
        make_result("B", 2, 120, 10, 100)
    };

    first[0].matched_route = {10, 20, 30, 40};
    first[1].matched_route = {50, 60, 70, 80};
    first[2].matched_route = {90, 100, 110, 120};

    second[0].matched_route = {90, 100, 110, 120};
    second[1].matched_route = {10, 20, 30, 40};
    second[2].matched_route = {50, 60, 70, 80};

    Conditions conditions = {
        {"noise", 30.0},
        {"interval", 15.0}
    };

    std::expected<void, std::string> result;
    {
        CoutCapture capture;
        result = compare(
            first, second, truth,
            first, second, conditions
        );
    }

    assert(result.has_value());

    size_t correctly_matched = 0;

    // Verify correct ground-truth association despite shuffled order.
    for (const auto* dataset : {&first, &second})
    {
        for (const auto& actual : *dataset)
        {
            assert_near(actual.precision, 1.0);
            assert_near(actual.recall, 1.0);
            assert_near(actual.f1, 1.0);
        }
    }
    correctly_matched = first.size();

    // Mismatched trajectory IDs.
    Results invalid_second = second;
    invalid_second[0].trajectory_id = 99;

    const bool rejects_invalid_id = !compare(
        first, invalid_second, truth,
        first, invalid_second, conditions
    ).has_value();
    assert(rejects_invalid_id);

    // Different trajectory counts.
    Results incomplete_second = second;
    incomplete_second.pop_back();

    const bool rejects_incomplete_set = !compare(
        first, incomplete_second, truth,
        first, incomplete_second, conditions
    ).has_value();
    assert(rejects_incomplete_set);

    std::cout << "    Trajectories matched correctly: "
              << correctly_matched << '/' << first.size() << '\n';
    std::cout << "    Shuffled ordering handled: Yes\n";
    std::cout << "    Invalid trajectory ID rejected: "
              << (rejects_invalid_id ? "Yes" : "No") << '\n';
    std::cout << "    Incomplete trajectory set rejected: "
              << (rejects_incomplete_set ? "Yes" : "No") << '\n';
}
