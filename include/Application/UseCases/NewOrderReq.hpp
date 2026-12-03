#ifndef NEW_ORDER_REQ_HPP
#define NEW_ORDER_REQ_HPP

#include "Domain/Beverages/BeverageVariety.hpp"
#include "Domain/Ingredients/Ingredient.hpp"

#include <utility>
#include <vector>

namespace coffee_shop::application
{
/// @brief The data of a "new order" request: one beverage and its ingredients.
struct NewOrderReq
{
public:
  /// @brief Deleted: a request always says which beverage to order.
  NewOrderReq() = delete;

  /// @brief Creates the request.
  /// @param beverageVariety The beverage to order.
  /// @param ingredients The ingredients to add to it. Taken by value and
  /// moved, so a temporary list (e.g. from the menu) is not copied.
  NewOrderReq(domain::BeverageVariety beverageVariety,
              std::vector<domain::Ingredient> ingredients)
      : m_BeverageVariety(beverageVariety),
        m_Ingredients(std::move(ingredients))
  {
  }

  /// @return The beverage to order.
  [[nodiscard]] domain::BeverageVariety getBeverageVariety() const
  {
    return m_BeverageVariety;
  }
  /// @return The ingredients to add.
  [[nodiscard]] const std::vector<domain::Ingredient> &getIngredients() const
  {
    return m_Ingredients;
  }

private:
  domain::BeverageVariety m_BeverageVariety;
  std::vector<domain::Ingredient> m_Ingredients;
};
} // namespace coffee_shop::application

#endif // NEW_ORDER_REQ_HPP
