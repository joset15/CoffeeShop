#ifndef COFFEE_ESPRESSO_BUILDER_HPP
#define COFFEE_ESPRESSO_BUILDER_HPP

#include "Domain/BeverageBuilder/CoffeeBuilder.hpp"
#include "Domain/BeverageBuilder/IBeverageBuilder.hpp"

namespace coffee_shop::domain
{
/// @brief Builds an espresso, with the rules of CoffeeBuilder.
class CoffeeEspressoBuilder : public CoffeeBuilder
{
public:
  /// @brief Starts building an espresso.
  /// @param beverageFactory Creates the base espresso (not owned; must outlive
  /// the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  CoffeeEspressoBuilder(IBeverageFactory &beverageFactory,
                        IIngredientFactory &ingredientFactory)
      : CoffeeBuilder(beverageFactory, ingredientFactory)
  {
    resetImpl();
  }

  /// @brief Starts a new beverage, discarding the one being built.
  void reset() override { resetImpl(); }

private:
  /// @brief Creates the base beverage and resets the builder state.
  void resetImpl();
};
} // namespace coffee_shop::domain

#endif // COFFEE_ESPRESSO_BUILDER_HPP
