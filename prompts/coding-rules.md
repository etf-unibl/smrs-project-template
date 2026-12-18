- C99, compiled with -Wall -Wextra -Wconversion -Wsign-conversion -Werror.
- MISRA C:2025 style: unsigned literals with U suffix, explicit casts for narrowing,
  braces for every if/else/loop body, no implicit conversions between essential types.
- Use the fixed-width types from <stdint.h> and bool from <stdbool.h>.
- Test names: test_<unit>_<expected_behaviour>; one behaviour per test.
- Unity assertions: TEST_ASSERT_EQUAL, TEST_ASSERT_TRUE/FALSE, TEST_ASSERT_EQUAL_UINT16 ...
