
#pragma once

#include <expected>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;

typedef struct algorithm_result
{
  string algorithm_name;
  int trajectory_id = 0;
  vector<int> matched_route;
  double execution_time = 0.0;     // milliseconds
  double preprocessing_time = 0.0; // milliseconds
  double precision = 0.0;
  double recall = 0.0;
  double f1 = 0.0;
  int observation_count = 0;
  double throughput = 0.0;
} algorithm_result;

std::expected<void, string>
compare(vector<algorithm_result> &result_1, vector<algorithm_result> &result_2,
        const unordered_map<int, vector<int>> &ground_truth,
        vector<algorithm_result> &result_1_noisy,
        vector<algorithm_result> &result_2_noisy,
        const unordered_map<string, double> &experiment_conditions);

typedef struct aggregated_result {
  string algorithm_name;
  size_t trajectory_count = 0;
  size_t observation_count = 0;

  double precision = 0;
  double recall = 0;
  double execution_time = 0;
  double preprocessing_time = 0;
  double throughput = 0;
  double total_execution_time = 0;
  double f1 = 0;
  double f1_standard_deviation = 0;
} aggregated_result;

aggregated_result aggregate_results(
    const std::vector<algorithm_result>& results);