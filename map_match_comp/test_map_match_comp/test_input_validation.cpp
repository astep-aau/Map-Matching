#include "test_helpers.hpp"

#include <iostream>
#include <limits>

struct TestInput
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

    Results first_noisy = first;
    Results second_noisy = second;

    Conditions conditions = {
        {"noise", 30.0},
        {"interval", 15.0}
    };
};

bool expect_rejected(TestInput input)
{
    auto result = compare(
        input.first, input.second, input.truth,
        input.first_noisy, input.second_noisy, input.conditions
    );

    return !result.has_value();
}

void test_input_validation()
{
    const double inf = std::numeric_limits<double>::infinity();
    size_t tested = 0;
    size_t rejected = 0;

    auto check = [&](TestInput input)
    {
        ++tested;
        const bool was_rejected = expect_rejected(input);
        rejected += was_rejected ? 1 : 0;
        assert(was_rejected);
    };

    // Invalid result data.
    {
        TestInput input;
        input.first.clear();
        check(input);
    }
    {
        TestInput input;
        input.first[0].execution_time = -100;
        check(input);
    }
    {
        TestInput input;
        input.first[0].execution_time = 0;
        check(input);
    }
    {
        TestInput input;
        input.first[0].execution_time = inf;
        check(input);
    }
    {
        TestInput input;
        input.first[0].preprocessing_time = -10;
        check(input);
    }
    {
        TestInput input;
        input.first[0].observation_count = -1;
        check(input);
    }
    {
        TestInput input;
        input.first[0].algorithm_name.clear();
        check(input);
    }
    {
        TestInput input;
        input.first[1].trajectory_id = 1;
        check(input);
    }
    {
        TestInput input;
        input.first[0].trajectory_id = 99;
        check(input);
    }
    {
        TestInput input;
        input.first[0].matched_route = {1, -2, 3};
        check(input);
    }

    // Invalid ground truth.
    {
        TestInput input;
        input.truth[1].clear();
        check(input);
    }
    {
        TestInput input;
        input.truth[1] = {1, -2, 3};
        check(input);
    }

    // Invalid experiment conditions.
    {
        TestInput input;
        input.conditions.erase("noise");
        check(input);
    }
    {
        TestInput input;
        input.conditions.erase("interval");
        check(input);
    }
    {
        TestInput input;
        input.conditions["noise"] = -1;
        check(input);
    }
    {
        TestInput input;
        input.conditions["interval"] = 0;
        check(input);
    }
    {
        TestInput input;
        input.conditions["noise"] = inf;
        check(input);
    }

    assert(tested == 17);
    assert(rejected == tested);

    std::cout << "    Invalid input cases tested: " << tested << '\n';
    std::cout << "    Invalid inputs rejected: " << rejected << '/' << tested << '\n';
}
