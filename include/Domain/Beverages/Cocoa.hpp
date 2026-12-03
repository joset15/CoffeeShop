#ifndef COCOA_HPP
#define COCOA_HPP

#include "Domain/Beverages/IBeverage.hpp"

#include <string>
#include <string_view>

namespace coffee_shop::domain
{
/// @brief The name of this beverage in descriptions.
inline constexpr std::string_view CocoaName = "Cocoa";

/// @brief A cocoa, the base of the cocoa orders.
class Cocoa : public IBeverage
{
public:
  /// @brief Creates a cocoa.
  Cocoa() = default;

  [[nodiscard]] std::string getDescription() const override
  {
    return std::string(CocoaName);
  }
};
} // namespace coffee_shop::domain

#endif // COCOA_HPP
