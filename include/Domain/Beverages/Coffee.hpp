#ifndef COFFEE_HPP
#define COFFEE_HPP

#include "Domain/Beverages/IBeverage.hpp"

#include <string>
#include <string_view>

namespace coffee_shop::domain
{
/// @brief The name of this beverage in descriptions.
inline constexpr std::string_view CoffeeName = "Coffee";

/// @brief A coffee: the base class of the coffee varieties (espresso, decaf,
/// latte).
class Coffee : public IBeverage
{
public:
  /// @brief Creates a plain coffee.
  Coffee() = default;

  [[nodiscard]] std::string getDescription() const override
  {
    return std::string(CoffeeName);
  }
};
} // namespace coffee_shop::domain

#endif // COFFEE_HPP
