#ifndef COFFEE_BUILDER_HPP
#define COFFEE_BUILDER_HPP

#include "Domain/BeverageBuilder/BeverageBuilderBase.hpp"

namespace coffee_shop::domain
{
/// @brief The rules shared by the coffee builders: sugar, and one kind of milk
/// (milk, soy milk or cream); no honey, lemon or water. Each concrete coffee
/// (e.g. CoffeeEspressoBuilder) creates its own base beverage.
class CoffeeBuilder : public BeverageBuilderBase
{
public:
  /// @brief Adds sugar to the beverage.
  /// @return Always true.
  bool addSugar() override;

  /// @brief Adds a kind of milk to the beverage.
  /// @param typeOfMilk Ingredient::Milk, Ingredient::SoyMilk or
  /// Ingredient::Cream.
  /// @return False if a kind of milk was already added, or if typeOfMilk
  /// isn't one.
  bool addMilk(Ingredient typeOfMilk) override;

  /// @brief A coffee doesn't take honey.
  /// @return Always false.
  bool addHoney() override { return false; }

  /// @brief A coffee doesn't take lemon.
  /// @return Always false.
  bool addLemon() override { return false; }

  /// @brief A coffee doesn't take water.
  /// @return Always false.
  bool addWater() override { return false; }

protected:
  /// @brief Only concrete coffees (e.g. CoffeeEspressoBuilder) create the base
  /// beverage.
  /// @param beverageFactory Creates the base beverages (not owned; must
  /// outlive the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  CoffeeBuilder(IBeverageFactory &beverageFactory,
                IIngredientFactory &ingredientFactory)
      : BeverageBuilderBase(beverageFactory, ingredientFactory)
  {
    resetState();
  }

  /// @brief Resets the coffee state (no milk yet). Concrete coffees call it
  /// from their own resetImpl().
  void resetState();

private:
  /// @brief True if the beverage has milk.
  bool m_HasMilk = false;
};
} // namespace coffee_shop::domain

#endif // COFFEE_BUILDER_HPP
