#ifndef COFFEE_LATTE_HPP
#define COFFEE_LATTE_HPP

#include "Domain/Beverages/Coffee.hpp"

#include <string>
#include <string_view>

namespace coffee_shop::domain
{
/// @brief The name of this beverage in descriptions.
inline constexpr std::string_view CoffeeLatteName = "CoffeeLatte";

/// @brief A coffee latte, which already has milk.
class CoffeeLatte : public Coffee
{
public:
  /// @brief Creates a coffee latte.
  CoffeeLatte() = default;

  [[nodiscard]] std::string getDescription() const override
  {
    return std::string(CoffeeLatteName);
  }
};
} // namespace coffee_shop::domain

#endif // COFFEE_LATTE_HPP
