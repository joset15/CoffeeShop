#ifndef COFFEE_LATTE_BUILDER_HPP
#define COFFEE_LATTE_BUILDER_HPP

#include "Domain/BeverageBuilder/CoffeeBuilder.hpp"

namespace coffee_shop::domain
{
/// @brief Builds a coffee latte: like an espresso, but it already has milk.
class CoffeeLatteBuilder : public CoffeeBuilder
{
public:
  /// @brief Starts building a coffee latte.
  /// @param beverageFactory Creates the base latte (not owned; must outlive
  /// the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  CoffeeLatteBuilder(IBeverageFactory &beverageFactory,
                     IIngredientFactory &ingredientFactory)
      : CoffeeBuilder(beverageFactory, ingredientFactory)
  {
    resetImpl();
  }

  /// @brief Starts a new beverage, discarding the one being built.
  void reset() override { resetImpl(); }

  /// @brief A latte already has milk, so no milk (of any kind) can be added.
  /// @param typeOfMilk Ignored.
  /// @return Always false.
  bool addMilk([[maybe_unused]] Ingredient typeOfMilk) override
  {
    return false;
  }

private:
  /// @brief Creates the base beverage and resets the CoffeeBuilder state.
  void resetImpl();
};
} // namespace coffee_shop::domain

#endif // COFFEE_LATTE_BUILDER_HPP
