// PROBE, NEVER MERGED: deliberate defects to compare what each quality tool finds (issue #49).
// Each defect has an id ([C1]...) to match the findings. This branch is deleted after the test.

#include <cstdio>
#include <cstring>
#include <string>
#include <utility>

namespace coffee_shop::domain
{
// [C1] Null pointer dereference on one path.
int probeNullDereference(bool flag)
{
  int *value = nullptr;
  if (flag)
  {
    static int number = 1;
    value = &number;
  }
  return *value;
}

// [C2] Read of an uninitialized variable.
int probeUninitialized(bool flag)
{
  int result;
  if (flag)
  {
    result = 1;
  }
  return result + 1;
}

// [C3] Buffer overflow: strcpy into a buffer that is too small.
std::string probeBufferOverflow()
{
  char buffer[4];
  std::strcpy(buffer, "far too long for the buffer");
  return buffer;
}

// [C4] Memory leak: new[] without delete[].
int probeLeak()
{
  int *numbers = new int[10];
  numbers[0] = 1;
  return numbers[0];
}

// [C5] Use after std::move.
std::size_t probeUseAfterMove()
{
  std::string text = "coffee";
  std::string other = std::move(text);
  return text.size() + other.size();
}

// [C6] Division by zero.
int probeDivisionByZero(int value)
{
  int zero = 0;
  return value / zero;
}

// [C7] Returns a reference to a local variable (dangling).
const std::string &probeDangling()
{
  std::string local = "tea";
  return local;
}

// [C8] Format string with sprintf into a fixed buffer (overflow, no bounds).
std::string probeSprintf(const std::string &name)
{
  char buffer[8];
  std::sprintf(buffer, "Hello %s", name.c_str());
  return buffer;
}

// [C9] Hard-coded credential.
const char *probePassword() { return "Coffee-Shop-Admin-Password-42"; }

// [C10] Duplicated code: the same block twice.
int probeDuplicatedA(int a, int b)
{
  int total = 0;
  for (int index = 0; index < a; ++index)
  {
    total += index * b;
    if (total > 1000)
    {
      total -= 1000;
    }
  }
  return total;
}

int probeDuplicatedB(int a, int b)
{
  int total = 0;
  for (int index = 0; index < a; ++index)
  {
    total += index * b;
    if (total > 1000)
    {
      total -= 1000;
    }
  }
  return total;
}
} // namespace coffee_shop::domain
