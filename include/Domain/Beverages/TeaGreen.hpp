#ifndef TEA_GREEN_HPP
#define TEA_GREEN_HPP

#include "Domain/Beverages/Tea.hpp"

#include <string>
#include <string_view>

namespace coffee_shop::domain
{
/// @brief The name of this beverage in descriptions.
inline constexpr std::string_view TeaGreenName = "TeaGreen";

/// @brief A green tea.
class TeaGreen : public Tea
{
public:
  /// @brief Creates a green tea.
  TeaGreen() = default;

  [[nodiscard]] std::string getDescription() const override
  {
    return std::string(TeaGreenName);
  }
};
} // namespace coffee_shop::domain

#endif // TEA_GREEN_HPP
