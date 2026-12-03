#ifndef INGREDIENT_HPP
#define INGREDIENT_HPP

#include <cstdint>

namespace coffee_shop::domain
{
/// @brief The ingredients that can be added to a beverage. Milk, SoyMilk and
/// Cream are the kinds of milk: a beverage takes one at most.
enum class Ingredient : std::uint8_t
{
  Sugar,
  Milk,
  Cream,
  Honey,
  Lemon,
  SoyMilk,
  Water,
};
} // namespace coffee_shop::domain

#endif // INGREDIENT_HPP
