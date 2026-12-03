#ifndef COCOA_BUILDER_HPP
#define COCOA_BUILDER_HPP

#include "Domain/BeverageBuilder/BeverageBuilderBase.hpp"

namespace coffee_shop::domain
{
/// @brief Builds a cocoa: it accepts sugar, honey, and milk or soy milk (not
/// cream); no lemon or water.
class CocoaBuilder : public BeverageBuilderBase
{
public:
  /// @brief Starts building a cocoa.
  /// @param beverageFactory Creates the base cocoa (not owned; must outlive
  /// the builder).
  /// @param ingredientFactory Creates the ingredients (not owned; must outlive
  /// the builder).
  CocoaBuilder(IBeverageFactory &beverageFactory,
               IIngredientFactory &ingredientFactory)
      : BeverageBuilderBase(beverageFactory, ingredientFactory)
  {
    resetImpl();
  }

  /// @brief Starts a new beverage, discarding the one being built.
  void reset() override { resetImpl(); }

  /// @brief Adds sugar to the beverage.
  /// @return Always true.
  bool addSugar() override
  {
    decorateWith(Ingredient::Sugar);
    return true;
  }

  /// @brief Adds milk or soy milk to the beverage.
  /// @param typeOfMilk Ingredient::Milk or Ingredient::SoyMilk.
  /// @return False for cream or anything that isn't milk, or if a kind of milk
  /// was already added.
  bool addMilk(Ingredient typeOfMilk) override;

  /// @brief Adds honey to the beverage.
  /// @return Always true.
  bool addHoney() override
  {
    decorateWith(Ingredient::Honey);
    return true;
  }

  /// @brief A cocoa doesn't take lemon.
  /// @return Always false.
  bool addLemon() override { return false; }

  /// @brief A cocoa doesn't take water.
  /// @return Always false.
  bool addWater() override { return false; }

private:
  /// @brief Creates the base beverage and resets the builder state.
  void resetImpl();

  /// @brief True once milk or soy milk has been added.
  bool m_HasMilk = false;
};
} // namespace coffee_shop::domain

#endif // COCOA_BUILDER_HPP
